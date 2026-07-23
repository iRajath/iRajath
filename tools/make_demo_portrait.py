"""Generate a synthetic shaded 'portrait' so the ASCII demo has tonal range.
This is only for previewing the effect -- replace with your real photo.
"""
import numpy as np
from PIL import Image

h, w = 660, 520
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
img = np.full((h, w), 255.0, dtype=np.float32)

# shoulders (big ellipse at bottom)
cx, cy, rx, ry = 260, 720, 260, 260
d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
mask = d < 1
shade = 120 + 90 * (1 - np.clip(d, 0, 1))
img[mask] = shade[mask]

# neck
cx, cy, rx, ry = 260, 470, 70, 120
d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
mask = d < 1
img[mask] = 150

# head (ellipse) with light from top-left
cx, cy, rx, ry = 260, 300, 150, 200
d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
mask = d <= 1
light = ((cx - xx) + (cy - yy)) / 500.0  # top-left brighter
face = 150 + 90 * light - 70 * np.clip(d, 0, 1)
img[mask] = np.clip(face, 40, 240)[mask]

# simple features (darker)
for (ex, ey) in [(210, 270), (310, 270)]:
    d = ((xx - ex) / 22) ** 2 + ((yy - ey) / 14) ** 2
    img[d < 1] = 60
# nose shadow
d = ((xx - 260) / 16) ** 2 + ((yy - 330) / 40) ** 2
img[d < 1] -= 40
# mouth
d = ((xx - 260) / 45) ** 2 + ((yy - 390) / 12) ** 2
img[d < 1] = 70

Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save("source-prepped.png")
print("wrote source-prepped.png")
