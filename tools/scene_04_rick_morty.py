"""Scene 04: Rick and Morty — Neon Green Swirling Portals + Rick's Space Cruiser."""

from __future__ import annotations

import math
from typing import Dict, List

from PIL import Image

from pixel_core import BAYER_4X4, H, N_FRAMES, PixelCanvas, W, hex_rgb, lerp_color, ramp_dithered

BG = hex_rgb("#04050D")

PORTAL_RAMP = [
    hex_rgb("#072E0A"),
    hex_rgb("#137A1E"),
    hex_rgb("#2EE034"),
    hex_rgb("#96FF45"),
    hex_rgb("#EEFF9E"),
]

# Rick's iconic garbage-can Space Cruiser (23x13 pixel sprite facing right!)
# Clear glass dome with Morty (brown hair + yellow shirt) on left & Rick (spiky pale-blue hair + white coat) on right!
SHIP_PAL: Dict[str, tuple[int, int, int]] = {
    "K": hex_rgb("#10131F"),  # Crisp outline
    "G": hex_rgb("#48D8F0"),  # Glass dome mid cyan
    "g": hex_rgb("#B8FCFF"),  # Glass dome bright specular
    "D": hex_rgb("#1B3B52"),  # Glass interior dark tint
    "R": hex_rgb("#9EE8FF"),  # Rick spiky pale-blue hair!
    "W": hex_rgb("#F2F6FA"),  # Rick lab coat / bright rim
    "M": hex_rgb("#8C5428"),  # Morty brown hair!
    "Y": hex_rgb("#F5D830"),  # Morty yellow shirt!
    "F": hex_rgb("#F5CFA8"),  # Tiny cartoon face skin
    "H": hex_rgb("#465064"),  # Saucer hull dark steel
    "S": hex_rgb("#7A869E"),  # Saucer hull mid metallic
    "s": hex_rgb("#B4C2D8"),  # Saucer hull highlight
    "T": hex_rgb("#353C4C"),  # Rear trash-can engine housing
    "L": hex_rgb("#FFF066"),  # Golden headlights!
    "E": hex_rgb("#FF6840"),  # Tiny red bumper light
}

SHIP_SPRITE = [
    "........KKKKKKK........",
    "......KKggGGGGgKK......",
    ".....KgGDDDRRDDDKK.....",
    "....KgDMMDRRRRDDGDK....",
    "....KGDFFDDFFDDGGDK....",
    "...KGDYYDDWWDDDGGDK....",
    "..KKKsssssssssssssKKK..",
    ".KTKSSSSSSSSSSSSSSSLKK.",
    "KTTKHHHHHHHHHHHHHHLLLEK",
    "KTTKssSSSSSSSSSSSSSSKK.",
    ".KKKHHHHHHHHHHHHHHHHK..",
    "....KKKKKKKKKKKKKKKK...",
]

# Distant cosmic stars
STARS = [
    (4, 4, 0.0, 0), (16, 7, 0.25, 1), (27, 4, 0.5, 2), (38, 6, 0.75, 0),
    (52, 5, 0.15, 1), (63, 7, 0.42, 0), (76, 5, 0.88, 2),
    (22, 38, 0.10, 0), (34, 41, 0.62, 2), (48, 39, 0.35, 1), (60, 41, 0.80, 0),
    (5, 39, 0.48, 1), (74, 38, 0.20, 2), (31, 15, 0.66, 0), (45, 32, 0.92, 1),
    (24, 28, 0.30, 0), (55, 29, 0.71, 2),
]

STAR_COLS = [hex_rgb("#D0EAFF"), hex_rgb("#C8FFAE"), hex_rgb("#E8C4FF")]


def _draw_ringed_planet(canvas: PixelCanvas, cx: int, cy: int) -> None:
    """Draw a crisp retro-sci-fi purple/magenta ringed alien planet with continuous elliptical ring."""
    tilt = 0.30
    ct, st = math.cos(tilt), math.sin(tilt)
    a, b = 9.5, 2.5

    # Back half of planetary ring (theta in [pi, 2*pi] -> behind upper planet)
    for step in range(44):
        th = math.pi + (step / 43.0) * math.pi
        lx, ly = a * math.cos(th), b * math.sin(th)
        rx = int(round(cx + lx * ct - ly * st))
        ry = int(round(cy + lx * st + ly * ct))
        canvas.pset(rx, ry, hex_rgb("#B268F0"), 0.82)

    # Planet sphere (radius ~4.4)
    p_ramp = [hex_rgb("#260C42"), hex_rgb("#5A1D8C"), hex_rgb("#9E38CC"), hex_rgb("#E47EFF")]
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            d = math.hypot(x - cx, y - cy)
            if d <= 4.4:
                lit = max(0.0, min(1.0, 0.58 - (x - cx) * 0.11 - (y - cy) * 0.11))
                if abs(y - cy) == 1:
                    lit = min(1.0, lit + 0.18)
                canvas.pset(x, y, ramp_dithered(p_ramp, lit, x, y))

    # Front half of planetary ring (theta in [0, pi] -> crossing in front of lower planet)
    for step in range(44):
        th = (step / 43.0) * math.pi
        lx, ly = a * math.cos(th), b * math.sin(th)
        rx = int(round(cx + lx * ct - ly * st))
        ry = int(round(cy + lx * st + ly * ct))
        col = hex_rgb("#F7CEFF") if abs(lx) < 5.5 else hex_rgb("#C980FF")
        canvas.pset(rx, ry, col, 0.96)


def _draw_small_moon(canvas: PixelCanvas, cx: int, cy: int) -> None:
    """Draw a tiny teal-orange alien moon."""
    for y in range(cy - 2, cy + 3):
        for x in range(cx - 2, cx + 3):
            d = math.hypot(x - cx, y - cy)
            if d <= 2.2:
                col = hex_rgb("#FFD86B") if (x - cx + y - cy) < 0 else hex_rgb("#D47828")
                canvas.pset(x, y, col)


def _draw_portal(
    canvas: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t: float,
    spin_dir: float,
    pulse_boost: float,
) -> None:
    """Render an authentic Rick & Morty swirling multi-tone toxic neon green portal."""
    x0 = max(0, int(math.floor(cx - rx - 5)))
    x1 = min(W - 1, int(math.ceil(cx + rx + 5)))
    y0 = max(0, int(math.floor(cy - ry - 5)))
    y1 = min(H - 1, int(math.ceil(cy + ry + 5)))

    # Soft outer green cosmic aura
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.1)
            ny = (y - cy) / max(ry, 0.1)
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)

            # Organic bubbly rim wobble (exact periodic in t!)
            wobble = 0.08 * math.sin(ang * 5.0 + spin_dir * t * 2 * math.pi) + 0.05 * math.cos(ang * 3.0 - spin_dir * t * 4 * math.pi)
            rw = r + wobble

            if rw <= 1.0:
                # Multi-arm toxic green swirling vortex!
                swirl = math.sin(ang * 3.0 - rw * 7.5 + spin_dir * t * 4 * math.pi)
                swirl2 = math.cos(ang * 2.0 + rw * 5.0 - spin_dir * t * 2 * math.pi)
                # Bright glowing rim + bright pale yellow-green core + swirling green bands
                val = 0.42 + 0.30 * swirl + 0.15 * swirl2 + (1.0 - rw) * 0.25 + pulse_boost * 0.22
                # Rim highlight accent
                if rw > 0.80:
                    val = max(val, 0.65 + pulse_boost * 0.2)
                col = ramp_dithered(PORTAL_RAMP, max(0.0, min(1.0, val)), x, y)
                canvas.pset(x, y, col)
            elif rw <= 1.55:
                aura = (1.0 - (rw - 1.0) / 0.55) ** 1.6 * (0.48 + 0.32 * pulse_boost)
                if aura > float(BAYER_4X4[y & 3, x & 3]) * 0.65:
                    canvas.add(x, y, hex_rgb("#26B82E"), aura)

    # Orbiting neon-green splatter droplets around portal edge!
    for k in range(6):
        a = k * (2 * math.pi / 6) + spin_dir * t * 2 * math.pi
        rad_m = 1.18 + 0.12 * math.sin(t * 4 * math.pi + k * 1.7)
        dx = int(round(cx + math.cos(a) * rx * rad_m))
        dy = int(round(cy + math.sin(a) * ry * rad_m))
        dcol = hex_rgb("#96FF45") if k % 2 == 0 else hex_rgb("#2EE034")
        canvas.pset(dx, dy, dcol, 0.9)


def render_frame(frame_idx: int) -> Image.Image:
    t = frame_idx / N_FRAMES
    canvas = PixelCanvas(BG)

    left_px, left_py = 10.5, 22.5
    right_px, right_py = 69.5, 22.5
    portal_rx, portal_ry = 6.2, 13.5

    # 1. Subtle deep-space nebula dust & twinkling stars
    for y in range(H):
        for x in range(W):
            # Faint cosmic purple-blue nebula cloud across mid-upper space
            d = math.hypot((x - 40.0) * 0.55, (y - 14.0) * 1.1) / 26.0
            if d < 1.0:
                v = (1.0 - d) ** 2 * 0.25
                if v > float(BAYER_4X4[y & 3, x & 3]) * 0.65:
                    canvas.add(x, y, hex_rgb("#1A133A"), v)

    for sx, sy, ph, cidx in STARS:
        # Subtle parallax star drift
        tw = 0.4 + 0.6 * (0.5 + 0.5 * math.sin((t + ph) * 2 * math.pi))
        canvas.draw_sparkle(sx, sy, STAR_COLS[cidx], tw * 0.85)

    # 2. Iconic sci-fi background planets (upper center & lower left-mid)
    _draw_ringed_planet(canvas, 44, 10)
    _draw_small_moon(canvas, 28, 35)

    # 3. Compute Rick's Space Cruiser smooth continuous trajectory across portals!
    # Keep ship always actively emerging/cruising/entering (zero empty dead frames!)
    ship_x_f = -9.0 + t * 79.0
    ship_x = int(round(ship_x_f))
    ship_y = int(round(17.0 + math.sin(t * 4 * math.pi) * 1.8))

    # Portal energy pulse whenever ship is crossing the left or right threshold!
    left_dist = abs((ship_x_f + 11.5) - left_px)
    right_dist = abs((ship_x_f + 11.5) - right_px)
    left_boost = max(0.0, 1.0 - left_dist / 16.0)
    right_boost = max(0.0, 1.0 - right_dist / 16.0)

    # 4. Draw Left & Right Swirling Neon-Green Portals (back layer)
    _draw_portal(canvas, left_px, left_py, portal_rx, portal_ry, t, spin_dir=1.0, pulse_boost=left_boost)
    _draw_portal(canvas, right_px, right_py, portal_rx, portal_ry, t, spin_dir=-1.0, pulse_boost=right_boost)

    # 5. Cyan ion thruster flame & glowing spark trail (clipped strictly between portals!)
    clip_min = int(round(left_px))
    clip_max = int(round(right_px))

    # Thruster exhaust sits behind left side of ship: (ship_x - 1, ship_y + 8..9)
    flame_len = 5 + (frame_idx % 3) * 2
    for d in range(1, flame_len + 1):
        fx = ship_x - d
        if not (clip_min <= fx <= clip_max):
            continue
        f_ratio = 1.0 - d / (flame_len + 1)
        f_col = lerp_color(hex_rgb("#1878F0"), hex_rgb("#88F8FF"), f_ratio)
        if d <= 2:
            f_col = hex_rgb("#E8FFFF")
        canvas.add(fx, ship_y + 8, f_col, 0.95)
        canvas.add(fx, ship_y + 9, f_col, 0.95)
        if d <= 3:
            canvas.add(fx, ship_y + 7, hex_rgb("#35B8FF"), 0.55)
            canvas.add(fx, ship_y + 10, hex_rgb("#35B8FF"), 0.55)

    # Sparkling ion exhaust trail dots drifting behind the cruiser
    for k in range(1, 7):
        tx = ship_x - flame_len - k * 2
        ty = ship_y + 8 + int(round(math.sin(frame_idx * 0.7 + k * 1.9) * 1.4))
        if clip_min <= tx <= clip_max:
            canvas.add(tx, ty, hex_rgb("#5CEEFF"), max(0.2, 0.85 - k * 0.12))

    # 6. Crisp bright headlight gleam right at ship nose (no muddy dark cone)
    hx = ship_x + 23
    if clip_min <= hx <= clip_max:
        canvas.add(hx, ship_y + 8, hex_rgb("#FFF8A8"), 0.85)
        if clip_min <= hx + 1 <= clip_max:
            canvas.add(hx + 1, ship_y + 8, hex_rgb("#FFE46B"), 0.45)

    # 7. Blit Rick's Space Cruiser clipped cleanly between the two portal lips!
    canvas.blit_sprite(SHIP_SPRITE, SHIP_PAL, ship_x, ship_y, clip_x=(clip_min, clip_max))

    # 8. Bright green portal rim lip OVERLAY on the entry/exit edge so ship truly passes THROUGH the portal!
    for y in range(int(left_py - portal_ry) - 1, int(left_py + portal_ry) + 2):
        ny = (y - left_py) / portal_ry
        if abs(ny) <= 1.0:
            # Left portal front rim curve (slightly left of center so ship emerges in front of right half)
            edge_x = int(round(left_px - math.sqrt(max(0.0, 1.0 - ny * ny)) * 1.2))
            if left_boost > 0.05:
                canvas.add(edge_x + 1, y, hex_rgb("#D8FF7A"), left_boost * 0.75)
            # Right portal front rim curve (ship disappears cleanly behind right half!)
            r_edge_x = int(round(right_px + math.sqrt(max(0.0, 1.0 - ny * ny)) * 1.2))
            if right_boost > 0.05:
                canvas.add(r_edge_x - 1, y, hex_rgb("#D8FF7A"), right_boost * 0.75)

    return canvas.to_image()


def generate_frames() -> List[Image.Image]:
    return [render_frame(i) for i in range(N_FRAMES)]
