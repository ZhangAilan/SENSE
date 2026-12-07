# 模型导出与转换

## 导出 ONNX

从 `~/.bash_history` 定向查得使用 Rockchip 修改版 Ultralytics CLI 的命令。

```bash
yolo export model=../weights/yolov8n.pt format=onnx opset=12 simplify=True imgsz=640
```

命令使用相对模型路径，执行时的工作目录待确认。已从现有 ONNX 文件确认 opset 为 12，输入尺寸为 640 × 640。

## 转换 RKNN

历史记录中出现以下命令，使用 Rockchip Model Zoo 的 `examples/yolov8/python/convert.py`。

```bash
python convert.py ~/yolo_workspace/weights/yolov8n.onnx rk3588
```

命令显式指定 RK3588，量化类型和输出路径使用脚本默认值。当前脚本默认开启量化，默认输出为 `../model/yolov8.rknn`，配置均值为 `[0, 0, 0]`、标准差为 `[255, 255, 255]`，指向校准清单 `datasets/COCO/coco_subset_20.txt`（相对 Model Zoo 根目录）。

现有模型的内嵌元数据显示目标为 `rk3588`，编译器版本为 2.3.2，采用 INT8 非对称量化。开发环境的 RKNN-Toolkit2 版本也为 2.3.2。生成当前文件的具体命令执行记录、当时的脚本版本及实际校准样本待确认。
