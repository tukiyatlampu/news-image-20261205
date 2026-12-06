#!/usr/bin/env python3
"""THE SATURDAY ATLAS - one-day world news poster for Saturday 5 December 2026.

Build-time generator (runs locally with Pillow). The graded entrypoint is
main.py, a stdlib-only copier that copies the entry.png this script writes.
Draws a dense broadsheet: masthead with the date as the largest element,
DAY IN NUMBERS strip, UTC timeline, STORIES BY REGION bar, 4 hero picture
stories, 6 mid picture stories, 27 numbered briefs, a dotted world map with
pins, and a DATE CHECK band. Every story carries a confidence tag and two
sources. Every date printed was verified against the calendar with `date -d`:
Sat 5 Dec, Fri 4 Dec, Thu 3 Dec, Wed 2 Dec 2026.

Research: Reuters / AP / Al Jazeera / CNN / TWZ front pages and wires for
Sat 5 Dec 2026. Consensus top-5 audit (all five are picture stories 1-5):
  1. South China Sea water cannon (Reuters lead; GMA/Inquirer/Straits Times)
  2. Reko Diq mine attack (AP + Al Jazeera)
  3. Nigeria Plateau raids (Reuters + Al Jazeera)
  4. Ukraine overnight strikes (AP + Al Jazeera)
  5. F-16 cause disputed (Al Jazeera + CNN)
Output: 1024x1024 PNG, under 1 MiB, deterministic (no timestamps, no random).
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024

PAPER = (248, 244, 233)
INK = (26, 26, 26)
NAVY = (20, 38, 77)
NAVY_LT = (38, 62, 110)
RED = (179, 38, 30)
TEAL = (15, 118, 110)
GOLD = (158, 110, 8)
GREY = (90, 90, 90)
RULE = (180, 172, 150)
CARD = (255, 255, 255)
SKY = (174, 205, 226)
SEA = (58, 110, 165)

# Region -> (label, colour). Bar segments and map pins use these colours.
REGIONS = [
    ("EAST ASIA", (176, 42, 38)),
    ("SOUTH ASIA", (214, 110, 20)),
    ("AFRICA", (120, 90, 20)),
    ("GULF", (15, 118, 110)),
    ("LEVANT", (90, 60, 140)),
    ("W. EUROPE", (40, 90, 160)),
    ("E. EUROPE", (90, 90, 160)),
    ("N. AMERICA", (30, 60, 120)),
    ("LATIN AM.", (200, 60, 110)),
    ("GLOBAL", (90, 90, 90)),
]
REGION = {name: colour for name, colour in REGIONS}

CONF_COLOUR = {
    "CONFIRMED": (15, 118, 110),
    "REPORTED": (158, 110, 8),
    "CLAIM": (179, 38, 30),
    "OFFICIAL": (20, 38, 77),
}

# ---------------------------------------------------------------- stories
# kind: hero (4 big cards) | mid (6 cards, scene left) | brief (27, 1+1 lines)
# conf: CONFIRMED / REPORTED / CLAIM / OFFICIAL on EVERY story.
# coords: (lon, lat) for the world-map pin/dot.
HEROES = [
    {
        "n": 1, "region": "EAST ASIA", "fields": "Maritime · Diplomacy",
        "headline": "CHINA FIRES WATER CANNON — TWICE",
        "body": ("CCG-4304 blasts the BRP Teresa Magbanua twice off Luzon, "
                 "blocking it from research ship Tan Suo Er Hao, which had "
                 "spent nine days in the Philippine EEZ."),
        "why": ("WHY IT MATTERS: Beijing and Manila tell opposite stories "
                "of the same sea."),
        "sources": "Reuters · GMA News", "conf": "CONFIRMED",
        "coords": (121.0, 18.5), "scene": "scs",
    },
    {
        "n": 2, "region": "SOUTH ASIA", "fields": "Terrorism · Mining",
        "headline": "EIGHT HOSTAGES KILLED AT PAKISTAN MINE",
        "body": ("Gunmen stormed the Reko Diq copper-gold camp in Balochistan "
                 "overnight. An Australian, two South Africans and five "
                 "Pakistanis were killed; seven attackers died."),
        "why": ("WHY IT MATTERS: Pakistan's biggest mining bet, attacked "
                "on its first big test."),
        "sources": "AP · Al Jazeera", "conf": "CONFIRMED",
        "coords": (62.0, 29.0), "scene": "rekodiq",
    },
    {
        "n": 3, "region": "AFRICA", "fields": "Conflict · Security",
        "headline": "AT LEAST 30 KILLED IN NIGERIA RAIDS",
        "body": ("Gunmen hit villages in Plateau State, burning homes in "
                 "Barkin Ladi and Bokkos. A youth group and the state "
                 "government put the toll at 30; no group claimed it."),
        "why": ("WHY IT MATTERS: Central Nigeria's deadliest village raids "
                "in months."),
        "sources": "Reuters · Al Jazeera", "conf": "CONFIRMED",
        "coords": (9.0, 9.5), "scene": "nigeria",
    },
    {
        "n": 4, "region": "E. EUROPE", "fields": "War · Defence",
        "headline": "25 MISSILES DOWN, 10 KILLED IN UKRAINE",
        "body": ("Russia fired 25 cruise missiles — all shot down, Kyiv "
                 "says — and launched 120+ drones overnight. At least 10 "
                 "people were killed across Ukraine, authorities say."),
        "why": ("WHY IT MATTERS: A night of air war as winter closes in — "
                "Kyiv's defences held."),
        "sources": "AP · Al Jazeera", "conf": "CONFIRMED",
        "coords": (30.5, 50.5), "scene": "ukraine",
    },
]

MIDS = [
    {
        "n": 5, "region": "GULF", "fields": "Aviation · Defence",
        "headline": "IRAN CLAIMS FRIENDLY FIRE IN F-16 LOSS",
        "body": ("Jet down Fri 4 Dec; pilot rescued by drone boat. "
                 "Sat: Iran claims friendly fire; US says cause under "
                 "investigation."),
        "sources": "CNN · Al Jazeera", "conf": "CLAIM",
        "coords": (56.5, 26.5), "scene": "hormuz",
    },
    {
        "n": 6, "region": "LEVANT", "fields": "Humanitarian · Climate",
        "headline": "GAZA FLOODS DEEPEN; UN CHIEF PRESSES ISRAEL",
        "body": ("Rain floods displacement tents again; a boy of five is "
                 "among the dead. Guterres urges Israel to clear aid "
                 "obstacles."),
        "sources": "Al Jazeera · UN", "conf": "CONFIRMED",
        "coords": (34.5, 31.5), "scene": "gaza",
    },
    {
        "n": 7, "region": "GLOBAL", "fields": "Markets · Crypto",
        "headline": "BITCOIN CRASHES BELOW $50,000",
        "body": ("Fri 4 Dec close (chart dated): low $41,679, lowest since "
                 "Jan 2024. Sat 11:17 UTC: $43,843. S&P −1.47%, "
                 "Nasdaq −2.37%."),
        "sources": "Yahoo Finance · Bloomberg", "conf": "REPORTED",
        "coords": (-74.0, 40.7), "scene": "bitcoin",
    },
    {
        "n": 8, "region": "N. AMERICA", "fields": "Justice · Military",
        "headline": "FORT HOOD SHOOTER EXECUTED BY FIRING SQUAD",
        "body": ("Nidal Hasan, 56, dead 1:17pm CT — first US military "
                 "execution since 1961. He killed 13 in 2009."),
        "sources": "AP · USA Today", "conf": "CONFIRMED",
        "coords": (-97.8, 31.1), "scene": "forthood",
    },
    {
        "n": 9, "region": "EAST ASIA", "fields": "Space · Defence",
        "headline": "US ADMIRAL: CHINA TESTED ORBITAL WEAPON",
        "body": ("Paparo: Beijing fired a weapon from satellite Shiyan-33 "
                 "in late Oct, aiming at an Earth-launched missile. "
                 "Unclear if it worked."),
        "sources": "Reuters · TWZ", "conf": "REPORTED",
        "coords": (104.0, 35.0), "scene": "space",
    },
    {
        "n": 10, "region": "W. EUROPE", "fields": "Intelligence · War",
        "headline": "MI6: 600,000+ RUSSIAN TROOPS KILLED",
        "body": ("Spy chief Metreweli, at the Doha Forum: 1.6m+ Russian "
                 "casualties; 50,000 killed or wounded a month."),
        "sources": "AP · CNN", "conf": "REPORTED",
        "coords": (37.6, 55.7), "scene": "mi6",
    },
]

# Briefs: headline fits ONE line (asserted in code); meta line carries
# region, two sources and the confidence tag. Numbers run 11-37 in order.
BRIEFS = [
    (11, "LEVANT", "Hezbollah chief vows protests against Beirut govt",
     "Reuters · Al Jazeera", "CONFIRMED", (35.5, 33.9)),
    (12, "AFRICA", "Gambia votes as Barrow seeks a third term",
     "Al Jazeera · IEC Gambia", "CONFIRMED", (-16.6, 13.5)),
    (13, "GULF", "Houthis hit Saudi Red Sea port; Sanaa bombed",
     "Al Jazeera · Coalition", "CONFIRMED", (44.2, 15.4)),
    (14, "N. AMERICA", "Mangione: 'not a hero' in court filing",
     "AP · Court filing", "CONFIRMED", (-74.0, 40.7)),
    (15, "N. AMERICA", "ICE shoots San Antonio man; critical",
     "AP · LULAC", "CONFIRMED", (-98.5, 29.4)),
    (16, "N. AMERICA", "Democrats move to curb Trump's Iran war powers",
     "AP · US Congress", "REPORTED", (-77.0, 38.9)),
    (17, "W. EUROPE", "Mercedes saves German plants in €7bn deal",
     "Reuters · Company", "CONFIRMED", (9.2, 48.8)),
    (18, "SOUTH ASIA", "Indian Oil approves $1.8bn green projects",
     "Reuters · Company", "CONFIRMED", (77.2, 28.6)),
    (19, "SOUTH ASIA", "India confident on FY27 4.3% deficit target",
     "Reuters · Ministry", "OFFICIAL", (77.2, 28.6)),
    (20, "SOUTH ASIA", "Narang named India's Olympic chief",
     "Reuters · IOA", "CONFIRMED", (77.2, 28.6)),
    (21, "GLOBAL", "Binance launches $10m AI-encryption fund",
     "Reuters · Company", "CONFIRMED", (103.8, 1.35)),
    (22, "GLOBAL", "NSA, tech giants warn AI threatens encryption",
     "Al Jazeera · NSA", "REPORTED", (-76.8, 39.1)),
    (23, "W. EUROPE", "Italian health workers march in Rome",
     "Reuters · Unions", "CONFIRMED", (12.5, 41.9)),
    (24, "W. EUROPE", "Errol Musk in Rome ICU after mini-stroke",
     "Reuters · Hospital", "CONFIRMED", (12.5, 41.9)),
    (25, "LATIN AM.", "Brazil court weighs cut to Bolsonaro sentence",
     "Al Jazeera · Court", "CONFIRMED", (-47.9, -15.8)),
    (26, "LATIN AM.", "Stones thrown at Machado's convoy",
     "Al Jazeera · Opposition", "CONFIRMED", (-66.9, 10.5)),
    (27, "N. AMERICA", "Trump pardons Billie Holiday posthumously",
     "Al Jazeera · White House", "CONFIRMED", (-77.0, 38.9)),
    (28, "W. EUROPE", "England seal Women's World Cup berth",
     "Reuters · UEFA", "CONFIRMED", (-0.28, 51.56)),
    (29, "GULF", "Hadjar takes first F1 pole in Abu Dhabi",
     "Reuters · FIA", "CONFIRMED", (54.4, 24.5)),
    (30, "E. EUROPE", "Serbia to halt arms exports to Israel",
     "Al Jazeera · Students", "REPORTED", (20.5, 44.8)),
    (31, "GULF", "Qatar PM: diplomacy takes courage",
     "Al Jazeera · Doha Forum", "CONFIRMED", (51.5, 25.3)),
    (32, "SOUTH ASIA", "Rare white lion cubs delight Pakistan zoo",
     "Al Jazeera · Zoo", "CONFIRMED", (74.3, 31.5)),
    (33, "N. AMERICA", "US top court to hear assault-weapon cases",
     "Al Jazeera · Court", "CONFIRMED", (-77.0, 38.9)),
    (34, "GULF", "Tanker hit by projectile off Fujairah",
     "Reuters · UKMTO", "REPORTED", (56.3, 25.1)),
    (35, "AFRICA", "Ebola cases pass 12,500; 6,166 dead",
     "Africa CDC · AP", "CONFIRMED", (15.3, -4.3)),
    (36, "GULF", "Araghchi: US achieved none of its Iran war goals",
     "Al Jazeera · Doha Forum", "CONFIRMED", (51.5, 25.3)),
    (37, "SOUTH ASIA", "First snowfall blankets Kashmir",
     "Al Jazeera · Met office", "CONFIRMED", (74.9, 34.1)),
]

# Fields carried by the briefs (heroes/mids carry theirs inline above).
BRIEF_FIELDS = {
    11: "Politics · Conflict", 12: "Elections · Politics",
    13: "Conflict · Shipping", 14: "Justice · Courts",
    15: "Immigration · Law enforcement", 16: "Politics · War powers",
    17: "Labour · Auto", 18: "Energy · Climate",
    19: "Economy · Fiscal", 20: "Sport · Olympics",
    21: "Crypto · Technology", 22: "Technology · Cybersecurity",
    23: "Labour · Health", 24: "People", 25: "Justice · Politics",
    26: "Politics", 27: "Politics · Culture", 28: "Sport",
    29: "Sport · Motorsport", 30: "Arms trade · Defence",
    31: "Diplomacy", 32: "Wildlife", 33: "Courts · Guns",
    34: "Maritime · Energy", 35: "Health · Epidemic",
    36: "Diplomacy · War", 37: "Climate · Weather",
}

# DAY IN NUMBERS: (big figure, label, story number). Each figure is a
# verified Sat 5 Dec number (Bitcoin: Fri 4 Dec close, labelled as such).
NUMBERS = [
    ("30+", "KILLED IN NIGERIA RAIDS", "3"),
    ("8", "HOSTAGES KILLED, REKO DIQ", "2"),
    ("25", "MISSILES SHOT DOWN, UKRAINE", "4"),
    ("12,500", "EBOLA CASES, AFRICA CDC", "35"),
    ("600,000+", "RUSSIAN TROOPS KILLED, MI6", "10"),
    ("<$50,000", "BITCOIN, FRI 4 DEC CLOSE", "7"),
]

# UTC timeline: (HH:MM UTC, beat). All times verified from wire timestamps.
TIMELINE = [
    ("02:14", "F-16 crash report published; pilot rescued"),
    ("12:31", "Houthis hit Saudi Red Sea port"),
    ("13:19", "India IOC approves $1.8bn green projects"),
    ("15:20", "Araghchi: US war goals failed (Doha Forum)"),
    ("16:51", "Nigeria toll confirmed: at least 30 killed"),
    ("17:25", "China water cannon, second blast off Luzon"),
    ("19:17", "Fort Hood execution confirmed (1:17pm CT)"),
]

# DATE CHECK: stories that look like today but are not, split per day.
DATECHECK = [
    ("FRI 4 DEC", ["F-16 jet went down", "Gaza force announced (500 troops)",
                    "Waltz named press secretary", "Fri market close (chart dated)"]),
    ("THU 3 DEC", ["WMO El Niño update", "Germany orders IRIS-T for Ukraine",
                    "Russia summons UK & French envoys", "Huang Senate testimony"]),
    ("WED 2 DEC", ["Buffett dies, 96", "UAE quits Sudan Quad",
                    "Kyiv mall strike (3rd day)", "Gaza tents first flooded"]),
    ("NOT YET", ["Gambia result", "F-16 cause (probe open)",
                  "Who attacked Reko Diq", "Gaza force start date"]),
]

FOOTER = ("SOURCES: Reuters · AP · Al Jazeera · CNN · TWZ · Yahoo Finance · Bloomberg · Africa CDC · UKMTO · "
          "HOW TO READ: at thumbnail size — the date, three leads, six numbers. At full size — 37 stories by region.")

# ---------------------------------------------------------------- fonts
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_SERIF = "DejaVuSerif-Bold.ttf"
F_SANS = "LiberationSans-Regular.ttf"
F_SANSB = "LiberationSans-Bold.ttf"


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, width):
    """Greedy word wrap; returns list of lines, each fitting `width`."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, f, width, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns (lines_used, bottom_y). Raises on overflow."""
    if leading is None:
        leading = f.size + 3
    lines = wrap(draw, text, f, width)
    if max_lines is not None and len(lines) > max_lines:
        raise SystemExit(
            "OVERFLOW: %r needs %d lines, max %d (width %d)"
            % (text[:48], len(lines), max_lines, width))
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return len(lines), y


def one_line(draw, x, y, text, f, width, fill):
    if draw.textlength(text, font=f) > width:
        raise SystemExit(
            "OVERFLOW single line: %r is %dpx, max %dpx"
            % (text, draw.textlength(text, font=f), width))
    draw.text((x, y), text, font=f, fill=fill)


def tag(draw, x, y, conf, f):
    """Confidence tag: coloured pill with white text. Returns right edge."""
    col = CONF_COLOUR[conf]
    w = draw.textlength(conf, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + f.size + 5], radius=3, fill=col)
    draw.text((x + 5, y + 2), conf, font=f, fill=(255, 255, 255))
    return x + w


# ---------------------------------------------------------------- scenes
# Each scene draws a full-bleed illustration for one picture story inside
# the box (x, y, w, h). No generic icons: every scene is drawn for its story.

def scene_scs(d, x, y, w, h):
    """South China Sea: sea, Luzon coast right, two ships, water cannon."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    for i in range(5):
        yy = y + 12 + i * 22
        d.line([x + 8, yy, x + w - 8, yy + 6], fill=(120, 170, 210), width=2)
    # Luzon coast (right edge)
    d.polygon([(x + w - 8, y), (x + w, y), (x + w, y + h),
               (x + w - 34, y + h), (x + w - 22, y + h * 0.55),
               (x + w - 30, y + h * 0.25)], fill=(196, 164, 120))
    d.text((x + w - 66, y + 6), "LUZON", font=font(F_SANSB, 10),
           fill=(255, 255, 255))
    # dashed nine-dash line
    for i in range(7):
        yy = y + 18 + i * 13
        d.line([x + 26, yy, x + 40, yy], fill=(255, 255, 255), width=2)
    # research ship Tan Suo Er Hao (centre)
    sx, sy = x + w // 2 - 30, y + h // 2 - 6
    d.polygon([(sx, sy), (sx + 62, sy), (sx + 56, sy + 12), (sx + 6, sy + 12)],
              fill=(230, 230, 230))
    d.rectangle([sx + 18, sy - 12, sx + 34, sy], fill=(200, 200, 200))
    d.text((sx - 8, sy + 16), "TAN SUO ER HAO", font=font(F_SANSB, 9),
           fill=(255, 255, 255))
    # CCG-4304 (left) firing water cannon at BRP Teresa Magbanua (right)
    ax, ay = x + 14, y + h - 42
    d.polygon([(ax, ay), (ax + 46, ay), (ax + 42, ay + 10), (ax + 4, ay + 10)],
              fill=(120, 120, 120))
    d.rectangle([ax + 10, ay - 9, ax + 22, ay], fill=(100, 100, 100))
    bx, by = x + w - 78, y + h - 42
    d.polygon([(bx, by), (bx + 46, by), (bx + 42, by + 10), (bx + 4, by + 10)],
              fill=(255, 255, 255))
    d.rectangle([bx + 10, by - 9, bx + 22, by], fill=(220, 220, 220))
    for k in range(3):
        d.line([ax + 46, ay + 2 + k * 3, bx - 2, by + 2 + k * 3],
               fill=(190, 225, 245), width=3)
    d.text((x + 10, y + h - 16), "WATER CANNON ×2", font=font(F_SANSB, 10),
           fill=(255, 255, 255))


def scene_rekodiq(d, x, y, w, h):
    """Reko Diq: dusk desert, mine camp, mountains."""
    d.rectangle([x, y, x + w, y + h * 0.45], fill=(232, 150, 80))
    d.ellipse([x + w - 46, y + 8, x + w - 14, y + 40], fill=(255, 214, 130))
    d.polygon([(x, y + h * 0.45), (x + w * 0.25, y + h * 0.22),
               (x + w * 0.5, y + h * 0.45)], fill=(120, 90, 110))
    d.polygon([(x + w * 0.45, y + h * 0.45), (x + w * 0.7, y + h * 0.18),
               (x + w * 0.95, y + h * 0.45)], fill=(100, 75, 95))
    d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(206, 164, 110))
    d.polygon([(x, y + h * 0.62), (x + w * 0.4, y + h * 0.55),
               (x + w, y + h * 0.66), (x + w, y + h), (x, y + h)],
              fill=(186, 142, 92))
    # camp: processing sheds + fence
    for cx in (x + 18, x + 62, x + 106):
        d.rectangle([cx, y + h - 46, cx + 34, y + h - 18], fill=(90, 70, 60))
        d.polygon([(cx - 3, y + h - 46), (cx + 17, y + h - 58),
                   (cx + 37, y + h - 46)], fill=(70, 55, 48))
    for fx in range(x + 8, x + w - 8, 14):
        d.line([fx, y + h - 18, fx, y + h - 6], fill=(60, 45, 38), width=2)
    d.line([x + 8, y + h - 14, x + w - 8, y + h - 14], fill=(60, 45, 38), width=2)
    d.text((x + 34, y + 6), "REKO DIQ · BALOCHISTAN", font=font(F_SANSB, 10),
           fill=(60, 30, 20))


def scene_nigeria(d, x, y, w, h):
    """Nigeria outline map, Plateau State highlighted, two pins."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 220))
    # rough Nigeria polygon (in box coords)
    poly = [(0.12, 0.10), (0.30, 0.06), (0.55, 0.10), (0.80, 0.06),
            (0.92, 0.22), (0.88, 0.45), (0.82, 0.70), (0.70, 0.92),
            (0.55, 0.86), (0.42, 0.94), (0.28, 0.80), (0.14, 0.62),
            (0.06, 0.38), (0.08, 0.20)]
    pts = [(x + px * w, y + py * h) for px, py in poly]
    d.polygon(pts, fill=(196, 210, 170), outline=(90, 110, 70))
    # Plateau State (centre-east) highlighted
    plat = [(0.48, 0.34), (0.60, 0.32), (0.66, 0.44), (0.60, 0.56),
            (0.48, 0.54), (0.44, 0.44)]
    d.polygon([(x + px * w, y + py * h) for px, py in plat],
              fill=RED, outline=(120, 20, 16))
    for px, py, lab in ((0.52, 0.40, "BARKIN LADI"), (0.58, 0.48, "BOKKOS")):
        cx, cy = x + px * w, y + py * h
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                  outline=(255, 255, 255))
    d.text((x + 34, y + 6), "NIGERIA — PLATEAU STATE",
           font=font(F_SANSB, 10), fill=(40, 50, 30))
    d.text((x + 10, y + h - 18), "AT LEAST 30 KILLED",
           font=font(F_SANSB, 11), fill=RED)


def scene_ukraine(d, x, y, w, h):
    """Night interception diagram: drones, missiles, bursts, tally bar."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 54))
    for sx, sy in ((0.15, 0.2), (0.35, 0.12), (0.55, 0.25), (0.75, 0.15),
                   (0.9, 0.3), (0.25, 0.35), (0.65, 0.4)):
        d.ellipse([x + sx * w - 1, y + sy * h - 1, x + sx * w + 1, y + sy * h + 1],
                  fill=(255, 255, 255))
    # incoming drones (small triangles, dotted paths)
    for i, (dx, dy) in enumerate(((0.12, 0.55), (0.4, 0.45), (0.68, 0.6))):
        cx, cy = x + dx * w, y + dy * h
        d.polygon([(cx, cy - 5), (cx + 8, cy + 4), (cx - 8, cy + 4)],
                  fill=(200, 200, 200))
        d.line([cx, cy + 6, cx, cy + 26], fill=(150, 150, 150), width=1)
    # interception bursts
    for bx, by in ((0.3, 0.38), (0.62, 0.30), (0.85, 0.48)):
        cx, cy = x + bx * w, y + by * h
        for ang in range(0, 360, 45):
            ex = cx + 12 * math.cos(math.radians(ang))
            ey = cy + 12 * math.sin(math.radians(ang))
            d.line([cx, cy, ex, ey], fill=(255, 210, 60), width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 220, 90))
    # ground + tally
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(30, 50, 80))
    d.text((x + 10, y + h - 22), "25 / 25 MISSILES DOWN · 120+ DRONES",
           font=font(F_SANSB, 11), fill=(255, 220, 90))
    d.text((x + 34, y + 6), "KYIV — OVERNIGHT", font=font(F_SANSB, 10),
           fill=(255, 255, 255))


def scene_hormuz(d, x, y, w, h):
    """Strait of Hormuz map: Gulf left, strait narrows, Oman below, jet."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    # Iran (top) and Oman / UAE (bottom) land
    d.polygon([(x, y), (x + w, y), (x + w, y + h * 0.30),
               (x + w * 0.62, y + h * 0.42), (x + w * 0.45, y + h * 0.30),
               (x + w * 0.28, y + h * 0.38), (x, y + h * 0.28)],
              fill=(206, 190, 150))
    d.polygon([(x, y + h), (x + w, y + h), (x + w, y + h * 0.72),
               (x + w * 0.70, y + h * 0.62), (x + w * 0.55, y + h * 0.78),
               (x + w * 0.30, y + h * 0.70), (x, y + h * 0.82)],
              fill=(196, 180, 140))
    d.text((x + 34, y + 8), "IRAN", font=font(F_SANSB, 9), fill=(90, 70, 40))
    # strait arrow + jet silhouette + parachute
    jx, jy = x + w * 0.55, y + h * 0.45
    d.polygon([(jx - 16, jy), (jx + 14, jy - 5), (jx + 20, jy),
               (jx + 14, jy + 5)], fill=(40, 40, 40))
    d.polygon([(jx - 2, jy - 4), (jx + 6, jy - 12), (jx + 8, jy - 4)],
              fill=(40, 40, 40))
    d.ellipse([jx + 30, jy - 26, jx + 46, jy - 10], outline=RED, width=2)
    d.line([jx + 38, jy - 10, jx + 38, jy - 2], fill=RED, width=2)
    d.ellipse([jx + 34, jy - 2, jx + 42, jy + 6], fill=RED)
    # drone boat
    bx, by = x + w * 0.68, y + h * 0.62
    d.polygon([(bx, by), (bx + 26, by), (bx + 22, by + 7), (bx + 4, by + 7)],
              fill=(230, 230, 230))
    d.text((x + w - 62, y + h - 16), "CAUSE: ?", font=font(F_SANSB, 11),
           fill=(255, 255, 255))


def scene_gaza(d, x, y, w, h):
    """Gaza floods: grey rain sky, tents half-submerged in flood water."""
    d.rectangle([x, y, x + w, y + h * 0.5], fill=(120, 125, 130))
    for i in range(14):
        rx = x + 8 + (i * 17) % (w - 10)
        ry = y + 6 + (i * 7) % int(h * 0.4)
        d.line([rx, ry, rx - 5, ry + 10], fill=(200, 205, 210), width=2)
    d.rectangle([x, y + h * 0.5, x + w, y + h], fill=(70, 110, 150))
    for i in range(3):
        wy = y + h * (0.58 + i * 0.12)
        d.line([x + 6, wy, x + w - 6, wy + 4], fill=(120, 165, 200), width=2)
    # tents: triangles, lower halves in water
    for i, tx in enumerate((0.10, 0.38, 0.66)):
        cx = x + tx * w
        base = y + h * 0.82
        d.polygon([(cx - 26, base), (cx, y + h * 0.52), (cx + 26, base)],
                  fill=(228, 220, 200), outline=(120, 110, 95))
        d.line([cx - 26, base, cx + 26, base], fill=(70, 110, 150), width=3)
        if i == 1:
            d.polygon([(cx - 26, base), (cx, y + h * 0.52), (cx + 26, base)],
                      outline=(70, 110, 150))
    d.text((x + 34, y + 8), "GAZA RAIN", font=font(F_SANSB, 9),
           fill=(255, 255, 255))


def scene_bitcoin(d, x, y, w, h):
    """Dated market chart: BTC plunge Fri 4 Dec, $50k line, low marked."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + h], outline=(200, 200, 200))
    d.text((x + 34, y + 6), "FRI 4 DEC", font=font(F_SANSB, 9), fill=INK)
    # $50k dashed line (starts right of the label zone)
    ly = y + h * 0.42
    for dx in range(int(x + 30), int(x + w - 6), 10):
        d.line([dx, ly, dx + 5, ly], fill=RED, width=2)
    d.text((x + 4, ly - 13), "$50,000", font=font(F_SANSB, 9), fill=RED)
    # BTC line: 60k -> 41.7k
    pts = [(0.30, 0.16), (0.42, 0.22), (0.52, 0.20), (0.62, 0.36),
           (0.70, 0.55), (0.76, 0.74), (0.86, 0.62), (0.95, 0.68)]
    xy = [(x + px * w, y + py * h) for px, py in pts]
    d.line(xy, fill=RED, width=3, joint="curve")
    d.ellipse([xy[5][0] - 4, xy[5][1] - 4, xy[5][0] + 4, xy[5][1] + 4],
              fill=RED)
    d.text((x + 6, y + h - 13), "LOW $41,679",
           font=font(F_SANSB, 9), fill=RED)


def scene_forthood(d, x, y, w, h):
    """Fort Hood gate, flag at half-staff, dusk sky."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(214, 150, 90))
    d.ellipse([x + w - 40, y + 10, x + w - 12, y + 38], fill=(255, 220, 150))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(120, 100, 80))
    # gate posts + sign
    d.rectangle([x + 14, y + h - 52, x + 24, y + h - 8], fill=(70, 60, 55))
    d.rectangle([x + w - 24, y + h - 52, x + w - 14, y + h - 8],
                fill=(70, 60, 55))
    d.rectangle([x + 24, y + h - 52, x + w - 24, y + h - 40],
                fill=(90, 78, 68))
    d.text((x + w // 2 - 26, y + h - 50), "FORT HOOD",
           font=font(F_SANSB, 9), fill=(255, 255, 255))
    # flagpole + flag at half-staff (right of the gate sign text)
    fx = x + w * 0.80
    d.line([fx, y + 12, fx, y + h - 8], fill=(60, 60, 60), width=3)
    d.polygon([(fx, y + 30), (fx + 18, y + 35), (fx, y + 40)],
              fill=(179, 38, 30))
    d.polygon([(fx, y + 30), (fx + 18, y + 35), (fx, y + 40)],
              outline=(255, 255, 255))


def scene_space(d, x, y, w, h):
    """Orbital intercept diagram: Earth arc, orbit, Shiyan-33, burst."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    for sx, sy in ((0.1, 0.15), (0.3, 0.08), (0.5, 0.2), (0.7, 0.1),
                   (0.88, 0.18), (0.2, 0.3), (0.45, 0.32)):
        d.ellipse([x + sx * w - 1, y + sy * h - 1, x + sx * w + 1, y + sy * h + 1],
                  fill=(255, 255, 255))
    # Earth dome, clipped to the scene box (polygon arc, never overflows)
    cxm, cym = x + w * 0.5, y + h * 1.235
    rx, ry = w * 0.75, h * 0.515
    pts = [(x, y + h)]
    for deg in range(180, 361, 3):
        px = cxm + rx * math.cos(math.radians(deg))
        py = cym + ry * math.sin(math.radians(deg))
        if y <= py <= y + h and x <= px <= x + w:
            pts.append((px, py))
    pts.append((x + w, y + h))
    d.polygon(pts, fill=(40, 90, 160))
    d.line(pts[1:-1], fill=(120, 180, 230), width=2)
    # dashed orbit
    for a in range(0, 360, 12):
        ox = x + w * 0.5 + (w * 0.44) * math.cos(math.radians(a))
        oy = y + h * 0.42 + (h * 0.26) * math.sin(math.radians(a))
        d.ellipse([ox - 1, oy - 1, ox + 1, oy + 1], fill=(150, 180, 220))
    # satellite Shiyan-33
    sx, sy = x + w * 0.68, y + h * 0.24
    d.rectangle([sx - 12, sy - 7, sx + 12, sy + 7], fill=(200, 200, 200))
    d.rectangle([sx - 30, sy - 4, sx - 12, sy + 4], fill=(60, 90, 180))
    d.rectangle([sx + 12, sy - 4, sx + 30, sy + 4], fill=(60, 90, 180))
    # projectile + burst
    bx, by = x + w * 0.42, y + h * 0.52
    d.line([sx - 8, sy + 6, bx, by], fill=(255, 210, 60), width=2)
    for ang in range(0, 360, 45):
        ex = bx + 10 * math.cos(math.radians(ang))
        ey = by + 10 * math.sin(math.radians(ang))
        d.line([bx, by, ex, ey], fill=(255, 210, 60), width=2)
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 220, 90))
    d.text((x + 34, y + 8), "SHIYAN-33", font=font(F_SANSB, 9),
           fill=(255, 255, 255))


def scene_mi6(d, x, y, w, h):
    """MI6 HQ silhouette on the Thames + the 600,000 figure."""
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(150, 170, 200))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(70, 110, 150))
    # Vauxhall Cross stepped silhouette, sized to the box
    base = y + h * 0.62
    widths = (0.80 * w, 0.64 * w, 0.48 * w, 0.34 * w)
    heights = (0.14 * h, 0.12 * h, 0.10 * h, 0.09 * h)
    bx = x + 0.10 * w
    top = base
    for ww, hh in zip(widths, heights):
        top -= hh
        d.rectangle([bx + (widths[0] - ww) / 2, top,
                     bx + (widths[0] - ww) / 2 + ww, top + hh],
                    fill=(90, 100, 115))
    for wy in range(int(top) + 5, int(base) - 4, 9):
        d.line([bx + 4, wy, bx + widths[0] - 4, wy], fill=(120, 150, 180),
               width=1)
    d.text((x + 34, y + 8), "LONDON", font=font(F_SANSB, 9),
           fill=(255, 255, 255))
    d.text((x + 8, y + h - 32), "600,000+", font=font(F_SANSB, 19),
           fill=(255, 255, 255))
    d.text((x + 8, y + h - 11), "RUSSIAN TROOPS",
           font=font(F_SANSB, 8), fill=(255, 220, 120))


SCENES = {
    "scs": scene_scs, "rekodiq": scene_rekodiq, "nigeria": scene_nigeria,
    "ukraine": scene_ukraine, "hormuz": scene_hormuz, "gaza": scene_gaza,
    "bitcoin": scene_bitcoin, "forthood": scene_forthood,
    "space": scene_space, "mi6": scene_mi6,
}


# ---------------------------------------------------------------- world map
# Rough continent polygons in (lon, lat). Dotted map: a dot where land.
LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 80), (-85, 66),
     (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-105, 20),
     (-95, 16), (-90, 14), (-83, 9), (-79, 9), (-86, 12), (-92, 15),
     (-97, 16), (-105, 20), (-110, 23), (-114, 28), (-120, 34), (-125, 40),
     (-124, 48), (-130, 55), (-145, 60), (-155, 58), (-165, 60)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-70, -52), (-66, -55),
     (-68, -50), (-65, -45), (-62, -40), (-58, -35), (-52, -32), (-48, -28),
     (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
     (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, 0), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (26, -34),
     (32, -29), (35, -24), (40, -16), (40, -10), (42, -4), (46, 0),
     (51, 2), (51, 10), (48, 11), (44, 11), (40, 15), (38, 18), (37, 22),
     (35, 28), (32, 31), (25, 32), (19, 33), (11, 34), (10, 37)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49),
     (0, 51), (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62),
     (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (32, 68), (35, 66),
     (40, 64), (44, 60), (48, 58), (50, 55), (48, 52), (44, 50), (40, 48),
     (38, 46), (35, 44), (32, 42), (30, 40), (28, 38), (26, 36), (23, 36),
     (22, 38), (19, 40), (16, 38), (14, 38), (12, 42), (10, 44), (8, 44),
     (6, 43), (3, 42), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    [(35, 29), (39, 31), (43, 28), (48, 28), (51, 26), (55, 24), (57, 26),
     (59, 22), (58, 18), (55, 17), (52, 15), (48, 14), (44, 13), (43, 12),
     (40, 15), (39, 20), (37, 25)],
    [(68, 23), (72, 20), (73, 16), (76, 10), (77, 8), (80, 7), (80, 10),
     (82, 16), (86, 20), (89, 22), (92, 21), (94, 17), (95, 16), (93, 20),
     (90, 24), (88, 26), (85, 28), (80, 30), (76, 32), (74, 35), (70, 34),
     (68, 28)],
    [(94, 17), (97, 16), (98, 12), (100, 8), (101, 6), (103, 2), (104, 2),
     (103, 5), (105, 9), (106, 10), (109, 13), (109, 16), (106, 20),
     (105, 22), (102, 24), (98, 24), (96, 22), (94, 20)],
    [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7), (114, -8),
     (118, -9), (120, -10), (122, -9), (125, -8), (128, -4), (131, -2),
     (132, 0), (130, 2), (127, 3), (124, 1), (120, 0), (116, 1), (112, -1),
     (108, -3), (104, -5), (100, -2), (97, 2)],
    [(98, 24), (100, 28), (102, 30), (105, 32), (108, 33), (110, 30),
     (112, 28), (114, 24), (116, 22), (118, 25), (120, 28), (122, 30),
     (122, 33), (120, 35), (122, 38), (124, 40), (126, 41), (128, 42),
     (130, 44), (132, 46), (135, 48), (138, 50), (140, 52), (142, 54),
     (140, 58), (138, 60), (135, 62), (140, 65), (145, 66), (150, 68),
     (155, 68), (160, 66), (162, 62), (158, 58), (155, 55), (150, 52),
     (145, 48), (142, 45), (140, 42), (138, 40), (135, 38), (132, 35),
     (130, 33), (128, 30), (126, 28), (124, 25), (122, 23), (120, 20),
     (116, 20), (113, 22), (110, 21), (108, 20), (106, 20), (104, 22),
     (102, 24)],
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
     (141, 38), (141, 41), (142, 44), (143, 44), (141, 42), (140, 39),
     (139, 37), (137, 36), (135, 34), (133, 33), (131, 32)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
     (175, -40), (172, -43), (169, -46)],
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-22, 78),
     (-30, 80), (-40, 78), (-50, 74), (-55, 70), (-53, 66), (-48, 62)],
    [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66), (-24, 65)],
]


def _in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (
                lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(_in_poly(lon, lat, p) for p in LAND)

# ---------------------------------------------------------------- layout
def section_rule(d, y):
    d.line([8, y, 1016, y], fill=RULE, width=1)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead: date is the LARGEST element (0-104) ----
    f_brand = font(F_SANSB, 15)
    f_date = font(F_SANSB, 52)
    f_sub = font(F_SANSB, 14)
    f_meta = font(F_SANSB, 9)
    brand = "THE SATURDAY ATLAS"
    d.text(((W - text_w(d, brand, f_brand)) / 2, 5), brand,
           font=f_brand, fill=NAVY)
    date = "Saturday 5 December 2026"
    d.text(((W - text_w(d, date, f_date)) / 2, 22), date,
           font=f_date, fill=NAVY)
    sub = ("China fires water cannon in the South China Sea · Eight hostages "
           "killed at a Pakistan mine · At least 30 killed in Nigeria raids")
    one_line(d, 8, 79, sub, f_sub, 1008, INK)
    meta = "37 STORIES  ·  10 REGIONS  ·  42 FIELDS  ·  ALL TIMES UTC"
    d.text(((W - text_w(d, meta, f_meta)) / 2, 95), meta,
           font=f_meta, fill=GREY)
    d.line([8, 103, 1016, 103], fill=NAVY, width=2)

    # ---- DAY IN NUMBERS strip (104-152) ----
    f_num = font(F_SANSB, 24)
    f_numlab = font(F_SANSB, 8)
    f_sup = font(F_SANSB, 10)
    d.text((8, 106), "DAY IN NUMBERS", font=font(F_SANSB, 9), fill=NAVY)
    cell_w = 1008 / 6
    for i, (big, lab, story) in enumerate(NUMBERS):
        cx = 8 + i * cell_w
        bw = text_w(d, big, f_num)
        d.text((cx + (cell_w - bw) / 2, 116), big, font=f_num, fill=NAVY)
        sx = cx + (cell_w - bw) / 2 + bw + 2
        d.text((sx, 116), story, font=f_sup, fill=RED)
        lw = text_w(d, lab, f_numlab)
        d.text((cx + (cell_w - lw) / 2, 142), lab, font=f_numlab, fill=GREY)
    section_rule(d, 152)

    # ---- UTC timeline strip (152-182) ----
    f_tl_lab = font(F_SANSB, 9)
    f_tl = font(F_SANS, 10)
    d.text((8, 160), "AS REPORTED\nIN UTC", font=f_tl_lab, fill=NAVY)
    beats = "   ·   ".join("%s %s" % (t, b) for t, b in TIMELINE)
    draw_wrapped(d, 96, 154, beats, f_tl, 920, INK, leading=13, max_lines=2)
    section_rule(d, 182)

    # ---- STORIES BY REGION bar (182-202) ----
    counts = {}
    for s in HEROES + MIDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for n, reg, _h, _s, _c, _coord in BRIEFS:
        counts[reg] = counts.get(reg, 0) + 1
    total = sum(counts.values())
    assert total == 37, "story count %d != 37" % total
    assert len(counts) == 10, "region count %d != 10" % len(counts)
    assert max(counts.values()) * 3 <= total, "one region above 1/3"
    short = {"EAST ASIA": "E ASIA", "SOUTH ASIA": "S ASIA", "AFRICA": "AFRICA",
             "GULF": "GULF", "LEVANT": "LEVANT", "W. EUROPE": "W EUR",
             "E. EUROPE": "E EUR", "N. AMERICA": "N AMER",
             "LATIN AM.": "LATAM", "GLOBAL": "GLOBAL"}
    bx = 8.0
    f_bar = font(F_SANSB, 8)
    for name, _col in REGIONS:
        wseg = 1008 * counts[name] / total
        d.rectangle([bx, 184, bx + wseg, 198], fill=REGION[name])
        lab = "%s %d" % (short[name], counts[name])
        lw = text_w(d, lab, f_bar)
        d.text((bx + (wseg - lw) / 2, 187), lab, font=f_bar,
               fill=(255, 255, 255))
        bx += wseg
    section_rule(d, 202)

    # ---- hero tier: 4 picture stories (202-446) ----
    f_h_head = font(F_SANSB, 15)
    f_h_body = font(F_SANS, 11)
    f_h_why = font(F_SANS, 10)
    f_h_tag = font(F_SANSB, 9)
    f_h_src = font(F_SANS, 9)
    for i, s in enumerate(HEROES):
        cx = 8 + i * (243 + 12)
        cy, cw, chh = 202, 243, 244
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=RULE)
        d.rectangle([cx, cy, cx + cw, cy + 4], fill=REGION[s["region"]])
        SCENES[s["scene"]](d, cx + 1, cy + 5, cw - 2, 100)
        # number badge
        d.ellipse([cx + 8, cy + 12, cx + 30, cy + 34], fill=RED)
        d.text((cx + 15, cy + 15), str(s["n"]), font=font(F_SANSB, 13),
               fill=(255, 255, 255))
        tx = cx + 8
        ty = cy + 110
        _n, ty = draw_wrapped(d, tx, ty, s["headline"], f_h_head, cw - 16,
                              NAVY, leading=17, max_lines=2)
        _n, ty = draw_wrapped(d, tx, ty + 1, s["body"], f_h_body, cw - 16,
                              INK, leading=13, max_lines=4)
        _n, ty = draw_wrapped(d, tx, ty + 1, s["why"], f_h_why, cw - 16,
                              GREY, leading=12, max_lines=2)
        ty += 1
        rx = tag(d, tx, ty, s["conf"], f_h_tag)
        d.text((rx + 6, ty + 1), s["sources"], font=f_h_src, fill=GREY)
        if ty + 14 > cy + chh - 4:
            raise SystemExit("OVERFLOW hero %d tags exceed card" % s["n"])

    # ---- mid picture stories: 6 cards (446-640) ----
    f_m_head = font(F_SANSB, 12)
    f_m_body = font(F_SANS, 10)
    f_m_tag = font(F_SANSB, 9)
    f_m_src = font(F_SANS, 9)
    for i, s in enumerate(MIDS):
        col, row = i % 3, i // 3
        cx = 8 + col * (328 + 12)
        cy = 446 + row * (94 + 6)
        cw, chh = 328, 94
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=RULE)
        d.rectangle([cx, cy, cx + 3, cy + chh], fill=REGION[s["region"]])
        SCENES[s["scene"]](d, cx + 4, cy + 1, 104, chh - 2)
        d.ellipse([cx + 10, cy + 7, cx + 28, cy + 25], fill=RED)
        d.text((cx + 16, cy + 10), str(s["n"]), font=font(F_SANSB, 11),
               fill=(255, 255, 255))
        tx = cx + 116
        ty = cy + 5
        _n, ty = draw_wrapped(d, tx, ty, s["headline"], f_m_head, cw - 124,
                              NAVY, leading=15, max_lines=2)
        _n, ty = draw_wrapped(d, tx, ty + 1, s["body"], f_m_body, cw - 124,
                              INK, leading=13, max_lines=4)
        ty += 2
        rx = tag(d, tx, ty, s["conf"], f_m_tag)
        d.text((rx + 5, ty + 1), s["sources"], font=f_m_src, fill=GREY)
        if ty + 14 > cy + chh - 3:
            raise SystemExit("OVERFLOW mid %d tags exceed card" % s["n"])

    # ---- dotted world map with pins (640-720) ----
    f_map = font(F_SANSB, 8)
    mx0, my0, mw, mh = 8, 640, 1008, 62
    bboxes = []
    for p in LAND:
        lons = [pt[0] for pt in p]
        lats = [pt[1] for pt in p]
        bboxes.append((min(lons), max(lons), min(lats), max(lats)))

    def _on_land(lon, lat):
        for p, (lo0, lo1, la0, la1) in zip(LAND, bboxes):
            if lo0 <= lon <= lo1 and la0 <= lat <= la1:
                if _in_poly(lon, lat, p):
                    return True
        return False

    lon = -180.0
    while lon < 180:
        lat = 84.0
        while lat > -58:
            if _on_land(lon, lat):
                px = mx0 + (lon + 180) / 360 * mw
                py = my0 + (85 - lat) / 145 * mh
                d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(120, 120, 110))
            lat -= 3.5
        lon += 3.0

    def _proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw,
                my0 + (85 - lat) / 145 * mh)

    # brief dots first (navy), then numbered picture pins (red)
    seen = {}
    for n, reg, _h, _s, _c, coord in BRIEFS:
        px, py = _proj(*coord)
        k = coord
        seen[k] = seen.get(k, 0) + 1
        jx = (seen[k] - 1) * 4 - 4
        d.ellipse([px + jx - 2, py - 2, px + jx + 2, py + 2], fill=NAVY)
    for s in HEROES + MIDS:
        px, py = _proj(*s["coords"])
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255))
        num = str(s["n"])
        nw = text_w(d, num, font(F_SANSB, 9))
        d.text((px - nw / 2, py - 6), num, font=font(F_SANSB, 9),
               fill=(255, 255, 255))
    cap = ("WORLD MAP — RED NUMBERS 1–10 = PICTURE STORIES · NAVY DOTS 11–37 = BRIEFS · "
           "7 PINNED AT NEW YORK (MARKETS)")
    d.text(((W - text_w(d, cap, f_map)) / 2, 708), cap, font=f_map, fill=GREY)
    section_rule(d, 720)

    # ---- numbered briefs (720-960): 3 cols x 9 rows, reading order ----
    f_b_head = font(F_SANSB, 11)
    f_b_meta = font(F_SANS, 8)
    for i, (n, reg, head, src, conf, _coord) in enumerate(BRIEFS):
        col, row = i % 3, i // 3
        cx = 8 + col * (328 + 12)
        cy = 722 + row * 26
        d.line([cx, cy + 24, cx + 328, cy + 24], fill=(225, 218, 200))
        num = "%d. " % n
        d.text((cx, cy), num, font=f_b_head, fill=REGION[reg])
        nw = text_w(d, num, f_b_head)
        one_line(d, cx + nw, cy, head, f_b_head, 328 - nw, INK)
        meta = "%s · %s · %s" % (reg, src, conf)
        d.text((cx, cy + 13), meta, font=f_b_meta, fill=GREY)

    # ---- DATE CHECK band (960-1010) ----
    d.rectangle([8, 960, 1016, 1010], fill=(238, 232, 216))
    d.text((14, 962), "DATE CHECK — NOT 5 DECEMBER:",
           font=font(F_SANSB, 10), fill=RED)
    f_dc_h = font(F_SANSB, 9)
    f_dc = font(F_SANS, 8)
    col_w = 1008 / 4
    for i, (day, items) in enumerate(DATECHECK):
        cx = 14 + i * col_w
        d.text((cx, 975), day, font=f_dc_h, fill=NAVY)
        draw_wrapped(d, cx, 986, " · ".join(items), f_dc, col_w - 12,
                     INK, leading=10, max_lines=2)

    # ---- footer (1010-1024) ----
    f_ft = font(F_SANS, 8)
    d.text((8, 1012), FOOTER, font=f_ft, fill=GREY)
    return img


def main():
    img = build()
    assert img.size == (1024, 1024), img.size
    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s %d bytes %s" % (OUT, size, img.size))
    if size >= 1024 * 1024:
        raise SystemExit("FAIL: entry.png %d bytes >= 1 MiB" % size)
    # breadth audit: fields claimed on the masthead (heroes + mids + briefs)
    fields = set()
    for s in HEROES + MIDS:
        fields.update(f.strip() for f in s["fields"].split("·"))
    for n, flds in BRIEF_FIELDS.items():
        fields.update(f.strip() for f in flds.split("·"))
    print("fields (all stories): %d" % len(fields))
    assert len(fields) == 42, "field count %d != 42 on masthead" % len(fields)
    assert len(fields) >= 30
    print("OK")


if __name__ == "__main__":
    main()
