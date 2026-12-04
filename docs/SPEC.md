# 狼蛛 NOVA75 1.14" 彩屏 GIF 实机规范文档（SPEC）

本文档基于 **狼蛛（AULA）NOVA75** 机械键盘实机反复推送、排查、抓包与二进制对比实测总结，可作为日常制作 GIF 的黄金参数表，也可直接作为后续开发桌面/网页 GUI 程序的底层技术规格书。

---

## 1. 硬件显示基础参数

| 项目 | 实测参数 | 说明 |
| :--- | :--- | :--- |
| 屏幕物理尺寸 | **1.14 英寸 TFT 彩屏** | 右上角横屏（紧邻多功能金属旋钮） |
| 原生分辨率 | **`240 × 135`**（16:9 横屏） | 强烈建议预先精确裁剪至 `240 × 135`，避免驱动二次缩放 |
| 自定义动图槽位 | **1 个板载槽位** | 驱动每次点击「上传到键盘」都会覆盖旧自定义动图；如需多场景轮播，应将 2 个短片段拼接为 1 条长 GIF |
| 上传连接方式 | **必须 USB-C 有线模式** | 蓝牙 / 2.4G 无线下通常无法识别屏幕自定义或极易丢包花屏；建议直插电脑主板后置 USB 口 |
| 驱动上限（名义） | **≤ 141 帧**（部分固件 100 帧） | **注意：实际硬件流畅不花屏的安全天花板远低于 141 帧**，见下文黄金规范 |

---

## 2. 实机验证「黄金甜点规范」（`golden_hd`）

> 对应实机验收通过样本：[`samples/sample_gojo_zenitsu_balanced_64c_44f.gif`](../samples/sample_gojo_zenitsu_balanced_64c_44f.gif)

| 核心参数 | 黄金推荐值 | 硬红线（超过易出问题） | 原因 |
| :--- | :--- | :--- | :--- |
| **分辨率** | `240 × 135` | 任意非 16:9 尺寸 | 原生点对点，避免驱动拉伸模糊 |
| **总帧数** | **`20 ～ 44 帧`** | `> 60 帧` 风险剧增，`> 141 帧` 被截断 | 键盘板载 SPI Flash 显示缓存有限，90+ 帧会撑爆导致末段卡死 |
| **帧间隔（FPS）** | **`80ms`（12.5 FPS）** 或 `90～100ms` | `< 60ms`（> 16.7 FPS） | 1.14" SPI-TFT 物理刷新率约 10–13 FPS，设 40ms（25 FPS）会导致主控掉帧卡顿 |
| **单帧压缩体积（最关键！）** | **`≤ 8.5 KB / 帧`**（最佳 `4 ～ 8 KB/帧`） | **`≥ 11.5 KB / 帧`** | **实机对照实验证实的核心瓶颈**：单帧超 ~11 KB 会撑爆单帧解码缓存，出现约 16 条等距横线与错乱 |
| **预处理去噪** | **`MedianFilter(size=3)` 保边中值滤波** | 原片直接转存（带视频噪点/渐变颗粒） | 抹平暗部和皮肤不可见噪点、保留动漫清晰轮廓线，让 LZW 压缩率直接翻倍 |
| **色彩量化** | **每场景独立 `48 ～ 64 色`，关闭抖动（`dither=NONE`）** | `192～256 色` + `Floyd-Steinberg` 抖动 | Floyd-Steinberg 噪点让单帧体积暴涨 2–3 倍；动漫平涂无抖动反而更干净锐利 |
| **GIF 封装标志** | `GIF89a` · `loop=0` · `optimize=False` · `disposal=2` · `interlace=False` | 透明通道 / 差分帧 / 隔行扫描 | 杜绝嵌入式解码器残影、透明黑边与 Pillow 元数据异常 |

---

## 3. 四档内置编码 Preset 对照表

已在 `nova75_gif/presets.py` 中固化，后续做 GUI 时可直接映射为「画质档位下拉框」：

| Preset 名称 | 工作分辨率 | 色彩数 | 最大帧数 | 帧间隔 | 典型单帧体积 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`golden_hd`（默认推荐）** | `240 × 135` | 64 色 | 44 帧 | 80ms | `6.5 ～ 8.5 KB/帧` | **日常首选**：动漫原片、双图拼接，清晰度与零横线最佳平衡 |
| **`lite_hd`** | `240 × 135` | 36 色 | 44 帧 | 80ms | `5.0 ～ 7.0 KB/帧` | 画面极其复杂（满屏粒子/火焰/雨滴）时，若 `golden_hd` 逼近 9.5 KB/帧则降到此档 |
| **`ultra_safe`** | `120 × 68` → `2×` | 32 色 | 48 帧 | 80ms | `4.0 ～ 5.0 KB/帧` | 极限稳妥，略带复古轻像素风，永不花屏 |
| **`pixel_art`** | `80 × 45` → `3×` | 96 色 | 64 帧 | 80ms | `3.5 ～ 4.8 KB/帧` | 专为像素画设计，`240÷3=80`、`135÷3=45` 精确整数倍无混杂像素（mixels） |

---

## 4. 后续封装为桌面/网页程序的架构建议

本仓库的 `nova75_gif/` 包已严格做到 **业务逻辑与 UI 解耦**，后续开发程序时只需直接调用以下 4 个核心 API：

```python
from pathlib import Path
from nova75_gif import convert_gif, stitch_gifs, inspect_gif, export_png_frames

# 1. 单图合规转换（支持一键 boomerang 往返无缝循环）
report = convert_gif(Path("input.gif"), Path("out.gif"), preset_name="golden_hd", boomerang=False)

# 2. 多图拼接（自动按平方根权重分配帧数 + 每段独立调色板防串色）
report = stitch_gifs([Path("a.gif"), Path("b.gif")], Path("combo.gif"), preset_name="golden_hd", total_frames=44)

# 3. 硬件体检（在 GUI 中实时展示 PASS / WARN / FAIL 绿黄红灯 + 单帧 KB 数）
report = inspect_gif(Path("any.gif"))
print(report.status, report.avg_frame_bytes, report.warnings)

# 4. 极端驱动异常兜底：一键拆出 240x135 24-bit PNG 序列帧
export_png_frames(Path("input.gif"), Path("png_frames/"), max_frames=44)
```

**推荐 GUI 功能模块**：
1. 拖拽导入 MP4 / WebP / GIF（MP4 可后续接入 `imageio-ffmpeg` 抽帧后直接送入 `prepare_segment`）；
2. 实时 1.14" 实体比例 + 旋钮模拟预览窗口；
3. 自动体检红绿灯（实时计算 `avg_frame_bytes`，若超过 `9.5 KB/帧` 自动提示一键降档到 `lite_hd` 或 `ultra_safe`）；
4. 时间轴区间裁剪 + 2～3 片段可视化拖拽拼接排序。
