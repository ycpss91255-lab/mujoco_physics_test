import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
src, out = sys.argv[1], sys.argv[2]
a = json.load(open(f"{src}/A-212.json"))["measurements"]["points"]
isaac = {5000: 19.43232, 10000: 9.630191, 100000: 0.8564472, 500000: 0.1175284, 1000000: 0.03786683}
p = json.load(open(f"{src}/planar-ros.json"))["measurements"]["samples"]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
k = [q["stiffness_N_per_m"] for q in a]
ax[0].loglog(k, [q["predicted_mm"] for q in a], "k--", label="law mg/k")
ax[0].loglog(k, [q["droop_mm"] for q in a], "o-", color="#2a6fdb", label="MuJoCo R14 re-run")
ks = sorted(isaac)
ax[0].loglog(ks, [isaac[x] for x in ks], "s-", color="#d9822b", label="Isaac (SIM_DIFFERENCES)")
ax[0].set_xlabel("stiffness k (N/m)")
ax[0].set_ylabel("sag (mm)")
ax[0].set_title("A-212 single-joint sag")
ax[0].grid(True, which="both", alpha=.3)
ax[0].legend()
for case, c in (("world_translation", "#2a6fdb"), ("body_arc", "#1b9e77")):
    s = [q for q in p if q["case"] == case]
    ax[1].plot([q["cmd_x_m"] for q in s], [q["cmd_y_m"] for q in s], "k--", lw=1)
    ax[1].plot([q["actual_x_m"] for q in s], [q["actual_y_m"] for q in s], color=c, label=f"{case} measured")
ax[1].plot([], [], "k--", label="commanded integration")
ax[1].set_xlabel("x (m)")
ax[1].set_ylabel("y (m)")
ax[1].set_title("planar ROS /cmd_vel lane")
ax[1].axis("equal")
ax[1].grid(True, alpha=.3)
ax[1].legend()
fig.tight_layout()
fig.savefig(out, dpi=110)
