# Three-engine physics comparison

- Isaac Sim 6.2.0 · 30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f · pinned benchmark records
- Gazebo (dartsim) · 47ef894a71eb7623bf3fc69e768c55eb5a445dd3 · {'gz_sim': '8.11.0', 'gz_physics': '7.6.0', 'physics_plugin': 'dartsim'}
- MuJoCo 3.12 · ec9b4606b63311a3682362987173f606c2e521e4 · cyc/mujoco-mujoco-scratch-b6b2e543b1e8:test
- MuJoCo hardware Linux x86-64, AMD Ryzen 9 5950X · run date 2026-12-08

Percentages in the law tables compare observations with the prediction. Δ from band is distance outside the acceptance interval. The Isaac-matched tables use the signed difference divided by the absolute Isaac value. They are informational.

## P0 — Velocity semantics

Payload travel = plate travel − v²/(2μg). Teleport travel < 5%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| payload_travel_mu_0.2_v_0.5 | Gazebo 0.93629 / MuJoCo 0.93629 | — | 0.936539 (+0.0%) ✔ | 0.935587 (-0.1%) ✔ |
| payload_travel_mu_0.2_v_1.8 | Gazebo 2.77431 / MuJoCo 2.77431 | — | 2.77521 (+0.0%) ✔ | 2.77333 (-0.0%) ✔ |
| payload_travel_mu_0.5_v_0.5 | Gazebo 0.974516 / MuJoCo 0.974516 | — | 0.974766 (+0.0%) ✔ | 0.974319 (-0.0%) ✔ |
| payload_travel_mu_0.5_v_1.8 | Gazebo 3.26972 / MuJoCo 3.26972 | — | 3.27062 (+0.0%) ✔ | 3.27029 (+0.0%) ✔ |
| teleport_mu_0.2_v_0.5 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.00%) | 1.05674e-12 (-100.0%) ✔ (full travel 0.00%) |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.84%) | 5.11941e-14 (-100.0%) ✔ (full travel 2.54%) |
| teleport_mu_0.5_v_0.5 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.00%) | 6.77905e-11 (-100.0%) ✔ (full travel 0.00%) |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 1.03%) | 5.22979e-12 (-100.0%) ✔ (full travel 2.15%) |
| **Law pass** | | **N/A** | **PASS** | **PASS** |

A mocap plate gives zero solver velocity.

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/P0.json)

[MuJoCo measurements](../test/results/P0.json)

## A-212 — Single-joint sag

Droop = mg/k within 2%. Log-log slope −1 ± 0.02. Damping spread ≤ 1%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| droop_5000 | 19.62 | 19.4323 (-1.0%) ✔ | 19.62 (+0.0%) ✔ | 19.62 (-0.0%) ✔ |
| drift_5000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_10000 | 9.81 | 9.63019 (-1.8%) ✔ | 9.81 (+0.0%) ✔ | 9.81 (-0.0%) ✔ |
| drift_10000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_100000 | 0.981 | 0.856447 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drift_100000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_500000 | 0.1962 | 0.117528 (-40.1%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.1962 (+0.0%) ✔ | 0.1962 (-0.0%) ✔ |
| drift_500000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_1000000 | 0.0981 | 0.0378668 (-61.4%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.0981 (+0.0%) ✔ | 0.0981 (-0.0%) ✔ |
| drift_1000000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| slope | [-1.02, -0.98] | -1.15592 (Δ from band -0.136) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | -1 (Δ from band +0) ✔ | -1 (Δ from band +0) ✔ |
| damping_independence | 0.000981 | 0.071615 (+7200.2%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 9.4369e-13 (-100.0%) ✔ | 1.16573e-12 (-100.0%) ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). High stiffness and damping-control droop deviate from static equilibrium.
The explicit proportional drive reproduces mg/k under each damping factor.

[Isaac measurements](../test/isaac_ref/A-212-sag.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/A-212.json)

[MuJoCo measurements](../test/results/A-212.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| points[5000].settled_position_m | 0.280568 | N/A | 0.28038 (-0.1%) |
| points[5000].droop_mm | 19.4323 | N/A | 19.62 (+1.0%) |
| points[5000].drift_mm | 0 | N/A | 0 (0.0%) |
| points[10000].settled_position_m | 0.29037 | N/A | 0.29019 (-0.1%) |
| points[10000].droop_mm | 9.63019 | N/A | 9.81 (+1.9%) |
| points[10000].drift_mm | 0 | N/A | 0 (0.0%) |
| points[100000].settled_position_m | 0.299144 | N/A | 0.299019 (-0.0%) |
| points[100000].droop_mm | 0.856447 | N/A | 0.981 (+14.5%) |
| points[100000].drift_mm | 0 | N/A | 5.55112e-14 (undefined (zero reference)) |
| points[500000].settled_position_m | 0.299882 | N/A | 0.299804 (-0.0%) |
| points[500000].droop_mm | 0.117528 | N/A | 0.1962 (+66.9%) |
| points[500000].drift_mm | 0 | N/A | 5.55112e-14 (undefined (zero reference)) |
| damping_control.fixed_stiffness | 1e+06 | N/A | 1e+06 (+0.0%) |
| damping_control.points[2×].settled_position_m | 0.299939 | N/A | 0.299902 (-0.0%) |
| damping_control.points[2×].droop_mm | 0.061202 | N/A | 0.0981 (+60.3%) |
| damping_control.points[2×].drift_mm | 0 | N/A | 5.55112e-14 (undefined (zero reference)) |
| damping_control.droop_spread_mm | 0.071615 | N/A | 420230 (+586789971.4%) |

The explicit proportional drive reproduces mg/k under each damping factor.

MuJoCo reported solver instability at gains 1e+06. Those resets leave no comparable measurement.

## A-227 — Serial sag and coupling

Joint sag = supported weight/k within 5%. Held joints deviate and recover.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| accumulation_ratio | 1 | 1.02288 (+2.3%) ✔ | 1 (+0.0%) ✔ | 1 (-0.0%) ✔ |
| moved_joint_shortfall | 29.43 | 30.3712 (+3.2%) ✔ | 29.43 (-0.0%) ✔ | 29.43 (-0.0%) ✔ |
| sag_joint_0 | 29.43 | 30.3505 (+3.1%) ✔ | 29.43 (+0.0%) ✔ | 29.43 (+0.0%) ✔ |
| drift_joint_0 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| sag_joint_1 | 19.62 | 20.0469 (+2.2%) ✔ | 19.62 (+0.0%) ✔ | 19.62 (+0.0%) ✔ |
| drift_joint_1 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| sag_joint_2 | 9.81 | 9.80922 (-0.0%) ✔ | 9.81 (+0.0%) ✔ | 9.81 (-0.0%) ✔ |
| drift_joint_2 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| transient_joint_1 | 1 | 45.2321 (+4423.2%) ✔ | 44.3455 (+4334.6%) ✔ | 44.2175 (+4321.8%) ✔ |
| residual_joint_1 | 0.05 | 0.00225008 (-95.5%) ✔ | 4.51028e-14 (-100.0%) ✔ | 8.32667e-14 (-100.0%) ✔ |
| transient_joint_2 | 1 | 29.0982 (+2809.8%) ✔ | 29.3327 (+2833.3%) ✔ | 29.1318 (+2813.2%) ✔ |
| residual_joint_2 | 0.05 | 0.00190921 (-96.2%) ✔ | 5.0307e-14 (-100.0%) ✔ | 8.84709e-14 (-100.0%) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Transient peaks are resolved at 1 ms and can differ from Isaac's 1/60 s values.

[Isaac measurements](../test/isaac_ref/A-227-multijoint.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/A-227.json)

[MuJoCo measurements](../test/results/A-227.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| chain.per_joint[0].supported_mass_kg | 15 | N/A | 15 (+0.0%) |
| chain.per_joint[0].settled_position_m | -0.0303505 | N/A | -0.02943 (+3.0%) |
| chain.per_joint[0].sag_mm | 30.3505 | N/A | 29.43 (-3.0%) |
| chain.per_joint[0].drift_mm | 0 | N/A | 0 (0.0%) |
| chain.per_joint[1].supported_mass_kg | 10 | N/A | 10 (+0.0%) |
| chain.per_joint[1].settled_position_m | -0.0200469 | N/A | -0.01962 (+2.1%) |
| chain.per_joint[1].sag_mm | 20.0469 | N/A | 19.62 (-2.1%) |
| chain.per_joint[1].drift_mm | 0 | N/A | 0 (0.0%) |
| chain.per_joint[2].supported_mass_kg | 5 | N/A | 5 (+0.0%) |
| chain.per_joint[2].settled_position_m | -0.00980922 | N/A | -0.00981 (-0.0%) |
| chain.per_joint[2].sag_mm | 9.80922 | N/A | 9.81 (+0.0%) |
| chain.per_joint[2].drift_mm | 0 | N/A | 0 (0.0%) |
| chain.cumulative_tip_error_mm | 60.2067 | N/A | 58.86 (-2.2%) |
| chain.sum_of_predicted_mm | 58.86 | N/A | 58.86 (+0.0%) |
| chain.accumulation_ratio | 1.02288 | N/A | 1 (-2.2%) |
| coupling.moved_target_m | 0.5 | N/A | 0.5 (+0.0%) |
| coupling.moved_settled_m | 0.469629 | N/A | 0.47057 (+0.2%) |
| coupling.moved_reached_mm_short | 30.3712 | N/A | 29.43 (-3.1%) |
| coupling.held_joints[0].resting_position_m | -0.0200469 | N/A | -0.01962 (+2.1%) |
| coupling.held_joints[0].peak_transient_deviation_mm | 45.2321 | N/A | 43.9212 (-2.9%) |
| coupling.held_joints[0].residual_deviation_mm | 0.00225008 | N/A | 3.46945e-15 (-100.0%) |
| coupling.held_joints[0].peak_at_time_s | 0.0666667 | N/A | 0.0666667 (+0.0%) |
| coupling.held_joints[1].resting_position_m | -0.00980922 | N/A | -0.00981 (-0.0%) |
| coupling.held_joints[1].peak_transient_deviation_mm | 29.0982 | N/A | 28.2946 (-2.8%) |
| coupling.held_joints[1].residual_deviation_mm | 0.00190921 | N/A | 3.46945e-15 (-100.0%) |
| coupling.held_joints[1].peak_at_time_s | 0.0666667 | N/A | 0.0666667 (+0.0%) |

Transient peaks are resolved at 1 ms and can differ from Isaac's 1/60 s values.

## A-216 — Trajectory tracking

RMS within 10% of the zero-order-hold ODE reference. Decade slopes −0.5 ± 0.1.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| steady_state_28647.88975654116 | 1e-06 | 5.36442e-07 (-46.4%) ✔ | — | — |
| steady_state_286478.89756541164 | 1e-06 | 2.08616e-07 (-79.1%) ✔ | — | — |
| steady_state_2864788.9756541164 | 1e-06 | 1.19209e-07 (-88.1%) ✔ | — | — |
| rms_decreases | true | [22.9285, 3.57155, 0.0750305] ✔ | [31.0077, 9.79746, 3.02804] ✔ | [31.0101, 9.79801, 3.02818] ✔ |
| repeat_rms_spread_mrad | 1e-12 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| repeat_ss_spread_mrad | 1e-12 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| ode_and_scaling | — | N/A (Isaac uses overdamping and dt = 1/60 s) | — | — |
| steady_state_500 | 1e-06 | — | 3.27516e-15 (-100.0%) ✔ | 1.9984e-15 (-100.0%) ✔ |
| steady_state_5000 | 1e-06 | — | 1.11022e-15 (-100.0%) ✔ | 1.66533e-15 (-100.0%) ✔ |
| steady_state_50000 | 1e-06 | — | 3.88578e-16 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| ode_rms_500 | Gazebo 31.0637 / MuJoCo 31.0637 | — | 31.0077 (-0.2%) ✔ | 31.0101 (-0.2%) ✔ |
| ode_rms_5000 | Gazebo 9.85308 / MuJoCo 9.85308 | — | 9.79746 (-0.6%) ✔ | 9.79801 (-0.6%) ✔ |
| ode_rms_50000 | Gazebo 3.08359 / MuJoCo 3.08359 | — | 3.02804 (-1.8%) ✔ | 3.02818 (-1.8%) ✔ |
| slope_0 | [-0.6, -0.4] | — | -0.500355 (Δ from band +0) ✔ | -0.500365 (Δ from band +0) ✔ |
| slope_1 | [-0.6, -0.4] | — | -0.509953 (Δ from band +0) ✔ | -0.509956 (Δ from band +0) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Discretization regime. Coarse steps and overdamping preclude the primary ODE and scaling checks.
Isaac 6.2.0 uses effective damping ratio 7.57 and a coarser step.
Isaac's overdamped, coarse-step tracking slope is a discretization regime.

[Isaac measurements](../test/isaac_ref/A-216-tracking.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/A-216.json)

[MuJoCo measurements](../test/results/A-216.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| stiffness_sweep[0].step.settled_rad | 0.499999 | N/A | 0.5 (+0.0%) |
| stiffness_sweep[0].step.steady_state_error_rad | 5.36442e-07 | N/A | 0 (-100.0%) |
| stiffness_sweep[0].step.overshoot_frac | -1.07288e-06 | N/A | 0 (+100.0%) |
| stiffness_sweep[0].step.settle_step | 6 | N/A | 4 (-33.3%) |
| stiffness_sweep[0].sine.max_tracking_error_mrad | 32.8407 | N/A | 18.2176 (-44.5%) |
| stiffness_sweep[0].sine.rms_tracking_error_mrad | 22.9285 | N/A | 12.7662 (-44.3%) |
| stiffness_sweep[0].sine.amplitude_ratio | 0.996054 | N/A | 0.99829 (+0.2%) |
| stiffness_sweep[0].sine.phase_lag_deg | 3 | N/A | 2.08747 (-30.4%) |
| stiffness_sweep[1].step.settled_rad | 0.5 | N/A | 0.5 (+0.0%) |
| stiffness_sweep[1].step.steady_state_error_rad | 2.08616e-07 | N/A | -3.98015e-13 (-100.0%) |
| stiffness_sweep[1].step.overshoot_frac | -4.17233e-07 | N/A | 0.859037 (+205889343.1%) |
| stiffness_sweep[1].step.settle_step | 2 | N/A | 24 (+1100.0%) |
| stiffness_sweep[1].sine.max_tracking_error_mrad | 5.07915 | N/A | 25.6976 (+405.9%) |
| stiffness_sweep[1].sine.rms_tracking_error_mrad | 3.57155 | N/A | 8.75386 (+145.1%) |
| stiffness_sweep[1].sine.amplitude_ratio | 0.999631 | N/A | 1.00005 (+0.0%) |
| stiffness_sweep[1].sine.phase_lag_deg | 0 | N/A | -1.39 (undefined (zero reference)) |
| repeatability.runs | 3 | N/A | 3 (+0.0%) |
| repeatability.rms_spread_mrad | 0 | N/A | 0 (0.0%) |
| repeatability.ss_spread_mrad | 0 | N/A | 0 (0.0%) |

Uses Isaac's stored angular gains converted to SI and the recorded overdamping.

MuJoCo reported solver instability at gains 2.86479e+06. Those resets leave no comparable measurement.

## A-219 — Drive limits

Hold at mg/k or stall under the force cap. Position overshoot ≤ 2 mm.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| held_0 | true | true ✔ | true ✔ | true ✔ |
| hold_droop_0 | 0.981 | 0.856489 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drive_force_0 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ | 98.1 (+0.0%) ✔ |
| held_1 | true | true ✔ | true ✔ | true ✔ |
| hold_droop_1 | 0.981 | 0.856489 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drive_force_1 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ | 98.1 (+0.0%) ✔ |
| lower_limit | [-2.005, -1.995] | -2 (Δ from band +0) ✔ | -2 (Δ from band +0) ✔ | -2.00021 (Δ from band +0) ✔ |
| drive_force_2 | Gazebo 49.05 / MuJoCo 49.05 | N/A (Isaac measured the joint reaction) | 49.05 (+0.0%) ✔ | 49.05 (-0.0%) ✔ |
| settled_limit | [0.498, 0.502] | 0.501322 (Δ from band +0) ✔ | 0.5 (Δ from band +0) ✔ | 0.500006 (Δ from band +0) ✔ |
| peak_limit | [0, 2] | 1.32859 (Δ from band +0) ✔ | 6.19469e-08 (Δ from band +0) ✔ | 0.283849 (Δ from band +0) ✔ |
| low_velocity_limit | [0, 0.315] | 0.326721 (Δ from band +0.0117) ✘ | 0.3 (Δ from band +0) ✔ | — |
| high_velocity_limit | 3.15 | 69.0622 (+2092.4%) ✔ | 76.2843 (+2321.7%) ✔ | — |
| iteration_independence | Isaac [0, 0.5] / MuJoCo [0, 0.01962] | 0.0980794 (Δ from band +0) ✔ | N/A (DART Dantzig is a direct solver) | 0 (Δ from band +0) ✔ |
| velocity_limit | — | — | — | N/A (MuJoCo has no joint velocity limit) |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). Held droop undershoots. Reaction-force read-back includes constraint force.
MuJoCo position constraints are soft. A tuned lane and a default lane are reported.
MuJoCo has no native joint velocity limit.

[Isaac measurements](../test/isaac_ref/A-219-limits.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/A-219.json)

[MuJoCo measurements](../test/results/A-219.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| effort_clamp.points[0].max_force_N | 1e+06 | N/A | 1e+06 (+0.0%) |
| effort_clamp.points[0].settled_position_m | 0.499144 | N/A | 0.499019 (-0.0%) |
| effort_clamp.points[0].droop_mm | 0.856489 | N/A | 0.981 (+14.5%) |
| effort_clamp.points[1].max_force_N | 117.72 | N/A | 117.72 (+0.0%) |
| effort_clamp.points[1].settled_position_m | 0.499144 | N/A | 0.499019 (-0.0%) |
| effort_clamp.points[1].droop_mm | 0.856489 | N/A | 0.981 (+14.5%) |
| effort_clamp.points[2].max_force_N | 49.05 | N/A | 49.05 (+0.0%) |
| effort_clamp.points[2].settled_position_m | -2 | N/A | -2.00046 (-0.0%) |
| effort_clamp.points[2].droop_mm | 2500 | N/A | 2500.46 (+0.0%) |
| position_limit.settled_position_m | 0.501322 | N/A | 1.03536 (+106.5%) |
| position_limit.peak_position_m | 0.501329 | N/A | 2.1871 (+336.3%) |
| position_limit.overshoot_past_limit_mm | 1.32859 | N/A | 1687.1 (+126884.2%) |
| position_limit.settled_error_from_limit_mm | 1.32191 | N/A | 535.364 (+40399.2%) |
| solver_iterations.droop_spread_mm | 0.0980794 | N/A | 0 (-100.0%) |
| solver_iterations.points[0].settled_position_m | 0.48047 | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[0].droop_mm | 19.53 | N/A | 19.62 (+0.5%) |
| solver_iterations.points[0].drift_mm | 0 | N/A | 0 (0.0%) |
| solver_iterations.points[1].settled_position_m | 0.480568 | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[1].droop_mm | 19.4319 | N/A | 19.62 (+1.0%) |
| solver_iterations.points[1].drift_mm | 0 | N/A | 0 (0.0%) |
| solver_iterations.points[2].settled_position_m | 0.480568 | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[2].droop_mm | 19.4319 | N/A | 19.62 (+1.0%) |
| solver_iterations.points[2].drift_mm | 0 | N/A | 0 (0.0%) |

MuJoCo has no native velocity clamp. Joint-stop and constraint-solver semantics differ.

## A-189 — Angular gain units

SI storage ratio = 1 ± 10⁻⁶. Effective gain = load/deflection within 1%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| stored_K_hinge_800 | 800 | 800 (+0.0%) ✔ | — | 800 (+0.0%) ✔ |
| stored_D_hinge_800 | 40 | 40 (-0.0%) ✔ | — | 40 (+0.0%) ✔ |
| stored_K_hinge_800_runtime | 800 | 800 (+0.0%) ✔ | — | — |
| stored_D_hinge_800_runtime | 40 | 40 (-0.0%) ✔ | — | — |
| stored_K_hinge_180 | 180 | 180 (+0.0%) ✔ | — | 180 (+0.0%) ✔ |
| stored_D_hinge_180 | 90 | 90 (+0.0%) ✔ | — | 90 (+0.0%) ✔ |
| stored_K_hinge_180_runtime | 180 | 180 (+0.0%) ✔ | — | — |
| stored_D_hinge_180_runtime | 90 | 90 (+0.0%) ✔ | — | — |
| stored_K_slide_800 | 800 | 800 (+0.0%) ✔ | — | 800 (+0.0%) ✔ |
| effective_gain | — | N/A (Isaac benchmark was stage-only) | — | — |
| stored_K_revolute_800 | 800 | — | 800 (+0.0%) ✔ | — |
| stored_D_revolute_800 | 40 | — | 40 (+0.0%) ✔ | — |
| stored_K_revolute_180 | 180 | — | 180 (+0.0%) ✔ | — |
| stored_D_revolute_180 | 90 | — | 90 (+0.0%) ✔ | — |
| stored_K_prismatic_800 | 800 | — | 800 (+0.0%) ✔ | — |
| stored_D_prismatic_800 | 40 | — | 40 (+0.0%) ✔ | — |
| stored_K_prismatic_180 | 180 | — | 180 (+0.0%) ✔ | — |
| stored_D_prismatic_180 | 90 | — | 90 (+0.0%) ✔ | — |
| effective_gain_0 | 800 | — | 800 (+0.0%) ✔ | 800 (+0.0%) ✔ |
| effective_gain_1 | 180 | — | 180 (+0.0%) ✔ | 180 (+0.0%) ✔ |
| effective_gain_2 | 800 | — | 800 (+0.0%) ✔ | 800 (-0.0%) ✔ |
| effective_gain_3 | 180 | — | 180 (+0.0%) ✔ | 180 (+0.0%) ✔ |
| bias_K_hinge_800 | 800 | — | — | 800 (+0.0%) ✔ |
| bias_K_hinge_180 | 180 | — | — | 180 (+0.0%) ✔ |
| stored_D_slide_800 | 40 | — | — | 40 (+0.0%) ✔ |
| bias_K_slide_800 | 800 | — | — | 800 (+0.0%) ✔ |
| stored_K_slide_180 | 180 | — | — | 180 (+0.0%) ✔ |
| stored_D_slide_180 | 90 | — | — | 90 (+0.0%) ✔ |
| bias_K_slide_180 | 180 | — | — | 180 (+0.0%) ✔ |
| range_0 | [-3.14159, -3.14159] | — | — | -3.14159 (Δ from band +0) ✔ |
| range_1 | [3.14159, 3.14159] | — | — | 3.14159 (Δ from band +0) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Gazebo's drive spec stores angular gains per radian.
Angular gains stay per radian when MJCF joint limits are authored in degrees.

[Isaac measurements](../test/isaac_ref/A-189-gain.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/A-189.json)

[MuJoCo measurements](../test/results/A-189.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| cases[import_path,hinge,800].stored_K | 13.9626 | N/A | 800 (+5629.6%) |
| cases[import_path,hinge,800].stored_D | 0.698132 | N/A | 40 (+5629.6%) |
| cases[runtime_apply_path,hinge,800].stored_K | 13.9626 | N/A | 800 (+5629.6%) |
| cases[runtime_apply_path,hinge,800].stored_D | 0.698132 | N/A | 40 (+5629.6%) |
| cases[import_path,hinge,180].stored_K | 3.14159 | N/A | 180 (+5629.6%) |
| cases[import_path,hinge,180].stored_D | 1.5708 | N/A | 90 (+5629.6%) |
| cases[runtime_apply_path,hinge,180].stored_K | 3.14159 | N/A | 180 (+5629.6%) |
| cases[runtime_apply_path,hinge,180].stored_D | 1.5708 | N/A | 90 (+5629.6%) |
| cases[drive_limits,slide,800].stored_K | 800 | N/A | 800 (+0.0%) |

MuJoCo stages expose SI gains. Isaac angular readback is converted to SI before computing deviation.

## B-215 — L2 pose tracking

Position error < 1 μm and angle error < 0.0001° with contact.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| teleport_leaf_pose | [1e-06, 0.0001, 0] | [6.10103e-08, 4.51775e-06, 16] ✔ | — | — |
| teleport_leaf_finite | true | true ✔ | — | — |
| teleport_internal_pose | [1e-06, 0.0001, 0] | [1.27689e-07, 4.51775e-06, 18] ✔ | — | — |
| teleport_internal_finite | true | true ✔ | — | — |
| teleport_base_pose | [1e-06, 0.0001, 0] | [2.40394e-07, 4.51775e-06, 40] ✔ | — | — |
| teleport_base_finite | true | true ✔ | — | — |
| teleport_odd_pose | [1e-06, 0.0001, 0] | [4.61006e-07, 4.51775e-06, 25] ✔ | — | — |
| teleport_odd_finite | true | true ✔ | — | — |
| velocity_leaf_link_pose | [1e-06, 0.0001, 0] | — | [1.40881e-10, 5.16977e-09, 5999] ✔ | [6.91102e-07, 7.8187e-08, 5959] ✔ |
| velocity_leaf_link_finite | true | — | true ✔ | true ✔ |
| velocity_internal_link_pose | [1e-06, 0.0001, 0] | — | [1.40881e-10, 5.16977e-09, 5999] ✔ | [6.91102e-07, 6.32954e-08, 5979] ✔ |
| velocity_internal_link_finite | true | — | true ✔ | true ✔ |
| velocity_base_link_pose | [1e-06, 0.0001, 0] | — | [1.4088e-10, 7.49991e-09, 5999] ✔ | [6.91102e-07, 5.8222e-09, 5959] ✔ |
| velocity_base_link_finite | true | — | true ✔ | true ✔ |
| velocity_odd_shape_pose | [1e-06, 0.0001, 0] | — | [1.34261e-10, 9.32674e-09, 6000] ✔ | [6.91102e-07, 1.96102e-08, 5957] ✔ |
| velocity_odd_shape_finite | true | — | true ✔ | true ✔ |
| teleport_leaf_link_pose | [1e-06, 0.0001, 0] | — | [1.83103e-15, 9.17412e-14, 195] ✔ | [0, 0, 190] ✔ |
| teleport_leaf_link_finite | true | — | true ✔ | true ✔ |
| teleport_internal_link_pose | [1e-06, 0.0001, 0] | — | [1.98603e-15, 9.17412e-14, 277] ✔ | [0, 0, 265] ✔ |
| teleport_internal_link_finite | true | — | true ✔ | true ✔ |
| teleport_base_link_pose | [1e-06, 0.0001, 0] | — | [2.70129e-15, 9.17412e-14, 559] ✔ | [0, 0, 557] ✔ |
| teleport_base_link_finite | true | — | true ✔ | true ✔ |
| teleport_odd_shape_pose | [1e-06, 0.0001, 0] | — | [5.40258e-15, 9.17412e-14, 299] ✔ | [0, 0, 298] ✔ |
| teleport_odd_shape_finite | true | — | true ✔ | true ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Frictional transport depends on solver velocity and geometry.

[Isaac measurements](../test/isaac_ref/B-215-hold.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/B-215.json)

[MuJoCo measurements](../test/results/B-215.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[0].shapes[leaf].max_position_error_m | 6.10103e-08 | N/A | 0 (-100.0%) |
| lanes[0].shapes[leaf].max_angle_error_deg | 4.51775e-06 | N/A | 0 (-100.0%) |
| lanes[0].shapes[leaf].contact_frames | 16 | N/A | 17 (+6.2%) |
| lanes[0].shapes[leaf].pusher_final_z_m | 0.0599999 | N/A | 0.0597242 (-0.5%) |
| lanes[0].shapes[internal].max_position_error_m | 1.27689e-07 | N/A | 0 (-100.0%) |
| lanes[0].shapes[internal].max_angle_error_deg | 4.51775e-06 | N/A | 0 (-100.0%) |
| lanes[0].shapes[internal].contact_frames | 18 | N/A | 19 (+5.6%) |
| lanes[0].shapes[internal].pusher_final_z_m | 0.0599998 | N/A | 0.0597242 (-0.5%) |
| lanes[0].shapes[base].max_position_error_m | 2.40394e-07 | N/A | 0 (-100.0%) |
| lanes[0].shapes[base].max_angle_error_deg | 4.51775e-06 | N/A | 0 (-100.0%) |
| lanes[0].shapes[base].contact_frames | 40 | N/A | 40 (+0.0%) |
| lanes[0].shapes[base].pusher_final_z_m | 0.0600001 | N/A | 0.0597242 (-0.5%) |
| lanes[0].shapes[odd].max_position_error_m | 4.61006e-07 | N/A | 0 (-100.0%) |
| lanes[0].shapes[odd].max_angle_error_deg | 4.51775e-06 | N/A | 0 (-100.0%) |
| lanes[0].shapes[odd].contact_frames | 25 | N/A | 27 (+8.0%) |
| lanes[0].shapes[odd].pusher_final_z_m | 0.0599999 | N/A | 0.0597242 (-0.5%) |

Uses the recorded zero-velocity pose setter and the same height proxy for contact frames.

## B-218 — L2 carry-speed limit

vcrit = √(2μgL), L = 1.1 m. Slip = v²/(2μg) within 10%. Supported teleport displacement < 5% of plate travel.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| critical_speed_mu_0.2 | 2.07759 | [1.8, 2.4] (-13.4%, +15.5%) ✔ | [1.97372, 2.07759] (-5.0%, -0.0%) ✔ | [1.86984, 1.97372] (-10.0%, -5.0%) ✔ |
| critical_speed_mu_0.5 | 3.28497 | [3, 3.6] (-8.7%, +9.6%) ✔ | [3, 3.12072] (-8.7%, -5.0%) ✔ | [3, 3.12072] (-8.7%, -5.0%) ✔ |
| critical_speed_mu_1.0 | 4.64564 | [3.6, 4.5] (-22.5%, -3.1%) ✔ | [4.18108, 4.41336] (-10.0%, -5.0%) ✔ | [3.9488, 4.18108] (-15.0%, -10.0%) ✔ |
| slip_mu_0.2_v_0.6 | 0.0917431 | 0.0873197 (-4.8%) ✔ | 0.0914433 (-0.3%) ✔ | 0.0930706 (+1.4%) ✔ |
| slip_mu_0.2_v_1.2 | 0.366972 | 0.360951 (-1.6%) ✔ | 0.366373 (-0.2%) ✔ | 0.37169 (+1.3%) ✔ |
| slip_mu_0.2_v_1.8 | 0.825688 | 0.823989 (-0.2%) ✔ | 0.824788 (-0.1%) ✔ | 0.838931 (+1.6%) ✔ |
| slip_mu_0.5_v_1.2 | 0.146789 | 0.137606 (-6.3%) ✔ | 0.14619 (-0.4%) ✔ | 0.147343 (+0.4%) ✔ |
| slip_mu_0.5_v_1.8 | 0.330275 | 0.317621 (-3.8%) ✔ | 0.329375 (-0.3%) ✔ | 0.332292 (+0.6%) ✔ |
| slip_mu_0.5_v_2.4 | 0.587156 | 0.572354 (-2.5%) ✔ | 0.585956 (-0.2%) ✔ | 0.5914 (+0.7%) ✔ |
| slip_mu_0.5_v_3 | 0.917431 | 0.902436 (-1.6%) ✔ | 0.915931 (-0.2%) ✔ | 0.925902 (+0.9%) ✔ |
| slip_mu_1.0_v_1.2 | 0.0733945 | 0.0622012 (-15.3%) ✘ | 0.0727956 (-0.8%) ✔ | 0.0724248 (-1.3%) ✔ |
| slip_mu_1.0_v_1.8 | 0.165138 | 0.146915 (-11.0%) ✘ | 0.164239 (-0.5%) ✔ | 0.161947 (-1.9%) ✔ |
| slip_mu_1.0_v_2.4 | 0.293578 | 0.265154 (-9.7%) ✔ | 0.292379 (-0.4%) ✔ | 0.284595 (-3.1%) ✔ |
| slip_mu_1.0_v_3 | 0.458716 | 0.411918 (-10.2%) ✘ | 0.457216 (-0.3%) ✔ | 0.434442 (-5.3%) ✔ |
| slip_mu_1.0_v_3.6 | 0.66055 | 0.579356 (-12.3%) ✘ | 0.658751 (-0.3%) ✔ | 0.604281 (-8.5%) ✔ |
| friction_monotonic | true | true ✔ | true ✔ | true ✔ |
| teleport_control | — | N/A (Isaac result contains no teleport lane) | — | — |
| slip_mu_0.2_v_1.7659555 | Gazebo 0.79475 / MuJoCo 0.79475 | — | 0.793867 (-0.1%) ✔ | 0.80766 (+1.6%) ✔ |
| slip_mu_0.2_v_1.8698353 | Gazebo 0.891 / MuJoCo 0.891 | — | 0.890065 (-0.1%) ✔ | 0.907033 (+1.8%) ✔ |
| slip_mu_0.2_v_1.973715 | 0.99275 | — | 0.987778 (-0.5%) ✔ | — |
| slip_mu_0.5_v_2.7922209 | Gazebo 0.79475 / MuJoCo 0.79475 | — | 0.793354 (-0.2%) ✔ | 0.801678 (+0.9%) ✔ |
| slip_mu_0.5_v_2.9564692 | Gazebo 0.891 / MuJoCo 0.891 | — | 0.889522 (-0.2%) ✔ | 0.899063 (+0.9%) ✔ |
| slip_mu_1.0_v_3.9487967 | Gazebo 0.79475 / MuJoCo 0.79475 | — | 0.792777 (-0.2%) ✔ | 0.721437 (-9.2%) ✔ |
| slip_mu_1.0_v_4.1810788 | 0.891 | — | 0.88891 (-0.2%) ✔ | — |
| teleport_mu_0.2_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 2.84%) | 2.91926e-11 (-100.0%) ✔ (full travel 0.32%) |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.33%) | 2.30068e-12 (-100.0%) ✔ (full travel 0.04%) |
| teleport_mu_0.5_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 8.29%) | 1.9319e-11 (-100.0%) ✔ (full travel 0.58%) |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.42%) | 2.12844e-12 (-100.0%) ✔ (full travel 0.27%) |
| teleport_mu_1.0_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 8.29%) | 3.56216e-13 (-100.0%) ✔ (full travel 1.22%) |
| teleport_mu_1.0_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.39%) | 3.95518e-14 (-100.0%) ✔ (full travel 0.28%) |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

The high-friction lag deviates from Coulomb slip. The pinned run contains no teleport control.
The pyramidal contact cone and contact softness can perturb slip near the edge.
Teleport acceptance uses peak horizontal excursion before trailing-edge overhang.

[Isaac measurements](../test/isaac_ref/B-218-carry.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/B-218.json)

[MuJoCo measurements](../test/results/B-218.json)

Gazebo teleport trace, μ = 0.5 and plate speed = 0.6 m/s.

| Event | Time (s) | Payload Δx (m) | Payload z (m) |
|---|---|---|---|
| trailing edge overhang | 2.501 | +0.000000 | 0.799999 |
| first below top support | 2.800 | -0.011759 | 0.789732 |
| first near ground | 3.178 | -0.146230 | 0.104312 |
| end | 6.000 | -0.248846 | 0.100000 |

The plate reports zero solver speed. The cube is stationary under full support. Once the trailing edge passes under the footprint, the cube tips and loses support. Edge contact and the subsequent landing account for the backward excursion. The trace shows motion has already begun before ground contact. Full-travel displacement is reported for context and excluded from the supported-phase check. A separate no-floor run reproduced the initial drift and −7° pitch at support loss.

[Gazebo control trace with and without the floor](../test/results/artifacts/gazebo-teleport-trace.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| pairs[0.2μ,0.18m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,0.18m/s].lag_m | 0.00685701 | N/A | 0.00866708 (+26.4%) |
| pairs[0.2μ,0.18m/s].plate_travel_m | 0.9 | N/A | 0.9 (+0.0%) |
| pairs[0.2μ,0.18m/s].payload_travel_m | 0.893143 | N/A | 0.891333 (-0.2%) |
| pairs[0.2μ,0.18m/s].payload_final_z_m | 0.8 | N/A | 0.799971 (-0.0%) |
| pairs[0.2μ,0.6m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,0.6m/s].lag_m | 0.0873197 | N/A | 0.0888251 (+1.7%) |
| pairs[0.2μ,0.6m/s].plate_travel_m | 3 | N/A | 3 (-0.0%) |
| pairs[0.2μ,0.6m/s].payload_travel_m | 2.91268 | N/A | 2.91117 (-0.1%) |
| pairs[0.2μ,0.6m/s].payload_final_z_m | 0.8 | N/A | 0.799906 (-0.0%) |
| pairs[0.2μ,1.2m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,1.2m/s].lag_m | 0.360951 | N/A | 0.362487 (+0.4%) |
| pairs[0.2μ,1.2m/s].plate_travel_m | 6 | N/A | 6 (-0.0%) |
| pairs[0.2μ,1.2m/s].payload_travel_m | 5.63905 | N/A | 5.63751 (-0.0%) |
| pairs[0.2μ,1.2m/s].payload_final_z_m | 0.8 | N/A | 0.799709 (-0.0%) |
| pairs[0.2μ,1.8m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,1.8m/s].lag_m | 0.823989 | N/A | 0.827608 (+0.4%) |
| pairs[0.2μ,1.8m/s].plate_travel_m | 9 | N/A | 9 (-0.0%) |
| pairs[0.2μ,1.8m/s].payload_travel_m | 8.17601 | N/A | 8.17239 (-0.0%) |
| pairs[0.2μ,1.8m/s].payload_final_z_m | 0.8 | N/A | 0.799367 (-0.1%) |
| pairs[0.2μ,2.4m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,2.4m/s].lag_m | 11.2574 | N/A | 11.0581 (-1.8%) |
| pairs[0.2μ,2.4m/s].plate_travel_m | 12 | N/A | 12 (-0.0%) |
| pairs[0.2μ,2.4m/s].payload_travel_m | 0.742632 | N/A | 0.941867 (+26.8%) |
| pairs[0.2μ,2.4m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.2μ,3m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,3m/s].lag_m | 14.4083 | N/A | 14.5873 (+1.2%) |
| pairs[0.2μ,3m/s].plate_travel_m | 15 | N/A | 15 (+0.0%) |
| pairs[0.2μ,3m/s].payload_travel_m | 0.591745 | N/A | 0.412713 (-30.3%) |
| pairs[0.2μ,3m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.2μ,3.6m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,3.6m/s].lag_m | 17.5193 | N/A | 17.7384 (+1.3%) |
| pairs[0.2μ,3.6m/s].plate_travel_m | 18 | N/A | 18 (+0.0%) |
| pairs[0.2μ,3.6m/s].payload_travel_m | 0.480665 | N/A | 0.261631 (-45.6%) |
| pairs[0.2μ,3.6m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.2μ,4.5m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,4.5m/s].lag_m | 22.0762 | N/A | 22.1 (+0.1%) |
| pairs[0.2μ,4.5m/s].plate_travel_m | 22.5 | N/A | 22.5 (+0.0%) |
| pairs[0.2μ,4.5m/s].payload_travel_m | 0.423814 | N/A | 0.39999 (-5.6%) |
| pairs[0.2μ,4.5m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.2μ,6m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,6m/s].lag_m | 29.6711 | N/A | 29.8565 (+0.6%) |
| pairs[0.2μ,6m/s].plate_travel_m | 30 | N/A | 30 (+0.0%) |
| pairs[0.2μ,6m/s].payload_travel_m | 0.328907 | N/A | 0.143501 (-56.4%) |
| pairs[0.2μ,6m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.2μ,12m/s].mu | 0.2 | N/A | 0.2 (+0.0%) |
| pairs[0.2μ,12m/s].lag_m | 59.922 | N/A | 59.6383 (-0.5%) |
| pairs[0.2μ,12m/s].plate_travel_m | 60 | N/A | 60 (+0.0%) |
| pairs[0.2μ,12m/s].payload_travel_m | 0.0780293 | N/A | 0.361663 (+363.5%) |
| pairs[0.2μ,12m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.5μ,0.18m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,0.18m/s].lag_m | 0.00201782 | N/A | 0.00250282 (+24.0%) |
| pairs[0.5μ,0.18m/s].plate_travel_m | 0.9 | N/A | 0.9 (+0.0%) |
| pairs[0.5μ,0.18m/s].payload_travel_m | 0.897982 | N/A | 0.897497 (-0.1%) |
| pairs[0.5μ,0.18m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,0.6m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,0.6m/s].lag_m | 0.0320339 | N/A | 0.0320634 (+0.1%) |
| pairs[0.5μ,0.6m/s].plate_travel_m | 3 | N/A | 3 (-0.0%) |
| pairs[0.5μ,0.6m/s].payload_travel_m | 2.96797 | N/A | 2.96794 (-0.0%) |
| pairs[0.5μ,0.6m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,1.2m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,1.2m/s].lag_m | 0.137606 | N/A | 0.139085 (+1.1%) |
| pairs[0.5μ,1.2m/s].plate_travel_m | 6 | N/A | 6 (-0.0%) |
| pairs[0.5μ,1.2m/s].payload_travel_m | 5.86239 | N/A | 5.86091 (-0.0%) |
| pairs[0.5μ,1.2m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,1.8m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,1.8m/s].lag_m | 0.317621 | N/A | 0.317799 (+0.1%) |
| pairs[0.5μ,1.8m/s].plate_travel_m | 9 | N/A | 9 (-0.0%) |
| pairs[0.5μ,1.8m/s].payload_travel_m | 8.68238 | N/A | 8.6822 (-0.0%) |
| pairs[0.5μ,1.8m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,2.4m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,2.4m/s].lag_m | 0.572354 | N/A | 0.573355 (+0.2%) |
| pairs[0.5μ,2.4m/s].plate_travel_m | 12 | N/A | 12 (-0.0%) |
| pairs[0.5μ,2.4m/s].payload_travel_m | 11.4276 | N/A | 11.4266 (-0.0%) |
| pairs[0.5μ,2.4m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,3m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,3m/s].lag_m | 0.902436 | N/A | 0.903105 (+0.1%) |
| pairs[0.5μ,3m/s].plate_travel_m | 15 | N/A | 15 (-0.0%) |
| pairs[0.5μ,3m/s].payload_travel_m | 14.0976 | N/A | 14.0969 (-0.0%) |
| pairs[0.5μ,3m/s].payload_final_z_m | 0.8 | N/A | 0.799953 (-0.0%) |
| pairs[0.5μ,3.6m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,3.6m/s].lag_m | 16.7251 | N/A | 16.6783 (-0.3%) |
| pairs[0.5μ,3.6m/s].plate_travel_m | 18 | N/A | 18 (+0.0%) |
| pairs[0.5μ,3.6m/s].payload_travel_m | 1.27486 | N/A | 1.32173 (+3.7%) |
| pairs[0.5μ,3.6m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.5μ,4.5m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,4.5m/s].lag_m | 21.5974 | N/A | 21.8821 (+1.3%) |
| pairs[0.5μ,4.5m/s].plate_travel_m | 22.5 | N/A | 22.5 (+0.0%) |
| pairs[0.5μ,4.5m/s].payload_travel_m | 0.902626 | N/A | 0.617898 (-31.5%) |
| pairs[0.5μ,4.5m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.5μ,6m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,6m/s].lag_m | 29.419 | N/A | 29.08 (-1.2%) |
| pairs[0.5μ,6m/s].plate_travel_m | 30 | N/A | 30 (+0.0%) |
| pairs[0.5μ,6m/s].payload_travel_m | 0.580994 | N/A | 0.919988 (+58.3%) |
| pairs[0.5μ,6m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[0.5μ,12m/s].mu | 0.5 | N/A | 0.5 (+0.0%) |
| pairs[0.5μ,12m/s].lag_m | 59.6627 | N/A | 57.1588 (-4.2%) |
| pairs[0.5μ,12m/s].plate_travel_m | 60 | N/A | 60 (+0.0%) |
| pairs[0.5μ,12m/s].payload_travel_m | 0.337293 | N/A | 2.84121 (+742.4%) |
| pairs[0.5μ,12m/s].payload_final_z_m | 0.1 | N/A | 0.0999527 (-0.0%) |
| pairs[1μ,0.18m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,0.18m/s].lag_m | 0.000283616 | N/A | 0.000420458 (+48.2%) |
| pairs[1μ,0.18m/s].plate_travel_m | 0.9 | N/A | 0.9 (+0.0%) |
| pairs[1μ,0.18m/s].payload_travel_m | 0.899716 | N/A | 0.89958 (-0.0%) |
| pairs[1μ,0.18m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,0.6m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,0.6m/s].lag_m | 0.012799 | N/A | 0.0141229 (+10.3%) |
| pairs[1μ,0.6m/s].plate_travel_m | 3 | N/A | 3 (-0.0%) |
| pairs[1μ,0.6m/s].payload_travel_m | 2.9872 | N/A | 2.98588 (-0.0%) |
| pairs[1μ,0.6m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,1.2m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,1.2m/s].lag_m | 0.0622012 | N/A | 0.06054 (-2.7%) |
| pairs[1μ,1.2m/s].plate_travel_m | 6 | N/A | 6 (-0.0%) |
| pairs[1μ,1.2m/s].payload_travel_m | 5.9378 | N/A | 5.93946 (+0.0%) |
| pairs[1μ,1.2m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,1.8m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,1.8m/s].lag_m | 0.146915 | N/A | 0.136727 (-6.9%) |
| pairs[1μ,1.8m/s].plate_travel_m | 9 | N/A | 9 (-0.0%) |
| pairs[1μ,1.8m/s].payload_travel_m | 8.85308 | N/A | 8.86327 (+0.1%) |
| pairs[1μ,1.8m/s].payload_final_z_m | 0.8 | N/A | 0.799723 (-0.0%) |
| pairs[1μ,2.4m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,2.4m/s].lag_m | 0.265154 | N/A | 0.263618 (-0.6%) |
| pairs[1μ,2.4m/s].plate_travel_m | 12 | N/A | 12 (-0.0%) |
| pairs[1μ,2.4m/s].payload_travel_m | 11.7348 | N/A | 11.7364 (+0.0%) |
| pairs[1μ,2.4m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,3m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,3m/s].lag_m | 0.411918 | N/A | 0.407022 (-1.2%) |
| pairs[1μ,3m/s].plate_travel_m | 15 | N/A | 15 (-0.0%) |
| pairs[1μ,3m/s].payload_travel_m | 14.5881 | N/A | 14.593 (+0.0%) |
| pairs[1μ,3m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,3.6m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,3.6m/s].lag_m | 0.579356 | N/A | 0.61365 (+5.9%) |
| pairs[1μ,3.6m/s].plate_travel_m | 18 | N/A | 18 (-0.0%) |
| pairs[1μ,3.6m/s].payload_travel_m | 17.4206 | N/A | 17.3864 (-0.2%) |
| pairs[1μ,3.6m/s].payload_final_z_m | 0.8 | N/A | 0.799724 (-0.0%) |
| pairs[1μ,4.5m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,4.5m/s].lag_m | 19.929 | N/A | 20.3315 (+2.0%) |
| pairs[1μ,4.5m/s].plate_travel_m | 22.5 | N/A | 22.5 (+0.0%) |
| pairs[1μ,4.5m/s].payload_travel_m | 2.57103 | N/A | 2.1685 (-15.7%) |
| pairs[1μ,4.5m/s].payload_final_z_m | 0.1 | N/A | 0.0997242 (-0.3%) |
| pairs[1μ,6m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,6m/s].lag_m | 28.7406 | N/A | 27.4033 (-4.7%) |
| pairs[1μ,6m/s].plate_travel_m | 30 | N/A | 30 (+0.0%) |
| pairs[1μ,6m/s].payload_travel_m | 1.25936 | N/A | 2.59669 (+106.2%) |
| pairs[1μ,6m/s].payload_final_z_m | 0.1 | N/A | 0.0997242 (-0.3%) |
| pairs[1μ,12m/s].mu | 1 | N/A | 1 (+0.0%) |
| pairs[1μ,12m/s].lag_m | 59.5023 | N/A | 51.507 (-13.4%) |
| pairs[1μ,12m/s].plate_travel_m | 60 | N/A | 60 (+0.0%) |
| pairs[1μ,12m/s].payload_travel_m | 0.497671 | N/A | 8.49303 (+1606.6%) |
| pairs[1μ,12m/s].payload_final_z_m | 0.1 | N/A | 0.0997242 (-0.3%) |
| thresholds[0.2μ].mu | 0.2 | N/A | 0.2 (+0.0%) |
| thresholds[0.2μ].carried_max_v | 1.8 | N/A | 1.8 (+0.0%) |
| thresholds[0.2μ].failed_min_v | 2.4 | N/A | 2.4 (+0.0%) |
| thresholds[0.5μ].mu | 0.5 | N/A | 0.5 (+0.0%) |
| thresholds[0.5μ].carried_max_v | 3 | N/A | 3 (+0.0%) |
| thresholds[0.5μ].failed_min_v | 3.6 | N/A | 3.6 (+0.0%) |
| thresholds[1μ].mu | 1 | N/A | 1 (+0.0%) |
| thresholds[1μ].carried_max_v | 3.6 | N/A | 3.6 (+0.0%) |
| thresholds[1μ].failed_min_v | 4.5 | N/A | 4.5 (+0.0%) |

The pyramidal contact cone and contact softness can perturb slip near the edge.
Teleport acceptance uses peak horizontal excursion before trailing-edge overhang.

## B-220 — L2 push

Plate tracking < 1 μm. Cube displacement 1.20 ± 0.02 m at 0.36–0.48 m/s.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| teleport_plate_error | 1e-06 | 6.0006e-08 (-94.0%) ✔ | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| teleport_contact_frames | 0 | 182 (Δ 182) ✔ | 1001 (Δ 1e+03) ✔ | 3034 (Δ 3.03e+03) ✔ |
| teleport_cube_height | [0.145, 0.155] | 0.150001 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| teleport_displacement | [1.18, 1.22] | 1.19333 (Δ from band +0) ✔ | — | — |
| teleport_peak_speed | [0.36, 0.48] | 0.40008 (Δ from band +0) ✔ | — | — |
| velocity_plate_error | 1e-06 | — | 4.04919e-10 (-100.0%) ✔ | 4.51844e-10 (-100.0%) ✔ |
| velocity_contact_frames | 0 | — | 3001 (Δ 3e+03) ✔ | 1542 (Δ 1.54e+03) ✔ |
| velocity_cube_height | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| velocity_displacement | [1.18, 1.22] | — | 1.21611 (Δ from band +0) ✔ | 1.21592 (Δ from band +0) ✔ |
| velocity_peak_speed | [0.36, 0.48] | — | 0.4 (Δ from band +0) ✔ | 0.458071 (Δ from band +0) ✔ |
| plate_fixed_axes | 0 | — | — | 0 (Δ 0) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

The mocap lane moves the cube by penetration recovery.

[Isaac measurements](../test/isaac_ref/B-220-push.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/47ef894a71eb7623bf3fc69e768c55eb5a445dd3/test/results/B-220.json)

[MuJoCo measurements](../test/results/B-220.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[0].plate_max_pos_error_m | 6.0006e-08 | N/A | 0 (-100.0%) |
| lanes[0].plate_max_pos_error_during_contact_m | 6.0006e-08 | N/A | 0 (-100.0%) |
| lanes[0].contact_frames | 182 | N/A | 182 (+0.0%) |
| lanes[0].cube.start_x_m | 1 | N/A | 1 (-0.0%) |
| lanes[0].cube.final_x_m | 2.19333 | N/A | 2.12516 (-3.1%) |
| lanes[0].cube.displacement_m | 1.19333 | N/A | 1.12516 (-5.7%) |
| lanes[0].cube.geometric_expected_m | 1.2 | N/A | 1.2 (+0.0%) |
| lanes[0].cube.peak_speed_mps | 0.40008 | N/A | 0.488347 (+22.1%) |
| lanes[0].cube.final_z_m | 0.150001 | N/A | 0.148127 (-1.2%) |

The mocap lane moves the cube by penetration recovery.

## C-221 — Weld give

Tree give < 1 μm. Loop give < 1 mm and mass ratio ≤ 2. Spring give = mg/k ±5%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| stable_loop_default_1kg | true | true ✔ | — | true ✔ |
| loop_static_loop_default_1kg | 0.001 | 2.38419e-08 (-100.0%) ✔ | — | 0.00036975 (-63.0%) ✔ |
| loop_follow_loop_default_1kg | [0.999, 1.001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_10kg | true | true ✔ | — | true ✔ |
| loop_static_loop_default_10kg | 0.001 | 2.38419e-08 (-100.0%) ✔ | — | 0.000367987 (-63.2%) ✔ |
| loop_follow_loop_default_10kg | [0.999, 1.001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_100kg | true | true ✔ | — | true ✔ |
| loop_static_loop_default_100kg | 0.001 | 2.38419e-08 (-100.0%) ✔ | — | 0.000368011 (-63.2%) ✔ |
| loop_follow_loop_default_100kg | [0.999, 1.001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_1000kg | true | true ✔ | — | true ✔ |
| loop_static_loop_default_1000kg | 0.001 | 2.38419e-08 (-100.0%) ✔ | — | 0.000368257 (-63.2%) ✔ |
| loop_follow_loop_default_1000kg | [0.999, 1.001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| loop_mass_independence_default | Isaac 1e-06 / MuJoCo 2 | 2.38419e-08 (-97.6%) ✔ | — | 1.00688 (-49.7%) ✔ |
| tree | — | N/A (Articulation variant failed in the backend) | — | — |
| spring_control | — | N/A (No spring control recorded) | — | — |
| stable_tree_default_1kg | true | — | — | true ✔ |
| tree_static_tree_default_1kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_1kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_1kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_10kg | true | — | — | true ✔ |
| tree_static_tree_default_10kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_10kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_10kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_100kg | true | — | — | true ✔ |
| tree_static_tree_default_100kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_100kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_100kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_1000kg | true | — | — | true ✔ |
| tree_static_tree_default_1000kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_1000kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_1000kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_ramp_1kg | true | — | — | true ✔ |
| tree_static_tree_default_ramp_1kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_ramp_1kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_ramp_1kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_ramp_10kg | true | — | — | true ✔ |
| tree_static_tree_default_ramp_10kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_ramp_10kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_ramp_10kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_ramp_100kg | true | — | — | true ✔ |
| tree_static_tree_default_ramp_100kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_ramp_100kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_ramp_100kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_tree_default_ramp_1000kg | true | — | — | true ✔ |
| tree_static_tree_default_ramp_1000kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_motion_tree_default_ramp_1000kg | 1e-06 | — | — | 1.11022e-16 (-100.0%) ✔ |
| tree_follow_tree_default_ramp_1000kg | [0.9999, 1.0001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_ramp_1kg | true | — | — | true ✔ |
| loop_static_loop_default_ramp_1kg | 0.001 | — | — | 0.00036975 (-63.0%) ✔ |
| loop_follow_loop_default_ramp_1kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_ramp_10kg | true | — | — | true ✔ |
| loop_static_loop_default_ramp_10kg | 0.001 | — | — | 0.000367987 (-63.2%) ✔ |
| loop_follow_loop_default_ramp_10kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_ramp_100kg | true | — | — | true ✔ |
| loop_static_loop_default_ramp_100kg | 0.001 | — | — | 0.000368011 (-63.2%) ✔ |
| loop_follow_loop_default_ramp_100kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_default_ramp_1000kg | true | — | — | true ✔ |
| loop_static_loop_default_ramp_1000kg | 0.001 | — | — | 0.000368257 (-63.2%) ✔ |
| loop_follow_loop_default_ramp_1000kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_1kg | true | — | — | true ✔ |
| loop_static_loop_stiff_1kg | 0.001 | — | — | 4.05251e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_1kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_10kg | true | — | — | true ✔ |
| loop_static_loop_stiff_10kg | 0.001 | — | — | 4.00787e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_10kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_100kg | true | — | — | true ✔ |
| loop_static_loop_stiff_100kg | 0.001 | — | — | 4.00377e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_100kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_1000kg | true | — | — | true ✔ |
| loop_static_loop_stiff_1000kg | 0.001 | — | — | 4.00692e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_1000kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_ramp_1kg | true | — | — | true ✔ |
| loop_static_loop_stiff_ramp_1kg | 0.001 | — | — | 4.05251e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_ramp_1kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_ramp_10kg | true | — | — | true ✔ |
| loop_static_loop_stiff_ramp_10kg | 0.001 | — | — | 4.00787e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_ramp_10kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_ramp_100kg | true | — | — | true ✔ |
| loop_static_loop_stiff_ramp_100kg | 0.001 | — | — | 4.00377e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_ramp_100kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_loop_stiff_ramp_1000kg | true | — | — | true ✔ |
| loop_static_loop_stiff_ramp_1000kg | 0.001 | — | — | 4.00692e-07 (-100.0%) ✔ |
| loop_follow_loop_stiff_ramp_1000kg | [0.999, 1.001] | — | — | 1 (Δ from band +0) ✔ |
| stable_spring_control_default_1kg | true | — | — | true ✔ |
| spring_spring_control_default_1kg | 0.000981 | — | — | 0.000981 (+0.0%) ✔ |
| stable_spring_control_default_10kg | true | — | — | true ✔ |
| spring_spring_control_default_10kg | 0.00981 | — | — | 0.00981 (+0.0%) ✔ |
| stable_spring_control_default_100kg | true | — | — | true ✔ |
| spring_spring_control_default_100kg | 0.0981 | — | — | 0.0980909 (-0.0%) ✔ |
| stable_spring_control_default_ramp_1kg | true | — | — | true ✔ |
| spring_spring_control_default_ramp_1kg | 0.000981 | — | — | 0.000981 (+0.0%) ✔ |
| stable_spring_control_default_ramp_10kg | true | — | — | true ✔ |
| spring_spring_control_default_ramp_10kg | 0.00981 | — | — | 0.00981 (+0.0%) ✔ |
| stable_spring_control_default_ramp_100kg | true | — | — | true ✔ |
| spring_spring_control_default_ramp_100kg | 0.0981 | — | — | 0.0980909 (-0.0%) ✔ |
| loop_mass_independence_default_ramp | 2 | — | — | 1.00688 (-49.7%) ✔ |
| loop_mass_independence_stiff | 1e-06 | — | — | 4.05078e-07 (-59.5%) ✔ |
| loop_mass_independence_stiff_ramp | 1e-06 | — | — | 4.05078e-07 (-59.5%) ✔ |
| spring_monotonic_default | true | — | — | true ✔ |
| spring_monotonic_default_ramp | true | — | — | true ✔ |
| **Law pass** | | **PASS** | **N/A** | **PASS** |

The reduced tree is exact. Equality-weld compliance is solver impedance.

[Isaac measurements](../test/isaac_ref/C-221-seam.json)

[MuJoCo measurements](../test/results/C-221.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[1kg].static_give_mean_m | 2.38419e-08 | N/A | 0.00067475 (+2830004.9%) |
| lanes[1kg].static_give_max_m | 2.38419e-08 | N/A | 0.000677306 (+2840726.0%) |
| lanes[1kg].motion_give_max_m | 3.58422e-07 | N/A | 0.000681228 (+189963.3%) |
| lanes[1kg].follow_ratio | 1 | N/A | 1 (+0.0%) |
| lanes[1kg].lag_m | 3.57628e-07 | N/A | 9.27963e-05 (+25847.7%) |
| lanes[1kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg].static_give_mean_m | 2.38419e-08 | N/A | 0.000675106 (+2831501.3%) |
| lanes[10kg].static_give_max_m | 2.38419e-08 | N/A | 0.000675238 (+2832054.7%) |
| lanes[10kg].motion_give_max_m | 3.58422e-07 | N/A | 0.000681395 (+190009.8%) |
| lanes[10kg].follow_ratio | 1 | N/A | 1 (+0.0%) |
| lanes[10kg].lag_m | 3.57628e-07 | N/A | 9.25929e-05 (+25790.8%) |
| lanes[10kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg].static_give_mean_m | 2.38419e-08 | N/A | 0.00067507 (+2831348.4%) |
| lanes[100kg].static_give_max_m | 2.38419e-08 | N/A | 0.000675092 (+2831441.3%) |
| lanes[100kg].motion_give_max_m | 3.58422e-07 | N/A | 0.000681393 (+190009.3%) |
| lanes[100kg].follow_ratio | 1 | N/A | 1 (+0.0%) |
| lanes[100kg].lag_m | 3.57628e-07 | N/A | 9.26137e-05 (+25796.7%) |
| lanes[100kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg].static_give_mean_m | 2.38419e-08 | N/A | 0.000675404 (+2832748.2%) |
| lanes[1000kg].static_give_max_m | 2.38419e-08 | N/A | 0.000675406 (+2832757.9%) |
| lanes[1000kg].motion_give_max_m | 3.58422e-07 | N/A | 0.000681698 (+190094.4%) |
| lanes[1000kg].follow_ratio | 1 | N/A | 1 (+0.0%) |
| lanes[1000kg].lag_m | 3.57628e-07 | N/A | 9.24235e-05 (+25743.5%) |
| lanes[1000kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg].body_travel_m | 2 | N/A | 2 (+0.0%) |

MuJoCo weld impedance allows deflection at finite compliance. Isaac's static value is near its readback floor.

## C-229 — L2 base carries a jointed arm

Jointed follow ≈ 1. Pendulum peaks match the driven ODE within 10%. Unjointed follow < 1%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| follow_0 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| ride_0 | 1e-05 | 7.29204e-07 (-92.7%) ✔ | — | 0 (-100.0%) ✔ |
| residual_0 | 0.0001 | 2.06e-06 (-97.9%) ✔ | — | 5.25557e-26 (-100.0%) ✔ |
| stable_0 | true | true ✔ | — | true ✔ |
| peak_0 | 0.00158754 | N/A (Absolute Isaac peak unexplained) | — | 0.00158754 (+0.0%) ✔ |
| follow_1 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| ride_1 | 1e-05 | 1.43244e-06 (-85.7%) ✔ | — | 0 (-100.0%) ✔ |
| residual_1 | 0.0001 | 4.76985e-06 (-95.2%) ✔ | — | 1.35722e-25 (-100.0%) ✔ |
| stable_1 | true | true ✔ | — | true ✔ |
| peak_1 | 0.00396885 | N/A (Absolute Isaac peak unexplained) | — | 0.00396883 (-0.0%) ✔ |
| follow_2 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| ride_2 | 1e-05 | 7.88474e-07 (-92.1%) ✔ | — | 0 (-100.0%) ✔ |
| residual_2 | 0.0001 | 6.16244e-07 (-99.4%) ✔ | — | 1.01206e-68 (-100.0%) ✔ |
| stable_2 | true | true ✔ | — | true ✔ |
| peak_2 | 0.000159875 | N/A (Absolute Isaac peak unexplained) | — | 0.00015995 (+0.0%) ✔ |
| follow_3 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | — | 1 (Δ from band +0) ✔ |
| ride_3 | 1e-05 | 1.81907e-06 (-81.8%) ✔ | — | 0 (-100.0%) ✔ |
| residual_3 | 0.0001 | 2.19867e-06 (-97.8%) ✔ | — | 2.5287e-68 (-100.0%) ✔ |
| stable_3 | true | true ✔ | — | true ✔ |
| peak_3 | 0.000399686 | N/A (Absolute Isaac peak unexplained) | — | 0.000399875 (+0.0%) ✔ |
| acceleration_ratio_0 | [2.4, 2.6] | 2.49971 (Δ from band +0) ✔ | — | 2.49998 (Δ from band +0) ✔ |
| acceleration_ratio_1 | [2.4, 2.6] | 2.49996 (Δ from band +0) ✔ | — | 2.5 (Δ from band +0) ✔ |
| independent_follow | 0.01 | 7.75482e-25 (-100.0%) ✔ | — | 0 (-100.0%) ✔ |
| nested_freejoint_rejected | true | — | — | true ✔ |
| **Law pass** | | **PASS** | **N/A** | **PASS** |

The solver sees the base acceleration via the applied generalized force.

[Isaac measurements](../test/isaac_ref/C-229-basecarry.json)

[MuJoCo measurements](../test/results/C-229.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| revolute[57295.78,2].accel | 2 | N/A | 2 (+0.0%) |
| revolute[57295.78,2].base_travel_m | 1 | N/A | 1 (+0.0%) |
| revolute[57295.78,2].arm_travel_m | 1 | N/A | 1 (-0.0%) |
| revolute[57295.78,2].follow_ratio | 1 | N/A | 1 (-0.0%) |
| revolute[57295.78,2].ride_error_max_m | 7.29204e-07 | N/A | 0 (-100.0%) |
| revolute[57295.78,2].peak_dev_accel_rad | 0.0087859 | N/A | 2.79214e-05 (-99.7%) |
| revolute[57295.78,2].peak_dev_decel_rad | 0.00878642 | N/A | 2.79214e-05 (-99.7%) |
| revolute[57295.78,2].residual_rad | 2.06e-06 | N/A | 8.16357e-22 (-100.0%) |
| revolute[57295.78,5].accel | 5 | N/A | 5 (+0.0%) |
| revolute[57295.78,5].base_travel_m | 2.5 | N/A | 2.5 (+0.0%) |
| revolute[57295.78,5].arm_travel_m | 2.5 | N/A | 2.5 (-0.0%) |
| revolute[57295.78,5].follow_ratio | 1 | N/A | 1 (-0.0%) |
| revolute[57295.78,5].ride_error_max_m | 1.43244e-06 | N/A | 0 (-100.0%) |
| revolute[57295.78,5].peak_dev_accel_rad | 0.0219623 | N/A | 6.98036e-05 (-99.7%) |
| revolute[57295.78,5].peak_dev_decel_rad | 0.0219636 | N/A | 6.98036e-05 (-99.7%) |
| revolute[57295.78,5].residual_rad | 4.76985e-06 | N/A | 2.04056e-21 (-100.0%) |
| revolute[572957.8,2].accel | 2 | N/A | 2 (+0.0%) |
| revolute[572957.8,2].base_travel_m | 1 | N/A | 1 (+0.0%) |
| revolute[572957.8,2].arm_travel_m | 1 | N/A | 1 (+0.0%) |
| revolute[572957.8,2].follow_ratio | 1 | N/A | 1 (+0.0%) |
| revolute[572957.8,2].ride_error_max_m | 7.88474e-07 | N/A | 0 (-100.0%) |
| revolute[572957.8,2].peak_dev_accel_rad | 0.00351599 | N/A | 4.10113e-06 (-99.9%) |
| revolute[572957.8,2].peak_dev_decel_rad | 0.00351431 | N/A | 4.10113e-06 (-99.9%) |
| revolute[572957.8,2].residual_rad | 6.16244e-07 | N/A | 1.42855e-26 (-100.0%) |
| revolute[572957.8,5].accel | 5 | N/A | 5 (+0.0%) |
| revolute[572957.8,5].base_travel_m | 2.5 | N/A | 2.5 (+0.0%) |
| revolute[572957.8,5].arm_travel_m | 2.5 | N/A | 2.5 (-0.0%) |
| revolute[572957.8,5].follow_ratio | 1 | N/A | 1 (-0.0%) |
| revolute[572957.8,5].ride_error_max_m | 1.81907e-06 | N/A | 0 (-100.0%) |
| revolute[572957.8,5].peak_dev_accel_rad | 0.00878984 | N/A | 1.02528e-05 (-99.9%) |
| revolute[572957.8,5].peak_dev_decel_rad | 0.0087858 | N/A | 1.02528e-05 (-99.9%) |
| revolute[572957.8,5].residual_rad | 2.19867e-06 | N/A | 3.57129e-26 (-100.0%) |
| hierarchy.lanes[0].base_travel_m | 2.5 | N/A | 2.5 (+0.0%) |
| hierarchy.lanes[0].arm_travel_m | -1.9387e-24 | N/A | 0 (+100.0%) |
| hierarchy.lanes[0].follow_ratio | -7.75482e-25 | N/A | 0 (+100.0%) |

Maximal-coordinate pendulum uses Isaac drive gains and the authored box inertia. USD hierarchy uses the 6.0.1 reference.

## D1 — Finite-stiffness push

Ramp lag = 2v√(m/k) ±3%. Contact back-off = (μmg+cv)/k ±15%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| control_lag_0 | 8 | 3.88745 (-51.4%) ✘ | — | 8 (+0.0%) ✔ |
| cube_travel_0 | [1.18, 1.22] | 1.20713 (Δ from band +0) ✔ | — | 1.20904 (Δ from band +0) ✔ |
| cube_height_0 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | — | 0.149983 (Δ from band +0) ✔ |
| backoff_0 | [0.423725, 0.573275] | N/A (No steady-window contact back-off) | — | 0.545628 (Δ from band +0) ✔ |
| control_lag_1 | 2.52982 | 2.39786 (-5.2%) ✘ | — | 2.52982 (+0.0%) ✔ |
| cube_travel_1 | [1.18, 1.22] | 1.20013 (Δ from band +0) ✔ | — | 1.21411 (Δ from band +0) ✔ |
| cube_height_1 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | — | 0.149983 (Δ from band +0) ✔ |
| backoff_1 | [0.0423725, 0.0573275] | N/A (No steady-window contact back-off) | — | 0.0530941 (Δ from band +0) ✔ |
| control_lag_2 | 0.8 | 0.79992 (-0.0%) ✔ | — | 0.8 (-0.0%) ✔ |
| cube_travel_2 | [1.18, 1.22] | 1.2 (Δ from band +0) ✔ | — | 1.2151 (Δ from band +0) ✔ |
| cube_height_2 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | — | 0.149983 (Δ from band +0) ✔ |
| backoff_2 | [0.00423725, 0.00573275] | N/A (No steady-window contact back-off) | — | 0.00524531 (Δ from band +0) ✔ |
| control_lag_3 | 0.252982 | 0.25314 (+0.1%) ✔ | — | 0.252982 (-0.0%) ✔ |
| cube_travel_3 | [1.18, 1.22] | 1.2004 (Δ from band +0) ✔ | — | 1.21729 (Δ from band +0) ✔ |
| cube_height_3 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | — | 0.149983 (Δ from band +0) ✔ |
| backoff_3 | [0.0002985, 0.0006985] | N/A (No steady-window contact back-off) | — | 0.000607416 (Δ from band +0) ✔ |
| control_lag_4 | 0.08 | — | — | 1.28038e-12 (-100.0%) ✔ |
| cube_travel_4 | [1.18, 1.22] | — | — | 1.21571 (Δ from band +0) ✔ |
| cube_height_4 | [0.145, 0.155] | — | — | 0.149983 (Δ from band +0) ✔ |
| backoff_4 | [0.423725, 0.573275] | — | — | 0.545636 (Δ from band +0) ✔ |
| control_lag_5 | 0.0252982 | — | — | 1.87102e-12 (-100.0%) ✔ |
| cube_travel_5 | [1.18, 1.22] | — | — | 1.2161 (Δ from band +0) ✔ |
| cube_height_5 | [0.145, 0.155] | — | — | 0.149983 (Δ from band +0) ✔ |
| backoff_5 | [0.0423725, 0.0573275] | — | — | 0.0530918 (Δ from band +0) ✔ |
| control_lag_6 | 0.008 | — | — | 1.36391e-12 (-100.0%) ✔ |
| cube_travel_6 | [1.18, 1.22] | — | — | 1.21534 (Δ from band +0) ✔ |
| cube_height_6 | [0.145, 0.155] | — | — | 0.149983 (Δ from band +0) ✔ |
| backoff_6 | [0.00423725, 0.00573275] | — | — | 0.00524243 (Δ from band +0) ✔ |
| control_lag_7 | 0.00252982 | — | — | 1.69646e-12 (-100.0%) ✔ |
| cube_travel_7 | [1.18, 1.22] | — | — | 1.21755 (Δ from band +0) ✔ |
| cube_height_7 | [0.145, 0.155] | — | — | 0.149983 (Δ from band +0) ✔ |
| backoff_7 | [0.0002985, 0.0006985] | — | — | 0.000607365 (Δ from band +0) ✔ |
| slope_noFF | [-1.1, -0.9] | — | — | -0.986551 (Δ from band +0) ✔ |
| slope_FF | [-1.1, -0.9] | — | — | -0.986586 (Δ from band +0) ✔ |
| **Law pass** | | **FAIL** | **N/A** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). Maxima include transients and do not isolate steady contact reaction.
Matched steady windows isolate cube reaction from command following.

[Isaac measurements](../test/isaac_ref/D1-l25-push.json)

[MuJoCo measurements](../test/results/D1.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| points[noFF,10000].control.max_lag_mm | 3.88745 | N/A | 2.39316 (-38.4%) |
| points[noFF,10000].cube.max_lag_mm | 3.88745 | N/A | 4.36041 (+12.2%) |
| points[noFF,10000].cube.max_contact_lag_mm | 3.0218 | N/A | 4.36041 (+44.3%) |
| points[noFF,10000].cube.max_minus_max_mm | 0 | N/A | 1.96725 (undefined (zero reference)) |
| points[noFF,10000].cube.settle_lag_mm | 0.0103891 | N/A | 0.031004 (+198.4%) |
| points[noFF,10000].cube.contact_frames | 303 | N/A | 302 (-0.3%) |
| points[noFF,10000].cube.displacement_m | 1.20713 | N/A | 1.20828 (+0.1%) |
| points[noFF,10000].cube.peak_speed_mps | 0.435226 | N/A | 0.889786 (+104.4%) |
| points[noFF,10000].cube.final_z_m | 0.15 | N/A | 0.149953 (-0.0%) |

Uses the post-step absolute maximum and settle-mean measurements. The PhysX velocity target was inert in the reference.

MuJoCo reported solver instability at gains 100000, 1e+06, 1e+07. Those resets leave no comparable measurement.

## D2 — Finite-stiffness delivery

Payload lag < 1 mm. ODE carrier error within 10% and decreasing with stiffness.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| payload_lag_0 | 1 | 0.0271104 (-97.3%) ✔ | — | 2.03126e-09 (-100.0%) ✔ |
| riding_0 | true | true ✔ | — | true ✔ |
| settle_0 | 0.001 | 0.00276168 (+176.2%) ✘ | — | 1.68754e-10 (-100.0%) ✔ |
| carrier_0 | 37.4234 | N/A (ODE reference was not measured) | — | 37.4351 (+0.0%) ✔ |
| payload_lag_1 | 1 | 153.878 (+15287.8%) ✘ | — | 5.09601e-08 (-100.0%) ✔ |
| riding_1 | true | true ✔ | — | true ✔ |
| settle_1 | 0.001 | 0.00162919 (+62.9%) ✘ | — | 1.77636e-12 (-100.0%) ✔ |
| carrier_1 | 11.8512 | N/A (ODE reference was not measured) | — | 11.852 (+0.0%) ✔ |
| payload_lag_2 | 1 | 203.589 (+20258.9%) ✘ | — | 4.49338e-08 (-100.0%) ✔ |
| riding_2 | true | true ✔ | — | true ✔ |
| settle_2 | 0.001 | 0.000627836 (-37.2%) ✔ | — | 7.10543e-12 (-100.0%) ✔ |
| carrier_2 | 3.74923 | N/A (ODE reference was not measured) | — | 3.74935 (+0.0%) ✔ |
| payload_lag_3 | 1 | 198.157 (+19715.7%) ✘ | — | 5.15978e-08 (-100.0%) ✔ |
| riding_3 | true | true ✔ | — | true ✔ |
| settle_3 | 0.001 | 0.00025034 (-75.0%) ✔ | — | 7.99361e-12 (-100.0%) ✔ |
| carrier_3 | 1.18578 | N/A (ODE reference was not measured) | — | 1.18579 (+0.0%) ✔ |
| monotonic_noFF | true | true ✔ | — | true ✔ |
| payload_lag_4 | 1 | — | — | 1.70619e-09 (-100.0%) ✔ |
| riding_4 | true | — | — | true ✔ |
| settle_4 | 0.001 | — | — | 2.06946e-10 (-100.0%) ✔ |
| carrier_4 | 0.162963 | — | — | 0.15685 (-3.8%) ✔ |
| payload_lag_5 | 1 | — | — | 1.81599e-07 (-100.0%) ✔ |
| riding_5 | true | — | — | true ✔ |
| settle_5 | 0.001 | — | — | 8.88178e-13 (-100.0%) ✔ |
| carrier_5 | 0.0162963 | — | — | 0.015802 (-3.0%) ✔ |
| payload_lag_6 | 1 | — | — | 4.51141e-08 (-100.0%) ✔ |
| riding_6 | true | — | — | true ✔ |
| settle_6 | 0.001 | — | — | 7.10543e-12 (-100.0%) ✔ |
| carrier_6 | 0.00162963 | — | — | 0.00165923 (+1.8%) ✔ |
| payload_lag_7 | 1 | — | — | 5.1732e-08 (-100.0%) ✔ |
| riding_7 | true | — | — | true ✔ |
| settle_7 | 0.001 | — | — | 7.99361e-12 (-100.0%) ✔ |
| carrier_7 | 0.000162963 | — | — | 0.000178338 (+9.4%) ✔ |
| monotonic_FF | true | — | — | true ✔ |
| **Law pass** | | **FAIL** | **N/A** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). The payload slips at high gain. A finer Isaac step reduces slip at k = 1e5.
The carry reference uses the combined slider and payload inertia.

[Isaac measurements](../test/isaac_ref/D2-l25-carry.json)

[MuJoCo measurements](../test/results/D2.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| points[noFF,10000].carrier.travel_m | 4.6875 | N/A | 4.6875 (-0.0%) |
| points[noFF,10000].carrier.err_max_mm | 14.08 | N/A | 6.37083 (-54.8%) |
| points[noFF,10000].carrier.err_plateau_mean_mm | 7.63463 | N/A | 3.53748 (-53.7%) |
| points[noFF,10000].carrier.err_settle_mm | 0.00276168 | N/A | 0.0101605 (+267.9%) |
| points[noFF,10000].payload.travel_m | 4.68747 | N/A | 4.6875 (+0.0%) |
| points[noFF,10000].payload.lag_mm | 0.0271104 | N/A | -0.0048451 (-117.9%) |
| points[noFF,10000].payload.final_z_m | 0.800002 | N/A | 0.799991 (-0.0%) |
| points[noFF,100000].carrier.travel_m | 4.6875 | N/A | 4.68744 (-0.0%) |
| points[noFF,100000].carrier.err_max_mm | 10.1984 | N/A | 19.4194 (+90.4%) |
| points[noFF,100000].carrier.err_plateau_mean_mm | 5.58908 | N/A | 10.6005 (+89.7%) |
| points[noFF,100000].carrier.err_settle_mm | 0.00162919 | N/A | 0.0449353 (+2658.1%) |
| points[noFF,100000].payload.travel_m | 4.53363 | N/A | 4.67846 (+3.2%) |
| points[noFF,100000].payload.lag_mm | 153.878 | N/A | 8.98547 (-94.2%) |
| points[noFF,100000].payload.final_z_m | 0.800007 | N/A | 0.798614 (-0.2%) |

Uses the post-step absolute tracking error and Isaac's coarse step. Coarse steps can destabilize MuJoCo's explicit stiffness.

MuJoCo reported solver instability at gains 1e+06, 1e+07. Those resets leave no comparable measurement.

## D1-viz — Push visualization

Image thresholds, trace within 3% of steady lag, and color-segmented gap.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| mean_lum_0 | [12, 245] | — | — | 128.645 (Δ from band +0) ✔ |
| nonblack_frac_0 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_0 | 10 | — | — | 57.1389 (+471.4%) ✔ |
| lum_span_0 | [40, 255] | — | — | 147.589 (Δ from band +0) ✔ |
| mean_lum_1 | [12, 245] | — | — | 128.615 (Δ from band +0) ✔ |
| nonblack_frac_1 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_1 | 10 | — | — | 57.1233 (+471.2%) ✔ |
| lum_span_1 | [40, 255] | — | — | 147 (Δ from band +0) ✔ |
| mean_lum_2 | [12, 245] | — | — | 128.602 (Δ from band +0) ✔ |
| nonblack_frac_2 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_2 | 10 | — | — | 57.1213 (+471.2%) ✔ |
| lum_span_2 | [40, 255] | — | — | 147.158 (Δ from band +0) ✔ |
| mean_lum_3 | [12, 245] | — | — | 128.59 (Δ from band +0) ✔ |
| nonblack_frac_3 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_3 | 10 | — | — | 57.1188 (+471.2%) ✔ |
| lum_span_3 | [40, 255] | — | — | 149.345 (Δ from band +0) ✔ |
| mean_lum_4 | [12, 245] | — | — | 128.572 (Δ from band +0) ✔ |
| nonblack_frac_4 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_4 | 10 | — | — | 57.1182 (+471.2%) ✔ |
| lum_span_4 | [40, 255] | — | — | 159.431 (Δ from band +0) ✔ |
| lag_4 | 8 | — | — | 8 (-0.0%) ✔ |
| gap_4 | [0.647712, 1.94314] | — | — | 1.29177 (Δ from band +0) ✔ |
| mean_lum_5 | [12, 245] | — | — | 128.55 (Δ from band +0) ✔ |
| nonblack_frac_5 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_5 | 10 | — | — | 57.1181 (+471.2%) ✔ |
| lum_span_5 | [40, 255] | — | — | 150.345 (Δ from band +0) ✔ |
| lag_5 | 8 | — | — | 8 (-0.0%) ✔ |
| gap_5 | [0.644706, 1.93412] | — | — | 1.28789 (Δ from band +0) ✔ |
| mean_lum_6 | [12, 245] | — | — | 128.549 (Δ from band +0) ✔ |
| nonblack_frac_6 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_6 | 10 | — | — | 57.1141 (+471.1%) ✔ |
| lum_span_6 | [40, 255] | — | — | 161.716 (Δ from band +0) ✔ |
| lag_6 | 8 | — | — | 8 (-0.0%) ✔ |
| gap_6 | [0.641703, 1.92511] | — | — | 1.2846 (Δ from band +0) ✔ |
| mean_lum_7 | [12, 245] | — | — | 128.547 (Δ from band +0) ✔ |
| nonblack_frac_7 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_7 | 10 | — | — | 57.1103 (+471.1%) ✔ |
| lum_span_7 | [40, 255] | — | — | 163.213 (Δ from band +0) ✔ |
| lag_7 | 8 | — | — | 8 (-0.0%) ✔ |
| gap_7 | [0.63872, 1.91616] | — | — | 1.28374 (Δ from band +0) ✔ |
| mean_lum_8 | [12, 245] | — | — | 128.525 (Δ from band +0) ✔ |
| nonblack_frac_8 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_8 | 10 | — | — | 57.1104 (+471.1%) ✔ |
| lum_span_8 | [40, 255] | — | — | 182.435 (Δ from band +0) ✔ |
| lag_8 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_8 | [0.635777, 1.90733] | — | — | 1.26391 (Δ from band +0) ✔ |
| mean_lum_9 | [12, 245] | — | — | 128.507 (Δ from band +0) ✔ |
| nonblack_frac_9 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_9 | 10 | — | — | 57.113 (+471.1%) ✔ |
| lum_span_9 | [40, 255] | — | — | 166.032 (Δ from band +0) ✔ |
| lag_9 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_9 | [0.632836, 1.89851] | — | — | 1.27237 (Δ from band +0) ✔ |
| mean_lum_10 | [12, 245] | — | — | 128.478 (Δ from band +0) ✔ |
| nonblack_frac_10 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_10 | 10 | — | — | 57.1108 (+471.1%) ✔ |
| lum_span_10 | [40, 255] | — | — | 162.673 (Δ from band +0) ✔ |
| lag_10 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_10 | [0.629933, 1.8898] | — | — | 1.2491 (Δ from band +0) ✔ |
| mean_lum_11 | [12, 245] | — | — | 128.494 (Δ from band +0) ✔ |
| nonblack_frac_11 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_11 | 10 | — | — | 57.1229 (+471.2%) ✔ |
| lum_span_11 | [40, 255] | — | — | 167.146 (Δ from band +0) ✔ |
| lag_11 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_11 | [0.627033, 1.8811] | — | — | 1.2433 (Δ from band +0) ✔ |
| mean_lum_12 | [12, 245] | — | — | 128.443 (Δ from band +0) ✔ |
| nonblack_frac_12 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_12 | 10 | — | — | 57.1512 (+471.5%) ✔ |
| lum_span_12 | [40, 255] | — | — | 164.277 (Δ from band +0) ✔ |
| lag_12 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_12 | [0.624152, 1.87246] | — | — | 1.25524 (Δ from band +0) ✔ |
| mean_lum_13 | [12, 245] | — | — | 128.423 (Δ from band +0) ✔ |
| nonblack_frac_13 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_13 | 10 | — | — | 57.1657 (+471.7%) ✔ |
| lum_span_13 | [40, 255] | — | — | 184.899 (Δ from band +0) ✔ |
| lag_13 | 8.4985 | — | — | 8.47454 (-0.3%) ✔ |
| gap_13 | [0.621308, 1.86393] | — | — | 1.23827 (Δ from band +0) ✔ |
| mean_lum_14 | [12, 245] | — | — | 128.451 (Δ from band +0) ✔ |
| nonblack_frac_14 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_14 | 10 | — | — | 57.1645 (+471.6%) ✔ |
| lum_span_14 | [40, 255] | — | — | 199.992 (Δ from band +0) ✔ |
| lag_14 | 8.4985 | — | — | 8.5641 (+0.8%) ✔ |
| gap_14 | [0.618467, 1.8554] | — | — | 1.18309 (Δ from band +0) ✔ |
| mean_lum_15 | [12, 245] | — | — | 128.484 (Δ from band +0) ✔ |
| nonblack_frac_15 | [0.5, 1] | — | — | 0.999998 (Δ from band +0) ✔ |
| channel_std_15 | 10 | — | — | 57.1674 (+471.7%) ✔ |
| lum_span_15 | [40, 255] | — | — | 203.583 (Δ from band +0) ✔ |
| lag_15 | 8.4985 | — | — | 8.53914 (+0.5%) ✔ |
| gap_15 | [0.615645, 1.84693] | — | — | 1.38358 (Δ from band +0) ✔ |
| mean_lum_16 | [12, 245] | — | — | 128.485 (Δ from band +0) ✔ |
| nonblack_frac_16 | [0.5, 1] | — | — | 0.999998 (Δ from band +0) ✔ |
| channel_std_16 | 10 | — | — | 57.1707 (+471.7%) ✔ |
| lum_span_16 | [40, 255] | — | — | 204.154 (Δ from band +0) ✔ |
| lag_16 | 8.4985 | — | — | 8.51143 (+0.2%) ✔ |
| gap_16 | [0.61286, 1.83858] | — | — | 1.29423 (Δ from band +0) ✔ |
| mean_lum_17 | [12, 245] | — | — | 128.468 (Δ from band +0) ✔ |
| nonblack_frac_17 | [0.5, 1] | — | — | 0.999992 (Δ from band +0) ✔ |
| channel_std_17 | 10 | — | — | 57.1686 (+471.7%) ✔ |
| lum_span_17 | [40, 255] | — | — | 203.626 (Δ from band +0) ✔ |
| lag_17 | 8.4985 | — | — | 8.57131 (+0.9%) ✔ |
| gap_17 | [0.610076, 1.83023] | — | — | 1.30772 (Δ from band +0) ✔ |
| mean_lum_18 | [12, 245] | — | — | 128.448 (Δ from band +0) ✔ |
| nonblack_frac_18 | [0.5, 1] | — | — | 0.999988 (Δ from band +0) ✔ |
| channel_std_18 | 10 | — | — | 57.1711 (+471.7%) ✔ |
| lum_span_18 | [40, 255] | — | — | 201.294 (Δ from band +0) ✔ |
| lag_18 | 8.4985 | — | — | 8.53637 (+0.4%) ✔ |
| gap_18 | [0.607311, 1.82193] | — | — | 1.30908 (Δ from band +0) ✔ |
| mean_lum_19 | [12, 245] | — | — | 128.438 (Δ from band +0) ✔ |
| nonblack_frac_19 | [0.5, 1] | — | — | 0.99999 (Δ from band +0) ✔ |
| channel_std_19 | 10 | — | — | 57.1725 (+471.7%) ✔ |
| lum_span_19 | [40, 255] | — | — | 202.791 (Δ from band +0) ✔ |
| lag_19 | 8.4985 | — | — | 8.55666 (+0.7%) ✔ |
| gap_19 | [0.604582, 1.81375] | — | — | 1.29955 (Δ from band +0) ✔ |
| mean_lum_20 | [12, 245] | — | — | 128.431 (Δ from band +0) ✔ |
| nonblack_frac_20 | [0.5, 1] | — | — | 0.999988 (Δ from band +0) ✔ |
| channel_std_20 | 10 | — | — | 57.1722 (+471.7%) ✔ |
| lum_span_20 | [40, 255] | — | — | 203.795 (Δ from band +0) ✔ |
| lag_20 | 8.4985 | — | — | 8.56545 (+0.8%) ✔ |
| gap_20 | [0.601854, 1.80556] | — | — | 1.30502 (Δ from band +0) ✔ |
| mean_lum_21 | [12, 245] | — | — | 128.412 (Δ from band +0) ✔ |
| nonblack_frac_21 | [0.5, 1] | — | — | 0.999985 (Δ from band +0) ✔ |
| channel_std_21 | 10 | — | — | 57.1778 (+471.8%) ✔ |
| lum_span_21 | [40, 255] | — | — | 207.366 (Δ from band +0) ✔ |
| lag_21 | 8.4985 | — | — | 8.5342 (+0.4%) ✔ |
| gap_21 | [0.599145, 1.79744] | — | — | 1.28161 (Δ from band +0) ✔ |
| mean_lum_22 | [12, 245] | — | — | 128.387 (Δ from band +0) ✔ |
| nonblack_frac_22 | [0.5, 1] | — | — | 0.999979 (Δ from band +0) ✔ |
| channel_std_22 | 10 | — | — | 57.1783 (+471.8%) ✔ |
| lum_span_22 | [40, 255] | — | — | 202.222 (Δ from band +0) ✔ |
| lag_22 | 8.4985 | — | — | 8.53075 (+0.4%) ✔ |
| gap_22 | [0.596471, 1.78941] | — | — | 1.26585 (Δ from band +0) ✔ |
| mean_lum_23 | [12, 245] | — | — | 128.352 (Δ from band +0) ✔ |
| nonblack_frac_23 | [0.5, 1] | — | — | 0.999975 (Δ from band +0) ✔ |
| channel_std_23 | 10 | — | — | 57.182 (+471.8%) ✔ |
| lum_span_23 | [40, 255] | — | — | 208.797 (Δ from band +0) ✔ |
| lag_23 | 8.4985 | — | — | 8.53292 (+0.4%) ✔ |
| gap_23 | [0.593798, 1.78139] | — | — | 1.26475 (Δ from band +0) ✔ |
| mean_lum_24 | [12, 245] | — | — | 128.319 (Δ from band +0) ✔ |
| nonblack_frac_24 | [0.5, 1] | — | — | 0.999977 (Δ from band +0) ✔ |
| channel_std_24 | 10 | — | — | 57.1845 (+471.8%) ✔ |
| lum_span_24 | [40, 255] | — | — | 211.294 (Δ from band +0) ✔ |
| lag_24 | 8.4985 | — | — | 8.54974 (+0.6%) ✔ |
| gap_24 | [0.591159, 1.77348] | — | — | 1.25784 (Δ from band +0) ✔ |
| mean_lum_25 | [12, 245] | — | — | 128.291 (Δ from band +0) ✔ |
| nonblack_frac_25 | [0.5, 1] | — | — | 0.999963 (Δ from band +0) ✔ |
| channel_std_25 | 10 | — | — | 57.1865 (+471.9%) ✔ |
| lum_span_25 | [40, 255] | — | — | 210.366 (Δ from band +0) ✔ |
| lag_25 | 8.4985 | — | — | 8.50005 (+0.0%) ✔ |
| gap_25 | [0.588522, 1.76557] | — | — | 1.25948 (Δ from band +0) ✔ |
| mean_lum_26 | [12, 245] | — | — | 128.269 (Δ from band +0) ✔ |
| nonblack_frac_26 | [0.5, 1] | — | — | 0.999971 (Δ from band +0) ✔ |
| channel_std_26 | 10 | — | — | 57.1867 (+471.9%) ✔ |
| lum_span_26 | [40, 255] | — | — | 207.583 (Δ from band +0) ✔ |
| lag_26 | 8.4985 | — | — | 8.5252 (+0.3%) ✔ |
| gap_26 | [0.585902, 1.75771] | — | — | 1.24924 (Δ from band +0) ✔ |
| mean_lum_27 | [12, 245] | — | — | 128.236 (Δ from band +0) ✔ |
| nonblack_frac_27 | [0.5, 1] | — | — | 0.999956 (Δ from band +0) ✔ |
| channel_std_27 | 10 | — | — | 57.1865 (+471.9%) ✔ |
| lum_span_27 | [40, 255] | — | — | 209.852 (Δ from band +0) ✔ |
| lag_27 | 8.4985 | — | — | 8.54512 (+0.5%) ✔ |
| gap_27 | [0.583316, 1.74995] | — | — | 1.24399 (Δ from band +0) ✔ |
| mean_lum_28 | [12, 245] | — | — | 128.188 (Δ from band +0) ✔ |
| nonblack_frac_28 | [0.5, 1] | — | — | 0.999958 (Δ from band +0) ✔ |
| channel_std_28 | 10 | — | — | 57.1852 (+471.9%) ✔ |
| lum_span_28 | [40, 255] | — | — | 207.294 (Δ from band +0) ✔ |
| lag_28 | 8.4985 | — | — | 8.57912 (+0.9%) ✔ |
| gap_28 | [0.580731, 1.74219] | — | — | 1.24447 (Δ from band +0) ✔ |
| mean_lum_29 | [12, 245] | — | — | 128.137 (Δ from band +0) ✔ |
| nonblack_frac_29 | [0.5, 1] | — | — | 0.999954 (Δ from band +0) ✔ |
| channel_std_29 | 10 | — | — | 57.1844 (+471.8%) ✔ |
| lum_span_29 | [40, 255] | — | — | 206.575 (Δ from band +0) ✔ |
| lag_29 | 8.4985 | — | — | 8.574 (+0.9%) ✔ |
| gap_29 | [0.578163, 1.73449] | — | — | 1.22969 (Δ from band +0) ✔ |
| mean_lum_30 | [12, 245] | — | — | 128.088 (Δ from band +0) ✔ |
| nonblack_frac_30 | [0.5, 1] | — | — | 0.999944 (Δ from band +0) ✔ |
| channel_std_30 | 10 | — | — | 57.1853 (+471.9%) ✔ |
| lum_span_30 | [40, 255] | — | — | 204.294 (Δ from band +0) ✔ |
| lag_30 | 8.4985 | — | — | 8.58334 (+1.0%) ✔ |
| gap_30 | [0.575627, 1.72688] | — | — | 1.21833 (Δ from band +0) ✔ |
| mean_lum_31 | [12, 245] | — | — | 128.059 (Δ from band +0) ✔ |
| nonblack_frac_31 | [0.5, 1] | — | — | 0.999932 (Δ from band +0) ✔ |
| channel_std_31 | 10 | — | — | 57.1895 (+471.9%) ✔ |
| lum_span_31 | [40, 255] | — | — | 203.294 (Δ from band +0) ✔ |
| lag_31 | 8.4985 | — | — | 8.52011 (+0.3%) ✔ |
| gap_31 | [0.573093, 1.71928] | — | — | 1.23153 (Δ from band +0) ✔ |
| mean_lum_32 | [12, 245] | — | — | 128.645 (Δ from band +0) ✔ |
| nonblack_frac_32 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_32 | 10 | — | — | 57.1389 (+471.4%) ✔ |
| lum_span_32 | [40, 255] | — | — | 147.589 (Δ from band +0) ✔ |
| mean_lum_33 | [12, 245] | — | — | 128.617 (Δ from band +0) ✔ |
| nonblack_frac_33 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_33 | 10 | — | — | 57.1291 (+471.3%) ✔ |
| lum_span_33 | [40, 255] | — | — | 147 (Δ from band +0) ✔ |
| mean_lum_34 | [12, 245] | — | — | 128.605 (Δ from band +0) ✔ |
| nonblack_frac_34 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_34 | 10 | — | — | 57.127 (+471.3%) ✔ |
| lum_span_34 | [40, 255] | — | — | 147.158 (Δ from band +0) ✔ |
| mean_lum_35 | [12, 245] | — | — | 128.593 (Δ from band +0) ✔ |
| nonblack_frac_35 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_35 | 10 | — | — | 57.1244 (+471.2%) ✔ |
| lum_span_35 | [40, 255] | — | — | 149.417 (Δ from band +0) ✔ |
| mean_lum_36 | [12, 245] | — | — | 128.575 (Δ from band +0) ✔ |
| nonblack_frac_36 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_36 | 10 | — | — | 57.1238 (+471.2%) ✔ |
| lum_span_36 | [40, 255] | — | — | 147 (Δ from band +0) ✔ |
| lag_36 | 0.8 | — | — | 0.8 (+0.0%) ✔ |
| gap_36 | 1 | — | — | 0.120495 (-88.0%) ✔ |
| mean_lum_37 | [12, 245] | — | — | 128.553 (Δ from band +0) ✔ |
| nonblack_frac_37 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_37 | 10 | — | — | 57.1237 (+471.2%) ✔ |
| lum_span_37 | [40, 255] | — | — | 149.345 (Δ from band +0) ✔ |
| lag_37 | 0.8 | — | — | 0.8 (+0.0%) ✔ |
| gap_37 | 1 | — | — | 0.136875 (-86.3%) ✔ |
| mean_lum_38 | [12, 245] | — | — | 128.551 (Δ from band +0) ✔ |
| nonblack_frac_38 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_38 | 10 | — | — | 57.1195 (+471.2%) ✔ |
| lum_span_38 | [40, 255] | — | — | 150.147 (Δ from band +0) ✔ |
| lag_38 | 0.8 | — | — | 0.8 (+0.0%) ✔ |
| gap_38 | 1 | — | — | 0.125456 (-87.5%) ✔ |
| mean_lum_39 | [12, 245] | — | — | 128.55 (Δ from band +0) ✔ |
| nonblack_frac_39 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_39 | 10 | — | — | 57.1159 (+471.2%) ✔ |
| lum_span_39 | [40, 255] | — | — | 171.291 (Δ from band +0) ✔ |
| lag_39 | 0.8 | — | — | 0.8 (+0.0%) ✔ |
| gap_39 | 1 | — | — | 0.132318 (-86.8%) ✔ |
| mean_lum_40 | [12, 245] | — | — | 128.528 (Δ from band +0) ✔ |
| nonblack_frac_40 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_40 | 10 | — | — | 57.1158 (+471.2%) ✔ |
| lum_span_40 | [40, 255] | — | — | 172.996 (Δ from band +0) ✔ |
| lag_40 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_40 | 1 | — | — | 0.12795 (-87.2%) ✔ |
| mean_lum_41 | [12, 245] | — | — | 128.513 (Δ from band +0) ✔ |
| nonblack_frac_41 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_41 | 10 | — | — | 57.1182 (+471.2%) ✔ |
| lum_span_41 | [40, 255] | — | — | 190.15 (Δ from band +0) ✔ |
| lag_41 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_41 | 1 | — | — | 0.127092 (-87.3%) ✔ |
| mean_lum_42 | [12, 245] | — | — | 128.483 (Δ from band +0) ✔ |
| nonblack_frac_42 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_42 | 10 | — | — | 57.116 (+471.2%) ✔ |
| lum_span_42 | [40, 255] | — | — | 165.766 (Δ from band +0) ✔ |
| lag_42 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_42 | 1 | — | — | 0.117621 (-88.2%) ✔ |
| mean_lum_43 | [12, 245] | — | — | 128.495 (Δ from band +0) ✔ |
| nonblack_frac_43 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_43 | 10 | — | — | 57.1281 (+471.3%) ✔ |
| lum_span_43 | [40, 255] | — | — | 171.579 (Δ from band +0) ✔ |
| lag_43 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_43 | 1 | — | — | 0.143546 (-85.6%) ✔ |
| mean_lum_44 | [12, 245] | — | — | 128.443 (Δ from band +0) ✔ |
| nonblack_frac_44 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_44 | 10 | — | — | 57.156 (+471.6%) ✔ |
| lum_span_44 | [40, 255] | — | — | 172 (Δ from band +0) ✔ |
| lag_44 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_44 | 1 | — | — | 0.131003 (-86.9%) ✔ |
| mean_lum_45 | [12, 245] | — | — | 128.431 (Δ from band +0) ✔ |
| nonblack_frac_45 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_45 | 10 | — | — | 57.1678 (+471.7%) ✔ |
| lum_span_45 | [40, 255] | — | — | 176.723 (Δ from band +0) ✔ |
| lag_45 | 0.804985 | — | — | 0.816416 (+1.4%) ✔ |
| gap_45 | 1 | — | — | 0.139439 (-86.1%) ✔ |
| mean_lum_46 | [12, 245] | — | — | 128.462 (Δ from band +0) ✔ |
| nonblack_frac_46 | [0.5, 1] | — | — | 1 (Δ from band +0) ✔ |
| channel_std_46 | 10 | — | — | 57.1668 (+471.7%) ✔ |
| lum_span_46 | [40, 255] | — | — | 196.201 (Δ from band +0) ✔ |
| lag_46 | 0.804985 | — | — | 0.802119 (-0.4%) ✔ |
| gap_46 | 1 | — | — | 0.00739372 (-99.3%) ✔ |
| mean_lum_47 | [12, 245] | — | — | 128.494 (Δ from band +0) ✔ |
| nonblack_frac_47 | [0.5, 1] | — | — | 0.999998 (Δ from band +0) ✔ |
| channel_std_47 | 10 | — | — | 57.17 (+471.7%) ✔ |
| lum_span_47 | [40, 255] | — | — | 195.932 (Δ from band +0) ✔ |
| lag_47 | 0.804985 | — | — | 0.803341 (-0.2%) ✔ |
| gap_47 | 1 | — | — | 0.0780406 (-92.2%) ✔ |
| mean_lum_48 | [12, 245] | — | — | 128.491 (Δ from band +0) ✔ |
| nonblack_frac_48 | [0.5, 1] | — | — | 0.999998 (Δ from band +0) ✔ |
| channel_std_48 | 10 | — | — | 57.1728 (+471.7%) ✔ |
| lum_span_48 | [40, 255] | — | — | 203.511 (Δ from band +0) ✔ |
| lag_48 | 0.804985 | — | — | 0.802336 (-0.3%) ✔ |
| gap_48 | 1 | — | — | 0.12835 (-87.2%) ✔ |
| mean_lum_49 | [12, 245] | — | — | 128.476 (Δ from band +0) ✔ |
| nonblack_frac_49 | [0.5, 1] | — | — | 0.999996 (Δ from band +0) ✔ |
| channel_std_49 | 10 | — | — | 57.1698 (+471.7%) ✔ |
| lum_span_49 | [40, 255] | — | — | 202.23 (Δ from band +0) ✔ |
| lag_49 | 0.804985 | — | — | 0.803147 (-0.2%) ✔ |
| gap_49 | 1 | — | — | 0.14227 (-85.8%) ✔ |
| mean_lum_50 | [12, 245] | — | — | 128.454 (Δ from band +0) ✔ |
| nonblack_frac_50 | [0.5, 1] | — | — | 0.999985 (Δ from band +0) ✔ |
| channel_std_50 | 10 | — | — | 57.1733 (+471.7%) ✔ |
| lum_span_50 | [40, 255] | — | — | 201.357 (Δ from band +0) ✔ |
| lag_50 | 0.804985 | — | — | 0.802176 (-0.3%) ✔ |
| gap_50 | 1 | — | — | 0.13208 (-86.8%) ✔ |
| mean_lum_51 | [12, 245] | — | — | 128.444 (Δ from band +0) ✔ |
| nonblack_frac_51 | [0.5, 1] | — | — | 0.999988 (Δ from band +0) ✔ |
| channel_std_51 | 10 | — | — | 57.1745 (+471.7%) ✔ |
| lum_span_51 | [40, 255] | — | — | 199.651 (Δ from band +0) ✔ |
| lag_51 | 0.804985 | — | — | 0.813302 (+1.0%) ✔ |
| gap_51 | 1 | — | — | 0.140857 (-85.9%) ✔ |
| mean_lum_52 | [12, 245] | — | — | 128.436 (Δ from band +0) ✔ |
| nonblack_frac_52 | [0.5, 1] | — | — | 0.999983 (Δ from band +0) ✔ |
| channel_std_52 | 10 | — | — | 57.1769 (+471.8%) ✔ |
| lum_span_52 | [40, 255] | — | — | 209.366 (Δ from band +0) ✔ |
| lag_52 | 0.804985 | — | — | 0.801398 (-0.4%) ✔ |
| gap_52 | 1 | — | — | 0.114693 (-88.5%) ✔ |
| mean_lum_53 | [12, 245] | — | — | 128.413 (Δ from band +0) ✔ |
| nonblack_frac_53 | [0.5, 1] | — | — | 0.999986 (Δ from band +0) ✔ |
| channel_std_53 | 10 | — | — | 57.1804 (+471.8%) ✔ |
| lum_span_53 | [40, 255] | — | — | 199.651 (Δ from band +0) ✔ |
| lag_53 | 0.804985 | — | — | 0.804082 (-0.1%) ✔ |
| gap_53 | 1 | — | — | 0.119777 (-88.0%) ✔ |
| mean_lum_54 | [12, 245] | — | — | 128.386 (Δ from band +0) ✔ |
| nonblack_frac_54 | [0.5, 1] | — | — | 0.999983 (Δ from band +0) ✔ |
| channel_std_54 | 10 | — | — | 57.1805 (+471.8%) ✔ |
| lum_span_54 | [40, 255] | — | — | 209.434 (Δ from band +0) ✔ |
| lag_54 | 0.804985 | — | — | 0.80241 (-0.3%) ✔ |
| gap_54 | 1 | — | — | 0.133966 (-86.6%) ✔ |
| mean_lum_55 | [12, 245] | — | — | 128.352 (Δ from band +0) ✔ |
| nonblack_frac_55 | [0.5, 1] | — | — | 0.999986 (Δ from band +0) ✔ |
| channel_std_55 | 10 | — | — | 57.1833 (+471.8%) ✔ |
| lum_span_55 | [40, 255] | — | — | 211.797 (Δ from band +0) ✔ |
| lag_55 | 0.804985 | — | — | 0.804024 (-0.1%) ✔ |
| gap_55 | 1 | — | — | 0.119759 (-88.0%) ✔ |
| mean_lum_56 | [12, 245] | — | — | 128.32 (Δ from band +0) ✔ |
| nonblack_frac_56 | [0.5, 1] | — | — | 0.999975 (Δ from band +0) ✔ |
| channel_std_56 | 10 | — | — | 57.1864 (+471.9%) ✔ |
| lum_span_56 | [40, 255] | — | — | 208.575 (Δ from band +0) ✔ |
| lag_56 | 0.804985 | — | — | 0.802425 (-0.3%) ✔ |
| gap_56 | 1 | — | — | 0.11518 (-88.5%) ✔ |
| mean_lum_57 | [12, 245] | — | — | 128.29 (Δ from band +0) ✔ |
| nonblack_frac_57 | [0.5, 1] | — | — | 0.999959 (Δ from band +0) ✔ |
| channel_std_57 | 10 | — | — | 57.1895 (+471.9%) ✔ |
| lum_span_57 | [40, 255] | — | — | 205.438 (Δ from band +0) ✔ |
| lag_57 | 0.804985 | — | — | 0.802154 (-0.4%) ✔ |
| gap_57 | 1 | — | — | 0.123692 (-87.6%) ✔ |
| mean_lum_58 | [12, 245] | — | — | 128.268 (Δ from band +0) ✔ |
| nonblack_frac_58 | [0.5, 1] | — | — | 0.999973 (Δ from band +0) ✔ |
| channel_std_58 | 10 | — | — | 57.1892 (+471.9%) ✔ |
| lum_span_58 | [40, 255] | — | — | 200.438 (Δ from band +0) ✔ |
| lag_58 | 0.804985 | — | — | 0.802398 (-0.3%) ✔ |
| gap_58 | 1 | — | — | 0.113189 (-88.7%) ✔ |
| mean_lum_59 | [12, 245] | — | — | 128.234 (Δ from band +0) ✔ |
| nonblack_frac_59 | [0.5, 1] | — | — | 0.999954 (Δ from band +0) ✔ |
| channel_std_59 | 10 | — | — | 57.1882 (+471.9%) ✔ |
| lum_span_59 | [40, 255] | — | — | 210.068 (Δ from band +0) ✔ |
| lag_59 | 0.804985 | — | — | 0.804171 (-0.1%) ✔ |
| gap_59 | 1 | — | — | 0.118045 (-88.2%) ✔ |
| mean_lum_60 | [12, 245] | — | — | 128.184 (Δ from band +0) ✔ |
| nonblack_frac_60 | [0.5, 1] | — | — | 0.999954 (Δ from band +0) ✔ |
| channel_std_60 | 10 | — | — | 57.1872 (+471.9%) ✔ |
| lum_span_60 | [40, 255] | — | — | 204.787 (Δ from band +0) ✔ |
| lag_60 | 0.804985 | — | — | 0.802271 (-0.3%) ✔ |
| gap_60 | 1 | — | — | 0.11417 (-88.6%) ✔ |
| mean_lum_61 | [12, 245] | — | — | 128.131 (Δ from band +0) ✔ |
| nonblack_frac_61 | [0.5, 1] | — | — | 0.999956 (Δ from band +0) ✔ |
| channel_std_61 | 10 | — | — | 57.1861 (+471.9%) ✔ |
| lum_span_61 | [40, 255] | — | — | 206.575 (Δ from band +0) ✔ |
| lag_61 | 0.804985 | — | — | 0.809749 (+0.6%) ✔ |
| gap_61 | 1 | — | — | 0.103956 (-89.6%) ✔ |
| mean_lum_62 | [12, 245] | — | — | 128.086 (Δ from band +0) ✔ |
| nonblack_frac_62 | [0.5, 1] | — | — | 0.999948 (Δ from band +0) ✔ |
| channel_std_62 | 10 | — | — | 57.1871 (+471.9%) ✔ |
| lum_span_62 | [40, 255] | — | — | 203.575 (Δ from band +0) ✔ |
| lag_62 | 0.804985 | — | — | 0.809213 (+0.5%) ✔ |
| gap_62 | 1 | — | — | 0.10876 (-89.1%) ✔ |
| mean_lum_63 | [12, 245] | — | — | 128.059 (Δ from band +0) ✔ |
| nonblack_frac_63 | [0.5, 1] | — | — | 0.999938 (Δ from band +0) ✔ |
| channel_std_63 | 10 | — | — | 57.1913 (+471.9%) ✔ |
| lum_span_63 | [40, 255] | — | — | 208.791 (Δ from band +0) ✔ |
| lag_63 | 0.804985 | — | — | 0.802275 (-0.3%) ✔ |
| gap_63 | 1 | — | — | 0.116241 (-88.4%) ✔ |
| **Law pass** | | **N/A** | **N/A** | **PASS** |

The green bar marks the commanded front face. Contact adds the steady cube reaction.

[MuJoCo measurements](../test/results/D1-viz.json)

[D1-viz.mp4](../test/results/artifacts/D1-viz.mp4) · [D1-1e+04-00.png](../test/results/artifacts/D1-frames/D1-1e+04-00.png)

## #209 — Visual and metric acceptance

Inventory, poses within 2 mm, dimensions within 1 cm, frame stats and NDC.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| inventory | true | true ✔ | — | true ✔ |
| pose_base | [0, 0.002] | 0 (Δ from band +0) ✔ | — | 0 (Δ from band +0) ✔ |
| dims_base | [0, 0.01] | 1.19209e-08 (Δ from band +0) ✔ | — | 0 (Δ from band +0) ✔ |
| ndc_base | true | true ✔ | — | true ✔ |
| mean_lum | [12, 245] | 147.22 (Δ from band +0) ✔ | — | 88.7454 (Δ from band +0) ✔ |
| nonblack_frac | [0.5, 1] | 1 (Δ from band +0) ✔ | — | 0.59862 (Δ from band +0) ✔ |
| channel_std | 10 | 32.8309 (+228.3%) ✔ | — | 84.1006 (+741.0%) ✔ |
| lum_span | [40, 255] | 177.68 (Δ from band +0) ✔ | — | 221.807 (Δ from band +0) ✔ |
| pose_mast | [0, 0.002] | — | — | 0 (Δ from band +0) ✔ |
| dims_mast | [0, 0.01] | — | — | 0 (Δ from band +0) ✔ |
| ndc_mast | true | — | — | true ✔ |
| pose_fork_left | [0, 0.002] | — | — | 0 (Δ from band +0) ✔ |
| dims_fork_left | [0, 0.01] | — | — | 0 (Δ from band +0) ✔ |
| ndc_fork_left | true | — | — | true ✔ |
| pose_fork_right | [0, 0.002] | — | — | 0 (Δ from band +0) ✔ |
| dims_fork_right | [0, 0.01] | — | — | 0 (Δ from band +0) ✔ |
| ndc_fork_right | true | — | — | true ✔ |
| **Law pass** | | **PASS** | **N/A** | **PASS** |

Two directional lights represent the key and ambient contribution.

[Isaac measurements](../test/isaac_ref/209-visual-metric.json)

[MuJoCo measurements](../test/results/209.json)

[209-frame.png](../test/results/artifacts/209-frame.png)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| inventory.cubes | 148 | N/A | 148 (+0.0%) |
| inventory.lights | 2 | N/A | 2 (+0.0%) |
| inventory.cameras | 1 | N/A | 1 (+0.0%) |
| inventory.materials | 5 | N/A | 5 (+0.0%) |
| parts[base].pose_err_m | 0 | N/A | 0 (0.0%) |
| parts[base].dim_err_m | 1.19209e-08 | N/A | 0 (-100.0%) |
| parts[base].ndc[0] | -0.0283619 | N/A | -0.0283255 (+0.1%) |
| parts[base].ndc[1] | -0.0855914 | N/A | -0.0854817 (+0.1%) |
| frame.mean_lum | 147.22 | N/A | 88.7454 (-39.7%) |
| frame.nonblack_frac | 1 | N/A | 0.59862 (-40.1%) |
| frame.channel_std | 32.8309 | N/A | 84.1006 (+156.2%) |
| frame.lum_span | 177.68 | N/A | 221.807 (+24.8%) |

Same scene and lens. Pixel statistics vary with lighting and renderer implementation.

## #94 — Model A primitive analog

Chassis track < 1 μm, lock drift < 10⁻⁶, settle < 0.05 m/s, pallet moves > 0.5 m.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| track_pos_max_m | Isaac 0.0001 / MuJoCo 1e-06 | 2.63916e-07 (-99.7%) ✔ | — | 1.17178e-07 (-88.3%) ✔ |
| track_ang_max_deg | Isaac 0.01 / MuJoCo 0.0001 | 3.41509e-06 (-100.0%) ✔ | — | 4.51792e-07 (-99.5%) ✔ |
| z_drift_m | 1e-06 | 0 (-100.0%) ✔ | — | 2.52286e-09 (-99.7%) ✔ |
| roll_max_deg | 1e-06 | 0 (-100.0%) ✔ | — | 2.98468e-08 (-97.0%) ✔ |
| pitch_max_deg | 1e-06 | 0 (-100.0%) ✔ | — | 7.79869e-08 (-92.2%) ✔ |
| pallet | 0.05 | 2.95859e-05 (-99.9%) ✔ | — | 1.00278e-11 (-100.0%) ✔ |
| light_a | 0.05 | 0 (-100.0%) ✔ | — | 1.63471e-10 (-100.0%) ✔ |
| light_b | 0.05 | 0 (-100.0%) ✔ | — | 1.63431e-10 (-100.0%) ✔ |
| medium_a | 0.05 | 0 (-100.0%) ✔ | — | 1.28797e-10 (-100.0%) ✔ |
| heavy_backstop | 0.05 | 0 (-100.0%) ✔ | — | 9.60963e-11 (-100.0%) ✔ |
| baffle_wall | 0.05 | 0 (-100.0%) ✔ | — | 1.44457e-11 (-100.0%) ✔ |
| drop_a | 0.05 | 0 (-100.0%) ✔ | — | 1.34724e-10 (-100.0%) ✔ |
| drop_b | 0.05 | 0 (-100.0%) ✔ | — | 1.34758e-10 (-100.0%) ✔ |
| drop_c | 0.05 | 0 (-100.0%) ✔ | — | 1.51666e-10 (-100.0%) ✔ |
| max_abs_coord | [0, 1000] | 6.9626 (Δ from band +0) ✔ | — | 6.89089 (Δ from band +0) ✔ |
| pallet_displacement | 0.5 | 4.80545 (+861.1%) ✔ | — | 4.76221 (+852.4%) ✔ |
| stable | true | true ✔ | — | true ✔ |
| **Law pass** | | **PASS** | **N/A** | **PASS** |

Isaac used the original USD asset. The primitive analog compares stability across different assets.
The chassis is rebuilt from primitives and the pallet mass is assumed to be 15 kg.

[Isaac measurements](../test/isaac_ref/94-modela-stability.json)

[MuJoCo measurements](../test/results/94.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| chassis.track_pos_max_m | 2.63916e-07 | N/A | 3.25069e-05 (+12217.1%) |
| chassis.track_ang_max_deg | 3.41509e-06 | N/A | 0.000124861 (+3556.2%) |
| chassis.z_drift_m | 0 | N/A | 6.353e-07 (undefined (zero reference)) |
| chassis.roll_max_deg | 0 | N/A | 1.74353e-05 (undefined (zero reference)) |
| chassis.pitch_max_deg | 0 | N/A | 1.65129e-05 (undefined (zero reference)) |
| bodies[pallet].displacement_m | 4.80545 | N/A | 4.78116 (-0.5%) |
| bodies[pallet].settle_speed_mps | 2.95859e-05 | N/A | 8.41785e-11 (-100.0%) |
| bodies[light_a].displacement_m | 0.364974 | N/A | 0.247191 (-32.3%) |
| bodies[light_a].settle_speed_mps | 0 | N/A | 5.73931e-10 (undefined (zero reference)) |
| bodies[light_b].displacement_m | 0.299176 | N/A | 0.345684 (+15.5%) |
| bodies[light_b].settle_speed_mps | 0 | N/A | 5.74412e-10 (undefined (zero reference)) |
| bodies[medium_a].displacement_m | 1.01863e-06 | N/A | 1.27851e-10 (-100.0%) |
| bodies[medium_a].settle_speed_mps | 0 | N/A | 3.95902e-10 (undefined (zero reference)) |
| bodies[heavy_backstop].displacement_m | 0.348278 | N/A | 0.917771 (+163.5%) |
| bodies[heavy_backstop].settle_speed_mps | 0 | N/A | 1.07553e-10 (undefined (zero reference)) |
| bodies[baffle_wall].displacement_m | 4.85171e-07 | N/A | 0.247516 (+51016166.9%) |
| bodies[baffle_wall].settle_speed_mps | 0 | N/A | 3.92507e-11 (undefined (zero reference)) |
| bodies[drop_a].displacement_m | 0.833741 | N/A | 3.63589e-11 (-100.0%) |
| bodies[drop_a].settle_speed_mps | 0 | N/A | 4.21395e-10 (undefined (zero reference)) |
| bodies[drop_b].displacement_m | 1.08375 | N/A | 1.05069e-10 (-100.0%) |
| bodies[drop_b].settle_speed_mps | 0 | N/A | 4.23032e-10 (undefined (zero reference)) |
| bodies[drop_c].displacement_m | 0.708741 | N/A | 9.07976e-11 (-100.0%) |
| bodies[drop_c].settle_speed_mps | 0 | N/A | 5.05678e-10 (undefined (zero reference)) |
| pallet_displacement_m | 4.80545 | N/A | 4.78116 (-0.5%) |
| max_abs_coord_m | 6.9626 | N/A | 6.9183 (-0.6%) |

Same timing, path and clutter. The primitive forklift and 15 kg pallet are approximations of the unavailable USD.

## Roll-up

| Item | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 | Behavioral agreement |
|---|---|---|---|---|
| P0 | N/A (No pinned numeric record) | PASS | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
| A-212 | FAIL | PASS | PASS | Isaac deviates. Isaac high-gain sag and damping independence deviate. |
| A-227 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| A-216 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| A-219 | FAIL | PASS | PASS | Isaac deviates. Isaac held droop and low velocity limit deviate. |
| A-189 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| B-215 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| B-218 | FAIL | PASS | PASS | Isaac deviates. Isaac high-friction slip deviates. The teleport control is available from the two ports. |
| B-220 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| C-221 | PASS | N/A (No committed peer result) | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
| C-229 | PASS | N/A (No committed peer result) | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
| D1 | FAIL | N/A (No committed peer result) | PASS | Isaac deviates. Isaac low-gain following lag deviates and contact back-off is unmeasured. |
| D2 | FAIL | N/A (No committed peer result) | PASS | Isaac deviates. Isaac high-gain runs slip and fail delivery. |
| D1-viz | N/A (No pinned numeric record) | N/A (No committed peer result) | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
| #209 | PASS | N/A (No committed peer result) | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
| #94 | PASS | N/A (No committed peer result) | PASS | Available engines pass their applicable checks. Three-engine agreement is unmeasured. |
