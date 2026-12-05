#!/usr/bin/env python3
"""Draw a one-page world-news infographic for Saturday 5 December 2026.

Produces entry.png (1024x1024) in the same directory as this script.
Fully deterministic: fixed fonts, fixed geometry, no randomness,
no clock, no network.
"""

import os

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")

PAPER = (250, 248, 243)      # warm off-white page
INK = (24, 30, 44)           # near-black headline ink
NAVY = (18, 38, 74)          # masthead / footer band
ACCENT = (176, 32, 32)       # red rule + number badge
MUTED = (92, 96, 110)        # secondary text
CARD = (255, 255, 255)       # story card face
CARD_LINE = (210, 208, 198)  # card border
TAG_BG = (18, 38, 74)        # tag chip background
TAG_FG = (255, 255, 255)
FOOTER_FG = (225, 228, 236)

MARGIN = 44
GUTTER = 24

STORIES = [
    (
        "RUSSIA",
        "Blast at Sarov nuclear centre kills five",
        "An explosion at Russia's secretive Sarov nuclear research "
        "centre leaves five dead. Officials say there is no radiation risk.",
    ),
    (
        "UKRAINE",
        "Kyiv strikes kill 25; German embassy hit",
        "Russian strikes on Kyiv kill 25 people and damage Germany's "
        "embassy. Berlin summons Russia's ambassador in protest.",
    ),
    (
        "RUSSIA \u00b7 USA",
        "Putin skips G20 as Trump seeks Ukraine deal",
        "Vladimir Putin stays away from the G20 summit, where Donald Trump "
        "had hoped to broker a Ukraine peace deal.",
    ),
    (
        "USA",
        "Ex-Trump adviser Bolton jailed for six months",
        "John Bolton, former national security adviser, is jailed for six "
        "months for mishandling classified material.",
    ),
    (
        "MARKETS",
        "US jobs fall; Nvidia tumbles on AI worries",
        "US jobs unexpectedly fall by 6,000 in November ahead of the Fed "
        "decision. Nvidia shares slide and markets fall on AI worries.",
    ),
    (
        "ASIA",
        "Kim Jong Un returns home after China visit",
        "North Korea's Kim Jong Un returns home after a state visit to "
        "China, his first in years.",
    ),
]

FOOTER_ITEM = "ALSO: Christine Lagarde chosen as new World Economic Forum chair"


def load(size, bold=False, serif=False):
    path = SERIF_BOLD if serif else (SANS_BOLD if bold else SANS)
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_story(draw, box, index, tag, headline, summary):
    """Draw one numbered story card inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=CARD, outline=CARD_LINE, width=2)

    pad = 20
    inner_w = x1 - x0 - 2 * pad
    cx = x0 + pad
    cy = y0 + pad

    # Number badge (circle) + tag chip on the same row.
    badge_r = 17
    badge_cx = cx + badge_r
    badge_cy = cy + badge_r
    draw.ellipse(
        (badge_cx - badge_r, badge_cy - badge_r,
         badge_cx + badge_r, badge_cy + badge_r),
        fill=ACCENT,
    )
    num_font = load(20, bold=True)
    num = str(index + 1)
    nw = draw.textlength(num, font=num_font)
    draw.text((badge_cx - nw / 2, badge_cy - 13), num,
              font=num_font, fill=(255, 255, 255))

    tag_font = load(15, bold=True)
    tag_text = " " + tag + " "
    tw = draw.textlength(tag_text, font=tag_font)
    tag_x = cx + 2 * badge_r + 12
    tag_y = cy + 2
    draw.rounded_rectangle(
        (tag_x, tag_y, tag_x + tw + 10, tag_y + 26),
        radius=5, fill=TAG_BG,
    )
    draw.text((tag_x + 5, tag_y + 4), tag_text, font=tag_font, fill=TAG_FG)

    cy += 2 * badge_r + 16

    # Headline, wrapped to at most three lines.
    head_font = load(25, bold=True)
    head_lines = wrap(draw, headline, head_font, inner_w)[:3]
    for line in head_lines:
        draw.text((cx, cy), line, font=head_font, fill=INK)
        cy += 31

    cy += 8

    # Summary, wrapped to at most three lines.
    body_font = load(18)
    body_lines = wrap(draw, summary, body_font, inner_w)[:3]
    for line in body_lines:
        draw.text((cx, cy), line, font=body_font, fill=MUTED)
        cy += 25


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    band_h = 148
    draw.rectangle((0, 0, CANVAS_W, band_h), fill=NAVY)
    draw.rectangle((0, band_h - 6, CANVAS_W, band_h), fill=ACCENT)

    title_font = load(46, serif=True)
    title = "WORLD NEWS"
    tw = draw.textlength(title, font=title_font)
    draw.text(((CANVAS_W - tw) / 2, 22), title, font=title_font, fill=(255, 255, 255))

    sub_font = load(21, bold=True)
    sub = "SATURDAY, 5 DECEMBER 2026"
    sw = draw.textlength(sub, font=sub_font)
    draw.text(((CANVAS_W - sw) / 2, 88), sub, font=sub_font, fill=(255, 214, 130))

    # ---- Story grid: 2 columns x 3 rows ---------------------------------
    grid_top = band_h + 28
    grid_bottom = CANVAS_H - 118
    col_w = (CANVAS_W - 2 * MARGIN - GUTTER) // 2
    row_h = (grid_bottom - grid_top - 2 * GUTTER) // 3

    for i, (tag, headline, summary) in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x0 = MARGIN + col * (col_w + GUTTER)
        y0 = grid_top + row * (row_h + GUTTER)
        draw_story(draw, (x0, y0, x0 + col_w, y0 + row_h), i, tag, headline, summary)

    # ---- Footer ---------------------------------------------------------
    foot_top = grid_bottom + 22
    draw.rectangle((0, foot_top, CANVAS_W, CANVAS_H), fill=NAVY)

    foot_font = load(19, bold=True)
    lines = wrap(draw, FOOTER_ITEM, foot_font, CANVAS_W - 2 * MARGIN)
    fy = foot_top + 16
    for line in lines:
        draw.text((MARGIN, fy), line, font=foot_font, fill=FOOTER_FG)
        fy += 26

    date_font = load(15)
    date_line = "Compiled 5 December 2026  \u00b7  One image, the day's world news"
    dw = draw.textlength(date_line, font=date_font)
    draw.text(((CANVAS_W - dw) / 2, CANVAS_H - 30), date_line,
              font=date_font, fill=(170, 178, 196))

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out_path, format="PNG", optimize=True)
    print("Wrote %s (%dx%d)" % (out_path, CANVAS_W, CANVAS_H))


if __name__ == "__main__":
    main()
