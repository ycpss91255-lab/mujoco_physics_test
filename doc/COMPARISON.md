# Three-engine physics comparison

- Isaac Sim 6.2.0 · 30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f · pinned benchmark records
- Gazebo (dartsim) · 7445df795bc7bf0cfe443a78babb172cacab7d63 · {'gz_sim': '8.11.0', 'gz_physics': '7.6.0', 'physics_plugin': 'dartsim'}
- MuJoCo 3.12 · ab74c485359835474b45cc081720a207461945fc · mujoco-physics-r3:065da2adb311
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
| teleport_mu_0.2_v_0.5 | 0.05 | — | 0 (-100.0%) ✔ | 2.6944e-06 (-100.0%) ✔ |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0.00835734 (-83.3%) ✔ | 0.0253755 (-49.2%) ✔ |
| teleport_mu_0.5_v_0.5 | 0.05 | — | 0 (-100.0%) ✔ | 2.0197e-05 (-100.0%) ✔ |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0.0103047 (-79.4%) ✔ | 0.0214787 (-57.0%) ✔ |
| **Law pass** | | **N/A** | **PASS** | **PASS** |

A mocap plate gives zero solver velocity.

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/P0.json)

[MuJoCo measurements](../test/results/P0.json)

## A-212 — Single-joint sag

Droop = mg/k within 2%. Log-log slope −1 ± 0.02. Damping spread ≤ 1%.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| droop_5000 | 19.62 | 19.4323 (-1.0%) ✔ | 19.62 (+0.0%) ✔ | 19.62 (-0.0%) ✔ |
| drift_5000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_10000 | 9.81 | 9.63019 (-1.8%) ✔ | 9.81 (+0.0%) ✔ | 9.81 (-0.0%) ✔ |
| drift_10000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_100000 | 0.981 | 0.856447 (-12.7%) ✘ | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drift_100000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_500000 | 0.1962 | 0.117528 (-40.1%) ✘ | 0.1962 (+0.0%) ✔ | 0.1962 (-0.0%) ✔ |
| drift_500000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_1000000 | 0.0981 | 0.0378668 (-61.4%) ✘ | 0.0981 (+0.0%) ✔ | 0.0981 (-0.0%) ✔ |
| drift_1000000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| slope | [-1.02, -0.98] | -1.15592 (Δ from band -0.136) ✘ | -1 (Δ from band +0) ✔ | -1 (Δ from band +0) ✔ |
| damping_independence | 0.000981 | 0.071615 (+7200.2%) ✘ | 9.4369e-13 (-100.0%) ✔ | 1.16573e-12 (-100.0%) ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac high-stiffness sag and damping dependence deviate. Hypothesis: PhysX-specific drive handling.
The explicit proportional drive reproduces mg/k under each damping factor.

[Isaac measurements](../test/isaac_ref/A-212-sag.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/A-212.json)

[MuJoCo measurements](../test/results/A-212.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| points[5000].settled_position_m | 0.280568 | 0.28038 (-0.1%) | 0.28038 (-0.1%) | 0.28038 (-0.1%) |  |
| points[5000].droop_mm | 19.4323 | 19.62 (+1.0%) | 19.62 (+1.0%) | 19.62 (+1.0%) |  |
| points[5000].drift_mm | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |  |
| points[10000].settled_position_m | 0.29037 | 0.29019 (-0.1%) | 0.29019 (-0.1%) | 0.29019 (-0.1%) |  |
| points[10000].droop_mm | 9.63019 | 9.81 (+1.9%) | 9.81 (+1.9%) | 9.81 (+1.9%) |  |
| points[10000].drift_mm | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |  |
| points[100000].stored_stiffness | 100000 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[100000].stored_target | 0.3 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[100000].dof_index | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[100000].settled_position_m | 0.299144 | 0.299019 (-0.0%) | N/A | 0.299019 (-0.0%) | Gazebo explicit PD: unstable (raw 0.145423) |
| points[100000].droop_mm | 0.856447 | 0.981 (+14.5%) | N/A | 0.981 (+14.5%) | Gazebo explicit PD: unstable (raw 154.577) |
| points[100000].drift_mm | 0 | 0 (0.0%) | N/A | 5.55112e-14 (undefined (zero reference)) | Gazebo explicit PD: unstable (raw 166.667) |
| points[500000].stored_stiffness | 500000 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[500000].stored_target | 0.3 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[500000].dof_index | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| points[500000].settled_position_m | 0.299882 | 0.299804 (-0.0%) | N/A | 0.299804 (-0.0%) | Gazebo explicit PD: unstable (raw 0.333334) |
| points[500000].droop_mm | 0.117528 | 0.1962 (+66.9%) | N/A | 0.1962 (+66.9%) | Gazebo explicit PD: unstable (raw -33.3337) |
| points[500000].drift_mm | 0 | 0 (0.0%) | N/A | 5.55112e-14 (undefined (zero reference)) | Gazebo explicit PD: unstable (raw 166.667) |
| points[1e+06].stored_stiffness | 1e+06 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| points[1e+06].stored_target | 0.3 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| points[1e+06].dof_index | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| points[1e+06].settled_position_m | 0.299962 | 0.299902 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.333334); MuJoCo: unstable (raw 0.000327494) |
| points[1e+06].droop_mm | 0.0378668 | 0.0981 (+159.1%) | N/A | N/A | Gazebo explicit PD: unstable (raw -33.3342); MuJoCo: unstable (raw 299.673) |
| points[1e+06].drift_mm | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 166.667); MuJoCo: unstable (raw 1.13026e+08) |
| damping_control.fixed_stiffness | 1e+06 | 1e+06 (+0.0%) | N/A | 1e+06 (+0.0%) | Gazebo explicit PD: unstable (raw 1e+06) |
| damping_control.damping_factors[0] | 0.25 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| damping_control.damping_factors[1] | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| damping_control.damping_factors[2] | 1 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| damping_control.damping_factors[3] | 2 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| damping_control.points[0.25×,1e+06].settled_position_m | 0.30001 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw -1.04162) |
| damping_control.points[0.25×,1e+06].droop_mm | -0.0104129 | 0.0981 (+1042.1%) | N/A | N/A | Gazebo explicit PD: unstable (raw -33.3342); MuJoCo: unstable (raw 1341.62) |
| damping_control.points[0.25×,1e+06].drift_mm | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 166.667); MuJoCo: unstable (raw 4.87239e+08) |
| damping_control.points[0.5×,1e+06].settled_position_m | 0.299988 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw -419.93) |
| damping_control.points[0.5×,1e+06].droop_mm | 0.0118196 | 0.0981 (+730.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -33.3342); MuJoCo: unstable (raw 420230) |
| damping_control.points[0.5×,1e+06].drift_mm | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 166.667); MuJoCo: unstable (raw 1.90776e+08) |
| damping_control.points[1×,1e+06].settled_position_m | 0.299962 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw 0.000327494) |
| damping_control.points[1×,1e+06].droop_mm | 0.0378668 | 0.0981 (+159.1%) | N/A | N/A | Gazebo explicit PD: unstable (raw -33.3342); MuJoCo: unstable (raw 299.673) |
| damping_control.points[1×,1e+06].drift_mm | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 166.667); MuJoCo: unstable (raw 1.13026e+08) |
| damping_control.points[2×,1e+06].settled_position_m | 0.299939 | N/A | N/A | 0.299902 (-0.0%) | Gazebo explicit PD: unstable |
| damping_control.points[2×,1e+06].droop_mm | 0.061202 | 0.0981 (+60.3%) | N/A | 0.0981 (+60.3%) | Gazebo explicit PD: unstable (raw -33.3342) |
| damping_control.points[2×,1e+06].drift_mm | 0 | 0 (0.0%) | N/A | 5.55112e-14 (undefined (zero reference)) | Gazebo explicit PD: unstable (raw 166.667) |
| damping_control.droop_spread_mm | 0.071615 | 5.55112e-14 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 3.07437e-06); MuJoCo: unstable (raw 420230) |
| loglog_slope | -1.15592 | -1 (+13.5%) | N/A | N/A | Gazebo explicit PD: unstable |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at damping_control, damping_control.points[0.25×,1e+06], damping_control.points[0.5×,1e+06], damping_control.points[1×,1e+06], damping_control.points[2×,1e+06], loglog_slope, points[100000], points[1e+06], points[500000] |
| — | — | — | — | — | MuJoCo: unstable evidence at damping_control.points[0.25×,1e+06], damping_control.points[0.5×,1e+06], damping_control.points[1×,1e+06], points[1e+06] |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/A-227.json)

[MuJoCo measurements](../test/results/A-227.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| chain.per_joint[0].supported_mass_kg | 15 | 15 (+0.0%) | N/A | 15 (+0.0%) | Gazebo explicit PD: unstable (raw 15) |
| chain.per_joint[0].settled_position_m | -0.0303505 | -0.02943 (+3.0%) | N/A | -0.02943 (+3.0%) | Gazebo explicit PD: unstable (raw -23904.1) |
| chain.per_joint[0].sag_mm | 30.3505 | 29.43 (-3.0%) | N/A | 29.43 (-3.0%) | Gazebo explicit PD: unstable (raw 2.39041e+07) |
| chain.per_joint[0].drift_mm | 0 | 0 (0.0%) | N/A | 0 (0.0%) | Gazebo explicit PD: unstable (raw 1.33216e+08) |
| chain.per_joint[1].supported_mass_kg | 10 | 10 (+0.0%) | N/A | 10 (+0.0%) | Gazebo explicit PD: unstable (raw 10) |
| chain.per_joint[1].settled_position_m | -0.0200469 | -0.01962 (+2.1%) | N/A | -0.01962 (+2.1%) | Gazebo explicit PD: unstable (raw -23442) |
| chain.per_joint[1].sag_mm | 20.0469 | 19.62 (-2.1%) | N/A | 19.62 (-2.1%) | Gazebo explicit PD: unstable (raw 2.3442e+07) |
| chain.per_joint[1].drift_mm | 0 | 0 (0.0%) | N/A | 0 (0.0%) | Gazebo explicit PD: unstable (raw 2.46947e+08) |
| chain.per_joint[2].supported_mass_kg | 5 | 5 (+0.0%) | N/A | 5 (+0.0%) | Gazebo explicit PD: unstable (raw 5) |
| chain.per_joint[2].settled_position_m | -0.00980922 | -0.00981 (-0.0%) | N/A | -0.00981 (-0.0%) | Gazebo explicit PD: unstable (raw 48342.3) |
| chain.per_joint[2].sag_mm | 9.80922 | 9.81 (+0.0%) | N/A | 9.81 (+0.0%) | Gazebo explicit PD: unstable (raw -4.83423e+07) |
| chain.per_joint[2].drift_mm | 0 | 0 (0.0%) | N/A | 0 (0.0%) | Gazebo explicit PD: unstable (raw 1.62666e+08) |
| chain.cumulative_tip_error_mm | 60.2067 | 58.86 (-2.2%) | -996224 (-1654773.4%) | 58.86 (-2.2%) |  |
| chain.sum_of_predicted_mm | 58.86 | 58.86 (+0.0%) | 58.86 (+0.0%) | 58.86 (+0.0%) |  |
| chain.accumulation_ratio | 1.02288 | 1 (-2.2%) | -16925.3 (-1654773.4%) | 1 (-2.2%) |  |
| coupling.moved_from_m | -0.0303505 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.moved_target_m | 0.5 | 0.5 (+0.0%) | N/A | 0.5 (+0.0%) | Gazebo explicit PD: unstable (raw 0.5) |
| coupling.moved_settled_m | 0.469629 | 0.47057 (+0.2%) | N/A | 0.47057 (+0.2%) | Gazebo explicit PD: unstable (raw 56431.7) |
| coupling.moved_reached_mm_short | 30.3712 | 29.43 (-3.1%) | N/A | 29.43 (-3.1%) | Gazebo explicit PD: unstable (raw -5.64312e+07) |
| coupling.held_joints[0].held_target_m | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.held_joints[0].resting_position_m | -0.0200469 | -0.01962 (+2.1%) | N/A | -0.01962 (+2.1%) | Gazebo explicit PD: unstable (raw -23442) |
| coupling.held_joints[0].peak_transient_deviation_mm | 45.2321 | 36.0103 (-20.4%) | N/A | 43.9212 (-2.9%) | Gazebo explicit PD: unstable (raw 1.58273e+08) |
| coupling.held_joints[0].peak_at_step | 3 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.held_joints[0].residual_deviation_mm | 0.00225008 | 6.93889e-15 (-100.0%) | N/A | 3.46945e-15 (-100.0%) | Gazebo explicit PD: unstable (raw 7.71663e+07) |
| coupling.held_joints[0].peak_at_time_s | 0.0666667 | 0.0666667 (+0.0%) | N/A | 0.0666667 (+0.0%) | Gazebo explicit PD: unstable (raw 7.38333) |
| coupling.held_joints[1].held_target_m | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.held_joints[1].resting_position_m | -0.00980922 | -0.00981 (-0.0%) | N/A | -0.00981 (-0.0%) | Gazebo explicit PD: unstable (raw 48342.3) |
| coupling.held_joints[1].peak_transient_deviation_mm | 29.0982 | 22.3858 (-23.1%) | N/A | 28.2946 (-2.8%) | Gazebo explicit PD: unstable (raw 1.56993e+08) |
| coupling.held_joints[1].peak_at_step | 3 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.held_joints[1].residual_deviation_mm | 0.00190921 | 1.73472e-15 (-100.0%) | N/A | 3.46945e-15 (-100.0%) | Gazebo explicit PD: unstable (raw 3.93471e+07) |
| coupling.held_joints[1].peak_at_time_s | 0.0666667 | 0.0666667 (+0.0%) | N/A | 0.0666667 (+0.0%) | Gazebo explicit PD: unstable (raw 5.35) |
| coupling.max_peak_transient_deviation_mm | 45.2321 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| coupling.max_residual_deviation_mm | 0.00225008 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at chain.per_joint[0], chain.per_joint[1], chain.per_joint[2], coupling |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/A-216.json)

[MuJoCo measurements](../test/results/A-216.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| stiffness_sweep[28647.8898].step.step_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].step.settled_rad | 0.499999 | 0.5 (+0.0%) | N/A | 0.5 (+0.0%) | Gazebo explicit PD: unstable (raw -850884) |
| stiffness_sweep[28647.8898].step.steady_state_error_rad | 5.36442e-07 | 0 (-100.0%) | N/A | 0 (-100.0%) | Gazebo explicit PD: unstable (raw 850884) |
| stiffness_sweep[28647.8898].step.steady_state_error_mrad | 0.000536442 | 0 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 8.50884e+08) |
| stiffness_sweep[28647.8898].step.residual_drift_mrad | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.77778e+09) |
| stiffness_sweep[28647.8898].step.overshoot_rad | -5.36442e-07 | 0 (+100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 538005) |
| stiffness_sweep[28647.8898].step.overshoot_frac | -1.07288e-06 | 0 (+100.0%) | N/A | 0 (+100.0%) | Gazebo explicit PD: unstable (raw 1.07601e+06) |
| stiffness_sweep[28647.8898].step.settle_step | 6 | 8 (+33.3%) | N/A | 4 (-33.3%) | Gazebo explicit PD: unstable (raw 180) |
| stiffness_sweep[28647.8898].sine.amp_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.freq_hz | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.sine_steps | 240 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.max_tracking_error_rad | 0.0328407 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.max_tracking_error_mrad | 32.8407 | 44.1477 (+34.4%) | N/A | 18.2176 (-44.5%) | Gazebo explicit PD: unstable (raw 2.23977e+09) |
| stiffness_sweep[28647.8898].sine.rms_tracking_error_rad | 0.0229285 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.rms_tracking_error_mrad | 22.9285 | 30.7362 (+34.1%) | N/A | 12.7662 (-44.3%) | Gazebo explicit PD: unstable (raw 1.62881e+09) |
| stiffness_sweep[28647.8898].sine.amplitude_ratio | 0.996054 | 0.993819 (-0.2%) | N/A | 0.99829 (+0.2%) | Gazebo explicit PD: unstable (raw 2.64816e-10) |
| stiffness_sweep[28647.8898].sine.phase_lag_rad | 0.0523599 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[28647.8898].sine.phase_lag_deg | 3 | 5.06408 (+68.8%) | N/A | 2.08747 (-30.4%) | Gazebo explicit PD: unstable (raw -90.4517) |
| stiffness_sweep[286478.898].step.step_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].step.settled_rad | 0.5 | 0.5 (+0.0%) | N/A | 0.5 (+0.0%) | Gazebo explicit PD: unstable (raw 1.46772e+06) |
| stiffness_sweep[286478.898].step.steady_state_error_rad | 2.08616e-07 | 0 (-100.0%) | N/A | -3.98015e-13 (-100.0%) | Gazebo explicit PD: unstable (raw -1.46772e+06) |
| stiffness_sweep[286478.898].step.steady_state_error_mrad | 0.000208616 | 0 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -1.46772e+09) |
| stiffness_sweep[286478.898].step.residual_drift_mrad | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.77778e+09) |
| stiffness_sweep[286478.898].step.overshoot_rad | -2.08616e-07 | 0 (+100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.7709e+06) |
| stiffness_sweep[286478.898].step.overshoot_frac | -4.17233e-07 | 0 (+100.0%) | N/A | 0.859037 (+205889343.1%) | Gazebo explicit PD: unstable (raw 5.5418e+06) |
| stiffness_sweep[286478.898].step.settle_step | 2 | 3 (+50.0%) | N/A | 24 (+1100.0%) | Gazebo explicit PD: unstable (raw 180) |
| stiffness_sweep[286478.898].sine.amp_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.freq_hz | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.sine_steps | 240 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.max_tracking_error_rad | 0.00507915 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.max_tracking_error_mrad | 5.07915 | 14.0322 (+176.3%) | N/A | 25.6976 (+405.9%) | Gazebo explicit PD: unstable (raw 2.76402e+09) |
| stiffness_sweep[286478.898].sine.rms_tracking_error_rad | 0.00357155 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.rms_tracking_error_mrad | 3.57155 | 9.84241 (+175.6%) | N/A | 8.75386 (+145.1%) | Gazebo explicit PD: unstable (raw 1.95448e+09) |
| stiffness_sweep[286478.898].sine.amplitude_ratio | 0.999631 | 0.998875 (-0.1%) | N/A | 1.00005 (+0.0%) | Gazebo explicit PD: unstable (raw 3.70134e-10) |
| stiffness_sweep[286478.898].sine.phase_lag_rad | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| stiffness_sweep[286478.898].sine.phase_lag_deg | 0 | 1.60764 (undefined (zero reference)) | N/A | -1.39 (undefined (zero reference)) | Gazebo explicit PD: unstable (raw 66.9631) |
| stiffness_sweep[2864788.98].step.step_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].step.settled_rad | 0.5 | 0.5 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1.38044e+06); MuJoCo: unstable (raw 193.415) |
| stiffness_sweep[2864788.98].step.steady_state_error_rad | -1.19209e-07 | 0 (+100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -1.38044e+06); MuJoCo: unstable (raw -192.915) |
| stiffness_sweep[2864788.98].step.steady_state_error_mrad | -0.000119209 | 0 (+100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -1.38044e+09); MuJoCo: unstable |
| stiffness_sweep[2864788.98].step.residual_drift_mrad | 0 | 0 (0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.77778e+09); MuJoCo: unstable |
| stiffness_sweep[2864788.98].step.overshoot_rad | 1.78814e-06 | 0 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.72726e+06); MuJoCo: unstable |
| stiffness_sweep[2864788.98].step.overshoot_frac | 3.57628e-06 | 0 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 5.45452e+06); MuJoCo: unstable (raw 2788.86) |
| stiffness_sweep[2864788.98].step.settle_step | 0 | 2 (undefined (zero reference)) | N/A | N/A | Gazebo explicit PD: unstable (raw 180); MuJoCo: unstable (raw 180) |
| stiffness_sweep[2864788.98].sine.amp_rad | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.freq_hz | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.sine_steps | 240 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.max_tracking_error_rad | 0.00010654 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.max_tracking_error_mrad | 0.10654 | 4.44051 (+4067.9%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.67674e+09); MuJoCo: unstable (raw 1.39464e+06) |
| stiffness_sweep[2864788.98].sine.rms_tracking_error_rad | 7.50305e-05 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.rms_tracking_error_mrad | 0.0750305 | 3.12313 (+4062.5%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1.89409e+09); MuJoCo: unstable (raw 429706) |
| stiffness_sweep[2864788.98].sine.amplitude_ratio | 0.999994 | 0.999728 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 3.70306e-10); MuJoCo: unstable (raw 2787.7) |
| stiffness_sweep[2864788.98].sine.phase_lag_rad | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable |
| stiffness_sweep[2864788.98].sine.phase_lag_deg | 0 | 0.508754 (undefined (zero reference)) | N/A | N/A | Gazebo explicit PD: unstable (raw 67.4286); MuJoCo: unstable (raw 13.0196) |
| repeatability.runs | 3 | 3 (+0.0%) | 3 (+0.0%) | 3 (+0.0%) |  |
| repeatability.rms_spread_mrad | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |  |
| repeatability.ss_spread_mrad | 0 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |  |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at stiffness_sweep[28647.8898], stiffness_sweep[286478.898], stiffness_sweep[2864788.98] |
| — | — | — | — | — | MuJoCo: unstable evidence at stiffness_sweep[2864788.98] |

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
| hold_droop_0 | 0.981 | 0.856489 (-12.7%) ✘ | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drive_force_0 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ | 98.1 (+0.0%) ✔ |
| held_1 | true | true ✔ | true ✔ | true ✔ |
| hold_droop_1 | 0.981 | 0.856489 (-12.7%) ✘ | 0.981 (+0.0%) ✔ | 0.981 (-0.0%) ✔ |
| drive_force_1 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ | 98.1 (+0.0%) ✔ |
| lower_limit | [-2.005, -1.995] | -2 (Δ from band +0) ✔ | -2 (Δ from band +0) ✔ | -2.00021 (Δ from band +0) ✔ |
| drive_force_2 | Gazebo 49.05 / MuJoCo 49.05 | N/A (Isaac measured the joint reaction) | 49.05 (+0.0%) ✔ | 49.05 (-0.0%) ✔ |
| settled_limit | [0.498, 0.502] | 0.501322 (Δ from band +0) ✔ | 0.5 (Δ from band +0) ✔ | 0.500006 (Δ from band +0) ✔ |
| peak_limit | [0, 2] | 1.32859 (Δ from band +0) ✔ | 6.19469e-08 (Δ from band +0) ✔ | 0.283849 (Δ from band +0) ✔ |
| low_velocity_limit | [0, 0.315] | 0.326721 (Δ from band +0.0117) ✘ | 0.3 (Δ from band +0) ✔ | — |
| high_velocity_limit | 3.15 | 69.0622 (+2092.4%) ✔ | 76.2843 (+2321.7%) ✔ | — |
| iteration_independence | Isaac [0, 0.5] / MuJoCo [0, 0.01962] | 0.0980794 (Δ from band +0) ✔ | N/A (DART Dantzig is a direct solver) | 0 (Δ from band +0) ✔ |
| effort_source_0 | true | — | true ✔ | true ✔ |
| effort_source_1 | true | — | true ✔ | true ✔ |
| effort_source_2 | true | — | true ✔ | true ✔ |
| velocity_limit | — | — | — | N/A (MuJoCo has no joint velocity limit) |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac held droop undershoots. Reaction-force read-back includes constraint force.
MuJoCo position constraints are soft. A tuned lane and a default lane are reported.
MuJoCo has no native joint velocity limit.

[Isaac measurements](../test/isaac_ref/A-219-limits.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/A-219.json)

[MuJoCo measurements](../test/results/A-219.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| effort_clamp.points[1e+06N].max_force_N | 1e+06 | 1e+06 (+0.0%) | N/A | 1e+06 (+0.0%) | Gazebo explicit PD: unstable (raw 1e+06) |
| effort_clamp.points[1e+06N].max_force_vs_load | 10193.7 | 10193.7 (+0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 10193.7) |
| effort_clamp.points[1e+06N].stored_max_force | 1e+06 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| effort_clamp.points[1e+06N].load_force_N | 98.1 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| effort_clamp.points[1e+06N].target_m | 0.5 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| effort_clamp.points[1e+06N].settled_position_m | 0.499144 | 0.499019 (-0.0%) | N/A | 0.499019 (-0.0%) | Gazebo explicit PD: unstable (raw 14.0782) |
| effort_clamp.points[1e+06N].droop_mm | 0.856489 | 0.981 (+14.5%) | N/A | 0.981 (+14.5%) | Gazebo explicit PD: unstable (raw -13578.2) |
| effort_clamp.points[1e+06N].measured_effort_N | 98.1 | N/A | N/A | N/A | Gazebo explicit PD: unstable |
| effort_clamp.points[117.72N].max_force_N | 117.72 | 117.72 (+0.0%) | 117.72 (+0.0%) | 117.72 (+0.0%) |  |
| effort_clamp.points[117.72N].max_force_vs_load | 1.2 | 1.2 (+0.0%) | 1.2 (+0.0%) | N/A |  |
| effort_clamp.points[117.72N].settled_position_m | 0.499144 | 0.499019 (-0.0%) | 0.497982 (-0.2%) | 0.499019 (-0.0%) |  |
| effort_clamp.points[117.72N].droop_mm | 0.856489 | 0.981 (+14.5%) | 2.01826 (+135.6%) | 0.981 (+14.5%) |  |
| effort_clamp.points[49.05N].max_force_N | 49.05 | N/A | 49.05 (-0.0%) | 49.05 (+0.0%) |  |
| effort_clamp.points[49.05N].max_force_vs_load | 0.5 | N/A | 0.5 (-0.0%) | N/A |  |
| effort_clamp.points[49.05N].settled_position_m | -2 | N/A | -2 (-0.0%) | -2.00046 (-0.0%) |  |
| effort_clamp.points[49.05N].droop_mm | 2500 | N/A | 2500 (+0.0%) | 2500.46 (+0.0%) |  |
| velocity_clamp.high_limit_peak_velocity_mps | 69.0622 | 37.5 (-45.7%) | 129.128 (+87.0%) | N/A |  |
| velocity_clamp.low_limit_peak_velocity_mps | 0.326721 | 0.3 (-8.2%) | 0.3 (-8.2%) | N/A |  |
| velocity_clamp.low_limit_setting_mps | 0.3 | 0.3 (+0.0%) | 0.3 (+0.0%) | N/A |  |
| position_limit.upper_limit_m | 0.5 | 0.5 (+0.0%) | 0.5 (+0.0%) | N/A |  |
| position_limit.commanded_target_m | 2 | 2 (+0.0%) | 2 (+0.0%) | N/A |  |
| position_limit.settled_position_m | 0.501322 | 0.5 (-0.3%) | 0.5 (-0.3%) | 1.03536 (+106.5%) |  |
| position_limit.peak_position_m | 0.501329 | 0.5 (-0.3%) | 0.5 (-0.3%) | 2.1871 (+336.3%) |  |
| position_limit.overshoot_past_limit_mm | 1.32859 | 6.55867e-07 (-100.0%) | 5.05283e-06 (-100.0%) | 1687.1 (+126884.2%) |  |
| position_limit.settled_error_from_limit_mm | 1.32191 | 5.85554e-07 (-100.0%) | 4.16394e-06 (-100.0%) | 535.364 (+40399.2%) |  |
| solver_iterations.droop_spread_mm | 0.0980794 | N/A | N/A | 0 (-100.0%) |  |
| solver_iterations.points[1].settled_position_m | 0.480568 | N/A | N/A | 0.48038 (-0.0%) |  |
| solver_iterations.points[1].droop_mm | 19.4319 | N/A | N/A | 19.62 (+1.0%) |  |
| solver_iterations.points[1].drift_mm | 0 | N/A | N/A | 0 (0.0%) |  |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at effort_clamp.points[1e+06N] |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/A-189.json)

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
| velocity_leaf_link_pose | [1e-06, 0.0001, 0] | — | [1.40881e-10, 5.16977e-09, 5999] ✔ | [3.63486e-11, 7.81869e-08, 5959] ✔ |
| velocity_leaf_link_finite | true | — | true ✔ | true ✔ |
| velocity_internal_link_pose | [1e-06, 0.0001, 0] | — | [1.40881e-10, 5.16977e-09, 5999] ✔ | [3.64692e-11, 6.32952e-08, 5979] ✔ |
| velocity_internal_link_finite | true | — | true ✔ | true ✔ |
| velocity_base_link_pose | [1e-06, 0.0001, 0] | — | [1.4088e-10, 7.49991e-09, 5999] ✔ | [3.66583e-11, 5.82219e-09, 5959] ✔ |
| velocity_base_link_finite | true | — | true ✔ | true ✔ |
| velocity_odd_shape_pose | [1e-06, 0.0001, 0] | — | [1.34261e-10, 9.32674e-09, 6000] ✔ | [3.70164e-11, 1.96102e-08, 5957] ✔ |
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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/B-215.json)

[MuJoCo measurements](../test/results/B-215.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[teleport].shapes[leaf].max_position_error_m | 6.10103e-08 | 1.57009e-16 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[leaf].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[leaf].contact_frames | 16 | 11 (-31.2%) | 17 (+6.2%) |
| lanes[teleport].shapes[leaf].pusher_final_z_m | 0.0599999 | 0.0465158 (-22.5%) | 0.0597242 (-0.5%) |
| lanes[teleport].shapes[internal].max_position_error_m | 1.27689e-07 | 9.15513e-16 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[internal].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[internal].contact_frames | 18 | 16 (-11.1%) | 19 (+5.6%) |
| lanes[teleport].shapes[internal].pusher_final_z_m | 0.0599998 | 0.0257007 (-57.2%) | 0.0597242 (-0.5%) |
| lanes[teleport].shapes[base].max_position_error_m | 2.40394e-07 | 1.98603e-15 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[base].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[base].contact_frames | 40 | 33 (-17.5%) | 40 (+0.0%) |
| lanes[teleport].shapes[base].pusher_final_z_m | 0.0600001 | -0.00458435 (-107.6%) | 0.0597242 (-0.5%) |
| lanes[teleport].shapes[odd].max_position_error_m | 4.61006e-07 | 3.63672e-15 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[odd].max_angle_error_deg | 4.51775e-06 | 4.58706e-14 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].shapes[odd].contact_frames | 25 | 17 (-32.0%) | 27 (+8.0%) |
| lanes[teleport].shapes[odd].pusher_final_z_m | 0.0599999 | 0.0597275 (-0.5%) | 0.0597242 (-0.5%) |

Uses the recorded zero-velocity pose setter and the same height proxy for contact frames.

## B-218 — L2 carry-speed limit

vcrit = √(2μgL), L = 1.1 m. Slip = v²/(2μg) within 10%. Supported teleport displacement < 5% of plate travel.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| critical_speed_mu_0.2 | 2.07759 | [1.8, 2.4] (-13.4%, +15.5%) ✔ | [1.97372, 2.02565] (-5.0%, -2.5%) ✔ | [1.92178, 1.97372] (-7.5%, -5.0%) ✔ |
| slip_mu_0.2_v_0.6 | 0.0917431 | 0.0873197 (-4.8%) ✔ | 0.0914433 (-0.3%) ✔ | 0.0930706 (+1.4%) ✔ |
| slip_mu_0.2_v_1.2 | 0.366972 | 0.360951 (-1.6%) ✔ | 0.366373 (-0.2%) ✔ | 0.37169 (+1.3%) ✔ |
| slip_mu_0.2_v_1.8 | 0.825688 | 0.823989 (-0.2%) ✔ | 0.824788 (-0.1%) ✔ | 0.838931 (+1.6%) ✔ |
| critical_speed_mu_0.5 | 3.28497 | [3, 3.6] (-8.7%, +9.6%) ✔ | [3.03859, 3.12072] (-7.5%, -5.0%) ✔ | [3.03859, 3.12072] (-7.5%, -5.0%) ✔ |
| slip_mu_0.5_v_1.2 | 0.146789 | 0.137606 (-6.3%) ✔ | 0.14619 (-0.4%) ✔ | 0.147343 (+0.4%) ✔ |
| slip_mu_0.5_v_1.8 | 0.330275 | 0.317621 (-3.8%) ✔ | 0.329375 (-0.3%) ✔ | 0.332292 (+0.6%) ✔ |
| slip_mu_0.5_v_2.4 | 0.587156 | 0.572354 (-2.5%) ✔ | 0.585956 (-0.2%) ✔ | 0.5914 (+0.7%) ✔ |
| slip_mu_0.5_v_3 | 0.917431 | 0.902436 (-1.6%) ✔ | 0.915931 (-0.2%) ✔ | 0.925902 (+0.9%) ✔ |
| critical_speed_mu_1.0 | — | N/A (Coulomb law outside sliding regime) | N/A (Coulomb law outside sliding regime) | N/A (Coulomb law outside sliding regime) |
| regime_mu_1.0_v_0.18 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_0.6 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_1.2 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_1.8 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_2.4 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_3 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| regime_mu_1.0_v_3.6 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.5 | slide or tip | N/A (pinned Isaac trace has no orientation) | tip ✔ | tip ✔ |
| regime_mu_1.0_v_6 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | tip ✔ |
| regime_mu_1.0_v_12 | slide or tip | N/A (pinned Isaac trace has no orientation) | slide ✔ | slide ✔ |
| friction_monotonic | true | true ✔ | true ✔ | true ✔ |
| teleport_control | — | N/A (Isaac result contains no teleport lane) | — | — |
| bracket_width_mu_0.2 | 0.10388 | — | 0.0519399 (-50.0%) ✔ | 0.0519399 (-50.0%) ✔ |
| slip_mu_0.2_v_1.7659555 | 0.79475 | — | 0.793867 (-0.1%) ✔ | 0.80766 (+1.6%) ✔ |
| slip_mu_0.2_v_1.8178954 | 0.842187 | — | 0.841279 (-0.1%) ✔ | 0.855288 (+1.6%) ✔ |
| slip_mu_0.2_v_1.8698353 | 0.891 | — | 0.890065 (-0.1%) ✔ | 0.906758 (+1.8%) ✔ |
| slip_mu_0.2_v_1.9217752 | 0.941187 | — | 0.940227 (-0.1%) ✔ | 0.957016 (+1.7%) ✔ |
| slip_mu_0.2_v_1.973715 | 0.99275 | — | 0.987845 (-0.5%) ✔ | — |
| bracket_width_mu_0.5 | 0.164248 | — | 0.0821241 (-50.0%) ✔ | 0.0821241 (-50.0%) ✔ |
| slip_mu_0.5_v_2.7922209 | 0.79475 | — | 0.793354 (-0.2%) ✔ | 0.801678 (+0.9%) ✔ |
| slip_mu_0.5_v_2.874345 | 0.842188 | — | 0.84075 (-0.2%) ✔ | 0.849742 (+0.9%) ✔ |
| slip_mu_0.5_v_2.9564692 | 0.891 | — | 0.889522 (-0.2%) ✔ | 0.899063 (+0.9%) ✔ |
| slip_mu_0.5_v_3.0385933 | 0.941188 | — | 0.939668 (-0.2%) ✔ | 0.9509 (+1.0%) ✔ |
| regime_mu_1.0_v_3.9487967 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.0649377 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.1810788 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.2972199 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.413361 | slide or tip | — | tip ✔ | tip ✔ |
| regime_mu_1.0_v_4.529502 | slide or tip | — | tip ✔ | tip ✔ |
| regime_mu_1.0_v_4.6456431 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.7617842 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.8779253 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_4.9940664 | slide or tip | — | slide ✔ | tip ✔ |
| regime_mu_1.0_v_5.1102074 | slide or tip | — | slide ✔ | tip ✔ |
| teleport_mu_0.2_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 2.84%) | 2.91926e-11 (-100.0%) ✔ (full travel 0.32%) |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.33%) | 2.30068e-12 (-100.0%) ✔ (full travel 0.04%) |
| teleport_mu_0.5_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 8.29%) | 1.9319e-11 (-100.0%) ✔ (full travel 0.58%) |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.42%) | 2.12844e-12 (-100.0%) ✔ (full travel 0.27%) |
| teleport_mu_1.0_v_0.6 | 0.05 | — | 0 (-100.0%) ✔ (full travel 8.29%) | 3.56216e-13 (-100.0%) ✔ (full travel 1.22%) |
| teleport_mu_1.0_v_1.8 | 0.05 | — | 0 (-100.0%) ✔ (full travel 0.39%) | 3.95518e-14 (-100.0%) ✔ (full travel 0.28%) |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

The μ=1 sweep sits at the tipping threshold. The pinned Isaac trace lacks orientation and a teleport control.
The pyramidal contact cone and contact softness can perturb slip near the edge.
Teleport acceptance uses peak horizontal excursion before trailing-edge overhang.

[Isaac measurements](../test/isaac_ref/B-218-carry.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/B-218.json)

[MuJoCo measurements](../test/results/B-218.json)

Gazebo teleport trace, μ = 0.5 and plate speed = 0.6 m/s.

| Event | Time (s) | Payload Δx (m) | Payload z (m) |
|---|---|---|---|
| full footprint loss | 2.501 | +0.000000 | 0.799999 |
| top contact loss | 2.813 | -0.014733 | 0.785207 |
| first fall | 2.800 | -0.011759 | 0.789732 |
| final excursion | 6.000 | -0.248846 | 0.100000 |
| last top contact | 2.813 | -0.014733 | 0.785207 |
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
| velocity_fixed_axes | Gazebo 1e-06 / MuJoCo 0 | — | 3.8255e-12 (-100.0%) ✔ | 0 (Δ 0) ✔ |
| velocity_fixed_angle | 0.0001 | — | 3.4349e-08 (-100.0%) ✔ | — |
| teleport_fixed_axes | Gazebo 1e-06 / MuJoCo 0 | — | 0 (-100.0%) ✔ | 0 (Δ 0) ✔ |
| teleport_fixed_angle | 0.0001 | — | 0 (-100.0%) ✔ | — |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

The mocap lane moves the cube by penetration recovery.

[Isaac measurements](../test/isaac_ref/B-220-push.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/B-220.json)

[MuJoCo measurements](../test/results/B-220.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[teleport].plate_max_pos_error_m | 6.0006e-08 | 0 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].plate_max_pos_error_during_contact_m | 6.0006e-08 | 0 (-100.0%) | 0 (-100.0%) |
| lanes[teleport].contact_frames | 182 | 61 (-66.5%) | 182 (+0.0%) |
| lanes[teleport].cube.start_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |
| lanes[teleport].cube.final_x_m | 2.19333 | 1.00002 (-54.4%) | 2.12516 (-3.1%) |
| lanes[teleport].cube.displacement_m | 1.19333 | 1.65187e-05 (-100.0%) | 1.12516 (-5.7%) |
| lanes[teleport].cube.geometric_expected_m | 1.2 | 1.2 (+0.0%) | 1.2 (+0.0%) |
| lanes[teleport].cube.peak_speed_mps | 0.40008 | 0.1635 (-59.1%) | 0.488347 (+22.1%) |
| lanes[teleport].cube.final_z_m | 0.150001 | 0.149911 (-0.1%) | 0.148127 (-1.2%) |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/C-221.json)

[MuJoCo measurements](../test/results/C-221.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) |
|---|---|---|---|
| lanes[1kg,loop,impulse].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.00067475 (+2830004.9%) |
| lanes[1kg,loop,impulse].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000677306 (+2840726.0%) |
| lanes[1kg,loop,impulse].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681228 (+189963.3%) |
| lanes[1kg,loop,impulse].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[1kg,loop,impulse].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.27963e-05 (+25847.7%) |
| lanes[1kg,loop,impulse].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1kg,loop,impulse].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg,loop,impulse].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.000675106 (+2831501.3%) |
| lanes[10kg,loop,impulse].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675238 (+2832054.7%) |
| lanes[10kg,loop,impulse].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681395 (+190009.8%) |
| lanes[10kg,loop,impulse].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[10kg,loop,impulse].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.25929e-05 (+25790.8%) |
| lanes[10kg,loop,impulse].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[10kg,loop,impulse].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg,loop,impulse].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.00067507 (+2831348.4%) |
| lanes[100kg,loop,impulse].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675092 (+2831441.3%) |
| lanes[100kg,loop,impulse].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681393 (+190009.3%) |
| lanes[100kg,loop,impulse].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[100kg,loop,impulse].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.26137e-05 (+25796.7%) |
| lanes[100kg,loop,impulse].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[100kg,loop,impulse].body_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg,loop,impulse].static_give_mean_m | 2.38419e-08 | 0 (-100.0%) | 0.000675404 (+2832748.2%) |
| lanes[1000kg,loop,impulse].static_give_max_m | 2.38419e-08 | 0 (-100.0%) | 0.000675406 (+2832757.9%) |
| lanes[1000kg,loop,impulse].motion_give_max_m | 3.58422e-07 | 0 (-100.0%) | 0.000681698 (+190094.4%) |
| lanes[1000kg,loop,impulse].follow_ratio | 1 | 1 (+0.0%) | 1 (+0.0%) |
| lanes[1000kg,loop,impulse].lag_m | 3.57628e-07 | 0 (-100.0%) | 9.24235e-05 (+25743.5%) |
| lanes[1000kg,loop,impulse].anchor_travel_m | 2 | N/A | 2 (+0.0%) |
| lanes[1000kg,loop,impulse].body_travel_m | 2 | N/A | 2 (+0.0%) |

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/C-229.json)

[MuJoCo measurements](../test/results/C-229.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| revolute[57295.78,2].accel | 2 | 2 (+0.0%) | N/A | 2 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].base_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].arm_travel_m | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].ride_error_max_m | 7.29204e-07 | 6.46989e-07 (-11.3%) | N/A | 0 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].peak_dev_accel_rad | 0.0087859 | 0.0128587 (+46.4%) | N/A | 2.79214e-05 (-99.7%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].peak_dev_decel_rad | 0.00878642 | 0.0128576 (+46.3%) | N/A | 2.79214e-05 (-99.7%) | Gazebo explicit PD: unstable |
| revolute[57295.78,2].residual_rad | 2.06e-06 | 1.90368e-06 (-7.6%) | N/A | 8.16357e-22 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].accel | 5 | 5 (+0.0%) | N/A | 5 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].arm_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].ride_error_max_m | 1.43244e-06 | 7.90206e-07 (-44.8%) | N/A | 0 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].peak_dev_accel_rad | 0.0219623 | 0.032103 (+46.2%) | N/A | 6.98036e-05 (-99.7%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].peak_dev_decel_rad | 0.0219636 | 0.0321002 (+46.2%) | N/A | 6.98036e-05 (-99.7%) | Gazebo explicit PD: unstable |
| revolute[57295.78,5].residual_rad | 4.76985e-06 | 4.74939e-06 (-0.4%) | N/A | 2.04056e-21 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].accel | 2 | 2 (+0.0%) | N/A | 2 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].base_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].arm_travel_m | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].ride_error_max_m | 7.88474e-07 | 6.91673e-07 (-12.3%) | N/A | 0 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].peak_dev_accel_rad | 0.00351599 | 0.00761054 (+116.5%) | N/A | 4.10113e-06 (-99.9%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].peak_dev_decel_rad | 0.00351431 | 0.00761108 (+116.6%) | N/A | 4.10113e-06 (-99.9%) | Gazebo explicit PD: unstable |
| revolute[572957.8,2].residual_rad | 6.16244e-07 | 6.27259e-07 (+1.8%) | N/A | 1.42855e-26 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].accel | 5 | 5 (+0.0%) | N/A | 5 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].arm_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].follow_ratio | 1 | 1 (-0.0%) | N/A | 1 (-0.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].ride_error_max_m | 1.81907e-06 | 7.85526e-07 (-56.8%) | N/A | 0 (-100.0%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].peak_dev_accel_rad | 0.00878984 | 0.0190169 (+116.4%) | N/A | 1.02528e-05 (-99.9%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].peak_dev_decel_rad | 0.0087858 | 0.0190182 (+116.5%) | N/A | 1.02528e-05 (-99.9%) | Gazebo explicit PD: unstable |
| revolute[572957.8,5].residual_rad | 2.19867e-06 | 1.56757e-06 (-28.7%) | N/A | 3.57129e-26 (-100.0%) | Gazebo explicit PD: unstable |
| accel_monotonic[0].peak_ratio | 2.49971 | 2.49659 (-0.1%) | N/A | N/A | Gazebo explicit PD: unstable |
| accel_monotonic[1].peak_ratio | 2.49996 | 2.49876 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable |
| hierarchy.lanes[physics].base_travel_m | 2.5 | 2.5 (-0.0%) | N/A | 2.5 (+0.0%) | Gazebo explicit PD: unstable |
| hierarchy.lanes[physics].arm_travel_m | -1.9387e-24 | 0 (+100.0%) | N/A | 0 (+100.0%) | Gazebo explicit PD: unstable |
| hierarchy.lanes[physics].follow_ratio | -7.75482e-25 | 0 (+100.0%) | N/A | 0 (+100.0%) | Gazebo explicit PD: unstable |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at whole run |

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
| control_lag_1 | Isaac 2.52982 / Gazebo 0.08 / MuJoCo 2.52982 | 2.39786 (-5.2%) ✘ | 1.39127e-12 (-100.0%) ✔ | 2.52982 (+0.0%) ✔ |
| cube_travel_1 | [1.18, 1.22] | 1.20013 (Δ from band +0) ✔ | 1.21562 (Δ from band +0) ✔ | 1.21411 (Δ from band +0) ✔ |
| cube_height_1 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_1 | Gazebo [0.416925, 0.564075] / MuJoCo [0.0423725, 0.0573275] | N/A (No steady-window contact back-off) | 0.490475 (Δ from band +0) ✔ | 0.0530941 (Δ from band +0) ✔ |
| control_lag_2 | Isaac 0.8 / Gazebo 2.52982 / MuJoCo 0.8 | 0.79992 (-0.0%) ✔ | 2.52982 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| cube_travel_2 | [1.18, 1.22] | 1.2 (Δ from band +0) ✔ | 1.21378 (Δ from band +0) ✔ | 1.2151 (Δ from band +0) ✔ |
| cube_height_2 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_2 | Gazebo [0.0416925, 0.0564075] / MuJoCo [0.00423725, 0.00573275] | N/A (No steady-window contact back-off) | 0.0490483 (Δ from band +0) ✔ | 0.00524531 (Δ from band +0) ✔ |
| control_lag_3 | Isaac 0.252982 / Gazebo 0.0252982 / MuJoCo 0.252982 | 0.25314 (+0.1%) ✔ | 5.56904e-06 (-100.0%) ✔ | 0.252982 (-0.0%) ✔ |
| cube_travel_3 | [1.18, 1.22] | 1.2004 (Δ from band +0) ✔ | 1.21624 (Δ from band +0) ✔ | 1.21729 (Δ from band +0) ✔ |
| cube_height_3 | [0.145, 0.155] | 0.15 (Δ from band +0) ✔ | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_3 | Gazebo [0.0416925, 0.0564075] / MuJoCo [0.0002985, 0.0006985] | N/A (No steady-window contact back-off) | 0.0490483 (Δ from band +0) ✔ | 0.000607416 (Δ from band +0) ✔ |
| stable_0 | true | — | true ✔ | true ✔ |
| stable_1 | true | — | true ✔ | true ✔ |
| stable_2 | true | — | true ✔ | true ✔ |
| stable_3 | true | — | true ✔ | true ✔ |
| stable_4 | true | — | true ✔ | true ✔ |
| control_lag_4 | Gazebo 0.8 / MuJoCo 0.08 | — | 0.8 (-0.0%) ✔ | 1.28038e-12 (-100.0%) ✔ |
| cube_travel_4 | [1.18, 1.22] | — | 1.21552 (Δ from band +0) ✔ | 1.21571 (Δ from band +0) ✔ |
| cube_height_4 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_4 | Gazebo [0.00416925, 0.00564075] / MuJoCo [0.423725, 0.573275] | — | 0.00490484 (Δ from band +0) ✔ | 0.545636 (Δ from band +0) ✔ |
| stable_5 | true | — | true ✔ | true ✔ |
| control_lag_5 | Gazebo 0.008 / MuJoCo 0.0252982 | — | 1.43561e-12 (-100.0%) ✔ | 1.87102e-12 (-100.0%) ✔ |
| cube_travel_5 | [1.18, 1.22] | — | 1.21628 (Δ from band +0) ✔ | 1.2161 (Δ from band +0) ✔ |
| cube_height_5 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_5 | Gazebo [0.00416925, 0.00564075] / MuJoCo [0.0423725, 0.0573275] | — | 0.00490484 (Δ from band +0) ✔ | 0.0530918 (Δ from band +0) ✔ |
| stable_6 | true | — | true ✔ | true ✔ |
| control_lag_6 | Gazebo 0.252982 / MuJoCo 0.008 | — | 0.252982 (-0.0%) ✔ | 1.36391e-12 (-100.0%) ✔ |
| cube_travel_6 | [1.18, 1.22] | — | 1.21606 (Δ from band +0) ✔ | 1.21534 (Δ from band +0) ✔ |
| cube_height_6 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_6 | Gazebo [0.0002905, 0.0006905] / MuJoCo [0.00423725, 0.00573275] | — | 0.000490484 (Δ from band +0) ✔ | 0.00524243 (Δ from band +0) ✔ |
| stable_7 | true | — | true ✔ | true ✔ |
| control_lag_7 | 0.00252982 | — | 1.7082e-13 (-100.0%) ✔ | 1.69646e-12 (-100.0%) ✔ |
| cube_travel_7 | [1.18, 1.22] | — | 1.21631 (Δ from band +0) ✔ | 1.21755 (Δ from band +0) ✔ |
| cube_height_7 | [0.145, 0.155] | — | 0.15 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| backoff_7 | Gazebo [0.0002905, 0.0006905] / MuJoCo [0.0002985, 0.0006985] | — | 0.000490484 (Δ from band +0) ✔ | 0.000607365 (Δ from band +0) ✔ |
| slope_noFF | [-1.1, -0.9] | — | -1 (Δ from band +0) ✔ | -0.986551 (Δ from band +0) ✔ |
| slope_FF | [-1.1, -0.9] | — | -0.999998 (Δ from band +0) ✔ | -0.986586 (Δ from band +0) ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

Isaac maxima include transients. The pinned trace lacks steady contact-only back-off.
Matched steady windows isolate cube reaction from command following.

[Isaac measurements](../test/isaac_ref/D1-l25-push.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/D1.json)

[MuJoCo measurements](../test/results/D1.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| points[10000,noFF].control.max_lag_mm | 3.88745 | 8 (+105.8%) | N/A | 2.39316 (-38.4%) | Gazebo explicit PD: unstable (raw 2.02889e+08) |
| points[10000,noFF].cube.max_lag_mm | 3.88745 | 14.943 (+284.4%) | N/A | 4.36041 (+12.2%) | Gazebo explicit PD: unstable (raw 2.02889e+08) |
| points[10000,noFF].cube.max_contact_lag_mm | 3.0218 | 14.943 (+394.5%) | N/A | 4.36041 (+44.3%) | Gazebo explicit PD: unstable (raw 0) |
| points[10000,noFF].cube.max_minus_max_mm | 0 | N/A | N/A | 1.96725 (undefined (zero reference)) | Gazebo explicit PD: unstable |
| points[10000,noFF].cube.settle_lag_mm | 0.0103891 | 0.682173 (+6466.2%) | N/A | 0.031004 (+198.4%) | Gazebo explicit PD: unstable (raw 9.13059e+07) |
| points[10000,noFF].cube.contact_frames | 303 | 297 (-2.0%) | N/A | 302 (-0.3%) | Gazebo explicit PD: unstable (raw 0) |
| points[10000,noFF].cube.displacement_m | 1.20713 | 1.19946 (-0.6%) | N/A | 1.20828 (+0.1%) | Gazebo explicit PD: unstable (raw 0) |
| points[10000,noFF].cube.peak_speed_mps | 0.435226 | 0.454843 (+4.5%) | N/A | 0.889786 (+104.4%) | Gazebo explicit PD: unstable (raw 0.1635) |
| points[10000,noFF].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | N/A | 0.149953 (-0.0%) | Gazebo explicit PD: unstable (raw 0.149971) |
| points[100000,noFF].control.max_lag_mm | 2.39786 | 2.52982 (+5.5%) | N/A | N/A | Gazebo explicit PD: unstable (raw 7.59425e+08); MuJoCo: unstable (raw 7.06903e+07) |
| points[100000,noFF].cube.max_lag_mm | 2.52611 | 7.87995 (+211.9%) | N/A | N/A | Gazebo explicit PD: unstable (raw 7.59425e+08); MuJoCo: unstable (raw 7.06903e+07) |
| points[100000,noFF].cube.max_contact_lag_mm | 2.52611 | 7.87995 (+211.9%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 6.4196e+07) |
| points[100000,noFF].cube.max_minus_max_mm | 0.128252 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw 0) |
| points[100000,noFF].cube.settle_lag_mm | 0.000647704 | 0.0499332 (+7609.3%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1.42384e+08); MuJoCo: unstable (raw 8.15967e+06) |
| points[100000,noFF].cube.contact_frames | 303 | 180 (-40.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 195) |
| points[100000,noFF].cube.displacement_m | 1.20013 | 1.2072 (+0.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw -6.81566e-13) |
| points[100000,noFF].cube.peak_speed_mps | 0.431649 | 0.477764 (+10.7%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.1635); MuJoCo: unstable (raw 0.160118) |
| points[100000,noFF].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.149971); MuJoCo: unstable (raw 0.148565) |
| points[1e+06,noFF].control.max_lag_mm | 0.79992 | 0.8 (+0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1e+09); MuJoCo: unstable (raw 6.11376e+07) |
| points[1e+06,noFF].cube.max_lag_mm | 0.815043 | 5.73627 (+603.8%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1e+09); MuJoCo: unstable (raw 6.11376e+07) |
| points[1e+06,noFF].cube.max_contact_lag_mm | 0.815043 | 5.73627 (+603.8%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 5.76799e+07) |
| points[1e+06,noFF].cube.max_minus_max_mm | 0.0151239 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw 0) |
| points[1e+06,noFF].cube.settle_lag_mm | 0.000459949 | 0.0218845 (+4658.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.20597e+08); MuJoCo: unstable (raw 6.82758e+06) |
| points[1e+06,noFF].cube.contact_frames | 303 | 180 (-40.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 203) |
| points[1e+06,noFF].cube.displacement_m | 1.2 | 1.20769 (+0.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw -6.81677e-13) |
| points[1e+06,noFF].cube.peak_speed_mps | 0.463544 | 0.494706 (+6.7%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.1635); MuJoCo: unstable (raw 0.160118) |
| points[1e+06,noFF].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.149971); MuJoCo: unstable (raw 0.148914) |
| points[1e+07,noFF].control.max_lag_mm | 0.25314 | 0.252982 (-0.1%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1e+09); MuJoCo: unstable (raw 2.39214e+07) |
| points[1e+07,noFF].cube.max_lag_mm | 0.253131 | 5.03645 (+1889.7%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1e+09); MuJoCo: unstable (raw 2.39214e+07) |
| points[1e+07,noFF].cube.max_contact_lag_mm | 0.253131 | 5.03645 (+1889.7%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 2.39214e+07) |
| points[1e+07,noFF].cube.max_minus_max_mm | 0 | N/A | N/A | N/A | Gazebo explicit PD: unstable; MuJoCo: unstable (raw 0) |
| points[1e+07,noFF].cube.settle_lag_mm | 3.67562e-05 | 0.014644 (+39741.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 7.11111e+08); MuJoCo: unstable (raw 437402) |
| points[1e+07,noFF].cube.contact_frames | 303 | 180 (-40.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw 177) |
| points[1e+07,noFF].cube.displacement_m | 1.2004 | 1.20781 (+0.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0); MuJoCo: unstable (raw -6.81233e-13) |
| points[1e+07,noFF].cube.peak_speed_mps | 0.474755 | 0.498918 (+5.1%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.1635); MuJoCo: unstable (raw 237383) |
| points[1e+07,noFF].cube.final_z_m | 0.15 | 0.149971 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.149971); MuJoCo: unstable (raw 0.147284) |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at points[10000,FF], points[10000,noFF], points[100000,FF], points[100000,noFF], points[1e+06,FF], points[1e+06,noFF], points[1e+07,FF], points[1e+07,noFF] |
| — | — | — | — | — | MuJoCo: unstable evidence at points[100000,noFF], points[100000,noFF].control, points[100000,noFF].cube, points[1e+06,noFF], points[1e+06,noFF].control, points[1e+06,noFF].cube, points[1e+07,noFF], points[1e+07,noFF].control, points[1e+07,noFF].cube |

The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. The MuJoCo matched lane uses zero target velocity to model the inert feed-forward observed in PhysX. Rows use stiffness and the matched command profile.

Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. Gazebo explicit PD computes the feedback force from the prior state.

Uses the post-step absolute maximum and settle-mean measurements. The PhysX velocity target was inert in the reference.

Gazebo explicit PD reported solver instability at gains 10000, 10000, 100000, 100000, 1e+06, 1e+06, 1e+07, 1e+07. Those resets leave no comparable measurement.

MuJoCo reported solver instability at gains 100000, 1e+06, 1e+07. Those resets leave no comparable measurement.

## D2 — Finite-stiffness delivery

Payload lag < 1 mm. ODE carrier error within 10% and decreasing with stiffness.

| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |
|---|---|---|---|---|
| payload_lag_0 | 1 | 0.0271104 (-97.3%) ✔ | 0.000113617 (-100.0%) ✔ | 2.03126e-09 (-100.0%) ✔ |
| riding_0 | 0.45 | 0.800002 (+77.8%) ✔ | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_0 | 0.001 | 0.00276168 (+176.2%) ✘ | 7.99361e-12 (-100.0%) ✔ | 1.68754e-10 (-100.0%) ✔ |
| carrier_0 | Gazebo 37.4278 / MuJoCo 37.4234 | N/A (ODE reference was not measured) | 37.4205 (-0.0%) ✔ | 37.4351 (+0.0%) ✔ |
| payload_lag_1 | 1 | 153.878 (+15287.8%) ✘ | 0.000137545 (-100.0%) ✔ | 5.09601e-08 (-100.0%) ✔ |
| riding_1 | 0.45 | 0.800007 (+77.8%) ✔ | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_1 | 0.001 | 0.00162919 (+62.9%) ✘ | 7.99361e-12 (-100.0%) ✔ | 1.77636e-12 (-100.0%) ✔ |
| carrier_1 | Gazebo 0.162963 / MuJoCo 11.8512 | N/A (ODE reference was not measured) | 0.152873 (-6.2%) ✔ | 11.852 (+0.0%) ✔ |
| payload_lag_2 | 1 | 203.589 (+20258.9%) ✘ | 0.00054877 (-99.9%) ✔ | 4.49338e-08 (-100.0%) ✔ |
| riding_2 | 0.45 | 0.800007 (+77.8%) ✔ | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_2 | 0.001 | 0.000627836 (-37.2%) ✔ | 7.99361e-12 (-100.0%) ✔ | 7.10543e-12 (-100.0%) ✔ |
| carrier_2 | Gazebo 11.8514 / MuJoCo 3.74923 | N/A (ODE reference was not measured) | 11.8506 (-0.0%) ✔ | 3.74935 (+0.0%) ✔ |
| payload_lag_3 | 1 | 198.157 (+19715.7%) ✘ | 0.000222296 (-100.0%) ✔ | 5.15978e-08 (-100.0%) ✔ |
| riding_3 | 0.45 | 0.800002 (+77.8%) ✔ | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_3 | 0.001 | 0.00025034 (-75.0%) ✔ | 7.99361e-12 (-100.0%) ✔ | 7.99361e-12 (-100.0%) ✔ |
| carrier_3 | Gazebo 0.0162963 / MuJoCo 1.18578 | N/A (ODE reference was not measured) | 0.0152873 (-6.2%) ✔ | 1.18579 (+0.0%) ✔ |
| monotonic_noFF | true | true ✔ | true ✔ | true ✔ |
| payload_lag_4 | 1 | — | 0.000288772 (-100.0%) ✔ | 1.70619e-09 (-100.0%) ✔ |
| riding_4 | 0.45 | — | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_4 | 0.001 | — | 6.21725e-12 (-100.0%) ✔ | 2.06946e-10 (-100.0%) ✔ |
| carrier_4 | Gazebo 3.74928 / MuJoCo 0.162963 | — | 3.74921 (-0.0%) ✔ | 0.15685 (-3.8%) ✔ |
| payload_lag_5 | 1 | — | 0.000217938 (-100.0%) ✔ | 1.81599e-07 (-100.0%) ✔ |
| riding_5 | 0.45 | — | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_5 | 0.001 | — | 0 (-100.0%) ✔ | 8.88178e-13 (-100.0%) ✔ |
| carrier_5 | Gazebo 0.00162963 / MuJoCo 0.0162963 | — | 0.00152873 (-6.2%) ✔ | 0.015802 (-3.0%) ✔ |
| payload_lag_6 | 1 | — | 0.000229284 (-100.0%) ✔ | 4.51141e-08 (-100.0%) ✔ |
| riding_6 | 0.45 | — | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_6 | 0.001 | — | 0 (-100.0%) ✔ | 7.10543e-12 (-100.0%) ✔ |
| carrier_6 | Gazebo 1.18578 / MuJoCo 0.00162963 | — | 1.18577 (-0.0%) ✔ | 0.00165923 (+1.8%) ✔ |
| payload_lag_7 | 1 | — | 7.92869e-05 (-100.0%) ✔ | 5.1732e-08 (-100.0%) ✔ |
| riding_7 | 0.45 | — | 0.8 (+77.8%) ✔ | 0.8 (+77.8%) ✔ |
| settle_7 | 0.001 | — | 7.99361e-12 (-100.0%) ✔ | 7.99361e-12 (-100.0%) ✔ |
| carrier_7 | Gazebo 0.000162963 / MuJoCo 0.000162963 | — | 0.000152873 (-6.2%) ✔ | 0.000178338 (+9.4%) ✔ |
| monotonic_FF | true | — | true ✔ | true ✔ |
| stable_0 | true | — | — | true ✔ |
| stable_1 | true | — | — | true ✔ |
| stable_2 | true | — | — | true ✔ |
| stable_3 | true | — | — | true ✔ |
| stable_4 | true | — | — | true ✔ |
| stable_5 | true | — | — | true ✔ |
| stable_6 | true | — | — | true ✔ |
| stable_7 | true | — | — | true ✔ |
| **Law pass** | | **FAIL** | **PASS** | **PASS** |

The Isaac payload slips at high gain. Its finer step reduces slip at k = 1e5, with substantial slip at higher gains.
The carry reference uses the combined slider and payload inertia.

[Isaac measurements](../test/isaac_ref/D2-l25-carry.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/D2.json)

[MuJoCo measurements](../test/results/D2.json)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|---|
| points[10000,noFF].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | N/A | 4.6875 (-0.0%) | Gazebo explicit PD: unstable (raw 186447) |
| points[10000,noFF].carrier.err_max_mm | 14.08 | 37.7657 (+168.2%) | N/A | 6.37083 (-54.8%) | Gazebo explicit PD: unstable (raw 1.96413e+08) |
| points[10000,noFF].carrier.err_plateau_mean_mm | 7.63463 | 20.6833 (+170.9%) | N/A | 3.53748 (-53.7%) | Gazebo explicit PD: unstable (raw 1.24877e+08) |
| points[10000,noFF].carrier.err_settle_mm | 0.00276168 | 0.0154206 (+458.4%) | N/A | 0.0101605 (+267.9%) | Gazebo explicit PD: unstable (raw 1.1861e+08) |
| points[10000,noFF].payload.travel_m | 4.68747 | 4.6875 (+0.0%) | N/A | 4.6875 (+0.0%) | Gazebo explicit PD: unstable (raw 0.0893109) |
| points[10000,noFF].payload.lag_mm | 0.0271104 | -4.00277e-05 (-100.1%) | N/A | -0.0048451 (-117.9%) | Gazebo explicit PD: unstable (raw 1.86447e+08) |
| points[10000,noFF].payload.final_z_m | 0.800002 | 0.799971 (-0.0%) | N/A | 0.799991 (-0.0%) | Gazebo explicit PD: unstable (raw 0.0530865) |
| points[100000,noFF].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | N/A | 4.68744 (-0.0%) | Gazebo explicit PD: unstable (raw -551254) |
| points[100000,noFF].carrier.err_max_mm | 10.1984 | 12.0914 (+18.6%) | N/A | 19.4194 (+90.4%) | Gazebo explicit PD: unstable (raw 8.68703e+08) |
| points[100000,noFF].carrier.err_plateau_mean_mm | 5.58908 | 6.71553 (+20.2%) | N/A | 10.6005 (+89.7%) | Gazebo explicit PD: unstable (raw 2.84743e+08) |
| points[100000,noFF].carrier.err_settle_mm | 0.00162919 | 0.00734089 (+350.6%) | N/A | 0.0449353 (+2658.1%) | Gazebo explicit PD: unstable (raw 2.58907e+08) |
| points[100000,noFF].payload.travel_m | 4.53363 | 4.6875 (+3.4%) | N/A | 4.67846 (+3.2%) | Gazebo explicit PD: unstable (raw -8.9661e-12) |
| points[100000,noFF].payload.lag_mm | 153.878 | -3.97116e-05 (-100.0%) | N/A | 8.98547 (-94.2%) | Gazebo explicit PD: unstable (raw -5.51254e+08) |
| points[100000,noFF].payload.final_z_m | 0.800007 | 0.799971 (-0.0%) | N/A | 0.798614 (-0.2%) | Gazebo explicit PD: unstable (raw 0.0531447) |
| points[1e+06,noFF].carrier.travel_m | 4.6875 | 4.6875 (+0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -11972.4); MuJoCo: unstable (raw -9455.26) |
| points[1e+06,noFF].carrier.err_max_mm | 3.74866 | 3.96933 (+5.9%) | N/A | N/A | Gazebo explicit PD: unstable (raw 4.3144e+08); MuJoCo: unstable (raw 6.13942e+07) |
| points[1e+06,noFF].carrier.err_plateau_mean_mm | 2.05496 | 2.26933 (+10.4%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1.95604e+08); MuJoCo: unstable (raw 4.21277e+06) |
| points[1e+06,noFF].carrier.err_settle_mm | 0.000627836 | 0.00547925 (+772.7%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.00719e+08); MuJoCo: unstable (raw 2.20438e+06) |
| points[1e+06,noFF].payload.travel_m | 4.48391 | 4.6875 (+4.5%) | N/A | N/A | Gazebo explicit PD: unstable (raw -8.96652e-12); MuJoCo: unstable (raw 868.041) |
| points[1e+06,noFF].payload.lag_mm | 203.589 | -3.95976e-05 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw -1.19724e+07); MuJoCo: unstable (raw -1.03233e+07) |
| points[1e+06,noFF].payload.final_z_m | 0.800007 | 0.799971 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.0531447); MuJoCo: unstable (raw 1736.84) |
| points[1e+07,noFF].carrier.travel_m | 4.6875 | 4.6875 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 9443.89); MuJoCo: unstable (raw -2436.65) |
| points[1e+07,noFF].carrier.err_max_mm | 1.18613 | 1.39799 (+17.9%) | N/A | N/A | Gazebo explicit PD: unstable (raw 8.06236e+08); MuJoCo: unstable (raw 2.37051e+07) |
| points[1e+07,noFF].carrier.err_plateau_mean_mm | 0.649444 | 0.860403 (+32.5%) | N/A | N/A | Gazebo explicit PD: unstable (raw 1.9414e+08); MuJoCo: unstable (raw 2.46869e+06) |
| points[1e+07,noFF].carrier.err_settle_mm | 0.00025034 | 0.00509078 (+1933.6%) | N/A | N/A | Gazebo explicit PD: unstable (raw 2.93429e+08); MuJoCo: unstable (raw 847768) |
| points[1e+07,noFF].payload.travel_m | 4.48934 | 4.6875 (+4.4%) | N/A | N/A | Gazebo explicit PD: unstable (raw 8.96648e-12); MuJoCo: unstable (raw 4340.2) |
| points[1e+07,noFF].payload.lag_mm | 198.157 | -3.9565e-05 (-100.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 9.44389e+06); MuJoCo: unstable (raw -6.77684e+06) |
| points[1e+07,noFF].payload.final_z_m | 0.800002 | 0.799971 (-0.0%) | N/A | N/A | Gazebo explicit PD: unstable (raw 0.0531447); MuJoCo: unstable (raw 8681.12) |
| — | — | — | — | — | Gazebo explicit PD: unstable evidence at points[10000,FF], points[10000,noFF], points[100000,FF], points[100000,noFF], points[1e+06,FF], points[1e+06,noFF], points[1e+07,FF], points[1e+07,noFF] |
| — | — | — | — | — | MuJoCo: unstable evidence at points[1e+06,noFF], points[1e+07,noFF] |

The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. The MuJoCo matched lane uses zero target velocity to model the inert feed-forward observed in PhysX. Rows use stiffness and the matched command profile.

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
| mean_lum_0 | [12, 245] | — | 150.226 (Δ from band +0) ✔ | 128.597 (Δ from band +0) ✔ |
| nonblack_frac_0 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_0 | 10 | — | 23.9365 (+139.4%) ✔ | 56.2516 (+462.5%) ✔ |
| lum_span_0 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_0 | Gazebo 0.009 / MuJoCo 0 | — | 0.009 (+0.0%) ✔ | 0 (Δ 0) ✔ |
| mean_lum_1 | [12, 245] | — | 149.887 (Δ from band +0) ✔ | 128.572 (Δ from band +0) ✔ |
| nonblack_frac_1 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_1 | 10 | — | 24.7232 (+147.2%) ✔ | 56.2412 (+462.4%) ✔ |
| lum_span_1 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_1 | Gazebo 0.153 / MuJoCo 0.161 | — | 0.153 (+0.0%) ✔ | 0.161 (+0.0%) ✔ |
| mean_lum_2 | [12, 245] | — | 149.885 (Δ from band +0) ✔ | 128.559 (Δ from band +0) ✔ |
| nonblack_frac_2 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_2 | 10 | — | 24.7265 (+147.3%) ✔ | 56.2399 (+462.4%) ✔ |
| lum_span_2 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_2 | Gazebo 0.329 / MuJoCo 0.321 | — | 0.329 (+0.0%) ✔ | 0.321 (+0.0%) ✔ |
| mean_lum_3 | [12, 245] | — | 149.886 (Δ from band +0) ✔ | 128.548 (Δ from band +0) ✔ |
| nonblack_frac_3 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_3 | 10 | — | 24.7258 (+147.3%) ✔ | 56.2368 (+462.4%) ✔ |
| lum_span_3 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_3 | Gazebo 0.489 / MuJoCo 0.482 | — | 0.489 (+0.0%) ✔ | 0.482 (+0.0%) ✔ |
| mean_lum_4 | [12, 245] | — | 149.886 (Δ from band +0) ✔ | 128.535 (Δ from band +0) ✔ |
| nonblack_frac_4 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_4 | 10 | — | 24.7251 (+147.3%) ✔ | 56.235 (+462.3%) ✔ |
| lum_span_4 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_4 | Gazebo 0.649 / MuJoCo 0.643 | — | 0.649 (+0.0%) ✔ | 0.643 (+0.0%) ✔ |
| lag_4 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_4 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_5 | [12, 245] | — | 148.349 (Δ from band +0) ✔ | 128.524 (Δ from band +0) ✔ |
| nonblack_frac_5 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_5 | 10 | — | 31.8264 (+218.3%) ✔ | 56.2332 (+462.3%) ✔ |
| lum_span_5 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_5 | Gazebo 0.809 / MuJoCo 0.803 | — | 0.809 (+0.0%) ✔ | 0.803 (+0.0%) ✔ |
| lag_5 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_5 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_6 | [12, 245] | — | 145.858 (Δ from band +0) ✔ | 128.513 (Δ from band +0) ✔ |
| nonblack_frac_6 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_6 | 10 | — | 40.5041 (+305.0%) ✔ | 56.2322 (+462.3%) ✔ |
| lum_span_6 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_6 | Gazebo 0.969 / MuJoCo 0.964 | — | 0.969 (+0.0%) ✔ | 0.964 (+0.0%) ✔ |
| lag_6 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_6 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_7 | [12, 245] | — | 144.033 (Δ from band +0) ✔ | 128.5 (Δ from band +0) ✔ |
| nonblack_frac_7 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_7 | 10 | — | 46.2392 (+362.4%) ✔ | 56.2314 (+462.3%) ✔ |
| lum_span_7 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_7 | Gazebo 1.129 / MuJoCo 1.125 | — | 1.129 (+0.0%) ✔ | 1.125 (+0.0%) ✔ |
| lag_7 | 8 | — | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ |
| gap_7 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_8 | [12, 245] | — | 142.183 (Δ from band +0) ✔ | 128.489 (Δ from band +0) ✔ |
| nonblack_frac_8 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_8 | 10 | — | 51.0422 (+410.4%) ✔ | 56.2301 (+462.3%) ✔ |
| lum_span_8 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_8 | Gazebo 1.289 / MuJoCo 1.285 | — | 1.289 (+0.0%) ✔ | 1.285 (+0.0%) ✔ |
| lag_8 | 8 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| gap_8 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_9 | [12, 245] | — | 140.347 (Δ from band +0) ✔ | 128.47 (Δ from band +0) ✔ |
| nonblack_frac_9 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_9 | 10 | — | 52.0779 (+420.8%) ✔ | 56.2371 (+462.4%) ✔ |
| lum_span_9 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_9 | Gazebo 1.449 / MuJoCo 1.446 | — | 1.449 (+0.0%) ✔ | 1.446 (+0.0%) ✔ |
| lag_9 | 8 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| gap_9 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_10 | [12, 245] | — | 138.495 (Δ from band +0) ✔ | 128.439 (Δ from band +0) ✔ |
| nonblack_frac_10 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_10 | 10 | — | 52.09 (+420.9%) ✔ | 56.2366 (+462.4%) ✔ |
| lum_span_10 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_10 | Gazebo 1.609 / MuJoCo 1.606 | — | 1.609 (+0.0%) ✔ | 1.606 (+0.0%) ✔ |
| lag_10 | 8 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| gap_10 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_11 | [12, 245] | — | 137.495 (Δ from band +0) ✔ | 128.441 (Δ from band +0) ✔ |
| nonblack_frac_11 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_11 | 10 | — | 52.0949 (+420.9%) ✔ | 56.2438 (+462.4%) ✔ |
| lum_span_11 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_11 | Gazebo 1.769 / MuJoCo 1.767 | — | 1.769 (+0.0%) ✔ | 1.767 (+0.0%) ✔ |
| lag_11 | 8 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ |
| gap_11 | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ |
| mean_lum_12 | [12, 245] | — | 138.328 (Δ from band +0) ✔ | 128.4 (Δ from band +0) ✔ |
| nonblack_frac_12 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_12 | 10 | — | 52.1406 (+421.4%) ✔ | 56.269 (+462.7%) ✔ |
| lum_span_12 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_12 | Gazebo 1.929 / MuJoCo 1.928 | — | 1.929 (+0.0%) ✔ | 1.928 (+0.0%) ✔ |
| mean_lum_13 | [12, 245] | — | 139.525 (Δ from band +0) ✔ | 128.38 (Δ from band +0) ✔ |
| nonblack_frac_13 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_13 | 10 | — | 52.0947 (+420.9%) ✔ | 56.2848 (+462.8%) ✔ |
| lum_span_13 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_13 | Gazebo 2.089 / MuJoCo 2.088 | — | 2.089 (+0.0%) ✔ | 2.088 (+0.0%) ✔ |
| mean_lum_14 | [12, 245] | — | 139.513 (Δ from band +0) ✔ | 128.407 (Δ from band +0) ✔ |
| nonblack_frac_14 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_14 | 10 | — | 52.0975 (+421.0%) ✔ | 56.2849 (+462.8%) ✔ |
| lum_span_14 | [40, 255] | — | 119 (Δ from band +0) ✔ | 153 (Δ from band +0) ✔ |
| sample_time_14 | 2.249 | — | 2.249 (+0.0%) ✔ | 2.249 (+0.0%) ✔ |
| mean_lum_15 | [12, 245] | — | 139.514 (Δ from band +0) ✔ | 128.433 (Δ from band +0) ✔ |
| nonblack_frac_15 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_15 | 10 | — | 52.0975 (+421.0%) ✔ | 56.2866 (+462.9%) ✔ |
| lum_span_15 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_15 | Gazebo 2.409 / MuJoCo 2.41 | — | 2.409 (+0.0%) ✔ | 2.41 (+0.0%) ✔ |
| mean_lum_16 | [12, 245] | — | 139.516 (Δ from band +0) ✔ | 128.44 (Δ from band +0) ✔ |
| nonblack_frac_16 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_16 | 10 | — | 52.0969 (+421.0%) ✔ | 56.2871 (+462.9%) ✔ |
| lum_span_16 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_16 | Gazebo 2.569 / MuJoCo 2.57 | — | 2.569 (+0.0%) ✔ | 2.57 (+0.0%) ✔ |
| contact_16 | true | — | true ✔ | true ✔ |
| lag_16 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4904 (-0.0%) ✔ | 8.51143 (+0.2%) ✔ |
| gap_16 | Gazebo [11.7443, 15.7443] / MuJoCo [12.6607, 16.6607] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_17 | [12, 245] | — | 139.516 (Δ from band +0) ✔ | 128.431 (Δ from band +0) ✔ |
| nonblack_frac_17 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_17 | 10 | — | 52.0969 (+421.0%) ✔ | 56.2831 (+462.8%) ✔ |
| lum_span_17 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_17 | Gazebo 2.729 / MuJoCo 2.731 | — | 2.729 (+0.0%) ✔ | 2.731 (+0.0%) ✔ |
| contact_17 | true | — | true ✔ | true ✔ |
| lag_17 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.49048 (-0.0%) ✔ | 8.57131 (+0.9%) ✔ |
| gap_17 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7638, 16.7638] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_18 | [12, 245] | — | 139.518 (Δ from band +0) ✔ | 128.418 (Δ from band +0) ✔ |
| nonblack_frac_18 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_18 | 10 | — | 52.0966 (+421.0%) ✔ | 56.2844 (+462.8%) ✔ |
| lum_span_18 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_18 | Gazebo 2.889 / MuJoCo 2.892 | — | 2.889 (+0.0%) ✔ | 2.892 (+0.0%) ✔ |
| contact_18 | true | — | true ✔ | true ✔ |
| lag_18 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (-0.0%) ✔ | 8.53637 (+0.4%) ✔ |
| gap_18 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7036, 16.7036] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_19 | [12, 245] | — | 139.517 (Δ from band +0) ✔ | 128.405 (Δ from band +0) ✔ |
| nonblack_frac_19 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_19 | 10 | — | 52.0968 (+421.0%) ✔ | 56.2863 (+462.9%) ✔ |
| lum_span_19 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_19 | Gazebo 3.049 / MuJoCo 3.052 | — | 3.049 (+0.0%) ✔ | 3.052 (+0.0%) ✔ |
| contact_19 | true | — | true ✔ | true ✔ |
| lag_19 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (-0.0%) ✔ | 8.55666 (+0.7%) ✔ |
| gap_19 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7386, 16.7386] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_20 | [12, 245] | — | 139.515 (Δ from band +0) ✔ | 128.389 (Δ from band +0) ✔ |
| nonblack_frac_20 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_20 | 10 | — | 52.0971 (+421.0%) ✔ | 56.2901 (+462.9%) ✔ |
| lum_span_20 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_20 | Gazebo 3.209 / MuJoCo 3.213 | — | 3.209 (+0.0%) ✔ | 3.213 (+0.0%) ✔ |
| contact_20 | true | — | true ✔ | true ✔ |
| lag_20 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (-0.0%) ✔ | 8.56545 (+0.8%) ✔ |
| gap_20 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7537, 16.7537] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_21 | [12, 245] | — | 139.513 (Δ from band +0) ✔ | 128.376 (Δ from band +0) ✔ |
| nonblack_frac_21 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_21 | 10 | — | 52.0976 (+421.0%) ✔ | 56.299 (+463.0%) ✔ |
| lum_span_21 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_21 | Gazebo 3.369 / MuJoCo 3.374 | — | 3.369 (+0.0%) ✔ | 3.374 (+0.0%) ✔ |
| contact_21 | true | — | true ✔ | true ✔ |
| lag_21 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (-0.0%) ✔ | 8.5342 (+0.4%) ✔ |
| gap_21 | Gazebo [11.7445, 15.7445] / MuJoCo [12.6999, 16.6999] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_22 | [12, 245] | — | 139.515 (Δ from band +0) ✔ | 128.347 (Δ from band +0) ✔ |
| nonblack_frac_22 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_22 | 10 | — | 52.0972 (+421.0%) ✔ | 56.3028 (+463.0%) ✔ |
| lum_span_22 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_22 | Gazebo 3.529 / MuJoCo 3.534 | — | 3.529 (+0.0%) ✔ | 3.534 (+0.0%) ✔ |
| contact_22 | true | — | true ✔ | true ✔ |
| lag_22 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (-0.0%) ✔ | 8.53075 (+0.4%) ✔ |
| gap_22 | Gazebo [11.7445, 15.7445] / MuJoCo [12.694, 16.694] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_23 | [12, 245] | — | 139.517 (Δ from band +0) ✔ | 128.316 (Δ from band +0) ✔ |
| nonblack_frac_23 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_23 | 10 | — | 52.0966 (+421.0%) ✔ | 56.3042 (+463.0%) ✔ |
| lum_span_23 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_23 | Gazebo 3.689 / MuJoCo 3.695 | — | 3.689 (+0.0%) ✔ | 3.695 (+0.0%) ✔ |
| contact_23 | true | — | true ✔ | true ✔ |
| lag_23 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.53292 (+0.4%) ✔ |
| gap_23 | Gazebo [11.7445, 15.7445] / MuJoCo [12.6977, 16.6977] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_24 | [12, 245] | — | 139.517 (Δ from band +0) ✔ | 128.291 (Δ from band +0) ✔ |
| nonblack_frac_24 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_24 | 10 | — | 52.0967 (+421.0%) ✔ | 56.3065 (+463.1%) ✔ |
| lum_span_24 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_24 | Gazebo 3.849 / MuJoCo 3.855 | — | 3.849 (+0.0%) ✔ | 3.855 (+0.0%) ✔ |
| contact_24 | true | — | true ✔ | true ✔ |
| lag_24 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.54974 (+0.6%) ✔ |
| gap_24 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7267, 16.7267] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_25 | [12, 245] | — | 139.516 (Δ from band +0) ✔ | 128.267 (Δ from band +0) ✔ |
| nonblack_frac_25 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_25 | 10 | — | 52.0969 (+421.0%) ✔ | 56.3077 (+463.1%) ✔ |
| lum_span_25 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_25 | Gazebo 4.009 / MuJoCo 4.016 | — | 4.009 (+0.0%) ✔ | 4.016 (+0.0%) ✔ |
| contact_25 | true | — | true ✔ | true ✔ |
| lag_25 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.50005 (+0.0%) ✔ |
| gap_25 | Gazebo [11.7445, 15.7445] / MuJoCo [12.6411, 16.6411] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_26 | [12, 245] | — | 139.515 (Δ from band +0) ✔ | 128.241 (Δ from band +0) ✔ |
| nonblack_frac_26 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_26 | 10 | — | 52.0971 (+421.0%) ✔ | 56.3096 (+463.1%) ✔ |
| lum_span_26 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_26 | Gazebo 4.169 / MuJoCo 4.177 | — | 4.169 (+0.0%) ✔ | 4.177 (+0.0%) ✔ |
| contact_26 | true | — | true ✔ | true ✔ |
| lag_26 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.5252 (+0.3%) ✔ |
| gap_26 | Gazebo [11.7445, 15.7445] / MuJoCo [12.6844, 16.6844] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_27 | [12, 245] | — | 139.515 (Δ from band +0) ✔ | 128.205 (Δ from band +0) ✔ |
| nonblack_frac_27 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_27 | 10 | — | 52.0972 (+421.0%) ✔ | 56.3099 (+463.1%) ✔ |
| lum_span_27 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_27 | Gazebo 4.345 / MuJoCo 4.337 | — | 4.345 (+0.0%) ✔ | 4.337 (+0.0%) ✔ |
| contact_27 | true | — | true ✔ | true ✔ |
| lag_27 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.54512 (+0.5%) ✔ |
| gap_27 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7187, 16.7187] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_28 | [12, 245] | — | 139.515 (Δ from band +0) ✔ | 128.152 (Δ from band +0) ✔ |
| nonblack_frac_28 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_28 | 10 | — | 52.0971 (+421.0%) ✔ | 56.3082 (+463.1%) ✔ |
| lum_span_28 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_28 | Gazebo 4.505 / MuJoCo 4.498 | — | 4.505 (+0.0%) ✔ | 4.498 (+0.0%) ✔ |
| contact_28 | true | — | true ✔ | true ✔ |
| lag_28 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.57912 (+0.9%) ✔ |
| gap_28 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7773, 16.7773] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_29 | [12, 245] | — | 139.518 (Δ from band +0) ✔ | 128.093 (Δ from band +0) ✔ |
| nonblack_frac_29 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_29 | 10 | — | 52.0965 (+421.0%) ✔ | 56.3078 (+463.1%) ✔ |
| lum_span_29 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_29 | Gazebo 4.665 / MuJoCo 4.659 | — | 4.665 (+0.0%) ✔ | 4.659 (+0.0%) ✔ |
| contact_29 | true | — | true ✔ | true ✔ |
| lag_29 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.574 (+0.9%) ✔ |
| gap_29 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7684, 16.7684] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_30 | [12, 245] | — | 139.518 (Δ from band +0) ✔ | 128.043 (Δ from band +0) ✔ |
| nonblack_frac_30 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_30 | 10 | — | 52.0965 (+421.0%) ✔ | 56.3103 (+463.1%) ✔ |
| lum_span_30 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_30 | Gazebo 4.825 / MuJoCo 4.819 | — | 4.825 (+0.0%) ✔ | 4.819 (+0.0%) ✔ |
| contact_30 | true | — | true ✔ | true ✔ |
| lag_30 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.58334 (+1.0%) ✔ |
| gap_30 | Gazebo [11.7445, 15.7445] / MuJoCo [12.7846, 16.7846] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_31 | [12, 245] | — | 139.514 (Δ from band +0) ✔ | 128.021 (Δ from band +0) ✔ |
| nonblack_frac_31 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_31 | 10 | — | 52.0974 (+421.0%) ✔ | 56.3116 (+463.1%) ✔ |
| lum_span_31 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_31 | Gazebo 4.985 / MuJoCo 4.98 | — | 4.985 (+0.0%) ✔ | 4.98 (+0.0%) ✔ |
| contact_31 | true | — | true ✔ | true ✔ |
| lag_31 | Gazebo 8.4905 / MuJoCo 8.4985 | — | 8.4905 (+0.0%) ✔ | 8.52011 (+0.3%) ✔ |
| gap_31 | Gazebo [11.7445, 15.7445] / MuJoCo [12.6756, 16.6756] | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ |
| mean_lum_32 | [12, 245] | — | 150.387 (Δ from band +0) ✔ | 128.597 (Δ from band +0) ✔ |
| nonblack_frac_32 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_32 | 10 | — | 23.6324 (+136.3%) ✔ | 56.2516 (+462.5%) ✔ |
| lum_span_32 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_32 | Gazebo 0.0087 / MuJoCo 0 | — | 0.0087 (+0.0%) ✔ | 0 (Δ 0) ✔ |
| mean_lum_33 | [12, 245] | — | 150.388 (Δ from band +0) ✔ | 128.57 (Δ from band +0) ✔ |
| nonblack_frac_33 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_33 | 10 | — | 23.6316 (+136.3%) ✔ | 56.2406 (+462.4%) ✔ |
| lum_span_33 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_33 | Gazebo 0.1527 / MuJoCo 0.1606 | — | 0.1527 (+0.0%) ✔ | 0.1606 (+0.0%) ✔ |
| mean_lum_34 | [12, 245] | — | 150.389 (Δ from band +0) ✔ | 128.558 (Δ from band +0) ✔ |
| nonblack_frac_34 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_34 | 10 | — | 23.6292 (+136.3%) ✔ | 56.2392 (+462.4%) ✔ |
| lum_span_34 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_34 | Gazebo 0.3287 / MuJoCo 0.3213 | — | 0.3287 (+0.0%) ✔ | 0.3213 (+0.0%) ✔ |
| mean_lum_35 | [12, 245] | — | 150.39 (Δ from band +0) ✔ | 128.546 (Δ from band +0) ✔ |
| nonblack_frac_35 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_35 | 10 | — | 23.6289 (+136.3%) ✔ | 56.2364 (+462.4%) ✔ |
| lum_span_35 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_35 | Gazebo 0.4887 / MuJoCo 0.4819 | — | 0.4887 (+0.0%) ✔ | 0.4819 (+0.0%) ✔ |
| mean_lum_36 | [12, 245] | — | 150.391 (Δ from band +0) ✔ | 128.534 (Δ from band +0) ✔ |
| nonblack_frac_36 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_36 | 10 | — | 23.6266 (+136.3%) ✔ | 56.2346 (+462.3%) ✔ |
| lum_span_36 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_36 | Gazebo 0.6487 / MuJoCo 0.6426 | — | 0.6487 (+0.0%) ✔ | 0.6426 (+0.0%) ✔ |
| lag_36 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_36 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_37 | [12, 245] | — | 148.86 (Δ from band +0) ✔ | 128.522 (Δ from band +0) ✔ |
| nonblack_frac_37 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_37 | 10 | — | 31.0299 (+210.3%) ✔ | 56.2325 (+462.3%) ✔ |
| lum_span_37 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_37 | Gazebo 0.8087 / MuJoCo 0.8032 | — | 0.8087 (+0.0%) ✔ | 0.8032 (+0.0%) ✔ |
| lag_37 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_37 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_38 | [12, 245] | — | 146.359 (Δ from band +0) ✔ | 128.511 (Δ from band +0) ✔ |
| nonblack_frac_38 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_38 | 10 | — | 39.9619 (+299.6%) ✔ | 56.2326 (+462.3%) ✔ |
| lum_span_38 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_38 | Gazebo 0.9687 / MuJoCo 0.9639 | — | 0.9687 (+0.0%) ✔ | 0.9639 (+0.0%) ✔ |
| lag_38 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_38 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_39 | [12, 245] | — | 144.532 (Δ from band +0) ✔ | 128.499 (Δ from band +0) ✔ |
| nonblack_frac_39 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_39 | 10 | — | 45.826 (+358.3%) ✔ | 56.2307 (+462.3%) ✔ |
| lum_span_39 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_39 | Gazebo 1.1287 / MuJoCo 1.1245 | — | 1.1287 (+0.0%) ✔ | 1.1245 (+0.0%) ✔ |
| lag_39 | 0.8 | — | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ |
| gap_39 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_40 | [12, 245] | — | 142.695 (Δ from band +0) ✔ | 128.487 (Δ from band +0) ✔ |
| nonblack_frac_40 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_40 | 10 | — | 50.721 (+407.2%) ✔ | 56.2304 (+462.3%) ✔ |
| lum_span_40 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_40 | Gazebo 1.2887 / MuJoCo 1.2852 | — | 1.2887 (+0.0%) ✔ | 1.2852 (+0.0%) ✔ |
| lag_40 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| gap_40 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_41 | [12, 245] | — | 140.85 (Δ from band +0) ✔ | 128.468 (Δ from band +0) ✔ |
| nonblack_frac_41 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_41 | 10 | — | 51.9746 (+419.7%) ✔ | 56.2366 (+462.4%) ✔ |
| lum_span_41 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_41 | Gazebo 1.4487 / MuJoCo 1.4458 | — | 1.4487 (+0.0%) ✔ | 1.4458 (+0.0%) ✔ |
| lag_41 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| gap_41 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_42 | [12, 245] | — | 139.008 (Δ from band +0) ✔ | 128.434 (Δ from band +0) ✔ |
| nonblack_frac_42 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_42 | 10 | — | 51.9866 (+419.9%) ✔ | 56.236 (+462.4%) ✔ |
| lum_span_42 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_42 | Gazebo 1.6087 / MuJoCo 1.6065 | — | 1.6087 (+0.0%) ✔ | 1.6065 (+0.0%) ✔ |
| lag_42 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| gap_42 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_43 | [12, 245] | — | 138.012 (Δ from band +0) ✔ | 128.441 (Δ from band +0) ✔ |
| nonblack_frac_43 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_43 | 10 | — | 51.9889 (+419.9%) ✔ | 56.2446 (+462.4%) ✔ |
| lum_span_43 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_43 | Gazebo 1.7687 / MuJoCo 1.7671 | — | 1.7687 (+0.0%) ✔ | 1.7671 (+0.0%) ✔ |
| lag_43 | 0.8 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ |
| gap_43 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_44 | [12, 245] | — | 138.835 (Δ from band +0) ✔ | 128.395 (Δ from band +0) ✔ |
| nonblack_frac_44 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_44 | 10 | — | 52.0189 (+420.2%) ✔ | 56.2716 (+462.7%) ✔ |
| lum_span_44 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_44 | Gazebo 1.9287 / MuJoCo 1.9277 | — | 1.9287 (+0.0%) ✔ | 1.9277 (+0.0%) ✔ |
| mean_lum_45 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.382 (Δ from band +0) ✔ |
| nonblack_frac_45 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_45 | 10 | — | 52.0181 (+420.2%) ✔ | 56.2846 (+462.8%) ✔ |
| lum_span_45 | [40, 255] | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ |
| sample_time_45 | Gazebo 2.0887 / MuJoCo 2.0884 | — | 2.0887 (+0.0%) ✔ | 2.0884 (+0.0%) ✔ |
| mean_lum_46 | [12, 245] | — | 139.941 (Δ from band +0) ✔ | 128.411 (Δ from band +0) ✔ |
| nonblack_frac_46 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_46 | 10 | — | 52.0181 (+420.2%) ✔ | 56.2845 (+462.8%) ✔ |
| lum_span_46 | [40, 255] | — | 119 (Δ from band +0) ✔ | 173 (Δ from band +0) ✔ |
| sample_time_46 | Gazebo 2.2487 / MuJoCo 2.249 | — | 2.2487 (+0.0%) ✔ | 2.249 (+0.0%) ✔ |
| mean_lum_47 | [12, 245] | — | 139.944 (Δ from band +0) ✔ | 128.435 (Δ from band +0) ✔ |
| nonblack_frac_47 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_47 | 10 | — | 52.0175 (+420.2%) ✔ | 56.2857 (+462.9%) ✔ |
| lum_span_47 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_47 | Gazebo 2.4087 / MuJoCo 2.4097 | — | 2.4087 (+0.0%) ✔ | 2.4097 (+0.0%) ✔ |
| mean_lum_48 | [12, 245] | — | 139.946 (Δ from band +0) ✔ | 128.438 (Δ from band +0) ✔ |
| nonblack_frac_48 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_48 | 10 | — | 52.0169 (+420.2%) ✔ | 56.2875 (+462.9%) ✔ |
| lum_span_48 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_48 | Gazebo 2.5687 / MuJoCo 2.5703 | — | 2.5687 (+0.0%) ✔ | 2.5703 (+0.0%) ✔ |
| contact_48 | true | — | true ✔ | true ✔ |
| lag_48 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802336 (-0.3%) ✔ |
| gap_48 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_49 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.429 (Δ from band +0) ✔ |
| nonblack_frac_49 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_49 | 10 | — | 52.0179 (+420.2%) ✔ | 56.2823 (+462.8%) ✔ |
| lum_span_49 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_49 | Gazebo 2.7287 / MuJoCo 2.731 | — | 2.7287 (+0.0%) ✔ | 2.731 (+0.0%) ✔ |
| contact_49 | true | — | true ✔ | true ✔ |
| lag_49 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.803147 (-0.2%) ✔ |
| gap_49 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_50 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.416 (Δ from band +0) ✔ |
| nonblack_frac_50 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_50 | 10 | — | 52.018 (+420.2%) ✔ | 56.2832 (+462.8%) ✔ |
| lum_span_50 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_50 | Gazebo 2.8887 / MuJoCo 2.8916 | — | 2.8887 (+0.0%) ✔ | 2.8916 (+0.0%) ✔ |
| contact_50 | true | — | true ✔ | true ✔ |
| lag_50 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802176 (-0.3%) ✔ |
| gap_50 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_51 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.404 (Δ from band +0) ✔ |
| nonblack_frac_51 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_51 | 10 | — | 52.018 (+420.2%) ✔ | 56.2859 (+462.9%) ✔ |
| lum_span_51 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_51 | Gazebo 3.0487 / MuJoCo 3.0523 | — | 3.0487 (+0.0%) ✔ | 3.0523 (+0.0%) ✔ |
| contact_51 | true | — | true ✔ | true ✔ |
| lag_51 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.813302 (+1.0%) ✔ |
| gap_51 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_52 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.386 (Δ from band +0) ✔ |
| nonblack_frac_52 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_52 | 10 | — | 52.018 (+420.2%) ✔ | 56.2922 (+462.9%) ✔ |
| lum_span_52 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_52 | Gazebo 3.2087 / MuJoCo 3.2129 | — | 3.2087 (+0.0%) ✔ | 3.2129 (+0.0%) ✔ |
| contact_52 | true | — | true ✔ | true ✔ |
| lag_52 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.801398 (-0.4%) ✔ |
| gap_52 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_53 | [12, 245] | — | 139.943 (Δ from band +0) ✔ | 128.371 (Δ from band +0) ✔ |
| nonblack_frac_53 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_53 | 10 | — | 52.0178 (+420.2%) ✔ | 56.2986 (+463.0%) ✔ |
| lum_span_53 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_53 | Gazebo 3.3687 / MuJoCo 3.3735 | — | 3.3687 (+0.0%) ✔ | 3.3735 (+0.0%) ✔ |
| contact_53 | true | — | true ✔ | true ✔ |
| lag_53 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.804082 (-0.1%) ✔ |
| gap_53 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_54 | [12, 245] | — | 139.945 (Δ from band +0) ✔ | 128.343 (Δ from band +0) ✔ |
| nonblack_frac_54 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_54 | 10 | — | 52.0171 (+420.2%) ✔ | 56.3039 (+463.0%) ✔ |
| lum_span_54 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_54 | Gazebo 3.5287 / MuJoCo 3.5342 | — | 3.5287 (+0.0%) ✔ | 3.5342 (+0.0%) ✔ |
| contact_54 | true | — | true ✔ | true ✔ |
| lag_54 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.80241 (-0.3%) ✔ |
| gap_54 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_55 | [12, 245] | — | 139.945 (Δ from band +0) ✔ | 128.314 (Δ from band +0) ✔ |
| nonblack_frac_55 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_55 | 10 | — | 52.0172 (+420.2%) ✔ | 56.3026 (+463.0%) ✔ |
| lum_span_55 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_55 | Gazebo 3.6887 / MuJoCo 3.6948 | — | 3.6887 (+0.0%) ✔ | 3.6948 (+0.0%) ✔ |
| contact_55 | true | — | true ✔ | true ✔ |
| lag_55 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.804024 (-0.1%) ✔ |
| gap_55 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_56 | [12, 245] | — | 139.941 (Δ from band +0) ✔ | 128.287 (Δ from band +0) ✔ |
| nonblack_frac_56 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_56 | 10 | — | 52.0183 (+420.2%) ✔ | 56.3071 (+463.1%) ✔ |
| lum_span_56 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_56 | Gazebo 3.8487 / MuJoCo 3.8555 | — | 3.8487 (+0.0%) ✔ | 3.8555 (+0.0%) ✔ |
| contact_56 | true | — | true ✔ | true ✔ |
| lag_56 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802425 (-0.3%) ✔ |
| gap_56 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_57 | [12, 245] | — | 139.941 (Δ from band +0) ✔ | 128.264 (Δ from band +0) ✔ |
| nonblack_frac_57 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_57 | 10 | — | 52.0183 (+420.2%) ✔ | 56.3071 (+463.1%) ✔ |
| lum_span_57 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_57 | Gazebo 4.0087 / MuJoCo 4.0161 | — | 4.0087 (+0.0%) ✔ | 4.0161 (+0.0%) ✔ |
| contact_57 | true | — | true ✔ | true ✔ |
| lag_57 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802154 (-0.4%) ✔ |
| gap_57 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_58 | [12, 245] | — | 139.944 (Δ from band +0) ✔ | 128.238 (Δ from band +0) ✔ |
| nonblack_frac_58 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_58 | 10 | — | 52.0175 (+420.2%) ✔ | 56.309 (+463.1%) ✔ |
| lum_span_58 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_58 | Gazebo 4.1847 / MuJoCo 4.1768 | — | 4.1847 (+0.0%) ✔ | 4.1768 (+0.0%) ✔ |
| contact_58 | true | — | true ✔ | true ✔ |
| lag_58 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802398 (-0.3%) ✔ |
| gap_58 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_59 | [12, 245] | — | 139.944 (Δ from band +0) ✔ | 128.199 (Δ from band +0) ✔ |
| nonblack_frac_59 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_59 | 10 | — | 52.0174 (+420.2%) ✔ | 56.3093 (+463.1%) ✔ |
| lum_span_59 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_59 | Gazebo 4.3447 / MuJoCo 4.3374 | — | 4.3447 (+0.0%) ✔ | 4.3374 (+0.0%) ✔ |
| contact_59 | true | — | true ✔ | true ✔ |
| lag_59 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.804171 (-0.1%) ✔ |
| gap_59 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_60 | [12, 245] | — | 139.944 (Δ from band +0) ✔ | 128.145 (Δ from band +0) ✔ |
| nonblack_frac_60 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_60 | 10 | — | 52.0175 (+420.2%) ✔ | 56.308 (+463.1%) ✔ |
| lum_span_60 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_60 | Gazebo 4.5047 / MuJoCo 4.4981 | — | 4.5047 (+0.0%) ✔ | 4.4981 (+0.0%) ✔ |
| contact_60 | true | — | true ✔ | true ✔ |
| lag_60 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802271 (-0.3%) ✔ |
| gap_60 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_61 | [12, 245] | — | 139.943 (Δ from band +0) ✔ | 128.083 (Δ from band +0) ✔ |
| nonblack_frac_61 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_61 | 10 | — | 52.0177 (+420.2%) ✔ | 56.309 (+463.1%) ✔ |
| lum_span_61 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_61 | Gazebo 4.6647 / MuJoCo 4.6587 | — | 4.6647 (+0.0%) ✔ | 4.6587 (+0.0%) ✔ |
| contact_61 | true | — | true ✔ | true ✔ |
| lag_61 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.809749 (+0.6%) ✔ |
| gap_61 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_62 | [12, 245] | — | 139.942 (Δ from band +0) ✔ | 128.039 (Δ from band +0) ✔ |
| nonblack_frac_62 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_62 | 10 | — | 52.018 (+420.2%) ✔ | 56.3104 (+463.1%) ✔ |
| lum_span_62 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_62 | Gazebo 4.8247 / MuJoCo 4.8194 | — | 4.8247 (+0.0%) ✔ | 4.8194 (+0.0%) ✔ |
| contact_62 | true | — | true ✔ | true ✔ |
| lag_62 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.809213 (+0.5%) ✔ |
| gap_62 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| mean_lum_63 | [12, 245] | — | 139.941 (Δ from band +0) ✔ | 128.018 (Δ from band +0) ✔ |
| nonblack_frac_63 | [0.5, 1] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| channel_std_63 | 10 | — | 52.0183 (+420.2%) ✔ | 56.3113 (+463.1%) ✔ |
| lum_span_63 | [40, 255] | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ |
| sample_time_63 | Gazebo 4.9847 / MuJoCo 4.98 | — | 4.9847 (+0.0%) ✔ | 4.98 (+0.0%) ✔ |
| contact_63 | true | — | true ✔ | true ✔ |
| lag_63 | Gazebo 0.804905 / MuJoCo 0.804985 | — | 0.804905 (-0.0%) ✔ | 0.802275 (-0.3%) ✔ |
| gap_63 | [-1, 2] | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ |
| **Law pass** | | **PASS** | **PASS** | **PASS** |

Isaac 6.0.1 passes the recorded nonblack checks. Pixel-gap and steady-law checks are unavailable.
The green bar marks the commanded front face. Contact adds the steady cube reaction.

[Isaac 6.0.1 visual trace](../test/isaac_ref/D1-viz-6.0.1.json)

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/D1-viz.json)

[D1-side-by-side.mp4](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/artifacts/D1-side-by-side.mp4) · [D1-10000-08.png](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/artifacts/D1-10000-08.png)

[MuJoCo measurements](../test/results/D1-viz.json)

[D1-viz.mp4](../test/results/artifacts/D1-viz.mp4) · [D1-1e+04-00.png](../test/results/artifacts/D1-frames/D1-1e+04-00.png)

### Isaac-matched measurements

| Quantity | Isaac | Gazebo (Δ vs Isaac) | MuJoCo (Δ vs Isaac) | Solver diagnostics |
|---|---|---|---|---|
| frames[10000,0].i | 0 | 0 (0.0%) | 0 (0.0%) |  |
| frames[10000,0].t_s | 1 | 0.0166667 (-98.3%) | 1 (+0.0%) |  |
| frames[10000,0].cmd_x_m | 0 | 0 (0.0%) | 0 (0.0%) |  |
| frames[10000,0].actual_x_m | 0 | 0 (0.0%) | 0 (0.0%) |  |
| frames[10000,0].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,0].cube_speed_mps | 7.41737e-06 | 0.000998365 (+13359.8%) | 9.05797e-19 (-100.0%) |  |
| frames[10000,0].frame_mean_luminance | 156.123 | 150.494 (-3.6%) | 128.597 (-17.6%) |  |
| frames[10000,0].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,0].backoff_mm | 0 | 0 (0.0%) | 0 (0.0%) |  |
| frames[10000,1].i | 1 | 1 (+0.0%) | 1 (+0.0%) |  |
| frames[10000,1].t_s | 1.23333 | 0.166667 (-86.5%) | 1.23333 (+0.0%) |  |
| frames[10000,1].cmd_x_m | 0.0933333 | 0.06 (-35.7%) | 0.0933333 (+0.0%) |  |
| frames[10000,1].actual_x_m | 0.0883554 | 0.0520045 (-41.1%) | 0.0853336 (-3.4%) |  |
| frames[10000,1].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,1].cube_speed_mps | 7.68303e-06 | 0.000955243 (+12333.2%) | -6.81495e-19 (-100.0%) |  |
| frames[10000,1].frame_mean_luminance | 156.126 | 149.407 (-4.3%) | 128.566 (-17.7%) |  |
| frames[10000,1].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,1].backoff_mm | 4.97798 | 7.99553 (+60.6%) | 7.99974 (+60.7%) |  |
| frames[10000,2].i | 2 | 2 (+0.0%) | 2 (+0.0%) |  |
| frames[10000,2].t_s | 1.45 | 0.316667 (-78.2%) | 1.45 (+0.0%) |  |
| frames[10000,2].cmd_x_m | 0.18 | 0.12 (-33.3%) | 0.18 (+0.0%) |  |
| frames[10000,2].actual_x_m | 0.175022 | 0.112 (-36.0%) | 0.172 (-1.7%) |  |
| frames[10000,2].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,2].cube_speed_mps | 1.86993e-06 | 0.000872631 (+46566.6%) | 1.78036e-14 (-100.0%) |  |
| frames[10000,2].frame_mean_luminance | 156.128 | 149.405 (-4.3%) | 128.55 (-17.7%) |  |
| frames[10000,2].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,2].backoff_mm | 4.97795 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,3].i | 3 | 3 (+0.0%) | 3 (+0.0%) |  |
| frames[10000,3].t_s | 1.68333 | 0.483333 (-71.3%) | 1.68333 (+0.0%) |  |
| frames[10000,3].cmd_x_m | 0.273333 | 0.186667 (-31.7%) | 0.273333 (+0.0%) |  |
| frames[10000,3].actual_x_m | 0.268355 | 0.178667 (-33.4%) | 0.265333 (-1.1%) |  |
| frames[10000,3].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,3].cube_speed_mps | 7.67259e-06 | 0.000789192 (+10185.9%) | -3.60718e-15 (-100.0%) |  |
| frames[10000,3].frame_mean_luminance | 156.129 | 149.409 (-4.3%) | 128.533 (-17.7%) |  |
| frames[10000,3].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,3].backoff_mm | 4.97793 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,4].i | 4 | 4 (+0.0%) | 4 (+0.0%) |  |
| frames[10000,4].t_s | 1.9 | 0.65 (-65.8%) | 1.9 (+0.0%) |  |
| frames[10000,4].cmd_x_m | 0.36 | 0.253333 (-29.6%) | 0.36 (+0.0%) |  |
| frames[10000,4].actual_x_m | 0.355022 | 0.245333 (-30.9%) | 0.352 (-0.9%) |  |
| frames[10000,4].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,4].cube_speed_mps | 1.44941e-05 | 0.000713731 (+4824.3%) | 1.32592e-14 (-100.0%) |  |
| frames[10000,4].frame_mean_luminance | 156.132 | 149.405 (-4.3%) | 128.517 (-17.7%) |  |
| frames[10000,4].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,4].backoff_mm | 4.97793 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,5].i | 5 | 5 (+0.0%) | 5 (+0.0%) |  |
| frames[10000,5].t_s | 2.13333 | 0.8 (-62.5%) | 2.13333 (+0.0%) |  |
| frames[10000,5].cmd_x_m | 0.453333 | 0.313333 (-30.9%) | 0.453333 (+0.0%) |  |
| frames[10000,5].actual_x_m | 0.448355 | 0.305333 (-31.9%) | 0.445333 (-0.7%) |  |
| frames[10000,5].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,5].cube_speed_mps | 2.84303e-06 | 0.000652006 (+22833.5%) | 5.05455e-13 (-100.0%) |  |
| frames[10000,5].frame_mean_luminance | 156.134 | 148.016 (-5.2%) | 128.499 (-17.7%) |  |
| frames[10000,5].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,5].backoff_mm | 4.97793 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,6].i | 6 | 6 (+0.0%) | 6 (+0.0%) |  |
| frames[10000,6].t_s | 2.35 | 0.966667 (-58.9%) | 2.35 (+0.0%) |  |
| frames[10000,6].cmd_x_m | 0.54 | 0.38 (-29.6%) | 0.54 (+0.0%) |  |
| frames[10000,6].actual_x_m | 0.535022 | 0.372 (-30.5%) | 0.532 (-0.6%) |  |
| frames[10000,6].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,6].cube_speed_mps | 7.31957e-06 | 0.000589662 (+7956.0%) | 3.77715e-13 (-100.0%) |  |
| frames[10000,6].frame_mean_luminance | 156.136 | 145.419 (-6.9%) | 128.481 (-17.7%) |  |
| frames[10000,6].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,6].backoff_mm | 4.97816 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,7].i | 7 | 7 (+0.0%) | 7 (+0.0%) |  |
| frames[10000,7].t_s | 2.58333 | 1.11667 (-56.8%) | 2.58333 (-0.0%) |  |
| frames[10000,7].cmd_x_m | 0.633333 | 0.44 (-30.5%) | 0.633333 (+0.0%) |  |
| frames[10000,7].actual_x_m | 0.628355 | 0.432 (-31.2%) | 0.625333 (-0.5%) |  |
| frames[10000,7].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,7].cube_speed_mps | 2.74069e-06 | 0.000538667 (+19554.4%) | -6.81557e-12 (-100.0%) |  |
| frames[10000,7].frame_mean_luminance | 156.134 | 143.709 (-8.0%) | 128.443 (-17.7%) |  |
| frames[10000,7].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,7].backoff_mm | 4.97825 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,8].i | 8 | 8 (+0.0%) | 8 (+0.0%) |  |
| frames[10000,8].t_s | 2.8 | 1.28333 (-54.2%) | 2.8 (+0.0%) |  |
| frames[10000,8].cmd_x_m | 0.72 | 0.506667 (-29.6%) | 0.72 (+0.0%) |  |
| frames[10000,8].actual_x_m | 0.715022 | 0.498667 (-30.3%) | 0.712 (-0.4%) |  |
| frames[10000,8].cube_x_m | 1 | 1 (-0.0%) | 1 (-0.0%) |  |
| frames[10000,8].cube_speed_mps | 7.69864e-06 | 0.00048716 (+6227.9%) | 8.71155e-13 (-100.0%) |  |
| frames[10000,8].frame_mean_luminance | 156.121 | 141.799 (-9.2%) | 128.441 (-17.7%) |  |
| frames[10000,8].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,8].backoff_mm | 4.97821 | 8 (+60.7%) | 8 (+60.7%) |  |
| frames[10000,9].i | 9 | 9 (+0.0%) | 9 (+0.0%) |  |
| frames[10000,9].t_s | 3.03333 | 1.45 (-52.2%) | 3.03333 (+0.0%) |  |
| frames[10000,9].cmd_x_m | 0.813333 | 0.573333 (-29.5%) | 0.813333 (+0.0%) |  |
| frames[10000,9].actual_x_m | 0.80651 | 0.565333 (-29.9%) | 0.805333 (-0.1%) |  |
| frames[10000,9].cube_x_m | 1.00652 | 1 (-0.6%) | 1 (-0.6%) |  |
| frames[10000,9].cube_speed_mps | 0.339075 | 0.000440579 (-99.9%) | 3.02418e-12 (-100.0%) |  |
| frames[10000,9].frame_mean_luminance | 156.102 | 139.878 (-10.4%) | 128.371 (-17.8%) |  |
| frames[10000,9].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,9].backoff_mm | 6.82306 | 8 (+17.2%) | 8 (+17.2%) |  |
| frames[10000,10].i | 10 | 10 (+0.0%) | 10 (+0.0%) |  |
| frames[10000,10].t_s | 3.25 | 1.6 (-50.8%) | 3.25 (+0.0%) |  |
| frames[10000,10].cmd_x_m | 0.9 | 0.633333 (-29.6%) | 0.9 (+0.0%) |  |
| frames[10000,10].actual_x_m | 0.894472 | 0.625333 (-30.1%) | 0.889415 (-0.6%) |  |
| frames[10000,10].cube_x_m | 1.09451 | 1 (-8.6%) | 1.08863 (-0.5%) |  |
| frames[10000,10].cube_speed_mps | 0.400036 | 0.000402477 (-99.9%) | 0.453243 (+13.3%) |  |
| frames[10000,10].frame_mean_luminance | 156.101 | 138.159 (-11.5%) | 128.406 (-17.7%) |  |
| frames[10000,10].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,10].backoff_mm | 5.52847 | 8 (+44.7%) | 10.5852 (+91.5%) |  |
| frames[10000,11].i | 11 | 11 (+0.0%) | 11 (+0.0%) |  |
| frames[10000,11].t_s | 3.48333 | 1.76667 (-49.3%) | 3.48333 (+0.0%) |  |
| frames[10000,11].cmd_x_m | 0.993333 | 0.7 (-29.5%) | 0.993333 (+0.0%) |  |
| frames[10000,11].actual_x_m | 0.987805 | 0.692 (-29.9%) | 0.985399 (-0.2%) |  |
| frames[10000,11].cube_x_m | 1.18784 | 1 (-15.8%) | 1.19004 (+0.2%) |  |
| frames[10000,11].cube_speed_mps | 0.400057 | 0.000363993 (-99.9%) | 0.348601 (-12.9%) |  |
| frames[10000,11].frame_mean_luminance | 156.102 | 137.045 (-12.2%) | 128.442 (-17.7%) |  |
| frames[10000,11].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,11].backoff_mm | 5.52868 | 8 (+44.7%) | 7.93482 (+43.5%) |  |
| frames[10000,12].i | 12 | 12 (+0.0%) | 12 (+0.0%) |  |
| frames[10000,12].t_s | 3.7 | 1.93333 (-47.7%) | 3.7 (+0.0%) |  |
| frames[10000,12].cmd_x_m | 1.08 | 0.766667 (-29.0%) | 1.08 (+0.0%) |  |
| frames[10000,12].actual_x_m | 1.07447 | 0.758667 (-29.4%) | 1.07199 (-0.2%) |  |
| frames[10000,12].cube_x_m | 1.2745 | 1 (-21.5%) | 1.26903 (-0.4%) |  |
| frames[10000,12].cube_speed_mps | 0.399922 | 0.000329188 (-99.9%) | 0.185467 (-53.6%) |  |
| frames[10000,12].frame_mean_luminance | 156.102 | 137.624 (-11.8%) | 128.432 (-17.7%) |  |
| frames[10000,12].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,12].backoff_mm | 5.52912 | 8 (+44.7%) | 8.01207 (+44.9%) |  |
| frames[10000,13].i | 13 | 13 (+0.0%) | 13 (+0.0%) |  |
| frames[10000,13].t_s | 3.93333 | 2.08333 (-47.0%) | 3.93333 (+0.0%) |  |
| frames[10000,13].cmd_x_m | 1.17333 | 0.826667 (-29.5%) | 1.17333 (+0.0%) |  |
| frames[10000,13].actual_x_m | 1.1678 | 0.81245 (-30.4%) | 1.16541 (-0.2%) |  |
| frames[10000,13].cube_x_m | 1.36784 | 1.00715 (-26.4%) | 1.36802 (+0.0%) |  |
| frames[10000,13].cube_speed_mps | 0.399957 | 0.269342 (-32.7%) | 0.460012 (+15.0%) |  |
| frames[10000,13].frame_mean_luminance | 156.103 | 139.039 (-10.9%) | 128.415 (-17.7%) |  |
| frames[10000,13].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,13].backoff_mm | 5.52897 | 14.2172 (+157.1%) | 7.92431 (+43.3%) |  |
| frames[10000,14].i | 14 | 14 (+0.0%) | 14 (+0.0%) |  |
| frames[10000,14].t_s | 4.15 | 2.25 (-45.8%) | 4.15 (+0.0%) |  |
| frames[10000,14].cmd_x_m | 1.26 | 0.893333 (-29.1%) | 1.26 (+0.0%) |  |
| frames[10000,14].actual_x_m | 1.25447 | 0.882126 (-29.7%) | 1.25201 (-0.2%) |  |
| frames[10000,14].cube_x_m | 1.4545 | 1.07699 (-26.0%) | 1.46391 (+0.6%) |  |
| frames[10000,14].cube_speed_mps | 0.400036 | 0.396374 (-0.9%) | 0.234147 (-41.5%) |  |
| frames[10000,14].frame_mean_luminance | 156.101 | 139.219 (-10.8%) | 128.404 (-17.7%) |  |
| frames[10000,14].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,14].backoff_mm | 5.52858 | 11.2073 (+102.7%) | 7.99347 (+44.6%) |  |
| frames[10000,15].i | 15 | 15 (+0.0%) | 15 (+0.0%) |  |
| frames[10000,15].t_s | 4.38333 | 2.41667 (-44.9%) | 4.38333 (+0.0%) |  |
| frames[10000,15].cmd_x_m | 1.35333 | 0.96 (-29.1%) | 1.35333 (+0.0%) |  |
| frames[10000,15].actual_x_m | 1.34781 | 0.948447 (-29.6%) | 1.34532 (-0.2%) |  |
| frames[10000,15].cube_x_m | 1.54784 | 1.14348 (-26.1%) | 1.55876 (+0.7%) |  |
| frames[10000,15].cube_speed_mps | 0.400065 | 0.401705 (+0.4%) | 0.249449 (-37.6%) |  |
| frames[10000,15].frame_mean_luminance | 156.1 | 139.174 (-10.8%) | 128.38 (-17.8%) |  |
| frames[10000,15].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,15].backoff_mm | 5.52831 | 11.5531 (+109.0%) | 8.01709 (+45.0%) |  |
| frames[10000,16].i | 16 | 16 (+0.0%) | 16 (+0.0%) |  |
| frames[10000,16].t_s | 4.6 | 2.56667 (-44.2%) | 4.6 (+0.0%) |  |
| frames[10000,16].cmd_x_m | 1.44 | 1.02 (-29.2%) | 1.44 (+0.0%) |  |
| frames[10000,16].actual_x_m | 1.43447 | 1.00845 (-29.7%) | 1.43199 (-0.2%) |  |
| frames[10000,16].cube_x_m | 1.6345 | 1.20364 (-26.4%) | 1.62775 (-0.4%) |  |
| frames[10000,16].cube_speed_mps | 0.399943 | 0.400954 (+0.3%) | 0.0620382 (-84.5%) |  |
| frames[10000,16].frame_mean_luminance | 156.101 | 139.162 (-10.9%) | 128.335 (-17.8%) |  |
| frames[10000,16].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,16].backoff_mm | 5.52935 | 11.5454 (+108.8%) | 8.01066 (+44.9%) |  |
| frames[10000,17].i | 17 | 17 (+0.0%) | 17 (+0.0%) |  |
| frames[10000,17].t_s | 4.83333 | 2.73333 (-43.4%) | 4.83333 (+0.0%) |  |
| frames[10000,17].cmd_x_m | 1.53333 | 1.08667 (-29.1%) | 1.53333 (+0.0%) |  |
| frames[10000,17].actual_x_m | 1.5278 | 1.07512 (-29.6%) | 1.52321 (-0.3%) |  |
| frames[10000,17].cube_x_m | 1.72784 | 1.27047 (-26.5%) | 1.72016 (-0.4%) |  |
| frames[10000,17].cube_speed_mps | 0.399936 | 0.400998 (+0.3%) | 0.365397 (-8.6%) |  |
| frames[10000,17].frame_mean_luminance | 156.1 | 139.147 (-10.9%) | 128.297 (-17.8%) |  |
| frames[10000,17].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,17].backoff_mm | 5.52908 | 11.5449 (+108.8%) | 10.1218 (+83.1%) |  |
| frames[10000,18].i | 18 | 18 (+0.0%) | 18 (+0.0%) |  |
| frames[10000,18].t_s | 5.05 | 2.88333 (-42.9%) | 5.05 (+0.0%) |  |
| frames[10000,18].cmd_x_m | 1.62 | 1.14667 (-29.2%) | 1.62 (+0.0%) |  |
| frames[10000,18].actual_x_m | 1.61447 | 1.13512 (-29.7%) | 1.61208 (-0.1%) |  |
| frames[10000,18].cube_x_m | 1.8145 | 1.33062 (-26.7%) | 1.81775 (+0.2%) |  |
| frames[10000,18].cube_speed_mps | 0.40005 | 0.400999 (+0.2%) | 0.41339 (+3.3%) |  |
| frames[10000,18].frame_mean_luminance | 156.099 | 139.143 (-10.9%) | 128.26 (-17.8%) |  |
| frames[10000,18].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,18].backoff_mm | 5.52868 | 11.545 (+108.8%) | 7.91515 (+43.2%) |  |
| frames[10000,19].i | 19 | 19 (+0.0%) | 19 (+0.0%) |  |
| frames[10000,19].t_s | 5.28333 | 3.05 (-42.3%) | 5.28333 (+0.0%) |  |
| frames[10000,19].cmd_x_m | 1.71333 | 1.21333 (-29.2%) | 1.71333 (+0.0%) |  |
| frames[10000,19].actual_x_m | 1.70781 | 1.20179 (-29.6%) | 1.70532 (-0.1%) |  |
| frames[10000,19].cube_x_m | 1.90784 | 1.39745 (-26.8%) | 1.90034 (-0.4%) |  |
| frames[10000,19].cube_speed_mps | 0.400065 | 0.400999 (+0.2%) | 0.0715802 (-82.1%) |  |
| frames[10000,19].frame_mean_luminance | 156.099 | 139.141 (-10.9%) | 128.218 (-17.9%) |  |
| frames[10000,19].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,19].backoff_mm | 5.5283 | 11.545 (+108.8%) | 8.01258 (+44.9%) |  |
| frames[10000,20].i | 20 | 20 (+0.0%) | 20 (+0.0%) |  |
| frames[10000,20].t_s | 5.5 | 3.21667 (-41.5%) | 5.5 (+0.0%) |  |
| frames[10000,20].cmd_x_m | 1.8 | 1.28 (-28.9%) | 1.8 (+0.0%) |  |
| frames[10000,20].actual_x_m | 1.79447 | 1.26845 (-29.3%) | 1.79046 (-0.2%) |  |
| frames[10000,20].cube_x_m | 1.9945 | 1.46429 (-26.6%) | 1.99279 (-0.1%) |  |
| frames[10000,20].cube_speed_mps | 0.399964 | 0.400999 (+0.3%) | 0.692982 (+73.3%) |  |
| frames[10000,20].frame_mean_luminance | 156.099 | 139.135 (-10.9%) | 128.151 (-17.9%) |  |
| frames[10000,20].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,20].backoff_mm | 5.52886 | 11.545 (+108.8%) | 9.54287 (+72.6%) |  |
| frames[10000,21].i | 21 | 21 (+0.0%) | 21 (+0.0%) |  |
| frames[10000,21].t_s | 5.73333 | 3.36667 (-41.3%) | 5.73333 (+0.0%) |  |
| frames[10000,21].cmd_x_m | 1.89333 | 1.34 (-29.2%) | 1.89333 (+0.0%) |  |
| frames[10000,21].actual_x_m | 1.8878 | 1.32845 (-29.6%) | 1.88535 (-0.1%) |  |
| frames[10000,21].cube_x_m | 2.08784 | 1.52444 (-27.0%) | 2.0871 (-0.0%) |  |
| frames[10000,21].cube_speed_mps | 0.399943 | 0.400999 (+0.3%) | 0.368835 (-7.8%) |  |
| frames[10000,21].frame_mean_luminance | 156.098 | 139.123 (-10.9%) | 128.065 (-18.0%) |  |
| frames[10000,21].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,21].backoff_mm | 5.5293 | 11.545 (+108.8%) | 7.98154 (+44.3%) |  |
| frames[10000,22].i | 22 | 22 (+0.0%) | 22 (+0.0%) |  |
| frames[10000,22].t_s | 5.95 | 3.53333 (-40.6%) | 5.95 (+0.0%) |  |
| frames[10000,22].cmd_x_m | 1.98 | 1.40667 (-29.0%) | 1.98 (+0.0%) |  |
| frames[10000,22].actual_x_m | 1.97447 | 1.39512 (-29.3%) | 1.97008 (-0.2%) |  |
| frames[10000,22].cube_x_m | 2.1745 | 1.59127 (-26.8%) | 2.17189 (-0.1%) |  |
| frames[10000,22].cube_speed_mps | 0.400057 | 0.400999 (+0.2%) | 0.631045 (+57.7%) |  |
| frames[10000,22].frame_mean_luminance | 156.097 | 139.112 (-10.9%) | 128.022 (-18.0%) |  |
| frames[10000,22].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,22].backoff_mm | 5.52843 | 11.545 (+108.8%) | 9.92409 (+79.5%) |  |
| frames[10000,23].i | 23 | 23 (+0.0%) | 23 (+0.0%) |  |
| frames[10000,23].t_s | 6.18333 | 3.7 (-40.2%) | 6.18333 (+0.0%) |  |
| frames[10000,23].cmd_x_m | 2 | 1.47333 (-26.3%) | 2 (+0.0%) |  |
| frames[10000,23].actual_x_m | 2 | 1.46179 (-26.9%) | 2 (+0.0%) |  |
| frames[10000,23].cube_x_m | 2.20583 | 1.6581 (-24.8%) | 2.2083 (+0.1%) |  |
| frames[10000,23].cube_speed_mps | 1.4433e-05 | 0.400999 (+2778245.4%) | -0.000419859 (-3009.0%) |  |
| frames[10000,23].frame_mean_luminance | 156.099 | 139.115 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,23].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,23].backoff_mm | 0.000357628 | 11.545 (+3228122.2%) | -0.00156076 (-536.4%) |  |
| frames[10000,24].i | 24 | 24 (+0.0%) | 24 (+0.0%) |  |
| frames[10000,24].t_s | 6.4 | 3.85 (-39.8%) | 6.4 (+0.0%) |  |
| frames[10000,24].cmd_x_m | 2 | 1.53333 (-23.3%) | 2 (+0.0%) |  |
| frames[10000,24].actual_x_m | 2 | 1.52179 (-23.9%) | 2 (+0.0%) |  |
| frames[10000,24].cube_x_m | 2.20583 | 1.71825 (-22.1%) | 2.20828 (+0.1%) |  |
| frames[10000,24].cube_speed_mps | 1.4453e-05 | 0.400999 (+2774411.5%) | -1.2264e-05 (-184.9%) |  |
| frames[10000,24].frame_mean_luminance | 156.099 | 139.098 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,24].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,24].backoff_mm | 0.000357628 | 11.545 (+3228122.7%) | -1.86212e-07 (-100.1%) |  |
| frames[10000,25].i | 25 | 25 (+0.0%) | 25 (+0.0%) |  |
| frames[10000,25].t_s | 6.63333 | 4.01667 (-39.4%) | 6.63333 (+0.0%) |  |
| frames[10000,25].cmd_x_m | 2 | 1.6 (-20.0%) | 2 (+0.0%) |  |
| frames[10000,25].actual_x_m | 2 | 1.58845 (-20.6%) | 2 (+0.0%) |  |
| frames[10000,25].cube_x_m | 2.20583 | 1.78509 (-19.1%) | 2.20828 (+0.1%) |  |
| frames[10000,25].cube_speed_mps | 1.44437e-05 | 0.400999 (+2776188.8%) | -2.8792e-07 (-102.0%) |  |
| frames[10000,25].frame_mean_luminance | 156.098 | 139.095 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,25].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,25].backoff_mm | 0.000357628 | 11.545 (+3228123.1%) | -6.21725e-12 (-100.0%) |  |
| frames[10000,26].i | 26 | 26 (+0.0%) | 26 (+0.0%) |  |
| frames[10000,26].t_s | 6.85 | 4.18333 (-38.9%) | 6.85 (+0.0%) |  |
| frames[10000,26].cmd_x_m | 2 | 1.66667 (-16.7%) | 2 (+0.0%) |  |
| frames[10000,26].actual_x_m | 2 | 1.65512 (-17.2%) | 2 (+0.0%) |  |
| frames[10000,26].cube_x_m | 2.20583 | 1.85192 (-16.0%) | 2.20828 (+0.1%) |  |
| frames[10000,26].cube_speed_mps | 1.44706e-05 | 0.400999 (+2771037.5%) | -8.84678e-09 (-100.1%) |  |
| frames[10000,26].frame_mean_luminance | 156.098 | 139.085 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,26].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,26].backoff_mm | 0.000357628 | 11.545 (+3228123.5%) | 0 (-100.0%) |  |
| frames[10000,27].i | 27 | 27 (+0.0%) | 27 (+0.0%) |  |
| frames[10000,27].t_s | 7.08333 | 4.33333 (-38.8%) | 7.08333 (+0.0%) |  |
| frames[10000,27].cmd_x_m | 2 | 1.72667 (-13.7%) | 2 (+0.0%) |  |
| frames[10000,27].actual_x_m | 2 | 1.71512 (-14.2%) | 2 (+0.0%) |  |
| frames[10000,27].cube_x_m | 2.20583 | 1.91207 (-13.3%) | 2.20828 (+0.1%) |  |
| frames[10000,27].cube_speed_mps | 1.44459e-05 | 0.400999 (+2775768.5%) | -2.07954e-10 (-100.0%) |  |
| frames[10000,27].frame_mean_luminance | 156.099 | 139.087 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,27].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,27].backoff_mm | 0.000357628 | 11.545 (+3228123.9%) | 0 (-100.0%) |  |
| frames[10000,28].i | 28 | 28 (+0.0%) | 28 (+0.0%) |  |
| frames[10000,28].t_s | 7.3 | 4.5 (-38.4%) | 7.3 (+0.0%) |  |
| frames[10000,28].cmd_x_m | 2 | 1.79333 (-10.3%) | 2 (+0.0%) |  |
| frames[10000,28].actual_x_m | 2 | 1.78179 (-10.9%) | 2 (+0.0%) |  |
| frames[10000,28].cube_x_m | 2.20583 | 1.9789 (-10.3%) | 2.20828 (+0.1%) |  |
| frames[10000,28].cube_speed_mps | 1.43713e-05 | 0.400999 (+2790182.2%) | -6.38984e-12 (-100.0%) |  |
| frames[10000,28].frame_mean_luminance | 156.098 | 139.071 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,28].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,28].backoff_mm | 0.000357628 | 11.545 (+3228124.2%) | 0 (-100.0%) |  |
| frames[10000,29].i | 29 | 29 (+0.0%) | 29 (+0.0%) |  |
| frames[10000,29].t_s | 7.53333 | 4.66667 (-38.1%) | 7.53333 (+0.0%) |  |
| frames[10000,29].cmd_x_m | 2 | 1.86 (-7.0%) | 2 (+0.0%) |  |
| frames[10000,29].actual_x_m | 2 | 1.84845 (-7.6%) | 2 (+0.0%) |  |
| frames[10000,29].cube_x_m | 2.20583 | 2.04574 (-7.3%) | 2.20828 (+0.1%) |  |
| frames[10000,29].cube_speed_mps | 1.49201e-05 | 0.400999 (+2687550.9%) | 4.34589e-10 (-100.0%) |  |
| frames[10000,29].frame_mean_luminance | 156.098 | 139.065 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,29].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,29].backoff_mm | 0.000357628 | 11.545 (+3228124.5%) | 0 (-100.0%) |  |
| frames[10000,30].i | 30 | 30 (+0.0%) | 30 (+0.0%) |  |
| frames[10000,30].t_s | 7.75 | 4.81667 (-37.8%) | 7.75 (+0.0%) |  |
| frames[10000,30].cmd_x_m | 2 | 1.92 (-4.0%) | 2 (+0.0%) |  |
| frames[10000,30].actual_x_m | 2 | 1.90845 (-4.6%) | 2 (+0.0%) |  |
| frames[10000,30].cube_x_m | 2.20583 | 2.10589 (-4.5%) | 2.20828 (+0.1%) |  |
| frames[10000,30].cube_speed_mps | 1.44664e-05 | 0.400999 (+2771831.0%) | 1.96719e-10 (-100.0%) |  |
| frames[10000,30].frame_mean_luminance | 156.098 | 139.061 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,30].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,30].backoff_mm | 0.000357628 | 11.545 (+3228124.8%) | 0 (-100.0%) |  |
| frames[10000,31].i | 31 | 31 (+0.0%) | 31 (+0.0%) |  |
| frames[10000,31].t_s | 7.98333 | 4.98333 (-37.6%) | 7.98333 (+0.0%) |  |
| frames[10000,31].cmd_x_m | 2 | 1.98667 (-0.7%) | 2 (+0.0%) |  |
| frames[10000,31].actual_x_m | 2 | 1.97512 (-1.2%) | 2 (+0.0%) |  |
| frames[10000,31].cube_x_m | 2.20583 | 2.17272 (-1.5%) | 2.20828 (+0.1%) |  |
| frames[10000,31].cube_speed_mps | 1.43366e-05 | 0.400999 (+2796924.6%) | 1.66581e-10 (-100.0%) |  |
| frames[10000,31].frame_mean_luminance | 156.097 | 139.057 (-10.9%) | 128.013 (-18.0%) |  |
| frames[10000,31].k | 10000 | 10000 (+0.0%) | 10000 (+0.0%) |  |
| frames[10000,31].backoff_mm | 0.000357628 | 11.545 (+3228125.1%) | 0 (-100.0%) |  |
| frames[1e+06,0].i | 0 | 0 (0.0%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,0].step | 60 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,0].t_s | 1 | 0.0166667 (-98.3%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,0].cmd_x_m | 0 | 0 (0.0%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,0].actual_x_m | 0 | 0 (0.0%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,0].back_off_mm | 0 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,0].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,0].cube_speed_mps | 7.41737e-06 | 0.000998365 (+13359.8%) | N/A | MuJoCo: unstable (raw 9.05797e-19) |
| frames[1e+06,0].frame_mean_pixel | 156.085 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,0].frame_mean_luminance | 156.123 | 150.494 (-3.6%) | N/A | MuJoCo: unstable (raw 128.597) |
| frames[1e+06,0].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,0].backoff_mm | 0 | 0 (0.0%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,1].i | 1 | 1 (+0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,1].step | 74 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,1].t_s | 1.23333 | 0.166667 (-86.5%) | N/A | MuJoCo: unstable (raw 1.23333) |
| frames[1e+06,1].cmd_x_m | 0.0933333 | 0.06 (-35.7%) | N/A | MuJoCo: unstable (raw 0.0933333) |
| frames[1e+06,1].actual_x_m | 0.0933327 | 0.0592 (-36.6%) | N/A | MuJoCo: unstable (raw -164.003) |
| frames[1e+06,1].back_off_mm | 0.000677605 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,1].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,1].cube_speed_mps | 7.68303e-06 | 0.000955243 (+12333.2%) | N/A | MuJoCo: unstable (raw -5.30417e-15) |
| frames[1e+06,1].frame_mean_pixel | 156.088 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,1].frame_mean_luminance | 156.127 | 150.358 (-3.7%) | N/A | MuJoCo: unstable (raw 128.824) |
| frames[1e+06,1].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,1].backoff_mm | 0.000677605 | 0.8 (+117962.8%) | N/A | MuJoCo: unstable (raw 164096) |
| frames[1e+06,2].i | 2 | 2 (+0.0%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,2].step | 87 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,2].t_s | 1.45 | 0.316667 (-78.2%) | N/A | MuJoCo: unstable (raw 1.45) |
| frames[1e+06,2].cmd_x_m | 0.18 | 0.12 (-33.3%) | N/A | MuJoCo: unstable (raw 0.18) |
| frames[1e+06,2].actual_x_m | 0.179999 | 0.1192 (-33.8%) | N/A | MuJoCo: unstable (raw -8.11959) |
| frames[1e+06,2].back_off_mm | 0.000648499 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,2].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,2].cube_speed_mps | 1.86993e-06 | 0.000872631 (+46566.6%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,2].frame_mean_pixel | 156.09 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,2].frame_mean_luminance | 156.129 | 150.357 (-3.7%) | N/A | MuJoCo: unstable (raw 128.825) |
| frames[1e+06,2].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,2].backoff_mm | 0.000648499 | 0.8 (+123261.9%) | N/A | MuJoCo: unstable (raw 8299.59) |
| frames[1e+06,3].i | 3 | 3 (+0.0%) | N/A | MuJoCo: unstable (raw 3) |
| frames[1e+06,3].step | 101 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,3].t_s | 1.68333 | 0.483333 (-71.3%) | N/A | MuJoCo: unstable (raw 1.68333) |
| frames[1e+06,3].cmd_x_m | 0.273333 | 0.186667 (-31.7%) | N/A | MuJoCo: unstable (raw 0.273333) |
| frames[1e+06,3].actual_x_m | 0.273333 | 0.185867 (-32.0%) | N/A | MuJoCo: unstable (raw -12.6968) |
| frames[1e+06,3].back_off_mm | 0.000677903 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,3].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,3].cube_speed_mps | 7.67259e-06 | 0.000789192 (+10185.9%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,3].frame_mean_pixel | 156.09 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,3].frame_mean_luminance | 156.128 | 150.357 (-3.7%) | N/A | MuJoCo: unstable (raw 128.825) |
| frames[1e+06,3].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,3].backoff_mm | 0.000677903 | 0.8 (+117910.9%) | N/A | MuJoCo: unstable (raw 12970.1) |
| frames[1e+06,4].i | 4 | 4 (+0.0%) | N/A | MuJoCo: unstable (raw 4) |
| frames[1e+06,4].step | 114 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,4].t_s | 1.9 | 0.65 (-65.8%) | N/A | MuJoCo: unstable (raw 1.9) |
| frames[1e+06,4].cmd_x_m | 0.36 | 0.253333 (-29.6%) | N/A | MuJoCo: unstable (raw 0.36) |
| frames[1e+06,4].actual_x_m | 0.359999 | 0.252533 (-29.9%) | N/A | MuJoCo: unstable (raw 2.85868) |
| frames[1e+06,4].back_off_mm | 0.000671148 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,4].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,4].cube_speed_mps | 1.44941e-05 | 0.000713731 (+4824.3%) | N/A | MuJoCo: unstable (raw -3.58886e-15) |
| frames[1e+06,4].frame_mean_pixel | 156.092 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,4].frame_mean_luminance | 156.131 | 150.358 (-3.7%) | N/A | MuJoCo: unstable (raw 128.217) |
| frames[1e+06,4].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,4].backoff_mm | 0.000671148 | 0.8 (+119098.7%) | N/A | MuJoCo: unstable (raw -2498.68) |
| frames[1e+06,5].i | 5 | 5 (+0.0%) | N/A | MuJoCo: unstable (raw 5) |
| frames[1e+06,5].step | 128 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,5].t_s | 2.13333 | 0.8 (-62.5%) | N/A | MuJoCo: unstable (raw 2.13333) |
| frames[1e+06,5].cmd_x_m | 0.453333 | 0.313333 (-30.9%) | N/A | MuJoCo: unstable (raw 0.453333) |
| frames[1e+06,5].actual_x_m | 0.453333 | 0.312533 (-31.1%) | N/A | MuJoCo: unstable (raw 3.61381) |
| frames[1e+06,5].back_off_mm | 0.000670751 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,5].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,5].cube_speed_mps | 2.84303e-06 | 0.000652006 (+22833.5%) | N/A | MuJoCo: unstable (raw -3.58886e-15) |
| frames[1e+06,5].frame_mean_pixel | 156.097 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,5].frame_mean_luminance | 156.135 | 148.965 (-4.6%) | N/A | MuJoCo: unstable (raw 128.277) |
| frames[1e+06,5].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,5].backoff_mm | 0.000670751 | 0.8 (+119169.4%) | N/A | MuJoCo: unstable (raw -3160.47) |
| frames[1e+06,6].i | 6 | 6 (+0.0%) | N/A | MuJoCo: unstable (raw 6) |
| frames[1e+06,6].step | 141 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,6].t_s | 2.35 | 0.966667 (-58.9%) | N/A | MuJoCo: unstable (raw 2.35) |
| frames[1e+06,6].cmd_x_m | 0.54 | 0.38 (-29.6%) | N/A | MuJoCo: unstable (raw 0.54) |
| frames[1e+06,6].actual_x_m | 0.539999 | 0.3792 (-29.8%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,6].back_off_mm | 0.000693798 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,6].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,6].cube_speed_mps | 7.31957e-06 | 0.000589662 (+7956.0%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,6].frame_mean_pixel | 156.097 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,6].frame_mean_luminance | 156.136 | 146.373 (-6.3%) | N/A | MuJoCo: unstable (raw 128.593) |
| frames[1e+06,6].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,6].backoff_mm | 0.000693798 | 0.8 (+115207.4%) | N/A | MuJoCo: unstable (raw 540) |
| frames[1e+06,7].i | 7 | 7 (+0.0%) | N/A | MuJoCo: unstable (raw 7) |
| frames[1e+06,7].step | 155 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,7].t_s | 2.58333 | 1.11667 (-56.8%) | N/A | MuJoCo: unstable (raw 2.58333) |
| frames[1e+06,7].cmd_x_m | 0.633333 | 0.44 (-30.5%) | N/A | MuJoCo: unstable (raw 0.633333) |
| frames[1e+06,7].actual_x_m | 0.633333 | 0.4392 (-30.7%) | N/A | MuJoCo: unstable (raw -30.3516) |
| frames[1e+06,7].back_off_mm | 0.000663598 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,7].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,7].cube_speed_mps | 2.74069e-06 | 0.000538667 (+19554.4%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,7].frame_mean_pixel | 156.096 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,7].frame_mean_luminance | 156.134 | 144.658 (-7.4%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,7].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,7].backoff_mm | 0.000663598 | 0.8 (+120454.9%) | N/A | MuJoCo: unstable (raw 30984.9) |
| frames[1e+06,8].i | 8 | 8 (+0.0%) | N/A | MuJoCo: unstable (raw 8) |
| frames[1e+06,8].step | 168 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,8].t_s | 2.8 | 1.28333 (-54.2%) | N/A | MuJoCo: unstable (raw 2.8) |
| frames[1e+06,8].cmd_x_m | 0.72 | 0.506667 (-29.6%) | N/A | MuJoCo: unstable (raw 0.72) |
| frames[1e+06,8].actual_x_m | 0.719999 | 0.505867 (-29.7%) | N/A | MuJoCo: unstable (raw 247.638) |
| frames[1e+06,8].back_off_mm | 0.000686646 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,8].cube_x_m | 1 | 1 (-0.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,8].cube_speed_mps | 7.69864e-06 | 0.00048716 (+6227.9%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,8].frame_mean_pixel | 156.087 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,8].frame_mean_luminance | 156.12 | 142.751 (-8.6%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,8].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,8].backoff_mm | 0.000686646 | 0.8 (+116408.5%) | N/A | MuJoCo: unstable (raw -246918) |
| frames[1e+06,9].i | 9 | 9 (+0.0%) | N/A | MuJoCo: unstable (raw 9) |
| frames[1e+06,9].step | 182 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,9].t_s | 3.03333 | 1.45 (-52.2%) | N/A | MuJoCo: unstable (raw 3.03333) |
| frames[1e+06,9].cmd_x_m | 0.813333 | 0.573333 (-29.5%) | N/A | MuJoCo: unstable (raw 0.813333) |
| frames[1e+06,9].actual_x_m | 0.813308 | 0.572533 (-29.6%) | N/A | MuJoCo: unstable (raw 13706.1) |
| frames[1e+06,9].back_off_mm | 0.0250944 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,9].cube_x_m | 1.01323 | 1 (-1.3%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,9].cube_speed_mps | 0.368158 | 0.000440579 (-99.9%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,9].frame_mean_pixel | 156.08 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,9].frame_mean_luminance | 156.105 | 140.831 (-9.8%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,9].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,9].backoff_mm | 0.0250944 | 0.8 (+3088.0%) | N/A | MuJoCo: unstable (raw -1.37053e+07) |
| frames[1e+06,10].i | 10 | 10 (+0.0%) | N/A | MuJoCo: unstable (raw 10) |
| frames[1e+06,10].step | 195 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,10].t_s | 3.25 | 1.6 (-50.8%) | N/A | MuJoCo: unstable (raw 3.25) |
| frames[1e+06,10].cmd_x_m | 0.9 | 0.633333 (-29.6%) | N/A | MuJoCo: unstable (raw 0.9) |
| frames[1e+06,10].actual_x_m | 0.900011 | 0.632533 (-29.7%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,10].back_off_mm | 0.0111818 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,10].cube_x_m | 1.10064 | 1 (-9.1%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,10].cube_speed_mps | 0.44369 | 0.000402477 (-99.9%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,10].frame_mean_pixel | 156.079 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,10].frame_mean_luminance | 156.103 | 139.108 (-10.9%) | N/A | MuJoCo: unstable (raw 128.586) |
| frames[1e+06,10].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,10].backoff_mm | 0.0111818 | 0.8 (+7054.5%) | N/A | MuJoCo: unstable (raw 900) |
| frames[1e+06,11].i | 11 | 11 (+0.0%) | N/A | MuJoCo: unstable (raw 11) |
| frames[1e+06,11].step | 209 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,11].t_s | 3.48333 | 1.76667 (-49.3%) | N/A | MuJoCo: unstable (raw 3.48333) |
| frames[1e+06,11].cmd_x_m | 0.993333 | 0.7 (-29.5%) | N/A | MuJoCo: unstable (raw 0.993333) |
| frames[1e+06,11].actual_x_m | 0.993347 | 0.6992 (-29.6%) | N/A | MuJoCo: unstable (raw -48.0064) |
| frames[1e+06,11].back_off_mm | 0.0140731 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,11].cube_x_m | 1.1942 | 1 (-16.3%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,11].cube_speed_mps | 0.459551 | 0.000363993 (-99.9%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,11].frame_mean_pixel | 156.079 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,11].frame_mean_luminance | 156.103 | 137.998 (-11.6%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,11].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,11].backoff_mm | 0.0140731 | 0.8 (+5584.6%) | N/A | MuJoCo: unstable (raw 48999.7) |
| frames[1e+06,12].i | 12 | 12 (+0.0%) | N/A | MuJoCo: unstable (raw 12) |
| frames[1e+06,12].step | 222 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,12].t_s | 3.7 | 1.93333 (-47.7%) | N/A | MuJoCo: unstable (raw 3.7) |
| frames[1e+06,12].cmd_x_m | 1.08 | 0.766667 (-29.0%) | N/A | MuJoCo: unstable (raw 1.08) |
| frames[1e+06,12].actual_x_m | 1.07997 | 0.765867 (-29.1%) | N/A | MuJoCo: unstable (raw 375.135) |
| frames[1e+06,12].back_off_mm | 0.0309515 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,12].cube_x_m | 1.27989 | 1 (-21.9%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,12].cube_speed_mps | 0.344119 | 0.000329188 (-99.9%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,12].frame_mean_pixel | 156.079 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,12].frame_mean_luminance | 156.102 | 138.598 (-11.2%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,12].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,12].backoff_mm | 0.0309515 | 0.8 (+2484.7%) | N/A | MuJoCo: unstable (raw -374055) |
| frames[1e+06,13].i | 13 | 13 (+0.0%) | N/A | MuJoCo: unstable (raw 13) |
| frames[1e+06,13].step | 236 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,13].t_s | 3.93333 | 2.08333 (-47.0%) | N/A | MuJoCo: unstable (raw 3.93333) |
| frames[1e+06,13].cmd_x_m | 1.17333 | 0.826667 (-29.5%) | N/A | MuJoCo: unstable (raw 1.17333) |
| frames[1e+06,13].actual_x_m | 1.1733 | 0.821978 (-29.9%) | N/A | MuJoCo: unstable (raw 20038.7) |
| frames[1e+06,13].back_off_mm | 0.0300868 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,13].cube_x_m | 1.37322 | 1.01616 (-26.0%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,13].cube_speed_mps | 0.343568 | 0.463854 (+35.0%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,13].frame_mean_pixel | 156.079 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,13].frame_mean_luminance | 156.101 | 139.718 (-10.5%) | N/A | MuJoCo: unstable (raw 128.812) |
| frames[1e+06,13].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,13].backoff_mm | 0.0300868 | 4.68867 (+15483.8%) | N/A | MuJoCo: unstable (raw -2.00375e+07) |
| frames[1e+06,14].i | 14 | 14 (+0.0%) | N/A | MuJoCo: unstable (raw 14) |
| frames[1e+06,14].step | 249 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,14].t_s | 4.15 | 2.25 (-45.8%) | N/A | MuJoCo: unstable (raw 4.15) |
| frames[1e+06,14].cmd_x_m | 1.26 | 0.893333 (-29.1%) | N/A | MuJoCo: unstable (raw 1.26) |
| frames[1e+06,14].actual_x_m | 1.26001 | 0.890964 (-29.3%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,14].back_off_mm | 0.013938 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,14].cube_x_m | 1.46087 | 1.08531 (-25.7%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,14].cube_speed_mps | 0.459863 | 0.405441 (-11.8%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,14].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,14].frame_mean_luminance | 156.103 | 139.933 (-10.4%) | N/A | MuJoCo: unstable (raw 128.586) |
| frames[1e+06,14].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,14].backoff_mm | 0.013938 | 2.3693 (+16898.9%) | N/A | MuJoCo: unstable (raw 1260) |
| frames[1e+06,15].i | 15 | 15 (+0.0%) | N/A | MuJoCo: unstable (raw 15) |
| frames[1e+06,15].step | 263 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,15].t_s | 4.38333 | 2.41667 (-44.9%) | N/A | MuJoCo: unstable (raw 4.38333) |
| frames[1e+06,15].cmd_x_m | 1.35333 | 0.96 (-29.1%) | N/A | MuJoCo: unstable (raw 1.35333) |
| frames[1e+06,15].actual_x_m | 1.35334 | 0.957646 (-29.2%) | N/A | MuJoCo: unstable (raw -65.6612) |
| frames[1e+06,15].back_off_mm | 0.011584 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,15].cube_x_m | 1.55394 | 1.15216 (-25.9%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,15].cube_speed_mps | 0.441675 | 0.401087 (-9.2%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,15].frame_mean_pixel | 156.08 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,15].frame_mean_luminance | 156.102 | 139.924 (-10.4%) | N/A | MuJoCo: unstable (raw 128.822) |
| frames[1e+06,15].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,15].backoff_mm | 0.011584 | 2.3541 (+20222.0%) | N/A | MuJoCo: unstable (raw 67014.6) |
| frames[1e+06,16].i | 16 | 16 (+0.0%) | N/A | MuJoCo: unstable (raw 16) |
| frames[1e+06,16].step | 276 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,16].t_s | 4.6 | 2.56667 (-44.2%) | N/A | MuJoCo: unstable (raw 4.6) |
| frames[1e+06,16].cmd_x_m | 1.44 | 1.02 (-29.2%) | N/A | MuJoCo: unstable (raw 1.44) |
| frames[1e+06,16].actual_x_m | 1.43997 | 1.01764 (-29.3%) | N/A | MuJoCo: unstable (raw 502.632) |
| frames[1e+06,16].back_off_mm | 0.0297451 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,16].cube_x_m | 1.63989 | 1.21231 (-26.1%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,16].cube_speed_mps | 0.346749 | 0.401001 (+15.6%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,16].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,16].frame_mean_luminance | 156.102 | 139.915 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,16].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,16].backoff_mm | 0.0297451 | 2.35583 (+7820.1%) | N/A | MuJoCo: unstable (raw -501192) |
| frames[1e+06,17].i | 17 | 17 (+0.0%) | N/A | MuJoCo: unstable (raw 17) |
| frames[1e+06,17].step | 290 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,17].t_s | 4.83333 | 2.73333 (-43.4%) | N/A | MuJoCo: unstable (raw 4.83333) |
| frames[1e+06,17].cmd_x_m | 1.53333 | 1.08667 (-29.1%) | N/A | MuJoCo: unstable (raw 1.53333) |
| frames[1e+06,17].actual_x_m | 1.5333 | 1.08431 (-29.3%) | N/A | MuJoCo: unstable (raw 26371.3) |
| frames[1e+06,17].back_off_mm | 0.0304302 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,17].cube_x_m | 1.73322 | 1.27914 (-26.2%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,17].cube_speed_mps | 0.345295 | 0.400999 (+16.1%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,17].frame_mean_pixel | 156.079 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,17].frame_mean_luminance | 156.101 | 139.905 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,17].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,17].backoff_mm | 0.0304302 | 2.35592 (+7642.1%) | N/A | MuJoCo: unstable (raw -2.63698e+07) |
| frames[1e+06,18].i | 18 | 18 (+0.0%) | N/A | MuJoCo: unstable (raw 18) |
| frames[1e+06,18].step | 303 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,18].t_s | 5.05 | 2.88333 (-42.9%) | N/A | MuJoCo: unstable (raw 5.05) |
| frames[1e+06,18].cmd_x_m | 1.62 | 1.14667 (-29.2%) | N/A | MuJoCo: unstable (raw 1.62) |
| frames[1e+06,18].actual_x_m | 1.62001 | 1.14431 (-29.4%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,18].back_off_mm | 0.0125217 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,18].cube_x_m | 1.82062 | 1.33929 (-26.4%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,18].cube_speed_mps | 0.442867 | 0.400999 (-9.5%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,18].frame_mean_pixel | 156.082 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,18].frame_mean_luminance | 156.103 | 139.895 (-10.4%) | N/A | MuJoCo: unstable (raw 128.597) |
| frames[1e+06,18].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,18].backoff_mm | 0.0125217 | 2.35593 (+18714.7%) | N/A | MuJoCo: unstable (raw 1620) |
| frames[1e+06,19].i | 19 | 19 (+0.0%) | N/A | MuJoCo: unstable (raw 19) |
| frames[1e+06,19].step | 317 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,19].t_s | 5.28333 | 3.05 (-42.3%) | N/A | MuJoCo: unstable (raw 5.28333) |
| frames[1e+06,19].cmd_x_m | 1.71333 | 1.21333 (-29.2%) | N/A | MuJoCo: unstable (raw 1.71333) |
| frames[1e+06,19].actual_x_m | 1.71335 | 1.21098 (-29.3%) | N/A | MuJoCo: unstable (raw -83.3161) |
| frames[1e+06,19].back_off_mm | 0.0138632 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,19].cube_x_m | 1.91425 | 1.40613 (-26.5%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,19].cube_speed_mps | 0.462318 | 0.400999 (-13.3%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,19].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,19].frame_mean_luminance | 156.103 | 139.892 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,19].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,19].backoff_mm | 0.0138632 | 2.35593 (+16894.1%) | N/A | MuJoCo: unstable (raw 85029.4) |
| frames[1e+06,20].i | 20 | 20 (+0.0%) | N/A | MuJoCo: unstable (raw 20) |
| frames[1e+06,20].step | 330 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,20].t_s | 5.5 | 3.21667 (-41.5%) | N/A | MuJoCo: unstable (raw 5.5) |
| frames[1e+06,20].cmd_x_m | 1.8 | 1.28 (-28.9%) | N/A | MuJoCo: unstable (raw 1.8) |
| frames[1e+06,20].actual_x_m | 1.79997 | 1.27764 (-29.0%) | N/A | MuJoCo: unstable (raw 630.129) |
| frames[1e+06,20].back_off_mm | 0.0300884 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,20].cube_x_m | 1.99988 | 1.47296 (-26.3%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,20].cube_speed_mps | 0.354076 | 0.400999 (+13.3%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,20].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,20].frame_mean_luminance | 156.101 | 139.889 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,20].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,20].backoff_mm | 0.0300884 | 2.35593 (+7730.0%) | N/A | MuJoCo: unstable (raw -628329) |
| frames[1e+06,21].i | 21 | 21 (+0.0%) | N/A | MuJoCo: unstable (raw 21) |
| frames[1e+06,21].step | 344 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,21].t_s | 5.73333 | 3.36667 (-41.3%) | N/A | MuJoCo: unstable (raw 5.73333) |
| frames[1e+06,21].cmd_x_m | 1.89333 | 1.34 (-29.2%) | N/A | MuJoCo: unstable (raw 1.89333) |
| frames[1e+06,21].actual_x_m | 1.8933 | 1.33764 (-29.3%) | N/A | MuJoCo: unstable (raw 32703.9) |
| frames[1e+06,21].back_off_mm | 0.0329192 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,21].cube_x_m | 2.09322 | 1.53311 (-26.8%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,21].cube_speed_mps | 0.354932 | 0.400999 (+13.0%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,21].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,21].frame_mean_luminance | 156.102 | 139.879 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,21].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,21].backoff_mm | 0.0329192 | 2.35593 (+7056.7%) | N/A | MuJoCo: unstable (raw -3.2702e+07) |
| frames[1e+06,22].i | 22 | 22 (+0.0%) | N/A | MuJoCo: unstable (raw 22) |
| frames[1e+06,22].step | 357 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,22].t_s | 5.95 | 3.53333 (-40.6%) | N/A | MuJoCo: unstable (raw 5.95) |
| frames[1e+06,22].cmd_x_m | 1.98 | 1.40667 (-29.0%) | N/A | MuJoCo: unstable (raw 1.98) |
| frames[1e+06,22].actual_x_m | 1.98001 | 1.40431 (-29.1%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,22].back_off_mm | 0.0146818 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,22].cube_x_m | 2.18079 | 1.59994 (-26.6%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,22].cube_speed_mps | 0.453609 | 0.400999 (-11.6%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,22].frame_mean_pixel | 156.082 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,22].frame_mean_luminance | 156.102 | 139.869 (-10.4%) | N/A | MuJoCo: unstable (raw 128.597) |
| frames[1e+06,22].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,22].backoff_mm | 0.0146818 | 2.35593 (+15946.6%) | N/A | MuJoCo: unstable (raw 1980) |
| frames[1e+06,23].i | 23 | 23 (+0.0%) | N/A | MuJoCo: unstable (raw 23) |
| frames[1e+06,23].step | 371 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,23].t_s | 6.18333 | 3.7 (-40.2%) | N/A | MuJoCo: unstable (raw 6.18333) |
| frames[1e+06,23].cmd_x_m | 2 | 1.47333 (-26.3%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,23].actual_x_m | 2 | 1.47098 (-26.5%) | N/A | MuJoCo: unstable (raw -98.0823) |
| frames[1e+06,23].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,23].cube_x_m | 2.20002 | 1.66678 (-24.2%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,23].cube_speed_mps | 1.59702e-05 | 0.400999 (+2510826.9%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,23].frame_mean_pixel | 156.082 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,23].frame_mean_luminance | 156.102 | 139.861 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,23].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,23].backoff_mm | 0.000238419 | 2.35593 (+988049.7%) | N/A | MuJoCo: unstable (raw 100082) |
| frames[1e+06,24].i | 24 | 24 (+0.0%) | N/A | MuJoCo: unstable (raw 24) |
| frames[1e+06,24].step | 384 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,24].t_s | 6.4 | 3.85 (-39.8%) | N/A | MuJoCo: unstable (raw 6.4) |
| frames[1e+06,24].cmd_x_m | 2 | 1.53333 (-23.3%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,24].actual_x_m | 2 | 1.53098 (-23.5%) | N/A | MuJoCo: unstable (raw 708.317) |
| frames[1e+06,24].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,24].cube_x_m | 2.20002 | 1.72693 (-21.5%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,24].cube_speed_mps | 1.45698e-05 | 0.400999 (+2752154.4%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,24].frame_mean_pixel | 156.08 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,24].frame_mean_luminance | 156.101 | 139.856 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,24].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,24].backoff_mm | 0.000238419 | 2.35593 (+988050.0%) | N/A | MuJoCo: unstable (raw -706317) |
| frames[1e+06,25].i | 25 | 25 (+0.0%) | N/A | MuJoCo: unstable (raw 25) |
| frames[1e+06,25].step | 398 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,25].t_s | 6.63333 | 4.01667 (-39.4%) | N/A | MuJoCo: unstable (raw 6.63333) |
| frames[1e+06,25].cmd_x_m | 2 | 1.6 (-20.0%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,25].actual_x_m | 2 | 1.59764 (-20.1%) | N/A | MuJoCo: unstable (raw 35181.1) |
| frames[1e+06,25].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,25].cube_x_m | 2.20002 | 1.79376 (-18.5%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,25].cube_speed_mps | 2.87087e-05 | 0.400999 (+1396684.6%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,25].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,25].frame_mean_luminance | 156.101 | 139.846 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,25].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,25].backoff_mm | 0.000238419 | 2.35593 (+988050.3%) | N/A | MuJoCo: unstable (raw -3.51791e+07) |
| frames[1e+06,26].i | 26 | 26 (+0.0%) | N/A | MuJoCo: unstable (raw 26) |
| frames[1e+06,26].step | 411 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,26].t_s | 6.85 | 4.18333 (-38.9%) | N/A | MuJoCo: unstable (raw 6.85) |
| frames[1e+06,26].cmd_x_m | 2 | 1.66667 (-16.7%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,26].actual_x_m | 2 | 1.66431 (-16.8%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,26].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,26].cube_x_m | 2.20002 | 1.86059 (-15.4%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,26].cube_speed_mps | 1.44164e-05 | 0.400999 (+2781439.8%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,26].frame_mean_pixel | 156.081 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,26].frame_mean_luminance | 156.102 | 139.84 (-10.4%) | N/A | MuJoCo: unstable (raw 128.597) |
| frames[1e+06,26].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,26].backoff_mm | 0.000238419 | 2.35593 (+988050.6%) | N/A | MuJoCo: unstable (raw 2000) |
| frames[1e+06,27].i | 27 | 27 (+0.0%) | N/A | MuJoCo: unstable (raw 27) |
| frames[1e+06,27].step | 425 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,27].t_s | 7.08333 | 4.33333 (-38.8%) | N/A | MuJoCo: unstable (raw 7.08333) |
| frames[1e+06,27].cmd_x_m | 2 | 1.72667 (-13.7%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,27].actual_x_m | 2 | 1.72431 (-13.8%) | N/A | MuJoCo: unstable (raw -98.0823) |
| frames[1e+06,27].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,27].cube_x_m | 2.20002 | 1.92074 (-12.7%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,27].cube_speed_mps | 2.86669e-05 | 0.400999 (+1398721.1%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,27].frame_mean_pixel | 156.082 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,27].frame_mean_luminance | 156.102 | 139.84 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,27].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,27].backoff_mm | 0.000238419 | 2.35594 (+988050.8%) | N/A | MuJoCo: unstable (raw 100082) |
| frames[1e+06,28].i | 28 | 28 (+0.0%) | N/A | MuJoCo: unstable (raw 28) |
| frames[1e+06,28].step | 438 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,28].t_s | 7.3 | 4.5 (-38.4%) | N/A | MuJoCo: unstable (raw 7.3) |
| frames[1e+06,28].cmd_x_m | 2 | 1.79333 (-10.3%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,28].actual_x_m | 2 | 1.79098 (-10.5%) | N/A | MuJoCo: unstable (raw 708.317) |
| frames[1e+06,28].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,28].cube_x_m | 2.20002 | 1.98757 (-9.7%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,28].cube_speed_mps | 2.86974e-05 | 0.400999 (+1397235.3%) | N/A | MuJoCo: unstable (raw -8.02246e-15) |
| frames[1e+06,28].frame_mean_pixel | 156.083 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,28].frame_mean_luminance | 156.103 | 139.825 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,28].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,28].backoff_mm | 0.000238419 | 2.35594 (+988051.1%) | N/A | MuJoCo: unstable (raw -706317) |
| frames[1e+06,29].i | 29 | 29 (+0.0%) | N/A | MuJoCo: unstable (raw 29) |
| frames[1e+06,29].step | 452 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,29].t_s | 7.53333 | 4.66667 (-38.1%) | N/A | MuJoCo: unstable (raw 7.53333) |
| frames[1e+06,29].cmd_x_m | 2 | 1.86 (-7.0%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,29].actual_x_m | 2 | 1.85764 (-7.1%) | N/A | MuJoCo: unstable (raw 35181.1) |
| frames[1e+06,29].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,29].cube_x_m | 2.20002 | 2.05441 (-6.6%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,29].cube_speed_mps | 2.868e-05 | 0.400999 (+1398083.8%) | N/A | MuJoCo: unstable (raw -2.3404e-15) |
| frames[1e+06,29].frame_mean_pixel | 156.083 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,29].frame_mean_luminance | 156.102 | 139.823 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,29].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,29].backoff_mm | 0.000238419 | 2.35594 (+988051.3%) | N/A | MuJoCo: unstable (raw -3.51791e+07) |
| frames[1e+06,30].i | 30 | 30 (+0.0%) | N/A | MuJoCo: unstable (raw 30) |
| frames[1e+06,30].step | 465 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,30].t_s | 7.75 | 4.81667 (-37.8%) | N/A | MuJoCo: unstable (raw 7.75) |
| frames[1e+06,30].cmd_x_m | 2 | 1.92 (-4.0%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,30].actual_x_m | 2 | 1.91764 (-4.1%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,30].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,30].cube_x_m | 2.20002 | 2.11456 (-3.9%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,30].cube_speed_mps | 2.86669e-05 | 0.400999 (+1398721.1%) | N/A | MuJoCo: unstable (raw 0) |
| frames[1e+06,30].frame_mean_pixel | 156.082 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,30].frame_mean_luminance | 156.102 | 139.814 (-10.4%) | N/A | MuJoCo: unstable (raw 128.597) |
| frames[1e+06,30].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,30].backoff_mm | 0.000238419 | 2.35594 (+988051.4%) | N/A | MuJoCo: unstable (raw 2000) |
| frames[1e+06,31].i | 31 | 31 (+0.0%) | N/A | MuJoCo: unstable (raw 31) |
| frames[1e+06,31].step | 479 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,31].t_s | 7.98333 | 4.98333 (-37.6%) | N/A | MuJoCo: unstable (raw 7.98333) |
| frames[1e+06,31].cmd_x_m | 2 | 1.98667 (-0.7%) | N/A | MuJoCo: unstable (raw 2) |
| frames[1e+06,31].actual_x_m | 2 | 1.98431 (-0.8%) | N/A | MuJoCo: unstable (raw -98.0823) |
| frames[1e+06,31].back_off_mm | 0.000238419 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,31].cube_x_m | 2.20002 | 2.18139 (-0.8%) | N/A | MuJoCo: unstable (raw 1) |
| frames[1e+06,31].cube_speed_mps | 2.8767e-05 | 0.400999 (+1393856.8%) | N/A | MuJoCo: unstable (raw -1.165e-14) |
| frames[1e+06,31].frame_mean_pixel | 156.08 | N/A | N/A | MuJoCo: unstable |
| frames[1e+06,31].frame_mean_luminance | 156.101 | 139.814 (-10.4%) | N/A | MuJoCo: unstable (raw 128.823) |
| frames[1e+06,31].k | 1e+06 | 1e+06 (+0.0%) | N/A | MuJoCo: unstable (raw 1e+06) |
| frames[1e+06,31].backoff_mm | 0.000238419 | 2.35594 (+988051.6%) | N/A | MuJoCo: unstable (raw 100082) |
| — | — | — | — | MuJoCo: unstable evidence at frames[1e+06,0], frames[1e+06,10], frames[1e+06,11], frames[1e+06,12], frames[1e+06,13], frames[1e+06,14], frames[1e+06,15], frames[1e+06,16], frames[1e+06,17], frames[1e+06,18], frames[1e+06,19], frames[1e+06,1], frames[1e+06,20], frames[1e+06,21], frames[1e+06,22], frames[1e+06,23], frames[1e+06,24], frames[1e+06,25], frames[1e+06,26], frames[1e+06,27], frames[1e+06,28], frames[1e+06,29], frames[1e+06,2], frames[1e+06,30], frames[1e+06,31], frames[1e+06,3], frames[1e+06,4], frames[1e+06,5], frames[1e+06,6], frames[1e+06,7], frames[1e+06,8], frames[1e+06,9] |

Uses the historical camera and the 32 Isaac physics sample indices per gain.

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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/209.json)

[209-frame.png](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/artifacts/209-frame.png)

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
| track_ang_max_deg | Isaac 0.01 / Gazebo 0.0001 / MuJoCo 0.0001 | 3.41509e-06 (-100.0%) ✔ | 3.56058e-09 (-100.0%) ✔ | 4.51792e-07 (-99.5%) ✔ |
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

[Gazebo measurements](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/7445df795bc7bf0cfe443a78babb172cacab7d63/test/results/94.json)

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

| Item | Isaac law | Gazebo law | MuJoCo law | Behavioral agreement with Isaac |
|---|---|---|---|---|
| P0 | N/A | PASS | PASS | N/A (no Isaac velocity-semantics record) |
| A-212 | FAIL | PASS | PASS | partial — Isaac high-gain undershoot and damping dependence. Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k. |
| A-227 | PASS | PASS | PASS | agrees — common measured behavior |
| A-216 | PASS | PASS | PASS | partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step. |
| A-219 | FAIL | PASS | PASS | partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate. |
| A-189 | PASS | PASS | PASS | agrees — common measured behavior |
| B-215 | PASS | PASS | PASS | agrees — common measured behavior |
| B-218 | PASS | PASS | PASS | partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. Isaac orientation is unavailable. |
| B-220 | PASS | PASS | PASS | Gazebo differs — Isaac and MuJoCo push by pose teleport. Gazebo static-model teleport imparts negligible displacement. |
| C-221 | PASS | PASS | PASS | partial — jointed carriage agrees. Isaac tree and spring controls are unavailable. |
| C-229 | PASS | PASS | PASS | partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained. |
| D1 | FAIL | PASS | PASS | partial — all push the cube. Isaac low-gain following lag differs and its trace lacks steady contact-only back-off. |
| D2 | FAIL | PASS | PASS | differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain. |
| D1-viz | PASS | PASS | PASS | partial — moving plate and command marker agree visually. Isaac pixel-gap evidence is unavailable. |
| #209 | PASS | PASS | PASS | agrees — common measured behavior |
| #94 | PASS | PASS | PASS | agrees — common measured behavior |
