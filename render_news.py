#!/usr/bin/env python3
"""Render the 27 November 2026 world-news front page (1024x1024 PNG).

Draws a newspaper-style infographic from the six verified top stories of
Friday 27 November 2026, plus a markets footer. Pure PIL, deterministic.
Run:  python3 render_news.py  -> writes entry.png next to this script.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (20, 20, 20)
NAVY = (20, 38, 74)
GOLD = (198, 160, 74)
RED = (179, 38, 30)
CARD = (255, 255, 255)
BORDER = (216, 210, 196)
MUTED = (90, 86, 76)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_I = os.path.join(FONT_DIR, "DejaVuSerif.ttf")  # no italic file on box; regular serif
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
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


STORIES = [
    ("EUROPE", "EU summit ends in deadlock",
     "Leaders fail to agree a \u20ac45bn Ukraine loan and the 2028\u201334 budget "
     "after 12+ hours of talks in Brussels.",
     (31, 78, 121)),
    ("MIDDLE EAST", "Drone strike kills 2 Italians in Kuwait",
     "An attack on a Kuwaiti military site is blamed on Iran; Tehran denies "
     "it and offers a joint investigation.",
     (140, 43, 43)),
    ("MIDDLE EAST", "Houthis hit Aramco refinery",
     "A strike on Saudi Aramco's Jazan plant kills one worker; two missiles "
     "over Riyadh are intercepted.",
     (183, 121, 31)),
    ("UKRAINE", "Russia fires 155 drones overnight",
     "Air defences down 110; strikes hit 27 sites and kill one person in "
     "Zaporizhzhia. NATO jets scramble over Estonia.",
     (46, 107, 52)),
    ("UNITED STATES", "Storms black out 800,000 homes",
     "Thanksgiving storms hit both US coasts, leaving hundreds of thousands "
     "without power at the peak.",
     (91, 45, 142)),
    ("HEALTH", "Congo Ebola passes 12,000 cases",
     "The outbreak reaches 12,021 infections and 5,904 deaths \u2014 the "
     "second-largest Ebola outbreak ever recorded.",
     (15, 118, 110)),
]


def draw_panel(draw, x, y, w, h, idx, kicker, headline, summary, color):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD, outline=BORDER, width=2)
    draw.rounded_rectangle([x, y, x + w, y + 9], radius=4, fill=color)
    draw.rectangle([x, y + 5, x + w, y + 9], fill=color)
    # number badge
    cx, cy, r = x + 34, y + 40, 21
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    num = font(SANS_B, 24)
    tw = draw.textlength(str(idx), font=num)
    draw.text((cx - tw / 2, cy - 13), str(idx), font=num, fill=(255, 255, 255))
    # kicker
    kf = font(SANS_B, 19)
    draw.text((x + 66, y + 26), kicker, font=kf, fill=color)
    # headline (serif bold, up to 2 lines)
    hf = font(SERIF_B, 27)
    lines = wrap(draw, headline, hf, w - 36)
    ty = y + 66
    for ln in lines[:2]:
        draw.text((x + 18, ty), ln, font=hf, fill=INK)
        ty += 33
    # summary
    sf = font(SANS, 20)
    lines = wrap(draw, summary, sf, w - 36)
    ty += 6
    for ln in lines[:3]:
        draw.text((x + 18, ty), ln, font=sf, fill=(52, 50, 44))
        ty += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    d.rectangle([0, 0, W, 148], fill=NAVY)
    # small globe glyph, left of title
    gx, gy, gr = 78, 74, 34
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=GOLD, width=3)
    d.ellipse([gx - 12, gy - gr, gx + 12, gy + gr], outline=GOLD, width=2)
    d.line([gx - gr, gy, gx + gr, gy], fill=GOLD, width=2)
    d.arc([gx - gr, gy - 16, gx + gr, gy + 16], 200, 340, fill=GOLD, width=2)
    d.arc([gx - gr, gy - 16, gx + gr, gy + 16], 20, 160, fill=GOLD, width=2)

    tf = font(SERIF_B, 58)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2 + 20, 24), title, font=tf, fill=(255, 255, 255))
    df = font(SANS_B, 30)
    date = "FRIDAY  \u00b7  27 NOVEMBER 2026"
    tw = d.textlength(date, font=df)
    d.text(((W - tw) / 2 + 20, 96), date, font=df, fill=GOLD)

    d.rectangle([0, 148, W, 154], fill=GOLD)
    sub = font(SERIF_I, 25)
    s = "Six stories that defined the day \u2014 from Brussels to Kuwait, Gaza to the Congo."
    tw = d.textlength(s, font=sub)
    d.text(((W - tw) / 2, 168), s, font=sub, fill=MUTED)

    # --- story grid: 2 cols x 3 rows ---
    mx, gx2 = 28, 20
    pw = (W - 2 * mx - gx2) // 2
    ph, gy2 = 228, 18
    y0 = 210
    for i, (kicker, head, summ, color) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = mx + col * (pw + gx2)
        y = y0 + row * (ph + gy2)
        draw_panel(d, x, y, pw, ph, i + 1, kicker, head, summ, color)

    # --- footer: markets + also in the news ---
    fy = 940
    d.rectangle([0, fy, W, H], fill=NAVY)
    d.rectangle([0, fy, W, fy + 4], fill=GOLD)
    f1 = font(SANS_B, 23)
    line1 = "MARKETS \u2014 Brent crude $97.71 \u25b2  \u00b7  Shanghai +3.7%  \u00b7  Gold $3,565"
    tw = d.textlength(line1, font=f1)
    d.text(((W - tw) / 2, fy + 14), line1, font=f1, fill=(255, 255, 255))
    f2 = font(SANS, 21)
    line2 = "Also: New Zealand hung parliament  \u00b7  Karachi toll rises to 7  \u00b7  Gaza strikes kill 10"
    tw = d.textlength(line2, font=f2)
    d.text(((W - tw) / 2, fy + 50), line2, font=f2, fill=(214, 210, 198))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes,", img.size)


if __name__ == "__main__":
    main()
