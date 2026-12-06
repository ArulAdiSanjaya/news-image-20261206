#!/usr/bin/env python3
"""Draw a one-page newspaper front page for Sunday 6 December 2026.

Data-driven: every story is a dict in STORIES, and one shared routine
lays out each panel. Icons are tiny vector sketches drawn with Pillow
primitives, one function per story. Output is a deterministic 1024x1024
PNG at entry.png, next to this file.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

CANVAS = (1024, 1024)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette ---------------------------------------------------------------
INK = (18, 18, 18)
PAPER = (252, 250, 244)
RULE = (120, 110, 96)
FAINT = (90, 86, 76)
RED = (158, 28, 22)
BLUE = (28, 62, 120)
GOLD = (176, 124, 22)
TEAL = (18, 96, 88)
SLATE = (52, 66, 84)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts",
]


def pick_font(bold=False, size=20):
    names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"] if bold else [
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except OSError:
                    pass
    return ImageFont.load_default(size=size)


def fit_lines(draw, text, font, width, max_lines=None):
    """Wrap text to pixel width; trim with an ellipsis if it overflows."""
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
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while lines and draw.textlength(last + " ...", font=font) > width:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + " ..."
    return lines


# --- tiny scene sketches ----------------------------------------------------


def sketch_firing_line(d, x, y, w, h, accent):
    """A row of riflemen silhouettes against a pale sky."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(206, 196, 172))
    ground = y + h * 0.78
    for i in range(5):
        cx = x + w * (0.12 + 0.19 * i)
        d.ellipse([cx - 7, ground - 46, cx + 7, ground - 32], fill=INK)
        d.polygon([(cx - 9, ground - 32), (cx + 9, ground - 32),
                   (cx + 6, ground), (cx - 6, ground)], fill=INK)
        d.line([cx + 6, ground - 38, cx + 26, ground - 50],
               fill=INK, width=4)
    d.ellipse([x + w * 0.78, ground - 58, x + w * 0.78 + 12,
               ground - 46], fill=accent)
    d.polygon([(x + w * 0.78, ground - 46), (x + w * 0.78 + 12, ground - 46),
               (x + w * 0.78 + 9, ground), (x + w * 0.78 + 3, ground)],
              fill=accent)


def sketch_mine_gate(d, x, y, w, h, accent):
    """A desert mountain with a fenced mine gate in front."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 226, 198))
    d.polygon([(x, y + h), (x + w * 0.35, y + h * 0.18),
               (x + w * 0.62, y + h), ], fill=(196, 158, 104))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + h * 0.08),
               (x + w, y + h)], fill=(172, 134, 84))
    d.rectangle([x + w * 0.30, y + h * 0.55, x + w * 0.70, y + h],
                fill=(120, 96, 66))
    d.rectangle([x + w * 0.42, y + h * 0.66, x + w * 0.58, y + h],
                fill=accent)
    for i in range(4):
        bx = x + w * (0.34 + 0.09 * i)
        d.line([bx, y + h * 0.55, bx, y + h], fill=(60, 48, 32), width=2)
    d.ellipse([x + w * 0.82, y + h * 0.10, x + w * 0.94, y + h * 0.22],
              fill=(250, 214, 130))


def sketch_tunnel_smoke(d, x, y, w, h, accent):
    """A tunnel mouth with smoke curling out."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 228, 232))
    d.polygon([(x, y + h), (x + w * 0.5, y + h * 0.12),
               (x + w, y + h)], fill=(168, 176, 186))
    d.pieslice([x + w * 0.28, y + h * 0.30, x + w * 0.72, y + h * 1.05],
               180, 360, fill=(30, 30, 34))
    d.ellipse([x + w * 0.42, y + h * 0.22, x + w * 0.58, y + h * 0.34],
              fill=(200, 200, 204))
    d.ellipse([x + w * 0.50, y + h * 0.10, x + w * 0.66, y + h * 0.24],
              fill=(216, 216, 220))
    d.ellipse([x + w * 0.58, y + h * 0.02, x + w * 0.74, y + h * 0.14],
              fill=(232, 232, 236))
    d.rectangle([x + w * 0.44, y + h * 0.72, x + w * 0.56, y + h * 0.86],
              fill=accent)
    d.line([x, y + h * 0.88, x + w, y + h * 0.88], fill=(90, 94, 100),
           width=3)


def sketch_jet_rescue(d, x, y, w, h, accent):
    """A jet over waves, with a small rescue boat below."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 230, 240))
    for i, yy in enumerate((0.62, 0.74, 0.86)):
        d.arc([x - 20 + i * 30, y + h * yy, x + w * 0.5 + i * 30,
               y + h * (yy + 0.22)], 200, 340, fill=(120, 160, 190),
              width=3)
    d.polygon([(x + w * 0.14, y + h * 0.36), (x + w * 0.52, y + h * 0.30),
               (x + w * 0.84, y + h * 0.34), (x + w * 0.52, y + h * 0.40),
               (x + w * 0.14, y + h * 0.40)], fill=SLATE)
    d.polygon([(x + w * 0.50, y + h * 0.30), (x + w * 0.56, y + h * 0.14),
               (x + w * 0.62, y + h * 0.31)], fill=SLATE)
    d.polygon([(x + w * 0.50, y + h * 0.40), (x + w * 0.56, y + h * 0.54),
               (x + w * 0.62, y + h * 0.39)], fill=SLATE)
    d.ellipse([x + w * 0.60, y + h * 0.28, x + w * 0.68, y + h * 0.34],
              fill=(200, 220, 235))
    bx, by = x + w * 0.62, y + h * 0.74
    d.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 14),
               (bx + 8, by + 14)], fill=accent)
    d.rectangle([bx + 12, by - 12, bx + 30, by], fill=accent)


ICONS = {
    "firing_line": sketch_firing_line,
    "mine_gate": sketch_mine_gate,
    "tunnel_smoke": sketch_tunnel_smoke,
    "jet_rescue": sketch_jet_rescue,
}

# --- story data ------------------------------------------------------------

STORIES = [
    {
        "kicker": "TEXAS  •  LEAD",
        "headline": "Firing squad ends 65-year wait",
        "body": ("Former Army Maj. Nidal Hasan was executed by a 14-member "
                 "firing squad at Fort Hood on Saturday, pronounced dead "
                 "at 1:17 p.m. CT — the first US military execution since "
                 "1961. Hasan killed 13 in the 2009 attack on the base."),
        "icon": "firing_line",
        "accent": RED,
    },
    {
        "kicker": "PAKISTAN",
        "headline": "Mine attack kills 8, hostages freed",
        "body": ("Gunmen rammed an explosives-packed vehicle into Barrick's "
                 "Reko Diq copper-gold mine, taking about 30 workers "
                 "hostage. Eight were killed; all seven gunmen died and "
                 "14 were wounded."),
        "icon": "mine_gate",
        "accent": GOLD,
    },
    {
        "kicker": "CHINA",
        "headline": "Tunnel fire kills 26 in Fujian",
        "body": ("A truck tyre caught fire in the Jikeng Tunnel late "
                 "Friday, igniting plastic goods; thick smoke trapped a "
                 "bus carrying about 40 people behind it. The driver was "
                 "detained."),
        "icon": "tunnel_smoke",
        "accent": SLATE,
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "F-16 down; pilot saved at sea",
        "body": ("A US Air Force F-16 went down near the Strait of Hormuz "
                 "on Friday. The pilot ejected off Oman and was rescued "
                 "by an unmanned Saronic Corsair drone boat, in good "
                 "condition. The cause is under investigation."),
        "icon": "jet_rescue",
        "accent": TEAL,
    },
]

TICKER = [
    "Trump names UN envoy Mike Waltz as next White House press secretary from 1 Jan 2027",
    "Chess: World Championship Game 10 today in Geneva — Sindarov leads Gukesh 5.5–3.5",
    "Saudi-led coalition strikes the Houthis after threats against Riyadh",
    "UK spy chief: over 600,000 Russian troops killed in Ukraine",
]

SOURCES = ("Sources: CNN, AP, Reuters, USA Today, WSJ, CBS, Xinhua, AFP, "
           "Chess.com, FIDE  •  Events of 4–6 Dec 2026, as reported")


# --- layout ----------------------------------------------------------------

def draw_panel(d, box, story, fonts):
    """One story panel: kicker rule, headline, body, icon sketch."""
    x0, y0, x1, y1 = box
    pad = 14
    d.rectangle([x0, y0, x1, y1], outline=RULE, width=2)
    d.rectangle([x0, y0, x1, y0 + 4], fill=story["accent"])
    cy = y0 + 16
    d.text((x0 + pad, cy), story["kicker"], font=fonts["kicker"],
           fill=story["accent"])
    cy += 26
    head_lines = fit_lines(d, story["headline"], fonts["head"],
                           x1 - x0 - 2 * pad, max_lines=2)
    for ln in head_lines:
        d.text((x0 + pad, cy), ln, font=fonts["head"], fill=INK)
        cy += 30
    cy += 4
    body_lines = fit_lines(d, story["body"], fonts["body"],
                           x1 - x0 - 2 * pad, max_lines=7)
    for ln in body_lines:
        d.text((x0 + pad, cy), ln, font=fonts["body"], fill=INK)
        cy += 20
    icon_h = y1 - cy - 10
    if icon_h > 40:
        ICONS[story["icon"]](d, x0 + pad, cy, x1 - x0 - 2 * pad,
                             icon_h, story["accent"])


def main():
    img = Image.new("RGB", CANVAS, PAPER)
    d = ImageDraw.Draw(img)
    fonts = {
        "mast": pick_font(bold=True, size=64),
        "date": pick_font(bold=True, size=22),
        "kicker": pick_font(bold=True, size=17),
        "head": pick_font(bold=True, size=26),
        "lead_head": pick_font(bold=True, size=34),
        "body": pick_font(bold=False, size=16),
        "lead_body": pick_font(bold=False, size=19),
        "tick": pick_font(bold=False, size=17),
        "foot": pick_font(bold=False, size=15),
    }
    W, H = CANVAS
    mx = 28

    # masthead
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=fonts["mast"])
    d.text(((W - tw) / 2, 18), title, font=fonts["mast"], fill=INK)
    d.line([mx, 100, W - mx, 100], fill=INK, width=3)
    d.line([mx, 106, W - mx, 106], fill=INK, width=1)
    dateline = "Sunday 6 December 2026  •  The day's news in one picture"
    dw = d.textlength(dateline, font=fonts["date"])
    d.text(((W - dw) / 2, 116), dateline, font=fonts["date"], fill=RED)

    # lead story: wide panel with a big sketch on the right
    lead = STORIES[0]
    lx0, ly0, lx1, ly1 = mx, 152, W - mx, 452
    d.rectangle([lx0, ly0, lx1, ly1], outline=RULE, width=2)
    d.rectangle([lx0, ly0, lx1, ly0 + 5], fill=lead["accent"])
    tx = lx0 + 18
    d.text((tx, ly0 + 18), lead["kicker"], font=fonts["kicker"],
           fill=lead["accent"])
    hy = ly0 + 48
    for ln in fit_lines(d, lead["headline"], fonts["lead_head"], 560,
                        max_lines=2):
        d.text((tx, hy), ln, font=fonts["lead_head"], fill=INK)
        hy += 42
    by = hy + 10
    for ln in fit_lines(d, lead["body"], fonts["lead_body"], 560,
                        max_lines=7):
        d.text((tx, by), ln, font=fonts["lead_body"], fill=INK)
        by += 27
    ICONS[lead["icon"]](d, lx0 + 600, ly0 + 48, lx1 - lx0 - 618,
                        ly1 - ly0 - 66, lead["accent"])

    # three story columns
    gap = 16
    col_w = (W - 2 * mx - 2 * gap) // 3
    top, bot = 468, 796
    for i, story in enumerate(STORIES[1:]):
        x0 = mx + i * (col_w + gap)
        draw_panel(d, (x0, top, x0 + col_w, bot), story, fonts)

    # also-today ticker
    ty0, ty1 = 812, 934
    d.rectangle([mx, ty0, W - mx, ty1], outline=RULE, width=2)
    d.rectangle([mx, ty0, mx + 150, ty1], fill=INK)
    d.text((mx + 16, ty0 + 12), "ALSO TODAY", font=fonts["kicker"],
           fill=PAPER)
    d.text((mx + 16, ty0 + 40), "4–5 Dec", font=fonts["tick"],
           fill=(200, 196, 186))
    tx = mx + 168
    ty = ty0 + 12
    for item in TICKER:
        for ln in fit_lines(d, "•  " + item, fonts["tick"],
                            W - mx - tx - 14, max_lines=1):
            d.text((tx, ty), ln, font=fonts["tick"], fill=INK)
            ty += 26

    # sources footer
    fy = 952
    d.line([mx, fy, W - mx, fy], fill=RULE, width=1)
    fw = d.textlength(SOURCES, font=fonts["foot"])
    d.text(((W - fw) / 2, fy + 10), SOURCES, font=fonts["foot"],
           fill=FAINT)
    d.text((mx, fy + 34), "Drawn from wire reports — no photograph, "
           "no claim beyond what was reported.",
           font=fonts["foot"], fill=FAINT)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
