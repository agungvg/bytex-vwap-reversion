#!/usr/bin/env python3
"""Render logo.png (512) — premium coin, trading-engine theme. SVG is the vector twin."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2048
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
cx = cy = S // 2

def font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()

# --- coin body: radial-ish gold via concentric rings ---
for r in range(1000, 860, -4):
    t = (1000 - r) / 140
    col = (int(146 + 90 * t), int(104 + 72 * t), int(28 + 34 * t), 255)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
# reeded edge
for i in range(120):
    a = i * math.tau / 120
    x1, y1 = cx + 958 * math.cos(a), cy + 958 * math.sin(a)
    x2, y2 = cx + 998 * math.cos(a), cy + 998 * math.sin(a)
    d.line([x1, y1, x2, y2], fill=(110, 76, 18, 255), width=9)
# bevel rings
d.ellipse([cx-930, cy-930, cx+930, cy+930], outline=(255, 226, 150, 255), width=10)
d.ellipse([cx-872, cy-872, cx+872, cy+872], outline=(122, 84, 20, 255), width=14)

# --- inner field: deep charcoal-navy with vertical falloff ---
field = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(field)
for y in range(cy - 858, cy + 858):
    t = (y - (cy - 858)) / 1716
    fd.line([cx - 858, y, cx + 858, y],
            fill=(int(16 + 10 * t), int(24 + 14 * t), int(38 + 22 * t), 255))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx-858, cy-858, cx+858, cy+858], fill=255)
img.paste(field, (0, 0), mask)
d = ImageDraw.Draw(img)
d.ellipse([cx-858, cy-858, cx+858, cy+858], outline=(216, 178, 92, 255), width=6)
d.ellipse([cx-800, cy-800, cx+800, cy+800], outline=(216, 178, 92, 110), width=3)

# faint grid inside field
for gx in range(cx - 640, cx + 641, 160):
    d.line([gx, cy - 560, gx, cy + 470], fill=(120, 150, 190, 34), width=3)
for gy in range(cy - 560, cy + 471, 160):
    d.line([cx - 640, gy, cx + 640, gy], fill=(120, 150, 190, 34), width=3)

# --- candlesticks, rising left to right ---
candles = [  # x offset, top, bottom, up?
    (-520, 180, 430, False), (-310, 60, 330, True), (-100, -90, 190, True),
    (110, -40, 260, False), (320, -260, 30, True), (530, -430, -140, True),
]
for ox, top, bot, up in candles:
    x = cx + ox
    col = (46, 204, 150, 255) if up else (232, 84, 84, 255)
    d.line([x, cy + top - 90, x, cy + bot + 90], fill=col, width=16)
    d.rounded_rectangle([x - 62, cy + top, x + 62, cy + bot], radius=18, fill=col)

# --- EMA lines crossing (fast gold over slow teal) ---
def smooth(points):
    out = []
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]; p1 = points[i]; p2 = points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        for j in range(24):
            t = j / 24
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                       (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                       (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in (0, 1)))
    out.append(points[-1])
    return out

slow = smooth([(cx-660, cy+330), (cx-330, cy+250), (cx, cy+120), (cx+330, cy-60), (cx+660, cy-300)])
fast = smooth([(cx-660, cy+470), (cx-330, cy+330), (cx-40, cy+60), (cx+300, cy-190), (cx+660, cy-470)])
for pts, col, w in [(slow, (64, 190, 205, 255), 26), (fast, (245, 197, 84, 255), 30)]:
    d.line(pts, fill=(10, 14, 22, 255), width=w + 14, joint="curve")
    d.line(pts, fill=col, width=w, joint="curve")
# crossover marker
mx, my = cx - 95, cy + 118
d.ellipse([mx-46, my-46, mx+46, my+46], fill=(245, 197, 84, 255), outline=(10, 14, 22, 255), width=10)
d.ellipse([mx-16, my-16, mx+16, my+16], fill=(10, 14, 22, 255))
# arrowhead on fast line
ax, ay = cx + 660, cy - 470
d.polygon([(ax+70, ay-58), (ax-64, ay-30), (ax+8, ay+66)], fill=(245, 197, 84, 255))

# --- curved coin text ---
def arc_text(text, radius, center_deg, flip, size, fill, spacing=1.0):
    f = font(size)
    widths = [d.textlength(ch, font=f) * spacing for ch in text]
    total = sum(widths) / radius
    ang = math.radians(center_deg) + (total / 2 if flip else -total / 2)
    for ch, w in zip(text, widths):
        step = w / radius
        a = ang - step / 2 if flip else ang + step / 2
        x, y = cx + radius * math.cos(a), cy + radius * math.sin(a)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((size, size), ch, font=f, fill=fill, anchor="mm")
        rot = math.degrees(a) + (90 if not flip else -90)
        tile = tile.rotate(-rot, resample=Image.BICUBIC, center=(size, size))
        img.paste(tile, (int(x - size), int(y - size)), tile)
        ang += -step if flip else step

arc_text("BYTEX", 700, -90, False, 150, (245, 214, 130, 255), spacing=1.25)
arc_text("TRADING ENGINE", 700, 90, True, 92, (200, 214, 232, 255), spacing=1.3)
for deg in (180, 0):
    a = math.radians(deg)
    x, y = cx + 700 * math.cos(a), cy + 700 * math.sin(a)
    d.polygon([(x, y-34), (x+24, y), (x, y+34), (x-24, y)], fill=(245, 197, 84, 255))

# soft top-left sheen
sheen = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sheen).ellipse([cx-900, cy-1150, cx+250, cy-250], fill=(255, 255, 255, 42))
sheen = sheen.filter(ImageFilter.GaussianBlur(140))
coin_mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(coin_mask).ellipse([cx-1000, cy-1000, cx+1000, cy+1000], fill=255)
img.paste(Image.composite(sheen, Image.new("RGBA", (S, S), (0, 0, 0, 0)), coin_mask), (0, 0),
          Image.composite(sheen, Image.new("RGBA", (S, S), (0, 0, 0, 0)), coin_mask))

img.resize((512, 512), Image.LANCZOS).save("logo.png")
print("logo.png 512x512 written")
