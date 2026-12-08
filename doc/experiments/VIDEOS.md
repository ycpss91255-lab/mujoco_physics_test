# MuJoCo law-lane videos

The [result video pull request](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/51#result-videos) includes the H.264 clips and frame counts. Each clip was regenerated with MuJoCo 3.12.0 and EGL at 60 fps. The recorder samples the simulation clock every 1/60 s, interpolates poses between physics steps when needed, and checks the HUD measurements against the committed JSON. D1-viz uses a 6,000 Hz physics grid for its side-by-side rendering. Blue and green geometry makes inertial-only joints visible, and A-189 magnifies the hinge angle 200×. #209 holds a static camera and scene.

## Reproduce

Run from the repository root inside the MuJoCo simulator image with `/opt/mujoco-venv/bin/python`, Pillow and imageio-ffmpeg installed. See [image setup](REPRODUCE.md#1-environment). Bind-mount the checkout and a writable output directory when using a container.

```sh
MUJOCO_GL=egl /opt/mujoco-venv/bin/python -m tools.record_law_videos --out-dir /tmp/law-videos
MUJOCO_GL=egl /opt/mujoco-venv/bin/python -m tools.record_law_videos --out-dir /tmp/law-videos B-218 D1-viz
```

The optional item names select a subset. Use `--results` to check against a separate directory of law result JSON files. The recorder replaces a clip only after its measurement check succeeds.

| Experiment | Recording | Duration |
|---|---|---:|
| [P0](../../test/results/P0.json) | [MP4](https://github.com/user-attachments/assets/3709145a-25c9-4c89-99be-969c487c8645) | 4.2 s |
| [A-212](../../test/results/A-212.json) | [MP4](https://github.com/user-attachments/assets/9e5ea20e-af6d-48cb-81a4-8f283d4d2b8f) | 0.9 s |
| [A-227](../../test/results/A-227.json) | [MP4](https://github.com/user-attachments/assets/c82b383c-8124-4424-8b3c-e91e1d41d405) | 1.8 s |
| [A-216](../../test/results/A-216.json) | [MP4](https://github.com/user-attachments/assets/e0915c8c-5ba0-4ddc-8a24-6a28d7126ffb) | 7.5 s |
| [A-219](../../test/results/A-219.json) | [MP4](https://github.com/user-attachments/assets/2012fca3-a75c-49a7-a6c1-ae80239b8119) | 2.417 s |
| [A-189](../../test/results/A-189.json) | [MP4](https://github.com/user-attachments/assets/29bab22d-9c23-42a4-8ab3-0424a82e1605) | 0.7 s |
| [B-215](../../test/results/B-215.json) | [MP4](https://github.com/user-attachments/assets/959aaba2-7156-414f-bc72-909aafa4ced0) | 6 s |
| [B-218](../../test/results/B-218.json) | [MP4](https://github.com/user-attachments/assets/73da9fd8-7fdc-4ee3-8df4-6a0ae33a64d7) | 6.15 s |
| [B-220](../../test/results/B-220.json) | [MP4](https://github.com/user-attachments/assets/ea27375f-8f34-4063-8b22-69fe0b916971) | 14 s |
| [C-221](../../test/results/C-221.json) | [MP4](https://github.com/user-attachments/assets/37d8a5fd-9abe-4ac4-a202-83cfafc89285) | 16.5 s |
| [C-229](../../test/results/C-229.json) | [MP4](https://github.com/user-attachments/assets/d6c5390f-d41b-493f-bb0d-eeff76eecc18) | 2.5 s |
| [D1](../../test/results/D1.json) | [MP4](https://github.com/user-attachments/assets/82eddfa1-775f-4c92-a64d-0441fbf58699) | 7 s |
| [D2](../../test/results/D2.json) | [MP4](https://github.com/user-attachments/assets/4bd9f368-8fd9-4400-a02a-25d4fa3af78a) | 7 s |
| [D1-viz](../../test/results/D1-viz.json) | [MP4](https://github.com/user-attachments/assets/3adba8c8-38b6-4614-8f84-b07e98b8f166) | 5 s |
| [#209](../../test/results/209.json) | [MP4](https://github.com/user-attachments/assets/047ccfab-e53f-4ad9-a73d-7ef7582bbe08) | 6 s |
| [#94](../../test/results/94.json) | [MP4](https://github.com/user-attachments/assets/2350316c-2287-44ad-ae8d-8874d16e7044) | 42 s |
