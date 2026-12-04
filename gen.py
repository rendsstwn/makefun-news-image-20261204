#!/usr/bin/env python3
"""Render the news-image 4 December 2026 front page (1024x1024 PNG).

Self-contained PIL renderer. Deterministic: fixed seed, no network, no time.
Run: python3 gen.py  -> writes entry.png next to this file.
"""
import hashlib
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 239, 220)
INK = (20, 18, 14)
RED = (139, 26, 26)
NAVY = (27, 42, 74)
SEA = (207, 227, 238)
LAND = (232, 217, 168)
GREY = (90, 84, 72)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, maxw, fill=INK, leading=None):
    if leading is None:
        leading = font.size + 3
    for ln in wrap(d, text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def rule(d, x0, y, x1, color=INK, width=2):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def tag_chip(d, x, y, tag):
    """Draw a tag chip at top-right corner (x, y); returns its left edge."""
    f = F(SANSB, 11)
    colors = {"OFFICIAL": NAVY, "REPORTED": (60, 60, 60), "CLAIM": RED}
    c = colors[tag]
    tw = d.textlength(tag, font=f)
    w, h = int(tw) + 12, 18
    d.rectangle([x - w, y, x, y + h], fill=c)
    d.text((x - w + 6, y + 3), tag, font=f, fill=(255, 255, 255))
    return x - w


# ---------------------------------------------------------------- data
LEADS = [
    dict(num="1", place="CARACAS", tag="REPORTED",
         head="GONZÁLEZ COMES HOME",
         body="Exiled leader Edmundo González, 77, lands after 27 months in "
              "Spain, greeted by Machado and crowds chanting “elections now”.",
         why="Both opposition leaders are home together for the first time "
             "since the 2024 vote crisis.",
         stat="27 MONTHS IN EXILE · PRISONERS FREE BY DEC"),
    dict(num="2", place="GAZA", tag="REPORTED",
         head="FLOODS DROWN A BOY AS 500 TROOPS HEAD IN",
         body="Winter storms flood displacement camps; a five-year-old boy "
              "reportedly drowns. Israel signs the stabilisation force deal.",
         why="The force will mentor police and clear ordnance — if it is "
             "allowed in.",
         stat="500 TROOPS BY LATE JANUARY · SOFA SIGNED"),
    dict(num="3", place="SEOUL", tag="REPORTED",
         head="MARKETS SLIDE AS CRYPTO CRASH BITES",
         body="Kospi falls 4.7% in the afternoon; Nikkei drops 2.6%; SoftBank "
              "swings from +15% to −8% in a single day.",
         why="The crypto crash is now rattling AI stocks across Asia.",
         stat="KOSPI −4.7% · NIKKEI −2.6% · BITCOIN 4-YR LOW"),
]

TWELVE = [
    ("4", "BERLIN", "GERMANY RUSHES IRIS-T MISSILES",
     "Emergency deliveries from stocks all winter after embassy drone strike.", "OFFICIAL"),
    ("5", "SAROV", "FIVE KILLED IN NUCLEAR CENTRE FIRE",
     "Fire at Russia's Federal Nuclear Center; radiation levels normal.", "OFFICIAL"),
    ("6", "RIYADH", "HOUTHI STRIKE KILLS SYRIA'S NAVY CHIEF",
     "Base attack kills Syrian navy commander and three officers, AP told.", "REPORTED"),
    ("7", "MOSCOW", "RUSSIA SUMMONS UK, FRENCH ENVOYS",
     "Over 'fake' Macron–Burnham call transcript Moscow hints is genuine.", "OFFICIAL"),
    ("8", "WASHINGTON", "GREER: CHINA TARIFFS COULD HIT 45%",
     "20 points on ~25%; US–China deficit down from $400bn peak to $160bn.", "OFFICIAL"),
    ("9", "WASHINGTON", "IMPORTERS SUE FOR $31BN REFUNDS",
     "US firms sue over expired tariffs, seeking up to $31bn back.", "REPORTED"),
    ("10", "NEW DELHI", "RBI HIKES 50 BPS TO 6.00%",
     "Second straight hike, 75 bps since October; decision 5–1.", "OFFICIAL"),
    ("11", "BRUSSELS", "EU CUTS ASYLUM POOL TO 30,000",
     "2027 solidarity pool set at 30,000 relocations or €600m.", "OFFICIAL"),
    ("12", "BRUSSELS", "EU TO CUT RUSSIAN VISAS TO MINIMUM",
     "Interior ministers act after a string of hybrid attacks.", "OFFICIAL"),
    ("13", "PARIS", "40 NATIONS MEET ON SHADOW FLEET",
     "France and Britain rally allies to crack down on Russia's oil fleet.", "OFFICIAL"),
    ("14", "CAIRO", "20+ NATIONS GATHER FOR SUDAN PEACE",
     "Envoys meet in Cairo to strive for peace in Sudan.", "REPORTED"),
    ("15", "KHARTOUM", "UAE QUITS SUDAN QUAD",
     "Sudan welcomes the UAE's exit from the mediation group.", "OFFICIAL"),
]

ALSO = [
    (16, "Drones hit Sverdlov plant", "Kyiv"),
    (17, "Rubio: Russia not serious on peace", "Washington"),
    (18, "Putin lets Europeans join talks", "Moscow"),
    (19, "Eisenkot back on track vs Netanyahu", "Jerusalem"),
    (20, "UN: Israel resisting stabilisation", "Gaza"),
    (21, "Israeli strikes reach western Bekaa", "Beirut"),
    (22, "Houthis claim four Saudi strikes", "Sanaa"),
    (23, "China flies combat patrol", "East China Sea"),
    (24, "Takaichi addresses Taiwan dispute", "Tokyo"),
    (25, "MiniMax soars 40% on M4 model", "Hong Kong"),
    (26, "Nvidia's Huang grilled by Senate", "Washington"),
    (27, "Bitcoin's sharpest sell-off in 4 years", "New York"),
    (28, "NYSE to run 23-hour trading", "New York"),
    (29, "Trump rejects Hegseth report", "Washington"),
    (30, "US expands surveillance tool", "Washington"),
    (31, "Nepal confirms more flood deaths", "Kathmandu"),
    (32, "17 killed in Papua clashes", "Jakarta"),
    (33, "Sydney bakes in first heatwave", "Sydney"),
    (34, "Botswana probes 40+ elephant deaths", "Gaborone"),
    (35, "Fire, blasts at petrochemical plant", "Buenos Aires"),
    (36, "Rodríguez pledges prisoners freed", "Caracas"),
    (37, "Vučić party to boycott presidential vote", "Belgrade"),
    (38, "France records its hottest year", "Paris"),
    (39, "Commission accuses Meta of DSA breach", "Brussels"),
    (40, "Von der Leyen announces €700m for ERC", "Brussels"),
    (41, "Estonia to bar Russian property buys", "Tallinn"),
    (42, "Ireland corporate tax hits €10.8bn", "Dublin"),
    (43, "UNHCR secures $1.5bn in pledges", "Geneva"),
    (44, "Gaia maps Milky Way, finds exoplanets", "Paris"),
    (45, "Manchester arena evacuated", "London"),
    (46, "TikTok removes migration content", "Dakar"),
    (47, "Andhra reach first SMAT final", "Nagpur"),
    (48, "Jitesh smashes 51 off 17, Baroda in final", "Nagpur"),
    (49, "Tiger Woods returns at Hero Challenge", "Florida"),
    (50, "Thailand beat Maldives by six wickets", "Gelephu"),
]

TIMELINE = [
    ("04:22", "González in Caracas"),
    ("06:00", "Europe cyber call"),
    ("06:41", "Asian markets slide"),
    ("09:18", "M4.9 S. Sandwich Is."),
    ("11:07", "M5.1 Macquarie Is."),
    ("12:47", "M5.3 Solomon Is."),
]

STATS = [
    ("50", "STORIES"),
    ("30,000", "EU RELOCATIONS"),
    ("€112bn", "WEATHER DAMAGE"),
    ("500", "GAZA TROOPS"),
    ("$31bn", "TARIFF REFUNDS"),
]

MAP_PLACES = ["1 Caracas", "2 Gaza", "3 Berlin", "4 Sarov", "5 Riyadh",
              "6 Seoul", "7 Brussels", "8 Cairo", "9 Kathmandu", "10 Sydney",
              "11 Nagpur", "12 Washington"]
# (lon, lat, number) for the 12 map dots — lon/lat nudged so dots do not collide
MAP_DOTS = [(-66.9, 10.5, "1"), (36.5, 33.0, "2"), (16.0, 54.0, "3"),
            (43.3, 54.9, "4"), (46.7, 24.7, "5"), (127.0, 37.5, "6"),
            (1.5, 49.5, "7"), (27.0, 26.5, "8"), (92.0, 30.0, "9"),
            (151.2, -33.9, "10"), (74.0, 17.0, "11"), (-77.0, 38.9, "12")]


# ---------------------------------------------------------------- scenes
def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    n = y1 - y0
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene_caracas(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 176, 92), (214, 96, 44))
    d.ellipse([x + w - 78, y + 12, x + w - 26, y + 64], fill=(255, 214, 120))
    d.ellipse([x + w - 72, y + 18, x + w - 32, y + 58], fill=(255, 232, 160))
    rng = random.Random(7)
    # skyline silhouette
    bx = x
    while bx < x + w - 20:
        bw = rng.randint(18, 42)
        bh = rng.randint(28, 62)
        d.rectangle([bx, y + h - bh - 26, bx + bw, y + h - 26], fill=(52, 28, 40))
        for wy in range(3):
            for wx in range(bw // 10):
                if rng.random() < 0.5:
                    d.rectangle([bx + 3 + wx * 10, y + h - bh - 20 + wy * 12,
                                 bx + 7 + wx * 10, y + h - bh - 16 + wy * 12],
                                fill=(255, 214, 120))
        bx += bw + 2
    # crowd
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 20, 30))
    for i in range(46):
        cx = x + 6 + rng.randint(0, w - 12)
        cy = y + h - 24 + rng.randint(0, 14)
        r = rng.randint(2, 4)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=rng.choice([(255, 220, 150), (240, 200, 120),
                                   (255, 240, 200), (220, 180, 90)]))
    # flag pole
    d.line([(x + 14, y + 14), (x + 14, y + 52)], fill=(40, 30, 30), width=2)
    d.rectangle([x + 14, y + 14, x + 40, y + 21], fill=(255, 204, 0))
    d.rectangle([x + 14, y + 21, x + 40, y + 28], fill=(0, 51, 160))
    d.rectangle([x + 14, y + 28, x + 40, y + 35], fill=(207, 20, 43))


def scene_gaza(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (24, 38, 66), (74, 96, 128))
    rng = random.Random(11)
    # moon + clouds
    d.ellipse([x + 18, y + 10, x + 52, y + 44], fill=(232, 228, 200))
    for cx, cy, cw in [(90, 26, 90), (190, 16, 70), (230, 44, 80)]:
        d.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 12], fill=(96, 116, 146))
    # tents
    for tx, tw, th, col in [(8, 84, 40, (196, 178, 140)),
                            (96, 96, 48, (176, 158, 122)),
                            (196, 104, 44, (206, 188, 150))]:
        d.polygon([(x + tx, y + h - 30), (x + tx + tw // 2, y + h - 30 - th),
                   (x + tx + tw, y + h - 30)], fill=col)
        d.polygon([(x + tx + tw // 2 - 8, y + h - 30),
                   (x + tx + tw // 2, y + h - 30 - 16),
                   (x + tx + tw // 2 + 8, y + h - 30)], fill=(60, 52, 44))
    # flood water
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(52, 84, 112))
    for i in range(14):
        rx = x + rng.randint(0, w - 40)
        ry = y + h - 26 + rng.randint(0, 20)
        d.line([(rx, ry), (rx + 34, ry)], fill=(150, 190, 215), width=1)
    # rain streaks
    for i in range(70):
        rx = x + rng.randint(0, w)
        ry = y + rng.randint(0, h - 34)
        d.line([(rx, ry), (rx - 4, ry + 12)], fill=(190, 205, 220), width=1)


def scene_markets(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (240, 238, 228), (214, 206, 190))
    rng = random.Random(23)
    # skyline
    bx = x
    while bx < x + w - 16:
        bw = rng.randint(16, 34)
        bh = rng.randint(18, 44)
        d.rectangle([bx, y + h - bh - 8, bx + bw, y + h - 8], fill=(120, 116, 104))
        bx += bw + 3
    # candlesticks falling
    base = y + 14
    cx = x + 22
    for i, (o, c) in enumerate([(30, 44), (44, 58), (58, 74), (74, 66),
                                (66, 84), (84, 96), (96, 108)]):
        px = cx + i * 40
        o2, c2 = int(o * 0.55), int(c * 0.55)
        d.line([(px + 6, base + o2 - 6), (px + 6, base + c2 + 6)], fill=RED, width=1)
        d.rectangle([px, base + min(o2, c2), px + 12, base + max(o2, c2)], fill=RED)
    # falling trend line + arrow
    pts = [(x + 16, y + 18), (x + 70, y + 32), (x + 130, y + 42),
           (x + 190, y + 62), (x + 250, y + 74), (x + w - 14, y + 88)]
    d.line(pts, fill=RED, width=4)
    d.polygon([(x + w - 14, y + 88), (x + w - 34, y + 78), (x + w - 30, y + 92)],
              fill=RED)
    d.text((x + 12, y + 4), "KOSPI −4.7%", font=F(SANSB, 13), fill=RED)


SCENES = [scene_caracas, scene_gaza, scene_markets]


def draw_icon(d, x, y, kind, size=20):
    """Small white glyph inside a navy square."""
    d.rectangle([x, y, x + size, y + size], fill=NAVY)
    cx, cy = x + size // 2, y + size // 2
    w = (255, 255, 255)
    if kind == 0:  # star
        pts = [(cx, cy - 7), (cx + 2, cy - 2), (cx + 7, cy - 2), (cx + 3, cy + 2),
               (cx + 5, cy + 7), (cx, cy + 4), (cx - 5, cy + 7), (cx - 3, cy + 2),
               (cx - 7, cy - 2), (cx - 2, cy - 2)]
        d.polygon(pts, fill=w)
    elif kind == 1:  # cross
        d.rectangle([cx - 2, cy - 7, cx + 2, cy + 7], fill=w)
        d.rectangle([cx - 7, cy - 2, cx + 7, cy + 2], fill=w)
    elif kind == 2:  # circle
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=w, width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=w)
    elif kind == 3:  # triangle
        d.polygon([(cx, cy - 7), (cx + 7, cy + 6), (cx - 7, cy + 6)], fill=w)
    elif kind == 4:  # diamond
        d.polygon([(cx, cy - 7), (cx + 6, cy), (cx, cy + 7), (cx - 6, cy)], fill=w)
    elif kind == 5:  # bars
        for i, bh in enumerate([4, 8, 12]):
            d.rectangle([cx - 7 + i * 5, cy + 6 - bh, cx - 3 + i * 5, cy + 6], fill=w)
    elif kind == 6:  # arrow up
        d.polygon([(cx, cy - 7), (cx + 6, cy + 1), (cx + 2, cy + 1),
                   (cx + 2, cy + 7), (cx - 2, cy + 7), (cx - 2, cy + 1),
                   (cx - 6, cy + 1)], fill=w)
    elif kind == 7:  # globe
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=w, width=2)
        d.line([(cx - 7, cy), (cx + 7, cy)], fill=w, width=1)
        d.line([(cx, cy - 7), (cx, cy + 7)], fill=w, width=1)
    elif kind == 8:  # scales-ish: two lines
        d.line([(cx - 7, cy - 5), (cx + 7, cy - 5)], fill=w, width=2)
        d.line([(cx, cy - 5), (cx, cy + 7)], fill=w, width=2)
        d.line([(cx - 7, cy + 7), (cx + 7, cy + 7)], fill=w, width=2)
    elif kind == 9:  # waves
        for j in range(3):
            yy = cy - 5 + j * 5
            d.line([(cx - 7, yy), (cx - 3, yy - 2), (cx + 1, yy + 2),
                    (cx + 7, yy)], fill=w, width=1)
    elif kind == 10:  # flag
        d.line([(cx - 5, cy - 7), (cx - 5, cy + 7)], fill=w, width=2)
        d.polygon([(cx - 5, cy - 7), (cx + 7, cy - 4), (cx - 5, cy - 1)], fill=w)
    else:  # plane / arrow right
        d.polygon([(cx - 7, cy - 2), (cx + 2, cy - 2), (cx + 2, cy - 6),
                   (cx + 7, cy), (cx + 2, cy + 6), (cx + 2, cy + 2),
                   (cx - 7, cy + 2)], fill=w)


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    rng = random.Random(42)
    # paper texture
    for _ in range(900):
        px, py = rng.randint(0, W - 1), rng.randint(0, H - 1)
        d.point((px, py), fill=(238, 228, 204))
    MX = 28
    RX = W - MX

    # ---- masthead
    rule(d, MX, 10, RX, RED, 3)
    f_mast = F(SERIFB, 58)
    t = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(t, font=f_mast)) / 2, 16), t, font=f_mast, fill=INK)
    f_sub = F(SANSB, 15)
    sub = "FRIDAY 4 DECEMBER 2026  ·  50 STORIES  ·  9 REGIONS  ·  ONE DAY, ONE PAGE"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 80), sub, font=f_sub, fill=INK)
    rule(d, MX, 100, RX, INK, 2)

    # ---- region chips (auto-fit to the page width)
    chips = ("EUROPE 15  ·  MIDDLE EAST 6  ·  ASIA-PACIFIC 7  ·  NORTH AMERICA 8  ·  "
             "AFRICA 3  ·  LATIN AMERICA 3  ·  OCEANIA 1  ·  SPORT 4  ·  GLOBAL 3")
    f_chip = F(SANSB, 13)
    while d.textlength(chips, font=f_chip) > RX - MX and f_chip.size > 9:
        f_chip = F(SANSB, f_chip.size - 1)
    d.text(((W - d.textlength(chips, font=f_chip)) / 2, 105), chips,
           font=f_chip, fill=INK)
    rule(d, MX, 124, RX, RED, 1)

    # ---- timeline (auto-fit)
    f_tl = F(SANS, 12)
    f_tb = F(SANSB, 12)
    tl_gap = 14
    while True:
        w = d.textlength("THE DAY IN UTC", font=f_tb) + 10
        for tm, ev in TIMELINE:
            w += (d.textlength(tm, font=f_tb) + 5
                  + d.textlength(ev, font=f_tl) + tl_gap)
        if w <= RX - MX or f_tl.size <= 10:
            break
        f_tl = F(SANS, f_tl.size - 1)
        f_tb = F(SANSB, f_tb.size - 1)
        tl_gap = max(8, tl_gap - 2)
    d.text((MX, 129), "THE DAY IN UTC", font=f_tb, fill=RED)
    tx = MX + d.textlength("THE DAY IN UTC", font=f_tb) + 10
    for tm, ev in TIMELINE:
        d.text((tx, 129), tm, font=f_tb, fill=RED)
        tx += d.textlength(tm, font=f_tb) + 5
        d.text((tx, 129), ev, font=f_tl, fill=INK)
        tx += d.textlength(ev, font=f_tl) + tl_gap

    # ---- stat strip
    sy, sh = 147, 52
    d.rectangle([MX, sy, RX, sy + sh], fill=NAVY)
    cw = (RX - MX) / 5
    for i, (num, lab) in enumerate(STATS):
        cx = MX + cw * i + cw / 2
        fn = F(SERIFB, 26)
        fl = F(SANSB, 10)
        d.text((cx - d.textlength(num, font=fn) / 2, sy + 6), num,
               font=fn, fill=(255, 255, 255))
        d.text((cx - d.textlength(lab, font=fl) / 2, sy + 36), lab,
               font=fl, fill=(200, 208, 224))
        if i:
            d.line([(MX + cw * i, sy + 8), (MX + cw * i, sy + sh - 8)],
                   fill=(70, 84, 120), width=1)

    # ---- three leads
    ly = 206
    lw = 312
    gap = (RX - MX - 3 * lw) // 2
    for i, lead in enumerate(LEADS):
        x = MX + i * (lw + gap)
        SCENES[i](d, x, ly, lw, 96)
        d.rectangle([x, ly, x + lw, ly + 96], outline=INK, width=1)
        tag_chip(d, x + lw - 4, ly + 4, lead["tag"])
        y = ly + 104
        f_kick = F(SANSB, 12)
        d.text((x, y), lead["num"] + ". " + lead["place"], font=f_kick, fill=RED)
        y += 16
        f_head = F(SERIFB, 19)
        for ln in wrap(d, lead["head"], f_head, lw):
            d.text((x, y), ln, font=f_head, fill=INK)
            y += 21
        y += 1
        y = draw_wrapped(d, x, y, lead["body"], F(SANS, 12), lw, leading=14)
        y += 2
        y = draw_wrapped(d, x, y, "WHY IT MATTERS: " + lead["why"],
                         F(SANS, 11), lw, fill=RED, leading=13)
        y += 3
        d.text((x, y), lead["stat"], font=F(SANSB, 10), fill=RED)

    # ---- the day in twelve
    ty = 482
    f_sec = F(SERIFB, 16)
    d.text((MX, ty), "THE DAY IN TWELVE", font=f_sec, fill=INK)
    d.text((MX + d.textlength("THE DAY IN TWELVE", font=f_sec) + 8, ty),
           "— STORIES 4–15", font=F(SERIFB, 16), fill=RED)
    rule(d, MX, ty + 22, RX, INK, 2)
    gy = ty + 28
    colw = (RX - MX) // 2
    for idx, (num, place, head, body, tag) in enumerate(TWELVE):
        col = idx % 2
        row = idx // 2
        x = MX + col * colw
        y = gy + row * 26
        draw_icon(d, x, y + 2, idx % 12)
        tx = x + 26
        f_h = F(SANSB, 12)
        f_b = F(SANS, 11)
        f_t = F(SANSB, 10)
        head_txt = num + ". " + place + " — " + head
        # headline, truncated to fit before tag
        tagw = d.textlength(tag, font=f_t) + 8
        while d.textlength(head_txt, font=f_h) > colw - 26 - tagw - 4 and len(head_txt) > 10:
            head_txt = head_txt[:-1]
        d.text((tx, y), head_txt, font=f_h, fill=INK)
        tcol = {"OFFICIAL": NAVY, "REPORTED": (60, 60, 60), "CLAIM": RED}[tag]
        d.text((x + colw - tagw + 4, y + 1), tag, font=f_t, fill=tcol)
        d.text((tx, y + 14), body, font=f_b, fill=(60, 56, 48))

    # ---- map
    my = 672
    d.text((MX, my), "WHERE IT HAPPENED", font=f_sec, fill=INK)
    d.text((MX + d.textlength("WHERE IT HAPPENED", font=f_sec) + 8, my),
           "— 12 PLACES, NUMBERED", font=F(SERIFB, 16), fill=RED)
    rule(d, MX, my + 22, RX, INK, 2)
    map_y0, map_y1 = my + 27, my + 97
    d.rectangle([MX, map_y0, RX, map_y1], fill=SEA)
    # simplified continents (map-local coords)
    mw, mh = RX - MX, map_y1 - map_y0
    def P(lon, lat):
        return (MX + (lon + 180) / 360 * mw,
                map_y0 + (85 - lat) / 145 * mh)
    continents = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62),
         (-55, 47), (-70, 42), (-80, 32), (-97, 26), (-105, 20), (-117, 33),
         (-125, 40), (-130, 55), (-155, 60), (-168, 66)],
        [(-80, 10), (-60, 8), (-50, 0), (-40, -8), (-48, -22), (-58, -34),
         (-68, -40), (-73, -50), (-70, -30), (-78, -12), (-80, 10)],
        [(-10, 36), (-9, 43), (-2, 48), (2, 51), (8, 54), (10, 58), (18, 56),
         (24, 60), (30, 60), (30, 55), (24, 45), (19, 42), (12, 44), (3, 42),
         (-2, 37), (-10, 36)],
        [(-6, 35), (10, 37), (20, 32), (32, 31), (43, 12), (51, 11), (48, -2),
         (40, -18), (32, -28), (18, -34), (12, -18), (9, 4), (-8, 5),
         (-16, 16), (-6, 35)],
        [(30, 60), (45, 68), (60, 69), (75, 72), (100, 76), (130, 72),
         (160, 66), (162, 60), (140, 45), (130, 33), (122, 30), (110, 20),
         (105, 8), (98, 8), (92, 16), (85, 20), (76, 8), (70, 24), (60, 25),
         (52, 26), (44, 29), (36, 36), (30, 45), (30, 60)],
        [(113, -22), (130, -12), (142, -11), (150, -22), (153, -27), (150, -37),
         (140, -38), (129, -32), (115, -33), (113, -22)],
    ]
    for poly in continents:
        d.polygon([P(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(180, 164, 120))
    for lon, lat, n in MAP_DOTS:
        px, py = P(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=1)
        f_n = F(SANSB, 9)
        tw = d.textlength(n, font=f_n)
        d.text((px - tw / 2, py - 5), n, font=f_n, fill=(255, 255, 255))
    d.rectangle([MX, map_y0, RX, map_y1], outline=INK, width=1)
    f_cap = F(SANS, 11)
    cap = "  ·  ".join(MAP_PLACES)
    d.text(((W - d.textlength(cap, font=f_cap)) / 2, map_y1 + 5), cap,
           font=f_cap, fill=INK)

    # ---- and also
    ay = map_y1 + 26
    d.text((MX, ay), "AND ALSO", font=f_sec, fill=INK)
    d.text((MX + d.textlength("AND ALSO", font=f_sec) + 8, ay),
           "— STORIES 16–50", font=F(SERIFB, 16), fill=RED)
    rule(d, MX, ay + 22, RX, INK, 2)
    f_a = F(SANS, 11)
    f_ab = F(SANSB, 11)
    colw3 = (RX - MX) // 3
    for i, (num, head, place) in enumerate(ALSO):
        col = i // 12
        row = i % 12
        x = MX + col * colw3
        y = ay + 27 + row * 12
        txt = str(num) + ". " + head + " — " + place
        while d.textlength(txt, font=f_a) > colw3 - 6 and len(txt) > 12:
            txt = txt[:-1]
        if txt != str(num) + ". " + head + " — " + place:
            txt = txt[:-1] + "…"
        d.text((x, y), txt, font=f_a, fill=INK)

    # ---- footer
    fy = ay + 27 + 12 * 12 + 8
    rule(d, MX, fy, RX, RED, 2)
    f_f = F(SANS, 10)
    f_fb = F(SANSB, 10)
    d.text((MX, fy + 5), "DATE CHECK", font=f_fb, fill=RED)
    dc = ("Every story above was first reported on Friday 4 December 2026. "
          "Excluded: Kyiv mall strike (3 Dec) · LA M4.0 quake (3 Dec) · "
          "Huang hearing (3 Dec) · Machado rally (5 Dec).")
    d.text((MX + 78, fy + 5), dc, font=f_f, fill=INK)
    src = ("Sources: Reuters · AP · BBC · Euronews · Al Jazeera · Morningstar · "
           "FXStreet · Agence Europe · Meduza · WSJ · USGS · UN · BCCI · ESPN Cricinfo.  "
           "OFFICIAL = announced by the authority · REPORTED = two or more outlets · "
           "CLAIM = one side's claim.")
    draw_wrapped(d, MX, fy + 20, src, f_f, RX - MX, leading=12)

    img.save("entry.png", optimize=True)
    data = open("entry.png", "rb").read()
    print("entry.png", len(data), "bytes, sha256",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    render()
