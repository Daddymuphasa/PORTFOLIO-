from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "PAPAGEDON-Vision-Product-Demo.mp4"
W, H, FPS, DURATION = 1920, 1080, 30, 120
GOLD = (212, 175, 55)
GOLD_LIGHT = (255, 220, 120)
GREEN = (65, 243, 140)
GREEN_DARK = (8, 70, 39)
INK = (4, 7, 8)
PANEL = (12, 17, 18)
MUTED = (150, 163, 157)
WHITE = (244, 244, 235)
FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_REG = str(FONT_DIR / "segoeui.ttf")
FONT_MED = str(FONT_DIR / "seguisb.ttf")
FONT_BOLD = str(FONT_DIR / "segoeuib.ttf")

venue = Image.open(ASSETS / "venue-demo-plate.png").convert("RGB")
logo = Image.open(ASSETS / "papagedon-logo.png").convert("RGBA")


def ft(size: int, bold: bool = False, medium: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_MED if medium else FONT_REG
    return ImageFont.truetype(path, size)


def cover(image: Image.Image, width: int, height: int) -> Image.Image:
    scale = max(width / image.width, height / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    x = (resized.width - width) // 2
    y = (resized.height - height) // 2
    return resized.crop((x, y, x + width, y + height))


venue_bg = cover(venue, W + 60, H + 36)


def label(draw: ImageDraw.ImageDraw, xy, text: str, size=16, color=MUTED, bold=False):
    draw.text(xy, text, font=ft(size, bold=bold, medium=not bold), fill=color)


def centered(draw: ImageDraw.ImageDraw, x, y, text: str, size, color=WHITE, bold=False, anchor="mm"):
    draw.text((x, y), text, font=ft(size, bold=bold), fill=color, anchor=anchor)


def text_width(text: str, font: ImageFont.FreeTypeFont) -> int:
    box = font.getbbox(text)
    return box[2] - box[0]


def headline(draw, text, y, size=48, color=WHITE, align="left", x=112):
    f = ft(size, bold=True)
    if align == "center":
        draw.text((W // 2, y), text, font=f, fill=color, anchor="mm")
    else:
        draw.text((x, y), text, font=f, fill=color)


def rounded(draw, box, radius=14, fill=PANEL, outline=(45, 55, 52), width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def pill(draw, x, y, text, fg=GREEN, bg=(10, 31, 21), width=None, size=13):
    font = ft(size, medium=True)
    tw = text_width(text, font)
    w = width or tw + 26
    draw.rounded_rectangle((x, y, x + w, y + 32), radius=16, fill=bg, outline=(28, 93, 57), width=1)
    draw.text((x + (w - tw) / 2, y + 7), text, font=font, fill=fg)


def card(draw, box, title, subtitle=None, focus=False):
    outline = GOLD if focus else (43, 54, 52)
    width = 2 if focus else 1
    rounded(draw, box, radius=14, fill=(10, 15, 16), outline=outline, width=width)
    x, y, _, _ = box
    label(draw, (x + 20, y + 15), title, 15, WHITE, True)
    if subtitle:
        label(draw, (x + 20, y + 39), subtitle, 12, MUTED)


def meter(draw, x, y, name, val, width=260, color=GREEN, value_text=None):
    label(draw, (x, y), name, 12, (182, 195, 187), True)
    if value_text is not None:
        label(draw, (x + width, y), value_text, 12, color, True)
    draw.rounded_rectangle((x, y + 22, x + width, y + 30), radius=4, fill=(32, 42, 38))
    draw.rounded_rectangle((x, y + 22, x + int(width * max(0, min(1, val))), y + 30), radius=4, fill=color)


def arrow(draw, x1, y1, x2, y2, color=GREEN, width=3):
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    length = 11
    for side in (-0.48, 0.48):
        a = angle + math.pi + side
        draw.line((x2, y2, x2 + math.cos(a) * length, y2 + math.sin(a) * length), fill=color, width=width)


def wordmark(canvas: Image.Image, box, alpha=255):
    x, y, width, height = box
    im = logo.copy()
    im.thumbnail((width, height), Image.Resampling.LANCZOS)
    if alpha != 255:
        im.putalpha(im.getchannel("A").point(lambda a: int(a * alpha / 255)))
    canvas.alpha_composite(im, (int(x + (width - im.width) / 2), int(y + (height - im.height) / 2)))


def base_frame(t: float, darker=0.0) -> Image.Image:
    # A slow, restrained push-in gives the still venue plate movement without implying live footage.
    drift = math.sin(t * 0.11) * 18
    crop = venue_bg.crop((30 + int(drift), 18, 30 + int(drift) + W, 18 + H))
    frame = crop.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (2, 5, 7, int(46 + darker * 85)))
    frame = Image.alpha_composite(frame, overlay)
    return frame


def draw_shader(draw, box, t, kind=0, energy=0.45):
    x, y, w, h = box
    draw.rectangle(box, fill=(2, 8, 10))
    cx, cy = x + w * 0.50, y + h * 0.51
    if kind == 0:  # liquid mirror
        for i in range(19):
            radius = 35 + i * 28 + math.sin(t * 1.4 + i * 0.3) * (8 + energy * 20)
            col = (9, 65 + i * 2, 54 + i * 3)
            draw.ellipse((cx - radius * 1.42, cy - radius * .62, cx + radius * 1.42, cy + radius * .62), outline=col, width=2)
        for i in range(11):
            yy = cy + math.sin(t * .7 + i * .7) * 110 + (i - 5) * 21
            draw.arc((x + 40, yy - 110, x + w - 40, yy + 110), 195, 345, fill=(44, 173, 121), width=2)
    elif kind == 1:  # tunnel
        for i in range(20):
            z = (i / 20 + (t * .12) % .05) % 1
            radius = 45 + z * min(w, h) * 1.1
            col = (int(20 + z * 30), int(120 + 110 * (1 - z)), int(92 + 70 * z))
            draw.ellipse((cx - radius * 1.05, cy - radius * .55, cx + radius * 1.05, cy + radius * .55), outline=col, width=max(1, int(1 + z * 2)))
        for a in range(0, 360, 30):
            endx = cx + math.cos(math.radians(a + t * 11)) * w
            endy = cy + math.sin(math.radians(a + t * 11)) * h
            draw.line((cx, cy, endx, endy), fill=(24, 98, 76), width=1)
    elif kind == 2:  # starfield
        rng = np.random.default_rng(790)
        for i in range(360):
            px = x + int(rng.random() * w)
            py = y + int(rng.random() * h)
            pulse = (math.sin(t * 3 + i) + 1) / 2
            r = 1 + int(pulse * 2)
            draw.ellipse((px - r, py - r, px + r, py + r), fill=(130 + int(90 * pulse), 240, 185 + int(65 * pulse)))
        glow_r = 120 + 20 * math.sin(t * 1.8)
        draw.ellipse((cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r), fill=(18, 81, 60), outline=GOLD, width=3)
        draw.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=GOLD_LIGHT)
    elif kind == 3:  # neon terrain + sun
        vanishing_y = y + h * .48
        for i in range(1, 15):
            yy = vanishing_y + (i / 14) ** 2 * (h * .56)
            draw.line((x, yy, x + w, yy), fill=(20, 135, 91), width=1 + (i > 9))
        for i in range(-12, 13):
            draw.line((cx + i * 9, vanishing_y, cx + i * w / 9, y + h), fill=(17, 105, 80), width=1)
        sun_r = 70 + math.sin(t * 2) * 7
        draw.ellipse((cx - sun_r, vanishing_y - sun_r * 1.35, cx + sun_r, vanishing_y + sun_r * .65), fill=(203, 149, 45), outline=GOLD_LIGHT, width=2)
        for i in range(6):
            yy = vanishing_y + (i * 18) - 10
            draw.rectangle((cx - sun_r, yy, cx + sun_r, yy + 6), fill=(5, 20, 17))
    else:  # light cathedral
        for i in range(7):
            px = x + 40 + i * (w - 80) / 6
            draw.line((px, y + h, cx + (px - cx) * .12, y + h * .18), fill=(75, 201, 146), width=3)
        for i in range(6):
            yy = y + h * (.24 + i * .12)
            draw.arc((x + 50, yy - 100, x + w - 50, yy + 100), 180, 360, fill=(103, 221, 165), width=3)
        draw.ellipse((cx - 36, y + h * .14, cx + 36, y + h * .14 + 72), fill=(248, 220, 133))


def draw_sidebar(draw, t, focus=""):
    x, y, w = 112, 202, 270
    card(draw, (x, y, x + w, y + 662), "SHADERS", "Choose a visual world", focus == "shaders")
    items = [("2D", ["Pulse Ring", "Liquid Mirror"]), ("3D", ["Neon Tunnel", "Starfield", "Audio Terrain", "Light Cathedral"]), ("BATMAN", ["Dark Grid", "Shadow Bloom"]), ("TRANCE", ["Velvet Orbit", "Glass Garden"])]
    yy = y + 74
    for section, names in items:
        label(draw, (x + 19, yy), section, 12, GOLD_LIGHT, True)
        yy += 30
        for name in names:
            active = name in ("Liquid Mirror", "Neon Tunnel", "Starfield", "Audio Terrain", "Light Cathedral") and focus in ("shaders", "overview")
            fill = (20, 42, 31) if active else (13, 19, 19)
            outline = (41, 104, 68) if active else (29, 39, 36)
            draw.rounded_rectangle((x + 14, yy, x + w - 14, yy + 34), radius=7, fill=fill, outline=outline)
            label(draw, (x + 27, yy + 8), name, 13, WHITE if active else (175, 184, 177))
            yy += 39
        yy += 12


def draw_mini_camera(canvas, draw, box, t, focus=False):
    x1, y1, x2, y2 = box
    rounded(draw, box, 12, fill=(6, 11, 12), outline=GOLD if focus else (41, 53, 49), width=2 if focus else 1)
    plate = cover(venue, x2 - x1 - 12, y2 - y1 - 56).convert("RGBA")
    canvas.alpha_composite(plate, (x1 + 6, y1 + 44))
    draw = ImageDraw.Draw(canvas)
    label(draw, (x1 + 16, y1 + 14), "CAMERA INPUT", 12, WHITE, True)
    pill(draw, x2 - 128, y1 + 7, "SIMULATED FEED", fg=GOLD_LIGHT, bg=(34, 26, 9), width=112, size=10)
    for i in range(18):
        px = x1 + 18 + ((i * 57 + int(t * 70)) % max(1, x2 - x1 - 42))
        py = y1 + 72 + ((i * 31 + int(t * 33)) % max(1, y2 - y1 - 95))
        draw.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(GREEN[0], GREEN[1], GREEN[2], 190))


def draw_room_read(draw, x, y, t, width=460, compact=False, values=None, focus=False):
    h = 260 if not compact else 210
    card(draw, (x, y, x + width, y + h), "ROOM READ", "Motion + density + audio", focus)
    vals = values or [0.32 + .1 * math.sin(t), 0.48 + .07 * math.cos(t * .8), .40 + .12 * math.sin(t * .65), .62 + .12 * math.sin(t * .5), .47 + .08 * math.sin(t * .7)]
    names = ["MOTION", "DENSITY", "CROWD (V)", "AUDIO (A)", "ROOM ENERGY (E)"]
    for i, (name, val) in enumerate(zip(names, vals)):
        meter(draw, x + 20, y + 68 + i * (31 if compact else 34), name, val, width - 42, GOLD if name == "AUDIO (A)" else GREEN, f"{round(val * 100):02d}")
    label(draw, (x + 20, y + h - 24), "OPENCV 5 ON AWS LAMBDA  ·  10 Hz", 10, (112, 146, 124))


def draw_browser_ui(canvas, draw, t, focus="overview", look=0):
    x, y, w, h = 66, 50, 1788, 980
    rounded(draw, (x, y, x + w, y + h), 22, fill=(6, 9, 10), outline=(64, 74, 70), width=2)
    # Browser chrome and address bar.
    draw.rounded_rectangle((x + 2, y + 2, x + w - 2, y + 55), radius=20, fill=(23, 28, 29))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 89))):
        draw.ellipse((x + 21 + 22 * i, y + 19, x + 33 + 22 * i, y + 31), fill=c)
    draw.rounded_rectangle((x + 220, y + 11, x + 1210, y + 43), radius=16, fill=(8, 12, 13), outline=(49, 57, 56))
    label(draw, (x + 245, y + 17), "https://www.papagedon.com/app", 14, (190, 200, 193))
    label(draw, (x + w - 240, y + 18), "PRODUCT DEMO  ·  SIMULATED CAMERA", 11, GOLD_LIGHT, True)
    # Product header.
    header_y = y + 57
    draw.rectangle((x + 2, header_y, x + w - 2, header_y + 68), fill=(10, 14, 15))
    wordmark(canvas, (x + 15, header_y + 7, 66, 54))
    label(draw, (x + 95, header_y + 19), "PAPAGEDON VISION", 18, WHITE, True)
    label(draw, (x + 95, header_y + 43), "LIVE VISUAL DIRECTOR", 10, MUTED)
    pill(draw, x + w - 265, header_y + 18, "AUTO DIRECTOR ON", fg=GREEN, bg=(7, 33, 18), width=170, size=11)
    pill(draw, x + w - 81, header_y + 18, "LIVE", fg=WHITE, bg=(108, 24, 22), width=58, size=11)
    # Main workspace.
    content_y = header_y + 69
    draw_sidebar(draw, t, focus)
    vx, vy, vw, vh = x + 340, content_y + 20, 830, 640
    draw.rounded_rectangle((vx, vy, vx + vw, vy + vh), radius=14, fill=(1, 8, 10), outline=(46, 57, 53), width=1)
    draw_shader(draw, (vx + 2, vy + 2, vx + vw - 2, vy + vh - 2), t, look, .56 + .2 * math.sin(t))
    draw.rounded_rectangle((vx + 2, vy + 2, vx + vw - 2, vy + 40), radius=13, fill=(5, 12, 13))
    label(draw, (vx + 20, vy + 13), ["LIQUID MIRROR", "NEON TUNNEL", "60,000 STAR GALAXY", "AUDIO TERRAIN", "LIGHT CATHEDRAL"][look], 11, WHITE, True)
    label(draw, (vx + vw - 150, vy + 13), "WEBGL WORLD  ·  LIVE", 10, GREEN, True)
    # Directors' controls at the lower viewport.
    cx, cy = vx + 18, vy + vh - 137
    card(draw, (cx, cy, cx + 450, cy + 118), "DIRECTOR", "AUTO / MANUAL  ·  scene choice", focus == "director")
    pill(draw, cx + 276, cy + 14, "AUTO", width=65, size=10)
    pill(draw, cx + 348, cy + 14, "MANUAL", fg=MUTED, bg=(22, 27, 27), width=84, size=10)
    label(draw, (cx + 20, cy + 69), "α CROWD WEIGHT", 11, MUTED, True)
    draw.line((cx + 175, cy + 76, cx + 365, cy + 76), fill=(47, 61, 53), width=5)
    slider = cx + 175 + int(190 * (.6 + .05 * math.sin(t)))
    draw.line((cx + 175, cy + 76, slider, cy + 76), fill=GOLD, width=5)
    draw.ellipse((slider - 8, cy + 68, slider + 8, cy + 84), fill=GOLD_LIGHT)
    label(draw, (cx + 374, cy + 69), "0.65", 12, GOLD_LIGHT, True)
    label(draw, (cx + 20, cy + 96), "MIN SCENE HOLD", 10, MUTED)
    label(draw, (cx + 359, cy + 95), "08.0 s", 11, WHITE, True)
    # Right-side input and analysis stack.
    rx = vx + vw + 18
    draw_mini_camera(canvas, draw, (rx, content_y + 20, rx + 446, content_y + 224), t, focus == "camera")
    draw = ImageDraw.Draw(canvas)
    music_y = content_y + 238
    card(draw, (rx, music_y, rx + 446, music_y + 176), "MUSIC ANALYSIS", "Track loaded  ·  124 BPM", focus == "music")
    for i, (name, val, col) in enumerate((("BASS", .7 + .08 * math.sin(t * 2), GOLD), ("MIDS", .45 + .18 * math.sin(t), (91, 213, 155)), ("TREBLE", .52 + .16 * math.cos(t * 1.7), (103, 176, 236)))):
        meter(draw, rx + 20, music_y + 64 + 31 * i, name, val, 392, col, f"{int(val * 100)}")
    room_y = music_y + 191
    values = [.30 + .14 * math.sin(t * .7), .45 + .1 * math.cos(t), .38 + .12 * math.sin(t * .7), .67 + .12 * math.sin(t * .45), .5 + .08 * math.sin(t * .6)]
    draw_room_read(draw, rx, room_y, t, 446, True, values, focus == "room")
    # Input status strip.
    sy = content_y + 696
    draw.rounded_rectangle((x + 20, sy, x + w - 20, sy + 38), radius=8, fill=(12, 18, 18), outline=(39, 50, 45))
    label(draw, (x + 38, sy + 11), "INPUTS", 11, GOLD_LIGHT, True)
    label(draw, (x + 129, sy + 11), "CAMERA ON  ·  TRACK LOADED  ·  VISION SIGNAL 10 Hz", 12, (195, 211, 198))
    label(draw, (x + w - 259, sy + 11), "DEMO MODE  /  SIMULATED FEED", 10, GOLD, True)


def draw_flow_vectors(draw, box, t):
    x1, y1, x2, y2 = box
    for i in range(28):
        px = x1 + 22 + ((i * 89 + int(t * 76)) % max(1, x2 - x1 - 44))
        py = y1 + 36 + ((i * 43 + int(t * 31)) % max(1, y2 - y1 - 72))
        dx = 14 + (i % 4) * 4
        dy = math.sin(t * 2.1 + i) * 9
        color = (53, 232 - (i % 4) * 18, 159 + (i % 5) * 14)
        arrow(draw, px, py, px + dx, py + dy, color, 2)
    # Density is shown as a soft region mask, never a person detector.
    for i in range(7):
        xx = x1 + 120 + i * 69
        yy = y2 - 74 + math.sin(t + i * .7) * 12
        draw.ellipse((xx - 40, yy - 31, xx + 40, yy + 31), fill=(33, 206, 130, 36), outline=(43, 219, 141, 80), width=1)


def draw_vision_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    headline(draw, "THE CAMERA SEES THE ROOM", 64, 42, WHITE)
    label(draw, (115, 125), "MOTION + DENSITY DRIVE THE VISION SIGNAL", 16, MUTED)
    feed = (110, 190, 1120, 866)
    rounded(draw, feed, 18, fill=(7, 12, 13), outline=GOLD, width=2)
    photo = cover(venue, feed[2] - feed[0] - 8, feed[3] - feed[1] - 8).convert("RGBA")
    canvas.alpha_composite(photo, (feed[0] + 4, feed[1] + 4))
    draw = ImageDraw.Draw(canvas)
    draw_flow_vectors(draw, (feed[0] + 4, feed[1] + 4, feed[2] - 4, feed[3] - 4), t)
    pill(draw, feed[0] + 24, feed[1] + 20, "SIMULATED DEMO FEED", fg=GOLD_LIGHT, bg=(34, 24, 6), width=190, size=12)
    label(draw, (feed[0] + 25, feed[3] - 52), "OPTICAL FLOW  ·  BACKGROUND SUBTRACTION", 13, WHITE, True)
    # No boxes, skeletons, or face/identity markers.
    rx, ry, rw = 1170, 190, 635
    rounded(draw, (rx, ry, rx + rw, ry + 676), 18, fill=(8, 13, 14), outline=(56, 73, 63), width=1)
    label(draw, (rx + 28, ry + 26), "ROOM READ", 17, WHITE, True)
    pill(draw, rx + rw - 137, ry + 18, "VISION LIVE", width=111, size=10)
    vals = [0.72 + .06 * math.sin(t * 1.6), 0.59 + .05 * math.sin(t * .9), 0.69 + .08 * math.sin(t * 1.3), 0.75 + .07 * math.sin(t * .7), 0.72 + .07 * math.sin(t * 1.1)]
    names = ["MOTION", "DENSITY", "CROWD (V)", "AUDIO (A)", "ROOM ENERGY (E)"]
    for i, (name, v) in enumerate(zip(names, vals)):
        meter(draw, rx + 28, ry + 93 + i * 73, name, v, rw - 58, GOLD if name == "AUDIO (A)" else GREEN, f"{int(v * 100):02d}")
    # Timeline sparkline.
    yy = ry + 493
    draw.line((rx + 28, yy + 79, rx + rw - 28, yy + 79), fill=(52, 64, 56), width=1)
    points = []
    for i in range(95):
        px = rx + 30 + i * (rw - 60) / 94
        py = yy + 72 - (32 + 25 * math.sin(i * .24 + t * 2) + 12 * math.sin(i * .09))
        points.append((px, py))
    draw.line(points, fill=GOLD, width=3)
    label(draw, (rx + 28, ry + 609), "OPEN CV SIGNALS · NO FACE ANALYSIS", 12, (177, 191, 179), True)
    label(draw, (rx + 28, ry + 637), "MOTION  /  DENSITY  /  ENERGY  ·  10 Hz", 11, MUTED)
    return vals


def draw_crowd_bars(draw, x, y, t, hot=False):
    vals = [0.58 + .15 * math.sin(t * .85), 0.66 + .14 * math.cos(t * .64), 0.75 + .11 * math.sin(t * 1.2), 0.7 + .13 * math.cos(t * .8), 0.76 + .09 * math.sin(t)] if hot else [0.28, .44, .34, .82, .38]
    names = ["MOTION", "DENSITY", "CROWD V", "AUDIO A", "ENERGY E"]
    for i, (name, val) in enumerate(zip(names, vals)):
        meter(draw, x, y + i * 41, name, val, 315, GOLD if i == 3 else GREEN, f"{int(val * 100)}")
    return vals


def draw_drop_scene(canvas, t):
    local = t - 55
    kind = min(4, int(local / 5))
    names = ["LIQUID MIRROR", "NEON TUNNEL", "60,000 STAR GALAXY", "AUDIO TERRAIN", "LIGHT CATHEDRAL"]
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, W, H), fill=(3, 7, 8))
    draw_shader(draw, (0, 0, W, H), t, kind, .9)
    # Cinematic frame edges and data HUD.
    draw.rectangle((58, 55, W - 58, H - 58), outline=(177, 135, 45), width=2)
    pill(draw, 95, 82, "AUTO DIRECTOR", fg=GREEN, width=156)
    label(draw, (95, 142), f"SCENE  /  {names[kind]}", 22, WHITE, True)
    rounded(draw, (W - 470, 82, W - 92, 393), 18, fill=(5, 12, 12, 220), outline=(62, 91, 69), width=1)
    label(draw, (W - 440, 110), "ROOM SIGNAL", 17, WHITE, True)
    vals = draw_crowd_bars(draw, W - 440, 164, t, hot=True)
    if local > 3.8 and local < 12:
        centered(draw, W // 2, H - 190, "E = αV + (1 − α)A", 38, GOLD_LIGHT, True)
        centered(draw, W // 2, H - 142, "V = WHAT IT SEES    ·    A = WHAT IT HEARS", 17, WHITE, True)
    return vals


def draw_control_keys(draw, t):
    headline(draw, "AGENT IN AUTO. YOU IN COMMAND.", 74, 42, WHITE)
    label(draw, (112, 132), "OVERRIDE THE DIRECTOR AT ANY TIME", 16, MUTED)
    controls = [("T", "TRANCE"), ("B", "BATMAN"), ("N", "NEON TUNNEL"), ("G", "STARFIELD"), ("R", "AUDIO TERRAIN"), ("L", "LIGHT WORLD"), ("A", "AUTO")]
    x0, y0 = 110, 365
    gap, kw, kh = 138, 110, 108
    for i, (key, name) in enumerate(controls):
        x = x0 + i * gap
        active = int(t * 1.3) % len(controls) == i
        draw.rounded_rectangle((x, y0, x + kw, y0 + kh), radius=14, fill=(18, 27, 23) if active else (9, 14, 15), outline=GOLD if active else (54, 66, 59), width=2)
        centered(draw, x + kw / 2, y0 + 37, key, 42, GOLD_LIGHT if active else WHITE, True)
        centered(draw, x + kw / 2, y0 + 82, name, 12, MUTED if not active else WHITE, True)
    rounded(draw, (112, 535, 1808, 846), 18, fill=(10, 15, 16), outline=(48, 64, 56), width=1)
    label(draw, (150, 575), "DIRECTOR MODE", 14, GOLD_LIGHT, True)
    pill(draw, 150, 621, "AUTO", width=80)
    pill(draw, 241, 621, "MANUAL", fg=MUTED, bg=(19, 26, 24), width=100)
    label(draw, (420, 625), "AUTO RE-ENGAGES WITH A", 15, WHITE, True)
    label(draw, (420, 659), "Hold time: 08s minimum", 14, MUTED)
    # A clean stylized hand gesture cue on a glass controller.
    draw.rounded_rectangle((1260, 591, 1673, 785), radius=16, fill=(7, 12, 13), outline=(68, 84, 72), width=2)
    label(draw, (1301, 618), "LIVE OVERRIDE", 13, MUTED, True)
    for i, key in enumerate("TBNGRLA"):
        xx = 1300 + i * 49
        draw.rounded_rectangle((xx, 668, xx + 38, 710), radius=6, fill=(24, 32, 29), outline=(88, 103, 81))
        centered(draw, xx + 19, 689, key, 16, GOLD_LIGHT, True)
    label(draw, (1300, 741), "PRESS A TO RETURN TO AUTO", 12, GREEN, True)


def draw_resilience(draw, t):
    headline(draw, "RESILIENT BY DESIGN", 69, 42, WHITE)
    label(draw, (112, 129), "THE VISUALS KEEP MOVING", 16, MUTED)
    left = (111, 250, 917, 810)
    right = (1003, 250, 1809, 810)
    for box in (left, right):
        rounded(draw, box, 18, fill=(9, 14, 14), outline=(47, 63, 54), width=1)
    centered(draw, (left[0] + left[2]) / 2, 330, "CAMERA INPUT", 19, WHITE, True)
    centered(draw, (right[0] + right[2]) / 2, 330, "VISION SERVICE", 19, WHITE, True)
    # camera and cloud pictograms
    draw.rounded_rectangle((390, 410, 640, 565), radius=26, fill=(17, 26, 24), outline=GOLD, width=4)
    draw.ellipse((450, 433, 580, 563), outline=GOLD_LIGHT, width=8)
    draw.ellipse((480, 463, 550, 533), fill=(9, 19, 16), outline=GREEN, width=4)
    draw.line((515, 573, 515, 634), fill=(128, 141, 132), width=8)
    draw.line((471, 634, 559, 634), fill=(128, 141, 132), width=8)
    draw.line((410, 390, 632, 585), fill=(255, 92, 82), width=8)
    draw.line((409, 585, 632, 390), fill=(255, 92, 82), width=8)
    draw.ellipse((1254, 420, 1406, 565), outline=GOLD, width=4)
    draw.ellipse((1329, 385, 1485, 570), outline=GOLD, width=4)
    draw.ellipse((1404, 425, 1555, 565), outline=GOLD, width=4)
    draw.line((1290, 558, 1518, 558), fill=GOLD, width=4)
    outage = int(t * 1.3) % 2
    if outage == 0:
        pill(draw, 393, 684, "CAMERA OFFLINE", fg=(255, 147, 132), bg=(43, 13, 12), width=240, size=15)
        centered(draw, 514, 744, "AUDIO-ONLY MODE", 23, GOLD_LIGHT, True)
    else:
        pill(draw, 1223, 684, "SERVICE UNAVAILABLE", fg=(255, 147, 132), bg=(43, 13, 12), width=302, size=15)
        centered(draw, 1405, 744, "BROWSER FALLBACK", 23, GOLD_LIGHT, True)


def draw_architecture(draw, t):
    headline(draw, "A CLEAR PATH FROM ROOM TO WORLD", 49, 38, WHITE)
    label(draw, (114, 108), "VISION INPUT  →  FUSION  →  LIVE VISUALS", 15, MUTED)
    nodes = ["CAMERA", "AWS LAMBDA\nOpenCV 5", "CLOUDWATCH\n+ S3", "FUSION", "DIRECTOR", "WEBGL\nTHREE.JS"]
    x0, y, nw, nh, gap = 100, 245, 245, 153, 49
    centers = []
    for i, name in enumerate(nodes):
        x = x0 + i * (nw + gap)
        active = int(t * 1.15) % len(nodes) == i
        draw.rounded_rectangle((x, y, x + nw, y + nh), radius=16, fill=(13, 20, 19), outline=GOLD if active else (64, 82, 70), width=3 if active else 2)
        lines = name.split("\n")
        centered(draw, x + nw / 2, y + 61 if len(lines) == 1 else y + 51, lines[0], 19, GOLD_LIGHT if active else WHITE, True)
        if len(lines) > 1:
            centered(draw, x + nw / 2, y + 93, lines[1], 13, MUTED, True)
        centers.append(x + nw)
        if i < len(nodes) - 1:
            arrow(draw, x + nw + 6, y + nh / 2, x + nw + gap - 7, y + nh / 2, GREEN, 3)
    label(draw, (113, 450), "VALIDATION SNAPSHOT", 13, MUTED, True)
    stats = [("200", "FRAMES"), ("0", "ERRORS"), ("269 ms", "MEDIAN")]
    for i, (value, name) in enumerate(stats):
        x = 115 + i * 392
        draw.rounded_rectangle((x, 495, x + 342, 645), radius=14, fill=(9, 15, 15), outline=(45, 61, 52), width=1)
        centered(draw, x + 171, 550, value, 42, GOLD_LIGHT, True)
        centered(draw, x + 171, 604, name, 13, MUTED, True)
    label(draw, (114, 707), "CAMERA DATA IS REDUCED TO MOTION + DENSITY METRICS", 16, WHITE, True)
    label(draw, (114, 742), "No face recognition  ·  No pose skeletons  ·  No emotion labels", 14, MUTED)


def caption(draw, text, y=930, kicker=None):
    # Captions use a dark glass band and remain short enough to read at a glance.
    if kicker:
        label(draw, (W // 2, y - 39), kicker, 12, GOLD_LIGHT, True)
    f = ft(30, bold=True)
    width = text_width(text, f)
    x = (W - width) // 2
    draw.rounded_rectangle((max(90, x - 32), y - 10, min(W - 90, x + width + 32), y + 52), radius=9, fill=(2, 7, 8, 208), outline=(72, 72, 45, 180), width=1)
    draw.text((W // 2, y + 21), text, font=f, fill=WHITE, anchor="mm")


def frame_at(t: float) -> Image.Image:
    if t < 8:
        frame = base_frame(t, .18)
        draw = ImageDraw.Draw(frame)
        if t < 3.6:
            headline(draw, "THE VISUALS COULD ONLY HEAR THE MUSIC.", 786, 43, WHITE, x=118)
        else:
            headline(draw, "NOW THEY CAN SEE THE ROOM.", 786, 52, GOLD_LIGHT, x=118)
        draw.rectangle((118, 872, 450, 877), fill=GOLD)
        label(draw, (118, 899), "A NEW KIND OF LIVE VISUAL DIRECTOR", 14, (210, 214, 204), True)
        return frame

    if t < 15:
        frame = Image.new("RGBA", (W, H), (3, 6, 8, 255))
        draw = ImageDraw.Draw(frame)
        cx, cy = W // 2, 334
        for i in range(100):
            a = (i * 2.399 + t * .34) % (math.pi * 2)
            r = 80 + ((i * 71 + int(t * 40)) % 370)
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r * .42
            rad = 1 + (i % 3 == 0)
            draw.ellipse((px - rad, py - rad, px + rad, py + rad), fill=GOLD_LIGHT if i % 4 else GREEN)
        wordmark(frame, (700, 105, 520, 355), 255)
        draw = ImageDraw.Draw(frame)
        centered(draw, W // 2, 563, "PAPAGEDON VISION", 55, WHITE, True)
        centered(draw, W // 2, 633, "A VISION-DRIVEN LIVE VISUAL DIRECTOR", 20, GOLD_LIGHT, True)
        centered(draw, W // 2, 714, "OpenCV 5  ·  AWS  ·  WebGL", 15, MUTED)
        centered(draw, W // 2, 978, "PAPAGEDON.COM/APP  ·  CONCEPT DEMONSTRATION", 13, (125, 145, 132), True)
        return frame

    if t < 35:
        frame = Image.new("RGBA", (W, H), (3, 7, 8, 255))
        draw = ImageDraw.Draw(frame)
        focus = "overview"
        if t >= 19:
            focus = "shaders"
        if t >= 23:
            focus = "camera"
        if t >= 27:
            focus = "music"
        if t >= 31:
            focus = "room"
        draw_browser_ui(frame, draw, t, focus=focus, look=min(4, int(max(0, t - 15) / 4)))
        draw = ImageDraw.Draw(frame)
        prompts = {
            "overview": "THE LIVE VISUAL WORLD",
            "shaders": "BROWSE EVERY SHADER FAMILY",
            "camera": "CAMERA STATUS + PREVIEW",
            "music": "MUSIC ANALYSIS, IN REAL TIME",
            "room": "ROOM ENERGY + SCENE CONTROL",
        }
        caption(draw, prompts[focus], y=965)
        return frame

    if t < 55:
        frame = Image.new("RGBA", (W, H), (4, 7, 8, 255))
        vals = draw_vision_scene(frame, t)
        draw = ImageDraw.Draw(frame)
        if t < 42:
            caption(draw, "OPENCV 5 READS MOTION + DENSITY", y=965)
        elif t < 49:
            caption(draw, "10 UPDATES PER SECOND. NO FACE ANALYSIS.", y=965)
        else:
            caption(draw, "THE ROOM SIGNAL BUILDS TO THE DROP", y=965)
            # A subtle gold pulse cues the 0:50 music drop.
            alpha = int(75 + 90 * max(0, math.sin((t - 50) * math.pi * 2)))
            flash = Image.new("RGBA", (W, H), (GOLD[0], GOLD[1], 40, alpha))
            frame = Image.alpha_composite(frame, flash)
        return frame

    if t < 80:
        frame = Image.new("RGBA", (W, H), (2, 5, 6, 255))
        vals = draw_drop_scene(frame, t)
        draw = ImageDraw.Draw(frame)
        if t < 60:
            caption(draw, "SIGHT + SOUND. THE ROOM DIRECTS.", y=965)
        return frame

    if t < 95:
        frame = base_frame(t, .48)
        draw = ImageDraw.Draw(frame)
        # Loud audio continues while the crowd signal eases down.
        rounded(draw, (1080, 205, 1807, 830), 18, fill=(7, 13, 13, 232), outline=(63, 83, 69), width=2)
        label(draw, (1120, 240), "SIGNAL FUSION", 17, WHITE, True)
        v = .29 + .03 * math.sin(t * .4)
        a = .88 + .025 * math.sin(t * .8)
        meter(draw, 1120, 310, "CROWD VISION (V)", v, 620, GREEN, f"{int(v*100)}")
        meter(draw, 1120, 395, "MUSIC ENERGY (A)", a, 620, GOLD, f"{int(a*100)}")
        e = .58 + .035 * math.sin(t * .35)
        meter(draw, 1120, 502, "FUSED ROOM ENERGY (E)", e, 620, GREEN, f"{int(e*100)}")
        draw.line((1122, 610, 1764, 610), fill=(50, 67, 57), width=1)
        label(draw, (1120, 652), "SMOOTH RESPONSE", 14, GOLD_LIGHT, True)
        for i in range(32):
            xx = 1120 + i * 19
            hh = 15 + 32 * (.5 + .5 * math.sin(i * .39 + t * .5)) * math.exp(-i / 26)
            draw.rounded_rectangle((xx, 751 - hh, xx + 9, 751), radius=3, fill=GREEN if i < 18 else (65, 90, 73))
        headline(draw, "SMART, NOT JUMPY", 120, 46, WHITE)
        if t < 87:
            caption(draw, "WHEN SIGNALS DISAGREE, RESPONSE EASES", y=965)
        else:
            caption(draw, "SCENES HOLD AT LEAST 8 SECONDS", y=965)
        return frame

    if t < 105:
        frame = base_frame(t, .46)
        draw = ImageDraw.Draw(frame)
        draw_control_keys(draw, t)
        caption(draw, "AGENT IN AUTO. YOU IN COMMAND.", y=965)
        return frame

    if t < 112:
        frame = base_frame(t, .54)
        draw = ImageDraw.Draw(frame)
        draw_resilience(draw, t)
        caption(draw, "IT NEVER GOES DARK.", y=965)
        return frame

    if t < 116:
        frame = Image.new("RGBA", (W, H), (3, 7, 8, 255))
        draw = ImageDraw.Draw(frame)
        draw_architecture(draw, t)
        return frame

    frame = Image.new("RGBA", (W, H), (3, 6, 7, 255))
    draw = ImageDraw.Draw(frame)
    for i in range(42):
        px = (i * 317 + int(t * 17)) % W
        py = (i * 197 + int(t * 9)) % H
        r = 1 + i % 3
        draw.ellipse((px - r, py - r, px + r, py + r), fill=GOLD_LIGHT if i % 3 else GREEN)
    wordmark(frame, (690, 110, 540, 400), 255)
    draw = ImageDraw.Draw(frame)
    centered(draw, W // 2, 610, "PAPAGEDON VISION", 52, WHITE, True)
    centered(draw, W // 2, 686, "VISION-DRIVEN IMMERSION", 24, GOLD_LIGHT, True)
    centered(draw, W // 2, 771, "www.papagedon.com/app", 18, WHITE, True)
    centered(draw, W // 2, 849, "BUILT IN ENUGU, NIGERIA", 14, MUTED, True)
    centered(draw, W // 2, 968, "DEMO UI + CROWD FEED SIMULATED FOR THIS FILM", 12, (107, 128, 114), True)
    return frame


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def make_score(path: Path):
    sr = 44100
    beat = 60 / 124
    chunk = sr
    rng = np.random.default_rng(8085)
    roots = np.array([82.407, 73.416, 65.406, 61.735])
    chords = [np.array([164.81, 196.00, 246.94]), np.array([146.83, 185.00, 220.00]), np.array([130.81, 164.81, 196.00]), np.array([123.47, 155.56, 185.00])]
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sr)
        for start in range(0, sr * DURATION, chunk):
            n = min(chunk, sr * DURATION - start)
            times = (start + np.arange(n, dtype=np.float32)) / sr
            beat_pos = times / beat
            beat_idx = np.floor(beat_pos).astype(np.int32)
            phase = (beat_pos - beat_idx) * beat
            bar_idx = np.floor(beat_pos / 4).astype(np.int32)
            bar_phase = (beat_pos / 4) - np.floor(beat_pos / 4)
            build = .28 + .72 * smoothstep(times / 50)
            drop = np.where(times >= 50, 1.0, .65 + .35 * smoothstep(times / 50))
            outro = np.where(times > 116, 1.0 - smoothstep((times - 116) / 4) * .86, 1.0)
            master = build * drop * outro

            kick_freq = 48 + 70 * np.exp(-phase * 26)
            kick_phase = 2 * np.pi * (48 * phase + (70 / 26) * (1 - np.exp(-phase * 26)))
            kick = np.sin(kick_phase) * np.exp(-phase * 9.5) * (0.56 + .1 * (beat_idx % 4 == 0))

            note_idx = ((beat_idx // 2) % 4).astype(np.int32)
            bass_f = roots[note_idx]
            bass_env = .68 + .32 * np.cos(np.pi * np.minimum(phase / beat, 1)) ** 2
            bass = (np.sin(2 * np.pi * bass_f * times) + .23 * np.sin(4 * np.pi * bass_f * times)) * bass_env * .2

            chord_idx = (bar_idx % 4).astype(np.int32)
            pad = np.zeros(n, dtype=np.float32)
            for ci in range(3):
                notes = np.array([ch[ci] for ch in chords], dtype=np.float32)[chord_idx]
                pad += np.sin(2 * np.pi * notes * times + ci * .12) * .026
            pad_env = .35 + .65 * smoothstep(bar_phase / .28)
            pad *= pad_env

            # Crisp percussion with restrained noise bursts.
            beat_mod = beat_idx % 4
            clap_gate = ((beat_mod == 1) | (beat_mod == 3)).astype(np.float32)
            clap = rng.standard_normal(n).astype(np.float32) * np.exp(-phase * 49) * clap_gate * .075
            halfbeat_phase = np.mod(beat_pos * 2 + .5, 1.0) * (beat / 2)
            eighth_idx = np.floor(beat_pos * 2 + .5).astype(np.int32)
            hat_gate = (eighth_idx % 2 == 1).astype(np.float32)
            hat = rng.standard_normal(n).astype(np.float32) * np.exp(-halfbeat_phase * 125) * hat_gate * .025
            sixteenth_phase = np.mod(beat_pos * 4 + .25, 1.0) * (beat / 4)
            shaker = rng.standard_normal(n).astype(np.float32) * np.exp(-sixteenth_phase * 180) * .012
            click = np.sin(2 * np.pi * 8900 * times) * np.exp(-sixteenth_phase * 220) * .007

            pulse = np.sin(2 * np.pi * (bass_f * 2) * times + .3 * np.sin(2 * np.pi * .5 * times)) * .038
            signal = (kick + bass + pad + clap + hat + shaker + click + pulse) * master
            signal = np.tanh(signal * 1.65) * .78
            left = signal + clap * master * .08
            right = signal - hat * master * .06
            stereo = np.column_stack((left, right))
            pcm = np.clip(stereo * 32767, -32768, 32767).astype("<i2")
            wav.writeframes(pcm.tobytes())


def render():
    score = ROOT / "papagedon-vision-score.wav"
    make_score(score)
    ffmpeg = subprocess.run(["where.exe", "ffmpeg"], capture_output=True, text=True, check=True).stdout.splitlines()[0].strip()
    log_path = ROOT / "ffmpeg-render.log"
    command = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s:v", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(score), "-map", "0:v:0", "-map", "1:a:0", "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(OUT),
    ]
    with log_path.open("wb") as log:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(DURATION * FPS):
                frame = frame_at(i / FPS).convert("RGB")
                process.stdin.write(frame.tobytes())
                if i % 300 == 0:
                    print(f"Rendered {i}/{DURATION * FPS} frames ({i / FPS:.1f}s)", flush=True)
            process.stdin.close()
            code = process.wait()
        except BaseException:
            process.kill()
            process.wait()
            raise
    if code:
        raise RuntimeError(f"ffmpeg exited with {code}; see {log_path}")
    print(f"Created {OUT}", flush=True)


if __name__ == "__main__":
    render()
