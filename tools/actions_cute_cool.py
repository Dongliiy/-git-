"""Five cute/Pokemon/keyboard complete-action pixel animations (80x45 -> 3x -> 240x135, 64 frames @ 80ms).

Every character executes a real multi-stage animated action arc:
- Pikachu: Run -> Cheek Charge -> Leap & Thunderbolt Blast!
- Gengar: Shadow Puddle Glide -> Pop Out Grinning -> Charge & Throw Shadow Ball!
- Pochita: Pull Cord Start Engine -> Sparking Chainsaw Sprint & Jump -> Skid & Pant!
- Black Cat: Stalk & Butt-Wiggle -> High Pounce at Neon Butterfly -> Land & Blink!
- Bongo Cat: Rhythmic RGB Keyboard Taps -> Hyper Combo -> Double-Paw Rainbow Slam!
"""

from __future__ import annotations

import math
from typing import List

from PIL import Image

from pixel_core import H, PixelCanvas, W, hex_rgb, lerp_color, ramp_dithered
from actions_anime import _draw_lightning

FRAMES = 64


# ===========================================================================
# 08. PIKACHU: Hop-Run -> Cheek Static Charge -> Mid-Air Thunderbolt Blast!
# ===========================================================================

PIKA_PAL = {
    "K": hex_rgb("#16141A"),  # Black ear tips & eyes
    "Y": hex_rgb("#FFE030"),  # Pikachu yellow
    "y": hex_rgb("#D8A214"),  # Shadow / tail base
    "R": hex_rgb("#FF3636"),  # Red electric cheeks
    "W": hex_rgb("#FFFFFF"),
}

PIKA_RUN1 = [
    "K.....K...",
    ".Y...Y....",
    ".YYYYY..y.",
    "YYKYKY.yy.",
    "YYRYYR.y..",
    ".YYYYYY...",
    ".YYYYY....",
    "Y....Y....",
]

PIKA_RUN2 = [
    ".K...K....",
    ".Y...Y....",
    ".YYYYY..y.",
    "YYKYKY.yy.",
    "YYRYYR.y..",
    ".YYYYYY...",
    "..YYYY....",
    "..Y..Y....",
]

PIKA_CHARGE = [
    "K.......K.",
    ".Y.....Y..",
    ".YYYYYYY..",
    "YYKYYYKYY.",
    "YRYYYYYRY.",
    ".YYYYYYY..",
    ".Y..Y..Y..",
]

PIKA_JUMP = [
    ".K.....K..",
    "..Y...Y...",
    "..YYYYY.y.",
    ".YYKYKYyy.",
    ".YRWYRWy..",
    "..YYYYY...",
    ".Y.....Y..",
]


def render_08_pikachu_thunderbolt() -> List[Image.Image]:
    frames: List[Image.Image] = []
    elec_r = [hex_rgb("#5A3E04"), hex_rgb("#FFB814"), hex_rgb("#FFF066"), hex_rgb("#FFFFFF")]

    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#06060E"))
        c.fill_rect(0, 38, W, 7, hex_rgb("#101220"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#262A42"))

        if f < 16:
            # Cute bouncy hop-run in from left!
            u = f / 16.0
            px = int(round(4 + u * 18))
            hop = -2 if (f // 2) % 2 == 0 else 0
            spr = PIKA_RUN1 if (f // 2) % 2 == 0 else PIKA_RUN2
            c.blit_sprite(spr, PIKA_PAL, px, 30 + hop)
        elif f < 28:
            # Squats down & charges cheeks with crackling gold static!
            u = (f - 16) / 12.0
            shake = 1 if f % 2 == 0 else 0
            c.blit_sprite(PIKA_CHARGE, PIKA_PAL, 21 + shake, 31)
            c.draw_glow_disc(22, 35, 2.5 + u * 2.5, elec_r, additive=True, strength=0.8)
            c.draw_glow_disc(29, 35, 2.5 + u * 2.5, elec_r, additive=True, strength=0.8)
            for k in range(3):
                ang = k * 2.1 + f * 0.7
                _draw_lightning(c, 25, 34, 25 + math.cos(ang) * 11, 34 + math.sin(ang) * 8, f + k * 4, hex_rgb("#FFD830"), hex_rgb("#FFFFFF"), jagged=2.2)
        elif f < 48:
            # LEAPS HIGH AND BLASTS MASSIVE GOLDEN THUNDERBOLT ACROSS RIGHT SCREEN!
            u = (f - 28) / 20.0
            py = int(round(28 - math.sin(u * math.pi) * 12.0))
            c.blit_sprite(PIKA_JUMP, PIKA_PAL, 20, py)
            c.draw_glow_disc(25, py + 4, 7.0, elec_r[:3], additive=True, strength=0.65)
            # Thick jagged golden Thunderbolt beams blasting rightward!
            fade = 1.0 if f < 43 else max(0.0, 1.0 - (f - 43) / 5.0)
            if fade > 0.1:
                for b in range(3):
                    ty = py + 4 + (b - 1) * 5
                    _draw_lightning(c, 30, py + 4, 78, ty, f * 2 + b * 7, hex_rgb("#FFC818"), hex_rgb("#FFFFFF"), jagged=4.5)
                # Electric impact burst on right edge
                c.draw_glow_disc(72, py + 4, 7.5 * fade, elec_r, additive=True, strength=0.85 * fade)
        else:
            # Lands & happily bounces off right / wraps back left!
            u = (f - 48) / 16.0
            px = int(round((22 + u * 62) % (W + 10) - 8))
            hop = -2 if (f // 2) % 2 == 0 else 0
            spr = PIKA_RUN1 if (f // 2) % 2 == 0 else PIKA_RUN2
            c.blit_sprite(spr, PIKA_PAL, px, 30 + hop)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 09. GENGAR: Shadow Puddle Glide -> Pop Out Grinning -> Charge & Throw Giant Shadow Ball!
# ===========================================================================

GENG_PAL = {
    "P": hex_rgb("#683AA8"),  # Gengar violet
    "p": hex_rgb("#422070"),  # Shadow violet
    "R": hex_rgb("#FF2848"),  # Glowing ruby eyes
    "W": hex_rgb("#FFFFFF"),  # Toothy grin!
    "K": hex_rgb("#160E24"),
}

GENG_SPRITE = [
    "P..P.P..P.",
    "PP.PPP.PP.",
    ".PPPPPPP..",
    "PPRPPPRPP.",
    "PPPPPPPPP.",
    "PPWWWWWPP.",
    ".PPKWKPP..",
    "..pPPPp...",
    "..p...p...",
]

GENG_THROW = [
    ".P..P.P..P",
    ".PP.PPP.PP",
    "..PPPPPPP.",
    ".PPRPPPRPP",
    ".PPPPPPPPP",
    ".PPWWWWWWP",
    "..PPKWKP.P",
    "..pPPPp...",
    ".p.....p..",
]


def render_09_gengar_shadow_ball() -> List[Image.Image]:
    frames: List[Image.Image] = []
    sb_r = [hex_rgb("#1A0538"), hex_rgb("#6A18C8"), hex_rgb("#C855FF"), hex_rgb("#240648")]

    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#06040D"))
        c.fill_rect(0, 38, W, 7, hex_rgb("#0F0B1A"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#281C44"))

        if f < 10:
            # Eerie purple shadow puddle glides in from left!
            u = f / 10.0
            sx = int(round(4 + u * 16))
            c.draw_glow_disc(sx, 38, 5.5, [hex_rgb("#240B48"), hex_rgb("#6822B8"), hex_rgb("#A848FF")], additive=True, strength=0.8)
        elif f < 18:
            # Pops straight up out of the shadow puddle!
            u = (f - 10) / 8.0
            gy = int(round(38 - u * 12))
            c.draw_glow_disc(20, 38, 6.0, [hex_rgb("#240B48"), hex_rgb("#6822B8")], additive=True, strength=0.7)
            c.blit_sprite(GENG_SPRITE, GENG_PAL, 15, gy, clip_x=(0, W - 1))
            # Hide portion below floor y=38
            c.fill_rect(0, 38, W, 7, hex_rgb("#0F0B1A"))
        elif f < 34:
            # Floats & charges swirling dark-violet Shadow Ball in front!
            u = (f - 18) / 16.0
            bob = int(round(math.sin(f * 0.5) * 1.5))
            c.blit_sprite(GENG_SPRITE, GENG_PAL, 15, 25 + bob)
            bx, by = 31.0, 29.0 + bob
            r = 2.0 + u * 4.5
            c.draw_glow_disc(bx, by, r + 2.5, [hex_rgb("#320B68"), hex_rgb("#9E38FF"), hex_rgb("#F0A8FF")], additive=True, strength=0.85)
            c.draw_glow_disc(bx, by, r * 0.6, [hex_rgb("#120424"), hex_rgb("#28084A")], additive=False)
            # Orbiting ghost wisps
            for k in range(3):
                ang = k * 2.1 + f * 0.55
                c.add(int(bx + math.cos(ang) * (r + 2)), int(by + math.sin(ang) * (r + 2)), hex_rgb("#D888FF"), 0.9)
        elif f < 52:
            # SHOVES GIANT SHADOW BALL FLYING ACROSS SCREEN + EXPLOSION!
            u = (f - 34) / 18.0
            c.blit_sprite(GENG_THROW, GENG_PAL, 16, 25)
            if u < 0.72:
                bu = u / 0.72
                bx = 32.0 + bu * 40.0
                by = 29.0 + math.sin(bu * 3 * math.pi) * 2.2
                # Comet trail
                for k in range(1, 5):
                    c.draw_glow_disc(bx - k * 4.2, by, 4.5 - k * 0.7, [hex_rgb("#320B68"), hex_rgb("#9E38FF")], additive=True, strength=0.55)
                c.draw_glow_disc(bx, by, 7.0, [hex_rgb("#320B68"), hex_rgb("#A842FF"), hex_rgb("#F5C2FF")], additive=True, strength=0.95)
                c.draw_glow_disc(bx, by, 3.6, [hex_rgb("#0F0320"), hex_rgb("#280A4E")], additive=False)
            else:
                eu = (u - 0.72) / 0.28
                c.draw_ring(71, 29, 3.0 + eu * 13.0, 1.8, hex_rgb("#D878FF"), alpha=1.0 - eu)
                c.draw_glow_disc(71, 29, 8.5 * (1.0 - eu), [hex_rgb("#420D88"), hex_rgb("#C860FF"), hex_rgb("#FFFFFF")], additive=True, strength=1.0 - eu)
        else:
            # Melts mischievously back into shadow puddle!
            u = (f - 52) / 12.0
            gy = int(round(25 + u * 13))
            c.blit_sprite(GENG_SPRITE, GENG_PAL, 15, gy)
            c.fill_rect(0, 38, W, 7, hex_rgb("#0F0B1A"))
            c.draw_glow_disc(20, 38, 6.0 * (1.0 - u * 0.5), [hex_rgb("#240B48"), hex_rgb("#7828D8")], additive=True, strength=0.8)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 10. POCHITA: Pull Cord -> Engine Roars & Sparks -> Chainsaw Sprint & Jump!
# ===========================================================================

POCH_PAL = {
    "O": hex_rgb("#FF7E24"),  # Pochita orange
    "o": hex_rgb("#FFB258"),  # Highlight
    "M": hex_rgb("#C4D0E2"),  # Silver chainsaw blade
    "D": hex_rgb("#383E4E"),  # Dark handle / cord
    "K": hex_rgb("#16141C"),  # Eyes
    "W": hex_rgb("#FFFFFF"),
    "P": hex_rgb("#FF6E98"),  # Cute pink tongue
}

POCH_RUN1 = [
    "...DDDD....",
    "..D....D...",
    "..oOOOOO.MM",
    "D.OOOOOKMMM",
    "DOOOOOOWMMM",
    "..OOOOOO...",
    "..O...O....",
]

POCH_RUN2 = [
    "...DDDD....",
    "..D....D...",
    "..oOOOOO.MM",
    "D.OOOOOKMMM",
    "DOOOOOOWMMM",
    "..OOOOOO...",
    "...O.O.....",
]

POCH_HAPPY = [
    "...DDDD....",
    "..D....D...",
    "..oOOOOO.MM",
    "D.OOOOOKMMM",
    "DOOOOOOPMMM",
    "..OOOOOO...",
    "..O...O....",
]


def render_10_pochita_chainsaw_dash() -> List[Image.Image]:
    frames: List[Image.Image] = []
    for f in range(FRAMES):
        c = PixelCanvas(hex_rgb("#07060D"))
        c.fill_rect(0, 38, W, 7, hex_rgb("#161014"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#382624"))

        if f < 16:
            # Pull-cord revving engine on left with sputtering golden sparks!
            vib = 1 if (f >= 6 and f % 2 == 0) else 0
            c.blit_sprite(POCH_RUN1, POCH_PAL, 10 + vib, 31)
            # Yank pull cord back on f=4..6 and f=10..12
            if f in (4, 5, 10, 11):
                c.draw_line(7, 34, 4, 32, hex_rgb("#96A0B4"), 0.9)
            if f >= 6:
                for k in range(3):
                    sx = 22 + (f * 3 + k * 4) % 9
                    sy = 33 - (f + k * 2) % 6
                    c.add(sx, sy, hex_rgb("#FFD848"), 0.95)
        elif f < 44:
            # HIGH-SPEED CHAINSAW SPRINT + MID-AIR LEAP ACROSS SCREEN!
            u = (f - 16) / 28.0
            px = int(round(10 + u * 50))
            jump = int(round(math.sin(max(0.0, min(1.0, (u - 0.32) / 0.36)) * math.pi) * 11.0)) if 0.32 <= u <= 0.68 else 0
            spr = POCH_RUN1 if (f // 2) % 2 == 0 else POCH_RUN2
            c.blit_sprite(spr, POCH_PAL, px, 31 - jump)
            # Blazing chainsaw sparks flying off forehead blade!
            for k in range(4):
                sx = px + 11 - k * 3
                sy = 32 - jump + ((f + k) % 3) - 1
                c.add(sx, sy, hex_rgb("#FFAE28") if k % 2 == 0 else hex_rgb("#FFF088"), 0.95)
            # Dust puffs on ground
            if jump == 0:
                c.add(px - 2, 37, hex_rgb("#9A8478"), 0.7)
        elif f < 56:
            # Cute skid stop & happy tongue-out pant on right!
            bob = 1 if (f // 3) % 2 == 0 else 0
            c.blit_sprite(POCH_HAPPY, POCH_PAL, 60, 31 + bob)
            if f < 49:
                c.add(71, 37, hex_rgb("#B0988C"), 0.8)
            c.draw_sparkle(65, 25, hex_rgb("#FF8AB0"), 0.5 + 0.5 * math.sin(f * 0.8))
        else:
            # Trots briskly off right & wraps back onto left
            u = (f - 56) / 8.0
            px = int(round((60 + u * 30) % (W + 10) - 8))
            spr = POCH_RUN1 if (f // 2) % 2 == 0 else POCH_RUN2
            c.blit_sprite(spr, POCH_PAL, px, 31)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 11. BLACK CAT CHASING NEON BUTTERFLY: Stalk & Wiggle -> Graceful Leap Pounce -> Land & Blink!
# ===========================================================================

CAT_PAL = {
    "K": hex_rgb("#181A28"),  # Sleek dark cat fur
    "k": hex_rgb("#2E344D"),  # Moonlight rim highlight
    "E": hex_rgb("#FFE048"),  # Bright glowing golden cat eyes!
    "P": hex_rgb("#FF84B0"),  # Cute pink inner ears / nose
}

CAT_SIT = [
    ".K...K...",
    "KPKkKPK..",
    "KkKKKKK..",
    "KKKEKEK..",
    ".KKKKK...",
    "..KKKKK.K",
    "..KKKKKK.",
    "..K...K..",
]

CAT_CROUCH = [
    "....K..K..",
    "K..KPKKPK.",
    ".K.KkKKKK.",
    "..KKKKEKEK",
    "..KKKKKKK.",
    "..KK...KK.",
]

CAT_POUNCE = [
    "......K..K..",
    ".....KPKKPK.",
    "KK..KKKKKEEK",
    "..KKKKKKKKKK",
    "...KK....KK.",
]


def render_11_pixel_cat_butterfly() -> List[Image.Image]:
    frames: List[Image.Image] = []
    for f in range(FRAMES):
        t = f / FRAMES
        c = PixelCanvas(hex_rgb("#060612"))
        # Starry midnight garden floor
        for sx, sy in ((8, 6), (22, 9), (44, 5), (61, 8), (73, 6)):
            c.draw_sparkle(sx, sy, hex_rgb("#9EC8FF"), 0.4 + 0.5 * math.sin((t + sx * 0.05) * 2 * math.pi))
        c.fill_rect(0, 38, W, 7, hex_rgb("#0F1222"))
        c.fill_rect(0, 38, W, 1, hex_rgb("#263050"))

        # Glowing Neon Cyan/Violet Butterfly fluttering along a playful looping path!
        if f < 22:
            bfx = 46.0 + math.sin(f * 0.35) * 8.0
            bfy = 22.0 + math.cos(f * 0.45) * 4.0
        elif f < 44:
            # Dodges UP and right when cat leaps!
            u = (f - 22) / 22.0
            bfx = 46.0 + u * 22.0 + math.sin(u * 4 * math.pi) * 4.0
            bfy = 22.0 - math.sin(u * math.pi) * 14.0
        else:
            # Loops playfully back to center-right
            u = (f - 44) / 20.0
            bfx = 68.0 - u * 22.0
            bfy = 20.0 + math.sin(u * 2 * math.pi) * 4.0

        # Draw fluttering pixel butterfly
        flap = 2 if (f // 2) % 2 == 0 else 1
        ix, iy = int(round(bfx)), int(round(bfy))
        c.draw_glow_disc(bfx, bfy, 4.5, [hex_rgb("#162858"), hex_rgb("#3AE8FF")], additive=True, strength=0.45)
        c.pset(ix, iy, hex_rgb("#FFFFFF"))
        for ox in range(1, flap + 1):
            c.pset(ix - ox, iy - 1, hex_rgb("#5CF4FF"))
            c.pset(ix + ox, iy - 1, hex_rgb("#5CF4FF"))
            c.pset(ix - ox, iy, hex_rgb("#C978FF"))
            c.pset(ix + ox, iy, hex_rgb("#C978FF"))

        # Cat Action Phases!
        if f < 10:
            # Sitting & watching intently
            c.blit_sprite(CAT_SIT, CAT_PAL, 10, 30)
        elif f < 18:
            # Classic cute cat butt-wiggle anticipation!
            wig = 1 if f % 2 == 0 else 0
            c.blit_sprite(CAT_CROUCH, CAT_PAL, 10 + wig, 32)
        elif f < 36:
            # GRACEFUL HIGH POUNCE ARC ACROSS SCREEN!
            u = (f - 18) / 18.0
            cx = int(round(12 + u * 40))
            cy = int(round(32 - math.sin(u * math.pi) * 15.0))
            c.blit_sprite(CAT_POUNCE, CAT_PAL, cx, cy)
            # Cute claw-swipe sparkle at peak of jump!
            if 25 <= f <= 29:
                c.draw_sparkle(cx + 12, cy + 2, hex_rgb("#FFE878"), 1.0)
        elif f < 52:
            # Lands softly on right, blinks golden eyes watching butterfly escape!
            pal = dict(CAT_PAL, E=CAT_PAL["K"]) if f in (43, 44) else CAT_PAL
            c.blit_sprite(CAT_SIT, pal, 52, 30, flip_x=True)
        else:
            # Trots smoothly back left ready to hunt again!
            u = (f - 52) / 12.0
            cx = int(round(52 - u * 42))
            hop = -1 if (f // 2) % 2 == 0 else 0
            c.blit_sprite(CAT_CROUCH, CAT_PAL, cx, 32 + hop, flip_x=True)

        frames.append(c.to_image())
    return frames


# ===========================================================================
# 12. BONGO CAT NOVA75: Rhythmic Taps -> Hyper Speed Combo -> Double-Paw RGB Rainbow Slam!
# ===========================================================================

BONGO_PAL = {
    "K": hex_rgb("#181620"),
    "W": hex_rgb("#F8F9FC"),
    "w": hex_rgb("#DCE2F0"),
    "P": hex_rgb("#FF88B4"),  # Rosy cheeks & pink paw pads!
}

BONGO_HEAD = [
    "...KK..........KK...",
    "..KWWK........KWWK..",
    ".KWWWWKKKKKKKKWWWWK.",
    ".KWWWWWWWWWWWWWWWWK.",
    "KWWWWWWWWWWWWWWWWWWK",
    "KWWWKWWWWWWWWWWKWWWK",
    "KWWPWWWWKWWKWWWWPWWK",
    "KWWWWWWWWKKWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWWWK",
    ".KWWWWWWWWWWWWWWWWK.",
]

BONGO_HAPPY = list(BONGO_HEAD)
BONGO_HAPPY[5] = "KWWK.KWWWWWWWWK.KWWK".replace(".", "W")


def render_12_bongo_cat_combo() -> List[Image.Image]:
    frames: List[Image.Image] = []
    for f in range(FRAMES):
        t = f / FRAMES
        c = PixelCanvas(hex_rgb("#070812"))

        # Determine combo stage!
        if f < 22:
            # Stage 1: Chill alternating taps (every 3 frames)
            state = "L" if (f // 3) % 2 == 0 else "R"
            bob = 0
        elif f < 44:
            # Stage 2: HYPER SPEED COMBO (every 2 frames + little bounce!)
            state = "L" if (f // 2) % 2 == 0 else "R"
            bob = -1 if f % 2 == 0 else 0
        elif f < 50:
            # Stage 3a: Raise BOTH paws high (anticipation!)
            state = "UP"
            bob = -2
        elif f < 58:
            # Stage 3b: DOUBLE-PAW RAINBOW SLAM!
            state = "SLAM"
            bob = 1 if f < 53 else 0
        else:
            state = "UP"
            bob = 0

        # Background RGB ambient glow synced to typing
        hue = t * 2 * math.pi
        rgb1 = (int(110 + 90 * math.sin(hue)), int(110 + 90 * math.sin(hue + 2.09)), int(110 + 90 * math.sin(hue + 4.18)))
        c.draw_glow_disc(40, 29, 26, [hex_rgb("#0D1020"), rgb1], additive=True, strength=0.45 if state == "SLAM" else 0.25)

        # Cat head & seamless chubby body sitting behind the keyboard!
        head = BONGO_HAPPY if state == "SLAM" else BONGO_HEAD
        hy = 14 + bob
        c.blit_sprite(head, BONGO_PAL, 30, hy)
        # Connect rounded white shoulders down to keyboard top
        c.fill_rect(29, hy + 9, 22, max(1, 29 - (hy + 9)), BONGO_PAL["W"])
        c.fill_rect(28, hy + 10, 1, max(1, 29 - (hy + 10)), BONGO_PAL["K"])
        c.fill_rect(51, hy + 10, 1, max(1, 29 - (hy + 10)), BONGO_PAL["K"])

        # Mechanical Keyboard Chassis (Nova75 style with tiny screen & knob!)
        kb_y = 28 + (1 if (state == "SLAM" and f in (50, 51)) else 0)
        c.fill_rect(12, kb_y, 56, 13, hex_rgb("#1C2032"))
        c.fill_rect(13, kb_y + 1, 54, 11, hex_rgb("#111422"))
        # Rainbow RGB Keycaps!
        for r in range(3):
            for col in range(11):
                kx = 15 + col * 4
                ky = kb_y + 2 + r * 3
                ch = hue + col * 0.45 + r * 0.4 + (2.0 if state == "SLAM" else 0.0)
                kcol = (int(145 + 105 * math.sin(ch)), int(145 + 105 * math.sin(ch + 2.09)), int(145 + 105 * math.sin(ch + 4.18)))
                # Highlight pressed keycap white!
                pressed = (state == "L" and col in (2, 3) and r == 1) or (state == "R" and col in (7, 8) and r == 1) or (state == "SLAM" and f in (50, 51, 52))
                c.fill_rect(kx, ky, 3, 2, hex_rgb("#FFFFFF") if pressed else kcol)
        # Mini Nova75 screen + silver knob on top-right of keyboard!
        c.fill_rect(60, kb_y + 2, 5, 3, hex_rgb("#5CEEFF"))
        c.fill_rect(61, kb_y + 7, 3, 3, hex_rgb("#A8B4CC"))

        # Left & Right Animated Paws!
        paw_up = ["KKKK", "KWWK", "KPPK", "KKKK"]
        paw_dn = ["KKKK", "KWWK", "KWWK", "KKKK"]
        if state == "L":
            c.blit_sprite(paw_dn, BONGO_PAL, 25, kb_y + 2)
            c.blit_sprite(paw_up, BONGO_PAL, 50, kb_y - 6)
        elif state == "R":
            c.blit_sprite(paw_up, BONGO_PAL, 25, kb_y - 6)
            c.blit_sprite(paw_dn, BONGO_PAL, 50, kb_y + 2)
        elif state == "UP":
            c.blit_sprite(paw_up, BONGO_PAL, 24, kb_y - 8)
            c.blit_sprite(paw_up, BONGO_PAL, 51, kb_y - 8)
        else:  # SLAM!
            c.blit_sprite(paw_dn, BONGO_PAL, 25, kb_y + 2)
            c.blit_sprite(paw_dn, BONGO_PAL, 50, kb_y + 2)

        # Popping rainbow music notes & combo sparks!
        if state in ("L", "R"):
            nx = 20 if state == "L" else 59
            ny = 20 - (f % 6) * 2
            c.draw_sparkle(nx, ny, rgb1, 0.95)
        if state == "SLAM":
            su = (f - 50) / 8.0
            c.draw_ring(40, kb_y + 4, 6 + su * 26, 1.5, rgb1, alpha=1.0 - su)
            for k in range(6):
                ang = -math.pi * (0.1 + 0.8 * (k / 5.0))
                sx = int(round(40 + math.cos(ang) * (10 + su * 24)))
                sy = int(round(kb_y + math.sin(ang) * (8 + su * 20)))
                c.draw_sparkle(sx, sy, hex_rgb("#FFF078") if k % 2 == 0 else hex_rgb("#6CF4FF"), 1.0 - su)

        frames.append(c.to_image())
    return frames


CUTE_COOL_ACTION_SCENES = [
    ("08_pikachu_thunderbolt_action", "宝可梦", "完整动作", "皮卡丘 · 助跑蓄电跃起十万伏特", "皮卡丘蹦跳跑入画面，蹲身红脸颊噼啪蓄电，纵身跃起轰出金黄十万伏特雷电", render_08_pikachu_thunderbolt),
    ("09_gengar_shadow_ball_action", "宝可梦", "完整动作", "耿鬼 · 潜影钻出搓大暗影球推射", "紫黑影团滑行后耿鬼突然冒头坏笑，双手搓大暗影球猛力推射引爆紫火", render_09_gengar_shadow_ball),
    ("10_pochita_chainsaw_dash", "电锯人", "完整动作", "波奇塔 · 拉环发动电锯冲刺跳跃", "小橘狗拉尾巴发动电锯狂飙火星，高速冲刺跳跃落地刹车吐舌卖萌", render_10_pochita_chainsaw_dash),
    ("11_pixel_cat_chase_butterfly", "可爱萌宠", "完整动作", "暗夜小黑猫 · 晃屁股扑霓虹蝴蝶", "金眼小黑猫趴地摇屁股蓄力，纵身划出优美弧线扑抓发光霓虹蝴蝶", render_11_pixel_cat_butterfly),
    ("12_bongo_cat_combo_rgb", "键盘神图", "完整动作", "Bongo Cat · 狂拍 NOVA75 彩虹连击", "小白猫交替拍击带小屏旋钮的 RGB 键盘，加速连击后双爪齐拍引爆彩虹冲击波", render_12_bongo_cat_combo),
]
