# Nova75 GIF Studio

专为 **狼蛛（AULA）NOVA75** 机械键盘 1.14 英寸彩色小屏幕（`240 × 135`）打造的 **硬件实测合规 GIF 转换、拼接、二进制体检与本地预览工具库**。

> 所有参数均经过 NOVA75 实体键盘反复推图与横线/卡死排错验证，可直接换电脑复用，也已按模块化 Python 包结构（`nova75_gif/`）整理完毕，方便后续直接封装成桌面端（PySide6 / CustomTkinter / Electron）或 Web GUI 程序。

---

## 核心文档导航

- **完整硬件与编码规格书**：[`docs/SPEC.md`](./docs/SPEC.md)（分辨率、帧数上限、单帧体积红线、4 档 Preset 与 API 集成说明）
- **实机踩坑与排错手册**：[`docs/TROUBLESHOOTING.md`](./docs/TROUBLESHOOTING.md)（等距横线、末段卡死、掉帧、串色、驱动异常的完整根因与解决方案）
- **领域术语与架构决策记录（ADR）**：[`GLOSSARY.md`](./GLOSSARY.md) · [`docs/adr/`](./docs/adr/)

---

## 实机验证黄金参数速览（`golden_hd`）

- **分辨率**：原生 `240 × 135`（16:9 横屏居中裁剪，不拉伸）
- **帧数与帧率**：`≤ 44 帧` · 固定 `80ms/帧`（12.5 FPS，贴合 SPI-TFT 刷新率）
- **去噪与色彩**：`3×3` 保边中值滤波 + 分段独立 **64 色无抖动** 调色板（拒绝 Floyd-Steinberg 噪点）
- **单帧体积安全线**：**`≤ 8.5 KB / 帧`**（实机对照实验证实的核心防横线指标！）
- **硬件兼容封装**：全帧不透明（`optimize=False, disposal=2, interlace=False, loop=0`）

---

## 快速上手（换电脑 1 分钟直接用）

推荐使用 [`uv`](https://docs.astral.sh/uv/)（无需手动折腾 Python 环境），或直接用 Python 3.10+ + `pip install -e .`：

```bash
git clone https://github.com/Dongliiy/-git-.git
cd -git-
```

### 1. 单个 GIF / WebP 转成 Nova75 黄金合规版
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli convert input.gif -o out.gif --preset golden_hd
```
> 想要首尾无缝往返循环（适合短镜头特写），加 `--boomerang` 参数即可！

### 2. 把 2 个喜欢的 GIF 拼接成一条不串色的连播 GIF
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli stitch clip1.gif clip2.gif -o combo.gif --frames 44 --preset golden_hd
```

### 3. 给任意 GIF 做「硬件防横线/防卡死体检」
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli inspect samples/sample_gojo_zenitsu_balanced_64c_44f.gif
```
示例输出：
```text
[PASS] sample_gojo_zenitsu_balanced_64c_44f.gif | 240x135 | 44f @ 80ms | avg=8.4 KB/f (max=10.6 KB) | total=369.5 KB
```

### 4. 生成 1.14" 实体小屏 + 旋钮模拟 HTML 预览页
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli preview samples/ -o preview.html
```

### 5. 驱动直传异常时的兜底：一键拆出 24-bit PNG 序列帧
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli split-png input.gif -o png_frames/ --frames 44
```

### 6. 查看全部内置档位
```bash
uv run --with pillow --with numpy python -m nova75_gif.cli presets
```

---

## 项目目录结构

```text
.
├── nova75_gif/                  # 核心可复用 Python 包（UI 无关，后续直接给 GUI 调用）
│   ├── presets.py               # 4 档实机验证编码配置（golden_hd / lite_hd / ultra_safe / pixel_art）
│   ├── core.py                  # 裁剪、保边去噪、分段量化、拼接、二进制体检、PNG 拆帧
│   ├── preview_gen.py           # 自动生成 1.14" 实体屏 + 旋钮 HTML 预览体检页
│   └── cli.py                   # 统一命令行入口（nova75-gif）
├── docs/
│   ├── SPEC.md                  # ★ 完整规格说明书
│   ├── TROUBLESHOOTING.md       # ★ 实机排错与对照实验记录
│   └── adr/                     # 4 份关键架构决策记录（0001 ~ 0004）
├── tools/                       # 原创 80x45 像素动画生成脚本（瑞克飞船、完整动作像素动画等）
├── samples/                     # 已通过实机验证的轻量示例 GIF（可直接上传测试）
├── GLOSSARY.md                  # 领域术语表
└── pyproject.toml               # 标准 Python 包配置（支持 pip / uv 安装）
```

---

## 狼蛛 NOVA75 上传提示
1. 务必切到 **USB 有线模式**，直插电脑主板 USB 口（避开无线与供电不稳的扩展坞）；
2. 打开狼蛛官方驱动（或官方 **A-HUB 网页驱动**），导入通过 `inspect` 体检的 `.gif` 文件；
3. 如果此前因传过重图导致显存残留花屏，先长按 **`Fn + Esc` 3～5 秒** 复位或重插数据线后再上传。
