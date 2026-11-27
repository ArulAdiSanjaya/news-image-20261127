#!/usr/bin/env python3
"""render.py — draw the news-image-20261127 front page with Pillow.

A deterministic newspaper front page (1024x1024) summing up the world's
news of Friday 27 November 2026. No network access, no timestamps, no
randomness: running it twice produces byte-identical PNG output.

Usage: python3 render.py [output-path]   (default: entry.png)
Requires: Pillow, DejaVu fonts (present on this machine).
"""

import sys

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

PAPER = (247, 242, 231)
CARD = (255, 253, 246)
NAVY = (11, 30, 58)
NAVY_LIGHT = (19, 48, 88)
GOLD = (217, 164, 65)
RED = (176, 30, 36)
INK = (24, 24, 24)
GREY = (90, 86, 76)
RULE = (196, 188, 168)
BLUE = (43, 108, 196)
BRIGHT_RED = (198, 60, 52)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading):
    lines = wrap(draw, text, fnt, max_w)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def letterspaced(draw, cx, y, text, fnt, fill, tracking=6):
    """Draw centred text with extra space between letters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 106], fill=NAVY)
    d.text((W // 2, 12), "THE WORLD IN ONE PAGE", font=font(SERIF_BOLD, 58),
           fill=(255, 255, 255), anchor="ma")
    letterspaced(d, W // 2, 76, "FRIDAY 27 NOVEMBER 2026",
                 font(SANS_BOLD, 25), GOLD, tracking=7)
    d.rectangle([0, 106, W, 112], fill=RED)

    # ---- Lead story (left) + illustration (right) -----------------------
    lead_top = 126
    lead_left = 36
    lead_right = 560
    ill_left = 584
    ill_right = 988
    lead_bottom = 398

    d.text((lead_left, lead_top), "POLITICS  \u00b7  WELLINGTON",
           font=font(SANS_BOLD, 20), fill=RED)
    y = lead_top + 32
    y = draw_wrapped(d, lead_left, y,
                     "New Zealand vote ends in a 65\u201365 deadlock",
                     font(SERIF_BOLD, 46), lead_right - lead_left, INK, 52)
    y += 8
    draw_wrapped(d, lead_left, y,
                 "The final count wipes out the coalition's "
                 "majority, leaving a hung parliament \u2014 and "
                 "Opportunity's seven seats holding the balance.",
                 font(SANS, 20), lead_right - lead_left, INK, 26)

    # Illustration panel: the deadlock in numbers.
    d.rectangle([ill_left, lead_top, ill_right, lead_bottom], fill=NAVY)
    d.rectangle([ill_left, lead_top, ill_right, lead_bottom],
                outline=GOLD, width=2)
    d.text(((ill_left + ill_right) // 2, lead_top + 18), "65 \u2013 65",
           font=font(SERIF_BOLD, 96), fill=GOLD, anchor="ma")
    d.text(((ill_left + ill_right) // 2, lead_top + 128),
           "SEATS EACH SIDE IN THE 130-SEAT PARLIAMENT",
           font=font(SANS_BOLD, 13), fill=(255, 255, 255), anchor="ma")
    # Seat bar: coalition 65 (blue) vs opposition 65 (red).
    bar_x0, bar_x1 = ill_left + 28, ill_right - 28
    bar_y0, bar_y1 = lead_top + 168, lead_top + 196
    mid = (bar_x0 + bar_x1) // 2
    d.rectangle([bar_x0, bar_y0, mid - 2, bar_y1], fill=BLUE)
    d.rectangle([mid + 2, bar_y0, bar_x1, bar_y1], fill=BRIGHT_RED)
    d.text(((bar_x0 + mid) // 2, bar_y1 + 8), "COALITION 65",
           font=font(SANS_BOLD, 14), fill=(255, 255, 255), anchor="ma")
    d.text(((mid + bar_x1) // 2, bar_y1 + 8), "OPPOSITION 65",
           font=font(SANS_BOLD, 14), fill=(255, 255, 255), anchor="ma")
    d.text(((ill_left + ill_right) // 2, lead_bottom - 34),
           "OPPORTUNITY'S 7 SEATS HOLD THE BALANCE",
           font=font(SANS_BOLD, 15), fill=GOLD, anchor="ma")

    d.line([36, 412, 988, 412], fill=RULE, width=2)

    # ---- Story panels: 2 columns x 3 rows -------------------------------
    panels = [
        ("CONFLICT  \u00b7  GAZA",
         "Hamas weighs response after 10 killed in Gaza",
         "Israeli strikes killed 10 in Gaza in a third straight night "
         "of attacks despite the ceasefire."),
        ("ECONOMY  \u00b7  NEW YORK",
         "Black Friday shoppers spend warily as prices bite",
         "Shoppers head out for Black Friday as inflation bites; "
         "holiday sales seen past $1 trillion."),
        ("DIPLOMACY  \u00b7  BRUSSELS",
         "EU leaders scrap second day of budget summit",
         "The summit ends a day early with no deal on the "
         "\u20ac1.78tn budget or a \u20ac45bn Ukraine loan."),
        ("SPORT  \u00b7  CHRISTCHURCH",
         "India and New Zealand begin the series decider",
         "The second Test starts at Hagley Oval; India must win "
         "to square the series after the draw."),
        ("SPORT  \u00b7  CHESS",
         "Gukesh and Sindarov draw a marathon Game 3",
         "Nothing separates the two after three games of the World "
         "Chess Championship match."),
        ("ECONOMY  \u00b7  NEW DELHI",
         "India makes GST cancellations automatic",
         "New Delhi says GST registration cancellations will become "
         "automatic from 1 December."),
    ]
    col_w = 468
    col_x = [36, 508]
    row_y = [420, 576, 732]
    row_h = 146
    for i, (kicker, head, body) in enumerate(panels):
        x = col_x[i % 2]
        y = row_y[i // 2]
        d.rectangle([x, y, x + col_w, y + row_h], fill=CARD,
                    outline=RULE, width=1)
        d.rectangle([x, y, x + 6, y + row_h], fill=RED)
        tx = x + 20
        d.text((tx, y + 10), kicker, font=font(SANS_BOLD, 16), fill=RED)
        hy = draw_wrapped(d, tx, y + 32, head, font(SERIF_BOLD, 26),
                          col_w - 36, INK, 30)
        draw_wrapped(d, tx, hy + 4, body, font(SANS, 17),
                     col_w - 36, INK, 22)

    # ---- Also today ticker ----------------------------------------------
    tick_top = 888
    tick_bottom = 972
    d.rectangle([0, tick_top, W, tick_bottom], fill=NAVY)
    d.text((36, tick_top + 6), "ALSO TODAY", font=font(SANS_BOLD, 18),
           fill=GOLD)
    d.line([36, tick_top + 30, 988, tick_top + 30], fill=(70, 90, 120),
           width=1)
    ticker_left = [
        "Barrett to captain the All Blacks for the first time",
        "Black Friday warning: half of deals no cheaper",
        "US markets reopen for a short Black Friday session",
    ]
    ticker_right = [
        "NZ final turnout 77.2%; 26,000 votes disallowed",
        "Labour flips Wairarapa by 81 votes in the final count",
    ]
    ty = tick_top + 34
    for item in ticker_left:
        d.text((48, ty), "\u2022", font=font(SANS_BOLD, 14), fill=GOLD)
        ty = draw_wrapped(d, 66, ty, item, font(SANS, 14),
                          470, (255, 255, 255), 16)
    ty = tick_top + 34
    for item in ticker_right:
        d.text((540, ty), "\u2022", font=font(SANS_BOLD, 14), fill=GOLD)
        ty = draw_wrapped(d, 558, ty, item, font(SANS, 14),
                          430, (255, 255, 255), 16)

    # ---- Footer ----------------------------------------------------------
    d.text((W // 2, 978), "Sources: Reuters  \u00b7  BBC  \u00b7  AP  \u00b7  "
           "Farmers Weekly  \u00b7  India Today",
           font=font(SANS, 14), fill=GREY, anchor="ma")
    d.text((W // 2, 997), "All stories as reported on Friday 27 November 2026",
           font=font(SANS, 14), fill=GREY, anchor="ma")

    img.save(out, format="PNG", optimize=False)
    print(f"wrote {out} ({W}x{H})")


if __name__ == "__main__":
    main()
