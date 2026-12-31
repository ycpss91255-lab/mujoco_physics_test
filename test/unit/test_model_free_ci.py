import ast
from pathlib import Path
import subprocess
import sys


EXPECTED_LANES = (
    ("P0", "probe_velocity_semantics"),
    ("A-212", "exp_l25_sag_sweep"),
    ("A-227", "exp_multijoint_sag"),
    ("A-189", "exp_revolute_gain_scaling"),
    ("A-216", "exp_traj_tracking"),
    ("A-219", "exp_drive_limits"),
    ("B-215", "exp_l2_kinematic_substitution"),
    ("B-218", "exp_l2_carry_speed_limit"),
    ("B-220", "exp_l2_push_dynamic"),
    ("C-221", "exp_l2_loop_joint_boundary"),
    ("C-221-artic", "exp_l2_loop_joint_boundary", "--artic"),
    ("C-229", "exp_l2_base_carries_arm"),
    ("D1", "exp_l25_dynamic_interaction", "--mode", "push"),
    ("D2", "exp_l25_dynamic_interaction", "--mode", "carry"),
    ("D2-fine", "exp_l25_dynamic_interaction", "--mode", "carry-fine"),
    ("D1-viz", "exp_l25_dynamic_interaction", "--mode", "viz"),
    ("#209", "exp_visual_metric_acceptance"),
    ("#94", "exp_modela_stability"),
    ("#184", "exp_drive_precision_load"),
    ("planar-drive", "exp_planar_drive"),
    ("decomp-pocket", "exp_decomp_pocket"),
    ("decomp-rest-gap", "exp_decomp_rest_gap"),
    ("import-fidelity", "exp_import_fidelity"),
    ("sag-import-modes", "exp_sag_import_modes"),
    ("sag-livestream", "exp_sag_livestream"),
)

EXPECTED_LOCAL = (
    "exp_batch_throughput", "exp_cartpole_solvers", "exp_collision_import",
    "exp_d455_limiter", "exp_d455_render_cost", "exp_franka_effort_pd",
    "exp_jetbot_240hz", "exp_jetbot_actuator_speed", "exp_jetbot_armature",
    "exp_jetbot_control_ceiling",
    "exp_jetbot_straight",
    "exp_jetbot_wheel_readback", "exp_mixed_lidar_d455",
    "exp_openbase_fixed_twist", "exp_openbase_velocity",
    "exp_pallet_entry_map", "exp_pallet_insertion", "exp_proto_sag",
    "exp_tb3_open_loop", "exp_tb3_wheel_colliders", "exp_urdf_mesh_collision",
    "exp_vendor_collision",
    "exp_vlp16_lidar_cost",
)
EXPECTED_VARIANTS = ("exp_planar_drive --openbase", "exp_modela_stability --local-model",
                     "exp_planar_drive --jetbot")


def test_model_free_runner_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "src.script.run_model_free", "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "--out-dir" in result.stdout


def test_every_driver_is_classified():
    from src.script import run_model_free as runner

    free = {driver for _, driver, *_ in runner.MODEL_FREE}
    local = set(runner.LOCAL_MODELS)
    assert free.isdisjoint(local)
    for pattern in ("exp_*.py", "probe_*.py"):
        for path in sorted(Path("src/script").glob(pattern)):
            flags = [node.value for node in ast.parse(path.read_text()).body
                     if isinstance(node, ast.Assign) and any(
                         isinstance(target, ast.Name) and target.id == "REQUIRES_LOCAL_MODELS"
                         for target in node.targets)]
            assert len(flags) == 1, path
            assert ast.literal_eval(flags[0]) is (path.stem in local), path
            assert path.stem in free | local


def test_model_free_inventory_matches_4919559():
    from src.script import run_model_free as runner

    baseline = {driver for _, driver, *_ in EXPECTED_LANES} | set(EXPECTED_LOCAL)
    assert tuple(lane for lane in runner.MODEL_FREE if lane[1] in baseline) == EXPECTED_LANES
    assert tuple(name for name in runner.LOCAL_MODELS if name in baseline) == EXPECTED_LOCAL
    assert tuple(variant for variant in runner.LOCAL_VARIANTS
                 if variant.split()[0] in baseline) == EXPECTED_VARIANTS


def test_new_drivers_need_no_registration_or_import(tmp_path):
    from src.script import run_model_free as runner

    for name, local in (("exp_example", True), ("probe_example", False)):
        (tmp_path / f"{name}.py").write_text(
            f"raise RuntimeError('imported')\nREQUIRES_LOCAL_MODELS = {local}\n"
        )
    assert runner.collect_drivers(tmp_path) == (
        (("probe_example", "probe_example"),), ("exp_example",), (),
    )


def test_only_known_d1_deviations_are_accepted():
    import json
    from src.script import run_model_free as runner

    payload = json.loads(Path("test/results/D1.json").read_text())
    assert runner.accepted("D1", payload, 1)
    assert not runner.accepted("D1", payload, 2)
    payload["laws"][0]["pass"] = None
    assert not runner.accepted("D1", payload, 1)
    payload["laws"][0]["pass"] = False
    assert not runner.accepted("D1", payload, 1)
