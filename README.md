# mujoco_physics_test

Simulator differences · [Isaac Sim](https://github.com/ycpss91255-lab/isaac_physics_test/blob/main/doc/SIM_DIFFERENCES.md) · [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/main/doc/SIM_DIFFERENCES.md) · [MuJoCo](doc/SIM_DIFFERENCES.md)

**[English](README.md)** | **[繁體中文](doc/readme/README.zh-TW.md)** | **[简体中文](doc/readme/README.zh-CN.md)** | **[日本語](doc/readme/README.ja.md)**

Physics acceptance experiments for MuJoCo 3.12.0. The drivers build primitive MJCF scenes, step the raw MuJoCo Python API, and evaluate pose tracking, friction, actuator limits, and PD drive behavior against physical laws. The same criteria evaluate the pinned Isaac Sim 6.2.0 measurements where applicable.

## Prerequisites

Use a [MuJoCo simulator image](https://github.com/ycpss91255-lab/mujoco) with Python bindings in `/opt/mujoco-venv`. The [reproduction guide](doc/experiments/REPRODUCE.md) lists the image and one-shot commands.

## Repository structure

| Path | Contents |
|---|---|
| [src/script](src/script) | Velocity-semantics probe, experiment drivers, and the batch runner |
| [src/script/common](src/script/common) | Shared physics laws, result schema, drive, and L2 recipes |
| [test/unit](test/unit) | Unit tests and opt-in engine tests |
| [test/results](test/results) | Measured MuJoCo JSON results |
| [test/isaac_ref](test/isaac_ref) | Pinned Isaac measurements and source SHA |
| [tools](tools) | Isaac result adapter and comparison generator |
| [doc/reproduce](doc/reproduce) | For each new experiment, add reproduction instructions in `doc/reproduce/<issue>.md` only. |

## Run and inspect

- [Reproduce law and Isaac-matched runs and record the D1 demo](doc/experiments/REPRODUCE.md)
- [Compare Isaac Sim, Gazebo, and MuJoCo](doc/COMPARISON.md)

Run the engine-independent checks with `python -m pip install pytest pyyaml` and `python -m pytest -q test/unit`.

## License

[Apache-2.0](LICENSE)
