# MuJoCo law-lane videos

The [result video pull request](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/9#result-videos) includes the H.264 clips and the observed values from the law lane. Each recording was regenerated with MuJoCo 3.12.0 using the EGL renderer. The recorder samples post-step poses and checks the values shown in the HUD against the committed JSON. Blue and green guide geometry is added to the renderer for inertial-only joints. A-189's pointer magnifies the hinge angle 200×. #209 uses a fixed camera and a static scene.

## Reproduce

Run from the repository root inside the MuJoCo simulator image with `/opt/mujoco-venv/bin/python`, Pillow and imageio-ffmpeg installed. See [image setup](REPRODUCE.md#1-environment). Bind-mount the checkout and a writable output directory when using a container.

```sh
MUJOCO_GL=egl /opt/mujoco-venv/bin/python -m tools.record_law_videos --out-dir /tmp/law-videos
MUJOCO_GL=egl /opt/mujoco-venv/bin/python -m tools.record_law_videos --out-dir /tmp/law-videos B-218 D1-viz
```

The optional item names select a subset. Use `--results` to check against a separate directory of law result JSON files. The recorder replaces a clip only after its measurement check succeeds.

| Experiment | Recording | Duration |
|---|---|---:|
| [P0](../../test/results/P0.json) | [MP4](https://github.com/user-attachments/assets/f482fdfa-4605-4aa5-b447-a777a9b5cbcc) | 8 s |
| [A-212](../../test/results/A-212.json) | [MP4](https://github.com/user-attachments/assets/d0b57d50-e28a-4149-91d2-769cbace0762) | 6 s |
| [A-227](../../test/results/A-227.json) | [MP4](https://github.com/user-attachments/assets/5e4fb8e9-68b9-4146-863d-ffda70818ba3) | 9 s |
| [A-216](../../test/results/A-216.json) | [MP4](https://github.com/user-attachments/assets/ba00b67f-7ea0-458d-8fa7-a8c41a90e981) | 8 s |
| [A-219](../../test/results/A-219.json) | [MP4](https://github.com/user-attachments/assets/fed030df-0aae-405e-ab9a-6ce305c74f97) | 12 s |
| [A-189](../../test/results/A-189.json) | [MP4](https://github.com/user-attachments/assets/29c0581b-29df-4438-8e42-034b2ac52c70) | 6 s |
| [B-215](../../test/results/B-215.json) | [MP4](https://github.com/user-attachments/assets/d0c721f1-e386-49c2-aeae-83e690bfca52) | 9 s |
| [B-218](../../test/results/B-218.json) | [MP4](https://github.com/user-attachments/assets/df40531a-fe4c-46ad-a5c6-c01ed71d55f8) | 16 s |
| [B-220](../../test/results/B-220.json) | [MP4](https://github.com/user-attachments/assets/c7a536b5-6aee-466d-95b9-960bb940bad7) | 14 s |
| [C-221](../../test/results/C-221.json) | [MP4](https://github.com/user-attachments/assets/436a99fc-3892-4498-ae4c-29c4b5aa02a8) | 12 s |
| [C-229](../../test/results/C-229.json) | [MP4](https://github.com/user-attachments/assets/0705d0bb-57f4-41aa-9298-dd2103519d63) | 6 s |
| [D1](../../test/results/D1.json) | [MP4](https://github.com/user-attachments/assets/bf3b5651-0874-4630-8cb9-15cf73d75d1f) | 7 s |
| [D2](../../test/results/D2.json) | [MP4](https://github.com/user-attachments/assets/6eb64b6c-5bbc-42a3-b347-2ef47e95616a) | 7 s |
| [D1-viz](../../test/results/D1-viz.json) | [MP4](https://github.com/user-attachments/assets/6e16c231-a881-4e6b-9ccc-aacf9dfb9435) | 7 s |
| [#209](../../test/results/209.json) | [MP4](https://github.com/user-attachments/assets/1aea7d3e-0e8a-464d-83f9-55e6c90dbf76) | 6 s |
| [#94](../../test/results/94.json) | [MP4](https://github.com/user-attachments/assets/caff8a48-6f12-44d8-914a-76994beb6519) | 11 s |
