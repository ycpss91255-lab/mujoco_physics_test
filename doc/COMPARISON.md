# Round-one physics comparison

- MuJoCo 3.12.0 · a2f691277f0d8585555bf97f51f393f35595cb7e · mujoco:parity-r1-679669 (sha256:c537ec4bc1c32bcf4fee6e0dbd4aa637552398194a1bca09e89c06a28852756d)
- Isaac Sim 6.2.0 · 30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f · pinned benchmark records
- MuJoCo run date 2026-12-08 · Linux x86-64, AMD Ryzen 9 5950X

A percentage is the deviation from a scalar prediction. Δ from band is the distance outside the acceptance interval.
Checks with engine-specific gains or lanes appear on separate rows.

## P0 — Velocity semantics

Payload travel = plate travel − v²/(2μg). Teleport travel < 5%.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| payload_travel_mu_0.2_v_0.5 | 0.93629 | — | 0.935587 (-0.1%) ✔ |
| payload_travel_mu_0.2_v_1.8 | 2.77431 | — | 2.77333 (-0.0%) ✔ |
| payload_travel_mu_0.5_v_0.5 | 0.974516 | — | 0.974319 (-0.0%) ✔ |
| payload_travel_mu_0.5_v_1.8 | 3.26972 | — | 3.27029 (+0.0%) ✔ |
| teleport_mu_0.2_v_0.5 | 0.05 | — | 2.6944e-06 (-100.0%) ✔ |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0.0253755 (-49.2%) ✔ |
| teleport_mu_0.5_v_0.5 | 0.05 | — | 2.0197e-05 (-100.0%) ✔ |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0.0214787 (-57.0%) ✔ |
| **Law pass** | | **N/A** | **PASS** |

A mocap plate gives zero solver velocity.

[MuJoCo measurements](../test/results/P0.json)

## A-212 — Single-joint sag

Droop = mg/k within 2%. Log-log slope −1 ± 0.02. Damping spread ≤ 1%.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| droop_5000 | 19.62 | 19.4323 (-1.0%) ✔ | 19.62 (-0.0%) ✔ |
| drift_5000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_10000 | 9.81 | 9.63019 (-1.8%) ✔ | 9.81 (-0.0%) ✔ |
| drift_10000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_100000 | 0.981 | 0.856447 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (-0.0%) ✔ |
| drift_100000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_500000 | 0.1962 | 0.117528 (-40.1%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.1962 (-0.0%) ✔ |
| drift_500000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| droop_1000000 | 0.0981 | 0.0378668 (-61.4%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.0981 (-0.0%) ✔ |
| drift_1000000 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| slope | [-1.02, -0.98] | -1.15592 (Δ from band -0.136) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | -1 (Δ from band +0) ✔ |
| damping_independence | 0.000981 | 0.071615 (+7200.2%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 1.16573e-12 (-100.0%) ✔ |
| **Law pass** | | **FAIL** | **PASS** |

The explicit proportional drive reproduces mg/k under each damping factor.

Isaac artifact (implicit drive, dt = 1/60). High stiffness and damping-control droop deviate from static equilibrium.

[Isaac measurements](../test/isaac_ref/A-212-sag.json) · [MuJoCo measurements](../test/results/A-212.json)

## A-227 — Serial sag and coupling

Joint sag = supported weight/k within 5%. Held joints deviate and recover.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| accumulation_ratio | 1 | 1.02288 (+2.3%) ✔ | 1 (-0.0%) ✔ |
| moved_joint_shortfall | 29.43 | 30.3712 (+3.2%) ✔ | 29.43 (-0.0%) ✔ |
| sag_joint_0 | 29.43 | 30.3505 (+3.1%) ✔ | 29.43 (+0.0%) ✔ |
| drift_joint_0 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| sag_joint_1 | 19.62 | 20.0469 (+2.2%) ✔ | 19.62 (+0.0%) ✔ |
| drift_joint_1 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| sag_joint_2 | 9.81 | 9.80922 (-0.0%) ✔ | 9.81 (-0.0%) ✔ |
| drift_joint_2 | [0, 0.001] | 0 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| transient_joint_1 | 1 | 45.2321 (+4423.2%) ✔ | 44.2175 (+4321.8%) ✔ |
| residual_joint_1 | 0.05 | 0.00225008 (-95.5%) ✔ | 8.32667e-14 (-100.0%) ✔ |
| transient_joint_2 | 1 | 29.0982 (+2809.8%) ✔ | 29.1318 (+2813.2%) ✔ |
| residual_joint_2 | 0.05 | 0.00190921 (-96.2%) ✔ | 8.84709e-14 (-100.0%) ✔ |
| **Law pass** | | **PASS** | **PASS** |

Transient peaks are resolved at 1 ms and can differ from Isaac's 1/60 s values.


[Isaac measurements](../test/isaac_ref/A-227-multijoint.json) · [MuJoCo measurements](../test/results/A-227.json)

## A-216 — Trajectory tracking

RMS within 10% of the zero-order-hold ODE reference. Decade slopes −0.5 ± 0.1.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| steady_state_28647.88975654116 | 1e-06 | 5.36442e-07 (-46.4%) ✔ | — |
| steady_state_286478.89756541164 | 1e-06 | 2.08616e-07 (-79.1%) ✔ | — |
| steady_state_2864788.9756541164 | 1e-06 | 1.19209e-07 (-88.1%) ✔ | — |
| rms_decreases | true | [22.9285, 3.57155, 0.0750305] ✔ | [31.0101, 9.79801, 3.02818] ✔ |
| repeat_rms_spread_mrad | 1e-12 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| repeat_ss_spread_mrad | 1e-12 | 0 (-100.0%) ✔ | 0 (-100.0%) ✔ |
| ode_and_scaling | — | N/A (Isaac uses overdamping and dt = 1/60 s) | — |
| steady_state_500 | 1e-06 | — | 1.9984e-15 (-100.0%) ✔ |
| steady_state_5000 | 1e-06 | — | 1.66533e-15 (-100.0%) ✔ |
| steady_state_50000 | 1e-06 | — | 0 (-100.0%) ✔ |
| ode_rms_500 | 31.0637 | — | 31.0101 (-0.2%) ✔ |
| ode_rms_5000 | 9.85308 | — | 9.79801 (-0.6%) ✔ |
| ode_rms_50000 | 3.08359 | — | 3.02818 (-1.8%) ✔ |
| slope_0 | [-0.6, -0.4] | — | -0.500365 (Δ from band +0) ✔ |
| slope_1 | [-0.6, -0.4] | — | -0.509956 (Δ from band +0) ✔ |
| **Law pass** | | **PASS** | **PASS** |

Isaac's overdamped, coarse-step tracking slope is a discretization regime.

Discretization regime. Coarse steps and overdamping preclude the primary ODE and scaling checks.

[Isaac measurements](../test/isaac_ref/A-216-tracking.json) · [MuJoCo measurements](../test/results/A-216.json)

## A-219 — Drive limits

Hold at mg/k or stall under the force cap. Position overshoot ≤ 2 mm.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| held_0 | true | true ✔ | true ✔ |
| hold_droop_0 | 0.981 | 0.856489 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (-0.0%) ✔ |
| drive_force_0 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ |
| held_1 | true | true ✔ | true ✔ |
| hold_droop_1 | 0.981 | 0.856489 (-12.7%) ✘ · [Isaac artifact (implicit drive, dt = 1/60)](experiments/REPRODUCE.md#isaac-reference-artifacts) | 0.981 (-0.0%) ✔ |
| drive_force_1 | 98.1 | N/A (Isaac measured the joint reaction) | 98.1 (+0.0%) ✔ |
| lower_limit | [-2.005, -1.995] | -2 (Δ from band +0) ✔ | -2.00021 (Δ from band +0) ✔ |
| drive_force_2 | 49.05 | N/A (Isaac measured the joint reaction) | 49.05 (-0.0%) ✔ |
| settled_limit | [0.498, 0.502] | 0.501322 (Δ from band +0) ✔ | 0.500006 (Δ from band +0) ✔ |
| peak_limit | [0, 2] | 1.32859 (Δ from band +0) ✔ | 0.283849 (Δ from band +0) ✔ |
| low_velocity_limit | [0, 0.315] | 0.326721 (Δ from band +0.0117) ✘ | — |
| high_velocity_limit | 3.15 | 69.0622 (+2092.4%) ✔ | — |
| iteration_independence | Isaac [0, 0.5] / MuJoCo [0, 0.01962] | 0.0980794 (Δ from band +0) ✔ | 0 (Δ from band +0) ✔ |
| velocity_limit | — | — | N/A (MuJoCo has no joint velocity limit) |
| **Law pass** | | **FAIL** | **PASS** |

MuJoCo position constraints are soft. A tuned lane and a default lane are reported.
MuJoCo has no native joint velocity limit.

Isaac artifact (implicit drive, dt = 1/60). Held droop undershoots. Reaction-force read-back includes constraint force.

[Isaac measurements](../test/isaac_ref/A-219-limits.json) · [MuJoCo measurements](../test/results/A-219.json)

## A-189 — Angular gain units

SI storage ratio = 1 ± 10⁻⁶. Effective gain = load/deflection within 1%.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| stored_K_hinge_800 | 800 | 800 (+0.0%) ✔ | 800 (+0.0%) ✔ |
| stored_D_hinge_800 | 40 | 40 (-0.0%) ✔ | 40 (+0.0%) ✔ |
| stored_K_hinge_800_runtime | 800 | 800 (+0.0%) ✔ | — |
| stored_D_hinge_800_runtime | 40 | 40 (-0.0%) ✔ | — |
| stored_K_hinge_180 | 180 | 180 (+0.0%) ✔ | 180 (+0.0%) ✔ |
| stored_D_hinge_180 | 90 | 90 (+0.0%) ✔ | 90 (+0.0%) ✔ |
| stored_K_hinge_180_runtime | 180 | 180 (+0.0%) ✔ | — |
| stored_D_hinge_180_runtime | 90 | 90 (+0.0%) ✔ | — |
| stored_K_slide_800 | 800 | 800 (+0.0%) ✔ | 800 (+0.0%) ✔ |
| effective_gain | — | N/A (Isaac benchmark was stage-only) | — |
| bias_K_hinge_800 | 800 | — | 800 (+0.0%) ✔ |
| bias_K_hinge_180 | 180 | — | 180 (+0.0%) ✔ |
| stored_D_slide_800 | 40 | — | 40 (+0.0%) ✔ |
| bias_K_slide_800 | 800 | — | 800 (+0.0%) ✔ |
| stored_K_slide_180 | 180 | — | 180 (+0.0%) ✔ |
| stored_D_slide_180 | 90 | — | 90 (+0.0%) ✔ |
| bias_K_slide_180 | 180 | — | 180 (+0.0%) ✔ |
| range_0 | [-3.14159, -3.14159] | — | -3.14159 (Δ from band +0) ✔ |
| range_1 | [3.14159, 3.14159] | — | 3.14159 (Δ from band +0) ✔ |
| effective_gain_0 | 800 | — | 800 (+0.0%) ✔ |
| effective_gain_1 | 180 | — | 180 (+0.0%) ✔ |
| effective_gain_2 | 800 | — | 800 (-0.0%) ✔ |
| effective_gain_3 | 180 | — | 180 (+0.0%) ✔ |
| **Law pass** | | **PASS** | **PASS** |

Angular gains stay per radian when MJCF joint limits are authored in degrees.


[Isaac measurements](../test/isaac_ref/A-189-gain.json) · [MuJoCo measurements](../test/results/A-189.json)

## B-215 — L2 pose tracking

Position error < 1 μm and angle error < 0.0001° with contact.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| teleport_leaf_pose | [1e-06, 0.0001, 0] | [6.10103e-08, 4.51775e-06, 16] ✔ | — |
| teleport_leaf_finite | true | true ✔ | — |
| teleport_internal_pose | [1e-06, 0.0001, 0] | [1.27689e-07, 4.51775e-06, 18] ✔ | — |
| teleport_internal_finite | true | true ✔ | — |
| teleport_base_pose | [1e-06, 0.0001, 0] | [2.40394e-07, 4.51775e-06, 40] ✔ | — |
| teleport_base_finite | true | true ✔ | — |
| teleport_odd_pose | [1e-06, 0.0001, 0] | [4.61006e-07, 4.51775e-06, 25] ✔ | — |
| teleport_odd_finite | true | true ✔ | — |
| velocity_leaf_link_pose | [1e-06, 0.0001, 0] | — | [6.91102e-07, 7.8187e-08, 5959] ✔ |
| velocity_leaf_link_finite | true | — | true ✔ |
| velocity_internal_link_pose | [1e-06, 0.0001, 0] | — | [6.91102e-07, 6.32954e-08, 5979] ✔ |
| velocity_internal_link_finite | true | — | true ✔ |
| velocity_base_link_pose | [1e-06, 0.0001, 0] | — | [6.91102e-07, 5.8222e-09, 5959] ✔ |
| velocity_base_link_finite | true | — | true ✔ |
| velocity_odd_shape_pose | [1e-06, 0.0001, 0] | — | [6.91102e-07, 1.96102e-08, 5957] ✔ |
| velocity_odd_shape_finite | true | — | true ✔ |
| teleport_leaf_link_pose | [1e-06, 0.0001, 0] | — | [0, 0, 190] ✔ |
| teleport_leaf_link_finite | true | — | true ✔ |
| teleport_internal_link_pose | [1e-06, 0.0001, 0] | — | [0, 0, 265] ✔ |
| teleport_internal_link_finite | true | — | true ✔ |
| teleport_base_link_pose | [1e-06, 0.0001, 0] | — | [0, 0, 557] ✔ |
| teleport_base_link_finite | true | — | true ✔ |
| teleport_odd_shape_pose | [1e-06, 0.0001, 0] | — | [0, 0, 298] ✔ |
| teleport_odd_shape_finite | true | — | true ✔ |
| **Law pass** | | **PASS** | **PASS** |

Frictional transport depends on solver velocity and geometry.


[Isaac measurements](../test/isaac_ref/B-215-hold.json) · [MuJoCo measurements](../test/results/B-215.json)

## B-218 — L2 carry-speed limit

vcrit = √(2μgL), L = 1.1 m. Slip = v²/(2μg) within 10%.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| critical_speed_mu_0.2 | 2.07759 | [1.8, 2.4] (-13.4%, +15.5%) ✔ | [1.86984, 1.97372] (-10.0%, -5.0%) ✔ |
| critical_speed_mu_0.5 | 3.28497 | [3, 3.6] (-8.7%, +9.6%) ✔ | [3, 3.12072] (-8.7%, -5.0%) ✔ |
| critical_speed_mu_1.0 | 4.64564 | [3.6, 4.5] (-22.5%, -3.1%) ✔ | [3.9488, 4.18108] (-15.0%, -10.0%) ✔ |
| slip_mu_0.2_v_0.6 | 0.0917431 | 0.0873197 (-4.8%) ✔ | 0.0930706 (+1.4%) ✔ |
| slip_mu_0.2_v_1.2 | 0.366972 | 0.360951 (-1.6%) ✔ | 0.37169 (+1.3%) ✔ |
| slip_mu_0.2_v_1.8 | 0.825688 | 0.823989 (-0.2%) ✔ | 0.838931 (+1.6%) ✔ |
| slip_mu_0.5_v_1.2 | 0.146789 | 0.137606 (-6.3%) ✔ | 0.147343 (+0.4%) ✔ |
| slip_mu_0.5_v_1.8 | 0.330275 | 0.317621 (-3.8%) ✔ | 0.332292 (+0.6%) ✔ |
| slip_mu_0.5_v_2.4 | 0.587156 | 0.572354 (-2.5%) ✔ | 0.5914 (+0.7%) ✔ |
| slip_mu_0.5_v_3 | 0.917431 | 0.902436 (-1.6%) ✔ | 0.925902 (+0.9%) ✔ |
| slip_mu_1.0_v_1.2 | 0.0733945 | 0.0622012 (-15.3%) ✘ | 0.0724248 (-1.3%) ✔ |
| slip_mu_1.0_v_1.8 | 0.165138 | 0.146915 (-11.0%) ✘ | 0.161947 (-1.9%) ✔ |
| slip_mu_1.0_v_2.4 | 0.293578 | 0.265154 (-9.7%) ✔ | 0.284595 (-3.1%) ✔ |
| slip_mu_1.0_v_3 | 0.458716 | 0.411918 (-10.2%) ✘ | 0.434442 (-5.3%) ✔ |
| slip_mu_1.0_v_3.6 | 0.66055 | 0.579356 (-12.3%) ✘ | 0.604281 (-8.5%) ✔ |
| friction_monotonic | true | true ✔ | true ✔ |
| teleport_control | — | N/A (Isaac result contains no teleport lane) | — |
| slip_mu_0.2_v_1.7659555 | 0.79475 | — | 0.80766 (+1.6%) ✔ |
| slip_mu_0.2_v_1.8698353 | 0.891 | — | 0.907033 (+1.8%) ✔ |
| slip_mu_0.5_v_2.7922209 | 0.79475 | — | 0.801678 (+0.9%) ✔ |
| slip_mu_0.5_v_2.9564692 | 0.891 | — | 0.899063 (+0.9%) ✔ |
| slip_mu_1.0_v_3.9487967 | 0.79475 | — | 0.721437 (-9.2%) ✔ |
| teleport_mu_0.2_v_0.6 | 0.05 | — | 0.00322718 (-93.5%) ✔ |
| teleport_mu_0.2_v_1.8 | 0.05 | — | 0.000398276 (-99.2%) ✔ |
| teleport_mu_0.5_v_0.6 | 0.05 | — | 0.00577422 (-88.5%) ✔ |
| teleport_mu_0.5_v_1.8 | 0.05 | — | 0.00269507 (-94.6%) ✔ |
| teleport_mu_1.0_v_0.6 | 0.05 | — | 0.0122375 (-75.5%) ✔ |
| teleport_mu_1.0_v_1.8 | 0.05 | — | 0.00276528 (-94.5%) ✔ |
| **Law pass** | | **FAIL** | **PASS** |

The pyramidal contact cone and contact softness can perturb slip near the edge.

The high-friction lag deviates from Coulomb slip. The pinned run contains no teleport control.

[Isaac measurements](../test/isaac_ref/B-218-carry.json) · [MuJoCo measurements](../test/results/B-218.json)

Default-impedance control at μ = 1 and 3.949 m/s gave 0.87835 m slip (+10.52%).

[Carry demo](../test/results/artifacts/B-218.mp4)

## B-220 — L2 push

Plate tracking < 1 μm. Cube displacement 1.20 ± 0.02 m at 0.36–0.48 m/s.

| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |
|---|---|---|---|
| teleport_plate_error | 1e-06 | 6.0006e-08 (-94.0%) ✔ | 0 (-100.0%) ✔ |
| teleport_contact_frames | 0 | 182 (Δ 182) ✔ | 3034 (Δ 3.03e+03) ✔ |
| teleport_cube_height | [0.145, 0.155] | 0.150001 (Δ from band +0) ✔ | 0.149983 (Δ from band +0) ✔ |
| teleport_displacement | [1.18, 1.22] | 1.19333 (Δ from band +0) ✔ | — |
| teleport_peak_speed | [0.36, 0.48] | 0.40008 (Δ from band +0) ✔ | — |
| velocity_plate_error | 1e-06 | — | 4.51844e-10 (-100.0%) ✔ |
| velocity_contact_frames | 0 | — | 1509 (Δ 1.51e+03) ✔ |
| velocity_cube_height | [0.145, 0.155] | — | 0.149983 (Δ from band +0) ✔ |
| velocity_displacement | [1.18, 1.22] | — | 1.21833 (Δ from band +0) ✔ |
| velocity_peak_speed | [0.36, 0.48] | — | 0.45155 (Δ from band +0) ✔ |
| plate_fixed_axes | 0 | — | 0 (Δ 0) ✔ |
| **Law pass** | | **PASS** | **PASS** |

The mocap lane moves the cube by penetration recovery.


[Isaac measurements](../test/isaac_ref/B-220-push.json) · [MuJoCo measurements](../test/results/B-220.json)

## Roll-up

| Item | Isaac 6.2.0 | MuJoCo 3.12 | Behavioral agreement |
|---|---|---|---|
| P0 | N/A | PASS | Only the MuJoCo velocity-semantics probe was run. |
| A-212 | FAIL | PASS | Isaac droop and damping control deviate at high gain. |
| A-227 | PASS | PASS | Both engines satisfy their applicable checks. |
| A-216 | PASS | PASS | Both engines satisfy their applicable checks. |
| A-219 | FAIL | PASS | Isaac held droop and low velocity limit deviate. |
| A-189 | PASS | PASS | Both engines satisfy their applicable checks. |
| B-215 | PASS | PASS | Both engines satisfy their applicable checks. |
| B-218 | FAIL | PASS | High-friction slip deviates from the Coulomb prediction. |
| B-220 | PASS | PASS | Both engines satisfy their applicable checks. |
