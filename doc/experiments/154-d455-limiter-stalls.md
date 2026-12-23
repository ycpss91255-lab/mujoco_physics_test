# D455 capture limiter, stalls and startup

Use the camera profile and procedural scene from [the D455 render-cost harness](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/136). Run four depth and RGB pairs, with a 60 Hz simulation clock and a capture every two updates. Depth is 1280 × 720 with an 87° × 58° field of view and 0.6–6 m clipping. RGB is 1280 × 800 with a 90° × 65° field of view and 0.1–20 m clipping. The local profile is read under `ISAAC_TEST_MODELS`, which defaults to `~/isaac_test_models`.

Run 60 Hz capped, uncapped and restored 60 Hz arms in that order, five times, with a fresh process per trial. Each trial validates the first complete camera batch, runs 120 warm-up ticks including that first tick, then records 600 updates. The cap sleeps for the remainder of the current engine update's 16.667 ms budget. After the cap, the producer hashes the same small image probes as #130 and publishes a generation when all eight readbacks have completed. The benchmark never hashes whole frames. Each batch is scheduled every two simulation updates, so its production rate should be half the app rate.

Two independent Python threads observe the latest complete batch ID. The first polls on a 60 Hz wall clock starting at first publication and skips expired deadlines. The second waits on a condition variable for a generation change. Both observe metadata without copying pixels or driving the simulation. Rates include the initial wait and use the same 600-update wall window. The result stores each reader's elapsed nanoseconds and generation, stale repeats, skipped generations through its last poll (`missed`) and total batches it never saw including the end of the window (`unseen`). Even the blocking reader can miss generations if it falls behind. Thread scheduling and lock contention are part of these measurements.

The result records start-to-start intervals and the five slowest intervals per trial. The physics stage includes marker updates and `mj_step`. The render stage includes scene update and `mjr_render`. The readback stage includes `mjr_readPixels` and conversion of depth to meters. Graphics work submitted during rendering can complete inside readback, so these wall times attribute the observed wait to API boundaries. First valid timing requires finite depth and nonzero RGB for every pair. Fresh-process timing starts before spawning Python. The warm measurement rebuilds the model and EGL context in the same process after the trial, then checks the first valid batch again. System caches are left in their observed state.

Isaac #33 used Kit's update limiter and external CUDA polling. Its fresh-data experiment waited for new drawables while continuing Kit updates. MuJoCo completes both stream readbacks within one update and permits fresh-only delivery on the resulting generation. Isaac's RTX geometry budget wait and Kit trace-on/off control have no MuJoCo equivalent in this experiment. [Isaac #33 script and timing](https://github.com/ycpss91255-lab/isaac_physics_test/issues/33) · [Isaac #35 S2/S3 tables](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793) · [Isaac workload source](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646)

## Results

**The 60 Hz cap adds about 16.6 ms to updates without a capture.** Readback dominates capture updates. Variation in that cost can outweigh the time saved by disabling the cap.

Measurements and recording ran locally on WSL2 in Docker. NVIDIA GeForce RTX 5070 Ti, Mesa EGL, GL_RENDERER `D3D12 (NVIDIA GeForce RTX 5070 Ti)`, MuJoCo 3.12.0. Both runs used a derivative of `ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c`. The staged camera profile was mounted read-only. No ROS nodes ran.

Five A/B/A rounds used a fresh process per arm, four depth + RGB pairs, 120 warm-up updates and 600 measured updates. Rates are medians across five launches per arm. Each arm pools 2,995 start-to-start intervals. Capture ticks account for 1,500 of those intervals.

| Cap | MuJoCo app Hz | Batches/s | MuJoCo p50 / p99 / max ms | >20 ms | Isaac app Hz | Distinct Hz | Isaac p50 / p99 / max ms | >20 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| capped | 19.58 | 9.79 | 64.79 / 111.93 / 138.89 | 50.08% | 53.47 | 26.78 | 18.50 / 20.40 / 23.84 | 2.61% |
| uncapped | 24.50 | 12.25 | 59.64 / 112.49 / 138.04 | 50.08% | 99.34 | 49.59 | 9.69 / 18.07 / 22.34 | 0.39% |
| restored | 19.10 | 9.55 | 64.36 / 113.36 / 164.76 | 50.08% | 53.63 | 26.80 | 18.49 / 20.28 / 27.74 | 2.22% |

In each MuJoCo arm the same 1,500 intervals exceeded both 20 and 50 ms. Isaac interval statistics come from [#35 Host A](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793).

### Predicting the capped rate

| Comparison | Predicted Hz | Measured capped Hz | Predicted minus measured Hz |
|---|---:|---:|---:|
| MuJoCo, five-round medians | 20.36 | 19.58 | +0.78 |
| [Isaac #33 four-pair baseline](https://github.com/ycpss91255-lab/isaac_physics_test/issues/33) | 54.50 | 53.70 | +0.80 |

For each uncapped launch, compute `1000 / mean(max(16.667, interval_ms))` over 599 start-to-start intervals. This assumes capture costs stay constant and the limiter fills short intervals exactly. The five predictions were 23.26 / 20.36 / 17.77 / 19.03 / 20.71 Hz. The corresponding first capped launches measured 21.52 / 20.31 / 18.37 / 17.68 / 19.58 Hz. The restored median was 19.10 Hz.

Isaac #33 applied the floor to Kit update time and added time outside Kit before averaging. Its 53.70 Hz baseline is separate from the #35 reversal above. MuJoCo uses the full interval, including publication, so the prediction approximates the actual sleep boundary.

### Launch variation

The timing command ran alone under `heavy.sh flock "$HOME/gazebo_ws/locks/perf-measure.lock"` for the full Docker run. One-minute load was **8.34 before and 10.42 after**. Accepted endpoints spanned 5.54–12.17. All 15 attempts passed.

The load ceiling was 32 at both endpoints on this 32-thread host. A high initial reading skips launch. A high final reading discards the trial. The controller waits 10 seconds between attempts and stops after six unsuccessful attempts per slot. All attempts from this rc2 suite appear in `run_env`. The gate checks system load at the endpoints and can miss GPU contention or transient load during a trial.

| Arm | App Hz min / median / max | Spread Hz | Batches/s min / median / max | Spread batches/s |
|---|---:|---:|---:|---:|
| capped | 17.68 / 19.58 / 21.52 | 3.84 | 8.84 / 9.79 / 10.76 | 1.92 |
| uncapped | 20.84 / 24.50 / 28.83 | 7.99 | 10.42 / 12.25 / 14.41 | 3.99 |
| restored | 18.26 / 19.10 / 21.72 | 3.46 | 9.13 / 9.55 / 10.86 | 1.73 |

Spread is maximum minus minimum across five launches. The median noncapture interval was **16.78 / 0.19 / 16.78 ms** in A/B/A order. Removing the cap saved about 16.6 ms on the intervening update. The uncapped median was 1.25× the first capped median and 1.28× the restored median. Each batch took two updates and every stream changed on all 300 captures per launch according to #130's small probes.

## External polling

The MuJoCo readers ran concurrently. One polled the latest completed generation on an independent 60 Hz wall clock. The other slept until a new generation arrived. Counts pool all five launches. Unseen includes the final batch if the clock stopped before the next poll.

| Cap | Latest polls/s | Latest fresh/s | Stale / polls | Unseen | Blocking fresh/s | Blocking stale / polls |
|---|---:|---:|---:|---:|---:|---:|
| capped | 59.87 | 9.79 | 7759 / 9259 | 0 | 9.79 | 0 / 1500 |
| uncapped | 59.82 | 12.21 | 5961 / 7456 | 5 | 12.25 | 0 / 1500 |
| restored | 59.85 | 9.55 | 7808 / 9308 | 0 | 9.55 | 0 / 1500 |

| Reader comparison | Poll latest | Block for fresh | Poll restored |
|---|---:|---:|---:|
| MuJoCo reader iterations/s | 59.87 | 9.79 | 59.85 |
| MuJoCo app updates/s | 19.58 | 19.58 | 19.10 |
| Isaac driver iterations/s | 54.60 | 27.21 | 54.61 |
| Isaac Kit updates/s | 54.60 | 54.42 | 54.61 |

Isaac switched driver policy in separate A/B/A arms. MuJoCo's first two columns share the first capped arm and the last uses the restored cap. Neither observer drives the simulation. Both read IDs without copying pixels. The clocked reader can poll faster than the app.

## Slow frames

| Cap | Capture p50 / p99 ms | Noncapture p50 ms | Median readback on capture ms | Median sleep on noncapture ms |
|---|---:|---:|---:|---:|
| capped | 86.10 / 116.27 | 16.78 | 84.55 | 16.60 |
| uncapped | 81.88 / 118.25 | 0.19 | 80.31 | 0.00 |
| restored | 86.71 / 121.89 | 16.78 | 84.98 | 16.59 |

The longest interval was **164.76 ms** at zero-based update 120 in round 2, restored. Stage times in ms were physics 0.178, render 2.489, readback 161.798, cap 0.000, publish 0.199, other 0.091.

Readback dominated the five slowest intervals in every launch. All 4,500 capture intervals exceeded 50 ms. This threshold includes routine captures here. All 15 launches met Isaac’s slow criterion of <58 app Hz or more than 20 intervals above 20 ms. Isaac reported 5/10 traced and 2/6 untraced slow launches with four pairs.

## Limiter precision

| Arm | Requested ms | Actual ms | Overshoot ms |
|---|---:|---:|---:|
| MuJoCo capped | 16.481–16.491 | 16.596 | 0.103–0.113 |
| MuJoCo restored | 16.471–16.484 | 16.591 | 0.106–0.118 |
| Isaac limiter-pairs-a | 9.098 | 9.210 | 0.064 |
| Isaac limiter-pairs-a2 | 9.098 | 9.199 | 0.058 |
| Isaac limiter-pairs-a3 | 9.064 | 9.157 | 0.063 |

MuJoCo reports the median of five launch medians, each covering 299 noncapture sleeps with a following timestamp. Uncapped runs never slept. Actual time is the measured cap block (`cap_ns`), including timer and call overhead. The request equals the remaining 16.667 ms budget at the end of active work. That timestamp falls between physics completion and the next start minus publication and cap time. These limits bound the request and the paired overshoot on each tick before taking medians. The ranges reflect timing uncertainty. Overshoot is aggregated separately from the two sleep columns.

MuJoCo slept through most of each noncapture budget and its median overshoot exceeded the [Isaac four-pair controls](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372356203). The separate [Isaac S7 comparison](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372354793) reported 0.077 ms sleep overshoot and 59.75 Hz with busy pacing. MuJoCo used sleep pacing only.

## Startup

| First valid depth and RGB across four pairs | Trials | Median ms | Range ms | Isaac |
|---|---:|---:|---:|---|
| Fresh process | 15 | 1086.46 | 928.96–1278.73 | Isaac data pending (paused) |
| Same-process rebuild | 15 | 537.22 | 428.42–708.30 | Isaac data pending (paused) |

Cold includes process creation, imports and loading the profile. Warm rebuilds the model and EGL context after measurement with imports and the profile resident. OS and driver caches were left intact.

## Startup controls

[Isaac #35 startup controls](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372356203) measured update intervals with zero camera pairs.

| Isaac arm | App Hz | p99.9 ms | Max ms |
|---|---:|---:|---:|
| startup-a | 59.31 | 64.66 | 78.48 |
| startup-settle | 59.71 | 43.09 | 51.13 |
| startup-a2 | 59.33 | 62.09 | 114.91 |

Settling reduced the interval tail. Isaac archived no time to first valid depth and RGB, so only that comparison remains pending. MuJoCo's four-pair interval samples begin after 120 warm-up updates and cannot reproduce the zero-pair startup control.

## Reproduce on WSL2

Set `HEAVY` to the local heavy-slot wrapper and `D455_IMAGE` to the labelled derivative of `ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c`. In the derivative, install FFmpeg and add pytest, Matplotlib, imageio-ffmpeg and PyYAML to `/opt/mujoco-venv`. Set `D455_IMAGE_BASE` in the image to the full pinned reference above. Run from the repository root with the staged directory in `ISAAC_TEST_MODELS`. Verify both renderer strings and use FFmpeg and ffprobe for the video checks.

```sh
mkdir -p evidence
run_d455_limiter() {
  "$HEAVY" flock "$HOME/gazebo_ws/locks/perf-measure.lock" docker run --rm \
    --label ws=gazebo_ws --label owner=mujoco_physics_test-154 \
    --device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro \
    -e GALLIUM_DRIVER=d3d12 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib \
    -e MUJOCO_GL=egl -e EGL_PLATFORM=surfaceless -e OPENBLAS_NUM_THREADS=1 \
    -e PYTHONDONTWRITEBYTECODE=1 -e ISAAC_TEST_MODELS=/models \
    -v "$ISAAC_TEST_MODELS:/models:ro" -v "$PWD:/work" -w /work \
    --user 0:0 -e HOME=/tmp --entrypoint /opt/mujoco-venv/bin/python "$D455_IMAGE" -m "$@"
}
run_d455_limiter pytest -q -rs test/unit/test_d455*.py
run_d455_limiter src.script.exp_d455_limiter test/results/154-d455-limiter-stalls.json
run_d455_limiter tools.d455_limiter_charts test/results/154-d455-limiter-stalls.json doc/experiments/charts
run_d455_limiter tools.d455_render_evidence record evidence/154-d455-limiter-stalls.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/154-d455-limiter-stalls.mp4
ffmpeg -i evidence/154-d455-limiter-stalls.mp4 -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -an -f null -
```

The video records a one-pair view in a separate run. Each 60 fps display frame shows the most recent completed depth and RGB images at that wall-clock timestamp. The display HUD identifies the underlying capture. The source manifest records SHA-256 hashes of the raw depth and RGB buffers before downsampling, as well as the composited display frames before encoding.
