# Simulator differences

## Evidence revisions

- Isaac `30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f`
- Gazebo `0e60b50c5f3069e461a5481d7ab65af372b36667`
- MuJoCo `3bb3b2360645a34744800297b6d9762818f9b862`

Law verdicts apply to each engine's recorded test. Agreement describes behavior across engines. Max − min is the absolute cross-engine spread for reported numeric observations in the row's units. `missing` marks an absent matching case. N/A marks an ungraded check. A dash marks an unavailable observation, prediction, or numeric spread.

## Updated experiment coverage

These pinned results supersede earlier inventory entries for the same fixtures.

| Experiment | Isaac | Gazebo | MuJoCo |
|---|---|---|---|
| A-212 sag | [Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-sweep.json) settled values only. Compare final sag. Isaac data pending (paused) for traces | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-212.json) final values and per-step traces | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-212.json) sag time series |
| URDF mesh, 17 × 13 probes | [Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-urdf-mesh-collision.json) forces convexHull, 0/221 open | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/urdf-mesh-collision.json) preserves triangles, 72/221 | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/103.json) compares the 60-triangle import hull and raw mesh |
| Sag across import and streaming modes | [Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l0-urdf.json) 0.791 mm, 0.190 mm below mg/k | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/sag-import-modes.json) URDF and native, streaming on/off, 0.981 mm = mg/k | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/sag-livestream-import.json) URDF and MJCF, headless and mjviz, 0.981 mm, drift 5.6 × 10⁻¹⁴ mm |
| OpenBase fixed twist | Staged openbase.usda has only base_link. Wheel settings are inert. Wheeled cases use URDF conversion | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/openbase-fixed-twist.json) 1.50000003 m, 30 nm from rounding the 1/60 s step | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-fixed-twist.json) fixed twist |
| TB3 line / three-lap square error (mm), damping 1, ten substeps per 60 Hz command | PhysX 25.6 / 334, Newton 14.0 / 168 | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/132.json) DART 1.323 / 3.305, Bullet Featherstone 1.802 / 8.431. 144 bit-identical reruns | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/131.json) 6.56 / 39.6–40.0 across three solvers, bit-identical repeats |
| TB3 wheel shape, 5 rad/s for 10 s, ideal 1.65 m | Newton cylinder > sphere > hull. PhysX cylinder stationary | Pending PR #129 (#126) | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/106.json) hull 1.6434–1.6436 > cylinder 1.6422–1.6429 > sphere 1.6384–1.6388 m, 3–13 mm farther than Newton |
| Cartpole, Newton USD, 0.2 rad initial angle | [Peak hinge travel](https://github.com/ycpss91255-lab/isaac/blob/fff882b15874bc5fa41138c903a11177aba5101d/doc/test/reference-physics.json) PhysX 1.7744 rad at 600 steps, Newton 5.5215 at 1000. Cart travel and energy — Isaac data pending (paused) | [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/cartpole-engine-pair.json) DART and Bullet Featherstone | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/105.json) engine comparison |
| Franka effort PD | Isaac data pending (paused) for matched sweep | No pinned counterpart | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/139-franka-effort-pd.json) 36/180 diverge with zero armature and passive damping (BADQACC near 0.25 s). Passive damping 1.0 keeps all 6000 steps finite |
| OpenBase wheel speed | [Script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/velocity_test.py) only. Isaac data pending (paused) | No pinned wheel readback | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/150.json) damping 57295.78 destabilizes QACC. Fixed base uses 1000, grounded 0.02 |
| Jetbot 240 Hz | [Original ROS error](https://github.com/ycpss91255-lab/isaac/issues/419) −1.16 rad/s. Raw trace — Isaac data pending (paused) | No pinned counterpart | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/137.json) does not reproduce the offset. Period 14.07–14.24 s against 2π√(J/Ki) = 14.06 s |
| CPU batch, 24 cases, no renderer | [Franka diverges on both engines](https://github.com/ycpss91255-lab/isaac/issues/449). Matched timings — Isaac data pending (paused) | No pinned counterpart | [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/162.json) solo 92.8 s, packed 62.8 s, parallel 32.5 s. Jetbot compile cold/hot 3.9/0.6 s. Shared-model Jetbot effort and Franka divergence disappears without contact |

### Model A ordering

Model A (94, converted fixture). Gazebo is not deterministic in this scene. DART registers collision shapes in an order that depends on skeleton memory addresses. This changes ODE pair order and the coupled contact solve. On Gazebo Sim 8.16.0 with one glibc arena, 30 blocking runs gave 14 full trajectories and 30 CLI runs gave 8. Pinning all 11 skeletons by name gave one identical trace in 24/24 processes (12 blocking, 12 CLI). Reverse name order gave a different trace in 24/24. With the same diagnostic and no sorting, blocking and CLI gave 4 and 5 traces in 10 processes each. The drop_b cube ended 7.86 mm below its predicted rest height despite meeting the settling speed limit. Compare final drop heights because the archived starting samples differ. [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/570c8ce4728b1b5961a5cc0c8102c3a64fbfa76a/test/results/issue-83/94-local.json) ordering diagnostic. Isaac data pending (paused) for matched starting samples.

### Pocket height and fork contact

[Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-decomp-pocket.json) records 0.7500/0.4625/0.4625 m. [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/decomp-pocket.json) matches the slot-entry decisions with the same geometry and V-HACD parameters.

| Height relative to 450 mm design (mm) | Isaac | MuJoCo hull top | Tilt | Penetration | Residual | Gap to Isaac |
|---|---:|---:|---:|---:|---:|---:|
| 8 hulls | +12.5 | +6.74 | −1.90 | −0.34 | ≈0 | −7.99 |
| 64 hulls | +12.5 | +6.70 | −2.81 | −0.46 | −0.20 | −9.28 |

The [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/decomp-rest-gap.json) breakdown leaves Isaac’s +12.5 mm unexplained. Using Isaac’s three separate boxes also gives a 306.784 mm hull top, weakening the input-mesh hypothesis. Isaac hull geometry and pose — Isaac data pending (paused).

In Gazebo Sim 8.16.0 at 60 Hz, both caps end 35.783 mm below design and 48.283 mm below Isaac. The hull adds 8.036 mm and tilt adds 0.508 mm. Remaining impact penetration contributes −44.344 mm and the residual is +0.017 mm. Both probes still rise at 1.165 mm/s at 3.5 s. At 1 ms both finish 8.035 mm above design, 4.465 mm below Isaac. Isaac data pending (paused) for the individual terms. [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/05bfbb6ce2a883aebcad2abf9bec226c10a537ad/test/results/convex-pocket.json) at 60 Hz and [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/05bfbb6ce2a883aebcad2abf9bec226c10a537ad/test/results/convex-pocket-fine.json) at 1 ms.

Real pallet insertion uses the [Isaac settings](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_real_pallet_insertion.py) without tuning (64 hulls, resolution 500000, zero error, shrinkWrap, synchronous, drop rank < 3). At −0.15 m, [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/pallet-insertion.json) reaches 0.524 m and [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/pallet-insertion.json) 0.5243 m on the V-HACD lane. [Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-pallet-insertion.json) reaches 2.6284 m, consistent with free travel of 2.628333 m and Gazebo’s raw mesh control of 2.628 m. The fork may have missed hull contact in Isaac. Per-step confirmation — Isaac data pending (paused). At +0.15 m all reach about 2.628 m. At zero offset MuJoCo reaches 0.0076 m versus Isaac 0.0050 m.

### D1 and result metadata

[Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-D1-l25-push.json) includes the 6.0.1 noFF run. The [Isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D1-l25-push.json) FF maximum control-following lag matches the noFF prediction to three decimal places only at 1 and 10 MN/m. At 10 kN/m it is 3.887 mm against 8.0 mm. At 100 kN/m it is 2.398 mm against 2.530 mm, while overall back-off reaches 2.526 mm. Neither archive isolates steady contact back-off. Isaac data pending (paused).

All three columns use inclusive ±15% of predicted back-off (μmg + bv)/k at every stiffness, including 10⁷ N/m. Multiplying displacement error by k gives force error, so a fixed displacement floor would allow a larger force discrepancy at higher stiffness. [MuJoCo](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/D1.json) exceeds the prediction by 21.85% at 10⁷ without FF. Plate friction increases floor drag. Servo force 6.092 N balances drag plus damping 6.091 N. Disabling tangential contact (condim=1) reduces the error to 0.10%.

Gazebo #135 keeps ROS domain, partition, image, host, GPU and renderer in top-level `run_env`, excluded from comparison and separate from parameters and measurements, including the TB3 sweep. MuJoCo #175 also separates run metadata.

## Roll-up

| Item | Isaac | Gazebo | MuJoCo | Behavioral agreement |
|---|---|---|---|---|
| P0 | N/A | PASS | PASS | Isaac data pending (paused) — Gazebo and MuJoCo agree on velocity-bearing travel and the teleport bound. |
| A-212 | FAIL | PASS | PASS | partial — Isaac high-gain undershoot and damping dependence. Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k. |
| A-227 | PASS | PASS | PASS | agrees — common measured behavior |
| A-216 | PASS | PASS | PASS | partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step. |
| A-219 | FAIL | PASS | PASS | partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate. |
| A-189 | PASS | PASS | PASS | agrees — common measured behavior |
| B-215 | PASS | PASS | PASS | agrees — common measured behavior |
| B-218 | PASS | PASS | PASS | partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. B-218 pitch: Isaac data pending (paused) because the pinned carry trace omits payload orientation. |
| B-220 | PASS | PASS | PASS | partial — velocity-bearing push meets the law. Static pose-only Bullet Featherstone at 1 ms agrees with Isaac and MuJoCo. DART and the 60 Hz Bullet trials differ. Hypothesis: timestep-dependent solver and contact handling. |
| C-221 | PASS | PASS | PASS | partial — jointed carriage agrees. Isaac data pending (paused) for tree and spring controls. |
| C-229 | PASS | PASS | PASS | partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained. |
| D1 | FAIL | PASS | FAIL | partial — all push the cube and Isaac’s maximum lag exceeds the feed-forward bound at every gain. MuJoCo fails the ±15% contact band at 10⁷ N/m in both lanes. Steady contact back-off — Isaac data pending (paused). |
| D2 | FAIL | PASS | PASS | differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain. |
| D1-viz | FAIL | PASS | PASS | partial — moving plate and command marker agree visually. Isaac data pending (paused) for pixel gaps. |
| #209 | PASS | PASS | PASS | agrees — common measured behavior |
| #94 | PASS | PASS | PASS | agrees — common measured behavior |
| C-221-artic | ERROR | N/A (informational) | PASS | differs — Isaac 6.2.0 reports a backend kinematic-target error before measuring the seam. Gazebo's impulse lane follows at 1.0 in an informational lane without a law verdict. MuJoCo's articulated weld follows with finite seam give and rigid internal links. |
| A-212-load | PASS (droop only) | PASS | PASS | agrees — measured droop meets the 2% law in all three engines. Isaac records nominal payload weight only, while the ports measure contact force. |
| planar-drive | N/A | PASS | PASS | Isaac data pending (paused) — Isaac supplies a straight-command implementation, but the pinned evidence supplies no time-stamped poses or timed endpoint. Gazebo integrates the exact planar increment and the MuJoCo arc uses discrete increments (hypothesis for the observed endpoint gap). |
| planar-cmd-vel | N/A | PASS | PASS | Isaac data pending (paused) — Isaac has no timed ROS tracking trace in the pinned evidence. Gazebo and MuJoCo pass their own ROS bounds. Gazebo measures vertical drift and MuJoCo measures linear and angular velocity errors. |

## Additional Isaac experiment coverage

Statuses describe the pinned physics repositories. Recorded means archived output exists. Script only and Scene only identify source without archived output. Partial identifies related evidence. Fixed twist bypasses ROS and wheel drives. The ROS traces use primitive chassis. Neither measures velocity_test wheel speeds.

| Item | Isaac | Gazebo | MuJoCo |
|---|---|---|---|
| verify_collision_import | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-collision-import.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_collision_import.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/analytic-collision-import.json) | [Recorded](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/urdf-collision-import.json) |
| verify_decomp_pocket | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-decomp-pocket.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_decomp_pocket.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/05bfbb6ce2a883aebcad2abf9bec226c10a537ad/test/results/convex-pocket.json) | [Recorded](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/decomp-pocket.json) |
| verify_import_fidelity | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-import-fidelity.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_import_fidelity.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/urdf-inertial-fidelity.json) | [Recorded](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/urdf-import-fidelity.json) |
| verify_pallet_entry_map | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.pallet-entry-map.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_pallet_entry_map.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/pallet-entry-map.json) | missing |
| verify_real_asset_collision | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-asset-collision.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_real_asset_collision.py) | [Partial · collider inventory](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/vendor-collision-inventory.json) | missing |
| verify_real_pallet_insertion | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-pallet-insertion.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_real_pallet_insertion.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/pallet-insertion.json) | [Recorded](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/pallet-insertion.json) |
| verify_urdf_mesh_collision_path | [Recorded](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-urdf-mesh-collision.json) · [script](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_urdf_mesh_collision_path.py) | [Recorded](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/urdf-mesh-collision.json) | missing |
| velocity_test | [Script only](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/velocity_test.py) | missing | [Recorded · modified damping](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/150.json) |
| cmd_vel_planar_move | [Script only](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_move.py) | [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/openbase-fixed-twist.json) · [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/planar-cmd-vel.json) | [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/planar-cmd-vel.json) · [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-fixed-twist.json) · [Partial · OpenBase ROS](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-ros-planar.json) |
| cmd_vel_planar_standalone | [Script only](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone.py) | [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/openbase-fixed-twist.json) · [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/planar-cmd-vel.json) | [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/planar-cmd-vel.json) · [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-fixed-twist.json) · [Partial · OpenBase ROS](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-ros-planar.json) |
| cmd_vel_planar_standalone_l2 | [Script only](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone_l2.py) | [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/openbase-fixed-twist.json) · [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/planar-cmd-vel.json) | [Partial · primitive chassis ROS tracking](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/planar-cmd-vel.json) · [Partial · OpenBase fixed twist](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-fixed-twist.json) · [Partial · OpenBase ROS](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/openbase-ros-planar.json) |
| warehouse_pushback | [Scene only](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/scene/warehouse_pushback.yaml) | missing | missing |

## P0 · Velocity semantics

Travel = plate travel − v²/(2μg), within 10%. Teleport travel < 5%.

**Agreement** Isaac data pending (paused) — Gazebo and MuJoCo agree on velocity-bearing travel and the teleport bound.

Isaac has no standalone P0 recording. Gazebo uses the same free-link pose and velocity overwrite as B-215, B-218, and B-220.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| payload_travel_mu_0.2_v_0.5 | 0.9362895 · rel 0.1 | missing | 0.9365394 ✓ | 0.9355871 ✓ | 0.000952279 |
| payload_travel_mu_0.2_v_1.8 | 2.774312 · rel 0.1 | missing | 2.775212 ✓ | 2.773329 ✓ | 0.001883051 |
| payload_travel_mu_0.5_v_0.5 | 0.9745158 · rel 0.1 | missing | 0.9747657 ✓ | 0.9743191 ✓ | 0.0004465298 |
| payload_travel_mu_0.5_v_1.8 | 3.269725 · rel 0.1 | missing | 3.270625 ✓ | 3.270293 ✓ | 0.0003317238 |
| teleport_mu_0.2_v_0.5 | 0.05 · strict upper bound | missing | 0 ✓ | 2.694401e-06 ✓ | 2.694401e-06 |
| teleport_mu_0.2_v_1.8 | 0.05 · strict upper bound | missing | 0.008357338 ✓ | 0.02537554 ✓ | 0.0170182 |
| teleport_mu_0.5_v_0.5 | 0.05 · strict upper bound | missing | 0 ✓ | 2.019701e-05 ✓ | 2.019701e-05 |
| teleport_mu_0.5_v_1.8 | 0.05 · strict upper bound | missing | 0.01030475 ✓ | 0.02147867 ✓ | 0.01117392 |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/P0.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/P0.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/P0.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/P0.md)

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

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-212-sag.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-212.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/A-212.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-212.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/A-212.md)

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

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-227-multijoint.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-227.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/A-227.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-227.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/A-227.md)

## A-216 · Trajectory tracking

Sine RMS matches the linear ODE within 10%, with decade slope −0.5 ±0.1.

**Agreement** partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step.

Isaac's damping ratio is 7.57 at dt = 1/60 s. Its slope describes the discretization regime.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| steady_state_28647.88975654116 | 1e-06 · strict upper bound | 5.364418e-07 ✓ | missing | missing | — |
| steady_state_286478.89756541164 | 1e-06 · strict upper bound | 2.086163e-07 ✓ | missing | missing | — |
| steady_state_2864788.9756541164 | 1e-06 · strict upper bound | 1.192093e-07 ✓ | missing | missing | — |
| rms_decreases | True · strictly decreasing | [22.92845, 3.571548, 0.07503053] ✓ | [31.00767, 9.797464, 3.028036] ✓ | [31.0101, 9.798006, 3.028183] ✓ | — |
| repeat_rms_spread_mrad | 1e-12 · strict upper bound | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| repeat_ss_spread_mrad | 1e-12 · strict upper bound | 0 ✓ | 0 ✓ | 0 ✓ | 0 |
| ode_and_scaling | None · Isaac uses overdamping and dt = 1/60 s | — N/A | missing | missing | — |
| steady_state_500 | 1e-06 · strict upper bound | missing | 3.275158e-15 ✓ | 1.998401e-15 ✓ | 1.276756e-15 |
| steady_state_5000 | 1e-06 · strict upper bound | missing | 1.110223e-15 ✓ | 1.665335e-15 ✓ | 5.551115e-16 |
| steady_state_50000 | 1e-06 · strict upper bound | missing | 3.885781e-16 ✓ | 0 ✓ | 3.885781e-16 |
| ode_rms_500 | 31.06375 · rel 0.1 | missing | 31.00767 ✓ | 31.0101 ✓ | 0.00243377 |
| ode_rms_5000 | 9.853084 · rel 0.1 | missing | 9.797464 ✓ | 9.798006 ✓ | 0.0005426385 |
| ode_rms_50000 | 3.08359 · rel 0.1 | missing | 3.028036 ✓ | 3.028183 ✓ | 0.0001475337 |
| slope · K=500 to 5000 | [-0.6, -0.4] · inclusive interval | missing | -0.5003554 ✓ | -0.5003655 ✓ | 1.003313e-05 |
| slope · K=5000 to 50000 | [-0.6, -0.4] · inclusive interval | missing | -0.5099527 ✓ | -0.5099556 ✓ | 2.893568e-06 |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-216-tracking.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-216.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/A-216.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-216.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/A-216.md)

## A-219 · Drive limits

Drive force = min(mg, Fmax) within 1%. Position settles and peaks within 2 mm of the upper limit.

**Agreement** partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate.

Isaac deviates on hold droop. PhysX drive behavior is a hypothesis. Its reported force includes the limit reaction.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| held · cap=1e+06 N | True · must hold | True ✓ | True ✓ | True ✓ | — |
| hold_droop · cap=1e+06 N | 0.981 · rel 0.02 | 0.8564889 ✗ | 0.981 ✓ | 0.981 ✓ | 0.1245111 |
| drive_force · cap=1e+06 N | Isaac None · Isaac measured the joint reaction<br>Gazebo 98.1 · rel 0.01<br>MuJoCo 98.1 · rel 0.01 | — N/A | 98.1 ✓ | 98.1 ✓ | 0 |
| held · cap=117.72 N | True · must hold | True ✓ | True ✓ | True ✓ | — |
| hold_droop · cap=117.72 N | 0.981 · rel 0.02 | 0.8564889 ✗ | 0.981 ✓ | 0.981 ✓ | 0.1245111 |
| drive_force · cap=117.72 N | Isaac None · Isaac measured the joint reaction<br>Gazebo 98.1 · rel 0.01<br>MuJoCo 98.1 · rel 0.01 | — N/A | 98.1 ✓ | 98.1 ✓ | 0 |
| lower_limit | [-2.005, -1.995] · inclusive interval | -1.999998 ✓ | -2 ✓ | -2.000207 ✓ | 0.0002091421 |
| drive_force · cap=49.05 N | Isaac None · Isaac measured the joint reaction<br>Gazebo 49.05 · rel 0.01<br>MuJoCo 49.05 · rel 0.01 | — N/A | 49.05 ✓ | 49.05 ✓ | 4.476419e-13 |
| settled_limit | [0.498, 0.502] · inclusive interval | 0.5013219 ✓ | 0.5 ✓ | 0.5000061 ✓ | 0.001321912 |
| peak_limit | [0, 2] · inclusive interval | 1.328588 ✓ | 6.194689e-08 ✓ | 0.2838488 ✓ | 1.328587 |
| low_velocity_limit | [0, 0.315] · inclusive interval | 0.3267208 ✗ | 0.3 ✓ | missing | 0.02672076 |
| high_velocity_limit | 3.15 · strict lower bound | 69.06216 ✓ | 76.28431 ✓ | missing | 7.222148 |
| iteration_independence | Isaac [0, 0.5] · inclusive interval<br>Gazebo None · DART Dantzig is a direct solver<br>MuJoCo [0, 0.01962] · inclusive interval | 0.09807944 ✓ | — N/A | 0 ✓ | 0.09807944 |
| effort_source · cap=1e+06 N | True · required | missing | True ✓ | True ✓ | — |
| effort_source · cap=117.72 N | True · required | missing | True ✓ | True ✓ | — |
| effort_source · cap=49.05 N | True · required | missing | True ✓ | True ✓ | — |
| velocity_limit | None · MuJoCo has no joint velocity limit | missing | missing | — N/A | — |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-219-limits.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-219.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/A-219.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-219.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/A-219.md)

## A-189 · Gain units

SI read-back equals config within 10⁻⁶ relative. Load / deflection equals stiffness within 1%.

**Agreement** agrees — common measured behavior

Isaac stores angular gains per degree. The table shows SI values after one conversion. The Isaac benchmark was stage-only.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| stored_K · revolute, K=800 · import | 800 · rel 0.0001 | 800 ✓ | missing | missing | — |
| stored_D · revolute, K=800 · import | 40 · rel 0.0001 | 40 ✓ | missing | missing | — |
| stored_K · revolute, K=800 | Isaac 800 · rel 0.0001<br>Gazebo 800 · rel 1e-06<br>MuJoCo 800 · rel 1e-06 | 800 ✓ | 800 ✓ | 800 ✓ | 4.04819e-06 |
| stored_D · revolute, K=800 | Isaac 40 · rel 0.0001<br>Gazebo 40 · rel 1e-06<br>MuJoCo 40 · rel 1e-06 | 40 ✓ | 40 ✓ | 40 ✓ | 1.163628e-06 |
| stored_K · revolute, K=180 · import | 180 · rel 0.0001 | 180 ✓ | missing | missing | — |
| stored_D · revolute, K=180 · import | 90 · rel 0.0001 | 90 ✓ | missing | missing | — |
| stored_K · revolute, K=180 | Isaac 180 · rel 0.0001<br>Gazebo 180 · rel 1e-06<br>MuJoCo 180 · rel 1e-06 | 180 ✓ | 180 ✓ | 180 ✓ | 5.008956e-06 |
| stored_D · revolute, K=180 | Isaac 90 · rel 0.0001<br>Gazebo 90 · rel 1e-06<br>MuJoCo 90 · rel 1e-06 | 90 ✓ | 90 ✓ | 90 ✓ | 2.504478e-06 |
| stored_K · prismatic, K=800 | Isaac 800 · rel 0.0001<br>Gazebo 800 · rel 1e-06<br>MuJoCo 800 · rel 1e-06 | 800 ✓ | 800 ✓ | 800 ✓ | 0 |
| effective_gain | None · Isaac benchmark was stage-only | — N/A | missing | missing | — |
| stored_D · prismatic, K=800 | 40 · rel 1e-06 | missing | 40 ✓ | 40 ✓ | 0 |
| stored_K · prismatic, K=180 | 180 · rel 1e-06 | missing | 180 ✓ | 180 ✓ | 0 |
| stored_D · prismatic, K=180 | 90 · rel 1e-06 | missing | 90 ✓ | 90 ✓ | 0 |
| effective_gain · revolute, K=800 | 800 · rel 0.01 | missing | 800 ✓ | 800 ✓ | 1.136868e-13 |
| effective_gain · revolute, K=180 | 180 · rel 0.01 | missing | 180 ✓ | 180 ✓ | 3.620962e-07 |
| effective_gain · prismatic, K=800 | 800 · rel 0.01 | missing | 800 ✓ | 800 ✓ | 1.705303e-12 |
| effective_gain · prismatic, K=180 | 180 · rel 0.01 | missing | 180 ✓ | 180 ✓ | 2.432585e-07 |
| bias_K · revolute, K=800 | 800 · rel 1e-06 | missing | missing | 800 ✓ | — |
| bias_K · revolute, K=180 | 180 · rel 1e-06 | missing | missing | 180 ✓ | — |
| bias_K · prismatic, K=800 | 800 · rel 1e-06 | missing | missing | 800 ✓ | — |
| bias_K · prismatic, K=180 | 180 · rel 1e-06 | missing | missing | 180 ✓ | — |
| range · lower bound | [-3.141593, -3.141593] · inclusive interval | missing | missing | -3.141593 ✓ | — |
| range · upper bound | [3.141593, 3.141593] · inclusive interval | missing | missing | 3.141593 ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-189-gain.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-189.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/A-189.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-189.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/A-189.md)

## B-215 · L2 pose tracking

Position <10⁻⁶ m, angle <10⁻⁴°, with contact on all shapes.

**Agreement** agrees — common measured behavior

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| teleport_leaf_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [6.101031e-08, 4.517745e-06, 16] ✓ | missing | missing | — |
| teleport_leaf_finite | True · finite | True ✓ | missing | missing | — |
| teleport_internal_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [1.276894e-07, 4.517745e-06, 18] ✓ | missing | missing | — |
| teleport_internal_finite | True · finite | True ✓ | missing | missing | — |
| teleport_base_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [2.403942e-07, 4.517745e-06, 40] ✓ | missing | missing | — |
| teleport_base_finite | True · finite | True ✓ | missing | missing | — |
| teleport_odd_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | [4.610062e-07, 4.517745e-06, 25] ✓ | missing | missing | — |
| teleport_odd_finite | True · finite | True ✓ | missing | missing | — |
| velocity_leaf_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.408809e-10, 5.169769e-09, 5999] ✓ | [3.63486e-11, 7.81869e-08, 5959] ✓ | — |
| velocity_leaf_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| velocity_internal_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.40881e-10, 5.169767e-09, 5999] ✓ | [3.646921e-11, 6.329519e-08, 5979] ✓ | — |
| velocity_internal_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| velocity_base_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.408804e-10, 7.499909e-09, 5999] ✓ | [3.665831e-11, 5.822187e-09, 5959] ✓ | — |
| velocity_base_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| velocity_odd_shape_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.342608e-10, 9.326744e-09, 6000] ✓ | [3.701638e-11, 1.961018e-08, 5957] ✓ | — |
| velocity_odd_shape_finite | True · finite | missing | True ✓ | True ✓ | — |
| teleport_leaf_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.831027e-15, 9.174122e-14, 195] ✓ | [0, 0, 190] ✓ | — |
| teleport_leaf_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| teleport_internal_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [1.986027e-15, 9.174122e-14, 277] ✓ | [0, 0, 265] ✓ | — |
| teleport_internal_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| teleport_base_link_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [2.701289e-15, 9.174122e-14, 559] ✓ | [0, 0, 557] ✓ | — |
| teleport_base_link_finite | True · finite | missing | True ✓ | True ✓ | — |
| teleport_odd_shape_pose | [1e-06, 0.0001, 0] · position and angle strictly below bounds, contact frames > 0 | missing | [5.402578e-15, 9.174122e-14, 299] ✓ | [0, 0, 298] ✓ | — |
| teleport_odd_shape_finite | True · finite | missing | True ✓ | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-215-hold.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/B-215.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/B-215.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/B-215.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/B-215.md)

## B-218 · L2 carry speed

Sliding: critical speed = √(2μgL), lag = v²/(2μg), with L = 1.1 m. At μ ≥ w/h classify sliding versus tipping.

**Agreement** partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. B-218 pitch: Isaac data pending (paused) because the pinned carry trace omits payload orientation.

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
| teleport_control | None · Isaac result contains no teleport lane | — N/A | missing | missing | — |
| bracket_width_mu_0.2 | 0.1038797 · at most 5% of critical speed | missing | 0.05193987 ✓ | 0.05193987 ✓ | 0 |
| slip_mu_0.2_v_1.7659555 | 0.79475 · rel 0.1 | missing | 0.793867 ✓ | 0.8076598 ✓ | 0.01379281 |
| slip_mu_0.2_v_1.8178954 | 0.8421875 · rel 0.1 | missing | 0.8412787 ✓ | 0.8552879 ✓ | 0.01400918 |
| slip_mu_0.2_v_1.8698353 | 0.891 · rel 0.1 | missing | 0.890065 ✓ | 0.9067582 ✓ | 0.01669321 |
| slip_mu_0.2_v_1.9217752 | 0.9411875 · rel 0.1 | missing | 0.9402267 ✓ | 0.9570161 ✓ | 0.01678938 |
| slip_mu_0.2_v_1.973715 | 0.99275 · rel 0.1 | missing | 0.9878448 ✓ | missing | — |
| bracket_width_mu_0.5 | 0.1642483 · at most 5% of critical speed | missing | 0.08212414 ✓ | 0.08212414 ✓ | 0 |
| slip_mu_0.5_v_2.7922209 | 0.79475 · rel 0.1 | missing | 0.7933541 ✓ | 0.8016781 ✓ | 0.008324036 |
| slip_mu_0.5_v_2.874345 | 0.8421875 · rel 0.1 | missing | 0.84075 ✓ | 0.8497421 ✓ | 0.008992099 |
| slip_mu_0.5_v_2.9564692 | 0.891 · rel 0.1 | missing | 0.8895219 ✓ | 0.8990631 ✓ | 0.00954126 |
| slip_mu_0.5_v_3.0385933 | 0.9411875 · rel 0.1 | missing | 0.9396684 ✓ | 0.9508996 ✓ | 0.0112312 |
| regime_mu_1_v_3.9487967 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.0649377 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.1810788 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.2972199 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.413361 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.529502 | slide or tip · pitch threshold 10° | missing | slide ✓ | tip ✓ | — |
| regime_mu_1_v_4.6456431 | slide or tip · pitch threshold 10° | missing | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.7617842 | slide or tip · pitch threshold 10° | missing | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.8779253 | slide or tip · pitch threshold 10° | missing | slide ✓ | slide ✓ | — |
| regime_mu_1_v_4.9940664 | slide or tip · pitch threshold 10° | missing | slide ✓ | slide ✓ | — |
| regime_mu_1_v_5.1102074 | slide or tip · pitch threshold 10° | missing | slide ✓ | slide ✓ | — |
| teleport_mu_0.2_v_0.6 | 0.05 · strict upper bound | missing | 0 ✓ | 2.919259e-11 ✓ | 2.919259e-11 |
| teleport_mu_0.2_v_1.8 | 0.05 · strict upper bound | missing | 0 ✓ | 2.300682e-12 ✓ | 2.300682e-12 |
| teleport_mu_0.5_v_0.6 | 0.05 · strict upper bound | missing | 0 ✓ | 1.931901e-11 ✓ | 1.931901e-11 |
| teleport_mu_0.5_v_1.8 | 0.05 · strict upper bound | missing | 0 ✓ | 2.128439e-12 ✓ | 2.128439e-12 |
| teleport_mu_1_v_0.6 | 0.05 · strict upper bound | missing | 0 ✓ | 3.562161e-13 ✓ | 3.562161e-13 |
| teleport_mu_1_v_1.8 | 0.05 · strict upper bound | missing | 0 ✓ | 3.955179e-14 ✓ | 3.955179e-14 |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-218-carry.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/B-218.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/B-218.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/B-218.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/B-218.md)

## B-220 · L2 push

Geometric push 1.2 ±0.02 m, peak speed 0.36–0.48 m/s, final height 0.15 ±0.005 m.

**Agreement** partial — velocity-bearing push meets the law. Static pose-only Bullet Featherstone at 1 ms agrees with Isaac and MuJoCo. DART and the 60 Hz Bullet trials differ. Hypothesis: timestep-dependent solver and contact handling.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| teleport_plate_error | 1e-06 · strict upper bound | 6.000596e-08 ✓ | 0 ✓ | 0 ✓ | 6.000596e-08 |
| teleport_contact_frames | 0 · strict lower bound | 182 ✓ | 1001 ✓ | 3034 ✓ | 2852 |
| teleport_cube_height | [0.145, 0.155] · inclusive interval | 0.1500006 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.767448e-05 |
| teleport_displacement | [1.18, 1.22] · inclusive interval | 1.193331 ✓ | missing | missing | — |
| teleport_peak_speed | [0.36, 0.48] · inclusive interval | 0.4000802 ✓ | missing | missing | — |
| velocity_plate_error | 1e-06 · strict upper bound | missing | 4.049185e-10 ✓ | 4.518441e-10 ✓ | 4.69256e-11 |
| velocity_contact_frames | 0 · strict lower bound | missing | 3001 ✓ | 1542 ✓ | 1459 |
| velocity_cube_height | [0.145, 0.155] · inclusive interval | missing | 0.15 ✓ | 0.1499829 ✓ | 1.706267e-05 |
| velocity_displacement | [1.18, 1.22] · inclusive interval | missing | 1.21611 ✓ | 1.215916 ✓ | 0.0001945265 |
| velocity_peak_speed | [0.36, 0.48] · inclusive interval | missing | 0.4 ✓ | 0.4580709 ✓ | 0.05807091 |
| velocity_fixed_axes | Gazebo 1e-06 · strict upper bound<br>MuJoCo 0 · rel 0 | missing | 3.825495e-12 ✓ | 0 ✓ | 3.825495e-12 |
| velocity_fixed_angle | 0.0001 · strict upper bound | missing | 3.4349e-08 ✓ | missing | — |
| teleport_fixed_axes | Gazebo 1e-06 · strict upper bound<br>MuJoCo 0 · rel 0 | missing | 0 ✓ | 0 ✓ | 0 |
| teleport_fixed_angle | 0.0001 · strict upper bound | missing | 0 ✓ | missing | — |
| plate_lock_error | 1e-06 · strict upper bound | missing | 3.825495e-12 ✓ | missing | — |
| plate_angle_error | 0.0001 · strict upper bound | missing | 3.4349e-08 ✓ | missing | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-220-push.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/B-220.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/B-220.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/B-220.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/B-220.md)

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

[Gazebo engine sweep JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/B-220-teleport.json)

## C-221 · L2 weld

Rigid tree and loop attachment, with spring give mg/k as a control.

**Agreement** partial — jointed carriage agrees. Isaac data pending (paused) for tree and spring controls.

Isaac's static give is at its float32 read-back floor. Gazebo measures its fixed-link tree, detachable weld and compliant spring seam.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| stable · loop, impulse, 1 kg | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static · loop, impulse, 1 kg | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | 0.0003697498 ✓ | 0.000369726 |
| loop_follow · loop, impulse, 1 kg | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | 1.000001 ✓ | 1.362603e-06 |
| stable · loop, impulse, 10 kg | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static · loop, impulse, 10 kg | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | 0.0003679867 ✓ | 0.0003679629 |
| loop_follow · loop, impulse, 10 kg | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | 1 ✓ | 2.419355e-07 |
| stable · loop, impulse, 100 kg | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static · loop, impulse, 100 kg | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | 0.000368011 ✓ | 0.0003679872 |
| loop_follow · loop, impulse, 100 kg | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | 1 ✓ | 1.323571e-07 |
| stable · loop, impulse, 1000 kg | True · required | True ✓ | True ✓ | True ✓ | — |
| loop_static · loop, impulse, 1000 kg | 0.001 · strict upper bound | 2.384186e-08 ✓ | < 1e-6 m (readback floor) ✓ | 0.0003682573 ✓ | 0.0003682335 |
| loop_follow · loop, impulse, 1000 kg | [0.999, 1.001] · inclusive interval | 0.9999999 ✓ | 1 ✓ | 1 ✓ | 1.205211e-07 |
| loop_mass_independence_default | Isaac 1e-06 · strict upper bound<br>MuJoCo 2 · upper bound | 2.384186e-08 ✓ | missing | 1.006876 ✓ | 1.006876 |
| tree | None · Articulation variant failed in the backend | — N/A | missing | missing | — |
| spring_control | None · No spring control recorded | — N/A | missing | missing | — |
| stable · tree, impulse, 1 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, impulse, 1 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, impulse, 1 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, impulse, 1 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, impulse, 10 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, impulse, 10 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, impulse, 10 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, impulse, 10 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, impulse, 100 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, impulse, 100 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, impulse, 100 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, impulse, 100 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, impulse, 1000 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, impulse, 1000 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, impulse, 1000 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, impulse, 1000 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · spring_control, impulse, 1 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, impulse, 1 kg | 0.000981 · rel 0.05 | missing | 0.0009807643 ✓ | 0.000981 ✓ | 2.357493e-07 |
| stable · spring_control, impulse, 10 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, impulse, 10 kg | 0.00981 · rel 0.05 | missing | 0.009809209 ✓ | 0.00981 ✓ | 7.90891e-07 |
| stable · spring_control, impulse, 100 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, impulse, 100 kg | 0.0981 · rel 0.05 | missing | 0.09809718 ✓ | 0.09809093 ✓ | 6.24664e-06 |
| stable · loop, ramp, 1 kg | True · required | missing | True ✓ | True ✓ | — |
| loop_static · loop, ramp, 1 kg | 0.001 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 0.0003697498 ✓ | — |
| loop_follow · loop, ramp, 1 kg | [0.999, 1.001] · inclusive interval | missing | 1 ✓ | 1.000001 ✓ | 1.267998e-06 |
| stable · loop, ramp, 10 kg | True · required | missing | True ✓ | True ✓ | — |
| loop_static · loop, ramp, 10 kg | 0.001 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 0.0003679867 ✓ | — |
| loop_follow · loop, ramp, 10 kg | [0.999, 1.001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 1.291921e-07 |
| stable · loop, ramp, 100 kg | True · required | missing | True ✓ | True ✓ | — |
| loop_static · loop, ramp, 100 kg | 0.001 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 0.000368011 ✓ | — |
| loop_follow · loop, ramp, 100 kg | [0.999, 1.001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 1.323611e-08 |
| stable · loop, ramp, 1000 kg | True · required | missing | True ✓ | True ✓ | — |
| loop_static · loop, ramp, 1000 kg | 0.001 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 0.0003682573 ✓ | — |
| loop_follow · loop, ramp, 1000 kg | [0.999, 1.001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 1.249215e-09 |
| stable · tree, ramp, 1 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, ramp, 1 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, ramp, 1 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, ramp, 1 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, ramp, 10 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, ramp, 10 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, ramp, 10 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, ramp, 10 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, ramp, 100 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, ramp, 100 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, ramp, 100 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, ramp, 100 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · tree, ramp, 1000 kg | True · required | missing | True ✓ | True ✓ | — |
| tree_static · tree, ramp, 1000 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_motion · tree, ramp, 1000 kg | 1e-06 · strict upper bound | missing | < 1e-6 m (readback floor) ✓ | 1.110223e-16 ✓ | — |
| tree_follow · tree, ramp, 1000 kg | [0.9999, 1.0001] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| stable · spring_control, ramp, 1 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, ramp, 1 kg | 0.000981 · rel 0.05 | missing | 0.0009807643 ✓ | 0.000981 ✓ | 2.357493e-07 |
| stable · spring_control, ramp, 10 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, ramp, 10 kg | 0.00981 · rel 0.05 | missing | 0.009809209 ✓ | 0.00981 ✓ | 7.90891e-07 |
| stable · spring_control, ramp, 100 kg | True · required | missing | True ✓ | True ✓ | — |
| spring · spring_control, ramp, 100 kg | 0.0981 · rel 0.05 | missing | 0.09809718 ✓ | 0.09809093 ✓ | 6.24664e-06 |
| loop_mass_independence_impulse | 1e-06 · strict upper bound | missing | 0 ✓ | missing | — |
| loop_mass_independence_ramp | 1e-06 · strict upper bound | missing | 0 ✓ | missing | — |
| spring_monotonic_impulse | True · required | missing | True ✓ | missing | — |
| spring_monotonic_ramp | True · required | missing | True ✓ | missing | — |
| stable · loop, stiff, 1 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff, 1 kg | 0.001 · strict upper bound | missing | missing | 4.052512e-07 ✓ | — |
| loop_follow · loop, stiff, 1 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff, 10 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff, 10 kg | 0.001 · strict upper bound | missing | missing | 4.007875e-07 ✓ | — |
| loop_follow · loop, stiff, 10 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff, 100 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff, 100 kg | 0.001 · strict upper bound | missing | missing | 4.003768e-07 ✓ | — |
| loop_follow · loop, stiff, 100 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff, 1000 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff, 1000 kg | 0.001 · strict upper bound | missing | missing | 4.006924e-07 ✓ | — |
| loop_follow · loop, stiff, 1000 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff_ramp, 1 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff_ramp, 1 kg | 0.001 · strict upper bound | missing | missing | 4.052512e-07 ✓ | — |
| loop_follow · loop, stiff_ramp, 1 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff_ramp, 10 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff_ramp, 10 kg | 0.001 · strict upper bound | missing | missing | 4.007875e-07 ✓ | — |
| loop_follow · loop, stiff_ramp, 10 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff_ramp, 100 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff_ramp, 100 kg | 0.001 · strict upper bound | missing | missing | 4.003768e-07 ✓ | — |
| loop_follow · loop, stiff_ramp, 100 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| stable · loop, stiff_ramp, 1000 kg | True · required | missing | missing | True ✓ | — |
| loop_static · loop, stiff_ramp, 1000 kg | 0.001 · strict upper bound | missing | missing | 4.006924e-07 ✓ | — |
| loop_follow · loop, stiff_ramp, 1000 kg | [0.999, 1.001] · inclusive interval | missing | missing | 1 ✓ | — |
| loop_mass_independence_default_ramp | 2 · upper bound | missing | missing | 1.006876 ✓ | — |
| loop_mass_independence_stiff | 1e-06 · strict upper bound | missing | missing | 4.05078e-07 ✓ | — |
| loop_mass_independence_stiff_ramp | 1e-06 · strict upper bound | missing | missing | 4.05078e-07 ✓ | — |
| spring_monotonic_default | True · required | missing | missing | True ✓ | — |
| spring_monotonic_default_ramp | True · required | missing | missing | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-seam.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/C-221.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/C-221.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/C-221.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/C-221.md)

## C-229 · L2 base and arm

Jointed arm follows and matches the driven-pendulum ODE. The unjointed arm stays.

**Agreement** partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained.

Isaac's absolute joint-angle peaks are unexplained. The 6.0.1 unjointed trace provides the hierarchy reference.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| follow · K=1000, acceleration=2 m/s² | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 4.768372e-07 |
| ride · K=1000, acceleration=2 m/s² | 1e-05 · strict upper bound | 7.292039e-07 ✓ | 7.989588e-07 ✓ | 0 ✓ | 7.989588e-07 |
| residual · K=1000, acceleration=2 m/s² | 0.0001 · strict upper bound | 2.060003e-06 ✓ | 9.552226e-23 ✓ | 5.255572e-26 ✓ | 2.060003e-06 |
| stable · K=1000, acceleration=2 m/s² | True · required | True ✓ | True ✓ | True ✓ | — |
| peak · K=1000, acceleration=2 m/s² | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.001587541 · rel 0.1<br>MuJoCo 0.001587541 · rel 0.1 | — N/A | 0.001587539 ✓ | 0.001587544 ✓ | 5.453641e-09 |
| follow · K=1000, acceleration=5 m/s² | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 3.814697e-07 |
| ride · K=1000, acceleration=5 m/s² | 1e-05 · strict upper bound | 1.432436e-06 ✓ | 7.929789e-07 ✓ | 0 ✓ | 1.432436e-06 |
| residual · K=1000, acceleration=5 m/s² | 0.0001 · strict upper bound | 4.769853e-06 ✓ | 2.388041e-22 ✓ | 1.357221e-25 ✓ | 4.769853e-06 |
| stable · K=1000, acceleration=5 m/s² | True · required | True ✓ | True ✓ | True ✓ | — |
| peak · K=1000, acceleration=5 m/s² | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.003968852 · rel 0.1<br>MuJoCo 0.003968852 · rel 0.1 | — N/A | 0.003968821 ✓ | 0.003968835 ✓ | 1.36522e-08 |
| follow · K=10000, acceleration=2 m/s² | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1.000001 ✓ | 1 ✓ | 5.037699e-07 |
| ride · K=10000, acceleration=2 m/s² | 1e-05 · strict upper bound | 7.884736e-07 ✓ | 7.656703e-07 ✓ | 0 ✓ | 7.884736e-07 |
| residual · K=10000, acceleration=2 m/s² | 0.0001 · strict upper bound | 6.162441e-07 ✓ | 3.236986e-57 ✓ | 1.012059e-68 ✓ | 6.162441e-07 |
| stable · K=10000, acceleration=2 m/s² | True · required | True ✓ | True ✓ | True ✓ | — |
| peak · K=10000, acceleration=2 m/s² | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.0001598745 · rel 0.1<br>MuJoCo 0.0001598745 · rel 0.1 | — N/A | 0.0001598745 ✓ | 0.0001599499 ✓ | 7.532863e-08 |
| follow · K=10000, acceleration=5 m/s² | [0.9999, 1.0001] · inclusive interval | 1 ✓ | 1 ✓ | 1 ✓ | 3.814697e-07 |
| ride · K=10000, acceleration=5 m/s² | 1e-05 · strict upper bound | 1.819067e-06 ✓ | 7.924921e-07 ✓ | 0 ✓ | 1.819067e-06 |
| residual · K=10000, acceleration=5 m/s² | 0.0001 · strict upper bound | 2.198674e-06 ✓ | 8.092465e-57 ✓ | 2.528695e-68 ✓ | 2.198674e-06 |
| stable · K=10000, acceleration=5 m/s² | True · required | True ✓ | True ✓ | True ✓ | — |
| peak · K=10000, acceleration=5 m/s² | Isaac None · Absolute Isaac peak unexplained<br>Gazebo 0.0003996863 · rel 0.1<br>MuJoCo 0.0003996863 · rel 0.1 | — N/A | 0.0003996863 ✓ | 0.0003998746 ✓ | 1.883222e-07 |
| acceleration_ratio · K=1000 | [2.4, 2.6] · inclusive interval | 2.499714 ✓ | 2.499984 ✓ | 2.499984 ✓ | 0.0002690894 |
| acceleration_ratio · K=10000 | [2.4, 2.6] · inclusive interval | 2.499962 ✓ | 2.5 ✓ | 2.5 ✓ | 3.739523e-05 |
| independent_follow | 0.01 · strict upper bound | 7.754818e-25 ✓ | 0 ✓ | 0 ✓ | 7.754818e-25 |
| nested_freejoint_rejected | True · required | missing | missing | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-229-basecarry.json) · [isaac hierarchy JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-basecarry.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/C-229.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/C-229.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/C-229.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/C-229.md)

## D1 · L2.5 push

Following lag 2v√(m/k) without feed-forward and zero ideally with feed-forward, contact back-off F/k, cube travel 1.2 m.

**Agreement** partial — all push the cube and Isaac’s maximum lag exceeds the feed-forward bound at every gain. MuJoCo fails the ±15% contact band at 10⁷ N/m in both lanes. Steady contact back-off — Isaac data pending (paused).

Isaac 6.2.0 reports maximum following lag with feed-forward (FF). The 6.0.1 noFF archive lacks an unloaded control trace. Gazebo and MuJoCo report steady lag with and without FF. Isaac’s maxima cannot establish the steady contact increment.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| control_lag · FF, K=10000, D=200 | 0.08 · strict upper bound | 3.887446 ✗ | 1.391266e-12 ✓ | 1.280377e-12 ✓ | 3.887446 |
| cube_travel · FF, K=10000, D=200 | [1.18, 1.22] · inclusive interval | 1.207127 ✓ | 1.21562 ✓ | 1.215706 ✓ | 0.008578833 |
| cube_height · FF, K=10000, D=200 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707844e-05 |
| backoff · FF, K=10000, D=200 | Isaac None · No steady-window contact back-off<br>Gazebo [0.416925, 0.564075] · inclusive interval<br>MuJoCo [0.423725, 0.573275] · inclusive interval | — N/A | 0.4904751 ✓ | 0.5456358 ✓ | 0.05516066 |
| control_lag · FF, K=100000, D=632.455532 | 0.02529822 · strict upper bound | 2.397858 ✗ | 5.569037e-06 ✓ | 1.871017e-12 ✓ | 2.397858 |
| cube_travel · FF, K=100000, D=632.455532 | [1.18, 1.22] · inclusive interval | 1.200133 ✓ | 1.216242 ✓ | 1.216102 ✓ | 0.01610832 |
| cube_height · FF, K=100000, D=632.455532 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707844e-05 |
| backoff · FF, K=100000, D=632.455532 | Isaac None · No steady-window contact back-off<br>Gazebo [0.0416925, 0.0564075] · inclusive interval<br>MuJoCo [0.0423725, 0.0573275] · inclusive interval | — N/A | 0.04904826 ✓ | 0.05309185 ✓ | 0.004043584 |
| control_lag · FF, K=1e+06, D=2000 | 0.008 · strict upper bound | 0.7999196 ✗ | 1.435607e-12 ✓ | 1.363906e-12 ✓ | 0.7999196 |
| cube_travel · FF, K=1e+06, D=2000 | [1.18, 1.22] · inclusive interval | 1.199998 ✓ | 1.216285 ✓ | 1.215342 ✓ | 0.01628687 |
| cube_height · FF, K=1e+06, D=2000 | [0.145, 0.155] · inclusive interval | 0.1499999 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707238e-05 |
| backoff · FF, K=1e+06, D=2000 | Isaac None · No steady-window contact back-off<br>Gazebo [0.00416925, 0.00564075] · inclusive interval<br>MuJoCo [0.00423725, 0.00573275] · inclusive interval | — N/A | 0.004904835 ✓ | 0.005242429 ✓ | 0.0003375936 |
| control_lag · FF, K=1e+07, D=6324.55532 | 0.002529822 · strict upper bound | 0.2531401 ✗ | 1.708195e-13 ✓ | 1.696464e-12 ✓ | 0.2531401 |
| cube_travel · FF, K=1e+07, D=6324.55532 | [1.18, 1.22] · inclusive interval | 1.2004 ✓ | 1.216311 ✓ | 1.217547 ✓ | 0.01714715 |
| cube_height · FF, K=1e+07, D=6324.55532 | [0.145, 0.155] · inclusive interval | 0.1499996 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707245e-05 |
| backoff · FF, K=1e+07, D=6324.55532 | Isaac None · No steady-window contact back-off<br>Gazebo [0.000416925, 0.000564075] · inclusive interval<br>MuJoCo [0.000423725, 0.000573275] · inclusive interval | — N/A | 0.0004904838 ✓ | 0.0006073647 ✗ | 0.0001168809 |
| control_lag · noFF, K=10000, D=200 | Isaac None · No unloaded control trace<br>Gazebo 8 · rel 0.03<br>MuJoCo 8 · rel 0.03 | — N/A | 8 ✓ | 8 ✓ | 1.261213e-13 |
| cube_travel · noFF, K=10000, D=200 | [1.18, 1.22] · inclusive interval | 1.205824 ✓ | 1.208346 ✓ | 1.209037 ✓ | 0.003212781 |
| cube_height · noFF, K=10000, D=200 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707844e-05 |
| backoff · noFF, K=10000, D=200 | Isaac None · No steady-window contact back-off<br>Gazebo [0.416925, 0.564075] · inclusive interval<br>MuJoCo [0.423725, 0.573275] · inclusive interval | — N/A | 0.4904934 ✓ | 0.5456279 ✓ | 0.05513446 |
| control_lag · noFF, K=100000, D=632.455532 | Isaac None · No unloaded control trace<br>Gazebo 2.529822 · rel 0.03<br>MuJoCo 2.529822 · rel 0.03 | — N/A | 2.529817 ✓ | 2.529822 ✓ | 5.583163e-06 |
| cube_travel · noFF, K=100000, D=632.455532 | [1.18, 1.22] · inclusive interval | 1.200527 ✓ | 1.213781 ✓ | 1.214115 ✓ | 0.01358767 |
| cube_height · noFF, K=100000, D=632.455532 | [0.145, 0.155] · inclusive interval | 0.15 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.710824e-05 |
| backoff · noFF, K=100000, D=632.455532 | Isaac None · No steady-window contact back-off<br>Gazebo [0.0416925, 0.0564075] · inclusive interval<br>MuJoCo [0.0423725, 0.0573275] · inclusive interval | — N/A | 0.04904826 ✓ | 0.05309409 ✓ | 0.00404583 |
| control_lag · noFF, K=1e+06, D=2000 | Isaac None · No unloaded control trace<br>Gazebo 0.8 · rel 0.03<br>MuJoCo 0.8 · rel 0.03 | — N/A | 0.8 ✓ | 0.8 ✓ | 5.062617e-14 |
| cube_travel · noFF, K=1e+06, D=2000 | [1.18, 1.22] · inclusive interval | 1.200004 ✓ | 1.215525 ✓ | 1.2151 ✓ | 0.01552127 |
| cube_height · noFF, K=1e+06, D=2000 | [0.145, 0.155] · inclusive interval | 0.1499998 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707238e-05 |
| backoff · noFF, K=1e+06, D=2000 | Isaac None · No steady-window contact back-off<br>Gazebo [0.00416925, 0.00564075] · inclusive interval<br>MuJoCo [0.00423725, 0.00573275] · inclusive interval | — N/A | 0.004904835 ✓ | 0.005245314 ✓ | 0.0003404795 |
| control_lag · noFF, K=1e+07, D=6324.55532 | Isaac None · No unloaded control trace<br>Gazebo 0.2529822 · rel 0.03<br>MuJoCo 0.2529822 · rel 0.03 | — N/A | 0.2529822 ✓ | 0.2529822 ✓ | 1.52145e-12 |
| cube_travel · noFF, K=1e+07, D=6324.55532 | [1.18, 1.22] · inclusive interval | 1.200112 ✓ | 1.216058 ✓ | 1.217293 ✓ | 0.01718117 |
| cube_height · noFF, K=1e+07, D=6324.55532 | [0.145, 0.155] · inclusive interval | 0.1499994 ✓ | 0.15 ✓ | 0.1499829 ✓ | 1.707245e-05 |
| backoff · noFF, K=1e+07, D=6324.55532 | Isaac None · No steady-window contact back-off<br>Gazebo [0.000416925, 0.000564075] · inclusive interval<br>MuJoCo [0.000423725, 0.000573275] · inclusive interval | — N/A | 0.0004904838 ✓ | 0.0006074156 ✗ | 0.0001169319 |
| stable · noFF, K=10000, D=200 | True · required | missing | True ✓ | True ✓ | — |
| stable · FF, K=10000, D=200 | True · required | missing | True ✓ | True ✓ | — |
| stable · noFF, K=100000, D=632.455532 | True · required | missing | True ✓ | True ✓ | — |
| stable · FF, K=100000, D=632.455532 | True · required | missing | True ✓ | True ✓ | — |
| stable · noFF, K=1e+06, D=2000 | True · required | missing | True ✓ | True ✓ | — |
| stable · FF, K=1e+06, D=2000 | True · required | missing | True ✓ | True ✓ | — |
| stable · noFF, K=1e+07, D=6324.55532 | True · required | missing | True ✓ | True ✓ | — |
| stable · FF, K=1e+07, D=6324.55532 | True · required | missing | True ✓ | True ✓ | — |
| slope_noFF | [-1.1, -0.9] · inclusive interval | missing | -1.000002 ✓ | -0.9865506 ✓ | 0.01345184 |
| slope_FF | [-1.1, -0.9] · inclusive interval | missing | -0.9999976 ✓ | -0.9865855 ✓ | 0.0134121 |
| Law verdict | | **FAIL** | **PASS** | **FAIL** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D1-l25-push.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/D1.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/D1.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/D1.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/D1.md)

## D2 · L2.5 delivery

Payload lag <1 mm. Carrier follows the loaded ODE.

**Agreement** differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain.

The Isaac 6.2.0 sweep uses feed-forward. Isaac’s fine-step control reduces payload lag at 1e5 and 1e6 N/m, while lag grows at 1e7 N/m. Fine-step evidence.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| payload_lag · FF, K=10000, D=200 | 1 · strict upper bound | 0.02711036 ✓ | 0.0001375451 ✓ | 1.706191e-09 ✓ | 0.02711036 |
| riding · FF, K=10000, D=200 | 0.45 · strict lower bound | 0.8000018 ✓ | 0.8 ✓ | 0.7999999 ✓ | 1.92515e-06 |
| settle · FF, K=10000, D=200 | 0.001 · strict upper bound | 0.002761682 ✗ | 7.993606e-12 ✓ | 2.069456e-10 ✓ | 0.002761682 |
| carrier · FF, K=10000, D=200 | Isaac None · ODE reference was not measured<br>Gazebo 0.1629633 · rel 0.1<br>MuJoCo 0.1629633 · rel 0.1 | — N/A | 0.1528732 ✓ | 0.1568501 ✓ | 0.003976965 |
| payload_lag · FF, K=100000, D=632.455532 | 1 · strict upper bound | 153.8777 ✗ | 0.0002222961 ✓ | 1.815987e-07 ✓ | 153.8777 |
| riding · FF, K=100000, D=632.455532 | 0.45 · strict lower bound | 0.8000068 ✓ | 0.8 ✓ | 0.7999999 ✓ | 6.93194e-06 |
| settle · FF, K=100000, D=632.455532 | 0.001 · strict upper bound | 0.001629194 ✗ | 7.993606e-12 ✓ | 8.881784e-13 ✓ | 0.001629194 |
| carrier · FF, K=100000, D=632.455532 | Isaac None · ODE reference was not measured<br>Gazebo 0.01629633 · rel 0.1<br>MuJoCo 0.01629633 · rel 0.1 | — N/A | 0.01528729 ✓ | 0.01580201 ✓ | 0.0005147154 |
| payload_lag · FF, K=1e+06, D=2000 | 1 · strict upper bound | 203.5892 ✗ | 0.0002179384 ✓ | 4.511413e-08 ✓ | 203.5892 |
| riding · FF, K=1e+06, D=2000 | 0.45 · strict lower bound | 0.8000069 ✓ | 0.8 ✓ | 0.7999999 ✓ | 7.051149e-06 |
| settle · FF, K=1e+06, D=2000 | 0.001 · strict upper bound | 0.0006278356 ✓ | 0 ✓ | 7.105427e-12 ✓ | 0.0006278356 |
| carrier · FF, K=1e+06, D=2000 | Isaac None · ODE reference was not measured<br>Gazebo 0.001629633 · rel 0.1<br>MuJoCo 0.001629633 · rel 0.1 | — N/A | 0.001528732 ✓ | 0.001659228 ✓ | 0.0001304967 |
| payload_lag · FF, K=1e+07, D=6324.55532 | 1 · strict upper bound | 198.1573 ✗ | 7.928689e-05 ✓ | 5.173195e-08 ✓ | 198.1573 |
| riding · FF, K=1e+07, D=6324.55532 | 0.45 · strict lower bound | 0.8000018 ✓ | 0.8 ✓ | 0.7999999 ✓ | 1.92515e-06 |
| settle · FF, K=1e+07, D=6324.55532 | 0.001 · strict upper bound | 0.0002503395 ✓ | 7.993606e-12 ✓ | 7.993606e-12 ✓ | 0.0002503395 |
| carrier · FF, K=1e+07, D=6324.55532 | Isaac None · ODE reference was not measured<br>Gazebo 0.0001629633 · rel 0.1<br>MuJoCo 0.0001629633 · rel 0.1 | — N/A | 0.0001528726 ✓ | 0.0001783377 ✓ | 2.546502e-05 |
| monotonic_FF | True · required | True ✓ | True ✓ | True ✓ | — |
| payload_lag · noFF, K=10000, D=200 | 1 · strict upper bound | missing | 0.0001136173 ✓ | 2.031264e-09 ✓ | 0.0001136153 |
| riding · noFF, K=10000, D=200 | 0.45 · strict lower bound | missing | 0.8 ✓ | 0.7999999 ✓ | 1.152798e-07 |
| settle · noFF, K=10000, D=200 | 0.001 · strict upper bound | missing | 7.993606e-12 ✓ | 1.687539e-10 ✓ | 1.607603e-10 |
| carrier · noFF, K=10000, D=200 | Gazebo 37.42783 · rel 0.1<br>MuJoCo 37.42343 · rel 0.1 | missing | 37.42053 ✓ | 37.43512 ✓ | 0.01459506 |
| payload_lag · noFF, K=100000, D=632.455532 | 1 · strict upper bound | missing | 0.0005487696 ✓ | 5.096013e-08 ✓ | 0.0005487187 |
| riding · noFF, K=100000, D=632.455532 | 0.45 · strict lower bound | missing | 0.8 ✓ | 0.7999999 ✓ | 1.241088e-07 |
| settle · noFF, K=100000, D=632.455532 | 0.001 · strict upper bound | missing | 7.993606e-12 ✓ | 1.776357e-12 ✓ | 6.217249e-12 |
| carrier · noFF, K=100000, D=632.455532 | Gazebo 11.85136 · rel 0.1<br>MuJoCo 11.85115 · rel 0.1 | missing | 11.85059 ✓ | 11.85204 ✓ | 0.001448409 |
| payload_lag · noFF, K=1e+06, D=2000 | 1 · strict upper bound | missing | 0.0002887719 ✓ | 4.493383e-08 ✓ | 0.000288727 |
| riding · noFF, K=1e+06, D=2000 | 0.45 · strict lower bound | missing | 0.8 ✓ | 0.7999999 ✓ | 1.249917e-07 |
| settle · noFF, K=1e+06, D=2000 | 0.001 · strict upper bound | missing | 6.217249e-12 ✓ | 7.105427e-12 ✓ | 8.881784e-13 |
| carrier · noFF, K=1e+06, D=2000 | Gazebo 3.749278 · rel 0.1<br>MuJoCo 3.749234 · rel 0.1 | missing | 3.749205 ✓ | 3.74935 ✓ | 0.0001449364 |
| payload_lag · noFF, K=1e+07, D=6324.55532 | 1 · strict upper bound | missing | 0.0002292843 ✓ | 5.159784e-08 ✓ | 0.0002292327 |
| riding · noFF, K=1e+07, D=6324.55532 | 0.45 · strict lower bound | missing | 0.8 ✓ | 0.7999999 ✓ | 1.250799e-07 |
| settle · noFF, K=1e+07, D=6324.55532 | 0.001 · strict upper bound | missing | 0 ✓ | 7.993606e-12 ✓ | 7.993606e-12 |
| carrier · noFF, K=1e+07, D=6324.55532 | Gazebo 1.185783 · rel 0.1<br>MuJoCo 1.185778 · rel 0.1 | missing | 1.185775 ✓ | 1.185789 ✓ | 1.447233e-05 |
| monotonic_noFF | True · required | missing | True ✓ | True ✓ | — |
| stable · noFF, K=10000, D=200 | True · required | missing | missing | True ✓ | — |
| stable · noFF, K=100000, D=632.455532 | True · required | missing | missing | True ✓ | — |
| stable · noFF, K=1e+06, D=2000 | True · required | missing | missing | True ✓ | — |
| stable · noFF, K=1e+07, D=6324.55532 | True · required | missing | missing | True ✓ | — |
| stable · FF, K=10000, D=200 | True · required | missing | missing | True ✓ | — |
| stable · FF, K=100000, D=632.455532 | True · required | missing | missing | True ✓ | — |
| stable · FF, K=1e+06, D=2000 | True · required | missing | missing | True ✓ | — |
| stable · FF, K=1e+07, D=6324.55532 | True · required | missing | missing | True ✓ | — |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D2-l25-carry.json) · [isaac fine-step JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-dynamic-carry-finedt.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/D2.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/D2.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/D2.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/D2.md)

## D1-viz · D1 visualization

Frame statistics, steady following lag and visible reference gap.

**Agreement** partial — moving plate and command marker agree visually. Isaac data pending (paused) for pixel gaps.

The Isaac source is a 6.0.1 render trace. Rows match stiffness K and commanded plate position x within 4 mm (10 ms at 0.4 m/s). Ranges show the matched commands. Repeated hold samples retain their timestamps. Sample times use each engine’s clock, including a 1 s Isaac warm-up, so time spreads are omitted.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| gap | None · Historical Isaac trace has no calibrated pixel edges | — N/A | missing | missing | — |
| frame_checks | None · Historical Isaac trace has no full image statistics | — N/A | missing | missing | — |
| contact_lag | None · Historical Isaac trace has no synchronized contact measurement | — N/A | missing | missing | — |
| sample_time · K=10000, x=0 m | Isaac 1 · rel 1e-08<br>Gazebo 0 · rel 1e-08<br>MuJoCo 0 · rel 1e-08 | 1 ✓ | 0 ✓ | 0 ✓ | — |
| sample_time · K=10000, x=0.0933333333 m | 1.233333 · rel 1e-08 | 1.233333 ✓ | missing | missing | — |
| sample_time · K=10000, x=0.18 m | 1.45 · rel 1e-08 | 1.45 ✓ | missing | missing | — |
| sample_time · K=10000, x=0.273333333 m | 1.683333 · rel 1e-08 | 1.683333 ✓ | missing | missing | — |
| lag · K=10000, x=0.273333333 m | 8 · rel 0.03 | 4.977934 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.36 m | 1.9 · rel 1e-08 | 1.9 ✓ | missing | missing | — |
| lag · K=10000, x=0.36 m | 8 · rel 0.03 | 4.977927 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.453333333 m | 2.133333 · rel 1e-08 | 2.133333 ✓ | missing | missing | — |
| lag · K=10000, x=0.453333333 m | 8 · rel 0.03 | 4.977927 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.54 m | 2.35 · rel 1e-08 | 2.35 ✓ | missing | missing | — |
| lag · K=10000, x=0.54 m | 8 · rel 0.03 | 4.978158 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.633333333 m | 2.583333 · rel 1e-08 | 2.583333 ✓ | missing | missing | — |
| lag · K=10000, x=0.633333333 m | 8 · rel 0.03 | 4.978247 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.72 m | 2.8 · rel 1e-08 | 2.8 ✓ | missing | missing | — |
| lag · K=10000, x=0.72 m | 8 · rel 0.03 | 4.978211 ✗ | missing | missing | — |
| sample_time · K=10000, x=0.813333333 m | 3.033333 · rel 1e-08 | 3.033333 ✓ | missing | missing | — |
| sample_time · K=10000, x=0.8996–0.9 m | Isaac 3.25 · rel 1e-08<br>Gazebo 2.25 · rel 1e-08<br>MuJoCo 2.249 · rel 1e-08 | 3.25 ✓ | 2.25 ✓ | 2.249 ✓ | — |
| sample_time · K=10000, x=0.993333333 m | 3.483333 · rel 1e-08 | 3.483333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.08 m | 3.7 · rel 1e-08 | 3.7 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.17333333 m | 3.933333 · rel 1e-08 | 3.933333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.26 m | 4.15 · rel 1e-08 | 4.15 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.35333333 m | 4.383333 · rel 1e-08 | 4.383333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.44 m | 4.6 · rel 1e-08 | 4.6 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.53333333 m | 4.833333 · rel 1e-08 | 4.833333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.62 m | 5.05 · rel 1e-08 | 5.05 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.71333333 m | 5.283333 · rel 1e-08 | 5.283333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.7992–1.8 m | Isaac 5.5 · rel 1e-08<br>Gazebo 4.5 · rel 1e-08<br>MuJoCo 4.498 · rel 1e-08 | 5.5 ✓ | 4.5 ✓ | 4.498 ✓ | — |
| sample_time · K=10000, x=1.89333333 m | 5.733333 · rel 1e-08 | 5.733333 ✓ | missing | missing | — |
| sample_time · K=10000, x=1.98 m | 5.95 · rel 1e-08 | 5.95 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=6.18333333 s | 6.183333 · rel 1e-08 | 6.183333 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=6.4 s | 6.4 · rel 1e-08 | 6.4 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=6.63333333 s | 6.633333 · rel 1e-08 | 6.633333 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=6.85 s | 6.85 · rel 1e-08 | 6.85 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=7.08333333 s | 7.083333 · rel 1e-08 | 7.083333 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=7.3 s | 7.3 · rel 1e-08 | 7.3 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=7.53333333 s | 7.533333 · rel 1e-08 | 7.533333 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=7.75 s | 7.75 · rel 1e-08 | 7.75 ✓ | missing | missing | — |
| sample_time · K=10000, x=2 m, t=7.98333333 s | 7.983333 · rel 1e-08 | 7.983333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=0 m | Isaac 1 · rel 1e-08<br>Gazebo 0 · rel 1e-08<br>MuJoCo 0 · rel 1e-08 | 1 ✓ | 0 ✓ | 0 ✓ | — |
| sample_time · K=1e+06, x=0.0933333333 m | 1.233333 · rel 1e-08 | 1.233333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=0.18 m | 1.45 · rel 1e-08 | 1.45 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=0.273333333 m | 1.683333 · rel 1e-08 | 1.683333 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.273333333 m | 0.8 · rel 0.03 | 0.0006779035 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.36 m | 1.9 · rel 1e-08 | 1.9 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.36 m | 0.8 · rel 0.03 | 0.0006711483 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.453333333 m | 2.133333 · rel 1e-08 | 2.133333 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.453333333 m | 0.8 · rel 0.03 | 0.0006707509 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.54 m | 2.35 · rel 1e-08 | 2.35 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.54 m | 0.8 · rel 0.03 | 0.0006937981 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.633333333 m | 2.583333 · rel 1e-08 | 2.583333 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.633333333 m | 0.8 · rel 0.03 | 0.0006635984 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.72 m | 2.8 · rel 1e-08 | 2.8 ✓ | missing | missing | — |
| lag · K=1e+06, x=0.72 m | 0.8 · rel 0.03 | 0.0006866455 ✗ | missing | missing | — |
| sample_time · K=1e+06, x=0.813333333 m | 3.033333 · rel 1e-08 | 3.033333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=0.8996–0.9 m | Isaac 3.25 · rel 1e-08<br>Gazebo 2.25 · rel 1e-08<br>MuJoCo 2.249 · rel 1e-08 | 3.25 ✓ | 2.25 ✓ | 2.249 ✓ | — |
| sample_time · K=1e+06, x=0.993333333 m | 3.483333 · rel 1e-08 | 3.483333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.08 m | 3.7 · rel 1e-08 | 3.7 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.17333333 m | 3.933333 · rel 1e-08 | 3.933333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.26 m | 4.15 · rel 1e-08 | 4.15 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.35333333 m | 4.383333 · rel 1e-08 | 4.383333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.44 m | 4.6 · rel 1e-08 | 4.6 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.53333333 m | 4.833333 · rel 1e-08 | 4.833333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.62 m | 5.05 · rel 1e-08 | 5.05 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.71333333 m | 5.283333 · rel 1e-08 | 5.283333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.79924–1.8 m | Isaac 5.5 · rel 1e-08<br>Gazebo 4.5 · rel 1e-08<br>MuJoCo 4.4981 · rel 1e-08 | 5.5 ✓ | 4.5 ✓ | 4.4981 ✓ | — |
| sample_time · K=1e+06, x=1.89333333 m | 5.733333 · rel 1e-08 | 5.733333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=1.98 m | 5.95 · rel 1e-08 | 5.95 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=6.18333333 s | 6.183333 · rel 1e-08 | 6.183333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=6.4 s | 6.4 · rel 1e-08 | 6.4 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=6.63333333 s | 6.633333 · rel 1e-08 | 6.633333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=6.85 s | 6.85 · rel 1e-08 | 6.85 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=7.08333333 s | 7.083333 · rel 1e-08 | 7.083333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=7.3 s | 7.3 · rel 1e-08 | 7.3 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=7.53333333 s | 7.533333 · rel 1e-08 | 7.533333 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=7.75 s | 7.75 · rel 1e-08 | 7.75 ✓ | missing | missing | — |
| sample_time · K=1e+06, x=2 m, t=7.98333333 s | 7.983333 · rel 1e-08 | 7.983333 ✓ | missing | missing | — |
| mean_lum · K=10000, x=0 m | [12, 245] · inclusive interval | missing | 150.4431 ✓ | 128.5975 ✓ | 21.84567 |
| nonblack_frac · K=10000, x=0 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0 m | 10 · inclusive interval | missing | 23.6079 ✓ | 56.25159 ✓ | 32.64369 |
| lum_span · K=10000, x=0 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| mean_lum · K=10000, x=0.0644–0.0668 m | [12, 245] · inclusive interval | missing | 149.9039 ✓ | 128.5716 ✓ | 21.33237 |
| nonblack_frac · K=10000, x=0.0644–0.0668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.0644–0.0668 m | 10 · inclusive interval | missing | 24.72531 ✓ | 56.24117 ✓ | 31.51586 |
| lum_span · K=10000, x=0.0644–0.0668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.0644–0.0668 m | Gazebo 0.167 · rel 1e-08<br>MuJoCo 0.161 · rel 1e-08 | missing | 0.167 ✓ | 0.161 ✓ | — |
| mean_lum · K=10000, x=0.1268–0.1284 m | [12, 245] · inclusive interval | missing | 149.9022 ✓ | 128.5595 ✓ | 21.34268 |
| nonblack_frac · K=10000, x=0.1268–0.1284 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.1268–0.1284 m | 10 · inclusive interval | missing | 24.72767 ✓ | 56.23985 ✓ | 31.51218 |
| lum_span · K=10000, x=0.1268–0.1284 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.1268–0.1284 m | Gazebo 0.317 · rel 1e-08<br>MuJoCo 0.321 · rel 1e-08 | missing | 0.317 ✓ | 0.321 ✓ | — |
| mean_lum · K=10000, x=0.1928–0.1936 m | [12, 245] · inclusive interval | missing | 149.9028 ✓ | 128.5478 ✓ | 21.35498 |
| nonblack_frac · K=10000, x=0.1928–0.1936 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.1928–0.1936 m | 10 · inclusive interval | missing | 24.72691 ✓ | 56.23676 ✓ | 31.50985 |
| lum_span · K=10000, x=0.1928–0.1936 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.1928–0.1936 m | Gazebo 0.484 · rel 1e-08<br>MuJoCo 0.482 · rel 1e-08 | missing | 0.484 ✓ | 0.482 ✓ | — |
| mean_lum · K=10000, x=0.2572–0.26 m | [12, 245] · inclusive interval | missing | 149.9025 ✓ | 128.5353 ✓ | 21.36722 |
| nonblack_frac · K=10000, x=0.2572–0.26 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.2572–0.26 m | 10 · inclusive interval | missing | 24.72701 ✓ | 56.23496 ✓ | 31.50795 |
| lum_span · K=10000, x=0.2572–0.26 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.2572–0.26 m | Gazebo 0.65 · rel 1e-08<br>MuJoCo 0.643 · rel 1e-08 | missing | 0.65 ✓ | 0.643 ✓ | — |
| lag · K=10000, x=0.2572–0.26 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 5.595524e-14 |
| gap · K=10000, x=0.2572–0.26 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.32–0.3212 m | [12, 245] · inclusive interval | missing | 148.504 ✓ | 128.524 ✓ | 19.98004 |
| nonblack_frac · K=10000, x=0.32–0.3212 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.32–0.3212 m | 10 · inclusive interval | missing | 31.3057 ✓ | 56.23324 ✓ | 24.92754 |
| lum_span · K=10000, x=0.32–0.3212 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.32–0.3212 m | Gazebo 0.8 · rel 1e-08<br>MuJoCo 0.803 · rel 1e-08 | missing | 0.8 ✓ | 0.803 ✓ | — |
| lag · K=10000, x=0.32–0.3212 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 5.595524e-14 |
| gap · K=10000, x=0.32–0.3212 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.3856–0.3868 m | [12, 245] · inclusive interval | missing | 145.9013 ✓ | 128.5126 ✓ | 17.38872 |
| nonblack_frac · K=10000, x=0.3856–0.3868 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.3856–0.3868 m | 10 · inclusive interval | missing | 40.39553 ✓ | 56.23221 ✓ | 15.83668 |
| lum_span · K=10000, x=0.3856–0.3868 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.3856–0.3868 m | Gazebo 0.967 · rel 1e-08<br>MuJoCo 0.964 · rel 1e-08 | missing | 0.967 ✓ | 0.964 ✓ | — |
| lag · K=10000, x=0.3856–0.3868 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 5.595524e-14 |
| gap · K=10000, x=0.3856–0.3868 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.4468–0.45 m | [12, 245] · inclusive interval | missing | 144.1698 ✓ | 128.5001 ✓ | 15.66974 |
| nonblack_frac · K=10000, x=0.4468–0.45 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.4468–0.45 m | 10 · inclusive interval | missing | 45.90017 ✓ | 56.23137 ✓ | 10.3312 |
| lum_span · K=10000, x=0.4468–0.45 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.4468–0.45 m | Gazebo 1.117 · rel 1e-08<br>MuJoCo 1.125 · rel 1e-08 | missing | 1.117 ✓ | 1.125 ✓ | — |
| lag · K=10000, x=0.4468–0.45 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 1.119105e-13 |
| gap · K=10000, x=0.4468–0.45 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.5136–0.514 m | [12, 245] · inclusive interval | missing | 142.2612 ✓ | 128.4888 ✓ | 13.77236 |
| nonblack_frac · K=10000, x=0.5136–0.514 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.5136–0.514 m | 10 · inclusive interval | missing | 50.90527 ✓ | 56.2301 ✓ | 5.324828 |
| lum_span · K=10000, x=0.5136–0.514 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.5136–0.514 m | Gazebo 1.284 · rel 1e-08<br>MuJoCo 1.285 · rel 1e-08 | missing | 1.284 ✓ | 1.285 ✓ | — |
| lag · K=10000, x=0.5136–0.514 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 0 |
| gap · K=10000, x=0.5136–0.514 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.5784–0.58 m | [12, 245] · inclusive interval | missing | 140.3371 ✓ | 128.47 ✓ | 11.86712 |
| nonblack_frac · K=10000, x=0.5784–0.58 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.5784–0.58 m | 10 · inclusive interval | missing | 52.08723 ✓ | 56.23713 ✓ | 4.149895 |
| lum_span · K=10000, x=0.5784–0.58 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.5784–0.58 m | Gazebo 1.45 · rel 1e-08<br>MuJoCo 1.446 · rel 1e-08 | missing | 1.45 ✓ | 1.446 ✓ | — |
| lag · K=10000, x=0.5784–0.58 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 0 |
| gap · K=10000, x=0.5784–0.58 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.64–0.6424 m | [12, 245] · inclusive interval | missing | 138.608 ✓ | 128.4386 ✓ | 10.16937 |
| nonblack_frac · K=10000, x=0.64–0.6424 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.64–0.6424 m | 10 · inclusive interval | missing | 52.10036 ✓ | 56.23661 ✓ | 4.136253 |
| lum_span · K=10000, x=0.64–0.6424 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.64–0.6424 m | Gazebo 1.6 · rel 1e-08<br>MuJoCo 1.606 · rel 1e-08 | missing | 1.6 ✓ | 1.606 ✓ | — |
| lag · K=10000, x=0.64–0.6424 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 2.23821e-13 |
| gap · K=10000, x=0.64–0.6424 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.7068–0.7068 m | [12, 245] · inclusive interval | missing | 137.4914 ✓ | 128.441 ✓ | 9.050336 |
| nonblack_frac · K=10000, x=0.7068–0.7068 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.7068–0.7068 m | 10 · inclusive interval | missing | 52.10389 ✓ | 56.24382 ✓ | 4.13993 |
| lum_span · K=10000, x=0.7068–0.7068 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.7068–0.7068 m | 1.767 · rel 1e-08 | missing | 1.767 ✓ | 1.767 ✓ | — |
| lag · K=10000, x=0.7068–0.7068 m | 8 · rel 0.03 | missing | 8 ✓ | 8 ✓ | 0 |
| gap · K=10000, x=0.7068–0.7068 m | Gazebo [10.95048, 14.95048] · inclusive interval<br>MuJoCo [11.77976, 15.77976] · inclusive interval | missing | 13 ✓ | 13 ✓ | 0 |
| mean_lum · K=10000, x=0.7712–0.7736 m | [12, 245] · inclusive interval | missing | 138.4026 ✓ | 128.4003 ✓ | 10.00231 |
| nonblack_frac · K=10000, x=0.7712–0.7736 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.7712–0.7736 m | 10 · inclusive interval | missing | 52.14875 ✓ | 56.26895 ✓ | 4.120201 |
| lum_span · K=10000, x=0.7712–0.7736 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.7712–0.7736 m | Gazebo 1.934 · rel 1e-08<br>MuJoCo 1.928 · rel 1e-08 | missing | 1.934 ✓ | 1.928 ✓ | — |
| mean_lum · K=10000, x=0.8336–0.8352 m | [12, 245] · inclusive interval | missing | 139.5267 ✓ | 128.3805 ✓ | 11.14629 |
| nonblack_frac · K=10000, x=0.8336–0.8352 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.8336–0.8352 m | 10 · inclusive interval | missing | 52.10661 ✓ | 56.28483 ✓ | 4.178217 |
| lum_span · K=10000, x=0.8336–0.8352 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=10000, x=0.8336–0.8352 m | Gazebo 2.084 · rel 1e-08<br>MuJoCo 2.088 · rel 1e-08 | missing | 2.084 ✓ | 2.088 ✓ | — |
| mean_lum · K=10000, x=0.8996–0.9 m | [12, 245] · inclusive interval | missing | 139.5158 ✓ | 128.4072 ✓ | 11.10858 |
| nonblack_frac · K=10000, x=0.8996–0.9 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.8996–0.9 m | 10 · inclusive interval | missing | 52.10697 ✓ | 56.28492 ✓ | 4.17795 |
| lum_span · K=10000, x=0.8996–0.9 m | [40, 255] · inclusive interval | missing | 119 ✓ | 153 ✓ | 34 |
| mean_lum · K=10000, x=0.964–0.9668 m | [12, 245] · inclusive interval | missing | 139.5211 ✓ | 128.4328 ✓ | 11.08827 |
| nonblack_frac · K=10000, x=0.964–0.9668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=0.964–0.9668 m | 10 · inclusive interval | missing | 52.10571 ✓ | 56.28661 ✓ | 4.180907 |
| lum_span · K=10000, x=0.964–0.9668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=0.964–0.9668 m | Gazebo 2.417 · rel 1e-08<br>MuJoCo 2.41 · rel 1e-08 | missing | 2.417 ✓ | 2.41 ✓ | — |
| mean_lum · K=10000, x=1.0268–1.028 m | [12, 245] · inclusive interval | missing | 139.5181 ✓ | 128.4403 ✓ | 11.07785 |
| nonblack_frac · K=10000, x=1.0268–1.028 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.0268–1.028 m | 10 · inclusive interval | missing | 52.10662 ✓ | 56.28713 ✓ | 4.180508 |
| lum_span · K=10000, x=1.0268–1.028 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.0268–1.028 m | Gazebo 2.567 · rel 1e-08<br>MuJoCo 2.57 · rel 1e-08 | missing | 2.567 ✓ | 2.57 ✓ | — |
| contact · K=10000, x=1.0268–1.028 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.0268–1.028 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.490396 ✓ | 8.511431 ✓ | 0.02103537 |
| gap · K=10000, x=1.0268–1.028 m | Gazebo [11.74434, 15.74434] · inclusive interval<br>MuJoCo [12.66068, 16.66068] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.0924–1.0936 m | [12, 245] · inclusive interval | missing | 139.5186 ✓ | 128.4309 ✓ | 11.08773 |
| nonblack_frac · K=10000, x=1.0924–1.0936 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.0924–1.0936 m | 10 · inclusive interval | missing | 52.1065 ✓ | 56.28314 ✓ | 4.176642 |
| lum_span · K=10000, x=1.0924–1.0936 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.0924–1.0936 m | Gazebo 2.734 · rel 1e-08<br>MuJoCo 2.731 · rel 1e-08 | missing | 2.734 ✓ | 2.731 ✓ | — |
| contact · K=10000, x=1.0924–1.0936 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.0924–1.0936 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.490481 ✓ | 8.571312 ✓ | 0.08083179 |
| gap · K=10000, x=1.0924–1.0936 m | Gazebo [11.74448, 15.74448] · inclusive interval<br>MuJoCo [12.76383, 16.76383] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.1536–1.1568 m | [12, 245] · inclusive interval | missing | 139.5176 ✓ | 128.4184 ✓ | 11.09917 |
| nonblack_frac · K=10000, x=1.1536–1.1568 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.1536–1.1568 m | 10 · inclusive interval | missing | 52.10676 ✓ | 56.28437 ✓ | 4.177611 |
| lum_span · K=10000, x=1.1536–1.1568 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.1536–1.1568 m | Gazebo 2.884 · rel 1e-08<br>MuJoCo 2.892 · rel 1e-08 | missing | 2.884 ✓ | 2.892 ✓ | — |
| contact · K=10000, x=1.1536–1.1568 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.1536–1.1568 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.490496 ✓ | 8.536373 ✓ | 0.04587748 |
| gap · K=10000, x=1.1536–1.1568 m | Gazebo [11.7445, 15.7445] · inclusive interval<br>MuJoCo [12.70364, 16.70364] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.22–1.2208 m | [12, 245] · inclusive interval | missing | 139.5196 ✓ | 128.4055 ✓ | 11.1141 |
| nonblack_frac · K=10000, x=1.22–1.2208 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.22–1.2208 m | 10 · inclusive interval | missing | 52.10619 ✓ | 56.28625 ✓ | 4.180063 |
| lum_span · K=10000, x=1.22–1.2208 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.22–1.2208 m | Gazebo 3.05 · rel 1e-08<br>MuJoCo 3.052 · rel 1e-08 | missing | 3.05 ✓ | 3.052 ✓ | — |
| contact · K=10000, x=1.22–1.2208 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.22–1.2208 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.490499 ✓ | 8.556657 ✓ | 0.06615824 |
| gap · K=10000, x=1.22–1.2208 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.73858, 16.73858] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.2852–1.2868 m | [12, 245] · inclusive interval | missing | 139.5212 ✓ | 128.3892 ✓ | 11.13204 |
| nonblack_frac · K=10000, x=1.2852–1.2868 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.2852–1.2868 m | 10 · inclusive interval | missing | 52.10577 ✓ | 56.29011 ✓ | 4.184338 |
| lum_span · K=10000, x=1.2852–1.2868 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.2852–1.2868 m | Gazebo 3.217 · rel 1e-08<br>MuJoCo 3.213 · rel 1e-08 | missing | 3.217 ✓ | 3.213 ✓ | — |
| contact · K=10000, x=1.2852–1.2868 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.2852–1.2868 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.565455 ✓ | 0.07495475 |
| gap · K=10000, x=1.2852–1.2868 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.75374, 16.75374] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.3468–1.3496 m | [12, 245] · inclusive interval | missing | 139.5164 ✓ | 128.376 ✓ | 11.14041 |
| nonblack_frac · K=10000, x=1.3468–1.3496 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.3468–1.3496 m | 10 · inclusive interval | missing | 52.10698 ✓ | 56.29895 ✓ | 4.191977 |
| lum_span · K=10000, x=1.3468–1.3496 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.3468–1.3496 m | Gazebo 3.367 · rel 1e-08<br>MuJoCo 3.374 · rel 1e-08 | missing | 3.367 ✓ | 3.374 ✓ | — |
| contact · K=10000, x=1.3468–1.3496 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.3468–1.3496 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.534201 ✓ | 0.0437015 |
| gap · K=10000, x=1.3468–1.3496 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.6999, 16.6999] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.4136–1.4136 m | [12, 245] · inclusive interval | missing | 139.5212 ✓ | 128.3467 ✓ | 11.1745 |
| nonblack_frac · K=10000, x=1.4136–1.4136 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.4136–1.4136 m | 10 · inclusive interval | missing | 52.10581 ✓ | 56.30281 ✓ | 4.197001 |
| lum_span · K=10000, x=1.4136–1.4136 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.4136–1.4136 m | 3.534 · rel 1e-08 | missing | 3.534 ✓ | 3.534 ✓ | — |
| contact · K=10000, x=1.4136–1.4136 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.4136–1.4136 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.53075 ✓ | 0.04025049 |
| gap · K=10000, x=1.4136–1.4136 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.69396, 16.69396] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.478–1.48 m | [12, 245] · inclusive interval | missing | 139.5188 ✓ | 128.3162 ✓ | 11.20261 |
| nonblack_frac · K=10000, x=1.478–1.48 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.478–1.48 m | 10 · inclusive interval | missing | 52.10643 ✓ | 56.30415 ✓ | 4.197723 |
| lum_span · K=10000, x=1.478–1.48 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.478–1.48 m | Gazebo 3.7 · rel 1e-08<br>MuJoCo 3.695 · rel 1e-08 | missing | 3.7 ✓ | 3.695 ✓ | — |
| contact · K=10000, x=1.478–1.48 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.478–1.48 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.532915 ✓ | 0.04241514 |
| gap · K=10000, x=1.478–1.48 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.69769, 16.69769] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.54–1.542 m | [12, 245] · inclusive interval | missing | 139.5201 ✓ | 128.2907 ✓ | 11.22939 |
| nonblack_frac · K=10000, x=1.54–1.542 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.54–1.542 m | 10 · inclusive interval | missing | 52.10612 ✓ | 56.30654 ✓ | 4.200424 |
| lum_span · K=10000, x=1.54–1.542 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.54–1.542 m | Gazebo 3.85 · rel 1e-08<br>MuJoCo 3.855 · rel 1e-08 | missing | 3.85 ✓ | 3.855 ✓ | — |
| contact · K=10000, x=1.54–1.542 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.54–1.542 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.549744 ✓ | 0.05924352 |
| gap · K=10000, x=1.54–1.542 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.72667, 16.72667] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.6064–1.6068 m | [12, 245] · inclusive interval | missing | 139.5187 ✓ | 128.2672 ✓ | 11.25155 |
| nonblack_frac · K=10000, x=1.6064–1.6068 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.6064–1.6068 m | 10 · inclusive interval | missing | 52.10651 ✓ | 56.30771 ✓ | 4.2012 |
| lum_span · K=10000, x=1.6064–1.6068 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.6064–1.6068 m | Gazebo 4.017 · rel 1e-08<br>MuJoCo 4.016 · rel 1e-08 | missing | 4.017 ✓ | 4.016 ✓ | — |
| contact · K=10000, x=1.6064–1.6068 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.6064–1.6068 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.500053 ✓ | 0.009553348 |
| gap · K=10000, x=1.6064–1.6068 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.64108, 16.64108] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.6708–1.6736 m | [12, 245] · inclusive interval | missing | 139.5179 ✓ | 128.2407 ✓ | 11.27724 |
| nonblack_frac · K=10000, x=1.6708–1.6736 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.6708–1.6736 m | 10 · inclusive interval | missing | 52.10659 ✓ | 56.30962 ✓ | 4.20303 |
| lum_span · K=10000, x=1.6708–1.6736 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.6708–1.6736 m | Gazebo 4.184 · rel 1e-08<br>MuJoCo 4.177 · rel 1e-08 | missing | 4.184 ✓ | 4.177 ✓ | — |
| contact · K=10000, x=1.6708–1.6736 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.6708–1.6736 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.525202 ✓ | 0.03470168 |
| gap · K=10000, x=1.6708–1.6736 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.6844, 16.6844] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.7336–1.7348 m | [12, 245] · inclusive interval | missing | 139.5202 ✓ | 128.2047 ✓ | 11.31552 |
| nonblack_frac · K=10000, x=1.7336–1.7348 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.7336–1.7348 m | 10 · inclusive interval | missing | 52.10605 ✓ | 56.30987 ✓ | 4.203817 |
| lum_span · K=10000, x=1.7336–1.7348 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.7336–1.7348 m | Gazebo 4.334 · rel 1e-08<br>MuJoCo 4.337 · rel 1e-08 | missing | 4.334 ✓ | 4.337 ✓ | — |
| contact · K=10000, x=1.7336–1.7348 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.7336–1.7348 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.545122 ✓ | 0.0546223 |
| gap · K=10000, x=1.7336–1.7348 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.71871, 16.71871] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.7992–1.8 m | [12, 245] · inclusive interval | missing | 139.5161 ✓ | 128.1524 ✓ | 11.36376 |
| nonblack_frac · K=10000, x=1.7992–1.8 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.7992–1.8 m | 10 · inclusive interval | missing | 52.10716 ✓ | 56.30819 ✓ | 4.20103 |
| lum_span · K=10000, x=1.7992–1.8 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| contact · K=10000, x=1.7992–1.8 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.7992–1.8 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.579123 ✓ | 0.08862259 |
| gap · K=10000, x=1.7992–1.8 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.77728, 16.77728] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.8636–1.8668 m | [12, 245] · inclusive interval | missing | 139.5208 ✓ | 128.0927 ✓ | 11.42817 |
| nonblack_frac · K=10000, x=1.8636–1.8668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.8636–1.8668 m | 10 · inclusive interval | missing | 52.10592 ✓ | 56.30784 ✓ | 4.201912 |
| lum_span · K=10000, x=1.8636–1.8668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.8636–1.8668 m | Gazebo 4.667 · rel 1e-08<br>MuJoCo 4.659 · rel 1e-08 | missing | 4.667 ✓ | 4.659 ✓ | — |
| contact · K=10000, x=1.8636–1.8668 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.8636–1.8668 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.573997 ✓ | 0.08349661 |
| gap · K=10000, x=1.8636–1.8668 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.76845, 16.76845] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.9268–1.9276 m | [12, 245] · inclusive interval | missing | 139.5187 ✓ | 128.0431 ✓ | 11.47554 |
| nonblack_frac · K=10000, x=1.9268–1.9276 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.9268–1.9276 m | 10 · inclusive interval | missing | 52.10647 ✓ | 56.31026 ✓ | 4.203792 |
| lum_span · K=10000, x=1.9268–1.9276 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.9268–1.9276 m | Gazebo 4.817 · rel 1e-08<br>MuJoCo 4.819 · rel 1e-08 | missing | 4.817 ✓ | 4.819 ✓ | — |
| contact · K=10000, x=1.9268–1.9276 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.9268–1.9276 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.583345 ✓ | 0.09284464 |
| gap · K=10000, x=1.9268–1.9276 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.78455, 16.78455] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=10000, x=1.992–1.9936 m | [12, 245] · inclusive interval | missing | 139.5175 ✓ | 128.0206 ✓ | 11.49689 |
| nonblack_frac · K=10000, x=1.992–1.9936 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=10000, x=1.992–1.9936 m | 10 · inclusive interval | missing | 52.10672 ✓ | 56.31163 ✓ | 4.204902 |
| lum_span · K=10000, x=1.992–1.9936 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=10000, x=1.992–1.9936 m | Gazebo 4.984 · rel 1e-08<br>MuJoCo 4.98 · rel 1e-08 | missing | 4.984 ✓ | 4.98 ✓ | — |
| contact · K=10000, x=1.992–1.9936 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=10000, x=1.992–1.9936 m | Gazebo 8.4905 · rel 0.03<br>MuJoCo 8.4985 · rel 0.03 | missing | 8.4905 ✓ | 8.52011 ✓ | 0.02961018 |
| gap · K=10000, x=1.992–1.9936 m | Gazebo [11.74451, 15.74451] · inclusive interval<br>MuJoCo [12.67563, 16.67563] · inclusive interval | missing | 13 ✓ | 14 ✓ | 1 |
| mean_lum · K=1e+06, x=0 m | [12, 245] · inclusive interval | missing | 150.4431 ✓ | 128.5975 ✓ | 21.84567 |
| nonblack_frac · K=1e+06, x=0 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0 m | 10 · inclusive interval | missing | 23.6079 ✓ | 56.25159 ✓ | 32.64369 |
| lum_span · K=1e+06, x=0 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| mean_lum · K=1e+06, x=0.06424–0.06668 m | [12, 245] · inclusive interval | missing | 150.4043 ✓ | 128.5702 ✓ | 21.83406 |
| nonblack_frac · K=1e+06, x=0.06424–0.06668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.06424–0.06668 m | 10 · inclusive interval | missing | 23.63028 ✓ | 56.24064 ✓ | 32.61037 |
| lum_span · K=1e+06, x=0.06424–0.06668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.06424–0.06668 m | Gazebo 0.1667 · rel 1e-08<br>MuJoCo 0.1606 · rel 1e-08 | missing | 0.1667 ✓ | 0.1606 ✓ | — |
| mean_lum · K=1e+06, x=0.12668–0.12852 m | [12, 245] · inclusive interval | missing | 150.4077 ✓ | 128.5582 ✓ | 21.84952 |
| nonblack_frac · K=1e+06, x=0.12668–0.12852 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.12668–0.12852 m | 10 · inclusive interval | missing | 23.6254 ✓ | 56.23919 ✓ | 32.61379 |
| lum_span · K=1e+06, x=0.12668–0.12852 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.12668–0.12852 m | Gazebo 0.3167 · rel 1e-08<br>MuJoCo 0.3213 · rel 1e-08 | missing | 0.3167 ✓ | 0.3213 ✓ | — |
| mean_lum · K=1e+06, x=0.19276–0.19336 m | [12, 245] · inclusive interval | missing | 150.4036 ✓ | 128.5464 ✓ | 21.85716 |
| nonblack_frac · K=1e+06, x=0.19276–0.19336 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.19276–0.19336 m | 10 · inclusive interval | missing | 23.63144 ✓ | 56.23638 ✓ | 32.60494 |
| lum_span · K=1e+06, x=0.19276–0.19336 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.19276–0.19336 m | Gazebo 0.4834 · rel 1e-08<br>MuJoCo 0.4819 · rel 1e-08 | missing | 0.4834 ✓ | 0.4819 ✓ | — |
| mean_lum · K=1e+06, x=0.25704–0.26 m | [12, 245] · inclusive interval | missing | 150.407 ✓ | 128.5343 ✓ | 21.87273 |
| nonblack_frac · K=1e+06, x=0.25704–0.26 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.25704–0.26 m | 10 · inclusive interval | missing | 23.62644 ✓ | 56.2346 ✓ | 32.60816 |
| lum_span · K=1e+06, x=0.25704–0.26 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.25704–0.26 m | Gazebo 0.65 · rel 1e-08<br>MuJoCo 0.6426 · rel 1e-08 | missing | 0.65 ✓ | 0.6426 ✓ | — |
| lag · K=1e+06, x=0.25704–0.26 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 0 |
| gap · K=1e+06, x=0.25704–0.26 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.32–0.32128 m | [12, 245] · inclusive interval | missing | 149.007 ✓ | 128.5221 ✓ | 20.4849 |
| nonblack_frac · K=1e+06, x=0.32–0.32128 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.32–0.32128 m | 10 · inclusive interval | missing | 30.49761 ✓ | 56.23251 ✓ | 25.7349 |
| lum_span · K=1e+06, x=0.32–0.32128 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.32–0.32128 m | Gazebo 0.8 · rel 1e-08<br>MuJoCo 0.8032 · rel 1e-08 | missing | 0.8 ✓ | 0.8032 ✓ | — |
| lag · K=1e+06, x=0.32–0.32128 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 5.551115e-14 |
| gap · K=1e+06, x=0.32–0.32128 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.38556–0.38668 m | [12, 245] · inclusive interval | missing | 146.4006 ✓ | 128.5106 ✓ | 17.89006 |
| nonblack_frac · K=1e+06, x=0.38556–0.38668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.38556–0.38668 m | 10 · inclusive interval | missing | 39.85198 ✓ | 56.23257 ✓ | 16.38059 |
| lum_span · K=1e+06, x=0.38556–0.38668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.38556–0.38668 m | Gazebo 0.9667 · rel 1e-08<br>MuJoCo 0.9639 · rel 1e-08 | missing | 0.9667 ✓ | 0.9639 ✓ | — |
| lag · K=1e+06, x=0.38556–0.38668 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 0 |
| gap · K=1e+06, x=0.38556–0.38668 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.44668–0.4498 m | [12, 245] · inclusive interval | missing | 144.6789 ✓ | 128.4989 ✓ | 16.17992 |
| nonblack_frac · K=1e+06, x=0.44668–0.4498 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.44668–0.4498 m | 10 · inclusive interval | missing | 45.47913 ✓ | 56.23068 ✓ | 10.75155 |
| lum_span · K=1e+06, x=0.44668–0.4498 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.44668–0.4498 m | Gazebo 1.1167 · rel 1e-08<br>MuJoCo 1.1245 · rel 1e-08 | missing | 1.1167 ✓ | 1.1245 ✓ | — |
| lag · K=1e+06, x=0.44668–0.4498 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 1.110223e-13 |
| gap · K=1e+06, x=0.44668–0.4498 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.51336–0.51408 m | [12, 245] · inclusive interval | missing | 142.7666 ✓ | 128.4873 ✓ | 14.27935 |
| nonblack_frac · K=1e+06, x=0.51336–0.51408 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.51336–0.51408 m | 10 · inclusive interval | missing | 50.58391 ✓ | 56.2304 ✓ | 5.646492 |
| lum_span · K=1e+06, x=0.51336–0.51408 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.51336–0.51408 m | Gazebo 1.2834 · rel 1e-08<br>MuJoCo 1.2852 · rel 1e-08 | missing | 1.2834 ✓ | 1.2852 ✓ | — |
| lag · K=1e+06, x=0.51336–0.51408 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 2.220446e-13 |
| gap · K=1e+06, x=0.51336–0.51408 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.57832–0.58 m | [12, 245] · inclusive interval | missing | 140.8435 ✓ | 128.4677 ✓ | 12.37577 |
| nonblack_frac · K=1e+06, x=0.57832–0.58 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.57832–0.58 m | 10 · inclusive interval | missing | 51.98364 ✓ | 56.23658 ✓ | 4.252943 |
| lum_span · K=1e+06, x=0.57832–0.58 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.57832–0.58 m | Gazebo 1.45 · rel 1e-08<br>MuJoCo 1.4458 · rel 1e-08 | missing | 1.45 ✓ | 1.4458 ✓ | — |
| lag · K=1e+06, x=0.57832–0.58 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 0 |
| gap · K=1e+06, x=0.57832–0.58 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.64–0.6426 m | [12, 245] · inclusive interval | missing | 139.1076 ✓ | 128.4344 ✓ | 10.67325 |
| nonblack_frac · K=1e+06, x=0.64–0.6426 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.64–0.6426 m | 10 · inclusive interval | missing | 51.99717 ✓ | 56.23603 ✓ | 4.238856 |
| lum_span · K=1e+06, x=0.64–0.6426 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.64–0.6426 m | Gazebo 1.6 · rel 1e-08<br>MuJoCo 1.6065 · rel 1e-08 | missing | 1.6 ✓ | 1.6065 ✓ | — |
| lag · K=1e+06, x=0.64–0.6426 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 2.220446e-13 |
| gap · K=1e+06, x=0.64–0.6426 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.70668–0.70684 m | [12, 245] · inclusive interval | missing | 138.0034 ✓ | 128.4411 ✓ | 9.562347 |
| nonblack_frac · K=1e+06, x=0.70668–0.70684 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.70668–0.70684 m | 10 · inclusive interval | missing | 51.99903 ✓ | 56.2446 ✓ | 4.24557 |
| lum_span · K=1e+06, x=0.70668–0.70684 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.70668–0.70684 m | Gazebo 1.7667 · rel 1e-08<br>MuJoCo 1.7671 · rel 1e-08 | missing | 1.7667 ✓ | 1.7671 ✓ | — |
| lag · K=1e+06, x=0.70668–0.70684 m | 0.8 · rel 0.03 | missing | 0.8 ✓ | 0.8 ✓ | 0 |
| gap · K=1e+06, x=0.70668–0.70684 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=0.77108–0.77336 m | [12, 245] · inclusive interval | missing | 138.9153 ✓ | 128.3948 ✓ | 10.52047 |
| nonblack_frac · K=1e+06, x=0.77108–0.77336 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.77108–0.77336 m | 10 · inclusive interval | missing | 52.02496 ✓ | 56.27165 ✓ | 4.246686 |
| lum_span · K=1e+06, x=0.77108–0.77336 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.77108–0.77336 m | Gazebo 1.9334 · rel 1e-08<br>MuJoCo 1.9277 · rel 1e-08 | missing | 1.9334 ✓ | 1.9277 ✓ | — |
| mean_lum · K=1e+06, x=0.83336–0.83536 m | [12, 245] · inclusive interval | missing | 139.9484 ✓ | 128.3823 ✓ | 11.56605 |
| nonblack_frac · K=1e+06, x=0.83336–0.83536 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.83336–0.83536 m | 10 · inclusive interval | missing | 52.02593 ✓ | 56.28459 ✓ | 4.258661 |
| lum_span · K=1e+06, x=0.83336–0.83536 m | [40, 255] · inclusive interval | missing | 119 ✓ | 152 ✓ | 33 |
| sample_time · K=1e+06, x=0.83336–0.83536 m | Gazebo 2.0834 · rel 1e-08<br>MuJoCo 2.0884 · rel 1e-08 | missing | 2.0834 ✓ | 2.0884 ✓ | — |
| mean_lum · K=1e+06, x=0.8996–0.9 m | [12, 245] · inclusive interval | missing | 139.9457 ✓ | 128.4114 ✓ | 11.53425 |
| nonblack_frac · K=1e+06, x=0.8996–0.9 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.8996–0.9 m | 10 · inclusive interval | missing | 52.02654 ✓ | 56.28447 ✓ | 4.257923 |
| lum_span · K=1e+06, x=0.8996–0.9 m | [40, 255] · inclusive interval | missing | 119 ✓ | 173 ✓ | 54 |
| mean_lum · K=1e+06, x=0.96388–0.96668 m | [12, 245] · inclusive interval | missing | 139.945 ✓ | 128.435 ✓ | 11.50998 |
| nonblack_frac · K=1e+06, x=0.96388–0.96668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=0.96388–0.96668 m | 10 · inclusive interval | missing | 52.02676 ✓ | 56.28565 ✓ | 4.258892 |
| lum_span · K=1e+06, x=0.96388–0.96668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=0.96388–0.96668 m | Gazebo 2.4167 · rel 1e-08<br>MuJoCo 2.4097 · rel 1e-08 | missing | 2.4167 ✓ | 2.4097 ✓ | — |
| mean_lum · K=1e+06, x=1.02668–1.02812 m | [12, 245] · inclusive interval | missing | 139.9483 ✓ | 128.4377 ✓ | 11.51054 |
| nonblack_frac · K=1e+06, x=1.02668–1.02812 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.02668–1.02812 m | 10 · inclusive interval | missing | 52.0259 ✓ | 56.2875 ✓ | 4.261604 |
| lum_span · K=1e+06, x=1.02668–1.02812 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.02668–1.02812 m | Gazebo 2.5667 · rel 1e-08<br>MuJoCo 2.5703 · rel 1e-08 | missing | 2.5667 ✓ | 2.5703 ✓ | — |
| contact · K=1e+06, x=1.02668–1.02812 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.02668–1.02812 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8023361 ✓ | 0.002568854 |
| gap · K=1e+06, x=1.02668–1.02812 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.0924–1.09336 m | [12, 245] · inclusive interval | missing | 139.9431 ✓ | 128.4289 ✓ | 11.51422 |
| nonblack_frac · K=1e+06, x=1.0924–1.09336 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.0924–1.09336 m | 10 · inclusive interval | missing | 52.02729 ✓ | 56.28229 ✓ | 4.255009 |
| lum_span · K=1e+06, x=1.0924–1.09336 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.0924–1.09336 m | Gazebo 2.7334 · rel 1e-08<br>MuJoCo 2.731 · rel 1e-08 | missing | 2.7334 ✓ | 2.731 ✓ | — |
| contact · K=1e+06, x=1.0924–1.09336 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.0924–1.09336 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8031471 ✓ | 0.001757852 |
| gap · K=1e+06, x=1.0924–1.09336 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.15336–1.15664 m | [12, 245] · inclusive interval | missing | 139.9477 ✓ | 128.4164 ✓ | 11.53124 |
| nonblack_frac · K=1e+06, x=1.15336–1.15664 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.15336–1.15664 m | 10 · inclusive interval | missing | 52.02602 ✓ | 56.28321 ✓ | 4.257193 |
| lum_span · K=1e+06, x=1.15336–1.15664 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.15336–1.15664 m | Gazebo 2.8834 · rel 1e-08<br>MuJoCo 2.8916 · rel 1e-08 | missing | 2.8834 ✓ | 2.8916 ✓ | — |
| contact · K=1e+06, x=1.15336–1.15664 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.15336–1.15664 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8021758 ✓ | 0.002729168 |
| gap · K=1e+06, x=1.15336–1.15664 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.22–1.22092 m | [12, 245] · inclusive interval | missing | 139.9461 ✓ | 128.4036 ✓ | 11.54249 |
| nonblack_frac · K=1e+06, x=1.22–1.22092 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.22–1.22092 m | 10 · inclusive interval | missing | 52.02648 ✓ | 56.28592 ✓ | 4.259436 |
| lum_span · K=1e+06, x=1.22–1.22092 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.22–1.22092 m | Gazebo 3.05 · rel 1e-08<br>MuJoCo 3.0523 · rel 1e-08 | missing | 3.05 ✓ | 3.0523 ✓ | — |
| contact · K=1e+06, x=1.22–1.22092 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.22–1.22092 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8133017 ✓ | 0.008396715 |
| gap · K=1e+06, x=1.22–1.22092 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.28516–1.28668 m | [12, 245] · inclusive interval | missing | 139.9467 ✓ | 128.3862 ✓ | 11.56043 |
| nonblack_frac · K=1e+06, x=1.28516–1.28668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.28516–1.28668 m | 10 · inclusive interval | missing | 52.02637 ✓ | 56.29224 ✓ | 4.265869 |
| lum_span · K=1e+06, x=1.28516–1.28668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.28516–1.28668 m | Gazebo 3.2167 · rel 1e-08<br>MuJoCo 3.2129 · rel 1e-08 | missing | 3.2167 ✓ | 3.2129 ✓ | — |
| contact · K=1e+06, x=1.28516–1.28668 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.28516–1.28668 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8013981 ✓ | 0.003506948 |
| gap · K=1e+06, x=1.28516–1.28668 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.34668–1.3494 m | [12, 245] · inclusive interval | missing | 139.9448 ✓ | 128.3712 ✓ | 11.57356 |
| nonblack_frac · K=1e+06, x=1.34668–1.3494 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.34668–1.3494 m | 10 · inclusive interval | missing | 52.02682 ✓ | 56.2986 ✓ | 4.271781 |
| lum_span · K=1e+06, x=1.34668–1.3494 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.34668–1.3494 m | Gazebo 3.3667 · rel 1e-08<br>MuJoCo 3.3735 · rel 1e-08 | missing | 3.3667 ✓ | 3.3735 ✓ | — |
| contact · K=1e+06, x=1.34668–1.3494 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.34668–1.3494 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.804082 ✓ | 0.000823001 |
| gap · K=1e+06, x=1.34668–1.3494 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.41336–1.41368 m | [12, 245] · inclusive interval | missing | 139.9457 ✓ | 128.3428 ✓ | 11.6029 |
| nonblack_frac · K=1e+06, x=1.41336–1.41368 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.41336–1.41368 m | 10 · inclusive interval | missing | 52.02656 ✓ | 56.30389 ✓ | 4.277323 |
| lum_span · K=1e+06, x=1.41336–1.41368 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.41336–1.41368 m | Gazebo 3.5334 · rel 1e-08<br>MuJoCo 3.5342 · rel 1e-08 | missing | 3.5334 ✓ | 3.5342 ✓ | — |
| contact · K=1e+06, x=1.41336–1.41368 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.41336–1.41368 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8024099 ✓ | 0.002495124 |
| gap · K=1e+06, x=1.41336–1.41368 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.47792–1.48 m | [12, 245] · inclusive interval | missing | 139.9494 ✓ | 128.3137 ✓ | 11.63571 |
| nonblack_frac · K=1e+06, x=1.47792–1.48 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.47792–1.48 m | 10 · inclusive interval | missing | 52.02562 ✓ | 56.30264 ✓ | 4.277019 |
| lum_span · K=1e+06, x=1.47792–1.48 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.47792–1.48 m | Gazebo 3.7 · rel 1e-08<br>MuJoCo 3.6948 · rel 1e-08 | missing | 3.7 ✓ | 3.6948 ✓ | — |
| contact · K=1e+06, x=1.47792–1.48 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.47792–1.48 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8040242 ✓ | 0.0008807773 |
| gap · K=1e+06, x=1.47792–1.48 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.54–1.5422 m | [12, 245] · inclusive interval | missing | 139.9433 ✓ | 128.287 ✓ | 11.65633 |
| nonblack_frac · K=1e+06, x=1.54–1.5422 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.54–1.5422 m | 10 · inclusive interval | missing | 52.02721 ✓ | 56.30706 ✓ | 4.279854 |
| lum_span · K=1e+06, x=1.54–1.5422 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.54–1.5422 m | Gazebo 3.85 · rel 1e-08<br>MuJoCo 3.8555 · rel 1e-08 | missing | 3.85 ✓ | 3.8555 ✓ | — |
| contact · K=1e+06, x=1.54–1.5422 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.54–1.5422 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8024249 ✓ | 0.002480131 |
| gap · K=1e+06, x=1.54–1.5422 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.60644–1.60668 m | [12, 245] · inclusive interval | missing | 139.9485 ✓ | 128.2642 ✓ | 11.68438 |
| nonblack_frac · K=1e+06, x=1.60644–1.60668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.60644–1.60668 m | 10 · inclusive interval | missing | 52.02586 ✓ | 56.30713 ✓ | 4.281277 |
| lum_span · K=1e+06, x=1.60644–1.60668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.60644–1.60668 m | Gazebo 4.0167 · rel 1e-08<br>MuJoCo 4.0161 · rel 1e-08 | missing | 4.0167 ✓ | 4.0161 ✓ | — |
| contact · K=1e+06, x=1.60644–1.60668 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.60644–1.60668 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8021543 ✓ | 0.002750679 |
| gap · K=1e+06, x=1.60644–1.60668 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.67072–1.67336 m | [12, 245] · inclusive interval | missing | 139.9467 ✓ | 128.2377 ✓ | 11.70904 |
| nonblack_frac · K=1e+06, x=1.67072–1.67336 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.67072–1.67336 m | 10 · inclusive interval | missing | 52.0263 ✓ | 56.30902 ✓ | 4.282722 |
| lum_span · K=1e+06, x=1.67072–1.67336 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.67072–1.67336 m | Gazebo 4.1834 · rel 1e-08<br>MuJoCo 4.1768 · rel 1e-08 | missing | 4.1834 ✓ | 4.1768 ✓ | — |
| contact · K=1e+06, x=1.67072–1.67336 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.67072–1.67336 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8023977 ✓ | 0.002507346 |
| gap · K=1e+06, x=1.67072–1.67336 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.73336–1.73496 m | [12, 245] · inclusive interval | missing | 139.9467 ✓ | 128.1985 ✓ | 11.74817 |
| nonblack_frac · K=1e+06, x=1.73336–1.73496 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.73336–1.73496 m | 10 · inclusive interval | missing | 52.02636 ✓ | 56.3093 ✓ | 4.282946 |
| lum_span · K=1e+06, x=1.73336–1.73496 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.73336–1.73496 m | Gazebo 4.3334 · rel 1e-08<br>MuJoCo 4.3374 · rel 1e-08 | missing | 4.3334 ✓ | 4.3374 ✓ | — |
| contact · K=1e+06, x=1.73336–1.73496 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.73336–1.73496 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8041711 ✓ | 0.0007339454 |
| gap · K=1e+06, x=1.73336–1.73496 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.79924–1.8 m | [12, 245] · inclusive interval | missing | 139.9464 ✓ | 128.1452 ✓ | 11.80124 |
| nonblack_frac · K=1e+06, x=1.79924–1.8 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.79924–1.8 m | 10 · inclusive interval | missing | 52.02638 ✓ | 56.30799 ✓ | 4.281614 |
| lum_span · K=1e+06, x=1.79924–1.8 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| contact · K=1e+06, x=1.79924–1.8 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.79924–1.8 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8022705 ✓ | 0.002634494 |
| gap · K=1e+06, x=1.79924–1.8 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.86348–1.86668 m | [12, 245] · inclusive interval | missing | 139.9449 ✓ | 128.0831 ✓ | 11.86185 |
| nonblack_frac · K=1e+06, x=1.86348–1.86668 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.86348–1.86668 m | 10 · inclusive interval | missing | 52.02675 ✓ | 56.30899 ✓ | 4.282238 |
| lum_span · K=1e+06, x=1.86348–1.86668 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.86348–1.86668 m | Gazebo 4.6667 · rel 1e-08<br>MuJoCo 4.6587 · rel 1e-08 | missing | 4.6667 ✓ | 4.6587 ✓ | — |
| contact · K=1e+06, x=1.86348–1.86668 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.86348–1.86668 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8097494 ✓ | 0.004844371 |
| gap · K=1e+06, x=1.86348–1.86668 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.92668–1.92776 m | [12, 245] · inclusive interval | missing | 139.9489 ✓ | 128.0391 ✓ | 11.90972 |
| nonblack_frac · K=1e+06, x=1.92668–1.92776 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.92668–1.92776 m | 10 · inclusive interval | missing | 52.02577 ✓ | 56.3104 ✓ | 4.28463 |
| lum_span · K=1e+06, x=1.92668–1.92776 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.92668–1.92776 m | Gazebo 4.8167 · rel 1e-08<br>MuJoCo 4.8194 · rel 1e-08 | missing | 4.8167 ✓ | 4.8194 ✓ | — |
| contact · K=1e+06, x=1.92668–1.92776 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.92668–1.92776 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8092133 ✓ | 0.004308283 |
| gap · K=1e+06, x=1.92668–1.92776 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| mean_lum · K=1e+06, x=1.992–1.99336 m | [12, 245] · inclusive interval | missing | 139.9434 ✓ | 128.018 ✓ | 11.92544 |
| nonblack_frac · K=1e+06, x=1.992–1.99336 m | [0.5, 1] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| channel_std · K=1e+06, x=1.992–1.99336 m | 10 · inclusive interval | missing | 52.02715 ✓ | 56.31131 ✓ | 4.284163 |
| lum_span · K=1e+06, x=1.992–1.99336 m | [40, 255] · inclusive interval | missing | 119 ✓ | 175 ✓ | 56 |
| sample_time · K=1e+06, x=1.992–1.99336 m | Gazebo 4.9834 · rel 1e-08<br>MuJoCo 4.98 · rel 1e-08 | missing | 4.9834 ✓ | 4.98 ✓ | — |
| contact · K=1e+06, x=1.992–1.99336 m | True · required | missing | True ✓ | True ✓ | — |
| lag · K=1e+06, x=1.992–1.99336 m | Gazebo 0.804905 · rel 0.03<br>MuJoCo 0.804985 · rel 0.03 | missing | 0.804905 ✓ | 0.8022752 ✓ | 0.002629847 |
| gap · K=1e+06, x=1.992–1.99336 m | [-1, 2] · inclusive interval | missing | 1 ✓ | 1 ✓ | 0 |
| Law verdict | | **FAIL** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-viz-trace.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/D1-viz.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/D1-viz.md) · [gazebo video](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/artifacts/D1-side-by-side.mp4) · [gazebo frame](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/artifacts/D1-10000-08.png) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/D1-viz.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/D1-viz.md) · [mujoco video](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/artifacts/D1-viz.mp4) · [mujoco frame](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/artifacts/D1-frames/D1-1e+04-00.png)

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
| mean_lum | [12, 245] · inclusive interval | 147.2198 ✓ | 162.0797 ✓ | 88.74539 ✓ | 73.33434 |
| nonblack_frac | [0.5, 1] · inclusive interval | 1 ✓ | 1 ✓ | 0.5986198 ✓ | 0.4013802 |
| channel_std | 10 · inclusive interval | 32.83087 ✓ | 26.85481 ✓ | 84.10057 ✓ | 57.24576 |
| lum_span | [40, 255] · inclusive interval | 177.6798 ✓ | 137 ✓ | 221.8068 ✓ | 84.8068 |
| pose_mast | [0, 0.002] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| dims_mast | [0, 0.01] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| ndc_mast | True · required | missing | True ✓ | True ✓ | — |
| pose_fork_left | [0, 0.002] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| dims_fork_left | [0, 0.01] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| ndc_fork_left | True · required | missing | True ✓ | True ✓ | — |
| pose_fork_right | [0, 0.002] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| dims_fork_right | [0, 0.01] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| ndc_fork_right | True · required | missing | True ✓ | True ✓ | — |
| Law verdict | | **PASS** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/209-visual-metric.json) · [isaac frame](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/visual_metric_frame.png) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/209.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/209.md) · [gazebo frame](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/artifacts/209-frame.png) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/209.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/209.md) · [mujoco frame](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/artifacts/209-frame.png)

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

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/94-modela-stability.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/94.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/94.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/94.json) · [mujoco line charts](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/94.md)

## C-221-artic · Articulated seam at 60 Hz

Stable follow ratio near 1, with rigid internal links.

**Agreement** differs — Isaac 6.2.0 reports a backend kinematic-target error before measuring the seam. Gazebo's impulse lane follows at 1.0 in an informational lane without a law verdict. MuJoCo's articulated weld follows with finite seam give and rigid internal links.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| backend execution | measured articulated seam · complete run | Exception: Failed to set rigid body kinematic targets in backend ✗ | missing | missing | — |
| follow ratio at 1 kg | 1 · rel 0.001 | missing | 1 ✓ | 1 ✓ | 9.545871e-10 |
| static seam give at 1 kg (m) | None · observational | missing | 0 N/A | 0.0006510874 N/A | 0.0006510874 |
| follow ratio at 10 kg | 1 · rel 0.001 | missing | 1 ✓ | 1 ✓ | 2.341605e-11 |
| static seam give at 10 kg (m) | None · observational | missing | 0 N/A | 0.0006490466 N/A | 0.0006490466 |
| follow ratio at 100 kg | 1 · rel 0.001 | missing | 1 ✓ | 1 ✓ | 3.660861e-11 |
| static seam give at 100 kg (m) | None · observational | missing | 0 N/A | 0.0006489093 N/A | 0.0006489093 |
| follow ratio at 1000 kg | 1 · rel 0.001 | missing | 1 ✓ | 1 ✓ | 3.191891e-13 |
| static seam give at 1000 kg (m) | None · observational | missing | 0 N/A | 0.0006496287 N/A | 0.0006496287 |
| acceptance | None · Informational Isaac-matched lane | missing | — N/A | missing | — |
| stable_and_follows | — | missing | missing | — ✓ | — |
| rigid_internal_link | — | missing | missing | — ✓ | — |
| Law verdict | | **ERROR** | **N/A (informational)** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-artic.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/C-221-artic.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/C-221-artic.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/C-221-artic.json)

## A-212-load · Load precision (#184)

Droop = (10.1 kg)g/k and mean contact force = (10 kg)g, both within 2%.

**Agreement** agrees — measured droop meets the 2% law in all three engines. Isaac records nominal payload weight only, while the ports measure contact force.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| droop_100000 | 0.99081 · rel 0.02 | 0.9923756 ✓ | 0.99081 ✓ | 0.99081 ✓ | 0.001565612 |
| droop_5000 | 19.8162 · rel 0.02 | 19.72141 ✓ | 19.8162 ✓ | 19.8162 ✓ | 0.0947933 |
| contact_force_100000 | 98.1 · rel 0.02 | missing | 98.1 ✓ | 98.1 ✓ | 2.984279e-13 |
| contact_force_5000 | 98.1 · rel 0.02 | missing | 98.1 ✓ | 98.1 ✓ | 2.131628e-13 |
| steady_abs_payload_gap_100000 | [0, 1] · inclusive interval | missing | 4.827387e-06 ✓ | missing | — |
| steady_abs_payload_gap_5000 | [0, 1] · inclusive interval | missing | 2.525983e-06 ✓ | missing | — |
| payload_gap_100000 | -4.95405 · rel 0.02 | missing | missing | -4.95405 ✓ | — |
| payload_gap_5000 | -4.95405 · rel 0.02 | missing | missing | -4.95405 ✓ | — |
| Law verdict | | **PASS (droop only)** | **PASS** | **PASS** | |

[isaac JSON](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/184-precision-load.json) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/A-212-load.json) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/A-212-load.json)

## planar-drive · Planar chassis twist

Integrate the world-frame straight and body-frame arc twists for four seconds at 60 Hz. Position error ≤ 1 cm, heading error ≤ 1 µrad.

**Agreement** Isaac data pending (paused) — Isaac supplies a straight-command implementation, but the pinned evidence supplies no time-stamped poses or timed endpoint. Gazebo integrates the exact planar increment and the MuJoCo arc uses discrete increments (hypothesis for the observed endpoint gap).

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| world_translation_position_error_m | [0, 0.01] · inclusive interval | missing | 3.333334e-10 ✓ | 0 ✓ | 3.333334e-10 |
| world_translation_heading_error_rad | [0, 1e-06] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| world_translation_linear_error_mps | [0, 1e-06] · inclusive interval | missing | 2.05e-08 ✓ | 0 ✓ | 2.05e-08 |
| world_translation_angular_error_radps | [0, 1e-06] · inclusive interval | missing | 0 ✓ | 0 ✓ | 0 |
| body_arc_position_error_m | [0, 0.01] · inclusive interval | missing | 3.333327e-10 ✓ | 0.007012265 ✓ | 0.007012265 |
| body_arc_heading_error_rad | [0, 1e-06] · inclusive interval | missing | 3.416667e-10 ✓ | 0 ✓ | 3.416667e-10 |
| body_arc_linear_error_mps | [0, 1e-06] · inclusive interval | missing | 2.049996e-08 ✓ | 0 ✓ | 2.049996e-08 |
| body_arc_angular_error_radps | [0, 1e-06] · inclusive interval | missing | 2.05e-08 ✓ | 5.551115e-17 ✓ | 2.05e-08 |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[isaac command source](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone_l2.py) · [gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/planar-drive.json) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/planar-drive.json)

## planar-cmd-vel · Planar chassis ROS command path

Track the straight and arc ROS commands at 60 Hz for four seconds and apply each engine’s recorded bounds for position, heading, and its additional observables.

**Agreement** Isaac data pending (paused) — Isaac has no timed ROS tracking trace in the pinned evidence. Gazebo and MuJoCo pass their own ROS bounds. Gazebo measures vertical drift and MuJoCo measures linear and angular velocity errors.

| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |
|---|---|---|---|---|---|
| straight position | Gazebo 0.025 · strict upper bound<br>MuJoCo [0, 0.01] · inclusive interval | missing | 0.008333413 ✓ | 0 ✓ | 0.008333413 |
| straight heading | Gazebo 0.02 · strict upper bound<br>MuJoCo [0, 1e-06] · inclusive interval | missing | 2.880035e-34 ✓ | 0 ✓ | 2.880035e-34 |
| arc position | Gazebo 0.025 · strict upper bound<br>MuJoCo [0, 0.01] · inclusive interval | missing | 0.01471466 ✓ | 0.007012265 ✓ | 0.007702398 |
| arc heading | Gazebo 0.02 · strict upper bound<br>MuJoCo [0, 1e-06] · inclusive interval | missing | 0.008333413 ✓ | 0 ✓ | 0.008333413 |
| straight settled contact samples | 15 · rel 0 | missing | 15 ✓ | missing | — |
| straight settled speed | 0.01 · strict upper bound | missing | 0.0009995742 ✓ | missing | — |
| straight settled height error | 0.002 · strict upper bound | missing | 0.001650253 ✓ | missing | — |
| straight command contact samples | 240 · rel 0 | missing | 240 ✓ | missing | — |
| straight command height error | 0.002 · strict upper bound | missing | 0.001419413 ✓ | missing | — |
| straight command publications | 40 · rel 0 | missing | 40 ✓ | missing | — |
| straight maximum publication period error | 0.01666667 · strict upper bound | missing | 4e-09 ✓ | missing | — |
| arc settled contact samples | 15 · rel 0 | missing | 15 ✓ | missing | — |
| arc settled speed | 0.01 · strict upper bound | missing | 0.0009995742 ✓ | missing | — |
| arc settled height error | 0.002 · strict upper bound | missing | 0.001650253 ✓ | missing | — |
| arc command contact samples | 240 · rel 0 | missing | 240 ✓ | missing | — |
| arc command height error | 0.002 · strict upper bound | missing | 0.001419413 ✓ | missing | — |
| arc command publications | 40 · rel 0 | missing | 40 ✓ | missing | — |
| arc maximum publication period error | 0.01666667 · strict upper bound | missing | 4e-09 ✓ | missing | — |
| world_translation_linear_error_mps | [0, 1e-06] · inclusive interval | missing | missing | 0 ✓ | — |
| world_translation_angular_error_radps | [0, 1e-06] · inclusive interval | missing | missing | 0 ✓ | — |
| body_arc_linear_error_mps | [0, 1e-06] · inclusive interval | missing | missing | 0 ✓ | — |
| body_arc_angular_error_radps | [0, 1e-06] · inclusive interval | missing | missing | 5.551115e-17 ✓ | — |
| Law verdict | | **N/A** | **PASS** | **PASS** | |

[gazebo JSON](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/test/results/planar-cmd-vel.json) · [gazebo line charts](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/0e60b50c5f3069e461a5481d7ab65af372b36667/doc/experiments/charts/planar-cmd-vel.md) · [mujoco JSON](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/test/results/planar-cmd-vel.json) · [MuJoCo line chart](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/3bb3b2360645a34744800297b6d9762818f9b862/doc/experiments/charts/planar-cmd-vel.svg)
