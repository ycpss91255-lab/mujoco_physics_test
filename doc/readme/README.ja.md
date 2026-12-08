# mujoco_physics_test

**[English](../../README.md)** | **[繁體中文](README.zh-TW.md)** | **[简体中文](README.zh-CN.md)** | **[日本語](README.ja.md)**

MuJoCo 3.12.0 の物理検証実験です。基本形状で MJCF シーンを構成し、MuJoCo の Python API を直接呼び出します。姿勢追従、摩擦、アクチュエータ制限、PD 制御の測定値を物理法則と比較します。適用できる判定基準は、固定した Isaac Sim 6.2.0 の測定値にも使用します。

## 実行環境

`/opt/mujoco-venv` に Python バインディングを含む MuJoCo イメージを使用してください。

## リポジトリ構成

- [実験ドライバーと共通の物理法則](../../src/script)
- [ユニットテスト](../../test/unit)
- [MuJoCo の測定結果](../../test/results)
- [Isaac の参照測定値とコミット](../../test/isaac_ref)

## 実験と結果

- [実験の再現と動画の収録](../experiments/REPRODUCE.md)
- [MuJoCo と Isaac の比較](../COMPARISON.md)

## ライセンス

[Apache-2.0](../../LICENSE)
