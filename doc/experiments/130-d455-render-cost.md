# D455-style depth and RGB render cost

The experiment measures offscreen rendering and synchronous CPU readback for zero, one, two and four D455-style rigs with depth only or depth plus RGB. Run each arm in a fresh process with 120 warm-up updates and 600 timed updates. The app targets 60 Hz and updates all streams every second tick, targeting 30 Hz per stream. An overloaded run completes every scheduled tick and reports its lower wall-clock rates.

The staged `camera_bench.py` supplies the resolutions, FOVs, clip planes and cadence. The benchmark reads the literal settings without importing Isaac. Depth is axial float32 at 1280 × 720, 87° × 58°, 0.6–6 m, with infinity for background. RGB is uint8 at 1280 × 800, 90° × 65°, 0.1–20 m. Both channels use the same pose at each rig. The camera spacing and moving depth and color probes follow the published Isaac S1 script. MuJoCo uses one shared EGL framebuffer with sequential stream rendering and one CPU buffer per stream. Isaac S1 used RTX, separate depth products, tiled RGB and CUDA polling. [Isaac S1 code](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646) · [Isaac S1 results](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793)

The render timer covers scene update, draw, readback and the conversion to metric depth. Dividing total render time by all app updates gives the per-app-frame cost. The result also records per-stream mean cost per capture, per-tick timings, process CPU seconds per wall second and the process lifetime RSS high-water mark. Capture rate counts finished readbacks per wall second. Distinct capture rate counts the first payload and each later payload whose SHA-256 differs from the immediately preceding one in that stream. Hashing contributes to app wall time outside the render timer. The zero-rig arm has no EGL context. Peak RSS includes runtime and driver initialization. On an NVIDIA host the CLI also attempts a process memory sample via `nvidia-smi` at the end of the loop, while the rendering context is live.

The scene uses primitive shapes and ideal cameras. It omits the D455 housing, physical stereo, noise, IR, ISP and USB behavior. The NUC uses Mesa llvmpipe over EGL. The SSH account could not open the Intel render device, and NVIDIA VRAM sampling is inapplicable. No ROS nodes are involved.

## Reproduce

Use a NUC with MuJoCo 3.9.0, NumPy, PyOpenGL, Pillow, Matplotlib, imageio-ffmpeg and FFmpeg/ffprobe. `ISAAC_TEST_MODELS` defaults to `~/isaac_test_models`.

```sh
export MUJOCO_GL=egl
mkdir -p evidence
python -m pytest -q test/unit/test_d455_render_cost.py
for repeat in 1 2 3; do
  for pairs in 0 1 2 4; do
    for mode in depth depth-rgb; do
      python src/script/exp_d455_render_cost.py "$mode" "$pairs" \
        "evidence/run-$mode-$pairs-$repeat.json"
    done
  done
done
python -m tools.d455_render_evidence summarize evidence \
  test/results/130-d455-render-cost.json doc/experiments/charts
python -m tools.d455_render_evidence record evidence/130-d455-render-cost.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/130-d455-render-cost.mp4
ffmpeg -i evidence/130-d455-render-cost.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -an -f null -
```

The video records one depth and RGB pair. The 60 fps video displays the latest completed readback on a wall-clock timeline, beginning at the first measured readback. Slower sensor delivery holds the previous image until a new readback arrives. The source manifest records sensor readiness timestamps, both sensor hashes and the display frame hash before encoding.
