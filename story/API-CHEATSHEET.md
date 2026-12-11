# API cheat-sheet: Stikman-3D kit (studio.py + shoemaker reference)

All line numbers verified by reading the code on 2026-12-11. Paths are relative
to ~/workspace/stikman-3d/. Kit files: kit/studio.py (6477 lines), kit/render.py
(105 lines), kit/chars.py (659 lines). Reference scene: examples/shoemaker/scene.py
(1768 lines). Do not use kit/art_v3b/ for this story (AI-generated pack, off-limits).

## 1. How a scene file is structured

- A scene file is plain Python run inside Blender by kit/render.py, never by hand
  (kit/studio.py:1-6). render.py calls studio.setup(), execs STORY/scene.py, then
  calls studio.finalize() (kit/render.py:30-38).
- Standard head (examples/shoemaker/scene.py:10-11):
  `from studio import *` plus, only if needed, underscore helpers that import *
  does not export: `from studio import _constant, _attr_mat, _jit, _rgb, _is_pbr, _art`.
- Sets live 1000 m apart so each shot sees only one set
  (examples/shoemaker/scene.py:13-14):
  `TH, OF, SH, KB, RG = V(0,0,0), V(1000,0,0), V(0,1000,0), V(-1000,0,0), V(0,-1000,0)`.
  Positions inside a set are set origin + V(x, y, z), e.g. `P = lambda o, x, y, z: o + V(x, y, z)`
  (examples/shoemaker/scene.py:1526).
- Order inside scene.py: imports, look switches, set-builder functions, character
  creation + verbs, Cam shots last. The file ends with the shots; there is no
  explicit finalize call (render.py does it).
- Z = 0.06 is the top of outdoor plazas/roads, where feet stand
  (examples/shoemaker/scene.py:15). Indoor floors are z = 0.
- Helpers used all over the shoemaker: W(i, word) word anchors, ct(t) cut-on-frame
  time, tele(c, t, to) hidden jump on a cut, ce(t) walk end before a jump,
  window_vis(c, t_on, t_off) show/hide with dissolve padding PAD = 6 / FPS
  (examples/shoemaker/scene.py:53-122). PAD exists because a dissolve shows both
  shots for a few frames each side of the edit.

## 2. Timing: T and fr()

- `T = Timing(STORY/timing.json)` is built at import (kit/studio.py:137, class at
  93-131). timing.json keys: lines (each with start, end, words with w/s/e),
  voice_end, video_end. T.dur = video_end, else voice_end + 0.35.
- `T.at("word")` start of a word; `T.end("word")` its end; `T.line(i)` returns
  (start, end) of script line i; `T.words_in(t0, t1)` lists words in a range.
  Ambiguity is an error, not a guess: T.at raises KeyError if a word is said more
  than once (add after=SECONDS or n=2) or is missing (kit/studio.py:111-126).
- `fr(t)` converts seconds to a frame number, frame 1 = 0.0 s
  (kit/studio.py:48-51). It reads the module global FPS at call time.
- The shoemaker defines its own W(i, word, k=1) that matches a word inside one
  line only and raises KeyError with the line's words listed
  (examples/shoemaker/scene.py:61-71). WE(i, word) is the word end (73-76).

## 3. Camera API: Cam (v2) and shot (v1)

- `Cam(t0, t1, at, yaw=0.0, size="medium", height="eye", dist=None, pitch=None,
  lens=None, z=None, screen=None, look="day", blur=None, behind=None, fstop=None,
  focus=None, roll=0.0, into="dissolve", creep="auto", name=None)`
  (kit/studio.py:4519-4576).
- `at`: a Char (aims at it) or a point (x, y, z). `size` presets (kit/studio.py:
  4378-4386): macro 0.45 m / 18 mm, cu 0.9 / 17, mcu 1.3 / 16, medium 2.0 / 15,
  full 2.6 / 14, wide 4.2 / 14, set 12.0 / 12. `height` presets: low (0.55, -15
  deg), chest (0.80, -7), eye (0.80, 3), high (0.50, 28), top (0.30, 72).
  Default lens is 14 mm, the study's most used; LENS_MAX = 20, longer prints a
  NOTE (kit/studio.py:4376-4377). yaw 0 = south looking north, 90 = east looking
  west. screen default (0.5, 0.45), x/y from top-left (kit/studio.py:4390).
- Wide lens: the kit's look is a wide lens (12-18 mm) with the camera close;
  pushes are dollies (distance changes, lens stays constant inside a shot).
- Snap-then-creep: every shot has an always-on drift, creep="auto" = 7%/s push
  (CREEP, kit/studio.py:4400). Beats chain one after another, each starting when
  85% of the last has passed (BEAT_OVERLAP, kit/studio.py:4393): .push()
  (4583), .pull() (4587), .orbit(deg) (4591), .arc(deg) (4595), .crane(deg,
  rise=0.0) (4599), .rise(m) (4603), .pan(deg) (4607), .tilt(deg) (4611),
  .track(m) (4615), .fly(m) (4620), .roll_to(deg) (4625), .move(**deltas) (4628),
  .hook(amount=1.3, dur=0.7) fast opening push at the cut (4638), .snap(**deltas)
  full speed after two frames then a long settle (4642), .whip(deg=90,
  frames=12) whip pan out, cut hidden in its middle (4647), .creep(push/pull/
  orbit/crane/pan/tilt/rise/track) replace the drift, per second (4655),
  .shake(at, deg=2.5, frames=20) impact shake (4670), .follow(c, lag=0.25) keep
  the aim on a walking character (4674). Beat defaults: BEAT 1.4 s, PUSH 0.45,
  PULL 0.40, ORBIT_DEG 11, ARC_DEG 16, CRANE_DEG 13 (kit/studio.py:4392-4399).
  Beat shapes: bell (default), snap, build, linear, ease, tail, whip.
- Dissolves: into="dissolve" (default, 8 frames, DISSOLVE at kit/studio.py:4406),
  "calm" (11 frames, DISSOLVE_CALM at 4407), "cut" (0), "whip" (set
  automatically by a whip() on the previous shot), or an int frame count.
  _timeline() (kit/studio.py:4780-4806) builds the edit list; finalize writes it
  to STORY/edit.json with fps, frames, edits, handles and per-shot records
  (kit/studio.py:4855-4860). A dissolve needs handle frames: render with
  --handles into frames_h/ and kit/finish.py cross-fades them (kit/render.py:11-13).
- Focus/blur: blur=None follows camera distance via BLUR_BY_DIST
  (kit/studio.py:4384); blur=N sets background blur in px; fstop= overrides blur
  with a fixed f-stop; focus= a Char (its face) or a point, default the aim point.
- Helpers on a shot: cam.point(t, dist=0.6, sx=0.15, sy=0.8) world point in front
  of the lens for foreground props (4736), cam.view(t) (4745), cam.screen(p, t)
  (4753), cam.ground(t, sx, sy, z=0.0) (4761), cam.targets() (4769).
- Legacy v1: shot(t0, t1, target, yaw=(0,0), pitch=(8,8), dist=(6,5), lens=(30,30),
  target_b, look, kind, fstop, focus, shake, roll, whip_out, into="cut")
  (kit/studio.py:4501-4517). Still works; the shoemaker uses Cam only.
- _bake_camera() (kit/studio.py:4809-4863) raises RuntimeError if there are no
  shots, and prints WARNING if shots do not cover the whole video length.
  Characters are baked only on frames where a shot looks at their set, +-8
  frames for dissolve handles (Char._active_frames, kit/studio.py:4228-4235).

## 4. Character API: char() and verbs

- `char(name, at, face=1, scale=1.0, expr="neutral", shadow=True)`
  (kit/studio.py:4362-4364). name must exist in STORY/cast/meta.json or it raises
  KeyError (kit/studio.py:4049-4051). at = ground point, face 1 looks right on
  screen, -1 looks left, scale 1.0 = 1.6 m tall. The figure is flat 2D cut-outs
  that always turn to the camera (LOCKED_TRACK, kit/studio.py:4064-4066).
- Verbs (all times in seconds, all chainable, kit/studio.py:4125-4185):
  walk(t0, t1, to, face, phase, hz=1.3) about 1.2 m/s, legs/arms swing (4125);
  march(t0, t1, phase=0.0, hz=1.3) step in place (4131); bounce(t0, t1, amp=0.08,
  hz=2.6, axis=2, grow=0.0, steps=False) extra shake (4135); move(t0, t1, to,
  kind="inout") slide without walking, for carried/falling/floating (4141);
  turn(t, face) (4145); expr(t, name) swap face (4148); say(t0, t1) mouth flaps
  (4152); gesture(t0, t1, kind) arm pose (4156); tilt(t0, t1, deg) lean, deg > 0
  leans back (4160); hide(t) / show(t) (4164/4167); gag(t0, t1, kind) cartoon
  effect by the head (4170). v3b only: hand(side, kind) (4174) and
  carry(name, side) (4181), both need use_art().
- Expressions drawn for every character (kit/chars.py:36): neutral, happy, grin,
  smug, angry, shocked, worried, sad, laugh, sleep, determined, whistle, dizzy.
  The expr() docstring lists the first 12 (kit/studio.py:4148-4150). Each face
  has a mouth-open variant (face_<expr>_0.png / _1.png) used by say().
- Gestures (kit/studio.py:4237-4250): point, raise, wave, shrug, hips, hold,
  scratch, fist, facepalm, reach, salute, cover.
- Gags (kit/studio.py:4170-4172): steam, sweat, question, exclaim, zzz, stars,
  sparkle, heart, notes (music), cross (anger mark).
- say() / narration: there is no narration object in studio.py. The voice is an
  audio file mixed in later by kit/finish.py. A character speaks by
  c.say(*T.line(i)) (mouth flaps on that line's span), e.g. shoemaker line 678:
  `mo.expr(W(7, "Where"), "angry"); mo.say(*T.line(7)); mo.gesture(W(7, "is"),
  W(8, "Voigt") - 0.1, "point")`.
- Visibility windows: c.show(t)/c.hide(t), or show_at(ob, t_on, t_off) for props
  (kit/studio.py:1370-1379). The shoemaker's window_vis() adds PAD = 6/FPS
  early/late so a dissolve does not pop a person in or out
  (examples/shoemaker/scene.py:53, 99-111).
- Moving a character between shots on a cut: tele(c, t, to) jumps exactly on the
  cut, hidden by it; a walk before it must end by ce(t) = ct(t) - 0.03
  (examples/shoemaker/scene.py:78-97).

## 5. Set building

- Materials: M(color="#bbbbbb", kind="paint", rough, scale, var, metal, emit,
  color2, bump, alpha, key, pbr) (kit/studio.py:779-784). Kinds: paint, wood,
  planks, brick, stone, cobble, grass, dirt, sand, rock, snow, water, metal,
  gold, glass, glow (emission), fabric, stripes, checker. Palette constants PAL
  (kit/studio.py:1413-1415): wood, dark_wood, stone, roof_red, roof_slate, leaf,
  leaf2, trunk, grass, dirt, water, brass, iron, cream, brick.
- Painted look: use_painted(on=True, kinds=None, line=0.46, patch=0.13)
  (kit/studio.py:540-548). From then on, M() of brick/stone/cobble/planks/wood/
  paint/grass/dirt/sand/rock/fabric/snow/tiles gives a hand-painted material:
  three flat tones, darker mortar/seams, bricks about 3x real size. Shoemaker
  calls use_painted(True) at the top (examples/shoemaker/scene.py:17).
- v3 look: use_v3_look(on=True, line=0.55, patch=0.06, char_flat=0.84)
  (kit/studio.py:4917-4924). One switch: calls use_painted, sets paint_cobble to
  setts, toon to v3, house_extras/house_v3 on. Opt-in; a scene that never calls
  it renders as v2.
- Ink lines: ink_comp(strength=0.85, color="#1b130f", ...) (kit/studio.py:5036-
  5055). Draws lines from the normal/depth/albedo passes in the compositor.
  Call once, after setup (scene top is fine). Use it INSTEAD of ink_outlines()
  (kit/studio.py:1880), not with it.
- Haze/fog: haze(amount=0.35, start=20.0, depth=160.0, falloff="QUADRATIC")
  (kit/studio.py:458-468); haze_reach(metres=400.0) (5141); fog(density=0.02,
  color, at, size, anisotropy=0.3) real volumetric fog (470-490). Shoemaker:
  haze(0.34, start=10, depth=90, falloff="LINEAR") then later haze(0.3, start=14,
  depth=130) + haze_reach(400) (examples/shoemaker/scene.py:19, 31).
- World/looks: world(hdri=True, strength=1.0, show=False) (kit/studio.py:447).
  LOOKS dict (kit/studio.py:141-175) plus story_* looks (4896-4915): day, golden,
  dusk, night, overcast, indoor, interior, sunny, sunny_gold, dusk2,
  golden_hour, golden_low, story_day, story_morning, story_late, story_gold,
  story_night, story_room. A shot picks one with look="..."; the sun, sky,
  haze colour and character tint key per look per shot (_apply_look,
  kit/studio.py:397-445). A scene may add its own look by assigning
  LOOKS["name"] = dict(...) (examples/shoemaker/scene.py:1525, 1527).
- HDRI: if a look's HDRI is not cached, _hdri_bg prints a note and the painted
  sky lights the look alone (kit/studio.py:311-335). No download happens at
  render time; fetch first with `python kit/assets.py fetch` if HDRI light is
  wanted. Cache: ~/.cache/stickman-studio/polyhaven/ (kit/assets.py:30-31).
- PBR textures: PBR(name, scale, tint, ...) (kit/studio.py:996-1083);
  use_pbr(on=True, kinds=None, soft=0.6) upgrades M() kinds to Poly Haven
  textures (527-535); M(..., pbr="brick") opts one call in (779-784). Needs the
  asset cache; falls back to the procedural kind when missing.
- Primitives (all with soft bevels): box(size, at, mat, bevel=0.03,
  origin="bottom", rot, name) (1179); cyl(r, h, at, mat, axis, seg, r2, bevel,
  origin, rot, name) (1191); cone (1205); ball(r, at, mat, squash, noise, seg,
  seed, name) (1245); rock_shape (1256); prism (1269); plane(size, at, mat, rot,
  name, subdiv) (1286); tube(points, r, mat, seg, name) (1295); text3d(text, at,
  size, mat, depth, align, rot, font, name) (1306); group(objs, name, at) (1319).
- Light: light(kind, at, energy=200, color=(1,0.8,0.6), radius=0.2, reach=25,
  rot, name) (kit/studio.py:1333-1342). kind is POINT, AREA or SPOT; reach caps
  how far it affects, so a room light does not light a set 1000 m away.
- Prop animation: key_move(ob, t0, t1, to, rot, scale, kind, frm) (1344);
  pop_in(ob, t, dur=0.35, final) (1360); show_at(ob, t_on, t_off) (1370);
  wobble(ob, t0, t1, axis, amp, hz, what) (1381); prop_bounce(ob, t0, t1, amp,
  hz, axis, grow, steps) (1402).
- Outdoor props: tree (1463), bush (1491), rock (1502), lamp_post (1506), fence
  (1524), bench (1545), barrel (1565), crate (1571), cart (1577), flag (1583),
  window (1593), door (1632), house (1724), house_row (1757), table (1770),
  chair (1778), shelf (1787), candle (1803), lantern (1811), sign (1827),
  clouds (1837), skyline (1850), mountains (1932), scatter (1960), litter
  (2099), terrain (2099), water (2114), road (2120), rails (2126), pebbles
  (2249), canyon_wall (2374), cactus (2559), telegraph_line (2584),
  tunnel_portal (2606), toon_clouds (5167), hill_town (5346).
- Interior/room props: curtain (2632), carpet (2655), panelling (2677),
  masonry (3053), plaster (3098), moulding (3125), column (3133), arch (3174),
  arch_window (3213), rose_window (3252), light_shaft (3279), drapes (3349),
  bookcase (3402), flame (3457), fire (3480), fireplace (3496), chandelier
  (3518), sconce (3551), portrait (3573), tile_floor (3597), beam_ceiling
  (3616), banner (3635), papers (3663), desk_set (3678), strongbox (3699),
  interior_props (3803), tapestry (5932), rug (5949), pattern_mat (5706).
- Room pattern (mayor's office, examples/shoemaker/scene.py:468-536): tile_floor
  + rug, three plaster() walls with holes= [(s0, z0, s1, z1, True)] for window/
  door openings (s measured along the wall), panelling + moulding chair/crown,
  beam_ceiling, arch_window + drapes + light_shaft, light("AREA", ...) window
  sun + fills, portrait/sconce/bookcase/door/fireplace, table/chair/desk.
  plaster(a, b, h=3.4, z=0.0, color, holes=(), thick=0.2, var=0.07)
  (kit/studio.py:3098-3124). The office's back wall is at y = +2.675 with the
  room on -y; walls are given as two V(x, y, 0) endpoints.
- Painted texture sheets and drawn props: use_art(on=True, sheets=None, round=1)
  (kit/studio.py:5997-6008), art_mat/art_card/art_backdrop (6026/6140/6205).
  Art route only with STUDIO_V3B=1 (render.py --v3b). NOT used for this story.
- MeshBuilder (kit/studio.py:2964-3023): build custom meshes in code
  (mb.box/ball/cyl..., then mb.done(material, bevel, at)). Used for hero props
  like the office desk and clock (examples/shoemaker/scene.py:516-534).
- OPTS switches the shoemaker sets (examples/shoemaker/scene.py:17-40):
  OPTS["toon"], ["house_extras"], ["win_glow"], ["win_col"], ["win_lit_frac"],
  ["paint_drawn"], ["win_dress"], ["head_shade"], ["char_sun_shadow"],
  ["paint_ground"], ["head_warm"], ["ink_grow"], ["paint_cobble"],
  ["brick_k"], ["throne_v4"], ["statue_toon"], ["lantern_v4"],
  ["shadow_pool"] (via setup, kit/studio.py:205). OPTS defaults are at
  kit/studio.py:36-40.

## 6. FPS and resolution: kit default vs this story

- Kit default (kit/studio.py:33, 182-185): FPS = 30; setup() sets
  sc.render.fps = 30, frame range 1..fr(duration)-1, resolution 1080x1920,
  EEVEE, 24 samples (STUDIO_SAMPLES env or 24), JPEG quality 92, motion blur on
  unless PREVIEW, resolution_percentage 50 in PREVIEW else 100.
- This story needs 720x1280 @ 24 fps. render.py calls studio.setup() BEFORE
  execing scene.py (kit/render.py:30-36), so the override must happen at the top
  of scene.py, before any char or Cam call (see story/scene_template.py):
  `import studio; studio.FPS = 24; FPS = 24; sc = bpy.context.scene;
  sc.render.fps = 24; sc.render.resolution_x, sc.render.resolution_y = 720, 1280;
  sc.frame_start, sc.frame_end = 1, fr(T.dur) - 1`.
  fr() reads studio.FPS at call time, so setting studio.FPS first keeps every
  later frame conversion, the bake and edit.json on 24 fps. The `FPS = 24` line
  rebinds the copy this file got from `from studio import *`.
- Framing is unchanged by the resize: the camera pan math uses the 1080/1920
  aspect ratio (kit/studio.py:4563, 4738, 4758), and 720x1280 is the same 9:16.
- The kit's own finish/check tools assume the default: kit/finish.py hardcodes
  FPS = 30, W, H = 1080, 1920 (kit/finish.py:26-27) and kit/check.py fails any
  size other than 1080x1920 (kit/check.py, size check). This story uses its own
  story/finish_v3.py for 720x1280 @ 24 fps instead.

## 7. Rendering stills

- Command forms (kit/render.py:1-13):
  `BLENDER -b --factory-startup --python kit/render.py -- STORY --stills auto`
  one still per shot, at each shot's midpoint, 50% size, into STORY/stills/;
  `... -- STORY --stills 3.2,10.5` stills at those seconds, full size, named
  t003.20.jpg / t010.50.jpg; `... -- STORY` full frame render into
  STORY/frames/0001.jpg ...; `... -- STORY --frames 1-300` only those frames,
  resume-safe (done frames skipped); `... -- STORY --handles` dissolve handle
  frames into STORY/frames_h/; `--frames-dir NAME` writes STORY/NAME instead of
  frames/; `--preview` 50% size + 8 samples; `--save` also writes
  STORY/scene.blend; `--out FOLDER` stills into another folder relative to the
  story; `--blur` keeps motion blur in stills (off by default).
- --stills auto sets STUDIO_PREVIEW=1 (kit/render.py:29-30), so auto stills are
  half size. For a full-size single still use an explicit time, e.g. --stills 2.0.
- The still at time t uses frame fr(t); render.py sets use_overwrite True and
  motion blur False for stills (kit/render.py:56-75).
- Blender binary used here:
  /home/hatch/workspace/stikman-3d/.home/.cache/stickman-studio/blender/blender-5.2.5-linux-x64/blender
  (Blender 5.2.5 LTS). Kit venv python (has Pillow for chars.py):
  /home/hatch/workspace/stikman-3d/.home/.cache/stickman-studio/venv/bin/python.
  Always run Blender with -b --factory-startup.

## 8. Gotchas

- Characters must be drawn first: kit/chars.py reads STORY/cast.json and writes
  STORY/cast/<name>/ (head.png, body.png, arm.png, leg_l.png, leg_r.png,
  face_<expr>_<0|1>.png, gags/) plus STORY/cast/meta.json and a lineup.jpg
  (kit/chars.py:1-35, 597-659). Run:
  `<venv>/bin/python kit/chars.py story`.
  studio.py reads STORY/cast/meta.json at char() time (kit/studio.py:3872-3875);
  without it char() raises KeyError. A cast.json entry needs at least outfit;
  optional keys: trim, hat, hat_color, hair, hair_color, facial, glasses,
  extras, height. Hats: none, flat_cap, bowler, top_hat, shako, crown, hard_hat,
  police_cap, chef, beret, helmet, tricorn, straw_hat, headscarf. Hair: none,
  short, side_part, spiky, curly, bun, long, ponytail. Facial: none, mustache,
  beard, stubble. Extras: buttons, belt, cross_straps, vest, tie, bowtie, apron,
  lab_coat, sash, collar, badge, epaulettes, dress, stripes. Height 1.0 = adult,
  0.75 = child. cast.json may also have crowd {count, seed, hats, outfits} and
  groups {name: {count, seed, base, vary}} (kit/chars.py:1-35).
- Body proportions are fixed in code (kit/chars.py:38-45): head 0.60 m, body
  0.44 x 0.60 m, legs 0.56 m, arms 0.44 m, 1000 px per metre. The blue capsule
  body for dali/edison comes from outfit "#2B6FDB" in story/cast.json.
- meta.json format (written by kit/chars.py:609-627): {ppm, head_d, body: [w,h],
  leg, arm, gags, chars: {name: {height, spec, head/body/arm/leg_l/leg_r:
  {w, h, pivot}}}}. Do not hand-edit it; re-run chars.py.
- render.py expects in the story dir: scene.py (execed), timing.json (read at
  studio import), cast/meta.json (read at first char()). It writes edit.json
  (from finalize) and stills/ or frames/ under the story dir.
- kit/env.json does NOT exist yet (setup still finishing in another session).
  render.py does not need it. kit/check.py and kit/finish.py do: both load
  kit/env.json at import for the ffmpeg path (kit/check.py:11, kit/finish.py:21).
- studio.setup() must not be called twice and must not be called by the scene
  file; render.py owns it. A scene file that imports studio but is run outside
  render.py fails: STUDIO_STORY env var is required (kit/studio.py:31) and
  setup() is what creates the scene, sun and camera.
- Do not run kit/setup.py (task order); do not install anything; do not modify
  anything under kit/ or examples/.
- Shots must cover the whole video or _bake_camera prints a WARNING (not fatal)
  (kit/studio.py:4813-4816). A template with one 0-5 s shot over a 69.68 s
  timing.json will print that warning; the still still renders.
- A dissolve is 8 frames (4 each side of the edit); people and props must enter
  PAD = 6/FPS early and leave PAD late, or they pop during the dissolve
  (examples/shoemaker/scene.py:53, 99-111). Hard cuts (into="cut") sit where the
  script punches; whips hide jumps.
- Motion blur is on in full renders (shutter 0.5, position START,
  kit/studio.py:221-223) and off in stills unless --blur is passed.
- EEVEE shadow pool: setup uses OPTS["shadow_pool"] default 1536 MB
  (kit/studio.py:205); the shoemaker raises it to 2048 for the palace scene
  (examples/shoemaker/scene.py:25-27). Set before setup is impossible from a
  scene file (setup already ran); the scene can still set
  bpy.context.scene.eevee.shadow_pool_size after, as the shoemaker does.
- use_art() / --v3b is the art-pack route (kit/studio.py:5997-6008). Do not use
  it for this story: the art pack is AI-generated and off-limits.
- Headless EEVEE on this VM (verified 2026-12-11): plain
  `blender -b --factory-startup` ABORTS before doing anything with
  "Couldn't open libEGL.so.1: libEGL.so.1: cannot open shared object file"
  (exit 134, SIGABRT). libEGL.so.1 is not on the system and Blender's bundled
  lib/ does not ship it. Workaround that works, no install needed: run under a
  virtual display, `xvfb-run -a blender -b --factory-startup ...`, which lets
  EEVEE use Mesa/llvmpipe over GLX. Cost: slow. One 720x1280 still at 24
  samples took 283.0 s to render (scene build 3.1 s, 141 objects) on this VM.
  Budget stills accordingly; --stills auto (50% size, 8 samples via --preview)
  is much faster for look checks.
- Missing assets only warn, never fail the render: "world: HDRI 'day' is not
  cached ... the painted sky lights this look alone" and "PBR: 'wood_floor' is
  not cached ... using a procedural material" (both seen in the template
  verification run). The room still lit and rendered.
- check.py's format checks (1080x1920, 45-75 s, 195-230 wpm, first word by
  0.3 s, -15 to -13 LUFS, captions present) are written for the kit default
  video, not for this story's 720x1280 @ 24 fps finish.
