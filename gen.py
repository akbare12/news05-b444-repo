#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024px wide) with Pillow."""
import math, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1600
INK = (18, 24, 34); PAPER = (247, 243, 234); NAVY = (13, 27, 46)
RED = (178, 34, 44); TEAL = (0, 105, 110); AMBER = (217, 145, 32)
CREAM = (255, 251, 240); GREY = (92, 100, 112); LINE = (205, 198, 182)
FD = "/usr/share/fonts/truetype/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)
SERIF = "noto/NotoSerif-Bold.ttf"; SANS = "noto/NotoSans-Bold.ttf"
REG = "noto/NotoSans-Regular.ttf"
img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

def block(x, y, s, font, width, fill=INK, lh=None, maxlines=9):
    lh = lh or int(font.size * 1.18)
    for i, ln in enumerate(wrap(s, font, width)[:maxlines]):
        text(x, y + i * lh, ln, font, fill)
    return y + min(len(wrap(s, font, width)), maxlines) * lh

def pill(x, y, label, color):
    f = F(SANS, 11); w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 19], 9, fill=color)
    text(x + w / 2, y + 3, label, f, (255, 255, 255), "ma")
    return x + w

def badge(x, y, n, color=RED):
    d.ellipse([x, y, x + 30, y + 30], fill=color)
    text(x + 15, y + 4, str(n), F(SANS, 16), (255, 255, 255), "ma")

STATUS = {"CONFIRMED": TEAL, "REPORTED": AMBER, "CLAIM": RED,
          "SCHEDULED": (90, 70, 160)}

def scene(x, y, w, h, kind, sky, ground):
    d.rectangle([x, y, x + w, y + h], fill=sky)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=ground)
    cx, cy = x + w / 2, y + h / 2
    if kind == "city":  # skyline + barrage arcs
        for i, bh in enumerate([0.42, 0.62, 0.5, 0.7, 0.45, 0.58]):
            bx = x + 8 + i * (w - 16) / 6
            d.rectangle([bx, y + h * (0.78 - bh), bx + (w - 16) / 6 - 5, y + h * 0.78], fill=(38, 48, 66))
            for r in range(3):
                d.rectangle([bx + 5, y + h * (0.78 - bh) + 8 + r * 16, bx + 12, y + h * (0.78 - bh) + 15 + r * 16], fill=(255, 214, 110))
        for i in range(4):
            d.arc([x + 10 + i * 18, y + 6, x + w - 30 - i * 14, y + h * 0.75], 180, 320, fill=RED, width=3)
            d.ellipse([x + w - 42 - i * 14, y + h * 0.3 + i * 8, x + w - 34 - i * 14, y + h * 0.3 + 8 + i * 8], fill=AMBER)
    elif kind == "ballot":  # ballot box + marble
        d.rounded_rectangle([cx - w * 0.26, cy - h * 0.05, cx + w * 0.26, y + h * 0.78], 6, fill=(240, 240, 235), outline=INK, width=3)
        d.rectangle([cx - w * 0.16, cy - h * 0.02, cx + w * 0.16, cy + h * 0.05], fill=INK)
        d.ellipse([cx - 17, cy - h * 0.42, cx + 17, cy - h * 0.42 + 34], fill=TEAL, outline=(255, 255, 255), width=3)
        for i in range(5):
            px = x + 14 + i * (w - 28) / 4
            d.ellipse([px, y + h * 0.84, px + 12, y + h * 0.84 + 12], fill=[RED, AMBER, TEAL, NAVY, RED][i])
    elif kind == "court":  # columns + clock
        d.polygon([(x + 12, y + h * 0.3), (cx, y + 10), (x + w - 12, y + h * 0.3)], fill=(225, 220, 205), outline=INK)
        for i in range(5):
            px = x + 22 + i * (w - 44) / 4
            d.rectangle([px - 6, y + h * 0.34, px + 6, y + h * 0.78], fill=(235, 231, 218), outline=GREY)
        d.ellipse([cx - 21, cy - 4, cx + 21, cy + 38], fill=(255, 255, 255), outline=INK, width=3)
        d.line([cx, cy + 17, cx, cy + 2], fill=RED, width=3)
        d.line([cx, cy + 17, cx + 12, cy + 22], fill=INK, width=3)
    elif kind == "missile":
        d.arc([x + 6, y + h * 0.1, x + w - 10, y + h * 0.95], 190, 335, fill=(255, 255, 255), width=4)
        d.polygon([(x + w * 0.72, y + h * 0.18), (x + w * 0.86, y + h * 0.3), (x + w * 0.68, y + h * 0.34)], fill=AMBER)
        for i, bh in enumerate([0.3, 0.45, 0.36, 0.52]):
            bx = x + 10 + i * (w - 20) / 4
            d.rectangle([bx, y + h * (0.78 - bh), bx + (w - 20) / 4 - 6, y + h * 0.78], fill=(70, 62, 52))
    elif kind == "jet":
        d.polygon([(cx - w * 0.38, cy + 8), (cx + w * 0.05, cy - 12), (cx + w * 0.4, cy - 2),
                   (cx + w * 0.08, cy + 6), (cx + w * 0.16, cy + h * 0.26), (cx - w * 0.05, cy + 12),
                   (cx - w * 0.3, cy + h * 0.24)], fill=(52, 64, 84), outline=(255, 255, 255))
        d.ellipse([cx - w * 0.02, cy - 13, cx + w * 0.14, cy - 3], fill=(150, 205, 235))
        for i in range(4):
            wy = y + h * (0.84 + i * 0.04)
            d.line([x + 8, wy, x + w - 8, wy], fill=(190, 225, 240), width=2)
    elif kind == "fire":  # tunnel + flames
        d.pieslice([cx - w * 0.34, y + h * 0.18, cx + w * 0.34, y + h * 0.95], 180, 360, fill=(30, 30, 34))
        d.rectangle([cx - w * 0.34, cy + h * 0.16, cx + w * 0.34, y + h * 0.78], fill=(30, 30, 34))
        for i, fx in enumerate([-0.16, -0.05, 0.06, 0.16]):
            px = cx + fx * w
            d.polygon([(px - 13, y + h * 0.78), (px, y + h * (0.34 + 0.08 * (i % 2))), (px + 13, y + h * 0.78)], fill=[RED, AMBER, (240, 110, 30), AMBER][i])
    elif kind == "mine":
        d.polygon([(x + 4, y + h * 0.78), (cx - w * 0.12, y + h * 0.2), (cx + w * 0.1, y + h * 0.55),
                   (cx + w * 0.3, y + h * 0.3), (x + w - 4, y + h * 0.78)], fill=(128, 96, 70))
        d.polygon([(cx - w * 0.12, y + h * 0.2), (cx - w * 0.03, y + h * 0.34), (cx - w * 0.2, y + h * 0.36)], fill=(245, 245, 245))
        d.rectangle([cx - 4, cy + 6, cx + 4, y + h * 0.78], fill=(60, 44, 30))
        d.line([cx, cy + 6, cx - w * 0.2, y + h * 0.78], fill=(60, 44, 30), width=4)
        d.line([cx, cy + 6, cx + w * 0.2, y + h * 0.78], fill=(60, 44, 30), width=4)
    elif kind == "coin":
        pts = [(x + 10 + i * (w - 20) / 6, y + h * v) for i, v in enumerate([0.3, 0.38, 0.34, 0.5, 0.58, 0.66, 0.72])]
        d.line(pts, fill=RED, width=4)
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(247, 181, 49), outline=(180, 120, 20), width=4)
        text(cx, cy - 21, "B", F(SANS, 40), (120, 78, 10), "ma")
    elif kind == "dome":
        d.pieslice([cx - w * 0.3, y + h * 0.12, cx + w * 0.3, y + h * 0.85], 180, 360, fill=(232, 222, 198), outline=INK, width=2)
        d.rectangle([x + 14, y + h * 0.48, x + w - 14, y + h * 0.78], fill=(240, 234, 216), outline=GREY)
        for i in range(5):
            px = x + 26 + i * (w - 52) / 4
            d.rectangle([px, y + h * 0.56, px + 10, y + h * 0.74], fill=TEAL)
        d.line([cx, y + h * 0.12, cx, y + 8], fill=INK, width=3)
        d.polygon([(cx, y + 8), (cx + 24, y + 14), (cx, y + 21)], fill=RED)
    elif kind == "ship":
        d.polygon([(x + 12, cy + 12), (x + w - 12, cy + 12), (x + w - 30, y + h * 0.74), (x + 30, y + h * 0.74)], fill=(44, 54, 70))
        d.rectangle([x + w * 0.3, cy - 12, x + w * 0.72, cy + 12], fill=(160, 60, 50))
        d.rectangle([x + w * 0.74, cy - h * 0.3, x + w * 0.86, cy + 12], fill=(235, 235, 230), outline=GREY)
        for i, fx in enumerate([0.38, 0.5, 0.62]):
            px = x + fx * w
            d.polygon([(px - 11, cy - 10), (px, cy - h * 0.42), (px + 11, cy - 10)], fill=[AMBER, RED, AMBER][i])
    elif kind == "blast":
        for r, col in [(0.34, (240, 140, 60)), (0.25, AMBER), (0.16, (255, 220, 130))]:
            d.ellipse([cx - w * r, cy - h * r - 8, cx + w * r, cy + h * r - 8], fill=col)
        d.rectangle([cx - 9, cy + h * 0.12, cx + 9, y + h * 0.78], fill=(200, 120, 70))
        for i in range(6):
            ang = i * math.pi / 3
            d.line([cx + math.cos(ang) * w * 0.36, cy - 8 + math.sin(ang) * h * 0.36,
                    cx + math.cos(ang) * w * 0.46, cy - 8 + math.sin(ang) * h * 0.46], fill=RED, width=3)
    elif kind == "podium":
        d.polygon([(cx - w * 0.2, y + h * 0.78), (cx - w * 0.13, cy), (cx + w * 0.13, cy), (cx + w * 0.2, y + h * 0.78)], fill=(96, 64, 44))
        d.ellipse([cx - 15, cy - h * 0.34, cx + 15, cy - h * 0.34 + 30], fill=(238, 198, 168), outline=INK, width=2)
        d.line([cx + 8, cy + 2, cx + w * 0.24, cy - h * 0.2], fill=INK, width=3)
        d.ellipse([cx + w * 0.24 - 6, cy - h * 0.2 - 6, cx + w * 0.24 + 6, cy - h * 0.2 + 6], fill=RED)
        d.rectangle([x + 10, y + 10, x + w * 0.3, y + h * 0.5], fill=(40, 60, 130))
        for i in range(3):
            d.rectangle([x + 10, y + 10 + i * h * 0.14, x + w * 0.3, y + 16 + i * h * 0.14], fill=RED)
    elif kind == "crowd":
        for r in range(3):
            for i in range(7):
                px = x + 16 + i * (w - 32) / 6 + (r % 2) * 8
                py = y + h * (0.34 + r * 0.17)
                d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(238, 198, 168), outline=INK)
                d.rectangle([px - 9, py + 8, px + 9, py + 24], fill=[TEAL, NAVY, RED, AMBER][(i + r) % 4])
        d.rectangle([x + w * 0.36, y + 8, x + w * 0.64, y + h * 0.24], fill=(255, 255, 255), outline=INK, width=2)
        d.line([cx, y + h * 0.24, cx, y + h * 0.4], fill=INK, width=3)

HEROES = [
 (1, "city", (24, 34, 58), (52, 58, 72), "UKRAINE · WAR",
  "Russian barrage hits Kyiv and Kaniv overnight",
  "123 drones, 25 cruise missiles; 4 killed. Dam hit: CLAIM.",
  "WHY: grid strikes force all-day power cuts across Ukraine.", "CONFIRMED"),
 (2, "ballot", (186, 220, 232), (120, 160, 110), "GAMBIA · ELECTION",
  "Gambia votes as Barrow seeks a third term",
  "1.15M voters, 7 candidates, marble voting.",
  "WHY: test of democratic rotation in West Africa.", "CONFIRMED"),
 (3, "court", (214, 226, 238), (150, 148, 138), "USA · MILITARY JUSTICE",
  "Fort Hood firing squad set for 1pm CST",
  "Hasan scheduled; first since 1961. 2009: 13 killed.",
  "WHY: scheduled only — not yet carried out at press time.", "SCHEDULED"),
]
CARDS = [
 (4, "missile", (52, 44, 66), (120, 104, 84), "SAUDI ARABIA · AIR DEFENCE",
  "Houthi missile downed over Riyadh, 3rd night",
  "Farasan pier hit, limited damage.", "REPORTED"),
 (5, "jet", (150, 198, 228), (40, 96, 140), "OMAN · HORMUZ",
  "US F-16 down near Hormuz off Oman",
  "Pilot ejected, rescued by drone boat; cause disputed.", "CLAIM"),
 (6, "fire", (70, 62, 66), (90, 84, 80), "CHINA · DISASTER",
  "Fujian tunnel truck fire kills 26",
  "Blaze inside tunnel; toll confirmed at 26 dead.", "CONFIRMED"),
 (7, "mine", (196, 216, 232), (140, 116, 92), "PAKISTAN · MINING",
  "Reko Diq mine attack: 5 killed",
  "~24-30 hostages incl. foreigners; 950+ secured.", "REPORTED"),
 (8, "coin", (238, 230, 210), (210, 198, 170), "MARKETS · CRYPTO",
  "Bitcoin below $50k, ~$41-45k intraday",
  "Quantum/AI encryption fears cited.", "REPORTED"),
 (9, "dome", (222, 232, 240), (168, 156, 128), "QATAR · DIPLOMACY",
  "Doha Forum opens amid Iran-US stalemate",
  "Araghchi attends as talks remain frozen.", "REPORTED"),
 (10, "ship", (170, 210, 232), (36, 92, 132), "UAE · SHIPPING",
  "Tankers hit, on fire off Fujairah",
  "Strikes near Hormuz shipping lanes reported.", "REPORTED"),
 (11, "blast", (226, 214, 196), (150, 138, 120), "RUSSIA · EXPLOSION",
  "Sarov explosion leaves 5 dead",
  "Radiation readings reported normal.", "REPORTED"),
 (12, "podium", (206, 220, 238), (140, 140, 150), "USA · WHITE HOUSE",
  "Waltz named White House press secretary",
  "Appointment reported Saturday.", "REPORTED"),
 (13, "crowd", (214, 228, 214), (120, 140, 120), "LEBANON · POLITICS",
  "Hezbollah's Qassem launches protest campaign",
  "Mobilisation announced Saturday.", "REPORTED"),
]
ALSO = [
 (14, "Ukraine: all-day power cuts after grid strikes", "CONFIRMED"),
 (15, "Kaniv dam hit; traffic closed", "CLAIM"),
 (16, "Artex: China-linked hack claim; Beijing denies", "CLAIM"),
 (17, "Farasan pier hit, limited damage", "REPORTED"),
 (18, "Gambia: marbles, not paper ballots, decide", "CONFIRMED"),
 (19, "Seven candidates on the Gambia ballot", "CONFIRMED"),
 (20, "Barrow seeks third term in Banjul vote", "CONFIRMED"),
 (21, "Riyadh: third straight night of intercepts", "REPORTED"),
 (22, "F-16 pilot rescued by uncrewed drone boat", "CLAIM"),
 (23, "F-16 cause: friendly fire vs SAM belief", "CLAIM"),
 (24, "Fujian tunnel fire toll stands at 26", "CONFIRMED"),
 (25, "Reko Diq: 950+ people secured after attack", "REPORTED"),
 (26, "Reko Diq hostages include foreigners", "REPORTED"),
 (27, "Bitcoin intraday range ~$41-45k, no single close", "REPORTED"),
 (28, "Quantum/AI encryption fears weigh on crypto", "REPORTED"),
 (29, "Doha Forum: Araghchi in attendance", "REPORTED"),
 (30, "Iran-US stalemate frames Doha talks", "REPORTED"),
 (31, "Fujairah tanker fires near Hormuz lanes", "REPORTED"),
 (32, "Sarov: radiation readings reported normal", "REPORTED"),
 (33, "Kyiv barrage: 123 drones launched", "CONFIRMED"),
 (34, "Kyiv barrage: 25 cruise missiles launched", "CONFIRMED"),
 (35, "Fort Hood 2009 attack killed 13 people", "CONFIRMED"),
 (36, "First US military execution since 1961", "SCHEDULED"),
]
KPIS = [("1.15M", "Gambia voters"), ("4", "killed Kyiv/Kaniv"),
        ("123", "drones overnight"), ("26", "dead Fujian fire"),
        ("5 + ~30", "Reko Diq dead/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]
PINS = {1: (30.5, 50.4), 2: (-16.5, 14.5), 3: (-97.7, 31.1), 4: (43.5, 21.5),
        5: (59.5, 29.5), 6: (118.1, 26.1), 7: (62.1, 29.1), 8: (-40, 8),
        9: (49.0, 27.5), 10: (58.5, 22.5), 11: (43.3, 54.9), 12: (-77.0, 38.9),
        13: (35.5, 33.9)}

# ---- masthead ----
d.rectangle([0, 0, W, 148], fill=NAVY)
d.rectangle([0, 148, W, 154], fill=AMBER)
text(28, 16, "WORLD NEWS · ONE DAY, EVERY CLAIM LABELLED", F(SANS, 17), (255, 214, 110))
text(26, 42, "Saturday 5 December 2026", F(SERIF, 56), (255, 255, 255))
text(28, 112, "36 numbered stories · 13 pictured · status on every item", F(REG, 18), (196, 212, 232))
d.rounded_rectangle([856, 22, 996, 126], 10, outline=AMBER, width=3)
text(926, 34, "36", F(SERIF, 44), (255, 255, 255), "ma")
text(926, 88, "STORIES", F(SANS, 17), (255, 214, 110), "ma")
text(926, 108, "13 pictured", F(REG, 14), (196, 212, 232), "ma")
# ---- ticker ----
d.rectangle([0, 154, W, 188], fill=RED)
text(16, 160, "KYIV BARRAGE  |  GAMBIA VOTES  |  FORT HOOD 1PM CST  |  F-16 DOWN OFF OMAN  |  BTC BELOW $50K  |  DOHA FORUM",
     F(SANS, 16), (255, 255, 255))
# ---- KPI strip ----
kw = (W - 32 - 6 * 8) / 7
for i, (big, small) in enumerate(KPIS):
    x = 16 + i * (kw + 8)
    d.rounded_rectangle([x, 198, x + kw, 272], 8, fill=CREAM, outline=LINE, width=2)
    text(x + kw / 2, 206, big, F(SERIF, 27), RED if i % 2 else NAVY, "ma")
    block(x + 6, 240, small, F(REG, 12), kw - 12, GREY, 14, 2)
# ---- heroes ----
hy, hh, hw = 284, 312, (W - 32 - 2 * 12) / 3
for i, (n, kind, sky, gnd, kick, head, deck, why, st) in enumerate(HEROES):
    x = 16 + i * (hw + 12)
    d.rounded_rectangle([x, hy, x + hw, hy + hh], 10, fill=CREAM, outline=LINE, width=2)
    scene(x + 8, hy + 8, hw - 16, 124, kind, sky, gnd)
    badge(x + 14, hy + 14, n)
    text(x + 12, hy + 140, kick, F(SANS, 13), TEAL)
    yy = block(x + 12, hy + 160, head, F(SERIF, 23), hw - 24, INK, 27, 3)
    yy = block(x + 12, yy + 2, deck, F(REG, 15), hw - 24, (52, 58, 70), 19, 3)
    block(x + 12, hy + hh - 52, why, F(SANS, 13), hw - 24, NAVY, 16, 2)
    pill(x + hw - 12 - (d.textlength(st, font=F(SANS, 11)) + 14), hy + hh - 26, st, STATUS[st])
# ---- cards 2 cols x 5 rows ----
cy0, chh, cw = 608, 90, (W - 32 - 12) / 2
for i, (n, kind, sky, gnd, kick, head, deck, st) in enumerate(CARDS):
    x = 16 + (i % 2) * (cw + 12); y = cy0 + (i // 2) * (chh + 8)
    d.rounded_rectangle([x, y, x + cw, y + chh], 8, fill=(255, 255, 255), outline=LINE, width=2)
    scene(x + 6, y + 6, 128, chh - 12, kind, sky, gnd)
    badge(x + 10, y + 10, n, TEAL)
    tx = x + 144
    text(tx, y + 7, kick, F(SANS, 12), TEAL)
    yy = block(tx, y + 24, head, F(SANS, 18), cw - 156, INK, 21, 2)
    block(tx, yy + 1, deck, F(REG, 14), cw - 156, (52, 58, 70), 17, 2)
    pill(x + cw - 10 - (d.textlength(st, font=F(SANS, 11)) + 14), y + chh - 25, st, STATUS[st])

# ---- map + ALSO ----
my = 1106
d.rounded_rectangle([16, my, 516, my + 348], 10, fill=(16, 42, 66))
text(30, my + 10, "WHERE IT HAPPENED — pins match story numbers", F(SANS, 14), (255, 214, 110))
MX, MY, MW, MH = 26, my + 40, 480, 296
def proj(lon, lat):
    return (MX + (lon + 180) / 360 * MW, MY + (82 - lat) / 140 * MH)
LAND = [
 [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 70), (-80, 73), (-76, 62),
  (-65, 50), (-70, 44), (-74, 39), (-76, 35), (-81, 31), (-81, 25), (-84, 30), (-89, 30),
  (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-83, 9), (-79, 9),
  (-83, 15), (-92, 15), (-97, 16), (-105, 20), (-110, 24), (-114, 30), (-117, 33),
  (-122, 37), (-124, 46), (-130, 55), (-150, 60), (-165, 60)],
 [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -15), (-40, -22),
  (-48, -26), (-57, -34), (-62, -39), (-65, -41), (-67, -46), (-68, -52), (-71, -54),
  (-74, -50), (-73, -44), (-72, -37), (-70, -30), (-70, -20), (-75, -15), (-79, -8),
  (-81, -4), (-80, 1), (-77, 4)],
 [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31), (34, 28), (38, 22),
  (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -20), (35, -26),
  (31, -29), (26, -34), (19, -34), (16, -28), (12, -18), (13, -10), (9, -1), (9, 4),
  (-8, 5), (-13, 8), (-17, 12)],
 [(-9, 43), (-2, 49), (0, 51), (5, 53), (8, 55), (8, 57), (12, 56), (18, 56), (21, 60),
  (25, 60), (30, 60), (28, 66), (32, 70), (45, 68), (60, 69), (75, 72), (90, 75),
  (105, 77), (120, 73), (140, 72), (160, 70), (178, 66), (170, 60), (158, 52),
  (142, 50), (140, 40), (129, 38), (122, 38), (120, 32), (122, 28), (114, 22),
  (108, 16), (109, 12), (104, 8), (100, 6), (98, 10), (94, 17), (91, 22), (88, 22),
  (84, 19), (80, 13), (77, 8), (73, 16), (68, 23), (61, 25), (57, 26), (51, 28),
  (48, 30), (50, 24), (55, 24), (59, 22), (55, 17), (48, 14), (43, 12), (39, 21),
  (35, 29), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44),
  (7, 44), (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
 [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32), (136, -35),
  (140, -38), (145, -38), (150, -37), (153, -30), (153, -25), (150, -22), (146, -19),
  (143, -15), (142, -11), (141, -13), (140, -18), (136, -15), (135, -12), (132, -11),
  (126, -14), (122, -17), (117, -20)],
]
for poly in LAND:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=(88, 128, 96), outline=(140, 180, 150))
for n, (lon, lat) in PINS.items():
    px, py = proj(lon, lat)
    d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=RED, outline=(255, 255, 255), width=2)
    text(px, py - 8, str(n), F(SANS, 12), (255, 255, 255), "ma")
# ALSO panel (light, right)
ax = 528
d.rounded_rectangle([ax, my, W - 16, my + 348], 10, fill=CREAM, outline=LINE, width=2)
text(ax + 14, my + 10, "ALSO TODAY — numbered, status at right", F(SANS, 15), NAVY)
ay = my + 38
for n, s, st in ALSO:
    text(ax + 14, ay, str(n), F(SANS, 13), RED)
    text(ax + 44, ay, s, F(REG, 13.5), INK)
    text(W - 30, ay, st, F(SANS, 10), STATUS[st], "ra")
    ay += 13.4
# ---- DATE CHECK ----
dy = my + 360
d.rounded_rectangle([16, dy, W - 16, dy + 66], 10, fill=(255, 248, 220), outline=AMBER, width=3)
text(30, dy + 8, "DATE CHECK — deliberately NOT leads today:", F(SANS, 16), RED)
text(30, dy + 32, "Bolton 6-month sentence, US jobs -6,000 (Nov) and Tunisia migrants 23 dead are 4 December finals, left out of today's leads.",
     F(REG, 15), INK)
# ---- footer ----
fy = dy + 78
d.rectangle([0, fy, W, H], fill=NAVY)
text(28, fy + 12, "HOW TO READ:  CONFIRMED = verified  ·  REPORTED = single-source/wire  ·  CLAIM = disputed  ·  SCHEDULED = set, not done",
     F(SANS, 14), (255, 214, 110))
text(28, fy + 38, "Sources: wire reports and two-source cross-checks for Saturday 5 December 2026. Numbers as reported; ranges kept as ranges.",
     F(REG, 14), (196, 212, 232))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
print("wrote", out, img.size)
