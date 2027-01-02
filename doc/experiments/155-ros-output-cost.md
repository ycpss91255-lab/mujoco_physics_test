# Marginal ROS 2 output cost

**At 60 Hz, joints, odometry/TF and IMU together added 1.1756 to 1.2479 ms/step across four launch medians.** RGB alone cost **132.8634 to 152.5446 ms/step** and all four callbacks **136.2881 to 153.1541 ms/step** over the same number of launches. The CPU renderer missed real time with RGB enabled. All four achieved **6.95/6.95 Hz** published/received per topic.

All measurements and recording ran on **cr-server-004**, 12 logical CPUs, with Mesa EGL **`llvmpipe (LLVM 20.1.2, 256 bits)`**, four llvmpipe workers, MuJoCo 3.12.0 and ROS 2 Jazzy. This replaces the local D3D12 / RTX 5070 Ti plan and all earlier local measurements. The [reproduction guide](../reproduce/155.md) includes the commands, aggregation and video checks.

## Analog

The [Isaac handoff](https://github.com/ycpss91255-lab/isaac_physics_test/issues/37) and [benchmark](https://github.com/ycpss91255-lab/isaac/issues/385) compare no consumer with an empty OutputHub callback. The [pinned runner](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/test/integration/pytest/_output_cost_runner.py) times uncapped Kit updates. Here a paced MuJoCo loop keeps endpoints matched and enables rclpy publishers. The difference includes sensor production, message preparation and publishing. A second process measures delivery latency. Both use Jetbot, the same seven workload definitions, 30 wall seconds of warm-up per state, three repeats and 600 timed steps per state in five block pairs. MuJoCo reverses the order every other pair.

Isaac used a GPU and a sky-facing RGB camera. MuJoCo uses CPU rendering and a tracking view of the converted #132 Jetbot. Camera values compare different renderers, viewpoints and APIs. The [Isaac archive](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/doc/test/output-api-cost.md) flags all five shared-host means as contaminated and predating the USD sensor migration. The [prototype](https://github.com/ycpss91255-lab/isaac/issues/365) had one contaminated RGB 640 observation and a contended joints + IMU run. Its noise floor was 0.010–0.011 ms. No new Isaac runs were made.

## Decisions

- Reverse the order every other pair to reduce bias from drift during a run. Isaac starts every pair with the baseline.
- Pace steps to wall time so the receiver sees the requested cadence when feasible. Time active work only so idle sleep cannot mask publication cost. Isaac measures uncapped updates.
- Track the Jetbot to show motion in the measured payloads. Isaac's sky-facing view has different scene complexity.
- Measure camera noise in separate launches with the same framebuffer to avoid repeating a long zero-output control in every render launch. The short 60 Hz camera cases use the zero-output control from the separate non-camera sweep. Each enabled block still has its own paired baseline.
- Use four launches per workload at least ten minutes apart because three repeats in one process can miss variation between launches. Report the full range of launch medians.
- Apply the load gate at admission and retain later spikes to avoid selecting results by conditions observed after starting. Report those spikes below.
- Keep pending cases and the RGB pending chart label because the load gate can still prevent a measurement within the retry window.
- Remove the local GPU marker gate and D3D12 metadata extraction because the lab runs use CPU rendering under the host lock.

## Matched results

Costs are signed enabled minus baseline in ms per physics step. **Every workload shows the minimum and maximum of four launch medians.** Budget uses the target period. Noise is the mean absolute difference between two baseline runs. Rates average per-topic Hz across repeats, counts sum all topic deliveries, and the latency range spans the per-topic repeat p95s. Lidar publishes 10 scans per simulated second.

| Workload | Isaac prototype ms | Isaac shared ms | MuJoCo ms/step | Budget | Noise ms | Pub/sub Hz | Received/sent | p95 ms | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [RGB 640 × 480, 30 Hz](../../test/results/155-matched-rgb30.json) | 0.448 | 1.1987 | 138.1928 to 155.3858 | 414.58 to 466.16% | 0.0025 | 6.67/6.67 | 7200/7200 | 156.10–293.90 | — |
| [RGB 640 × 480, 60 Hz](../../test/results/155-matched-rgb60.json) | — | 1.6699 | 131.4277 to 142.5406 | 788.57 to 855.24% | 0.0027 | 7.17/7.17 | 7200/7200 | 146.27–208.86 | — |
| [Depth 640 × 480, 30 Hz](../../test/results/155-matched-depth30.json) | 0.804 | 0.8801 | 81.9398 to 94.7691 | 245.82 to 284.31% | 0.0005 | 11.55/11.55 | 7200/7200 | 98.01–131.76 | — |
| [RGB 1280 × 720, 30 Hz](../../test/results/155-matched-rgb1280.json) | 0.630 | 5.1635 | 134.6353 to 165.0429 | 403.91 to 495.13% | 0.0031 | 6.70/6.70 | 7200/7200 | 151.82–279.48 | — |
| [Joints + IMU, 200 Hz](../../test/results/155-matched-jsimu200.json) | 0.040 | 0.1954 | 0.3813 to 0.4051 | 7.63 to 8.10% | 0.0080 | 199.96/199.96 | 14400/14400 | 1.08–2.60 | — |
| [2D lidar, 30 Hz](../../test/results/155-matched-lidar2d.json) | — | Isaac data pending (paused) | 0.2183 to 0.2241 | 0.65 to 0.67% | 0.0014 | 10.00/10.00 | 2400/2400 | 1.55–1.61 | — |
| [3D lidar, 30 Hz](../../test/results/155-matched-lidar3d.json) | — | Isaac data pending (paused) | 4.2882 to 4.5545 | 12.86 to 13.66% | 0.0039 | 10.00/10.00 | 2400/2400 | 16.57–18.18 | — |

![Matched cost including the archived Isaac ranges](charts/155-matched.png)

| Isaac workload | Shared range ms | Shared budget | Prototype budget |
|---|---:|---:|---:|
| RGB 640 at 30 Hz | −0.9742 to 3.3077 | 3.60% | 1.3% |
| RGB 640 at 60 Hz | 1.3930 to 1.9854 | 10.00% | — |
| Depth 640 | 0.5888 to 1.2361 | 2.64% | 2.4% |
| RGB 1280 | 4.5492 to 5.8024 | 15.51% | 1.9% |
| Joints + IMU | −0.1598 to 0.6971 | 3.91% | 0.8% |

## Callback sweep

The short runs warm up for two seconds per state and use 120 steps per state (600 at 200 Hz). Physics runs at 60 Hz unless marked. The count chart adds joints, then odometry/TF, IMU and RGB. Odometry/TF is one callback publishing two messages. Each range spans four launch medians of three paired measurements each. Each enabled block has a paired zero-output baseline. The zero rows measure baseline against baseline. Only joints alone exceeded the 25% threshold among enabled workloads. Both controls crossed zero, so their relative spreads are sensitive to small differences.

| Callback | MuJoCo ms/step | Budget | Noise ms | Pub/sub Hz | Received/sent | p95 ms | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Zero (baseline vs baseline)](../../test/results/155.json) | -0.0054 to 0.0033 | -0.03 to 0.02% | 0.0057 | — | — | — | disagree |
| [Joints](../../test/results/155.json) | 0.2212 to 0.3345 | 1.33 to 2.01% | 0.0057 | 59.98/59.98 | 1440/1440 | 1.13–1.42 | disagree |
| [Odometry/TF](../../test/results/155.json) | 0.6637 to 0.7410 | 3.98 to 4.45% | 0.0057 | 59.98/59.98 | 2880/2880 | 1.51–3.80 | — |
| [IMU](../../test/results/155.json) | 0.4061 to 0.4241 | 2.44 to 2.54% | 0.0057 | 59.98/59.98 | 1440/1440 | 1.32–1.83 | — |
| [RGB 640 × 480](../../test/results/155.json) | 132.8634 to 152.5446 | 797.18 to 915.27% | 0.0057 | 6.85/6.85 | 1440/1440 | 146.99–207.12 | — |
| [Joints + odometry/TF](../../test/results/155.json) | 0.9282 to 1.0869 | 5.57 to 6.52% | 0.0057 | 59.98/59.98 | 4320/4320 | 1.15–3.84 | — |
| [Previous + IMU](../../test/results/155.json) | 1.1756 to 1.2479 | 7.05 to 7.49% | 0.0057 | 59.98/59.98 | 5760/5760 | 1.14–4.34 | — |
| [All four](../../test/results/155.json) | 136.2881 to 153.1541 | 817.73 to 918.92% | 0.0057 | 6.95/6.95 | 7200/7200 | 1.86–179.26 | — |
| [Joints + IMU](../../test/results/155.json) | 0.6650 to 0.7049 | 3.99 to 4.23% | 0.0057 | 59.98/59.98 | 2880/2880 | 1.17–3.17 | — |
| [RGB 640 × 480, 30 Hz](../../test/results/155-rgb30.json) | 138.7217 to 144.6119 | 416.17 to 433.84% | 0.0168 | 6.98/6.98 | 1440/1440 | 155.05–243.93 | — |
| [Joints + IMU, 200 Hz](../../test/results/155-jsimu200.json) | 0.3593 to 0.4121 | 7.19 to 8.24% | 0.0056 | 199.96/199.96 | 14400/14400 | 1.09–2.63 | — |
| [Zero (baseline vs baseline), 200 Hz](../../test/results/155-jsimu200.json) | -0.0009 to 0.0042 | -0.02 to 0.08% | 0.0056 | — | — | — | disagree |

![Marginal cost by callback type](charts/155-callback-type.png)

![Marginal cost as callbacks accumulate](charts/155-callback-count.png)

## Variation across launches

The charts use a linear scale within ±0.1 ms and a logarithmic scale beyond it. MuJoCo cost points average the four launch medians, with bounds at the extreme medians. Disagreement means the envelope width exceeds 25% of the absolute lowest median. Within a launch, spread uses 25% of the absolute mean. Each group of letters describes three repeats. S means neither repeats nor blocks exceeded that threshold. L and H divide values at the midpoint of repeat extremes, or block extremes if only blocks exceeded the threshold. M means blocks within a repeat span both levels. The labels do not identify a cause.

| Workload | Launch medians in order, ms | Envelope ms | Repeat levels | Disagree |
|---|---|---|---|---|
| RGB 640 × 480, 30 Hz | 144.4732 / 138.1928 / 155.1203 / 155.3858 | 138.1928 to 155.3858 | SSS / SSS / MLM / LLM | no |
| RGB 640 × 480, 60 Hz | 142.5406 / 140.9077 / 131.4277 / 140.7708 | 131.4277 to 142.5406 | SSS / SSS / SSS / SSS | no |
| Depth 640 × 480, 30 Hz | 84.0843 / 81.9398 / 94.7691 / 83.8325 | 81.9398 to 94.7691 | SSS / SSS / SSS / LLM | no |
| RGB 1280 × 720, 30 Hz | 147.5539 / 134.6353 / 165.0429 / 148.8456 | 134.6353 to 165.0429 | SSS / SSS / MLM / SSS | no |
| Joints + IMU, 200 Hz | 0.4051 / 0.3854 / 0.3813 / 0.3831 | 0.3813 to 0.4051 | MML / MMM / MLM / MMM | no |
| 2D lidar, 30 Hz | 0.2241 / 0.2230 / 0.2213 / 0.2183 | 0.2183 to 0.2241 | SSS / SSS / SSS / MMM | no |
| 3D lidar, 30 Hz | 4.3160 / 4.2882 / 4.3488 / 4.5545 | 4.2882 to 4.5545 | SSS / SSS / SSS / SSS | no |
| Zero (baseline vs baseline) (short) | -0.0054 / -0.0030 / 0.0033 / -0.0036 | -0.0054 to 0.0033 | MMM / MHM / MMM / MHM | yes |
| Joints (short) | 0.3183 / 0.3010 / 0.3345 / 0.2212 | 0.2212 to 0.3345 | MMM / MMM / SSS / MLH | yes |
| Odometry/TF (short) | 0.6902 / 0.6921 / 0.7410 / 0.6637 | 0.6637 to 0.7410 | MMH / SSS / MMM / MMM | no |
| IMU (short) | 0.4241 / 0.4179 / 0.4061 / 0.4097 | 0.4061 to 0.4241 | SSS / SSS / HMM / MMH | no |
| RGB 640 × 480 (short) | 147.6485 / 132.8634 / 144.0863 / 152.5446 | 132.8634 to 152.5446 | LML / SSS / SSS / SSS | no |
| Joints + odometry/TF (short) | 1.0869 / 1.0128 / 0.9282 / 0.9600 | 0.9282 to 1.0869 | MLH / LHM / MHM / MMH | no |
| Previous + IMU (short) | 1.2479 / 1.2273 / 1.2475 / 1.1756 | 1.1756 to 1.2479 | SSS / SSS / SSS / MMM | no |
| All four (short) | 145.9586 / 136.2881 / 140.8032 / 153.1541 | 136.2881 to 153.1541 | SSS / SSS / SSS / SSS | no |
| Joints + IMU (short) | 0.6650 / 0.6750 / 0.6772 / 0.7049 | 0.6650 to 0.7049 | MMM / SSS / HMH / MMM | no |
| RGB 640 × 480, 30 Hz (short) | 144.6119 / 139.0301 / 138.7217 / 141.6049 | 138.7217 to 144.6119 | SSS / MLL / SSS / SSS | no |
| Joints + IMU, 200 Hz (short) | 0.4121 / 0.3786 / 0.3901 / 0.3593 | 0.3593 to 0.4121 | MMM / MMM / MMM / LML | no |
| Zero (baseline vs baseline), 200 Hz (short) | 0.0035 / 0.0042 / 0.0010 / -0.0009 | -0.0009 to 0.0042 | MML / MMM / MMM / MMM | yes |

## Measured camera block

The subscriber saved the first enabled block of matched 60 Hz RGB launch 1, repeat 1 via `--timed-capture`. The 120 frames arrived at **6.922 Hz** (p95 165.25 ms). Playback uses 60 fps in simulation time. Joints, IMU, odometry/TF and lidar run without rendering. Adding a recording camera to those lanes would change their measured cost.

All 120 source RGB8 payload hashes matched [first_block_sha256](../../test/results/155-matched-rgb60.json) in order. All were distinct. `mpdecimate=hi=0:lo=0:frac=0` retained 120 frames, equal to `block_steps[0]`. The container's ffprobe reported

```json
{"codec_name": "h264", "width": 640, "height": 480, "r_frame_rate": "60/1", "avg_frame_rate": "60/1", "duration": "2.000000", "nb_frames": "120", "nb_read_frames": "120"}
```

## Measurement and isolation

The benchmark loads the converted NVIDIA Jetbot and runs a fixed simulation timestep with wall-clock pacing. Cameras, joints, odometry and IMU publish once per step. Both lidars publish at 10 Hz with 30 Hz physics. The odometry/TF callback publishes two messages. A tracking camera renders 640 × 480 RGB8 or 32FC1 depth in metres, or 1280 × 720 RGB8, and the same bridge publishes joint state and a chassis IMU. Offscreen multisampling and light shadows are disabled.

Each timing run warms up both states and then alternates five pairs of equally sized blocks, reversing the state order on every other pair. Both states keep the same ROS endpoints matched and reset the same model before each block. Each baseline steps physics with zero active callbacks. The noise case pairs that baseline with itself. Reported active wall time includes physics, output extraction, message creation and ROS publication, with pacing sleep outside the timed section.

A spawned process receives the messages. Sender and receiver share a host monotonic clock. The timestamp precedes message construction and camera rendering, so receiver latency covers preparation, serialization, DDS delivery and subscriber scheduling. DDS uses the default reliable ROS 2 QoS with a history depth of ten. Achieved rates use the total elapsed wall time of enabled blocks, including pacing. The receiver uses sent timestamps to assign messages to blocks.

The lidar mount is 0.3 m above the chassis origin with 15° downward pitch. Each scan casts a full revolution with `mj_multiRay` at one pose, using the [Isaac fixture](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/test/integration/pytest/_usd_sensor_fixtures.py) firing rates divided by 10 Hz. LaserScan uses 360 horizontal rays. PointCloud2 uses 16 rows from −15° through +15° and 1800 columns of XYZ floats. Outside 0.1–30 m, the scan reports infinity and the organized cloud stores NaNs. Marginal cost is amortized across all physics steps.

The [Jazzy image recipe](../../tools/jetbot.Dockerfile) extends `ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c`. The driver checked Jetbot SHA-256 `44fe7c84a46565cb200f0d27da4b60d99a3c97edaf2df8d4c7b25b22ab1c728c`. Each container used `--network none`, `ROS_DOMAIN_ID=155` and `ROS_LOCALHOST_ONLY=1`. Every `ros2 topic list --no-daemon` preflight showed only `/parameter_events` and `/rosout`.

The host's `~/gazebo_ws_jobs/perf.lock` covered each launch. One-minute loads below are immediately before and after timing inside each launch. Admission required load ≤8 both before Docker and after discovery. Each JSON also records UTC start, host load and nproc around Docker, plus per-repeat load and CPU count. All CPU counts were 12. The baseline column covers separate noise launches. The two short non-camera sweeps include noise in every launch. The short 60 Hz camera and all-four cases shared each camera launch.

Three camera launches had repeat-end loads above 8 after admission. The peaks were 10.70 for 1280 RGB launch 3, 9.38 for matched 30 Hz RGB launch 4 and 8.13 for the short 60 Hz sweep launch 4. All were retained. All non-camera repeat-end readings stayed at or below 8. The 1280 and 640 RGB ranges at 30 Hz overlap. The data cannot establish how cost scales with resolution. During the earlier camera campaign, a disconnect cut short lock coverage of a baseline-only 60 Hz run. During the non-camera campaign, an SSH timeout left a duplicate short run that overwrote the first 60 Hz file and overlapped the first short 200 Hz run. Both affected short workloads were repeated. The tables include only complete, isolated launches.

| Result | Baseline | Launch 1 | Launch 2 | Launch 3 | Launch 4 |
|---|---|---|---|---|---|
| 155-jsimu200 | — | 0.08 → 0.03 | 0.13 → 0.33 | 0.46 → 0.45 | 0.48 → 0.40 |
| 155-matched-depth30 | 7.02 → 3.51 | 3.18 → 2.28 | 2.28 → 2.09 | 7.23 → 4.69 | 3.67 → 6.40 |
| 155-matched-jsimu200 | 0.34 → 0.03 | 2.83 → 0.32 | 0.10 → 0.24 | 0.36 → 0.18 | 0.50 → 0.29 |
| 155-matched-lidar2d | 0.11 → 1.80 | 0.44 → 0.02 | 0.28 → 0.04 | 0.24 → 0.05 | 0.35 → 0.08 |
| 155-matched-lidar3d | 1.67 → 1.18 | 0.09 → 0.04 | 0.12 → 0.31 | 0.13 → 0.70 | 0.06 → 0.28 |
| 155-matched-rgb1280 | 3.58 → 3.30 | 2.91 → 3.49 | 1.80 → 1.93 | 5.85 → 6.69 | 2.09 → 4.31 |
| 155-matched-rgb30 | 7.16 → 4.91 | 2.31 → 3.96 | 3.33 → 2.29 | 4.34 → 5.23 | 5.08 → 9.38 |
| 155-matched-rgb60 | 5.54 → 6.72 | 2.99 → 3.08 | 5.63 → 1.69 | 2.60 → 1.06 | 2.19 → 1.83 |
| 155-rgb30 | 2.11 → 1.66 | 3.99 → 3.45 | 4.91 → 4.06 | 2.26 → 2.03 | 4.80 → 3.18 |
| 155 camera | — | 4.18 → 3.81 | 2.23 → 2.58 | 4.49 → 2.58 | 7.23 → 6.35 |
| 155 non-camera | — | 0.19 → 0.08 | 0.26 → 0.05 | 0.74 → 0.27 | 1.24 → 0.38 |
