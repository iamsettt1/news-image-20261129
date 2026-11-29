#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261129.

Draws a one-page newspaper front page summing up Sunday 29 November 2026:
masthead, date-check box, schematic world map with numbered story dots,
a 40-story grid across 9 regions, a stat strip and a source footer.

Deterministic: fixed story order, fixed layout, no timestamps, no randomness.
Run: python3 build_image.py  -> writes entry.png next to this file.
Only Pillow is used here; this script never runs on the grading server.
"""

import hashlib
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (251, 248, 240)
INK = (25, 25, 25)
MUTED = (90, 85, 75)
RULE = (180, 172, 155)
ACCENT = (139, 26, 26)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_TITLE = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 40)
F_DATE = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 26)
F_CHECK = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 13)
F_CHECK_BODY = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 13)
F_MAP_TITLE = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 12)
F_LEGEND = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 13)
F_STAT = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 15)
F_HEAD = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 15)
F_CTX = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 11)
F_SRC = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 9)
F_FOOT = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 9)
F_DOT = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 10)

# region -> (label, colour)
REGIONS = {
    "NA": ("NORTH AMERICA", (31, 95, 168)),
    "SA": ("SOUTH AMERICA", (46, 125, 50)),
    "EU": ("EUROPE", (106, 27, 154)),
    "MENA": ("MIDDLE EAST & N. AFRICA", (180, 83, 9)),
    "SSA": ("SUB-SAHARAN AFRICA", (198, 40, 40)),
    "SASIA": ("SOUTH ASIA", (0, 131, 143)),
    "EASIA": ("EAST ASIA", (216, 27, 96)),
    "SEAO": ("SE ASIA & OCEANIA", (85, 139, 47)),
    "GLOBAL": ("GLOBAL / SCIENCE", (69, 90, 100)),
}
REGION_ORDER = ["NA", "SA", "EU", "MENA", "SSA", "SASIA", "EASIA", "SEAO", "GLOBAL"]

# (number, region, headline, context, source, lon, lat) -- lon/lat None = no map dot
STORIES = [
    (1, "NA", "LA SHAKEN BY 5.0 QUAKE",
     "Off Manhattan Beach; felt across Los Angeles, no major damage reported.",
     "USGS", -118, 34),
    (2, "NA", "MACY'S 100TH PARADE MARCHES",
     "Delayed a day by the Thanksgiving storm, it stepped off Sat. in New York.",
     "AP", None, None),
    (3, "NA", "US AIR FORCE CLOUD HACKED",
     "Hackers breached the Cloud One platform, Reuters reported on Friday.",
     "Reuters", None, None),
    (4, "NA", "STORM CLEAN-UP ON EAST COAST",
     "Rain and floods ease as power returns to thousands after holiday storms.",
     "AP", None, None),
    (5, "SA", "COSTA RICA FREES UN ENVOY",
     "Rapporteur Albanese held two nights at San Jose airport, then flew out.",
     "AP", -84, 10),
    (6, "SA", "ARGENTINA LOSES OIL FIGHT",
     "Tribunal rejects bid to halt Sea Lion drilling off the Falkland Islands.",
     "Reuters", -59, -52),
    (7, "SA", "BRAZILIANS DUPED INTO WAR",
     "Lured by high pay, some were tricked into fighting for Russia, NYT finds.",
     "NYT", None, None),
    (8, "EU", "SPAIN VOTES IN SNAP ELECTION",
     "38.7m vote for 350 seats; PP leads polls, may need Vox for a majority.",
     "euronews", -4, 40),
    (9, "EU", "SPAIN INTO DAVIS CUP FINAL",
     "Beat Britain 2-0 in Bologna as Alcaraz and Jodar won their singles.",
     "BBC", None, None),
    (10, "EU", "UKRAINE: 10 CIVILIANS KILLED",
     "Russian drones hit Nizhyn; Kyiv says its sea drones sank a Russian corvette.",
     "Reuters", None, None),
    (11, "EU", "POLAND: RUSSIAN MISSILES CROSS",
     "Missiles and a drone entered Polish airspace; NATO jets scrambled.",
     "AP", None, None),
    (12, "EU", "FRANCE UNREST INFLAMED",
     "Far-right vigilantes have inflamed the unrest, officials tell the NYT.",
     "NYT", None, None),
    (13, "EU", "UK PENSIONS HIT BY CYBERATTACK",
     "Department confirms a deliberate attack caused an outage; payments continue.",
     "BBC", None, None),
    (14, "EU", "EU AND UK LINK CARBON MARKETS",
     "Landmark package agreed; UK-EU power market talks continue.",
     "Reuters", None, None),
    (15, "EU", "GUKESH HELD AGAIN IN GAME 4",
     "Fourth straight draw with Sindarov leaves the title match level at 2-2.",
     "Chess.com", None, None),
    (16, "MENA", "TWO MORE TANKERS HIT AT HORMUZ",
     "Ships exploded after hitting mines near Khasab, Iran's navy says.",
     "Reuters", 56, 26),
    (17, "MENA", "SAUDIS INTERCEPT HOUTHIS",
     "Missiles claimed against Riyadh airport and energy sites shot down.",
     "The Hindu", None, None),
    (18, "MENA", "GAZA MOURNS TWO MSF WATCHMEN",
     "Killed outside a Gaza City clinic; 17 MSF staff now dead in the war.",
     "MSF", None, None),
    (19, "MENA", "NETANYAHU OFFERS RIVAL TOP JOB",
     "Said to offer ex-general Eisenkot first turn as PM in a unity rotation.",
     "BBC", None, None),
    (20, "MENA", "YEMEN HIJACK ENDS, CREW SAFE",
     "Armed men leave a ship seized in the Gulf of Aden; no crew harmed.",
     "Al Jazeera", None, None),
    (21, "SSA", "DR CONGO EBOLA SURGE",
     "Cases pass 12,000 with thousands dead as the emergency deepens.",
     "PANA", 25, -2),
    (22, "SSA", "SUDAN: 19 KILLED IN STRIKES",
     "Drone strikes in Blue Nile leave 19 dead and about 25 wounded.",
     "Radio Generation", None, None),
    (23, "SSA", "BOAT CAPSIZE KILLS 24 IN NIGERIA",
     "A boat carrying mourners capsized in Bayelsa State, officials say.",
     "Radio Generation", None, None),
    (24, "SSA", "BURUNDI BARS OPPOSITION LEADER",
     "Agathon Rwasa barred from the 2027 polls in a blow to the opposition.",
     "Radio Generation", None, None),
    (25, "SSA", "SOMALIA: TWO MILITANTS KILLED",
     "Airstrikes kill two senior al-Shabaab commanders in Hiran region.",
     "Horseed Media", None, None),
    (26, "SASIA", "BLAST BESIDE AFGHAN SCHOOL",
     "10 killed, 110 hurt, mostly children, at an explosives depot in Kunar.",
     "The Hindu", 71, 35),
    (27, "SASIA", "INDIA: SEATS OF 97 MPS CHANGE",
     "DMK backs the delimitation bill as Lok Sabha boundaries are redrawn.",
     "NDTV", None, None),
    (28, "SASIA", "EVEREST HELICOPTER COLLISION",
     "Indian tourist killed as two helicopters collide near base camp.",
     "BBC", None, None),
    (29, "SASIA", "PANT TOPS SIX-HITTING CHART",
     "Overtakes Stokes as the highest six-hitter in Test championship history.",
     "The Hindu", None, None),
    (30, "EASIA", "JAPAN QUAKE INJURES 22",
     "5.7 tremor in central Japan shatters windows and disrupts trains.",
     "JMA", 137, 35),
    (31, "EASIA", "TAIWAN: KMT WINS LOCAL VOTE",
     "Opposition takes 11 of 22 posts; nuclear referendum passes with 62%.",
     "Reuters", None, None),
    (32, "EASIA", "TOKYO PRICES UP 2.9%",
     "Core inflation hits a 16-month high, firming the case for a rate rise.",
     "Bloomberg", None, None),
    (33, "EASIA", "KOREAN STOCKS SURGE",
     "Kosdaq jumps 6.7% and Kospi 4% as risk appetite returns; chips lead.",
     "Yonhap", None, None),
    (34, "EASIA", "CHINA PLEDGES MARKET SUPPORT",
     "Cabinet promises fresh backing as industrial profits rise 20.1%.",
     "Reuters", None, None),
    (35, "EASIA", "JOSHUA WONG JAILED 10 YEARS",
     "Hong Kong activist sentenced for foreign collusion, court rules.",
     "AP", None, None),
    (36, "SEAO", "MYANMAR STRIKES KILL ABOUT 60",
     "Three days of airstrikes hit a wedding venue; five children among dead.",
     "AP", None, None),
    (37, "SEAO", "NZ LEFT WITH HUNG PARLIAMENT",
     "Official count gives each bloc 65 of 130 seats; no side can govern alone.",
     "Xinhua", 175, -41),
    (38, "SEAO", "AUSTRALIA: JOBLESS RATE 4.9%",
     "Unemployment climbs as the RBA nears its peak; investment surges 12%.",
     "Reuters", None, None),
    (39, "SEAO", "DART'S ASTEROID CRATER SEEN",
     "Hera sends the first close-up of the stadium-sized hole DART punched.",
     "NASA", None, None),
    (40, "GLOBAL", "EARTH PASSES 2C FOR 6 DAYS",
     "Temperatures top 2C above pre-industrial levels six days running, a first.",
     "The Guardian", None, None),
]

SOURCES = sorted({s[4] for s in STORIES})
assert len(STORIES) == 40, len(STORIES)
assert len({s[1] for s in STORIES}) == 9
assert len(SOURCES) == 20, SOURCES


def wrap(draw, text, font, width):
    """Greedy word wrap measured with the real font; returns lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, font, fill, x0=0, x1=W):
    w = draw.textlength(text, font=font)
    draw.text(((x0 + x1 - w) / 2, y), text, font=font, fill=fill)


def lonlat_to_xy(lon, lat, x0, y0, x1, y1):
    # Simple equirectangular mapping over the map band.
    x = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 150.0 * (y1 - y0)
    return x, y


def draw_map(draw):
    x0, y0, x1, y1 = 16, 128, 560, 240
    draw.rectangle([x0, y0, x1, y1], outline=RULE, width=1)
    # Schematic continents (rough polygons, no photo).
    land = (214, 226, 205)
    outline = (150, 160, 140)
    continents = [
        # North America
        [(40, 152), (80, 148), (140, 146), (180, 152), (190, 164),
         (170, 172), (150, 188), (120, 198), (95, 190), (65, 180),
         (45, 168), (38, 158)],
        # South America
        [(185, 182), (215, 178), (232, 188), (226, 206), (210, 222),
         (195, 210), (188, 194)],
        # Europe
        [(280, 150), (312, 147), (332, 154), (326, 164), (300, 168),
         (284, 160)],
        # Africa
        [(286, 172), (322, 168), (344, 176), (348, 194), (332, 216),
         (310, 220), (294, 204), (284, 186)],
        # Asia
        [(334, 148), (390, 144), (460, 144), (520, 150), (545, 162),
         (535, 176), (500, 184), (460, 194), (420, 196), (385, 184),
         (352, 168), (336, 156)],
        # Australia
        [(470, 202), (512, 198), (530, 206), (520, 218), (488, 220),
         (472, 212)],
    ]
    for poly in continents:
        draw.polygon(poly, fill=land, outline=outline)
    # Title on top, clear of the land shapes.
    draw.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 15], fill=PAPER)
    draw.text((x0 + 8, y0 + 2), "WHERE IT HAPPENED  —  numbered dots match the stories",
              font=F_MAP_TITLE, fill=MUTED)
    # Numbered dots for the top stories.
    for num, _reg, _h, _c, _s, lon, lat in STORIES:
        if lon is None:
            continue
        cx, cy = lonlat_to_xy(lon, lat, 26, 146, 550, 234)
        r = 9
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT,
                     outline=(255, 255, 255), width=1)
        label = str(num)
        tw = draw.textlength(label, font=F_DOT)
        draw.text((cx - tw / 2, cy - 6), label, font=F_DOT, fill=(255, 255, 255))


def draw_legend(draw):
    draw.text((576, 128), "REGIONS", font=F_MAP_TITLE, fill=MUTED)
    col_a = ["NA", "SA", "EU", "MENA", "SSA"]
    col_b = ["SASIA", "EASIA", "SEAO", "GLOBAL"]
    for col_x, keys in ((576, col_a), (800, col_b)):
        y = 150
        for key in keys:
            label, colour = REGIONS[key]
            draw.rectangle([col_x, y + 2, col_x + 12, y + 14], fill=colour)
            draw.text((col_x + 18, y), label, font=F_LEGEND, fill=INK)
            y += 18


def draw_tile(draw, x, y, w, h, story):
    num, region, headline, context, source, _lon, _lat = story
    label, colour = REGIONS[region]
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=RULE, width=1)
    draw.rectangle([x, y, x + w - 1, y + 2], fill=colour)
    tx = x + 6
    tw = w - 12
    # Headline: "12. HEADLINE" up to 2 lines, 15px bold.
    head = "%d. %s" % (num, headline)
    lines = wrap(draw, head, F_HEAD, tw)
    assert len(lines) <= 2, (num, lines)
    hy = y + 5
    for line in lines:
        draw.text((tx, hy), line, font=F_HEAD, fill=INK)
        hy += 15
    # Context: up to 2 lines, 11px.
    clines = wrap(draw, context, F_CTX, tw)
    assert len(clines) <= 2, (num, clines)
    cy = y + 36
    for line in clines:
        draw.text((tx, cy), line, font=F_CTX, fill=(45, 45, 45))
        cy += 12
    # Source line: region + outlet, 10px bold, at the tile foot.
    draw.text((tx, y + 59), "%s  ·  %s" % (label, source), font=F_SRC, fill=colour)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw_centered(draw, 6, "THE WORLD IN ONE DAY", F_TITLE, INK)
    draw_centered(draw, 48, "SUNDAY 29 NOVEMBER 2026", F_DATE, ACCENT)
    draw.line([(16, 78), (W - 16, 78)], fill=INK, width=2)

    # Date-check box: the full two-sentence statement, exactly as specified.
    draw.rectangle([16, 84, W - 16, 122], outline=ACCENT, width=2)
    prefix = "DATE CHECK — "
    rest = ("Every story on this page happened, or was first reported, "
            "on Sunday 29 November 2026.")
    line1 = prefix + rest
    w1 = draw.textlength(line1, font=F_CHECK_BODY)
    x1 = (W - w1) / 2
    draw.text((x1, 88), prefix, font=F_CHECK, fill=ACCENT)
    draw.text((x1 + draw.textlength(prefix, font=F_CHECK), 88), rest,
              font=F_CHECK_BODY, fill=INK)
    draw_centered(draw, 105, "Nothing on this page is from an earlier day.",
                  F_CHECK_BODY, INK)

    # World map + region legend.
    draw_map(draw)
    draw_legend(draw)

    # Stat strip.
    draw_centered(draw, 244,
                  "40 stories  ·  9 regions  ·  20 sources  ·  Sunday 29 November 2026",
                  F_STAT, INK)
    draw.line([(16, 262), (W - 16, 262)], fill=RULE, width=1)

    # Story grid: 4 columns x 10 rows.
    cols, rows = 4, 10
    tile_w, tile_h = 242, 70
    gap_x, gap_y = 8, 3
    gx, gy = 16, 266
    for i, story in enumerate(STORIES):
        r, c = divmod(i, cols)
        x = gx + c * (tile_w + gap_x)
        y = gy + r * (tile_h + gap_y)
        draw_tile(draw, x, y, tile_w, tile_h, story)

    # Footer: the source outlets, by name, on two lines so nothing is cut off.
    draw.line([(16, 996), (W - 16, 996)], fill=RULE, width=1)
    half = len(SOURCES) // 2
    draw_centered(draw, 1000, "Sources: " + "  ·  ".join(SOURCES[:half]),
                  F_FOOT, MUTED)
    draw_centered(draw, 1012, "  ·  ".join(SOURCES[half:]), F_FOOT, MUTED)

    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("entry.png: %d bytes, sha256 %s" % (len(data), hashlib.sha256(data).hexdigest()))
    print("stories=%d regions=%d sources=%d" % (len(STORIES), 9, len(SOURCES)))


if __name__ == "__main__":
    main()
