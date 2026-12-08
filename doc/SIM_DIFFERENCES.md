# Simulator differences

## Evidence revisions

- Isaac `30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f`
- Gazebo `d59dbad15f43ff590ca9001c26f795abf0a46cf9`
- MuJoCo `c973e30df5f4d86d95128ba224101f2715abbef2`
- MuJoCo R14 ROS trace and tracking chart `e2b94c33fda12235b714c6afb580c46ba312e43f`

Law verdicts apply to each engine's recorded test. Agreement describes behavior across engines. Max − min is the absolute cross-engine spread for reported numeric observations in the row's units. A dash marks unavailable or nonnumeric evidence.

## Roll-up

| Item | Isaac | Gazebo | MuJoCo | Behavioral agreement |
|---|---|---|---|---|
| P0 | N/A | PASS | PASS | no Isaac record — Gazebo and MuJoCo agree on velocity-bearing travel and the teleport bound. |
| A-212 | FAIL | PASS | PASS | partial — Isaac high-gain undershoot and damping dependence. Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k. |
| A-227 | PASS | PASS | PASS | agrees — common measured behavior |
| A-216 | PASS | PASS | PASS | partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step. |
| A-219 | FAIL | PASS | PASS | partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate. |
| A-189 | PASS | PASS | PASS | agrees — common measured behavior |
| B-215 | PASS | PASS | PASS | agrees — common measured behavior |
| B-218 | PASS | PASS | PASS | partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. B-218 pitch: no Isaac record because the pinned carry trace omits payload orientation. |
| B-220 | PASS | PASS | PASS | partial — velocity-bearing push meets the law. Static pose-only Bullet Featherstone at 1 ms agrees with Isaac and MuJoCo. DART and the 60 Hz Bullet trials differ. Hypothesis: timestep-dependent solver and contact handling. |
| C-221 | PASS | PASS | PASS | partial — jointed carriage agrees. Isaac tree and spring controls are unavailable. |
| C-229 | PASS | PASS | PASS | partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained. |
| D1 | FAIL | PASS | PASS | partial — all push the cube and Isaac low-gain following lag differs. D1 steady contact window: no Isaac record because the pinned trace provides maxima without the matched free-control and steady contact samples needed to isolate back-off. |
| D2 | FAIL | PASS | PASS | differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain. |
| D1-viz | FAIL | PASS | PASS | partial — moving plate and command marker agree visually. Isaac pixel-gap evidence is unavailable. |
| #209 | PASS | PASS | PASS | agrees — common measured behavior |
| #94 | PASS | PASS | PASS | agrees — common measured behavior |
| C-221-artic | ERROR | N/A (informational) | PASS | differs — Isaac 6.2.0 reports a backend kinematic-target error before measuring the seam. Gazebo's impulse lane follows at 1.0 in an informational lane without a law verdict. MuJoCo's articulated weld follows with finite seam give and rigid internal links. |
| A-212-load | PASS (droop only) | PASS | PASS | agrees — measured droop meets the 2% law in all three engines. Isaac records nominal payload weight only, while the ports measure contact force. |
| planar-drive | N/A | PASS | PASS | no Isaac record — Isaac supplies a straight-command implementation, but the pinned evidence supplies no time-stamped poses or timed endpoint. Gazebo integrates the exact planar increment and the MuJoCo arc uses discrete increments (hypothesis for the observed endpoint gap). |
| planar-cmd-vel | N/A | PASS | PASS | no Isaac record — Isaac has no timed ROS tracking trace in the pinned evidence. Gazebo and MuJoCo pass their own ROS bounds. Gazebo measures vertical drift and MuJoCo measures linear and angular velocity errors. |

## P0 · Velocity semantics

Travel = plate travel − v²/(2μg), within 10%. Teleport travel < 5%.

**Agreement** no Isaac record — Gazebo and MuJoCo agree on velocity-bearing travel and the teleport bound.

Isaac has no standalone P0 recording. Gazebo uses the same free-link pose and velocity overwrite as B-215, B-218, and B-220.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| payload_travel_mu_0.2_v_0.5 | 0.9362895 · rel 0.1 | — | 0.9365394 ✓ | 0.9355871 ✓ | 0.000952279 |
| payload_travel_mu_0.2_v_1.8 | 2.774312 · rel 0.1 | — | 2.775212 ✓ | 2.773329 ✓ | 0.001883051 |
| payload_travel_mu_0.5_v_0.5 | 0.9745158 · rel 0.1 | — | 0.9747657 ✓ | 0.9743191 ✓ | 0.0004465298 |
| payload_travel_mu_0.5_v_1.8 | 3.269725 · rel 0.1 | — | 3.270625 ✓ | 3.270293 ✓ | 0.0003317238 |
| teleport_mu_0.2_v_0.5 | 0.05 · strict upper bound | — | 0 ✓ | 2.694401e-06 ✓ | 2.694401e-06 |
| teleport_mu_0.2_v_1.8 | 0.05 · strict upper bound | — | 0.008357338 ✓ | 0.02537554 ✓ | 0.0170182 |
| teleport_mu_0.5_v_0.5 | 0.05 · strict upper bound | — | 0 ✓ | 2.019701e-05 ✓ | 2.019701e-05 |
| teleport_mu_0.5_v_1.8 | 0.05 · strict upper bound | — | 0.01030475 ✓ | 0.02147867 ✓ | 0.01117392 |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/P0.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/P0.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/P0.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/P0.md)

## A-212 · Single-joint sag

Sag = mg/k within 2%, log slope −1 ±0.02, drift ≤0.001 mm, damping spread ≤1%.

**Agreement** partial — Isaac high-gain undershoot and damping dependence. Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k.

Isaac’s fit is −1.156. DART’s implicit spring at 1/60 s still gives mg/k. The PhysX-specific high-gain deviation has an unresolved cause.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| droop_5000 | 19.62 · rel 0.02 | 19.43232 ✓ | 19.62 ✓ | 19.62 ✓ | 0.1876758 |
| drift_5000 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| droop_10000 | 9.81 · rel 0.02 | 9.630191 ✓ | 9.81 ✓ | 9.81 ✓ | 0.1798087 |
| drift_10000 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| droop_100000 | 0.981 · rel 0.02 | 0.8564472 ✗ | 0.981 ✓ | 0.981 ✓ | 0.1245528 |
| drift_100000 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| droop_500000 | 0.1962 · rel 0.02 | 0.1175284 ✗ | 0.1962 ✓ | 0.1962 ✓ | 0.07867156 |
| drift_500000 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| droop_1000000 | 0.0981 · rel 0.02 | 0.03786683 ✗ | 0.0981 ✓ | 0.0981 ✓ | 0.06023317 |
| drift_1000000 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| slope | [-1.02, -0.98] · inclusive interval | -1.155924 ✗ | -1 ✓ | -1 ✓ | 0.1559245 |
| damping_independence | 0.000981 · upper bound and verdict | 0.07161498 ✗ | 9.436896e-13 ✓ | 1.165734e-12 ✓ | 0.07161498 |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-212-sag.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-212.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/A-212.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-212.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/A-212.md)

## A-227 · Serial-joint sag

Sag = supported weight / k within 5%. Held joints move >1 mm and return within 0.05 mm.

**Agreement** agrees — common measured behavior

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| accumulation_ratio | 1 · rel 0.05 | 1.022879 ✓ | 1 ✓ | 1 ✓ | 0.02287937 |
| moved_joint_shortfall | 29.43 · rel 0.05 | 30.37122 ✓ | 29.43 ✓ | 29.43 ✓ | 0.9412189 |
| sag_joint_0 | 29.43 · rel 0.05 | 30.35053 ✓ | 29.43 ✓ | 29.43 ✓ | 0.9205287 |
| drift_joint_0 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| sag_joint_1 | 19.62 · rel 0.05 | 20.04693 ✓ | 19.62 ✓ | 19.62 ✓ | 0.4269326 |
| drift_joint_1 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| sag_joint_2 | 9.81 · rel 0.05 | 9.809218 ✓ | 9.81 ✓ | 9.81 ✓ | 0.0007816529 |
| drift_joint_2 | [0, 0.001] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| transient_joint_1 | 1 · strict lower bound | 45.23207 ✓ | 44.34551 ✓ | 44.21755 ✓ | 1.014527 |
| residual_joint_1 | 0.05 · strict upper bound | 0.002250075 ✓ | 4.510281e-14 ✓ | 8.326673e-14 ✓ | 0.002250075 |
| transient_joint_2 | 1 · strict lower bound | 29.09824 ✓ | 29.33269 ✓ | 29.1318 ✓ | 0.234452 |
| residual_joint_2 | 0.05 · strict upper bound | 0.001909211 ✓ | 5.030698e-14 ✓ | 8.84709e-14 ✓ | 0.001909211 |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-227-multijoint.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-227.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/A-227.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-227.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/A-227.md)

## A-216 · Trajectory tracking

Sine RMS matches the linear ODE within 10%, with decade slope −0.5 ±0.1.

**Agreement** partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step.

Isaac's damping ratio is 7.57 at dt = 1/60 s. Its slope describes the discretization regime.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| steady_state_28647.88975654116 | 1e-06 · strict upper bound | 5.364418e-07 ✓ | — | — | — |
| steady_state_286478.89756541164 | 1e-06 · strict upper bound | 2.086163e-07 ✓ | — | — | — |
| steady_state_2864788.9756541164 | 1e-06 · strict upper bound | 1.192093e-07 ✓ | — | — | — |
| rms_decreases | True · strictly decreasing | [22.92845, 3.571548, 0.07503053] ✓ | [31.00767, 9.797464, 3.028036] ✓ | [31.0101, 9.798006, 3.028183] ✓ | — |
| repeat_rms_spread_mrad | 1e-12 · strict upper bound | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| repeat_ss_spread_mrad | 1e-12 · strict upper bound | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| ode_and_scaling | None · Isaac uses overdamping and dt = 1/60 s | — N/A | — | — | — |
| steady_state_500 | 1e-06 · strict upper bound | — | 3.275158e-15 ✓ | 1.998401e-15 ✓ | 1.276756e-15 |
| steady_state_5000 | 1e-06 · strict upper bound | — | 1.110223e-15 ✓ | 1.665335e-15 ✓ | 5.551115e-16 |
| steady_state_50000 | 1e-06 · strict upper bound | — | 3.885781e-16 ✓ | 0 ✓ | 3.885781e-16 |
| ode_rms_500 | 31.06375 · rel 0.1 | — | 31.00767 ✓ | 31.0101 ✓ | 0.00243377 |
| ode_rms_5000 | 9.853084 · rel 0.1 | — | 9.797464 ✓ | 9.798006 ✓ | 0.0005426385 |
| ode_rms_50000 | 3.08359 · rel 0.1 | — | 3.028036 ✓ | 3.028183 ✓ | 0.0001475337 |
| slope_0 | [-0.6, -0.4] · inclusive interval | — | -0.5003554 ✓ | -0.5003655 ✓ | 1.003313e-05 |
| slope_1 | [-0.6, -0.4] · inclusive interval | — | -0.5099527 ✓ | -0.5099556 ✓ | 2.893568e-06 |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-216-tracking.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-216.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/A-216.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-216.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/A-216.md)

## A-219 · Drive limits

Drive force = min(mg, Fmax) within 1%. Position settles and peaks within 2 mm of the upper limit.

**Agreement** partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate.

Isaac deviates on hold droop. PhysX drive behavior is a hypothesis. Its reported force includes the limit reaction.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| held_0 | True · must hold | True ✓ | True ✓ | True ✓ | — |
| hold_droop_0 | 0.981 · rel 0.02 | 0.8564889 ✗ | 0.981 ✓ | 0.981 ✓ | 0.1245111 |
| drive_force_0 | Isaac None · Isaac measured the joint reaction<br>Gazebo 98.1 · rel 0.01<br>MuJoCo 98.1 · rel 0.01 | — N/A | 98.1 ✓ | 98.1 ✓ | 0 |
| held_1 | True · must hold | True ✓ | True ✓ | True ✓ | — |
| hold_droop_1 | 0.981 · rel 0.02 | 0.8564889 ✗ | 0.981 ✓ | 0.981 ✓ | 0.1245111 |
| drive_force_1 | Isaac None · Isaac measured the joint reaction<br>Gazebo 98.1 · rel 0.01<br>MuJoCo 98.1 · rel 0.01 | — N/A | 98.1 ✓ | 98.1 ✓ | 0 |
| lower_limit | [-2.005, -1.995] · inclusive interval | -1.999998 ✓ | -2 ✓ | -2.000207 ✓ | 0.0002091421 |
| drive_force_2 | Isaac None · Isaac measured the joint reaction<br>Gazebo 49.05 · rel 0.01<br>MuJoCo 49.05 · rel 0.01 | — N/A | 49.05 ✓ | 49.05 ✓ | 4.476419e-13 |
| settled_limit | [0.498, 0.502] · inclusive interval | 0.5013219 ✓ | 0.5 ✓ | 0.5000061 ✓ | 0.001321912 |
| peak_limit | [0, 2] · inclusive interval | 1.328588 ✓ | 6.194689e-08 ✓ | 0.2838488 ✓ | 1.328587 |
| low_velocity_limit | [0, 0.315] · inclusive interval | 0.3267208 ✗ | 0.3 ✓ | — | 0.02672076 |
| high_velocity_limit | 3.15 · strict lower bound | 69.06216 ✓ | 76.28431 ✓ | — | 7.222148 |
| iteration_independence | Isaac [0, 0.5] · inclusive interval<br>Gazebo None · DART Dantzig is a direct solver<br>MuJoCo [0, 0.01962] · inclusive interval | 0.09807944 ✓ | — N/A | 0 ✓ | 0.09807944 |
| effort_source_0 | True · required | — | True ✓ | True ✓ | — |
| effort_source_1 | True · required | — | True ✓ | True ✓ | — |
| effort_source_2 | True · required | — | True ✓ | True ✓ | — |
| velocity_limit | None · MuJoCo has no joint velocity limit | — | — | — N/A | — |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-219-limits.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-219.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/A-219.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-219.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/A-219.md)

## A-189 · Gain units

SI read-back equals config within 10⁻⁶ relative. Load / deflection equals stiffness within 1%.

**Agreement** agrees — common measured behavior

Isaac stores angular gains per degree. The table shows SI values after one conversion. The Isaac benchmark was stage-only.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| revolute 800 · gain K · import | 800 · rel 0.0001 | 800 ✓ | — | — | — |
| revolute 800 · gain D · import | 40 · rel 0.0001 | 40 ✓ | — | — | — |
| revolute 800 · gain K | Isaac 800 · rel 0.0001<br>Gazebo 800 · rel 1e-06<br>MuJoCo 800 · rel 1e-06 | 800 ✓ | 800 ✓ | 800 ✓ | 4.04819e-06 |
| revolute 800 · gain D | Isaac 40 · rel 0.0001<br>Gazebo 40 · rel 1e-06<br>MuJoCo 40 · rel 1e-06 | 40 ✓ | 40 ✓ | 40 ✓ | 1.163628e-06 |
| revolute 180 · gain K · import | 180 · rel 0.0001 | 180 ✓ | — | — | — |
| revolute 180 · gain D · import | 90 · rel 0.0001 | 90 ✓ | — | — | — |
| revolute 180 · gain K | Isaac 180 · rel 0.0001<br>Gazebo 180 · rel 1e-06<br>MuJoCo 180 · rel 1e-06 | 180 ✓ | 180 ✓ | 180 ✓ | 5.008956e-06 |
| revolute 180 · gain D | Isaac 90 · rel 0.0001<br>Gazebo 90 · rel 1e-06<br>MuJoCo 90 · rel 1e-06 | 90 ✓ | 90 ✓ | 90 ✓ | 2.504478e-06 |
| prismatic 800 · gain K | Isaac 800 · rel 0.0001<br>Gazebo 800 · rel 1e-06 | 800 ✓ | 800 ✓ | — | 0 |
| effective_gain | None · Isaac benchmark was stage-only | — N/A | — | — | — |
| prismatic 800 · gain D | 40 · rel 1e-06 | — | 40 ✓ | — | — |
| prismatic 180 · gain K | 180 · rel 1e-06 | — | 180 ✓ | — | — |
| prismatic 180 · gain D | 90 · rel 1e-06 | — | 90 ✓ | — | — |
| effective_gain_0 | 800 · rel 0.01 | — | 800 ✓ | 800 ✓ | 1.136868e-13 |
| effective_gain_1 | 180 · rel 0.01 | — | 180 ✓ | 180 ✓ | 3.620962e-07 |
| effective_gain_2 | 800 · rel 0.01 | — | 800 ✓ | 800 ✓ | 1.705303e-12 |
| effective_gain_3 | 180 · rel 0.01 | — | 180 ✓ | 180 ✓ | 2.432585e-07 |
| bias_K_0 | 800 · rel 1e-06 | — | — | 800 ✓ | — |
| bias_K_1 | 180 · rel 1e-06 | — | — | 180 ✓ | — |
| slide 800 · gain K | 800 · rel 1e-06 | — | — | 800 ✓ | — |
| slide 800 · gain D | 40 · rel 1e-06 | — | — | 40 ✓ | — |
| bias_K_2 | 800 · rel 1e-06 | — | — | 800 ✓ | — |
| slide 180 · gain K | 180 · rel 1e-06 | — | — | 180 ✓ | — |
| slide 180 · gain D | 90 · rel 1e-06 | — | — | 90 ✓ | — |
| bias_K_3 | 180 · rel 1e-06 | — | — | 180 ✓ | — |
| range_0 | [-3.141593, -3.141593] · inclusive interval | — | — | -3.141593 ✓ | — |
| range_1 | [3.141593, 3.141593] · inclusive interval | — | — | 3.141593 ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-189-gain.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-189.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/A-189.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-189.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/A-189.md)

## B-215 · L2 pose tracking

Position <10⁻⁶ m, angle <10⁻⁴°, with contact on all shapes.

**Agreement** agrees — common measured behavior

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| teleport_leaf_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [6.101031e-08, 4.517745e-06, 16] ✓ | — | — | — |
| teleport_leaf_finite | True · finite | True ✓ | — | — | — |
| teleport_internal_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [1.276894e-07, 4.517745e-06, 18] ✓ | — | — | — |
| teleport_internal_finite | True · finite | True ✓ | — | — | — |
| teleport_base_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [2.403942e-07, 4.517745e-06, 40] ✓ | — | — | — |
| teleport_base_finite | True · finite | True ✓ | — | — | — |
| teleport_odd_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [4.610062e-07, 4.517745e-06, 25] ✓ | — | — | — |
| teleport_odd_finite | True · finite | True ✓ | — | — | — |
| velocity_leaf_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.408809e-10, 5.169769e-09, 5999] ✓ | [3.63486e-11, 7.81869e-08, 5959] ✓ | — |
| velocity_leaf_link_finite | True · finite | — | True ✓ | True ✓ | — |
| velocity_internal_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.40881e-10, 5.169767e-09, 5999] ✓ | [3.646921e-11, 6.329519e-08, 5979] ✓ | — |
| velocity_internal_link_finite | True · finite | — | True ✓ | True ✓ | — |
| velocity_base_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.408804e-10, 7.499909e-09, 5999] ✓ | [3.665831e-11, 5.822187e-09, 5959] ✓ | — |
| velocity_base_link_finite | True · finite | — | True ✓ | True ✓ | — |
| velocity_odd_shape_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.342608e-10, 9.326744e-09, 6000] ✓ | [3.701638e-11, 1.961018e-08, 5957] ✓ | — |
| velocity_odd_shape_finite | True · finite | — | True ✓ | True ✓ | — |
| teleport_leaf_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.831027e-15, 9.174122e-14, 195] ✓ | [0, 0, 190] ✓ | — |
| teleport_leaf_link_finite | True · finite | — | True ✓ | True ✓ | — |
| teleport_internal_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [1.986027e-15, 9.174122e-14, 277] ✓ | [0, 0, 265] ✓ | — |
| teleport_internal_link_finite | True · finite | — | True ✓ | True ✓ | — |
| teleport_base_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [2.701289e-15, 9.174122e-14, 559] ✓ | [0, 0, 557] ✓ | — |
| teleport_base_link_finite | True · finite | — | True ✓ | True ✓ | — |
| teleport_odd_shape_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | — | [5.402578e-15, 9.174122e-14, 299] ✓ | [0, 0, 298] ✓ | — |
| teleport_odd_shape_finite | True · finite | — | True ✓ | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-215-hold.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/B-215.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/B-215.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/B-215.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/B-215.md)

## B-218 · L2 carry speed

Sliding: critical speed = √(2μgL), lag = v²/(2μg), with L = 1.1 m. At μ ≥ w/h classify sliding versus tipping.

**Agreement** partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. B-218 pitch: no Isaac record because the pinned carry trace omits payload orientation.

At μ = 1 the payload reaches the tipping threshold. The pinned Isaac recording has no orientation or teleport control.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| critical_speed_mu_0.2 | 2.077595 · bracket within 10% | [1.8, 2.4] ✓ | [1.973715, 2.025655] ✓ | [1.921775, 1.973715] ✓ | — |
| slip_mu_0.2_v_0.6 | 0.09174312 · rel 0.1 | 0.08731968 ✓ | 0.09144327 ✓ | 0.09307056 ✓ | 0.005750876 |
| slip_mu_0.2_v_1.2 | 0.3669725 · rel 0.1 | 0.3609512 ✓ | 0.3663727 ✓ | 0.3716902 ✓ | 0.01073904 |
| slip_mu_0.2_v_1.8 | 0.8256881 · rel 0.1 | 0.8239892 ✓ | 0.8247882 ✓ | 0.8389313 ✓ | 0.01494213 |
| critical_speed_mu_0.5 | 3.284966 · bracket within 10% | [3, 3.6] ✓ | [3.038593, 3.120717] ✓ | [3.038593, 3.120717] ✓ | — |
| slip_mu_0.5_v_1.2 | 0.146789 · rel 0.1 | 0.1376059 ✓ | 0.1461895 ✓ | 0.1473432 ✓ | 0.009737263 |
| slip_mu_0.5_v_1.8 | 0.3302752 · rel 0.1 | 0.3176215 ✓ | 0.3293753 ✓ | 0.3322924 ✓ | 0.01467094 |
| slip_mu_0.5_v_2.4 | 0.587156 · rel 0.1 | 0.5723536 ✓ | 0.5859563 ✓ | 0.5913997 ✓ | 0.01904603 |
| slip_mu_0.5_v_3 | 0.9174312 · rel 0.1 | 0.9024356 ✓ | 0.9159314 ✓ | 0.9259024 ✓ | 0.02346686 |
| critical_speed_mu_1 | None · Coulomb law outside sliding regime | — N/A | — N/A | — N/A | — |
| regime_mu_1_v_0.18 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_0.6 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_1.2 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_1.8 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_2.4 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_3 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_3.6 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.5 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | tip ✓ | — |
| regime_mu_1_v_6 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| regime_mu_1_v_12 | Isaac None · pinned Isaac trace has no orientation<br>Gazebo slide or tip · pitch threshold 10°<br>MuJoCo slide or tip · pitch threshold 10° | — N/A | slide ✓ | slide ✓ | — |
| friction_monotonic | True · required | True ✓ | True ✓ | True ✓ | — |
| teleport_control | None · Isaac result contains no teleport lane | — N/A | — | — | — |
| bracket_width_mu_0.2 | 0.1038797 · at most 5% of critical speed | — | 0.05193987 ✓ | 0.05193987 ✓ | 0 |
| slip_mu_0.2_v_1.7659555 | 0.79475 · rel 0.1 | — | 0.793867 ✓ | 0.8076598 ✓ | 0.01379281 |
| slip_mu_0.2_v_1.8178954 | 0.8421875 · rel 0.1 | — | 0.8412787 ✓ | 0.8552879 ✓ | 0.01400918 |
| slip_mu_0.2_v_1.8698353 | 0.891 · rel 0.1 | — | 0.890065 ✓ | 0.9067582 ✓ | 0.01669321 |
| slip_mu_0.2_v_1.9217752 | 0.9411875 · rel 0.1 | — | 0.9402267 ✓ | 0.9570161 ✓ | 0.01678938 |
| slip_mu_0.2_v_1.973715 | 0.99275 · rel 0.1 | — | 0.9878448 ✓ | — | — |
| bracket_width_mu_0.5 | 0.1642483 · at most 5% of critical speed | — | 0.08212414 ✓ | 0.08212414 ✓ | 0 |
| slip_mu_0.5_v_2.7922209 | 0.79475 · rel 0.1 | — | 0.7933541 ✓ | 0.8016781 ✓ | 0.008324036 |
| slip_mu_0.5_v_2.874345 | 0.8421875 · rel 0.1 | — | 0.84075 ✓ | 0.8497421 ✓ | 0.008992099 |
| slip_mu_0.5_v_2.9564692 | 0.891 · rel 0.1 | — | 0.8895219 ✓ | 0.8990631 ✓ | 0.00954126 |
| slip_mu_0.5_v_3.0385933 | 0.9411875 · rel 0.1 | — | 0.9396684 ✓ | 0.9508996 ✓ | 0.0112312 |
| regime_mu_1_v_3.9487967 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.0649377 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.1810788 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.2972199 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.413361 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.529502 | slide or tip · pitch threshold 10° | — | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.6456431 | slide or tip · pitch threshold 10° | — | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.7617842 | slide or tip · pitch threshold 10° | — | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.8779253 | slide or tip · pitch threshold 10° | — | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.9940664 | slide or tip · pitch threshold 10° | — | slide ✓ | slide ✓ | — |
| regime_mu_1_v_5.1102074 | slide or tip · pitch threshold 10° | — | slide ✓ | slide ✓ | — |
| teleport_mu_0.2_v_0.6 | 0.05 · strict upper bound | — | 0 ✓ | 2.919259e-11 ✓ | 2.919259e-11 |
| teleport_mu_0.2_v_1.8 | 0.05 · strict upper bound | — | 0 ✓ | 2.300682e-12 ✓ | 2.300682e-12 |
| teleport_mu_0.5_v_0.6 | 0.05 · strict upper bound | — | 0 ✓ | 1.931901e-11 ✓ | 1.931901e-11 |
| teleport_mu_0.5_v_1.8 | 0.05 · strict upper bound | — | 0 ✓ | 2.128439e-12 ✓ | 2.128439e-12 |
| teleport_mu_1_v_0.6 | 0.05 · strict upper bound | — | 0 ✓ | 3.562161e-13 ✓ | 3.562161e-13 |
| teleport_mu_1_v_1.8 | 0.05 · strict upper bound | — | 0 ✓ | 3.955179e-14 ✓ | 3.955179e-14 |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-218-carry.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/B-218.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/B-218.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/B-218.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/B-218.md)

## B-220 · L2 push

Geometric push 1.2 ±0.02 m, peak speed 0.36–0.48 m/s, final height 0.15 ±0.005 m.

**Agreement** partial — velocity-bearing push meets the law. Static pose-only Bullet Featherstone at 1 ms agrees with Isaac and MuJoCo. DART and the 60 Hz Bullet trials differ. Hypothesis: timestep-dependent solver and contact handling.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| teleport_plate_error | 1e-06 · strict upper bound | 6.000596e-08 ✓ | 0 ✓ | 0 ✓ | 6.000596e-08 |
| teleport_contact_frames | 0 · strict lower bound | 182 ✓ | 1001 ✓ | 3034 ✓ | 2852 |
| teleport_cube_height | [0.145, 0.155] · inclusive interval | 0.1500006 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.767448e-05 |
| teleport_displacement | [1.18, 1.22] · inclusive interval | 1.193331 ✓ | — | — | — |
| teleport_peak_speed | [0.36, 0.48] · inclusive interval | 0.4000802 ✓ | — | — | — |
| velocity_plate_error | 1e-06 · strict upper bound | — | 4.049185e-10 ✓ | 4.518441e-10 ✓ | 4.69256e-11 |
| velocity_contact_frames | 0 · strict lower bound | — | 3001 ✓ | 1542 ✓ | 1459 |
| velocity_cube_height | [0.145, 0.155] · inclusive interval | — | 0.15 ✓ | 0.1499829 ✓ | 1.706267e-05 |
| velocity_displacement | [1.18, 1.22] · inclusive interval | — | 1.21611 ✓ | 1.215916 ✓ | 0.0001945265 |
| velocity_peak_speed | [0.36, 0.48] · inclusive interval | — | 0.4 ✓ | 0.4580709 ✓ | 0.05807091 |
| velocity_fixed_axes | Gazebo 1e-06 · strict upper bound<br>MuJoCo 0 · rel 0 | — | 3.825495e-12 ✓ | 0 ✓ | 3.825495e-12 |
| velocity_fixed_angle | 0.0001 · strict upper bound | — | 3.4349e-08 ✓ | — | — |
| teleport_fixed_axes | Gazebo 1e-06 · strict upper bound<br>MuJoCo 0 · rel 0 | — | 0 ✓ | 0 ✓ | 0 |
| teleport_fixed_angle | 0.0001 · strict upper bound | — | 0 ✓ | — | — |
| plate_lock_error | 1e-06 · strict upper bound | — | 3.825495e-12 ✓ | — | — |
| plate_angle_error | 0.0001 · strict upper bound | — | 3.4349e-08 ✓ | — | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-220-push.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/B-220.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/B-220.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/B-220.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/B-220.md)

### B-220 pose-only engine lanes

Isaac travels 1.193331 m. MuJoCo travels 1.206658 m. The supplementary agreement band is ±5% of Isaac travel. The main law verdict grades velocity-bearing push separately.

| Gazebo configuration | Step (ms) | Carrier | Gazebo travel (m) | Δ vs Isaac (m) | Δ vs MuJoCo (m) | Agreement band |
|---|---:|---|---:|---:|---:|---|
| bullet-featherstone-1ms | 1 | static | 1.180403 | -0.01292849 | -0.02625522 | PASS |
| bullet-featherstone-1ms | 1 | dynamic | 1.679249 | 0.4859173 | 0.4725906 | FAIL |
| bullet-featherstone-60hz | 16.66667 | static | 0.09031653 | -1.103015 | -1.116341 | FAIL |
| bullet-featherstone-60hz | 16.66667 | dynamic | 0.02193475 | -1.171396 | -1.184723 | FAIL |
| dart-60hz | 16.66667 | static | 1.651874e-05 | -1.193315 | -1.206641 | FAIL |
| dart-60hz | 16.66667 | dynamic | 1.495659e-05 | -1.193316 | -1.206643 | FAIL |
| dart-240hz | 4.166667 | static | 4.165856e-06 | -1.193327 | -1.206654 | FAIL |
| dart-240hz | 4.166667 | dynamic | 9.006057e-08 | -1.193331 | -1.206658 | FAIL |
| dart-1ms | 1 | static | 2.969904e-06 | -1.193328 | -1.206655 | FAIL |
| dart-1ms | 1 | dynamic | 2.586528e-06 | -1.193329 | -1.206655 | FAIL |
| dart-025ms | 0.25 | static | 2.722467e-06 | -1.193329 | -1.206655 | FAIL |
| dart-025ms | 0.25 | dynamic | 2.10418e-06 | -1.193329 | -1.206656 | FAIL |
| dart-fcl-dantzig | 1 | static | -0.0003241381 | -1.193655 | -1.206982 | FAIL |
| dart-fcl-dantzig | 1 | dynamic | 0.0001056238 | -1.193226 | -1.206552 | FAIL |
| dart-bullet-pgs | 1 | static | 0.0009235177 | -1.192408 | -1.205734 | FAIL |
| dart-bullet-pgs | 1 | dynamic | 0.0004139739 | -1.192917 | -1.206244 | FAIL |
| dart-ode-dantzig-surface | 1 | static | 2.969904e-06 | -1.193328 | -1.206655 | FAIL |
| dart-ode-dantzig-surface | 1 | dynamic | 2.586528e-06 | -1.193329 | -1.206655 | FAIL |
| dart-dart-pgs-surface | 1 | static | 5.431516e-06 | -1.193326 | -1.206653 | FAIL |
| dart-dart-pgs-surface | 1 | dynamic | 3.724818e-06 | -1.193328 | -1.206654 | FAIL |

| DART pose-only control | Contact-normal impulse magnitude (N·s) | Peak overlap (m) |
|---|---:|---:|
| teleport | 4.90703 | 0.1 |
| nonstatic_teleport | 4.907105 | 0.1 |

[Gazebo engine sweep JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/B-220-teleport.json)

## C-221 · L2 weld

Rigid tree and loop attachment, with spring give mg/k as a control.

**Agreement** partial — jointed carriage agrees. Isaac tree and spring controls are unavailable.

Isaac's static give is at its float32 read-back floor. Gazebo measures its fixed-link tree, detachable weld and compliant spring seam.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| stable_0 | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static_0 | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | — | — |
| loop_follow_0 | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | — | 1.192093e-07 |
| stable_1 | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static_1 | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | — | — |
| loop_follow_1 | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | — | 1.192093e-07 |
| stable_2 | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static_2 | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | — | — |
| loop_follow_2 | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | — | 1.192093e-07 |
| stable_3 | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static_3 | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | — | — |
| loop_follow_3 | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | — | 1.192093e-07 |
| loop_mass_independence_default | Isaac 1e-06 · strict upper bound<br>MuJoCo 2 · upper bound | 2.384186e-08 ✓ | — | 1.006876 ✓ | 1.006876 |
| tree | None · Articulation variant failed in the backend | — N/A | — | — | — |
| spring_control | None · No spring control recorded | — N/A | — | — | — |
| stable_4 | True · required | — | True ✓ | True ✓ | — |
| tree_static_4 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion_4 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow_4 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| stable_5 | True · required | — | True ✓ | True ✓ | — |
| tree_static_5 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion_5 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow_5 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| stable_6 | True · required | — | True ✓ | True ✓ | — |
| tree_static_6 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion_6 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow_6 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| stable_7 | True · required | — | True ✓ | True ✓ | — |
| tree_static_7 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion_7 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow_7 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| stable_8 | True · required | — | True ✓ | True ✓ | — |
| spring_8 | 0.000981 · rel 0.05 | — | 0.0009807643 ✓ | — | — |
| stable_9 | True · required | — | True ✓ | True ✓ | — |
| spring_9 | 0.00981 · rel 0.05 | — | 0.009809209 ✓ | — | — |
| stable_10 | True · required | — | True ✓ | True ✓ | — |
| spring_10 | 0.0981 · rel 0.05 | — | 0.09809718 ✓ | — | — |
| stable_11 | True · required | — | True ✓ | True ✓ | — |
| loop_static_11 | 0.001 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 0.0003682573 ✓ | — |
| loop_follow_11 | [0.999, 1.001] · inclusive interval | — | 1 ✓ | 1 ✓ | 1.311771e-09 |
| stable_12 | True · required | — | True ✓ | True ✓ | — |
| loop_static_12 | 0.001 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 0.0003697498 ✓ | — |
| loop_follow_12 | [0.999, 1.001] · inclusive interval | — | 1 ✓ | 1.000001 ✓ | 1.267998e-06 |
| stable_13 | True · required | — | True ✓ | True ✓ | — |
| loop_static_13 | 0.001 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 0.0003679867 ✓ | — |
| loop_follow_13 | [0.999, 1.001] · inclusive interval | — | 1 ✓ | 1 ✓ | 1.291921e-07 |
| stable_14 | True · required | — | True ✓ | True ✓ | — |
| loop_static_14 | 0.001 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | 0.000368011 ✓ | — |
| loop_follow_14 | [0.999, 1.001] · inclusive interval | — | 1 ✓ | 1 ✓ | 1.323611e-08 |
| stable_15 | True · required | — | True ✓ | True ✓ | — |
| tree_static_15 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_motion_15 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_follow_15 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | — | — |
| stable_16 | True · required | — | True ✓ | True ✓ | — |
| tree_static_16 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_motion_16 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_follow_16 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | — | — |
| stable_17 | True · required | — | True ✓ | True ✓ | — |
| tree_static_17 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_motion_17 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_follow_17 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | — | — |
| stable_18 | True · required | — | True ✓ | True ✓ | — |
| tree_static_18 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_motion_18 | 1e-06 · strict upper bound | — | < 1e-6 m (readback floor) ✓ | — | — |
| tree_follow_18 | [0.9999, 1.0001] · inclusive interval | — | 1 ✓ | — | — |
| stable_19 | True · required | — | True ✓ | True ✓ | — |
| spring_19 | 0.000981 · rel 0.05 | — | 0.0009807643 ✓ | — | — |
| stable_20 | True · required | — | True ✓ | True ✓ | — |
| spring_20 | 0.00981 · rel 0.05 | — | 0.009809209 ✓ | — | — |
| stable_21 | True · required | — | True ✓ | True ✓ | — |
| spring_21 | 0.0981 · rel 0.05 | — | 0.09809718 ✓ | — | — |
| loop_mass_independence_impulse | 1e-06 · strict upper bound | — | 0 ✓ | — | — |
| loop_mass_independence_ramp | 1e-06 · strict upper bound | — | 0 ✓ | — | — |
| spring_monotonic_impulse | True · required | — | True ✓ | — | — |
| spring_monotonic_ramp | True · required | — | True ✓ | — | — |
| tree_static_0 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_motion_0 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_follow_0 | [0.9999, 1.0001] · inclusive interval | — | — | 1 ✓ | — |
| tree_static_1 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_motion_1 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_follow_1 | [0.9999, 1.0001] · inclusive interval | — | — | 1 ✓ | — |
| tree_static_2 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_motion_2 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_follow_2 | [0.9999, 1.0001] · inclusive interval | — | — | 1 ✓ | — |
| tree_static_3 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_motion_3 | 1e-06 · strict upper bound | — | — | 1.110223e-16 ✓ | — |
| tree_follow_3 | [0.9999, 1.0001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_8 | 0.001 · strict upper bound | — | — | 0.0003697498 ✓ | — |
| loop_follow_8 | [0.999, 1.001] · inclusive interval | — | — | 1.000001 ✓ | — |
| loop_static_9 | 0.001 · strict upper bound | — | — | 0.0003679867 ✓ | — |
| loop_follow_9 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_10 | 0.001 · strict upper bound | — | — | 0.000368011 ✓ | — |
| loop_follow_10 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_15 | 0.001 · strict upper bound | — | — | 0.0003682573 ✓ | — |
| loop_follow_15 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_16 | 0.001 · strict upper bound | — | — | 4.052512e-07 ✓ | — |
| loop_follow_16 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_17 | 0.001 · strict upper bound | — | — | 4.007875e-07 ✓ | — |
| loop_follow_17 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_18 | 0.001 · strict upper bound | — | — | 4.003768e-07 ✓ | — |
| loop_follow_18 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_19 | 0.001 · strict upper bound | — | — | 4.006924e-07 ✓ | — |
| loop_follow_19 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_20 | 0.001 · strict upper bound | — | — | 4.052512e-07 ✓ | — |
| loop_follow_20 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| loop_static_21 | 0.001 · strict upper bound | — | — | 4.007875e-07 ✓ | — |
| loop_follow_21 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| stable_22 | True · required | — | — | True ✓ | — |
| loop_static_22 | 0.001 · strict upper bound | — | — | 4.003768e-07 ✓ | — |
| loop_follow_22 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| stable_23 | True · required | — | — | True ✓ | — |
| loop_static_23 | 0.001 · strict upper bound | — | — | 4.006924e-07 ✓ | — |
| loop_follow_23 | [0.999, 1.001] · inclusive interval | — | — | 1 ✓ | — |
| stable_24 | True · required | — | — | True ✓ | — |
| spring_24 | 0.000981 · rel 0.05 | — | — | 0.000981 ✓ | — |
| stable_25 | True · required | — | — | True ✓ | — |
| spring_25 | 0.00981 · rel 0.05 | — | — | 0.00981 ✓ | — |
| stable_26 | True · required | — | — | True ✓ | — |
| spring_26 | 0.0981 · rel 0.05 | — | — | 0.09809093 ✓ | — |
| stable_27 | True · required | — | — | True ✓ | — |
| spring_27 | 0.000981 · rel 0.05 | — | — | 0.000981 ✓ | — |
| stable_28 | True · required | — | — | True ✓ | — |
| spring_28 | 0.00981 · rel 0.05 | — | — | 0.00981 ✓ | — |
| stable_29 | True · required | — | — | True ✓ | — |
| spring_29 | 0.0981 · rel 0.05 | — | — | 0.09809093 ✓ | — |
| loop_mass_independence_default_ramp | 2 · upper bound | — | — | 1.006876 ✓ | — |
| loop_mass_independence_stiff | 1e-06 · strict upper bound | — | — | 4.05078e-07 ✓ | — |
| loop_mass_independence_stiff_ramp | 1e-06 · strict upper bound | — | — | 4.05078e-07 ✓ | — |
| spring_monotonic_default | True · required | — | — | True ✓ | — |
| spring_monotonic_default_ramp | True · required | — | — | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-seam.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/C-221.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/C-221.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/C-221.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/C-221.md)

## C-229 · L2 base and arm

Jointed arm follows and matches the driven-pendulum ODE. The unjointed arm stays.

**Agreement** partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained.

Isaac's absolute joint-angle peaks are unexplained. The 6.0.1 unjointed trace provides the hierarchy reference.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| follow_0 | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 4.768372e-07 |
| ride_0 | 1e-05 · strict upper bound | 7.292039e-07 ✓ | 7.989588e-07 ✓ | 0 ✓ | 7.989588e-07 |
| residual_0 | 0.0001 · strict upper bound | 2.060003e-06 ✓ | 9.552226e-23 ✓ | 5.255572e-26 ✓ | 2.060003e-06 |
| stable_0 | True · required | True ✓ | True ✓ | True ✓ | — |
| peak_0 | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.001587541 · rel 0.1<br>MuJoCo 0.001587541 · rel 0.1 | — N/A | 0.001587539 ✓ | 0.001587544 ✓ | 5.453641e-09 |
| follow_1 | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 3.814697e-07 |
| ride_1 | 1e-05 · strict upper bound | 1.432436e-06 ✓ | 7.929789e-07 ✓ | 0 ✓ | 1.432436e-06 |
| residual_1 | 0.0001 · strict upper bound | 4.769853e-06 ✓ | 2.388041e-22 ✓ | 1.357221e-25 ✓ | 4.769853e-06 |
| stable_1 | True · required | True ✓ | True ✓ | True ✓ | — |
| peak_1 | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.003968852 · rel 0.1<br>MuJoCo 0.003968852 · rel 0.1 | — N/A | 0.003968821 ✓ | 0.003968835 ✓ | 1.36522e-08 |
| follow_2 | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1.000001 ✓ | 1 ✓ | 5.037699e-07 |
| ride_2 | 1e-05 · strict upper bound | 7.884736e-07 ✓ | 7.656703e-07 ✓ | 0 ✓ | 7.884736e-07 |
| residual_2 | 0.0001 · strict upper bound | 6.162441e-07 ✓ | 3.236986e-57 ✓ | 1.012059e-68 ✓ | 6.162441e-07 |
| stable_2 | True · required | True ✓ | True ✓ | True ✓ | — |
| peak_2 | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.0001598745 · rel 0.1<br>MuJoCo 0.0001598745 · rel 0.1 | — N/A | 0.0001598745 ✓ | 0.0001599499 ✓ | 7.532863e-08 |
| follow_3 | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 3.814697e-07 |
| ride_3 | 1e-05 · strict upper bound | 1.819067e-06 ✓ | 7.924921e-07 ✓ | 0 ✓ | 1.819067e-06 |
| residual_3 | 0.0001 · strict upper bound | 2.198674e-06 ✓ | 8.092465e-57 ✓ | 2.528695e-68 ✓ | 2.198674e-06 |
| stable_3 | True · required | True ✓ | True ✓ | True ✓ | — |
| peak_3 | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.0003996863 · rel 0.1<br>MuJoCo 0.0003996863 · rel 0.1 | — N/A | 0.0003996863 ✓ | 0.0003998746 ✓ | 1.883222e-07 |
| acceleration_ratio_0 | [2.4, 2.6] · inclusive interval | 2.499714 ✓ | 2.499984 ✓ | 2.499984 ✓ | 0.0002690894 |
| acceleration_ratio_1 | [2.4, 2.6] · inclusive interval | 2.499962 ✓ | 2.5 ✓ | 2.5 ✓ | 3.739523e-05 |
| independent_follow | 0.01 · strict upper bound | 7.754818e-25 ✓ | 0 ✓ | 0 ✓ | 7.754818e-25 |
| nested_freejoint_rejected | True · required | — | — | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-229-basecarry.json) · [isaac hierarchy JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-basecarry.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/C-229.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/C-229.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/C-229.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/C-229.md)

## D1 · L2.5 push

Following lag 2v√(m/k), contact back-off F/k, cube travel 1.2 m.

**Agreement** partial — all push the cube and Isaac low-gain following lag differs. D1 steady contact window: no Isaac record because the pinned trace provides maxima without the matched free-control and steady contact samples needed to isolate back-off.

Isaac’s low-gain lag differs and its maxima cannot establish the steady contact increment.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| control_lag_0 | 8 · rel 0.03 | 3.887446 ✗ | 8 ✓ | 8 ✓ | 4.112554 |
| cube_travel_0 | [1.18, 1.22] · inclusive interval | 1.207127 ✓ | 1.208346 ✓ | 1.209037 ✓ | 0.001909823 |
| cube_height_0 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707844e-05 |
| backoff_0 | Isaac None · No steady-window contact back-off<br>Gazebo [0.416925, 0.564075] · inclusive interval<br>MuJoCo [0.423725, 0.573275] · inclusive interval | — N/A | 0.4904934 ✓ | 0.5456279 ✓ | 0.05513446 |
| control_lag_1 | Isaac 2.529822 · rel 0.03<br>Gazebo 0.08 · strict upper bound<br>MuJoCo 2.529822 · rel 0.03 | 2.397858 ✗ | 1.391266e-12 ✓ | 2.529822 ✓ | 2.529822 |
| cube_travel_1 | [1.18, 1.22] · inclusive interval | 1.200133 ✓ | 1.21562 ✓ | 1.214115 ✓ | 0.01548667 |
| cube_height_1 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707844e-05 |
| backoff_1 | Isaac None · No steady-window contact back-off<br>Gazebo [0.416925, 0.564075] · inclusive interval<br>MuJoCo [0.0423725, 0.0573275] · inclusive interval | — N/A | 0.4904751 ✓ | 0.05309409 ✓ | 0.437381 |
| control_lag_2 | Isaac 0.8 · rel 0.03<br>Gazebo 2.529822 · rel 0.03<br>MuJoCo 0.8 · rel 0.03 | 0.7999196 ✓ | 2.529817 ✓ | 0.8 ✓ | 1.729897 |
| cube_travel_2 | [1.18, 1.22] · inclusive interval | 1.199998 ✓ | 1.213781 ✓ | 1.2151 ✓ | 0.01510194 |
| cube_height_2 | [0.145, 0.155] · inclusive interval | 0.1499999 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707149e-05 |
| backoff_2 | Isaac None · No steady-window contact back-off<br>Gazebo [0.0416925, 0.0564075] · inclusive interval<br>MuJoCo [0.00423725, 0.00573275] · inclusive interval | — N/A | 0.04904826 ✓ | 0.005245314 ✓ | 0.04380294 |
| control_lag_3 | Isaac 0.2529822 · rel 0.03<br>Gazebo 0.02529822 · strict upper bound<br>MuJoCo 0.2529822 · rel 0.03 | 0.2531401 ✓ | 5.569037e-06 ✓ | 0.2529822 ✓ | 0.2531346 |
| cube_travel_3 | [1.18, 1.22] · inclusive interval | 1.2004 ✓ | 1.216242 ✓ | 1.217293 ✓ | 0.01689328 |
| cube_height_3 | [0.145, 0.155] · inclusive interval | 0.1499996 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707148e-05 |
| backoff_3 | Isaac None · No steady-window contact back-off<br>Gazebo [0.0416925, 0.0564075] · inclusive interval<br>MuJoCo [0.0002985, 0.0006985] · inclusive interval | — N/A | 0.04904826 ✓ | 0.0006074156 ✓ | 0.04844085 |
| stable_0 | True · required | — | True ✓ | True ✓ | — |
| stable_1 | True · required | — | True ✓ | True ✓ | — |
| stable_2 | True · required | — | True ✓ | True ✓ | — |
| stable_3 | True · required | — | True ✓ | True ✓ | — |
| stable_4 | True · required | — | True ✓ | True ✓ | — |
| control_lag_4 | Gazebo 0.8 · rel 0.03<br>MuJoCo 0.08 · strict upper bound | — | 0.8 ✓ | 1.280377e-12 ✓ | 0.8 |
| cube_travel_4 | [1.18, 1.22] · inclusive interval | — | 1.215525 ✓ | 1.215706 ✓ | 0.0001813939 |
| cube_height_4 | [0.145, 0.155] · inclusive interval | — | 0.15 ✓ | 0.1499829 ✓ | 1.707238e-05 |
| backoff_4 | Gazebo [0.00416925, 0.00564075] · inclusive interval<br>MuJoCo [0.423725, 0.573275] · inclusive interval | — | 0.004904835 ✓ | 0.5456358 ✓ | 0.5407309 |
| stable_5 | True · required | — | True ✓ | True ✓ | — |
| control_lag_5 | Gazebo 0.008 · strict upper bound<br>MuJoCo 0.02529822 · strict upper bound | — | 1.435607e-12 ✓ | 1.871017e-12 ✓ | 4.3541e-13 |
| cube_travel_5 | [1.18, 1.22] · inclusive interval | — | 1.216285 ✓ | 1.216102 ✓ | 0.0001826713 |
| cube_height_5 | [0.145, 0.155] · inclusive interval | — | 0.15 ✓ | 0.1499829 ✓ | 1.707238e-05 |
| backoff_5 | Gazebo [0.00416925, 0.00564075] · inclusive interval<br>MuJoCo [0.0423725, 0.0573275] · inclusive interval | — | 0.004904835 ✓ | 0.05309185 ✓ | 0.04818701 |
| stable_6 | True · required | — | True ✓ | True ✓ | — |
| control_lag_6 | Gazebo 0.2529822 · rel 0.03<br>MuJoCo 0.008 · strict upper bound | — | 0.2529822 ✓ | 1.363906e-12 ✓ | 0.2529822 |
| cube_travel_6 | [1.18, 1.22] · inclusive interval | — | 1.216058 ✓ | 1.215342 ✓ | 0.0007161743 |
| cube_height_6 | [0.145, 0.155] · inclusive interval | — | 0.15 ✓ | 0.1499829 ✓ | 1.707247e-05 |
| backoff_6 | Gazebo [0.0002905, 0.0006905] · inclusive interval<br>MuJoCo [0.00423725, 0.00573275] · inclusive interval | — | 0.0004904838 ✓ | 0.005242429 ✓ | 0.004751945 |
| stable_7 | True · required | — | True ✓ | True ✓ | — |
| control_lag_7 | 0.002529822 · strict upper bound | — | 1.708195e-13 ✓ | 1.696464e-12 ✓ | 1.525645e-12 |
| cube_travel_7 | [1.18, 1.22] · inclusive interval | — | 1.216311 ✓ | 1.217547 ✓ | 0.001235755 |
| cube_height_7 | [0.145, 0.155] · inclusive interval | — | 0.15 ✓ | 0.1499829 ✓ | 1.707245e-05 |
| backoff_7 | Gazebo [0.0002905, 0.0006905] · inclusive interval<br>MuJoCo [0.0002985, 0.0006985] · inclusive interval | — | 0.0004904838 ✓ | 0.0006073647 ✓ | 0.0001168809 |
| slope_noFF | [-1.1, -0.9] · inclusive interval | — | -1.000002 ✓ | -0.9865506 ✓ | 0.01345184 |
| slope_FF | [-1.1, -0.9] · inclusive interval | — | -0.9999976 ✓ | -0.9865855 ✓ | 0.0134121 |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D1-l25-push.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/D1.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/D1.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/D1.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/D1.md)

## D2 · L2.5 delivery

Payload lag <1 mm. Carrier follows the loaded ODE.

**Agreement** differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain.

Isaac’s fine-step control reduces payload lag at 1e5 and 1e6 N/m, while lag grows at 1e7 N/m. Fine-step evidence.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| payload_lag_0 | 1 · strict upper bound | 0.02711036 ✓ | 0.0001136173 ✓ | 2.031264e-09 ✓ | 0.02711036 |
| riding_0 | 0.45 · strict lower bound | 0.8000018 ✓ | 0.8 ✓ | 0.7999999 ✓ | 1.92515e-06 |
| settle_0 | 0.001 · strict upper bound | 0.002761682 ✗ | 7.993606e-12 ✓ | 1.687539e-10 ✓ | 0.002761682 |
| carrier_0 | Isaac None · ODE reference was not measured<br>Gazebo 37.42783 · rel 0.1<br>MuJoCo 37.42343 · rel 0.1 | — N/A | 37.42053 ✓ | 37.43512 ✓ | 0.01459506 |
| payload_lag_1 | 1 · strict upper bound | 153.8777 ✗ | 0.0001375451 ✓ | 5.096013e-08 ✓ | 153.8777 |
| riding_1 | 0.45 · strict lower bound | 0.8000068 ✓ | 0.8 ✓ | 0.7999999 ✓ | 6.93194e-06 |
| settle_1 | 0.001 · strict upper bound | 0.001629194 ✗ | 7.993606e-12 ✓ | 1.776357e-12 ✓ | 0.001629194 |
| carrier_1 | Isaac None · ODE reference was not measured<br>Gazebo 0.1629633 · rel 0.1<br>MuJoCo 11.85115 · rel 0.1 | — N/A | 0.1528732 ✓ | 11.85204 ✓ | 11.69917 |
| payload_lag_2 | 1 · strict upper bound | 203.5892 ✗ | 0.0005487696 ✓ | 4.493383e-08 ✓ | 203.5892 |
| riding_2 | 0.45 · strict lower bound | 0.8000069 ✓ | 0.8 ✓ | 0.7999999 ✓ | 7.051149e-06 |
| settle_2 | 0.001 · strict upper bound | 0.0006278356 ✓ | 7.993606e-12 ✓ | 7.105427e-12 ✓ | 0.0006278356 |
| carrier_2 | Isaac None · ODE reference was not measured<br>Gazebo 11.85136 · rel 0.1<br>MuJoCo 3.749234 · rel 0.1 | — N/A | 11.85059 ✓ | 3.74935 ✓ | 8.101243 |
| payload_lag_3 | 1 · strict upper bound | 198.1573 ✗ | 0.0002222961 ✓ | 5.159784e-08 ✓ | 198.1573 |
| riding_3 | 0.45 · strict lower bound | 0.8000018 ✓ | 0.8 ✓ | 0.7999999 ✓ | 1.92515e-06 |
| settle_3 | 0.001 · strict upper bound | 0.0002503395 ✓ | 7.993606e-12 ✓ | 7.993606e-12 ✓ | 0.0002503395 |
| carrier_3 | Isaac None · ODE reference was not measured<br>Gazebo 0.01629633 · rel 0.1<br>MuJoCo 1.185778 · rel 0.1 | — N/A | 0.01528729 ✓ | 1.185789 ✓ | 1.170502 |
| monotonic_noFF | True · required | True ✓ | True ✓ | True ✓ | — |
| payload_lag_4 | 1 · strict upper bound | — | 0.0002887719 ✓ | 1.706191e-09 ✓ | 0.0002887702 |
| riding_4 | 0.45 · strict lower bound | — | 0.8 ✓ | 0.7999999 ✓ | 1.249917e-07 |
| settle_4 | 0.001 · strict upper bound | — | 6.217249e-12 ✓ | 2.069456e-10 ✓ | 2.007283e-10 |
| carrier_4 | Gazebo 3.749278 · rel 0.1<br>MuJoCo 0.1629633 · rel 0.1 | — | 3.749205 ✓ | 0.1568501 ✓ | 3.592355 |
| payload_lag_5 | 1 · strict upper bound | — | 0.0002179384 ✓ | 1.815987e-07 ✓ | 0.0002177568 |
| riding_5 | 0.45 · strict lower bound | — | 0.8 ✓ | 0.7999999 ✓ | 1.249917e-07 |
| settle_5 | 0.001 · strict upper bound | — | 0 ✓ | 8.881784e-13 ✓ | 8.881784e-13 |
| carrier_5 | Gazebo 0.001629633 · rel 0.1<br>MuJoCo 0.01629633 · rel 0.1 | — | 0.001528732 ✓ | 0.01580201 ✓ | 0.01427328 |
| payload_lag_6 | 1 · strict upper bound | — | 0.0002292843 ✓ | 4.511413e-08 ✓ | 0.0002292392 |
| riding_6 | 0.45 · strict lower bound | — | 0.8 ✓ | 0.7999999 ✓ | 1.250799e-07 |
| settle_6 | 0.001 · strict upper bound | — | 0 ✓ | 7.105427e-12 ✓ | 7.105427e-12 |
| carrier_6 | Gazebo 1.185783 · rel 0.1<br>MuJoCo 0.001629633 · rel 0.1 | — | 1.185775 ✓ | 0.001659228 ✓ | 1.184115 |
| payload_lag_7 | 1 · strict upper bound | — | 7.928689e-05 ✓ | 5.173195e-08 ✓ | 7.923516e-05 |
| riding_7 | 0.45 · strict lower bound | — | 0.8 ✓ | 0.7999999 ✓ | 1.250799e-07 |
| settle_7 | 0.001 · strict upper bound | — | 7.993606e-12 ✓ | 7.993606e-12 ✓ | 0 |
| carrier_7 | 0.0001629633 · rel 0.1 | — | 0.0001528726 ✓ | 0.0001783377 ✓ | 2.546502e-05 |
| monotonic_FF | True · required | — | True ✓ | True ✓ | — |
| stable_0 | True · required | — | — | True ✓ | — |
| stable_1 | True · required | — | — | True ✓ | — |
| stable_2 | True · required | — | — | True ✓ | — |
| stable_3 | True · required | — | — | True ✓ | — |
| stable_4 | True · required | — | — | True ✓ | — |
| stable_5 | True · required | — | — | True ✓ | — |
| stable_6 | True · required | — | — | True ✓ | — |
| stable_7 | True · required | — | — | True ✓ | — |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D2-l25-carry.json) · [isaac fine-step JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-dynamic-carry-finedt.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/D2.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/D2.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/D2.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/D2.md)

## D1-viz · D1 visualization

Frame statistics, steady following lag and visible reference gap.

**Agreement** partial — moving plate and command marker agree visually. Isaac pixel-gap evidence is unavailable.

The Isaac source is a 6.0.1 render trace. Compare command, plate, cube and image luminance at the recorded ticks.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| gap | None · Historical Isaac trace has no calibrated pixel edges | — N/A | — | — | — |
| frame_checks | None · Historical Isaac trace has no full image statistics | — N/A | — | — | — |
| contact_lag | None · Historical Isaac trace has no synchronized contact measurement | — N/A | — | — | — |
| sample_time_0 | Isaac 1 · rel 1e-08<br>Gazebo 0.009 · rel 1e-08<br>MuJoCo 0 · rel 1e-08 | 1 ✓ | 0.009 ✓ | 0 ✓ | 1 |
| sample_time_1 | Isaac 1.233333 · rel 1e-08<br>Gazebo 0.153 · rel 1e-08<br>MuJoCo 0.161 · rel 1e-08 | 1.233333 ✓ | 0.153 ✓ | 0.161 ✓ | 1.080333 |
| sample_time_2 | Isaac 1.45 · rel 1e-08<br>Gazebo 0.329 · rel 1e-08<br>MuJoCo 0.321 · rel 1e-08 | 1.45 ✓ | 0.329 ✓ | 0.321 ✓ | 1.129 |
| sample_time_3 | Isaac 1.683333 · rel 1e-08<br>Gazebo 0.489 · rel 1e-08<br>MuJoCo 0.482 · rel 1e-08 | 1.683333 ✓ | 0.489 ✓ | 0.482 ✓ | 1.201333 |
| lag_3 | 8 · rel 0.03 | 4.977934 ✗ | — | — | — |
| sample_time_4 | Isaac 1.9 · rel 1e-08<br>Gazebo 0.649 · rel 1e-08<br>MuJoCo 0.643 · rel 1e-08 | 1.9 ✓ | 0.649 ✓ | 0.643 ✓ | 1.257 |
| lag_4 | 8 · rel 0.03 | 4.977927 ✗ | 8 ✓ | 8 ✓ | 3.022073 |
| sample_time_5 | Isaac 2.133333 · rel 1e-08<br>Gazebo 0.809 · rel 1e-08<br>MuJoCo 0.803 · rel 1e-08 | 2.133333 ✓ | 0.809 ✓ | 0.803 ✓ | 1.330333 |
| lag_5 | 8 · rel 0.03 | 4.977927 ✗ | 8 ✓ | 8 ✓ | 3.022073 |
| sample_time_6 | Isaac 2.35 · rel 1e-08<br>Gazebo 0.969 · rel 1e-08<br>MuJoCo 0.964 · rel 1e-08 | 2.35 ✓ | 0.969 ✓ | 0.964 ✓ | 1.386 |
| lag_6 | 8 · rel 0.03 | 4.978158 ✗ | 8 ✓ | 8 ✓ | 3.021842 |
| sample_time_7 | Isaac 2.583333 · rel 1e-08<br>Gazebo 1.129 · rel 1e-08<br>MuJoCo 1.125 · rel 1e-08 | 2.583333 ✓ | 1.129 ✓ | 1.125 ✓ | 1.458333 |
| lag_7 | 8 · rel 0.03 | 4.978247 ✗ | 8 ✓ | 8 ✓ | 3.021753 |
| sample_time_8 | Isaac 2.8 · rel 1e-08<br>Gazebo 1.289 · rel 1e-08<br>MuJoCo 1.285 · rel 1e-08 | 2.8 ✓ | 1.289 ✓ | 1.285 ✓ | 1.515 |
| lag_8 | 8 · rel 0.03 | 4.978211 ✗ | 8 ✓ | 8 ✓ | 3.021789 |
| sample_time_9 | Isaac 3.033333 · rel 1e-08<br>Gazebo 1.449 · rel 1e-08<br>MuJoCo 1.446 · rel 1e-08 | 3.033333 ✓ | 1.449 ✓ | 1.446 ✓ | 1.587333 |
| sample_time_10 | Isaac 3.25 · rel 1e-08<br>Gazebo 1.609 · rel 1e-08<br>MuJoCo 1.606 · rel 1e-08 | 3.25 ✓ | 1.609 ✓ | 1.606 ✓ | 1.644 |
| sample_time_11 | Isaac 3.483333 · rel 1e-08<br>Gazebo 1.769 · rel 1e-08<br>MuJoCo 1.767 · rel 1e-08 | 3.483333 ✓ | 1.769 ✓ | 1.767 ✓ | 1.716333 |
| sample_time_12 | Isaac 3.7 · rel 1e-08<br>Gazebo 1.929 · rel 1e-08<br>MuJoCo 1.928 · rel 1e-08 | 3.7 ✓ | 1.929 ✓ | 1.928 ✓ | 1.772 |
| sample_time_13 | Isaac 3.933333 · rel 1e-08<br>Gazebo 2.089 · rel 1e-08<br>MuJoCo 2.088 · rel 1e-08 | 3.933333 ✓ | 2.089 ✓ | 2.088 ✓ | 1.845333 |
| sample_time_14 | Isaac 4.15 · rel 1e-08<br>Gazebo 2.249 · rel 1e-08<br>MuJoCo 2.249 · rel 1e-08 | 4.15 ✓ | 2.249 ✓ | 2.249 ✓ | 1.901 |
| sample_time_15 | Isaac 4.383333 · rel 1e-08<br>Gazebo 2.409 · rel 1e-08<br>MuJoCo 2.41 · rel 1e-08 | 4.383333 ✓ | 2.409 ✓ | 2.41 ✓ | 1.974333 |
| sample_time_16 | Isaac 4.6 · rel 1e-08<br>Gazebo 2.569 · rel 1e-08<br>MuJoCo 2.57 · rel 1e-08 | 4.6 ✓ | 2.569 ✓ | 2.57 ✓ | 2.031 |
| sample_time_17 | Isaac 4.833333 · rel 1e-08<br>Gazebo 2.729 · rel 1e-08<br>MuJoCo 2.731 · rel 1e-08 | 4.833333 ✓ | 2.729 ✓ | 2.731 ✓ | 2.104333 |
| sample_time_18 | Isaac 5.05 · rel 1e-08<br>Gazebo 2.889 · rel 1e-08<br>MuJoCo 2.892 · rel 1e-08 | 5.05 ✓ | 2.889 ✓ | 2.892 ✓ | 2.161 |
| sample_time_19 | Isaac 5.283333 · rel 1e-08<br>Gazebo 3.049 · rel 1e-08<br>MuJoCo 3.052 · rel 1e-08 | 5.283333 ✓ | 3.049 ✓ | 3.052 ✓ | 2.234333 |
| sample_time_20 | Isaac 5.5 · rel 1e-08<br>Gazebo 3.209 · rel 1e-08<br>MuJoCo 3.213 · rel 1e-08 | 5.5 ✓ | 3.209 ✓ | 3.213 ✓ | 2.291 |
| sample_time_21 | Isaac 5.733333 · rel 1e-08<br>Gazebo 3.369 · rel 1e-08<br>MuJoCo 3.374 · rel 1e-08 | 5.733333 ✓ | 3.369 ✓ | 3.374 ✓ | 2.364333 |
| sample_time_22 | Isaac 5.95 · rel 1e-08<br>Gazebo 3.529 · rel 1e-08<br>MuJoCo 3.534 · rel 1e-08 | 5.95 ✓ | 3.529 ✓ | 3.534 ✓ | 2.421 |
| sample_time_23 | Isaac 6.183333 · rel 1e-08<br>Gazebo 3.689 · rel 1e-08<br>MuJoCo 3.695 · rel 1e-08 | 6.183333 ✓ | 3.689 ✓ | 3.695 ✓ | 2.494333 |
| sample_time_24 | Isaac 6.4 · rel 1e-08<br>Gazebo 3.849 · rel 1e-08<br>MuJoCo 3.855 · rel 1e-08 | 6.4 ✓ | 3.849 ✓ | 3.855 ✓ | 2.551 |
| sample_time_25 | Isaac 6.633333 · rel 1e-08<br>Gazebo 4.009 · rel 1e-08<br>MuJoCo 4.016 · rel 1e-08 | 6.633333 ✓ | 4.009 ✓ | 4.016 ✓ | 2.624333 |
| sample_time_26 | Isaac 6.85 · rel 1e-08<br>Gazebo 4.169 · rel 1e-08<br>MuJoCo 4.177 · rel 1e-08 | 6.85 ✓ | 4.169 ✓ | 4.177 ✓ | 2.681 |
| sample_time_27 | Isaac 7.083333 · rel 1e-08<br>Gazebo 4.345 · rel 1e-08<br>MuJoCo 4.337 · rel 1e-08 | 7.083333 ✓ | 4.345 ✓ | 4.337 ✓ | 2.746333 |
| sample_time_28 | Isaac 7.3 · rel 1e-08<br>Gazebo 4.505 · rel 1e-08<br>MuJoCo 4.498 · rel 1e-08 | 7.3 ✓ | 4.505 ✓ | 4.498 ✓ | 2.802 |
| sample_time_29 | Isaac 7.533333 · rel 1e-08<br>Gazebo 4.665 · rel 1e-08<br>MuJoCo 4.659 · rel 1e-08 | 7.533333 ✓ | 4.665 ✓ | 4.659 ✓ | 2.874333 |
| sample_time_30 | Isaac 7.75 · rel 1e-08<br>Gazebo 4.825 · rel 1e-08<br>MuJoCo 4.819 · rel 1e-08 | 7.75 ✓ | 4.825 ✓ | 4.819 ✓ | 2.931 |
| sample_time_31 | Isaac 7.983333 · rel 1e-08<br>Gazebo 4.985 · rel 1e-08<br>MuJoCo 4.98 · rel 1e-08 | 7.983333 ✓ | 4.985 ✓ | 4.98 ✓ | 3.003333 |
| sample_time_32 | Isaac 1 · rel 1e-08<br>Gazebo 0.0087 · rel 1e-08<br>MuJoCo 0 · rel 1e-08 | 1 ✓ | 0.0087 ✓ | 0 ✓ | 1 |
| sample_time_33 | Isaac 1.233333 · rel 1e-08<br>Gazebo 0.1527 · rel 1e-08<br>MuJoCo 0.1606 · rel 1e-08 | 1.233333 ✓ | 0.1527 ✓ | 0.1606 ✓ | 1.080633 |
| sample_time_34 | Isaac 1.45 · rel 1e-08<br>Gazebo 0.3287 · rel 1e-08<br>MuJoCo 0.3213 · rel 1e-08 | 1.45 ✓ | 0.3287 ✓ | 0.3213 ✓ | 1.1287 |
| sample_time_35 | Isaac 1.683333 · rel 1e-08<br>Gazebo 0.4887 · rel 1e-08<br>MuJoCo 0.4819 · rel 1e-08 | 1.683333 ✓ | 0.4887 ✓ | 0.4819 ✓ | 1.201433 |
| lag_35 | 0.8 · rel 0.03 | 0.0006779035 ✗ | — | — | — |
| sample_time_36 | Isaac 1.9 · rel 1e-08<br>Gazebo 0.6487 · rel 1e-08<br>MuJoCo 0.6426 · rel 1e-08 | 1.9 ✓ | 0.6487 ✓ | 0.6426 ✓ | 1.2574 |
| lag_36 | 0.8 · rel 0.03 | 0.0006711483 ✗ | 0.8 ✓ | 0.8 ✓ | 0.7993289 |
| sample_time_37 | Isaac 2.133333 · rel 1e-08<br>Gazebo 0.8087 · rel 1e-08<br>MuJoCo 0.8032 · rel 1e-08 | 2.133333 ✓ | 0.8087 ✓ | 0.8032 ✓ | 1.330133 |
| lag_37 | 0.8 · rel 0.03 | 0.0006707509 ✗ | 0.8 ✓ | 0.8 ✓ | 0.7993292 |
| sample_time_38 | Isaac 2.35 · rel 1e-08<br>Gazebo 0.9687 · rel 1e-08<br>MuJoCo 0.9639 · rel 1e-08 | 2.35 ✓ | 0.9687 ✓ | 0.9639 ✓ | 1.3861 |
| lag_38 | 0.8 · rel 0.03 | 0.0006937981 ✗ | 0.8 ✓ | 0.8 ✓ | 0.7993062 |
| sample_time_39 | Isaac 2.583333 · rel 1e-08<br>Gazebo 1.1287 · rel 1e-08<br>MuJoCo 1.1245 · rel 1e-08 | 2.583333 ✓ | 1.1287 ✓ | 1.1245 ✓ | 1.458833 |
| lag_39 | 0.8 · rel 0.03 | 0.0006635984 ✗ | 0.8 ✓ | 0.8 ✓ | 0.7993364 |
| sample_time_40 | Isaac 2.8 · rel 1e-08<br>Gazebo 1.2887 · rel 1e-08<br>MuJoCo 1.2852 · rel 1e-08 | 2.8 ✓ | 1.2887 ✓ | 1.2852 ✓ | 1.5148 |
| lag_40 | 0.8 · rel 0.03 | 0.0006866455 ✗ | 0.8 ✓ | 0.8 ✓ | 0.7993134 |
| sample_time_41 | Isaac 3.033333 · rel 1e-08<br>Gazebo 1.4487 · rel 1e-08<br>MuJoCo 1.4458 · rel 1e-08 | 3.033333 ✓ | 1.4487 ✓ | 1.4458 ✓ | 1.587533 |
| sample_time_42 | Isaac 3.25 · rel 1e-08<br>Gazebo 1.6087 · rel 1e-08<br>MuJoCo 1.6065 · rel 1e-08 | 3.25 ✓ | 1.6087 ✓ | 1.6065 ✓ | 1.6435 |
| sample_time_43 | Isaac 3.483333 · rel 1e-08<br>Gazebo 1.7687 · rel 1e-08<br>MuJoCo 1.7671 · rel 1e-08 | 3.483333 ✓ | 1.7687 ✓ | 1.7671 ✓ | 1.716233 |
| sample_time_44 | Isaac 3.7 · rel 1e-08<br>Gazebo 1.9287 · rel 1e-08<br>MuJoCo 1.9277 · rel 1e-08 | 3.7 ✓ | 1.9287 ✓ | 1.9277 ✓ | 1.7723 |
| sample_time_45 | Isaac 3.933333 · rel 1e-08<br>Gazebo 2.0887 · rel 1e-08<br>MuJoCo 2.0884 · rel 1e-08 | 3.933333 ✓ | 2.0887 ✓ | 2.0884 ✓ | 1.844933 |
| sample_time_46 | Isaac 4.15 · rel 1e-08<br>Gazebo 2.2487 · rel 1e-08<br>MuJoCo 2.249 · rel 1e-08 | 4.15 ✓ | 2.2487 ✓ | 2.249 ✓ | 1.9013 |
| sample_time_47 | Isaac 4.383333 · rel 1e-08<br>Gazebo 2.4087 · rel 1e-08<br>MuJoCo 2.4097 · rel 1e-08 | 4.383333 ✓ | 2.4087 ✓ | 2.4097 ✓ | 1.974633 |
| sample_time_48 | Isaac 4.6 · rel 1e-08<br>Gazebo 2.5687 · rel 1e-08<br>MuJoCo 2.5703 · rel 1e-08 | 4.6 ✓ | 2.5687 ✓ | 2.5703 ✓ | 2.0313 |
| sample_time_49 | Isaac 4.833333 · rel 1e-08<br>Gazebo 2.7287 · rel 1e-08<br>MuJoCo 2.731 · rel 1e-08 | 4.833333 ✓ | 2.7287 ✓ | 2.731 ✓ | 2.104633 |
| sample_time_50 | Isaac 5.05 · rel 1e-08<br>Gazebo 2.8887 · rel 1e-08<br>MuJoCo 2.8916 · rel 1e-08 | 5.05 ✓ | 2.8887 ✓ | 2.8916 ✓ | 2.1613 |
| sample_time_51 | Isaac 5.283333 · rel 1e-08<br>Gazebo 3.0487 · rel 1e-08<br>MuJoCo 3.0523 · rel 1e-08 | 5.283333 ✓ | 3.0487 ✓ | 3.0523 ✓ | 2.234633 |
| sample_time_52 | Isaac 5.5 · rel 1e-08<br>Gazebo 3.2087 · rel 1e-08<br>MuJoCo 3.2129 · rel 1e-08 | 5.5 ✓ | 3.2087 ✓ | 3.2129 ✓ | 2.2913 |
| sample_time_53 | Isaac 5.733333 · rel 1e-08<br>Gazebo 3.3687 · rel 1e-08<br>MuJoCo 3.3735 · rel 1e-08 | 5.733333 ✓ | 3.3687 ✓ | 3.3735 ✓ | 2.364633 |
| sample_time_54 | Isaac 5.95 · rel 1e-08<br>Gazebo 3.5287 · rel 1e-08<br>MuJoCo 3.5342 · rel 1e-08 | 5.95 ✓ | 3.5287 ✓ | 3.5342 ✓ | 2.4213 |
| sample_time_55 | Isaac 6.183333 · rel 1e-08<br>Gazebo 3.6887 · rel 1e-08<br>MuJoCo 3.6948 · rel 1e-08 | 6.183333 ✓ | 3.6887 ✓ | 3.6948 ✓ | 2.494633 |
| sample_time_56 | Isaac 6.4 · rel 1e-08<br>Gazebo 3.8487 · rel 1e-08<br>MuJoCo 3.8555 · rel 1e-08 | 6.4 ✓ | 3.8487 ✓ | 3.8555 ✓ | 2.5513 |
| sample_time_57 | Isaac 6.633333 · rel 1e-08<br>Gazebo 4.0087 · rel 1e-08<br>MuJoCo 4.0161 · rel 1e-08 | 6.633333 ✓ | 4.0087 ✓ | 4.0161 ✓ | 2.624633 |
| sample_time_58 | Isaac 6.85 · rel 1e-08<br>Gazebo 4.1847 · rel 1e-08<br>MuJoCo 4.1768 · rel 1e-08 | 6.85 ✓ | 4.1847 ✓ | 4.1768 ✓ | 2.6732 |
| sample_time_59 | Isaac 7.083333 · rel 1e-08<br>Gazebo 4.3447 · rel 1e-08<br>MuJoCo 4.3374 · rel 1e-08 | 7.083333 ✓ | 4.3447 ✓ | 4.3374 ✓ | 2.745933 |
| sample_time_60 | Isaac 7.3 · rel 1e-08<br>Gazebo 4.5047 · rel 1e-08<br>MuJoCo 4.4981 · rel 1e-08 | 7.3 ✓ | 4.5047 ✓ | 4.4981 ✓ | 2.8019 |
| sample_time_61 | Isaac 7.533333 · rel 1e-08<br>Gazebo 4.6647 · rel 1e-08<br>MuJoCo 4.6587 · rel 1e-08 | 7.533333 ✓ | 4.6647 ✓ | 4.6587 ✓ | 2.874633 |
| sample_time_62 | Isaac 7.75 · rel 1e-08<br>Gazebo 4.8247 · rel 1e-08<br>MuJoCo 4.8194 · rel 1e-08 | 7.75 ✓ | 4.8247 ✓ | 4.8194 ✓ | 2.9306 |
| sample_time_63 | Isaac 7.983333 · rel 1e-08<br>Gazebo 4.9847 · rel 1e-08<br>MuJoCo 4.98 · rel 1e-08 | 7.983333 ✓ | 4.9847 ✓ | 4.98 ✓ | 3.003333 |
| mean_lum_0 | [12, 245] · inclusive interval | — | 150.2264 ✓ | 128.5975 ✓ | 21.62892 |
| nonblack_frac_0 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_0 | 10 · inclusive interval | — | 23.9365 ✓ | 56.25159 ✓ | 32.31509 |
| lum_span_0 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_1 | [12, 245] · inclusive interval | — | 149.8874 ✓ | 128.5716 ✓ | 21.31582 |
| nonblack_frac_1 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_1 | 10 · inclusive interval | — | 24.72325 ✓ | 56.24117 ✓ | 31.51792 |
| lum_span_1 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_2 | [12, 245] · inclusive interval | — | 149.8849 ✓ | 128.5595 ✓ | 21.32543 |
| nonblack_frac_2 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_2 | 10 · inclusive interval | — | 24.7265 ✓ | 56.23985 ✓ | 31.51335 |
| lum_span_2 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_3 | [12, 245] · inclusive interval | — | 149.8856 ✓ | 128.5478 ✓ | 21.33784 |
| nonblack_frac_3 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_3 | 10 · inclusive interval | — | 24.72576 ✓ | 56.23676 ✓ | 31.511 |
| lum_span_3 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_4 | [12, 245] · inclusive interval | — | 149.886 ✓ | 128.5353 ✓ | 21.35066 |
| nonblack_frac_4 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_4 | 10 · inclusive interval | — | 24.72511 ✓ | 56.23496 ✓ | 31.50985 |
| lum_span_4 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_4 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_5 | [12, 245] · inclusive interval | — | 148.3486 ✓ | 128.524 ✓ | 19.82456 |
| nonblack_frac_5 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_5 | 10 · inclusive interval | — | 31.82643 ✓ | 56.23324 ✓ | 24.40681 |
| lum_span_5 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_5 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_6 | [12, 245] · inclusive interval | — | 145.8582 ✓ | 128.5126 ✓ | 17.34559 |
| nonblack_frac_6 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_6 | 10 · inclusive interval | — | 40.50413 ✓ | 56.23221 ✓ | 15.72808 |
| lum_span_6 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_6 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_7 | [12, 245] · inclusive interval | — | 144.0325 ✓ | 128.5001 ✓ | 15.53242 |
| nonblack_frac_7 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_7 | 10 · inclusive interval | — | 46.23923 ✓ | 56.23137 ✓ | 9.992148 |
| lum_span_7 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_7 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_8 | [12, 245] · inclusive interval | — | 142.1832 ✓ | 128.4888 ✓ | 13.69435 |
| nonblack_frac_8 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_8 | 10 · inclusive interval | — | 51.04224 ✓ | 56.2301 ✓ | 5.187857 |
| lum_span_8 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_8 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_9 | [12, 245] · inclusive interval | — | 140.3474 ✓ | 128.47 ✓ | 11.87746 |
| nonblack_frac_9 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_9 | 10 · inclusive interval | — | 52.07789 ✓ | 56.23713 ✓ | 4.159237 |
| lum_span_9 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_9 | 8 · rel 0.03 | — | 8 ✓ | 8 ✓ | 1.119105e-13 |
| gap_9 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_10 | [12, 245] · inclusive interval | — | 138.4948 ✓ | 128.4386 ✓ | 10.05616 |
| nonblack_frac_10 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_10 | 10 · inclusive interval | — | 52.09002 ✓ | 56.23661 ✓ | 4.146594 |
| lum_span_10 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_10 | 8 · rel 0.03 | — | 8 ✓ | 8 ✓ | 2.23821e-13 |
| gap_10 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_11 | [12, 245] · inclusive interval | — | 137.4952 ✓ | 128.441 ✓ | 9.054156 |
| nonblack_frac_11 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_11 | 10 · inclusive interval | — | 52.09495 ✓ | 56.24382 ✓ | 4.148868 |
| lum_span_11 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_11 | 8 · rel 0.03 | — | 8 ✓ | 8 ✓ | 0 |
| gap_11 | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | — | 13 ✓ | 13 ✓ | 0 |
| mean_lum_12 | [12, 245] · inclusive interval | — | 138.3277 ✓ | 128.4003 ✓ | 9.927425 |
| nonblack_frac_12 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_12 | 10 · inclusive interval | — | 52.14058 ✓ | 56.26895 ✓ | 4.128375 |
| lum_span_12 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_13 | [12, 245] · inclusive interval | — | 139.5251 ✓ | 128.3805 ✓ | 11.14461 |
| nonblack_frac_13 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_13 | 10 · inclusive interval | — | 52.09472 ✓ | 56.28483 ✓ | 4.190109 |
| lum_span_13 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_14 | [12, 245] · inclusive interval | — | 139.5132 ✓ | 128.4072 ✓ | 11.10604 |
| nonblack_frac_14 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_14 | 10 · inclusive interval | — | 52.09748 ✓ | 56.28492 ✓ | 4.187438 |
| lum_span_14 | [40, 255] · inclusive interval | — | 119 ✓ | 153 ✓ | 34 |
| mean_lum_15 | [12, 245] · inclusive interval | — | 139.514 ✓ | 128.4328 ✓ | 11.08121 |
| nonblack_frac_15 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_15 | 10 · inclusive interval | — | 52.09752 ✓ | 56.28661 ✓ | 4.189094 |
| lum_span_15 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| mean_lum_16 | [12, 245] · inclusive interval | — | 139.5162 ✓ | 128.4403 ✓ | 11.07594 |
| nonblack_frac_16 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_16 | 10 · inclusive interval | — | 52.09689 ✓ | 56.28713 ✓ | 4.190241 |
| lum_span_16 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_16 | True · required | — | True ✓ | True ✓ | — |
| lag_16 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.490398 ✓ | 8.511431 ✓ | 0.0210333 |
| gap_16 | Gazebo [11.74434, 15.74434] · inclusive interval<br>MuJoCo [12.66068, 16.66068] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_17 | [12, 245] · inclusive interval | — | 139.5161 ✓ | 128.4309 ✓ | 11.08522 |
| nonblack_frac_17 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_17 | 10 · inclusive interval | — | 52.09688 ✓ | 56.28314 ✓ | 4.186259 |
| lum_span_17 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_17 | True · required | — | True ✓ | True ✓ | — |
| lag_17 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.49048 ✓ | 8.571312 ✓ | 0.08083279 |
| gap_17 | Gazebo [11.74448, 15.74448] · inclusive interval<br>MuJoCo [12.76383, 16.76383] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_18 | [12, 245] · inclusive interval | — | 139.5175 ✓ | 128.4184 ✓ | 11.09908 |
| nonblack_frac_18 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_18 | 10 · inclusive interval | — | 52.09657 ✓ | 56.28437 ✓ | 4.187799 |
| lum_span_18 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_18 | True · required | — | True ✓ | True ✓ | — |
| lag_18 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.490496 ✓ | 8.536373 ✓ | 0.04587727 |
| gap_18 | Gazebo [11.7445, 15.7445] · inclusive interval<br>MuJoCo [12.70364, 16.70364] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_19 | [12, 245] · inclusive interval | — | 139.5166 ✓ | 128.4055 ✓ | 11.11115 |
| nonblack_frac_19 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_19 | 10 · inclusive interval | — | 52.09679 ✓ | 56.28625 ✓ | 4.18946 |
| lum_span_19 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_19 | True · required | — | True ✓ | True ✓ | — |
| lag_19 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.490499 ✓ | 8.556657 ✓ | 0.06615825 |
| gap_19 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.73858, 16.73858] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_20 | [12, 245] · inclusive interval | — | 139.5154 ✓ | 128.3892 ✓ | 11.1262 |
| nonblack_frac_20 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_20 | 10 · inclusive interval | — | 52.09714 ✓ | 56.29011 ✓ | 4.192963 |
| lum_span_20 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_20 | True · required | — | True ✓ | True ✓ | — |
| lag_20 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.565455 ✓ | 0.07495476 |
| gap_20 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.75374, 16.75374] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_21 | [12, 245] · inclusive interval | — | 139.5134 ✓ | 128.376 ✓ | 11.13735 |
| nonblack_frac_21 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_21 | 10 · inclusive interval | — | 52.0976 ✓ | 56.29895 ✓ | 4.201352 |
| lum_span_21 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_21 | True · required | — | True ✓ | True ✓ | — |
| lag_21 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.534201 ✓ | 0.0437015 |
| gap_21 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.6999, 16.6999] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_22 | [12, 245] · inclusive interval | — | 139.5152 ✓ | 128.3467 ✓ | 11.16852 |
| nonblack_frac_22 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_22 | 10 · inclusive interval | — | 52.09716 ✓ | 56.30281 ✓ | 4.205649 |
| lum_span_22 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_22 | True · required | — | True ✓ | True ✓ | — |
| lag_22 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.53075 ✓ | 0.04025049 |
| gap_22 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.69396, 16.69396] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_23 | [12, 245] · inclusive interval | — | 139.5172 ✓ | 128.3162 ✓ | 11.20098 |
| nonblack_frac_23 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_23 | 10 · inclusive interval | — | 52.09659 ✓ | 56.30415 ✓ | 4.207561 |
| lum_span_23 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_23 | True · required | — | True ✓ | True ✓ | — |
| lag_23 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.532915 ✓ | 0.04241514 |
| gap_23 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.69769, 16.69769] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_24 | [12, 245] · inclusive interval | — | 139.5169 ✓ | 128.2907 ✓ | 11.22621 |
| nonblack_frac_24 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_24 | 10 · inclusive interval | — | 52.09665 ✓ | 56.30654 ✓ | 4.20989 |
| lum_span_24 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_24 | True · required | — | True ✓ | True ✓ | — |
| lag_24 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.549744 ✓ | 0.05924352 |
| gap_24 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.72667, 16.72667] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_25 | [12, 245] · inclusive interval | — | 139.5162 ✓ | 128.2672 ✓ | 11.24903 |
| nonblack_frac_25 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_25 | 10 · inclusive interval | — | 52.09693 ✓ | 56.30771 ✓ | 4.210777 |
| lum_span_25 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_25 | True · required | — | True ✓ | True ✓ | — |
| lag_25 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.500053 ✓ | 0.009553348 |
| gap_25 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.64108, 16.64108] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_26 | [12, 245] · inclusive interval | — | 139.5153 ✓ | 128.2407 ✓ | 11.27458 |
| nonblack_frac_26 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_26 | 10 · inclusive interval | — | 52.09712 ✓ | 56.30962 ✓ | 4.212498 |
| lum_span_26 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_26 | True · required | — | True ✓ | True ✓ | — |
| lag_26 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.525202 ✓ | 0.03470168 |
| gap_26 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.6844, 16.6844] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_27 | [12, 245] · inclusive interval | — | 139.5154 ✓ | 128.2047 ✓ | 11.31071 |
| nonblack_frac_27 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_27 | 10 · inclusive interval | — | 52.09715 ✓ | 56.30987 ✓ | 4.212716 |
| lum_span_27 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_27 | True · required | — | True ✓ | True ✓ | — |
| lag_27 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.545122 ✓ | 0.0546223 |
| gap_27 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.71871, 16.71871] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_28 | [12, 245] · inclusive interval | — | 139.5153 ✓ | 128.1524 ✓ | 11.36294 |
| nonblack_frac_28 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_28 | 10 · inclusive interval | — | 52.09712 ✓ | 56.30819 ✓ | 4.211075 |
| lum_span_28 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_28 | True · required | — | True ✓ | True ✓ | — |
| lag_28 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.579123 ✓ | 0.08862259 |
| gap_28 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.77728, 16.77728] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_29 | [12, 245] · inclusive interval | — | 139.5177 ✓ | 128.0927 ✓ | 11.42506 |
| nonblack_frac_29 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_29 | 10 · inclusive interval | — | 52.0965 ✓ | 56.30784 ✓ | 4.211338 |
| lum_span_29 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_29 | True · required | — | True ✓ | True ✓ | — |
| lag_29 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.573997 ✓ | 0.08349661 |
| gap_29 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.76845, 16.76845] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_30 | [12, 245] · inclusive interval | — | 139.5177 ✓ | 128.0431 ✓ | 11.47455 |
| nonblack_frac_30 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_30 | 10 · inclusive interval | — | 52.09648 ✓ | 56.31026 ✓ | 4.213781 |
| lum_span_30 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_30 | True · required | — | True ✓ | True ✓ | — |
| lag_30 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.583345 ✓ | 0.09284464 |
| gap_30 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.78455, 16.78455] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_31 | [12, 245] · inclusive interval | — | 139.5139 ✓ | 128.0206 ✓ | 11.49329 |
| nonblack_frac_31 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_31 | 10 · inclusive interval | — | 52.09737 ✓ | 56.31163 ✓ | 4.214254 |
| lum_span_31 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_31 | True · required | — | True ✓ | True ✓ | — |
| lag_31 | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | — | 8.4905 ✓ | 8.52011 ✓ | 0.02961018 |
| gap_31 | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.67563, 16.67563] · inclusive interval | — | 13 ✓ | 14 ✓ | 1 |
| mean_lum_32 | [12, 245] · inclusive interval | — | 150.3871 ✓ | 128.5975 ✓ | 21.78963 |
| nonblack_frac_32 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_32 | 10 · inclusive interval | — | 23.63242 ✓ | 56.25159 ✓ | 32.61917 |
| lum_span_32 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_33 | [12, 245] · inclusive interval | — | 150.3878 ✓ | 128.5702 ✓ | 21.81755 |
| nonblack_frac_33 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_33 | 10 · inclusive interval | — | 23.63156 ✓ | 56.24064 ✓ | 32.60909 |
| lum_span_33 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_34 | [12, 245] · inclusive interval | — | 150.3895 ✓ | 128.5582 ✓ | 21.8313 |
| nonblack_frac_34 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_34 | 10 · inclusive interval | — | 23.62923 ✓ | 56.23919 ✓ | 32.60996 |
| lum_span_34 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_35 | [12, 245] · inclusive interval | — | 150.3896 ✓ | 128.5464 ✓ | 21.84324 |
| nonblack_frac_35 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_35 | 10 · inclusive interval | — | 23.62885 ✓ | 56.23638 ✓ | 32.60753 |
| lum_span_35 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_36 | [12, 245] · inclusive interval | — | 150.3911 ✓ | 128.5343 ✓ | 21.85684 |
| nonblack_frac_36 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_36 | 10 · inclusive interval | — | 23.62659 ✓ | 56.2346 ✓ | 32.60801 |
| lum_span_36 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_36 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_37 | [12, 245] · inclusive interval | — | 148.8595 ✓ | 128.5221 ✓ | 20.33741 |
| nonblack_frac_37 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_37 | 10 · inclusive interval | — | 31.02992 ✓ | 56.23251 ✓ | 25.2026 |
| lum_span_37 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_37 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_38 | [12, 245] · inclusive interval | — | 146.3589 ✓ | 128.5106 ✓ | 17.84836 |
| nonblack_frac_38 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_38 | 10 · inclusive interval | — | 39.96187 ✓ | 56.23257 ✓ | 16.2707 |
| lum_span_38 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_38 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_39 | [12, 245] · inclusive interval | — | 144.5318 ✓ | 128.4989 ✓ | 16.03284 |
| nonblack_frac_39 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_39 | 10 · inclusive interval | — | 45.82599 ✓ | 56.23068 ✓ | 10.40468 |
| lum_span_39 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_39 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_40 | [12, 245] · inclusive interval | — | 142.6946 ✓ | 128.4873 ✓ | 14.20734 |
| nonblack_frac_40 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_40 | 10 · inclusive interval | — | 50.72096 ✓ | 56.2304 ✓ | 5.509443 |
| lum_span_40 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| gap_40 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_41 | [12, 245] · inclusive interval | — | 140.8501 ✓ | 128.4677 ✓ | 12.38238 |
| nonblack_frac_41 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_41 | 10 · inclusive interval | — | 51.9746 ✓ | 56.23658 ✓ | 4.261981 |
| lum_span_41 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_41 | 0.8 · rel 0.03 | — | 0.8 ✓ | 0.8 ✓ | 0 |
| gap_41 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_42 | [12, 245] · inclusive interval | — | 139.0083 ✓ | 128.4344 ✓ | 10.57392 |
| nonblack_frac_42 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_42 | 10 · inclusive interval | — | 51.98663 ✓ | 56.23603 ✓ | 4.249403 |
| lum_span_42 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_42 | 0.8 · rel 0.03 | — | 0.8 ✓ | 0.8 ✓ | 3.330669e-13 |
| gap_42 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_43 | [12, 245] · inclusive interval | — | 138.0121 ✓ | 128.4411 ✓ | 9.571057 |
| nonblack_frac_43 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_43 | 10 · inclusive interval | — | 51.98895 ✓ | 56.2446 ✓ | 4.25565 |
| lum_span_43 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| lag_43 | 0.8 · rel 0.03 | — | 0.8 ✓ | 0.8 ✓ | 0 |
| gap_43 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_44 | [12, 245] · inclusive interval | — | 138.8352 ✓ | 128.3948 ✓ | 10.44037 |
| nonblack_frac_44 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_44 | 10 · inclusive interval | — | 52.01886 ✓ | 56.27165 ✓ | 4.252788 |
| lum_span_44 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_45 | [12, 245] · inclusive interval | — | 139.9418 ✓ | 128.3823 ✓ | 11.55948 |
| nonblack_frac_45 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_45 | 10 · inclusive interval | — | 52.01813 ✓ | 56.28459 ✓ | 4.266468 |
| lum_span_45 | [40, 255] · inclusive interval | — | 119 ✓ | 152 ✓ | 33 |
| mean_lum_46 | [12, 245] · inclusive interval | — | 139.9414 ✓ | 128.4114 ✓ | 11.52997 |
| nonblack_frac_46 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_46 | 10 · inclusive interval | — | 52.01814 ✓ | 56.28447 ✓ | 4.266324 |
| lum_span_46 | [40, 255] · inclusive interval | — | 119 ✓ | 173 ✓ | 54 |
| mean_lum_47 | [12, 245] · inclusive interval | — | 139.9439 ✓ | 128.435 ✓ | 11.50888 |
| nonblack_frac_47 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_47 | 10 · inclusive interval | — | 52.01749 ✓ | 56.28565 ✓ | 4.268167 |
| lum_span_47 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| mean_lum_48 | [12, 245] · inclusive interval | — | 139.9462 ✓ | 128.4377 ✓ | 11.50851 |
| nonblack_frac_48 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_48 | 10 · inclusive interval | — | 52.01688 ✓ | 56.2875 ✓ | 4.270625 |
| lum_span_48 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_48 | True · required | — | True ✓ | True ✓ | — |
| lag_48 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8023361 ✓ | 0.002568854 |
| gap_48 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_49 | [12, 245] · inclusive interval | — | 139.9423 ✓ | 128.4289 ✓ | 11.51343 |
| nonblack_frac_49 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_49 | 10 · inclusive interval | — | 52.0179 ✓ | 56.28229 ✓ | 4.264393 |
| lum_span_49 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_49 | True · required | — | True ✓ | True ✓ | — |
| lag_49 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8031471 ✓ | 0.001757852 |
| gap_49 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_50 | [12, 245] · inclusive interval | — | 139.9419 ✓ | 128.4164 ✓ | 11.52549 |
| nonblack_frac_50 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_50 | 10 · inclusive interval | — | 52.018 ✓ | 56.28321 ✓ | 4.265213 |
| lum_span_50 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_50 | True · required | — | True ✓ | True ✓ | — |
| lag_50 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8021758 ✓ | 0.002729168 |
| gap_50 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_51 | [12, 245] · inclusive interval | — | 139.942 ✓ | 128.4036 ✓ | 11.53839 |
| nonblack_frac_51 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_51 | 10 · inclusive interval | — | 52.01803 ✓ | 56.28592 ✓ | 4.267888 |
| lum_span_51 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_51 | True · required | — | True ✓ | True ✓ | — |
| lag_51 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8133017 ✓ | 0.008396715 |
| gap_51 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_52 | [12, 245] · inclusive interval | — | 139.9423 ✓ | 128.3862 ✓ | 11.55606 |
| nonblack_frac_52 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_52 | 10 · inclusive interval | — | 52.01797 ✓ | 56.29224 ✓ | 4.274265 |
| lum_span_52 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_52 | True · required | — | True ✓ | True ✓ | — |
| lag_52 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8013981 ✓ | 0.003506948 |
| gap_52 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_53 | [12, 245] · inclusive interval | — | 139.9425 ✓ | 128.3712 ✓ | 11.57127 |
| nonblack_frac_53 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_53 | 10 · inclusive interval | — | 52.0178 ✓ | 56.2986 ✓ | 4.2808 |
| lum_span_53 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_53 | True · required | — | True ✓ | True ✓ | — |
| lag_53 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.804082 ✓ | 0.000823001 |
| gap_53 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_54 | [12, 245] · inclusive interval | — | 139.9452 ✓ | 128.3428 ✓ | 11.60239 |
| nonblack_frac_54 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_54 | 10 · inclusive interval | — | 52.01708 ✓ | 56.30389 ✓ | 4.286802 |
| lum_span_54 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_54 | True · required | — | True ✓ | True ✓ | — |
| lag_54 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8024099 ✓ | 0.002495124 |
| gap_54 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_55 | [12, 245] · inclusive interval | — | 139.9451 ✓ | 128.3137 ✓ | 11.63143 |
| nonblack_frac_55 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_55 | 10 · inclusive interval | — | 52.01721 ✓ | 56.30264 ✓ | 4.285427 |
| lum_span_55 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_55 | True · required | — | True ✓ | True ✓ | — |
| lag_55 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8040242 ✓ | 0.0008807773 |
| gap_55 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_56 | [12, 245] · inclusive interval | — | 139.9407 ✓ | 128.287 ✓ | 11.65366 |
| nonblack_frac_56 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_56 | 10 · inclusive interval | — | 52.01832 ✓ | 56.30706 ✓ | 4.288743 |
| lum_span_56 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_56 | True · required | — | True ✓ | True ✓ | — |
| lag_56 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8024249 ✓ | 0.002480131 |
| gap_56 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_57 | [12, 245] · inclusive interval | — | 139.941 ✓ | 128.2642 ✓ | 11.67686 |
| nonblack_frac_57 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_57 | 10 · inclusive interval | — | 52.01829 ✓ | 56.30713 ✓ | 4.288839 |
| lum_span_57 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_57 | True · required | — | True ✓ | True ✓ | — |
| lag_57 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8021543 ✓ | 0.002750679 |
| gap_57 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_58 | [12, 245] · inclusive interval | — | 139.944 ✓ | 128.2377 ✓ | 11.70633 |
| nonblack_frac_58 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_58 | 10 · inclusive interval | — | 52.01745 ✓ | 56.30902 ✓ | 4.291567 |
| lum_span_58 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_58 | True · required | — | True ✓ | True ✓ | — |
| lag_58 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8023977 ✓ | 0.002507346 |
| gap_58 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_59 | [12, 245] · inclusive interval | — | 139.9444 ✓ | 128.1985 ✓ | 11.74583 |
| nonblack_frac_59 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_59 | 10 · inclusive interval | — | 52.01737 ✓ | 56.3093 ✓ | 4.291934 |
| lum_span_59 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_59 | True · required | — | True ✓ | True ✓ | — |
| lag_59 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8041711 ✓ | 0.0007339451 |
| gap_59 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_60 | [12, 245] · inclusive interval | — | 139.944 ✓ | 128.1452 ✓ | 11.79877 |
| nonblack_frac_60 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_60 | 10 · inclusive interval | — | 52.01747 ✓ | 56.30799 ✓ | 4.29052 |
| lum_span_60 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_60 | True · required | — | True ✓ | True ✓ | — |
| lag_60 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8022705 ✓ | 0.002634494 |
| gap_60 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_61 | [12, 245] · inclusive interval | — | 139.9431 ✓ | 128.0831 ✓ | 11.86006 |
| nonblack_frac_61 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_61 | 10 · inclusive interval | — | 52.01769 ✓ | 56.30899 ✓ | 4.291306 |
| lum_span_61 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_61 | True · required | — | True ✓ | True ✓ | — |
| lag_61 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8097494 ✓ | 0.004844371 |
| gap_61 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_62 | [12, 245] · inclusive interval | — | 139.9421 ✓ | 128.0391 ✓ | 11.90299 |
| nonblack_frac_62 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_62 | 10 · inclusive interval | — | 52.01798 ✓ | 56.3104 ✓ | 4.292423 |
| lum_span_62 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_62 | True · required | — | True ✓ | True ✓ | — |
| lag_62 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8092133 ✓ | 0.004308283 |
| gap_62 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| mean_lum_63 | [12, 245] · inclusive interval | — | 139.9406 ✓ | 128.018 ✓ | 11.92259 |
| nonblack_frac_63 | [0.5, 1] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| channel_std_63 | 10 · inclusive interval | — | 52.01834 ✓ | 56.31131 ✓ | 4.292973 |
| lum_span_63 | [40, 255] · inclusive interval | — | 119 ✓ | 175 ✓ | 56 |
| contact_63 | True · required | — | True ✓ | True ✓ | — |
| lag_63 | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | — | 0.804905 ✓ | 0.8022752 ✓ | 0.002629847 |
| gap_63 | [-1, 2] · inclusive interval | — | 1 ✓ | 1 ✓ | 0 |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-viz-trace.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/D1-viz.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/D1-viz.md) · [gazebo video](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/artifacts/D1-side-by-side.mp4) · [gazebo frame](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/artifacts/D1-10000-08.png) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/D1-viz.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/D1-viz.md) · [mujoco video](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/artifacts/D1-viz.mp4) · [mujoco frame](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/artifacts/D1-frames/D1-1e+04-00.png)

## #209 · Visual and metric acceptance

Scene inventory, pose, dimensions, projection and frame statistics.

**Agreement** agrees — common measured behavior

Ogre2 scene ambient substitutes for the Isaac dome. Colour and luminance depend on the renderer.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| inventory | True · required | True ✓ | True ✓ | True ✓ | — |
| pose_base | [0, 0.002] · inclusive interval | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| dims_base | [0, 0.01] · inclusive interval | 1.192093e-08 ✓ | 0 ✓ | 0 ✓ | 1.192093e-08 |
| ndc_base | True · required | True ✓ | True ✓ | True ✓ | — |
| mean_lum | [12, 245] · inclusive interval | 147.2198 ✓ | 161.9856 ✓ | 88.74539 ✓ | 73.24017 |
| nonblack_frac | [0.5, 1] · inclusive interval | 1 ✓ | 1 ✓ | 0.5986198 ✓ | 0.4013802 |
| channel_std | 10 · inclusive interval | 32.83087 ✓ | 26.73142 ✓ | 84.10057 ✓ | 57.36915 |
| lum_span | [40, 255] · inclusive interval | 177.6798 ✓ | 137 ✓ | 221.8068 ✓ | 84.8068 |
| pose_mast | [0, 0.002] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| dims_mast | [0, 0.01] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| ndc_mast | True · required | — | True ✓ | True ✓ | — |
| pose_fork_left | [0, 0.002] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| dims_fork_left | [0, 0.01] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| ndc_fork_left | True · required | — | True ✓ | True ✓ | — |
| pose_fork_right | [0, 0.002] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| dims_fork_right | [0, 0.01] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| ndc_fork_right | True · required | — | True ✓ | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/209-visual-metric.json) · [isaac frame](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/visual_metric_frame.png) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/209.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/209.md) · [gazebo frame](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/artifacts/209-frame.png) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/209.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/209.md) · [mujoco frame](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/artifacts/209-frame.png)

## #94 · Model A primitive stability

Rigid chassis tracking, bounded clutter, settling and pallet engagement.

**Agreement** agrees — common measured behavior

The primitive fixed-link assembly models the unavailable Isaac USD. The pallet mass is assumed to be 15 kg.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| track_pos_max_m | Isaac 0.0001 · strict upper bound<br>Gazebo 1e-06 · strict upper bound<br>MuJoCo 1e-06 · strict upper bound | 2.639164e-07 ✓ | 5.489476e-12 ✓ | 1.171777e-07 ✓ | 2.639109e-07 |
| track_ang_max_deg | Isaac 0.01 · strict upper bound<br>Gazebo 0.0001 · strict upper bound<br>MuJoCo 0.0001 · strict upper bound | 3.415095e-06 ✓ | 3.560581e-09 ✓ | 4.517917e-07 ✓ | 3.411534e-06 |
| z_drift_m | 1e-06 · strict upper bound | 0 ✓ | 0 ✓ | 2.522863e-09 ✓ | 2.522863e-09 |
| roll_max_deg | 1e-06 · strict upper bound | 0 ✓ | 0 ✓ | 2.984683e-08 ✓ | 2.984683e-08 |
| pitch_max_deg | 1e-06 · strict upper bound | 0 ✓ | 0 ✓ | 7.798688e-08 ✓ | 7.798688e-08 |
| pallet | 0.05 · strict upper bound | 2.958593e-05 ✓ | 0.0003007161 ✓ | 1.002783e-11 ✓ | 0.0003007161 |
| light_a | 0.05 · strict upper bound | 0 ✓ | 4.169046e-05 ✓ | 1.63471e-10 ✓ | 4.169046e-05 |
| light_b | 0.05 · strict upper bound | 0 ✓ | 0.0016357 ✓ | 1.634315e-10 ✓ | 0.0016357 |
| medium_a | 0.05 · strict upper bound | 0 ✓ | 5.759221e-06 ✓ | 1.287972e-10 ✓ | 5.759221e-06 |
| heavy_backstop | 0.05 · strict upper bound | 0 ✓ | 0.004517256 ✓ | 9.609626e-11 ✓ | 0.004517256 |
| baffle_wall | 0.05 · strict upper bound | 0 ✓ | 1.22902e-07 ✓ | 1.444568e-11 ✓ | 1.22902e-07 |
| drop_a | 0.05 · strict upper bound | 0 ✓ | 8.55568e-06 ✓ | 1.347243e-10 ✓ | 8.55568e-06 |
| drop_b | 0.05 · strict upper bound | 0 ✓ | 1.111537e-06 ✓ | 1.347582e-10 ✓ | 1.111537e-06 |
| drop_c | 0.05 · strict upper bound | 0 ✓ | 1.111857e-06 ✓ | 1.516655e-10 ✓ | 1.111857e-06 |
| max_abs_coord | [0, 1000] · inclusive interval | 6.962605 ✓ | 6.751676 ✓ | 6.890888 ✓ | 0.2109281 |
| pallet_displacement | 0.5 · strict lower bound | 4.805449 ✓ | 4.691094 ✓ | 4.762207 ✓ | 0.1143547 |
| stable | True · required | True ✓ | True ✓ | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/94-modela-stability.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/94.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/94.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/94.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/doc/experiments/charts/94.md)

## C-221-artic · Articulated seam at 60 Hz

Stable follow ratio near 1, with rigid internal links.

**Agreement** differs — Isaac 6.2.0 reports a backend kinematic-target error before measuring the seam. Gazebo's impulse lane follows at 1.0 in an informational lane without a law verdict. MuJoCo's articulated weld follows with finite seam give and rigid internal links.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| backend execution | measured articulated seam · complete run | Exception: Failed to set rigid body kinematic targets in backend ✗ | — | — | — |
| follow ratio at 1 kg | 1 · rel 0.001 | — | 1 ✓ | 1 ✓ | 9.545871e-10 |
| static seam give at 1 kg (m) | None · observational | — | 0 N/A | 0.0006510874 N/A | 0.0006510874 |
| follow ratio at 10 kg | 1 · rel 0.001 | — | 1 ✓ | 1 ✓ | 2.341605e-11 |
| static seam give at 10 kg (m) | None · observational | — | 0 N/A | 0.0006490466 N/A | 0.0006490466 |
| follow ratio at 100 kg | 1 · rel 0.001 | — | 1 ✓ | 1 ✓ | 3.660861e-11 |
| static seam give at 100 kg (m) | None · observational | — | 0 N/A | 0.0006489093 N/A | 0.0006489093 |
| follow ratio at 1000 kg | 1 · rel 0.001 | — | 1 ✓ | 1 ✓ | 3.191891e-13 |
| static seam give at 1000 kg (m) | None · observational | — | 0 N/A | 0.0006496287 N/A | 0.0006496287 |
| acceptance | None · Informational Isaac-matched lane | — | — N/A | — | — |
| stable_and_follows | — | — | — | — ✓ | — |
| rigid_internal_link | — | — | — | — ✓ | — |
| Law verdict | | **ERROR** | **N/A (informational)** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-artic.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/C-221-artic.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/C-221-artic.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/C-221-artic.json)

## A-212-load · Load precision (#184)

Droop = (10.1 kg)g/k and mean contact force = (10 kg)g, both within 2%.

**Agreement** agrees — measured droop meets the 2% law in all three engines. Isaac records nominal payload weight only, while the ports measure contact force.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| droop_100000 | 0.99081 · rel 0.02 | 0.9923756 ✓ | 0.99081 ✓ | 0.99081 ✓ | 0.001565612 |
| droop_5000 | 19.8162 · rel 0.02 | 19.72141 ✓ | 19.8162 ✓ | 19.8162 ✓ | 0.0947933 |
| contact_force_100000 | 98.1 · rel 0.02 | — | 98.1 ✓ | 98.1 ✓ | 2.842171e-14 |
| contact_force_5000 | 98.1 · rel 0.02 | — | 98.1 ✓ | 98.1 ✓ | 1.421085e-14 |
| Law verdict | | **PASS (droop only)** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/184-precision-load.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/A-212-load.json) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/A-212-load.json)

## planar-drive · Planar chassis twist

Integrate the world-frame straight and body-frame arc twists for four seconds at 60 Hz. Position error ≤ 1 cm, heading error ≤ 1 µrad.

**Agreement** no Isaac record — Isaac supplies a straight-command implementation, but the pinned evidence supplies no time-stamped poses or timed endpoint. Gazebo integrates the exact planar increment and the MuJoCo arc uses discrete increments (hypothesis for the observed endpoint gap).

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| world_translation_position_error_m | [0, 0.01] · inclusive interval | — | 3.333334e-10 ✓ | 0 ✓ | 3.333334e-10 |
| world_translation_heading_error_rad | [0, 1e-06] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| world_translation_linear_error_mps | [0, 1e-06] · inclusive interval | — | 2.05e-08 ✓ | 0 ✓ | 2.05e-08 |
| world_translation_angular_error_radps | [0, 1e-06] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| body_arc_position_error_m | [0, 0.01] · inclusive interval | — | 3.333327e-10 ✓ | 0.007012265 ✓ | 0.007012265 |
| body_arc_heading_error_rad | [0, 1e-06] · inclusive interval | — | 3.416667e-10 ✓ | 0 ✓ | 3.416667e-10 |
| body_arc_linear_error_mps | [0, 1e-06] · inclusive interval | — | 2.049996e-08 ✓ | 0 ✓ | 2.049996e-08 |
| body_arc_angular_error_radps | [0, 1e-06] · inclusive interval | — | 2.05e-08 ✓ | 5.551115e-17 ✓ | 2.05e-08 |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[isaac command source](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone_l2.py) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/planar-drive.json) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/c973e30df5f4d86d95128ba224101f2715abbef2/test/results/planar-drive.json)

## planar-cmd-vel · Planar chassis ROS command path

Track the straight and arc ROS commands at 60 Hz for four seconds and apply each engine’s recorded bounds for position, heading, and its additional observables.

**Agreement** no Isaac record — Isaac has no timed ROS tracking trace in the pinned evidence. Gazebo and MuJoCo pass their own ROS bounds. Gazebo measures vertical drift and MuJoCo measures linear and angular velocity errors.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| straight position | Gazebo 0.025 · strict upper bound<br>MuJoCo [0, 0.01] · inclusive interval | — | 8e-08 ✓ | 0 ✓ | 8e-08 |
| straight heading | Gazebo 0.02 · strict upper bound<br>MuJoCo [0, 1e-06] · inclusive interval | — | 0 ✓ | 0 ✓ | 0 |
| straight height | 1e-06 · strict upper bound | — | 0 ✓ | — | — |
| arc position | Gazebo 0.025 · strict upper bound<br>MuJoCo [0, 0.01] · inclusive interval | — | 0.007012332 ✓ | 0.007012265 ✓ | 6.691719e-08 |
| arc heading | Gazebo 0.02 · strict upper bound<br>MuJoCo [0, 1e-06] · inclusive interval | — | 8e-08 ✓ | 0 ✓ | 8e-08 |
| arc height | 1e-06 · strict upper bound | — | 0 ✓ | — | — |
| world_translation_linear_error_mps | [0, 1e-06] · inclusive interval | — | — | 0 ✓ | — |
| world_translation_angular_error_radps | [0, 1e-06] · inclusive interval | — | — | 0 ✓ | — |
| body_arc_linear_error_mps | [0, 1e-06] · inclusive interval | — | — | 0 ✓ | — |
| body_arc_angular_error_radps | [0, 1e-06] · inclusive interval | — | — | 5.551115e-17 ✓ | — |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/test/results/planar-cmd-vel.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/d59dbad15f43ff590ca9001c26f795abf0a46cf9/doc/experiments/charts/planar-cmd-vel.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/e2b94c33fda12235b714c6afb580c46ba312e43f/test/results/planar-cmd-vel.json) · [MuJoCo line chart](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/e2b94c33fda12235b714c6afb580c46ba312e43f/doc/experiments/charts/planar-cmd-vel.svg)
