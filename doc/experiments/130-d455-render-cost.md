# D455-style depth and RGB render cost

The experiment measures offscreen rendering and synchronous CPU readback for zero, one, two and four D455-style rigs with depth only or depth plus RGB. Run each arm in a fresh process with 60 warm-up updates and 240 timed updates. The app targets 60 Hz and updates all streams every second tick, targeting 30 Hz per stream. An overloaded run completes every scheduled tick and reports its lower wall-clock rates.

The staged `camera_bench.py` supplies the resolutions, FOVs, clip planes and cadence. The benchmark reads the literal settings without importing Isaac. Depth is axial float32 at 1280 × 720, 87° × 58°, 0.6–6 m, with infinity for background. RGB is uint8 at 1280 × 800, 90° × 65°, 0.1–20 m. Both channels use the same pose at each rig. The camera spacing and moving depth and color probes follow the published Isaac S1 script. MuJoCo uses one shared EGL framebuffer with sequential stream rendering and one CPU buffer per stream. Isaac S1 used RTX, separate depth products, tiled RGB and CUDA polling. [Isaac S1 code](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646) · [Isaac S1 results](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793)

The render timer covers scene update, draw, readback and the conversion to metric depth. Dividing total render time by all app updates gives the per-app-frame cost. The result also records per-stream mean cost per capture, per-tick timings, process CPU seconds per wall second and the process lifetime RSS high-water mark. Capture rate counts finished readbacks per wall second. Distinct capture rate counts the first readback and each later readback whose freshness probe differs from the previous one. The timed loop hashes the center depth pixel and every eighth RGB pixel along the projected beacon row. These probes use 4 and 480 bytes respectively. The separate video run hashes full sensor outputs for provenance. The zero-rig arm has no EGL context. Peak RSS includes runtime and driver initialization.

Each trial samples device-wide `nvidia-smi` memory.used immediately before GL context creation and at loop end while the context is live. Zero pairs use the same sampling boundaries around the loop. The summary takes the median of the five accepted within-process differences (end minus start) for each arm. First-pair cost subtracts the zero-pair median from the one-pair median. The slope fits a line with a free intercept to the four medians at 0, 1, 2 and 4 pairs. The gated sweep requires device telemetry. WSL device-wide changes include activity from other clients and can be negative. Isaac reports peak VRAM, so the slopes have different measurement scopes.

The controller interleaves the eight arms in each of five rounds. It samples one-minute load and device utilization before process launch and one second after process exit. Reject a trial if either endpoint exceeds load 24 or 25% GPU utilization, or if post-exit memory differs by more than 10 MiB from either pre-launch or pre-context memory. The last check compares idle readings so the live framebuffer allocation does not trigger rejection. Six attempts per slot bound the sweep. Exhaustion stops it without substituting rejected data. The thresholds screen for contention on the 32-thread test machine. Endpoint checks can miss transient interference. The top-level `run_env` includes all attempts, reasons and matrix load endpoints. Each `ranges` entry gives the minimum, median and maximum across accepted repeats.

The app capacity estimate uses `min(60, 2000 / update_ms)` with 60 Hz for zero render cost. One camera update spans two app ticks, so `update_ms` is twice the median render and readback cost per app frame. This estimate uses measured render times and omits physics, scheduling and probe overhead.

The scene uses primitive shapes and ideal cameras. It omits the D455 housing, physical stereo, noise, IR, ISP and USB behavior. The local WSL2 run uses an NVIDIA GeForce RTX 5070 Ti. No ROS nodes are involved.

## Reproduce

Set `ISAAC_TEST_MODELS` to the staged directory, `HEAVY` to the local heavy-job wrapper, and `PERF_LOCK` to the shared `perf-measure.lock` path. Set `D455_IMAGE` to the labelled local build. Use an Ubuntu 24.04 image with Python 3.12, libegl1, libgl1, libgl1-mesa-dri, libegl-mesa0 and libglib2.0-0t64. Point `DEPS` to a Python 3.12 target directory containing mujoco==3.9.0, pytest, matplotlib, pillow, imageio-ffmpeg and pyyaml. Prepare these dependencies outside the timed section.

```sh
mkdir -p evidence
run_d455() {
  "$HEAVY" flock "$PERF_LOCK" docker run --rm \
    --label ws=gazebo_ws --label owner=mujoco_physics_test-130 \
    --device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro \
    -e GALLIUM_DRIVER=d3d12 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib \
    -e EGL_PLATFORM=surfaceless -e MUJOCO_GL=egl \
    -e ISAAC_TEST_MODELS=/models -e MPLCONFIGDIR=/tmp/mpl \
    -v "$ISAAC_TEST_MODELS:/models:ro" -v "$DEPS:/deps:ro" -e PYTHONPATH=/deps \
    -v "$PWD:/bench:ro" -v "$PWD/evidence:/out" -w /bench \
    "$D455_IMAGE" bash -c 'export PATH=/usr/lib/wsl/lib:$PATH; "$@"' bash "$@"
}
run_d455 python3 -m pytest -p no:cacheprovider -q test/unit/test_d455_render_cost.py
run_d455 python3 -m tools.d455_render_evidence matrix /out/trials --lock perf-measure.lock
python3 -m tools.d455_render_evidence summarize evidence/trials \
  test/results/130-d455-render-cost.json doc/experiments/charts
run_d455 python3 -m tools.d455_render_evidence record /out/130-d455-render-cost.mp4
```

Use FFmpeg and ffprobe on the resulting video. Verify that every nonzero trial and the source-frame manifest report `D3D12 (NVIDIA GeForce RTX 5070 Ti)`.

```sh
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/130-d455-render-cost.mp4
ffmpeg -i evidence/130-d455-render-cost.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -an -f null -
```

The video records one depth and RGB pair. The 60 fps video displays the latest completed readback on a wall-clock timeline, beginning at the first measured readback. Slower sensor delivery holds the previous image until a new readback arrives. The source manifest records sensor readiness timestamps, both sensor hashes and the display frame hash before encoding.
