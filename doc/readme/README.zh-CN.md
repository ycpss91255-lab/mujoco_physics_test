# mujoco_physics_test

**[English](../../README.md)** | **[繁體中文](README.zh-TW.md)** | **[简体中文](README.zh-CN.md)** | **[日本語](README.ja.md)**

此仓库提供 MuJoCo 3.12.0 物理验收实验。驱动程序用基本几何构建 MJCF 场景，直接调用 MuJoCo Python API，按物理定律验证姿态跟踪、摩擦、执行器限制和 PD 驱动。在适用的实验中，同一判据也用于固定版本的 Isaac Sim 6.2.0 数据。

## 运行环境

请使用包含 `/opt/mujoco-venv` Python 绑定的 MuJoCo 仿真镜像。

## 仓库结构

- [实验脚本和共享物理定律](../../src/script)
- [单元测试](../../test/unit)
- [MuJoCo 测量结果](../../test/results)
- [Isaac 参考测量和源提交](../../test/isaac_ref)

## 运行与查看

- [复现实验并录制视频](../experiments/REPRODUCE.md)
- [MuJoCo 与 Isaac 对比](../COMPARISON.md)

## 许可证

[Apache-2.0](../../LICENSE)
