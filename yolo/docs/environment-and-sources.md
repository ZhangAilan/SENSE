# 开发环境与源码来源

| 项目 | 版本或名称 |
| --- | --- |
| WSL Ubuntu | 24.04.4 LTS |
| Conda 环境 | `yolo_py312` |
| Python | 3.12.16 |
| Ultralytics | 8.2.82 |
| RKNN-Toolkit2 | 2.3.2 |
| ONNX | 1.18.0 |

- **个人操作**由项目开发者使用 Ultralytics CLI 导出 ONNX，再执行 Model Zoo 的 `convert.py` 转换 RKNN。
- **Ultralytics 与 Rockchip 修改版**以第三方 Ultralytics 为基础，当前环境以可编辑方式安装 Rockchip 修改版，开发者本机路径，请根据自己的安装位置调整：`/home/delib/yolo_workspace/ultralytics_yolov8_rknn`。[Rockchip 修改版 Ultralytics](https://github.com/airockchip/ultralytics_yolov8)
- **Rockchip 官方示例**来自 Rockchip Model Zoo，开发者本机路径，请根据自己的安装位置调整：`/home/delib/rknn_model_zoo`。`examples/yolov8/python/convert.py` 是该项目的转换脚本。`examples/yolov8/python/yolov8.py` 是官方示例的本地修改版，修改者不详。[Rockchip Model Zoo](https://github.com/airockchip/rknn_model_zoo)
- **工具归属**中，RKNN-Toolkit2 由 Rockchip 提供，ONNX 为第三方工具。两套本地源码目录均缺少 Git 元数据，精确上游提交待确认。
