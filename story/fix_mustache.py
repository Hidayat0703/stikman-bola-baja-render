"""Fix the DalI mustache on cast/dali face PNGs.

Kit bug (kit/chars.py draw_face, mustache block ~line 410): the mustache
is drawn with c.d.chord(..., width=int(c.s(0.01))) - a 20 px supersampled
black outline around a small chord. The outline swallows the brown fill:
only a 61x6 px sliver survives, invisible in renders. Verified by pixel
count (276 brown px per face) and an isolated chord test (width 20 -> 274
px, width 0 -> 2176 px).

This script does NOT touch kit/: it composites a readable Dali mustache
(thin, upturned at the ends) on top of the existing face PNGs in
story/cast/dali/. Mouth centre is fixed at (558, 588) px in the 1020x810
face canvas for every expression, so one position works for all faces.

DO NOT re-run `PY kit/chars.py story` after this: it redraws the faces
from cast.json and wipes the mustache. If the cast is ever redrawn,
re-run this script.
Usage: PY story/fix_mustache.py   (any python3 with Pillow)
"""
import glob
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.path.join(HERE, "cast", "dali")
BROWN = (107, 66, 38, 255)   # #6B4226 hair colour
INK = (17, 19, 24, 255)


def mustache_half(angle_deg):
    """One half of the mustache: brown ellipse with thin dark outline,
    rotated so the outer tip sweeps up. Returns a layer to composite."""
    layer = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([50, 37, 150, 63], fill=BROWN, outline=INK, width=3)
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=False,
                         center=(100, 50))
    return layer


def main():
    left = mustache_half(18)    # outer (left) tip up
    right = mustache_half(-18)  # outer (right) tip up
    files = sorted(glob.glob(os.path.join(CAST, "face_*.png")))
    assert files, "no face PNGs in " + CAST
    for path in files:
        im = Image.open(path).convert("RGBA")
        # mouth centre (558, 588); halves meet above the mouth, tips up.
        im.alpha_composite(left, (506 - 100, 552 - 50))
        im.alpha_composite(right, (610 - 100, 552 - 50))
        im.save(path)
        print("mustache:", os.path.basename(path))
    print(f"done: {len(files)} faces")


if __name__ == "__main__":
    main()
