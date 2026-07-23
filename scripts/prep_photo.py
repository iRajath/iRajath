#!/usr/bin/env python3
"""Prep a photo for ASCII conversion (run locally, once per photo).

Three steps turn a flatly-lit face into something that reads as ASCII:
  1. Remove the background (rembg) so the subject is isolated.
  2. Boost local contrast (OpenCV CLAHE) for real highlights/shadows.
  3. Composite onto pure white so the background maps to the blank end of the
     ASCII ramp (white -> spaces).

Usage:
  python scripts/prep_photo.py source-photo.jpg [source-prepped.png]

Needs: pillow, numpy, opencv-python, rembg (see scripts/requirements.txt).
Output feeds scripts/make_ascii_svg.py.
"""
import sys

import numpy as np
from PIL import Image


def main():
    if len(sys.argv) < 2:
        print("usage: python scripts/prep_photo.py <input> [output]")
        raise SystemExit(1)
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "source-prepped.png"

    # 1. background removal (optional but recommended)
    img = Image.open(src).convert("RGBA")
    try:
        from rembg import remove

        img = remove(img)
    except Exception as e:  # noqa: BLE001
        print(f"[warn] rembg unavailable ({e}); skipping background removal")

    # 2. composite onto pure white
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    white.paste(img, (0, 0), img)
    gray = np.array(white.convert("L"))

    # 3. CLAHE local contrast
    try:
        import cv2

        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        gray = clahe.apply(gray)
    except Exception as e:  # noqa: BLE001
        print(f"[warn] OpenCV unavailable ({e}); skipping CLAHE")

    Image.fromarray(gray).save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
