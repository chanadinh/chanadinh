"""Rebuild the pixel-art profile banner using Python's standard library.

    python3 scripts/build_assets.py

Everything is drawn on a grid of CELL-sized squares. Edit the glyphs, the
sprite or the layout at the bottom, then run the script again.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "banner.svg"
CELL = 4
COLS, ROWS = 240, 68

YELLOW, ORANGE, INK = "#FBD433", "#ED7818", "#201A15"
CREAM, WHITE, RED = "#FFF1B0", "#FFFFFF", "#F04A32"

FONT = {
    "A": ["01110", "11011", "11011", "11111", "11011", "11011", "11011"],
    "C": ["01111", "11000", "11000", "11000", "11000", "11000", "01111"],
    "D": ["11110", "11011", "11011", "11011", "11011", "11011", "11110"],
    "E": ["11111", "11000", "11000", "11110", "11000", "11000", "11111"],
    "H": ["11011", "11011", "11011", "11111", "11011", "11011", "11011"],
    "I": ["1111", "0110", "0110", "0110", "0110", "0110", "1111"],
    "L": ["11000", "11000", "11000", "11000", "11000", "11000", "11111"],
    "N": ["110011", "111011", "111111", "111111", "110111", "110011", "110011"],
    "O": ["01110", "11011", "11011", "11011", "11011", "11011", "01110"],
    "X": ["11011", "11011", "01110", "00100", "01110", "11011", "11011"],
    " ": ["00"] * 7,
}
GRAVE = ["01100", "00110"]  # sits above the A in CHÀO

# K outline, Y gold, O shade, C highlight, W eye glint, R cheek
NUGGET = [
    "......KKKKKKKK......",
    "....KKCCCCYYYYKK....",
    "...KCCCCYYYYYYYYK...",
    "..KCCCYYYYYYYYYYOK..",
    "..KCCYYYYYYYYYYYOK..",
    ".KCCYYYYYYYYYYYYYOK.",
    ".KCYYYWKYYYYYWKYYOK.",
    ".KCYYYKKYYYYYKKYYOK.",
    "KKYYYYKKYYYYYKKYYOKK",
    "KYYRRYYYYKKYYYYRROOK",
    "KKYRRYYYYKKYYYYRROKK",
    ".KYYYYYYYYYYYYYYOOK.",
    ".KYYYYYYYYYYYYYOOOK.",
    "..KOYYYYYYYYYOOOOK..",
    "...KKOOOOOOOOOOKK...",
    ".....KKKK..KKKK.....",
]
SPRITE_COLORS = {"K": INK, "Y": "#F7C325", "O": ORANGE, "C": CREAM, "W": WHITE, "R": RED}


def rect(x, y, w, h, color):
    return (f'<rect x="{x * CELL:g}" y="{y * CELL:g}" width="{w * CELL:g}" '
            f'height="{h * CELL:g}" fill="{color}"/>')


def bitmap(rows, x, y, scale, color_of):
    """Draw rows of characters, merging runs of one color into one rect."""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            end = c
            while end < len(row) and row[end] == row[c]:
                end += 1
            color = color_of(row[c])
            if color:
                out.append(rect(x + c * scale, y + r * scale, (end - c) * scale, scale, color))
            c = end
    return "".join(out)


def width(word, scale):
    return sum(len(FONT[ch.replace("À", "A")][0]) + 1 for ch in word) * scale - scale


def write(word, x, y, scale, color):
    pick = lambda bit: color if bit == "1" else None
    out = ""
    for ch in word:
        if ch == "À":
            out += bitmap(GRAVE, x, y - 3 * scale, scale, pick)
            ch = "A"
        out += bitmap(FONT[ch], x, y, scale, pick)
        x += (len(FONT[ch][0]) + 1) * scale
    return out


def bubble(x, y, w, h):
    """A stepped-corner speech bubble with its tail at the bottom right."""
    out = rect(x + 2, y, w - 4, h, INK) + rect(x, y + 2, w, h - 4, INK)
    out += rect(x + w - 20, y + h, 8, 2, INK) + rect(x + w - 16, y + h + 2, 4, 2, INK)
    out += rect(x + 2, y + 2, w - 4, h - 4, WHITE)
    return out + rect(x + w - 18, y + h - 2, 4, 2, WHITE)


def ground(y):
    out = rect(0, y, COLS, ROWS - y, INK)
    # Uneven tufts along the top edge, repeated at a period that hides the seam.
    for i, tall in enumerate([1, 0, 2, 0, 0, 1, 0, 3, 1, 0, 0, 2, 0, 1, 0] * 4):
        if tall:
            out += rect(i * 4, y - tall, 2, tall, INK)
    return out


def build():
    floor = 60
    body = rect(0, 0, COLS, ROWS, YELLOW)
    body += write("CHAN", 14, 9, 3, INK) + write("DINH", 14, 34, 3, INK)
    body += ground(floor)

    scale = 2
    nx, ny = 188, floor - len(NUGGET) * scale
    body += bitmap(NUGGET, nx, ny, scale, SPRITE_COLORS.get)
    lids = "".join(rect(nx + c * scale, ny + 6 * scale, 2 * scale, 2 * scale, "#F7C325") for c in (6, 13))
    body += f'<g class="blink">{lids}</g>'

    bx, by, bw, bh = 110, 6, 84, 22
    body += bubble(bx, by, bw, bh)
    for name, word in (("en", "HELLO"), ("vi", "XIN CHÀO")):
        size = 2 if name == "en" else 1.5
        x = bx + (bw - width(word, size)) / 2
        y = by + (bh - 7 * size) / 2 + (1.5 if name == "vi" else 0)
        body += f'<g class="{name}">{write(word, x, y, size, INK)}</g>'

    style = """<style>
.vi,.blink{opacity:0}
@media (prefers-reduced-motion:no-preference){
.en{animation:en 8s step-end infinite}.vi{animation:vi 8s step-end infinite}
.blink{animation:blink 4s step-end infinite}}
@keyframes en{0%{opacity:1}50%{opacity:0}}
@keyframes vi{0%{opacity:0}50%{opacity:1}}
@keyframes blink{0%{opacity:0}94%{opacity:1}98%{opacity:0}}
</style>"""
    w, h = COLS * CELL, ROWS * CELL
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges" role="img"><title>Chan Dinh</title>{style}{body}</svg>\n')


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.name} ({OUT.stat().st_size / 1024:.1f} KB)")
