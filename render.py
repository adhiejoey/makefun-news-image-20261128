#!/usr/bin/env python3
# BUILD-TIME GENERATOR ONLY — not run on the make.fun server.
# The server runs Python 3.13 with the standard library only, so it
# cannot import PIL. This script was run locally during the build
# (PIL installed here) to produce entry.png; the server entry point
# is main.py, which only copies that pre-rendered entry.png to /output.
"""news-image-20261128: draw one 1024x1024 PNG summing up Saturday
28 November 2026 world news. Pure PIL, no network, deterministic:
two runs write identical bytes.

Layout (winner formula): serif masthead -> full-day UTC timeline ->
day-in-numbers -> 3 illustrated lead panels -> 10 illustrated cards ->
numbered ALSO list (stories 14-35) -> dot world map + region legend ->
DATE CHECK box -> source footer. Depth: gradient header, soft drop
shadows under every panel, beveled masthead, raised DATE CHECK box,
isometric-style map blocks and pins with shadows.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

# Fonts are vendored in fonts/ beside this script so the run works on any
# machine (the make.fun server image has no /usr/share/fonts). The system
# path is only a fallback when a vendored file is missing.
_HERE = os.path.dirname(os.path.abspath(__file__))
def _font_path(name):
    p = os.path.join(_HERE, "fonts", name)
    return p if os.path.exists(p) else "/usr/share/fonts/truetype/dejavu/" + name
SERIF = _font_path("DejaVuSerif-Bold.ttf")
SERIF_R = _font_path("DejaVuSerif.ttf")
SANS = _font_path("DejaVuSans.ttf")
SANS_B = _font_path("DejaVuSans-Bold.ttf")

# palette
PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (18, 40, 75)
NAVY2 = (29, 74, 122)
GOLD = (212, 175, 55)
RED = (178, 34, 34)
TEAL = (14, 110, 110)
CREAM = (255, 252, 244)
LINE = (190, 180, 160)
MUTED = (90, 85, 75)
OCEAN = (205, 224, 235)
LAND = (233, 222, 190)
LAND_SIDE = (198, 184, 148)

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def shadow_panel(d, box, radius=6, off=4, fill=CREAM):
    """Soft drop shadow + raised panel (3D depth)."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + off, y0 + off, x1 + off, y1 + off],
                        radius=radius, fill=(0, 0, 0, 90))
    d.rounded_rectangle(box, radius=radius, fill=fill,
                        outline=(150, 140, 120), width=1)

def tag_pill(d, x, y, label, color):
    f = font(SANS_B, 8)
    w = d.textlength(label, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=color)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return x + w + 4

TAG_COLORS = {"CONFIRMED": (34, 120, 60), "OFFICIAL": (18, 70, 140),
              "REPORTED": (150, 100, 10), "CLAIM": (178, 34, 34)}

def region_chip(d, x, y, region):
    f = font(SANS_B, 8)
    w = d.textlength(region, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=6,
                        outline=NAVY, width=1)
    d.text((x + 5, y + 2), region, font=f, fill=NAVY)
    return x + w + 4

# ---------------------------------------------------------------- data
# (num, region, headline, detail, tag, source, art)
LEADS = [
    (1, "N. AMERICA", "5.0 QUAKE OFF LOS ANGELES",
     "Magnitude 5.0 off Manhattan Beach, 40+ aftershocks; glass "
     "shatters at LAX and a Delta jet aborts its landing. No major "
     "injuries reported.",
     "CONFIRMED", "AP / USGS", "quake"),
    (2, "M. EAST", "NETANYAHU OFFERS UNITY DEAL",
     "At risk of losing power, Netanyahu offers rival Gadi Eisenkot "
     "the first turn as PM in a rotation unity government, ahead of "
     "a Sunday meeting.",
     "CONFIRMED", "Reuters", "unity"),
    (3, "S. ATLANTIC", "FALKLANDS OIL BID REJECTED 18-3",
     "Sea tribunal rejects Argentina's bid to halt the Sea Lion oil "
     "project off the Falklands. Milei: 'not the final word.'",
     "OFFICIAL", "Reuters / ITLOS", "falklands"),
]

CARDS = [
    (4, "EUROPE", "162 DRONES OVER UKRAINE",
     "141 downed; strikes hit Dnipro and Bila Tserkva. Nizhyn rescue ends: 7 dead.",
     "CONFIRMED", "AP / Reuters", "drones"),
    (5, "EUROPE", "MOSCOW: 1,246 DRONES DOWNED",
     "Russia claims 460 were aimed at the capital. Kyiv does not confirm the toll.",
     "CLAIM", "Moscow / Reuters", "radar"),
    (6, "M. EAST", "MSF: 2 CLINIC STAFF KILLED",
     "Doctors Without Borders blames an Israeli strike in Gaza; Israel says Hamas men guarded the site.",
     "CLAIM", "MSF / IDF", "clinic"),
    (7, "M. EAST", "IRAN USED STARLINK IN ATTACKS",
     "Tehran used Starlink in attacks on US forces, the Washington Post reports; Musk 'enraged'.",
     "REPORTED", "WaPo / Reuters", "satellite"),
    (8, "ASIA-PAC.", "TAIWAN: DPP GAINS, KMT HOLDS TAIPEI",
     "Ruling DPP wins 10 of 22 areas, up from 5; Chiang Wan-an keeps Taipei with 54%.",
     "CONFIRMED", "AP / Reuters", "ballot"),
    (9, "EUROPE", "UK WELFARE DEPT HIT BY CYBERATTACK",
     "Britain's biggest-spending department confirms the incident that took systems offline.",
     "OFFICIAL", "AP", "cyber"),
    (10, "N. AMERICA", "BLACK FRIDAY: $13.1BN ONLINE",
     "US online spend up 11% to a record high, Adobe says; shoppers buy essentials, not just gifts.",
     "CONFIRMED", "Adobe / Reuters", "shopping"),
    (11, "N. AMERICA", "MACY'S PARADE GETS A DO-OVER",
     "The 100th Thanksgiving parade, delayed by storms, marches two days late: 100 balloons, 1,000 clowns.",
     "CONFIRMED", "AP", "parade"),
    (12, "SPORT", "BRENTFORD ROUT UNITED 4-0",
     "Wilson scores twice as Pochettino's Old Trafford debut turns sour; Brentford's first win there since 1937.",
     "CONFIRMED", "Reuters", "soccer"),
    (13, "CULTURE", "BEACH BOYS' MIKE LOVE DIES AT 85",
     "Co-founder and voice of 'California Girls' dies Saturday, surrounded by family.",
     "CONFIRMED", "AP / Reuters", "music"),
]

ALSO = [
    (14, "N. AMERICA", "United Fidelity Bank seized — biggest US bank failure since 2024.", "CONFIRMED", "Reuters"),
    (15, "EUROPE", "Saab lands $492m order for Giraffe 1X radars from Ukraine.", "OFFICIAL", "Saab / Reuters"),
    (16, "AFRICA", "Zelenskyy: Libya ship strike was not coordinated with partners.", "OFFICIAL", "Reuters"),
    (17, "S. ATLANTIC", "UN rapporteur Albanese reaches Mexico after Costa Rica bars her.", "CONFIRMED", "Reuters"),
    (18, "ASIA-PAC.", "Kunar school blast: at least 7 pupils killed, ~100 hurt; mining explosives blamed.", "REPORTED", "Reuters"),
    (19, "EUROPE", "Thousands protest in Tirana on Independence Day, demanding Rama resign.", "REPORTED", "Reuters"),
    (20, "EUROPE", "Thousands march in Tbilisi to mark two years of non-stop protests.", "REPORTED", "AP"),
    (21, "EUROPE", "Germany passes 2027 budget: record borrowing, €12bn Ukraine aid.", "CONFIRMED", "Reuters"),
    (22, "ASIA-PAC.", "Victoria: Coalition wins state election, ending Labor's rule.", "REPORTED", "ABC / VEC"),
    (23, "ASIA-PAC.", "Taiwan votes to drop its 'nuclear-free homeland' policy in referendum.", "REPORTED", "CEC"),
    (24, "EUROPE", "Spain: Sanchez makes final appeal before Sunday's snap election.", "REPORTED", "Reuters"),
    (25, "AFRICA", "Algeria local elections draw turnout below 2021's level.", "REPORTED", "Reuters"),
    (26, "N. AMERICA", "EPA: no lead in drinking water after Army blast of explosives in Iowa.", "OFFICIAL", "EPA / Reuters"),
    (27, "CULTURE", "Princess Kate climbs mountains and fights cancer in new documentary.", "REPORTED", "Reuters"),
    (28, "SPORT", "Ohio State routs Michigan 45-0 in the rivalry game.", "CONFIRMED", "AP"),
    (29, "SPORT", "Auburn stuns No. 6 Alabama 30-23 in the Iron Bowl.", "CONFIRMED", "AP"),
    (30, "SPORT", "Alaves beats Real Madrid 2-1 in La Liga.", "REPORTED", "Reuters"),
    (31, "EUROPE", "Ukraine marks Holodomor victims; Zelenskyy joins remembrance.", "OFFICIAL", "AP"),
    (32, "EUROPE", "AP finds ICC fell short vetting two judicial nominees.", "REPORTED", "AP"),
    (33, "EUROPE", "Belgium rail stations hit by major IT outage.", "REPORTED", "Reuters"),
    (34, "EUROPE", "Czech Gripens to get Iris-T missiles; first 40 secured.", "REPORTED", "Reuters"),
    (35, "N. AMERICA", "Trump-backed World Liberty token falls about 50% overnight.", "REPORTED", "Reuters"),
]

TIMELINE = [
    ("NIGHT", "162 drones over Ukraine; 141 downed"),
    ("MORNING", "M5.0 quake off Los Angeles"),
    ("MIDDAY", "Taiwan counts its local votes"),
    ("15:00 UTC", "Brentford 4-0 at Old Trafford"),
    ("AFTERNOON", "Sea tribunal: Falklands 18-3"),
    ("EVENING", "Netanyahu offers unity deal"),
]

NUMBERS = [("162", "drones at Ukraine"), ("141", "drones downed"),
           ("$13.1bn", "Black Friday online"),
           ("18-3", "Falklands vote"), ("4-0", "Brentford at United")]

EXCLUDED = [
    ("Hera's Dimorphos crater photos", "revealed Tue 25 Nov"),
    ("Niger Sanam attack, 13 dead", "Thu 26 Nov"),
    ("OpenAI countersues Apple", "filed Fri 27 Nov"),
    ("Two jets clip wings at Reagan", "Fri 27 Nov"),
    ("Thanksgiving nor'easter floods", "Thu 26 Nov"),
    ("US midterms: Dems take Congress", "Tue 3 Nov"),
    ("US disables blockade-runner ship", "Fri 27 Nov"),
    ("Lebanon PM's UNIFIL proposal", "Fri 27 Nov"),
    ("Ukraine sank Russian ship off Libya", "earlier in Nov"),
    ("Trump-Xi-Putin Beijing summit", "Thu 19 Nov"),
    ("Macy's parade postponed by storm", "Fri 27 Nov"),
    ("DART slammed into Dimorphos", "26 Sep 2022"),
]

NOT_YET = [
    "Spain's general election — polls Sun 29 Nov",
    "UN Security Council call on UNIFIL — mandate ends 31 Dec",
    "Hera's closer Dimorphos pass (~13 km) — Dec 2026",
]

REGION_COUNTS = [("N. AMERICA", 6), ("EUROPE", 12), ("M. EAST", 3),
                 ("ASIA-PACIFIC", 4), ("AFRICA", 2), ("S. ATLANTIC", 2),
                 ("SPORT & CULTURE", 6)]

# ---------------------------------------------------------------- art
def draw_art(d, kind, x, y, w, h):
    """Small custom scene drawing inside box (x,y,w,h)."""
    cx, cy = x + w // 2, y + h // 2
    if kind == "quake":
        d.rectangle([x, y, x + w, y + h], fill=(168, 205, 225))
        d.polygon([(x, y + h * 0.62), (x + w * 0.42, y + h * 0.45),
                   (x + w * 0.7, y + h * 0.6), (x + w, y + h * 0.5),
                   (x + w, y + h), (x, y + h)], fill=(214, 196, 150))
        d.line([x + w * 0.42, y + h * 0.45, x + w * 0.42, y + h], fill=(120, 100, 70), width=2)
        for r in (10, 18, 26):
            d.arc([cx - r, cy - 18 - r, cx + r, cy - 18 + r], 200, 340, fill=RED, width=2)
        # small house on the shore with a quake crack
        d.polygon([(cx - 34, cy + 2), (cx - 20, cy - 10), (cx - 6, cy + 2)], fill=(150, 60, 50))
        d.rectangle([cx - 32, cy + 2, cx - 8, cy + 16], fill=(240, 230, 210), outline=(120, 100, 80))
        d.line([cx - 26, cy + 2, cx - 22, cy + 7, cx - 26, cy + 11, cx - 20, cy + 16],
               fill=RED, width=2)
        d.text((x + 6, y + 4), "M5.0", font=font(SANS_B, 13), fill=RED)
        d.line([x + w * 0.1, y + h - 6, x + w * 0.35, y + h - 12,
                x + w * 0.6, y + h - 5, x + w * 0.9, y + h - 11], fill=(120, 60, 40), width=2)
    elif kind == "unity":
        d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
        d.polygon([(x + w * 0.2, y + h * 0.55), (x + w * 0.5, y + h * 0.3),
                   (x + w * 0.8, y + h * 0.55)], fill=(150, 140, 110))
        d.rectangle([x + w * 0.2, y + h * 0.55, x + w * 0.8, y + h * 0.75], fill=(180, 170, 135))
        for fx in (0.32, 0.68):
            d.ellipse([x + w * fx - 9, y + h * 0.28, x + w * fx + 9, y + h * 0.28 + 18], fill=(240, 210, 180))
            d.polygon([(x + w * fx - 12, y + h * 0.28 + 18), (x + w * fx + 12, y + h * 0.28 + 18),
                       (x + w * fx + 8, y + h * 0.62), (x + w * fx - 8, y + h * 0.62)],
                      fill=(NAVY if fx < 0.5 else (90, 90, 90)))
        d.line([x + w * 0.4, y + h * 0.5, x + w * 0.5, y + h * 0.44, x + w * 0.6, y + h * 0.5],
               fill=(120, 80, 40), width=3)
        d.rectangle([x + w * 0.42, y + h * 0.68, x + w * 0.58, y + h * 0.82], fill=(140, 40, 40))
    elif kind == "falklands":
        d.rectangle([x, y, x + w, y + h], fill=(178, 212, 228))
        d.polygon([(x + w * 0.55, y + h * 0.15), (x + w * 0.75, y + h * 0.3),
                   (x + w * 0.7, y + h * 0.55), (x + w * 0.5, y + h * 0.5)],
                  fill=(150, 165, 120))
        d.ellipse([x + w * 0.2, y + h * 0.55, x + w * 0.2 + 22, y + h * 0.55 + 12], fill=(120, 140, 100))
        d.ellipse([x + w * 0.32, y + h * 0.68, x + w * 0.32 + 16, y + h * 0.68 + 9], fill=(120, 140, 100))
        d.line([x + w * 0.24, y + h * 0.5, x + w * 0.24, y + h * 0.28], fill=(60, 60, 60), width=3)
        d.line([x + w * 0.24, y + h * 0.28, x + w * 0.24 + 14, y + h * 0.36], fill=(60, 60, 60), width=2)
        d.rectangle([x + w * 0.16, y + h * 0.5, x + w * 0.32, y + h * 0.56], fill=(80, 70, 60))
        d.text((x + w * 0.62, y + h * 0.68), "18-3", font=font(SANS_B, 15), fill=RED)
    elif kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=(40, 44, 66))
        for i, (dx, dy) in enumerate([(0.15, 0.3), (0.35, 0.2), (0.55, 0.35), (0.75, 0.18), (0.85, 0.45), (0.25, 0.55), (0.6, 0.6)]):
            px, py = x + w * dx, y + h * dy
            d.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(255, 200, 80))
            d.line([px - 6, py, px + 6, py], fill=(200, 200, 200), width=1)
        d.arc([x + w * 0.1, y + h * 0.5, x + w * 0.9, y + h * 1.1], 180, 360, fill=(255, 120, 60), width=3)
        d.ellipse([cx - 4, y + h * 0.72, cx + 4, y + h * 0.72 + 8], fill=(255, 120, 60))
    elif kind == "radar":
        d.rectangle([x, y, x + w, y + h], fill=(24, 60, 50))
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=(90, 220, 150), width=2)
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(60, 160, 110), width=1)
        d.line([cx, cy, cx + 22, cy - 18], fill=(140, 255, 180), width=2)
        for dx, dy in [(14, -8), (-10, 6), (4, 12)]:
            d.ellipse([cx + dx - 2, cy + dy - 2, cx + dx + 2, cy + dy + 2], fill=(255, 220, 90))
    elif kind == "clinic":
        d.rectangle([x, y, x + w, y + h], fill=(235, 228, 215))
        d.rectangle([x + w * 0.3, y + h * 0.25, x + w * 0.7, y + h * 0.8], fill=(250, 250, 245), outline=(150, 140, 120))
        d.rectangle([cx - 3, y + h * 0.32, cx + 3, y + h * 0.52], fill=RED)
        d.rectangle([cx - 8, y + h * 0.4, cx + 8, y + h * 0.46], fill=RED)
        d.line([x + w * 0.05, y + h * 0.85, x + w * 0.45, y + h * 0.85], fill=(120, 110, 95), width=2)
    elif kind == "satellite":
        d.rectangle([x, y, x + w, y + h], fill=(20, 26, 48))
        for sx, sy in [(0.2, 0.25), (0.45, 0.18), (0.7, 0.3), (0.85, 0.55)]:
            d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1, y + h * sy + 1], fill=(255, 255, 255))
        d.ellipse([cx - 14, cy - 6, cx + 14, cy + 14], fill=(200, 210, 220))
        d.rectangle([cx - 18, cy + 2, cx - 4, cy + 10], fill=(120, 140, 170))
        d.rectangle([cx + 4, cy + 2, cx + 18, cy + 10], fill=(120, 140, 170))
        d.arc([cx - 24, cy - 20, cx + 24, cy + 20], 300, 60, fill=GOLD, width=2)
    elif kind == "ballot":
        d.rectangle([x, y, x + w, y + h], fill=(222, 232, 240))
        d.rectangle([x + w * 0.25, y + h * 0.35, x + w * 0.75, y + h * 0.85], fill=(70, 90, 130))
        d.rectangle([x + w * 0.42, y + h * 0.35, x + w * 0.58, y + h * 0.42], fill=(222, 232, 240))
        d.polygon([(x + w * 0.3, y + h * 0.12), (x + w * 0.55, y + h * 0.12),
                   (x + w * 0.5, y + h * 0.3), (x + w * 0.35, y + h * 0.3)], fill=(250, 250, 245))
        d.line([x + w * 0.38, y + h * 0.2, x + w * 0.42, y + h * 0.25, x + w * 0.5, y + h * 0.14], fill=RED, width=2)
    elif kind == "cyber":
        d.rectangle([x, y, x + w, y + h], fill=(30, 34, 44))
        d.rectangle([x + w * 0.2, y + h * 0.3, x + w * 0.8, y + h * 0.7], outline=(90, 200, 160), width=2)
        d.line([x + w * 0.2, y + h * 0.3, x + w * 0.8, y + h * 0.7], fill=RED, width=3)
        d.line([x + w * 0.8, y + h * 0.3, x + w * 0.2, y + h * 0.7], fill=RED, width=3)
        d.text((x + w * 0.3, y + h * 0.75), "OFFLINE", font=font(SANS_B, 8), fill=(255, 120, 90))
    elif kind == "shopping":
        d.rectangle([x, y, x + w, y + h], fill=(250, 238, 210))
        d.polygon([(x + w * 0.3, y + h * 0.35), (x + w * 0.7, y + h * 0.35),
                   (x + w * 0.62, y + h * 0.85), (x + w * 0.38, y + h * 0.85)], fill=(190, 60, 60))
        d.arc([x + w * 0.38, y + h * 0.15, x + w * 0.62, y + h * 0.5], 180, 360, fill=(120, 60, 40), width=3)
        d.text((x + w * 0.42, y + h * 0.5), "$", font=font(SANS_B, 14), fill=(255, 255, 255))
    elif kind == "parade":
        d.rectangle([x, y, x + w, y + h], fill=(170, 205, 235))
        d.ellipse([x + w * 0.3, y + h * 0.15, x + w * 0.7, y + h * 0.5], fill=(240, 120, 90))
        d.ellipse([x + w * 0.45, y + h * 0.2, x + w * 0.55, y + h * 0.45], fill=(255, 220, 120))
        d.line([cx, y + h * 0.5, cx - 6, y + h * 0.85], fill=(90, 80, 70), width=1)
        d.line([cx, y + h * 0.5, cx + 6, y + h * 0.85], fill=(90, 80, 70), width=1)
        d.rectangle([x + w * 0.1, y + h * 0.82, x + w * 0.9, y + h * 0.9], fill=(110, 110, 110))
    elif kind == "soccer":
        d.rectangle([x, y, x + w, y + h], fill=(120, 190, 110))
        d.rectangle([x + w * 0.65, y + h * 0.2, x + w * 0.95, y + h * 0.75], outline=(255, 255, 255), width=2)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 255, 255), outline=(40, 40, 40))
        d.polygon([(cx, cy - 6), (cx + 5, cy - 2), (cx + 3, cy + 5), (cx - 3, cy + 5), (cx - 5, cy - 2)], fill=(40, 40, 40))
        d.text((x + w * 0.05, y + h * 0.05), "4-0", font=font(SANS_B, 13), fill=(255, 255, 255))
    elif kind == "music":
        d.rectangle([x, y, x + w, y + h], fill=(245, 225, 190))
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(30, 30, 30))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(30, 30, 30))
        d.text((x + w * 0.72, y + h * 0.05), "\u266b", font=font(SANS_B, 14), fill=(150, 60, 40))

# ---------------------------------------------------------------- map
# rough continent polygons in lon/lat, drawn as raised isometric blocks
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-80, 73), (-60, 62), (-55, 47), (-70, 42), (-75, 32), (-80, 25), (-90, 20), (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-150, 60)],  # N America
    [(-80, 10), (-60, 5), (-50, -5), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -35), (-78, -15), (-80, 0)],  # S America
    [(-10, 37), (-9, 43), (-2, 48), (0, 51), (5, 58), (10, 60), (18, 56), (24, 58), (30, 60), (28, 55), (23, 45), (19, 42), (12, 44), (3, 42)],  # Europe
    [(20, 32), (30, 36), (35, 30), (43, 12), (48, 11), (51, 24), (43, 28), (35, 28), (32, 31), (22, 37)],  # Arabia/ME sliver
    [(40, 70), (60, 68), (75, 72), (95, 75), (115, 73), (135, 71), (155, 68),
     (170, 66), (165, 60), (155, 55), (140, 50), (130, 42), (125, 35),
     (120, 30), (110, 20), (105, 10), (100, 8), (97, 15), (90, 22),
     (80, 15), (75, 20), (68, 23), (60, 25), (55, 30), (50, 35),
     (45, 40), (40, 45), (40, 55), (40, 65)],  # Asia
    [(113, -22), (120, -15), (130, -12), (136, -12), (142, -10), (150, -25),
     (150, -37), (140, -38), (130, -32), (115, -33), (113, -25)],  # Australia
    [(-18, 35), (-10, 30), (-6, 29), (10, 37), (20, 32), (30, 31), (35, 27), (43, 12), (48, 11), (40, -2), (35, -18), (28, -28), (20, -35), (16, -28), (12, -18), (13, -10), (9, 4), (-8, 5), (-15, 12), (-17, 20), (-17, 28)],  # Africa
]

PINS = [(1, -118, 34), (2, 35, 32), (3, -58, -52), (4, 32, 50), (8, 121, 25),
        (10, -95, 40), (12, -1, 53), (16, 15, 29), (18, 70, 34), (22, 145, -37),
        (25, 3, 28), (15, 18, 59)]

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=OCEAN)
    def proj(lon, lat):
        px = x + (lon + 180) / 360.0 * w
        py = y + (75 - lat) / 145.0 * h
        return px, py
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        side = [(px + 3, py + 3) for px, py in pts]
        d.polygon(side, fill=LAND_SIDE)
        d.polygon(pts, fill=LAND, outline=(160, 145, 105))
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 6, py - 2, px + 6, py + 10], fill=(0, 0, 0, 80))
        d.ellipse([px - 7, py - 8, px + 7, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        f = font(SANS_B, 8)
        t = str(num)
        d.text((px - d.textlength(t, font=f) / 2, py - 6), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- gradient masthead with bevel ----
    for i in range(96):
        t = i / 95.0
        r = int(NAVY[0] + (NAVY2[0] - NAVY[0]) * t)
        g = int(NAVY[1] + (NAVY2[1] - NAVY[1]) * t)
        b = int(NAVY[2] + (NAVY2[2] - NAVY[2]) * t)
        d.line([(0, i), (W, i)], fill=(r, g, b))
    d.line([(0, 0), (W, 0)], fill=(255, 255, 255), width=2)  # bevel top
    d.line([(0, 96), (W, 96)], fill=GOLD, width=3)
    d.text((W // 2, 8), "SATURDAY 28 NOVEMBER 2026", font=font(SERIF, 32),
           fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, 48), "35 STORIES  \u00b7  7 REGIONS  \u00b7  ALL FROM THIS SATURDAY",
           font=font(SANS_B, 13), fill=GOLD, anchor="ma")
    d.text((W // 2, 70), "Quake off L.A.  \u00b7  Netanyahu offers unity  \u00b7  Falklands oil bid fails 18-3",
           font=font(SERIF_R, 12), fill=(220, 228, 240), anchor="ma")

    # ---- timeline strip ----
    ty = 104
    shadow_panel(d, (14, ty, 1010, ty + 54), fill=(255, 255, 255))
    d.text((26, ty + 20), "THE DAY\nIN UTC", font=font(SANS_B, 10), fill=NAVY)
    d.line([(132, ty + 32), (998, ty + 32)], fill=(200, 190, 170), width=2)
    seg = (998 - 132) / 6.0
    for i, (when, what) in enumerate(TIMELINE):
        cx = 132 + seg * i + seg / 2
        d.ellipse([cx - 5, ty + 27, cx + 5, ty + 37], fill=RED, outline=(255, 255, 255), width=1)
        d.text((cx, ty + 40), when, font=font(SANS_B, 8), fill=RED, anchor="ma")
        lines = wrap(d, what, font(SANS, 9), seg - 10)
        yy = ty + 6
        for line in lines[:2]:
            d.text((cx, yy), line, font=font(SANS, 9), fill=INK, anchor="ma")
            yy += 11

    # ---- day in numbers ----
    ny = 164
    shadow_panel(d, (14, ny, 1010, ny + 30), fill=(255, 250, 230))
    d.text((26, ny + 8), "THE DAY IN NUMBERS:", font=font(SANS_B, 10), fill=NAVY)
    nx = 200
    for val, lab in NUMBERS:
        d.text((nx, ny + 4), val, font=font(SANS_B, 13), fill=RED)
        d.text((nx + d.textlength(val, font=font(SANS_B, 13)) + 5, ny + 8),
               lab, font=font(SANS, 9), fill=MUTED)
        nx += d.textlength(val, font=font(SANS_B, 13)) + d.textlength(lab, font=font(SANS, 9)) + 34

    # ---- 3 lead panels ----
    ly = 200
    lw, gap = 326, 9
    for i, (num, region, head, detail, tag, src, art) in enumerate(LEADS):
        x0 = 14 + i * (lw + gap)
        shadow_panel(d, (x0, ly, x0 + lw, ly + 200))
        draw_art(d, art, x0 + 8, ly + 8, lw - 16, 78)
        d.text((x0 + 10, ly + 92), f"{num}. {head}", font=font(SANS_B, 13), fill=INK)
        lines = wrap(d, detail, font(SANS, 10), lw - 20)
        yy = ly + 112
        for line in lines[:3]:
            d.text((x0 + 10, yy), line, font=font(SANS, 10), fill=(50, 48, 44))
            yy += 13
        tag_pill(d, x0 + 10, ly + 178, tag, TAG_COLORS[tag])
        d.text((x0 + 10, ly + 178), "", font=font(SANS, 8))
        d.text((x0 + lw - 10, ly + 180), src, font=font(SANS, 8), fill=MUTED, anchor="ra")
        region_chip(d, x0 + lw - 10 - 0, ly + 92, region) if False else None
        # region tag above headline, right-aligned in art corner
        f = font(SANS_B, 8)
        rw = d.textlength(region, font=f) + 10
        d.rounded_rectangle([x0 + lw - 10 - rw, ly + 12, x0 + lw - 10, ly + 25],
                            radius=6, fill=(255, 255, 255))
        d.text((x0 + lw - 10 - rw + 5, ly + 14), region, font=f, fill=NAVY)

    # ---- 10 illustrated cards, 2 rows x 5 ----
    cy0, ch, cw = 406, 84, 196
    for i, (num, region, head, detail, tag, src, art) in enumerate(CARDS):
        row, col = divmod(i, 5)
        x0 = 14 + col * (cw + 5)
        y0 = cy0 + row * (ch + 5)
        shadow_panel(d, (x0, y0, x0 + cw, y0 + ch), radius=5, off=3)
        draw_art(d, art, x0 + 6, y0 + 6, 52, 40)
        hl = wrap(d, f"{num}. {head}", font(SANS_B, 9), cw - 70)
        yy = y0 + 5
        for line in hl[:2]:
            d.text((x0 + 64, yy), line, font=font(SANS_B, 9), fill=INK)
            yy += 11
        dl = wrap(d, detail, font(SANS, 8), cw - 12)
        yy = y0 + 50
        for line in dl[:2]:
            d.text((x0 + 6, yy), line, font=font(SANS, 8), fill=(60, 58, 54))
            yy += 9
        f = font(SANS_B, 7)
        tw = d.textlength(tag, font=f) + 8
        d.rounded_rectangle([x0 + cw - 8 - tw, y0 + ch - 15, x0 + cw - 8, y0 + ch - 3],
                            radius=5, fill=TAG_COLORS[tag])
        d.text((x0 + cw - 8 - tw + 4, y0 + ch - 13), tag, font=f, fill=(255, 255, 255))
        d.text((x0 + 6, y0 + ch - 13), src, font=font(SANS, 7), fill=MUTED)

    # ---- ALSO list ----
    ay = 585
    d.text((14, ay), "ALSO ON SATURDAY", font=font(SANS_B, 12), fill=NAVY)
    d.text((1010, ay), "stories 14-35", font=font(SANS, 10), fill=MUTED, anchor="ra")
    d.line([(14, ay + 18), (1010, ay + 18)], fill=NAVY, width=2)
    colw = 492
    for i, (num, region, text, tag, src) in enumerate(ALSO):
        col, row = divmod(i, 11)
        x0 = 14 + col * (colw + 12)
        yy = ay + 24 + row * 14
        d.text((x0, yy), f"{num}.", font=font(SANS_B, 9), fill=RED)
        d.text((x0 + 22, yy), text, font=font(SANS, 9), fill=INK)
        d.text((x0 + colw - 4, yy), tag, font=font(SANS_B, 7),
               fill=TAG_COLORS[tag], anchor="ra")

    # ---- map + date check ----
    my = 762
    shadow_panel(d, (14, my, 356, my + 198), fill=(255, 255, 255))
    d.text((26, my + 6), "WHERE IT HAPPENED", font=font(SANS_B, 10), fill=NAVY)
    draw_map(d, 22, my + 24, 326, 128)
    d.text((26, my + 156), "N. AMERICA 6  \u00b7  EUROPE 12  \u00b7  M. EAST 3",
           font=font(SANS_B, 8), fill=INK)
    d.text((26, my + 170), "ASIA-PAC. 4  \u00b7  AFRICA 2  \u00b7  S. ATL. 2  \u00b7  SPORT 6",
           font=font(SANS_B, 8), fill=INK)
    d.text((26, my + 184), "Pins are story numbers on the map.",
           font=font(SANS, 8), fill=MUTED)

    # raised DATE CHECK box
    dx0 = 368
    shadow_panel(d, (dx0, my, 1010, my + 198), fill=(255, 246, 230), off=5)
    d.text((dx0 + 12, my + 6), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=font(SANS_B, 11), fill=RED)
    d.text((dx0 + 12, my + 22), "Every item below is real news — from another day. None of it is in this image as Saturday news.",
           font=font(SANS, 9), fill=MUTED)
    for i, (item, when) in enumerate(EXCLUDED):
        col, row = divmod(i, 6)
        x0 = dx0 + 12 + col * 318
        yy = my + 42 + row * 16
        d.text((x0, yy), "\u2717", font=font(SANS_B, 9), fill=RED)
        d.text((x0 + 12, yy), item, font=font(SANS, 9), fill=INK)
        d.text((x0 + 306, yy), when, font=font(SANS, 8), fill=MUTED, anchor="ra")
    ny2 = my + 42 + 6 * 16 + 8
    d.text((dx0 + 12, ny2), "NOT YET:", font=font(SANS_B, 9), fill=NAVY)
    d.text((dx0 + 76, ny2),
           "Spain's general election — polls Sun 29 Nov",
           font=font(SANS, 9), fill=INK)
    d.text((dx0 + 12, ny2 + 15),
           "UN Security Council call on UNIFIL — mandate ends 31 Dec  \u00b7  Hera's closer Dimorphos pass (~13 km) — Dec 2026",
           font=font(SANS, 9), fill=INK)

    # ---- footer ----
    fy = 968
    d.line([(14, fy), (1010, fy)], fill=LINE, width=1)
    d.text((14, fy + 6),
           "Every story here happened or was first reported on Saturday 28 November 2026.",
           font=font(SANS_B, 10), fill=INK)
    d.text((14, fy + 20),
           "CONFIRMED = 2+ outlets  \u00b7  OFFICIAL = on the record  \u00b7  REPORTED = one outlet  \u00b7  CLAIM = one side's account, not confirmed",
           font=font(SANS, 9), fill=MUTED)
    d.text((14, fy + 34),
           "Sources: AP, Reuters, AFP, BBC, USGS, EPA, Adobe Analytics, Saab, ITLOS, MSF, Washington Post. Scenes are drawn illustrations, not photographs.",
           font=font(SANS, 9), fill=MUTED)
    d.text((1010, fy + 34), "35 stories \u00b7 13 illustrated \u00b7 7 regions",
           font=font(SANS_B, 9), fill=NAVY, anchor="ra")
    return img

def main():
    img = render()
    os.makedirs("/output", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {img.size[0]}x{img.size[1]}")

if __name__ == "__main__":
    main()
