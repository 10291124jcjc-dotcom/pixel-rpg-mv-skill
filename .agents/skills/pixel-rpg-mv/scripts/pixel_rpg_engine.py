"""
320x180 Integer-Scaled Director-Grade Pixel RPG MV Engine v2.0 (@许愿池已打烊 style).

Native 320x180 pixel-locked canvas -> 4x NEAREST upscale to 1280x720 @ 24fps.
Features expressive multi-state pixel characters (normal, happy, wink, cheer, laugh, shock, sad,
plus 5-stage live progressive makeup) and 15+ beat-synced retro-game visual gag templates:
  - vanity_stat_bars      : Live 5-stage makeup face in mirror, +10 / -20 floating popups, Charm UP vs Sincerity DOWN
  - selfie_reaction       : Diagonal split screen: winking selfie vs boy tapping heart (+1 flying heart + "嗯...很美")
  - disco_to_gameboy      : Spinning disco ball & laser floor -> comedy cut to green GameBoy "脑补中" faceplant ("啪")
  - transform_cut_redline : 3-stage outfit flash ("变身!") -> red yarn tangle ("纠结") snipped by scissors ("咔!")
  - radar_avoid           : City map HUD ("距离 4.0km · 隐身模式") showing two dots dodging each other
  - glass_door_glitch     : Twin glass-door double-take ("! !") -> RGB-split Glitch flashback to 2009 bare-faced ponytail
  - classroom_2010        : Chalkboard cosmetics crossed out (✕ ✕ ✕) -> trash-can dunk -> scoreboard 0:0 -> 2:0 ("进球!") + cheer
  - storm_street_scroll   : Lightning flash ("轰隆") -> horizontally scrolling street shops (奶茶/文具/书店/冰室) + mascara gag
  - memory_burial         : 4 Polaroids (喜/怒/哀/乐) folding into cardboard box labeled "昨天"
  - vhs_no_signal         : Camcorder PLAY 2009 meadow memory -> sudden TV static snow & blue screen "NO SIGNAL / 无法返回·从前"
  - plus classic split_rooms, life_divergence_graph, chat_window, rain_crosswalk, save_slots_finale.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH = 320, 180
RGB = Tuple[int, int, int]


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
_GLYPH_CACHE: Dict[Tuple[str, int], Image.Image] = {}


def px_font(size: int = 16) -> ImageFont.FreeTypeFont:
    if size not in _PX_FONTS:
        _PX_FONTS[size] = ImageFont.truetype(FONT_PATH, size)
    return _PX_FONTS[size]


def _render_bitmap_mask(text: str, size: int) -> Image.Image:
    key = (text, size)
    if key in _GLYPH_CACHE:
        return _GLYPH_CACHE[key]
    ft = px_font(size)
    tmp = Image.new("1", (max(32, len(text) * size + 24), size + 10), 0)
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    td.text((0, 1), text, font=ft, fill=1)
    bbox = tmp.getbbox()
    crop = tmp.crop((0, 0, (bbox[2] + 1) if bbox else 1, size + 6))
    if len(_GLYPH_CACHE) < 4096:
        _GLYPH_CACHE[key] = crop
    return crop


def draw_px_text(
    img: Image.Image,
    xy: Tuple[int, int],
    text: str,
    color: RGB = (248, 245, 238),
    size: int = 16,
    shadow: RGB | None = None,
) -> int:
    if not text:
        return 0
    crop = _render_bitmap_mask(text, size)
    x, y = int(xy[0]), int(xy[1])
    if shadow is not None:
        img.paste(Image.new("RGB", crop.size, shadow), (x + 1, y + 1), crop)
    img.paste(Image.new("RGB", crop.size, color), (x, y), crop)
    return crop.size[0] - 1


def measure_px_text(text: str, size: int = 16) -> int:
    if not text:
        return 0
    return _render_bitmap_mask(text, size).size[0] - 1


def draw_pixel_heart(d: ImageDraw.ImageDraw, cx: int, cy: int, s: int = 1, col: RGB = (242, 74, 118)) -> None:
    pts = [
        (-2, -2), (-1, -2), (1, -2), (2, -2),
        (-3, -1), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1), (3, -1),
        (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0),
        (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
        (-1, 2), (0, 2), (1, 2),
        (0, 3),
    ]
    for dx, dy in pts:
        d.rectangle([cx + dx * s, cy + dy * s, cx + (dx + 1) * s - 1, cy + (dy + 1) * s - 1], fill=col)


# ---------------------------------------------------------------------------
# Expressive Pixel Chibi Characters v2.0
# ---------------------------------------------------------------------------

def draw_pixel_boy(
    d: ImageDraw.ImageDraw,
    cx: int,
    by: int,
    s: int = 2,
    outfit: str = "hoodie",
    t: float = 0.0,
    expr: str = "normal",  # normal, happy, cheer, laugh, shock, phone
    blush: bool = False,
) -> None:
    bob = int(round(math.sin(t * 4.0) * 0.7)) * s
    if expr == "cheer":
        bob = -abs(int(round(math.sin(t * 10.0) * 2.0))) * s
    by = by + bob
    blink = ((t % 3.4) > 3.26) and expr in ("normal", "phone")

    def r(x0: int, y0: int, x1: int, y1: int, col: RGB) -> None:
        d.rectangle([cx + x0 * s, by + y0 * s, cx + x1 * s - 1, by + y1 * s - 1], fill=col)

    r(-6, -1, 6, 1, (16, 14, 24))
    r(-5, -3, -1, -1, (236, 236, 240))
    r(1, -3, 5, -1, (236, 236, 240))
    r(-5, -9, -1, -3, (54, 68, 96))
    r(1, -9, 5, -3, (54, 68, 96))

    if outfit == "uniform":
        r(-6, -17, 6, -9, (242, 244, 248))
        r(-3, -17, 3, -13, (66, 98, 168))
        r(-1, -17, 1, -14, (242, 244, 248))
        arm_c = (242, 244, 248)
    else:
        r(-6, -17, 6, -9, (226, 174, 52))
        r(-5, -12, 5, -9, (202, 148, 36))
        r(-6, -18, -3, -15, (84, 212, 176))
        r(3, -18, 6, -15, (84, 212, 176))
        r(-3, -17, 3, -16, (52, 152, 128))
        arm_c = (216, 162, 44)

    # Arms based on expression
    if expr == "cheer":
        r(-9, -24, -6, -14, arm_c)
        r(6, -24, 9, -14, arm_c)
        r(-9, -26, -6, -24, (250, 216, 186))
        r(6, -26, 9, -24, (250, 216, 186))
    elif expr == "phone":
        r(-8, -16, -6, -11, arm_c)
        r(6, -16, 8, -11, arm_c)
        r(-4, -14, 4, -9, (242, 244, 250))  # glowing smartphone in hands
        r(-3, -13, 3, -10, (124, 198, 242))
        r(-6, -13, -4, -10, (250, 216, 186))
        r(4, -13, 6, -10, (250, 216, 186))
    else:
        r(-8, -16, -6, -10, arm_c)
        r(6, -16, 8, -10, arm_c)
        r(-8, -10, -6, -8, (250, 216, 186))
        r(6, -10, 8, -8, (250, 216, 186))

    # Head + spiky hair
    r(-7, -28, 7, -17, (250, 216, 186))
    r(-8, -31, 8, -24, (30, 28, 36))
    r(-6, -33, -2, -31, (30, 28, 36))
    r(-1, -34, 3, -31, (30, 28, 36))
    r(4, -32, 7, -30, (30, 28, 36))
    r(-8, -26, -6, -21, (30, 28, 36))
    r(6, -26, 8, -21, (30, 28, 36))
    r(-4, -29, 2, -28, (60, 58, 76))

    # Eyes by expression
    if expr in ("happy", "cheer", "laugh"):
        # Cute curved ^ ^ laughing eyes!
        r(-5, -22, -4, -21, (24, 22, 28))
        r(-4, -23, -3, -22, (24, 22, 28))
        r(-3, -22, -2, -21, (24, 22, 28))
        r(2, -22, 3, -21, (24, 22, 28))
        r(3, -23, 4, -22, (24, 22, 28))
        r(4, -22, 5, -21, (24, 22, 28))
    elif blink:
        r(-5, -22, -2, -21, (26, 24, 30))
        r(2, -22, 5, -21, (26, 24, 30))
    else:
        r(-5, -23, -3, -20, (24, 22, 28))
        r(3, -23, 5, -20, (24, 22, 28))
        r(-5, -23, -4, -22, (255, 255, 255))
        r(3, -23, 4, -22, (255, 255, 255))

    if blush or expr in ("happy", "cheer", "laugh"):
        r(-6, -20, -4, -19, (244, 146, 158))
        r(4, -20, 6, -19, (244, 146, 158))

    if expr in ("cheer", "laugh"):
        r(-2, -19, 2, -17, (214, 92, 92))
    elif expr == "shock":
        r(-1, -19, 1, -17, (196, 86, 82))
        # Yellow exclamation mark above head!
        r(-1, -41, 1, -37, (248, 212, 68))
        r(-1, -36, 1, -35, (248, 212, 68))
    else:
        r(-1, -19, 1, -18, (186, 108, 96))


def draw_pixel_girl(
    d: ImageDraw.ImageDraw,
    cx: int,
    by: int,
    s: int = 2,
    outfit: str = "dress",  # uniform, casual, dress
    t: float = 0.0,
    makeup: bool = False,
    makeup_level: int | None = None,  # 0..5 live progressive makeup!
    expr: str = "normal",  # normal, happy, wink, cheer, laugh, shock, cry
) -> None:
    ml = (5 if makeup else 0) if makeup_level is None else makeup_level
    bob = int(round(math.sin(t * 4.0 + 1.1) * 0.7)) * s
    if expr == "cheer":
        bob = -abs(int(round(math.sin(t * 10.0 + 0.4) * 2.0))) * s
    by = by + bob
    blink = ((t + 1.4) % 3.6) > 3.46 and expr == "normal"

    def r(x0: int, y0: int, x1: int, y1: int, col: RGB) -> None:
        d.rectangle([cx + x0 * s, by + y0 * s, cx + x1 * s - 1, by + y1 * s - 1], fill=col)

    r(-6, -1, 6, 1, (16, 14, 24))
    shoe_c = (38, 30, 38) if outfit == "dress" else (238, 238, 242)
    r(-4, -3, -1, -1, shoe_c)
    r(1, -3, 4, -1, shoe_c)
    r(-4, -8, -1, -3, (248, 214, 186))
    r(1, -8, 4, -3, (248, 214, 186))

    hair = (68, 28, 38) if outfit == "dress" else (30, 28, 36)
    hair_hi = (114, 48, 66) if outfit == "dress" else (60, 56, 72)
    if outfit == "uniform":
        r(-8, -30, 8, -17, hair)
        r(7, -28, 11, -18, hair)
        r(6, -28, 8, -26, (236, 98, 128))
    else:
        r(-9, -30, 9, -11, hair)

    if outfit == "uniform":
        r(-6, -17, 6, -11, (242, 244, 248))
        r(-3, -17, 3, -13, (66, 98, 168))
        r(-6, -11, 6, -7, (58, 82, 142))
        arm_c = (242, 244, 248)
    elif outfit == "casual":
        r(-6, -17, 6, -9, (242, 224, 198))
        r(-6, -9, 6, -6, (44, 52, 74))
        arm_c = (242, 224, 198)
    else:
        r(-6, -17, 6, -7, (206, 46, 66))
        r(-7, -11, 7, -7, (186, 36, 56))
        r(-3, -12, -2, -11, (255, 228, 184))
        r(2, -9, 3, -8, (255, 228, 184))
        arm_c = (250, 216, 186)

    if expr == "cheer":
        r(-9, -24, -6, -14, arm_c)
        r(6, -24, 9, -14, arm_c)
        r(-9, -26, -6, -24, (250, 216, 186))
        r(6, -26, 9, -24, (250, 216, 186))
    else:
        r(-8, -15, -6, -9, arm_c)
        r(6, -15, 8, -9, arm_c)

    # Face (level 1+ brightens skin with foundation)
    skin = (255, 232, 214) if ml >= 1 else (250, 216, 186)
    r(-7, -27, 7, -17, skin)
    r(-8, -31, 8, -25, hair)
    r(-4, -29, 2, -28, hair_hi)
    if outfit == "dress":
        r(5, -26, 7, -25, (248, 152, 178))

    # Eyes + live makeup layers
    if expr in ("happy", "cheer", "laugh"):
        r(-5, -22, -4, -21, (24, 22, 28))
        r(-4, -23, -3, -22, (24, 22, 28))
        r(-3, -22, -2, -21, (24, 22, 28))
        r(2, -22, 3, -21, (24, 22, 28))
        r(3, -23, 4, -22, (24, 22, 28))
        r(4, -22, 5, -21, (24, 22, 28))
    elif expr == "wink":
        # Left eye winking, right eye sparkling open!
        r(-5, -22, -2, -21, (24, 22, 28))
        if ml >= 2:
            r(2, -24, 6, -23, (240, 134, 168))
        r(3, -23, 5, -20, (24, 22, 28))
        r(3, -23, 4, -22, (255, 255, 255))
    elif blink:
        r(-5, -22, -2, -21, (26, 24, 30))
        r(2, -22, 5, -21, (26, 24, 30))
    else:
        if ml >= 2:  # eyeshadow
            r(-6, -24, -2, -23, (240, 134, 168))
            r(2, -24, 6, -23, (240, 134, 168))
        if ml >= 3:  # eyeliner wings
            r(-6, -23, -5, -22, (20, 18, 26))
            r(5, -23, 6, -22, (20, 18, 26))
        r(-5, -23, -3, -20, (24, 22, 28))
        r(3, -23, 5, -20, (24, 22, 28))
        r(-5, -23, -4, -22, (255, 255, 255))
        r(3, -23, 4, -22, (255, 255, 255))

    if expr == "cry":
        # Running black mascara tears (for rain bystander gag!)
        r(-5, -20, -3, -16, (34, 30, 42))
        r(3, -20, 5, -16, (34, 30, 42))

    # Blush (level 5)
    blush_c = (248, 114, 146) if ml >= 5 else (242, 166, 174)
    if ml >= 5 or expr in ("happy", "cheer", "laugh", "wink"):
        r(-6, -20, -4, -19, blush_c)
        r(4, -20, 6, -19, blush_c)

    # Lips (level 4 = crimson lipstick!)
    lip_c = (224, 36, 66) if ml >= 4 else (196, 114, 108)
    if expr in ("cheer", "laugh"):
        r(-2, -19, 2, -17, lip_c)
    elif expr == "shock":
        r(-1, -19, 1, -17, lip_c)
        r(-1, -41, 1, -37, (248, 212, 68))
        r(-1, -36, 1, -35, (248, 212, 68))
    else:
        r(-1, -19, 1, -18, lip_c)


# ---------------------------------------------------------------------------
# Bottom RPG Lyric Box (Typewriter + Karaoke Pixel Highlight)
# ---------------------------------------------------------------------------

def draw_lyric_bar(img: Image.Image, speaker: str, lyric: str, progress: float) -> None:
    d = ImageDraw.Draw(img)
    sp_colors = {
        "他": ((236, 192, 76), (22, 18, 12)),
        "她": ((234, 124, 158), (24, 12, 18)),
        "合": ((166, 132, 236), (18, 14, 26)),
    }
    accent, tag_txt = sp_colors.get(speaker, ((236, 192, 76), (22, 18, 12)))

    d.rectangle([4, 148, LW - 5, 173], fill=(16, 15, 22), outline=(48, 46, 66))
    d.rectangle([4, 174, LW - 5, 176], fill=(42, 40, 54))
    prog_x = 4 + int((LW - 9) * max(0.0, min(1.0, progress)))
    d.rectangle([4, 174, prog_x, 176], fill=accent)

    d.rectangle([8, 151, 28, 170], fill=accent)
    draw_px_text(img, (10, 152), speaker, color=tag_txt, size=16)

    if not lyric:
        return
    fsize = 16 if len(lyric) <= 16 else 12
    y_txt = 152 if fsize == 16 else 155
    # Typewriter pop-in over first 55% + bright karaoke highlight across 100%
    typed_n = max(1, int(round(len(lyric) * min(1.0, progress * 2.1 + 0.12))))
    lit_n = int(round(len(lyric) * min(1.0, progress * 1.12)))
    cur_x = 34
    for idx, ch in enumerate(lyric[:typed_n]):
        col = (248, 245, 238) if idx < lit_n else (136, 134, 152)
        if idx < lit_n and idx >= max(0, len(lyric) - 3) and progress > 0.72:
            col = accent
        cw = draw_px_text(img, (cur_x, y_txt), ch, color=col, size=fsize)
        cur_x += max(cw + 1, fsize // 2 + 2)
        if cur_x > LW - 16:
            break
    if typed_n < len(lyric) and cur_x < LW - 14:
        draw_px_text(img, (cur_x, y_txt), "_", color=accent, size=fsize)


# ---------------------------------------------------------------------------
# v2.0 Director-Grade Dynamic Scene Templates
# ---------------------------------------------------------------------------

def _scene_vanity_stats(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (46, 26, 46))
    d = ImageDraw.Draw(img)
    for py in range(8, 148, 16):
        for px in range(8, LW, 16):
            d.rectangle([px, py, px + 1, py + 1], fill=(66, 38, 66))

    prog = min(1.0, lt / max(0.8, dur * 0.82))
    items = sc.get("items", ["粉底", "眼影", "眼线", "口红", "腮红"])
    checked = min(len(items), int(prog * (len(items) + 0.8)))

    # Mirror + bulbs
    d.rectangle([98, 12, 218, 114], fill=(22, 16, 30), outline=(234, 196, 88), width=4)
    for bx in range(106, 216, 20):
        c = (255, 250, 218) if (bx + int(t * 6)) % 2 == 0 else (238, 208, 132)
        d.rectangle([bx, 11, bx + 5, 16], fill=c)
        d.rectangle([bx, 109, bx + 5, 114], fill=c)
    d.rectangle([72, 114, 244, 124], fill=(224, 152, 176))
    d.rectangle([82, 124, 88, 148], fill=(182, 112, 136))
    d.rectangle([228, 124, 234, 148], fill=(182, 112, 136))
    d.rectangle([86, 104, 92, 114], fill=(236, 194, 72))
    d.rectangle([87, 98, 91, 104], fill=(214, 44, 68))

    # LIVE 5-stage progressive makeup face inside mirror!
    draw_pixel_girl(d, 158, 152, s=3, outfit="dress", t=t, makeup_level=checked, expr=("wink" if checked >= 5 else "normal"))

    # Top-left: 魅力 rising + bottom-left: 真心 draining with -20 popup!
    d.rectangle([8, 8, 90, 24], fill=(24, 16, 28), outline=(232, 224, 236))
    draw_px_text(img, (11, 10), "魅力", color=(244, 238, 246), size=12)
    charm_w = int(46 * (0.18 + 0.82 * prog))
    d.rectangle([40, 12, 86, 20], fill=(48, 38, 56))
    d.rectangle([40, 12, 40 + charm_w, 20], fill=(228, 62, 108))

    d.rectangle([8, 122, 90, 138], fill=(24, 16, 28), outline=(232, 224, 236))
    draw_px_text(img, (11, 124), "真心", color=(244, 238, 246), size=12)
    heart_w = max(2, int(46 * (0.88 - 0.74 * prog)))
    d.rectangle([40, 126, 86, 134], fill=(48, 38, 56))
    d.rectangle([40, 126, 40 + heart_w, 134], fill=(82, 208, 162))
    if checked > 0:
        pop_y = 108 - int((lt * 18) % 10)
        draw_px_text(img, (48, pop_y), "-20", color=(238, 86, 98), size=12)

    swatches = [(242, 226, 204), (242, 152, 176), (34, 30, 42), (222, 38, 62), (246, 124, 152)]
    for i, item in enumerate(items[:5]):
        iy = 14 + i * 24
        active = i < checked
        draw_px_text(img, (226, iy + 3), item, color=(244, 158, 186) if active else (112, 74, 98), size=12)
        d.rectangle([258, iy, 278, iy + 18], fill=(26, 18, 32), outline=(238, 148, 178) if active else (92, 62, 84), width=2)
        if active:
            d.rectangle([262, iy + 4, 274, iy + 14], fill=swatches[i % len(swatches)])
            if i == checked - 1:
                rise = int((lt * 16) % 6)
                draw_px_text(img, (284, iy + 3 - rise), "+10", color=(248, 214, 88), size=12)
    return img


def _scene_selfie_reaction(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """Diagonal split screen: Her winking selfie (left) vs His phone like + speech bubble (right)."""
    img = Image.new("RGB", (LW, LH), (30, 36, 62))
    d = ImageDraw.Draw(img)
    # Pink left diagonal half
    d.polygon([(0, 0), (176, 0), (144, 148), (0, 148)], fill=(214, 126, 162))
    # Crisp white diagonal slash divider
    d.line([(176, 0), (144, 148)], fill=(246, 242, 248), width=3)

    draw_px_text(img, (10, 8), "她的自拍", color=(255, 242, 248), size=12, shadow=(138, 56, 92))
    draw_px_text(img, (258, 8), "他的反应", color=(188, 206, 236), size=12, shadow=(16, 20, 36))

    # Left: big winking girl selfie
    draw_pixel_girl(d, 78, 146, s=3, outfit="dress", t=t, makeup_level=5, expr="wink")
    # Sparkles around her selfie
    for sx, sy, ph in ((26, 46, 0), (128, 36, 1), (34, 96, 2)):
        if int(t * 5 + ph) % 2 == 0:
            d.rectangle([sx - 3, sy, sx + 3, sy], fill=(255, 248, 224))
            d.rectangle([sx, sy - 3, sx, sy + 3], fill=(255, 248, 224))

    # Right: boy holding phone reacting
    draw_pixel_boy(d, 236, 146, s=3, outfit="hoodie", t=t, expr="phone", blush=True)

    # Animated red heart +1 flying from right to left across the split!
    p = min(1.0, lt / max(0.8, dur * 0.6))
    hx = int(218 - p * 82)
    hy = int(88 - math.sin(p * math.pi) * 28 - p * 34)
    if p > 0.15:
        draw_pixel_heart(d, hx, hy, s=2, col=(244, 72, 114))
        if p > 0.72:
            draw_px_text(img, (hx + 10, hy - 8), "+1", color=(255, 248, 230), size=12)

    # Speech bubble "嗯...很美" popping up on his side
    if lt > dur * 0.42:
        txt = sc.get("reply_bubble", "嗯...很美")
        bw = measure_px_text(txt, 12) + 14
        bx = 166
        by = 92
        d.rectangle([bx, by, bx + bw, by + 20], fill=(252, 250, 246), outline=(42, 48, 72), width=2)
        draw_px_text(img, (bx + 7, by + 4), txt, color=(34, 38, 56), size=12)
    return img


def _scene_disco_to_gameboy(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """First half: neon disco club; Second half: comedy green GameBoy '脑补中' faceplant!"""
    if lt < dur * 0.48:
        img = Image.new("RGB", (LW, LH), (18, 12, 32))
        d = ImageDraw.Draw(img)
        # Rotating neon laser beams from disco ball at (160, 22)
        for i, col in enumerate(((162, 42, 118), (42, 148, 186), (206, 162, 46), (118, 52, 186))):
            ang = math.sin(t * 2.8 + i * 1.4) * 1.15
            ex = int(160 + math.sin(ang) * 180)
            d.line([(160, 22), (ex, 148)], fill=col, width=4)
        # Disco ball
        d.ellipse([148, 10, 172, 34], fill=(224, 228, 240), outline=(146, 152, 178))
        draw_px_text(img, (118, 38), "DANCE FLOOR", color=(244, 104, 162), size=12)

        # Dancing crowd silhouettes bobbing on left & right
        for px in (24, 54, 84, 236, 266, 296):
            by_c = 148 + int(math.sin(t * 9.0 + px) * 4)
            d.rectangle([px - 10, by_c - 34, px + 10, 148], fill=(28, 22, 52))
            d.ellipse([px - 8, by_c - 48, px + 8, by_c - 32], fill=(28, 22, 52))

        # Colorful disco tiles on floor
        for tx in range(0, LW, 20):
            tc = ((232, 64, 134), (62, 198, 222), (242, 198, 68))[(tx // 20 + int(t * 5)) % 3]
            d.rectangle([tx + 2, 134, tx + 18, 146], fill=tc)

        # Girl swaying & dancing joyfully in spotlight!
        sway_x = int(math.sin(t * 6.5) * 14)
        draw_pixel_girl(d, 160 + sway_x, 142, s=3, outfit="dress", t=t, makeup_level=5, expr="cheer")
        return img

    # COMEDY CUT: Boy imagining on left + Green GameBoy LCD on right showing faceplant!
    lt2 = lt - dur * 0.48
    dur2 = max(0.5, dur * 0.52)
    p2 = min(1.0, lt2 / dur2)

    img = Image.new("RGB", (LW, LH), (24, 22, 36))
    d = ImageDraw.Draw(img)
    draw_pixel_boy(d, 56, 144, s=2, outfit="hoodie", t=t, expr="normal")
    # Thought bubble dots
    d.rectangle([82, 86, 86, 90], fill=(166, 212, 88))
    d.rectangle([92, 78, 98, 84], fill=(166, 212, 88))

    # Classic Olive-Green GameBoy LCD Box!
    d.rectangle([104, 12, 304, 136], fill=(154, 188, 18), outline=(232, 236, 220), width=3)
    draw_px_text(img, (112, 18), "脑补中", color=(18, 56, 18), size=12)
    # Mini progress bar inside LCD
    d.rectangle([156, 22, 214, 28], fill=(104, 142, 18), outline=(18, 56, 18))
    d.rectangle([158, 24, 158 + int(54 * p2), 26], fill=(18, 56, 18))

    # Green monochrome pixel dancer -> WOBBLES -> FACEPLANTS ("啪")!
    gx, gy = 204, 118
    if p2 < 0.52:
        tilt = int(math.sin(lt2 * 16.0) * 12)
        d.rectangle([gx - 18 + tilt, gy - 54, gx + 18 + tilt, gy - 12], fill=(22, 62, 22))
        d.rectangle([gx - 12 + tilt, gy - 46, gx + 12 + tilt, gy - 26], fill=(138, 174, 20))
        d.rectangle([gx - 8 + tilt, gy - 38, gx - 4 + tilt, gy - 34], fill=(18, 56, 18))
        d.rectangle([gx + 4 + tilt, gy - 38, gx + 8 + tilt, gy - 34], fill=(18, 56, 18))
        d.rectangle([gx - 10 + tilt, gy - 12, gx - 2 + tilt, gy], fill=(22, 62, 22))
        d.rectangle([gx + 2 + tilt, gy - 12, gx + 10 + tilt, gy], fill=(22, 62, 22))
    else:
        # Flat on the floor faceplant!
        d.rectangle([gx - 42, gy - 18, gx + 28, gy], fill=(22, 62, 22))
        d.rectangle([gx - 34, gy - 14, gx - 12, gy - 4], fill=(138, 174, 20))
        d.rectangle([gx - 28, gy - 10, gx - 24, gy - 8], fill=(18, 56, 18))
        # Dizzy stars & "啪" SFX text!
        draw_px_text(img, (268, 44), "啪", color=(18, 56, 18), size=16)
        for sx in (gx - 46, gx - 34, gx - 22):
            sy = gy - 26 + int(math.sin(t * 14 + sx) * 3)
            d.rectangle([sx, sy, sx + 3, sy + 3], fill=(18, 56, 18))
    return img


def _scene_transform_cut_redline(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """First half: 3-stage outfit flash '变身!'; Second half: white stage red-yarn '纠结' snipped '咔!'."""
    if lt < dur * 0.48:
        p = lt / max(0.3, dur * 0.48)
        bg_c = (242, 232, 238) if p < 0.35 else ((236, 174, 198) if p < 0.70 else (218, 118, 158))
        img = Image.new("RGB", (LW, LH), bg_c)
        d = ImageDraw.Draw(img)
        outfit = "uniform" if p < 0.35 else ("casual" if p < 0.70 else "dress")
        ml = 0 if p < 0.35 else (2 if p < 0.70 else 5)
        draw_pixel_girl(d, 160, 142, s=3, outfit=outfit, t=t, makeup_level=ml, expr=("cheer" if p > 0.70 else "happy"))
        # Magic sparkle bursts
        for i in range(10):
            ang = i * 0.628 + t * 3.0
            rad = 42 + int(math.sin(t * 8 + i) * 8)
            sx = int(160 + math.cos(ang) * rad)
            sy = int(84 + math.sin(ang) * rad * 0.65)
            d.rectangle([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 250, 232))
        if p > 0.62:
            draw_px_text(img, (136, 16), "变身!", color=(255, 248, 224), size=16, shadow=(152, 34, 72))
        return img

    # Second half: Crisp off-white stage, tangled red yarn "纠结" -> SNIP "咔!" -> "何必纠结"
    lt2 = lt - dur * 0.48
    p2 = min(1.0, lt2 / max(0.5, dur * 0.52))
    img = Image.new("RGB", (LW, LH), (242, 238, 226))
    d = ImageDraw.Draw(img)

    draw_pixel_girl(d, 46, 140, s=2, outfit="dress", t=t, makeup_level=5, expr="normal")
    draw_pixel_boy(d, 274, 140, s=2, outfit="hoodie", t=t, expr="normal")

    if p2 < 0.48:
        # Tangled chaotic red yarn knot between them!
        d.line([(66, 98), (138, 72), (182, 72), (254, 98)], fill=(214, 48, 56), width=2)
        for k in range(14):
            x0 = 136 + ((k * 19) % 48)
            y0 = 50 + ((k * 23) % 42)
            x1 = 136 + (((k + 5) * 29) % 48)
            y1 = 50 + (((k + 3) * 17) % 42)
            d.line([(x0, y0), (x1, y1)], fill=(214, 48, 56), width=1)
        draw_px_text(img, (146, 108), "纠结", color=(204, 46, 54), size=12)
    elif p2 < 0.72:
        # SNIP! Scissors cut + giant "咔!"
        draw_px_text(img, (148, 34), "咔!", color=(28, 24, 30), size=16)
        # Pixel scissors icon
        d.ellipse([150, 62, 162, 74], fill=(212, 42, 52), outline=(42, 36, 44))
        d.ellipse([162, 62, 174, 74], fill=(212, 42, 52), outline=(42, 36, 44))
        d.line([(156, 74), (168, 92)], fill=(96, 102, 114), width=3)
        d.line([(168, 74), (156, 92)], fill=(96, 102, 114), width=3)
        # Snapped ends recoiling away
        d.line([(66, 98), (118, 108)], fill=(214, 48, 56), width=2)
        d.line([(202, 108), (254, 98)], fill=(214, 48, 56), width=2)
    else:
        # Clean calm space + dropped ends + "何必纠结"
        d.line([(66, 98), (88, 128)], fill=(196, 146, 146), width=1)
        d.line([(232, 128), (254, 98)], fill=(196, 146, 146), width=1)
        draw_px_text(img, (134, 102), "何必纠结", color=(112, 108, 118), size=12)
    return img


def _scene_radar_avoid(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """City map HUD: '距离 4.0km / 隐身模式' with boy & girl dots dodging each other."""
    img = Image.new("RGB", (LW, LH), (236, 234, 224))
    d = ImageDraw.Draw(img)
    # Street grid & parks
    for gx in range(28, LW, 48):
        d.rectangle([gx, 0, gx + 10, 148], fill=(252, 250, 246))
    for gy in range(24, 148, 42):
        d.rectangle([0, gy, LW, gy + 10], fill=(252, 250, 246))
    d.rectangle([224, 78, 272, 112], fill=(178, 222, 168))
    draw_px_text(img, (236, 88), "公园", color=(68, 114, 62), size=12)

    p = min(1.0, lt / max(0.5, dur))
    dist_km = 3.2 + p * 1.8
    # Top-left HUD
    d.rectangle([8, 8, 92, 34], fill=(24, 26, 36), outline=(126, 134, 156))
    draw_px_text(img, (12, 10), f"距离 {dist_km:.1f}km", color=(242, 238, 226), size=12)
    draw_px_text(img, (12, 22), "隐身模式 ●", color=(102, 222, 178), size=12)

    # Boy & Girl map pins moving away from each other!
    bx = int(172 + p * 54)
    by = 68
    gx = int(138 - p * 56)
    gy = 104
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(238, 194, 76), outline=(42, 38, 48), width=2)
    draw_px_text(img, (bx - 6, by - 7), "他", color=(24, 20, 16), size=12)
    d.ellipse([gx - 12, gy - 12, gx + 12, gy + 12], fill=(236, 122, 158), outline=(42, 38, 48), width=2)
    draw_px_text(img, (gx - 6, gy - 7), "她", color=(24, 14, 18), size=12)
    return img


def _scene_glass_door_glitch(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """First half: Glass door double-take ('! !'); Second half: RGB Glitch flashback to 2009 bare-faced ponytail!"""
    if lt < dur * 0.52:
        img = Image.new("RGB", (LW, LH), (36, 34, 52))
        d = ImageDraw.Draw(img)
        # Subway / cafe glass door frame splitting left (her) and right (him)
        d.rectangle([18, 12, 154, 146], fill=(48, 46, 72), outline=(126, 136, 168), width=3)
        d.rectangle([166, 12, 302, 146], fill=(38, 40, 62), outline=(126, 136, 168), width=3)
        # Glass reflections
        d.line([(36, 20), (24, 58)], fill=(122, 134, 168), width=2)
        d.line([(186, 20), (174, 58)], fill=(122, 134, 168), width=2)
        # Door handles
        d.rectangle([144, 72, 149, 98], fill=(82, 208, 174))
        d.rectangle([171, 72, 176, 98], fill=(82, 208, 174))

        shock = lt > dur * 0.16
        draw_pixel_girl(d, 86, 146, s=3, outfit="dress", t=t, makeup_level=5, expr=("shock" if shock else "normal"))
        draw_pixel_boy(d, 234, 146, s=3, outfit="hoodie", t=t, expr=("shock" if shock else "normal"))
        return img

    # GLITCH FLASHBACK: Close-up glamorous face glitching into 2009 bare-faced ponytail!
    lt2 = lt - dur * 0.52
    p2 = min(1.0, lt2 / max(0.4, dur * 0.48))
    is_2009 = p2 > 0.52 or (0.34 < p2 < 0.44)
    img = Image.new("RGB", (LW, LH), (28, 30, 52) if not is_2009 else (46, 56, 82))
    d = ImageDraw.Draw(img)

    draw_pixel_girl(
        d,
        160,
        166,
        s=4,
        outfit=("uniform" if is_2009 else "dress"),
        t=t,
        makeup_level=(0 if is_2009 else 5),
        expr=("happy" if is_2009 else "normal"),
    )

    # Horizontal RGB pixel-glitch slice shifts during transition!
    if 0.25 < p2 < 0.72:
        arr = np.asarray(img).copy()
        rng = np.random.default_rng(int(t * 24) + 7)
        for _ in range(9):
            y0 = int(rng.integers(14, 138))
            bh = int(rng.integers(3, 12))
            sh = int(rng.integers(-18, 19))
            arr[y0 : y0 + bh] = np.roll(arr[y0 : y0 + bh], sh, axis=1)
            # Magenta/cyan RGB channel tear
            arr[y0 : y0 + bh, :, 0] = np.roll(arr[y0 : y0 + bh, :, 0], 4, axis=1)
            arr[y0 : y0 + bh, :, 2] = np.roll(arr[y0 : y0 + bh, :, 2], -4, axis=1)
        img = Image.fromarray(arr)
    if is_2009:
        draw_px_text(img, (238, 12), "素颜 100%", color=(142, 236, 198), size=12)
        draw_px_text(img, (14, 12), "REC ●", color=(238, 86, 86), size=12)
    return img


def _scene_classroom(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """Two-beat classroom gag: Cross out 3 cosmetics (✕✕✕) -> dunk into trash -> scoreboard 2:0 '进球!' + cheer!"""
    img = Image.new("RGB", (LW, LH), (194, 174, 140))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, LW, 108], fill=(208, 192, 162))
    d.rectangle([0, 108, LW, 148], fill=(168, 134, 92))
    d.line([(0, 108), (LW, 108)], fill=(122, 92, 58), width=2)

    d.rectangle([24, 14, 296, 92], fill=(42, 74, 52), outline=(126, 86, 50), width=3)
    draw_px_text(img, (34, 24), sc.get("date_label", "2009年6月"), color=(224, 224, 210), size=12)
    draw_px_text(img, (34, 42), sc.get("duty_label", "值日: 她"), color=(216, 216, 200), size=12)
    draw_px_text(img, (226, 34), sc.get("chalk_right", "中考加油"), color=(236, 210, 118), size=12)

    mode = sc.get("submode", "dunk")  # crossout, dunk
    p = min(1.0, lt / max(0.5, dur))

    if mode == "crossout":
        # 3 cosmetics on desk crossed out sequentially with bold red ✕
        draw_pixel_girl(d, 160, 124, s=2, outfit="uniform", t=t, makeup=False, expr="normal")
        d.rectangle([24, 118, 296, 148], fill=(176, 142, 98), outline=(118, 88, 52))
        cos = [("眼线笔", 84), ("假睫毛", 160), ("粉底液", 236)]
        crossed = int(p * 3.8)
        for idx, (cname, cx) in enumerate(cos):
            d.rectangle([cx - 6, 102, cx + 6, 118], fill=(48, 44, 58) if idx == 0 else (238, 224, 202), outline=(34, 28, 32))
            draw_px_text(img, (cx - 18, 126), cname, color=(78, 56, 38), size=12)
            if idx < crossed:
                d.line([(cx - 9, 100), (cx + 9, 118)], fill=(224, 42, 42), width=3)
                d.line([(cx + 9, 100), (cx - 9, 118)], fill=(224, 42, 42), width=3)
        return img

    # DUNK & SCOREBOARD 0:0 -> 2:0 + CHEER!
    scored = p > 0.56
    sb = sc.get("scoreboard_after", "素颜队 2:0 化妆") if scored else sc.get("scoreboard", "素颜队 0:0 化妆")
    sw = measure_px_text(sb, 12) + 14
    sx = (LW - sw) // 2
    d.rectangle([sx, 6, sx + sw, 26], fill=(20, 20, 28), outline=(232, 196, 98), width=2)
    draw_px_text(img, (sx + 7, 9), sb, color=(238, 198, 92), size=12)

    # Trash can
    d.rectangle([234, 114, 268, 146], fill=(126, 132, 142), outline=(74, 78, 88), width=2)
    for lx in (240, 248, 256, 262):
        d.line([(lx, 120), (lx, 142)], fill=(92, 98, 108))

    if not scored:
        ap = min(1.0, p / 0.56)
        bx = int(152 + ap * 98)
        by = int(106 - math.sin(ap * math.pi) * 52 + ap * 12)
        for k in range(1, 6):
            tk = max(0.0, ap - k * 0.07)
            d.rectangle([int(152 + tk * 98), int(106 - math.sin(tk * math.pi) * 52 + tk * 12), int(152 + tk * 98) + 1, int(106 - math.sin(tk * math.pi) * 52 + tk * 12) + 1], fill=(246, 242, 232))
        d.rectangle([bx - 3, by - 4, bx + 3, by + 4], fill=(246, 236, 214), outline=(42, 36, 32))
    else:
        draw_px_text(img, (232, 90), "进球!", color=(238, 62, 62), size=16, shadow=(28, 20, 18))

    ex = "cheer" if scored else "happy"
    draw_pixel_girl(d, 78, 146, s=2, outfit="uniform", t=t, makeup=False, expr=ex)
    draw_pixel_boy(d, 136, 146, s=2, outfit="uniform", t=t, expr=ex, blush=True)
    return img


def _scene_storm_street_scroll(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """0-1.2s: Lightning bolt '轰隆'; 1.2s+: Horizontally scrolling street shops + mascara-ruined bystander giggle!"""
    if lt < min(1.3, dur * 0.28):
        flash = 0.22 < lt < 0.42
        img = Image.new("RGB", (LW, LH), (210, 218, 236) if flash else (24, 26, 46))
        d = ImageDraw.Draw(img)
        # Jagged lightning bolt
        if lt > 0.18:
            d.line([(188, 0), (168, 42), (186, 48), (158, 102), (176, 108), (146, 148)], fill=(255, 250, 210), width=4)
            draw_px_text(img, (194, 24), "轰隆", color=(248, 204, 76), size=16, shadow=(24, 18, 16))
        draw_pixel_girl(d, 114, 144, s=2, outfit="uniform", t=t, expr="shock")
        draw_pixel_boy(d, 152, 144, s=2, outfit="uniform", t=t, expr="shock")
        for i in range(40):
            rx = (i * 29 + int(t * 60)) % LW
            ry = (i * 41 + int(t * 180)) % 146
            d.line([(rx, ry), (rx - 2, ry + 7)], fill=(154, 182, 216))
        return img

    # Horizontally scrolling storefronts (奶茶 / 文具 / 书店 / 冰室)
    lt2 = lt - min(1.3, dur * 0.28)
    img = Image.new("RGB", (LW, LH), (30, 32, 56))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 108, LW, 148], fill=(48, 52, 72))  # wet pavement

    shops = [("奶茶", (236, 152, 178)), ("文具", (238, 198, 86)), ("书店", (102, 206, 172)), ("冰室", (126, 184, 236))]
    scroll = int(lt2 * 38) % (len(shops) * 86)
    for rep in range(2):
        for si, (sname, scol) in enumerate(shops):
            sx = rep * (len(shops) * 86) + si * 86 - scroll
            if -86 < sx < LW:
                d.rectangle([sx + 4, 34, sx + 80, 108], fill=(56, 52, 78), outline=(36, 34, 52))
                d.rectangle([sx + 10, 40, sx + 74, 56], fill=scol)
                draw_px_text(img, (sx + 26, 42), sname, color=(26, 22, 32), size=12)
                d.rectangle([sx + 12, 62, sx + 72, 104], fill=(246, 222, 154))  # warm lit shop window

    draw_px_text(img, (242, 8), "2010.07.02", color=(224, 218, 192), size=12)

    # Couple laughing together under shared mint umbrella!
    draw_pixel_girl(d, 98, 144, s=2, outfit="uniform", t=t, expr="laugh")
    draw_pixel_boy(d, 134, 144, s=2, outfit="uniform", t=t, expr="laugh")
    d.pieslice([76, 52, 162, 92], 180, 360, fill=(96, 212, 176), outline=(44, 132, 108))
    d.line([(119, 72), (119, 122)], fill=(196, 202, 216), width=2)

    # Bystander with ruined crying black mascara!
    if lt2 > 0.7:
        bx = 226
        draw_pixel_girl(d, bx, 144, s=2, outfit="dress", t=t, makeup_level=5, expr="cry")
        draw_px_text(img, (84, 34 - int((t * 14) % 8)), "噗", color=(248, 214, 92), size=12)
        draw_px_text(img, (132, 42 - int((t * 14 + 4) % 8)), "哈哈", color=(248, 214, 92), size=12)

    # Rain drops
    for i in range(32):
        rx = (i * 37 + int(t * 48)) % LW
        ry = (i * 53 + int(t * 160)) % 146
        d.line([(rx, ry), (rx - 2, ry + 6)], fill=(154, 186, 220))
    return img


def _scene_memory_burial(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """4 Polaroids (喜/怒/哀/乐) appear -> drop into cardboard box labeled '昨天'."""
    img = Image.new("RGB", (LW, LH), (226, 212, 182))
    d = ImageDraw.Draw(img)
    p = min(1.0, lt / max(0.5, dur))

    if p < 0.62:
        labels = [("喜", "happy"), ("怒", "shock"), ("哀", "cry"), ("乐", "cheer")]
        shown = min(4, int((p / 0.62) * 4.6) + 1)
        for i in range(shown):
            px = 26 + i * 70
            py = 36
            d.rectangle([px, py, px + 58, py + 76], fill=(252, 248, 240), outline=(146, 128, 104), width=2)
            d.rectangle([px + 5, py + 5, px + 53, py + 54], fill=(42, 38, 56))
            draw_pixel_girl(d, px + 29, py + 54, s=1, outfit="uniform", t=t, expr=labels[i][1])
            draw_px_text(img, (px + 22, py + 58), labels[i][0], color=(54, 42, 34), size=12)
    else:
        # Cardboard box labeled "昨天" closing gently
        p2 = (p - 0.62) / 0.38
        d.rectangle([0, 96, LW, 148], fill=(158, 134, 102))
        by = int(52 + p2 * 44)
        d.rectangle([126, by, 194, by + 44], fill=(186, 148, 96), outline=(112, 82, 48), width=2)
        d.line([(126, by + 12), (194, by + 12)], fill=(124, 92, 54), width=2)
        draw_px_text(img, (146, by + 20), "昨天", color=(78, 52, 28), size=12)
    return img


def _scene_vhs_no_signal(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    """First half: 2009 camcorder PLAY happy grass memory; Second half: sudden TV static -> Blue Screen 'NO SIGNAL / 无法返回·从前'!"""
    if lt < dur * 0.45:
        img = Image.new("RGB", (LW, LH), (112, 166, 98))
        d = ImageDraw.Draw(img)
        # Pixel wildflowers on sunlit grass
        for i in range(24):
            fx = (i * 53 + 17) % 300 + 10
            fy = (i * 31 + 19) % 124 + 12
            d.rectangle([fx, fy, fx + 2, fy + 2], fill=(248, 242, 196))
        draw_pixel_girl(d, 128, 126, s=2, outfit="uniform", t=t, expr="happy")
        draw_pixel_boy(d, 192, 126, s=2, outfit="uniform", t=t, expr="happy", blush=True)
        draw_px_text(img, (12, 10), "▶ PLAY", color=(248, 248, 240), size=12, shadow=(28, 48, 24))
        draw_px_text(img, (238, 130), "2009.06.18", color=(244, 214, 102), size=12, shadow=(28, 48, 24))
        return img

    # Sudden VHS static snow -> Retro Blue Screen "NO SIGNAL / 无法返回 · 从前"
    rng = np.random.default_rng(int(t * 24) + 99)
    arr = np.zeros((LH, LW, 3), dtype=np.uint8)
    # Classic retro CRT blue screen with subtle snowy static grain!
    noise = rng.integers(-26, 27, size=(LH, LW, 1))
    base = np.array([46, 74, 158], dtype=np.int16)[None, None, :]
    if lt < dur * 0.56:
        # Pure brief static snow burst!
        snow = rng.integers(60, 230, size=(LH, LW, 1))
        arr[:] = np.repeat(snow, 3, axis=2).astype(np.uint8)
    else:
        arr[:] = np.clip(base + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    if lt >= dur * 0.56:
        d.rectangle([92, 46, 228, 66], fill=(32, 52, 118), outline=(146, 174, 236))
        draw_px_text(img, (124, 50), "NO SIGNAL", color=(236, 242, 255), size=12)
        d.rectangle([82, 74, 238, 96], fill=(22, 26, 46), outline=(146, 174, 236))
        draw_px_text(img, (104, 79), "无法返回 · 从前", color=(242, 244, 250), size=12)
    return img


# ---------------------------------------------------------------------------
# Classic Templates (Retained for Full Backward Compatibility)
# ---------------------------------------------------------------------------

def _scene_split_rooms(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (24, 20, 34))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 158, 148], fill=(32, 26, 44))
    d.rectangle([0, 118, 158, 148], fill=(82, 54, 42))
    d.rectangle([16, 46, 84, 86], fill=(16, 18, 26), outline=(104, 112, 132), width=2)
    for bi in range(10):
        bh = int(6 + 18 * (0.5 + 0.5 * math.sin(t * 7.0 + bi * 0.9)))
        d.rectangle([22 + bi * 6, 80 - bh, 26 + bi * 6, 80], fill=(84, 212, 176) if bi % 2 == 0 else (236, 190, 72))
    d.rectangle([10, 88, 108, 96], fill=(124, 84, 52))
    d.ellipse([118, 44, 142, 72], fill=(196, 128, 56), outline=(88, 52, 24))
    d.rectangle([128, 20, 132, 46], fill=(112, 72, 38))
    draw_pixel_boy(d, 68, 144, s=2, outfit="hoodie", t=t)

    d.rectangle([162, 0, LW, 148], fill=(46, 26, 46))
    d.rectangle([162, 118, LW, 148], fill=(64, 34, 54))
    d.rectangle([186, 24, 294, 114], fill=(246, 232, 212), outline=(228, 192, 92), width=3)
    draw_pixel_girl(d, 240, 144, s=2, outfit="dress", t=t, makeup_level=5)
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
    for gx in range(0, LW, 16):
        d.line([(gx, 0), (gx, 148)], fill=(34, 30, 62))
    for gy in range(0, 148, 16):
        d.line([(0, gy), (LW, gy)], fill=(34, 30, 62))

    prog = min(1.0, lt / max(1.0, dur * 0.72))
    cur_yr = int(2010 + prog * 14)
    d.rectangle([8, 8, 66, 26], fill=(18, 16, 32), outline=(146, 128, 196))
    draw_px_text(img, (18, 10), str(cur_yr), color=(238, 202, 86), size=16)
    draw_px_text(img, (74, 12), ">> x8", color=(232, 228, 240), size=12)

    d.rectangle([34, 32, 82, 78], fill=(242, 236, 222))
    d.rectangle([38, 36, 78, 66], fill=(42, 34, 52))
    d.rectangle([42, 46, 56, 62], fill=(250, 216, 186))
    d.rectangle([41, 42, 57, 50], fill=(32, 30, 38))
    d.rectangle([58, 44, 73, 62], fill=(250, 216, 186))
    d.rectangle([57, 39, 74, 49], fill=(32, 30, 38))
    draw_pixel_heart(d, 59, 83, s=1)

    d.line([(20, 126), (300, 126)], fill=(124, 114, 168), width=2)
    for idx, yr in enumerate(("2010", "2014", "2018", "2022", "2024")):
        tx = 28 + idx * 66
        d.line([(tx, 122), (tx, 130)], fill=(168, 158, 210))
        draw_px_text(img, (tx - 12, 132), yr, color=(188, 184, 212), size=12)

    max_x = int(36 + prog * 224)
    d.line([(36, 84), (min(max_x, 92), 84)], fill=(238, 164, 188), width=3)
    if max_x > 92:
        draw_px_text(img, (104, 96), sc.get("split_word", "分开"), color=(156, 148, 196), size=16)
        pts_up, pts_dn = [], []
        for x in range(92, max_x + 1, 4):
            u = (x - 92) / 168.0
            pts_up.append((x, int(84 - u * 44 - math.sin(u * 14.0) * 2.5)))
            pts_dn.append((x, int(84 + u * 26)))
        if len(pts_up) >= 2:
            d.line(pts_up, fill=(242, 126, 168), width=3)
            d.line(pts_dn, fill=(238, 194, 78), width=3)
        if prog > 0.55:
            draw_px_text(img, (166, 20), sc.get("top_label", "夜店 · 魅力99"), color=(244, 138, 174), size=12)
            draw_px_text(img, (166, 111), sc.get("bot_label", "原创 · 播放3"), color=(238, 196, 78), size=12)
            draw_pixel_girl(d, 284, 54, s=1, outfit="dress", t=t, makeup_level=5)
            draw_pixel_boy(d, 284, 122, s=1, outfit="hoodie", t=t)
    return img


def _scene_chat_window(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (234, 236, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, LW, 24], fill=(244, 244, 246))
    d.line([(0, 24), (LW, 24)], fill=(208, 210, 216))
    draw_px_text(img, (10, 6), "02:31", color=(52, 54, 62), size=12)
    draw_px_text(img, (152, 6), sc.get("chat_title", "她"), color=(34, 34, 42), size=12)

    msgs = sc.get("messages", [{"from": "her", "text": "听说你还在写歌？", "at": 0.4}, {"from": "me", "text": "嗯", "at": 1.6}])
    cy = 34
    for m in msgs:
        if lt < float(m.get("at", 0.0)):
            continue
        txt = m["text"]
        tw = measure_px_text(txt, 12) + 14
        if m["from"] == "her":
            d.rectangle([12, cy, 28, cy + 16], fill=(234, 124, 158))
            d.rectangle([34, cy, 34 + tw, cy + 18], fill=(252, 252, 254), outline=(218, 178, 194))
            draw_px_text(img, (40, cy + 3), txt, color=(42, 34, 44), size=12)
        else:
            bx = LW - 34 - tw
            d.rectangle([LW - 28, cy, LW - 12, cy + 16], fill=(236, 192, 76))
            d.rectangle([bx, cy, LW - 34, cy + 18], fill=(158, 232, 168), outline=(122, 196, 134))
            draw_px_text(img, (bx + 7, cy + 3), txt, color=(28, 48, 32), size=12)
            draw_px_text(img, (bx - 28, cy + 4), "已读", color=(146, 150, 162), size=12)
        cy += 26

    d.rectangle([0, 122, LW, 148], fill=(242, 242, 246))
    d.line([(0, 122), (LW, 122)], fill=(208, 210, 218))
    d.rectangle([12, 126, 258, 143], fill=(255, 255, 255), outline=(196, 200, 210))
    draft = sc.get("draft", "其实我一直很想你")
    p = max(0.0, (lt - 1.8) / max(1.0, dur - 2.2))
    n_ch = int(round((p / 0.65) * len(draft))) if p < 0.65 else max(0, int(round((1.0 - (p - 0.65) / 0.35) * len(draft))))
    tw_d = draw_px_text(img, (18, 129), draft[:n_ch], color=(44, 46, 54), size=12)
    if int(t * 2.5) % 2 == 0:
        d.line([(20 + tw_d, 128), (20 + tw_d, 140)], fill=(44, 46, 54))
    d.rectangle([266, 126, 308, 143], fill=(142, 214, 158) if n_ch > 0 else (206, 210, 218))
    draw_px_text(img, (274, 129), "发送", color=(255, 255, 255), size=12)
    return img


def _scene_rain_crosswalk(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    img = Image.new("RGB", (LW, LH), (24, 22, 42))
    d = ImageDraw.Draw(img)
    d.rectangle([38, 16, 282, 122], fill=(26, 28, 52), outline=(88, 208, 168), width=3)
    d.polygon([(41, 119), (120, 62), (200, 62), (279, 119)], fill=(42, 46, 68))
    for bx in range(44, 276, 14):
        bh = 12 + ((bx * 17) % 26)
        d.rectangle([bx, 62 - bh, bx + 11, 62], fill=(32, 34, 62))
    draw_pixel_boy(d, 160, 102, s=2, outfit="hoodie", t=t)
    d.pieslice([134, 24, 186, 56], 180, 360, fill=(238, 198, 76), outline=(186, 142, 38))
    d.line([(171, 40), (171, 84)], fill=(196, 158, 62), width=2)
    for i in range(28):
        rx = 44 + ((i * 37 + int(t * 24)) % 232)
        ry = 20 + ((i * 53 + int(t * 145)) % 96)
        d.line([(rx, ry), (rx - 1, ry + 5)], fill=(148, 178, 204))
    d.pieslice([136, 122, 196, 166], 180, 360, fill=(72, 30, 44))
    for k in range(min(8, int(lt * 4.5))):
        d.rectangle([160 + k * 2, 104 + k * 5, 162 + k * 2, 106 + k * 5], fill=(246, 246, 250))
    if lt > 1.4:
        draw_px_text(img, (226, 128), sc.get("whisper", "对上了？"), color=(238, 236, 244), size=12)
    return img


def _scene_save_finale(sc: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
    if lt < dur * 0.54:
        img = Image.new("RGB", (LW, LH), (16, 16, 28))
        d = ImageDraw.Draw(img)
        draw_px_text(img, (118, 10), "- 读取存档 -", color=(196, 202, 224), size=12)
        slots = sc.get("saves", [("SAVE 01  2010", "天台 · 夕阳"), ("SAVE 02  2012", "雨天 · 公交站"), ("SAVE 03  2014", "烟火 · 末班车")])
        sel = int(lt * 1.6) % len(slots)
        for i, (s_title, s_sub) in enumerate(slots):
            sy = 28 + i * 37
            is_sel = i == sel
            d.rectangle([56, sy, 264, sy + 32], fill=(32, 34, 58) if is_sel else (22, 22, 38), outline=(238, 198, 86) if is_sel else (68, 72, 102), width=2 if is_sel else 1)
            if is_sel:
                ax = 42 + int(math.sin(t * 8.0) * 2)
                d.polygon([(ax, sy + 11), (ax + 8, sy + 16), (ax, sy + 21)], fill=(238, 198, 86))
            draw_px_text(img, (66, sy + 4), s_title, color=(238, 202, 92) if is_sel else (152, 158, 186), size=12)
            draw_px_text(img, (66, sy + 18), s_sub, color=(224, 226, 238) if is_sel else (112, 116, 142), size=12)
        return img

    img = Image.new("RGB", (LW, LH), (18, 20, 44))
    d = ImageDraw.Draw(img)
    for i in range(32):
        sx = (i * 47 + 13) % 312 + 4
        sy = (i * 29 + 7) % 136 + 4
        d.rectangle([sx, sy, sx + 1, sy + 1], fill=(248, 246, 220) if int(t * 4 + i) % 3 != 0 else (126, 134, 182))
    for fx, fy, fcol, ph in ((62, 38, (242, 198, 86), 0.0), (258, 42, (238, 126, 168), 1.4), (160, 26, (108, 222, 188), 2.5)):
        fp = (t * 0.75 + ph) % 1.0
        rad = int(6 + fp * 24)
        for ang_i in range(12):
            ang = ang_i * (math.pi * 2.0 / 12.0)
            d.rectangle([int(fx + math.cos(ang) * rad), int(fy + math.sin(ang) * rad), int(fx + math.cos(ang) * rad) + 1, int(fy + math.sin(ang) * rad) + 1], fill=fcol)
    d.ellipse([64, 46, 142, 124], fill=(42, 36, 56), outline=(238, 196, 84), width=3)
    draw_pixel_boy(d, 103, 120, s=2, outfit="hoodie", t=t, expr="happy", blush=True)
    d.ellipse([178, 46, 256, 124], fill=(56, 32, 52), outline=(234, 124, 158), width=3)
    draw_pixel_girl(d, 217, 120, s=2, outfit="dress", t=t, makeup_level=0, expr="happy")
    draw_pixel_heart(d, 160, 84 + int(math.sin(t * 4.0) * 3), s=1)
    return img


SCENE_MAP = {
    "classroom_2010": _scene_classroom,
    "split_rooms": _scene_split_rooms,
    "life_divergence_graph": _scene_life_graph,
    "vanity_stat_bars": _scene_vanity_stats,
    "selfie_reaction": _scene_selfie_reaction,
    "disco_to_gameboy": _scene_disco_to_gameboy,
    "transform_cut_redline": _scene_transform_cut_redline,
    "radar_avoid": _scene_radar_avoid,
    "glass_door_glitch": _scene_glass_door_glitch,
    "storm_street_scroll": _scene_storm_street_scroll,
    "memory_burial": _scene_memory_burial,
    "vhs_no_signal": _scene_vhs_no_signal,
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
    t = frame_idx / float(fps)
    scenes = config["scenes"]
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
    draw_lyric_bar(img, active.get("speaker", "他"), active.get("lyric", ""), prog)
    return np.asarray(img.resize((LW * scale, LH * scale), Image.NEAREST), dtype=np.uint8)
