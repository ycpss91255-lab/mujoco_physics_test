# Three-engine physics comparison

- Isaac Sim 6.2.0 · 30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f · pinned benchmark records
- Gazebo (dartsim) · b55b286dd3abf6ed091f969ae806ceaf04d38aea · {'gz_sim': '8.11.0', 'gz_physics': '7.6.0', 'physics_plugin': 'dartsim'}
- MuJoCo 3.12 · f3b94b14e401da23c5feb88c5be5d0900b5b4b09 · cyc/mujoco-mujoco-scratch-b6b2e543b1e8:test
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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/P0.json)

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/A-212.json)

[MuJoCo measurements](../test/results/A-212.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| points[5000].settled_position_m | 0.280568 | 0.28038 (-0.1%) | 0.28038 (-0.1%) | 0.28038 (-0.1%) |
| points[5000].droop_mm | 19.4323 | 19.62 (+1.0%) | 19.62 (+1.0%) | 19.62 (+1.0%) |
| points[5000].drift_mm | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| points[10000].settled_position_m | 0.29037 | 0.29019 (-0.1%) | 0.29019 (-0.1%) | 0.29019 (-0.1%) |
| points[10000].droop_mm | 9.63019 | 9.81 (+1.9%) | 9.81 (+1.9%) | 9.81 (+1.9%) |
| points[10000].drift_mm | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| points[100000].settled_position_m | 0.299144 | 0.299019 (-0.0%) | 0.145423 (-51.4%) | 0.299019 (-0.0%) |
| points[100000].droop_mm | 0.856447 | 0.981 (+14.5%) | 154.577 (+17948.6%) | 0.981 (+14.5%) |
| points[100000].drift_mm | 0 | 0 (0.0%) | 166.667 (undefined (zero reference)) | 5.55112e-14 (undefined (zero reference)) |
| points[500000].settled_position_m | 0.299882 | 0.299804 (-0.0%) | 0.333334 (+11.2%) | 0.299804 (-0.0%) |
| points[500000].droop_mm | 0.117528 | 0.1962 (+66.9%) | -33.3337 (-28462.3%) | 0.1962 (+66.9%) |
| points[500000].drift_mm | 0 | 0 (0.0%) | 166.667 (undefined (zero reference)) | 5.55112e-14 (undefined (zero reference)) |
| points[1e+06].settled_position_m | 0.299962 | 0.299902 (-0.0%) | 0.333334 (+11.1%) | N/A |
| points[1e+06].droop_mm | 0.0378668 | 0.0981 (+159.1%) | -33.3342 (-88130.0%) | N/A |
| points[1e+06].drift_mm | 0 | 0 (0.0%) | 166.667 (undefined (zero reference)) | N/A |
| damping_control.fixed_stiffness | 1e+06 | 1e+06 (+0.0%) | 1e+06 (+0.0%) | 1e+06 (+0.0%) |
| damping_control.points[0.25×].droop_mm | -0.0104129 | 0.0981 (+1042.1%) | -33.3342 (-320022.7%) | N/A |
| damping_control.points[0.5×].droop_mm | 0.0118196 | 0.0981 (+730.0%) | -33.3342 (-282124.4%) | N/A |
| damping_control.points[1×].droop_mm | 0.0378668 | 0.0981 (+159.1%) | -33.3342 (-88130.0%) | N/A |
| damping_control.points[2×].settled_position_m | 0.299939 | N/A | N/A | 0.299902 (-0.0%) |
| damping_control.points[2×].droop_mm | 0.061202 | 0.0981 (+60.3%) | -33.3342 (-54565.8%) | 0.0981 (+60.3%) |
| damping_control.points[2×].drift_mm | 0 | N/A | N/A | 5.55112e-14 (undefined (zero reference)) |
| damping_control.droop_spread_mm | 0.071615 | 5.55112e-14 (-100.0%) | 3.07437e-06 (-100.0%) | 420230 (+586789971.4%) |
| loglog_slope | -1.15592 | -1 (+13.5%) | N/A | N/A |

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/A-227.json)

[MuJoCo measurements](../test/results/A-227.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| chain.per_joint[0].supported_mass_kg | 15 | 15 (+0.0%) | 15 (+0.0%) | 15 (+0.0%) |
| chain.per_joint[0].settled_position_m | -0.0303505 | -0.02943 (+3.0%) | -23904.1 (-78759928.4%) | -0.02943 (+3.0%) |
| chain.per_joint[0].sag_mm | 30.3505 | 29.43 (-3.0%) | 2.39041e+07 (+78759928.4%) | 29.43 (-3.0%) |
| chain.per_joint[0].drift_mm | 0 | 0 (0.0%) | 1.33216e+08 (undefined (zero reference)) | 0 (0.0%) |
| chain.per_joint[1].supported_mass_kg | 10 | 10 (+0.0%) | 10 (+0.0%) | 10 (+0.0%) |
| chain.per_joint[1].settled_position_m | -0.0200469 | -0.01962 (+2.1%) | -23442 (-116935650.7%) | -0.01962 (+2.1%) |
| chain.per_joint[1].sag_mm | 20.0469 | 19.62 (-2.1%) | 2.3442e+07 (+116935650.7%) | 19.62 (-2.1%) |
| chain.per_joint[1].drift_mm | 0 | 0 (0.0%) | 2.46947e+08 (undefined (zero reference)) | 0 (0.0%) |
| chain.per_joint[2].supported_mass_kg | 5 | 5 (+0.0%) | 5 (+0.0%) | 5 (+0.0%) |
| chain.per_joint[2].settled_position_m | -0.00980922 | -0.00981 (-0.0%) | 48342.3 (+492825708.9%) | -0.00981 (-0.0%) |
| chain.per_joint[2].sag_mm | 9.80922 | 9.81 (+0.0%) | -4.83423e+07 (-492825708.9%) | 9.81 (+0.0%) |
| chain.per_joint[2].drift_mm | 0 | 0 (0.0%) | 1.62666e+08 (undefined (zero reference)) | 0 (0.0%) |
| chain.cumulative_tip_error_mm | 60.2067 | 58.86 (-2.2%) | -996224 (-1654773.4%) | 58.86 (-2.2%) |
| chain.sum_of_predicted_mm | 58.86 | 58.86 (+0.0%) | 58.86 (+0.0%) | 58.86 (+0.0%) |
| chain.accumulation_ratio | 1.02288 | 1 (-2.2%) | -16925.3 (-1654773.4%) | 1 (-2.2%) |
| coupling.moved_target_m | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) | 0.5 (+0.0%) |
| coupling.moved_settled_m | 0.469629 | 0.47057 (+0.2%) | 56431.7 (+12016125.7%) | 0.47057 (+0.2%) |
| coupling.moved_reached_mm_short | 30.3712 | 29.43 (-3.1%) | -5.64312e+07 (-185804807.5%) | 29.43 (-3.1%) |
| coupling.held_joints[0].resting_position_m | -0.0200469 | -0.01962 (+2.1%) | -23442 (-116935650.7%) | -0.01962 (+2.1%) |
| coupling.held_joints[0].peak_transient_deviation_mm | 45.2321 | 36.0103 (-20.4%) | 1.58273e+08 (+349913494.9%) | 43.9212 (-2.9%) |
| coupling.held_joints[0].residual_deviation_mm | 0.00225008 | 6.93889e-15 (-100.0%) | 7.71663e+07 (+3429496427983.5%) | 3.46945e-15 (-100.0%) |
| coupling.held_joints[0].peak_at_time_s | 0.0666667 | 0.0666667 (+0.0%) | 7.38333 (+10975.0%) | 0.0666667 (+0.0%) |
| coupling.held_joints[1].resting_position_m | -0.00980922 | -0.00981 (-0.0%) | 48342.3 (+492825708.9%) | -0.00981 (-0.0%) |
| coupling.held_joints[1].peak_transient_deviation_mm | 29.0982 | 22.3858 (-23.1%) | 1.56993e+08 (+539526866.3%) | 28.2946 (-2.8%) |
| coupling.held_joints[1].residual_deviation_mm | 0.00190921 | 1.73472e-15 (-100.0%) | 3.93471e+07 (+2060907462857.5%) | 3.46945e-15 (-100.0%) |
| coupling.held_joints[1].peak_at_time_s | 0.0666667 | 0.0666667 (+0.0%) | 5.35 (+7925.0%) | 0.0666667 (+0.0%) |

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/A-216.json)

[MuJoCo measurements](../test/results/A-216.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| stiffness_sweep[0].step.settled_rad | 0.499999 | 0.5 (+0.0%) | -850884 (-170176995.0%) | 0.5 (+0.0%) |
| stiffness_sweep[0].step.steady_state_error_rad | 5.36442e-07 | 0 (-100.0%) | 850884 (+158616285603405.4%) | 0 (-100.0%) |
| stiffness_sweep[0].step.steady_state_error_mrad | 0.000536442 | 0 (-100.0%) | 8.50884e+08 (+158616285603405.5%) | N/A |
| stiffness_sweep[0].step.residual_drift_mrad | 0 | 0 (0.0%) | 2.77778e+09 (undefined (zero reference)) | N/A |
| stiffness_sweep[0].step.overshoot_rad | -5.36442e-07 | 0 (+100.0%) | 538005 (+100291380109518.1%) | N/A |
| stiffness_sweep[0].step.overshoot_frac | -1.07288e-06 | 0 (+100.0%) | 1.07601e+06 (+100291380109518.1%) | 0 (+100.0%) |
| stiffness_sweep[0].step.settle_step | 6 | 8 (+33.3%) | 180 (+2900.0%) | 4 (-33.3%) |
| stiffness_sweep[0].sine.max_tracking_error_mrad | 32.8407 | 44.1477 (+34.4%) | 2.23977e+09 (+6820114850.5%) | 18.2176 (-44.5%) |
| stiffness_sweep[0].sine.rms_tracking_error_mrad | 22.9285 | 30.7362 (+34.1%) | 1.62881e+09 (+7103872011.7%) | 12.7662 (-44.3%) |
| stiffness_sweep[0].sine.amplitude_ratio | 0.996054 | 0.993819 (-0.2%) | 2.64816e-10 (-100.0%) | 0.99829 (+0.2%) |
| stiffness_sweep[0].sine.phase_lag_deg | 3 | 5.06408 (+68.8%) | -90.4517 (-3115.1%) | 2.08747 (-30.4%) |
| stiffness_sweep[1].step.settled_rad | 0.5 | 0.5 (+0.0%) | 1.46772e+06 (+293544468.2%) | 0.5 (+0.0%) |
| stiffness_sweep[1].step.steady_state_error_rad | 2.08616e-07 | 0 (-100.0%) | -1.46772e+06 (-703550984714612.6%) | -3.98015e-13 (-100.0%) |
| stiffness_sweep[1].step.steady_state_error_mrad | 0.000208616 | 0 (-100.0%) | -1.46772e+09 (-703550984714612.6%) | N/A |
| stiffness_sweep[1].step.residual_drift_mrad | 0 | 0 (0.0%) | 2.77778e+09 (undefined (zero reference)) | N/A |
| stiffness_sweep[1].step.overshoot_rad | -2.08616e-07 | 0 (+100.0%) | 2.7709e+06 (+1328227730955848.8%) | N/A |
| stiffness_sweep[1].step.overshoot_frac | -4.17233e-07 | 0 (+100.0%) | 5.5418e+06 (+1328227730955848.8%) | 0.859037 (+205889343.1%) |
| stiffness_sweep[1].step.settle_step | 2 | 3 (+50.0%) | 180 (+8900.0%) | 24 (+1100.0%) |
| stiffness_sweep[1].sine.max_tracking_error_mrad | 5.07915 | 14.0322 (+176.3%) | 2.76402e+09 (+54418882197.9%) | 25.6976 (+405.9%) |
| stiffness_sweep[1].sine.rms_tracking_error_mrad | 3.57155 | 9.84241 (+175.6%) | 1.95448e+09 (+54723628184.0%) | 8.75386 (+145.1%) |
| stiffness_sweep[1].sine.amplitude_ratio | 0.999631 | 0.998875 (-0.1%) | 3.70134e-10 (-100.0%) | 1.00005 (+0.0%) |
| stiffness_sweep[1].sine.phase_lag_deg | 0 | 1.60764 (undefined (zero reference)) | 66.9631 (undefined (zero reference)) | -1.39 (undefined (zero reference)) |
| stiffness_sweep[2].step.settled_rad | 0.5 | 0.5 (-0.0%) | 1.38044e+06 (+276088241.0%) | N/A |
| stiffness_sweep[2].step.steady_state_error_rad | -1.19209e-07 | 0 (+100.0%) | -1.38044e+06 (-1157998289611454.0%) | N/A |
| stiffness_sweep[2].step.steady_state_error_mrad | -0.000119209 | 0 (+100.0%) | -1.38044e+09 (-1157998289611454.2%) | N/A |
| stiffness_sweep[2].step.residual_drift_mrad | 0 | 0 (0.0%) | 2.77778e+09 (undefined (zero reference)) | N/A |
| stiffness_sweep[2].step.overshoot_rad | 1.78814e-06 | 0 (-100.0%) | 2.72726e+06 (+152519370824763.0%) | N/A |
| stiffness_sweep[2].step.overshoot_frac | 3.57628e-06 | 0 (-100.0%) | 5.45452e+06 (+152519370824763.0%) | N/A |
| stiffness_sweep[2].step.settle_step | 0 | 2 (undefined (zero reference)) | 180 (undefined (zero reference)) | N/A |
| stiffness_sweep[2].sine.max_tracking_error_mrad | 0.10654 | 4.44051 (+4067.9%) | 2.67674e+09 (+2512423913191.1%) | N/A |
| stiffness_sweep[2].sine.rms_tracking_error_mrad | 0.0750305 | 3.12313 (+4062.5%) | 1.89409e+09 (+2524422778440.0%) | N/A |
| stiffness_sweep[2].sine.amplitude_ratio | 0.999994 | 0.999728 (-0.0%) | 3.70306e-10 (-100.0%) | N/A |
| stiffness_sweep[2].sine.phase_lag_deg | 0 | 0.508754 (undefined (zero reference)) | 67.4286 (undefined (zero reference)) | N/A |
| repeatability.runs | 3 | 3 (+0.0%) | 3 (+0.0%) | 3 (+0.0%) |
| repeatability.rms_spread_mrad | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| repeatability.ss_spread_mrad | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

Isaac 6.2.0 uses effective damping ratio 7.57 and a coarser step.
Isaac 6.2.0 uses effective damping ratio 7.57 and a coarser step.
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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/A-219.json)

[MuJoCo measurements](../test/results/A-219.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| effort_clamp.points[0].max_force_N | 1e+06 | 1e+06 (+0.0%) | 1e+06 (+0.0%) | 1e+06 (+0.0%) |
| effort_clamp.points[0].max_force_vs_load | 10193.7 | 10193.7 (+0.0%) | 10193.7 (+0.0%) | N/A |
| effort_clamp.points[0].settled_position_m | 0.499144 | 0.499019 (-0.0%) | 14.0782 (+2720.5%) | 0.499019 (-0.0%) |
| effort_clamp.points[0].droop_mm | 0.856489 | 0.981 (+14.5%) | -13578.2 (-1585431.3%) | 0.981 (+14.5%) |
| effort_clamp.points[1].max_force_N | 117.72 | 117.72 (+0.0%) | 117.72 (+0.0%) | 117.72 (+0.0%) |
| effort_clamp.points[1].max_force_vs_load | 1.2 | 1.2 (+0.0%) | 1.2 (+0.0%) | N/A |
| effort_clamp.points[1].settled_position_m | 0.499144 | 0.499019 (-0.0%) | 0.497982 (-0.2%) | 0.499019 (-0.0%) |
| effort_clamp.points[1].droop_mm | 0.856489 | 0.981 (+14.5%) | 2.01826 (+135.6%) | 0.981 (+14.5%) |
| effort_clamp.points[2].max_force_N | 49.05 | N/A | 49.05 (-0.0%) | 49.05 (+0.0%) |
| effort_clamp.points[2].max_force_vs_load | 0.5 | N/A | 0.5 (-0.0%) | N/A |
| effort_clamp.points[2].settled_position_m | -2 | N/A | -2 (-0.0%) | -2.00046 (-0.0%) |
| effort_clamp.points[2].droop_mm | 2500 | N/A | 2500 (+0.0%) | 2500.46 (+0.0%) |
| velocity_clamp.high_limit_peak_velocity_mps | 69.0622 | 37.5 (-45.7%) | 129.128 (+87.0%) | N/A |
| velocity_clamp.low_limit_peak_velocity_mps | 0.326721 | 0.3 (-8.2%) | 0.3 (-8.2%) | N/A |
| velocity_clamp.low_limit_setting_mps | 0.3 | 0.3 (+0.0%) | 0.3 (+0.0%) | N/A |
| position_limit.upper_limit_m | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) | N/A |
| position_limit.commanded_target_m | 2 | 2 (+0.0%) | 2 (+0.0%) | N/A |
| position_limit.settled_position_m | 0.501322 | 0.5 (-0.3%) | 0.5 (-0.3%) | 1.03536 (+106.5%) |
| position_limit.peak_position_m | 0.501329 | 0.5 (-0.3%) | 0.5 (-0.3%) | 2.1871 (+336.3%) |
| position_limit.overshoot_past_limit_mm | 1.32859 | 6.55867e-07 (-100.0%) | 5.05283e-06 (-100.0%) | 1687.1 (+126884.2%) |
| position_limit.settled_error_from_limit_mm | 1.32191 | 5.85554e-07 (-100.0%) | 4.16394e-06 (-100.0%) | 535.364 (+40399.2%) |
| solver_iterations.droop_spread_mm | 0.0980794 | N/A | N/A | 0 (-100.0%) |
| solver_iterations.points[0].settled_position_m | 0.48047 | N/A | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[0].droop_mm | 19.53 | N/A | N/A | 19.62 (+0.5%) |
| solver_iterations.points[0].drift_mm | 0 | N/A | N/A | 0 (0.0%) |
| solver_iterations.points[1].settled_position_m | 0.480568 | N/A | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[1].droop_mm | 19.4319 | N/A | N/A | 19.62 (+1.0%) |
| solver_iterations.points[1].drift_mm | 0 | N/A | N/A | 0 (0.0%) |
| solver_iterations.points[2].settled_position_m | 0.480568 | N/A | N/A | 0.48038 (-0.0%) |
| solver_iterations.points[2].droop_mm | 19.4319 | N/A | N/A | 19.62 (+1.0%) |
| solver_iterations.points[2].drift_mm | 0 | N/A | N/A | 0 (0.0%) |

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

The passive spring tests equilibrium droop without an actuator effort cap.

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/A-189.json)

[MuJoCo measurements](../test/results/A-189.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| cases[import_path,hinge,800].stored_K | 800 | 800 (-0.0%) | 800 (-0.0%) |
| cases[import_path,hinge,800].stored_D | 40 | 40 (+0.0%) | 40 (+0.0%) |
| cases[runtime_apply_path,hinge,800].stored_K | 800 | 800 (-0.0%) | 800 (-0.0%) |
| cases[runtime_apply_path,hinge,800].stored_D | 40 | 40 (+0.0%) | 40 (+0.0%) |
| cases[import_path,hinge,180].stored_K | 180 | 180 (-0.0%) | 180 (-0.0%) |
| cases[import_path,hinge,180].stored_D | 90 | 90 (-0.0%) | 90 (-0.0%) |
| cases[runtime_apply_path,hinge,180].stored_K | 180 | 180 (-0.0%) | 180 (-0.0%) |
| cases[runtime_apply_path,hinge,180].stored_D | 90 | 90 (-0.0%) | 90 (-0.0%) |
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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/B-215.json)

[MuJoCo measurements](../test/results/B-215.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[0].shapes[leaf].max_position_error_m | 6.10103e-08 | 1.57009e-16 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[leaf].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[leaf].contact_frames | 16 | 11 (-31.2%) | 17 (+6.2%) |
| lanes[0].shapes[leaf].pusher_final_z_m | 0.0599999 | 0.0465158 (-22.5%) | 0.0597242 (-0.5%) |
| lanes[0].shapes[internal].max_position_error_m | 1.27689e-07 | 9.15513e-16 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[internal].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[internal].contact_frames | 18 | 16 (-11.1%) | 19 (+5.6%) |
| lanes[0].shapes[internal].pusher_final_z_m | 0.0599998 | 0.0257007 (-57.2%) | 0.0597242 (-0.5%) |
| lanes[0].shapes[base].max_position_error_m | 2.40394e-07 | 1.98603e-15 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[base].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[base].contact_frames | 40 | 33 (-17.5%) | 40 (+0.0%) |
| lanes[0].shapes[base].pusher_final_z_m | 0.0600001 | -0.00458435 (-107.6%) | 0.0597242 (-0.5%) |
| lanes[0].shapes[odd].max_position_error_m | 4.61006e-07 | 3.63672e-15 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[odd].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[0].shapes[odd].contact_frames | 25 | 17 (-32.0%) | 27 (+8.0%) |
| lanes[0].shapes[odd].pusher_final_z_m | 0.0599999 | 0.0597275 (-0.5%) | 0.0597242 (-0.5%) |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/B-218.json)

[MuJoCo measurements](../test/results/B-218.json)

Gazebo teleport trace, μ = 0.5 and plate speed = 0.6 m/s.

| Event | Time (s) | Payload Δx (m) | Payload z (m) |
|---|---|---|---|
| trailing edge overhang | 2.501 | +0.000000 | 0.799999 |
| first backward velocity | 2.690 | -0.000085 | 0.799983 |
| first below top support | 2.800 | -0.011759 | 0.789732 |
| first near ground | 3.178 | -0.146230 | 0.104312 |
| end | 6.000 | -0.248846 | 0.100000 |

The plate reports zero solver speed. The cube is stationary under full support. Once the trailing edge passes under the footprint, the cube tips and loses support. Edge contact and the subsequent landing account for the backward excursion. The trace shows motion has already begun before ground contact. Full-travel displacement is reported for context and excluded from the supported-phase check. A separate no-floor run reproduced the initial drift and −7° pitch at support loss.

[Gazebo control trace with and without the floor](../test/results/artifacts/gazebo-teleport-trace.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| half_length_m | 1.1 | 1.1 (+0.0%) | N/A |
| pairs[0.2μ,0.18m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,0.18m/s].lag_m | 0.00685701 | 0.00683407 (-0.3%) | 0.00866708 (+26.4%) |
| pairs[0.2μ,0.18m/s].plate_travel_m | 0.9 | 0.9 (+0.0%) | 0.9 (+0.0%) |
| pairs[0.2μ,0.18m/s].payload_travel_m | 0.893143 | 0.893166 (+0.0%) | 0.891333 (-0.2%) |
| pairs[0.2μ,0.18m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799971 (-0.0%) |
| pairs[0.2μ,0.6m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,0.6m/s].lag_m | 0.0873197 | 0.087246 (-0.1%) | 0.0888251 (+1.7%) |
| pairs[0.2μ,0.6m/s].plate_travel_m | 3 | 3 (-0.0%) | 3 (-0.0%) |
| pairs[0.2μ,0.6m/s].payload_travel_m | 2.91268 | 2.91275 (+0.0%) | 2.91117 (-0.1%) |
| pairs[0.2μ,0.6m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799906 (-0.0%) |
| pairs[0.2μ,1.2m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,1.2m/s].lag_m | 0.360951 | 0.360682 (-0.1%) | 0.362487 (+0.4%) |
| pairs[0.2μ,1.2m/s].plate_travel_m | 6 | 6 (-0.0%) | 6 (-0.0%) |
| pairs[0.2μ,1.2m/s].payload_travel_m | 5.63905 | 5.63932 (+0.0%) | 5.63751 (-0.0%) |
| pairs[0.2μ,1.2m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799709 (-0.0%) |
| pairs[0.2μ,1.8m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,1.8m/s].lag_m | 0.823989 | 0.823354 (-0.1%) | 0.827608 (+0.4%) |
| pairs[0.2μ,1.8m/s].plate_travel_m | 9 | 9 (-0.0%) | 9 (-0.0%) |
| pairs[0.2μ,1.8m/s].payload_travel_m | 8.17601 | 8.17665 (+0.0%) | 8.17239 (-0.0%) |
| pairs[0.2μ,1.8m/s].payload_final_z_m | 0.8 | 0.79991 (-0.0%) | 0.799367 (-0.1%) |
| pairs[0.2μ,2.4m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,2.4m/s].lag_m | 11.2574 | 11.204 (-0.5%) | 11.0581 (-1.8%) |
| pairs[0.2μ,2.4m/s].plate_travel_m | 12 | 12 (-0.0%) | 12 (-0.0%) |
| pairs[0.2μ,2.4m/s].payload_travel_m | 0.742632 | 0.796033 (+7.2%) | 0.941867 (+26.8%) |
| pairs[0.2μ,2.4m/s].payload_final_z_m | 0.1 | 0.0788536 (-21.1%) | 0.0999527 (-0.0%) |
| pairs[0.2μ,3m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,3m/s].lag_m | 14.4083 | 14.3306 (-0.5%) | 14.5873 (+1.2%) |
| pairs[0.2μ,3m/s].plate_travel_m | 15 | 15 (-0.0%) | 15 (+0.0%) |
| pairs[0.2μ,3m/s].payload_travel_m | 0.591745 | 0.669436 (+13.1%) | 0.412713 (-30.3%) |
| pairs[0.2μ,3m/s].payload_final_z_m | 0.1 | 0.0756617 (-24.3%) | 0.0999527 (-0.0%) |
| pairs[0.2μ,3.6m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,3.6m/s].lag_m | 17.5193 | 17.4126 (-0.6%) | 17.7384 (+1.3%) |
| pairs[0.2μ,3.6m/s].plate_travel_m | 18 | 18 (-0.0%) | 18 (+0.0%) |
| pairs[0.2μ,3.6m/s].payload_travel_m | 0.480665 | 0.587407 (+22.2%) | 0.261631 (-45.6%) |
| pairs[0.2μ,3.6m/s].payload_final_z_m | 0.1 | 0.0792348 (-20.8%) | 0.0999527 (-0.0%) |
| pairs[0.2μ,4.5m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,4.5m/s].lag_m | 22.0762 | 21.9865 (-0.4%) | 22.1 (+0.1%) |
| pairs[0.2μ,4.5m/s].plate_travel_m | 22.5 | 22.5 (-0.0%) | 22.5 (+0.0%) |
| pairs[0.2μ,4.5m/s].payload_travel_m | 0.423814 | 0.513525 (+21.2%) | 0.39999 (-5.6%) |
| pairs[0.2μ,4.5m/s].payload_final_z_m | 0.1 | 0.0653676 (-34.6%) | 0.0999527 (-0.0%) |
| pairs[0.2μ,6m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,6m/s].lag_m | 29.6711 | 29.6298 (-0.1%) | 29.8565 (+0.6%) |
| pairs[0.2μ,6m/s].plate_travel_m | 30 | 30 (-0.0%) | 30 (+0.0%) |
| pairs[0.2μ,6m/s].payload_travel_m | 0.328907 | 0.370224 (+12.6%) | 0.143501 (-56.4%) |
| pairs[0.2μ,6m/s].payload_final_z_m | 0.1 | 0.0699528 (-30.0%) | 0.0999527 (-0.0%) |
| pairs[0.2μ,12m/s].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| pairs[0.2μ,12m/s].lag_m | 59.922 | 59.9143 (-0.0%) | 59.6383 (-0.5%) |
| pairs[0.2μ,12m/s].plate_travel_m | 60 | 60 (-0.0%) | 60 (+0.0%) |
| pairs[0.2μ,12m/s].payload_travel_m | 0.0780293 | 0.0857361 (+9.9%) | 0.361663 (+363.5%) |
| pairs[0.2μ,12m/s].payload_final_z_m | 0.1 | 0.0566197 (-43.4%) | 0.0999527 (-0.0%) |
| pairs[0.5μ,0.18m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,0.18m/s].lag_m | 0.00201782 | 0.00191364 (-5.2%) | 0.00250282 (+24.0%) |
| pairs[0.5μ,0.18m/s].plate_travel_m | 0.9 | 0.9 (+0.0%) | 0.9 (+0.0%) |
| pairs[0.5μ,0.18m/s].payload_travel_m | 0.897982 | 0.898086 (+0.0%) | 0.897497 (-0.1%) |
| pairs[0.5μ,0.18m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,0.6m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,0.6m/s].lag_m | 0.0320339 | 0.0319136 (-0.4%) | 0.0320634 (+0.1%) |
| pairs[0.5μ,0.6m/s].plate_travel_m | 3 | 3 (-0.0%) | 3 (-0.0%) |
| pairs[0.5μ,0.6m/s].payload_travel_m | 2.96797 | 2.96809 (+0.0%) | 2.96794 (-0.0%) |
| pairs[0.5μ,0.6m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,1.2m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,1.2m/s].lag_m | 0.137606 | 0.137456 (-0.1%) | 0.139085 (+1.1%) |
| pairs[0.5μ,1.2m/s].plate_travel_m | 6 | 6 (-0.0%) | 6 (-0.0%) |
| pairs[0.5μ,1.2m/s].payload_travel_m | 5.86239 | 5.86254 (+0.0%) | 5.86091 (-0.0%) |
| pairs[0.5μ,1.2m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,1.8m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,1.8m/s].lag_m | 0.317621 | 0.3173 (-0.1%) | 0.317799 (+0.1%) |
| pairs[0.5μ,1.8m/s].plate_travel_m | 9 | 9 (-0.0%) | 9 (-0.0%) |
| pairs[0.5μ,1.8m/s].payload_travel_m | 8.68238 | 8.6827 (+0.0%) | 8.6822 (-0.0%) |
| pairs[0.5μ,1.8m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,2.4m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,2.4m/s].lag_m | 0.572354 | 0.571916 (-0.1%) | 0.573355 (+0.2%) |
| pairs[0.5μ,2.4m/s].plate_travel_m | 12 | 12 (-0.0%) | 12 (-0.0%) |
| pairs[0.5μ,2.4m/s].payload_travel_m | 11.4276 | 11.4281 (+0.0%) | 11.4266 (-0.0%) |
| pairs[0.5μ,2.4m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,3m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,3m/s].lag_m | 0.902436 | 0.901706 (-0.1%) | 0.903105 (+0.1%) |
| pairs[0.5μ,3m/s].plate_travel_m | 15 | 15 (-0.0%) | 15 (-0.0%) |
| pairs[0.5μ,3m/s].payload_travel_m | 14.0976 | 14.0983 (+0.0%) | 14.0969 (-0.0%) |
| pairs[0.5μ,3m/s].payload_final_z_m | 0.8 | 0.799909 (-0.0%) | 0.799953 (-0.0%) |
| pairs[0.5μ,3.6m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,3.6m/s].lag_m | 16.7251 | 16.7206 (-0.0%) | 16.6783 (-0.3%) |
| pairs[0.5μ,3.6m/s].plate_travel_m | 18 | 18 (-0.0%) | 18 (+0.0%) |
| pairs[0.5μ,3.6m/s].payload_travel_m | 1.27486 | 1.27935 (+0.4%) | 1.32173 (+3.7%) |
| pairs[0.5μ,3.6m/s].payload_final_z_m | 0.1 | 0.0887544 (-11.2%) | 0.0999527 (-0.0%) |
| pairs[0.5μ,4.5m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,4.5m/s].lag_m | 21.5974 | 21.5781 (-0.1%) | 21.8821 (+1.3%) |
| pairs[0.5μ,4.5m/s].plate_travel_m | 22.5 | 22.5 (-0.0%) | 22.5 (+0.0%) |
| pairs[0.5μ,4.5m/s].payload_travel_m | 0.902626 | 0.921851 (+2.1%) | 0.617898 (-31.5%) |
| pairs[0.5μ,4.5m/s].payload_final_z_m | 0.1 | 0.0848371 (-15.2%) | 0.0999527 (-0.0%) |
| pairs[0.5μ,6m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,6m/s].lag_m | 29.419 | 29.3843 (-0.1%) | 29.08 (-1.2%) |
| pairs[0.5μ,6m/s].plate_travel_m | 30 | 30 (-0.0%) | 30 (+0.0%) |
| pairs[0.5μ,6m/s].payload_travel_m | 0.580994 | 0.615696 (+6.0%) | 0.919988 (+58.3%) |
| pairs[0.5μ,6m/s].payload_final_z_m | 0.1 | 0.0896482 (-10.4%) | 0.0999527 (-0.0%) |
| pairs[0.5μ,12m/s].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| pairs[0.5μ,12m/s].lag_m | 59.6627 | 59.5924 (-0.1%) | 57.1588 (-4.2%) |
| pairs[0.5μ,12m/s].plate_travel_m | 60 | 60 (-0.0%) | 60 (+0.0%) |
| pairs[0.5μ,12m/s].payload_travel_m | 0.337293 | 0.40763 (+20.9%) | 2.84121 (+742.4%) |
| pairs[0.5μ,12m/s].payload_final_z_m | 0.1 | 0.0854867 (-14.5%) | 0.0999527 (-0.0%) |
| pairs[1μ,0.18m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,0.18m/s].lag_m | 0.000283616 | 0.000275011 (-3.0%) | 0.000420458 (+48.2%) |
| pairs[1μ,0.18m/s].plate_travel_m | 0.9 | 0.9 (+0.0%) | 0.9 (+0.0%) |
| pairs[1μ,0.18m/s].payload_travel_m | 0.899716 | 0.899725 (+0.0%) | 0.89958 (-0.0%) |
| pairs[1μ,0.18m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,0.6m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,0.6m/s].lag_m | 0.012799 | 0.0136591 (+6.7%) | 0.0141229 (+10.3%) |
| pairs[1μ,0.6m/s].plate_travel_m | 3 | 3 (-0.0%) | 3 (-0.0%) |
| pairs[1μ,0.6m/s].payload_travel_m | 2.9872 | 2.98634 (-0.0%) | 2.98588 (-0.0%) |
| pairs[1μ,0.6m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,1.2m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,1.2m/s].lag_m | 0.0622012 | 0.0638272 (+2.6%) | 0.06054 (-2.7%) |
| pairs[1μ,1.2m/s].plate_travel_m | 6 | 6 (-0.0%) | 6 (-0.0%) |
| pairs[1μ,1.2m/s].payload_travel_m | 5.9378 | 5.93617 (-0.0%) | 5.93946 (+0.0%) |
| pairs[1μ,1.2m/s].payload_final_z_m | 0.8 | 0.799912 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,1.8m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,1.8m/s].lag_m | 0.146915 | 0.150651 (+2.5%) | 0.136727 (-6.9%) |
| pairs[1μ,1.8m/s].plate_travel_m | 9 | 9 (-0.0%) | 9 (-0.0%) |
| pairs[1μ,1.8m/s].payload_travel_m | 8.85308 | 8.84935 (-0.0%) | 8.86327 (+0.1%) |
| pairs[1μ,1.8m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799723 (-0.0%) |
| pairs[1μ,2.4m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,2.4m/s].lag_m | 0.265154 | 0.274911 (+3.7%) | 0.263618 (-0.6%) |
| pairs[1μ,2.4m/s].plate_travel_m | 12 | 12 (-0.0%) | 12 (-0.0%) |
| pairs[1μ,2.4m/s].payload_travel_m | 11.7348 | 11.7251 (-0.1%) | 11.7364 (+0.0%) |
| pairs[1μ,2.4m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,3m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,3m/s].lag_m | 0.411918 | 0.43623 (+5.9%) | 0.407022 (-1.2%) |
| pairs[1μ,3m/s].plate_travel_m | 15 | 15 (-0.0%) | 15 (-0.0%) |
| pairs[1μ,3m/s].payload_travel_m | 14.5881 | 14.5638 (-0.2%) | 14.593 (+0.0%) |
| pairs[1μ,3m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,3.6m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,3.6m/s].lag_m | 0.579356 | 0.634601 (+9.5%) | 0.61365 (+5.9%) |
| pairs[1μ,3.6m/s].plate_travel_m | 18 | 18 (-0.0%) | 18 (-0.0%) |
| pairs[1μ,3.6m/s].payload_travel_m | 17.4206 | 17.3654 (-0.3%) | 17.3864 (-0.2%) |
| pairs[1μ,3.6m/s].payload_final_z_m | 0.8 | 0.799911 (-0.0%) | 0.799724 (-0.0%) |
| pairs[1μ,4.5m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,4.5m/s].lag_m | 19.929 | 19.5438 (-1.9%) | 20.3315 (+2.0%) |
| pairs[1μ,4.5m/s].plate_travel_m | 22.5 | 22.5 (-0.0%) | 22.5 (+0.0%) |
| pairs[1μ,4.5m/s].payload_travel_m | 2.57103 | 2.95617 (+15.0%) | 2.1685 (-15.7%) |
| pairs[1μ,4.5m/s].payload_final_z_m | 0.1 | 0.0654132 (-34.6%) | 0.0997242 (-0.3%) |
| pairs[1μ,6m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,6m/s].lag_m | 28.7406 | 28.6497 (-0.3%) | 27.4033 (-4.7%) |
| pairs[1μ,6m/s].plate_travel_m | 30 | 30 (-0.0%) | 30 (+0.0%) |
| pairs[1μ,6m/s].payload_travel_m | 1.25936 | 1.35026 (+7.2%) | 2.59669 (+106.2%) |
| pairs[1μ,6m/s].payload_final_z_m | 0.1 | 0.0951346 (-4.9%) | 0.0997242 (-0.3%) |
| pairs[1μ,12m/s].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| pairs[1μ,12m/s].lag_m | 59.5023 | 59.3418 (-0.3%) | 51.507 (-13.4%) |
| pairs[1μ,12m/s].plate_travel_m | 60 | 60 (-0.0%) | 60 (+0.0%) |
| pairs[1μ,12m/s].payload_travel_m | 0.497671 | 0.658177 (+32.3%) | 8.49303 (+1606.6%) |
| pairs[1μ,12m/s].payload_final_z_m | 0.1 | 0.0908922 (-9.1%) | 0.0997242 (-0.3%) |
| thresholds[0.2μ].mu | 0.2 | 0.2 (+0.0%) | 0.2 (+0.0%) |
| thresholds[0.2μ].carried_max_v | 1.8 | 1.8 (+0.0%) | 1.8 (+0.0%) |
| thresholds[0.2μ].failed_min_v | 2.4 | 2.4 (+0.0%) | 2.4 (+0.0%) |
| thresholds[0.5μ].mu | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) |
| thresholds[0.5μ].carried_max_v | 3 | 3 (+0.0%) | 3 (+0.0%) |
| thresholds[0.5μ].failed_min_v | 3.6 | 3.6 (+0.0%) | 3.6 (+0.0%) |
| thresholds[1μ].mu | 1 | 1 (+0.0%) | 1 (+0.0%) |
| thresholds[1μ].carried_max_v | 3.6 | 3.6 (+0.0%) | 3.6 (+0.0%) |
| thresholds[1μ].failed_min_v | 4.5 | 4.5 (+0.0%) | 4.5 (+0.0%) |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/B-220.json)

[MuJoCo measurements](../test/results/B-220.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[0].plate_max_pos_error_m | 6.0006e-08 | 0 (-100.0%) | 0 (-100.0%) |
| lanes[0].plate_max_pos_error_during_contact_m | 6.0006e-08 | 0 (-100.0%) | 0 (-100.0%) |
| lanes[0].contact_frames | 182 | 61 (-66.5%) | 182 (+0.0%) |
| lanes[0].cube.start_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |
| lanes[0].cube.final_x_m | 2.19333 | 1.00002 (-54.4%) | 2.12516 (-3.1%) |
| lanes[0].cube.displacement_m | 1.19333 | 1.65187e-05 (-100.0%) | 1.12516 (-5.7%) |
| lanes[0].cube.geometric_expected_m | 1.2 | 1.2 (+0.0%) | 1.2 (+0.0%) |
| lanes[0].cube.peak_speed_mps | 0.40008 | 0.1635 (-59.1%) | 0.488347 (+22.1%) |
| lanes[0].cube.final_z_m | 0.150001 | 0.149911 (-0.1%) | 0.148127 (-1.2%) |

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
| stable_loop_impulse_1kg | true | — | true ✔ | — |
| loop_static_loop_impulse_1kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_impulse_1kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_impulse_10kg | true | — | true ✔ | — |
| loop_static_loop_impulse_10kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_impulse_10kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_impulse_100kg | true | — | true ✔ | — |
| loop_static_loop_impulse_100kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_impulse_100kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_impulse_1000kg | true | — | true ✔ | — |
| loop_static_loop_impulse_1000kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_impulse_1000kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_impulse_1kg | true | — | true ✔ | — |
| tree_static_tree_impulse_1kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_impulse_1kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_impulse_1kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_impulse_10kg | true | — | true ✔ | — |
| tree_static_tree_impulse_10kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_impulse_10kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_impulse_10kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_impulse_100kg | true | — | true ✔ | — |
| tree_static_tree_impulse_100kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_impulse_100kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_impulse_100kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_impulse_1000kg | true | — | true ✔ | — |
| tree_static_tree_impulse_1000kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_impulse_1000kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_impulse_1000kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_spring_control_impulse_1kg | true | — | true ✔ | — |
| spring_spring_control_impulse_1kg | 0.000981 | — | 0.000980764 (-0.0%) ✔ | — |
| stable_spring_control_impulse_10kg | true | — | true ✔ | — |
| spring_spring_control_impulse_10kg | 0.00981 | — | 0.00980921 (-0.0%) ✔ | — |
| stable_spring_control_impulse_100kg | true | — | true ✔ | — |
| spring_spring_control_impulse_100kg | 0.0981 | — | 0.0980972 (-0.0%) ✔ | — |
| stable_loop_ramp_1kg | true | — | true ✔ | — |
| loop_static_loop_ramp_1kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_ramp_1kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_ramp_10kg | true | — | true ✔ | — |
| loop_static_loop_ramp_10kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_ramp_10kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_ramp_100kg | true | — | true ✔ | — |
| loop_static_loop_ramp_100kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_ramp_100kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_loop_ramp_1000kg | true | — | true ✔ | — |
| loop_static_loop_ramp_1000kg | 0.001 | — | 0 (-100.0%) ✔ | — |
| loop_follow_loop_ramp_1000kg | [0.999, 1.001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_ramp_1kg | true | — | true ✔ | — |
| tree_static_tree_ramp_1kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_ramp_1kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_ramp_1kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_ramp_10kg | true | — | true ✔ | — |
| tree_static_tree_ramp_10kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_ramp_10kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_ramp_10kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_ramp_100kg | true | — | true ✔ | — |
| tree_static_tree_ramp_100kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_ramp_100kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_ramp_100kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_tree_ramp_1000kg | true | — | true ✔ | — |
| tree_static_tree_ramp_1000kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_motion_tree_ramp_1000kg | 1e-06 | — | 0 (-100.0%) ✔ | — |
| tree_follow_tree_ramp_1000kg | [0.9999, 1.0001] | — | 1 (Δ from band +0) ✔ | — |
| stable_spring_control_ramp_1kg | true | — | true ✔ | — |
| spring_spring_control_ramp_1kg | 0.000981 | — | 0.000980764 (-0.0%) ✔ | — |
| stable_spring_control_ramp_10kg | true | — | true ✔ | — |
| spring_spring_control_ramp_10kg | 0.00981 | — | 0.00980921 (-0.0%) ✔ | — |
| stable_spring_control_ramp_100kg | true | — | true ✔ | — |
| spring_spring_control_ramp_100kg | 0.0981 | — | 0.0980972 (-0.0%) ✔ | — |
| loop_mass_independence_impulse | 1e-06 | — | 0 (-100.0%) ✔ | — |
| loop_mass_independence_ramp | 1e-06 | — | 0 (-100.0%) ✔ | — |
| spring_monotonic_impulse | true | — | true ✔ | — |
| spring_monotonic_ramp | true | — | true ✔ | — |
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
| **Law pass** | | **PASS** | **PASS** | **PASS** |

The reduced tree is exact. Equality-weld compliance is solver impedance.

[Isaac measurements](../test/isaac_ref/C-221-seam.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/C-221.json)

[MuJoCo measurements](../test/results/C-221.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[1kg].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.00067475 (+2830004.9%) |
| lanes[1kg].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000677306 (+2840726.0%) |
| lanes[1kg].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681228 (+189963.3%) |
| lanes[1kg].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[1kg].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.27963e-05 (+25847.7%) |
| lanes[1kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.000675106 (+2831501.3%) |
| lanes[10kg].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675238 (+2832054.7%) |
| lanes[10kg].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681395 (+190009.8%) |
| lanes[10kg].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[10kg].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.25929e-05 (+25790.8%) |
| lanes[10kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.00067507 (+2831348.4%) |
| lanes[100kg].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675092 (+2831441.3%) |
| lanes[100kg].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681393 (+190009.3%) |
| lanes[100kg].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[100kg].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.26137e-05 (+25796.7%) |
| lanes[100kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.000675404 (+2832748.2%) |
| lanes[1000kg].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675406 (+2832757.9%) |
| lanes[1000kg].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681698 (+190094.4%) |
| lanes[1000kg].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[1000kg].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.24235e-05 (+25743.5%) |
| lanes[1000kg].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg].body_travel_m | 2 | N/A | 2 (+0.0%) |

MuJoCo weld impedance allows deflection at finite compliance. Isaac's static value is near its readback floor.

## C-229 — L2 base carries a jointed arm

Jointed follow ≈ 1. Pendulum peaks match the driven ODE within 10%. Unjointed follow < 1%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| follow_0 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| ride_0 | 1e-05 | 7.29204e-07 (-92.7%) ✔ | 7.98959e-07 (-92.0%) ✔ | 0 (-100.0%) ✔ |
| residual_0 | 0.0001 | 2.06e-06 (-97.9%) ✔ | 9.55223e-23 (-100.0%) ✔ | 5.25557e-26 (-100.0%) ✔ |
| stable_0 | true | true ✔ | true ✔ | true ✔ |
| peak_0 | 0.00158754 | N/A (Absolute Isaac peak unexplained) | 0.00158754 (-0.0%) ✔ | 0.00158754 (+0.0%) ✔ |
| follow_1 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| ride_1 | 1e-05 | 1.43244e-06 (-85.7%) ✔ | 7.92979e-07 (-92.1%) ✔ | 0 (-100.0%) ✔ |
| residual_1 | 0.0001 | 4.76985e-06 (-95.2%) ✔ | 2.38804e-22 (-100.0%) ✔ | 1.35722e-25 (-100.0%) ✔ |
| stable_1 | true | true ✔ | true ✔ | true ✔ |
| peak_1 | 0.00396885 | N/A (Absolute Isaac peak unexplained) | 0.00396882 (-0.0%) ✔ | 0.00396883 (-0.0%) ✔ |
| follow_2 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| ride_2 | 1e-05 | 7.88474e-07 (-92.1%) ✔ | 7.6567e-07 (-92.3%) ✔ | 0 (-100.0%) ✔ |
| residual_2 | 0.0001 | 6.16244e-07 (-99.4%) ✔ | 3.23699e-57 (-100.0%) ✔ | 1.01206e-68 (-100.0%) ✔ |
| stable_2 | true | true ✔ | true ✔ | true ✔ |
| peak_2 | 0.000159875 | N/A (Absolute Isaac peak unexplained) | 0.000159875 (-0.0%) ✔ | 0.00015995 (+0.0%) ✔ |
| follow_3 | [0.9999, 1.0001] | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| ride_3 | 1e-05 | 1.81907e-06 (-81.8%) ✔ | 7.92492e-07 (-92.1%) ✔ | 0 (-100.0%) ✔ |
| residual_3 | 0.0001 | 2.19867e-06 (-97.8%) ✔ | 8.09246e-57 (-100.0%) ✔ | 2.5287e-68 (-100.0%) ✔ |
| stable_3 | true | true ✔ | true ✔ | true ✔ |
| peak_3 | 0.000399686 | N/A (Absolute Isaac peak unexplained) | 0.000399686 (-0.0%) ✔ | 0.000399875 (+0.0%) ✔ |
| acceleration_ratio_0 | [2.4, 2.6] | 2.49971 (Δ from band +0) ✔ | 2.49998 (Δ from band +0) ✔ | 2.49998 (Δ from band +0) ✔ |
| acceleration_ratio_1 | [2.4, 2.6] | 2.49996 (Δ from band +0) ✔ | 2.5 (Δ from band +0) ✔ | 2.5 (Δ from band +0) ✔ |
| independent_follow | 0.01 | 7.75482e-25 (-100.0%) ✔ | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| nested_freejoint_rejected | true | — | — | true ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

The solver sees the base acceleration via the applied generalized force.

[Isaac measurements](../test/isaac_ref/C-229-basecarry.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/C-229.json)

[MuJoCo measurements](../test/results/C-229.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| revolute[57295.78,2].accel | 2 | 2 (+0.0%) | N/A | 2 (+0.0%) |
| revolute[57295.78,2].base_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) |
| revolute[57295.78,2].arm_travel_m | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) |
| revolute[57295.78,2].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) |
| revolute[57295.78,2].ride_error_max_m | 7.29204e-07 | 6.46989e-07 (-11.3%) | N/A | 0 (-100.0%) |
| revolute[57295.78,2].peak_dev_accel_rad | 0.0087859 | 0.0128587 (+46.4%) | N/A | 2.79214e-05 (-99.7%) |
| revolute[57295.78,2].peak_dev_decel_rad | 0.00878642 | 0.0128576 (+46.3%) | N/A | 2.79214e-05 (-99.7%) |
| revolute[57295.78,2].residual_rad | 2.06e-06 | 1.90368e-06 (-7.6%) | N/A | 8.16357e-22 (-100.0%) |
| revolute[57295.78,5].accel | 5 | 5 (+0.0%) | N/A | 5 (+0.0%) |
| revolute[57295.78,5].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) |
| revolute[57295.78,5].arm_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (-0.0%) |
| revolute[57295.78,5].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) |
| revolute[57295.78,5].ride_error_max_m | 1.43244e-06 | 7.90206e-07 (-44.8%) | N/A | 0 (-100.0%) |
| revolute[57295.78,5].peak_dev_accel_rad | 0.0219623 | 0.032103 (+46.2%) | N/A | 6.98036e-05 (-99.7%) |
| revolute[57295.78,5].peak_dev_decel_rad | 0.0219636 | 0.0321002 (+46.2%) | N/A | 6.98036e-05 (-99.7%) |
| revolute[57295.78,5].residual_rad | 4.76985e-06 | 4.74939e-06 (-0.4%) | N/A | 2.04056e-21 (-100.0%) |
| revolute[572957.8,2].accel | 2 | 2 (+0.0%) | N/A | 2 (+0.0%) |
| revolute[572957.8,2].base_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) |
| revolute[572957.8,2].arm_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) |
| revolute[572957.8,2].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) |
| revolute[572957.8,2].ride_error_max_m | 7.88474e-07 | 6.91673e-07 (-12.3%) | N/A | 0 (-100.0%) |
| revolute[572957.8,2].peak_dev_accel_rad | 0.00351599 | 0.00761054 (+116.5%) | N/A | 4.10113e-06 (-99.9%) |
| revolute[572957.8,2].peak_dev_decel_rad | 0.00351431 | 0.00761108 (+116.6%) | N/A | 4.10113e-06 (-99.9%) |
| revolute[572957.8,2].residual_rad | 6.16244e-07 | 6.27259e-07 (+1.8%) | N/A | 1.42855e-26 (-100.0%) |
| revolute[572957.8,5].accel | 5 | 5 (+0.0%) | N/A | 5 (+0.0%) |
| revolute[572957.8,5].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) |
| revolute[572957.8,5].arm_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (-0.0%) |
| revolute[572957.8,5].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) |
| revolute[572957.8,5].ride_error_max_m | 1.81907e-06 | 7.85526e-07 (-56.8%) | N/A | 0 (-100.0%) |
| revolute[572957.8,5].peak_dev_accel_rad | 0.00878984 | 0.0190169 (+116.4%) | N/A | 1.02528e-05 (-99.9%) |
| revolute[572957.8,5].peak_dev_decel_rad | 0.0087858 | 0.0190182 (+116.5%) | N/A | 1.02528e-05 (-99.9%) |
| revolute[572957.8,5].residual_rad | 2.19867e-06 | 1.56757e-06 (-28.7%) | N/A | 3.57129e-26 (-100.0%) |
| accel_monotonic[0].peak_ratio | 2.49971 | 2.49659 (-0.1%) | N/A | N/A |
| accel_monotonic[1].peak_ratio | 2.49996 | 2.49876 (-0.0%) | N/A | N/A |
| hierarchy.lanes[0].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) |
| hierarchy.lanes[0].arm_travel_m | -1.9387e-24 | 0 (+100.0%) | N/A | 0 (+100.0%) |
| hierarchy.lanes[0].follow_ratio | -7.75482e-25 | 0 (+100.0%) | N/A | 0 (+100.0%) |

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

Maximal-coordinate pendulum uses Isaac drive gains and the authored box inertia. USD hierarchy uses the 6.0.1 reference.

Gazebo explicit PD diverged (DART/ODE collision AABB overflow (aabbBound assertion)).

## D1 — Finite-stiffness push

Ramp lag = 2v√(m/k) ±3%. Contact back-off = (μmg+cv)/k ±15%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| control_lag_0 | 8 | 3.88745 (-51.4%) ✘ | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| cube_travel_0 | [1.18, 1.22] | 1.20713 (Δ from band +0) ✔ | 1.20835 (Δ from band +0) ✔ | 1.20904 (Δ from band +0) ✔ |
| cube_height_0 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_0 | Gazebo [0.416925, 0.564075] / MuJoCo [0.423725, 0.573275] | N/A (No steady-window contact back-off) | 0.490493 (Δ from band +0) ✔ | 0.545628 (Δ from band +0) ✔ |
| control_lag_1 | Isaac 2.52982 / Gazebo 0.001 / MuJoCo 2.52982 | 2.39786 (-5.2%) ✘ | 1.39127e-12 (-100.0%) ✔ | 2.52982 (+0.0%) ✔ |
| cube_travel_1 | [1.18, 1.22] | 1.20013 (Δ from band +0) ✔ | 1.21562 (Δ from band +0) ✔ | 1.21411 (Δ from band +0) ✔ |
| cube_height_1 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_1 | Gazebo [0.416925, 0.564075] / MuJoCo [0.0423725, 0.0573275] | N/A (No steady-window contact back-off) | 0.490475 (Δ from band +0) ✔ | 0.0530941 (Δ from band +0) ✔ |
| control_lag_2 | Isaac 0.8 / Gazebo 2.52982 / MuJoCo 0.8 | 0.79992 (-0.0%) ✔ | 2.52982 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| cube_travel_2 | [1.18, 1.22] | 1.2 (Δ from band +0) ✔ | 1.21378 (Δ from band +0) ✔ | 1.2151 (Δ from band +0) ✔ |
| cube_height_2 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_2 | Gazebo [0.0416925, 0.0564075] / MuJoCo [0.00423725, 0.00573275] | N/A (No steady-window contact back-off) | 0.0490483 (Δ from band +0) ✔ | 0.00524531 (Δ from band +0) ✔ |
| control_lag_3 | Isaac 0.252982 / Gazebo 0.001 / MuJoCo 0.252982 | 0.25314 (+0.1%) ✔ | 5.56904e-06 (-99.4%) ✔ | 0.252982 (-0.0%) ✔ |
| cube_travel_3 | [1.18, 1.22] | 1.2004 (Δ from band +0) ✔ | 1.21624 (Δ from band +0) ✔ | 1.21729 (Δ from band +0) ✔ |
| cube_height_3 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_3 | Gazebo [0.0416925, 0.0564075] / MuJoCo [0.0002985, 0.0006985] | N/A (No steady-window contact back-off) | 0.0490483 (Δ from band +0) ✔ | 0.000607416 (Δ from band +0) ✔ |
| control_lag_4 | Gazebo 0.8 / MuJoCo 0.08 | — | 0.8 (-0.0%) ✔ | 1.28038e-12 (-100.0%) ✔ |
| cube_travel_4 | [1.18, 1.22] | — | 1.21552 (Δ from band +0) ✔ | 1.21571 (Δ from band +0) ✔ |
| cube_height_4 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_4 | Gazebo [0.00416925, 0.00564075] / MuJoCo [0.423725, 0.573275] | — | 0.00490484 (Δ from band +0) ✔ | 0.545636 (Δ from band +0) ✔ |
| control_lag_5 | Gazebo 0.001 / MuJoCo 0.0252982 | — | 1.43561e-12 (-100.0%) ✔ | 1.87102e-12 (-100.0%) ✔ |
| cube_travel_5 | [1.18, 1.22] | — | 1.21628 (Δ from band +0) ✔ | 1.2161 (Δ from band +0) ✔ |
| cube_height_5 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_5 | Gazebo [0.00416925, 0.00564075] / MuJoCo [0.0423725, 0.0573275] | — | 0.00490484 (Δ from band +0) ✔ | 0.0530918 (Δ from band +0) ✔ |
| control_lag_6 | Gazebo 0.252982 / MuJoCo 0.008 | — | 0.252982 (-0.0%) ✔ | 1.36391e-12 (-100.0%) ✔ |
| cube_travel_6 | [1.18, 1.22] | — | 1.21606 (Δ from band +0) ✔ | 1.21534 (Δ from band +0) ✔ |
| cube_height_6 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_6 | Gazebo [0.0002905, 0.0006905] / MuJoCo [0.00423725, 0.00573275] | — | 0.000490484 (Δ from band +0) ✔ | 0.00524243 (Δ from band +0) ✔ |
| control_lag_7 | Gazebo 0.001 / MuJoCo 0.00252982 | — | 1.7082e-13 (-100.0%) ✔ | 1.69646e-12 (-100.0%) ✔ |
| cube_travel_7 | [1.18, 1.22] | — | 1.21631 (Δ from band +0) ✔ | 1.21755 (Δ from band +0) ✔ |
| cube_height_7 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_7 | Gazebo [0.0002905, 0.0006905] / MuJoCo [0.0002985, 0.0006985] | — | 0.000490484 (Δ from band +0) ✔ | 0.000607365 (Δ from band +0) ✔ |
| slope_noFF | [-1.1, -0.9] | — | -1 (Δ from band +0) ✔ | -0.986551 (Δ from band +0) ✔ |
| slope_FF | [-1.1, -0.9] | — | -0.999998 (Δ from band +0) ✔ | -0.986586 (Δ from band +0) ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). Maxima include transients and do not isolate steady contact reaction.
Matched steady windows isolate cube reaction from command following.

[Isaac measurements](../test/isaac_ref/D1-l25-push.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/D1.json)

[MuJoCo measurements](../test/results/D1.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| points[10000].control.max_lag_mm | 3.88745 | 3.125 (-19.6%) | 2.04971e+08 (+5272631313.8%) | 2.39316 (-38.4%) |
| points[10000].cube.max_lag_mm | 3.88745 | 6.94301 (+78.6%) | 2.04971e+08 (+5272631313.8%) | 4.36041 (+12.2%) |
| points[10000].cube.max_contact_lag_mm | 3.0218 | 6.94301 (+129.8%) | 0 (-100.0%) | 4.36041 (+44.3%) |
| points[10000].cube.max_minus_max_mm | 0 | N/A | N/A | 1.96725 (undefined (zero reference)) |
| points[10000].cube.settle_lag_mm | 0.0103891 | 0.711978 (+6753.1%) | 7.09425e+07 (+682856094515.4%) | 0.031004 (+198.4%) |
| points[10000].cube.contact_frames | 303 | 298 (-1.7%) | 0 (-100.0%) | 302 (-0.3%) |
| points[10000].cube.displacement_m | 1.20713 | 1.19907 (-0.7%) | 0 (-100.0%) | 1.20828 (+0.1%) |
| points[10000].cube.peak_speed_mps | 0.435226 | 0.454843 (+4.5%) | 0.1635 (-62.4%) | 0.889786 (+104.4%) |
| points[10000].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | 0.149971 (-0.0%) | 0.149953 (-0.0%) |
| points[100000].control.max_lag_mm | 2.39786 | 1.78726 (-25.5%) | 1e+09 (+41703921780.9%) | N/A |
| points[100000].cube.max_lag_mm | 2.52611 | 5.35012 (+111.8%) | 1e+09 (+39586587768.9%) | N/A |
| points[100000].cube.max_contact_lag_mm | 2.52611 | 5.35012 (+111.8%) | 0 (-100.0%) | N/A |
| points[100000].cube.settle_lag_mm | 0.000647704 | 0.0311132 (+4703.6%) | 1.73231e+08 (+26745452606684.4%) | N/A |
| points[100000].cube.contact_frames | 303 | 181 (-40.3%) | 0 (-100.0%) | N/A |
| points[100000].cube.displacement_m | 1.20013 | 1.20285 (+0.2%) | 0 (-100.0%) | N/A |
| points[100000].cube.peak_speed_mps | 0.431649 | 0.477764 (+10.7%) | 0.1635 (-62.1%) | N/A |
| points[100000].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | 0.149971 (-0.0%) | N/A |
| points[1e+06].control.max_lag_mm | 0.79992 | 0.711997 (-11.0%) | 7.87919e+08 (+98499741645.3%) | N/A |
| points[1e+06].cube.max_lag_mm | 0.815043 | 4.93627 (+505.6%) | 7.87919e+08 (+96671991538.5%) | N/A |
| points[1e+06].cube.max_contact_lag_mm | 0.815043 | 4.93627 (+505.6%) | 0 (-100.0%) | N/A |
| points[1e+06].cube.settle_lag_mm | 0.000459949 | 0.0177311 (+3755.0%) | 2.16949e+08 (+47168127613830.3%) | N/A |
| points[1e+06].cube.contact_frames | 303 | 181 (-40.3%) | 0 (-100.0%) | N/A |
| points[1e+06].cube.displacement_m | 1.2 | 1.20592 (+0.5%) | 0 (-100.0%) | N/A |
| points[1e+06].cube.peak_speed_mps | 0.463544 | 0.494706 (+6.7%) | 0.1635 (-64.7%) | N/A |
| points[1e+06].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | 0.149971 (-0.0%) | N/A |
| points[1e+07].control.max_lag_mm | 0.25314 | 0.243649 (-3.7%) | 2.8102e+08 (+111013586043.2%) | N/A |
| points[1e+07].cube.max_lag_mm | 0.253131 | 4.78347 (+1789.7%) | 2.8102e+08 (+111017768501.1%) | N/A |
| points[1e+07].cube.max_contact_lag_mm | 0.253131 | 4.78347 (+1789.7%) | 0 (-100.0%) | N/A |
| points[1e+07].cube.settle_lag_mm | 3.67562e-05 | 0.0135068 (+36646.9%) | 1.37091e+08 (+372974069851071.6%) | N/A |
| points[1e+07].cube.contact_frames | 303 | 181 (-40.3%) | 0 (-100.0%) | N/A |
| points[1e+07].cube.displacement_m | 1.2004 | 1.2072 (+0.6%) | 0 (-100.0%) | N/A |
| points[1e+07].cube.peak_speed_mps | 0.474755 | 0.498918 (+5.1%) | 0.1635 (-65.6%) | N/A |
| points[1e+07].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | 0.149971 (-0.0%) | N/A |

The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. The MuJoCo matched lane uses zero target velocity to model the inert feed-forward observed in PhysX. Rows pair runs by stiffness.

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

Uses the post-step absolute maximum and settle-mean measurements. The PhysX velocity target was inert in the reference.

MuJoCo reported solver instability at gains 100000, 1e+06, 1e+07. Those resets leave no comparable measurement.

## D2 — Finite-stiffness delivery

Payload lag < 1 mm. ODE carrier error within 10% and decreasing with stiffness.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| payload_lag_0 | 1 | 0.0271104 (-97.3%) ✔ | 0.000113617 (-100.0%) ✔ | 2.03126e-09 (-100.0%) ✔ |
| riding_0 | true | true ✔ | true ✔ | true ✔ |
| settle_0 | 0.001 | 0.00276168 (+176.2%) ✘ | 7.99361e-12 (-100.0%) ✔ | 1.68754e-10 (-100.0%) ✔ |
| carrier_0 | Gazebo 37.4278 / MuJoCo 37.4234 | N/A (ODE reference was not measured) | 37.4205 (-0.0%) ✔ | 37.4351 (+0.0%) ✔ |
| payload_lag_1 | 1 | 153.878 (+15287.8%) ✘ | 0.000137545 (-100.0%) ✔ | 5.09601e-08 (-100.0%) ✔ |
| riding_1 | true | true ✔ | true ✔ | true ✔ |
| settle_1 | 0.001 | 0.00162919 (+62.9%) ✘ | 7.99361e-12 (-100.0%) ✔ | 1.77636e-12 (-100.0%) ✔ |
| carrier_1 | Gazebo 0.162963 / MuJoCo 11.8512 | N/A (ODE reference was not measured) | 0.152873 (-6.2%) ✔ | 11.852 (+0.0%) ✔ |
| payload_lag_2 | 1 | 203.589 (+20258.9%) ✘ | 0.00054877 (-99.9%) ✔ | 4.49338e-08 (-100.0%) ✔ |
| riding_2 | true | true ✔ | true ✔ | true ✔ |
| settle_2 | 0.001 | 0.000627836 (-37.2%) ✔ | 7.99361e-12 (-100.0%) ✔ | 7.10543e-12 (-100.0%) ✔ |
| carrier_2 | Gazebo 11.8514 / MuJoCo 3.74923 | N/A (ODE reference was not measured) | 11.8506 (-0.0%) ✔ | 3.74935 (+0.0%) ✔ |
| payload_lag_3 | 1 | 198.157 (+19715.7%) ✘ | 0.000222296 (-100.0%) ✔ | 5.15978e-08 (-100.0%) ✔ |
| riding_3 | true | true ✔ | true ✔ | true ✔ |
| settle_3 | 0.001 | 0.00025034 (-75.0%) ✔ | 7.99361e-12 (-100.0%) ✔ | 7.99361e-12 (-100.0%) ✔ |
| carrier_3 | Gazebo 0.0162963 / MuJoCo 1.18578 | N/A (ODE reference was not measured) | 0.0152873 (-6.2%) ✔ | 1.18579 (+0.0%) ✔ |
| monotonic_noFF | true | true ✔ | true ✔ | true ✔ |
| payload_lag_4 | 1 | — | 0.000288772 (-100.0%) ✔ | 1.70619e-09 (-100.0%) ✔ |
| riding_4 | true | — | true ✔ | true ✔ |
| settle_4 | 0.001 | — | 6.21725e-12 (-100.0%) ✔ | 2.06946e-10 (-100.0%) ✔ |
| carrier_4 | Gazebo 3.74928 / MuJoCo 0.162963 | — | 3.74921 (-0.0%) ✔ | 0.15685 (-3.8%) ✔ |
| payload_lag_5 | 1 | — | 0.000217938 (-100.0%) ✔ | 1.81599e-07 (-100.0%) ✔ |
| riding_5 | true | — | true ✔ | true ✔ |
| settle_5 | 0.001 | — | 0 (-100.0%) ✔ | 8.88178e-13 (-100.0%) ✔ |
| carrier_5 | Gazebo 0.00162963 / MuJoCo 0.0162963 | — | 0.00152873 (-6.2%) ✔ | 0.015802 (-3.0%) ✔ |
| payload_lag_6 | 1 | — | 0.000229284 (-100.0%) ✔ | 4.51141e-08 (-100.0%) ✔ |
| riding_6 | true | — | true ✔ | true ✔ |
| settle_6 | 0.001 | — | 0 (-100.0%) ✔ | 7.10543e-12 (-100.0%) ✔ |
| carrier_6 | Gazebo 1.18578 / MuJoCo 0.00162963 | — | 1.18577 (-0.0%) ✔ | 0.00165923 (+1.8%) ✔ |
| payload_lag_7 | 1 | — | 7.92869e-05 (-100.0%) ✔ | 5.1732e-08 (-100.0%) ✔ |
| riding_7 | true | — | true ✔ | true ✔ |
| settle_7 | 0.001 | — | 7.99361e-12 (-100.0%) ✔ | 7.99361e-12 (-100.0%) ✔ |
| carrier_7 | Gazebo 0.000162963 / MuJoCo 0.000162963 | — | 0.000152873 (-6.2%) ✔ | 0.000178338 (+9.4%) ✔ |
| monotonic_FF | true | — | true ✔ | true ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac artifact (implicit drive, dt = 1/60). The payload slips at high gain. A finer Isaac step reduces slip at k = 1e5.
The carry reference uses the combined slider and payload inertia.

[Isaac measurements](../test/isaac_ref/D2-l25-carry.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/D2.json)

[MuJoCo measurements](../test/results/D2.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|---|
| points[10000].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | -56634.5 (-1208302.0%) | 4.6875 (-0.0%) |
| points[10000].carrier.err_max_mm | 14.08 | 0.602918 (-95.7%) | 2.04266e+08 (+1450750798.9%) | 6.37083 (-54.8%) |
| points[10000].carrier.err_plateau_mean_mm | 7.63463 | 0.483334 (-93.7%) | 1.05333e+08 (+1379672123.9%) | 3.53748 (-53.7%) |
| points[10000].carrier.err_settle_mm | 0.00276168 | 0.0157927 (+471.8%) | 9.62012e+07 (+3483428448184.8%) | 0.0101605 (+267.9%) |
| points[10000].payload.travel_m | 4.68747 | 4.6875 (+0.0%) | 0.0164757 (-99.6%) | 4.6875 (+0.0%) |
| points[10000].payload.lag_mm | 0.0271104 | -3.87577e-05 (-100.1%) | -5.66345e+07 (-208903453974.7%) | -0.0048451 (-117.9%) |
| points[10000].payload.final_z_m | 0.800002 | 0.799971 (-0.0%) | 0.0531216 (-93.4%) | 0.799991 (-0.0%) |
| points[100000].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | 81800.7 (+1744981.2%) | 4.68744 (-0.0%) |
| points[100000].carrier.err_max_mm | 10.1984 | 0.361476 (-96.5%) | 8.61428e+08 (+8446737409.3%) | 19.4194 (+90.4%) |
| points[100000].carrier.err_plateau_mean_mm | 5.58908 | 0.262862 (-95.3%) | 2.84743e+08 (+5094631353.6%) | 10.6005 (+89.7%) |
| points[100000].carrier.err_settle_mm | 0.00162919 | 0.00687316 (+321.9%) | 1.86443e+08 (+11443886418505.0%) | 0.0449353 (+2658.1%) |
| points[100000].payload.travel_m | 4.53363 | 4.6875 (+3.4%) | -8.9661e-12 (-100.0%) | 4.67846 (+3.2%) |
| points[100000].payload.lag_mm | 153.878 | -3.87814e-05 (-100.0%) | 8.18007e+07 (+53159463.9%) | 8.98547 (-94.2%) |
| points[100000].payload.final_z_m | 0.800007 | 0.799971 (-0.0%) | 0.0531447 (-93.4%) | 0.798614 (-0.2%) |
| points[1e+06].carrier.travel_m | 4.6875 | 4.6875 (+0.0%) | -11914.2 (-254269.0%) | N/A |
| points[1e+06].carrier.err_max_mm | 3.74866 | 0.31744 (-91.5%) | 4.31383e+08 (+11507680928.9%) | N/A |
| points[1e+06].carrier.err_plateau_mean_mm | 2.05496 | 0.222333 (-89.2%) | 1.95604e+08 (+9518637134.2%) | N/A |
| points[1e+06].carrier.err_settle_mm | 0.000627836 | 0.00532963 (+748.9%) | 2.00719e+08 (+31969923630080.5%) | N/A |
| points[1e+06].payload.travel_m | 4.48391 | 4.6875 (+4.5%) | -8.96652e-12 (-100.0%) | N/A |
| points[1e+06].payload.lag_mm | 203.589 | -3.95497e-05 (-100.0%) | -1.19142e+07 (-5852164.8%) | N/A |
| points[1e+06].payload.final_z_m | 0.800007 | 0.799971 (-0.0%) | 0.0531447 (-93.4%) | N/A |
| points[1e+07].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | 9443.89 (+201369.6%) | N/A |
| points[1e+07].carrier.err_max_mm | 1.18613 | 0.31433 (-73.5%) | 8.06236e+08 (+67971801055.3%) | N/A |
| points[1e+07].carrier.err_plateau_mean_mm | 0.649444 | 0.212436 (-67.3%) | 1.9414e+08 (+29893242354.8%) | N/A |
| points[1e+07].carrier.err_settle_mm | 0.00025034 | 0.00503539 (+1911.4%) | 2.93429e+08 (+117212598044725.5%) | N/A |
| points[1e+07].payload.travel_m | 4.48934 | 4.6875 (+4.4%) | 8.96648e-12 (-100.0%) | N/A |
| points[1e+07].payload.lag_mm | 198.157 | -3.95499e-05 (-100.0%) | 9.44389e+06 (+4765753.8%) | N/A |
| points[1e+07].payload.final_z_m | 0.800002 | 0.799971 (-0.0%) | 0.0531447 (-93.4%) | N/A |

The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. The MuJoCo matched lane uses zero target velocity to model the inert feed-forward observed in PhysX. Rows pair runs by stiffness.

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

Uses the post-step absolute tracking error and Isaac's coarse step. Coarse steps can destabilize MuJoCo's explicit stiffness.

MuJoCo reported solver instability at gains 1e+06, 1e+07. Those resets leave no comparable measurement.

## D1-viz — Push visualization

Image thresholds, trace within 3% of steady lag, and color-segmented gap.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| nonblack_10000 | 32 | 32 (+0.0%) ✔ | — | — |
| nonblack_1e+06 | 32 | 32 (+0.0%) ✔ | — | — |
| gap | — | N/A (The Isaac trace has no pixel-gap measurement) | — | — |
| mean_lum_0 | [12, 245] | — | 167.541 (Δ from band +0) ✔ | 128.645 (Δ from band +0) ✔ |
| nonblack_frac_0 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_0 | 10 | — | 12.7889 (+27.9%) ✔ | 57.1389 (+471.4%) ✔ |
| lum_span_0 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147.589 (Δ from band +0) ✔ |
| mean_lum_1 | [12, 245] | — | 167.509 (Δ from band +0) ✔ | 128.615 (Δ from band +0) ✔ |
| nonblack_frac_1 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_1 | 10 | — | 13.0033 (+30.0%) ✔ | 57.1233 (+471.2%) ✔ |
| lum_span_1 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147 (Δ from band +0) ✔ |
| mean_lum_2 | [12, 245] | — | 167.474 (Δ from band +0) ✔ | 128.602 (Δ from band +0) ✔ |
| nonblack_frac_2 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_2 | 10 | — | 13.1817 (+31.8%) ✔ | 57.1213 (+471.2%) ✔ |
| lum_span_2 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147.158 (Δ from band +0) ✔ |
| mean_lum_3 | [12, 245] | — | 167.457 (Δ from band +0) ✔ | 128.59 (Δ from band +0) ✔ |
| nonblack_frac_3 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_3 | 10 | — | 13.2755 (+32.8%) ✔ | 57.1188 (+471.2%) ✔ |
| lum_span_3 | [40, 255] | — | 133 (Δ from band +0) ✔ | 149.345 (Δ from band +0) ✔ |
| lag_3 | 8 | — | 8 (-0.0%) ✔ | — |
| gap_3 | [0.650591, 1.95177] | — | 1.48529 (Δ from band +0) ✔ | — |
| mean_lum_4 | [12, 245] | — | 167.422 (Δ from band +0) ✔ | 128.572 (Δ from band +0) ✔ |
| nonblack_frac_4 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_4 | 10 | — | 13.4519 (+34.5%) ✔ | 57.1182 (+471.2%) ✔ |
| lum_span_4 | [40, 255] | — | 133 (Δ from band +0) ✔ | 159.431 (Δ from band +0) ✔ |
| lag_4 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_4 | Gazebo [0.646519, 1.93956] / MuJoCo [0.647712, 1.94314] | — | 1.44118 (Δ from band +0) ✔ | 1.29177 (Δ from band +0) ✔ |
| mean_lum_5 | [12, 245] | — | 167.39 (Δ from band +0) ✔ | 128.55 (Δ from band +0) ✔ |
| nonblack_frac_5 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_5 | 10 | — | 13.618 (+36.2%) ✔ | 57.1181 (+471.2%) ✔ |
| lum_span_5 | [40, 255] | — | 133 (Δ from band +0) ✔ | 150.345 (Δ from band +0) ✔ |
| lag_5 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_5 | Gazebo [0.64219, 1.92657] / MuJoCo [0.644706, 1.93412] | — | 1.44118 (Δ from band +0) ✔ | 1.28789 (Δ from band +0) ✔ |
| mean_lum_6 | [12, 245] | — | 167.36 (Δ from band +0) ✔ | 128.549 (Δ from band +0) ✔ |
| nonblack_frac_6 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_6 | 10 | — | 13.7757 (+37.8%) ✔ | 57.1141 (+471.1%) ✔ |
| lum_span_6 | [40, 255] | — | 133 (Δ from band +0) ✔ | 161.716 (Δ from band +0) ✔ |
| lag_6 | 8 | — | 8 (+0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_6 | Gazebo [0.638197, 1.91459] / MuJoCo [0.641703, 1.92511] | — | 1.28788 (Δ from band +0) ✔ | 1.2846 (Δ from band +0) ✔ |
| mean_lum_7 | [12, 245] | — | 167.392 (Δ from band +0) ✔ | 128.547 (Δ from band +0) ✔ |
| nonblack_frac_7 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_7 | 10 | — | 13.6898 (+36.9%) ✔ | 57.1103 (+471.1%) ✔ |
| lum_span_7 | [40, 255] | — | 132 (Δ from band +0) ✔ | 163.213 (Δ from band +0) ✔ |
| lag_7 | 8 | — | 8 (+0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_7 | Gazebo [0.63395, 1.90185] / MuJoCo [0.63872, 1.91616] | — | 1.31818 (Δ from band +0) ✔ | 1.28374 (Δ from band +0) ✔ |
| mean_lum_8 | [12, 245] | — | 167.435 (Δ from band +0) ✔ | 128.525 (Δ from band +0) ✔ |
| nonblack_frac_8 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_8 | 10 | — | 13.3728 (+33.7%) ✔ | 57.1104 (+471.1%) ✔ |
| lum_span_8 | [40, 255] | — | 133 (Δ from band +0) ✔ | 182.435 (Δ from band +0) ✔ |
| lag_8 | 8 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| gap_8 | Gazebo [0.630034, 1.8901] / MuJoCo [0.635777, 1.90733] | — | 1.31818 (Δ from band +0) ✔ | 1.26391 (Δ from band +0) ✔ |
| mean_lum_9 | [12, 245] | — | 167.508 (Δ from band +0) ✔ | 128.507 (Δ from band +0) ✔ |
| nonblack_frac_9 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_9 | 10 | — | 11.8649 (+18.6%) ✔ | 57.113 (+471.1%) ✔ |
| lum_span_9 | [40, 255] | — | 133 (Δ from band +0) ✔ | 166.032 (Δ from band +0) ✔ |
| mean_lum_10 | [12, 245] | — | 167.496 (Δ from band +0) ✔ | 128.478 (Δ from band +0) ✔ |
| nonblack_frac_10 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_10 | 10 | — | 11.6109 (+16.1%) ✔ | 57.1108 (+471.1%) ✔ |
| lum_span_10 | [40, 255] | — | 134 (Δ from band +0) ✔ | 162.673 (Δ from band +0) ✔ |
| mean_lum_11 | [12, 245] | — | 167.475 (Δ from band +0) ✔ | 128.494 (Δ from band +0) ✔ |
| nonblack_frac_11 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_11 | 10 | — | 11.5683 (+15.7%) ✔ | 57.1229 (+471.2%) ✔ |
| lum_span_11 | [40, 255] | — | 133 (Δ from band +0) ✔ | 167.146 (Δ from band +0) ✔ |
| mean_lum_12 | [12, 245] | — | 167.453 (Δ from band +0) ✔ | 128.443 (Δ from band +0) ✔ |
| nonblack_frac_12 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_12 | 10 | — | 11.516 (+15.2%) ✔ | 57.1512 (+471.5%) ✔ |
| lum_span_12 | [40, 255] | — | 134 (Δ from band +0) ✔ | 164.277 (Δ from band +0) ✔ |
| mean_lum_13 | [12, 245] | — | 167.443 (Δ from band +0) ✔ | 128.423 (Δ from band +0) ✔ |
| nonblack_frac_13 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_13 | 10 | — | 11.4724 (+14.7%) ✔ | 57.1657 (+471.7%) ✔ |
| lum_span_13 | [40, 255] | — | 133 (Δ from band +0) ✔ | 184.899 (Δ from band +0) ✔ |
| mean_lum_14 | [12, 245] | — | 167.421 (Δ from band +0) ✔ | 128.451 (Δ from band +0) ✔ |
| nonblack_frac_14 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_14 | 10 | — | 11.404 (+14.0%) ✔ | 57.1645 (+471.6%) ✔ |
| lum_span_14 | [40, 255] | — | 134 (Δ from band +0) ✔ | 199.992 (Δ from band +0) ✔ |
| mean_lum_15 | [12, 245] | — | 167.404 (Δ from band +0) ✔ | 128.484 (Δ from band +0) ✔ |
| nonblack_frac_15 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999998 (Δ from band +0) ✔ |
| channel_std_15 | 10 | — | 11.3173 (+13.2%) ✔ | 57.1674 (+471.7%) ✔ |
| lum_span_15 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.583 (Δ from band +0) ✔ |
| mean_lum_16 | [12, 245] | — | 167.384 (Δ from band +0) ✔ | 128.485 (Δ from band +0) ✔ |
| nonblack_frac_16 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999998 (Δ from band +0) ✔ |
| channel_std_16 | 10 | — | 11.2417 (+12.4%) ✔ | 57.1707 (+471.7%) ✔ |
| lum_span_16 | [40, 255] | — | 134 (Δ from band +0) ✔ | 204.154 (Δ from band +0) ✔ |
| mean_lum_17 | [12, 245] | — | 167.367 (Δ from band +0) ✔ | 128.468 (Δ from band +0) ✔ |
| nonblack_frac_17 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999992 (Δ from band +0) ✔ |
| channel_std_17 | 10 | — | 11.1774 (+11.8%) ✔ | 57.1686 (+471.7%) ✔ |
| lum_span_17 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.626 (Δ from band +0) ✔ |
| mean_lum_18 | [12, 245] | — | 167.357 (Δ from band +0) ✔ | 128.448 (Δ from band +0) ✔ |
| nonblack_frac_18 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999988 (Δ from band +0) ✔ |
| channel_std_18 | 10 | — | 11.128 (+11.3%) ✔ | 57.1711 (+471.7%) ✔ |
| lum_span_18 | [40, 255] | — | 133 (Δ from band +0) ✔ | 201.294 (Δ from band +0) ✔ |
| mean_lum_19 | [12, 245] | — | 167.34 (Δ from band +0) ✔ | 128.438 (Δ from band +0) ✔ |
| nonblack_frac_19 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.99999 (Δ from band +0) ✔ |
| channel_std_19 | 10 | — | 11.07 (+10.7%) ✔ | 57.1725 (+471.7%) ✔ |
| lum_span_19 | [40, 255] | — | 133 (Δ from band +0) ✔ | 202.791 (Δ from band +0) ✔ |
| mean_lum_20 | [12, 245] | — | 167.322 (Δ from band +0) ✔ | 128.431 (Δ from band +0) ✔ |
| nonblack_frac_20 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999988 (Δ from band +0) ✔ |
| channel_std_20 | 10 | — | 11.0069 (+10.1%) ✔ | 57.1722 (+471.7%) ✔ |
| lum_span_20 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.795 (Δ from band +0) ✔ |
| mean_lum_21 | [12, 245] | — | 167.304 (Δ from band +0) ✔ | 128.412 (Δ from band +0) ✔ |
| nonblack_frac_21 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999985 (Δ from band +0) ✔ |
| channel_std_21 | 10 | — | 10.9438 (+9.4%) ✔ | 57.1778 (+471.8%) ✔ |
| lum_span_21 | [40, 255] | — | 133 (Δ from band +0) ✔ | 207.366 (Δ from band +0) ✔ |
| mean_lum_22 | [12, 245] | — | 167.288 (Δ from band +0) ✔ | 128.387 (Δ from band +0) ✔ |
| nonblack_frac_22 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999979 (Δ from band +0) ✔ |
| channel_std_22 | 10 | — | 10.8834 (+8.8%) ✔ | 57.1783 (+471.8%) ✔ |
| lum_span_22 | [40, 255] | — | 134 (Δ from band +0) ✔ | 202.222 (Δ from band +0) ✔ |
| mean_lum_23 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.352 (Δ from band +0) ✔ |
| nonblack_frac_23 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999975 (Δ from band +0) ✔ |
| channel_std_23 | 10 | — | 11.0119 (+10.1%) ✔ | 57.182 (+471.8%) ✔ |
| lum_span_23 | [40, 255] | — | 134 (Δ from band +0) ✔ | 208.797 (Δ from band +0) ✔ |
| mean_lum_24 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.319 (Δ from band +0) ✔ |
| nonblack_frac_24 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999977 (Δ from band +0) ✔ |
| channel_std_24 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1845 (+471.8%) ✔ |
| lum_span_24 | [40, 255] | — | 134 (Δ from band +0) ✔ | 211.294 (Δ from band +0) ✔ |
| mean_lum_25 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.291 (Δ from band +0) ✔ |
| nonblack_frac_25 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999963 (Δ from band +0) ✔ |
| channel_std_25 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1865 (+471.9%) ✔ |
| lum_span_25 | [40, 255] | — | 134 (Δ from band +0) ✔ | 210.366 (Δ from band +0) ✔ |
| mean_lum_26 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.269 (Δ from band +0) ✔ |
| nonblack_frac_26 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999971 (Δ from band +0) ✔ |
| channel_std_26 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1867 (+471.9%) ✔ |
| lum_span_26 | [40, 255] | — | 134 (Δ from band +0) ✔ | 207.583 (Δ from band +0) ✔ |
| mean_lum_27 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.236 (Δ from band +0) ✔ |
| nonblack_frac_27 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999956 (Δ from band +0) ✔ |
| channel_std_27 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1865 (+471.9%) ✔ |
| lum_span_27 | [40, 255] | — | 134 (Δ from band +0) ✔ | 209.852 (Δ from band +0) ✔ |
| mean_lum_28 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.188 (Δ from band +0) ✔ |
| nonblack_frac_28 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999958 (Δ from band +0) ✔ |
| channel_std_28 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1852 (+471.9%) ✔ |
| lum_span_28 | [40, 255] | — | 134 (Δ from band +0) ✔ | 207.294 (Δ from band +0) ✔ |
| mean_lum_29 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.137 (Δ from band +0) ✔ |
| nonblack_frac_29 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999954 (Δ from band +0) ✔ |
| channel_std_29 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1844 (+471.8%) ✔ |
| lum_span_29 | [40, 255] | — | 134 (Δ from band +0) ✔ | 206.575 (Δ from band +0) ✔ |
| mean_lum_30 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.088 (Δ from band +0) ✔ |
| nonblack_frac_30 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999944 (Δ from band +0) ✔ |
| channel_std_30 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1853 (+471.9%) ✔ |
| lum_span_30 | [40, 255] | — | 134 (Δ from band +0) ✔ | 204.294 (Δ from band +0) ✔ |
| mean_lum_31 | [12, 245] | — | 167.272 (Δ from band +0) ✔ | 128.059 (Δ from band +0) ✔ |
| nonblack_frac_31 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999932 (Δ from band +0) ✔ |
| channel_std_31 | 10 | — | 11.0119 (+10.1%) ✔ | 57.1895 (+471.9%) ✔ |
| lum_span_31 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.294 (Δ from band +0) ✔ |
| mean_lum_32 | [12, 245] | — | 167.541 (Δ from band +0) ✔ | 128.645 (Δ from band +0) ✔ |
| nonblack_frac_32 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_32 | 10 | — | 12.7889 (+27.9%) ✔ | 57.1389 (+471.4%) ✔ |
| lum_span_32 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147.589 (Δ from band +0) ✔ |
| mean_lum_33 | [12, 245] | — | 167.506 (Δ from band +0) ✔ | 128.617 (Δ from band +0) ✔ |
| nonblack_frac_33 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_33 | 10 | — | 12.9848 (+29.8%) ✔ | 57.1291 (+471.3%) ✔ |
| lum_span_33 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147 (Δ from band +0) ✔ |
| mean_lum_34 | [12, 245] | — | 167.471 (Δ from band +0) ✔ | 128.605 (Δ from band +0) ✔ |
| nonblack_frac_34 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_34 | 10 | — | 13.1623 (+31.6%) ✔ | 57.127 (+471.3%) ✔ |
| lum_span_34 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147.158 (Δ from band +0) ✔ |
| mean_lum_35 | [12, 245] | — | 167.453 (Δ from band +0) ✔ | 128.593 (Δ from band +0) ✔ |
| nonblack_frac_35 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_35 | 10 | — | 13.2588 (+32.6%) ✔ | 57.1244 (+471.2%) ✔ |
| lum_span_35 | [40, 255] | — | 133 (Δ from band +0) ✔ | 149.417 (Δ from band +0) ✔ |
| lag_35 | 0.8 | — | 0.8 (+0.0%) ✔ | — |
| gap_35 | 1 | — | 0.676471 (-32.4%) ✔ | — |
| mean_lum_36 | [12, 245] | — | 167.42 (Δ from band +0) ✔ | 128.575 (Δ from band +0) ✔ |
| nonblack_frac_36 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_36 | 10 | — | 13.4278 (+34.3%) ✔ | 57.1238 (+471.2%) ✔ |
| lum_span_36 | [40, 255] | — | 133 (Δ from band +0) ✔ | 147 (Δ from band +0) ✔ |
| lag_36 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_36 | 1 | — | 0.691176 (-30.9%) ✔ | 0.120495 (-88.0%) ✔ |
| mean_lum_37 | [12, 245] | — | 167.387 (Δ from band +0) ✔ | 128.553 (Δ from band +0) ✔ |
| nonblack_frac_37 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_37 | 10 | — | 13.5953 (+36.0%) ✔ | 57.1237 (+471.2%) ✔ |
| lum_span_37 | [40, 255] | — | 133 (Δ from band +0) ✔ | 149.345 (Δ from band +0) ✔ |
| lag_37 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_37 | 1 | — | 0.735294 (-26.5%) ✔ | 0.136875 (-86.3%) ✔ |
| mean_lum_38 | [12, 245] | — | 167.357 (Δ from band +0) ✔ | 128.551 (Δ from band +0) ✔ |
| nonblack_frac_38 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_38 | 10 | — | 13.7488 (+37.5%) ✔ | 57.1195 (+471.2%) ✔ |
| lum_span_38 | [40, 255] | — | 133 (Δ from band +0) ✔ | 150.147 (Δ from band +0) ✔ |
| lag_38 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_38 | 1 | — | 0.686567 (-31.3%) ✔ | 0.125456 (-87.5%) ✔ |
| mean_lum_39 | [12, 245] | — | 167.391 (Δ from band +0) ✔ | 128.55 (Δ from band +0) ✔ |
| nonblack_frac_39 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_39 | 10 | — | 13.6609 (+36.6%) ✔ | 57.1159 (+471.2%) ✔ |
| lum_span_39 | [40, 255] | — | 132 (Δ from band +0) ✔ | 171.291 (Δ from band +0) ✔ |
| lag_39 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_39 | 1 | — | 0.636364 (-36.4%) ✔ | 0.132318 (-86.8%) ✔ |
| mean_lum_40 | [12, 245] | — | 167.438 (Δ from band +0) ✔ | 128.528 (Δ from band +0) ✔ |
| nonblack_frac_40 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_40 | 10 | — | 13.2976 (+33.0%) ✔ | 57.1158 (+471.2%) ✔ |
| lum_span_40 | [40, 255] | — | 133 (Δ from band +0) ✔ | 172.996 (Δ from band +0) ✔ |
| lag_40 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| gap_40 | 1 | — | 0.727273 (-27.3%) ✔ | 0.12795 (-87.2%) ✔ |
| mean_lum_41 | [12, 245] | — | 167.508 (Δ from band +0) ✔ | 128.513 (Δ from band +0) ✔ |
| nonblack_frac_41 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_41 | 10 | — | 11.7625 (+17.6%) ✔ | 57.1182 (+471.2%) ✔ |
| lum_span_41 | [40, 255] | — | 133 (Δ from band +0) ✔ | 190.15 (Δ from band +0) ✔ |
| mean_lum_42 | [12, 245] | — | 167.488 (Δ from band +0) ✔ | 128.483 (Δ from band +0) ✔ |
| nonblack_frac_42 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_42 | 10 | — | 11.6355 (+16.4%) ✔ | 57.116 (+471.2%) ✔ |
| lum_span_42 | [40, 255] | — | 134 (Δ from band +0) ✔ | 165.766 (Δ from band +0) ✔ |
| mean_lum_43 | [12, 245] | — | 167.466 (Δ from band +0) ✔ | 128.495 (Δ from band +0) ✔ |
| nonblack_frac_43 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_43 | 10 | — | 11.6054 (+16.1%) ✔ | 57.1281 (+471.3%) ✔ |
| lum_span_43 | [40, 255] | — | 133 (Δ from band +0) ✔ | 171.579 (Δ from band +0) ✔ |
| mean_lum_44 | [12, 245] | — | 167.447 (Δ from band +0) ✔ | 128.443 (Δ from band +0) ✔ |
| nonblack_frac_44 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_44 | 10 | — | 11.5228 (+15.2%) ✔ | 57.156 (+471.6%) ✔ |
| lum_span_44 | [40, 255] | — | 134 (Δ from band +0) ✔ | 172 (Δ from band +0) ✔ |
| mean_lum_45 | [12, 245] | — | 167.437 (Δ from band +0) ✔ | 128.431 (Δ from band +0) ✔ |
| nonblack_frac_45 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_45 | 10 | — | 11.4853 (+14.9%) ✔ | 57.1678 (+471.7%) ✔ |
| lum_span_45 | [40, 255] | — | 133 (Δ from band +0) ✔ | 176.723 (Δ from band +0) ✔ |
| mean_lum_46 | [12, 245] | — | 167.414 (Δ from band +0) ✔ | 128.462 (Δ from band +0) ✔ |
| nonblack_frac_46 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_46 | 10 | — | 11.4085 (+14.1%) ✔ | 57.1668 (+471.7%) ✔ |
| lum_span_46 | [40, 255] | — | 134 (Δ from band +0) ✔ | 196.201 (Δ from band +0) ✔ |
| mean_lum_47 | [12, 245] | — | 167.398 (Δ from band +0) ✔ | 128.494 (Δ from band +0) ✔ |
| nonblack_frac_47 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999998 (Δ from band +0) ✔ |
| channel_std_47 | 10 | — | 11.3295 (+13.3%) ✔ | 57.17 (+471.7%) ✔ |
| lum_span_47 | [40, 255] | — | 134 (Δ from band +0) ✔ | 195.932 (Δ from band +0) ✔ |
| mean_lum_48 | [12, 245] | — | 167.377 (Δ from band +0) ✔ | 128.491 (Δ from band +0) ✔ |
| nonblack_frac_48 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999998 (Δ from band +0) ✔ |
| channel_std_48 | 10 | — | 11.2629 (+12.6%) ✔ | 57.1728 (+471.7%) ✔ |
| lum_span_48 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.511 (Δ from band +0) ✔ |
| mean_lum_49 | [12, 245] | — | 167.36 (Δ from band +0) ✔ | 128.476 (Δ from band +0) ✔ |
| nonblack_frac_49 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999996 (Δ from band +0) ✔ |
| channel_std_49 | 10 | — | 11.192 (+11.9%) ✔ | 57.1698 (+471.7%) ✔ |
| lum_span_49 | [40, 255] | — | 134 (Δ from band +0) ✔ | 202.23 (Δ from band +0) ✔ |
| mean_lum_50 | [12, 245] | — | 167.35 (Δ from band +0) ✔ | 128.454 (Δ from band +0) ✔ |
| nonblack_frac_50 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999985 (Δ from band +0) ✔ |
| channel_std_50 | 10 | — | 11.1496 (+11.5%) ✔ | 57.1733 (+471.7%) ✔ |
| lum_span_50 | [40, 255] | — | 133 (Δ from band +0) ✔ | 201.357 (Δ from band +0) ✔ |
| mean_lum_51 | [12, 245] | — | 167.333 (Δ from band +0) ✔ | 128.444 (Δ from band +0) ✔ |
| nonblack_frac_51 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999988 (Δ from band +0) ✔ |
| channel_std_51 | 10 | — | 11.0842 (+10.8%) ✔ | 57.1745 (+471.7%) ✔ |
| lum_span_51 | [40, 255] | — | 133 (Δ from band +0) ✔ | 199.651 (Δ from band +0) ✔ |
| mean_lum_52 | [12, 245] | — | 167.315 (Δ from band +0) ✔ | 128.436 (Δ from band +0) ✔ |
| nonblack_frac_52 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999983 (Δ from band +0) ✔ |
| channel_std_52 | 10 | — | 11.0188 (+10.2%) ✔ | 57.1769 (+471.8%) ✔ |
| lum_span_52 | [40, 255] | — | 134 (Δ from band +0) ✔ | 209.366 (Δ from band +0) ✔ |
| mean_lum_53 | [12, 245] | — | 167.296 (Δ from band +0) ✔ | 128.413 (Δ from band +0) ✔ |
| nonblack_frac_53 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999986 (Δ from band +0) ✔ |
| channel_std_53 | 10 | — | 10.9557 (+9.6%) ✔ | 57.1804 (+471.8%) ✔ |
| lum_span_53 | [40, 255] | — | 133 (Δ from band +0) ✔ | 199.651 (Δ from band +0) ✔ |
| mean_lum_54 | [12, 245] | — | 167.281 (Δ from band +0) ✔ | 128.386 (Δ from band +0) ✔ |
| nonblack_frac_54 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999983 (Δ from band +0) ✔ |
| channel_std_54 | 10 | — | 10.8895 (+8.9%) ✔ | 57.1805 (+471.8%) ✔ |
| lum_span_54 | [40, 255] | — | 134 (Δ from band +0) ✔ | 209.434 (Δ from band +0) ✔ |
| mean_lum_55 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.352 (Δ from band +0) ✔ |
| nonblack_frac_55 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999986 (Δ from band +0) ✔ |
| channel_std_55 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1833 (+471.8%) ✔ |
| lum_span_55 | [40, 255] | — | 134 (Δ from band +0) ✔ | 211.797 (Δ from band +0) ✔ |
| mean_lum_56 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.32 (Δ from band +0) ✔ |
| nonblack_frac_56 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999975 (Δ from band +0) ✔ |
| channel_std_56 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1864 (+471.9%) ✔ |
| lum_span_56 | [40, 255] | — | 134 (Δ from band +0) ✔ | 208.575 (Δ from band +0) ✔ |
| mean_lum_57 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.29 (Δ from band +0) ✔ |
| nonblack_frac_57 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999959 (Δ from band +0) ✔ |
| channel_std_57 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1895 (+471.9%) ✔ |
| lum_span_57 | [40, 255] | — | 134 (Δ from band +0) ✔ | 205.438 (Δ from band +0) ✔ |
| mean_lum_58 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.268 (Δ from band +0) ✔ |
| nonblack_frac_58 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999973 (Δ from band +0) ✔ |
| channel_std_58 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1892 (+471.9%) ✔ |
| lum_span_58 | [40, 255] | — | 134 (Δ from band +0) ✔ | 200.438 (Δ from band +0) ✔ |
| mean_lum_59 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.234 (Δ from band +0) ✔ |
| nonblack_frac_59 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999954 (Δ from band +0) ✔ |
| channel_std_59 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1882 (+471.9%) ✔ |
| lum_span_59 | [40, 255] | — | 134 (Δ from band +0) ✔ | 210.068 (Δ from band +0) ✔ |
| mean_lum_60 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.184 (Δ from band +0) ✔ |
| nonblack_frac_60 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999954 (Δ from band +0) ✔ |
| channel_std_60 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1872 (+471.9%) ✔ |
| lum_span_60 | [40, 255] | — | 134 (Δ from band +0) ✔ | 204.787 (Δ from band +0) ✔ |
| mean_lum_61 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.131 (Δ from band +0) ✔ |
| nonblack_frac_61 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999956 (Δ from band +0) ✔ |
| channel_std_61 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1861 (+471.9%) ✔ |
| lum_span_61 | [40, 255] | — | 134 (Δ from band +0) ✔ | 206.575 (Δ from band +0) ✔ |
| mean_lum_62 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.086 (Δ from band +0) ✔ |
| nonblack_frac_62 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999948 (Δ from band +0) ✔ |
| channel_std_62 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1871 (+471.9%) ✔ |
| lum_span_62 | [40, 255] | — | 134 (Δ from band +0) ✔ | 203.575 (Δ from band +0) ✔ |
| mean_lum_63 | [12, 245] | — | 167.266 (Δ from band +0) ✔ | 128.059 (Δ from band +0) ✔ |
| nonblack_frac_63 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 0.999938 (Δ from band +0) ✔ |
| channel_std_63 | 10 | — | 11.1158 (+11.2%) ✔ | 57.1913 (+471.9%) ✔ |
| lum_span_63 | [40, 255] | — | 134 (Δ from band +0) ✔ | 208.791 (Δ from band +0) ✔ |
| lag_9 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_9 | [0.632836, 1.89851] | — | — | 1.27237 (Δ from band +0) ✔ |
| lag_10 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_10 | [0.629933, 1.8898] | — | — | 1.2491 (Δ from band +0) ✔ |
| lag_11 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_11 | [0.627033, 1.8811] | — | — | 1.2433 (Δ from band +0) ✔ |
| lag_12 | 8 | — | — | 8 (+0.0%) ✔ |
| gap_12 | [0.624152, 1.87246] | — | — | 1.25524 (Δ from band +0) ✔ |
| lag_13 | 8.4985 | — | — | 8.47454 (-0.3%) ✔ |
| gap_13 | [0.621308, 1.86393] | — | — | 1.23827 (Δ from band +0) ✔ |
| lag_14 | 8.4985 | — | — | 8.5641 (+0.8%) ✔ |
| gap_14 | [0.618467, 1.8554] | — | — | 1.18309 (Δ from band +0) ✔ |
| lag_15 | 8.4985 | — | — | 8.53914 (+0.5%) ✔ |
| gap_15 | [0.615645, 1.84693] | — | — | 1.38358 (Δ from band +0) ✔ |
| lag_16 | 8.4985 | — | — | 8.51143 (+0.2%) ✔ |
| gap_16 | [0.61286, 1.83858] | — | — | 1.29423 (Δ from band +0) ✔ |
| lag_17 | 8.4985 | — | — | 8.57131 (+0.9%) ✔ |
| gap_17 | [0.610076, 1.83023] | — | — | 1.30772 (Δ from band +0) ✔ |
| lag_18 | 8.4985 | — | — | 8.53637 (+0.4%) ✔ |
| gap_18 | [0.607311, 1.82193] | — | — | 1.30908 (Δ from band +0) ✔ |
| lag_19 | 8.4985 | — | — | 8.55666 (+0.7%) ✔ |
| gap_19 | [0.604582, 1.81375] | — | — | 1.29955 (Δ from band +0) ✔ |
| lag_20 | 8.4985 | — | — | 8.56545 (+0.8%) ✔ |
| gap_20 | [0.601854, 1.80556] | — | — | 1.30502 (Δ from band +0) ✔ |
| lag_21 | 8.4985 | — | — | 8.5342 (+0.4%) ✔ |
| gap_21 | [0.599145, 1.79744] | — | — | 1.28161 (Δ from band +0) ✔ |
| lag_22 | 8.4985 | — | — | 8.53075 (+0.4%) ✔ |
| gap_22 | [0.596471, 1.78941] | — | — | 1.26585 (Δ from band +0) ✔ |
| lag_23 | 8.4985 | — | — | 8.53292 (+0.4%) ✔ |
| gap_23 | [0.593798, 1.78139] | — | — | 1.26475 (Δ from band +0) ✔ |
| lag_24 | 8.4985 | — | — | 8.54974 (+0.6%) ✔ |
| gap_24 | [0.591159, 1.77348] | — | — | 1.25784 (Δ from band +0) ✔ |
| lag_25 | 8.4985 | — | — | 8.50005 (+0.0%) ✔ |
| gap_25 | [0.588522, 1.76557] | — | — | 1.25948 (Δ from band +0) ✔ |
| lag_26 | 8.4985 | — | — | 8.5252 (+0.3%) ✔ |
| gap_26 | [0.585902, 1.75771] | — | — | 1.24924 (Δ from band +0) ✔ |
| lag_27 | 8.4985 | — | — | 8.54512 (+0.5%) ✔ |
| gap_27 | [0.583316, 1.74995] | — | — | 1.24399 (Δ from band +0) ✔ |
| lag_28 | 8.4985 | — | — | 8.57912 (+0.9%) ✔ |
| gap_28 | [0.580731, 1.74219] | — | — | 1.24447 (Δ from band +0) ✔ |
| lag_29 | 8.4985 | — | — | 8.574 (+0.9%) ✔ |
| gap_29 | [0.578163, 1.73449] | — | — | 1.22969 (Δ from band +0) ✔ |
| lag_30 | 8.4985 | — | — | 8.58334 (+1.0%) ✔ |
| gap_30 | [0.575627, 1.72688] | — | — | 1.21833 (Δ from band +0) ✔ |
| lag_31 | 8.4985 | — | — | 8.52011 (+0.3%) ✔ |
| gap_31 | [0.573093, 1.71928] | — | — | 1.23153 (Δ from band +0) ✔ |
| lag_41 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_41 | 1 | — | — | 0.127092 (-87.3%) ✔ |
| lag_42 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_42 | 1 | — | — | 0.117621 (-88.2%) ✔ |
| lag_43 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_43 | 1 | — | — | 0.143546 (-85.6%) ✔ |
| lag_44 | 0.8 | — | — | 0.8 (-0.0%) ✔ |
| gap_44 | 1 | — | — | 0.131003 (-86.9%) ✔ |
| lag_45 | 0.804985 | — | — | 0.816416 (+1.4%) ✔ |
| gap_45 | 1 | — | — | 0.139439 (-86.1%) ✔ |
| lag_46 | 0.804985 | — | — | 0.802119 (-0.4%) ✔ |
| gap_46 | 1 | — | — | 0.00739372 (-99.3%) ✔ |
| lag_47 | 0.804985 | — | — | 0.803341 (-0.2%) ✔ |
| gap_47 | 1 | — | — | 0.0780406 (-92.2%) ✔ |
| lag_48 | 0.804985 | — | — | 0.802336 (-0.3%) ✔ |
| gap_48 | 1 | — | — | 0.12835 (-87.2%) ✔ |
| lag_49 | 0.804985 | — | — | 0.803147 (-0.2%) ✔ |
| gap_49 | 1 | — | — | 0.14227 (-85.8%) ✔ |
| lag_50 | 0.804985 | — | — | 0.802176 (-0.3%) ✔ |
| gap_50 | 1 | — | — | 0.13208 (-86.8%) ✔ |
| lag_51 | 0.804985 | — | — | 0.813302 (+1.0%) ✔ |
| gap_51 | 1 | — | — | 0.140857 (-85.9%) ✔ |
| lag_52 | 0.804985 | — | — | 0.801398 (-0.4%) ✔ |
| gap_52 | 1 | — | — | 0.114693 (-88.5%) ✔ |
| lag_53 | 0.804985 | — | — | 0.804082 (-0.1%) ✔ |
| gap_53 | 1 | — | — | 0.119777 (-88.0%) ✔ |
| lag_54 | 0.804985 | — | — | 0.80241 (-0.3%) ✔ |
| gap_54 | 1 | — | — | 0.133966 (-86.6%) ✔ |
| lag_55 | 0.804985 | — | — | 0.804024 (-0.1%) ✔ |
| gap_55 | 1 | — | — | 0.119759 (-88.0%) ✔ |
| lag_56 | 0.804985 | — | — | 0.802425 (-0.3%) ✔ |
| gap_56 | 1 | — | — | 0.11518 (-88.5%) ✔ |
| lag_57 | 0.804985 | — | — | 0.802154 (-0.4%) ✔ |
| gap_57 | 1 | — | — | 0.123692 (-87.6%) ✔ |
| lag_58 | 0.804985 | — | — | 0.802398 (-0.3%) ✔ |
| gap_58 | 1 | — | — | 0.113189 (-88.7%) ✔ |
| lag_59 | 0.804985 | — | — | 0.804171 (-0.1%) ✔ |
| gap_59 | 1 | — | — | 0.118045 (-88.2%) ✔ |
| lag_60 | 0.804985 | — | — | 0.802271 (-0.3%) ✔ |
| gap_60 | 1 | — | — | 0.11417 (-88.6%) ✔ |
| lag_61 | 0.804985 | — | — | 0.809749 (+0.6%) ✔ |
| gap_61 | 1 | — | — | 0.103956 (-89.6%) ✔ |
| lag_62 | 0.804985 | — | — | 0.809213 (+0.5%) ✔ |
| gap_62 | 1 | — | — | 0.10876 (-89.1%) ✔ |
| lag_63 | 0.804985 | — | — | 0.802275 (-0.3%) ✔ |
| gap_63 | 1 | — | — | 0.116241 (-88.4%) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Isaac 6.0.1 passes the recorded nonblack checks. Pixel-gap and steady-law checks are unavailable.
The green bar marks the commanded front face. Contact adds the steady cube reaction.

[Isaac 6.0.1 visual trace](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/isaac_ref/D1-viz-6.0.1.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/D1-viz.json)

[D1-side-by-side.mp4](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/artifacts/D1-side-by-side.mp4) · [D1-10000-08.png](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/artifacts/D1-10000-08.png)

[MuJoCo measurements](../test/results/D1-viz.json)

[D1-viz.mp4](../test/results/artifacts/D1-viz.mp4) · [D1-1e+04-00.png](../test/results/artifacts/D1-frames/D1-1e+04-00.png)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| frames[10000,0].i | 0 | 0 (0.0%) | N/A |
| frames[10000,0].t_s | 1 | 1 (+0.0%) | N/A |
| frames[10000,0].cmd_x_m | 0 | 0 (0.0%) | N/A |
| frames[10000,0].actual_x_m | 0 | 0 (0.0%) | N/A |
| frames[10000,0].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,0].cube_speed_mps | 7.41737e-06 | 0.000998365 (+13359.8%) | N/A |
| frames[10000,0].frame_mean_luminance | 156.123 | 167.544 (+7.3%) | N/A |
| frames[10000,0].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,0].backoff_mm | 0 | 0 (0.0%) | N/A |
| frames[10000,1].i | 1 | 1 (+0.0%) | N/A |
| frames[10000,1].t_s | 1.23333 | 1.23333 (+0.0%) | N/A |
| frames[10000,1].cmd_x_m | 0.0933333 | 0.0933333 (+0.0%) | N/A |
| frames[10000,1].actual_x_m | 0.0883554 | 0.0853334 (-3.4%) | N/A |
| frames[10000,1].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,1].cube_speed_mps | 7.68303e-06 | 0.000908427 (+11723.8%) | N/A |
| frames[10000,1].frame_mean_luminance | 156.126 | 167.516 (+7.3%) | N/A |
| frames[10000,1].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,1].backoff_mm | 4.97798 | 7.99995 (+60.7%) | N/A |
| frames[10000,2].i | 2 | 2 (+0.0%) | N/A |
| frames[10000,2].t_s | 1.45 | 1.45 (+0.0%) | N/A |
| frames[10000,2].cmd_x_m | 0.18 | 0.18 (+0.0%) | N/A |
| frames[10000,2].actual_x_m | 0.175022 | 0.172 (-1.7%) | N/A |
| frames[10000,2].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,2].cube_speed_mps | 1.86993e-06 | 0.000797164 (+42530.7%) | N/A |
| frames[10000,2].frame_mean_luminance | 156.128 | 167.486 (+7.3%) | N/A |
| frames[10000,2].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,2].backoff_mm | 4.97795 | 8 (+60.7%) | N/A |
| frames[10000,3].i | 3 | 3 (+0.0%) | N/A |
| frames[10000,3].t_s | 1.68333 | 1.68333 (+0.0%) | N/A |
| frames[10000,3].cmd_x_m | 0.273333 | 0.273333 (+0.0%) | N/A |
| frames[10000,3].actual_x_m | 0.268355 | 0.265333 (-1.1%) | N/A |
| frames[10000,3].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,3].cube_speed_mps | 7.67259e-06 | 0.000692533 (+8926.1%) | N/A |
| frames[10000,3].frame_mean_luminance | 156.129 | 167.457 (+7.3%) | N/A |
| frames[10000,3].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,3].backoff_mm | 4.97793 | 8 (+60.7%) | N/A |
| frames[10000,4].i | 4 | 4 (+0.0%) | N/A |
| frames[10000,4].t_s | 1.9 | 1.9 (+0.0%) | N/A |
| frames[10000,4].cmd_x_m | 0.36 | 0.36 (+0.0%) | N/A |
| frames[10000,4].actual_x_m | 0.355022 | 0.352 (-0.9%) | N/A |
| frames[10000,4].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,4].cube_speed_mps | 1.44941e-05 | 0.000607712 (+4092.8%) | N/A |
| frames[10000,4].frame_mean_luminance | 156.132 | 167.423 (+7.2%) | N/A |
| frames[10000,4].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,4].backoff_mm | 4.97793 | 8 (+60.7%) | N/A |
| frames[10000,5].i | 5 | 5 (+0.0%) | N/A |
| frames[10000,5].t_s | 2.13333 | 2.13333 (+0.0%) | N/A |
| frames[10000,5].cmd_x_m | 0.453333 | 0.453333 (+0.0%) | N/A |
| frames[10000,5].actual_x_m | 0.448355 | 0.445333 (-0.7%) | N/A |
| frames[10000,5].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,5].cube_speed_mps | 2.84303e-06 | 0.000527947 (+18469.9%) | N/A |
| frames[10000,5].frame_mean_luminance | 156.134 | 167.397 (+7.2%) | N/A |
| frames[10000,5].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,5].backoff_mm | 4.97793 | 8 (+60.7%) | N/A |
| frames[10000,6].i | 6 | 6 (+0.0%) | N/A |
| frames[10000,6].t_s | 2.35 | 2.35 (+0.0%) | N/A |
| frames[10000,6].cmd_x_m | 0.54 | 0.54 (+0.0%) | N/A |
| frames[10000,6].actual_x_m | 0.535022 | 0.532 (-0.6%) | N/A |
| frames[10000,6].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,6].cube_speed_mps | 7.31957e-06 | 0.000463285 (+6229.4%) | N/A |
| frames[10000,6].frame_mean_luminance | 156.136 | 167.371 (+7.2%) | N/A |
| frames[10000,6].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,6].backoff_mm | 4.97816 | 8 (+60.7%) | N/A |
| frames[10000,7].i | 7 | 7 (+0.0%) | N/A |
| frames[10000,7].t_s | 2.58333 | 2.58333 (+0.0%) | N/A |
| frames[10000,7].cmd_x_m | 0.633333 | 0.633333 (+0.0%) | N/A |
| frames[10000,7].actual_x_m | 0.628355 | 0.625333 (-0.5%) | N/A |
| frames[10000,7].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,7].cube_speed_mps | 2.74069e-06 | 0.000402477 (+14585.2%) | N/A |
| frames[10000,7].frame_mean_luminance | 156.134 | 167.359 (+7.2%) | N/A |
| frames[10000,7].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,7].backoff_mm | 4.97825 | 8 (+60.7%) | N/A |
| frames[10000,8].i | 8 | 8 (+0.0%) | N/A |
| frames[10000,8].t_s | 2.8 | 2.8 (+0.0%) | N/A |
| frames[10000,8].cmd_x_m | 0.72 | 0.72 (+0.0%) | N/A |
| frames[10000,8].actual_x_m | 0.715022 | 0.712 (-0.4%) | N/A |
| frames[10000,8].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[10000,8].cube_speed_mps | 7.69864e-06 | 0.000353182 (+4487.6%) | N/A |
| frames[10000,8].frame_mean_luminance | 156.121 | 167.431 (+7.2%) | N/A |
| frames[10000,8].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,8].backoff_mm | 4.97821 | 8 (+60.7%) | N/A |
| frames[10000,9].i | 9 | 9 (+0.0%) | N/A |
| frames[10000,9].t_s | 3.03333 | 3.03333 (+0.0%) | N/A |
| frames[10000,9].cmd_x_m | 0.813333 | 0.813333 (+0.0%) | N/A |
| frames[10000,9].actual_x_m | 0.80651 | 0.805333 (-0.1%) | N/A |
| frames[10000,9].cube_x_m | 1.00652 | 1 (-0.6%) | N/A |
| frames[10000,9].cube_speed_mps | 0.339075 | 0.000306825 (-99.9%) | N/A |
| frames[10000,9].frame_mean_luminance | 156.102 | 167.504 (+7.3%) | N/A |
| frames[10000,9].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,9].backoff_mm | 6.82306 | 8 (+17.2%) | N/A |
| frames[10000,10].i | 10 | 10 (+0.0%) | N/A |
| frames[10000,10].t_s | 3.25 | 3.25 (+0.0%) | N/A |
| frames[10000,10].cmd_x_m | 0.9 | 0.9 (+0.0%) | N/A |
| frames[10000,10].actual_x_m | 0.894472 | 0.888683 (-0.6%) | N/A |
| frames[10000,10].cube_x_m | 1.09451 | 1.08357 (-1.0%) | N/A |
| frames[10000,10].cube_speed_mps | 0.400036 | 0.394412 (-1.4%) | N/A |
| frames[10000,10].frame_mean_luminance | 156.101 | 167.505 (+7.3%) | N/A |
| frames[10000,10].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,10].backoff_mm | 5.52847 | 11.3171 (+104.7%) | N/A |
| frames[10000,11].i | 11 | 11 (+0.0%) | N/A |
| frames[10000,11].t_s | 3.48333 | 3.48333 (+0.0%) | N/A |
| frames[10000,11].cmd_x_m | 0.993333 | 0.993333 (+0.0%) | N/A |
| frames[10000,11].actual_x_m | 0.987805 | 0.981793 (-0.6%) | N/A |
| frames[10000,11].cube_x_m | 1.18784 | 1.17691 (-0.9%) | N/A |
| frames[10000,11].cube_speed_mps | 0.400057 | 0.400915 (+0.2%) | N/A |
| frames[10000,11].frame_mean_luminance | 156.102 | 167.486 (+7.3%) | N/A |
| frames[10000,11].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,11].backoff_mm | 5.52868 | 11.5402 (+108.7%) | N/A |
| frames[10000,12].i | 12 | 12 (+0.0%) | N/A |
| frames[10000,12].t_s | 3.7 | 3.7 (+0.0%) | N/A |
| frames[10000,12].cmd_x_m | 1.08 | 1.08 (-0.0%) | N/A |
| frames[10000,12].actual_x_m | 1.07447 | 1.06846 (-0.6%) | N/A |
| frames[10000,12].cube_x_m | 1.2745 | 1.26379 (-0.8%) | N/A |
| frames[10000,12].cube_speed_mps | 0.399922 | 0.401 (+0.3%) | N/A |
| frames[10000,12].frame_mean_luminance | 156.102 | 167.469 (+7.3%) | N/A |
| frames[10000,12].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,12].backoff_mm | 5.52912 | 11.5449 (+108.8%) | N/A |
| frames[10000,13].i | 13 | 13 (+0.0%) | N/A |
| frames[10000,13].t_s | 3.93333 | 3.93333 (+0.0%) | N/A |
| frames[10000,13].cmd_x_m | 1.17333 | 1.17333 (+0.0%) | N/A |
| frames[10000,13].actual_x_m | 1.1678 | 1.16179 (-0.5%) | N/A |
| frames[10000,13].cube_x_m | 1.36784 | 1.35735 (-0.8%) | N/A |
| frames[10000,13].cube_speed_mps | 0.399957 | 0.400999 (+0.3%) | N/A |
| frames[10000,13].frame_mean_luminance | 156.103 | 167.451 (+7.3%) | N/A |
| frames[10000,13].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,13].backoff_mm | 5.52897 | 11.545 (+108.8%) | N/A |
| frames[10000,14].i | 14 | 14 (+0.0%) | N/A |
| frames[10000,14].t_s | 4.15 | 4.15 (+0.0%) | N/A |
| frames[10000,14].cmd_x_m | 1.26 | 1.26 (+0.0%) | N/A |
| frames[10000,14].actual_x_m | 1.25447 | 1.24845 (-0.5%) | N/A |
| frames[10000,14].cube_x_m | 1.4545 | 1.44424 (-0.7%) | N/A |
| frames[10000,14].cube_speed_mps | 0.400036 | 0.400999 (+0.2%) | N/A |
| frames[10000,14].frame_mean_luminance | 156.101 | 167.431 (+7.3%) | N/A |
| frames[10000,14].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,14].backoff_mm | 5.52858 | 11.545 (+108.8%) | N/A |
| frames[10000,15].i | 15 | 15 (+0.0%) | N/A |
| frames[10000,15].t_s | 4.38333 | 4.38333 (+0.0%) | N/A |
| frames[10000,15].cmd_x_m | 1.35333 | 1.35333 (+0.0%) | N/A |
| frames[10000,15].actual_x_m | 1.34781 | 1.34179 (-0.4%) | N/A |
| frames[10000,15].cube_x_m | 1.54784 | 1.5378 (-0.6%) | N/A |
| frames[10000,15].cube_speed_mps | 0.400065 | 0.400999 (+0.2%) | N/A |
| frames[10000,15].frame_mean_luminance | 156.1 | 167.411 (+7.2%) | N/A |
| frames[10000,15].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,15].backoff_mm | 5.52831 | 11.545 (+108.8%) | N/A |
| frames[10000,16].i | 16 | 16 (+0.0%) | N/A |
| frames[10000,16].t_s | 4.6 | 4.6 (+0.0%) | N/A |
| frames[10000,16].cmd_x_m | 1.44 | 1.44 (+0.0%) | N/A |
| frames[10000,16].actual_x_m | 1.43447 | 1.42845 (-0.4%) | N/A |
| frames[10000,16].cube_x_m | 1.6345 | 1.62469 (-0.6%) | N/A |
| frames[10000,16].cube_speed_mps | 0.399943 | 0.400999 (+0.3%) | N/A |
| frames[10000,16].frame_mean_luminance | 156.101 | 167.398 (+7.2%) | N/A |
| frames[10000,16].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,16].backoff_mm | 5.52935 | 11.545 (+108.8%) | N/A |
| frames[10000,17].i | 17 | 17 (+0.0%) | N/A |
| frames[10000,17].t_s | 4.83333 | 4.83333 (+0.0%) | N/A |
| frames[10000,17].cmd_x_m | 1.53333 | 1.53333 (-0.0%) | N/A |
| frames[10000,17].actual_x_m | 1.5278 | 1.52179 (-0.4%) | N/A |
| frames[10000,17].cube_x_m | 1.72784 | 1.71825 (-0.6%) | N/A |
| frames[10000,17].cube_speed_mps | 0.399936 | 0.400999 (+0.3%) | N/A |
| frames[10000,17].frame_mean_luminance | 156.1 | 167.38 (+7.2%) | N/A |
| frames[10000,17].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,17].backoff_mm | 5.52908 | 11.545 (+108.8%) | N/A |
| frames[10000,18].i | 18 | 18 (+0.0%) | N/A |
| frames[10000,18].t_s | 5.05 | 5.05 (+0.0%) | N/A |
| frames[10000,18].cmd_x_m | 1.62 | 1.62 (+0.0%) | N/A |
| frames[10000,18].actual_x_m | 1.61447 | 1.60845 (-0.4%) | N/A |
| frames[10000,18].cube_x_m | 1.8145 | 1.80514 (-0.5%) | N/A |
| frames[10000,18].cube_speed_mps | 0.40005 | 0.400999 (+0.2%) | N/A |
| frames[10000,18].frame_mean_luminance | 156.099 | 167.365 (+7.2%) | N/A |
| frames[10000,18].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,18].backoff_mm | 5.52868 | 11.545 (+108.8%) | N/A |
| frames[10000,19].i | 19 | 19 (+0.0%) | N/A |
| frames[10000,19].t_s | 5.28333 | 5.28333 (+0.0%) | N/A |
| frames[10000,19].cmd_x_m | 1.71333 | 1.71333 (+0.0%) | N/A |
| frames[10000,19].actual_x_m | 1.70781 | 1.70179 (-0.4%) | N/A |
| frames[10000,19].cube_x_m | 1.90784 | 1.8987 (-0.5%) | N/A |
| frames[10000,19].cube_speed_mps | 0.400065 | 0.400999 (+0.2%) | N/A |
| frames[10000,19].frame_mean_luminance | 156.099 | 167.348 (+7.2%) | N/A |
| frames[10000,19].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,19].backoff_mm | 5.5283 | 11.545 (+108.8%) | N/A |
| frames[10000,20].i | 20 | 20 (+0.0%) | N/A |
| frames[10000,20].t_s | 5.5 | 5.5 (+0.0%) | N/A |
| frames[10000,20].cmd_x_m | 1.8 | 1.8 (+0.0%) | N/A |
| frames[10000,20].actual_x_m | 1.79447 | 1.78845 (-0.3%) | N/A |
| frames[10000,20].cube_x_m | 1.9945 | 1.98559 (-0.4%) | N/A |
| frames[10000,20].cube_speed_mps | 0.399964 | 0.400999 (+0.3%) | N/A |
| frames[10000,20].frame_mean_luminance | 156.099 | 167.333 (+7.2%) | N/A |
| frames[10000,20].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,20].backoff_mm | 5.52886 | 11.545 (+108.8%) | N/A |
| frames[10000,21].i | 21 | 21 (+0.0%) | N/A |
| frames[10000,21].t_s | 5.73333 | 5.73333 (+0.0%) | N/A |
| frames[10000,21].cmd_x_m | 1.89333 | 1.89333 (+0.0%) | N/A |
| frames[10000,21].actual_x_m | 1.8878 | 1.88179 (-0.3%) | N/A |
| frames[10000,21].cube_x_m | 2.08784 | 2.07915 (-0.4%) | N/A |
| frames[10000,21].cube_speed_mps | 0.399943 | 0.400999 (+0.3%) | N/A |
| frames[10000,21].frame_mean_luminance | 156.098 | 167.315 (+7.2%) | N/A |
| frames[10000,21].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,21].backoff_mm | 5.5293 | 11.545 (+108.8%) | N/A |
| frames[10000,22].i | 22 | 22 (+0.0%) | N/A |
| frames[10000,22].t_s | 5.95 | 5.95 (+0.0%) | N/A |
| frames[10000,22].cmd_x_m | 1.98 | 1.98 (+0.0%) | N/A |
| frames[10000,22].actual_x_m | 1.97447 | 1.96845 (-0.3%) | N/A |
| frames[10000,22].cube_x_m | 2.1745 | 2.16604 (-0.4%) | N/A |
| frames[10000,22].cube_speed_mps | 0.400057 | 0.400999 (+0.2%) | N/A |
| frames[10000,22].frame_mean_luminance | 156.097 | 167.301 (+7.2%) | N/A |
| frames[10000,22].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,22].backoff_mm | 5.52843 | 11.545 (+108.8%) | N/A |
| frames[10000,23].i | 23 | 23 (+0.0%) | N/A |
| frames[10000,23].t_s | 6.18333 | 6.18333 (+0.0%) | N/A |
| frames[10000,23].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,23].actual_x_m | 2 | 1.9995 (-0.0%) | N/A |
| frames[10000,23].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,23].cube_speed_mps | 1.4433e-05 | 4.60482e-05 (+219.0%) | N/A |
| frames[10000,23].frame_mean_luminance | 156.099 | 167.28 (+7.2%) | N/A |
| frames[10000,23].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,23].backoff_mm | 0.000357628 | 0.502407 (+140383.1%) | N/A |
| frames[10000,24].i | 24 | 24 (+0.0%) | N/A |
| frames[10000,24].t_s | 6.4 | 6.4 (+0.0%) | N/A |
| frames[10000,24].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,24].actual_x_m | 2 | 1.99949 (-0.0%) | N/A |
| frames[10000,24].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,24].cube_speed_mps | 1.4453e-05 | 4.08162e-05 (+182.4%) | N/A |
| frames[10000,24].frame_mean_luminance | 156.099 | 167.28 (+7.2%) | N/A |
| frames[10000,24].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,24].backoff_mm | 0.000357628 | 0.506154 (+141431.0%) | N/A |
| frames[10000,25].i | 25 | 25 (+0.0%) | N/A |
| frames[10000,25].t_s | 6.63333 | 6.63333 (+0.0%) | N/A |
| frames[10000,25].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,25].actual_x_m | 2 | 1.99949 (-0.0%) | N/A |
| frames[10000,25].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,25].cube_speed_mps | 1.44437e-05 | 3.54586e-05 (+145.5%) | N/A |
| frames[10000,25].frame_mean_luminance | 156.098 | 167.28 (+7.2%) | N/A |
| frames[10000,25].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,25].backoff_mm | 0.000357628 | 0.509473 (+142359.0%) | N/A |
| frames[10000,26].i | 26 | 26 (+0.0%) | N/A |
| frames[10000,26].t_s | 6.85 | 6.85 (+0.0%) | N/A |
| frames[10000,26].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,26].actual_x_m | 2 | 1.99949 (-0.0%) | N/A |
| frames[10000,26].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,26].cube_speed_mps | 1.44706e-05 | 3.08043e-05 (+112.9%) | N/A |
| frames[10000,26].frame_mean_luminance | 156.098 | 167.28 (+7.2%) | N/A |
| frames[10000,26].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,26].backoff_mm | 0.000357628 | 0.512867 (+143308.1%) | N/A |
| frames[10000,27].i | 27 | 27 (+0.0%) | N/A |
| frames[10000,27].t_s | 7.08333 | 7.08333 (+0.0%) | N/A |
| frames[10000,27].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,27].actual_x_m | 2 | 1.99948 (-0.0%) | N/A |
| frames[10000,27].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,27].cube_speed_mps | 1.44459e-05 | 2.67609e-05 (+85.2%) | N/A |
| frames[10000,27].frame_mean_luminance | 156.099 | 167.28 (+7.2%) | N/A |
| frames[10000,27].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,27].backoff_mm | 0.000357628 | 0.5162 (+144239.9%) | N/A |
| frames[10000,28].i | 28 | 28 (+0.0%) | N/A |
| frames[10000,28].t_s | 7.3 | 7.3 (+0.0%) | N/A |
| frames[10000,28].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,28].actual_x_m | 2 | 1.99948 (-0.0%) | N/A |
| frames[10000,28].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,28].cube_speed_mps | 1.43713e-05 | 2.37203e-05 (+65.1%) | N/A |
| frames[10000,28].frame_mean_luminance | 156.098 | 167.28 (+7.2%) | N/A |
| frames[10000,28].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,28].backoff_mm | 0.000357628 | 0.518366 (+144845.8%) | N/A |
| frames[10000,29].i | 29 | 29 (+0.0%) | N/A |
| frames[10000,29].t_s | 7.53333 | 7.53333 (+0.0%) | N/A |
| frames[10000,29].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,29].actual_x_m | 2 | 1.99948 (-0.0%) | N/A |
| frames[10000,29].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,29].cube_speed_mps | 1.49201e-05 | 2.04006e-05 (+36.7%) | N/A |
| frames[10000,29].frame_mean_luminance | 156.098 | 167.28 (+7.2%) | N/A |
| frames[10000,29].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,29].backoff_mm | 0.000357628 | 0.520581 (+145465.1%) | N/A |
| frames[10000,30].i | 30 | 30 (+0.0%) | N/A |
| frames[10000,30].t_s | 7.75 | 7.75 (+0.0%) | N/A |
| frames[10000,30].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,30].actual_x_m | 2 | 1.99948 (-0.0%) | N/A |
| frames[10000,30].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,30].cube_speed_mps | 1.44664e-05 | 1.80827e-05 (+25.0%) | N/A |
| frames[10000,30].frame_mean_luminance | 156.098 | 167.28 (+7.2%) | N/A |
| frames[10000,30].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,30].backoff_mm | 0.000357628 | 0.521712 (+145781.3%) | N/A |
| frames[10000,31].i | 31 | 31 (+0.0%) | N/A |
| frames[10000,31].t_s | 7.98333 | 7.98333 (+0.0%) | N/A |
| frames[10000,31].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[10000,31].actual_x_m | 2 | 1.99948 (-0.0%) | N/A |
| frames[10000,31].cube_x_m | 2.20583 | 2.19946 (-0.3%) | N/A |
| frames[10000,31].cube_speed_mps | 1.43366e-05 | 1.60282e-05 (+11.8%) | N/A |
| frames[10000,31].frame_mean_luminance | 156.097 | 167.28 (+7.2%) | N/A |
| frames[10000,31].k | 10000 | 10000 (+0.0%) | N/A |
| frames[10000,31].backoff_mm | 0.000357628 | 0.523829 (+146373.2%) | N/A |
| frames[1e+06,0].i | 0 | 0 (0.0%) | N/A |
| frames[1e+06,0].t_s | 1 | 1 (+0.0%) | N/A |
| frames[1e+06,0].cmd_x_m | 0 | 0 (0.0%) | N/A |
| frames[1e+06,0].actual_x_m | 0 | 0 (0.0%) | N/A |
| frames[1e+06,0].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,0].cube_speed_mps | 7.41737e-06 | 0.000998365 (+13359.8%) | N/A |
| frames[1e+06,0].frame_mean_luminance | 156.123 | 167.544 (+7.3%) | N/A |
| frames[1e+06,0].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,0].backoff_mm | 0 | 0 (0.0%) | N/A |
| frames[1e+06,1].i | 1 | 1 (+0.0%) | N/A |
| frames[1e+06,1].t_s | 1.23333 | 1.23333 (+0.0%) | N/A |
| frames[1e+06,1].cmd_x_m | 0.0933333 | 0.0933333 (+0.0%) | N/A |
| frames[1e+06,1].actual_x_m | 0.0933327 | 0.0925333 (-0.9%) | N/A |
| frames[1e+06,1].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,1].cube_speed_mps | 7.68303e-06 | 0.000908427 (+11723.8%) | N/A |
| frames[1e+06,1].frame_mean_luminance | 156.127 | 167.512 (+7.3%) | N/A |
| frames[1e+06,1].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,1].backoff_mm | 0.000677605 | 0.8 (+117962.8%) | N/A |
| frames[1e+06,2].i | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,2].t_s | 1.45 | 1.45 (+0.0%) | N/A |
| frames[1e+06,2].cmd_x_m | 0.18 | 0.18 (+0.0%) | N/A |
| frames[1e+06,2].actual_x_m | 0.179999 | 0.1792 (-0.4%) | N/A |
| frames[1e+06,2].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,2].cube_speed_mps | 1.86993e-06 | 0.000797164 (+42530.7%) | N/A |
| frames[1e+06,2].frame_mean_luminance | 156.129 | 167.482 (+7.3%) | N/A |
| frames[1e+06,2].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,2].backoff_mm | 0.000648499 | 0.8 (+123261.9%) | N/A |
| frames[1e+06,3].i | 3 | 3 (+0.0%) | N/A |
| frames[1e+06,3].t_s | 1.68333 | 1.68333 (+0.0%) | N/A |
| frames[1e+06,3].cmd_x_m | 0.273333 | 0.273333 (+0.0%) | N/A |
| frames[1e+06,3].actual_x_m | 0.273333 | 0.272533 (-0.3%) | N/A |
| frames[1e+06,3].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,3].cube_speed_mps | 7.67259e-06 | 0.000692533 (+8926.1%) | N/A |
| frames[1e+06,3].frame_mean_luminance | 156.128 | 167.454 (+7.3%) | N/A |
| frames[1e+06,3].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,3].backoff_mm | 0.000677903 | 0.8 (+117910.9%) | N/A |
| frames[1e+06,4].i | 4 | 4 (+0.0%) | N/A |
| frames[1e+06,4].t_s | 1.9 | 1.9 (+0.0%) | N/A |
| frames[1e+06,4].cmd_x_m | 0.36 | 0.36 (+0.0%) | N/A |
| frames[1e+06,4].actual_x_m | 0.359999 | 0.3592 (-0.2%) | N/A |
| frames[1e+06,4].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,4].cube_speed_mps | 1.44941e-05 | 0.000607712 (+4092.8%) | N/A |
| frames[1e+06,4].frame_mean_luminance | 156.131 | 167.42 (+7.2%) | N/A |
| frames[1e+06,4].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,4].backoff_mm | 0.000671148 | 0.8 (+119098.7%) | N/A |
| frames[1e+06,5].i | 5 | 5 (+0.0%) | N/A |
| frames[1e+06,5].t_s | 2.13333 | 2.13333 (+0.0%) | N/A |
| frames[1e+06,5].cmd_x_m | 0.453333 | 0.453333 (+0.0%) | N/A |
| frames[1e+06,5].actual_x_m | 0.453333 | 0.452533 (-0.2%) | N/A |
| frames[1e+06,5].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,5].cube_speed_mps | 2.84303e-06 | 0.000527947 (+18469.9%) | N/A |
| frames[1e+06,5].frame_mean_luminance | 156.135 | 167.393 (+7.2%) | N/A |
| frames[1e+06,5].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,5].backoff_mm | 0.000670751 | 0.8 (+119169.4%) | N/A |
| frames[1e+06,6].i | 6 | 6 (+0.0%) | N/A |
| frames[1e+06,6].t_s | 2.35 | 2.35 (+0.0%) | N/A |
| frames[1e+06,6].cmd_x_m | 0.54 | 0.54 (+0.0%) | N/A |
| frames[1e+06,6].actual_x_m | 0.539999 | 0.5392 (-0.1%) | N/A |
| frames[1e+06,6].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,6].cube_speed_mps | 7.31957e-06 | 0.000463285 (+6229.4%) | N/A |
| frames[1e+06,6].frame_mean_luminance | 156.136 | 167.368 (+7.2%) | N/A |
| frames[1e+06,6].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,6].backoff_mm | 0.000693798 | 0.8 (+115207.4%) | N/A |
| frames[1e+06,7].i | 7 | 7 (+0.0%) | N/A |
| frames[1e+06,7].t_s | 2.58333 | 2.58333 (+0.0%) | N/A |
| frames[1e+06,7].cmd_x_m | 0.633333 | 0.633333 (+0.0%) | N/A |
| frames[1e+06,7].actual_x_m | 0.633333 | 0.632533 (-0.1%) | N/A |
| frames[1e+06,7].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,7].cube_speed_mps | 2.74069e-06 | 0.000402477 (+14585.2%) | N/A |
| frames[1e+06,7].frame_mean_luminance | 156.134 | 167.357 (+7.2%) | N/A |
| frames[1e+06,7].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,7].backoff_mm | 0.000663598 | 0.8 (+120454.9%) | N/A |
| frames[1e+06,8].i | 8 | 8 (+0.0%) | N/A |
| frames[1e+06,8].t_s | 2.8 | 2.8 (+0.0%) | N/A |
| frames[1e+06,8].cmd_x_m | 0.72 | 0.72 (+0.0%) | N/A |
| frames[1e+06,8].actual_x_m | 0.719999 | 0.7192 (-0.1%) | N/A |
| frames[1e+06,8].cube_x_m | 1 | 1 (-0.0%) | N/A |
| frames[1e+06,8].cube_speed_mps | 7.69864e-06 | 0.000353182 (+4487.6%) | N/A |
| frames[1e+06,8].frame_mean_luminance | 156.12 | 167.434 (+7.2%) | N/A |
| frames[1e+06,8].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,8].backoff_mm | 0.000686646 | 0.8 (+116408.5%) | N/A |
| frames[1e+06,9].i | 9 | 9 (+0.0%) | N/A |
| frames[1e+06,9].t_s | 3.03333 | 3.03333 (+0.0%) | N/A |
| frames[1e+06,9].cmd_x_m | 0.813333 | 0.813333 (+0.0%) | N/A |
| frames[1e+06,9].actual_x_m | 0.813308 | 0.80851 (-0.6%) | N/A |
| frames[1e+06,9].cube_x_m | 1.01323 | 1.00266 (-1.0%) | N/A |
| frames[1e+06,9].cube_speed_mps | 0.368158 | 0.159624 (-56.6%) | N/A |
| frames[1e+06,9].frame_mean_luminance | 156.105 | 167.503 (+7.3%) | N/A |
| frames[1e+06,9].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,9].backoff_mm | 0.0250944 | 4.82288 (+19119.0%) | N/A |
| frames[1e+06,10].i | 10 | 10 (+0.0%) | N/A |
| frames[1e+06,10].t_s | 3.25 | 3.25 (+0.0%) | N/A |
| frames[1e+06,10].cmd_x_m | 0.9 | 0.9 (+0.0%) | N/A |
| frames[1e+06,10].actual_x_m | 0.900011 | 0.897674 (-0.3%) | N/A |
| frames[1e+06,10].cube_x_m | 1.10064 | 1.09204 (-0.8%) | N/A |
| frames[1e+06,10].cube_speed_mps | 0.44369 | 0.403577 (-9.0%) | N/A |
| frames[1e+06,10].frame_mean_luminance | 156.103 | 167.503 (+7.3%) | N/A |
| frames[1e+06,10].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,10].backoff_mm | 0.0111818 | 2.32633 (+20704.6%) | N/A |
| frames[1e+06,11].i | 11 | 11 (+0.0%) | N/A |
| frames[1e+06,11].t_s | 3.48333 | 3.48333 (+0.0%) | N/A |
| frames[1e+06,11].cmd_x_m | 0.993333 | 0.993333 (+0.0%) | N/A |
| frames[1e+06,11].actual_x_m | 0.993347 | 0.990977 (-0.2%) | N/A |
| frames[1e+06,11].cube_x_m | 1.1942 | 1.18558 (-0.7%) | N/A |
| frames[1e+06,11].cube_speed_mps | 0.459551 | 0.400995 (-12.7%) | N/A |
| frames[1e+06,11].frame_mean_luminance | 156.103 | 167.48 (+7.3%) | N/A |
| frames[1e+06,11].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,11].backoff_mm | 0.0140731 | 2.35635 (+16643.7%) | N/A |
| frames[1e+06,12].i | 12 | 12 (+0.0%) | N/A |
| frames[1e+06,12].t_s | 3.7 | 3.7 (+0.0%) | N/A |
| frames[1e+06,12].cmd_x_m | 1.08 | 1.08 (-0.0%) | N/A |
| frames[1e+06,12].actual_x_m | 1.07997 | 1.07764 (-0.2%) | N/A |
| frames[1e+06,12].cube_x_m | 1.27989 | 1.27246 (-0.6%) | N/A |
| frames[1e+06,12].cube_speed_mps | 0.344119 | 0.400999 (+16.5%) | N/A |
| frames[1e+06,12].frame_mean_luminance | 156.102 | 167.462 (+7.3%) | N/A |
| frames[1e+06,12].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,12].backoff_mm | 0.0309515 | 2.35592 (+7511.7%) | N/A |
| frames[1e+06,13].i | 13 | 13 (+0.0%) | N/A |
| frames[1e+06,13].t_s | 3.93333 | 3.93333 (+0.0%) | N/A |
| frames[1e+06,13].cmd_x_m | 1.17333 | 1.17333 (+0.0%) | N/A |
| frames[1e+06,13].actual_x_m | 1.1733 | 1.17098 (-0.2%) | N/A |
| frames[1e+06,13].cube_x_m | 1.37322 | 1.36603 (-0.5%) | N/A |
| frames[1e+06,13].cube_speed_mps | 0.343568 | 0.400999 (+16.7%) | N/A |
| frames[1e+06,13].frame_mean_luminance | 156.101 | 167.445 (+7.3%) | N/A |
| frames[1e+06,13].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,13].backoff_mm | 0.0300868 | 2.35593 (+7730.4%) | N/A |
| frames[1e+06,14].i | 14 | 14 (+0.0%) | N/A |
| frames[1e+06,14].t_s | 4.15 | 4.15 (+0.0%) | N/A |
| frames[1e+06,14].cmd_x_m | 1.26 | 1.26 (+0.0%) | N/A |
| frames[1e+06,14].actual_x_m | 1.26001 | 1.25764 (-0.2%) | N/A |
| frames[1e+06,14].cube_x_m | 1.46087 | 1.45291 (-0.5%) | N/A |
| frames[1e+06,14].cube_speed_mps | 0.459863 | 0.400999 (-12.8%) | N/A |
| frames[1e+06,14].frame_mean_luminance | 156.103 | 167.426 (+7.3%) | N/A |
| frames[1e+06,14].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,14].backoff_mm | 0.013938 | 2.35593 (+16803.0%) | N/A |
| frames[1e+06,15].i | 15 | 15 (+0.0%) | N/A |
| frames[1e+06,15].t_s | 4.38333 | 4.38333 (+0.0%) | N/A |
| frames[1e+06,15].cmd_x_m | 1.35333 | 1.35333 (+0.0%) | N/A |
| frames[1e+06,15].actual_x_m | 1.35334 | 1.35098 (-0.2%) | N/A |
| frames[1e+06,15].cube_x_m | 1.55394 | 1.54648 (-0.5%) | N/A |
| frames[1e+06,15].cube_speed_mps | 0.441675 | 0.400999 (-9.2%) | N/A |
| frames[1e+06,15].frame_mean_luminance | 156.102 | 167.409 (+7.2%) | N/A |
| frames[1e+06,15].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,15].backoff_mm | 0.011584 | 2.35593 (+20237.9%) | N/A |
| frames[1e+06,16].i | 16 | 16 (+0.0%) | N/A |
| frames[1e+06,16].t_s | 4.6 | 4.6 (+0.0%) | N/A |
| frames[1e+06,16].cmd_x_m | 1.44 | 1.44 (+0.0%) | N/A |
| frames[1e+06,16].actual_x_m | 1.43997 | 1.43764 (-0.2%) | N/A |
| frames[1e+06,16].cube_x_m | 1.63989 | 1.63336 (-0.4%) | N/A |
| frames[1e+06,16].cube_speed_mps | 0.346749 | 0.400999 (+15.6%) | N/A |
| frames[1e+06,16].frame_mean_luminance | 156.102 | 167.393 (+7.2%) | N/A |
| frames[1e+06,16].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,16].backoff_mm | 0.0297451 | 2.35593 (+7820.4%) | N/A |
| frames[1e+06,17].i | 17 | 17 (+0.0%) | N/A |
| frames[1e+06,17].t_s | 4.83333 | 4.83333 (+0.0%) | N/A |
| frames[1e+06,17].cmd_x_m | 1.53333 | 1.53333 (-0.0%) | N/A |
| frames[1e+06,17].actual_x_m | 1.5333 | 1.53098 (-0.2%) | N/A |
| frames[1e+06,17].cube_x_m | 1.73322 | 1.72693 (-0.4%) | N/A |
| frames[1e+06,17].cube_speed_mps | 0.345295 | 0.400999 (+16.1%) | N/A |
| frames[1e+06,17].frame_mean_luminance | 156.101 | 167.375 (+7.2%) | N/A |
| frames[1e+06,17].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,17].backoff_mm | 0.0304302 | 2.35593 (+7642.1%) | N/A |
| frames[1e+06,18].i | 18 | 18 (+0.0%) | N/A |
| frames[1e+06,18].t_s | 5.05 | 5.05 (+0.0%) | N/A |
| frames[1e+06,18].cmd_x_m | 1.62 | 1.62 (+0.0%) | N/A |
| frames[1e+06,18].actual_x_m | 1.62001 | 1.61764 (-0.1%) | N/A |
| frames[1e+06,18].cube_x_m | 1.82062 | 1.81381 (-0.4%) | N/A |
| frames[1e+06,18].cube_speed_mps | 0.442867 | 0.400999 (-9.5%) | N/A |
| frames[1e+06,18].frame_mean_luminance | 156.103 | 167.359 (+7.2%) | N/A |
| frames[1e+06,18].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,18].backoff_mm | 0.0125217 | 2.35593 (+18714.7%) | N/A |
| frames[1e+06,19].i | 19 | 19 (+0.0%) | N/A |
| frames[1e+06,19].t_s | 5.28333 | 5.28333 (+0.0%) | N/A |
| frames[1e+06,19].cmd_x_m | 1.71333 | 1.71333 (+0.0%) | N/A |
| frames[1e+06,19].actual_x_m | 1.71335 | 1.71098 (-0.1%) | N/A |
| frames[1e+06,19].cube_x_m | 1.91425 | 1.90738 (-0.4%) | N/A |
| frames[1e+06,19].cube_speed_mps | 0.462318 | 0.400999 (-13.3%) | N/A |
| frames[1e+06,19].frame_mean_luminance | 156.103 | 167.341 (+7.2%) | N/A |
| frames[1e+06,19].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,19].backoff_mm | 0.0138632 | 2.35594 (+16894.1%) | N/A |
| frames[1e+06,20].i | 20 | 20 (+0.0%) | N/A |
| frames[1e+06,20].t_s | 5.5 | 5.5 (+0.0%) | N/A |
| frames[1e+06,20].cmd_x_m | 1.8 | 1.8 (+0.0%) | N/A |
| frames[1e+06,20].actual_x_m | 1.79997 | 1.79764 (-0.1%) | N/A |
| frames[1e+06,20].cube_x_m | 1.99988 | 1.99426 (-0.3%) | N/A |
| frames[1e+06,20].cube_speed_mps | 0.354076 | 0.400999 (+13.3%) | N/A |
| frames[1e+06,20].frame_mean_luminance | 156.101 | 167.327 (+7.2%) | N/A |
| frames[1e+06,20].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,20].backoff_mm | 0.0300884 | 2.35594 (+7730.0%) | N/A |
| frames[1e+06,21].i | 21 | 21 (+0.0%) | N/A |
| frames[1e+06,21].t_s | 5.73333 | 5.73333 (+0.0%) | N/A |
| frames[1e+06,21].cmd_x_m | 1.89333 | 1.89333 (+0.0%) | N/A |
| frames[1e+06,21].actual_x_m | 1.8933 | 1.89098 (-0.1%) | N/A |
| frames[1e+06,21].cube_x_m | 2.09322 | 2.08782 (-0.3%) | N/A |
| frames[1e+06,21].cube_speed_mps | 0.354932 | 0.400999 (+13.0%) | N/A |
| frames[1e+06,21].frame_mean_luminance | 156.102 | 167.309 (+7.2%) | N/A |
| frames[1e+06,21].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,21].backoff_mm | 0.0329192 | 2.35594 (+7056.7%) | N/A |
| frames[1e+06,22].i | 22 | 22 (+0.0%) | N/A |
| frames[1e+06,22].t_s | 5.95 | 5.95 (+0.0%) | N/A |
| frames[1e+06,22].cmd_x_m | 1.98 | 1.98 (+0.0%) | N/A |
| frames[1e+06,22].actual_x_m | 1.98001 | 1.97764 (-0.1%) | N/A |
| frames[1e+06,22].cube_x_m | 2.18079 | 2.17471 (-0.3%) | N/A |
| frames[1e+06,22].cube_speed_mps | 0.453609 | 0.400999 (-11.6%) | N/A |
| frames[1e+06,22].frame_mean_luminance | 156.102 | 167.295 (+7.2%) | N/A |
| frames[1e+06,22].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,22].backoff_mm | 0.0146818 | 2.35594 (+15946.6%) | N/A |
| frames[1e+06,23].i | 23 | 23 (+0.0%) | N/A |
| frames[1e+06,23].t_s | 6.18333 | 6.18333 (+0.0%) | N/A |
| frames[1e+06,23].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,23].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,23].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,23].cube_speed_mps | 1.59702e-05 | 4.65433e-05 (+191.4%) | N/A |
| frames[1e+06,23].frame_mean_luminance | 156.102 | 167.272 (+7.2%) | N/A |
| frames[1e+06,23].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,23].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,24].i | 24 | 24 (+0.0%) | N/A |
| frames[1e+06,24].t_s | 6.4 | 6.4 (+0.0%) | N/A |
| frames[1e+06,24].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,24].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,24].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,24].cube_speed_mps | 1.45698e-05 | 4.04343e-05 (+177.5%) | N/A |
| frames[1e+06,24].frame_mean_luminance | 156.101 | 167.272 (+7.2%) | N/A |
| frames[1e+06,24].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,24].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,25].i | 25 | 25 (+0.0%) | N/A |
| frames[1e+06,25].t_s | 6.63333 | 6.63333 (+0.0%) | N/A |
| frames[1e+06,25].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,25].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,25].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,25].cube_speed_mps | 2.87087e-05 | 3.51271e-05 (+22.4%) | N/A |
| frames[1e+06,25].frame_mean_luminance | 156.101 | 167.272 (+7.2%) | N/A |
| frames[1e+06,25].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,25].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,26].i | 26 | 26 (+0.0%) | N/A |
| frames[1e+06,26].t_s | 6.85 | 6.85 (+0.0%) | N/A |
| frames[1e+06,26].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,26].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,26].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,26].cube_speed_mps | 1.44164e-05 | 3.11362e-05 (+116.0%) | N/A |
| frames[1e+06,26].frame_mean_luminance | 156.102 | 167.272 (+7.2%) | N/A |
| frames[1e+06,26].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,26].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,27].i | 27 | 27 (+0.0%) | N/A |
| frames[1e+06,27].t_s | 7.08333 | 7.08333 (+0.0%) | N/A |
| frames[1e+06,27].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,27].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,27].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,27].cube_speed_mps | 2.86669e-05 | 2.73226e-05 (-4.7%) | N/A |
| frames[1e+06,27].frame_mean_luminance | 156.102 | 167.272 (+7.2%) | N/A |
| frames[1e+06,27].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,27].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,28].i | 28 | 28 (+0.0%) | N/A |
| frames[1e+06,28].t_s | 7.3 | 7.3 (+0.0%) | N/A |
| frames[1e+06,28].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,28].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,28].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,28].cube_speed_mps | 2.86974e-05 | 2.34991e-05 (-18.1%) | N/A |
| frames[1e+06,28].frame_mean_luminance | 156.103 | 167.272 (+7.2%) | N/A |
| frames[1e+06,28].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,28].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,29].i | 29 | 29 (+0.0%) | N/A |
| frames[1e+06,29].t_s | 7.53333 | 7.53333 (+0.0%) | N/A |
| frames[1e+06,29].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,29].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,29].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,29].cube_speed_mps | 2.868e-05 | 2.08292e-05 (-27.4%) | N/A |
| frames[1e+06,29].frame_mean_luminance | 156.102 | 167.272 (+7.2%) | N/A |
| frames[1e+06,29].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,29].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,30].i | 30 | 30 (+0.0%) | N/A |
| frames[1e+06,30].t_s | 7.75 | 7.75 (+0.0%) | N/A |
| frames[1e+06,30].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,30].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,30].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,30].cube_speed_mps | 2.86669e-05 | 1.79143e-05 (-37.5%) | N/A |
| frames[1e+06,30].frame_mean_luminance | 156.102 | 167.272 (+7.2%) | N/A |
| frames[1e+06,30].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,30].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |
| frames[1e+06,31].i | 31 | 31 (+0.0%) | N/A |
| frames[1e+06,31].t_s | 7.98333 | 7.98333 (+0.0%) | N/A |
| frames[1e+06,31].cmd_x_m | 2 | 2 (+0.0%) | N/A |
| frames[1e+06,31].actual_x_m | 2 | 2 (-0.0%) | N/A |
| frames[1e+06,31].cube_x_m | 2.20002 | 2.20769 (+0.3%) | N/A |
| frames[1e+06,31].cube_speed_mps | 2.8767e-05 | 1.5879e-05 (-44.8%) | N/A |
| frames[1e+06,31].frame_mean_luminance | 156.101 | 167.272 (+7.2%) | N/A |
| frames[1e+06,31].k | 1e+06 | 1e+06 (+0.0%) | N/A |
| frames[1e+06,31].backoff_mm | 0.000238419 | 9.99516e-05 (-58.1%) | N/A |


## #209 — Visual and metric acceptance

Inventory, poses within 2 mm, dimensions within 1 cm, frame stats and NDC.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| inventory | true | true ✔ | true ✔ | true ✔ |
| pose_base | [0, 0.002] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| dims_base | [0, 0.01] | 1.19209e-08 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| ndc_base | true | true ✔ | true ✔ | true ✔ |
| mean_lum | [12, 245] | 147.22 (Δ from band +0) ✔ | 161.986 (Δ from band +0) ✔ | 88.7454 (Δ from band +0) ✔ |
| nonblack_frac | [0.5, 1] | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | 0.59862 (Δ from band +0) ✔ |
| channel_std | 10 | 32.8309 (+228.3%) ✔ | 26.7314 (+167.3%) ✔ | 84.1006 (+741.0%) ✔ |
| lum_span | [40, 255] | 177.68 (Δ from band +0) ✔ | 137 (Δ from band +0) ✔ | 221.807 (Δ from band +0) ✔ |
| pose_mast | [0, 0.002] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| dims_mast | [0, 0.01] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| ndc_mast | true | — | true ✔ | true ✔ |
| pose_fork_left | [0, 0.002] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| dims_fork_left | [0, 0.01] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| ndc_fork_left | true | — | true ✔ | true ✔ |
| pose_fork_right | [0, 0.002] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| dims_fork_right | [0, 0.01] | — | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| ndc_fork_right | true | — | true ✔ | true ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Two directional lights represent the key and ambient contribution.

[Isaac measurements](../test/isaac_ref/209-visual-metric.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/209.json)

[209-frame.png](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/artifacts/209-frame.png)

[MuJoCo measurements](../test/results/209.json)

[209-frame.png](../test/results/artifacts/209-frame.png)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| inventory.cubes | 148 | 148 (+0.0%) | 148 (+0.0%) |
| inventory.lights | 2 | 2 (+0.0%) | 2 (+0.0%) |
| inventory.cameras | 1 | 1 (+0.0%) | 1 (+0.0%) |
| inventory.materials | 5 | 5 (+0.0%) | 5 (+0.0%) |
| parts[base].pose_err_m | 0 | 0 (0.0%) | 0 (0.0%) |
| parts[base].dim_err_m | 1.19209e-08 | 0 (-100.0%) | 0 (-100.0%) |
| parts[base].ndc[0] | -0.0283619 | -0.0283797 (-0.1%) | -0.0283255 (+0.1%) |
| parts[base].ndc[1] | -0.0855914 | -0.0856451 (-0.1%) | -0.0854817 (+0.1%) |
| frame.mean_lum | 147.22 | 161.986 (+10.0%) | 88.7454 (-39.7%) |
| frame.nonblack_frac | 1 | 1 (+0.0%) | 0.59862 (-40.1%) |
| frame.channel_std | 32.8309 | 26.7314 (-18.6%) | 84.1006 (+156.2%) |
| frame.lum_span | 177.68 | 137 (-22.9%) | 221.807 (+24.8%) |

Same scene and lens. Pixel statistics vary with lighting and renderer implementation.

## #94 — Model A primitive analog

Chassis track < 1 μm, lock drift < 10⁻⁶, settle < 0.05 m/s, pallet moves > 0.5 m.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| track_pos_max_m | Isaac 0.0001 / Gazebo 1e-06 / MuJoCo 1e-06 | 2.63916e-07 (-99.7%) ✔ | 5.48948e-12 (-100.0%) ✔ | 1.17178e-07 (-88.3%) ✔ |
| track_ang_max_deg | Isaac 0.01 / Gazebo 0.0001 / MuJoCo 0.0001 | 3.41509e-06 (-100.0%) ✔ | 1.61927e-05 (-83.8%) ✔ | 4.51792e-07 (-99.5%) ✔ |
| z_drift_m | 1e-06 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ | 2.52286e-09 (-99.7%) ✔ |
| roll_max_deg | 1e-06 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ | 2.98468e-08 (-97.0%) ✔ |
| pitch_max_deg | 1e-06 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ | 7.79869e-08 (-92.2%) ✔ |
| pallet | 0.05 | 2.95859e-05 (-99.9%) ✔ | 0.000300716 (-99.4%) ✔ | 1.00278e-11 (-100.0%) ✔ |
| light_a | 0.05 | 0 (-100.0%) ✔ | 4.16905e-05 (-99.9%) ✔ | 1.63471e-10 (-100.0%) ✔ |
| light_b | 0.05 | 0 (-100.0%) ✔ | 0.0016357 (-96.7%) ✔ | 1.63431e-10 (-100.0%) ✔ |
| medium_a | 0.05 | 0 (-100.0%) ✔ | 5.75922e-06 (-100.0%) ✔ | 1.28797e-10 (-100.0%) ✔ |
| heavy_backstop | 0.05 | 0 (-100.0%) ✔ | 0.00451726 (-91.0%) ✔ | 9.60963e-11 (-100.0%) ✔ |
| baffle_wall | 0.05 | 0 (-100.0%) ✔ | 1.22902e-07 (-100.0%) ✔ | 1.44457e-11 (-100.0%) ✔ |
| drop_a | 0.05 | 0 (-100.0%) ✔ | 8.55568e-06 (-100.0%) ✔ | 1.34724e-10 (-100.0%) ✔ |
| drop_b | 0.05 | 0 (-100.0%) ✔ | 1.11154e-06 (-100.0%) ✔ | 1.34758e-10 (-100.0%) ✔ |
| drop_c | 0.05 | 0 (-100.0%) ✔ | 1.11186e-06 (-100.0%) ✔ | 1.51666e-10 (-100.0%) ✔ |
| max_abs_coord | [0, 1000] | 6.9626 (Δ from band +0) ✔ | 6.75168 (Δ from band +0) ✔ | 6.89089 (Δ from band +0) ✔ |
| pallet_displacement | 0.5 | 4.80545 (+861.1%) ✔ | 4.69109 (+838.2%) ✔ | 4.76221 (+852.4%) ✔ |
| stable | true | true ✔ | true ✔ | true ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Isaac used the original USD asset. The primitive analog compares stability across different assets.
The chassis is rebuilt from primitives and the pallet mass is assumed to be 15 kg.

[Isaac measurements](../test/isaac_ref/94-modela-stability.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/b55b286dd3abf6ed091f969ae806ceaf04d38aea/test/results/94.json)

[MuJoCo measurements](../test/results/94.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| chassis.track_pos_max_m | 2.63916e-07 | 3.13041e-10 (-99.9%) | 3.25069e-05 (+12217.1%) |
| chassis.track_ang_max_deg | 3.41509e-06 | 8.75944e-08 (-97.4%) | 0.000124861 (+3556.2%) |
| chassis.z_drift_m | 0 | 0 (0.0%) | 6.353e-07 (undefined (zero reference)) |
| chassis.roll_max_deg | 0 | 0 (0.0%) | 1.74353e-05 (undefined (zero reference)) |
| chassis.pitch_max_deg | 0 | 0 (0.0%) | 1.65129e-05 (undefined (zero reference)) |
| bodies[pallet].displacement_m | 4.80545 | 4.69108 (-2.4%) | 4.78116 (-0.5%) |
| bodies[pallet].settle_speed_mps | 2.95859e-05 | 4.18086e-07 (-98.6%) | 8.41785e-11 (-100.0%) |
| bodies[light_a].displacement_m | 0.364974 | 4.18394 (+1046.4%) | 0.247191 (-32.3%) |
| bodies[light_a].settle_speed_mps | 0 | 1.91785e-06 (undefined (zero reference)) | 5.73931e-10 (undefined (zero reference)) |
| bodies[light_b].displacement_m | 0.299176 | 0.957892 (+220.2%) | 0.345684 (+15.5%) |
| bodies[light_b].settle_speed_mps | 0 | 2.76215e-07 (undefined (zero reference)) | 5.74412e-10 (undefined (zero reference)) |
| bodies[medium_a].displacement_m | 1.01863e-06 | 0.0027219 (+267111.2%) | 1.27851e-10 (-100.0%) |
| bodies[medium_a].settle_speed_mps | 0 | 2.25403e-07 (undefined (zero reference)) | 3.95902e-10 (undefined (zero reference)) |
| bodies[heavy_backstop].displacement_m | 0.348278 | 0.480508 (+38.0%) | 0.917771 (+163.5%) |
| bodies[heavy_backstop].settle_speed_mps | 0 | 0.0094995 (undefined (zero reference)) | 1.07553e-10 (undefined (zero reference)) |
| bodies[baffle_wall].displacement_m | 4.85171e-07 | 3.01318e-06 (+521.1%) | 0.247516 (+51016166.9%) |
| bodies[baffle_wall].settle_speed_mps | 0 | 2.22224e-07 (undefined (zero reference)) | 3.92507e-11 (undefined (zero reference)) |
| bodies[drop_a].displacement_m | 0.833741 | 0.847295 (+1.6%) | 3.63589e-11 (-100.0%) |
| bodies[drop_a].settle_speed_mps | 0 | 0.00025973 (undefined (zero reference)) | 4.21395e-10 (undefined (zero reference)) |
| bodies[drop_b].displacement_m | 1.08375 | 1.09728 (+1.2%) | 1.05069e-10 (-100.0%) |
| bodies[drop_b].settle_speed_mps | 0 | 6.67362e-08 (undefined (zero reference)) | 4.23032e-10 (undefined (zero reference)) |
| bodies[drop_c].displacement_m | 0.708741 | 0.722278 (+1.9%) | 9.07976e-11 (-100.0%) |
| bodies[drop_c].settle_speed_mps | 0 | 1.87411e-06 (undefined (zero reference)) | 5.05678e-10 (undefined (zero reference)) |
| pallet_displacement_m | 4.80545 | 4.69108 (-2.4%) | 4.78116 (-0.5%) |
| max_abs_coord_m | 6.9626 | 6.75163 (-3.0%) | 6.9183 (-0.6%) |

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
| C-221 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| C-229 | PASS | PASS | PASS | Carriage and acceleration scaling agree where measured. Isaac's absolute peak is unexplained. |
| D1 | FAIL | PASS | PASS | Isaac deviates. Isaac low-gain following lag deviates and contact back-off is unmeasured. |
| D2 | FAIL | PASS | PASS | Isaac deviates. Isaac high-gain runs slip and fail delivery. |
| D1-viz | PASS | PASS | PASS | All engines pass the recorded visual checks. Isaac has no pixel-gap measurement. |
| #209 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
| #94 | PASS | PASS | PASS | All engines show the law in their applicable lanes. |
