#!/usr/bin/env python3
"""Render data/contributions.json as an animated 53x7 contribution heatmap SVG.

Boxes reveal once with a diagonal slide-down (plays on load, then freezes -- no
looping glow). Adds a Less->More legend and a stats footer. Motion is SMIL so
GitHub renders it.

Usage:
  python scripts/render_heatmap_svg.py [contrib-heatmap.svg]
"""
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from scripts.config import HEATMAP_PALETTE
except Exception:  # noqa: BLE001
    from config import HEATMAP_PALETTE

DATA = os.path.join("data", "contributions.json")


def build_svg(days, stats):
    cell, gap, pad = 13, 3, 20
    top = pad + 6
    first = date.fromisoformat(days[0]["date"])
    start_dow = (first.weekday() + 1) % 7  # GitHub weeks start Sunday
    total_slots = start_dow + len(days)
    weeks = (total_slots + 6) // 7
    grid_w = weeks * (cell + gap) - gap
    W = max(860, grid_w + pad * 2)
    grid_bottom = top + 7 * (cell + gap) - gap
    H = grid_bottom + 30 + 34

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Menlo,Consolas,monospace">'
    ]
    for i, d in enumerate(days):
        slot = i + start_dow
        wk, wd = slot // 7, slot % 7
        x = pad + wk * (cell + gap)
        y = top + wd * (cell + gap)
        color = HEATMAP_PALETTE[min(int(d["level"]), len(HEATMAP_PALETTE) - 1)]
        begin = f"{(wk + wd) * 0.012:.3f}s"
        p.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" '
            f'fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin}" '
            f'dur="0.35s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="0 -6" to="0 0" begin="{begin}" dur="0.35s" fill="freeze"/>'
            f'<title>{d["date"]}: {d["count"]}</title></rect>'
        )

    # legend (right-aligned)
    ly = grid_bottom + 10
    swatches = len(HEATMAP_PALETTE)
    lx = W - pad - (swatches * (cell + gap) + 78)
    p.append(
        f'<text x="{lx}" y="{ly + cell - 3}" fill="#8b949e" '
        f'font-size="11">Less</text>'
    )
    for j, c in enumerate(HEATMAP_PALETTE):
        p.append(
            f'<rect x="{lx + 32 + j * (cell + gap)}" y="{ly}" width="{cell}" '
            f'height="{cell}" rx="3" fill="{c}"/>'
        )
    p.append(
        f'<text x="{lx + 32 + swatches * (cell + gap) + 4}" y="{ly + cell - 3}" '
        f'fill="#8b949e" font-size="11">More</text>'
    )

    # footer stats
    fy = ly + 34
    footer = (
        f'{stats["total"]:,} contributions in the last year'
        f'    \u00b7    {stats["current_streak"]}-day current streak'
        f'    \u00b7    {stats["longest_streak"]}-day longest'
    )
    p.append(
        f'<text x="{pad}" y="{fy}" fill="#c9d1d9" font-size="13">{footer}</text>'
    )
    p.append("</svg>")
    return "\n".join(p)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "contrib-heatmap.svg"
    with open(DATA) as f:
        data = json.load(f)
    with open(out, "w") as f:
        f.write(build_svg(data["days"], data["stats"]))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
