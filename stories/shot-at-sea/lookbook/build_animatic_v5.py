#!/usr/bin/env python3
"""Animatic v5: the film in shot order, newest material per shot. Latest Blender blocking where it exists,
the v4 painted frames everywhere else. A bar on top names the shot, the source and the script draft it follows.
Silent, 1280x576, 24 fps. Never overwrites."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "animatic"); R = os.path.join(HERE, "..", "previz", "v2", "renders")
OUT = os.path.join(A, "shot-at-sea_animatic_v5.mp4")
if os.path.exists(OUT): sys.exit(f"{OUT} exists: bump the version instead of overwriting.")
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 17)
shots = json.load(open(os.path.join(HERE, "pitch_shots.json")))["shots"]; t = 0; old = {}
for s in shots:
    n = sum(p[0] for p in s["panels"]); old[s["id"]] = (s["title"], t, n); t += n
print("v4 total", t)
NEW = {"SH010": "SH010_r11", "SH020": "SH020_r1", "SH040": "SH040_r10"}
segs = []
for s in shots:
    i = s["id"]; title, a, n = old[i]
    if i in NEW: segs.append((os.path.join(R, NEW[i] + ".mp4"), 0, None, f"{i}  {title}   LATEST BLOCKING ({NEW[i][6:]})", (120, 220, 140)))
    else: segs.append((os.path.join(A, "shot-at-sea_animatic_v4.mp4"), a, n, f"{i}  {title}   PAINTED FRAMES, OLD SCRIPT (draft 13)", (242, 106, 27)))
    if i == "SH010": segs.append((os.path.join(R, "SH015_r3.mp4"), 0, None, "SH015  The boat   LATEST BLOCKING (r3)", (120, 220, 140)))
with tempfile.TemporaryDirectory() as T:
    ps = []; names = []
    for k, (f, a, n, tag, col) in enumerate(segs):
        im = Image.new("RGB", (1280, 40), (12, 16, 19)); ImageDraw.Draw(im).text((20, 9), tag, font=FONT, fill=col); im.save(f"{T}/{k}.png")
        cmd = ["ffmpeg", "-v", "error", "-y"] + (["-ss", str(a), "-t", str(n)] if n else []) + ["-i", f, "-i", f"{T}/{k}.png", "-filter_complex",
               "[0:v]scale=1280:536:force_original_aspect_ratio=decrease,pad=1280:536:-1:-1,setsar=1,fps=24,pad=1280:576:0:40[v];[v][1:v]overlay=0:0,format=yuv420p",
               "-an", "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-threads", "2", f"{T}/{k}.mp4"]
        names.append(f"file '{T}/{k}.mp4'"); ps.append(subprocess.Popen(cmd))
        if len(ps) == 2: assert all(p.wait() == 0 for p in ps); ps = []
    assert all(p.wait() == 0 for p in ps); open(f"{T}/l.txt", "w").write("\n".join(names))
    subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-c", "copy", "-movflags", "+faststart", OUT], check=True)
    c = 0
    for k, sg in enumerate(segs):
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{T}/{k}.mp4"])); print(f"{int(c)//60}:{int(c)%60:02d}  {sg[3]}  {d:.0f}s"); c += d
    print("total", c)
