#!/usr/bin/env python3
"""Renders the Shot at Sea animatic from pitch_shots.json and the frames in refs/.
Silent, 1280x536 (2.39:1), 24 fps. Output: animatic/shot-at-sea_animatic_v3.mp4 (never overwritten)."""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "animatic", "shot-at-sea_animatic_v3.mp4")
if os.path.exists(OUT):
    sys.exit(f"{OUT} exists: bump the version instead of overwriting.")
W, H, FPS = 1280, 536, 24
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_TXT = ImageFont.truetype(INTER % "SemiBold", 25)
F_CARD = ImageFont.truetype(INTER % "SemiBold", 34)
F_TAG = ImageFont.truetype(MONO, 18)
F_BIG = ImageFont.truetype(INTER % "Bold", 64)
ACC, INK, BG = (242, 106, 27), (236, 231, 221), (12, 16, 19)
DATA = json.load(open(os.path.join(HERE, "pitch_shots.json")))
PORTRAITS = ("ray_v1.webp", "teddy_v1.webp", "brandt_v1.webp")
# Which frame each panel shows, where it is not the shot's first frame.
SWITCH = {("SH010", 3): "look_frame_v1.webp", ("SH100", 1): "frame15_engines_v1.jpg",
          ("SH100", 2): "frame16_waiting_v1.jpg", ("SH100", 3): "frame16_waiting_v1.jpg"}


def tc(s):
    return f"{int(s)//60}:{int(s)%60:02d}"


def load(f):
    return Image.open(os.path.join(HERE, "refs", f)).convert("RGB")


def card(shot, text, portrait=None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    x0, wrap = 90, 44
    if portrait:
        p = load(portrait)
        p = p.resize((int(H * p.width / p.height), H))
        im.paste(p, (W - p.width, 0))
        wrap = 34
    lines = textwrap.wrap(text, wrap)
    y = H // 2 - len(lines) * 23
    d.text((x0, y - 50), f"{shot['id']}  {shot['title'].upper()}   no frame yet", font=F_TAG, fill=ACC)
    for l in lines:
        d.text((x0, y), l, font=F_CARD, fill=INK)
        y += 46
    return im


def caption(shot, text, t):
    ov = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(150):
        d.line([(0, i), (W, i)], fill=(0, 0, 0, int(215 * min(1, i / 70))))
    d.text((40, 38), f"{shot['id']}  {shot['title'].upper()}   {shot['feel']}", font=F_TAG, fill=ACC)
    d.text((W - 40, 38), tc(t), font=F_TAG, fill=ACC, anchor="ra")
    y = 66
    for l in textwrap.wrap(text, 88)[:3]:
        d.text((40, y), l, font=F_TXT, fill=INK)
        y += 30
    return ov


os.makedirs(os.path.dirname(OUT), exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "24",
                       "-preset", "medium", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                       "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

t = 0
for shot in DATA["shots"]:
    frames = [f for f in shot["frames"] if f not in PORTRAITS]
    portrait = next((f for f in shot["frames"] if f in PORTRAITS), None)
    # Group consecutive panels that show the same image, so the slow push runs across them.
    groups = []
    for i, (dur, txt) in enumerate(shot["panels"]):
        src = SWITCH.get((shot["id"], i), frames[0] if frames else None)
        if groups and groups[-1][0] == src and src:
            groups[-1][1].append((dur, txt))
        else:
            groups.append([src, [(dur, txt)]])
    for src, panels in groups:
        n_total = sum(d for d, _ in panels) * FPS
        img = load(src) if src else None
        k = 0
        for dur, txt in panels:
            ov = caption(shot, txt, t) if img else None
            still = None if img else card(shot, txt, portrait)
            for _ in range(dur * FPS):
                if img:
                    z = 1 + 0.10 * k / max(1, n_total - 1)
                    cw, ch = img.width / z, img.height / z
                    x0, y0 = (img.width - cw) / 2, (img.height - ch) / 2
                    fr = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
                    fr.paste(ov, (0, H - 150), ov)
                else:
                    fr = still
                ff.stdin.write(fr.tobytes())
                k += 1
            t += dur
        print(shot["id"], tc(t), flush=True)

black = Image.new("RGB", (W, H), (0, 0, 0)).tobytes()
for _ in range(2 * FPS):
    ff.stdin.write(black)
ff.stdin.close()
ff.wait()
print("done", OUT, os.path.getsize(OUT) // 1024, "KB")
