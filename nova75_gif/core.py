"""Core UI-agnostic GIF processing, stitching, binary inspection, and PNG export engine for AULA Nova75."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

from PIL import Image, ImageEnhance, ImageFilter, ImageSequence

from nova75_gif.presets import PRESETS, Nova75Preset

OUT_W = 240
OUT_H = 135

# Real-hardware measured thresholds on AULA Nova75 1.14" SPI-TFT
HARDWARE_WARN_AVG_FRAME_BYTES = 9500
HARDWARE_FAIL_AVG_FRAME_BYTES = 11500
HARDWARE_WARN_FRAMES = 48
HARDWARE_HARD_MAX_FRAMES = 141
HARDWARE_MIN_DURATION_MS = 70


@dataclass
class InspectionReport:
    file: str
    width: int
    height: int
    frames: int
    durations_ms: List[int]
    total_kb: float
    avg_frame_bytes: int
    max_frame_bytes: int
    gct_size: int
    lct_frames: int
    interlaced_frames: int
    status: str  # "PASS" | "WARN" | "FAIL"
    warnings: List[str]


def fit_cover_16x9(img: Image.Image, target_w: int = OUT_W, target_h: int = OUT_H) -> Image.Image:
    """Center-crop and Lanczos-resize any image cleanly to 16:9 without distortion."""
    img = img.convert("RGB")
    iw, ih = img.size
    target_ratio = target_w / target_h
    cur_ratio = iw / ih
    if cur_ratio > target_ratio:
        nw = int(round(ih * target_ratio))
        left = (iw - nw) // 2
        img = img.crop((left, 0, left + nw, ih))
    elif cur_ratio < target_ratio:
        nh = int(round(iw / target_ratio))
        top = (ih - nh) // 2
        img = img.crop((0, top, iw, top + nh))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def load_gif_frames(path: Path) -> List[Image.Image]:
    """Load all frames from a GIF/WebP/image as 240x135 RGB images."""
    with Image.open(path) as im:
        return [fit_cover_16x9(fr, OUT_W, OUT_H) for fr in ImageSequence.Iterator(im)]


def prepare_segment(
    rgb_frames: Sequence[Image.Image],
    preset: Nova75Preset,
    contrast: float = 1.05,
) -> List[Image.Image]:
    """Apply cel-denoise, quantize to clean no-dither segment palette, and scale to 240x135."""
    processed: List[Image.Image] = []
    for fr in rgb_frames:
        cur = fit_cover_16x9(fr, OUT_W, OUT_H)
        if contrast != 1.0:
            cur = ImageEnhance.Contrast(cur).enhance(contrast)
        if preset.median_filter >= 3:
            cur = cur.filter(ImageFilter.MedianFilter(size=preset.median_filter))
        if (preset.work_width, preset.work_height) != (OUT_W, OUT_H):
            cur = cur.resize((preset.work_width, preset.work_height), Image.Resampling.LANCZOS)
        processed.append(cur)

    # Build a dedicated clean palette for this segment (prevents color bleed when stitching!)
    sample_n = min(len(processed), 10)
    idxs = [int(i * len(processed) / sample_n) for i in range(sample_n)]
    ww, wh = processed[0].size
    strip = Image.new("RGB", (ww * sample_n, wh))
    for k, idx in enumerate(idxs):
        strip.paste(processed[idx], (k * ww, 0))
    pal = strip.quantize(colors=preset.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    out_frames: List[Image.Image] = []
    for img in processed:
        q = img.quantize(palette=pal, dither=Image.Dither.NONE)
        # Crucial fix: strip inherited transparency metadata to avoid Pillow GIF save errors
        q.info.pop("transparency", None)
        if (ww, wh) != (OUT_W, OUT_H):
            q = q.resize((OUT_W, OUT_H), resample=Image.Resampling.NEAREST)
            q.info.pop("transparency", None)
        out_frames.append(q)
    return out_frames


def sample_frames(frames: Sequence[Image.Image], target_count: int) -> List[Image.Image]:
    n = len(frames)
    if n <= target_count:
        return list(frames)
    return [frames[int(i * n / target_count)] for i in range(target_count)]


def save_nova75_gif(
    q_frames: Sequence[Image.Image],
    out_path: Path,
    duration_ms: int = 80,
) -> InspectionReport:
    """Save full-opaque GIF with fixed 10ms-aligned cadence and return binary inspection report."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dur = max(40, int(round(duration_ms / 10.0)) * 10)
    q_frames[0].save(
        out_path,
        save_all=True,
        append_images=list(q_frames[1:]),
        duration=dur,
        loop=0,
        optimize=False,
        disposal=2,
        interlace=False,
    )
    return inspect_gif(out_path)


def convert_gif(
    src_path: Path,
    out_path: Path,
    preset_name: str = "golden_hd",
    max_frames: Optional[int] = None,
    duration_ms: Optional[int] = None,
    boomerang: bool = False,
) -> InspectionReport:
    """Convert any animated GIF/WebP into a hardware-safe AULA Nova75 GIF."""
    preset = PRESETS[preset_name]
    cap = max_frames if max_frames is not None else preset.max_frames
    dur = duration_ms if duration_ms is not None else preset.duration_ms

    raw = load_gif_frames(src_path)
    if boomerang and len(raw) >= 4:
        half_cap = max(2, (cap + 2) // 2)
        fwd = sample_frames(raw, half_cap)
        frames = fwd + list(reversed(fwd[1:-1]))
    else:
        frames = sample_frames(raw, cap)

    q_frames = prepare_segment(frames, preset)
    return save_nova75_gif(q_frames, out_path, duration_ms=dur)


def stitch_gifs(
    src_paths: Sequence[Path],
    out_path: Path,
    preset_name: str = "golden_hd",
    total_frames: Optional[int] = None,
    duration_ms: Optional[int] = None,
) -> InspectionReport:
    """Stitch multiple GIFs into one Nova75 reel with per-clip dedicated palettes."""
    if not src_paths:
        raise ValueError("At least one input GIF is required.")
    preset = PRESETS[preset_name]
    cap = total_frames if total_frames is not None else preset.max_frames
    dur = duration_ms if duration_ms is not None else preset.duration_ms

    clips = [load_gif_frames(p) for p in src_paths]
    # Balanced sqrt-weighted frame allocation across clips
    weights = [max(1, len(c)) ** 0.45 for c in clips]
    w_sum = sum(weights)
    budgets = [max(4, int(round(cap * (w / w_sum)))) for w in weights]
    while sum(budgets) > cap:
        idx = budgets.index(max(budgets))
        budgets[idx] -= 1
    while sum(budgets) < cap:
        idx = budgets.index(min(budgets))
        budgets[idx] += 1

    all_q: List[Image.Image] = []
    for clip, budget in zip(clips, budgets):
        sampled = sample_frames(clip, budget)
        all_q.extend(prepare_segment(sampled, preset))

    return save_nova75_gif(all_q, out_path, duration_ms=dur)


def export_png_frames(
    src_path: Path,
    out_dir: Path,
    max_frames: int = 44,
) -> List[Path]:
    """Split a GIF into sequential 240x135 24-bit PNGs (fallback for AULA driver PNG-frame import)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = sample_frames(load_gif_frames(src_path), max_frames)
    saved: List[Path] = []
    for i, fr in enumerate(frames, 1):
        p = out_dir / f"{i:02d}.png"
        fr.save(p, format="PNG")
        saved.append(p)
    return saved


def inspect_gif(path: Path) -> InspectionReport:
    """Inspect binary GIF89a structure & check against real-hardware AULA Nova75 safety limits."""
    b = path.read_bytes()
    w = int.from_bytes(b[6:8], "little")
    h = int.from_bytes(b[8:10], "little")
    packed = b[10]
    gct_size = (2 ** ((packed & 7) + 1)) if (packed & 0x80) else 0

    pos = 13 + (3 * gct_size if gct_size else 0)
    frame_sizes: List[int] = []
    delays: List[int] = []
    lct_frames = 0
    interlaced_frames = 0

    while pos < len(b):
        blk = b[pos]
        if blk == 0x3B:
            break
        elif blk == 0x21:
            if b[pos + 1] == 0xF9 and pos + 6 < len(b):
                delays.append(int.from_bytes(b[pos + 4 : pos + 6], "little") * 10)
            pos += 2
            while pos < len(b) and b[pos] != 0:
                pos += 1 + b[pos]
            pos += 1
        elif blk == 0x2C:
            ip = b[pos + 9]
            if ip & 0x80:
                lct_frames += 1
            if ip & 0x40:
                interlaced_frames += 1
            pos += 10
            if ip & 0x80:
                pos += 3 * (2 ** ((ip & 7) + 1))
            pos += 1  # LZW minimum code size
            sz = 0
            while pos < len(b) and b[pos] != 0:
                sz += b[pos]
                pos += 1 + b[pos]
            pos += 1
            frame_sizes.append(sz)
        else:
            break

    n_frames = len(frame_sizes)
    avg_b = int(round(sum(frame_sizes) / max(1, n_frames)))
    max_b = max(frame_sizes) if frame_sizes else 0
    uniq_durs = sorted(set(delays)) if delays else []

    warnings: List[str] = []
    fail = False
    if (w, h) != (OUT_W, OUT_H):
        warnings.append(f"分辨率为 {w}x{h}，建议原生 240x135 避免驱动缩放变形")
    if n_frames > HARDWARE_HARD_MAX_FRAMES:
        warnings.append(f"总帧数 {n_frames} 超过狼蛛 141 帧上限，驱动会直接截断")
        fail = True
    elif n_frames > HARDWARE_WARN_FRAMES:
        warnings.append(f"总帧数 {n_frames} > 48 帧，部分固件可能卡顿或末段死机")
    if uniq_durs and min(uniq_durs) < HARDWARE_MIN_DURATION_MS:
        warnings.append(f"帧间隔 {min(uniq_durs)}ms 过快（>14 FPS），SPI 小屏易掉帧，建议 80~100ms")
    if avg_b >= HARDWARE_FAIL_AVG_FRAME_BYTES:
        warnings.append(f"单帧平均体积 {avg_b/1024:.1f} KB 过高（>=11.5 KB），极易触发横线花屏与卡顿！请用 golden_hd/lite_hd 压低")
        fail = True
    elif avg_b >= HARDWARE_WARN_AVG_FRAME_BYTES:
        warnings.append(f"单帧平均体积 {avg_b/1024:.1f} KB 偏高，若实机出现细横线请降到 lite_hd (36色)")
    if interlaced_frames > 0:
        warnings.append("包含隔行扫描帧（Interlaced），部分键盘固件不支持")

    status = "FAIL" if fail else ("WARN" if warnings else "PASS")
    return InspectionReport(
        file=path.name,
        width=w,
        height=h,
        frames=n_frames,
        durations_ms=uniq_durs,
        total_kb=round(len(b) / 1024, 1),
        avg_frame_bytes=avg_b,
        max_frame_bytes=max_b,
        gct_size=gct_size,
        lct_frames=lct_frames,
        interlaced_frames=interlaced_frames,
        status=status,
        warnings=warnings,
    )
