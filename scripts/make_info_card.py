#!/usr/bin/env python3
"""Hand-author a neofetch-style info card SVG that prints line by line.

Each row fades and slides in on a short stagger so the panel looks like it's
printing next to the portrait. Set STATIC=1 to emit a frozen frame (handy for
local previews).

Usage:
  python scripts/make_info_card.py [info-card.svg]
"""
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from scripts.config import INFO_ROWS, INFO_TITLE
except Exception:  # noqa: BLE001
    from config import INFO_ROWS, INFO_TITLE

BG = "#0d1117"
BORDER = "#30363d"
KEY = "#58a6ff"
VAL = "#c9d1d9"
DIM = "#8b949e"
STATIC = os.environ.get("STATIC") == "1"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "info-card.svg"
    fs = 14
    lh = 28
    pad = 20
    W = 490
    rows = INFO_ROWS
    key_w = max((len(k) for k, _ in rows), default=4)
    val_x = pad + int((key_w + 2) * fs * 0.6)

    top = pad + 34
    H = top + len(rows) * lh + pad

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Menlo,Consolas,monospace" '
        f'font-size="{fs}">'
    ]
    p.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" '
        f'fill="{BG}" stroke="{BORDER}"/>'
    )
    # title bar
    p.append(f'<circle cx="{pad}" cy="20" r="6" fill="#ff5f56"/>')
    p.append(f'<circle cx="{pad + 18}" cy="20" r="6" fill="#ffbd2e"/>')
    p.append(f'<circle cx="{pad + 36}" cy="20" r="6" fill="#27c93f"/>')
    p.append(
        f'<text x="{W // 2}" y="25" fill="{DIM}" text-anchor="middle" '
        f'font-size="12">{escape(INFO_TITLE)}</text>'
    )
    p.append(f'<line x1="0" y1="40" x2="{W}" y2="40" stroke="{BORDER}"/>')

    for i, (k, v) in enumerate(rows):
        y = top + i * lh + fs
        begin = f"{0.2 + i * 0.15:.2f}s"
        opacity = "1" if STATIC else "0"
        tx = "0" if STATIC else "-8"
        anim = ""
        if not STATIC:
            anim = (
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{begin}" dur="0.4s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'from="-8 0" to="0 0" begin="{begin}" dur="0.4s" '
                f'fill="freeze"/>'
            )
        p.append(
            f'<g opacity="{opacity}" transform="translate({tx} 0)">{anim}'
            f'<text x="{pad}" y="{y}" fill="{KEY}" xml:space="preserve">'
            f'{escape(k.ljust(key_w))}</text>'
            f'<text x="{val_x}" y="{y}" fill="{VAL}">{escape(v)}</text>'
            f'</g>'
        )
    p.append("</svg>")
    with open(out, "w") as f:
        f.write("\n".join(p))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
