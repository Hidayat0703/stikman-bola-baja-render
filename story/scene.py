# scene.py: Bola Baja v3, Blender/Stikman-3D kit, 720x1280 @ 24 fps.
# 17 baris narasi, 69.68 dtk, 1672 frame. 8 set, 12 shot.
# Semua transisi dissolve (default kit). Render main-pass saja: dissolve
# tampil sebagai hard cut di frame edit, tidak perlu render handle.
# Set dibangun baru dengan metode kit. TIDAK pakai kit/art_v3b/.
# Voice dipakai ulang (ElevenLabs), finish pakai story/finish_v3.py.
from studio import *
import studio
import math

# ---- 24 fps + 720x1280 override (kit default 30 fps, 1080x1920).
studio.FPS = 24
FPS = 24
_sc = bpy.context.scene
_sc.render.fps = 24
_sc.render.resolution_x, _sc.render.resolution_y = 720, 1280
_sc.frame_start, _sc.frame_end = 1, fr(T.dur) - 1

# ---- look: painted + v3 ink + compositor ink lines.
use_painted(True)
use_v3_look(patch=0.1)
ink_comp()
OPTS["head_warm"] = True

# ---- look khusus underwater (kunci wajib _apply_look: zen, hor, gnd,
# world, sun, sun_col, elev, azim; sisanya opsional).
LOOKS["underwater"] = dict(
    zen=(0.02, 0.08, 0.25), hor=(0.05, 0.18, 0.42), gnd=(0.02, 0.06, 0.18),
    world=0.9, sun=1.5, sun_col=(0.6, 0.8, 1.0), elev=55, azim=0,
    hdri="night", hdri_k=1.0, mix=0.2, haze=(0.05, 0.18, 0.42),
    haze_k=0.5, sat=1.0, char=(0.75, 0.85, 1.0))

# ---- look interior lebih terang dari story_room (world 0.46 -> 0.8):
# still template + stills_auto shot00-11 menunjukkan ruangan terlalu gelap
# padahal karakter sudah cukup terang. Dipakai semua shot interior.
LOOKS["room_bright"] = dict(LOOKS["story_room"], world=0.8)

# ---- word-time anchors (sama seperti examples/shoemaker/scene.py).
def _n(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())

def W(i, word, k=1):
    """start of `word` (the k-th time) inside script line i"""
    hits = [w for w in T.words if w["line"] == i and w["n"] == _n(word)]
    if len(hits) < k:
        raise KeyError(f"'{word}' #{k} not in line {i}: {[w['w'] for w in T.words if w['line'] == i]}")
    return hits[k - 1]["s"]

def WE(i, word, k=1):
    """end of `word` (the k-th time) inside script line i"""
    hits = [w for w in T.words if w["line"] == i and w["n"] == _n(word)]
    if len(hits) < k:
        raise KeyError(f"'{word}' #{k} not in line {i}")
    return hits[k - 1]["e"]

# ---- attach: prop yang dipegang karakter (disalin dari shoemaker:113).
def attach(objs, c, local, unflip=False):
    """a prop held by a character: parented to its camera-facing root
    (local metres, -y = toward the camera)"""
    g = group(objs, "held")
    g.parent = getattr(c, "flip", c.root)
    g.matrix_parent_inverse = Matrix()
    g.location = local
    if unflip and c.face0 < 0:
        g.scale = (-1, 1, 1)
    return g

# ---- set origins, 1000 m apart so each shot sees only one set.
S1 = V(0, 0, 0)        # workshop / kelas
S2 = V(1000, 0, 0)     # demo kursi + piring
S3 = V(0, 1000, 0)     # lab Menlo Park (Edison)
S4 = V(-1000, 0, 0)    # kunci Dali (close-up kumis)
S5 = V(0, -1000, 0)    # chart BRAIN WAVES
S6 = V(2000, 0, 0)     # underwater (varian biru)
S7 = V(0, 2000, 0)     # bar studi Paris 83% vs 31%
S8 = V(-2000, 0, 0)    # corkboard payoff

METAL = M("#c8cdd7", "metal", metal=0.9, rough=0.3)
BALL_MAT = M("#c8cdd7", "metal", metal=0.9, rough=0.25)
BRASS = M("#c9a040", "gold")
INK_MAT = M("#222222")
PAPER_MAT = M("#f4ecd8", "paint")
DARK_BOARD = M("#101c2e", "paint")

def room(O, wall="#8a5a48", back_window=True):
    """ruangan interior standar ala template: lantai tile, 3 dinding
    plaster + panelling + moulding, plafon balok, jendela lengkung +
    gorden bila back_window, lampu lebih terang dari template
    (still template kemarin terlalu gelap)."""
    tile_floor(O + V(0, 0, 0), size=(8.0, 6.4), tile=0.5, a="#8a6a48",
               b="#7a5a3e", grout="#3e3226", var=0.1, seed=7)
    BW_ = [V(4.5, 2.7, 0), V(-4.2, 2.7, 0)]
    LW_ = [V(-4.1, 2.8, 0), V(-4.1, -3.4, 0)]
    RW_ = [V(4.4, -3.4, 0), V(4.4, 2.8, 0)]
    plaster(O + BW_[0], O + BW_[1], h=3.7, color=wall)
    plaster(O + LW_[0], O + LW_[1], h=3.7, color=wall)
    plaster(O + RW_[0], O + RW_[1], h=3.7, color=wall)
    for a_, b_ in (BW_, LW_, RW_):
        panelling(O + a_, O + b_, h=1.0, color="#4a2c1a", panel=0.85)
        moulding(O + a_, O + b_, 1.0, "chair", color="#3a2214")
        moulding(O + a_, O + b_, 3.7, "crown", color="#e6d6b8", scale=1.2)
    beam_ceiling(O + V(0, 0, 0), size=(8.5, 6.4), z=3.7, color="#3e2616",
                 plaster_col="#d9c8a8", spacing=1.25)
    if back_window:
        arch_window(O + V(-2.0, 2.72, 1.05), w=1.3, h=2.25, rot=0,
                    frame="#3a2a1c", glass="#fff1d6", glow=1.2)
        drapes(O + V(-2.0, 2.58, 3.55), w=2.3, h=3.4, color="#7e1a22",
               tieback=0.6, open_k=0.32)
        light("AREA", O + V(-2.0, 3.6, 2.6), energy=1200,
              color=(1.0, 0.86, 0.64), radius=1.4, reach=14, rot=(-62, 0, 0),
              name="window_sun")
    light("AREA", O + V(-0.6, -2.4, 3.3), energy=800,
          color=(1.0, 0.86, 0.72), radius=3.5, reach=14, rot=(25, 0, 0),
          name="room_fill")
    light("AREA", O + V(0.5, -3.2, 2.2), energy=500,
          color=(1.0, 0.9, 0.78), radius=3.5, reach=14, rot=(35, 0, 0),
          name="front_fill")
    light("POINT", O + V(0, -1.2, 2.0), energy=150,
          color=(1.0, 0.88, 0.7), radius=1.0, reach=8, name="char_light")

def brass_key(name="key"):
    """kunci kuningan: batang + bow bundar + 2 gigi, MeshBuilder.
    Dibangun di koordinat lokal sekitar origin, siap di-attach atau diletakkan."""
    k = MeshBuilder(name)
    k.cyl((0, 0, 0), 0.02, 0.34, "#c9a040", axis="X")
    k.cyl((0.21, 0, 0), 0.055, 0.02, "#c9a040", axis="Y")
    k.box((-0.14, 0, -0.035), (0.03, 0.02, 0.07), "#c9a040")
    k.box((-0.10, 0, -0.03), (0.03, 0.02, 0.06), "#c9a040")
    return k.done(BRASS, bevel=0.004)

def hanging_bulb(O, x=1.8, y=0.5):
    """bohlam gantung kuning: kabel + bola glow + point light."""
    cyl(0.008, 0.9, O + V(x, y, 2.8), M("#3a2a1c", "paint"),
        name="bulb_cord")
    ball(0.09, O + V(x, y, 2.7), M("#FFD23F", "glow", emit=2.0),
         name="bulb")
    light("POINT", O + V(x, y, 2.6), energy=100, color=(1.0, 0.85, 0.5),
          radius=0.3, reach=8, name="bulb_light")

# ======================================================================
# S1 workshop / kelas (baris 0-1, 0.0-5.62 dtk)
# ======================================================================
room(S1)
hanging_bulb(S1, 1.8, 0.5)
rug(S1 + V(0, -0.8, 0.01), size=(2.4, 3.2))
table(S1 + V(1.6, 0.6, 0), w=1.6, d=0.9, h=0.78, color=PAL["wood"], rot=0)
chair(S1 + V(1.6, -0.6, 0), rot=180, color=PAL["wood"])
# poster MAGNET CAR! di dinding belakang + mobil mainan merah
plane((1.5, 1.0), S1 + V(1.6, 2.64, 2.2), M("#f2e6c9", "paint"),
      rot=(90, 0, 0), name="poster")
text3d("MAGNET CAR!", S1 + V(1.6, 2.58, 2.52), size=0.16,
       mat=M("#D63031"), name="poster_text")
box((0.55, 0.18, 0.13), S1 + V(1.6, 2.56, 1.95), M("#c0392b", "paint"),
    bevel=0.02, name="toy_car_body")
box((0.3, 0.16, 0.1), S1 + V(1.55, 2.56, 2.06), M("#c0392b", "paint"),
    bevel=0.02, name="toy_car_top")
for wx, wz in ((-0.18, 1.88), (0.18, 1.88)):
    cyl(0.05, 0.04, S1 + V(1.6 + wx, 2.54, wz), M("#1c1c1c", "paint"),
        axis="Y", seg=12, name="toy_wheel")
# gambar bohlam berbingkai di dinding belakang
box((0.9, 0.06, 1.1), S1 + V(-3.0, 2.64, 2.2), M("#3a2a1c", "wood"),
    name="bulb_frame")
plane((0.7, 0.9), S1 + V(-3.0, 2.60, 2.2), M("#efe4cc", "paint"),
      rot=(90, 0, 0), name="bulb_canvas")
ball(0.12, S1 + V(-3.0, 2.56, 2.32), M("#FFD23F", "glow", emit=1.5),
     name="bulb_pic")

dali1 = char("dali", S1 + V(-0.6, 0, 0), face=1, expr="neutral")
dali1.say(*T.line(0))
dali1.say(*T.line(1))
dali1.expr(W(0, "jenius"), "happy")
dali1.gesture(W(0, "menggenggam"), W(0, "bola"), "raise")
dali1.walk(3.8, 5.0, S1 + V(0.6, 0, 0))

# ======================================================================
# S2 demo kursi + piring (baris 2-3, 5.62-17.8 dtk)
# Karakter BERDIRI di belakang kursi (kit tidak punya pose duduk).
# Bola di tangan: bola bebas di posisi tangan, jatuh via key_move.
# ======================================================================
room(S2, wall="#7a5a48")
hanging_bulb(S2, -1.8, 0.5)
rug(S2 + V(0, -0.8, 0.01), size=(2.4, 3.2))
chair(S2 + V(-0.95, 0.35, 0), rot=140, color=PAL["wood"])
ball_L = ball(0.09, S2 + V(-0.30, -0.1, 0.55), BALL_MAT, seg=24,
              name="ball_L")
ball_R = ball(0.09, S2 + V(0.30, -0.1, 0.55), BALL_MAT, seg=24,
              name="ball_R")
for sx in (-1, 1):
    cyl(0.18, 0.05, S2 + V(sx * 0.30, -0.1, 0), METAL, seg=32,
        name="plate")
# bola jatuh slow motion (ease-in) saat kata "jatuh", mendarat di piring
# tepat saat "bunyinya" mulai.
key_move(ball_L, W(3, "bolanya"), W(3, "bunyinya"),
         to=S2 + V(-0.30, -0.1, 0.14), kind="in")
key_move(ball_R, W(3, "bolanya"), W(3, "bunyinya"),
         to=S2 + V(0.30, -0.1, 0.14), kind="in")

dali2 = char("dali", S2 + V(0, 0, 0), face=1, expr="neutral")
dali2.say(*T.line(2))
dali2.say(*T.line(3))
dali2.expr(W(2, "lemas"), "sleep")
dali2.tilt(W(2, "lemas"), W(3, "tertidur") + 0.5, -6)
dali2.gag(W(3, "tertidur") + 0.1, W(3, "jatuh"), "zzz")
dali2.expr(W(3, "membangunkanmu"), "shocked")
dali2.tilt(W(3, "membangunkanmu"), W(3, "membangunkanmu") + 0.6, 0)

# ======================================================================
# S3 lab Menlo Park, Edison (baris 4-5, 18.3-23.04 dtk)
# ======================================================================
room(S3, wall="#6a5a48")
desk_set(S3 + V(-1.8, 2.0, 0), rot=0, seed=2)
shelf(S3 + V(1.8, 2.55, 1.0), w=1.6, h=2.0, rot=0, color=PAL["dark_wood"],
      seed=4)
sign("Menlo Park Laboratory", S3 + V(0.6, 2.3, 1.9), w=2.8, h=0.6,
     rot=0, posts=True, size=0.15)
table(S3 + V(1.9, -0.7, 0), w=1.2, d=0.8, h=0.78, color=PAL["wood"],
      rot=0)
for sx in (-1, 1):
    cyl(0.18, 0.05, S3 + V(sx * 0.30, -0.1, 0), METAL, seg=32,
        name="plate_ed")
    ball(0.09, S3 + V(sx * 0.30, -0.1, 0.55), BALL_MAT, seg=24,
         name="ball_ed")

ed = char("edison", S3 + V(0, 0, 0), face=1, expr="neutral")
ed.say(*T.line(4))
ed.say(*T.line(5))
ed.expr(W(4, "Edison"), "smug")
ed.expr(W(5, "Bola"), "neutral")

# ======================================================================
# S4 kunci Dali, close-up kumis (baris 6-7, 23.48-28.48 dtk)
# ======================================================================
room(S4, wall="#8a5a48")
chair(S4 + V(-1.2, 0.5, 0), rot=120, color=PAL["wood"])
portrait(S4 + V(-2.2, 2.64, 2.0), w=0.9, h=1.15, rot=0, seed=3)
cyl(0.18, 0.05, S4 + V(0.45, -0.07, 0), METAL, seg=32, name="plate_key")

dali4 = char("dali", S4 + V(0, 0, 0), face=1, expr="neutral")
dali4.say(*T.line(6))
dali4.say(*T.line(7))
dali4.expr(W(6, "Dalí"), "happy")
dali4.expr(W(7, "Dia"), "neutral")
key4 = brass_key("key_dali")
attach([key4], dali4, (0.45, -0.07, 0.8))

# ======================================================================
# S5 chart BRAIN WAVES (baris 8-10, 29.04-41.24 dtk)
# ======================================================================
room(S5, wall="#3a4556", back_window=False)
# papan chart gelap di dinding belakang
plane((3.4, 1.9), S5 + V(0, 2.62, 1.9), DARK_BOARD, rot=(90, 0, 0),
      name="chart_board")
text3d("BRAIN WAVES", S5 + V(0, 2.58, 3.05), size=0.22,
       mat=M("#f4ecd8"), name="chart_title")
# gelombang alfa (kuning, cepat) / theta (biru, lambat) / deep (abu, datar)
def _wave(y, z0, amp, freq, phase, n=21):
    pts = []
    for k in range(n):
        x = -0.7 + 1.95 * k / (n - 1)
        # titik HARUS dunia (S5 + ...): tube() tidak menambah offset set,
        # tanpa S5 gelombang jatuh di origin (1000 m dari chart) dan tak terlihat
        pts.append(S5 + V(x, y, z0 + amp * math.sin(x * freq + phase)))
    return pts
tube(_wave(2.58, 2.35, 0.18, 4.0, 0.0), 0.028, M("#FFD23F", "paint", emit=0.8),
     seg=8, name="wave_alpha")
tube(_wave(2.58, 1.75, 0.12, 2.2, 1.0), 0.028, M("#7fb3d5", "paint", emit=0.8),
     seg=8, name="wave_theta")
tube(_wave(2.58, 1.15, 0.03, 1.2, 0.0), 0.025, M("#8a9ab0", "paint", emit=0.6),
     seg=8, name="wave_deep")
# label baris (rata kanan, DI DALAM papan di kiri gelombang)
text3d("AWAKE", S5 + V(-0.85, 2.58, 2.35), size=0.13, mat=M("#f4ecd8"),
       align="RIGHT", name="lbl_awake")
text3d("LIGHT SLEEP", S5 + V(-0.85, 2.58, 1.75), size=0.11,
       mat=M("#f4ecd8"), align="RIGHT", name="lbl_light")
text3d("DEEP SLEEP", S5 + V(-0.85, 2.58, 1.15), size=0.11,
       mat=M("#f4ecd8"), align="RIGHT", name="lbl_deep")
box((0.035, 0.02, 1.8), S5 + V(0.35, 2.58, 1.0), M("#D63031", "paint", emit=0.5),
    origin="bottom", name="n1_line")
text3d("N1", S5 + V(0.35, 2.56, 2.95), size=0.16, mat=M("#D63031"),
       name="lbl_n1")
text3d("alfa", S5 + V(1.35, 2.56, 2.35), size=0.12, mat=M("#FFD23F"),
       name="lbl_alfa")
text3d("theta", S5 + V(1.35, 2.56, 1.75), size=0.12, mat=M("#7fb3d5"),
       name="lbl_theta")

dali5 = char("dali", S5 + V(1.4, 1.2, 0), face=-1, expr="neutral")
dali5.say(*T.line(8))
dali5.say(*T.line(9))
dali5.say(*T.line(10))
dali5.gesture(W(8, "hypnagogia"), W(9, "Peralihan"), "point")
dali5.expr(W(9, "tidur", 1), "sleep")
dali5.expr(W(10, "Otak"), "neutral")
dali5.gesture(W(10, "alfa"), WE(10, "theta") + 0.3, "point")

# ======================================================================
# S6 underwater, varian biru (baris 11, 41.62-46.32 dtk)
# ======================================================================
plane((16, 14), S6 + V(0, 0, -1.0), M("#c2a878", "sand"),
      name="sand")
rock(S6 + V(-2.5, -1.0, -1.0), size=1.2, seed=3)
rock(S6 + V(2.8, 0.8, -1.0), size=0.9, seed=5)
rock(S6 + V(1.5, -2.0, -1.0), size=0.7, seed=7)
fog(0.02, (0.08, 0.20, 0.40), at=S6 + V(0, 0, 0.5), size=(16, 14, 6))
light("AREA", S6 + V(0, 0, 4.5), energy=500, color=(0.6, 0.8, 1.0),
      radius=4.0, reach=16, rot=(0, 0, 0), name="water_sun")
light("POINT", S6 + V(0, -1.5, 1.5), energy=200, color=(0.7, 0.85, 1.0),
      radius=1.5, reach=10, name="water_fill")
# gelembung kaca
for i, (bx, by, bz, br) in enumerate((
        (-1.5, -1.0, 1.8, 0.06), (-0.8, 0.9, 2.2, 0.05),
        (0.6, -1.3, 1.5, 0.07), (1.6, 0.7, 2.0, 0.05),
        (-2.0, 0.5, 1.2, 0.05), (2.2, -0.6, 1.6, 0.06),
        (0.2, 1.4, 1.9, 0.05), (-0.4, -1.6, 2.4, 0.06))):
    ball(br, S6 + V(bx, by, bz), M("#cfe8f2", "glass"), seg=12,
         name=f"bubble{i}")
# benda melayang: kunci, sepatu boot, buku, bola baja, tanda tanya
key6 = brass_key("key_float")
key6.location = S6 + V(-1.3, 0.4, 0.6)
key6.rotation_euler = (0, 0, math.radians(35))
_boot = MeshBuilder("boot")
_boot.box((0, 0, 0), (0.3, 0.11, 0.06), "#6b4226")
_boot.box((-0.05, 0, 0.1), (0.2, 0.11, 0.18), "#6b4226")
_boot.box((0.08, 0, 0.28), (0.12, 0.11, 0.32), "#6b4226")
_boot.done(M("#6b4226", "paint"), bevel=0.01, at=S6 + V(1.4, -0.3, 0.4),
           rot=-20)
box((0.4, 0.06, 0.3), S6 + V(0.9, 0.9, 1.0), M("#7e1a22", "paint"),
    rot=(10, 0, 25), name="book_float")
ball(0.09, S6 + V(-0.9, -0.7, 1.2), BALL_MAT, seg=24, name="ball_float")
text3d("?", S6 + V(-1.7, -0.6, 1.7), size=0.5, mat=M("#f4ecd8"),
       name="q_float")

blue6 = char("dali_blue", S6 + V(0, 0, 0.3), face=1, expr="neutral")
blue6.say(*T.line(11))
blue6.expr(W(11, "logika"), "sleep")
blue6.gag(W(11, "menghubungkan"), 46.32, "question")
blue6.move(41.62, 46.32, S6 + V(0, 0, -0.35))
# kabel dari device di kepala turun ke dada (ikut karakter saat tenggelam)
# tipis + sedikit emissive supaya terbaca sebagai kabel, bukan tiang hitam
_wire = cyl(0.006, 0.5, V(0, 0, -0.25), M("#e8e8ea", "paint", emit=0.5),
            origin="bottom", name="brain_wire")
attach([_wire], blue6, (0.18, -0.08, 1.15))

# ======================================================================
# S7 bar studi Paris (baris 12-14, 46.76-58.38 dtk)
# Label di KANAN bar (pelajaran v1: jangan di tengah bar pendek).
# ======================================================================
room(S7, wall="#3a4556", back_window=False)
plane((3.6, 2.2), S7 + V(-0.4, 2.62, 1.7), DARK_BOARD, rot=(90, 0, 0),
      name="bars_board")
text3d("PARIS 2021", S7 + V(-0.4, 2.56, 2.85), size=0.2,
       mat=M("#f4ecd8"), name="bars_title")
box((2.0, 0.1, 0.34), S7 + V(-1.0, 2.56, 1.9), M("#2B6FDB", "paint"),
    origin="bottom", name="bar83")
text3d("masuk N1", S7 + V(-1.0, 2.54, 2.45), size=0.14,
       mat=M("#f4ecd8"), name="lbl_n1bar")
text3d("83%", S7 + V(0.35, 2.54, 1.95), size=0.3, mat=M("#f4ecd8"),
       name="lbl_83")
box((0.75, 0.1, 0.34), S7 + V(-1.0, 2.56, 1.1), M("#FFD23F", "paint"),
    origin="bottom", name="bar31")
text3d("tetap terjaga", S7 + V(-1.0, 2.54, 1.65), size=0.14,
       mat=M("#f4ecd8"), name="lbl_awakebar")
text3d("31%", S7 + V(0.35, 2.54, 1.15), size=0.3, mat=M("#f4ecd8"),
       name="lbl_31")

dali7 = char("dali", S7 + V(1.2, 0.3, 0), face=-1, expr="neutral")
dali7.say(*T.line(12))
dali7.say(*T.line(13))
dali7.say(*T.line(14))
dali7.gesture(W(13, "delapan"), W(13, "menemukan"), "point")
dali7.expr(W(13, "menemukan"), "happy")
dali7.gesture(W(14, "tiga"), W(14, "persen"), "point")

# ======================================================================
# S8 corkboard payoff (baris 15-16, 58.38-69.68 dtk)
# ======================================================================
room(S8, wall="#8a5a48", back_window=False)
box((3.4, 0.08, 2.0), S8 + V(0, 2.62, 1.2), M("#b98a4a", "paint"),
    origin="bottom", name="corkboard")
# tiga kartu + teks, benang merah antar TEPI kartu (jangan menembus teks)
for cx, cz, word, sz in ((-0.85, 2.5, "KEY", 0.16),
                         (0.05, 2.35, "BOOT", 0.16),
                         (1.1, 2.5, "UMBRELLA", 0.11)):
    plane((0.75, 0.55), S8 + V(cx, 2.56, cz), PAPER_MAT, rot=(90, 0, 0),
          name=f"card_{word}")
    text3d(word, S8 + V(cx, 2.52, cz), size=sz, mat=INK_MAT,
           name=f"cardtxt_{word}")
tube([S8 + V(-0.475, 2.54, 2.5), S8 + V(-0.4, 2.54, 2.42),
      S8 + V(-0.325, 2.54, 2.35)], 0.012, M("#D63031", "paint"), seg=8,
     name="thread1")
tube([S8 + V(0.425, 2.54, 2.35), S8 + V(0.58, 2.54, 2.42),
      S8 + V(0.725, 2.54, 2.5)], 0.012, M("#D63031", "paint"), seg=8,
     name="thread2")
# meja kecil kanan + piring + kunci (yang ditunjuk di "pegang")
table(S8 + V(1.5, -0.5, 0), w=1.0, d=0.7, h=0.78, color=PAL["wood"],
      rot=0)
cyl(0.18, 0.05, S8 + V(1.5, -0.5, 0.80), METAL, seg=32,
    name="plate_payoff")
key8 = brass_key("key_payoff")
key8.location = S8 + V(1.5, -0.5, 0.86)
key8.rotation_euler = (0, 0, math.radians(30))

dali8 = char("dali", S8 + V(0, 0.3, 0), face=1, expr="neutral")
dali8.say(*T.line(15))
dali8.say(*T.line(16))
dali8.expr(W(15, "bertemu"), "grin")
dali8.expr(W(16, "tangkap"), "happy")
dali8.gesture(W(16, "pegang"), W(16, "kunci"), "point")

# ======================================================================
# SHOTS: menutup penuh 0.0-69.68 dtk (batas shot di batas baris).
# ======================================================================
Cam(0.0, 5.62, dali1, size="full", height="eye", yaw=-20,
    look="room_bright", name="s1_hook").push(0.25).arc(-8)
Cam(5.62, 12.5, dali2, size="full", height="eye", yaw=-15,
    look="room_bright", name="s2_demo").push(0.3)
Cam(12.5, 18.3, dali2, size="full", height="eye", yaw=-10,
    look="room_bright", name="s2_fall").push(0.25).shake(16.42)
Cam(18.3, 23.48, ed, size="full", height="eye", yaw=-20,
    look="room_bright", name="s3_edison").push(0.3)
Cam(23.48, 29.04, dali4, size="medium", height="eye", yaw=-15,
    look="room_bright", name="s4_key").push(0.2)
Cam(29.04, 33.46, dali5, size="full", height="eye", yaw=-20,
    look="room_bright", name="s5_hypno").push(0.3)
Cam(33.46, 41.62, S5 + V(0.7, 1.6, 1.6), size="wide", height="eye",
    yaw=-5, look="room_bright", name="s5_chart").pull(0.3)
Cam(41.62, 46.76, blue6, size="medium", height="eye", yaw=-15,
    look="underwater", name="s6_under").push(0.3)
Cam(46.76, 50.12, dali7, size="full", height="eye", yaw=-20,
    look="room_bright", name="s7_paris").push(0.3)
Cam(50.12, 58.38, S7 + V(0.6, 0.9, 1.6), size="wide", height="eye",
    yaw=-5, look="room_bright", name="s7_bars").pull(0.25)
Cam(58.38, 64.94, S8 + V(-0.3, 0.4, 1.0), size="wide", height="eye",
    yaw=-10, look="room_bright", name="s8_board").push(0.3)
Cam(64.94, 69.68, S8 + V(0.2, 0.8, 1.2), size="wide", height="eye",
    yaw=-10, look="room_bright", name="s8_payoff").push(0.25)
