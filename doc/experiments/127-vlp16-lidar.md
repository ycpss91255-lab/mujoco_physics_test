# VLP-16 LiDAR cost and cadence

Run on a MuJoCo host with MuJoCo 3.12, NumPy, Matplotlib, Pillow, imageio-ffmpeg and FFmpeg/ffprobe. The experiment opens the staged `vlp16.usda` below `ISAAC_TEST_MODELS` (default `~/isaac_test_models`). It creates the primitive room in memory.

Run the timing loop and static control together under the shared performance lock. Mount the models read-only and set `PHYSICS_IMAGE`, `PHYSICS_GPU` and `PHYSICS_RENDERER` to the image reference, GPU and verified GL renderer. The summary takes the initial Linux one-minute load from the first baseline and the final load from the static control. Keep the trial order below.

From the repository root, run each measurement in a fresh process. The defaults pace the app at 60 Hz, with 120 warmup and 600 measured frames. The sensor sweeps clockwise and produces one complete range array every six frames. The box moves along one wall in all four arms. The static control holds the room and sensor poses fixed.

```bash
mkdir -p evidence

for repeat in 1 2 3; do
    case "$repeat" in
        1) order="0 1 2 4" ;;
        2) order="4 2 1 0" ;;
        3) order="2 0 4 1" ;;
    esac
    for sensors in $order; do
        python -m src.script.exp_vlp16_lidar_cost "$sensors" "evidence/run-$repeat-$sensors.json"
    done
done

python -m src.script.exp_vlp16_lidar_cost 4 evidence/static-control.json --static
python -m tools.vlp16_lidar_evidence summarize evidence test/results/127-vlp16-lidar.json doc/experiments/charts
python -m tools.vlp16_lidar_evidence record evidence/127-vlp16-lidar.mp4
ffprobe -v error -select_streams v:0 -count_frames \
    -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
    -of json evidence/127-vlp16-lidar.mp4
ffmpeg -hide_banner -i evidence/127-vlp16-lidar.mp4 \
    -vf mpdecimate=hi=0:lo=0:frac=0 -fps_mode vfr -f null -
```

Active frame CPU time includes the physics step, batched rays, range filtering and the sweep checksum. Ray CPU time covers batch preparation, intersections and range filtering, divided by the sensor sweeps completed across the process. Peak RSS is the Linux process high-water mark. Scan cadence divides completed sweeps by the full paced window. A hit-bearing sweep counts as distinct when its range-array hash differs from the preceding sweep. The first hit-bearing sweep is counted.

Video is measured separately. The paced run copies four range arrays per tick (about 159 MiB total for six seconds). Rendering and encoding follow capture so they cannot stall the sensor loop. Each frame shows the latest ray readings per column, with the newly acquired sector marked below each panel. The source-frame manifest includes the SHA-256 of the newly acquired ranges, the combined range arrays and the RGB frame sent to the encoder.
