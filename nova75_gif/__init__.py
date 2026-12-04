"""AULA Nova75 1.14" (240x135) hardware-tested GIF processing toolkit."""

from nova75_gif.presets import PRESETS, Nova75Preset
from nova75_gif.core import (
    OUT_W,
    OUT_H,
    convert_gif,
    stitch_gifs,
    inspect_gif,
    export_png_frames,
)

__all__ = [
    "OUT_W",
    "OUT_H",
    "PRESETS",
    "Nova75Preset",
    "convert_gif",
    "stitch_gifs",
    "inspect_gif",
    "export_png_frames",
]
