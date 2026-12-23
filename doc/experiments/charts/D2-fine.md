# D2 fine-timestep carry

At **1,000,000 N/m**, both MuJoCo lanes retain the cargo and finish motion within 10 mm. The step-start lane fails during the stationary command. Persistent carrier oscillation shifts the lag by **−31.420 mm** over two seconds of settling. The final verdict depends on settle duration.

The [Isaac archive](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/test/.l25-dynamic-carry-finedt.json) uses a 0.004166667 s step, 240 warmup steps, 1,200 motion steps and 480 settling steps. A 1 kg carrier moves a 1 kg payload over 4.68750075 m with friction coefficient 0.5 and acceleration magnitude 0.75 m/s². Both sweeps enable feed-forward. Step start uses `v(t)` and step end uses `v(t+dt)` for implicitfast damping.

## Delivery

[Isaac’s rule](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/src/script/exp_l25_dynamic_interaction.py#L837) requires final cargo height above 0.45 m and absolute lag below 10 mm. Positive lag means the cargo trails the carrier. All lags are in mm.

| Stiffness (N/m) | Isaac lag | MuJoCo start lag | MuJoCo end lag | Isaac delivery | MuJoCo start (10 mm) | MuJoCo end (10 mm) | Retained (start / end / Isaac) |
|---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| 10,000 | -0.001 | 0.006 | 0.006 | Pass | Pass | Pass | Yes / Yes / Yes |
| 100,000 | +18.700 | 0.006 | 0.006 | Fail | Pass | Pass | Yes / Yes / Yes |
| 1,000,000 | +151.482 | -30.044 | -1.362 | Fail | Fail after 2 s of oscillation | Pass | Yes / Yes / Yes |
| 10,000,000 | +243.720 | Unstable | Unstable | Fail | N/A | N/A | No / No / Yes |

Both MuJoCo runs at 10,000,000 N/m triggered solver resets. The plots exclude those points and the JSON records null archive verdicts. The separate 1 mm step-end regression check yields Pass, Pass, Fail and N/A in ascending stiffness order. The JSON aggregate is false. The driver exits successfully when it reproduces that pattern.

## Motion end and settle

Each pair gives step start / step end. Motion-end lag uses refreshed poses immediately after step 1,200. Drift is final lag minus motion-end lag. The last column measures absolute carrier speed over the final second.

| Stiffness (N/m) | Motion-end lag (mm) | Settle drift (mm) | Peak late speed (mm/s) | Isaac phase data |
|---:|---:|---:|---:|:---|
| 10,000 | 0.001 / 0.001 | 0.006 / 0.006 | <0.001 / <0.001 | Isaac data pending (paused) |
| 100,000 | -0.011 / -0.011 | 0.017 / 0.017 | <0.001 / <0.001 | Isaac data pending (paused) |
| 1,000,000 | 1.376 / -1.122 | -31.420 / -0.239 | 3.479 / 2.410 | Isaac data pending (paused) |
| 10,000,000 | — | — | — | Isaac data pending (paused) |

Both 1,000,000 N/m lanes are marginally stable. `solver_health` reports `oscillating` when carrier velocity exceeds +1 and falls below −1 mm/s in each quarter of the last second.

## Payload damping

The primary sweeps use [Isaac’s 0.05 linear damping](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/src/script/exp_l25_dynamic_interaction.py#L629) on all three translation axes of the 1 kg payload. Angular damping is zero. The JSON includes a second pair of sweeps under `zero_damping`. With damping disabled, the start / end lags round to zero at 10,000 and 100,000 N/m and reach −29.859 / −5.154 mm at 1,000,000 N/m. The highest stiffness still resets. Damping changes the size of the errors but leaves the delivery verdicts unchanged.

## Tracking and cargo excursion

The archive compares the post-step pose at t+dt with the command at t. One step at peak speed covers 7.813 mm. Same-instant error uses the command at t+dt. Excursion is the largest absolute change in cargo position relative to the carrier during motion. All values are peaks in mm.

| Stiffness (N/m) | Isaac tracking | MuJoCo tracking (start / end) | MuJoCo same instant (start / end) | MuJoCo excursion (start / end) | Isaac same instant and excursion |
|---:|---:|---:|---:|---:|:---|
| 10,000 | 3.881 | 7.862 / 7.798 | 0.202 / 0.129 | 6.466 / 6.457 | Isaac data pending (paused) |
| 100,000 | 3.627 | 7.818 / 7.803 | 0.049 / 0.017 | 20.550 / 20.524 | Isaac data pending (paused) |
| 1,000,000 | 2.893 | 7.808 / 7.801 | 0.013 / 0.011 | 27.313 / 28.208 | Isaac data pending (paused) |
| 10,000,000 | 1.181 | — / — | — / — | — / — | Isaac data pending (paused) |

Mean absolute tracking error in mm uses motion steps 180–479 (zero-based) for the acceleration plateau and all 480 settle steps. MuJoCo pairs give step start / step end.

| Stiffness (N/m) | Isaac plateau | MuJoCo plateau | Isaac settle | MuJoCo settle |
|---:|---:|---:|---:|---:|
| 10,000 | 1.943 | 4.111 / 4.173 | 0.00297 | 0.00193 / 0.00128 |
| 100,000 | 1.984 | 4.271 / 4.291 | 0.00052 | 0.00020 / 0.00008 |
| 1,000,000 | 1.589 | 4.292 / 4.298 | 0.00029 | 0.00677 / 0.00546 |
| 10,000,000 | 0.649 | — | 0.00028 | — |

The measurement and recording ran locally on WSL2 with MuJoCo 3.12.0, GPU `NVIDIA GeForce RTX 5070 Ti` and EGL GL_RENDERER `D3D12 (NVIDIA GeForce RTX 5070 Ti)`. Measurement commit `2f0c9f82dd07c726641cc531d5a8ec16c54f04a6` and image `ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c` identify the run. No ROS 2 or new Isaac run was involved.

![Peak carrier tracking error by stiffness](D2-fine-tracking.png)

![Signed final cargo lag by stiffness](D2-fine-lag.png)

![Peak in-transit cargo displacement by stiffness](D2-fine-slip.png)

## Reproduction

Set `PHYSICS_GIT_SHA` to the source commit and `PHYSICS_IMAGE` to the full rc2 image reference above. Supply `PHYSICS_HOST`, `PHYSICS_GPU` and `PHYSICS_RENDERER` from the running environment.

```sh
python src/script/exp_l25_dynamic_interaction.py --mode carry-fine --out test/results/D2-fine.json
python tools/plot_results.py test/results/D2-fine.json --isaac test/isaac_ref/D2-l25-carry-finedt.json --out-dir doc/experiments/charts
python -m tools.record_law_videos D2-fine --out-dir "$VIDEO_DIR"
```

[MuJoCo measurements](../../../test/results/D2-fine.json) · [Source frame hashes](../../../test/results/artifacts/D2-fine.source-sha256.txt)
