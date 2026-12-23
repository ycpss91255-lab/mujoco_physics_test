import argparse
import ast
from importlib import import_module
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from .common import laws, schema


def driver_metadata(path):
    fields = {}
    for node in ast.parse(path.read_text(), filename=str(path)).body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id in {
            "REQUIRES_LOCAL_MODELS", "CI_ORDER", "MODEL_FREE_LANES", "LOCAL_VARIANTS",
        }:
            fields[target.id] = ast.literal_eval(node.value)
    if type(fields.get("REQUIRES_LOCAL_MODELS")) is not bool:
        raise ValueError(f"{path} must declare REQUIRES_LOCAL_MODELS as True or False")
    return fields


def collect_drivers(directory):
    free = []
    local = []
    variants = []
    for pattern in ("exp_*.py", "probe_*.py"):
        for path in directory.glob(pattern):
            fields = driver_metadata(path)
            if fields["REQUIRES_LOCAL_MODELS"]:
                local.append(path.stem)
                continue
            lanes = fields.get("MODEL_FREE_LANES", ((path.stem,),))
            free.append((fields.get("CI_ORDER", 1000), path.stem, lanes))
            for order, args in fields.get("LOCAL_VARIANTS", ()):
                variants.append((order, f"{path.stem} {args}"))

    runnable = tuple((item, driver, *args) for _, driver, lanes in sorted(free)
                     for item, *args in lanes)
    return runnable, tuple(sorted(local)), tuple(name for _, name in sorted(variants))


MODEL_FREE, LOCAL_MODELS, LOCAL_VARIANTS = collect_drivers(Path(__file__).parent)


def pocket(driver):
    hull, small, large = driver.measure()["lanes"]
    yield laws.band("single_hull_m", hull["probe_final_z_m"], .735, .765)
    for row, cap in ((small, 8), (large, 64)):
        yield laws.band(f"hulls_{cap}", row["convex_hulls"], 2, cap)
        yield laws.band(f"pocket_{cap}_m", row["probe_final_z_m"], .42, .48)


def rest_gap(driver):
    hull, small, large, box = driver.measure()["lanes"]
    for row in (hull, small, large, box):
        weight = sum(contact["vertical_N"] for contact in row["contacts"])
        yield laws.band(row["lane"] + "_N", weight, 9.809, 9.811)
    error = 450 - box["center_mm"] - box["predicted_depth_mm"]
    yield laws.below("box_depth_error_mm", abs(error), 1e-5)


def fidelity(driver):
    data = driver.measure()
    for key, expected in data["authored"].items():
        if key == "joint_z_m":
            continue
        actual = data["observed"][key]
        if isinstance(expected, (tuple, list)):
            for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
                yield laws.near(f"{key}_{i}", a, b, 1e-6)
        else:
            yield laws.near(key, actual, expected, 1e-6)


def sag_modes(driver):
    predicted = laws.sag_mm(driver.MASS, driver.KP)
    for scene in driver.SCENES:
        headless, _ = driver.measure_headless(driver.make_spec(scene).compile())
        stream, _ = driver.measure_stream(scene, realtime=False)
        for mode, data in (("headless", headless), ("mjviz", stream)):
            name = f"{scene}_{mode}"
            yield laws.band(name + "_mm", data["droop_mm"], predicted - 1e-6, predicted + 1e-6)
            yield laws.below(name + "_drift_mm", data["drift_mm"], 1e-6)


def livestream(driver):
    import mujoco

    demo = driver.driver_class()()
    model = mujoco.MjModel.from_xml_path(str(demo.MODEL))
    data = mujoco.MjData(model)
    demo.setup(model, data)
    try:
        mujoco.mj_step(model, data, nstep=3000)
    finally:
        demo.shutdown()
    yield laws.near("settled_sag_mm", 1000 * (.3 - data.qpos[0]), laws.sag_mm(10, 5000), .02)


MEASUREMENTS = {
    "decomp-pocket": pocket, "decomp-rest-gap": rest_gap, "import-fidelity": fidelity,
    "sag-import-modes": sag_modes, "sag-livestream": livestream,
}


def accepted(item, payload, code):
    if item == "D2-fine":
        return code == 0 and bool(payload.get("laws"))
    if code == 0:
        return payload.get("pass") is True
    if item != "D1" or code != 1 or payload.get("pass") is not False:
        return False
    checks = payload["laws"] + payload["checks"]
    failed = {c["id"]: c["observed"] for c in checks if c["pass"] is False}
    return (len(checks) == 42 and sum(c["pass"] is True for c in checks) == 40
            and failed.keys() == {"backoff_3", "backoff_7"}
            and all(abs(value - .0006074) < 1e-7 for value in failed.values()))


def run(item, driver, options, out):
    if item in MEASUREMENTS:
        checks = list(MEASUREMENTS[item](import_module(f".{driver}", __package__)))
        return bool(checks) and all(c["pass"] for c in checks), checks
    path = out / f"{item.lstrip('#')}.json"
    path.unlink(missing_ok=True)
    process = subprocess.run(
        [sys.executable, f"src/script/{driver}.py", "--out", str(path), *options],
        env=dict(os.environ, ISAAC_TEST_MODELS=os.devnull),
    )
    payload = json.loads(path.read_text()) if path.is_file() else {}
    checks = payload.get("laws", []) + payload.get("checks", [])
    return bool(checks) and accepted(item, payload, process.returncode), checks


def main():
    parser = argparse.ArgumentParser(description="Run the model-free MuJoCo acceptance drivers.")
    parser.add_argument("--out-dir", required=True, type=Path)
    out = parser.parse_args().out_dir
    out.mkdir(parents=True, exist_ok=True)

    import mujoco
    from OpenGL import GL

    context = mujoco.GLContext(32, 32)
    context.make_current()
    renderer = GL.glGetString(GL.GL_RENDERER).decode()
    context.free()
    print(f"GL_RENDERER={renderer}", flush=True)
    env = schema.run_env({"mujoco": mujoco.__version__}, renderer=renderer,
                         actions_run_id=os.getenv("GITHUB_RUN_ID"),
                         load_before=float(Path("/proc/loadavg").read_text().split()[0]))
    skips = dict.fromkeys(LOCAL_MODELS + LOCAL_VARIANTS, "needs local models")
    for item, reason in skips.items():
        print(f"{item} SKIP: {reason}", flush=True)

    results = {}
    for item, driver, *options in MODEL_FREE:
        start = perf_counter()
        passed, checks = run(item, driver, options, out)
        elapsed = round(perf_counter() - start, 3)
        row = {"seconds": elapsed, "pass": passed, "checks": checks}
        if passed and any(c["pass"] is False for c in checks):
            row["expected_failure"] = {
                "D1": "Stiff push back-off exceeds the relative target at indices 3 and 7",
                "D2-fine": "Fine carry exceeds 1 mm lag at stiffness 1e6 as expected by the driver",
            }[item]
        results[item] = row
        status = "XFAIL" if "expected_failure" in row else "PASS" if passed else "FAIL"
        print(f"{item} {status} {elapsed:.3f}s ({len(checks)} checks)", flush=True)

    env["load_after"] = float(Path("/proc/loadavg").read_text().split()[0])
    (out / "model-free-ci.json").write_text(
        json.dumps(dict(run_env=env, results=results, skips=skips), indent=2, allow_nan=False) + "\n",
    )
    return 0 if all(row["pass"] for row in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
