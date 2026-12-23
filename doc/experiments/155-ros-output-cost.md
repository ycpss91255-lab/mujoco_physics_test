# Marginal ROS 2 output cost

The benchmark loads the converted NVIDIA Jetbot and runs a fixed simulation timestep with wall-clock pacing. Cameras, joints, odometry and IMU publish once per step. Both lidars publish at 10 Hz with 30 Hz physics. The odometry/TF callback publishes two messages. A tracking camera renders 640 × 480 RGB8 or 32FC1 depth in metres, or 1280 × 720 RGB8, and the same bridge publishes joint state and a chassis IMU. Offscreen multisampling and light shadows are disabled.

Each run warms up both states and then alternates five pairs of equally sized blocks, reversing the state order on every other pair. Both states keep the same ROS endpoints matched and reset the same model before each block. Each baseline steps physics with zero active callbacks. The noise case pairs that baseline with itself. Reported active wall time includes physics, output extraction, message creation and ROS publication, with pacing sleep outside the timed section.

A spawned process receives the messages. Sender and receiver share a host monotonic clock. The timestamp precedes message construction and camera rendering, so receiver latency covers preparation, serialization, DDS delivery and subscriber scheduling. DDS uses the default reliable ROS 2 QoS with a history depth of ten. Achieved rates use the total elapsed wall time of enabled blocks, including pacing. The receiver uses sent timestamps to assign messages to blocks.

The lidar mount is 0.3 m above the chassis origin with 15° downward pitch. Each scan casts a full revolution with `mj_multiRay` at one pose, using the [Isaac fixture](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/test/integration/pytest/_usd_sensor_fixtures.py) firing rates divided by 10 Hz. LaserScan uses 360 horizontal rays. PointCloud2 uses 16 rows from −15° through +15° and 1800 columns of XYZ floats. Outside 0.1–30 m, the scan reports infinity and the organized cloud stores NaNs. Marginal cost is amortized across all physics steps.

## Reproduce

Set `BENCH_IMAGE` to the local benchmark tag. Build the pinned rc2 image with ROS 2 Jazzy using `docker buildx build --builder gazebo_ws --load --label ws=gazebo_ws --label owner=mujoco_physics_test-155 -t "$BENCH_IMAGE" -f docker/155.Dockerfile docker`. Run with the same labels, `--network none --entrypoint bash`, the repository and model tree mounted read-only and a writable output directory. On WSL2, use the D3D12 device and libraries below. Hold the heavy slot and machine-wide perf-measure.lock around each invocation. The driver samples one-minute load from /proc/loadavg immediately before and after the timed sequence, including warm-ups. Set `ISAAC_TEST_MODELS` to the container-visible model root. The local run used a temporary primitive conversion at `converted/jetbot-4.2.xml` relative to that root. It took chassis and wheel masses, wheel positions and wheel bounds from NVIDIA Jetbot 4.2. The chassis, passive support and checkerboard floor use simple shapes. The free body is named `jetbot` with torque motors on `left_wheel` and `right_wheel`, in that order. The runner exits with `SKIP: needs local models` if the converted Jetbot is missing. The unit test exercises the pairing logic without ROS or models.

```sh
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=155 ROS_LOCALHOST_ONLY=1 MUJOCO_GL=egl GALLIUM_DRIVER=d3d12
ros2 topic list --no-daemon
python -m src.script.exp_ros_output_cost --steps 120 --warmup-sec 2 --out 155.json
python -m src.script.exp_ros_output_cost --hz 30 --case noise --case camera --steps 120 --warmup-sec 2 --out 155-rgb30.json
python -m src.script.exp_ros_output_cost --hz 200 --case noise --case joints_imu --steps 600 --warmup-sec 2 --out 155-jsimu200.json
```

Use the default 600 steps and 30-second warm-ups to match the durations in the pinned Isaac runner.

```sh
run_case() {
  python -m src.script.exp_ros_output_cost --hz "$1" --case "$2" --case noise --out "155-matched-$3.json"
}
run_case 30 depth depth30
run_case 30 rgb1280 rgb1280
run_case 30 lidar_2d lidar2d
run_case 30 lidar_3d lidar3d
run_case 30 camera rgb30
run_case 60 camera rgb60
run_case 200 joints_imu jsimu200
python tools/plot_results.py 155.json --out-dir doc/experiments/charts
```

## Interpreting the results

Each file contains three baseline-versus-baseline repeats. Their mean absolute difference describes idle timing variation only. For each workload, compute the mean and range of its three paired deltas. Flag spread when the range exceeds 25% of the absolute mean. Flag load when any workload or corresponding baseline repeat ends with a one-minute load of at least 14.

Allow for 15–25% variation between runs for camera and sweep costs, even without flags. This is a practical warning, not a confidence interval or upper bound. The three-repeat ranges describe one session. Compare short and matched RGB runs cautiously. Their warm-up and sample durations differ, so these differences cannot be attributed to host load alone.

The matched chart separates [Isaac prototype references](https://github.com/ycpss91255-lab/isaac/issues/365) from the contaminated shared-host means. The prototype has no matching 60 Hz RGB or lidar observations. Its 30 Hz RGB 640 run was flagged and one joints plus IMU run was contended.

Record the received camera payloads separately from timing. Depth visualization maps each metre value d to an unsigned grayscale byte by clipping (0.85 − d) × 425 to 0–255. Hash the unmodified bytes before conversion. For WSL2 expose `--device /dev/dxg`, mount `/usr/lib/wsl` read-only, and prepend `/usr/lib/wsl/lib` to `LD_LIBRARY_PATH`. Check the renderer in every JSON.

```sh
python -m src.script.exp_ros_output_cost --steps 240 --capture capture.rgb --out 155-capture.json
python -m src.script.exp_ros_output_cost --steps 240 --case depth --capture depth.f32 --out 155-depth-capture.json
ffmpeg -f rawvideo -pixel_format rgb24 -video_size 640x480 -framerate 60 -i capture.rgb \
  -c:v libx264 -crf 12 -pix_fmt yuv420p output-cost-155.mp4
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration \
  -of json output-cost-155.mp4
ffmpeg -i output-cost-155.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -f null -
```

## Analog

Isaac times uncapped Kit updates and Python OutputHub delivery to an empty callback on the official Jetbot USD. MuJoCo uses the converted Jetbot, paced simulation steps and rclpy delivery to another process. Both use paired baseline/output timing, repeat the measurements, and include RGB 640 × 480 at 30 and 60 Hz and joints plus IMU at 200 Hz. The pinned Isaac fixture uses a sky-facing RGB camera. The MuJoCo camera tracks Jetbot. The MuJoCo matrix adds odometry/TF and callback count sweeps. The comparison includes depth, high-resolution RGB and both lidar modes. Instantaneous rangefinder sweeps approximate the rotary RTX scans. The shared-host Isaac archive flags all of its measured rows as contaminated. [Isaac runner](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/test/integration/pytest/_output_cost_runner.py), [Isaac results](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/doc/test/output-api-cost.md)
