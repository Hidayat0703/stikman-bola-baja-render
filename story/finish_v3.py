"""Finish the Blender-rendered Bola Baja v3 (NOT kit/finish.py):
frames (720x1280 @24fps JPEGs from kit/render.py) + reused ElevenLabs voice
-> final MP4 with karaoke ASS subtitles + 'takanome.zk' text watermark.

Why not kit/finish.py: it writes 1080x1920 @30fps with 1-3-word captions.
This video is 720x1280 @24fps with word-by-word karaoke (white bold, black
outline, active word yellow), like v1.

Usage:
  python3 finish_v3.py [--frames-dir frames] [--out OUT.mp4]
Run from ~/workspace/stikman-3d/story/ (or pass --story DIR).
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = "/home/hatch/workspace/clipper/bola-baja/voice"
WORDS = os.path.join(VOICE_DIR, "words.json")
VOICE_MP3 = os.path.join(VOICE_DIR, "voice.mp3")


def find_font():
    # Nunito from kit setup (env.json), else DejaVu Sans Bold (system)
    for p in (
        "/home/hatch/workspace/stikman-3d/.home/.cache/stickman-studio/fonts/Nunito.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.exists(p):
            return p
    return None


def fmt_ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(words, fontname, out_path, play_res=(720, 1280)):
    # group words: max 4 per event, break on gaps > 1.0 s
    events, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] > 1.0 or len(cur) >= 4):
            events.append(cur); cur = []
        cur.append(w)
    if cur:
        events.append(cur)
    lines = []
    lines.append("[Script Info]")
    lines.append("ScriptType: v4.00+")
    lines.append(f"PlayResX: {play_res[0]}")
    lines.append(f"PlayResY: {play_res[1]}")
    lines.append("WrapStyle: 0")
    lines.append("ScaledBorderAndShadow: yes")
    lines.append("")
    lines.append("[V4+ Styles]")
    lines.append("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding")
    # Primary white, Secondary yellow (karaoke-sung part), thick black outline, bottom-centre
    lines.append(f"Style: Karaoke,{fontname},44,&H00FFFFFF,&H003FD2FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,40,40,90,1")
    lines.append("")
    lines.append("[Events]")
    lines.append("Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text")
    for ev in events:
        start = fmt_ass_time(ev[0]["start"])
        end = fmt_ass_time(ev[-1]["end"])
        text = ""
        for w in ev:
            dur_cs = max(1, int(round((w["end"] - w["start"]) * 100)))
            text += "{\\kf%d}%s " % (dur_cs, w["text"])
        lines.append(f"Dialogue: 0,{start},{end},Karaoke,,0,0,0,,{text}")
    open(out_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"ASS: {len(events)} events -> {out_path}")
    return out_path


def make_watermark_png(fontfile, out_path, text="takanome.zk", size=22, alpha=115):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(fontfile, size)
    tmp = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=f)
    w, h = bbox[2] - bbox[0] + 8, bbox[3] - bbox[1] + 8
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((4 - bbox[0], 4 - bbox[1]), text, font=f, fill=(255, 255, 255, alpha))
    img.save(out_path)
    print(f"watermark PNG: {out_path} ({w}x{h})")
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", default=HERE)
    ap.add_argument("--frames-dir", default="frames")
    ap.add_argument("--out", default="/home/hatch/workspace/your_files/stikman-bola-baja-hypnagogia-9x16-v3-blender.mp4")
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()

    story = os.path.abspath(args.story)
    frames = os.path.join(story, args.frames_dir)
    jpgs = sorted(f for f in os.listdir(frames) if f.endswith(".jpg"))
    print(f"frames: {len(jpgs)} in {frames} (expect ~1672 for 69.68 s @ 24 fps)")
    if len(jpgs) < 100:
        sys.exit("too few frames — render first")

    words = json.load(open(WORDS, encoding="utf-8"))
    for w in words:  # same ASR fix as timing.json
        if "tetah" in w["text"]:
            w["text"] = w["text"].replace("tetah", "theta")
    fontfile = find_font()
    print("subtitle font:", fontfile)
    fontname = "Nunito" if fontfile and "Nunito" in fontfile else "DejaVu Sans"
    ass = os.path.join(story, "karaoke.ass")
    build_ass(words, fontname, ass)
    fontsdir = os.path.dirname(fontfile) if fontfile else "/usr/share/fonts/truetype/dejavu"
    wm = make_watermark_png(fontfile or "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                            os.path.join(story, "watermark_takanome.png"))

    # subtitles (karaoke) + light grade on main, then watermark overlay on top
    vf = (
        f"[0:v]subtitles='{ass}':fontsdir='{fontsdir}',"
        f"eq=saturation=1.08:contrast=1.02,"
        f"format=yuv420p[sub];[sub][1:v]overlay=24:H-h-48[v]"
    )
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-framerate", str(args.fps), "-i", os.path.join(frames, "%04d.jpg"),
           "-i", wm,
           "-i", VOICE_MP3,
           "-filter_complex", f"[0:v]{vf}[v]",
           "-map", "[v]", "-map", "2:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-c:a", "aac", "-shortest", "-movflags", "+faststart", args.out]
    print("running ffmpeg ...")
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed rc={r.returncode}")
    print("wrote:", args.out)
    subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration,size", "-show_entries", "stream=width,height,r_frame_rate,codec_name",
                    "-of", "default=noprint_wrappers=1", args.out])


if __name__ == "__main__":
    main()
