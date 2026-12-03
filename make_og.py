#!/usr/bin/env python3
"""make_og.py — og.png 1200x630 for Mill City Coffee Cafe demo host (t_77c752df, 2026-12-02).
Lane painter pattern (cozy/kabuki lineage): hard text column (measured lines end <= TEXT_RIGHT),
art geometry >= ART_LEFT, asserted before save. Copy = card facts only (DM News 2026-12-02).
Espresso-brown ground, amber rules, giant cup+steam glyph, scattered beans."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")
W, H = 1200, 630
TEXT_RIGHT = 700
ART_LEFT = 745
fails = []

ESPR_HI = (52, 34, 22)   # #342216
ESPR_LO = (26, 17, 11)   # #1A110B
CREAM = (247, 240, 227)  # #F7F0E3
CREAM_SOFT = (226, 213, 188)
AMBER = (226, 161, 79)   # #E2A14F
AMBER_HI = (240, 190, 120)
RUST = (194, 82, 47)     # #C2522F

def F(size, bold=False):
    for cand in (
        "/System/Library/Fonts/Supplemental/Avenir Next Heavy.ttc" if bold else "/System/Library/Fonts/Supplemental/Avenir Next.ttc",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ):
        if os.path.exists(cand):
            try:
                return ImageFont.truetype(cand, size, index=(2 if bold else 0) if "Avenir" in cand else 0)
            except Exception:
                continue
    return ImageFont.load_default()

img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    r = int(ESPR_HI[0] + (ESPR_LO[0] - ESPR_HI[0]) * t)
    g = int(ESPR_HI[1] + (ESPR_LO[1] - ESPR_HI[1]) * t)
    b = int(ESPR_HI[2] + (ESPR_LO[2] - ESPR_HI[2]) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))
d.rectangle([0, 0, W, 10], fill=AMBER)
d.rectangle([0, H - 10, W, H], fill=AMBER)

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines

def fit(text, builder, maxw, start, floor=20):
    s = start
    while s > floor:
        f = builder(s)
        if all(d.textlength(ln, font=f) <= maxw for ln in wrap(text, f, maxw)):
            return f, wrap(text, f, maxw)
        s -= 2
    f = builder(floor)
    fails.append(f"text never fit at floor: {text!r}")
    return f, wrap(text, f, maxw)

X0 = 64
y = 58
k = F(21, True)
kick = "NOW OPEN  \u00b7  MILL CITY  \u00b7  SOUTH DALLAS, TEXAS"
if X0 + d.textlength(kick, font=k) > TEXT_RIGHT: fails.append("kick too wide")
d.text((X0, y), kick, font=k, fill=AMBER_HI)
y += 48

def SF(size): return F(size, True)
wf, wlines = fit("MILL CITY COFFEE CAFE", SF, TEXT_RIGHT - X0, 62)
for ln in wlines:
    wln = d.textlength(ln, font=wf)
    if X0 + wln > TEXT_RIGHT: fails.append(f"wordmark line too wide: {ln!r}")
    d.text((X0, y), ln, font=wf, fill=CREAM)
    y += int(wf.size * 1.12)
y += 16

big, biglines = fit("Espresso, lattes and pastries on Spring Avenue.", lambda s: F(s), TEXT_RIGHT - X0, 40)
for ln in biglines:
    wln = d.textlength(ln, font=big)
    if X0 + wln > TEXT_RIGHT: fails.append(f"big line too wide: {ln!r}")
    d.text((X0, y), ln, font=big, fill=CREAM)
    y += 48
y += 6

m_fit_done = []
for ln in ["Open Monday\u2013Friday 7\u20135  \u00b7  Saturday 9\u20135  \u00b7  Closed Sunday",
           "Owned by Antong Lucky \u2014 Urban Specialists \u2014 with his son HeadHuncho"]:
    mf, mlines = fit(ln, lambda s: F(s, True), TEXT_RIGHT - X0, 24, 15)
    for mln in mlines:
        wln = d.textlength(mln, font=mf)
        if X0 + wln > TEXT_RIGHT: fails.append(f"mid line too wide: {mln!r} ends {X0+wln:.0f}")
        d.text((X0, y), mln, font=mf, fill=CREAM_SOFT)
        y += 34
    y += 4
y += 6

s = F(20)
nap = "3719 Spring Avenue, Dallas, TX 75210  \u00b7  opened December 2, 2026"
wsn = d.textlength(nap, font=s)
if X0 + wsn > TEXT_RIGHT: fails.append(f"nap line too wide ends {X0+wsn:.0f}")
d.text((X0, y), nap, font=s, fill=(168, 148, 122))

# ---------------- art column: cup + steam + saucer + beans ----------------
cx, cy = 960, 265
# saucer
d.ellipse([cx - 190, cy + 118, cx + 190, cy + 178], outline=AMBER, width=6)
# cup body (rounded)
d.rounded_rectangle([cx - 120, cy - 95, cx + 120, cy + 118], radius=44, outline=CREAM, width=10)
# coffee surface line
d.line([cx - 96, cy - 30, cx + 96, cy - 30], fill=AMBER, width=6)
# handle
d.arc([cx + 108, cy - 52, cx + 220, cy + 84], start=-70, end=70, fill=CREAM, width=10)
# steam curls
def steam(x0, y0, amp, phase):
    pts = []
    for i in range(26):
        t = i / 25
        yy = y0 - t * 120
        xx = x0 + amp * (0.5 + 0.5 * __import__("math").sin(phase + t * 5.2))
        pts.append((xx, yy))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=AMBER_HI, width=7)
        d.ellipse([pts[i][0] - 3, pts[i][1] - 3, pts[i][0] + 3, pts[i][1] + 3], fill=AMBER_HI)
import math
steam(cx - 52, cy - 122, 26, 0.4)
steam(cx + 18, cy - 128, 24, 2.2)

# beans: rotated ellipse tiles (Pillow has no draw push/pop) + center split line
def bean(x, y, r, angle, color):
    side = int(r * 2.8)
    tile = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([side // 2 - r, side // 2 - int(r * 0.62), side // 2 + r, side // 2 + int(r * 0.62)],
               fill=color + (255,))
    td.line([(side // 2 - int(r * 0.55), side // 2), (side // 2 + int(r * 0.55), side // 2)],
            fill=ESPR_LO + (255,), width=max(2, r // 4))
    try:
        tile = tile.rotate(angle, resample=Image.Resampling.BICUBIC)
    except TypeError:
        tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.paste(tile, (x - tile.width // 2, y - tile.height // 2), tile)
bx, by = cx - 150, cy + 190
for ang in (45, 135, 225, 315):
    bean(int(bx + 30 * math.cos(math.radians(ang))), int(by + 26 * math.sin(math.radians(ang))), 20, ang, RUST)
bean(cx + 200, cy - 168, 18, 20, RUST)
bean(cx + 155, cy + 212, 16, -30, AMBER)

art_left_extent = bx - 30 - 28
if art_left_extent < ART_LEFT: fails.append(f"art bleeds past ART_LEFT: {art_left_extent}")
if X0 + wsn > ART_LEFT: fails.append("text runs into art column")

if fails:
    print("OG FAILS:", fails); sys.exit(1)
img.save(OUT, "PNG", optimize=True)
sz = os.path.getsize(OUT)
print(f"OG OK {OUT} {sz} bytes; text_right_ok art_left={art_left_extent}")
