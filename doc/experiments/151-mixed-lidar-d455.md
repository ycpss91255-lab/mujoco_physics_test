# Mixed VLP-16 and D455

The 1+1 and 4+4 arms advance one MuJoCo scene once per 60 Hz app tick. Each LiDAR traces its next clockwise sector on every tick and delivers a full 16 × 1810 range array every six ticks. Each camera pair produces independent axial depth and RGB readbacks on every second tick. Tick n has an absolute deadline of start + n/60 seconds. The loop never skips work. After an overrun, subsequent ticks can catch up by sleeping less.

The staged VLP-16 and D455 profiles supply beam geometry, range limits, image dimensions, fields of view and clip planes. The shared scene contains a moving LiDAR target and separate moving camera probes. The benchmark uses CPU ray intersections and sequential MuJoCo OpenGL rendering with synchronous CPU readback. [Isaac S5 results](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35) · [Isaac S5 source appendix](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646)

Scan delivery counts completed arrays. A distinct scan contains valid hits and has a different SHA-256 from the preceding sweep on that sensor. The timed D455 loop compares consecutive probe hashes per stream, including the first capture. It samples the center depth pixel and every eighth RGB pixel on the projected beacon row. Only the recording hashes complete camera buffers. Wall frequencies divide counts by the full paced measurement interval. Active CPU time is process CPU time across threads for the physics step, sensor work and output hashing. Linux peak RSS is the process lifetime high-water mark. The RSS chart and table take the largest peak across three launches. Device memory is sampled with `nvidia-smi` before EGL context creation and at loop end while the context is live. The median paired difference includes other device activity and can be negative. No ROS nodes are involved.

The mixed workload adapts the profile and ray functions from [#129](https://github.com/ycpss91255-lab/mujoco_physics_test/commit/245f5db20a02d958c0cc70fd8d96a3bfced73f36) and the depth plus RGB path from [#136](https://github.com/ycpss91255-lab/mujoco_physics_test/commit/5817a139f9be285705dc50baf0a57743a6229892). It adds one moving LiDAR target, ray work around the shared physics step and active process CPU timing.

The nominal cadence prediction for a full-rate app is 60 app updates, 10 complete LiDAR sweeps and 30 readbacks of each camera stream per wall second. With each tick retained, the actual delivered rates are one sixth and one half of the measured app rate respectively. Distinct rates can be lower when successive payloads repeat.

## Reading the timing summary

Each arm reports the median of three launch statistics. For each launch, `paced_ms` measures successive frame starts, ending the final frame at the measured wall duration. It includes pacing sleeps. `active_ms` uses the recorded `active_ns` before sleep. Both use linear interpolation at fractional ranks on the 600 sorted samples and count strictly greater than 17 and 20 ms. The reported maximum is the median of launch maxima.

Process CPU utilization is 100 times `process_cpu_cores` across all threads, with 100% representing one core. Divide the percentage by app Hz and multiply by ten to estimate CPU milliseconds per frame. The active CPU chart excludes work outside the timed part of each tick.

## Host A comparison

The [Host A S5 table](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372512025) gives whole-process CPU in cores and whole-card VRAM. The [Isaac workload](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646) and MuJoCo both use `time.process_time_ns()` across all threads. One core equals 100%. Percentages use the reported Isaac cores and unrounded MuJoCo medians.

| Arm | Isaac process cores | Isaac CPU % | MuJoCo process cores | MuJoCo CPU % | Isaac whole-card peak MiB | MuJoCo whole-card end MiB | MuJoCo median Δ MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1+1 | 1.11 | 111 | 0.58 | 57.85 | 4,044 | 3,330–3,538 | +140 |
| 4+4 | 1.55 | 155 | 0.63 | 62.58 | 5,523 | 3,310–3,358 | +149 |

Isaac reports both process and whole-card VRAM peaks. Compare its sampled whole-card peak with the range of MuJoCo loop-end readings across three launches. Isaac sampled whole-card memory through NVML (`nvmlDeviceGetMemoryInfo`) about every 0.25 s during the measurement window on Host A, where no other GPU processes were observed during S5; MuJoCo's WSL device-wide readings include other GPU clients such as the Windows host. See the [archived runner](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372358376) and [matrix.py instructions](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372356974). MuJoCo’s endpoint readings can miss transient peaks.

## Reproduce

The measurements used local WSL2 with NVIDIA GeForce RTX 5070 Ti and EGL renderer `D3D12 (NVIDIA GeForce RTX 5070 Ti)`. Use the rc2 simulation image (MuJoCo 3.12.0) with NumPy, PyOpenGL, Pillow, Matplotlib, imageio-ffmpeg and FFmpeg/ffprobe. Stage the profiles under `ISAAC_TEST_MODELS`, which defaults to `~/isaac_test_models`. For Docker, pass `--device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro --label ws=gazebo_ws --label owner=mujoco_physics_test-151` and bind the staged model directory read-only at the configured path. Set PHYSICS_IMAGE to the exact image reference used to start the container. Hold the shared performance lock inside the heavy slot for the matrix and recording. The summary uses lexicographic launch order for the first and last one-minute load readings. Each fresh launch warms up for 120 ticks, settles for eight seconds and measures 600 ticks.

```sh
export MUJOCO_GL=egl EGL_PLATFORM=surfaceless GALLIUM_DRIVER=d3d12
export LD_LIBRARY_PATH=/usr/lib/wsl/lib:$LD_LIBRARY_PATH
export PATH=/usr/lib/wsl/lib:$PATH
mkdir -p evidence
for launch in 1-1 2-4 3-4 4-1 5-1 6-4; do
  python -m src.script.exp_mixed_lidar_d455 "${launch#*-}" "evidence/run-$launch.json"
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
