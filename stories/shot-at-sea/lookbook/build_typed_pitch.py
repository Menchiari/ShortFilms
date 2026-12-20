#!/usr/bin/env python3
"""Typed presentation of Shot at Sea, in the style of a late-1970s studio pitch:
typewriter pages, pasted stills with typed captions, then the screenplay.
Usage: python3 build_typed_pitch.py shot-at-sea_pitch_v5.pdf  (never reuses an existing name)"""
import html, os, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else sys.exit("give a new file name")
if os.path.exists(os.path.join(HERE, OUT)):
    sys.exit(f"{OUT} exists: use a new version name")
E = html.escape

STORY = [
    "Ray Boyd is fifty-eight and runs fishing charters out of the Florida Keys. On Monday the bank takes his boat, the MISS ALMA. To keep her, he agrees to take two men sixty miles out to Cay Sal Bank and pick up three bales of drugs from the bottom.",
    "The two men do not mean to pay him. Ray knows where the drop is. While he counts the money, Brandt shoots him, and Ray goes over the side.",
    "Wounded, he hides under the stern of his own boat while they hunt for him. He drowns Teddy, the man with the money. He shoots Brandt on the swim platform.",
    "Now he is alone, sixty miles from home and losing blood. He packs the wound, climbs to the helm one rung at a time and starts the engines.",
    "At night the Coast Guard answers his call. He lies to them. Ahead, two boats are coming toward him. They could be the Coast Guard. They could be the men who own the drugs.",
]
PEOPLE = [
    ("ray_v1.webp", "RAY BOYD, 58", "Charter captain. Proud of his boat and about to lose her."),
    ("teddy_v1.webp", "TEDDY, 50s", "The money. Nervous and out of his depth. Cannot swim."),
    ("brandt_v1.webp", "BRANDT, 30s", "Diver. Calm, careful, armed."),
]
SHOTS = [
    ("frame05_bales_v1.webp", "THE DROP", "Underwater. Day.", "0:40", "Unease",
     "Forty feet down, a diver cuts three bales loose. We rise with them to the surface and find the boat, alone on the bank."),
    ("frame11_radio_v1.jpg", "WRECK DIVERS", "Flybridge. Day.", "0:37", "Shame",
     "A friend on the radio asks Ray what he is doing out here. \"Wreck divers.\" Below, Teddy drops the bales on the clean white deck. Ray turns the radio off."),
    ("frame06_cabin_v1.webp", "THE PLAN", "Cabin. Day.", "1:02", "Dread",
     "Below deck, Teddy and Brandt agree to kill Ray when they pay him. Overhead, Ray's footsteps. On the table, the sandwiches he made for them."),
    ("frame07_count_v1.webp", "THE COUNT", "Bow. Day.", "1:32", "Suspense",
     "Ray counts the money. It is short. Behind him, Brandt walks closer with the gun. Teddy steps aside. Ray turns. The shot hits his thigh and he goes over the side."),
    ("frame08_stern_v1.webp", "THE KEYS", "Under the stern. Day.", "1:52", "Terror",
     "Ray hides under the swim platform while Brandt searches the bottom. Teddy guards the water with the pistol, inches above him. Ray lets his keys float out, pulls Teddy in and drowns him."),
    ("frame12_twoshots_v1.jpg", "TWO SHOTS", "Swim platform. Day.", "1:00", "Rage",
     "Brandt comes up the ladder with a knife. Ray shoots him twice. Then he laughs until he is sick."),
    ("frame13_shadow_v1.jpg", "THE DECK", "Cockpit. Late morning.", "0:35", "Exhaustion",
     "Ray passes out from blood loss. He wakes hours later, stuck to the deck by his own dried blood."),
    ("frame17_towel_v1.webp", "THE TOWEL", "Cabin. Afternoon.", "0:47", "Grief",
     "He packs the wound with Brandt's towel and tapes it shut. He eats one of the sandwiches he made for them."),
    ("frame09_ladder_v1.webp", "EIGHT RUNGS", "Ladder. Afternoon to sunset.", "1:15", "Endurance",
     "The radio is at the top of an eight-rung ladder. He ties himself to it with a rope and climbs one knot at a time."),
    ("frame15_engines_v1.jpg", "WIRES", "Flybridge. Dusk.", "0:40", "Loneliness",
     "Brandt cut the wires. Ray strips them with his teeth and the engines start. He sends a distress call. Nobody answers."),
    ("frame10_lights_v1.webp", "ONE", "Flybridge. Night.", "1:02", "Uncertainty",
     "The Coast Guard answers. He tells them pirates did it, and that he is alone on board. Ahead, two boats are coming. He drives toward them."),
]


def img(f, cls=""):
    return f'<img class="{cls}" src="refs/{f.rsplit(".", 1)[0]}.jpg">'


pages = []
pages.append(f'''<section class="title">
<p class="hd">A PRESENTATION</p>
<h1>SHOT AT SEA</h1>
<p>An original short film</p>
<p>Written by Leonard Menchiari</p>
{img("frame07_count_v1.webp", "key")}
<p class="small">Running time: approximately 11 minutes<br>December 2026</p>
</section>''')
pages.append(f'''<section>
<h2>THE CONCEPT</h2>
<p>A charter captain in the Florida Keys, about to lose his boat to the bank, takes one job carrying drugs for two men who plan to kill him when it is done. Shot and left for dead sixty miles out, he has to fight them alone on his own boat and bring her home.</p>
<h2>THE STORY</h2>
{"".join(f"<p>{E(p)}</p>" for p in STORY)}
</section>''')
pages.append(f'''<section>
<h2>THE PEOPLE</h2>
<div class="people">{"".join(f'<div>{img(f)}<p><u>{n}</u><br>{E(d)}</p></div>' for f, n, d in PEOPLE)}</div>
<h2>THE BOAT</h2>
{img("look_frame_v1.webp", "wide")}
<p>MISS ALMA. An old fifty-foot sport-fishing boat: flybridge, open cockpit with a fighting chair, a small cabin, a swim platform at the waterline. The whole film takes place on board.</p>
</section>''')
pages.append(f'''<section>
<h2>THE LOOK</h2>
{img("frame10_lights_v1.webp", "wide")}
<p>35mm, widescreen. Hard tropical sun by day. At night, only the instruments, the running lights, a strobe on the cargo and the wake.</p>
<p>The camera stays low on the water and close to the men. The film plays in eleven long takes with ten cuts.</p>
<p>Sound: the radio, the engines, the water, the guns.</p>
<img class="wide" style="width:auto;max-height:62mm;margin:0 auto 3mm" src="boat/miss-alma_3d_v1_views.png">
<p class="cap">MISS ALMA, 3D model for blocking and camera angles.</p>
</section>''')
board = []
for i, (f, t, where, dur, mood, txt) in enumerate(SHOTS, 1):
    board.append(f'''<div class="shot">{img(f, "wide")}
<p class="sh"><u>SHOT {i}. {t}</u><span>{E(where)} {dur}</span></p>
<p>{E(txt)}</p><p class="mood">MOOD: {mood.upper()}</p></div>''')
for k in range(0, len(board), 2):
    head = '<h2>THE FILM, SHOT BY SHOT</h2>' if k == 0 else ''
    pages.append(f'<section>{head}{"".join(board[k:k+2])}</section>')

PAGE = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shot at Sea: presentation</title>
<link href="https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&display=swap" rel="stylesheet">
<style>
@page{{size:A4;margin:25mm 25mm 22mm}}
body{{margin:0;font:12pt/1.5 "Courier Prime",Courier,monospace;color:#111;background:#fff}}
section{{break-after:page}}
h1{{font-size:30pt;letter-spacing:.2em;font-weight:700;margin:10mm 0 6mm}}
h2{{font-size:12pt;font-weight:700;text-decoration:underline;margin:0 0 5mm}}
h2:not(:first-child){{margin-top:9mm}}
p{{margin:0 0 4mm}}
.title{{text-align:center;padding-top:20mm}}
.hd{{letter-spacing:.3em}}
.key{{width:100%;margin:14mm 0 10mm;border:1px solid #333}}
.small{{font-size:10pt}}
.wide{{width:100%;display:block;border:1px solid #333;margin:0 0 4mm}}
.people{{display:grid;grid-template-columns:repeat(3,1fr);gap:6mm}}
.people img{{width:100%;aspect-ratio:2/3;object-fit:cover;border:1px solid #333;margin-bottom:3mm}}
.people p{{font-size:10pt;line-height:1.35}}
.shot{{margin-bottom:9mm;break-inside:avoid}}
.sh{{display:flex;justify-content:space-between;margin-bottom:2mm}}
.mood{{font-size:10pt}}
.cap{{font-size:10pt}}
</style></head><body>{"".join(pages)}</body></html>'''

src = os.path.join(HERE, "pitch_typed.html")
open(src, "w").write(PAGE.replace('src="refs/', 'src="refs/').replace(".jpg\">", ".jpg\">"))
# Render from a temp copy with every still as JPEG, to keep the PDF small.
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
print(OUT)
