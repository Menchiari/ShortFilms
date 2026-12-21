"""Shot at Sea previz, part 3: cut the clean shot renders into generation clips (30 s or less, cut on beat
boundaries) and make a captioned review cut. Run: python3 finish.py <render_dir>
Writes clips/<SHOT>_c<n>.mp4, clips.md and shot-at-sea_previz_review_v1.mp4 here. Never overwrites."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = sys.argv[1]
SHOTS = json.load(open(os.path.join(HERE, "../lookbook/pitch_shots.json")))["shots"]
CLIPS = os.path.join(HERE, "clips")
REVIEW = os.path.join(HERE, "shot-at-sea_previz_review_v1.mp4")
os.makedirs(CLIPS, exist_ok=True)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def segments(panels, limit=30):
    """Greedy cut on beat boundaries so no clip runs past the limit."""
    segs, start, t, beats = [], 0, 0, []
    for i, (sec, _) in enumerate(panels):
        if t + sec - start > limit and beats:
            segs.append((start, t, beats)); start, beats = t, []
        t += sec; beats.append(i + 1)
    segs.append((start, t, beats))
    return segs


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


rows = ["# Previz clips for generation", "",
        "Clean renders, 1344x576 (21:9), 24 fps, no text. One clip per generation; each starts and ends on a beat.", "",
        "| Clip | From | To | Length | Beats |", "|---|---|---|---|---|"]
parts = []
for s in SHOTS:
    sid, src = s["id"], os.path.join(RENDER, f"{s['id']}.mp4")
    for n, (a, b, beats) in enumerate(segments(s["panels"]), 1):
        out = os.path.join(CLIPS, f"{sid}_c{n}.mp4")
        if not os.path.exists(out):
            run(["ffmpeg", "-y", "-ss", str(a), "-i", src, "-t", str(b - a), "-an", "-c:v", "libx264", "-crf", "20",
                 "-pix_fmt", "yuv420p", "-r", "24", out])
        rows.append(f"| {sid}_c{n} | {a} s | {b} s | {b - a} s | {', '.join(map(str, beats))} |")
    # captions for the review cut
    ass = os.path.join(RENDER, f"{sid}.ass")
    ev, t = [], 0
    for sec, text in s["panels"]:
        ev.append(f"Dialogue: 0,{ts(t)},{ts(t + sec)},Beat,,0,0,0,,{text.replace(chr(10), ' ')}"); t += sec
    ev.append(f"Dialogue: 0,{ts(0)},{ts(t)},Head,,0,0,0,,{sid}  {s['title'].upper()}")
    open(ass, "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1344
PlayResY: 576

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Beat,DejaVu Sans,19,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,0,0,0,0,100,100,0,0,3,6,0,2,90,90,18,1
Style: Head,DejaVu Sans Mono,17,&H0000A5FF,&H0000A5FF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,3,5,0,7,24,24,18,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
    part = os.path.join(RENDER, f"{sid}_review.mp4")
    run(["ffmpeg", "-y", "-i", src, "-vf", f"subtitles={ass}", "-an", "-c:v", "libx264", "-crf", "27", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-r", "24", part])
    parts.append(part)

open(os.path.join(HERE, "clips.md"), "w").write("\n".join(rows) + "\n")
if not os.path.exists(REVIEW):
    lst = os.path.join(RENDER, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", REVIEW])
print("done")
