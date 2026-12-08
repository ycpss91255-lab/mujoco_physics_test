# D455 capture limiter, stalls and startup

Use the camera profile and procedural scene from [the D455 render-cost harness](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/136). Run four depth and RGB pairs, with a 60 Hz simulation clock and a capture every two updates. Depth is 1280 × 720 with an 87° × 58° field of view and 0.6–6 m clipping. RGB is 1280 × 800 with a 90° × 65° field of view and 0.1–20 m clipping. The local profile is read under `ISAAC_TEST_MODELS`, which defaults to `~/isaac_test_models`.

Run 60 Hz capped, uncapped and restored 60 Hz arms in that order, three times, with a fresh process per trial. Each trial validates the first complete camera batch, runs 120 warm-up ticks including that first tick, then records 600 updates. The cap sleeps for the remainder of the current engine update's 16.667 ms budget. The driver polls the latest generation once after each update and hashes each new stream payload. A fresh-only consumer would accept one delivery per generation, so the fixed schedule predicts one fresh batch per two updates. This is a synchronous driver measurement of the latest-buffer and fresh-only policies on the same stream. Each poll observes a generation, with no additional image copy on repeated observations.

The result records start-to-start intervals and the five slowest intervals per trial. The physics stage includes marker updates and `mj_step`. The render stage includes scene update and `mjr_render`. The readback stage includes `mjr_readPixels` and conversion of depth to meters. Graphics work submitted during rendering can complete inside readback, so these wall times attribute the observed wait to API boundaries. First valid timing requires finite depth and nonzero RGB for every pair. Fresh-process timing starts before spawning Python. The warm measurement rebuilds the model and EGL context in the same process after the trial, then checks the first valid batch again. System caches are left in their observed state.

Isaac #33 used Kit's update limiter and external CUDA polling. Its fresh-data experiment waited for new drawables while continuing Kit updates. MuJoCo completes both stream readbacks within one update and permits fresh-only delivery on the resulting generation. Isaac's RTX geometry budget wait and Kit trace-on/off control have no MuJoCo equivalent in this experiment. [Isaac #33 script and timing](https://github.com/ycpss91255-lab/isaac_physics_test/issues/33) · [Isaac #35 S2/S3 tables](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793) · [Isaac workload source](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646)

## Reproduce on a MuJoCo NUC

Use a Python environment with MuJoCo 3.9.0, NumPy, PyOpenGL, Matplotlib, Pillow and imageio-ffmpeg. FFmpeg and ffprobe are used for video verification.

```sh
export MUJOCO_GL=egl
mkdir -p evidence
python -m pytest -q -rs test/unit
python -m src.script.exp_d455_limiter test/results/154-d455-limiter-stalls.json
python -m tools.d455_limiter_charts test/results/154-d455-limiter-stalls.json doc/experiments/charts
python -m tools.d455_render_evidence record evidence/154-d455-limiter-stalls.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/154-d455-limiter-stalls.mp4
ffmpeg -i evidence/154-d455-limiter-stalls.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -an -f null -
```

The video records a one-pair view in a separate run. Each 60 fps display frame shows the most recent completed depth and RGB images at that wall-clock timestamp. The display HUD identifies the underlying capture. The source manifest records SHA-256 hashes of the raw depth and RGB buffers before downsampling, as well as the composited display frames before encoding.
