# Stikman-3D (stickman-advanced kit) — INSTALL NOTES

Repo: https://github.com/Nbill27/Stikman-3D — cloned to `~/workspace/stikman-3d/`
Installed: 2026-12-11 (23:05–23:40 WIB) by subagent, user-approved ("Lanjut, install aja"
23:04 WIB, after the code-execution risk was explained).
Status: **INSTALL COMPLETE, all components verified. Full render NOT started:
benchmark gate failed (see §7).**

## 1. Layout (everything under ~/workspace, never /tmp)

- Repo: `~/workspace/stikman-3d/` (README.md, PROOF.md, SKILL.md, kit/, examples/shoemaker/, rater/)
- Kit home (HOME override): `~/workspace/stikman-3d/.home/`
- Cache root: `~/workspace/stikman-3d/.home/.cache/stickman-studio/`
- `kit/env.json` — written by setup.py, all paths inside it.

## 2. Component receipts

| Komponen | Bukti |
|---|---|
| Python venv | `.../venv/bin/python` — kokoro-onnx 0.6.1, faster-whisper 1.2.1, numpy 2.5.5, pillow 13.0.0, soundfile, imageio-ffmpeg, onnxruntime 1.32.0 (setup.log: "Successfully installed" 35 packages) |
| Blender 5.2.5 LTS | `.../blender/blender-5.2.5-linux-x64/blender`, `--version` = "Blender 5.2.5 LTS (hash 5f2fd03c4701 built 2026-11-24)". Downloaded from NLUUG mirror (384,243,164 bytes tarball). |
| Kokoro-82M voice | `models/kokoro-v1.0.onnx` 311 MB + `models/voices-v1.0.bin` 27 MB |
| faster-whisper base.en | `models/whisper-base.en/` — model.bin 145,216,508 bytes + config/tokenizer/vocabulary. Load test: `WhisperModel(path, cpu, int8)` printed WHISPER_OK. |
| Nunito font | `fonts/Nunito.ttf` (OFL, from github.com/google/fonts) |
| Poly Haven starter set | `polyhaven/` — **35 assets, 155 MB, 0 failed** (23 textures, 7 models, 5 HDRIs/skies). `assets.log` + `assets.py list` verified. |
| env.json | `kit/env.json` — python, blender, ffmpeg (imageio-ffmpeg binary), kokoro_model, kokoro_voices, whisper, font. `setup.py` exit 0 on re-run (setup3.log). |
| Cast (Bola Baja) | `story/cast/` — dali + edison drawn by `kit/chars.py story` (meta.json + lineup.jpg). Blue variant script ready: `story/make_blue_variant.py` (not yet run). |

## 3. Install problems hit (and fixes)

1. **download.blender.org = HTTP 403 from this VM** (urllib AND curl with browser UA).
   Fix: NLUUG mirror `https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/` —
   latest was `blender-5.2.5-linux-x64.tar.xz`. (Clarkson mirror also lists it.)
2. **HuggingFace Hub download of whisper model.bin stalled** (2.5 MB in ~8 min,
   unauthenticated throttling; small files config/tokenizer/vocabulary downloaded fine).
   Fix: killed setup.py, `curl -L` the model.bin directly from
   `https://huggingface.co/Systran/faster-whisper-base.en/resolve/main/model.bin?download=true`
   (145 MB at ~2 MB/s), verified by loading the model. Re-ran setup.py → exit 0.
3. **Direct headless Blender fails on this VM**: `blender -b` aborts instantly,
   `Couldn't open libEGL.so.1`, exit 134. libEGL.so.1 is nowhere on the system and
   Blender's bundled lib/ does not ship it. **Workaround that works: `xvfb-run -a`**
   (Xvfb is already installed) — EEVEE then renders via Mesa/llvmpipe over GLX.
   Cost is speed (see §7). Do not install anything to fix EGL without user approval.

## 4. How to run (verified commands)

```
PY=/home/hatch/workspace/stikman-3d/.home/.cache/stickman-studio/venv/bin/python
BL=/home/hatch/workspace/stikman-3d/.home/.cache/stickman-studio/blender/blender-5.2.5-linux-x64/blender
export HOME=/home/hatch/workspace/stikman-3d/.home

# draw cast from story/cast.json
$PY kit/chars.py story

# blue brain variant (after chars.py)
$PY story/make_blue_variant.py

# one still (720x1280 @ 24fps override lives at the top of scene.py)
xvfb-run -a $BL -b --factory-startup --python kit/render.py -- story --stills 2.0

# full render (DO NOT RUN until the §7 decision changes)
xvfb-run -a $BL -b --factory-startup --python kit/render.py -- story
```

Notes: `kit/render.py` hardcodes the scene filename `scene.py` inside the story dir;
a template must be copied to `<dir>/scene.py` to run. `kit/env.json` is NOT needed
by render.py (only check.py / finish.py load it). `kit/finish.py` is NOT used for
this video (it writes 1080x1920 @ 30fps with 1-3 word captions) — use
`story/finish_v3.py` instead (frames + reused ElevenLabs voice + karaoke ASS).

## 5. Story files (Bola Baja, ready)

- `story/timing.json` — 17 lines, 166 words, voice_end 69.68, video_end 69.68
- `story/script.json`, `story/cast.json` (dali + edison), `story/sources.md`
- `story/API-CHEATSHEET.md` — kit studio API with file:line references
- `story/scene_template.py` — minimal verified template (1 set, 1 char, 1 shot)
- `story/template_test/` — scratch render dir (scene.py copy + stills)
- `story/finish_v3.py` — ffmpeg finish: frames + voice.mp3 + karaoke ASS + watermark
- `story/make_blue_variant.py` — blue translucent head + pink brain + device
- Voice reused (NOT regenerated): `~/workspace/clipper/bola-baja/voice/voice.mp3`
  (69.68 s) + `words.json` (166 words).

## 6. Benchmark still (verified by eye)

`story/template_test/stills/t002.00.jpg` (720x1280, 54,982 bytes) — dali at t=2.0 s:
big round head, brown side-part hair, blue capsule body, dominant in frame,
room + table visible behind. Two defects noted: room renders very dark
(story_room look, needs more fill light), mustache not clearly visible at
this framing (closer shot needed to confirm it reads).

## 7. RENDER BENCHMARK — GATE FAILED, FULL RENDER NOT STARTED

- One still, 720x1280, template scene (141 objects, 1 set): **283.0 s**
  (scene build 3.1 s; whole command 288 s). Method: xvfb-run + Mesa/llvmpipe.
- Full video needs 1,672 frames (69.68 s x 24 fps).
- Projection: 1,672 x 283 s = **473,176 s = 131.4 hours = ~5.5 days**.
- Task gate: projection > 8 hours = DO NOT render. **131 h is 16x the gate.**
- The real scene has 7 sets (more objects than the 1-set template), so 131 h
  is likely optimistic, not pessimistic.
- **Decision: full render NOT started. Awaiting user direction.**
- Options for the parent/user (not executed): render in GitHub Actions
  (the kit's documented route for GPU-less machines), render on a GPU machine,
  reduce EEVEE samples/resolution further (unlikely to gain 16x), or stay on
  the fast ffmpeg/PIL 2D route (v1 delivered in minutes; v2 PIL revision was
  stopped by user order when the Blender route was approved).

## 8. Standing rules that apply to this kit

- Art pack `kit/art_v3b/` (129 AI-generated images, 1900 European town) — do NOT
  use in a video without the user's explicit approval. It also does not fit the
  Bola Baja story; sets are built new with the kit's methods (painted textures,
  drawn props, flat cartoon people).
- No em/en dash in any output file, including on-screen text.
- Render 720x1280 @ 24 fps (user rule: 720p, not 1080p).
- Voice: reuse ElevenLabs voice.mp3 + words.json; Kokoro installed for
  kit completeness / next videos only.
- Watermark: small transparent text "takanome.zk", bottom-left, ~0.45 opacity.
  No circle photo logo.
