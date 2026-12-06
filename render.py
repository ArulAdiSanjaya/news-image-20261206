#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Deterministic: no clock, no randomness, no network. Running
`python3 render.py entry.png` twice writes byte-identical files.
Requires Pillow.
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT = W - 2 * MARGIN  # 952

PAPER = (247, 243, 234)
INK = (20, 33, 61)
NAVY = (20, 33, 61)
NAVY_SOFT = (38, 56, 92)
STEEL = (126, 155, 184)
STEEL_LIGHT = (168, 190, 212)
RED = (180, 35, 24)
ORANGE = (214, 96, 20)
GOLD = (201, 162, 39)
GOLD_DARK = (150, 118, 22)
CREAM = (255, 253, 247)
BORDER = (216, 210, 196)
GREY = (90, 92, 96)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def centered(draw, y, text, fnt, fill, x0=MARGIN, x1=W - MARGIN):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def draw_columns(draw, x, base_y, scale=1.0):
    """Courthouse columns with a pediment, in steel blue."""
    # pediment
    draw.polygon([(x, base_y - 108 * scale),
                  (x + 110 * scale, base_y - 138 * scale),
                  (x + 220 * scale, base_y - 108 * scale)], fill=STEEL)
    # entablature
    draw.rectangle([x, base_y - 108 * scale, x + 220 * scale,
                    base_y - 96 * scale], fill=STEEL)
    # columns
    for i in range(4):
        cx = x + (22 + i * 58) * scale
        draw.rectangle([cx, base_y - 96 * scale, cx + 16 * scale,
                        base_y - 12 * scale], fill=STEEL_LIGHT)
    # steps
    draw.rectangle([x - 8 * scale, base_y - 12 * scale,
                    x + 228 * scale, base_y], fill=STEEL)


def draw_scales(draw, cx, cy):
    """Scales of justice, gold on navy."""
    # post
    draw.rectangle([cx - 4, cy - 62, cx + 4, cy + 62], fill=GOLD)
    # finial
    draw.ellipse([cx - 8, cy - 76, cx + 8, cy - 60], fill=GOLD)
    # beam
    draw.line([cx - 62, cy - 52, cx + 62, cy - 52], fill=GOLD, width=5)
    # base
    draw.rectangle([cx - 30, cy + 62, cx + 30, cy + 70], fill=GOLD)
    for side in (-1, 1):
        px = cx + side * 62
        # strings
        draw.line([px, cy - 52, px - 18, cy - 6], fill=GOLD, width=2)
        draw.line([px, cy - 52, px + 18, cy - 6], fill=GOLD, width=2)
        # pan
        draw.pieslice([px - 22, cy - 8, px + 22, cy + 18],
                      start=0, end=180, fill=GOLD)


def draw_clock(draw, cx, cy, r=62):
    """Clock face showing 1:17, steel on navy."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM,
                 outline=STEEL_LIGHT, width=4)
    # ticks at 12, 3, 6, 9
    for ang, ln in ((0, 10), (90, 10), (180, 10), (270, 10)):
        a = math.radians(ang - 90)
        x0 = cx + (r - ln) * math.cos(a)
        y0 = cy + (r - ln) * math.sin(a)
        x1 = cx + (r - 3) * math.cos(a)
        y1 = cy + (r - 3) * math.sin(a)
        draw.line([x0, y0, x1, y1], fill=NAVY, width=3)
    # minute hand to 17 minutes (102 degrees clockwise from 12)
    a = math.radians(102 - 90)
    draw.line([cx, cy, cx + (r - 14) * math.cos(a),
               cy + (r - 14) * math.sin(a)], fill=NAVY, width=4)
    # hour hand just past 1 (about 38 degrees from vertical)
    a = math.radians(-52)
    draw.line([cx, cy, cx + (r - 26) * math.cos(a),
               cy + (r - 26) * math.sin(a)], fill=RED, width=5)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=NAVY)


def draw_mine(draw, cx, cy, s=96):
    """A mine entrance: dark arch cut into a mountain, gold nuggets.

    The first version crossed two pickaxe handles over the whole
    mountain, which read as an X cancelling the mountain instead of
    a mine. The picks are gone; gold nuggets at the foot say
    "copper-gold mine" on their own.
    """
    # mountain
    draw.polygon([(cx - 52, cy + 34), (cx, cy - 46), (cx + 52, cy + 34)],
                 fill=NAVY)
    # snow cap
    draw.polygon([(cx - 14, cy - 22), (cx, cy - 46), (cx + 14, cy - 22),
                  (cx + 6, cy - 14), (cx - 6, cy - 14)],
                 fill=CREAM)
    # mine entrance arch
    draw.pieslice([cx - 20, cy - 6, cx + 20, cy + 34], start=180,
                  end=360, fill=(12, 12, 14))
    draw.rectangle([cx - 20, cy + 14, cx + 20, cy + 34], fill=(12, 12, 14))
    # timber frame around the arch
    draw.arc([cx - 26, cy - 12, cx + 26, cy + 34], start=180, end=360,
             fill=GOLD_DARK, width=4)
    # gold nuggets at the foot of the mountain
    for nx, ny, r in ((-40, 26, 9), (40, 28, 7), (30, 16, 5)):
        draw.ellipse([cx + nx - r, cy + ny - r, cx + nx + r,
                      cy + ny + r], fill=GOLD, outline=GOLD_DARK,
                     width=2)


def draw_tunnel_fire(draw, cx, cy, s=96):
    """A road tunnel mouth with flames and smoke inside."""
    # tunnel mouth (arch)
    draw.pieslice([cx - 48, cy - 40, cx + 48, cy + 40], start=180,
                  end=360, fill=NAVY)
    draw.rectangle([cx - 48, cy, cx + 48, cy + 40], fill=NAVY)
    # inner opening
    draw.pieslice([cx - 34, cy - 26, cx + 34, cy + 40], start=180,
                  end=360, fill=(12, 12, 14))
    draw.rectangle([cx - 34, cy + 8, cx + 34, cy + 40], fill=(12, 12, 14))
    # flames rising from the base of the opening
    draw.polygon([(cx - 26, cy + 40), (cx - 30, cy + 8),
                  (cx - 16, cy + 22), (cx - 10, cy - 6),
                  (cx - 2, cy + 14), (cx + 6, cy - 12),
                  (cx + 12, cy + 10), (cx + 24, cy + 2),
                  (cx + 26, cy + 40)], fill=ORANGE)
    draw.polygon([(cx - 12, cy + 40), (cx - 10, cy + 18),
                  (cx - 2, cy + 28), (cx + 4, cy + 12),
                  (cx + 12, cy + 40)], fill=RED)
    # smoke curls above the arch
    for ox, oy, r in ((-24, -48, 9), (0, -56, 11), (24, -48, 9)):
        draw.ellipse([cx + ox - r, cy + oy - r, cx + ox + r,
                      cy + oy + r], fill=GREY)


def draw_jet_rescue(draw, cx, cy, s=96):
    """A jet diving over waves, with a small drone boat below."""
    # jet silhouette, nose down-right
    draw.polygon([(cx - 44, cy - 26), (cx + 40, cy + 6),
                  (cx - 44, cy - 10)], fill=NAVY)
    draw.polygon([(cx - 30, cy - 22), (cx - 6, cy - 44),
                  (cx + 2, cy - 20)], fill=NAVY)
    draw.polygon([(cx - 34, cy - 12), (cx - 16, cy + 6),
                  (cx - 26, cy - 8)], fill=NAVY)
    # tail fin
    draw.polygon([(cx - 44, cy - 26), (cx - 52, cy - 40),
                  (cx - 34, cy - 22)], fill=NAVY)
    # ejection puffs trailing the jet
    for ox, oy, r in ((-52, -14, 5), (-60, -6, 4)):
        draw.ellipse([cx + ox - r, cy + oy - r, cx + ox + r,
                      cy + oy + r], fill=STEEL_LIGHT)
    # waves
    for wy in (cy + 26, cy + 38):
        draw.arc([cx - 48, wy - 8, cx - 8, wy + 8], start=0, end=180,
                 fill=STEEL, width=3)
        draw.arc([cx + 4, wy - 8, cx + 44, wy + 8], start=0, end=180,
                 fill=STEEL, width=3)
    # drone boat: small hull with a mast, riding the waves
    bx, by = cx + 6, cy + 30
    draw.polygon([(bx - 20, by), (bx + 20, by), (bx + 12, by + 10),
                  (bx - 12, by + 10)], fill=RED)
    draw.line([bx, by, bx, by - 16], fill=NAVY, width=3)
    draw.ellipse([bx - 3, by - 20, bx + 3, by - 14], fill=NAVY)


def panel(draw, x, y, w, h, tag, tag_color, headline, body, icon):
    draw.rectangle([x, y, x + w, y + h], fill=CREAM, outline=BORDER,
                   width=2)
    draw.rectangle([x, y, x + w, y + 7], fill=tag_color)
    f_tag = font(SANS_B, 15)
    draw.text((x + 16, y + 18), tag, font=f_tag, fill=tag_color)
    # icon zone
    icon(draw, x + w // 2, y + 100, 84)
    # headline, up to 2 lines
    f_head = font(SERIF_B, 22)
    lines = wrap(draw, headline, f_head, w - 32)
    hy = y + 150
    for line in lines[:2]:
        draw.text((x + 16, hy), line, font=f_head, fill=INK)
        hy += 28
    # body, up to 4 lines
    f_body = font(SANS, 15)
    blines = wrap(draw, body, f_body, w - 32)
    by = hy + 8
    for line in blines[:4]:
        draw.text((x + 16, by), line, font=f_body, fill=(38, 38, 38))
        by += 19


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    y = 26
    y = centered(d, y, "THE WORLD IN ONE DAY", font(SERIF_B, 58), INK)
    d.line([MARGIN, 96, W - MARGIN, 96], fill=INK, width=2)
    y = centered(d, 106, "SUNDAY  \u00b7  6 DECEMBER 2026",
                 font(SANS_B, 24), RED)
    d.line([MARGIN, 142, W - MARGIN, 142], fill=INK, width=2)

    # ---- lead kicker + headline + deck ----
    y = centered(d, 156, "FORT HOOD, TEXAS  \u00b7  THE EXECUTION",
                 font(SANS_B, 16), RED)
    y = centered(d, 180, "EXECUTED BY FIRING SQUAD",
                 font(SERIF_B, 46), INK)
    deck = ("Nidal Hasan dies at 1:17 p.m. CT on Saturday \u2014 the "
            "first US military")
    deck2 = ("execution since 1961, the first by firing squad "
             "since 1945.")
    centered(d, 238, deck, font(SANS, 19), (38, 38, 38))
    centered(d, 262, deck2, font(SANS, 19), (38, 38, 38))

    # ---- lead illustration panel ----
    px0, py0, px1, py1 = MARGIN, 296, W - MARGIN, 540
    d.rounded_rectangle([px0, py0, px1, py1], radius=10, fill=NAVY)
    draw_columns(d, px0 + 48, py1 - 56, scale=0.9)
    draw_scales(d, px0 + 476, (py0 + py1) // 2 - 4)
    draw_clock(d, px0 + 780, (py0 + py1) // 2 - 10)
    # clock label, clear of the clock face
    clf = font(SANS_B, 16)
    clabel = "1:17 P.M. CT"
    cw = d.textlength(clabel, font=clf)
    d.text((px0 + 780 - cw / 2, py1 - 52), clabel, font=clf,
           fill=STEEL_LIGHT)
    # tag, bottom-left inside the panel (clear of the columns)
    tag = "EXECUTED SATURDAY \u00b7 1:17 P.M. CT"
    tf = font(SANS_B, 14)
    tw = d.textlength(tag, font=tf)
    d.rounded_rectangle([px0 + 18, py1 - 46, px0 + 34 + tw, py1 - 16],
                        radius=6, fill=RED)
    d.text((px0 + 26, py1 - 40), tag, font=tf, fill=(255, 255, 255))
    # caption under the panel
    cap = ("Hasan, 56, killed 13 and wounded 32 in the 2009 attack "
           "on the base.")
    cap2 = ("The Supreme Court refused his last appeal less than an "
           "hour before.")
    centered(d, 552, cap, font(SERIF, 16), GREY)
    centered(d, 574, cap2, font(SERIF, 16), GREY)

    # ---- three story panels ----
    py = 600
    ph = 292
    pw = 304
    gap = 16
    panel(d, MARGIN, py, pw, ph, "PAKISTAN", RED,
          "MINE ATTACK KILLS 8",
          "BLF gunmen storm Barrick\u2019s Reko Diq mine, taking "
          "about 30 hostage. 8 dead \u2014 1 Australian, 2 South "
          "Africans; all 7 gunmen killed.",
          draw_mine)
    panel(d, MARGIN + pw + gap, py, pw, ph, "CHINA", NAVY,
          "TUNNEL FIRE KILLS 26",
          "A truck tyre catches fire in Fujian\u2019s Jikeng "
          "Tunnel late Friday; smoke traps a bus behind it. "
          "22 die at the scene, 4 later in hospital.",
          draw_tunnel_fire)
    panel(d, MARGIN + 2 * (pw + gap), py, pw, ph, "HORMUZ", GOLD_DARK,
          "F-16 DOWN NEAR HORMUZ",
          "Pilot ejects and is rescued by an unmanned drone "
          "boat, in good shape. Cause under investigation: US "
          "officials suspect a missile.",
          draw_jet_rescue)

    # ---- ticker ----
    ty0, ty1 = 902, 954
    d.rounded_rectangle([MARGIN, ty0, W - MARGIN, ty1], radius=8, fill=RED)
    t1 = ("ALSO TODAY  \u00b7  Trump names Mike Waltz press secretary, "
          "starting 1 Jan")
    t2 = ("Chess: Game 10 today, Sindarov leads Gukesh 5\u20133.5  "
          "\u00b7  Saudi coalition strikes Houthis")
    centered(d, ty0 + 7, t1, font(SANS_B, 15), (255, 255, 255))
    centered(d, ty0 + 29, t2, font(SANS, 15), (255, 255, 255))

    # ---- footer ----
    centered(d, 966,
             "Sources: CNN \u00b7 Reuters \u00b7 AP \u00b7 WSJ \u00b7 USA "
             "Today \u00b7 CCTV \u00b7 CBS",
             font(SANS, 13), GREY)
    centered(d, 986,
             "All stories first reported on, or happening on, "
             "Sunday 6 December 2026.",
             font(SANS, 12), GREY)

    img.save(out_path, format="PNG")
    print(f"wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
