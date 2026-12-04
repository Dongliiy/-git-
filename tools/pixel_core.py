"""Core 80x45 pixel-art rendering and Nova75-compatible GIF export engine.

Follows:
- ADR 0001: 80x45 logical grid scaled 3x via nearest-neighbor to 240x135.
- ADR 0002: 48 frames, fixed 80ms cadence, full opaque frames (no delta optimization),
  quantized at 80x45 before 3x scaling to guarantee zero mixels.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np
from PIL import Image

W = 80
H = 45
SCALE = 3
OUT_W = W * SCALE  # 240
OUT_H = H * SCALE  # 135
N_FRAMES = 48
DURATION_MS = 80  # 12.5 FPS -> 3.84s loop

Color = Tuple[int, int, int]

# 4x4 Bayer ordered dithering matrix normalized to [0, 1)
BAYER_4X4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
)


def hex_rgb(s: str) -> Color:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def lerp_color(c1: Color, c2: Color, t: float) -> Color:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def ramp_color(ramp: Sequence[Color], t: float) -> Color:
    """Sample a discrete-friendly color ramp cleanly."""
    if t <= 0.0:
        return ramp[0]
    if t >= 1.0:
        return ramp[-1]
    scaled = t * (len(ramp) - 1)
    idx = int(scaled)
    frac = scaled - idx
    return lerp_color(ramp[idx], ramp[min(idx + 1, len(ramp) - 1)], frac)


def ramp_dithered(ramp: Sequence[Color], t: float, x: int, y: int) -> Color:
    """Ordered Bayer-dithered lookup into a pixel-art color ramp."""
    if t <= 0.0:
        return ramp[0]
    if t >= 1.0:
        return ramp[-1]
    scaled = t * (len(ramp) - 1)
    idx = int(scaled)
    frac = scaled - idx
    threshold = float(BAYER_4X4[y & 3, x & 3])
    pick = idx + (1 if frac > threshold else 0)
    return ramp[min(pick, len(ramp) - 1)]


class PixelCanvas:
    """Crisp 80x45 RGB pixel canvas."""

    def __init__(self, bg: Color = (5, 4, 10)) -> None:
        self.buf = np.zeros((H, W, 3), dtype=np.float32)
        self.buf[:, :] = bg

    def pset(self, x: int, y: int, color: Color, alpha: float = 1.0) -> None:
        if 0 <= x < W and 0 <= y < H:
            if alpha >= 1.0:
                self.buf[y, x] = color
            elif alpha > 0.0:
                self.buf[y, x] = self.buf[y, x] * (1.0 - alpha) + np.array(color, dtype=np.float32) * alpha

    def add(self, x: int, y: int, color: Color, strength: float = 1.0) -> None:
        if 0 <= x < W and 0 <= y < H and strength > 0.0:
            self.buf[y, x] = np.clip(
                self.buf[y, x] + np.array(color, dtype=np.float32) * strength,
                0.0,
                255.0,
            )

    def fill_rect(self, x0: int, y0: int, w: int, h: int, color: Color, alpha: float = 1.0) -> None:
        for y in range(max(0, y0), min(H, y0 + h)):
            for x in range(max(0, x0), min(W, x0 + w)):
                self.pset(x, y, color, alpha)

    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: Color, alpha: float = 1.0) -> None:
        """Bresenham integer pixel line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.pset(x, y, color, alpha)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def draw_glow_disc(
        self,
        cx: float,
        cy: float,
        radius: float,
        ramp: Sequence[Color],
        additive: bool = True,
        dither: bool = True,
        strength: float = 1.0,
    ) -> None:
        """Render a glowing pixel disc using a dark-to-bright color ramp."""
        x0 = max(0, int(math.floor(cx - radius - 1)))
        x1 = min(W - 1, int(math.ceil(cx + radius + 1)))
        y0 = max(0, int(math.floor(cy - radius - 1)))
        y1 = min(H - 1, int(math.ceil(cy + radius + 1)))
        inv_r = 1.0 / max(radius, 0.001)
        for y in range(y0, y1 + 1):
            dy = y - cy
            for x in range(x0, x1 + 1):
                dx = x - cx
                dist = math.hypot(dx, dy) * inv_r
                if dist >= 1.0:
                    continue
                val = (1.0 - dist) ** 1.35
                col = ramp_dithered(ramp, val, x, y) if dither else ramp_color(ramp, val)
                if additive:
                    self.add(x, y, col, strength * min(1.0, val * 1.45))
                else:
                    self.pset(x, y, col, strength)

    def draw_ring(
        self,
        cx: float,
        cy: float,
        radius: float,
        thickness: float,
        color: Color,
        alpha: float = 1.0,
        dither: bool = True,
    ) -> None:
        x0 = max(0, int(math.floor(cx - radius - thickness - 1)))
        x1 = min(W - 1, int(math.ceil(cx + radius + thickness + 1)))
        y0 = max(0, int(math.floor(cy - radius - thickness - 1)))
        y1 = min(H - 1, int(math.ceil(cy + radius + thickness + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = abs(math.hypot(x - cx, y - cy) - radius)
                if d <= thickness:
                    val = (1.0 - d / max(thickness, 0.001)) * alpha
                    if not dither or val > float(BAYER_4X4[y & 3, x & 3]) * 0.7:
                        self.add(x, y, color, min(1.0, val))

    def draw_sparkle(self, cx: int, cy: int, color: Color, phase: float, core: Color = (255, 255, 255)) -> None:
        """Draw a crisp 1px or 3x3 '+' pixel sparkle depending on phase in [0, 1]."""
        if phase < 0.15:
            return
        if phase < 0.5:
            self.add(cx, cy, color, (phase - 0.15) / 0.35)
        else:
            s = min(1.0, (phase - 0.5) * 2.0)
            self.add(cx, cy, core, 0.95)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                self.add(cx + ox, cy + oy, color, 0.55 + 0.4 * s)

    def blit_sprite(
        self,
        rows: Sequence[str],
        palette: Dict[str, Color],
        ox: int,
        oy: int,
        flip_x: bool = False,
        clip_x: Tuple[int, int] | None = None,
    ) -> None:
        """Blit an ASCII pixel-art matrix with '.' or ' ' as transparent."""
        for r_idx, row in enumerate(rows):
            y = oy + r_idx
            if y < 0 or y >= H:
                continue
            width = len(row)
            for c_idx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = palette.get(ch)
                if col is None:
                    continue
                x = ox + ((width - 1 - c_idx) if flip_x else c_idx)
                if clip_x is not None and not (clip_x[0] <= x <= clip_x[1]):
                    continue
                if 0 <= x < W:
                    self.buf[y, x] = col

    def to_image(self) -> Image.Image:
        arr = np.clip(np.rint(self.buf), 0, 255).astype(np.uint8)
        return Image.fromarray(arr, mode="RGB")


def save_nova75_gif(
    frames_80x45: List[Image.Image],
    out_gif_path: Path,
    preview_sheet_path: Path | None = None,
    max_colors: int = 128,
    duration_ms: int = DURATION_MS,
) -> dict:
    """Quantize at 80x45 (zero mixels), scale 3x nearest to 240x135, export opaque GIF."""
    n = len(frames_80x45)
    assert 1 <= n <= 141, f"Frame count {n} exceeds Nova75 141-frame limit"
    out_gif_path.parent.mkdir(parents=True, exist_ok=True)

    # Build a clean shared palette across keyframes at 80x45 to prevent shimmer
    sample_n = min(n, 24)
    sample_idxs = [int(i * n / sample_n) for i in range(sample_n)]
    strip = Image.new("RGB", (W * sample_n, H))
    for k, idx in enumerate(sample_idxs):
        strip.paste(frames_80x45[idx], (k * W, 0))
    pal_img = strip.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    scaled_frames: List[Image.Image] = []
    for fr in frames_80x45:
        q80 = fr.quantize(palette=pal_img, dither=Image.Dither.NONE)
        q240 = q80.resize((OUT_W, OUT_H), resample=Image.Resampling.NEAREST)
        scaled_frames.append(q240)

    scaled_frames[0].save(
        out_gif_path,
        save_all=True,
        append_images=scaled_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=False,
        disposal=2,
    )

    if preview_sheet_path is not None:
        preview_sheet_path.parent.mkdir(parents=True, exist_ok=True)
        # 4x2 storyboard sheet showing 8 chronological stages of the action!
        idxs = [int(i * (n - 1) / 7) for i in range(8)]
        gap = 6
        sheet = Image.new("RGB", (4 * OUT_W + 5 * gap, 2 * OUT_H + 3 * gap), (20, 22, 30))
        for k, idx in enumerate(idxs):
            col = k % 4
            row = k // 4
            x = gap + col * (OUT_W + gap)
            y = gap + row * (OUT_H + gap)
            sheet.paste(scaled_frames[idx].convert("RGB"), (x, y))
        sheet.save(preview_sheet_path)

    return {
        "file": out_gif_path.name,
        "frames": n,
        "size": f"{OUT_W}x{OUT_H}",
        "duration_ms": duration_ms,
        "kb": round(out_gif_path.stat().st_size / 1024, 1),
    }
