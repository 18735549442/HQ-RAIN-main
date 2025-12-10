**augment_rain 使用说明**

本文件针对仓库中的 `augment_rain.py`（增强版雨合成脚本）提供参数说明、原理简述、参数效果对比与常用示例命令。

**脚本位置**
- `augment_rain.py`（仓库根目录）

**功能概览**
- 多层雨（`--layers`）：支持生成前景/背景多层雨，前景层更粗更明显，背景层更细更柔和。
- 混合模式（`--blend_mode`）：支持 `alpha`、`add`、`screen` 三种混合方式以控制雨与场景的视觉关系。
- 镜头模糊（`--lens_blur`）：对最终图像做简易高斯模糊以模拟景深或焦外。
- 随机种子（`--seed`）：用于复现随机结果。
- 分辨率自适应（内部 `get_scale_factor`）：以 `1024x1024` 为基准自动缩放传入基准参数，保证不同分辨率下视觉一致性。

**命令行参数（重要）**
- `--input_dir`：输入路径的 glob 模式（例如 `img\*.png`）。
- `--output_dir`：输出目录。
- `--noise`：基准噪声强度（整数，传入为 1080P/1024 基准值）。控制雨点/雨条数量与分布密度。
- `--rain_len`：基准雨线长度（像素，基准）。越大产生更长的雨拖尾。
- `--rain_angle`：雨线角度（度数，正负表示左右倾斜）。
- `--rain_thickness`：基准雨线厚度（像素，基准）。分辨率越高建议越厚。
- `--alpha`：融合强度（0.0-1.0）。在不同混合模式下代表不同语义（整体强度 / 亮度混合比例）。
- `--blend_mode`：混合模式，`alpha|add|screen`（详见下文）。
- `--layers`：雨层数量（1-4 推荐）。
- `--lens_blur`：镜头模糊强度（0 表示关闭，值越大模糊越明显）。
- `--seed`：随机种子（整数），用于复现随机参数与噪声。

**参数效果与原理（简明）**
- `noise`（噪声强度）：脚本通过随机噪声生成雨点分布，随后用线状核与高斯模糊把噪声变为雨条；`noise` 越大，生成的线条越多、更密集。
- `rain_len`：控制对角线核的尺寸，决定单条雨线的长度，越大拖尾感越强。
- `rain_angle`：在生成雨条时对核做旋转，角度改变能使雨线呈不同斜度。
- `rain_thickness`：决定用于模糊核的大小（粗细），结合 `rain_len` 可控制雨条的视觉粗细与模糊程度。
- `alpha`（融合强度）：对不同混合模式含义略有差异：
  - 在 `alpha` 模式中，代表雨对原图的覆盖程度（脚本实现是基于雨强度的遮罩混合）；
  - 在 `add`/`screen` 中，作为融合强度插值系数，数值越大雨对结果影响越明显。
- `blend_mode`（混合模式原理简述）：
  - `alpha`：线性或遮罩式混合，表现为雨“覆盖”在场景上，适合产生遮挡感；
  - `add`：线性相加 / 加亮，适合夜间灯光下发光拖尾，但容易饱和；
  - `screen`：滤屏混合（1-(1-I)*(1-B)），对暗区提亮更显著且保留细节，视觉更柔和自然。
- `layers`：分层合成（从背景到前景），一般背景层 noise 和 thickness 小，前景层更强以表现近处粗雨。
- `lens_blur`：对最终合成做高斯模糊，模拟镜头焦外或轻微运动模糊，注意过强会丢失雨条细节。

**使用建议（经验值）**
- 轻雨：`--noise 200-450 --rain_len 6-12 --rain_thickness 2-4 --alpha 0.3-0.6 --layers 1`。
- 中雨：`--noise 450-800 --rain_len 10-20 --rain_thickness 4-8 --alpha 0.6-0.85 --layers 1-2`。
- 暴雨/近景：`--noise 800-1400 --rain_len 18-40 --rain_thickness 8-16 --alpha 0.85-1.0 --layers 2-3`。
- 夜间/带强光：优先使用 `--blend_mode screen` 或小幅 `add`（alpha 降低以避免快速饱和）。
- 多层：推荐 `--layers 2`（背景细雨 + 前景粗雨）能显著提升自然度，但计算量增加。
- 若需复现：使用 `--seed <int>` 保证相同的噪声与随机参数。

**示例命令（PowerShell）**
```powershell
# 轻雨
python augment_rain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\img\*.png" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\light\" --noise 300 --rain_len 8 --rain_angle 5 --rain_thickness 3 --alpha 0.5 --layers 1 --blend_mode screen --lens_blur 1.0

python augment_rain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\school_img\*.jpg" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\light\" --noise 300 --rain_len 10 --rain_angle 5 --rain_thickness 4 --alpha 0.5 --layers 1 --blend_mode screen --lens_blur 1.0

# 中雨，2 层，screen 模式（夜间/光晕更柔和）
python augment_rain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\school_img\*.jpg" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\medium\" --noise 650 --rain_len 14 --rain_angle 10 --rain_thickness 6 --alpha 0.6 --layers 2 --blend_mode screen --lens_blur 1.0

# 暴雨，前景粗雨（高覆盖）
python augment_rain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\img\*.png" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\heavy\" --noise 1100 --rain_len 30 --rain_angle -15 --rain_thickness 12 --alpha 0.95 --layers 3 --blend_mode alpha --lens_blur 0.5
```

**调试与扩展建议**
- 若觉得雨条过于锐利，可适当增加 `rain_thickness` 或 `lens_blur`。若雨条太模糊则减小这两者。
- `blend_mode=add` 在强光区域很容易造成饱和，建议搭配较小 `alpha`（例如 0.08-0.35）。
- 想要更真实的溅射或基于物体边界的溅射，需结合语义分割或边缘检测在物体边缘生成高亮，当前脚本已移除简单溅射实现以保持参数简洁。

---

文件位置：`augment_rain_readme.md`

如果你希望，我可以：
- 把本说明合并进仓库根 `README.md` 的某一节；
- 再次为你加入可选的、更真实的溅射（基于边缘/深度）实现；
- 或自动运行三种 `--blend_mode` 对比并生成并排结果图用于视觉比较。

**更新：每层参数随机化（0.8–1.2）与可复现性**

- 变更说明：在 `augment_rain.py` 的 `process` 中，针对每一层雨迹生成，`rain_len`、`rain_thickness` 与 `rain_angle` 会在基准值上乘以一个随机缩放因子 `rand_factor`，其范围为 `0.8` 到 `1.2`（每层独立随机）。这样可以在同一组基准参数下生成更多样化的雨迹样式。  
- 受控随机性：脚本保留了 `--seed` 参数；若传入相同的 `--seed`，生成过程（包括上述随机因子）将可复现。若不提供 `--seed`，则每次运行会产生不同结果。  
- 影响范围：随机化会影响三项参数：`rain_len`（长度）、`rain_thickness`（粗细）和 `rain_angle`（角度，按比例抖动，保留符号）。每层采用独立的 `rand_factor`，因此前景与背景层会有所差异，视觉上更自然。  
- 示例（保持可复现）：
```powershell
python augment_rain.py --input_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\school_img\*.jpg" --output_dir "C:\Users\26799\CodeProjects\HQ-RAIN-main\rain\medium\" --noise 650 --rain_len 14 --rain_angle 10 --rain_thickness 6 --alpha 0.6 --layers 2 --blend_mode screen --lens_blur 1.0 --seed 42
```
- 可配置项建议：当前随机范围固定为 `0.8-1.2`；如果你希望自定义抖动幅度，我可以把抖动范围暴露为命令行参数（例如 `--jitter 0.2`，表示 ±20%）。
 - 可配置项建议：当前随机范围固定为 `0.8-1.2`，脚本现已支持通过命令行参数 `--jitter` 自定义抖动幅度，例如 `--jitter 0.2` 表示 ±20%（即 0.8–1.2）。

**`--jitter`（新）**
- 说明：控制对每层 `rain_len` / `rain_thickness` / `rain_angle` 的比例抖动幅度。数值 `j` 表示随机因子在 `[1-j, 1+j]` 范围内采样；例如 `--jitter 0.2` 产生 `0.8-1.2` 区间的随机缩放。
- 默认：`0.2`（即 ±20%）。
- 可复现：该随机化受 `--seed` 控制，传入相同 `--seed` 会得到相同的随机化结果。

