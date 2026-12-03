#!/usr/bin/env python3
"""The World in One Day — Thursday 3 December 2026.

Draws a 1024x1024 newspaper front page summing up the world's news of
3 December 2026 (the news cycle leading the morning papers, first
reported 1-2 Dec 2026), using Pillow only. No network at render time.
Deterministic: two runs produce byte-identical output.

Fallback: if Pillow is unavailable, copies the shipped entry.png to the
output path and exits 0. Output: $MAKEFUN_OUTPUT_DIR/entry.png, else
/output/entry.png when /output exists, else ./entry.png.
"""

import os
import shutil
import sys

W, H = 1024, 1024
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (164, 30, 34)
BLUE = (31, 78, 121)
GREY = (110, 105, 95)
LIGHT = (232, 226, 210)
RULE = (60, 55, 45)

REGION_COLORS = {
    "Europe": (31, 78, 121),
    "Middle East": (164, 30, 34),
    "Asia-Pacific": (178, 118, 20),
    "Americas": (38, 110, 68),
    "Africa": (112, 66, 130),
}

# ---------------------------------------------------------------- stories
# Each story: number, region, headline, body, source, label, map pin (lon, lat)
LEADS = [
    {
        "n": 1, "region": "Americas",
        "head": "Buffett dies at 96, the Oracle leaves $1.2 trillion Berkshire",
        "body": [
            "Warren Buffett, the investor who built Berkshire Hathaway",
            "from a $20m textile mill into a $1.2tn empire, died",
            "peacefully on Tuesday, the company said. He was 96.",
        ],
        "src": "Berkshire Hathaway / CNN / AP", "label": "CONFIRMED",
        "pin": (-96.0, 41.0),
    },
    {
        "n": 2, "region": "Europe",
        "head": "Russian drones kill 17 in Ukraine, hit German embassy",
        "body": [
            "Swarms of drones struck Kyiv all day, killing eight and",
            "shattering the German embassy's windows, a day after",
            "shrapnel hit the British ambassador's residence.",
        ],
        "src": "Reuters / AP / Zelenskyy", "label": "CONFIRMED",
        "pin": (30.5, 50.4),
    },
    {
        "n": 3, "region": "Asia-Pacific",
        "head": "Kim makes first state visit to China in 44 years",
        "body": [
            "Kim Jong Un arrived in Beijing by armoured train for a",
            "pomp-filled state visit — the first by a North Korean",
            "leader since 1982 — and agreed with Xi to defend",
            "their countries' sovereignty together.",
        ],
        "src": "KCNA via Yonhap / CNA / Al Jazeera", "label": "CONFIRMED",
        "pin": (116.4, 39.9),
    },
]

SECONDARY = [
    {"n": 4, "region": "Americas",
     "head": "Senate passes Epstein files bill II to Trump",
     "body": "Unanimous in the Senate, a day after the House voted 419-4.",
     "src": "AP / CNN / Reuters", "label": "CONFIRMED", "pin": (-77.0, 38.9),
     "icon": "gavel"},
    {"n": 5, "region": "Middle East",
     "head": "Trump clears Syria for US military aid",
     "body": "Dated 20 Nov, published in the Federal Register on 2 Dec.",
     "src": "Reuters / AFP", "label": "OFFICIAL", "pin": (36.3, 33.5),
     "icon": "crate"},
    {"n": 6, "region": "Europe",
     "head": "Michael Caine dies at 93",
     "body": "The two-time Oscar winner died at home in London on Tuesday.",
     "src": "Family via AP / Deadline", "label": "CONFIRMED", "pin": (-0.1, 51.5),
     "icon": "film"},
    {"n": 7, "region": "Asia-Pacific",
     "head": "India votes to expand parliament to 850 seats",
     "body": "Lok Sabha passes bills 363-166; states gain 50% more seats.",
     "src": "Dawn / AFP / News18", "label": "CONFIRMED", "pin": (77.2, 28.6),
     "icon": "parliament"},
    {"n": 8, "region": "Asia-Pacific",
     "head": "Yen breaks 160 to the dollar",
     "body": "Yen touched 160.90, weakest since July; Tokyo warns of action.",
     "src": "Saxo / Reuters", "label": "REPORTED", "pin": (139.7, 35.7),
     "icon": "yen"},
    {"n": 9, "region": "Asia-Pacific",
     "head": "China tested a space weapon in October",
     "body": "Beijing tested a weapon in low orbit in October, Reuters says.",
     "src": "Reuters / Pentagon", "label": "REPORTED", "pin": (100.0, 40.0),
     "icon": "satellite"},
    {"n": 10, "region": "Middle East",
     "head": "Eisenkot close to a government; Trump calls him",
     "body": "Israel's PM-designate is close to a coalition; Trump calls him.",
     "src": "FT / BBC / Reuters", "label": "REPORTED", "pin": (35.2, 31.8),
     "icon": "handshake"},
    {"n": 11, "region": "Americas",
     "head": "Schumer re-elected as Senate Democratic leader",
     "body": "Schumer beats a leadership challenge; returns as majority leader.",
     "src": "AP / Reuters", "label": "REPORTED", "pin": (-77.0, 38.9),
     "icon": "dome"},
    {"n": 12, "region": "Americas",
     "head": "Southern California hit by 1-in-100-year rain",
     "body": "A month of rain in a day brings flash floods and mudslides.",
     "src": "AP / Manila Times", "label": "REPORTED", "pin": (-118.0, 34.0),
     "icon": "rain"},
    {"n": 13, "region": "Europe",
     "head": "NATO aid to Ukraine reaches \u20ac67bn",
     "body": "Allies near a \u20ac70bn goal; a shadow-fleet tanker is boarded.",
     "src": "NATO / Reuters / AFP", "label": "OFFICIAL", "pin": (4.4, 50.8),
     "icon": "shield"},
]

INDEX = [
    (14, "Middle East", "Brent tops $96; three tankers reported hit by mines", "Saxo"),
    (15, "Americas", "US jobs +76,000; JOLTS 7.739m; S&P 500 at 7,404.20", "Saxo"),
    (16, "Americas", "Brazil shrinks 0.4%; Lula names Trabuco finance chief", "One Turn"),
    (17, "Americas", "Ford recalls 800,000 SUVs over carbon monoxide leaks", "One Turn"),
    (18, "Asia-Pacific", "China curbs exports of powerful humanoid robots", "One Turn"),
    (19, "Asia-Pacific", "Australia GDP +0.3% in Q3; growth slows to 1.9%", "Saxo"),
    (20, "Europe", "Eurozone inflation falls to 3.7% in November", "Saxo"),
    (21, "Europe", "Oxford names 'slopaganda' its Word of the Year 2026", "Oxford UP"),
    (22, "Europe", "ESA unveils Gaia Data Release 4 star census", "ESA"),
    (23, "Americas", "Colossal's wolf pack grows to five: Baer and Ghost", "Colossal"),
    (24, "Africa", "DR Congo halts cobalt exports to shore up prices", "Reuters"),
    (25, "Asia-Pacific", "India-NZ 2nd Test drawn; series 0-0, Rahul top player", "Jagran Josh"),
    (26, "Africa", "UN agency stops aid to US deportees in Cameroon", "Manila Times"),
    (27, "Americas", "Bombs shake north-central Mexico in cartel war", "Manila Times"),
    (28, "Americas", "Haiti opens new public hospital, a win over gangs", "Manila Times"),
    (29, "Americas", "NJ man kills two children and an officer, dies", "AP"),
    (30, "Middle East", "Guterres condemns attacks on West Bank churches", "UN / AP"),
    (31, "Africa", "First doses given in an Ebola vaccine trial", "UN / AP"),
    (32, "Americas", "Nvidia's Huang faces Congress over three questions", "Manila Times"),
    (33, "Europe", "Zelenskyy meets US forces chief, warns of new strikes", "Manila Times"),
]

TIMELINE = [
    ("02:50", "Caine's death announced by his family in London"),
    ("07:27", "Kim, Xi agree to jointly defend sovereignty"),
    ("10:00", "German embassy in Kyiv damaged by a drone"),
    ("16:38", "Kyiv toll: 8 dead, dozens hurt, in day-long strikes"),
    ("17:19", "17 killed across Ukraine as strikes widen"),
    ("18:09", "Kharkiv bus station hit: 6 dead, 13 wounded"),
]

NUMBERS = [
    ("96", "Buffett's age"),
    ("17", "killed in Ukraine strikes"),
    ("$1.2TN", "Berkshire's value"),
    ("850", "max Lok Sabha seats"),
    ("160.90", "yen per dollar"),
    ("$96", "Brent crude a barrel"),
]

DATE_CHECK = (
    "DATE CHECK — Drawn 08:05 CST 3 Dec (00:05 UTC), when the day in UTC had barely begun; "
    "these are the stories leading the 3 December news cycle, first reported 1-2 Dec. "
    "LEFT OUT: the Spain election itself (29 Nov — only its 2 Dec follow-ups appear); the Merkury "
    "sinking (22 Nov); the 29 Nov Myanmar strikes; the 28 Nov-1 Dec quakes (L.A. M5.0, Kamchatka M6.7, "
    "Alaska M7.4, Chiapas M6.8). Buffett and Caine died Tue 1 Dec; their deaths lead today's papers. "
    "Drawn entirely with Python and PIL."
)


# ---------------------------------------------------------------- helpers
def find_font(bold=False, serif=False):
    import glob
    cands = []
    if serif:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold
                  else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    else:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
                  else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in cands:
        if os.path.exists(p):
            return p
    return None


def load_fonts():
    from PIL import ImageFont
    out = {}

    def f(key, size, bold=False, serif=False):
        path = find_font(bold, serif)
        try:
            out[key] = ImageFont.truetype(path, size) if path else ImageFont.load_default()
        except Exception:
            out[key] = ImageFont.load_default()

    f("mast", 54, bold=True, serif=True)
    f("head", 16, bold=True, serif=True)
    f("head2", 12, bold=True)
    f("body", 11)
    f("small", 9)
    f("tiny", 8)
    f("num", 22, bold=True)
    f("numlab", 8)
    f("kick", 9, bold=True)
    f("idx", 10)
    f("foot", 9)
    return out


def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def draw_lead_art(draw, box, kind):
    x0, y0, x1, y1 = box
    draw.rectangle(box, outline=RULE, width=1, fill=(238, 233, 218))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == 1:  # Buffett: candlestick chart rising, $1.2TN
        base = y1 - 18
        bars = [22, 30, 26, 40, 36, 52, 48, 66]
        bw = (x1 - x0 - 30) // len(bars)
        for i, h in enumerate(bars):
            bx = x0 + 15 + i * bw
            col = (38, 110, 68) if i % 2 == 0 else (31, 78, 121)
            draw.rectangle([bx, base - h, bx + bw - 6, base], fill=col)
        draw.line([(x0 + 12, base - 34), (x1 - 52, base - 62)], fill=RED, width=2)
        draw.ellipse([x1 - 40, y0 + 8, x1 - 14, y0 + 34], fill=(178, 118, 20))
        text(draw, (x1 - 27, y0 + 21), "$", font=F["num"], fill=(255, 255, 255), anchor="mm")
        text(draw, (x0 + 14, y0 + 10), "BRK  $1.2TN", font=F["kick"], fill=INK)
    elif kind == 2:  # Kyiv: skyline, drones, blasts
        draw.rectangle([x0, y1 - 26, x1, y1], fill=(70, 66, 58))
        for i, (bx, bh) in enumerate([(0, 30), (52, 40), (104, 26), (156, 38), (208, 32), (258, 40)]):
            draw.rectangle([x0 + bx, y1 - 26 - bh, x0 + bx + 42, y1 - 26], fill=(40, 38, 34))
        for dx, dy in [(90, 22), (190, 16), (250, 30)]:
            draw.ellipse([x0 + dx - 3, y0 + dy - 3, x0 + dx + 3, y0 + dy + 3], fill=INK)
            draw.line([(x0 + dx - 10, y0 + dy), (x0 + dx + 10, y0 + dy)], fill=INK, width=1)
        for bx, by, r in [(x0 + 150, y0 + 70, 14), (x0 + 240, y0 + 62, 11)]:
            for k in range(8):
                import math
                a = k * math.pi / 4
                draw.line([(bx, by), (bx + int(r * 1.6 * math.cos(a)),
                                       by + int(r * 1.6 * math.sin(a)))], fill=RED, width=2)
            draw.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=RED)
        text(draw, (x0 + 14, y0 + 10), "KYIV  —  8 DEAD", font=F["kick"], fill=RED)
    else:  # Kim-Xi: two flags and the armoured train
        draw.rectangle([x0, y1 - 30, x1, y1], fill=(120, 116, 106))
        for fx, col in [(x0 + 60, (222, 41, 16)), (x0 + 200, (200, 40, 40))]:
            draw.line([(fx, y0 + 14), (fx, y1 - 30)], fill=INK, width=2)
            draw.polygon([(fx, y0 + 14), (fx + 52, y0 + 24), (fx, y0 + 34)], fill=col)
        draw.rectangle([x0 + 90, y1 - 52, x1 - 90, y1 - 30], fill=(40, 38, 34))
        for wx in range(x0 + 100, x1 - 96, 22):
            draw.rectangle([wx, y1 - 48, wx + 12, y1 - 38], fill=(240, 235, 220))
        draw.line([(x0 + 10, y1 - 28), (x1 - 10, y1 - 28)], fill=INK, width=2)
        text(draw, (x0 + 14, y0 + 8), "BEIJING  —  21-GUN SALUTE", font=F["kick"], fill=INK)


def draw_icon(draw, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "gavel":
        draw.line([(x0 + 6, y1 - 6), (x1 - 6, y0 + 8)], fill=INK, width=3)
        draw.rectangle([x0 + 4, y0 + 6, x0 + 22, y0 + 14], fill=INK)
    elif kind == "crate":
        draw.rectangle([x0 + 6, y0 + 8, x1 - 6, y1 - 6], outline=INK, width=2)
        draw.line([(x0 + 6, y0 + 8), (x1 - 6, y1 - 6)], fill=INK, width=1)
        draw.line([(x1 - 6, y0 + 8), (x0 + 6, y1 - 6)], fill=INK, width=1)
    elif kind == "film":
        draw.rectangle([x0 + 4, y0 + 6, x1 - 4, y1 - 6], outline=INK, width=2)
        for fx in (x0 + 10, x1 - 14):
            for fy in (y0 + 10, cy - 2, y1 - 14):
                draw.rectangle([fx, fy, fx + 4, fy + 4], fill=INK)
    elif kind == "parliament":
        draw.polygon([(cx, y0 + 4), (x1 - 4, y0 + 16), (x0 + 4, y0 + 16)], fill=INK)
        for px in range(x0 + 8, x1 - 8, 8):
            draw.line([(px, y0 + 18), (px, y1 - 6)], fill=INK, width=2)
        draw.line([(x0 + 4, y1 - 6), (x1 - 4, y1 - 6)], fill=INK, width=2)
    elif kind == "yen":
        text(draw, (cx, cy), "\u00a5", font=F["num"], fill=INK, anchor="mm")
    elif kind == "satellite":
        draw.rectangle([cx - 8, cy - 6, cx + 8, cy + 6], fill=INK)
        draw.line([(cx - 20, cy - 10), (cx - 8, cy - 2)], fill=INK, width=3)
        draw.line([(cx + 8, cy + 2), (cx + 20, cy + 10)], fill=INK, width=3)
        draw.line([(cx, cy - 6), (cx + 6, cy - 16)], fill=INK, width=2)
    elif kind == "handshake":
        draw.line([(x0 + 4, cy), (cx - 4, cy - 8)], fill=INK, width=2)
        draw.line([(x1 - 4, cy), (cx + 4, cy - 8)], fill=INK, width=2)
        draw.line([(cx - 4, cy - 8), (cx + 4, cy - 8)], fill=INK, width=2)
        draw.line([(cx - 8, cy + 8), (cx + 8, cy + 8)], fill=INK, width=2)
    elif kind == "dome":
        draw.arc([cx - 12, y0 + 2, cx + 12, y0 + 22], 180, 360, fill=INK, width=2)
        draw.rectangle([x0 + 6, y0 + 18, x1 - 6, y1 - 6], outline=INK, width=2)
    elif kind == "rain":
        draw.ellipse([x0 + 6, y0 + 4, x0 + 26, y0 + 16], fill=BLUE)
        draw.ellipse([x0 + 16, y0 + 2, x0 + 34, y0 + 16], fill=BLUE)
        for rx in (x0 + 10, x0 + 20, x0 + 30):
            draw.line([(rx, y0 + 20), (rx - 3, y0 + 28)], fill=BLUE, width=2)
    elif kind == "shield":
        draw.polygon([(cx, y0 + 4), (x1 - 4, y0 + 10), (x1 - 4, y1 - 10),
                      (cx, y1 - 4), (x0 + 4, y1 - 10), (x0 + 4, y0 + 10)], fill=BLUE)
        draw.text((cx, cy), "*", font=F["head2"], fill=(255, 255, 255), anchor="mm")


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, outline=RULE, width=1, fill=(233, 228, 212))
    mx, my = x0, y0
    mw, mh = x1 - x0, y1 - y0

    def pt(lon, lat):
        return (mx + (lon + 180.0) / 360.0 * mw,
                my + (90.0 - lat) / 180.0 * mh)

    def land(poly, fill=(198, 190, 168)):
        draw.polygon([pt(*p) for p in poly], fill=fill, outline=(150, 142, 122))

    land([(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-60, 72), (-55, 60),
          (-70, 45), (-80, 32), (-95, 20), (-105, 22), (-118, 32), (-125, 48),
          (-150, 60), (-168, 66)])  # North America
    land([(-80, 10), (-60, 8), (-35, -5), (-40, -25), (-55, -35), (-70, -40),
          (-75, -20), (-80, 10)])  # South America
    land([(-10, 36), (-10, 50), (0, 58), (10, 58), (20, 55), (30, 60),
          (40, 58), (30, 45), (20, 40), (10, 38), (-5, 36)])  # Europe
    land([(-10, 35), (10, 35), (30, 32), (35, 12), (45, 10), (50, -5),
          (40, -20), (30, -35), (15, -35), (10, -15), (-5, 5), (-15, 15),
          (-10, 35)])  # Africa
    land([(40, 70), (60, 75), (100, 77), (140, 72), (170, 66), (180, 60),
          (160, 55), (140, 40), (130, 32), (120, 25), (105, 10), (95, 8),
          (80, 8), (70, 20), (60, 25), (45, 30), (40, 45), (40, 70)])  # Asia
    land([(113, -22), (125, -14), (142, -11), (150, -22), (150, -37),
          (140, -38), (130, -32), (115, -33), (113, -22)])  # Australia
    text(draw, (x0 + 8, y0 + 6), "WORLD MAP — PINS 1-13", font=F["kick"], fill=INK)
    for s in LEADS + SECONDARY:
        px, py = pt(*s["pin"])
        # nudge overlapping pins apart
        nudges = {1: (0, 0), 4: (7, 8), 11: (-7, -8), 5: (9, 3), 10: (-9, 7),
                  6: (-9, -5), 13: (7, -3), 2: (8, 5), 3: (0, 0), 9: (-11, 5)}
        dx, dy = nudges.get(s["n"], (0, 0))
        px, py = px + dx, py + dy
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255))
        text(draw, (px, py), str(s["n"]), font=F["tiny"], fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- render
def render():
    from PIL import Image, ImageDraw
    global F
    F = load_fonts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    X0, X1 = 24, 1000
    CW = X1 - X0

    # ---- masthead
    d.line([(X0, 10), (X1, 10)], fill=RULE, width=2)
    text(d, (512, 16), "THE WORLD IN ONE DAY", font=F["mast"], fill=INK, anchor="ma")
    text(d, (X0, 76), "THURSDAY, 3 DECEMBER 2026", font=F["kick"], fill=INK)
    text(d, (512, 76), "THE DAY'S NEWS IN ONE PAGE", font=F["kick"], fill=GREY, anchor="ma")
    d.rectangle([X1 - 118, 68, X1, 88], fill=RED)
    text(d, (X1 - 59, 78), "33 STORIES", font=F["kick"], fill=(255, 255, 255), anchor="mm")
    d.line([(X0, 94), (X1, 94)], fill=RULE, width=2)
    d.line([(X0, 98), (X1, 98)], fill=RULE, width=1)

    # ---- UTC timeline strip
    y = 106
    text(d, (X0, y), "UTC TIMELINE — 2 DECEMBER", font=F["kick"], fill=BLUE)
    y += 16
    cell = CW // 6
    for i, (t, s) in enumerate(TIMELINE):
        cx = X0 + i * cell
        text(d, (cx, y), t, font=F["kick"], fill=RED)
        lines = wrap(d, s, F["small"], cell - 10)
        for j, ln in enumerate(lines[:2]):
            text(d, (cx, y + 13 + j * 11), ln, font=F["small"], fill=INK)
    d.line([(X0, 168), (X1, 168)], fill=RULE, width=1)

    # ---- numbers bar
    y = 176
    cell = CW // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = X0 + i * cell
        text(d, (cx + cell // 2, y), num, font=F["num"], fill=INK, anchor="ma")
        text(d, (cx + cell // 2, y + 26), lab, font=F["numlab"], fill=GREY, anchor="ma")
        if i:
            d.line([(cx, y + 2), (cx, y + 36)], fill=LIGHT, width=1)
    d.line([(X0, 216), (X1, 216)], fill=RULE, width=1)

    # ---- region colour bar
    y = 224
    counts = {}
    for s in LEADS + SECONDARY:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for n, r, _, _ in INDEX:
        counts[r] = counts.get(r, 0) + 1
    total = sum(counts.values())
    rx = X0
    order = ["Europe", "Middle East", "Asia-Pacific", "Americas", "Africa"]
    for r in order:
        wseg = CW * counts[r] // total
        d.rectangle([rx, y, rx + wseg, y + 16], fill=REGION_COLORS[r])
        lab = "%s %d" % (r.upper(), counts[r])
        text(d, (rx + wseg // 2, y + 8), lab, font=F["tiny"],
             fill=(255, 255, 255), anchor="mm")
        rx += wseg
    d.line([(X0, 248), (X1, 248)], fill=RULE, width=1)

    # ---- 3 lead stories
    y = 258
    colw = (CW - 2 * 12) // 3
    for i, s in enumerate(LEADS):
        cx = X0 + i * (colw + 12)
        text(d, (cx, y), "%d  %s" % (s["n"], s["region"].upper()),
             font=F["kick"], fill=REGION_COLORS[s["region"]])
        text(d, (cx + colw, y), s["label"], font=F["kick"], fill=RED, anchor="ra")
        hy = y + 15
        lines = wrap(d, s["head"], F["head"], colw)
        for j, ln in enumerate(lines[:3]):
            text(d, (cx, hy + j * 19), ln, font=F["head"], fill=INK)
        by = hy + 19 * min(len(lines), 3) + 4
        for j, ln in enumerate(s["body"]):
            text(d, (cx, by + j * 14), ln, font=F["body"], fill=INK)
        ay = by + 14 * len(s["body"]) + 8
        draw_lead_art(d, (cx, ay, cx + colw, ay + 96), s["n"])
        sy = ay + 96 + 7
        text(d, (cx, sy), "Source: " + s["src"], font=F["tiny"], fill=GREY)
        text(d, (cx, sy + 11), "Illustration drawn with PIL", font=F["tiny"], fill=GREY)
    d.line([(X0, 500), (X1, 500)], fill=RULE, width=1)

    # ---- secondary grid 5 x 2
    y = 510
    scol = (CW - 4 * 8) // 5
    srow = 92
    for i, s in enumerate(SECONDARY):
        cx = X0 + (i % 5) * (scol + 8)
        cy = y + (i // 5) * (srow + 6)
        d.rectangle([cx, cy, cx + scol, cy + srow], outline=LIGHT, width=1)
        text(d, (cx + 6, cy + 5), "%d" % s["n"], font=F["head2"], fill=RED)
        text(d, (cx + scol - 6, cy + 5), s["label"], font=F["tiny"], fill=RED, anchor="ra")
        lines = wrap(d, s["head"], F["head2"], scol - 54)
        for j, ln in enumerate(lines[:2]):
            text(d, (cx + 6, cy + 20 + j * 14), ln, font=F["head2"], fill=INK)
        draw_icon(d, (cx + scol - 44, cy + 18, cx + scol - 6, cy + 48), s["icon"])
        by = cy + 20 + 14 * min(len(lines), 2) + 2
        blines = wrap(d, s["body"], F["small"], scol - 12)
        for j, ln in enumerate(blines[:2]):
            text(d, (cx + 6, by + j * 11), ln, font=F["small"], fill=INK)
        text(d, (cx + 6, cy + srow - 12), "Source: " + s["src"],
             font=F["tiny"], fill=GREY)
    d.line([(X0, 706), (X1, 706)], fill=RULE, width=1)

    # ---- map + index
    y = 716
    mapw, maph = 300, 208
    draw_map(d, (X0, y, X0 + mapw, y + maph))
    text(d, (X0, y + maph + 6), "Pins 1-13 mark the lead and",
         font=F["tiny"], fill=GREY)
    text(d, (X0, y + maph + 17), "secondary stories above.",
         font=F["tiny"], fill=GREY)
    ix = X0 + mapw + 16
    iw = X1 - ix
    text(d, (ix, y), "ALSO ON 3 DECEMBER — 20 MORE STORIES",
         font=F["kick"], fill=INK)
    colw2 = (iw - 16) // 2
    half = (len(INDEX) + 1) // 2
    for ci in range(2):
        cx = ix + ci * (colw2 + 16)
        for j, item in enumerate(INDEX[ci * half:(ci + 1) * half]):
            n, r, head, src = item
            ly = y + 18 + j * 20
            d.ellipse([cx, ly + 2, cx + 6, ly + 8], fill=REGION_COLORS[r])
            line = "%d. %s" % (n, head)
            while d.textlength(line, font=F["idx"]) > colw2 - 10 and " " in line:
                line = line.rsplit(" ", 1)[0] + "\u2026"
            text(d, (cx + 10, ly), line, font=F["idx"], fill=INK)
    d.line([(X0, 952), (X1, 952)], fill=RULE, width=1)

    # ---- DATE CHECK footer
    y = 960
    lines = wrap(d, DATE_CHECK, F["foot"], CW)
    for j, ln in enumerate(lines):
        text(d, (X0, y + j * 12), ln, font=F["foot"], fill=INK)
    fy = y + 12 * len(lines) + 4
    text(d, (512, fy), "THE WORLD IN ONE DAY  •  3 DECEMBER 2026  •  DRAWN ENTIRELY WITH PYTHON AND PIL",
         font=F["tiny"], fill=GREY, anchor="ma")
    return img


def output_path():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return os.path.join(env, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def main():
    out = output_path()
    try:
        from PIL import Image  # noqa: F401  (lazy import)
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "entry.png")
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        shutil.copyfile(src, out)
        return 0
    try:
        img = render()
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "entry.png")
        if os.path.exists(src):
            os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
            shutil.copyfile(src, out)
            return 0
        raise
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
