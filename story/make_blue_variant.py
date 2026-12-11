"""Make the blue variant (dali_blue): transparent blue head + pink brain + device.
Run AFTER:  PY kit/chars.py story   (creates story/cast/dali + edison + meta.json)
Usage:       PY story/make_blue_variant.py    (PY = kit venv python)

Copies cast/dali -> cast/dali_blue, then overwrites head.png with a custom
blue translucent head (pink brain + white device inside) and regenerates all
face PNGs with facial='none' (no mustache on the brain version).
The head canvas is identical to draw_head's, so meta.json w/h/pivot stay valid.
The wire from the device is added as a 3D thin cylinder in scene.py, not here.
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, "..", "kit"))
sys.path.insert(0, KIT)
import chars
from chars import Canvas, head_canvas, draw_face, INK, OUT_W, EXPR, HEAD_D

STORY = HERE
SRC = os.path.join(STORY, "cast", "dali")
DST = os.path.join(STORY, "cast", "dali_blue")
BLUE = (43, 111, 219, 170)        # #2B6FDB, alpha ~170 (translucent)
BRAIN = (242, 125, 155, 255)      # #F27D9B pink
BRAIN_DARK = (198, 88, 120, 255)  # darker pink for gyri + outline
DEVICE = (240, 240, 242, 255)
DEVICE_EDGE = (120, 120, 130, 255)


def draw_blue_head(path):
    R = HEAD_D / 2
    c = head_canvas({"hat": "none"})
    # translucent blue head
    c.ellipse(0, 0, R, R, fill=BLUE, outline=INK, width=OUT_W)
    # pink brain, kept low so the face eyes (y=0.12) stay visible above it
    c.ellipse(0.0, -0.02, 0.15, 0.11, fill=BRAIN, outline=BRAIN_DARK, width=0.006)
    c.ellipse(-0.09, -0.05, 0.08, 0.07, fill=BRAIN, outline=BRAIN_DARK, width=0.006)
    c.ellipse(0.09, -0.04, 0.08, 0.07, fill=BRAIN, outline=BRAIN_DARK, width=0.006)
    c.ellipse(0.0, 0.04, 0.07, 0.04, fill=BRAIN, outline=BRAIN_DARK, width=0.006)
    # gyri squiggles (darker pink arcs on the brain)
    c.arc(-0.05, 0.02, 0.07, 0.05, 20, 160, 0.008, fill=BRAIN_DARK)
    c.arc(0.07, -0.01, 0.06, 0.04, 200, 340, 0.008, fill=BRAIN_DARK)
    c.arc(0.0, 0.02, 0.05, 0.03, 30, 150, 0.008, fill=BRAIN_DARK)
    # small white/grey device clipped to the brain, upper right
    c.rrect(0.09, 0.15, 0.19, 0.23, 0.012, fill=DEVICE, outline=DEVICE_EDGE, width=0.006)
    c.line([(0.14, 0.19), (0.14, 0.15)], fill=DEVICE_EDGE, width=0.005)
    size = c.save(path)
    print("blue head:", path, size)
    return {"w": c.w, "h": c.h, "pivot": [c.ox, c.oy]}


def main():
    if not os.path.isdir(SRC):
        sys.exit("run PY kit/chars.py story first: no " + SRC)
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST)
    head_meta = draw_blue_head(os.path.join(DST, "head.png"))
    spec = {"facial": "none", "hair_color": "#6B4226", "_name": "dali_blue"}
    for e in EXPR:
        for mo in (0, 1):
            draw_face(os.path.join(DST, f"face_{e}_{mo}.png"), spec, e, mo)
    print("regenerated faces for dali_blue (facial=none)")
    meta_path = os.path.join(STORY, "cast", "meta.json")
    meta = json.load(open(meta_path, encoding="utf-8"))
    m = dict(meta["chars"]["dali"])
    m["head"] = head_meta
    m["spec"] = dict(meta["chars"]["dali"]["spec"])
    m["spec"]["facial"] = "none"
    meta["chars"]["dali_blue"] = m
    json.dump(meta, open(meta_path, "w"), indent=1)
    print("meta.json: added dali_blue (head", head_meta, ")")


if __name__ == "__main__":
    main()
