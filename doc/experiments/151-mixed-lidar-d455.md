# Mixed VLP-16 and D455

The 1+1 and 4+4 arms advance one MuJoCo scene once per 60 Hz app tick. Each LiDAR traces its next clockwise sector on every tick and delivers a full 16 × 1810 range array every six ticks. Each camera pair produces independent axial depth and RGB readbacks on every second tick. A tick has a minimum wall duration of 1/60 s. Slow ticks extend the run, so the benchmark retains all scheduled sensor work and exposes any wall cadence loss.

The staged VLP-16 and D455 profiles supply beam geometry, range limits, image dimensions, fields of view and clip planes. The shared scene contains a moving LiDAR target and separate moving camera probes. The benchmark uses CPU ray intersections and sequential MuJoCo OpenGL rendering with synchronous CPU readback. [Isaac S5 results](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35) · [Isaac S5 source appendix](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646)

Scan delivery counts completed arrays. A distinct scan contains valid hits and has a different SHA-256 from the preceding sweep on that sensor. Distinct depth and RGB counts use the same consecutive-payload comparison independently for each stream, beginning with its first capture. Wall frequencies divide counts by the full paced measurement interval. Active CPU time is process CPU time across threads for the physics step, sensor work and output hashing. Linux peak RSS is the process lifetime high-water mark. The NUC has an Intel Iris Xe iGPU, but the SSH account could not open the DRM render node. EGL ran Mesa llvmpipe and GPU memory is inapplicable to this software-rendered run. No ROS nodes are involved.

The nominal cadence prediction for a full-rate app is 60 app updates, 10 complete LiDAR sweeps and 30 readbacks of each camera stream per wall second. With each tick retained, the actual delivered rates are one sixth and one half of the measured app rate respectively. Distinct rates can be lower when successive payloads repeat.

## Reproduce

Use a MuJoCo NUC with MuJoCo 3.9 or later, NumPy, PyOpenGL, Pillow, Matplotlib, imageio-ffmpeg and FFmpeg/ffprobe. Stage the profiles under `ISAAC_TEST_MODELS`, which defaults to `~/isaac_test_models`. Each fresh launch warms up for 120 ticks, settles for eight seconds and measures 600 ticks.

```sh
export MUJOCO_GL=egl
mkdir -p evidence
for repeat in 1 2 3; do
  order="1 4"
  if [ "$repeat" = 2 ]; then order="4 1"; fi
  for pairs in $order; do
    python -m src.script.exp_mixed_lidar_d455 "$pairs" "evidence/run-$pairs-$repeat.json"
  done
done
python -m tools.mixed_lidar_d455_evidence summarize evidence \
  test/results/151-mixed-lidar-d455.json doc/experiments/charts
python -m tools.mixed_lidar_d455_evidence record evidence/151-mixed-lidar-d455.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/151-mixed-lidar-d455.mp4
ffmpeg -i evidence/151-mixed-lidar-d455.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 \
  -fps_mode passthrough -an -f null -
```

The separate 1+1 recording displays completed LiDAR ranges and axial depth and RGB readbacks at their actual wall-clock availability on a 60 fps timeline. It holds the previous image between deliveries. The source-frame manifest includes the timestamp and SHA-256 of each input payload and the composited RGB bytes sent to the encoder.
