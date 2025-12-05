**Gen Rain 使用说明**

本说明针对仓库中的 `addrain.py` 脚本，介绍各参数含义、推荐基准值（以 1080P/1024x1024 为基准）、调节建议以及 Windows PowerShell 下的示例命令。

**简介**
- **目的**: 使用 `addrain.py` 在输入图片上生成不同强度、方向和样式的雨遮罩效果。
- **位置**: 脚本位于仓库根目录，文件名为 `addrain.py`。

**参数说明**
- **`--noise`**: 噪声强度（整数，基准值以 1080P 为准）。影响雨点/雨线数量与亮度，数值越大雨越密集/显眼。
- **`--rain_len`**: 单条雨线的像素长度（基准值）。脚本会按图片分辨率缩放该值。
- **`--rain_angle`**: 雨线角度（度数，正负表示左右倾斜）。增大绝对值可产生更斜的雨。
- **`--rain_thickness`**: 雨线厚度（像素，基准值）。分辨率越高建议越厚以保持可见性。
- **`--alpha`**: 融合度（0.0–1.0），脚本里用于控制雨条亮度/显著性，越大越突出。

**脚本自动缩放说明**
- **`get_scale_factor`**: 脚本会根据当前图片尺寸与基准（在代码中采用 `1024x1024`）计算线性尺度因子，并按此对 `noise`、`rain_len`、`rain_thickness` 进行缩放，保证不同分辨率下视觉效果一致。用户只需调整基准值，脚本会自动适配实际图片。

**推荐基准值（传入参数为“1080P 基准”）**
- **轻雨（稀疏、细）**:
  - `--noise` : 200–450
  - `--rain_len` : 6–12
  - `--rain_angle` : -10 至 10
  - `--rain_thickness` : 2–4
  - `--alpha` : 0.3–0.6
- **中雨（可见雨条）**:
  - `--noise` : 450–800
  - `--rain_len` : 10–20
  - `--rain_angle` : -15 至 15
  - `--rain_thickness` : 4–8
  - `--alpha` : 0.6–0.85
- **暴雨（粗且密、明显遮挡）**:
  - `--noise` : 800–1400
  - `--rain_len` : 18–40
  - `--rain_angle` : -30 至 30
  - `--rain_thickness` : 8–16
  - `--alpha` : 0.85–1.0

**细节建议与调优技巧**
- **雨的方向**: 调整 `--rain_angle`（±20~30 更明显）。
- **拖尾感/模糊**: 增大 `--rain_len` 并适当加粗 `--rain_thickness`，或在 `rain_blur` 中增大高斯核大小。
- **更融入场景**: 降低 `--alpha`，使雨条更暗更透明；相反提高 `--alpha` 可让雨条更突出。
- **随机化参数**: 若期望生成多样化数据集，可以在调用脚本前使用随机范围（脚本示例已在循环内随机生成基准值）。

**Windows PowerShell 示例命令**
在仓库根目录或指定路径运行以下命令（按需替换路径）：

```powershell
# 轻雨示例
python addrain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\img\*.png" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\" --noise 300 --rain_len 8 --rain_angle 5 --rain_thickness 3 --alpha 0.45

# 中雨示例
python addrain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\img\*.png" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\" --noise 650 --rain_len 14 --rain_angle 10 --rain_thickness 6 --alpha 0.75

# 暴雨示例
python addrain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\img\*.png" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\" --noise 1100 --rain_len 30 --rain_angle -15 --rain_thickness 12 --alpha 0.95
```

**脚本内部注意点**
- `addrain.py` 中存在两个合成函数：`alpha_rain`（使用自定义混合公式）与 `add_rain`（使用 `cv2.addWeighted`）。当前主流程调用了 `alpha_rain`。若想尝试不同混合效果，可切换为 `add_rain` 并调整 `alpha`。
- `get_noise` 的实现使用了阈值与卷积核来生成雨点分布，`value` 参数会在函数内部乘以 `0.01` 参与阈值判断，传入较大整数会显著增加密度。

**下一步建议**
- 若需要更自然的雨滴效果，可考虑：
  - 在雨条末端加入亮度渐变或高光（模拟反光）
  - 添加镜头模糊（bokeh）或沿运动方向的动感模糊
  - 生成不同尺度的雨层（前景粗雨 + 背景细雨）并分层融合

---

若需要，我可以：
- 将本 README 合并到仓库根 `README.md` 中的某节；
- 或修改脚本以增加命令行随机种子、切换混合模式或导出参数日志。

文件位置: `gen_rain_readme.md`
