#!/usr/bin/env python3
"""Convert a prepped grayscale image into a self-typing monochrome ASCII SVG.

Each row wipes in left-to-right with a small cursor block riding the edge,
staggered top to bottom. The portrait prints once and freezes (no looping).
Motion is pure SMIL inside the SVG, which GitHub renders.

Usage:
  python scripts/make_ascii_svg.py [source-prepped.png] [ascii-portrait.svg]
"""
import os
import sys
from html import escape

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from scripts.config import ASCII_COLS, ASCII_FILL
except Exception:  # noqa: BLE001
    from config import ASCII_COLS, ASCII_FILL

# bright (sparse) -> dark (dense); the leading space clears background to nothing
RAMP = " .`:-=+*cs#%@"


def to_rows(path, cols):
    img = Image.open(path).convert("L")
    w, h = img.size
    # characters are ~2x taller than wide -> squash vertical sampling
    rows = max(1, int(cols * (h / w) * 0.5))
    img = img.resize((cols, rows))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    n = len(RAMP)
    lines = []
    for r in range(rows):
        chars = []
        for c in range(cols):
            # bright -> sparse (index 0), dark -> dense (last)
            idx = int((1.0 - arr[r, c]) * (n - 1) + 0.5)
            chars.append(RAMP[idx])
        lines.append("".join(chars).rstrip())
    return lines


def build_svg(lines):
    fs = 13.0          # font size
    cw = fs * 0.6      # monospace char advance
    lh = fs * 1.02     # line height
    pad = 16.0
    cols = max((len(l) for l in lines), default=1)
    W = int(cols * cw + pad * 2)
    H = int(len(lines) * lh + pad * 2)

    stagger = 0.06
    dur = 0.45

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Menlo,Consolas,monospace" '
        f'font-size="{fs:g}" xml:space="preserve">'
    ]
    defs = ["<defs>"]
    body = []
    for i, line in enumerate(lines):
        if not line:
            continue
        y = pad + i * lh + fs
        row_w = len(line) * cw
        begin = f"{i * stagger:.2f}s"
        defs.append(
            f'<clipPath id="c{i}"><rect x="{pad:.1f}" y="{pad + i * lh:.1f}" '
            f'width="0" height="{lh:.1f}">'
            f'<animate attributeName="width" from="0" to="{row_w:.1f}" '
            f'begin="{begin}" dur="{dur}s" fill="freeze" calcMode="spline" '
            f'keyTimes="0;1" keySplines="0.2 0 0.1 1"/></rect></clipPath>'
        )
        body.append(
            f'<text x="{pad:.1f}" y="{y:.1f}" fill="{ASCII_FILL}" '
            f'clip-path="url(#c{i})">{escape(line)}</text>'
        )
        body.append(
            f'<rect y="{pad + i * lh:.1f}" width="{cw:.1f}" height="{lh:.1f}" '
            f'fill="{ASCII_FILL}" opacity="0">'
            f'<animate attributeName="x" from="{pad:.1f}" to="{pad + row_w:.1f}" '
            f'begin="{begin}" dur="{dur}s" fill="freeze"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" '
            f'keyTimes="0;0.05;0.95;1" begin="{begin}" dur="{dur}s" '
            f'fill="freeze"/></rect>'
        )
    defs.append("</defs>")
    out.extend(defs)
    out.extend(body)
    out.append("</svg>")
    return "\n".join(out)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "source-prepped.png"
    out = sys.argv[2] if len(sys.argv) > 2 else "ascii-portrait.svg"
    lines = to_rows(src, ASCII_COLS)
    with open(out, "w") as f:
        f.write(build_svg(lines))
    print(f"wrote {out} ({len(lines)} rows)")


if __name__ == "__main__":
    main()
