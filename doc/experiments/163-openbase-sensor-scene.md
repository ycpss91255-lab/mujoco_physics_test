# OpenBase L2 sensor scene

The archived Isaac scene places an OpenBase L2 robot at the origin and delegates sensor definitions to its USD. The staged L2 override marks the base kinematic. The composed staged scene on the MuJoCo host contains the base link and has no authored sensor prims or wheel joints. The archived YAML records no sensor mounts, IMU or odometry channels, measurements, or thresholds. This counterpart keeps the base fixed for a sensor acceptance fixture and uses the pinned upstream OpenBase chassis with its wheel and roller joints. [Archived YAML](https://github.com/ycpss91255-lab/isaac/blob/8dac5998cadddc82da29ab3e921879544455d5f9/src/scene/sensor_test_bench.yaml) · [Upstream OpenBase URDF](https://github.com/GuiRitter/OpenBase/blob/05dfe70f8efb207b20a9f2b79d7883473ce044cc/ROS/open_base/urdf/description.urdf)

The LiDAR site and both camera frames are attached to `base_link`, co-located 0.28 m above its origin and facing forward along base +X. The fixture moves a red box along that axis against a blue-walled room. LiDAR takes a clockwise instantaneous sweep with 16 interleaved elevations and 1,810 columns at 10 Hz. The range gate is 1–100 m with −1 for no return. An independent slab intersection against the floor, walls and moving box checks every range and miss within 1 mm. The depth camera emits float32 axial meters at 1280 × 720, 87° × 58° and 0.6–6 m, with infinity for no hit. The RGB camera emits uint8 RGB at 1280 × 800, 90° × 65° and clips at 0.1–20 m. Both run at 30 Hz in simulation time. Depth checks the box face at the center pixel within 1 mm. Both camera outputs check the projected box width on the center row within 3 px. RGB also checks red target and blue wall pixels. The output hashes test that moving geometry produces new samples. [Isaac LiDAR and D455 profiles](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35) · [Published benchmark scripts](https://github.com/ycpss91255-lab/isaac_physics_test/issues/35#issuecomment-7372357646)

The CPU rays omit RTX returns, noise, and motion distortion within a sweep. Rasterized pinhole output omits stereo matching, IR and hardware transport. The sensor mount is a fixture choice because the archived configuration leaves it implicit. The run uses raw MuJoCo without ROS 2.

## Reproduce locally

Prepare `converted/openbase-163.xml` under `ISAAC_TEST_MODELS` (default `~/isaac_test_models`) outside the repository. Use `upstream/OpenBase/ROS/open_base/urdf/description.urdf` from the pinned checkout. In a temporary converter, resolve the `package://open_base/` mesh paths inside that package and set the URDF's MuJoCo compiler attributes `strippath=false`, `fusestatic=false` and `discardvisual=false`. Load it with `mujoco.MjSpec.from_string`, compile it and write `spec.to_xml()` with the mesh references still pointing to the staged tree.

For the WSL2 run, mount the staged `upstream` and temporary conversion directories read-only as `upstream` and `converted` under the model root. Use Docker with `--device /dev/dxg -v /usr/lib/wsl:/usr/lib/wsl:ro -e GALLIUM_DRIVER=d3d12 -e LD_LIBRARY_PATH=/usr/lib/wsl/lib`. Verify the result records `D3D12 (NVIDIA GeForce RTX 5070 Ti)`.

Run with MuJoCo 3.9.0, NumPy, PyOpenGL, Pillow, Matplotlib, imageio-ffmpeg, FFmpeg and ffprobe.

```sh
export MUJOCO_GL=egl
python -m pytest -q -rs test/unit
python -m src.script.exp_openbase_sensor_scene --out evidence/163-openbase-sensor-scene.json
python -m tools.openbase_sensor_evidence evidence
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json evidence/163-openbase-sensors.mp4
ffmpeg -i evidence/163-openbase-sensors.mp4 \
  -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode passthrough -an -f null -
```

The recorder maps each simulation tick to one 60 fps frame. Four simulation seconds produce 240 frames. The camera panels hold each sample for two frames and LiDAR holds for six. The manifest records raw sensor payload hashes and pre-encode display hashes including the simulation clock. Count distinct sensor states using the three payload hashes together. The cadence check verifies the schedule by construction because the sampler selects the ticks. Wall rates measure acquisition and validation throughput separately and have no acceptance threshold.
