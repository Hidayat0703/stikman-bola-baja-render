"""Build story/timing.json, script.json, cast.json, sources.md for Bola Baja
from the v1 voice assets (voice.mp3 + words.json, ElevenLabs Fihsar).
Fixes the one ASR slip: 'tetah' -> 'theta' (timing kept).
Run: python3 build_story_files.py  (from ~/workspace/stikman-3d/)
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
VOICE = "/home/hatch/workspace/clipper/bola-baja/voice"
STORY = ROOT  # this script lives inside the story folder itself
os.makedirs(STORY, exist_ok=True)

words = json.load(open(os.path.join(VOICE, "words.json"), encoding="utf-8"))
# fix ASR slip (timing unchanged) — the token is 'tetah.' with punctuation
for w in words:
    if "tetah" in w["text"]:
        w["text"] = w["text"].replace("tetah", "theta")
        print("fixed: tetah -> theta at", w["start"])

# split into lines on sentence-ending punctuation
lines, cur = [], []
for w in words:
    cur.append(w)
    if w["text"][-1] in ".?!":
        lines.append(cur)
        cur = []
if cur:
    lines.append(cur)

def clean_text(ws):
    t = " ".join(x["text"] for x in ws)
    t = re.sub(r"\s+([.,?!:;])", r"\1", t)
    t = t.replace("ide -ide", "ide-ide")
    t = t.replace("…", "...")
    return t

out_lines = []
for i, ws in enumerate(lines):
    out_lines.append({
        "i": i,
        "text": clean_text(ws),
        "start": ws[0]["start"],
        "end": ws[-1]["end"],
        "words": [{"w": x["text"], "s": x["start"], "e": x["end"]} for x in ws],
    })

timing = {
    "voice_end": 69.68,
    "video_end": 69.68,
    "engine": "elevenlabs",
    "voice": "Fihsar (ElevenLabs)",
    "words_per_minute": round(len(words) / 69.68 * 60),
    "lines": out_lines,
}
json.dump(timing, open(os.path.join(STORY, "timing.json"), "w"), indent=1, ensure_ascii=False)

script = {
    "title": "Bola Baja Dalí & Edison (Hypnagogia)",
    "voice": "Fihsar (ElevenLabs)",
    "lines": [{"text": L["text"]} for L in out_lines],
}
json.dump(script, open(os.path.join(STORY, "script.json"), "w"), indent=1, ensure_ascii=False)

cast = {"chars": {
    "dali": {
        "outfit": "#2B6FDB", "trim": "#FFD23F",
        "hat": "none", "hair": "side_part", "hair_color": "#6B4226",
        "facial": "mustache", "extras": ["buttons"], "height": 1.0,
    },
    "edison": {
        "outfit": "#2B6FDB", "trim": "#FFD23F",
        "hat": "none", "hair": "side_part", "hair_color": "#9a9a9a",
        "facial": "none", "extras": ["buttons"], "height": 1.0,
    },
}}
json.dump(cast, open(os.path.join(STORY, "cast.json"), "w"), indent=1)

sources = """# Sources — Bola Baja Dalí & Edison (Hypnagogia)

Facts verified for v1 (see ~/workspace/clipper/bola-baja/SCRIPT.md for the full list).
Only these claims are in the narration.

- Edison: sat in a chair, a steel ball in EACH hand, a metal plate/pan under
  each hand on the floor. Falling asleep, muscles go limp, ball drops, the
  metal sound wakes him; he writes the idea down at once.
  Sources: https://www.commongroundmag.com/using-liminal-dreaming-to-woo-the-muse/
  and https://www.newscientist.com/article/2300883-interrupting-sleep-after-a-few-minutes-can-boost-creativity/
- Dalí: a solid brass key in ONE hand over a plate, he called it
  "slumber with a key"; the moment the key fell he drew at once.
  Sources: commongroundmag (above) and
  https://www.grunge.com/1115566/thomas-edisons-controversial-trick-to-boost-creativity/
- Hypnagogia: the transition state from waking to sleep = sleep stage N1
  (the lightest stage). The brain shifts from alpha waves (8-13 Hz, relaxed
  waking) to theta (4-8 Hz, early sleep).
  Sources: https://en.wikipedia.org/wiki/hypnogogic and
  https://www.digitaldharma.io/hw/hypnagogia-hypnopompia-creativity/
- Oudiette study (Paris Brain Institute, 2021, Science Advances, 103 people):
  participants who entered N1 and were woken, 83% found the hidden shortcut
  to the maths problem; those who stayed awake 31%, those who reached N2 14%.
  Source: https://www.newscientist.com/article/2300883-interrupting-sleep-after-a-few-minutes-can-boost-creativity/
- MIT Media Lab built the Dormio device to wake people exactly at N1.
  Source: https://www.healthline.com/health/hypnagogia

NOT used (not verified strongly enough): Edison linking 1,093 patents to this
technique; Einstein / Mary Shelley (only "reportedly").
"""
open(os.path.join(STORY, "sources.md"), "w").write(sources)

print("lines:", len(out_lines))
for L in out_lines:
    print(f"  line {L['i']:2d} [{L['start']:6.2f}-{L['end']:6.2f}] ({len(L['words'])}w) {L['text'][:70]}")
print("total words:", len(words))
print("wrote:", os.path.join(STORY, "timing.json"), "+ script.json + cast.json + sources.md")
