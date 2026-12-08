# Marginal ROS 2 output cost

The benchmark loads the converted NVIDIA Jetbot and runs a fixed simulation timestep with wall-clock pacing. Each enabled callback runs once per step. The odometry/TF callback publishes two messages. A tracking camera renders 640 × 480 RGB8 images, and the same bridge publishes joint state and a chassis IMU. Offscreen multisampling and light shadows are disabled.

Each run warms up both states and then alternates five pairs of equally sized blocks, reversing the state order on every other pair. Both states keep the same ROS endpoints matched and reset the same model before each block. Each baseline steps physics with zero active callbacks. The noise case pairs that baseline with itself. Reported active wall time includes physics, output extraction, message creation and ROS publication, with pacing sleep outside the timed section.

A spawned process receives the messages. Sender and receiver share a host monotonic clock. The timestamp precedes message construction and camera rendering, so receiver latency covers preparation, serialization, DDS delivery and subscriber scheduling. DDS uses the default reliable ROS 2 QoS with a history depth of ten. Achieved rates use the total elapsed wall time of enabled blocks, including pacing. The receiver uses sent timestamps to assign messages to blocks.

## Reproduce

Use a dedicated ROS 2 Jazzy container on a benchmark host, with its own loopback network and the staged model tree mounted read-only. Install MuJoCo 3.3.7 and Matplotlib in a Python environment with ROS system packages visible. Install the Mesa EGL and OpenGL libraries and FFmpeg, and expose the host render device inside the container. Set `ISAAC_TEST_MODELS` to the container-visible model root. The runner exits with `SKIP: needs local models` if the converted Jetbot is missing. The unit test exercises the pairing logic without ROS or models.

```sh
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=155 ROS_LOCALHOST_ONLY=1 MUJOCO_GL=egl
ros2 topic list --no-daemon
python -m src.script.exp_ros_output_cost --steps 120 --warmup-sec 2 --out 155.json
python -m src.script.exp_ros_output_cost --hz 30 --case noise --case camera --steps 120 --warmup-sec 2 --out 155-rgb30.json
python -m src.script.exp_ros_output_cost --hz 200 --case noise --case joints_imu --steps 600 --warmup-sec 2 --out 155-jsimu200.json
python tools/plot_results.py 155.json --out-dir doc/experiments/charts
```

Use the default 600 steps and 30-second warm-ups to match the durations in the pinned Isaac runner.

```sh
python -m src.script.exp_ros_output_cost --hz 30 --case camera --out 155-matched-rgb30.json
python -m src.script.exp_ros_output_cost --hz 60 --case camera --out 155-matched-rgb60.json
python -m src.script.exp_ros_output_cost --hz 200 --case joints_imu --out 155-matched-jsimu200.json
```

Record the received camera payloads in a separate run so capture I/O stays out of the cost measurement.

```sh
python -m src.script.exp_ros_output_cost --steps 240 --capture capture.rgb --out capture.json
ffmpeg -f rawvideo -pixel_format rgb24 -video_size 640x480 -framerate 60 -i capture.rgb \
  -c:v libx264 -crf 15 -pix_fmt yuv420p output-cost-155.mp4
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration \
  -of json output-cost-155.mp4
ffmpeg -i output-cost-155.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -f null -
```

## Analog

Isaac times uncapped Kit updates and Python OutputHub delivery to an empty callback on the official Jetbot USD. MuJoCo uses the converted Jetbot, paced simulation steps and rclpy delivery to another process. Both use paired baseline/output timing, repeat the measurements, and include RGB 640 × 480 at 30 and 60 Hz and joints plus IMU at 200 Hz. The pinned Isaac fixture uses a sky-facing RGB camera. The MuJoCo camera tracks Jetbot. The MuJoCo matrix adds odometry/TF and callback count sweeps. Depth, lidar and 1280 × 720 RGB are outside this matrix. The shared-host Isaac archive flags all of its measured rows as contaminated. [Isaac runner](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/test/integration/pytest/_output_cost_runner.py), [Isaac results](https://github.com/ycpss91255-lab/isaac/blob/2f3b312d36f7738d6c125077048b1a16557c64f5/doc/test/output-api-cost.md)
