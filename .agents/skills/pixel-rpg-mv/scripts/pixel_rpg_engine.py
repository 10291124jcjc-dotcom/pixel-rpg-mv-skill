"""
320x180 Integer-Scaled Pixel RPG Storytelling Music Video Engine (@许愿池已打烊 style).

Draws crisp 1-bit Chinese pixel bitmap typography and authentic retro RPG UI scenes on a
native 320x180 canvas, then integer-upscales 4x via NEAREST to 1280x720 (or 6x to 1920x1080)
with zero blur and zero video-API cost.

Built-in 7 Pixel RPG Narrative Scene Templates:
  1. classroom_2010        : Chalkboard date, scoreboard, paper-ball toss arc, school-uniform duo
  2. split_rooms           : Split-screen late-night studio (boy) vs glowing vanity room (girl)
  3. life_divergence_graph : Polaroid memory -> "分开" -> pink charm curve vs yellow indie-music curve
  4. vanity_stat_bars      : Bulb-lit mirror, makeup checklist (+99), Charm bar UP vs Sincerity bar DOWN
  5. chat_window           : Retro mobile chat UI with bubbles, read receipt & unsent typing draft
  6. rain_crosswalk        : Rainy night street frame, yellow umbrella, dotted eye-contact sightline
  7. save_slots_finale     : RPG "- 读取存档 -" cursor -> twin portraits under pixel fireworks
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH = 320, 180  # Native 16:9 pixel-art canvas -> 4x NEAREST = 1280x720

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def _find_bitmap_font() -> str:
    for p in (
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ):
        if Path(p).exists():
            return p
    return r"C:\Windows\Fonts\simsun.ttc"


FONT_PATH = _find_bitmap_font()
_PX_FONTS: Dict[int, ImageFont.FreeTypeFont] = {}


def px_font(size: int = 16) -> ImageFont.FreeTypeFont:
    if size not in _PX_FONTS:
        _PX_FONTS[size] = ImageFont.truetype(FONT_PATH, size)
    return _PX_FONTS[size]


def draw_px_text(
    img: Image.Image,
    xy: Tuple[int, int],
    text: str,
    color: RGB = (248, 245, 238),
    size: int = 16,
    shadow: RGB | None = None,
) -> int:
    """Render razor-sharp 1-bit un-antialiased pixel Chinese/ASCII bitmap text onto img."""
    if not text:
        return 0
    ft = px_font(size)
    # Measure via temporary 1-bit canvas
    tmp = Image.new("1", (max(32, len(text) * size + 16), size + 10), 0)
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    td.text((0, 1), text, font=ft, fill=1)
    bbox = tmp.getbbox()
    if not bbox:
        return 0
    crop = tmp.crop((0, 0, bbox[2] + 1, size + 6))
    x, y = int(xy[0]), int(xy[1])
    if shadow is not None:
        sh_img = Image.new("RGB", crop.size, shadow)
        img.paste(sh_img, (x + 1, y + 1), crop)
    fg_img = Image.new("RGB", crop.size, color)
    img.paste(fg_img, (x, y), crop)
    return int(bbox[2])


def measure_px_text(text: str, size: int = 16) -> int:
    if not text:
        return 0
    ft = px_font(size)
    tmp = Image.new("1", (max(32, len(text) * size + 16), size + 8), 0)
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    td.text((0, 1), text, font=ft, fill=1)
    bbox = tmp.getbbox()
    return int(bbox[2]) if bbox else 0


# ---------------------------------------------------------------------------
# Pixel Chibi Sprites (Authentic 16x24 / 20x28 RPG Character Blocks)
# ---------------------------------------------------------------------------

def draw_pixel_boy(
    d: ImageDraw.ImageDraw,
    cx: int,
    by: int,
    s: int = 2,
    outfit: str = "hoodie",  # hoodie, uniform
    t: float = 0.0,
    blush: bool = False,
) -> None:
    """Draw cute pixel-art boy (spiky black hair, yellow hoodie + mint headphones or uniform)."""
    bob = int(round(math.sin(t * 3.2) * 0.6)) * s
    by = by + bob
    blink = (t % 3.6) > 3.45

    def r(x0: int, y0: int, x1: int, y1: int, col: RGB) -> None:
        d.rectangle([cx + x0 * s, by + y0 * s, cx + x1 * s - 1, by + y1 * s - 1], fill=col)

    # Shadow
    r(-6, -1, 6, 1, (16, 14, 24))
    # Shoes & pants
    r(-5, -3, -1, -1, (236, 236, 240))
    r(1, -3, 5, -1, (236, 236, 240))
    r(-5, -9, -1, -3, (54, 68, 96))
    r(1, -9, 5, -3, (54, 68, 96))
    # Torso
    if outfit == "uniform":
        r(-6, -17, 6, -9, (242, 244, 248))
        r(-3, -17, 3, -13, (66, 98, 168))
        r(-1, -17, 1, -14, (242, 244, 248))
        r(-8, -16, -6, -10, (242, 244, 248))
        r(6, -16, 8, -10, (242, 244, 248))
    else:
        # Signature yellow hoodie + mint neck headphones
        r(-6, -17, 6, -9, (226, 174, 52))
        r(-5, -12, 5, -9, (202, 148, 36))
        r(-8, -16, -6, -10, (216, 162, 44))
        r(6, -16, 8, -10, (216, 162, 44))
        # Mint headphones around neck
        r(-6, -18, -3, -15, (84, 212, 176))
        r(3, -18, 6, -15, (84, 212, 176))
        r(-3, -17, 3, -16, (52, 152, 128))
    # Hands
    r(-8, -10, -6, -8, (248, 214, 184))
    r(6, -10, 8, -8, (248, 214, 184))
    # Head
    r(-7, -28, 7, -17, (250, 216, 186))
    # Hair (spiky dark hair)
    r(-8, -31, 8, -24, (32, 30, 38))
    r(-6, -33, -2, -31, (32, 30, 38))
    r(-1, -34, 3, -31, (32, 30, 38))
    r(4, -32, 7, -30, (32, 30, 38))
    r(-8, -26, -6, -21, (32, 30, 38))
    r(6, -26, 8, -21, (32, 30, 38))
    # Hair highlight
    r(-4, -29, 2, -28, (58, 56, 72))
    # Eyes
    if blink:
        r(-5, -22, -2, -21, (26, 24, 30))
        r(2, -22, 5, -21, (26, 24, 30))
    else:
        r(-5, -23, -3, -20, (24, 22, 28))
        r(3, -23, 5, -20, (24, 22, 28))
        r(-5, -23, -4, -22, (255, 255, 255))
        r(3, -23, 4, -22, (255, 255, 255))
    if blush:
        r(-6, -20, -4, -19, (242, 148, 156))
        r(4, -20, 6, -19, (242, 148, 156))
    # Mouth
    r(-1, -19, 1, -18, (186, 108, 96))


def draw_pixel_girl(
    d: ImageDraw.ImageDraw,
    cx: int,
    by: int,
    s: int = 2,
    outfit: str = "dress",  # uniform, dress, casual
    t: float = 0.0,
    makeup: bool = False,
) -> None:
    """Draw cute pixel-art girl (ponytail uniform OR glamorous long-hair red dress)."""
    bob = int(round(math.sin(t * 3.2 + 1.1) * 0.6)) * s
    by = by + bob
    blink = ((t + 1.4) % 3.8) > 3.65

    def r(x0: int, y0: int, x1: int, y1: int, col: RGB) -> None:
        d.rectangle([cx + x0 * s, by + y0 * s, cx + x1 * s - 1, by + y1 * s - 1], fill=col)

    r(-6, -1, 6, 1, (16, 14, 24))
    # Legs & shoes
    r(-4, -3, -1, -1, (38, 30, 38) if outfit == "dress" else (238, 238, 242))
    r(1, -3, 4, -1, (38, 30, 38) if outfit == "dress" else (238, 238, 242))
    r(-4, -8, -1, -3, (248, 214, 186))
    r(1, -8, 4, -3, (248, 214, 186))

    # Hair back layer
    hair = (68, 28, 38) if outfit == "dress" else (30, 28, 36)
    hair_hi = (108, 46, 62) if outfit == "dress" else (58, 54, 68)
    if outfit == "uniform":
        # Side ponytail + pink hair tie
        r(-8, -30, 8, -17, hair)
        r(7, -28, 11, -18, hair)
        r(6, -28, 8, -26, (236, 98, 128))
    else:
        # Long flowing dark burgundy hair
        r(-9, -30, 9, -11, hair)

    # Outfit
    if outfit == "uniform":
        r(-6, -17, 6, -11, (242, 244, 248))
        r(-3, -17, 3, -13, (66, 98, 168))
        r(-6, -11, 6, -7, (58, 82, 142))  # pleated skirt
        r(-8, -16, -6, -10, (242, 244, 248))
        r(6, -16, 8, -10, (242, 244, 248))
    else:
        # Red evening dress with subtle sparkle
        r(-6, -17, 6, -7, (206, 46, 66))
        r(-7, -11, 7, -7, (186, 36, 56))
        r(-8, -15, -6, -9, (250, 216, 186))
        r(6, -15, 8, -9, (250, 216, 186))
        r(-3, -12, -2, -11, (255, 224, 180))
        r(2, -9, 3, -8, (255, 224, 180))

    # Face
    r(-7, -27, 7, -17, (252, 222, 198) if makeup else (250, 216, 186))
    # Bangs & hair clip
    r(-8, -31, 8, -25, hair)
    r(-4, -29, 2, -28, hair_hi)
    if outfit == "dress":
        r(5, -26, 7, -25, (248, 152, 178))  # pink clip

    # Eyes & optional makeup
    if blink:
        r(-5, -22, -2, -21, (26, 24, 30))
        r(2, -22, 5, -21, (26, 24, 30))
    else:
        if makeup:
            r(-6, -24, -2, -23, (236, 134, 164))  # eyeshadow
            r(2, -24, 6, -23, (236, 134, 164))
        r(-5, -23, -3, -20, (24, 22, 28))
        r(3, -23, 5, -20, (24, 22, 28))
        r(-5, -23, -4, -22, (255, 255, 255))
        r(3, -23, 4, -22, (255, 255, 255))
    # Blush & lips
    r(-6, -20, -4, -19, (246, 128, 148) if makeup else (240, 162, 168))
    r(4, -20, 6, -19, (246, 128, 148) if makeup else (240, 162, 168))
    r(-1, -19, 1, -18, (218, 44, 68) if makeup else (196, 114, 108))


# ---------------------------------------------------------------------------
# Bottom RPG Lyric Box (他 / 她 / 合 + Karaoke Pixel Wipe)
# ---------------------------------------------------------------------------

def draw_lyric_bar(
    img: Image.Image,
    speaker: str,
    lyric: str,
    progress: float,
) -> None:
    d = ImageDraw.Draw(img)
    sp_colors = {
        "他": ((236, 192, 76), (22, 18, 12)),
        "她": ((234, 124, 158), (24, 12, 18)),
        "合": ((166, 132, 236), (18, 14, 26)),
    }
    accent, tag_txt = sp_colors.get(speaker, ((236, 192, 76), (22, 18, 12)))

    # Semi-dark solid RPG dialogue box at bottom y=148..176
    d.rectangle([4, 148, LW - 5, 173], fill=(16, 15, 22), outline=(44, 42, 58))
    # Bottom progress underline bar
    d.rectangle([4, 174, LW - 5, 176], fill=(42, 40, 54))
    prog_x = 4 + int((LW - 9) * max(0.0, min(1.0, progress)))
    d.rectangle([4, 174, prog_x, 176], fill=accent)

    # Speaker square badge on left
    d.rectangle([8, 151, 28, 170], fill=accent)
    draw_px_text(img, (10, 152), speaker, color=tag_txt, size=16)

    # Karaoke progressive pixel wipe across lyric characters
    if not lyric:
        return
    # Fit nicely inside x=34..312
    fsize = 16 if len(lyric) <= 16 else 12
    y_txt = 152 if fsize == 16 else 155
    lit_chars = int(round(len(lyric) * max(0.0, min(1.0, progress * 1.08))))
    cur_x = 34
    for idx, ch in enumerate(lyric):
        col = (248, 245, 238) if idx < lit_chars else (108, 106, 124)
        # Accent color on last 2-4 climax chars when lit
        if idx < lit_chars and idx >= max(0, len(lyric) - 3) and progress > 0.72:
            col = accent
        cw = draw_px_text(img, (cur_x, y_txt), ch, color=col, size=fsize)
        cur_x += max(cw + 1, fsize // 2 + 2)
        if cur_x > LW - 16:
            break


# ---------------------------------------------------------------------------
# 7 Signature Pixel RPG Narrative Scene Renderers (320x180)
# ---------------------------------------------------------------------------

def _scene_classroom(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (194, 174, 140))
    d = ImageDraw.Draw(img)
    # Wall & wooden wainscoting
    d.rectangle([0, 0, LW, 108], fill=(208, 192, 162))
    d.rectangle([0, 108, LW, 148], fill=(168, 134, 92))
    d.line([(0, 108), (LW, 108)], fill=(122, 92, 58), width=2)

    # Green chalkboard with wood frame
    d.rectangle([28, 14, 292, 92], fill=(42, 74, 52), outline=(126, 86, 50), width=3)
    draw_px_text(img, (40, 26), sc.get("date_label", "2010年6月"), color=(224, 224, 210), size=12)
    draw_px_text(img, (40, 44), sc.get("duty_label", "值日: 她"), color=(216, 216, 200), size=12)
    draw_px_text(img, (218, 34), sc.get("chalk_right", "毕业倒计时"), color=(236, 210, 118), size=12)

    # Top scoreboard ("素颜队 0:0 化妆")
    sb = sc.get("scoreboard", "青春 0:0 长大")
    sw = measure_px_text(sb, 12) + 14
    sx = (LW - sw) // 2
    d.rectangle([sx, 6, sx + sw, 26], fill=(20, 20, 28), outline=(232, 196, 98), width=2)
    draw_px_text(img, (sx + 7, 9), sb, color=(238, 198, 92), size=12)

    # Pixel trash can + parabolic tossed paper ball animation
    d.rectangle([232, 114, 266, 146], fill=(126, 132, 142), outline=(74, 78, 88), width=2)
    for lx in (238, 246, 254, 260):
        d.line([(lx, 120), (lx, 142)], fill=(92, 98, 108), width=1)

    arc_p = (lt / 2.4) % 1.0
    bx = int(172 + arc_p * 76)
    by = int(106 - math.sin(arc_p * math.pi) * 46 + arc_p * 12)
    # Dotted trail
    for k in range(1, 5):
        ap = max(0.0, arc_p - k * 0.08)
        tx = int(172 + ap * 76)
        ty = int(106 - math.sin(ap * math.pi) * 46 + ap * 12)
        d.rectangle([tx, ty, tx + 1, ty + 1], fill=(236, 232, 220))
    d.rectangle([bx - 3, by - 3, bx + 3, by + 3], fill=(246, 238, 224), outline=(56, 48, 42))

    # School-uniform duo
    draw_pixel_girl(d, 78, 146, s=2, outfit="uniform", t=t, makeup=False)
    draw_pixel_boy(d, 142, 146, s=2, outfit="uniform", t=t, blush=True)
    return img


def _scene_split_rooms(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (24, 20, 34))
    d = ImageDraw.Draw(img)

    # Left half: Boy's warm dark bedroom studio
    d.rectangle([0, 0, 158, 148], fill=(32, 26, 44))
    d.rectangle([0, 118, 158, 148], fill=(82, 54, 42))  # wood floor
    # DAW audio monitor screen with animated equalizer bars
    d.rectangle([16, 46, 84, 86], fill=(16, 18, 26), outline=(104, 112, 132), width=2)
    for bi in range(10):
        bh = int(6 + 18 * (0.5 + 0.5 * math.sin(t * 7.0 + bi * 0.9)))
        col_b = (84, 212, 176) if bi % 2 == 0 else (236, 190, 72)
        d.rectangle([22 + bi * 6, 80 - bh, 26 + bi * 6, 80], fill=col_b)
    # Desk & guitar on wall
    d.rectangle([10, 88, 108, 96], fill=(124, 84, 52))
    d.ellipse([118, 44, 142, 72], fill=(196, 128, 56), outline=(88, 52, 24))
    d.rectangle([128, 20, 132, 46], fill=(112, 72, 38))
    d.ellipse([126, 54, 134, 62], fill=(42, 26, 18))
    draw_pixel_boy(d, 68, 144, s=2, outfit="hoodie", t=t)

    # Right half: Girl's warm vanity room
    d.rectangle([162, 0, LW, 148], fill=(46, 26, 46))
    d.rectangle([162, 118, LW, 148], fill=(64, 34, 54))
    # Glowing mirror
    d.rectangle([186, 24, 294, 114], fill=(246, 232, 212), outline=(228, 192, 92), width=3)
    for bx in range(192, 292, 18):
        bulb_c = (255, 248, 210) if int(t * 3 + bx) % 2 == 0 else (236, 206, 132)
        d.rectangle([bx, 25, bx + 4, 29], fill=bulb_c)
    draw_pixel_girl(d, 240, 144, s=2, outfit="dress", t=t, makeup=True)

    # Center split bar + synchronized clock stamps (23:47)
    d.rectangle([158, 0, 162, 148], fill=(12, 10, 16))
    clk = sc.get("clock", "23:47")
    d.rectangle([6, 6, 48, 20], fill=(18, 16, 26), outline=(236, 192, 76))
    draw_px_text(img, (10, 7), clk, color=(236, 192, 76), size=12)
    d.rectangle([272, 6, 314, 20], fill=(18, 16, 26), outline=(234, 124, 158))
    draw_px_text(img, (276, 7), clk, color=(234, 124, 158), size=12)
    return img


def _scene_life_graph(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (24, 20, 44))
    d = ImageDraw.Draw(img)

    # Subtle RPG coordinate grid
    for gx in range(0, LW, 16):
        d.line([(gx, 0), (gx, 148)], fill=(34, 30, 62))
    for gy in range(0, 148, 16):
        d.line([(0, gy), (LW, gy)], fill=(34, 30, 62))

    prog = min(1.0, lt / max(1.0, dur * 0.72))
    cur_yr = int(2010 + prog * 14)

    # Top-left year box + fast-forward x8 indicator
    d.rectangle([8, 8, 66, 26], fill=(18, 16, 32), outline=(146, 128, 196))
    draw_px_text(img, (18, 10), str(cur_yr), color=(238, 202, 86), size=16)
    draw_px_text(img, (74, 12), ">> x8", color=(232, 228, 240), size=12)

    # Polaroid photo of happy duo on left (2010)
    d.rectangle([34, 32, 82, 78], fill=(242, 236, 222))
    d.rectangle([38, 36, 78, 66], fill=(42, 34, 52))
    # Mini smiling pixel heads inside polaroid
    d.rectangle([42, 46, 56, 62], fill=(250, 216, 186))
    d.rectangle([41, 42, 57, 50], fill=(32, 30, 38))
    d.rectangle([58, 44, 73, 62], fill=(250, 216, 186))
    d.rectangle([57, 39, 74, 49], fill=(32, 30, 38))
    # Tiny pink pixel heart at shared start
    d.rectangle([56, 80, 62, 86], fill=(242, 92, 134))

    # Timeline axis at y=126
    d.line([(20, 126), (300, 126)], fill=(124, 114, 168), width=2)
    for idx, yr in enumerate(("2010", "2014", "2018", "2022", "2024")):
        tx = 28 + idx * 66
        d.line([(tx, 122), (tx, 130)], fill=(168, 158, 210))
        draw_px_text(img, (tx - 12, 132), yr, color=(188, 184, 212), size=12)

    # Diverging curves starting at x=36, splitting at x=92 ("分开")
    max_x = int(36 + prog * 224)
    # Shared segment x=36..92 at y=84
    d.line([(36, 84), (min(max_x, 92), 84)], fill=(238, 164, 188), width=3)

    if max_x > 92:
        draw_px_text(img, (104, 96), sc.get("split_word", "分开"), color=(156, 148, 196), size=16)
        pts_up = []
        pts_dn = []
        for x in range(92, max_x + 1, 4):
            u = (x - 92) / 168.0
            y_up = int(84 - u * 44 - math.sin(u * 14.0) * 2.5)
            y_dn = int(84 + u * 26)
            pts_up.append((x, y_up))
            pts_dn.append((x, y_dn))
        if len(pts_up) >= 2:
            d.line(pts_up, fill=(242, 126, 168), width=3)
            d.line(pts_dn, fill=(238, 194, 78), width=3)

        if prog > 0.55:
            draw_px_text(img, (166, 20), sc.get("top_label", "聚光灯 · 魅力99"), color=(244, 138, 174), size=12)
            draw_px_text(img, (166, 111), sc.get("bot_label", "原创 · 播放3"), color=(238, 196, 78), size=12)
            draw_pixel_girl(d, 284, 54, s=1, outfit="dress", t=t, makeup=True)
            draw_pixel_boy(d, 284, 122, s=1, outfit="hoodie", t=t)

    return img


def _scene_vanity_stats(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (46, 26, 46))
    d = ImageDraw.Draw(img)
    # Subtle pixel polka-dot wallpaper
    for py in range(8, 148, 16):
        for px in range(8, LW, 16):
            d.rectangle([px, py, px + 1, py + 1], fill=(66, 38, 66))

    prog = min(1.0, lt / max(1.0, dur * 0.78))
    items = sc.get("items", ["粉底", "眼影", "眼线", "口红", "腮红"])
    checked = int(prog * (len(items) + 0.5))

    # Big bulb-lit vanity mirror in center
    d.rectangle([98, 14, 218, 114], fill=(18, 14, 24), outline=(232, 194, 88), width=4)
    for bx in range(106, 216, 20):
        c = (255, 250, 218) if (bx + int(t * 4)) % 2 == 0 else (238, 208, 132)
        d.rectangle([bx, 13, bx + 5, 18], fill=c)
        d.rectangle([bx, 109, bx + 5, 114], fill=c)
    # Vanity desk
    d.rectangle([72, 114, 244, 124], fill=(224, 152, 176))
    d.rectangle([82, 124, 88, 148], fill=(182, 112, 136))
    d.rectangle([228, 124, 234, 148], fill=(182, 112, 136))
    # Lipstick prop on desk
    d.rectangle([86, 104, 92, 114], fill=(236, 194, 72))
    d.rectangle([87, 98, 91, 104], fill=(214, 44, 68))

    # Close-up pixel face inside mirror (progressively applies makeup!)
    draw_pixel_girl(d, 158, 148, s=3, outfit="dress", t=t, makeup=(checked >= 2))

    # Top-left: 魅力 (Charm) bar filling UP!
    d.rectangle([8, 8, 90, 24], fill=(24, 16, 28), outline=(232, 224, 236))
    draw_px_text(img, (11, 10), "魅力", color=(244, 238, 246), size=12)
    charm_w = int(46 * (0.20 + 0.80 * prog))
    d.rectangle([40, 12, 86, 20], fill=(48, 38, 56))
    d.rectangle([40, 12, 40 + charm_w, 20], fill=(226, 62, 106))

    # Bottom-left: 真心 (Sincerity) bar draining DOWN!
    d.rectangle([8, 122, 90, 138], fill=(24, 16, 28), outline=(232, 224, 236))
    draw_px_text(img, (11, 124), "真心", color=(244, 238, 246), size=12)
    heart_w = max(2, int(46 * (0.85 - 0.72 * prog)))
    d.rectangle([40, 126, 86, 134], fill=(48, 38, 56))
    d.rectangle([40, 126, 40 + heart_w, 134], fill=(82, 208, 162))

    # Right checklist slots lighting up sequentially with +99 popups
    swatches = [(238, 222, 198), (242, 152, 176), (34, 30, 42), (216, 38, 58), (244, 124, 148)]
    for i, item in enumerate(items[:5]):
        iy = 14 + i * 24
        active = i < checked
        draw_px_text(img, (228, iy + 3), item, color=(242, 154, 182) if active else (112, 74, 98), size=12)
        d.rectangle([260, iy, 280, iy + 18], fill=(26, 18, 32), outline=(236, 144, 174) if active else (92, 62, 84), width=2)
        if active:
            d.rectangle([264, iy + 4, 276, iy + 14], fill=swatches[i % len(swatches)])
            if i == checked - 1:
                draw_px_text(img, (286, iy + 3), "+99", color=(244, 212, 92), size=12)

    return img


def _scene_chat_window(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (234, 236, 240))
    d = ImageDraw.Draw(img)

    # Top retro phone status bar
    d.rectangle([0, 0, LW, 24], fill=(244, 244, 246))
    d.line([(0, 24), (LW, 24)], fill=(208, 210, 216))
    draw_px_text(img, (10, 6), "02:31", color=(52, 54, 62), size=12)
    draw_px_text(img, (152, 6), sc.get("chat_title", "她"), color=(34, 34, 42), size=12)

    # Chat messages appearing progressively
    msgs = sc.get("messages", [
        {"from": "her", "text": "听说你还在写歌？", "at": 0.4},
        {"from": "me", "text": "嗯", "at": 1.8},
        {"from": "her", "text": "挺好的", "at": 3.0},
    ])
    cy = 34
    for m in msgs:
        if lt < float(m.get("at", 0.0)):
            continue
        txt = m["text"]
        tw = measure_px_text(txt, 12) + 14
        if m["from"] == "her":
            # Avatar left + pink-white bubble
            d.rectangle([12, cy, 28, cy + 16], fill=(234, 124, 158))
            d.rectangle([34, cy, 34 + tw, cy + 18], fill=(252, 252, 254), outline=(218, 178, 194))
            draw_px_text(img, (40, cy + 3), txt, color=(42, 34, 44), size=12)
        else:
            # Avatar right + mint-green bubble + read receipt
            bx = LW - 34 - tw
            d.rectangle([LW - 28, cy, LW - 12, cy + 16], fill=(236, 192, 76))
            d.rectangle([bx, cy, LW - 34, cy + 18], fill=(158, 232, 168), outline=(122, 196, 134))
            draw_px_text(img, (bx + 7, cy + 3), txt, color=(28, 48, 32), size=12)
            draw_px_text(img, (bx - 28, cy + 4), "已读", color=(146, 150, 162), size=12)
        cy += 26

    # Bottom typing draft bar (types out draft then deletes it!)
    d.rectangle([0, 122, LW, 148], fill=(242, 242, 246))
    d.line([(0, 122), (LW, 122)], fill=(208, 210, 218))
    d.rectangle([12, 126, 258, 143], fill=(255, 255, 255), outline=(196, 200, 210))
    draft = sc.get("draft", "其实我一直很想你")
    p = max(0.0, (lt - 2.2) / max(1.5, dur - 2.6))
    if p < 0.65:
        n_ch = int(round((p / 0.65) * len(draft)))
    else:
        n_ch = max(0, int(round((1.0 - (p - 0.65) / 0.35) * len(draft))))
    shown = draft[:n_ch]
    tw_d = draw_px_text(img, (18, 129), shown, color=(44, 46, 54), size=12)
    if int(t * 2.5) % 2 == 0:
        d.line([(20 + tw_d, 128), (20 + tw_d, 140)], fill=(44, 46, 54))
    # Send button (grayed out because draft never sent)
    d.rectangle([266, 126, 308, 143], fill=(142, 214, 158) if n_ch > 0 else (206, 210, 218))
    draw_px_text(img, (274, 129), "发送", color=(255, 255, 255), size=12)
    return img


def _scene_rain_crosswalk(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (24, 22, 42))
    d = ImageDraw.Draw(img)

    # Framed cinematic pixel viewport (matches full_3.jpg!)
    d.rectangle([38, 16, 282, 122], fill=(26, 28, 52), outline=(88, 208, 168), width=3)
    # Wet street perspective trapezoid
    d.polygon([(41, 119), (120, 62), (200, 62), (279, 119)], fill=(42, 46, 68))
    # Distant dark skyline bars
    for bx in range(44, 276, 14):
        bh = 12 + ((bx * 17) % 26)
        d.rectangle([bx, 62 - bh, bx + 11, 62], fill=(32, 34, 62))

    # Yellow umbrella + boy standing in rain
    draw_pixel_boy(d, 160, 102, s=2, outfit="hoodie", t=t)
    # Pixel umbrella dome
    d.pieslice([134, 24, 186, 56], 180, 360, fill=(238, 198, 76), outline=(186, 142, 38))
    d.line([(171, 40), (171, 84)], fill=(196, 158, 62), width=2)

    # Animated pixel rain drops inside frame
    for i in range(28):
        rx = 44 + ((i * 37 + int(t * 24)) % 232)
        ry = 20 + ((i * 53 + int(t * 145)) % 96)
        d.line([(rx, ry), (rx - 1, ry + 5)], fill=(148, 178, 204))

    # Dotted eye-contact sightline extending down to girl silhouette in foreground
    d.pieslice([136, 122, 196, 166], 180, 360, fill=(72, 30, 44))
    n_dots = min(8, int(lt * 4.5))
    for k in range(n_dots):
        dx = 160 + k * 2
        dy = 104 + k * 5
        d.rectangle([dx, dy, dx + 2, dy + 2], fill=(246, 246, 250))

    if lt > 1.8:
        draw_px_text(img, (226, 128), sc.get("whisper", "对上了？"), color=(238, 236, 244), size=12)
    return img


def _scene_save_finale(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    # First 52% shows RPG "- 读取存档 -" menu; second 48% opens into starry twin portraits!
    if lt < dur * 0.54:
        img = Image.new("RGB", (LW, LH), (16, 16, 28))
        d = ImageDraw.Draw(img)
        draw_px_text(img, (118, 12), "- 读取存档 -", color=(196, 202, 224), size=12)

        slots = sc.get("saves", [
            ("SAVE 01  2010", "天台 · 夕阳"),
            ("SAVE 02  2012", "雨天 · 公交站"),
            ("SAVE 03  2014", "烟火 · 末班车"),
        ])
        sel = int(lt * 1.4) % len(slots)
        for i, (s_title, s_sub) in enumerate(slots):
            sy = 28 + i * 37
            is_sel = i == sel
            d.rectangle(
                [56, sy, 264, sy + 32],
                fill=(32, 34, 58) if is_sel else (22, 22, 38),
                outline=(238, 198, 86) if is_sel else (68, 72, 102),
                width=2 if is_sel else 1,
            )
            if is_sel:
                # Bouncing pixel cursor arrow
                ax = 42 + int(math.sin(t * 8.0) * 2)
                d.polygon([(ax, sy + 11), (ax + 8, sy + 16), (ax, sy + 21)], fill=(238, 198, 86))
            draw_px_text(img, (66, sy + 4), s_title, color=(238, 202, 92) if is_sel else (152, 158, 186), size=12)
            draw_px_text(img, (66, sy + 18), s_sub, color=(224, 226, 238) if is_sel else (112, 116, 142), size=12)
        return img

    # Starry night twin portraits + pixel fireworks finale
    img = Image.new("RGB", (LW, LH), (18, 20, 44))
    d = ImageDraw.Draw(img)
    # Twinkling stars
    for i in range(32):
        sx = (i * 47 + 13) % 312 + 4
        sy = (i * 29 + 7) % 136 + 4
        c = (248, 246, 220) if int(t * 4 + i) % 3 != 0 else (126, 134, 182)
        d.rectangle([sx, sy, sx + 1, sy + 1], fill=c)

    # Pixel firework burst rings
    for fx, fy, fcol, ph in ((62, 38, (242, 198, 86), 0.0), (258, 42, (238, 126, 168), 1.4), (160, 26, (108, 222, 188), 2.5)):
        fp = ((t * 0.75 + ph) % 1.0)
        rad = int(6 + fp * 24)
        for ang_i in range(12):
            ang = ang_i * (math.pi * 2.0 / 12.0)
            px = int(fx + math.cos(ang) * rad)
            py = int(fy + math.sin(ang) * rad)
            d.rectangle([px, py, px + 1, py + 1], fill=fcol)

    # Two warm glowing portrait medallions
    d.ellipse([64, 46, 142, 124], fill=(42, 36, 56), outline=(238, 196, 84), width=3)
    draw_pixel_boy(d, 103, 120, s=2, outfit="hoodie", t=t, blush=True)

    d.ellipse([178, 46, 256, 124], fill=(56, 32, 52), outline=(234, 124, 158), width=3)
    draw_pixel_girl(d, 217, 120, s=2, outfit="dress", t=t, makeup=False)

    # Tiny floating pixel heart between them
    hy = 82 + int(math.sin(t * 4.0) * 3)
    d.rectangle([156, hy, 164, hy + 6], fill=(242, 92, 134))
    d.rectangle([158, hy + 6, 162, hy + 8], fill=(242, 92, 134))
    return img


SCENE_MAP = {
    "classroom_2010": _scene_classroom,
    "split_rooms": _scene_split_rooms,
    "life_divergence_graph": _scene_life_graph,
    "vanity_stat_bars": _scene_vanity_stats,
    "chat_window": _scene_chat_window,
    "rain_crosswalk": _scene_rain_crosswalk,
    "save_slots_finale": _scene_save_finale,
}


def render_pixel_mv_frame(
    config: Dict[str, Any],
    frame_idx: int,
    fps: int = 24,
    scale: int = 4,
) -> np.ndarray:
    """Render one crisp pixel-art frame at (320*scale, 180*scale) RGB uint8."""
    t = frame_idx / float(fps)
    scenes = config["scenes"]

    # Locate active scene by start_s / end_s
    active = scenes[-1]
    for sc in scenes:
        if t < float(sc["end_s"]):
            active = sc
            break

    lt = max(0.0, t - float(active["start_s"]))
    dur = max(0.2, float(active["end_s"]) - float(active["start_s"]))
    prog = min(1.0, lt / dur)

    fn = SCENE_MAP.get(active.get("type", "classroom_2010"), _scene_classroom)
    img = fn(active, lt, dur, t)

    # Draw persistent bottom RPG lyric box
    draw_lyric_bar(img, active.get("speaker", "他"), active.get("lyric", ""), prog)

    # Subtle 1px retro CRT scanline dim every 2nd pixel? Keep crisp pure pixel art (4x NEAREST)!
    out = img.resize((LW * scale, LH * scale), Image.NEAREST)
    return np.asarray(out, dtype=np.uint8)
