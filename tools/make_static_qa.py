"""Produce non-animated 'final state' copies of the SVGs for visual QA only."""
import re
import os

os.makedirs("tools/qa", exist_ok=True)

# ASCII: drop the clip-path wipe so all rows show; hide the moving cursors.
ascii_svg = open("ascii-portrait.svg").read()
ascii_svg = re.sub(r'\sclip-path="url\(#c\d+\)"', '', ascii_svg)
# remove cursor rects (they start at opacity 0)
ascii_svg = re.sub(r'<rect y="[^"]*" width="7\.8"[\s\S]*?</rect>', '', ascii_svg)
open("tools/qa/ascii-portrait.svg", "w").write(ascii_svg)

# Heatmap: reveal every box (opacity 0 -> 1).
heat = open("contrib-heatmap.svg").read()
heat = heat.replace('opacity="0"', 'opacity="1"')
open("tools/qa/contrib-heatmap.svg", "w").write(heat)

print("wrote static QA copies")
