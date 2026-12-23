from importlib.metadata import version
import itertools
import json
from pathlib import Path

import mujoco
import numpy as np
from scipy.optimize import brentq, linprog

from src.script.common.schema import run_env
from src.script.exp_decomp_pocket import DT, LANES, STEPS, build_model

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 220
MODEL_FREE_LANES = (("decomp-rest-gap",),)


def sensitivities(cap):
    import vhacdx
    from src.script.exp_decomp_pocket import channel_mesh

    vertices, triangles = channel_mesh()
    faces = np.column_stack((np.full(len(triangles), 3, dtype="uint32"), triangles))
    footprint = np.array(list(itertools.product((-.15, .15), (-.2, .2), [0])))
    settings = dict(resolution=500_000, maxNumVerticesPerCH=64, shrinkWrap=True)
    results = []
    for change in ({}, dict(shrinkWrap=False), dict(maxNumVerticesPerCH=128), dict(resolution=250_000)):
        params = settings | change
        pieces = vhacdx.compute_vhacd(vertices, faces.ravel(), maxConvexHulls=cap,
                                      minimumVolumePercentErrorAllowed=0., asyncACD=False, **params)
        solids = [v for v, _ in pieces if np.linalg.matrix_rank(v - v[0], tol=1e-7) == 3]
        heights = [support_height(v, footprint) for v in solids]
        results.append(dict(**params, hulls=len(solids), discarded=len(pieces) - len(solids),
                            max_vertices=max(map(len, solids)), top_mm=max(h for h in heights if h is not None)))
    return results




def support_height(vertices, corners):
    if (np.any(vertices[:, :2].min(0) > corners[:, :2].max(0)) or
            np.any(vertices[:, :2].max(0) < corners[:, :2].min(0))):
        return None
    n = len(vertices)
    delta = np.vstack((vertices, -corners))
    constraints = np.vstack((delta[:, :2].T, np.arange(len(delta)) < n, np.arange(len(delta)) >= n))
    result = linprog(-delta[:, 2], A_eq=constraints, b_eq=[0, 0, 1, 1], method="highs-ipm")
    if result.status == 2:
        return None
    if not result.success:
        raise RuntimeError(result.message)
    return -result.fun * 1000


def geometry(model, data, name, probe):
    offsets = np.array(list(itertools.product((-1, 1), repeat=3))) * model.geom_size[probe]
    center = data.geom_xpos[probe].copy()
    center[2] = 0
    posed = center + offsets @ data.geom_xmat[probe].reshape(3, 3).T
    supports = {}
    for geom, mesh in enumerate(model.geom_dataid):
        if mesh < 0 or not model.mesh(mesh).name.startswith(name + "_"):
            continue
        start = model.mesh_vertadr[mesh]
        vertices = model.mesh_vert[start:start + model.mesh_vertnum[mesh]]
        world = vertices @ data.geom_xmat[geom].reshape(3, 3).T + data.geom_xpos[geom]
        level = support_height(world, center + offsets)
        actual = support_height(world, posed)
        if level is not None or actual is not None:
            supports[model.mesh(mesh).name] = dict(level_mm=level, posed_mm=actual)
    return supports


def predict_depth(count, contact):
    low, high, width, midpoint, power = contact.solimp
    tau, ratio = contact.solref
    stiffness = 1 / (high * max(tau, 2 * DT) * ratio) ** 2

    def balance(depth):
        x = min(depth / width, 1)
        shape = (x**power / midpoint**(power - 1) if x < midpoint
                 else 1 - (1 - x)**power / (1 - midpoint)**(power - 1))
        impedance = low + (high - low) * shape
        resistance = 4 * (1 - impedance) / impedance
        return stiffness * impedance * depth - resistance * 9.81 / (4 * count)

    return 1000 * brentq(balance, 0, .01)


def lane(model, data, name, count, discarded, authored, isaac):
    body = model.body(name).id
    probe = model.body_geomadr[body]
    contacts = []
    sample = None
    for i, contact in enumerate(data.contact):
        if probe not in contact.geom or contact.efc_address < 0:
            continue
        other = next(g for g in contact.geom if g != probe)
        mesh = model.geom_dataid[other]
        force = np.zeros(6)
        mujoco.mj_contactForce(model, data, i, force)
        sign = 1 if contact.geom2 == probe else -1
        contacts.append(dict(hull=model.mesh(mesh).name if mesh >= 0 else "box",
                             depth_mm=-1000 * contact.dist, normal_z=sign * contact.frame[2],
                             vertical_N=sign * (force[:3] @ contact.frame.reshape(3, 3))[2]))
        sample = contact
    if sample is None:
        raise ValueError(f"No supporting contact for {name}")
    center = data.xpos[body, 2] * 1000
    supports = geometry(model, data, name, probe) if isaac else {"box": dict(level_mm=450, posed_mm=450)}
    level, posed = (max(s[key] for s in supports.values() if s[key] is not None)
                    for key in ("level_mm", "posed_mm"))
    depth = max(c["depth_mm"] / c["normal_z"] for c in contacts)
    terms = dict(geometry=level - authored, pose=posed - level, contact=-depth,
                 residual=center - posed + depth)
    if isaac:
        terms["archive_to_design"] = authored - isaac
    return dict(lane=name, hulls=count, discarded=discarded, center_mm=center, isaac_mm=isaac,
                terms_mm=terms, level_top_mm=level - 150, supports=supports, contacts=contacts,
                vz_m_s=data.body(name).cvel[5], predicted_depth_mm=predict_depth(len(contacts), sample),
                margin_mm=sample.includemargin * 1000, solref=sample.solref.tolist(),
                solimp=sample.solimp.tolist(), K=data.efc_KBIP[sample.efc_address, 0])


def simulate(model):
    data = mujoco.MjData(model)
    mujoco.mj_step(model, data, nstep=STEPS)
    mujoco.mj_forward(model, data)
    return data


def measure():
    model, counts, discarded = build_model()
    data = simulate(model)
    rows = [lane(model, data, name, counts[i], discarded[i], 450 if cap else 750,
                 462.5 if cap else 750) for i, (name, cap) in enumerate(LANES)]
    box = mujoco.MjModel.from_xml_string(f"""<mujoco>
      <option timestep="{DT}" integrator="implicitfast" gravity="0 0 -9.81"/>
      <worldbody>
        <geom type="box" size=".5 .25 .15" pos="0 0 .15"/>
        <body name="analytic_box" pos="0 0 1.1"><freejoint/>
          <geom type="box" size=".15 .20 .15" mass="1"/>
        </body>
      </worldbody></mujoco>""")
    rows.append(lane(box, simulate(box), "analytic_box", 0, 0, 450, None))
    for row, (_, cap) in zip(rows[1:3], LANES[1:], strict=True):
        row["centered_geometry"] = sensitivities(cap)
    return dict(item="decomp-rest-gap",
                run_env=run_env({"mujoco": mujoco.__version__}, vhacdx=version("vhacdx")),
                timestep_s=DT, steps=STEPS, probe_mass_kg=1, isaac_revision="bb43a85", lanes=rows)


def plot(rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True, layout="constrained")
    for ax, row in zip(axes, rows[1:3], strict=True):
        terms = row["terms_mm"]
        values = [terms[key] for key in ("archive_to_design", "geometry", "pose", "contact", "residual")]
        levels = np.cumsum([0] + values)
        for i, value in enumerate(values + [levels[-1]]):
            bottom = levels[i] if i < len(values) else 0
            color = "#264663" if i == len(values) else "#178377" if value > 0 else "#c24b32"
            ax.bar(i, value, bottom=bottom, width=.72, color=color)
            ax.text(i, max(bottom, bottom + value) + .36, f"{value:+.3f}", ha="center", fontsize=9)
            if i < len(values):
                ax.plot([i + .36, i + .64], [levels[i + 1]] * 2, color="#677580", lw=1)
        ax.axhline(0, color="#677580", lw=.8)
        ax.set_xticks(range(6), ["To design", "Hull", "Pose", "Contact", "Residual", "Total"])
        ax.set_title(f"V-HACD   /   {row['hulls']} hulls")
        ax.set_ylim(-14, 2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Center height relative to Isaac (mm)")
    fig.suptitle("From archived Isaac height to measured MuJoCo height", fontsize=15)
    fig.savefig("doc/experiments/charts/decomp-rest-gap.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    result = measure()
    Path("test/results/decomp-rest-gap.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    plot(result["lanes"])
