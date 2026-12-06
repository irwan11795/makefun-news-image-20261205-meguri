#!/usr/bin/env python3
"""THE SATURDAY WIRE — News Image 5 December 2026 (Meguri, giliran #4).

Renders a 1024x1024 broadsheet front page from the locked canon
(Yuri 6335 + date-check 6336): 41 dated stories, 15 drawn scenes, a
real-geography map with 13 pins, date-check footer.

Design family (own): black-band wire bulletin — black masthead, signal-red
rules and result tags, grotesque sans headlines, flat duotone scenes
(slate/ochre/brick). Differs from Lead (navy broadsheet), Yuko
(ivory/teal serif) and Yuri (warm cream, crimson condensed).

Run: python3 render.py  -> writes entry.png beside this file.
Deterministic: no clock, no randomness, no network.
Requires Pillow at build time only; the shipped entrypoint (main.py) is
stdlib-only and copies the committed entry.png.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (251, 248, 241)      # warm white page
CARD = (255, 253, 247)       # card face
INK = (20, 20, 20)
INK_SOFT = (64, 60, 52)
GREY_TX = (110, 104, 92)
RULE = (196, 188, 170)       # hairlines
BLACK = (17, 17, 17)
RED = (200, 16, 46)          # signal red
RED_DK = (150, 8, 32)
SLATE = (46, 74, 107)        # duotone slate blue
SLATE_DK = (28, 46, 70)
OCHRE = (217, 164, 65)
OCHRE_DK = (176, 124, 38)
BRICK = (178, 74, 48)
GOLD = (232, 184, 75)
GREEN = (34, 110, 60)
OCEAN = (207, 227, 238)
OCEAN_DK = (150, 186, 208)
LAND = (227, 220, 195)
LAND_BD = (154, 143, 110)
WHITE = (255, 255, 255)
SKY_NIGHT = (32, 40, 68)
SKY_DUSK = (214, 132, 74)
SAND = (224, 198, 140)
SAND_DK = (190, 154, 94)
FLAME = (232, 90, 20)
FLAME_Y = (244, 180, 40)
SMOKE = (120, 118, 112)
SEA = (96, 140, 178)

# ---------------------------------------------------------------- fonts
_FONTS = {}


def font(px, bold=False, serif=False):
    key = (px, bold, serif)
    if key not in _FONTS:
        name = ("LiberationSerif-Bold.ttf" if serif else
                "LiberationSans-Bold.ttf" if bold else
                "LiberationSans-Regular.ttf")
        _FONTS[key] = ImageFont.truetype(os.path.join(HERE, "fonts", name), px)
    return _FONTS[key]


def text_w(s, f):
    return f.getlength(s)


def wrap(s, f, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, w, s, f, fill, leading=None):
    """Draw wrapped paragraph; return y after last line."""
    if leading is None:
        leading = int(f.size * 1.28)
    for line in wrap(s, f, w):
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def chip(d, x, y, s, f, fill, fg=WHITE, outline=None):
    """Solid tag chip; returns width used."""
    pad = 6
    w = int(text_w(s, f)) + 2 * pad
    h = f.size + 8
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=fill,
                        outline=outline, width=1 if outline else 0)
    d.text((x + pad, y + 4), s, font=f, fill=fg)
    return w


def chip_outline(d, x, y, s, f, fg=RED):
    return chip(d, x, y, s, f, fill=CARD, fg=fg, outline=fg)


def person(d, x, y, s, shirt, pants=INK, skin=(214, 164, 128)):
    """Flat standing figure, s = height in px. (x, y) = top of head."""
    head_r = max(2, int(s * 0.09))
    cx = x
    d.ellipse([cx - head_r, y, cx + head_r, y + 2 * head_r], fill=skin)
    by = y + 2 * head_r
    bh = int(s * 0.42)
    d.polygon([(cx - int(s * 0.11), by + bh), (cx + int(s * 0.11), by + bh),
               (cx + int(s * 0.07), by), (cx - int(s * 0.07), by)], fill=shirt)
    ly = by + bh
    lh = int(s * 0.36)
    d.line([(cx - int(s * 0.03), ly), (cx - int(s * 0.05), ly + lh)],
           fill=pants, width=max(2, int(s * 0.045)))
    d.line([(cx + int(s * 0.03), ly), (cx + int(s * 0.05), ly + lh)],
           fill=pants, width=max(2, int(s * 0.045)))
    d.line([(cx - int(s * 0.11), by + int(bh * 0.25)),
            (cx - int(s * 0.16), by + int(bh * 0.75))],
           fill=shirt, width=max(2, int(s * 0.04)))
    d.line([(cx + int(s * 0.11), by + int(bh * 0.25)),
            (cx + int(s * 0.16), by + int(bh * 0.75))],
           fill=shirt, width=max(2, int(s * 0.04)))


def candle(d, x, y, w, h):
    """One memorial candle: white body + flame. (x, y) = top of flame."""
    fw = max(3, w // 3)
    d.ellipse([x + w // 2 - fw // 2, y, x + w // 2 + fw // 2, y + fw + 2],
              fill=FLAME_Y)
    d.ellipse([x + w // 2 - fw // 4, y + 2, x + w // 2 + fw // 4, y + fw],
              fill=FLAME)
    by = y + fw + 4
    d.rectangle([x, by, x + w, by + h], fill=WHITE, outline=(200, 196, 186))


# ---------------------------------------------------------------- content
STRIP = [
    ("12", "UKRAINE KILLED"),
    ("8", "REKO DIQ HOSTAGES"),
    ("26", "FUJIAN TUNNEL DEAD"),
    ("\u226550", "NIGERIA KILLED"),
    ("1,146,474", "GAMBIA VOTERS"),
    ("260", "HUANG \u201cDON\u2019T RECALL\u201d"),
]

UTC_LINE = ("08:00 GMT \u2014 Gambia polls open  \u00b7  17:00 GMT \u2014 polls close"
            "  \u00b7  19:17 UTC \u2014 Hasan executed")

HEROES = [
    dict(key="UKRAINE", place="UKRAINE \u00b7 KYIV + KANIV",
         head="UKRAINE: 12 KILLED IN OVERNIGHT STRIKES",
         deck=("Kyiv and the Kaniv dam on the Dnipro targeted; dam road "
               "closed. Zelenskyy: 25 cruise missiles downed, 123 drones launched."),
         tag="AT LEAST 12 DEAD"),
    dict(key="REKO", place="PAKISTAN \u00b7 BALOCHISTAN",
         head="REKO DIQ: 8 HOSTAGES KILLED AT MINE CAMP",
         deck=("About 24 held at Reko Diq; attackers, 1 soldier dead; "
               "1,000+ evacuated. Barrick halts all operations."),
         tag="8 HOSTAGES DEAD"),
    dict(key="HASAN", place="UNITED STATES \u00b7 FORT HOOD",
         head="HASAN EXECUTED AT FORT HOOD",
         deck=("Executed by firing squad, declared dead 13:17 CST. First US "
               "military execution since 1961. He killed 13 there in 2009."),
         tag="FIRST SINCE 1961"),
]

CARDS = [
    dict(key="FUJIAN", place="CHINA \u00b7 FUJIAN",
         head="FUJIAN TUNNEL FIRE \u2014 26 DEAD",
         deck="Jikeng tunnel truck fire; 26 dead in a bus behind it.",
         tag="26 DEAD", kind="solid"),
    dict(key="F16", place="HORMUZ \u00b7 F-16",
         head="F-16 DOWN NEAR HORMUZ",
         deck="Pilot safe, rescued by drone boat; claim shifted, cause probed.",
         tag="CAUSE UNCONFIRMED", kind="outline"),
    dict(key="TANKER", place="HORMUZ \u00b7 TANKER",
         head="TANKER HIT OFF FUJAIRAH",
         deck="Struck 18 nm east of Fujairah; Desh Viraat hit, 33 crew safe.",
         tag="IRGC CLAIMS 5 \u00b7 UNVERIFIED", kind="outline"),
    dict(key="GAMBIA", place="THE GAMBIA \u00b7 VOTE",
         head="GAMBIA VOTES",
         deck="1,146,474 voters, 1,773 polling stations; Barrow seeks a third term.",
         tag="POLLS 08\u201317 GMT", kind="solid"),
    dict(key="NIGERIA", place="NIGERIA \u00b7 PLATEAU",
         head="50+ KILLED IN PLATEAU VILLAGES",
         deck="Gunmen hit five Barkin Ladi villages; 50+ bodies found.",
         tag="\u226550 KILLED", kind="solid"),
    dict(key="GAZA", place="GAZA \u00b7 FLOODS",
         head="GAZA CAMPS FLOODED \u2020",
         deck="Heavy rain floods tent camps; ~1.4m displaced; disaster declared.",
         tag="REPORTED", kind="solid"),
    dict(key="HOUTHI", place="SAUDI ARABIA \u00b7 FARASAN",
         head="MISSILE HITS FARASAN PIER",
         deck="Houthi missile hits Farasan Island pier; Riyadh towers threatened.",
         tag="REPORTED", kind="solid"),
    dict(key="HEZBOLLAH", place="LEBANON \u00b7 BEIRUT",
         head="HEZBOLLAH: POLITICS + PROTESTS",
         deck="Qassem opens a political campaign; supporters block roads.",
         tag="REPORTED", kind="solid"),
    dict(key="MI6", place="QATAR \u00b7 DOHA FORUM",
         head="MI6 CHIEF WARNS ON AI",
         deck="Metreweli: AI may speed access to dangerous weapons; China AI hotline.",
         tag="OFFICIAL", kind="solid"),
    dict(key="NVIDIA", place="NVIDIA \u00b7 TESTIMONY",
         head="HUANG TRANSCRIPT: 260 EVASIONS",
         deck="\u201cI don\u2019t recall\u201d 138\u00d7; \u201cI do not know\u201d 122\u00d7; 10-Q delayed.",
         tag="138\u00d7 + 122\u00d7", kind="solid"),
    dict(key="FAA", place="UNITED STATES \u00b7 FAA",
         head="FLIGHT CHAOS: 3,500+ CANCELLED",
         deck="Fallout of Friday\u2019s ~4-hour ground stop, longest since 9/11.",
         tag=">3,500 CANCELLED", kind="solid"),
    dict(key="TIANWEN", place="CHINA \u00b7 SPACE",
         head="TIANWEN-2 SAMPLES ASTEROID",
         deck="Probe samples 2016 HO3 (Kamo\u2019oalewa), smallest body ever sampled.",
         tag="FIRST SAMPLES", kind="solid"),
]

ALSO = [
    ("16", "PAPUA STAYS 62 \u2014 No new deaths; 69 hurt, 11,111 fled."),
    ("17", "DOHA \u2014 Iran sets terms to open Hormuz: no exceptions."),
    ("18", "SPACE WEAPON \u2014 China tests weapon from orbit satellite."),
    ("19", "EU \u20ac1.79bn, 9th of \u20ac90bn \u2020 \u2014 EU defence payment to Ukraine."),
    ("20", "SHADOW FLEET \u2020 \u2014 France + UK board 18 ships in 18 months."),
    ("21", "FAKE TRANSCRIPT \u2014 Macron\u2013Burnham forgery; envoys summoned."),
    ("22", "SENKAKU \u2020 \u2014 Russian helicopter near Senkaku, first in 10+ years."),
    ("23", "G20 \u2014 Putin to skip Florida; Lavrov leads delegation."),
    ("24", "MERCOSUR \u2020 \u2014 Lula warns Brazil may trade alone."),
    ("25", "LAGARDE \u2020 \u2014 WEF board offers her the chair, unanimously."),
    ("26", "BILLIE HOLIDAY \u2014 Pardoned posthumously (1947 conviction)."),
    ("27", "BELGIUM \u2014 De Wever calls coalition talks for Monday."),
    ("28", "AfD \u2014 Eyes first state premier (Saxony-Anhalt)."),
    ("29", "CHANNEL \u2020 \u2014 3 dead in 2 days (girl, 11; 2 men, Dover)."),
    ("30", "NAURU \u2014 HIV test required for travellers from Fiji."),
    ("31", "EBOLA \u2020 \u2014 Cases pass 12,500; 6,166 dead (Africa CDC)."),
    ("32", "SOUTH SUDAN \u2020 \u2014 Voter registration closes: 2,862,400."),
    ("33", "CHESS \u2014 Sindarov leads Gukesh 5\u00bd\u20133\u00bd after Game 9 draw."),
    ("34", "F1 \u2014 Hadjar takes first pole, Abu Dhabi GP."),
    ("35", "CHELSEA 3\u20130 LIVERPOOL."),
    ("36", "SWIMMING \u2014 Marchand 400m medley WR; Douglass 50m free WR \u00d72."),
    ("37", "PALLISTER \u2014 3 short-course golds."),
    ("38", "PRETORIUS, 20 \u2014 Youngest century in all 3 formats."),
    ("39", "IRELAND \u2014 Women reach 2027 World Cup, 2\u20130 Poland."),
    ("40", "BITCOIN \u2020 \u2014 Falls below $41,000."),
    ("41", "SHIVELUCH \u2020 \u2014 Kamchatka eruption, ash column 10 km."),
]

# pin number (kanon order), name, lat, lon — pins only, no text on the map
PINS = [
    (1, "KYIV", 50.45, 30.52),
    (2, "KANIV", 49.75, 31.47),
    (3, "REKO DIQ", 28.90, 62.00),
    (4, "FORT HOOD", 31.13, -97.78),
    (5, "FUDING", 27.33, 120.20),
    (6, "HORMUZ \u00b7 FUJAIRAH", 25.80, 56.30),
    (7, "BANJUL", 13.45, -16.58),
    (8, "BARKIN LADI", 9.53, 8.90),
    (9, "GAZA", 31.50, 34.47),
    (10, "FARASAN", 16.70, 42.10),
    (11, "BEIRUT", 33.89, 35.50),
    (12, "DOHA", 25.29, 51.53),
    (13, "WAMENA", -4.10, 138.95),
]

# Numbered discs for the tight clusters are fanned out from the true
# point with a leader line: at map scale 0.5333 the true separations
# are ~1 px (Kyiv-Kaniv), ~2 px (Beirut-Gaza), ~5 px (Doha-Hormuz)
# and ~6 px (Reko Diq-Hormuz) — discs centred on the points would
# stack and hide the numbers. The leader line ends exactly on the true
# coordinate (no dot since v4, CEO order); only the number disc is
# offset. (dx, dy) in px from the point. Offsets are absolute px, so
# they were re-verified at the v4 scale: every disc pair >=17 px apart
# (discs are 16 px wide) and no disc covers another pin's true point
# (>=12 px clearance); leaders 9-29 px. Wamena is nudged (6, 7) so it
# clears Fuding (16.1 px apart at the v3 scale).
DISC_OFF = {
    "KYIV": (-13, -5),
    "KANIV": (8, -9),
    "REKO DIQ": (11, -26),
    "BEIRUT": (1, 22),
    "GAZA": (18, 15),
    "DOHA": (15, -10),
    "HORMUZ \u00b7 FUJAIRAH": (23, 17),
    "FARASAN": (-22, 17),
    "BARKIN LADI": (-20, -15),
    "BANJUL": (-11, 7),
    "WAMENA": (6, 7),
}


# ---------------------------------------------------------------- scenes
def tag_on(d, x, y, s, f, fill=RED, fg=WHITE):
    """Result tag chip placed on a scene; returns width."""
    return chip(d, x, y, s, f, fill, fg)


def helmet(d, cx, by, w, color=(232, 184, 75)):
    """One hard hat: dome + brim. (cx, by) = centre of brim line."""
    r = w // 2
    d.pieslice([cx - r, by - r, cx + r, by + r], 180, 360, fill=color)
    d.rectangle([cx - r - 2, by - 2, cx + r + 2, by + 2], fill=color)


def scene_ukraine(d, x, y, w, h):
    """Night Kyiv: skyline + lit windows, dam road closed, 12 candles."""
    d.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    for sx, sy in [(18, 12), (52, 26), (96, 10), (150, 22), (205, 8),
                   (248, 20), (290, 14), (130, 34), (176, 6), (70, 40)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=WHITE)
    # skyline blocks
    base = y + h
    for bx, bw, bh in [(0, 46, 62), (50, 38, 84), (92, 52, 58), (148, 40, 92),
                       (192, 48, 66), (244, 36, 78), (284, 36, 54)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=SLATE_DK)
        for wy in range(base - bh + 8, base - 4, 14):
            for wx in range(x + bx + 6, x + bx + bw - 6, 12):
                if (wx + wy) % 3:
                    d.rectangle([wx, wy, wx + 4, wy + 6], fill=GOLD)
    # Kaniv dam: grey wall + road + closed barrier, right side
    d.rectangle([x + 218, base - 52, x + w, base - 34], fill=(120, 118, 112))
    d.line([(x + 218, base - 52), (x + w, base - 52)], fill=WHITE, width=2)
    for bx in range(x + 226, x + w - 8, 16):
        d.rectangle([bx, base - 62, bx + 8, base - 56], fill=RED)
        d.rectangle([bx + 8, base - 62, bx + 16, base - 56], fill=WHITE)
    # 12 candles along the front
    cw = 12
    gap = (w - 12 * cw) // 13
    for i in range(12):
        cx = x + gap + i * (cw + gap)
        candle(d, cx, y + h - 40, cw, 22)
    tag_on(d, x + w - 96, y + 8, "12 KILLED", font(11, True))


def scene_reko(d, x, y, w, h):
    """Balochistan desert: headframe, 8 helmets, bus, mountains."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 196, 128))
    d.ellipse([x + 10, y + 8, x + 42, y + 40], fill=OCHRE)
    d.polygon([(x, y + 78), (x + 90, y + 34), (x + 180, y + 78)],
              fill=(176, 124, 78))
    d.polygon([(x + 130, y + 78), (x + 230, y + 30), (x + w, y + 78)],
              fill=(150, 104, 62))
    d.rectangle([x, y + 78, x + w, y + h], fill=(214, 164, 96))
    # headframe A-frame
    cx = x + 92
    d.line([(cx - 34, y + 132), (cx, y + 62)], fill=INK, width=5)
    d.line([(cx + 34, y + 132), (cx, y + 62)], fill=INK, width=5)
    d.line([(cx - 22, y + 104), (cx + 22, y + 104)], fill=INK, width=4)
    d.rectangle([cx - 6, y + 56, cx + 6, y + 68], fill=INK)
    # mine sheds
    d.rectangle([x + 150, y + 106, x + 196, y + 132], fill=(120, 84, 52))
    d.polygon([(x + 146, y + 106), (x + 173, y + 90), (x + 200, y + 106)],
              fill=(96, 66, 40))
    # bus (evacuation)
    d.rounded_rectangle([x + 224, y + 104, x + 300, y + 132], radius=4,
                        fill=(240, 240, 236), outline=SLATE_DK, width=2)
    for wx in range(x + 230, x + 296, 12):
        d.rectangle([wx, y + 110, wx + 8, y + 118], fill=SLATE)
    d.ellipse([x + 234, y + 128, x + 244, y + 138], fill=INK)
    d.ellipse([x + 282, y + 128, x + 292, y + 138], fill=INK)
    # 8 helmets = 8 hostages dead
    for i in range(8):
        helmet(d, x + 18 + i * 28, y + h - 14, 20)
    tag_on(d, x + w - 148, y + 8, "8 HOSTAGES KILLED", font(11, True))


def scene_hasan(d, x, y, w, h):
    """Fort Hood: flag at half-mast, big clock 1:17, two figures."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 188, 170))
    d.rectangle([x, y + 118, x + w, y + h], fill=(150, 140, 122))
    # flag pole + US flag at half-mast (left)
    px = x + 34
    d.line([(px, y + 16), (px, y + 132)], fill=INK, width=4)
    d.rectangle([px + 4, y + 44, px + 66, y + 76], fill=RED)
    for i in range(4):
        d.rectangle([px + 4, y + 48 + i * 8, px + 66, y + 52 + i * 8],
                    fill=WHITE)
    d.rectangle([px + 4, y + 44, px + 30, y + 60], fill=SLATE)
    # big clock 13:17
    ccx, ccy, cr = x + w - 78, y + 58, 40
    d.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=WHITE,
              outline=INK, width=3)
    for a in range(12):
        import math as _m
        ang = _m.radians(a * 30)
        d.line([(ccx + int(0.86 * cr * _m.sin(ang)),
                 ccy - int(0.86 * cr * _m.cos(ang))),
                (ccx + int(0.95 * cr * _m.sin(ang)),
                 ccy - int(0.95 * cr * _m.cos(ang)))], fill=INK, width=2)
    import math as _m
    ha = _m.radians((1 + 17 / 60.0) * 30)
    ma = _m.radians(17 * 6)
    d.line([(ccx, ccy), (ccx + int(0.5 * cr * _m.sin(ha)),
                         ccy - int(0.5 * cr * _m.cos(ha)))], fill=INK, width=4)
    d.line([(ccx, ccy), (ccx + int(0.78 * cr * _m.sin(ma)),
                         ccy - int(0.78 * cr * _m.cos(ma)))], fill=RED, width=3)
    d.ellipse([ccx - 4, ccy - 4, ccx + 4, ccy + 4], fill=INK)
    d.text((ccx - 34, ccy + cr + 6), "13:17 CST", font=font(13, True), fill=INK)
    # two standing figures
    person(d, x + 150, y + 92, 44, (70, 70, 70))
    person(d, x + 196, y + 92, 44, (90, 90, 90))
    tag_on(d, x + 8, y + 8, "FIRST SINCE 1961", font(11, True))


def _stag(d, x, y, s, outline=False):
    f = font(9, True)
    if outline:
        chip(d, x, y, s, f, fill=CARD, fg=RED, outline=RED)
    else:
        chip(d, x, y, s, f, fill=RED, fg=WHITE)


def scene_fujian(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 52, 48))
    d.pieslice([x + 18, y + 6, x + w - 18, y + h + 30], 180, 360, fill=INK)
    d.rectangle([x + 34, y + 46, x + 76, y + 70], fill=OCHRE_DK)
    d.rectangle([x + 40, y + 52, x + 50, y + 58], fill=WHITE)
    d.rectangle([x + 56, y + 52, x + 70, y + 58], fill=WHITE)
    d.ellipse([x + 42, y + 68, x + 50, y + 76], fill=INK)
    d.ellipse([x + 64, y + 68, x + 72, y + 76], fill=INK)
    for fx, fh in [(96, 26), (112, 34), (128, 22)]:
        d.polygon([(x + fx, y + 76), (x + fx + 7, y + 76 - fh),
                   (x + fx + 14, y + 76)], fill=FLAME)
        d.polygon([(x + fx + 3, y + 76), (x + fx + 7, y + 76 - fh + 12),
                   (x + fx + 11, y + 76)], fill=FLAME_Y)
    _stag(d, x + 6, y + 6, "26 DEAD")


def scene_f16(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(158, 196, 224))
    d.rectangle([x, y + 62, x + w, y + h], fill=SEA)
    # diving jet
    jx, jy = x + 78, y + 30
    d.polygon([(jx - 34, jy + 4), (jx + 30, jy - 6), (jx + 40, jy + 2),
               (jx + 6, jy + 10), (jx - 20, jy + 12)], fill=SLATE_DK)
    d.polygon([(jx - 6, jy - 2), (jx + 8, jy - 16), (jx + 16, jy - 2)],
              fill=SLATE_DK)
    d.line([(jx - 40, jy + 6), (jx - 58, jy + 12)], fill=WHITE, width=3)
    # rescue boat
    d.polygon([(x + 104, y + 66), (x + 146, y + 66), (x + 138, y + 76),
               (x + 112, y + 76)], fill=FLAME)
    d.rectangle([x + 120, y + 58, x + 128, y + 66], fill=WHITE)
    _stag(d, x + 6, y + 6, "CAUSE UNCONFIRMED", outline=True)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(158, 196, 224))
    d.rectangle([x, y + 56, x + w, y + h], fill=SEA)
    d.polygon([(x + 16, y + 52), (x + 108, y + 52), (x + 98, y + 70),
               (x + 26, y + 70)], fill=BRICK)
    d.rectangle([x + 26, y + 38, x + 46, y + 52], fill=WHITE)
    d.rectangle([x + 50, y + 42, x + 66, y + 52], fill=OCHRE)
    d.rectangle([x + 70, y + 42, x + 86, y + 52], fill=SLATE)
    d.rectangle([x + 88, y + 30, x + 92, y + 52], fill=INK)
    d.ellipse([x + 118, y + 14, x + 150, y + 46], fill=WHITE, outline=RED,
              width=3)
    d.text((x + 130, y + 16), "?", font=font(24, True), fill=RED)
    _stag(d, x + 6, y + 6, "IRGC CLAIMS 5 \u00b7 UNVERIFIED", outline=True)


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 205))
    d.rectangle([x, y + 62, x + w, y + h], fill=(214, 190, 150))
    # small Gambian flag on a pole, top-right (tag occupies top-left)
    d.line([(x + 146, y + 8), (x + 146, y + 30)], fill=INK, width=2)
    d.rectangle([x + 118, y + 8, x + 146, y + 13], fill=GREEN)
    d.rectangle([x + 118, y + 13, x + 146, y + 18], fill=GOLD)
    d.rectangle([x + 118, y + 18, x + 146, y + 23], fill=RED)
    # ballot box
    d.rectangle([x + 96, y + 40, x + 140, y + 72], fill=WHITE,
                outline=INK, width=2)
    d.rectangle([x + 110, y + 36, x + 126, y + 40], fill=INK)
    d.text((x + 104, y + 48), "VOTE", font=font(11, True), fill=INK)
    person(d, x + 66, y + 30, 40, (34, 110, 60))
    person(d, x + 30, y + 34, 36, (200, 16, 46))
    _stag(d, x + 6, y + 6, "POLLS 08\u201317 GMT")


def scene_nigeria(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 196, 128))
    d.rectangle([x, y + 58, x + w, y + h], fill=(190, 154, 94))
    for hx in (10, 58, 106):
        d.rectangle([x + hx, y + 34, x + hx + 34, y + 58], fill=(150, 104, 62))
        d.polygon([(x + hx - 4, y + 34), (x + hx + 17, y + 14),
                   (x + hx + 38, y + 34)], fill=(96, 66, 40))
    person(d, x + 138, y + 26, 34, (20, 20, 20))
    d.text((x + 8, y + 62), "5 VILLAGES", font=font(11, True), fill=INK)
    _stag(d, x + 6, y + 6, "\u226550 KILLED")


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 170, 190))
    d.rectangle([x, y + 48, x + w, y + h], fill=(96, 140, 178))
    for tx in (12, 58, 104):
        d.polygon([(x + tx, y + 52), (x + tx + 20, y + 24),
                   (x + tx + 40, y + 52)], fill=(240, 240, 236))
        d.line([(x + tx + 20, y + 24), (x + tx + 20, y + 52)], fill=GREY_TX,
               width=1)
    for rx in range(6, w, 18):
        d.line([(x + rx, y + 4), (x + rx - 3, y + 16)], fill=WHITE, width=2)
    _stag(d, x + 6, y + 6, "CAMPS FLOODED")


def scene_houthi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 132, 74))
    d.rectangle([x, y + 56, x + w, y + h], fill=SEA)
    d.rectangle([x + 12, y + 44, x + 84, y + 58], fill=(150, 104, 62))
    for px in (24, 44, 64):
        d.line([(x + px, y + 44), (x + px, y + 30)], fill=INK, width=3)
    # missile arc + burst
    d.arc([x + 60, y - 6, x + 150, y + 56], 200, 340, fill=RED, width=3)
    d.ellipse([x + 128, y + 4, x + 148, y + 24], fill=FLAME_Y)
    d.ellipse([x + 133, y + 9, x + 143, y + 19], fill=FLAME)
    d.rectangle([x + 112, y + 18, x + 128, y + 30], fill=(90, 90, 96))
    d.rectangle([x + 118, y + 26, x + 122, y + 34], fill=FLAME)
    _stag(d, x + 6, y + 6, "PIER HIT")


def scene_hezbollah(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 205))
    d.rectangle([x, y + 60, x + w, y + h], fill=(214, 190, 150))
    d.rectangle([x + 56, y + 30, x + 100, y + 62], fill=(120, 84, 52))
    d.rectangle([x + 62, y + 22, x + 94, y + 30], fill=(96, 66, 40))
    person(d, x + 78, y + 6, 26, (178, 74, 48))
    for i, col in enumerate([(200, 16, 46), (34, 110, 60), (46, 74, 107),
                             (200, 16, 46), (34, 110, 60)]):
        person(d, x + 18 + i * 30, y + 40, 30, col)
    _stag(d, x + 6, y + 6, "CAMPAIGN")


def scene_mi6(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SLATE_DK)
    d.rounded_rectangle([x + 52, y + 16, x + 104, y + 56], radius=8,
                        fill=(200, 208, 220))
    d.ellipse([x + 64, y + 28, x + 72, y + 36], fill=SLATE_DK)
    d.ellipse([x + 84, y + 28, x + 92, y + 36], fill=SLATE_DK)
    d.line([(x + 66, y + 46), (x + 90, y + 46)], fill=SLATE_DK, width=2)
    d.rectangle([x + 74, y + 56, x + 82, y + 66], fill=(200, 208, 220))
    d.rectangle([x + 58, y + 66, x + 98, y + 74], fill=(200, 208, 220))
    d.text((x + 112, y + 24), "AI", font=font(26, True), fill=GOLD)
    for sx in (14, 34, 124, 144):
        d.ellipse([x + sx, y + 62, x + sx + 6, y + 68], fill=GOLD)
    _stag(d, x + 6, y + 6, "HOTLINE")


def scene_nvidia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=INK)
    d.rounded_rectangle([x + 8, y + 28, x + 76, y + 56], radius=6, fill=WHITE)
    d.polygon([(x + 20, y + 56), (x + 28, y + 66), (x + 34, y + 56)],
              fill=WHITE)
    d.text((x + 14, y + 32), "138\u00d7", font=font(16, True), fill=RED)
    d.rounded_rectangle([x + 80, y + 28, x + 148, y + 56], radius=6,
                        fill=WHITE)
    d.polygon([(x + 122, y + 56), (x + 130, y + 66), (x + 136, y + 56)],
              fill=WHITE)
    d.text((x + 86, y + 32), "122\u00d7", font=font(16, True), fill=RED)
    d.text((x + 10, y + 68), "\u201cI don\u2019t recall\u201d \u00b7 \u201cI do not know\u201d",
           font=font(9), fill=(200, 200, 200))
    _stag(d, x + 6, y + 6, "138\u00d7 + 122\u00d7")


def scene_faa(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(158, 196, 224))
    d.rectangle([x, y + 58, x + w, y + h], fill=(120, 118, 112))
    d.rectangle([x + 12, y + 14, x + 22, y + 58], fill=WHITE, outline=INK)
    d.rectangle([x + 8, y + 8, x + 26, y + 16], fill=SLATE)
    for px in (44, 86, 126):
        d.polygon([(x + px, y + 62), (x + px + 26, y + 62),
                   (x + px + 30, y + 66), (x + px + 4, y + 66)],
                  fill=WHITE)
        d.polygon([(x + px + 12, y + 56), (x + px + 18, y + 62)],
                  fill=WHITE)
    d.text((x + 46, y + 70), "GROUNDED", font=font(10, True), fill=WHITE)
    _stag(d, x + 6, y + 6, ">3,500 CANCELLED")


def scene_tianwen(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 10, 26))
    for sx, sy in [(12, 10), (40, 22), (90, 8), (130, 18), (150, 34),
                   (66, 14), (110, 30)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=WHITE)
    d.ellipse([x + 96, y + 26, x + 146, y + 76], fill=(150, 140, 122))
    d.ellipse([x + 108, y + 36, x + 118, y + 46], fill=(110, 100, 84))
    d.ellipse([x + 124, y + 52, x + 132, y + 60], fill=(110, 100, 84))
    d.rectangle([x + 34, y + 44, x + 62, y + 56], fill=GOLD)
    d.rectangle([x + 16, y + 48, x + 34, y + 52], fill=SLATE)
    d.rectangle([x + 62, y + 48, x + 80, y + 52], fill=SLATE)
    d.line([(x + 62, y + 50), (x + 96, y + 50)], fill=WHITE, width=2)
    _stag(d, x + 6, y + 6, "FIRST SAMPLES")


SCENES = {
    "UKRAINE": scene_ukraine, "REKO": scene_reko, "HASAN": scene_hasan,
    "FUJIAN": scene_fujian, "F16": scene_f16, "TANKER": scene_tanker,
    "GAMBIA": scene_gambia, "NIGERIA": scene_nigeria, "GAZA": scene_gaza,
    "HOUTHI": scene_houthi, "HEZBOLLAH": scene_hezbollah, "MI6": scene_mi6,
    "NVIDIA": scene_nvidia, "FAA": scene_faa, "TIANWEN": scene_tianwen,
}


# ---------------------------------------------------------------- fit fixes
# Decks trimmed to the measured 2-line budget (cards) / 2-line budget (hero);
# ALSO rewritten terse so each item fits one 10px line in its column.
DECK_FIX = {
    "UKRAINE": ("Kyiv and Kaniv dam targeted; dam road closed. "
                "25 cruise missiles downed, 123 drones launched."),
    "REKO": ("About 24 held; 7 attackers, 1 soldier dead; "
             "1,000+ evacuated. Barrick halts operations."),
    "HASAN": ("Firing squad, dead 13:17 CST. First US military "
              "execution since 1961; he killed 13 in 2009."),
    "F16": "Pilot safe; claim shifted, cause probed.",
    "TANKER": "Hit 18 nm east of Fujairah; 33 crew safe.",
    "GAMBIA": "1,146,474 voters, 1,773 stations.",
    "NIGERIA": "Gunmen hit five villages; 50+ bodies found.",
    "GAZA": "Rain floods tent camps; ~1.4m displaced.",
    "HOUTHI": "Missile hits Farasan pier; Riyadh threatened.",
    "HEZBOLLAH": "Qassem opens political drive; roads blocked.",
    "MI6": "Metreweli urges AI hotline with China.",
    "NVIDIA": "\u201cI don\u2019t recall\u201d 138\u00d7; \u201cI do not know\u201d 122\u00d7.",
    "FAA": "Friday\u2019s ~4-hour ground stop; longest since 9/11.",
    "TIANWEN": "Samples 2016 HO3, smallest body ever sampled.",
    "FUJIAN": "Jikeng tunnel truck fire; 26 dead, most on a bus.",
}
for _c in CARDS + HEROES:
    if _c["key"] in DECK_FIX:
        _c["deck"] = DECK_FIX[_c["key"]]

ALSO = [
    ("16", "PAPUA STAYS 62 \u2014 no new deaths; 69 hurt"),
    ("17", "DOHA \u2014 Iran sets terms to open Hormuz"),
    ("18", "SPACE WEAPON \u2014 China tests orbital weapon"),
    ("19", "EU \u20ac1.79bn, 9th of \u20ac90bn \u2020 \u2014 to Ukraine"),
    ("20", "SHADOW FLEET \u2020 \u2014 18 ships boarded/18 mo"),
    ("21", "FAKE TRANSCRIPT \u2014 Macron\u2013Burnham forgery"),
    ("22", "SENKAKU \u2020 \u2014 Russian helo, first in 10+ yrs"),
    ("23", "G20 \u2014 Putin to skip Florida; Lavrov leads"),
    ("24", "MERCOSUR \u2020 \u2014 Lula warns Brazil may go alone"),
    ("25", "LAGARDE \u2020 \u2014 WEF board offers her the chair"),
    ("26", "BILLIE HOLIDAY \u2014 pardoned posthumously"),
    ("27", "BELGIUM \u2014 De Wever calls coalition talks"),
    ("28", "AfD \u2014 eyes first state premier (S.-Anhalt)"),
    ("29", "CHANNEL \u2020 \u2014 3 dead in 2 days, Dover"),
    ("30", "NAURU \u2014 HIV test required for Fiji travellers"),
    ("31", "EBOLA \u2020 \u2014 cases pass 12,500; 6,166 dead"),
    ("32", "SOUTH SUDAN \u2020 \u2014 voter rolls close: 2,862,400"),
    ("33", "CHESS \u2014 Sindarov leads Gukesh 5\u00bd\u20133\u00bd"),
    ("34", "F1 \u2014 Hadjar takes first pole, Abu Dhabi GP"),
    ("35", "CHELSEA 3\u20130 LIVERPOOL"),
    ("36", "SWIMMING \u2014 Marchand + Douglass WRs"),
    ("37", "PALLISTER \u2014 3 short-course golds"),
    ("38", "PRETORIUS, 20 \u2014 youngest century \u00d73 formats"),
    ("39", "IRELAND \u2014 women reach 2027 World Cup, 2\u20130"),
    ("40", "BITCOIN \u2020 \u2014 falls below $41,000"),
    ("41", "SHIVELUCH \u2020 \u2014 Kamchatka eruption, ash 10 km"),
]

# ---------------------------------------------------------------- map
# v4 (CEO order 23:30 WIB — map bigger, no red dots): the key is
# rebalanced (BARKIN LADI moves to column 1 so the two column maxima
# are 104/78 px instead of 96/104) and tightened (disc 16, text gap 4),
# so the map panel widens to x 24-270 and the scale rises to 0.5333
# px/deg (world 192x76 px, was 158x62). The red true-coordinate dots
# at the leader ends are removed; each leader line still ends exactly
# on its true coordinate (<1 px). World stays whole (Antarctica cut
# at -58 as before); sea ring re-measured after render (gate >=25 px).
MAP_SCALE = 0.5333
MAP_X0, MAP_Y0 = 51.0, 833.1   # pixel origin for lon -180, lat 84


def project(lon, lat):
    return (MAP_X0 + (lon + 180.0) * MAP_SCALE,
            MAP_Y0 + (84.0 - lat) * MAP_SCALE)


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=OCEAN)
    with open(os.path.join(HERE, "data", "coast.json")) as fh:
        polys = json.load(fh)["polys"]
    for poly in polys:
        if max(lat for _, lat in poly) < -58:
            continue  # Antarctica: cut so the sea ring stays >=25 px
        pts = []
        for lon, lat in poly:
            px, py = project(lon, lat)
            pts.append((px, py))
        if len(pts) >= 3:
            d.polygon(pts, fill=LAND, outline=LAND_BD)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    nf = font(10, True)
    for num, name, lat, lon in PINS:
        px, py = project(lon, lat)
        dx, dy = DISC_OFF.get(name, (0, 0))
        cx, cy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            # rounded endpoints: PIL truncates float line coords, which
            # left two leaders 1.1 px off their true point; rounding
            # keeps every leader end <=0.71 px from its coordinate.
            d.line([(round(px), round(py)), (round(cx), round(cy))],
                   fill=INK, width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=WHITE, width=2)
        ns = str(num)
        d.text((cx - text_w(ns, nf) / 2, cy - 4), ns, font=nf, fill=WHITE)
        # v4: no dot at the leader end (CEO order) — the leader line
        # itself ends exactly on the true coordinate.
    # v3: panel narrowed to 212 px, so the subline shortens to fit;
    # the "pins at true coordinates" claim stays in the audit + header.
    d.text((x0 + 6, y1 - 16), "COASTLINES: NATURAL EARTH 50M",
           font=font(9, True), fill=INK_SOFT)


def draw_map_key(d, x0, y0, x1, y1):
    """Numbered key beside the map, 2 columns at 16 px bold.

    v3 (CEO order 23:16 WIB): 12 px names were unreadable at the 300 px
    thumbnail (long names only word-shapes). 16 px is the smallest size
    whose letterforms stay decipherable at thumbnail scale (verified by a
    font-size test: 12/14 px fail, 16 px reads, 18/20 px read clearly).
    v4 (CEO order 23:30 WIB): columns rebalanced to widen the map —
    column 1 = pins 1-6,8, column 2 = pins 7,9-13 (number order inside
    each column). "HORMUZ · FUJAIRAH" is the only entry that wraps: it
    is split over two lines ("HORMUZ ·" / "FUJAIRAH") so both words
    stay whole and readable — never shortened to an abbreviation.
    """
    kf = font(16, True)
    nf = font(10, True)
    # v4 (CEO order 23:30 WIB — map bigger): columns rebalanced so the
    # two column maxima are 104/78 px instead of 96/104 — BARKIN LADI
    # moves to column 1, BANJUL (65 px) to column 2. Numbers stay in
    # ascending order inside each column (col1: 1-6,8; col2: 7,9-13);
    # the disc numbers make lookup unambiguous. Disc 16 + text gap 4
    # (was 18 + 6). Column widths: col1 20+104=124, col2 20+78=98.
    col1_x, col2_x = x0, x0 + 128
    d.line([(x0 - 3, y0), (x0 - 3, y1)], fill=RULE, width=1)
    pitch = 22
    entries1 = [(1, "KYIV"), (2, "KANIV"), (3, "REKO DIQ"),
                (4, "FORT HOOD"), (5, "FUDING"),
                (6, ("HORMUZ \u00b7", "FUJAIRAH")), (8, "BARKIN LADI")]
    entries2 = [(7, "BANJUL"), (9, "GAZA"), (10, "FARASAN"),
                (11, "BEIRUT"), (12, "DOHA"), (13, "WAMENA")]
    for col_x, entries in ((col1_x, entries1), (col2_x, entries2)):
        y = y0 + 2
        for num, name in entries:
            if isinstance(name, tuple):
                lines = list(name)
            else:
                lines = [name]
            block_h = pitch * len(lines)
            cy = y + block_h / 2
            d.ellipse([col_x, cy - 8, col_x + 16, cy + 8], fill=RED,
                      outline=WHITE, width=1)
            ns = str(num)
            d.text((col_x + 8 - text_w(ns, nf) / 2, cy - 5), ns, font=nf,
                   fill=WHITE)
            for i, line in enumerate(lines):
                d.text((col_x + 20, y + i * pitch), line, font=kf, fill=INK)
            y += block_h

# ---------------------------------------------------------------- layout
MX = 24


def hero_card(d, x, hero):
    w = 320
    d.rectangle([x, 166, x + w, 406], fill=CARD, outline=RULE, width=1)
    SCENES[hero["key"]](d, x + 1, 167, w - 2, 149)
    d.text((x + 8, 320), hero["place"], font=font(11, True), fill=RED)
    y = 336
    for line in wrap(hero["head"], font(19, True), w - 16):
        d.text((x + 8, y), line, font=font(19, True), fill=INK)
        y += 21
    y = 380
    for line in wrap(hero["deck"], font(12), w - 16):
        d.text((x + 8, y), line, font=font(12), fill=INK_SOFT)
        y += 14


def small_card(d, x, y0, card):
    w = 157
    d.rectangle([x, y0, x + w, y0 + 160], fill=CARD, outline=RULE, width=1)
    SCENES[card["key"]](d, x + 1, y0 + 1, w - 2, 84)
    d.text((x + 6, y0 + 88), card["place"], font=font(9, True), fill=RED)
    y = y0 + 99
    for line in wrap(card["head"], font(11, True), w - 12):
        d.text((x + 6, y), line, font=font(11, True), fill=INK)
        y += 13
    y = y0 + 127
    for line in wrap(card["deck"], font(10), w - 12):
        d.text((x + 6, y), line, font=font(10), fill=INK_SOFT)
        y += 12


def render_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead: black band
    d.rectangle([0, 0, W, 90], fill=BLACK)
    d.text((MX, 20), "THE SATURDAY WIRE", font=font(44, True), fill=WHITE)
    _rx = W - MX - text_w("SATURDAY \u00b7 5 DECEMBER 2026", font(15, True))
    d.text((_rx, 16), "SATURDAY \u00b7 5 DECEMBER 2026", font=font(15, True),
           fill=GOLD)
    _rx = W - MX - text_w("41 STORIES \u00b7 15 SCENES \u00b7 MAP", font(12, True))
    d.text((_rx, 40), "41 STORIES \u00b7 15 SCENES \u00b7 MAP", font=font(12, True),
           fill=WHITE)
    _rx = W - MX - text_w("THE WORLD IN ONE DAY", font(11, True))
    d.text((_rx, 62), "THE WORLD IN ONE DAY", font=font(11, True),
           fill=(200, 195, 185))
    d.rectangle([0, 90, W, 94], fill=RED)
    # UTC strip
    d.text((MX, 97), "THE DAY IN UTC", font=font(12, True), fill=RED)
    d.text((170, 97), UTC_LINE, font=font(13, True), fill=INK)
    d.line([(MX, 112), (W - MX, 112)], fill=RULE, width=1)
    # numbers strip: label cell + 6 cells
    d.text((MX, 122), "SATURDAY", font=font(12, True), fill=INK)
    d.text((MX, 138), "IN NUMBERS", font=font(12, True), fill=INK)
    cx = 122
    cw = (W - MX - cx) // 6
    for i, (num, lab) in enumerate(STRIP):
        x = cx + i * cw
        if i:
            d.line([(x, 116), (x, 162)], fill=RULE, width=1)
        d.text((x + 8, 118), num, font=font(28, True), fill=RED)
        d.text((x + 8, 150), lab, font=font(10, True), fill=INK_SOFT)
    d.line([(MX, 166), (W - MX, 166)], fill=INK, width=1)
    # heroes
    for i, hero in enumerate(HEROES):
        hero_card(d, MX + i * 328, hero)
    # rows 2 and 3
    for r, row in enumerate((CARDS[:6], CARDS[6:])):
        y0 = 414 + r * 168
        for i, card in enumerate(row):
            small_card(d, MX + i * 163, y0, card)
    # map + ALSO headers
    d.text((MX, 752), "WHERE IT HAPPENED \u2014 13 PLACES, REAL GEOGRAPHY",
           font=font(13, True), fill=INK)
    d.text((508, 752), "ALSO ON SATURDAY \u2014 26 MORE STORIES",
           font=font(13, True), fill=RED)
    draw_map(d, MX, 772, 270, 970)
    draw_map_key(d, 276, 772, 502, 970)
    # ALSO panel (dark)
    d.rectangle([508, 772, 1000, 970], fill=BLACK)
    nf, tf = font(10, True), font(10)
    for j, (num, txt) in enumerate(ALSO):
        col = 0 if j < 13 else 1
        row = j % 13
        x = 520 + col * 240
        y = 784 + row * 14
        d.text((x, y), num, font=nf, fill=GOLD)
        d.text((x + 22, y), txt, font=tf, fill=WHITE)
    # footer
    d.line([(MX, 978), (W - MX, 978)], fill=INK, width=1)
    d.text((MX, 984),
           "DATE CHECK \u2014 Saturday 5 December 2026: all 41 stories happened "
           "or were first reported 5 Dec. Excluded: Spain vote (29 Nov) \u00b7 "
           "KOSPI / payrolls / RBI (4 Dec) \u00b7 Sarov (3\u20134 Dec).",
           font=font(10, True), fill=INK)
    d.text((MX, 1002),
           "\u25cf CONFIRMED   \u25cb CLAIM \u2014 UNVERIFIED   \u2020 SECONDARY "
           "(aggregator \u2192 named outlet) \u00b7 Primary: Reuters \u00b7 AP \u00b7 "
           "BBC \u00b7 CBS \u00b7 officials \u00b7 Drawn illustrations, not photographs.",
           font=font(10), fill=INK_SOFT)
    return img


def main():
    img = render_page()
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    import hashlib
    raw = open(out, "rb").read()
    print("wrote", out, len(raw), "bytes",
          hashlib.sha256(raw).hexdigest()[:16])


if __name__ == "__main__":
    main()
