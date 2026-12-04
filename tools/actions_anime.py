"""Six complete multi-stage anime action pixel animations (80x45 -> 3x -> 240x135, 64 frames @ 80ms).

Every scene tells a full animated action story (Start -> Wind-up -> Climax -> Recovery Loop),
with multiple distinct hand-crafted character poses, smear frames, impact flashes, and VFX.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

from PIL import Image

from pixel_core import BAYER_4X4, H, PixelCanvas, W, hex_rgb, lerp_color, ramp_dithered

FRAMES = 64


def _draw_lightning(
    c: PixelCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    seed: int,
    col_out: Tuple[int, int, int],
    col_in: Tuple[int, int, int],
    jagged: float = 3.0,
) -> None:
    segs = 6
    px, py = x0, y0
    for s in range(1, segs + 1):
        u = s / segs
        jx = math.sin(seed * 2.9 + s * 4.3) * jagged * (1.0 - abs(u - 0.5))
        jy = math.cos(seed * 2.1 + s * 5.1) * jagged * (1.0 - abs(u - 0.5))
        nx = x0 + (x1 - x0) * u + jx
        ny = y0 + (y1 - y0) * u + jy
        c.draw_line(int(round(px)), int(round(py)), int(round(nx)), int(round(ny)), col_out, 0.85)
        if s % 2 == 1:
            c.draw_line(int(round(px)), int(round(py)), int(round(nx)), int(round(ny)), col_in, 0.7)
        px, py = nx, ny


def _draw_portal_vortex(c: PixelCanvas, cx: float, cy: float, rx: float, ry: float, t: float, boost: float = 0.0) -> None:
    if rx < 0.6 or ry < 0.6:
        return
    ramp = [hex_rgb("#072E0A"), hex_rgb("#137A1E"), hex_rgb("#2EE034"), hex_rgb("#96FF45"), hex_rgb("#EEFF9E")]
    x0, x1 = max(0, int(cx - rx - 3)), min(W - 1, int(cx + rx + 3))
    y0, y1 = max(0, int(cy - ry - 3)), min(H - 1, int(cy + ry + 3))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.1)
            ny = (y - cy) / max(ry, 0.1)
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            rw = r + 0.08 * math.sin(ang * 4.0 + t * 4 * math.pi)
            if rw <= 1.0:
                sw = math.sin(ang * 3.0 - rw * 7.0 + t * 6 * math.pi)
                v = max(0.0, min(1.0, 0.45 + 0.34 * sw + (1.0 - rw) * 0.25 + boost * 0.25))
                c.pset(x, y, ramp_dithered(ramp, v, x, y))
            elif rw <= 1.45:
                a = (1.0 - (rw - 1.0) / 0.45) ** 1.6 * (0.45 + 0.35 * boost)
                if a > float(BAYER_4X4[y & 3, x & 3]) * 0.65:
                    c.add(x, y, hex_rgb("#2EE034"), a)


# ===========================================================================
# 02. RICK SANCHEZ: Shoot Portal Gun -> Open Portal -> Sprint & Dive In!
# ===========================================================================

RICK_PAL = {
    "K": hex_rgb("#0E1018"),
    "H": hex_rgb("#9AE6FF"),  # Spiky light-blue hair
    "h": hex_rgb("#58B2E0"),
    "S": hex_rgb("#F2D2B6"),  # Skin
    "B": hex_rgb("#9AE6FF"),  # Unibrow
    "E": hex_rgb("#181A24"),  # Eye
    "W": hex_rgb("#F0F4FA"),  # White lab coat
    "w": hex_rgb("#B8C6DC"),  # Coat shadow
    "T": hex_rgb("#68D8E8"),  # Light cyan shirt
    "P": hex_rgb("#6E5038"),  # Brown pants
    "G": hex_rgb("#9098A8"),  # Portal gun metal
    "L": hex_rgb("#66FF44"),  # Portal gun green dome!
}

RICK_AIM = [
    "...H.H.H.....",
    "..HHHHHHH....",
    ".hHHHHHHHh...",
    "..HSSBSSE....",
    "..HSSSSSS....",
    "...KWWWK.....",
    "..WWWTWWWL...",
    ".WWWTWWWGGG..",
    ".WWWTWWWK....",
    ".WWwP.PwW....",
    "..w.P.P......",
    "....P.P......",
    "...KK.KK.....",
]

RICK_RUN1 = [
    "....H.H.H....",
    "...HHHHHHH...",
    "..hHHHHHHHh..",
    "...HSSBSSE...",
    "...HSSSSSS...",
    "...KWWWK.....",
    "..WWWTWWWW...",
    ".WWWTWWWW....",
    ".WWwPPPwW....",
    "..wP...P.....",
    "..P.....P....",
    ".KK.....KK...",
]

RICK_RUN2 = [
    "....H.H.H....",
    "...HHHHHHH...",
    "..hHHHHHHHh..",
    "...HSSBSSE...",
    "...HSSSSSS...",
    "...KWWWK.....",
    "..WWWTWWWW...",
    "..WWWTWWW....",
    "..WWwPPwW....",
    "....P.P......",
    "...P...P.....",
    "...KK.KK.....",
]

RICK_LEAP = [
    ".....H.H.H...",
    "....HHHHHHH..",
    "...hHHHHHHHh.",
    "....HSSBSSE..",
    "....HSSSSSS..",
    "..WWWWWTWWW..",
    ".WWWWWTWWWWW.",
    ".WWwPPPWW....",
    "PP.P.........",
    "KK........... ",
]


def render_02_rick_portal_jump() -> List[Image.Image]:
    frames: List[Image.Image] = []
    stars = [(6, 5), (18, 8), (33, 4), (48, 7), (61, 5), (74, 9), (25, 16), (52, 14), (70, 17)]
    for f in range(FRAMES):
        t = f / FRAMES
        c = PixelCanvas(hex_rgb("#050610"))
        # Starry sci-fi ground
        for i, (sx, sy) in enumerate(stars):
            c.draw_sparkle(sx, sy, hex_rgb("#9EE8FF"), 0.4 + 0.5 * math.sin((t + i * 0.13) * 2 * math.pi))
        c.fill_rect(0, 38, W, 7, hex_rgb("#111324"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#262B4A"))

        # Left entry portal (active f=52..63 and f=0..8)
        lp_scale = 0.0
        if f >= 52:
            lp_scale = min(1.0, (f - 52) / 5.0)
        elif f <= 8:
            lp_scale = max(0.0, 1.0 - f / 8.0)
        if lp_scale > 0.05:
            _draw_portal_vortex(c, 12.0, 29.0, 5.0 * lp_scale, 10.5 * lp_scale, t, boost=0.5)

        # Right target portal (blasted open at f=16, closes at f=52)
        rp_scale = 0.0
        if 16 <= f < 22:
            rp_scale = (f - 16) / 6.0
        elif 22 <= f < 46:
            rp_scale = 1.0
        elif 46 <= f < 54:
            rp_scale = max(0.0, 1.0 - (f - 46) / 8.0)
        if rp_scale > 0.05:
            boost = 0.7 if 36 <= f <= 46 else 0.15
            _draw_portal_vortex(c, 67.0, 27.0, 5.8 * rp_scale, 11.5 * rp_scale, t, boost=boost)

        # Green portal gun laser beam (f=12..19)!
        if 12 <= f <= 19:
            u = (f - 12) / 7.0
            bx1 = int(round(25 + min(1.0, u * 1.45) * 42))
            c.draw_line(25, 31, bx1, 28, hex_rgb("#48FF3B"), 0.95)
            c.draw_line(25, 32, bx1, 29, hex_rgb("#D8FF96"), 0.9)
            c.draw_glow_disc(bx1, 28, 3.8, [hex_rgb("#147A1E"), hex_rgb("#52FF3B"), hex_rgb("#EEFFAA")], additive=True, strength=0.85)

        # Character animation phases!
        if f < 10:
            # Steps out of left portal & plants feet
            rx = int(round(8 + (f / 10.0) * 6))
            c.blit_sprite(RICK_AIM, RICK_PAL, rx, 26, clip_x=(10 if f < 5 else 0, W - 1))
        elif f < 22:
            # Aims & fires portal gun (recoil kick at f=12..14!)
            recoil = -2 if f in (12, 13, 14) else 0
            c.blit_sprite(RICK_AIM, RICK_PAL, 14 + recoil, 26)
        elif f < 34:
            # Sprints toward right portal!
            u = (f - 22) / 12.0
            rx = int(round(14 + u * 28))
            spr = RICK_RUN1 if (f // 2) % 2 == 0 else RICK_RUN2
            bob = -1 if (f // 2) % 2 == 0 else 0
            c.blit_sprite(spr, RICK_PAL, rx, 27 + bob)
            # Little foot dust puffs
            c.add(rx - 2, 37, hex_rgb("#8896B8"), 0.55)
        elif f < 46:
            # Dramatic flying dive straight into the right portal!
            u = (f - 34) / 12.0
            rx = int(round(42 + u * 29))
            ry = int(round(24 - math.sin(u * math.pi) * 7.0))
            c.blit_sprite(RICK_LEAP, RICK_PAL, rx, ry, clip_x=(0, 67))
            # Portal splash sparks when entering!
            if f >= 39:
                for k in range(4):
                    ang = k * 1.5 + f * 0.4
                    c.add(int(66 + math.cos(ang) * 6), int(27 + math.sin(ang) * 9), hex_rgb("#B6FF60"), 0.9)
        elif f >= 55:
            # Re-emerges from left portal!
            u = (f - 55) / 9.0
            rx = int(round(2 + u * 6))
            c.blit_sprite(RICK_AIM, RICK_PAL, rx, 26, clip_x=(11, W - 1))

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 03. GOJO SATORU: Pull Blindfold -> Flash Six Eyes -> Fuse Blue+Red -> Fire Hollow Purple Beam!
# ===========================================================================

GOJO_PAL = {
    "H": hex_rgb("#F0F4FF"),  # Silver-white spiky hair
    "h": hex_rgb("#AEBBD8"),  # Hair shadow
    "S": hex_rgb("#F4D4BE"),  # Skin
    "B": hex_rgb("#11131F"),  # Black blindfold / uniform
    "b": hex_rgb("#262B42"),  # Uniform highlight
    "E": hex_rgb("#5CEEFF"),  # Glowing Six Eyes!
    "W": hex_rgb("#FFFFFF"),  # Eye highlight
}

GOJO_BLINDFOLD = [
    "..H.HHH.H...",
    ".HHHHHHHHH..",
    "hHHHHHHHHHh.",
    ".hBBBBBBBh..",
    "..SBBBBBS...",
    "..SSSSSSS...",
    "...SSsSS....".replace("s", "S"),
    "..BBBBBBB...",
    ".BbBBBBBbB..",
    ".BBBBBBBBB..",
    ".BBBBBBBBB..",
    ".bBBBBBBBb..",
    "..BBBBBBB...",
    "..BBB.BBB...",
    "..BBB.BBB...",
]

GOJO_PULL_MASK = [
    "..H.HHH.H...",
    ".HHHHHHHHH..",
    "hHHHHHHHHHh.",
    ".hSSWSSWSh..",
    "..SSEBSES...",
    "..SSBBBBBS..",
    "...SSSSS....",
    "..BBBBBBB...",
    ".BbBBBBBbB..",
    ".BBBBBBBSS..",
    ".BBBBBBBBB..",
    ".bBBBBBBBb..",
    "..BBBBBBB...",
    "..BBB.BBB...",
    "..BBB.BBB...",
]

GOJO_CAST = [
    "..H.HHH.H...",
    ".HHHHHHHHH..",
    "hHHHHHHHHHh.",
    ".hSSWSSWSh..",
    "..SSE.SES...",
    "..SSSSSSS...",
    "...SSSSS....",
    "..BBBBBBB...",
    ".BbBBBBBBBBSS",
    ".BBBBBBBBB...",
    ".BBBBBBBBB...",
    ".bBBBBBBBb...",
    "..BBBBBBB....",
    "..BBB.BBB....",
    "..BBB.BBB....",
]


def render_03_gojo_hollow_purple_action() -> List[Image.Image]:
    frames: List[Image.Image] = []
    blue_r = [hex_rgb("#082468"), hex_rgb("#1C8CFF"), hex_rgb("#7CF0FF"), hex_rgb("#FFFFFF")]
    red_r = [hex_rgb("#68081C"), hex_rgb("#E81C48"), hex_rgb("#FF8898"), hex_rgb("#FFFFFF")]
    purp_r = [hex_rgb("#2C085E"), hex_rgb("#8822E8"), hex_rgb("#DE7BFF"), hex_rgb("#FFFFFF")]

    for f in range(FRAMES):
        t = f / FRAMES
        c = PixelCanvas(hex_rgb("#05040C"))

        # Dramatic impact screen shake during Hollow Purple beam fire (f=36..50)!
        shake_y = (1 if f % 2 == 0 else -1) if 36 <= f <= 50 else 0
        gx, gy = 6, 20 + shake_y

        # Subtle dark cursed floor + naturally scattered rising embers
        c.fill_rect(0, 35 + shake_y, W, 10, hex_rgb("#0D0A1A"))
        for k in range(12):
            px = (k * 23 + 11 + int(math.sin(f * 0.15 + k) * 2)) % W
            py = int((40 - ((f + k * 13) % 38)))
            col = hex_rgb("#B848FF") if f >= 30 else hex_rgb("#3CC8FF")
            c.add(px, py, col, 0.45)

        # Gojo Character Poses
        if f < 8 or f >= 58:
            c.blit_sprite(GOJO_BLINDFOLD, GOJO_PAL, gx, gy)
        elif f < 16 or f >= 54:
            c.blit_sprite(GOJO_PULL_MASK, GOJO_PAL, gx, gy)
        else:
            c.blit_sprite(GOJO_CAST, GOJO_PAL, gx, gy)

        # Phase 1 (f=10..20): SIX EYES FLASH FLARE!
        if 10 <= f <= 20:
            u = 1.0 - abs(f - 14) / 6.0
            if u > 0:
                c.draw_sparkle(gx + 6, gy + 4, hex_rgb("#6CF4FF"), u)
                c.draw_sparkle(gx + 9, gy + 4, hex_rgb("#6CF4FF"), u)
                for d in range(1, int(4 + u * 8)):
                    c.add(gx + 8 + d, gy + 4, hex_rgb("#8CF8FF"), u * (1.0 - d / 12.0))
                    c.add(gx + 7 - d, gy + 4, hex_rgb("#8CF8FF"), u * (1.0 - d / 12.0))

        # Phase 2 (f=18..34): Blue (Lapse) & Red (Reversal) orbit & collide in front of Gojo's hand!
        if 18 <= f < 34:
            u = (f - 18) / 16.0
            sep = (1.0 - u * u) * 10.5
            ang = u * 2.2 * math.pi
            cx, cy = 28.0, 27.0 + shake_y
            bx, by = cx + math.cos(ang) * sep * 0.7, cy - math.sin(ang) * sep
            rx, ry = cx - math.cos(ang) * sep * 0.7, cy + math.sin(ang) * sep
            c.draw_glow_disc(bx, by, 4.5, blue_r, additive=True, strength=0.95)
            c.draw_glow_disc(rx, ry, 4.5, red_r, additive=True, strength=0.95)
            if u > 0.65:
                p_str = (u - 0.65) / 0.35
                c.draw_glow_disc(cx, cy, 3.0 + p_str * 6.0, purp_r, additive=True, strength=p_str)

        # Phase 3 (f=34..54): MASSIVE HOLLOW PURPLE BEAM BLASTS ACROSS SCREEN!
        if 34 <= f < 54:
            u = (f - 34) / 20.0
            cx, cy = 26.0, 27.0 + shake_y
            # Impact flash ring at f=34..42
            if f < 43:
                ru = (f - 34) / 9.0
                c.draw_ring(cx, cy, 3.0 + ru * 18.0, 1.5, hex_rgb("#E89CFF"), alpha=1.0 - ru)

            # Beam reach & width envelope
            reach = min(1.0, (f - 34) / 5.0)
            fade = 1.0 if f < 46 else max(0.0, 1.0 - (f - 46) / 8.0)
            beam_x1 = int(round(cx + reach * 56))
            half_h = (7.5 + 1.5 * math.sin(f * 1.4)) * fade

            for x in range(int(cx), min(W, beam_x1)):
                wave = math.sin(x * 0.35 - f * 1.3) * 1.1
                for y in range(max(0, int(cy - half_h - 3)), min(H, int(cy + half_h + 3))):
                    dy = abs(y - (cy + wave))
                    if dy <= half_h + 2.5:
                        val = max(0.0, 1.0 - dy / max(half_h + 2.5, 0.1))
                        col = ramp_dithered(purp_r, val, x, y)
                        c.add(x, y, col, min(1.0, val * 1.45) * fade)

            # Giant glowing Hollow Purple sphere at muzzle + flying orb front!
            c.draw_glow_disc(cx, cy, 8.5 * fade, purp_r, additive=True, strength=0.95 * fade)
            if reach < 1.0:
                c.draw_glow_disc(beam_x1, cy, 9.5, purp_r, additive=True, strength=1.0)

            # Crackling violet lightning bolts dancing along the beam!
            if fade > 0.25:
                for k in range(3):
                    lx0 = cx + 6 + k * 16
                    _draw_lightning(c, lx0, cy - half_h - 2, lx0 + 14, cy + half_h + 2, f + k * 5, hex_rgb("#C948FF"), hex_rgb("#FFFFFF"), jagged=3.2)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 04. TANJIRO: Crouch Wind-up -> Fiery Dash -> 360° Hinokami Kagura Flame Dragon Slash!
# ===========================================================================

TANJ_PAL = {
    "H": hex_rgb("#6E1624"),  # Burgundy hair
    "h": hex_rgb("#A8283B"),
    "S": hex_rgb("#F4D2BA"),  # Skin
    "E": hex_rgb("#260C10"),  # Eyes / uniform
    "G": hex_rgb("#1FC878"),  # Iconic green checkered haori!
    "K": hex_rgb("#11161C"),  # Black haori squares & uniform
    "W": hex_rgb("#FFFFFF"),  # White belt / blade highlight
    "B": hex_rgb("#D8E4F0"),  # Nichirin blade
    "F": hex_rgb("#FF6A20"),  # Flame glow on blade
}

TANJ_CROUCH = [
    "...HHH......",
    "..hHHHh.....",
    "..HSSSH.....",
    "...KGGK.....",
    ".BBKGKG.....",
    "FF.GKGK.....",
    "...KKKK.....",
    "..KK..KK....",
]

TANJ_DASH = [
    "....HHH.....",
    "...hHHHh....",
    "...HSSSH....",
    ".GGGKGKBBFF.",
    "KGKGKGK.....",
    "..KKKK......",
    ".KK...KK....",
]

TANJ_SPIN = [
    "..HHH..",
    ".hHSHh.",
    ".GKGKG.",
    ".KGKGK.",
    "..KKK..",
]


def render_04_tanjiro_hinokami_slash() -> List[Image.Image]:
    frames: List[Image.Image] = []
    flame_r = [hex_rgb("#5A0B08"), hex_rgb("#D82610"), hex_rgb("#FF7A18"), hex_rgb("#FFE258"), hex_rgb("#FFFFFF")]

    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#07050C"))
        # Dark night moon & wooden bridge floor
        c.draw_glow_disc(68, 9, 5.5, [hex_rgb("#2A1A28"), hex_rgb("#887088"), hex_rgb("#EFE8E0")], additive=False)
        c.fill_rect(0, 38, W, 7, hex_rgb("#140D12"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#301D24"))

        # Ambient rising embers
        for k in range(10):
            ex = (k * 9 + f) % W
            ey = (38 - ((f + k * 7) % 36))
            c.add(ex, ey, hex_rgb("#FF7822"), 0.5)

        if f < 12:
            # Crouch & ignite blade on left
            c.blit_sprite(TANJ_CROUCH, TANJ_PAL, 8, 30)
            if f >= 4:
                c.draw_glow_disc(8, 34, 3.0 + (f - 4) * 0.4, flame_r, additive=True, strength=0.75)
        elif f < 22:
            # Blazing rightward sprint with flame trails!
            u = (f - 12) / 10.0
            tx = int(round(8 + u * 28))
            for k in range(1, 5):
                px = tx - k * 5
                c.draw_glow_disc(px, 34, 3.6 - k * 0.5, flame_r[:4], additive=True, strength=0.55)
            c.blit_sprite(TANJ_DASH, TANJ_PAL, tx, 31)
        elif f < 44:
            # MID-AIR 360° HINOKAMI KAGURA FLAME DRAGON WHEEL SLASH!
            u = (f - 22) / 22.0
            cx = 38.0 + u * 16.0
            cy = 24.0 - math.sin(u * math.pi) * 9.0
            # Huge sweeping fiery ring slash expanding around Tanjiro!
            arc_start = -math.pi * 0.8 + u * 3.8 * math.pi
            arc_span = math.pi * 1.45
            rad = 11.5 + 3.5 * math.sin(u * math.pi)
            for s in range(36):
                su = s / 35.0
                ang = arc_start - su * arc_span
                fx = cx + math.cos(ang) * rad * 1.25
                fy = cy + math.sin(ang) * rad * 0.88
                fade = (1.0 - su) ** 0.85
                c.draw_glow_disc(fx, fy, 2.4 + fade * 2.2, flame_r, additive=True, strength=fade * 0.95)
            # Inner white-hot katana arc flash
            for s in range(14):
                ang = arc_start - (s / 13.0) * 1.1
                c.add(int(round(cx + math.cos(ang) * rad * 1.25)), int(round(cy + math.sin(ang) * rad * 0.88)), hex_rgb("#FFFFFF"), 0.95)
            c.blit_sprite(TANJ_SPIN, TANJ_PAL, int(round(cx - 3)), int(round(cy - 2)))
        elif f < 56:
            # Heroic crouch landing on right while giant flame ring settles into sparks!
            u = (f - 44) / 12.0
            c.blit_sprite(TANJ_CROUCH, TANJ_PAL, 58, 30, flip_x=True)
            c.draw_ring(48, 26, 12 + u * 12, 1.5, hex_rgb("#FF7A18"), alpha=(1.0 - u) * 0.75)
        else:
            # Quick shadow-step back left to start!
            u = (f - 56) / 8.0
            tx = int(round(58 - u * 50))
            c.blit_sprite(TANJ_DASH, TANJ_PAL, tx, 31, flip_x=True)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 05. LEVI ACKERMAN: ODM Grapple Launch -> High-Speed Swing -> Spinning Dual-Blade Vortex!
# ===========================================================================

LEVI_PAL = {
    "H": hex_rgb("#141620"),  # Black undercut hair
    "S": hex_rgb("#F0D0B8"),  # Skin
    "C": hex_rgb("#1E7A48"),  # Survey Corps emerald cloak!
    "c": hex_rgb("#124D2E"),  # Cloak shadow
    "W": hex_rgb("#F4F6FA"),  # White cravat & pants
    "B": hex_rgb("#5A3E2B"),  # Leather harness / boots
    "L": hex_rgb("#D8E8F8"),  # Steel blades
}

LEVI_STAND = [
    "..HHH..",
    ".HSSSH.",
    ".CCWCC.",
    "cCCCCCc",
    ".cCCCc.",
    "..WWW..",
    "..B.B..",
]

LEVI_SWING = [
    "....HHH...",
    "...HSSSH..",
    "cCCCWCCLL.",
    "cCCCCCc...",
    "..WW.WW...",
    ".B....B...",
]


def render_05_levi_odm_spin_slash() -> List[Image.Image]:
    frames: List[Image.Image] = []
    # Silhouetted Wall Maria / Shiganshina rooftops
    buildings = [(0, 32, 16), (18, 36, 14), (35, 34, 15), (52, 37, 12), (65, 31, 15)]

    for f in range(FRAMES):
        t = f / FRAMES
        c = PixelCanvas(hex_rgb("#060812"))
        # Moonlit clouds & rooftop silhouettes
        c.draw_glow_disc(16, 9, 5.0, [hex_rgb("#141E30"), hex_rgb("#506880"), hex_rgb("#DCEAF5")], additive=False)
        for bx, by, bw in buildings:
            c.fill_rect(bx, by, bw, H - by, hex_rgb("#111420"))
            c.fill_rect(bx, by, bw, 1, hex_rgb("#263046"))

        if f < 10:
            # Standing on left roof, fires twin ODM grapple cables upward!
            lx, ly = 6, 25
            c.blit_sprite(LEVI_STAND, LEVI_PAL, lx, ly)
            if f >= 3:
                u = min(1.0, (f - 3) / 5.0)
                gx = int(round(lx + 4 + u * 44))
                gy = int(round(ly + 3 - u * 28))
                c.draw_line(lx + 4, ly + 3, gx, gy, hex_rgb("#B8D4E8"), 0.85)
                c.add(gx, gy, hex_rgb("#FFFFFF"), 1.0)
        elif f < 26:
            # High-speed ODM swing across dark night sky with billowing white gas trail!
            u = (f - 10) / 16.0
            lx = 8.0 + u * 30.0
            ly = 24.0 - math.sin(u * math.pi) * 11.0
            # Grapple line anchored high right
            c.draw_line(int(lx + 5), int(ly + 2), 54, 0, hex_rgb("#B0CCE0"), 0.8)
            # White gas exhaust puffs trailing behind!
            for k in range(1, 7):
                pu = max(0.0, u - k * 0.055)
                px = 8.0 + pu * 30.0 - 2
                py = 24.0 - math.sin(pu * math.pi) * 11.0 + 3
                c.draw_glow_disc(px, py, 2.2 + k * 0.3, [hex_rgb("#283848"), hex_rgb("#96B8CE"), hex_rgb("#E8F6FF")], additive=True, strength=max(0.15, 0.75 - k * 0.1))
            c.blit_sprite(LEVI_SWING, LEVI_PAL, int(round(lx)), int(round(ly)))
        elif f < 46:
            # ICONIC LEVI SPINNING DUAL-BLADE VORTEX SLASH!
            u = (f - 26) / 20.0
            cx = 38.0 + u * 26.0
            cy = 18.0 + math.sin(u * math.pi) * 5.0
            # Spinning emerald cloak + razor silver circular blade rings!
            c.draw_ring(cx, cy, 8.0, 1.8, hex_rgb("#34E888"), alpha=0.85)
            c.draw_ring(cx, cy, 10.5, 1.3, hex_rgb("#E8F8FF"), alpha=0.95)
            # Rotating twin silver slash arcs!
            for arm in range(2):
                a0 = f * 1.15 + arm * math.pi
                for s in range(10):
                    ang = a0 - s * 0.22
                    sx = cx + math.cos(ang) * 10.5
                    sy = cy + math.sin(ang) * 7.8
                    c.add(int(round(sx)), int(round(sy)), hex_rgb("#FFFFFF"), 1.0 - s * 0.08)
            # Core spinning green cloak
            c.draw_glow_disc(cx, cy, 4.2, [hex_rgb("#10482A"), hex_rgb("#28B868"), hex_rgb("#C8FFE0")], additive=False)
            # Speed streak trail behind vortex
            for k in range(1, 6):
                c.draw_line(int(cx - k * 5), int(cy - 3 + (k % 3) * 3), int(cx - k * 5 - 8), int(cy - 3 + (k % 3) * 3), hex_rgb("#88FFD0"), 0.55)
        elif f < 57:
            # Cool crouched landing on right rooftop!
            c.blit_sprite(LEVI_STAND, LEVI_PAL, 68, 24, flip_x=True)
            if f < 50:
                c.draw_sparkle(68, 26, hex_rgb("#A8FFE0"), 1.0 - (f - 46) / 4.0)
        else:
            # Zips swiftly across upper sky back to left rooftop
            u = (f - 57) / 7.0
            lx = int(round(68 - u * 62))
            ly = int(round(20 - math.sin(u * math.pi) * 8))
            c.draw_line(lx + 3, ly + 2, 8, 2, hex_rgb("#9CC0D8"), 0.7)
            c.blit_sprite(LEVI_SWING, LEVI_PAL, lx, ly, flip_x=True)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 06. SAIYAN WARRIOR: Golden Power-up -> Charge Blue Sphere at Hip -> Full-Screen Kamehameha!
# ===========================================================================

GOKU_PAL_BASE = {
    "H": hex_rgb("#181A24"),  # Base black spiky hair
    "S": hex_rgb("#F4CCA8"),
    "O": hex_rgb("#FF6A1A"),  # Orange gi
    "B": hex_rgb("#1E44A8"),  # Blue undershirt / belt
    "W": hex_rgb("#FFFFFF"),
}

GOKU_PAL_SSJ = dict(GOKU_PAL_BASE, H=hex_rgb("#FFE438"))  # Blazing Super Saiyan Gold!

GOKU_CHARGE = [
    ".H.HH.H..",
    "HHHHHHHH.",
    ".HSSSSH..",
    "..BBBB...",
    ".OOBBOO..",
    "OOOBBO...",
    "..OOOO...",
    ".OO..OO..",
    ".BB..BB..",
]

GOKU_FIRE = [
    "..H.HH.H...",
    ".HHHHHHHH..",
    "..HSSSSH...",
    "...BBBB....",
    "..OOBBOOSS.",
    "..OOBBOOSS.",
    "...OOOO....",
    "..OO..OO...",
    "..BB..BB...",
]


def render_06_goku_kamehameha() -> List[Image.Image]:
    frames: List[Image.Image] = []
    gold_r = [hex_rgb("#5A3E04"), hex_rgb("#E8A814"), hex_rgb("#FFE858"), hex_rgb("#FFFFFF")]
    kame_r = [hex_rgb("#0A2C78"), hex_rgb("#1CA0FF"), hex_rgb("#8CF4FF"), hex_rgb("#FFFFFF")]

    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#050712"))
        shake_y = (1 if f % 2 == 0 else -1) if 30 <= f <= 49 else 0
        gx, gy = 7, 27 + shake_y

        # Rocky arena ground
        c.fill_rect(0, 36 + shake_y, W, 9, hex_rgb("#18151E"))
        c.fill_rect(0, 36 + shake_y, W, 1, hex_rgb("#352E42"))

        ssj = 10 <= f <= 56
        pal = GOKU_PAL_SSJ if ssj else GOKU_PAL_BASE

        # Phase 1 (f=0..16): Power-up golden aura & floating rocks!
        if 4 <= f <= 28:
            au = min(1.0, (f - 4) / 8.0) if f < 22 else max(0.0, 1.0 - (f - 22) / 6.0)
            c.draw_glow_disc(gx + 4, gy + 4, 8.5 + 1.5 * math.sin(f * 1.5), gold_r[:3], additive=True, strength=0.65 * au)
            # Levitating tiny arena pebbles!
            for k in range(5):
                rx = 4 + k * 5
                ry = int(35 - ((f * 0.7 + k * 3) % 14))
                c.pset(rx, ry, hex_rgb("#78728A"))

        # Character Pose
        if 28 <= f <= 52:
            c.blit_sprite(GOKU_FIRE, pal, gx, gy)
        else:
            c.blit_sprite(GOKU_CHARGE, pal, gx, gy)

        # Phase 2 (f=14..29): Swirling cyan Kamehameha ball charging at hip!
        if 14 <= f < 29:
            u = (f - 14) / 15.0
            cx, cy = gx + 1, gy + 5
            rad = 2.5 + u * 5.2 + 0.6 * math.sin(f * 2.0)
            c.draw_glow_disc(cx, cy, rad, kame_r, additive=True, strength=0.95)
            # Inward energy streaks pulled into sphere
            for k in range(4):
                ang = k * 1.57 + f * 0.4
                sx = cx + math.cos(ang) * (10 - u * 5)
                sy = cy + math.sin(ang) * (8 - u * 4)
                c.add(int(round(sx)), int(round(sy)), hex_rgb("#8CF6FF"), 0.85)

        # Phase 3 (f=29..54): FULL-SCREEN KAMEHAMEHA ENERGY WAVE!
        if 29 <= f < 54:
            reach = min(1.0, (f - 29) / 5.0)
            fade = 1.0 if f < 46 else max(0.0, 1.0 - (f - 46) / 8.0)
            bx0, cy = gx + 11, gy + 5
            bx1 = int(round(bx0 + reach * 64))
            half_h = (6.8 + 1.4 * math.sin(f * 1.8)) * fade

            for x in range(bx0, min(W, bx1)):
                wob = math.sin(x * 0.4 - f * 1.5) * 0.9
                for y in range(max(0, int(cy - half_h - 2)), min(H, int(cy + half_h + 2))):
                    dy = abs(y - (cy + wob))
                    if dy <= half_h + 2.0:
                        v = max(0.0, 1.0 - dy / max(half_h + 2.0, 0.1))
                        c.add(x, y, ramp_dithered(kame_r, v, x, y), min(1.0, v * 1.4) * fade)
            c.draw_glow_disc(bx0, cy, 8.0 * fade, kame_r, additive=True, strength=0.95 * fade)
            if reach < 1.0:
                c.draw_glow_disc(bx1, cy, 9.0, kame_r, additive=True, strength=1.0)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 07. CYBER NINJA: Neon Rain -> Crimson Visor Glint -> Teleport Iaido Slash -> Full-Screen Laser Cut!
# ===========================================================================

NINJA_PAL = {
    "K": hex_rgb("#131624"),  # Cyber armor dark
    "A": hex_rgb("#2C3552"),  # Armor plate
    "V": hex_rgb("#FF285A"),  # Glowing crimson visor!
    "C": hex_rgb("#3AF0FF"),  # Cyan cyber scarf / katana glow
    "W": hex_rgb("#FFFFFF"),
}

NINJA_IDLE = [
    "..KKKK..",
    ".KAVVAK.",
    ".KCCCCK.",
    "CCKAAK..",
    "..KAAK..",
    ".CCKK...",
    "..K..K..",
    ".KK..KK.",
]

NINJA_DASH = [
    "...KKKK.",
    "..KAVVAK",
    "CCKCCCCK",
    "..KAAKWW",
    ".KK..KK.",
]


def render_07_cyber_ninja_iaido() -> List[Image.Image]:
    frames: List[Image.Image] = []
    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#05060E"))
        # Cyberpunk dark skyline + neon rain
        for bx, bh in ((4, 18), (15, 24), (29, 15), (44, 22), (59, 19), (71, 25)):
            c.fill_rect(bx, 38 - bh, 9, bh, hex_rgb("#0D1020"))
            c.pset(bx + 2, 38 - bh + 3, hex_rgb("#FF3A88"), 0.5)
            c.pset(bx + 6, 38 - bh + 7, hex_rgb("#38E8FF"), 0.5)
        c.fill_rect(0, 38, W, 7, hex_rgb("#111326"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#FF2A78"), 0.45)

        # Diagonal cyberpunk neon rain
        for k in range(14):
            rx = (k * 6 + f) % W
            ry = (k * 9 + f * 3) % 38
            col = hex_rgb("#38E8FF") if k % 2 == 0 else hex_rgb("#FF3A98")
            c.draw_line(rx, ry, rx - 1, ry + 3, col, 0.45)

        if f < 16:
            # Motionless anticipation + bright crimson visor glint at f=8..14!
            c.blit_sprite(NINJA_IDLE, NINJA_PAL, 12, 30)
            if 8 <= f <= 14:
                gl = 1.0 - abs(f - 11) / 3.5
                c.draw_sparkle(16, 31, hex_rgb("#FF285A"), gl)
                for d in range(1, int(4 + gl * 7)):
                    c.add(16 + d, 31, hex_rgb("#FF4878"), gl * (1.0 - d / 11.0))
                    c.add(16 - d, 31, hex_rgb("#FF4878"), gl * (1.0 - d / 11.0))
        elif f < 24:
            # LIGHTNING TELEPORT DASH leaving neon cyan/magenta afterimages!
            u = (f - 16) / 8.0
            nx = int(round(12 + u * 50))
            for k in range(1, 5):
                ax = max(12, nx - k * 10)
                ghost_pal = {ch: (hex_rgb("#3AF0FF") if k % 2 == 1 else hex_rgb("#FF3088")) for ch in NINJA_PAL}
                c.blit_sprite(NINJA_DASH, ghost_pal, ax, 32)
            c.blit_sprite(NINJA_DASH, NINJA_PAL, nx, 32)
            # Horizontal dash streak
            c.draw_line(12, 34, nx, 34, hex_rgb("#6CF8FF"), 0.9)
        elif f < 56:
            # Crouched finish on right + MASSIVE DIAGONAL LASER SLASH SPLITTING SCREEN!
            c.blit_sprite(NINJA_IDLE, NINJA_PAL, 62, 30, flip_x=True)
            if f < 46:
                su = (f - 24) / 22.0
                al = 1.0 if su < 0.35 else max(0.0, 1.0 - (su - 0.35) / 0.65)
                # Diagonal hot-pink + white laser cut across the whole sky!
                for oy in (-1, 0, 1):
                    c.draw_line(4, 34 + oy, 75, 8 + oy, hex_rgb("#FF2878"), al * 0.75)
                c.draw_line(4, 34, 75, 8, hex_rgb("#FFFFFF"), al)
                # Sparks bursting off the cut line
                if su < 0.55:
                    for k in range(6):
                        sx = int(14 + k * 11 + math.sin(f + k) * 3)
                        sy = int(31 - k * 4 + (f - 24) * (0.4 if k % 2 == 0 else -0.4))
                        c.add(sx, sy, hex_rgb("#6CF8FF"), al)
            # Crisp sheath click '+' spark at f=46..52!
            if 46 <= f <= 52:
                c.draw_sparkle(65, 34, hex_rgb("#7CF8FF"), 1.0 - abs(f - 49) / 3.5)
        else:
            # Vanishes in cyber flicker back to left
            u = (f - 56) / 8.0
            nx = int(round(62 - u * 50))
            if f % 2 == 0:
                c.blit_sprite(NINJA_DASH, NINJA_PAL, nx, 32, flip_x=True)

        frames.append(c.to_image())
    return frames


ANIME_ACTION_SCENES = [
    ("02_rick_portal_gun_jump", "瑞克和莫迪", "完整动作", "瑞克 · 开枪炸传送门纵身跃入", "瑞克瞄准发射激光炸开旋转荧光绿传送门，助跑纵身一跃扎进传送门循环穿梭", render_02_rick_portal_jump),
    ("03_gojo_hollow_purple_action", "咒术回战", "完整动作", "五条悟 · 拉眼罩搓苍赫发射「茈」", "五条悟拉下眼罩闪耀冰蓝六眼，融合苍赫双球弹指发射横扫全屏的紫光「茈」", render_03_gojo_hollow_purple_action),
    ("04_tanjiro_hinokami_slash", "鬼灭之刃", "完整动作", "炭治郎 · 冲刺起跳火之神神乐斩", "炭治郎俯身燃刀冲刺起跳，空中 360° 旋身挥出巨幅烈焰火龙斩落地收刀", render_04_tanjiro_hinokami_slash),
    ("05_levi_odm_spin_slash", "进击的巨人", "完整动作", "利威尔兵长 · 立体机动陀螺回旋斩", "兵长射出钢索喷气飞荡暗夜屋顶，空中化身银绿双刃陀螺回旋斩帅气落地", render_05_levi_odm_spin_slash),
    ("06_goku_kamehameha_action", "热血动漫", "完整动作", "赛亚人 · 金发爆气全屏龟派气功", "战士爆气金发浮起碎石，腰间凝聚冰蓝光球猛力推出横穿全屏的能量冲击波", render_06_goku_kamehameha),
    ("07_cyber_ninja_iaido", "赛博酷炫", "完整动作", "赛博武士 · 霓虹雨瞬移居合斩", "霓虹雨中红眼一闪瞬移残影穿屏，留下横贯全屏的品红激光斩痕清脆收刀", render_07_cyber_ninja_iaido),
]
