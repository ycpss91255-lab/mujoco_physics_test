# Reproduce physics acceptance

## 1. Environment

The MuJoCo v0.1.0-rc2 image provides Python bindings 3.12.0 in `/opt/mujoco-venv`. The scenes run CPU-only through the raw MuJoCo API.

The committed round-three results and recordings predate rc2. They used simulator revision `065da2adb311` (local image `mujoco-physics-r3:065da2adb311`) on Linux x86-64 with an AMD Ryzen 9 5950X.

From the physics-test repository root, pull the pinned image and define the wrapper below. `script/ci/mj_run.sh` installs Pillow 11.3.0 and imageio-ffmpeg 0.6.0 from a Python package index in a temporary venv and runs the pinned simulator Python. With a rootless daemon that maps container UID 0 to your host UID, export `DOCKER_RUN_USER=0:0` for a writable bind mount.

```bash
export MUJOCO_IMAGE=ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c
docker pull "$MUJOCO_IMAGE"
mj_run() {
  script/ci/mj_run.sh "$@"
}
mj_run -c 'import mujoco; print(mujoco.__version__)'
```

Bodies and joints are generated inline. All scenes use gravity −9.81 m/s² and `implicitfast`. Velocity-bearing L2 writes the joint state each step. The teleport control writes mocap poses. Carry results sample the last moving step.

## 2. Acceptance experiments

Each row runs the indicated driver and emits one `physics_test.result.v1` document. The script exits with status 1 if any applicable criterion fails. The numbers below are from the committed MuJoCo result files.

| Item | Command | Measured | Evidence |
|---|---|---|---|
| P0 | `mj_run src/script/probe_velocity_semantics.py --out test/results/P0.json` | Velocity-bearing payload travel at μ = 0.5 is 0.9743 m at 0.5 m/s and 3.2703 m at 1.8 m/s. Maximum full-travel teleport fraction is 2.54%, below 5%. | [JSON](../../test/results/P0.json) |
| A-212 | `mj_run src/script/exp_l25_sag_sweep.py --out test/results/A-212.json` | Droop 19.620 / 9.810 / 0.9810 / 0.1962 / 0.09810 mm. Damping spread 1.17×10⁻¹² mm. | [JSON](../../test/results/A-212.json) |
| A-227 | `mj_run src/script/exp_multijoint_sag.py --out test/results/A-227.json` | Sag 29.43 / 19.62 / 9.81 mm. Tip 58.86 mm. Held-joint peaks 44.22 and 29.13 mm. | [JSON](../../test/results/A-227.json) |
| A-216 | `mj_run src/script/exp_traj_tracking.py --out test/results/A-216.json` | RMS 31.010 / 9.798 / 3.028 mrad versus the ODE's 31.064 / 9.853 / 3.084 mrad. Repeat spreads zero. | [JSON](../../test/results/A-216.json) |
| A-219 | `mj_run src/script/exp_drive_limits.py --out test/results/A-219.json` | Applied effort from `qfrc_actuator` is 98.10 / 98.10 / 49.05 N. Tuned overshoot 0.284 mm. Default-limit overshoot 624.49 mm. | [JSON](../../test/results/A-219.json) |
| A-189 | `mj_run src/script/exp_revolute_gain_scaling.py --out test/results/A-189.json` | Effective gains 800 and 180 on hinge and slide. Authored ±180° compiles to ±π rad. | [JSON](../../test/results/A-189.json) |
| B-215 | `mj_run src/script/exp_l2_kinematic_substitution.py --out test/results/B-215.json` | Finite-step velocity keeps all four shape errors below 1 nm under contact. Teleport position error is zero. | [JSON](../../test/results/B-215.json) |
| B-218 | `mj_run src/script/exp_l2_carry_speed_limit.py --out test/results/B-218.json` | Slide brackets are 1.922–1.974 and 3.039–3.121 m/s for μ = 0.2 and 0.5. At μ = 1 the 4.065 m/s trial stays on the plate after pitching 103°. The 4.181 m/s trial tips and falls. | [JSON](../../test/results/B-218.json), [MP4](../../test/results/artifacts/B-218.mp4) |
| B-220 | `mj_run src/script/exp_l2_push_dynamic.py --out test/results/B-220.json` | Velocity-bearing displacement 1.2159 m and peak speed 0.4581 m/s. Teleport displacement 1.2067 m. | [JSON](../../test/results/B-220.json) |

| C-221 | `mj_run src/script/exp_l2_loop_joint_boundary.py --out test/results/C-221.json` | Tree give ≈ 0. Default equality-weld give 0.370 mm, stiff equality-weld give 0.405 μm. Spring give 0.981 / 9.81 / 98.1 mm. | [JSON](../../test/results/C-221.json) |
| C-229 | `mj_run src/script/exp_l2_base_carries_arm.py --out test/results/C-229.json` | At a = 5 m/s² the acceleration peaks are 3.969 and 0.400 mrad. An unjointed arm has zero horizontal follow. The nested free joint fails compilation. | [JSON](../../test/results/C-229.json) |
| D1 | `mj_run src/script/exp_l25_dynamic_interaction.py --mode push --out test/results/D1.json` | noFF ramp lag 8.000 / 2.530 / 0.800 / 0.253 mm. Contact adds 0.546 to 0.000607 mm across the sweep. | [JSON](../../test/results/D1.json) |
| D2 | `mj_run src/script/exp_l25_dynamic_interaction.py --mode carry --out test/results/D2.json` | Maximum absolute delivery lag < 0.001 mm. Peak noFF carrier error falls from 37.44 to 1.186 mm. With FF it falls from 0.157 to 0.000178 mm. | [JSON](../../test/results/D2.json) |
| D2-fine | `mj_run src/script/exp_l25_dynamic_interaction.py --mode carry-fine --out test/results/D2-fine.json` | At 10⁶ N/m only step-end feed-forward passes the 10 mm archive rule. Both samples are unstable at 10⁷ N/m. | [JSON](../../test/results/D2-fine.json) · [Charts](charts/D2-fine.md) |
| D1 viz | `mj_run src/script/exp_l25_dynamic_interaction.py --mode viz --out test/results/D1-viz.json` | 32 frames per gain at 960×540. In the inset, steady-frame gaps span 13–14 px at 10⁴ N/m and are 1 px at 10⁶ N/m. | [JSON](../../test/results/D1-viz.json), [MP4](../../test/results/artifacts/D1-viz.mp4) |
| #209 | `mj_run src/script/exp_visual_metric_acceptance.py --out test/results/209.json` | 148 boxes, 2 lights, 1 camera, 5 materials. Mean luminance 88.75. | [JSON](../../test/results/209.json), [PNG](../../test/results/artifacts/209-frame.png) |
| #94 | `mj_run src/script/exp_modela_stability.py --out test/results/94.json` | Primitive chassis track error 0.117 μm. The assumed 15 kg pallet moves 4.762 m and all bodies settle. | [JSON](../../test/results/94.json) |

Run the planar experiment through ROS 2 Jazzy from a simulator container after sourcing the Jazzy environment. Use a dedicated ROS domain because the experiment publishes both scripted twists on `/cmd_vel`. The simulation applies the values received by its subscriber and records the command source in the report.

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=81
/opt/mujoco-venv/bin/python -m src.script.exp_planar_drive --ros --out planar-ros.json
```

For the C-221 floating multibody, run `mj_run src/script/exp_l2_loop_joint_boundary.py --artic --out test/results/C-221-artic.json`. The dynamic side has a free root and a fixed child at +0.3 m with half the root mass. MuJoCo completes all four mass lanes. The pinned Isaac 6.2.0 record stops at the kinematic-target API error. See the [MuJoCo results](../../test/results/C-221-artic.json), [give versus time](../../test/results/artifacts/C-221-artic.png), and [Isaac run](../../test/isaac_ref/C-221-artic.json).

Run the law suite with `mj_run src/script/run_all.py --out-dir test/results`. The wrapper supplies the dependencies for PNG and video output.

### Isaac-matched lane

Add `--isaac-matched` to a driver and write to a separate output path. Run all numeric references with `mj_run src/script/run_all.py --out-dir test/results --isaac-matched`. The suite writes informational records under `test/results/isaac-matched` and leaves the law acceptance gate in the main results. The pinned JSON supplies scene inputs and solver cadence. The original Figure #94 USD is unavailable, so that row uses the documented primitive analog and its 15 kg pallet. MuJoCo's native velocity clamp is unavailable. The B-215 proxy counts samples while the pusher is above the body and clear of the floor, as in the Isaac driver. Each matched case carries a solver-health flag. The report moves cases with solver resets and their dependent aggregates to solver diagnostics. The D1 visual lane uses the 6.0.1 camera and all 32 historical physics sample indices per gain.

Regenerate the three-engine report from a committed Gazebo checkout with `python3 tools/compare.py --peer /path/to/gazebo_physics_test/test/results --hardware 'Linux x86-64, AMD Ryzen 9 5950X'`. Add `--peer-sha SHA` to cite an exported result directory. Convert one Isaac result with `python3 tools/isaac_adapter.py A-212 --out /tmp/isaac-A-212.json`.


### Contact and joint-limit settings

- B-215 writes the finite-difference linear velocity between successive position commands so the 1 ms integration reaches the next pose under contact.
- B-218 uses pyramidal friction and plate `solimp="0.99 0.9999 0.001"`, combined with the cube's default impedance. The default-impedance control remains in the JSON.
- B-220 uses plate `solref="0.004 2"`, `solimp="0.95 0.99 0.001"`, contact priority 1, and friction 0.5. MuJoCo's zero-velocity mocap lane moves the cube 1.2067 m by overlap recovery.
- A-219 uses a 0.1 ms step for the tuned upper limit, with `solreflimit="0.0002 1"` and `solimplimit="0.99 0.9999 0.001"`. The default limit uses 1 ms. MuJoCo has no native joint-speed limit.
- C-229 applies generalized force `(M + m) × a` along the overwritten base slide. The hinge then sees the specified base acceleration during each solver step. Overwriting position and velocity alone would omit that acceleration from the within-step pendulum dynamics.
- At D1's highest gain, back-off is about 22% above the prediction and is within the 0.0002 mm absolute allowance. The D2 feed-forward error at the highest gain is 9.4% above the ODE reference, within the 10% gate.

### B-218 slide and tip regimes

The Isaac and MuJoCo payloads are 0.2 m cubes. The moment balance gives μ_tip = width / height = 1. The Coulomb slide checks apply at μ = 0.2 and 0.5. Around the reference speed, candidate speeds are 2.5% apart. The two measured carried-to-failed brackets are each 2.5% of the predicted critical speed. At μ = 1, both engines classify each trial by the absolute pitch at first full-footprint loss, or the peak pitch when the payload never crosses that boundary. A pitch above 10° marks tipping. The Isaac trace lacks pitch samples, so its μ = 1 regime is unavailable.

Full-footprint loss refers to the upright footprint boundary at 0.9 m center lag. The carrier's trailing edge passes under the payload center at 1.0 m. The 1.1 m scale in the reference speed represents complete separation of the upright projected footprints. The same physics trace records loss of full footprint, first loss of top contact after overhang, first center height below 0.79 m (1 cm below the resting center), and the final sample at 5 s. Both engines measure event time from the start of carrier motion, after the settling interval. At μ = 1 and 4.181 m/s the pitch at footprint loss is 45.5°. Center lags at those four events are 0.900, 0.964, 1.044 and 17.092 m. The carried/failed bracket still uses the final center height threshold of 0.45 m.

### B-218 teleport phase boundary

Both engines apply the strict 5% bound to the maximum horizontal excursion while the payload footprint remains fully supported by the plate. The denominator is total commanded plate travel. The payload full-travel displacement and fraction remain available for comparison with the earlier gate.

The Gazebo μ = 0.5, 0.6 m/s trace records essentially zero translation and pitch at first overhang. The cube pitches −0.135° with edge contact at 2.700 s, moves −11.8 mm and pitches −7.0° by 2.800 s on the archived simulator clock, then stops at −249 mm after landing. Subtract the 1 s settling interval to compare these archived times with the motion-relative result records. Removing the floor reproduces the edge-motion samples and leaves the cube drifting backward in free fall. The plate reports zero speed throughout. [Gazebo trace with and without the floor](../../test/results/artifacts/gazebo-teleport-trace.json)

### Isaac reference artifacts

The pinned Isaac A-212 6.2.0 log-log fit is −1.156. Its high-stiffness undershoot and damping dependence persist as open PhysX-specific behavior. The Gazebo DART implicit-spring control at the same 1/60 s step gives mg/k. A-216's Isaac lane uses per-degree storage with effective overdamping. A-219 Isaac effort is a joint reaction. For D2, reducing the Isaac step from 1/60 to 1/240 s reduces slip at 10⁵ N/m. Substantial slip persists at 10⁶ N/m and increases at 10⁷ N/m. See the [comparison](../COMPARISON.md).

## 3. Result video

Run `script/ci/record_demo.sh D1` with the same image and user mapping. The recorder uses the same wrapper as the experiment commands. The recorder renders the D1 visual comparison at 60 frames per simulated second. Its five-second clip shows the two gains side by side with time and the green command marker.

To record the load-precision and planar experiments, run their module entry points with `--video` and `--out`. The planar experiment records each 60 Hz physics step. Load precision samples every 1/60 simulated second for the first three seconds of each gain. Both clips encode at 60 fps.

```bash
mj_run -m src.script.exp_drive_precision_load --out test/results/A-212-load.json --video load.mp4
mj_run -m src.script.exp_planar_drive --out test/results/planar-drive.json --video planar.mp4
```

The PR attaches `.demo-artifacts/demo.mp4`. Run `script/ci/record_demo.sh B-218` to capture the sliding, teleport, and tipping cases at the same rate.

## #132 Jetbot control frequency ceiling

On a MuJoCo test host, stage the converted NVIDIA Isaac 4.2 Jetbot at
`$ISAAC_TEST_MODELS/converted/jetbot-4.2.xml`. The default model root is
`~/isaac_test_models`. The MJCF must expose the floating body `jetbot` and the
two positive-forward wheel torque motors `left_motor` and `right_motor` with
symmetric control limits of ±0.1 N·m. Keep all USD, meshes, and MJCF on the test host.
For the WSL2 run set `HEAVY` to the lead's heavy.sh, `PERF_LOCK` to the
machine-wide perf-measure.lock and `ISAAC_TEST_MODELS` to the host model root.
Prepare a writable `OUT` directory with Matplotlib 3.11.2 and its dependencies
(NumPy 2.5.5) installed into `$OUT/lib` for the rc2 Python environment.
Run from the repository root with the archived recording metadata in place.

```sh
image=ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c
converted="$ISAAC_TEST_MODELS/converted"
"$HEAVY" flock "$PERF_LOCK" docker run --rm --user 0:0 \
  --label ws=gazebo_ws --label owner=mujoco_physics_test-132 \
  --device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro \
  -e GALLIUM_DRIVER=d3d12 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib \
  -e MUJOCO_GL=egl -e PYOPENGL_PLATFORM=egl \
  -v "$PWD:/repo:ro" -w /repo -v "$OUT:/out" -v "$converted:/models/converted:ro" \
  -e ISAAC_TEST_MODELS=/models -e PHYSICS_IMAGE="$image" \
  -e PHYSICS_GPU="NVIDIA GeForce RTX 5070 Ti" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  --entrypoint bash "$image" -ec '
  export PATH=/opt/mujoco-venv/bin:$PATH PYTHONPATH=/out/lib
  PHYSICS_RENDERER=$(python -c "
import mujoco
from OpenGL import GL
ctx = mujoco.GLContext(64, 64)
ctx.make_current()
print(GL.glGetString(GL.GL_RENDERER).decode())
ctx.free()")
  export PHYSICS_RENDERER
  test "$PHYSICS_RENDERER" = "D3D12 (NVIDIA GeForce RTX 5070 Ti)"
  python -m src.script.exp_jetbot_control_ceiling --host WSL2 \
    --out /out/132.json --chart /out/132-jetbot-control-ceiling.png \
    --reuse-video-result test/results/132.json'
```

The driver writes the full result before exiting 1 if any law or physics
check fails. Copy the outputs unchanged to `test/results/132.json` and
`doc/experiments/charts/132-jetbot-control-ceiling.png`. To record afresh,
replace `--reuse-video-result test/results/132.json` with
`--video /out/jetbot-1khz.mp4`. D3D12 pixels can vary between recordings
even when sampled joint states match.

The sweep uses one joint position and velocity sample per control tick and
applies PI wheel torque using the previous step's current state. Each control
tick advances one or ten MuJoCo integrations. The sweep repeats every combination
for the Newton, PGS, and CG constraint solvers. The measured interval starts at
the 5 rad/s command after 250 ms of settling. The 1 MHz lane measures 55 ms of
simulation. Other lanes measure at least 1 s and at least 8,000 control ticks.
Each of three repeats shuffles all frequency, substep and solver combinations
using a single random stream seeded with 132. The driver reloads the model and restarts
the shuffle for each of three full passes. It samples one-minute load
immediately before and after each sweep and fits each pass independently.
Reaction is the first integration
step when both wheel velocities exceed their pre-command values by 0.05 rad/s.
The loop pairs each sample with a torque write in the same control tick and
derives stamps from simulation time. These are properties of the in-process
loop. The renderer runs a separate Newton trial at 1 kHz with one substep
and displays the measured wheel velocities at 60 frames per simulated second.

The cost fit uses the median RTF at each frequency and substep count from
480 Hz through 10 kHz. For each solver, the median wall time per tick across
those frequencies gives one cost for each substep count. Their slope estimates
the integration step cost and their intercept estimates the fixed tick cost.
The higher frequencies check the prediction independently of the fit. The
result checks every median against the unchanged 35% relative error limit.
Each pass spans the first rate below real time and the last rate at or above
real time, ordered from low to high to include rebounds. For each solver and substep count,
the lowest and highest endpoints describe what we observed across 3 passes on this host.
The overall verdict includes all laws and all checks.

## #137 Jetbot wheel velocity convergence at 240 Hz

Use MuJoCo 4.1.0 with NumPy, Matplotlib, Pillow and imageio-ffmpeg on a MuJoCo
experiment host. Set `ISAAC_TEST_MODELS` to the local model root (default
`~/isaac_test_models`). The runner uses the Jetbot 4.2 conversion from #132
at `converted/jetbot-4.2.xml`, with its adjacent mesh directory.

```sh
MPLBACKEND=Agg MUJOCO_GL=egl python -m src.script.exp_jetbot_240hz \
  --host local-wsl2 --out 137.json --chart 137-jetbot-240hz.png \
  --video 137-jetbot-240hz.mp4
```

Each case steps from rest to 10 rad/s after a one-second settling interval. The
PI loop updates at 240 Hz and holds torque through one or ten integration
steps. Compare the 10–15 s and 60–80 s windows using measured minus commanded
velocity for each wheel. Each window excludes its left endpoint and includes
its right endpoint. The first peak is the maximum in the first 15 s
for each wheel, using its earliest occurrence in case of ties.

The spectrum uses the mean of the two wheel traces over all 80 seconds and a Hann window. Its strongest bin in
the 12–30 second period band must reach 0.01 rad/s to be reported. A peak in
this full-run spectrum can describe a decaying transient.

For a slow spectral amplitude of at least 0.5 rad/s, the runner also measures
the mean interval between above-target maxima of the wheel average. Each
maximum must be the highest sample within six seconds on either side, with
both sides fully observed. Peak timestamps have 1/240 s resolution.

The ten-substep Newton/implicitfast case at 0.1 kg·m² also runs with
Kp = 0.5 and Ki = 2.0, up from 0.005 and 0.02. Each trial records its gains
and the left and right wheel mass matrix diagonals (`dof_M0`) at the reference
pose after updating armature. These include the added inertia. Isaac measured
effective inertia from torque and acceleration in air.

## #142 Jetbot actuator speed

| Experiment | Local model under `ISAAC_TEST_MODELS` | Result |
| --- | --- | --- |
| 10 rad/s wheel step, Newton/CG/PGS, air and ground starts | `converted/jetbot-4.2.xml` | [142.json](../../test/results/142.json) and [chart](charts/142-jetbot-actuator-speed.png) |

The capture used local WSL2, NVIDIA GeForce RTX 5070 Ti and EGL with
`D3D12 (NVIDIA GeForce RTX 5070 Ti)` in
`ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c`.
Mount the conversion root read-only at `/models` and set
`ISAAC_TEST_MODELS=/models`. Use the image's Python environment with
Matplotlib, Pillow and imageio-ffmpeg. Set `PHYSICS_IMAGE` to the pinned
reference, `PHYSICS_GPU` and `PHYSICS_RENDERER` to the measured device and
GL renderer, and `PHYSICS_GIT_SHA` to the driver revision.

```bash
MUJOCO_GL=egl python -m src.script.exp_jetbot_actuator_speed --out 142.json --chart 142.png --video jetbot-142.mp4
```

The command exits zero when the configured controls reproduce their expected
outcomes. Continuous contact and an upright chassis qualify the zero-armature
ground, reduced-friction and frictionless-caster lanes for loaded speed
measurements. At μ = 1, standard and uncapped 0.1 kg·m² DrivePID ground
lanes are diagnostics. Their sweep check
requires an upright chassis and simultaneous wheel contact during part of each
complete window. The authored ground runs must launch above 1 m, invert, and
have zero wheel contact in both complete windows.

The MP4 and raw-frame SHA-256 hashes are specific to the reference rendering
and encoding stack. On other stacks, compare simulation ticks, time and wheel
angles for the source frames and verify the new clip’s cadence and frame count.

The clip follows Newton DrivePID with 0.1 kg·m² armature on the ground.
Compare the 7–12 s mean (`isaac_window_mean_rad_s`) to the archived Isaac
trial. Contact is intermittent, so this mean includes airborne samples.
The 35–40 s mean and the continuous-contact controls help separate slow
acceleration from sustained load.

The Newton DrivePID ground sweep varies sliding friction (μ) from 1 to 0.01
at zero armature and from 1 to 0.5 at default armature. Isaac Newton combines
wheel friction 1 and caster friction 0 with the ground using the maximum.
The converted geoms have higher priority than the plane, so the sweep sets
the plane and casters to μ and leaves wheel friction at 1. Both wheels
maintained contact throughout both windows in every reduced-friction run.

## #143 Jetbot wheel armature sweep

Use the staged NVIDIA 4.2 Jetbot conversion at `converted/jetbot-4.2.xml` under
`ISAAC_TEST_MODELS` (defaults to `~/isaac_test_models`). Use the rc2 image pinned in section 1
with NumPy and Matplotlib. Video also needs EGL, Pillow and imageio-ffmpeg.
Mount the model root read-only and export `PHYSICS_IMAGE` with the pinned digest,
`PHYSICS_GIT_SHA` with the checkout revision, and `PHYSICS_GPU` and
`PHYSICS_RENDERER` with the detected device and GL renderer inside the container.

```bash
MUJOCO_GL=egl MPLBACKEND=Agg python -m src.script.exp_jetbot_armature --video jetbot-143.mp4
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,avg_frame_rate,r_frame_rate,nb_read_frames,duration,width,height \
  -of json jetbot-143.mp4
ffmpeg -hide_banner -i jetbot-143.mp4 -vf mpdecimate=hi=0:lo=0:frac=0,showinfo -f null -
```

The PI loop targets 10 rad/s at 60 Hz and holds effort across ten physics steps.
The sweep applies 0, 0.001 and 0.1 kg·m² to both wheel joints. It reports each wheel
separately over the final five seconds of a 15-second command. The 60 Hz readback
gives 0.2 Hz FFT bins up to 30 Hz. The recorded Newton/implicitfast zero-armature
lane plays that same five-second window at simulation speed. Two more trials
change only the friction cone to elliptic or the iteration cap from 100 to 200.
[Isaac ripple evidence](https://github.com/ycpss91255-lab/isaac/issues/419#issuecomment-7040166895)

## #146 Jetbot wheel velocity readback

Use the pinned `MUJOCO_IMAGE` from section 1 with rootless Docker on WSL2.
Point `ISAAC_TEST_MODELS` at the directory containing
`converted/jetbot-4.2.xml` and its meshes from #132. This variant of
`mj_run` exposes D3D12 and checks the EGL renderer before recording.
The temporary output directory holds the chart, summary, full step trace
and four seconds of both jointvel readings at one frame per simulation tick.

```bash
ISAAC_TEST_MODELS=${ISAAC_TEST_MODELS:-$HOME/isaac_test_models}
OUT=$(mktemp -d)
echo "$OUT"
docker run --rm --label ws=gazebo_ws --label owner=mujoco_physics_test-146 \
  --device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12 \
  -e LD_LIBRARY_PATH="/usr/lib/wsl/lib:${LD_LIBRARY_PATH:-}" -e MUJOCO_GL=egl \
  -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -e PHYSICS_HOST=local-WSL2 -e PHYSICS_GPU="NVIDIA GeForce RTX 5070 Ti" \
  -e ISAAC_TEST_MODELS=/models -v "$ISAAC_TEST_MODELS:/models:ro" \
  -v "$PWD:/work:ro" -w /work -v "$OUT:/out" -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/tmp/deps --user 0:0 --entrypoint bash "$MUJOCO_IMAGE" -euc '
  py=/opt/mujoco-venv/bin/python
  $py -m pip install --target /tmp/deps matplotlib==3.11.2 Pillow==13.0.0 imageio-ffmpeg==0.8.2 pytest==9.2.0 PyOpenGL==4.0.0
  PHYSICS_RENDERER=$($py -c "import mujoco; ctx=mujoco.GLContext(64,64); ctx.make_current(); from OpenGL import GL; print(GL.glGetString(GL.GL_RENDERER).decode()); ctx.free()")
  export PHYSICS_RENDERER
  echo "$PHYSICS_RENDERER"
  test "$PHYSICS_RENDERER" = "D3D12 ($PHYSICS_GPU)"
  $py -m pytest -q -p no:cacheprovider test/unit/test_jetbot_wheel_readback.py
  $py -m src.script.exp_jetbot_wheel_readback --out /out/146.json \
    --chart /out/146-jetbot-wheel-readback.png --video /out/jetbot-146.mp4 \
    --trace /out/jetbot-146-trace.json.gz
  '
```

## #150 OpenBase wheel velocity readback

Set `ISAAC_TEST_MODELS` to the local staging root (default `~/isaac_test_models`).
The local-only builder reads GuiRitter/OpenBase at 05dfe70f from
`upstream/OpenBase/ROS/open_base`. It maps the URDF link frames, inertias and
collision meshes to a free base and 27 passive hinges over a plane. Only
robot–floor collisions are enabled. Use MuJoCo 4.1.0 and EGL. Regenerate
the temporary model before running the experiment or its staged unit test.

```sh
stage="${ISAAC_TEST_MODELS:-$HOME/isaac_test_models}/tmp/mujoco_physics_test-150"
python "$stage/build.py"
sha256sum "$stage/openbase.xml"
MUJOCO_GL=egl python -m src.script.exp_openbase_velocity \
  --out 150.json --video openbase-velocity.mp4
python -m tools.plot_results 150.json --out-dir charts
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of default=noprint_wrappers=1 openbase-velocity.mp4
ffmpeg -i openbase-velocity.mp4 -vf 'mpdecimate=hi=0:lo=0:frac=0' \
  -fps_mode vfr -f null -
unlink "$stage/openbase.xml"
```

The four grounded trials start from independent two-second zero-target warmups.
The non-driven rims are passive during single-rim commands. The fixed control
holds the chassis above the floor. Each trial records 4,000 physics steps at
600 Hz and renders every tenth step. The JSON includes every wheel and chassis
velocity sample and the hashes of the raw render and encoder input per frame.

The final second supplies the mean body twist for both no-slip checks.
Compare each component against predictions from the command and the measured
rim speeds, with absolute limits of 0.006 m/s per axis and 0.12 rad/s in yaw.
For the contact diagnostic, average the signed moment arm of each wheel's
floor contacts about the base along the drive tangent, counting each contact
point once per step. Replace the hub offsets with these means and solve again
using mean rim speeds. Both law checks retain the original hub geometry.

The Isaac angular damping of 1000 N·m·s/degree converts to 1000 × 180/π
N·m·s/rad. That gain triggered a QACC warning on the first fixed-base
step. The suspended control uses zero stiffness and a reduced gain of
1000 N·m·s/rad. This still settles within one physics step (1.67 ms)
and triggers a QACC warning with ground contact. The grounded trials
retain 0.02 N·m·s/rad. Settling times depend on these gains and the
sampling interval. They cannot establish Isaac settling times.

## #157 Jetbot control loop placement and DDS cadence

Run on a MuJoCo host with ROS 2 Jazzy sourced and the local NVIDIA Jetbot
conversion at `$ISAAC_TEST_MODELS/converted/jetbot-4.2.xml`. The model root
defaults to `~/isaac_test_models`. The experiment also needs Matplotlib,
Pillow and imageio-ffmpeg for the chart and video. The rc2 derivative in
`tools/jetbot.Dockerfile` supplies these dependencies. Source
`/opt/ros/jazzy/setup.bash` and set PHYSICS_IMAGE to the pinned base,
PHYSICS_GPU and PHYSICS_RENDERER to the verified device and GL renderer,
and PHYSICS_GIT_SHA to the tested commit. Hold the shared performance lock
for the run. The driver samples the one-minute load from /proc/loadavg
around the six trials before rendering. Use the shared conversion with SHA-256
`44fe7c84a46565cb200f0d27da4b60d99a3c97edaf2df8d4c7b25b22ab1c728c`.

```sh
export ROS_DOMAIN_ID=157 ROS_LOCALHOST_ONLY=1 MUJOCO_GL=egl
ros2 topic list --no-daemon --spin-time 2
python -m src.script.exp_planar_drive --jetbot --out test/results/157.json \
  --chart doc/experiments/charts/157-jetbot-loop-placement.png --video jetbot-loop-placement.mp4
```

Confirm the isolated ROS graph shows only `/parameter_events` and `/rosout`
before starting. The two 60 Hz trials compare PI placement with physics-step
telemetry in both. Each physics step has its own wall deadline, including
at 240 Hz. Only video sampling uses a four-step stride. The external PI consumes each distinct joint-state
stamp and derives its integration interval from simulation time. The timer
trials publish the latest snapshot at 240 or 60 wall Hz. The JSON preserves
DDS receipt times and joint-state stamps, including repeated stamps.

Applied effort Hz counts changes of the integrated torque pair per simulated
second over (1, 7]. Held commands do not count. Command ages include only
feedback stamps that reached integration. The pre-step baseline is the last
zero-input sample at 1 s. Reaction requires both speeds to rise by 0.05 rad/s
above that baseline. The 60, 120 and 240 Hz controllers share the PI, saturation
and lag implementation with #137.

Rise time uses the first 10% and 90% crossings of the mean wheel speed
after the step, at physics sample resolution. Overshoot uses its maximum
above the 10 rad/s target as a percentage of that target.
Settling time starts at the setpoint and ends at the first sample that stays
within 2% of target through the end of the trial. A null value means the
trace ended outside the band. Both metrics also use a trailing 150 ms mean
of post-step samples, starting at the first complete window. This smoothing
is for analysis only. The 120 Hz trial uses external PI and step publication.

The driver also repeats the external 60 Hz timer lane at 240 physics Hz
eight times. After DDS discovery it resets the steady timer and delays the
simulation start by 0.5, 1.5, 2.5 or 3.5 physics periods, twice each. These
are requested offsets. Scheduling and DDS latency can shift actual receipt.
With four physics steps per timer period, first effort can take 1–4 steps
even without missed deadlines. The JSON reports each trial and the minimum,
median and maximum across the eight trials separately from the original trace.

## #160 L2/L3 articulation realization

Run from the repository root on WSL2. Set `HEAVY` to the local heavy-job
wrapper and `OUT` to an absolute writable directory containing an executable
Linux `ffprobe`. The image provides MuJoCo. Install Matplotlib, Pillow and
imageio-ffmpeg in the disposable container for plotting and encoding.

```sh
image=ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c
"$HEAVY" docker run --rm --user 0:0 --label ws=gazebo_ws \
  --label owner=mujoco_physics_test-160 --device /dev/dxg \
  -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12 \
  -e LD_LIBRARY_PATH=/usr/lib/wsl/lib -e MUJOCO_GL=egl \
  -e PHYSICS_IMAGE="$image" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -e PHYSICS_GPU="NVIDIA GeForce RTX 5070 Ti" \
  -v "$PWD:/work" -v "$OUT:/out" -w /work --entrypoint bash "$image" -ec '
  export PATH=/opt/mujoco-venv/bin:/out:$PATH PYTHONPATH=/work:/tmp/lib
  python -m pip install --target /tmp/lib matplotlib Pillow==11.3.0 imageio-ffmpeg==0.6.0
  PHYSICS_RENDERER=$(python -c "
import mujoco
from OpenGL import GL
ctx = mujoco.GLContext(64, 64)
ctx.make_current()
print(GL.glGetString(GL.GL_RENDERER).decode())
ctx.free()")
  export PHYSICS_RENDERER
  test "$PHYSICS_RENDERER" = "D3D12 (NVIDIA GeForce RTX 5070 Ti)"
  a=test/results/artifacts
  mkdir -p "$a"
  python -m src.script.exp_l2_l3_articulation_realization \
    --out test/results/160-articulation-realization.json --trace "$a/160-trace.json"
  python -m tools.articulation_realization_evidence --trace "$a/160-trace.json" \
    --chart doc/experiments/charts/assets/160-articulation-realization.png \
    --video /out/160-articulation-realization.mp4 \
    --hashes "$a/160-source-frame-sha256.csv" --proof "$a/160-video-proof.json"'
```

The mocap parent tests pose inheritance. For the separate C-229 comparison,
a horizontal force on the slide accelerates the combined 102 kg mass for
0.5 s, coasts for 0.5 s, brakes for 0.5 s and settles for 1 s. Compare the
peak absolute hinge angle in each acceleration window with the small-angle
prediction `m L a / (K + m g L)`. The residual is the final absolute angle.
The video samples simulation time every ten solver steps at 600 Hz.

## #163 OpenBase L2 sensor scene

Use the pinned rc2 image from section 1. Keep the converter and generated
model outside the repository. Use the [conversion steps and sensor limits](163-openbase-sensor-scene.md)
with GuiRitter/OpenBase at `05dfe70f`. In the conversion container, resolve
mesh paths under `/models/upstream/OpenBase/ROS/open_base` and save the
compiled specification as `/models/converted/openbase-163.xml`.

```bash
models="${ISAAC_TEST_MODELS:-$HOME/isaac_test_models}"
stage="$models/tmp/mujoco_physics_test-163"
out=$(mktemp -d)
mkdir -p "$stage"
scene=(docker run --rm --user 0:0 --label ws=gazebo_ws --label owner=mujoco_physics_test-163
  --entrypoint /opt/mujoco-venv/bin/python -v "$PWD:/work:ro" -w /work
  -v "$models/upstream:/models/upstream:ro" -e ISAAC_TEST_MODELS=/models
  -v "$out:/out" -e PYTHONPATH=/out/deps -e HOME=/tmp
  -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)")
"${scene[@]}" -v "$stage:/models/converted" "$MUJOCO_IMAGE" /models/converted/build.py
"${scene[@]}" "$MUJOCO_IMAGE" -m pip install --target /out/deps \
  numpy==1.26.4 pillow==11.3.0 imageio-ffmpeg==0.6.0 matplotlib
capture=("${scene[@]}" -v "$stage:/models/converted:ro" --device /dev/dxg
  -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12
  -e LD_LIBRARY_PATH=/usr/lib/wsl/lib -e MUJOCO_GL=egl
  -e PHYSICS_GPU="NVIDIA GeForce RTX 5070 Ti"
  "$MUJOCO_IMAGE" -m tools.openbase_sensor_evidence /out)
"$HEAVY" flock "$PERF_LOCK" bash -ec '
  test ! -e "$MEASURING"
  awk "\$1 > 8 {exit 1}" /proc/loadavg
  exec "$@"
' bash "${capture[@]}"
unlink "$stage/openbase-163.xml"
```

Before running, set `HEAVY` to the workspace heavy slot wrapper, `PERF_LOCK`
to the shared perf-measure.lock path and export `MEASURING` with the shared
GPU window marker path. Prepare the temporary `build.py` in the staging
directory before the conversion command. On a busy host wait five minutes
before retrying. Verify the actual renderer and both one-minute loads in
`run_env`. The result JSON, source frame manifest, three charts and MP4
appear together in `$out`.

## #166 Forklift blocky pickup and release

Prepare the [local scene](166-forklift-blocky-driver.md) under
`$ISAAC_TEST_MODELS/tmp/mujoco_physics_test-166/converted/mujoco`.
Use an empty output directory and a separate directory of Python 3.12
dependencies so ROS can run without network access. Run the build and
container through the workspace heavy-job wrapper. Set `HEAVY` to its path.

```bash
export ISAAC_TEST_MODELS=${ISAAC_TEST_MODELS:-$HOME/isaac_test_models}
export OUT=$(mktemp -d)
stage=$ISAAC_TEST_MODELS/tmp/mujoco_physics_test-166
python3 -m pip install --only-binary=:all: --python-version 3.12 --target "$OUT/deps" \
  pytest==9.2.0 pyyaml Pillow==11.3.0 imageio-ffmpeg==0.6.0 matplotlib==3.10.8
owner=mujoco_physics_test-166
labels=(--label ws=gazebo_ws --label owner="$owner")
image="gzws/${owner}:rc2"
"$HEAVY" docker buildx build --builder gazebo_ws --load "${labels[@]}" -t "$image" - <docker/166.Dockerfile
"$HEAVY" docker run --rm "${labels[@]}" --network none --device /dev/dxg \
  -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib \
  -e MUJOCO_GL=egl -e ROS_DOMAIN_ID=166 -e ROS_LOCALHOST_ONLY=1 \
  -e PHYSICS_IMAGE="$(awk 'NR==2{print $2}' docker/166.Dockerfile)" \
  -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" -e PHYSICS_HOST=local-WSL2 \
  -e PHYSICS_GPU="NVIDIA GeForce RTX 5070 Ti" -e PYTHONDONTWRITEBYTECODE=1 \
  -e ISAAC_TEST_MODELS=/models -v "$stage:/models:ro" -v "$PWD:/work:ro" -w /work \
  -v "$OUT:/out" --entrypoint bash "$image" -ec '
    source /opt/ros/jazzy/setup.bash
    export PYTHONPATH=/out/deps:$PYTHONPATH
    PHYSICS_RENDERER=$(python -c "import mujoco; c=mujoco.GLContext(64,64); c.make_current(); from OpenGL import GL; print(GL.glGetString(GL.GL_RENDERER).decode()); c.free()")
    export PHYSICS_RENDERER
    test "$PHYSICS_RENDERER" = "D3D12 ($PHYSICS_GPU)"
    topics=$(ros2 topic list --no-daemon --spin-time 2)
    echo "$topics"
    test "$topics" = "$(printf "/parameter_events\n/rosout")"
    python -m src.script.exp_forklift_blocky_driver --out /out/166.json \
      --chart /out/166-forklift-cycle.png --video /out/166.mp4
  '
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=r_frame_rate,avg_frame_rate,duration,nb_read_frames "$OUT/166.mp4"
ffmpeg -i "$OUT/166.mp4" -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -f null -
sort -u "$OUT/166.source-sha256.txt" | wc -l
```

## #167 OpenBase ROS true L2

Use the local-only converter with GuiRitter/OpenBase at `05dfe70f` under
`$ISAAC_TEST_MODELS/upstream/OpenBase/ROS/open_base`. The input is
`urdf/description.urdf` (SHA-256
`8226a3da5ac76cbfa9227e3a1c8755a726f0f732635cdee9b96aca8ce344cc72`).
Stage the temporary MJCF as `tmp/mujoco_physics_test-167/openbase-167.xml`
under the same model root. Preserve URDF link poses, joint axes, inertias
and STL meshes. Use a free chassis at z = 0.020 m, rim and passive roller
damping of 1e-6 and 1e-8 respectively, and armature 1e-8 on all hinges.
Use three rim velocity servos named for their joints (gain 0.01 N·m·s/rad,
torque limits ±0.035 N·m). Enable only base and roller contacts with the
floor, with sliding friction 1, condim 3 and an elliptic cone. Use implicitfast
at 1/1200 s with 50 solver iterations. Keep the conversion and assets local.

Build from the repository root. Set `ISAAC_TEST_MODELS` to the absolute
staging root so the read-only mount preserves the local mesh paths.
Run with the workspace heavy-job wrapper on WSL2.

```sh
owner=mujoco_physics_test-167
tag="gzws/$owner:rc2"
docker buildx build --builder gazebo_ws --load --label ws=gazebo_ws \
  --label owner="$owner" -t "$tag" -f docker/167.Dockerfile docker
mkdir -p out
python3 -m pip install --only-binary=:all: --python-version 3.12 --target out/deps \
  pytest==9.2.0 pyyaml Pillow==11.3.0 imageio-ffmpeg==0.6.0 matplotlib==3.10.8 numpy==2.2.6
docker run --rm --network none --label ws=gazebo_ws --label owner="$owner" \
  --device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12 \
  -e LD_LIBRARY_PATH=/usr/lib/wsl/lib -e MUJOCO_GL=egl -e MPLBACKEND=Agg \
  -e ROS_DOMAIN_ID=167 -e ROS_LOCALHOST_ONLY=1 -e ISAAC_TEST_MODELS \
  -v "$ISAAC_TEST_MODELS:$ISAAC_TEST_MODELS:ro" -v "$PWD:/work:ro" \
  -v "$PWD/out:/out" -w /work -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -e PHYSICS_IMAGE="$(awk 'NR==2{print $2}' docker/167.Dockerfile)" \
  -e 'PHYSICS_GPU=NVIDIA GeForce RTX 5070 Ti' --entrypoint bash "$tag" -ec '
  source /opt/ros/jazzy/setup.bash
  export PYTHONPATH=/out/deps:$PYTHONPATH
  topics=$(ros2 topic list --no-daemon)
  test "$topics" = "$(printf "/parameter_events\\n/rosout")"
  PHYSICS_RENDERER=$(python -c "import mujoco
ctx = mujoco.GLContext(768, 432)
ctx.make_current()
from OpenGL.GL import GL_RENDERER, glGetString
print(glGetString(GL_RENDERER).decode())
ctx.free()")
  export PHYSICS_RENDERER
  test "$PHYSICS_RENDERER" = "D3D12 ($PHYSICS_GPU)"
  python -m src.script.exp_openbase_ros_true_l2 --out /out/openbase-ros-true-l2.json \
    --chart /out/openbase-ros-true-l2.png --video /out/openbase-ros-true-l2.mp4'
```

Each case settles for one second before one ROS Twist sets the three
rim targets for two seconds. The forward check limits each XY displacement
error to 0.05 m. The chart compares motion to the integrated body command.
Rolling slip uses the roller point velocity along the wheel tangent at
active floor contacts. Average squared speeds first within each sampled
frame and then across frames with contact before taking the square root.
The video uses one frame per 20 physics steps. The two SHA-256 arrays
cover RGB frames before and after the HUD. Remove the temporary MJCF
after verification.
