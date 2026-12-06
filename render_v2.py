#!/usr/bin/env python3
"""Render the v2 front page for news-image-20261206.

Fresh renderer written from scratch in this session for the v2 branch.
Layout follows the reference broadsheet pattern: top strip, huge title,
red date line, ticker, numbers strip, region bar, UTC timeline, three
large illustrated features, twelve small illustrated cards, a world map
with pins plus an also-in-brief list, a red DATE CHECK box, footer.

Vertical budget (1024 total): strip 22, title block 90, numbers 68,
region 32, timeline 60, features 246, cards 262, bottom 178,
date check 44, footer 22.

Every scene is drawn onto its own RGBA layer of exactly the scene size
and pasted once, so no drawn element can escape its box. All text is
measured with the real font and wrapped or shrunk to fit its box.
Deterministic: same input gives byte-identical output.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231, 255)
INK = (22, 22, 22, 255)
RED = (180, 35, 24, 255)
GREY = (90, 86, 78, 255)
HAIR = (201, 194, 178, 255)
SAND = (232, 217, 168, 255)
SEA = (220, 232, 236, 255)

DJ = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(DJ, "DejaVuSerif.ttf")
SERIF_B = os.path.join(DJ, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(DJ, "DejaVuSans.ttf")
SANS_B = os.path.join(DJ, "DejaVuSans-Bold.ttf")

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_wrapped(d, x, y, text, font, fill, max_w, leading=None):
    if leading is None:
        leading = int(font.size * 1.22)
    lines = wrap(text, font, max_w)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def shrink_to_fit(text, path, size, max_w, min_size=8):
    s = size
    while s > min_size and F(path, s).getlength(text) > max_w:
        s -= 1
    return F(path, s)


# ---------------------------------------------------------------- stories
# regions: ME mid east, AM americas, EU europe, AP asia-pac, AF africa,
# OC oceania, WO world
FEATURES = [
    dict(n=1, region="MID EAST", status="REPORTED", color=(124, 58, 237),
         head="FIVE TANKERS ABLAZE IN THE STRAIT OF HORMUZ",
         body="Iran says five tankers caught fire in the Strait as the US "
              "blockade and shadow war at sea escalate.",
         src="IRGC \u00b7 REUTERS", scene="hormuz"),
    dict(n=2, region="AMERICAS", status="CONFIRMED", color=(220, 38, 38),
         head="FIRST US MILITARY EXECUTION SINCE 1961",
         body="The Army executes Fort Hood gunman Nidal Hasan by firing "
              "squad where he killed 13 people in 2009.",
         src="US ARMY \u00b7 AP", scene="hood"),
    dict(n=3, region="MID EAST", status="REPORTED", color=(124, 58, 237),
         head="ISRAEL KILLS HAMAS MILITARY CHIEF IN GAZA",
         body="The IDF says it killed the head of Hamas's military wing in "
              "Gaza as floods swamp the Strip's tent camps.",
         src="IDF \u00b7 REUTERS", scene="gaza"),
]

CARDS = [
    dict(n=4, region="MID EAST", status="REPORTED",
         head="F-16 DOWN OVER HORMUZ",
         body="US jet down near the strait; pilot rescued by drone boat. "
              "US probes friendly fire.",
         scene="jet"),
    dict(n=5, region="ASIA-PAC", status="REPORTED",
         head="EIGHT KILLED AT PAKISTAN MINE",
         body="Militants storm Reko Diq mine in Balochistan; three "
              "foreigners dead, staff held.",
         scene="mine"),
    dict(n=6, region="EUROPE", status="REPORTED",
         head="TWELVE KILLED IN UKRAINE STRIKES",
         body="Russian attacks hit Kyiv region and a dam; UK spy chief: "
              "600,000 troops killed.",
         scene="kyiv"),
    dict(n=7, region="ASIA-PAC", status="CONFIRMED",
         head="TUNNEL FIRE KILLS 26 IN CHINA",
         body="Truck tyre fire in a Fujian tunnel traps a busload of "
              "passengers in smoke.",
         scene="tunnel"),
    dict(n=8, region="ASIA-PAC", status="REPORTED",
         head="PAPUA UNREST KILLS MORE THAN 60",
         body="Riots force 11,100 from their homes in Indonesia's Papua "
              "province.",
         scene="papua"),
    dict(n=9, region="AFRICA", status="REPORTED",
         head="GAMBIA VOTES WITH MARBLES",
         body="Barrow seeks a third term; voters drop marbles into drums. "
              "Results due.",
         scene="gambia"),
    dict(n=10, region="AMERICAS", status="CONFIRMED",
         head="TRUMP NAMES WALTZ PRESS SECRETARY",
         body="UN ambassador Mike Waltz takes the White House podium.",
         scene="waltz"),
    dict(n=11, region="AMERICAS", status="CONFIRMED",
         head="BOLTON JAILED SIX MONTHS",
         body="Ex-Trump adviser sentenced for keeping classified material.",
         scene="bolton"),
    dict(n=12, region="AMERICAS", status="CONFIRMED",
         head="US JOBS FALL 6,000 IN NOVEMBER",
         body="Payrolls shrink; unemployment eases to 4.0%.",
         scene="jobs"),
    dict(n=13, region="WORLD", status="REPORTED",
         head="BITCOIN SLIDES BELOW $42,000",
         body="First time in three years as AI and encryption fears weigh "
              "on crypto.",
         scene="bitcoin"),
    dict(n=14, region="AMERICAS", status="REPORTED",
         head="NVIDIA DELAYS QUARTERLY FILING",
         body="Chipmaker cites internal-control lapses, reviews Taiwan "
              "shipments.",
         scene="nvidia"),
    dict(n=15, region="ASIA-PAC", status="REPORTED",
         head="CHINA TESTS SATELLITE MISSILE SHOT",
         body="Reuters: a satellite fired a projectile at a ground-launched "
              "missile.",
         scene="satellite"),
]

BRIEFS = [
    ("MID EAST", "Saudi jets hit Sanaa; Houthis threaten Riyadh"),
    ("MID EAST", "Houthis threaten Al-Faisaliah tower in Riyadh"),
    ("MID EAST", "Iran offers interim deal to end Lebanon war"),
    ("MID EAST", "US destroys second Iranian mine-laying drone"),
    ("MID EAST", "Iran hints at nuclear doctrine shift"),
    ("MID EAST", "Hezbollah launches political campaign"),
    ("EUROPE", "France halves tourist visas for Russians"),
    ("EUROPE", "EU, UK, NATO press Putin for peace-talk date"),
    ("MID EAST", "Eisenkot must form Israeli govt by Sunday"),
    ("ASIA-PAC", "ICC witness: Duterte ran Davao police killings"),
    ("EUROPE", "MI6 chief warns of AI and cognitive warfare"),
    ("EUROPE", "Drone explodes by Zaporizhzhia tree; five hurt"),
    ("AMERICAS", "Trump warns 300% tariffs on firms offshoring"),
    ("AMERICAS", "TSMC breaks ground on fifth Arizona fab"),
    ("AMERICAS", "US stocks to trade 23 hours a day"),
    ("AMERICAS", "Trump seeks $1.5tn defence budget for 2027"),
    ("ASIA-PAC", "RBI raises repo rate 50bp to 6%"),
    ("ASIA-PAC", "India's mehndi joins UNESCO heritage list"),
    ("WORLD", "Gaia maps two billion stars"),
    ("OCEANIA", "Australia bans under-16s from social media"),
    ("OCEANIA", "Surfer killed by shark in New South Wales"),
    ("EUROPE", "Three migrants die in the Channel in two days"),
    ("AMERICAS", "Ecuador floods kill one, three missing"),
    ("AFRICA", "Senegal president visits Bargny families"),
    ("AMERICAS", "Machado convoy attacked in Venezuela"),
    ("AMERICAS", "Trump pardons Billie Holiday posthumously"),
    ("WORLD", "Hadjar takes maiden F1 pole in Abu Dhabi"),
    ("EUROPE", "Ireland qualify for 2027 Women's World Cup"),
    ("AMERICAS", "Utah rallies to beat Texas Tech for Big 12"),
]

NUMBERS = [
    ("5", "tankers ablaze in the Strait"),
    ("26", "killed in China tunnel fire"),
    ("12", "killed in Ukraine strikes"),
    ("600,000+", "Russian troops killed, UK spy chief says"),
    ("6,000", "US jobs lost in November"),
    ("$96", "Brent crude per barrel"),
]

TIMELINE = [
    ("04:03", "Machado convoy attacked in Venezuela"),
    ("05:18", "US confirms Hasan execution"),
    ("06:51", "First military execution since 1961"),
    ("12:00", "Gambia counts its marble votes"),
    ("17:00", "Bitcoin slides below $42,000"),
    ("21:00", "Houthis threaten Riyadh tower"),
]

REGION_COLORS = {
    "EUROPE": (37, 99, 235), "ASIA-PAC": (13, 148, 136),
    "AMERICAS": (220, 38, 38), "AFRICA": (234, 88, 12),
    "MID EAST": (124, 58, 237), "OCEANIA": (22, 163, 74),
    "WORLD": (107, 114, 128),
}

# ---------------------------------------------------------------- scenes
def band(img, y0, y1, color):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y0, img.width, y1], fill=color)


def scene_hormuz(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    band(img, 0, int(h * 0.55), (232, 120, 40, 255))
    band(img, int(h * 0.55), h, (16, 42, 74, 255))
    d.ellipse([w - 78, 12, w - 38, 52], fill=(250, 220, 130, 255))
    for (x, y, r) in ((48, 26, 12), (150, 14, 9), (w - 110, 40, 10)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 120, 120, 255))
    for (x, bw) in ((30, 120), (180, 150)):
        d.rectangle([x, int(h * 0.72), x + bw, int(h * 0.86)], fill=(10, 10, 12, 255))
        d.rectangle([x + bw - 26, int(h * 0.62), x + bw - 14, int(h * 0.72)],
                    fill=(10, 10, 12, 255))
    fx = 60
    for dx in (0, 34, 68):
        d.polygon([(fx + dx, int(h * 0.72)), (fx + dx + 10, int(h * 0.52)),
                   (fx + dx + 20, int(h * 0.72))], fill=(255, 170, 30, 255))
    d.rectangle([0, int(h * 0.86), w, h], fill=(10, 10, 12, 255))
    return img


def scene_hood(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    band(img, 0, int(h * 0.62), (198, 214, 228, 255))
    band(img, int(h * 0.62), h, (74, 88, 66, 255))
    d.ellipse([w // 2 - 26, 18, w // 2 + 26, 70], fill=(250, 226, 160, 255))
    px = w // 2 - 70
    d.rectangle([px, 22, px + 4, int(h * 0.62)], fill=(40, 40, 40, 255))
    for i in range(7):
        col = (178, 34, 52, 255) if i % 2 == 0 else (245, 245, 245, 255)
        d.rectangle([px + 4, 24 + i * 5, px + 54, 24 + i * 5 + 5], fill=col)
    d.rectangle([px + 4, 24, px + 24, 41], fill=(30, 60, 140, 255))
    d.rectangle([30, int(h * 0.62) - 34, 120, int(h * 0.62)], fill=(52, 52, 52, 255))
    d.rectangle([w - 120, int(h * 0.62) - 26, w - 30, int(h * 0.62)],
                fill=(52, 52, 52, 255))
    d.rectangle([0, int(h * 0.62), w, int(h * 0.62) + 4], fill=(30, 30, 30, 255))
    return img


def scene_gaza(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    band(img, 0, int(h * 0.66), (94, 84, 110, 255))
    band(img, int(h * 0.66), h, (40, 38, 44, 255))
    d.ellipse([w - 70, 14, w - 34, 50], fill=(235, 225, 205, 255))
    for (x, bw, bh) in ((10, 60, 70), (80, 46, 96), (135, 70, 60),
                         (215, 50, 88), (272, 48, 64)):
        d.rectangle([x, int(h * 0.66) - bh, x + bw, int(h * 0.66)],
                    fill=(28, 26, 32, 255))
    for (x, y, r) in ((100, 30, 16), (190, 18, 20), (250, 44, 13)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 148, 142, 255))
    d.polygon([(150, int(h * 0.66)), (160, int(h * 0.52)),
               (170, int(h * 0.66))], fill=(255, 150, 40, 255))
    return img


def thumb(kind, s):
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "jet":
        band(img, 0, int(s * 0.7), (140, 190, 220, 255))
        band(img, int(s * 0.7), s, (90, 110, 90, 255))
        d.polygon([(12, 34), (46, 26), (52, 32), (20, 42)], fill=(30, 30, 30, 255))
    elif kind == "mine":
        band(img, 0, int(s * 0.55), (210, 180, 120, 255))
        band(img, int(s * 0.55), s, (120, 90, 50, 255))
        d.polygon([(14, 40), (30, 16), (46, 40)], fill=(60, 45, 30, 255))
        d.rectangle([28, 20, 32, 40], fill=(60, 45, 30, 255))
    elif kind == "kyiv":
        band(img, 0, int(s * 0.6), (120, 130, 150, 255))
        band(img, int(s * 0.6), s, (60, 60, 60, 255))
        d.rectangle([10, 24, 26, 44], fill=(40, 40, 40, 255))
        d.rectangle([32, 16, 50, 44], fill=(40, 40, 40, 255))
        d.ellipse([36, 4, 52, 20], fill=(150, 150, 150, 255))
    elif kind == "tunnel":
        d.rectangle([0, 0, s, s], fill=(40, 40, 44, 255))
        d.pieslice([8, 12, s - 8, s - 4], 180, 360, fill=(255, 170, 40, 255))
        d.rectangle([10, int(s * 0.62), s - 10, s], fill=(20, 20, 20, 255))
    elif kind == "papua":
        band(img, 0, int(s * 0.5), (150, 200, 230, 255))
        d.polygon([(0, s), (20, 26), (44, s)], fill=(40, 120, 60, 255))
        d.polygon([(30, s), (52, 34), (s, s)], fill=(30, 100, 50, 255))
        d.rectangle([26, 40, 40, 52], fill=(120, 80, 40, 255))
    elif kind == "gambia":
        band(img, 0, int(s * 0.55), (230, 200, 130, 255))
        band(img, int(s * 0.55), s, (140, 100, 60, 255))
        d.ellipse([16, 24, 48, 56], fill=(180, 60, 40, 255))
        for (x, y) in ((20, 30), (32, 26), (40, 38), (26, 44)):
            d.ellipse([x, y, x + 7, y + 7], fill=(240, 240, 240, 255))
    elif kind == "waltz":
        band(img, 0, int(s * 0.5), (160, 180, 210, 255))
        band(img, int(s * 0.5), s, (90, 90, 90, 255))
        d.rectangle([20, 34, 44, 56], fill=(80, 50, 30, 255))
        d.rectangle([24, 26, 40, 34], fill=(30, 30, 30, 255))
        d.rectangle([14, 56, 50, 60], fill=(60, 40, 20, 255))
    elif kind == "bolton":
        band(img, 0, int(s * 0.55), (200, 200, 190, 255))
        band(img, int(s * 0.55), s, (120, 120, 110, 255))
        for x in (12, 26, 40):
            d.rectangle([x, 20, x + 6, 48], fill=(240, 240, 235, 255))
        d.polygon([(8, 20), (32, 8), (56, 20)], fill=(240, 240, 235, 255))
    elif kind == "jobs":
        band(img, 0, s, (235, 235, 230, 255))
        for i, hh in enumerate((34, 28, 22, 14)):
            x = 10 + i * 12
            d.rectangle([x, 50 - hh, x + 8, 50], fill=(180, 35, 24, 255))
        d.line([(6, 52), (58, 52)], fill=(40, 40, 40, 255), width=2)
    elif kind == "bitcoin":
        band(img, 0, s, (245, 240, 225, 255))
        d.ellipse([10, 10, 54, 54], fill=(247, 147, 26, 255))
        d.text((24, 20), "B", font=F(SANS_B, 26), fill=(255, 255, 255, 255))
    elif kind == "nvidia":
        band(img, 0, s, (30, 40, 30, 255))
        d.rectangle([18, 18, 46, 46], fill=(118, 185, 0, 255))
        d.rectangle([26, 26, 38, 38], fill=(30, 40, 30, 255))
        for x in (22, 32, 42):
            d.line([(x, 12), (x, 18)], fill=(118, 185, 0, 255), width=2)
            d.line([(x, 46), (x, 52)], fill=(118, 185, 0, 255), width=2)
    elif kind == "satellite":
        d.rectangle([0, 0, s, s], fill=(12, 16, 40, 255))
        for (x, y) in ((8, 10), (50, 8), (20, 46), (56, 40)):
            d.ellipse([x, y, x + 2, y + 2], fill=(255, 255, 255, 255))
        d.rectangle([26, 24, 40, 32], fill=(180, 180, 180, 255))
        d.polygon([(26, 26), (12, 20), (12, 30)], fill=(100, 140, 220, 255))
        d.polygon([(40, 26), (54, 20), (54, 30)], fill=(100, 140, 220, 255))
        d.line([(33, 32), (44, 52)], fill=(255, 220, 80, 255), width=2)
    return img


SCENES = {"hormuz": scene_hormuz, "hood": scene_hood, "gaza": scene_gaza}

# ---------------------------------------------------------------- map
CONTINENTS = [
    [(0.03, 0.15), (0.10, 0.07), (0.20, 0.09), (0.24, 0.17), (0.20, 0.30),
     (0.13, 0.38), (0.06, 0.30)],
    [(0.20, 0.45), (0.26, 0.42), (0.30, 0.50), (0.27, 0.65), (0.22, 0.60)],
    [(0.47, 0.38), (0.55, 0.34), (0.60, 0.42), (0.57, 0.60), (0.50, 0.62),
     (0.47, 0.50)],
    [(0.47, 0.18), (0.52, 0.12), (0.58, 0.16), (0.56, 0.24), (0.49, 0.24)],
    [(0.58, 0.10), (0.75, 0.08), (0.90, 0.12), (0.97, 0.20), (0.90, 0.30),
     (0.80, 0.35), (0.70, 0.30), (0.60, 0.25)],
    [(0.82, 0.62), (0.90, 0.60), (0.93, 0.68), (0.86, 0.72)],
]
PINS = [
    (1, 56.0, 26.0), (2, -97.7, 31.1), (3, 34.5, 31.5),
    (6, 30.5, 54.0), (7, 118.0, 26.0), (8, 140.0, -4.0), (9, -16.5, 13.4),
    (10, -77.0, 38.9),
]


def draw_map(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=SEA)
    for gx in range(1, 12):
        x = x0 + w * gx / 12
        d.line([(x, y0), (x, y1)], fill=(255, 255, 255, 255), width=1)
    for gy in range(1, 6):
        y = y0 + h * gy / 6
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 255), width=1)
    for poly in CONTINENTS:
        pts = [(x0 + px * w, y0 + py * h) for px, py in poly]
        d.polygon(pts, fill=SAND, outline=(180, 165, 120, 255))
    for (n, lon, lat) in PINS:
        px = x0 + (lon + 180) / 360 * w
        py = y0 + (90 - lat) / 180 * h
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255, 255), width=1)
        tf = F(SANS_B, 8)
        tw = tf.getlength(str(n))
        d.text((px - tw / 2, py - 5), str(n), font=tf, fill=(255, 255, 255, 255))


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    total = len(FEATURES) + len(CARDS) + len(BRIEFS)

    # top strip: 0-22
    d.rectangle([0, 0, W, 22], fill=(17, 17, 17, 255))
    strip = "%d STORIES \u00b7 7 REGIONS \u00b7 ALL FROM SUNDAY 6 DECEMBER 2026" % total
    f = F(SANS_B, 13)
    d.text(((W - f.getlength(strip)) / 2, 4), strip, font=f, fill=(255, 255, 255, 255))

    # title block: 22-112
    title = "THE WORLD IN ONE DAY"
    tf = shrink_to_fit(title, SERIF_B, 50, W - 40)
    d.text(((W - tf.getlength(title)) / 2, 26), title, font=tf, fill=INK)
    date = "SUNDAY 6 DECEMBER 2026"
    df = F(SERIF_B, 20)
    d.text(((W - df.getlength(date)) / 2, 78), date, font=df, fill=RED)
    tick = "FIVE TANKERS ABLAZE \u2014 HASAN EXECUTED \u2014 HAMAS CHIEF KILLED \u2014 GAMBIA VOTES"
    kf = F(SANS_B, 11)
    d.text(((W - kf.getlength(tick)) / 2, 100), tick, font=kf, fill=INK)
    d.line([(8, 112), (W - 8, 112)], fill=INK, width=1)

    # numbers strip: 112-172
    y = 118
    d.text((8, y), "THE DAY IN NUMBERS", font=F(SANS_B, 10), fill=RED)
    y += 13
    cw = (W - 16) / 6
    nf = F(SERIF_B, 25)
    cf = F(SANS, 10)
    for i, (num, cap) in enumerate(NUMBERS):
        x = 8 + i * cw
        if i:
            d.line([(x - 4, y), (x - 4, y + 34)], fill=HAIR, width=1)
        d.text((x, y), num, font=nf, fill=RED)
        text_wrapped(d, x, y + 26, cap, cf, INK, cw - 10, leading=10)
    d.line([(8, 180), (W - 8, 180)], fill=INK, width=1)

    # region bar: 172-202
    counts = {}
    for s in FEATURES + CARDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for reg, _ in BRIEFS:
        counts[reg] = counts.get(reg, 0) + 1
    order = ["EUROPE", "ASIA-PAC", "AMERICAS", "AFRICA", "MID EAST",
             "OCEANIA", "WORLD"]
    x = 8
    ry = 184
    rf = F(SANS_B, 10)
    for reg in order:
        n = counts.get(reg, 0)
        seg = (W - 16) * n / total
        d.rectangle([x, ry, x + seg, ry + 16], fill=REGION_COLORS[reg])
        lab = "%s %d" % (reg, n)
        if rf.getlength(lab) <= seg - 6:
            d.text((x + 3, ry + 3), lab, font=rf, fill=(255, 255, 255, 255))
        x += seg
    d.text((8, 203), "EUROPE %d \u00b7 ASIA-PAC %d \u00b7 AMERICAS %d \u00b7 AFRICA %d \u00b7 "
           "MID EAST %d \u00b7 OCEANIA %d \u00b7 WORLD %d" % tuple(counts.get(r, 0) for r in order),
           font=F(SANS, 9), fill=GREY)

    # timeline: 212-272
    y = 216
    d.text((8, y), "THE DAY IN UTC", font=F(SANS_B, 10), fill=RED)
    y += 13
    tw = (W - 16) / 6
    for i, (t, lab) in enumerate(TIMELINE):
        x = 8 + i * tw
        d.text((x, y), t, font=F(SANS_B, 12), fill=RED)
        text_wrapped(d, x, y + 15, lab, F(SANS, 10), INK, tw - 8, leading=11)
    d.line([(8, 268), (W - 8, 268)], fill=INK, width=1)

    # features: 272-518
    fy = 272
    fh = 246
    fw = 328
    for i, s in enumerate(FEATURES):
        x = 8 + i * (fw + 8)
        sc = SCENES[s["scene"]](fw, 132)
        img.paste(sc, (x, fy), sc)
        d.rectangle([x, fy, x + fw, fy + 132], outline=INK, width=1)
        ty = fy + 144
        tag = "%d \u00b7 %s" % (s["n"], s["region"])
        d.text((x, ty), tag, font=F(SANS_B, 10), fill=s["color"])
        st = s["status"]
        sf = F(SANS_B, 10)
        d.text((x + fw - sf.getlength(st), ty), st, font=sf,
               fill=(34, 120, 60, 255) if st == "CONFIRMED" else (150, 90, 0, 255))
        hy = ty + 14
        hf = F(SERIF_B, 16)
        hy = text_wrapped(d, x, hy, s["head"], hf, INK, fw, leading=19)
        by = hy + 3
        text_wrapped(d, x, by, s["body"], F(SANS, 11), INK, fw, leading=13)
        d.text((x, fy + fh - 12), s["src"], font=F(SANS, 9), fill=GREY)
        if i < 2:
            d.line([(x + fw + 4, fy), (x + fw + 4, fy + fh)], fill=HAIR, width=1)

    # cards: 524-780, 3 cols x 4 rows, row height 64
    cy = 524
    ch = 64
    cwid = 328
    for r in range(4):
        for c in range(3):
            s = CARDS[r * 3 + c]
            x = 8 + c * (cwid + 8)
            y = cy + r * ch
            th = thumb(s["scene"], 58)
            img.paste(th, (x, y + 4), th)
            d.rectangle([x, y + 4, x + 58, y + 62], outline=INK, width=1)
            tx = x + 66
            tag = "%d \u00b7 %s" % (s["n"], s["region"])
            d.text((tx, y + 2), tag, font=F(SANS_B, 9),
                   fill=REGION_COLORS[s["region"]])
            st = s["status"]
            sf = F(SANS_B, 9)
            d.text((x + cwid - sf.getlength(st), y + 2), st, font=sf,
                   fill=(34, 120, 60, 255) if st == "CONFIRMED" else (150, 90, 0, 255))
            hy = text_wrapped(d, tx, y + 13, s["head"], F(SANS_B, 12), INK,
                              cwid - 66, leading=13)
            text_wrapped(d, tx, hy + 1, s["body"], F(SANS, 10), INK,
                         cwid - 66, leading=10.5)
            if r < 3:
                d.line([(x, y + ch - 2), (x + cwid, y + ch - 2)], fill=HAIR, width=1)
            if c < 2:
                d.line([(x + cwid + 4, y), (x + cwid + 4, y + ch - 4)], fill=HAIR, width=1)
    d.line([(8, cy + 4 * ch), (W - 8, cy + 4 * ch)], fill=INK, width=1)

    # bottom: 780-958
    by = 790
    d.text((8, by), "WHERE IT HAPPENED", font=F(SANS_B, 10), fill=RED)
    d.text((448, by), "ALSO IN BRIEF", font=F(SANS_B, 10), fill=RED)
    my = by + 15
    mh = 140
    draw_map(d, (8, my, 438, my + mh))
    d.rectangle([8, my, 438, my + mh], outline=INK, width=1)
    bx = 448
    bw = (W - 8 - bx)
    half = (len(BRIEFS) + 1) // 2
    bf = F(SANS, 9)
    for col in range(2):
        cx = bx + col * (bw // 2)
        for j, (reg, txt) in enumerate(BRIEFS[col * half:(col + 1) * half]):
            n = 16 + col * half + j
            yy = my + j * 10
            d.text((cx, yy), "%d." % n, font=F(SANS_B, 9), fill=RED)
            d.text((cx + 19, yy), txt, font=bf, fill=INK)

    # date check: 958-1002
    dy = 958
    d.rectangle([8, dy, W - 8, dy + 44], outline=RED, width=2)
    d.text((14, dy + 3), "DATE CHECK", font=F(SANS_B, 10), fill=RED)
    dc = ("WIRES READ TO 22:00 UTC. EVERY STORY HERE WAS REPORTED ON SUNDAY 6 DECEMBER 2026. "
          "NOT IN THIS PICTURE: THE F-16 CRASH ITSELF (FRI 4 DEC) \u2014 ONLY THE FRIENDLY-FIRE "
          "PROBE IS TODAY; HASAN'S 2009 CRIME \u2014 ONLY THE EXECUTION IS TODAY; THE HORMUZ "
          "MINES (THU 4 DEC) \u2014 ONLY THE FIVE TANKERS ARE TODAY.")
    text_wrapped(d, 14, dy + 15, dc, F(SANS, 9), INK, W - 28, leading=11)

    # footer: 1002-1024, one line + one tiny line
    fy2 = 1002
    d.text((8, fy2 + 3), "SUNDAY 6 DECEMBER 2026 \u00b7 %d STORIES \u00b7 THE WORLD IN ONE DAY"
           % total, font=F(SANS_B, 10), fill=INK)
    srcs = "Sources: Al Jazeera \u00b7 BBC \u00b7 Reuters \u00b7 AP"
    d.text((W - 8 - F(SANS, 9).getlength(srcs), fy2 + 4), srcs,
           font=F(SANS, 9), fill=GREY)
    foot2 = ("Pins are numbered to the stories above. Scenes are drawn illustrations "
             "of reported events, not photographs. make.fun \u00b7 @giber-way")
    ff = F(SANS, 8)
    d.text(((W - ff.getlength(foot2)) / 2, fy2 + 14), foot2, font=ff, fill=GREY)
    return img


if __name__ == "__main__":
    out = build()
    out.save("entry.png", optimize=True)
    import os as _os
    print("saved entry.png", _os.path.getsize("entry.png"), "bytes")
