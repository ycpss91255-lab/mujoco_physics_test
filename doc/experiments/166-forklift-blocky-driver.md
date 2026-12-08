# Forklift blocky pallet pickup and release

The experiment drives the staged Model A forklift through approach, insertion, lift, carry, lowering, withdrawal, and a final settle. The stimulus node publishes `geometry_msgs/msg/Twist` on `/forklift_blocky/cmd_vel` and lift displacement in meters as `std_msgs/msg/Float64` on `/forklift_blocky/lift_command`. The simulator consumes both subscriptions at 60 Hz with ten MuJoCo substeps per command.

## Local scene

Use the [#84 Model A conversion](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/87) from `converted/mujoco/model-a.xml` under `ISAAC_TEST_MODELS`. Prepare `converted/mujoco/forklift-blocky-driver.xml` on the MuJoCo host:

- Replace the chassis free joint with X and Y slides and a Z hinge named `drive_x`, `drive_y`, and `drive_yaw`.
- Parent the carriage and fork geoms to a gravity-compensated `fork_frame` body at `1.5 0 0.075` relative to the chassis. Offset the geom positions by the negative of that translation to preserve their positions at rest. Add a Z slide named `lift`.
- Preserve the pallet free joint, box dimensions, masses, collision masks, and friction. Use a floor plane named `floor` with collision masks `contype=1 conaffinity=1`. The plane contacts the pallet and the driven chassis moves in its prescribed plane.
- Use a time step of 1/600 s with `implicitfast` integration. Set the offscreen framebuffer to at least 768 × 432 and add a scene light.

## Run

Use a dedicated ROS 2 Jazzy environment with MuJoCo, Pillow, Matplotlib, and imageio-ffmpeg. The recorder samples one frame per 1/60 s of simulation time. Use EGL for headless capture.

```sh
export ROS_DOMAIN_ID=166 ROS_LOCALHOST_ONLY=1 MUJOCO_GL=egl
ros2 topic list --no-daemon --spin-time 2
python -m src.script.exp_forklift_blocky_driver --out 166.json --chart 166.png --video 166.mp4
```

The preflight topic list should contain only `/parameter_events` and `/rosout`. The local-model unit test skips with a `needs local models` message when the conversion is absent.

The result includes phase endpoint checks, 10 Hz plot samples, and extrema computed from the 60 Hz command frames. Slip is the maximum translation of the pallet origin in the fork frame relative to the end of lift. Orientation drift uses the relative rotation in that same frame. Final placement compares the settled pallet center to the initial center translated by the prescribed 2 m carry.
