"""Command-line interface for AULA Nova75 GIF Studio.

Examples:
    nova75-gif convert input.gif -o out.gif --preset golden_hd
    nova75-gif stitch a.gif b.gif -o combo.gif --frames 44 --preset golden_hd
    nova75-gif inspect samples/sample_gojo_zenitsu_balanced_64c_44f.gif
    nova75-gif split-png input.gif -o png_frames/
    nova75-gif preview samples/ -o preview.html
"""

from __future__ import annotations

import argparse
import glob
from pathlib import Path
import sys

from nova75_gif.core import convert_gif, export_png_frames, inspect_gif, stitch_gifs
from nova75_gif.presets import PRESETS
from nova75_gif.preview_gen import build_preview_html


def _expand_paths(paths: list[Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        s = str(p)
        if any(ch in s for ch in ("*", "?", "[")):
            out.extend(Path(m) for m in sorted(glob.glob(s)))
        else:
            out.append(p)
    return out


def _print_report(rep) -> None:
    durs = "/".join(str(d) for d in rep.durations_ms) or "?"
    print(
        f"[{rep.status}] {rep.file} | {rep.width}x{rep.height} | {rep.frames}f @ {durs}ms | "
        f"avg={rep.avg_frame_bytes/1024:.1f} KB/f (max={rep.max_frame_bytes/1024:.1f} KB) | "
        f"total={rep.total_kb} KB"
    )
    for w in rep.warnings:
        print(f"  ! {w}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nova75-gif",
        description="AULA Nova75 1.14\" (240x135) 硬件实测合规 GIF 转换、拼接、体检与预览工具",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    # convert
    p_conv = sub.add_parser("convert", help="将单个 GIF/WebP 转为 Nova75 硬件安全合规 GIF")
    p_conv.add_argument("input", type=Path, help="输入动图路径")
    p_conv.add_argument("-o", "--output", type=Path, default=None, help="输出路径（默认同目录 *_nova75.gif）")
    p_conv.add_argument("--preset", choices=list(PRESETS.keys()), default="golden_hd", help="编码档位（默认 golden_hd）")
    p_conv.add_argument("--frames", type=int, default=None, help="覆盖最大帧数（默认随 preset）")
    p_conv.add_argument("--duration", type=int, default=None, help="覆盖帧间隔 ms（默认 80）")
    p_conv.add_argument("--boomerang", action="store_true", help="生成首尾无缝往返循环")

    # stitch
    p_st = sub.add_parser("stitch", help="将多个 GIF 无串色拼接成一条 Nova75 连播 GIF")
    p_st.add_argument("inputs", nargs="+", type=Path, help="按播放顺序传入多个 GIF 路径")
    p_st.add_argument("-o", "--output", type=Path, required=True, help="输出拼接 GIF 路径")
    p_st.add_argument("--preset", choices=list(PRESETS.keys()), default="golden_hd", help="编码档位（默认 golden_hd）")
    p_st.add_argument("--frames", type=int, default=44, help="总帧数预算（默认 44 帧，硬件最稳）")
    p_st.add_argument("--duration", type=int, default=80, help="帧间隔 ms（默认 80ms）")

    # inspect
    p_ins = sub.add_parser("inspect", help="对 GIF 进行二进制体检，检查是否会花屏/横线/卡死")
    p_ins.add_argument("inputs", nargs="+", type=Path, help="待检查的 GIF 文件")

    # split-png
    p_png = sub.add_parser("split-png", help="拆分为 240x135 24位 PNG 序列帧（驱动直传异常时备用）")
    p_png.add_argument("input", type=Path, help="输入 GIF")
    p_png.add_argument("-o", "--output-dir", type=Path, required=True, help="输出 PNG 文件夹")
    p_png.add_argument("--frames", type=int, default=44, help="最大导出帧数（默认 44）")

    # preview
    p_pre = sub.add_parser("preview", help="为指定目录生成 1.14 英寸实体小屏 HTML 预览与体检页")
    p_pre.add_argument("gif_dir", type=Path, help="包含 GIF 的文件夹")
    p_pre.add_argument("-o", "--output", type=Path, default=Path("preview.html"), help="输出 HTML 路径")

    # presets
    sub.add_parser("presets", help="列出全部内置硬件实测编码档位")

    args = parser.parse_args(argv)

    if args.cmd == "presets":
        for name, p in PRESETS.items():
            print(f"{name:12s} | {p.work_width}x{p.work_height} | {p.colors}色 | <= {p.max_frames}f @ {p.duration_ms}ms | {p.description}")
        return 0

    if args.cmd == "convert":
        out = args.output or args.input.with_name(f"{args.input.stem}_nova75.gif")
        rep = convert_gif(
            args.input,
            out,
            preset_name=args.preset,
            max_frames=args.frames,
            duration_ms=args.duration,
            boomerang=args.boomerang,
        )
        _print_report(rep)
        return 0

    if args.cmd == "stitch":
        rep = stitch_gifs(
            _expand_paths(args.inputs),
            args.output,
            preset_name=args.preset,
            total_frames=args.frames,
            duration_ms=args.duration,
        )
        _print_report(rep)
        return 0

    if args.cmd == "inspect":
        exit_code = 0
        for p in _expand_paths(args.inputs):
            rep = inspect_gif(p)
            _print_report(rep)
            if rep.status == "FAIL":
                exit_code = 2
        return exit_code

    if args.cmd == "split-png":
        saved = export_png_frames(args.input, args.output_dir, max_frames=args.frames)
        print(f"[OK] Exported {len(saved)} PNG frames -> {args.output_dir}")
        return 0

    if args.cmd == "preview":
        out = build_preview_html(args.gif_dir, args.output)
        print(f"[OK] Preview page generated -> {out}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
