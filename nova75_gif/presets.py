"""Hardware-tested encoding presets for AULA Nova75 1.14-inch (240x135) TFT screens."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class Nova75Preset:
    name: str
    description: str
    work_width: int       # Internal working resolution before nearest-neighbor upscale to 240x135
    work_height: int
    colors: int           # Quantized colors per scene (no dithering)
    max_frames: int       # Recommended safe frame cap
    duration_ms: int      # Fixed frame interval in ms (multiples of 10ms)
    median_filter: int    # 0 = off, 3 = edge-preserving 3x3 cel denoise


PRESETS: Dict[str, Nova75Preset] = {
    "golden_hd": Nova75Preset(
        name="golden_hd",
        description="实机验证最佳甜点档：原生 240x135 + 3x3 保边中值去噪 + 64 色无抖动 + 80ms，约 6~8.5 KB/帧，清晰且流畅",
        work_width=240,
        work_height=135,
        colors=64,
        max_frames=44,
        duration_ms=80,
        median_filter=3,
    ),
    "lite_hd": Nova75Preset(
        name="lite_hd",
        description="轻清防花屏档：原生 240x135 + 3x3 保边去噪 + 36 色无抖动 + 80ms，约 5~7 KB/帧，适合极复杂高对比画面",
        work_width=240,
        work_height=135,
        colors=36,
        max_frames=44,
        duration_ms=80,
        median_filter=3,
    ),
    "ultra_safe": Nova75Preset(
        name="ultra_safe",
        description="极限兼容档：120x68 2x 放大至 240x135 + 32 色 + 80ms，约 4~5 KB/帧，对标像素风零压力",
        work_width=120,
        work_height=68,
        colors=32,
        max_frames=48,
        duration_ms=80,
        median_filter=3,
    ),
    "pixel_art": Nova75Preset(
        name="pixel_art",
        description="复古像素专档：80x45 整数 3x 放大至 240x135 + 96 色 + 80ms，约 3~5 KB/帧，点对点最锐利",
        work_width=80,
        work_height=45,
        colors=96,
        max_frames=64,
        duration_ms=80,
        median_filter=0,
    ),
}
