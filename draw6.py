"""Draw the front page for Sunday 6 December 2026.

Fresh renderer written in this session. Pillow only, no network, no
clock: the same input always writes the same PNG bytes.
Layout (1024x1024): navy masthead, a lead story with a drawn
illustration of the Strait of Hormuz, a "day in numbers" strip, then a
3-column grid of short story tiles, and a source footer.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (18, 24, 32)
NAVY = (15, 42, 67)
NAVY2 = (23, 58, 88)
RED = (178, 34, 34)
RUST = (196, 84, 32)
TEAL = (14, 110, 105)
GOLD = (176, 132, 24)
GREY = (96, 100, 106)
RULE = (190, 182, 168)
SEA = (16, 52, 84)
SKY = (232, 126, 54)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)
F_REG = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap and truncate to max_lines, adding an ellipsis when cut."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1] + " …"
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
LEAD_HEAD = "FIVE TANKERS ABLAZE IN THE STRAIT OF HORMUZ"
LEAD_DECK = ("Iran says five oil tankers caught fire in the world's busiest "
             "oil waterway, as a US naval blockade and a shadow war at sea "
             "escalate.")
SUB_LEADS = [
    ("FIRST US MILITARY EXECUTION SINCE 1961 — ",
     "The US Army executes Fort Hood gunman Nidal Hasan by firing squad "
     "at the Texas base where he killed 13 people in 2009."),
    ("AT LEAST 12 KILLED IN UKRAINE — ",
     "Russian attacks strike across Ukraine overnight, Kyiv says, as the "
     "UK spy chief puts Russian troops killed past 600,000."),
    ("EIGHT KILLED AT PAKISTAN MINE — ",
     "Militants storm the Reko Diq copper mine in Balochistan; three "
     "foreigners among the dead, about 30 staff taken hostage."),
]

NUMBERS = [
    ("5", "tankers ablaze\nin the Strait"),
    ("26", "killed in a tunnel\nfire in China"),
    ("12", "killed in Russian\nstrikes on Ukraine"),
    ("600,000+", "Russian troops killed,\nUK spy chief says"),
    ("6,000", "US jobs lost\nin November"),
    ("$96", "Brent crude\nper barrel"),
]

# (kicker, colour, headline, detail)
TILES = [
    ("WAR", RED, "Saudi jets hit Sanaa as Houthis threaten Riyadh",
     "Houthis warn airlines over Saudi airspace; coalition tells civilians to leave an oil site."),
    ("WAR", RED, "China fired a satellite weapon at a missile — Reuters",
     "Sources describe an unprecedented space test; Beijing has not confirmed it."),
    ("WAR", RED, "Iran claims it seized an unmanned US vessel",
     "Tehran also claims a US F-16 was downed by friendly fire; Washington has not confirmed either."),
    ("WAR", RED, "China water-cannons Philippine coast guard ship",
     "Beijing's coast guard fires twice to block a vessel near a research ship in Manila's EEZ."),
    ("WAR", RED, "US F-16 goes down over the Strait of Hormuz",
     "Pilot rescued with a drone boat's help and in 'great shape', Trump says."),
    ("AMERICAS", NAVY2, "Trump names Mike Waltz press secretary",
     "The UN ambassador takes the White House podium from 1 January."),
    ("AMERICAS", NAVY2, "Bolton jailed for six months",
     "Ex-Trump adviser sentenced for mishandling classified material."),
    ("AMERICAS", NAVY2, "Democrats seek leverage over Iran war",
     "Shutdown talks become the party's lever on the widening conflict."),
    ("AMERICAS", NAVY2, "Trump renames a California forest for John Wayne",
     "San Bernardino National Forest takes the film star's name."),
    ("AMERICAS", NAVY2, "Mangione lawyers ask for 25-year maximum",
     "Defence files its sentencing request in the New York murder case."),
    ("AMERICAS", NAVY2, "US launches nationwide H-1B and PERM audit",
     "Visa fraud and hiring practices under review, labour officials say."),
    ("AMERICAS", NAVY2, "US proposes new tariffs on 14 partners",
     "China faces up to 40%; Vietnam, India and others up to 25%."),
    ("ECONOMY", GOLD, "US economy lost 6,000 jobs in November",
     "Unemployment eases to 4.0%, the Labour Department reports."),
    ("ECONOMY", GOLD, "Nvidia delays quarterly filing",
     "Chipmaker discloses material weaknesses in financial controls."),
    ("TECH", TEAL, "OpenAI and Anthropic prompted US encryption warning",
     "The labs say a discovery of theirs drove the alert."),
    ("WORLD", TEAL, "Hezbollah to launch a political movement",
     "The group says it will defend its existence by politics, not only arms."),
    ("WORLD", TEAL, "G20: Ukraine unlikely to be invited",
     "Russia says Lavrov will lead its delegation to the summit."),
    ("ASIA", RUST, "Four Bangladeshi guards killed in ambush",
     "Kuki-Chin fighters kill four and abduct three in the Chittagong Hill Tracts."),
    ("ASIA", RUST, "Magnitude 5.4 quake off Tobelo, Indonesia",
     "Molucca Sea swarm continues; no tsunami threat, officials say."),
    ("SPORT", NAVY2, "Chelsea 3–0 Liverpool at Stamford Bridge",
     "Ten-man Reds sunk; Caicedo sets the tone as the title race tightens."),
    ("SPORT", NAVY2, "Man Utd end 11-game winless run",
     "3–1 at Coventry after fans blocked the team bus and delayed kick-off 95 minutes."),
    ("SPORT", NAVY2, "Tottenham v Arsenal: the 200th derby",
     "North London rivals meet for the 200th time today."),
    ("SPORT", NAVY2, "F1 finale in Abu Dhabi today",
     "Hadjar starts on pole at Yas Marina for the season decider."),
    ("SPORT", NAVY2, "NFL: Hurts out for the season",
     "League and players' union review the Eagles QB's blood-clot diagnosis."),
]


def draw_strait(d, x0, y0, x1, y1):
    """Stylised dusk scene: sky, sun, sea, three tankers, flames, smoke."""
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    # sun
    d.ellipse([x1 - 78, y0 + 18, x1 - 28, y0 + 68], fill=(250, 214, 120))
    # sea
    sea_y = y0 + 118
    d.rectangle([x0, sea_y, x1, y1], fill=SEA)
    d.rectangle([x0, sea_y, x1, sea_y + 3], fill=(210, 170, 90))
    # distant tanker (small)
    d.rectangle([x0 + 26, sea_y + 26, x0 + 128, sea_y + 46], fill=(10, 30, 52))
    d.rectangle([x0 + 66, sea_y + 12, x0 + 92, sea_y + 26], fill=(10, 30, 52))
    # smoke columns
    for sx, sh in ((x0 + 60, 46), (x0 + 205, 58), (x0 + 300, 40)):
        d.ellipse([sx - 12, sea_y - sh, sx + 14, sea_y - sh + 34], fill=(90, 90, 96))
        d.ellipse([sx - 6, sea_y - sh - 18, sx + 18, sea_y - sh + 12], fill=(120, 118, 114))
    # near tankers (large silhouettes)
    for tx, tw in ((x0 + 150, 150), (x0 + 250, 130)):
        d.rectangle([tx, sea_y + 58, tx + tw, sea_y + 92], fill=(8, 24, 44))
        d.rectangle([tx + tw // 2 - 14, sea_y + 34, tx + tw // 2 + 14, sea_y + 58],
                    fill=(8, 24, 44))
        d.rectangle([tx + 12, sea_y + 70, tx + tw - 12, sea_y + 76], fill=(150, 60, 40))
    # flames on the decks
    for fx, fh in ((x0 + 178, 30), (x0 + 216, 40), (x0 + 288, 34), (x0 + 330, 26)):
        d.polygon([(fx - 14, sea_y + 58), (fx, sea_y + 58 - fh),
                   (fx + 14, sea_y + 58)], fill=(240, 120, 20))
        d.polygon([(fx - 7, sea_y + 58), (fx, sea_y + 58 - fh + 12),
                   (fx + 7, sea_y + 58)], fill=(250, 200, 60))
    # wave lines
    for wy in (sea_y + 108, sea_y + 128, sea_y + 146):
        for wx in range(x0 + 8, x1 - 30, 46):
            d.line([(wx, wy), (wx + 22, wy)], fill=(90, 140, 180), width=2)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    d.text((512, 14), "THE WORLD IN ONE DAY", font=F_SERIF(44),
           fill=(247, 243, 234), anchor="ma")
    d.text((512, 70), "SUNDAY  6  DECEMBER  2026", font=F_BOLD(21),
           fill=(214, 178, 90), anchor="ma")
    d.text((24, 92), "ONE PAGE · EVERY STORY THAT MATTERED", font=F_BOLD(12),
           fill=(180, 200, 220))
    d.text((1000, 92), "31 STORIES", font=F_BOLD(12), fill=(180, 200, 220),
           anchor="ra")

    # ---- lead block ----------------------------------------------------
    lx, lw = 24, 620
    y = 136
    d.text((lx, y), "LEAD  ·  THE STRAIT OF HORMUZ", font=F_BOLD(13), fill=RED)
    y += 20
    head = fit_lines(d, LEAD_HEAD, F_SERIF(33), lw, 2)
    y = text_block(d, lx, y, head, F_SERIF(33), INK, 38)
    y += 4
    deck = fit_lines(d, LEAD_DECK, F_REG(15), lw, 2)
    y = text_block(d, lx, y, deck, F_REG(15), (52, 58, 66), 19)
    y += 8
    d.line([(lx, y), (lx + lw, y)], fill=RULE, width=1)
    y += 8
    for lead_in, body in SUB_LEADS:
        f1, f2 = F_BOLD(13), F_REG(13)
        lead_w = d.textlength(lead_in, font=f1)
        # first line: bold lead-in + as many body words as fit beside it
        first_lines = wrap(d, body, f2, lw - lead_w)
        first = first_lines[0] if first_lines else ""
        rest = body[len(first):].strip()
        d.text((lx, y), lead_in, font=f1, fill=INK)
        d.text((lx + lead_w, y), first, font=f2, fill=(52, 58, 66))
        y += 17
        for ln in fit_lines(d, rest, f2, lw, 2):
            d.text((lx, y), ln, font=f2, fill=(52, 58, 66))
            y += 17
        y += 4

    # illustration, right of the lead
    ix0, iy0, ix1, iy1 = 668, 136, 1000, 372
    draw_strait(d, ix0, iy0, ix1, iy1)
    d.text((ix0, iy1 + 6),
           "The Strait of Hormuz — five tankers reported ablaze. (Illustration)",
           font=F_REG(11), fill=GREY)

    # ---- numbers strip --------------------------------------------------
    ny0, ny1 = 412, 472
    d.rectangle([0, ny0, W, ny1], fill=(232, 226, 212))
    d.line([(0, ny0), (W, ny0)], fill=RULE, width=1)
    d.line([(0, ny1), (W, ny1)], fill=RULE, width=1)
    bw = (W - 48) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 24 + i * bw
        if i:
            d.line([(x - 8, ny0 + 8), (x - 8, ny1 - 6)], fill=RULE, width=1)
        d.text((x, ny0 + 8), num, font=F_BOLD(18), fill=RED)
        yy = ny0 + 32
        for ln in lab.split("\n"):
            d.text((x, yy), ln, font=F_REG(11), fill=(52, 58, 66))
            yy += 12

    # ---- story grid -----------------------------------------------------
    gy0, gy1 = 484, 952
    cols, rows = 3, 8
    gx, gw = 24, (W - 48 - 2 * 16) // 3
    gh = (gy1 - gy0) // rows
    for idx, (kick, col, head, detail) in enumerate(TILES):
        r, c = divmod(idx, cols)
        x = gx + c * (gw + 16)
        y = gy0 + r * gh
        if c:
            d.line([(x - 8, y + 2), (x - 8, y + gh - 6)], fill=(222, 216, 204), width=1)
        d.text((x, y), kick, font=F_BOLD(10), fill=col)
        hlines = fit_lines(d, head, F_BOLD(13), gw, 2)
        yy = text_block(d, x, y + 13, hlines, F_BOLD(13), INK, 15)
        dlines = fit_lines(d, detail, F_REG(11), gw, 1)
        text_block(d, x, yy + 1, dlines, F_REG(11), (74, 80, 88), 12)

    # ---- footer ---------------------------------------------------------
    d.line([(24, 968), (1000, 968)], fill=RULE, width=1)
    d.text((24, 978), "SUNDAY 6 DECEMBER 2026  ·  31 STORIES  ·  THE WORLD IN ONE DAY",
           font=F_BOLD(12), fill=INK)
    d.text((1000, 978), "Sources: Al Jazeera · BBC · Reuters · AP",
           font=F_REG(12), fill=GREY, anchor="ra")
    d.text((512, 1000), "make.fun  ·  @giber-way", font=F_REG(11), fill=GREY,
           anchor="ma")

    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
