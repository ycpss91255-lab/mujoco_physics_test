# mujoco_physics_test

**[English](../../README.md)** | **[繁體中文](README.zh-TW.md)** | **[简体中文](README.zh-CN.md)** | **[日本語](README.ja.md)**

這個儲存庫提供 MuJoCo 3.12.0 的物理驗收實驗。驅動程式用基本幾何建立 MJCF 場景，直接呼叫 MuJoCo Python API，比對姿態追蹤、摩擦、致動器限制和 PD 驅動的量測與物理定律。適用的判準也用於固定版本的 Isaac Sim 6.2.0 資料。

## 執行環境

請使用包含 `/opt/mujoco-venv` Python 繫結的 MuJoCo 模擬器映像。

## 儲存庫結構

- [實驗程式與共用物理定律](../../src/script)
- [單元測試](../../test/unit)
- [MuJoCo 量測結果](../../test/results)
- [Isaac 參考量測與來源提交](../../test/isaac_ref)

## 執行與查閱

- [實驗重現與影片錄製](../experiments/REPRODUCE.md)
- [MuJoCo 與 Isaac 比較](../COMPARISON.md)

## 授權

[Apache-2.0](../../LICENSE)
