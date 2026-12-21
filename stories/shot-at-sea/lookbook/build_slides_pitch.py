#!/usr/bin/env python3
"""Shot at Sea pitch as black 16:9 slides with an early-web look, then the screenplay.
Text comes from build_typed_pitch.py (STORY, PEOPLE, SHOTS), so both versions say the same thing.
Usage: python3 build_slides_pitch.py shot-at-sea_pitch_v6.pdf  (never reuses an existing name)"""
import html, os, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else sys.exit("give a new file name")
if os.path.exists(os.path.join(HERE, OUT)):
    sys.exit(f"{OUT} exists: use a new version name")
E = html.escape
_src = open(os.path.join(HERE, "build_typed_pitch.py")).read()
exec(_src[_src.index("STORY = ["):_src.index("def img")])

CONCEPT = ("A charter captain in the Florida Keys, about to lose his boat to the bank, takes one job carrying drugs "
           "for two men who plan to kill him when it is done. Shot and left for dead sixty miles out, he has to fight "
           "them alone on his own boat and bring her home.")


def img(f, cls=""):
    return f'<img class="{cls}" src="refs/{f.rsplit(".", 1)[0]}.jpg">'


slides = []


def slide(body, cls="", label=""):
    slides.append((body, cls, label))


slide(f'''{img("frame07_count_v1.webp", "bleed")}<div class="tt"><h1>SHOT AT SEA</h1>
<p>An original short film by Leonard Menchiari</p><p class="px">approx. 11 min &middot; 2.39:1 &middot; 35mm</p></div>''', "cover")
slide(f'<h2>The concept</h2><p class="big">{E(CONCEPT)}</p>', "", "concept")
slide(f'''<div class="split"><div><h2>The story</h2>{"".join(f"<p>{E(p)}</p>" for p in STORY)}</div>
<div>{img("frame05_bales_v1.webp", "tall")}{img("frame08_stern_v1.webp", "tall")}</div></div>''', "", "story")
slide(f'''<h2>The people</h2><div class="people">{"".join(f'<div>{img(f)}<h3>{n}</h3><p>{E(d)}</p></div>' for f, n, d in PEOPLE)}</div>''', "", "people")
slide(f'''<h2>The boat</h2>{img("look_frame_v1.webp", "wide")}
<div class="row"><p>MISS ALMA. An old fifty-foot sport-fishing boat: flybridge, open cockpit with a fighting chair, a small cabin, a swim platform at the waterline. The whole film takes place on board.</p>
<img class="mini" src="boat/miss-alma_3d_v1_views.png"></div>''', "", "boat")
slide(f'''<h2>The look</h2>{img("frame10_lights_v1.webp", "wide")}
<div class="cols"><p>35mm, widescreen. Hard tropical sun by day. At night, only the instruments, the running lights, a strobe on the cargo and the wake.</p>
<p>The camera stays low on the water and close to the men. Eleven long takes, ten cuts.</p>
<p>Sound: the radio, the engines, the water, the guns.</p></div>''', "", "look")
for i, (f, t, where, dur, mood, txt) in enumerate(SHOTS, 1):
    slide(f'''{img(f, "shot")}<div class="cap"><div><p class="px">shot {i:02d} / 11</p><h3>{t}</h3>
<p class="px">{E(where)} {dur}</p></div><div><p>{E(txt)}</p><p class="mood">MOOD: {mood.upper()}</p></div></div>''', "", f"shot {i:02d}")
slide('<div class="end"><h1>SHOT AT SEA</h1><p>The screenplay follows.</p></div>', "", "end")

N = len(slides)
body = "".join(
    f'<section class="s {c}"><div class="bar"><span>shot_at_sea.ppt</span><span>{E(l)}</span><span>{k}/{N}</span></div>{b}</section>'
    for k, (b, c, l) in enumerate(slides, 1))

PAGE = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shot at Sea: pitch</title>
<link href="https://fonts.googleapis.com/css2?family=Silkscreen&display=swap" rel="stylesheet">
<style>
@page{{size:1280px 720px;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;background:#000;color:#ddd;font:19px/1.45 Verdana,"DejaVu Sans",Tahoma,sans-serif}}
.s{{width:1280px;height:720px;position:relative;overflow:hidden;padding:64px 70px 40px;break-after:page;background:#000}}
.bar{{position:absolute;top:0;left:0;right:0;height:26px;display:flex;justify-content:space-between;align-items:center;padding:0 14px;
 background:linear-gradient(#2a2a2a,#111);border-bottom:1px solid #444;font:11px "Silkscreen",monospace;color:#999;z-index:2}}
h1{{font:bold 74px/1 Verdana,"DejaVu Sans",sans-serif;letter-spacing:6px;color:#fff;margin:0 0 14px}}
h2{{font:bold 30px/1 Verdana,"DejaVu Sans",sans-serif;color:#ff6600;margin:0 0 26px;padding-bottom:10px;border-bottom:1px dotted #555}}
h3{{font:bold 22px/1.15 Verdana,"DejaVu Sans",sans-serif;color:#fff;margin:6px 0}}
p{{margin:0 0 12px}}
.px{{font:13px "Silkscreen",monospace;color:#ff6600;letter-spacing:1px;margin:0}}
img{{border:1px solid #555;display:block}}
.cover{{padding:0}}.bleed{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border:0}}
.cover::after{{content:"";position:absolute;inset:0;background:linear-gradient(transparent 45%,#000 92%)}}
.tt{{position:absolute;left:70px;bottom:52px;z-index:1}}.tt p{{color:#eee;margin-bottom:6px}}
.big{{font-size:34px;line-height:1.4;color:#fff;max-width:1080px}}
.split{{display:grid;grid-template-columns:1.25fr 1fr;gap:40px}}.split p{{font-size:16.5px}}
.tall{{width:100%;aspect-ratio:2.39;object-fit:cover;margin-bottom:16px}}
.people{{display:grid;grid-template-columns:repeat(3,1fr);gap:34px}}
.people img{{width:100%;height:400px;object-fit:cover;object-position:top}}
.people p{{font-size:16px;color:#bbb}}
.wide{{width:100%;height:440px;object-fit:cover;margin-bottom:20px}}
.row{{display:flex;gap:30px;align-items:center}}.row p{{font-size:17px}}.mini{{height:118px;flex:none}}
.cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:30px;font-size:16.5px}}
.shot{{width:1140px;height:477px;object-fit:cover;margin:0 0 22px}}
.cap{{display:grid;grid-template-columns:330px 1fr;gap:34px}}.cap p{{font-size:17px}}
.mood{{font:13px "Silkscreen",monospace;color:#00ccff;letter-spacing:1px}}
.end{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center}}
.end p{{color:#999}}
</style></head><body>{body}</body></html>'''

open(os.path.join(HERE, "pitch_slides.html"), "w").write(PAGE)
T = tempfile.mkdtemp()
os.makedirs(f"{T}/refs"); os.makedirs(f"{T}/boat")
for f in os.listdir(os.path.join(HERE, "refs")):
    Image.open(os.path.join(HERE, "refs", f)).convert("RGB").save(f"{T}/refs/{f.rsplit('.', 1)[0]}.jpg", quality=86)
Image.open(os.path.join(HERE, "boat/miss-alma_3d_v1_views.png")).convert("RGB").save(f"{T}/boat/miss-alma_3d_v1_views.png")
open(f"{T}/p.html", "w").write(PAGE)
js = ("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{T}/p.html',{{waitUntil:'networkidle'}});"
      f"await p.pdf({{path:'{T}/body.pdf',printBackground:true,preferCSSPageSize:true}});await b.close();}})()")
subprocess.run(["node", "-e", js], check=True)
subprocess.run(["pdfunite", f"{T}/body.pdf", os.path.join(HERE, "..", "screenplay.pdf"), os.path.join(HERE, OUT)], check=True)
print(OUT, N, "slides")
