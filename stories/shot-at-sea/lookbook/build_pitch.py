#!/usr/bin/env python3
"""Builds pitch.html (the Shot at Sea pitch document) from pitch_shots.json and ../screenplay.fountain.
Run from anywhere: python3 build_pitch.py. Then render the PDF with Playwright (see README line in pitch.html)."""
import html, json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "pitch_shots.json")))
FOUNTAIN = open(os.path.join(HERE, "..", "screenplay.fountain")).read()
ANIMATIC = "animatic/shot-at-sea_animatic_v3.mp4"
E = html.escape


def tc(s):
    return f"{int(s)//60}:{int(s)%60:02d}"


# Timing
t = 0
for s in DATA["shots"]:
    s["start"] = t
    s["dur"] = sum(p[0] for p in s["panels"])
    t += s["dur"]
TOTAL = t
SEGMENTS = sum(int(s["seams"].split(",")[0].split(":")[0]) + 1 for s in DATA["shots"])

# Scene number -> shots
scene_shots = {}
for s in DATA["shots"]:
    for n in s["scenes"]:
        scene_shots.setdefault(n, []).append(s["id"])


def parse_fountain(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    paras = [p.strip("\n") for p in re.split(r"\n\s*\n", src) if p.strip()]
    out, scene = [], 0
    for p in paras:
        lines = p.split("\n")
        first = lines[0].strip()
        if re.match(r"^(Title|Author|Draft date):", first):
            continue
        if first.startswith("[[") and p.strip().endswith("]]"):
            out.append(("note", p.strip()[2:-2].strip()))
        elif re.match(r"^(INT|EXT)\.", first):
            scene += 1
            out.append(("scene", first, scene))
        elif first.startswith(">") or (len(lines) == 1 and first.isupper() and first.endswith(":")):
            out.append(("trans", first.lstrip("> ").strip()))
        elif len(lines) > 1 and re.match(r"^[A-Z][A-Z .'\-]+(\s*\([A-Z.\s]+\))?$", first):
            out.append(("dlg", first, lines[1:]))
        else:
            out.append(("action", p))
    return out


def script_html():
    h = []
    for el in parse_fountain(FOUNTAIN):
        k = el[0]
        if k == "scene":
            shots = " ".join(f'<a href="#{i}">{i}</a>' for i in scene_shots.get(el[2], []))
            h.append(f'<h4 class="sh" id="scene-{el[2]}"><span>{el[2]}</span>{E(el[1])}<em>{shots}</em></h4>')
        elif k == "note":
            h.append(f'<p class="note">{E(el[1])}</p>')
        elif k == "trans":
            h.append(f'<p class="tr">{E(el[1])}</p>')
        elif k == "dlg":
            body = "".join(
                f'<p class="par">{E(l.strip())}</p>' if l.strip().startswith("(") else f'<p class="dl">{E(l.strip())}</p>'
                for l in el[2])
            h.append(f'<div class="dg"><p class="cue">{E(el[1])}</p>{body}</div>')
        else:
            h.append(f'<p class="ac">{E(el[1])}</p>')
    return "\n".join(h)


def frame_img(f, cls="fr"):
    return f'<img class="{cls}" src="refs/{f}" alt="">'


def missing_card(n):
    return (f'<div class="miss"><b>Frame to make</b><span>Midjourney prompt {n}, '
            f'midjourney-prompts.md</span></div>')


def board(s):
    pics = []
    for f in s["frames"]:
        pics.append(frame_img(f, "fr por" if f in ("ray_v1.webp", "teddy_v1.webp", "brandt_v1.webp") else "fr"))
    if s.get("missing"):
        pics.append(missing_card(s["missing"]))
    t0 = s["start"]
    rows = []
    for d, txt in s["panels"]:
        rows.append(f'<li><time>{tc(t0)}</time><span>{E(txt)}</span></li>')
        t0 += d
    scenes = ", ".join(f'<a href="#scene-{n}">{n}</a>' for n in s["scenes"])
    return f'''
<section class="shot" id="{s["id"]}">
  <header><h3><b>{s["id"]}</b> {E(s["title"])}</h3>
  <p class="meta">{tc(s["start"])} to {tc(s["start"]+s["dur"])} · {s["dur"]} s · {E(s["where"])} · script p. {s["pages"]}, scene {scenes}</p></header>
  <div class="pics">{"".join(pics)}</div>
  <p class="feel">{E(s["feel"])}</p>
  <div class="sb"><div><p class="story">{E(s["story"])}</p>
  <p class="cam"><b>Ray.</b> {E(s["ray"])}</p>
  <p class="cam"><b>The face.</b> {E(s["face"])}</p>
  <p class="cam"><b>Camera.</b> {E(s["camera"])}</p>
  <p class="seam">Hidden joins: {E(s["seams"])}.</p></div>
  <ol class="beats">{"".join(rows)}</ol></div>
</section>'''


shot_rows = "".join(
    f'<tr><td><a href="#{s["id"]}">{s["id"]}</a></td><td>{E(s["title"])}</td><td>{tc(s["start"])}</td>'
    f'<td>{s["dur"]} s</td><td>{s["pages"]}</td><td class="fl">{E(s["feel"])}</td><td>{E(s["face"])}</td></tr>'
    for s in DATA["shots"])

bars = "".join(
    f'<div style="width:{s["dur"]/TOTAL*100:.2f}%" title="{s["id"]}"><span>{s["id"][2:]}</span></div>'
    for s in DATA["shots"])

chars = [
    ("ray_v1.webp", "Ray Boyd, 58", "A Keys charter captain. The bank takes his boat on Monday. Broad, stooped from forty years at the wheel, a cap, a faded work shirt. Moves like the boat is part of his body. He keeps the teak oiled and the rails polished, and today he takes a smuggling job and calls it wreck divers."),
    ("teddy_v1.webp", "Teddy, 50s", "The money. Soft, round, sweating, a brand-new fishing shirt with the store tags still on. He holds the envelope and does what he is told: he doesn't kill anyone, he just steps out of the way. He can't swim."),
    ("brandt_v1.webp", "Brandt, 30s", "The diver and the gun. Lean, still, never in a hurry. Wetsuit peeled to the waist, a dive knife on his calf. He makes the murder sound like a payment and the decision sound like somebody else's."),
]
char_html = "".join(
    f'<div class="ch"><img src="refs/{f}" alt=""><h3>{E(n)}</h3><p>{E(d)}</p></div>' for f, n, d in chars)

PAGE = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shot at Sea: pitch</title>
<meta name="claude:search" content="Film pitch for a short thriller set on a fishing boat off the Florida Keys. It holds the story, the characters, the 1977 35mm look, a shot list of eleven long takes with a storyboard for each, an animatic and the annotated screenplay. Dark cinematic pages with widescreen film stills.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;800&family=Courier+Prime:wght@400;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#0c1013;--ink:#ebe6dc;--dim:#a19a8c;--sea:#1d4e54;--acc:#f26a1b;--paper:#f7f6f2;--pink:#1a1d20}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:60px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
a{{color:var(--acc)}}
h1,h2,h3{{font-family:Archivo,Inter,sans-serif;font-weight:800;line-height:1.05;margin:0}}
h1{{font-size:clamp(44px,8vw,96px);letter-spacing:-.01em}}
h2{{font-size:clamp(30px,4vw,44px);margin-bottom:18px}}
h3{{font-size:22px}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 20px}}
nav{{position:sticky;top:0;z-index:5;background:#0c1013ee;border-bottom:1px solid #ffffff1a}}
nav .wrap{{display:flex;gap:18px;overflow-x:auto;padding-block:12px;font-size:14px;white-space:nowrap}}
nav a{{color:var(--ink);text-decoration:none}}
.cover{{position:relative;min-height:min(88vh,760px);display:flex;align-items:flex-end;background:#000 url(refs/look_frame_v1.webp) center/cover}}
.cover::after{{content:"";position:absolute;inset:0;background:linear-gradient(to top,#0c1013 4%,#0c101300 55%)}}
.cover .wrap{{position:relative;z-index:1;padding-bottom:42px;width:100%}}
.log{{font-size:clamp(18px,2.2vw,23px);max-width:46em;margin:14px 0 10px}}
.facts{{color:var(--dim);font-size:15px}}
section.band{{padding:56px 0;border-top:1px solid #ffffff14}}
.two{{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:40px}}
p{{max-width:70ch}}
.big{{font-size:19px}}
.ch-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}}
.ch img{{width:100%;aspect-ratio:2/3;object-fit:cover;display:block;margin-bottom:12px}}
.ch p{{font-size:15px;color:#d8d2c6}}
.look img{{width:100%;display:block}}
.rules{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px 28px;margin-top:22px;font-size:15px}}
.rules b{{display:block;color:var(--acc)}}
.chips{{display:flex;margin-top:22px}}.chips span{{flex:1;height:26px}}
.time{{display:flex;height:34px;margin:8px 0 26px;gap:2px}}
.time div{{background:var(--sea);display:flex;align-items:center;justify-content:center;font:12px "Courier Prime",monospace;overflow:hidden}}
.time div:nth-child(4),.time div:nth-child(5){{background:var(--acc);color:#111}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{text-align:left;vertical-align:top;padding:9px 10px 9px 0;border-bottom:1px solid #ffffff1c}}
th{{font-weight:600;color:var(--dim);font-size:13px}}
td:first-child,td:nth-child(3),td:nth-child(4),td:nth-child(5){{font-family:"Courier Prime",monospace;white-space:nowrap}}
.shot{{padding:44px 0;border-top:1px solid #ffffff14}}
.shot h3{{font-size:clamp(26px,3.4vw,38px)}}
.shot h3 b{{color:var(--acc);font-family:"Courier Prime",monospace;font-weight:700;margin-right:8px}}
.meta{{color:var(--dim);font-size:14px;margin:6px 0 16px;max-width:none}}
.pics{{display:flex;gap:10px;margin-bottom:18px}}
.fr{{flex:2.39;width:0;aspect-ratio:2.39;object-fit:cover;display:block}}
.fr.por{{flex:.42;aspect-ratio:auto;height:auto;align-self:stretch;object-fit:cover}}
.miss{{flex:1.2;width:0;aspect-ratio:2.39;border:1px dashed #ffffff55;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:10px;font-size:14px;color:var(--dim)}}
.miss b{{color:var(--ink);font-size:16px}}
.pics:has(.miss:only-child) .miss{{flex:none;width:100%;max-width:520px}}
.story{{font-size:19px;max-width:62ch}}
.cam{{color:#d8d2c6;font-size:15px}}
.beats{{list-style:none;padding:0;margin:14px 0;display:grid;gap:6px;max-width:900px}}
.beats li{{display:grid;grid-template-columns:4.2em minmax(0,1fr);gap:8px;font-size:15px}}
.beats time{{font-family:"Courier Prime",monospace;color:var(--acc)}}
.seam{{color:var(--dim);font-size:14px}}
.feel{{color:var(--acc);font:600 18px/1.3 Archivo,Inter,sans-serif;margin:0 0 10px}}
td.fl{{color:var(--acc);font-family:Inter,sans-serif!important;white-space:normal!important}}
.sb{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:32px;align-items:start}}
.sb .beats{{margin-top:4px}}
video{{width:100%;display:block;background:#000;aspect-ratio:2.39}}
.script{{background:var(--paper);color:#111;padding:48px 0}}
.script .page{{max-width:720px;margin:0 auto;padding:0 20px;font:15px/1.45 "Courier Prime",Courier,monospace}}
.script h2{{font-family:Archivo,sans-serif;color:#111}}
.sh{{font:700 15px/1.4 "Courier Prime",monospace;margin:28px 0 10px;display:flex;gap:10px;flex-wrap:wrap}}
.sh span{{color:#888}}.sh em{{font-style:normal;margin-left:auto}}.sh em a{{color:#b84a0d;margin-left:6px}}
.ac{{margin:0 0 12px}}
.dg{{margin:0 0 12px 18%;max-width:62%}}.dg p{{margin:0}}
.cue{{margin-left:22%!important}}.par{{margin-left:12%!important}}
.tr{{text-align:right;margin:18px 0}}
.note{{font:14px/1.5 Inter,sans-serif;background:#ece8dd;border-left:3px solid var(--acc);padding:8px 12px;margin:0 0 14px;color:#333}}
.foot{{padding:36px 0 60px;color:var(--dim);font-size:14px}}
@media(max-width:800px){{.sb,.two,.ch-grid{{grid-template-columns:minmax(0,1fr)}}.pics{{flex-wrap:wrap}}.fr,.miss{{flex:1 1 100%;width:100%}}.fr.por{{flex:1 1 40%;max-width:50%}}.dg{{margin-left:6%;max-width:88%}}}}
@media print{{
 @page{{size:A4 landscape;margin:0}}
 nav,video{{display:none}}
 .vidnote{{display:block!important}}
 body{{font-size:13px}}
 .cover{{min-height:210mm;break-after:page}}
 section.band{{padding:12mm 0}}
 .shot{{padding:9mm 0 0;break-before:page;break-inside:avoid;border:0}}
 .shot h3{{font-size:28px}}
 .pics{{max-width:165mm;margin-bottom:8px}}
 .pics:has(img:nth-child(3)){{max-width:none}}
 .shot .story{{font-size:12.5px;margin:0 0 6px}}
 .feel{{font-size:15px;margin-bottom:6px}}
 .shot .cam{{margin:4px 0}}
 .beats{{gap:3px}}
 .beats li,.cam,.seam,.meta{{font-size:11px}}
 .sb{{gap:22px}}
 .ch img{{aspect-ratio:auto;height:100mm;object-fit:cover;object-position:top}}
 .ch p{{font-size:13px}}
 .look img{{height:78mm;object-fit:cover}}
 .rules{{margin-top:10px;gap:8px 24px;font-size:12.5px}}
 .foot{{display:none}}
 #animatic{{break-before:page}}
 #making img{{max-height:62mm;width:auto!important;margin:0 auto}}
 table{{font-size:10.5px}}th,td{{padding:2px 8px 2px 0}}
 .time{{height:22px;margin:4px 0 12px}}
 #shots .big{{font-size:14px}}
 #board{{display:none}}
 .wrap{{padding:0 14mm}}
 #shots,#chars,#look{{break-before:page}}
 #animatic{{padding-bottom:0}}#making{{padding-top:4mm}}
 .script{{display:none}}
 .pnote{{display:block!important}}
}}
</style></head>
<body>
<nav><div class="wrap"><b>Shot at Sea</b><a href="#story">Story</a><a href="#chars">Characters</a><a href="#look">Look</a><a href="#shots">Shot list</a><a href="#board">Storyboard</a><a href="#animatic">Animatic</a><a href="#making">Making it</a><a href="#script">Screenplay</a></div></nav>

<header class="cover"><div class="wrap">
<h1>Shot at Sea</h1>
<p class="log">A Keys charter captain, days from losing his boat to the bank, takes one smuggling job. His two clients plan to pay him with a bullet. Shot, hiding under his own hull, he kills them both. Then he has to climb eight rungs to get home.</p>
<p class="facts">Short thriller · about {round(TOTAL/60)} minutes · {len(DATA["shots"])} shots, {len(DATA["shots"])-1} cuts · 2.39:1, a 1977 35mm look · Cay Sal Bank, sixty miles off the Florida Keys, today · written and directed by Leonard Menchiari</p>
</div></header>

<section class="band" id="story"><div class="wrap two">
<div>
<h2>The story</h2>
<p class="big">Ray Boyd, 58, has until Monday before the bank takes MISS ALMA. Today he holds her over a drop site on Cay Sal Bank while his two clients raise three bales from the bottom.</p>
<p>Below deck, the clients plan the payment: an envelope five thousand short, so Ray counts it twice, and a bullet while he counts. We hear every step of the plan. Ray doesn't.</p>
<p>The shot goes into his thigh and he goes over the rail. He swims under his own hull and hides in the hand-high gap under the swim platform, while one man searches the bottom for the boat keys in Ray's pocket and the other, who can't swim, kneels with the pistol a foot above his face. Ray drowns the first. He shoots the second twice: once to live, once because he wants to. Then he laughs.</p>
<p>The last third is the way home: a dish towel and electrical tape for the wound, and eight steel rungs up to the radio, climbed one knot at a time. At night the Coast Guard asks how many persons are on board. "One." Ahead, two boats' lights are coming at him. They could be the Coast Guard. They could be the men who own the bales. He runs at them.</p>
</div>
<div>
<h2>What it's about</h2>
<p>How an ordinary man ends up killing. All three men use soft words for hard things: Ray calls smuggling "wreck divers", the clients call a murder "paying him". When Ray kills, there are no words. His body does it, and for a moment it feels good. The words come after: "Pirates." "One."</p>
<p>Researchers have named both kinds of excuse: the ones that make the act possible (Sykes and Matza, Bandura) and the ones that come after it (Grossman, <i>On Killing</i>). The audience wants these men dead, and then watches Ray lie about it.</p>
<p>Real roots: in July 1983, Operation Everglades sealed the road into Everglades City, Florida, and arrested fishermen who had turned to smuggling when fishing stopped paying. Ray is the same man, forty years later.</p>
</div>
</div></section>

<section class="band" id="chars"><div class="wrap">
<h2>Three men on a boat</h2>
<div class="ch-grid">{char_html}</div>
</div></section>

<section class="band look" id="look"><div class="wrap">
<h2>The look: Jaws meets Sorcerer</h2>
<img src="refs/frame05_bales_v1.webp" alt="">
<div class="rules">
<div><b>Format</b>2.39:1. The horizon is the wall of the film.</div>
<div><b>Film</b>35mm grain, soft lens edges, halation on the highlights. The color of Eastman 100T 5247, the stock of <i>Sorcerer</i> (1977): saturated reds, cool greens, deep shadows.</div>
<div><b>The water</b>The camera at the waterline, half under and half over, the way <i>Jaws</i> (1975) put its camera in a floating glass box on the open sea.</div>
<div><b>Day</b>Hard tropical sun, bleached white paint, sweat, salt, sunburn.</div>
<div><b>Night</b>Only real light: the navigation lights, the strobe on the bales, the instrument panel, the green glowing wake, the two lights ahead.</div>
<div><b>Sound</b>Flat and real: the radio, the engines, water against the hull, gunshots dry and close.</div>
</div>
<div class="chips"><span style="background:#e8e2d0"></span><span style="background:#b08a5a"></span><span style="background:#2f3f5a"></span><span style="background:#4fb3b0"></span><span style="background:#13324a"></span><span style="background:#f26a1b"></span><span style="background:#b0432f"></span><span style="background:#050505"></span></div>
</div></section>

<section class="band" id="shots"><div class="wrap">
<h2>Eleven shots</h2>
<p class="big">The film is staged in long takes, and every take is built around one emotional turn. The danger sits in the depth of the frame, so the audience feels it before Ray does; then the camera finds his face at the moment it reaches him, and holds. It cuts only when the story changes place or time.</p>
<div class="time">{bars}</div>
<div class="scroll"><table>
<thead><tr><th>Shot</th><th>Title</th><th>Starts</th><th>Length</th><th>Script p.</th><th>What we feel</th><th>The shot lands on</th></tr></thead>
<tbody>{shot_rows}</tbody></table></div>
<p class="seam">Total {tc(TOTAL)}. The orange bars are the two centerpiece shots. Times are a staged estimate from the storyboard, to be checked against a read-through.</p>
</div></section>

<div id="board" class="wrap" style="padding-top:40px"><h2>Storyboard</h2><p>Every shot with its frames, its camera, the story inside it, and its beats on the animatic clock. Scene numbers link to the screenplay below.</p></div>
<div class="wrap">{"".join(board(s) for s in DATA["shots"])}</div>

<section class="band" id="animatic"><div class="wrap">
<h2>Animatic</h2>
<video controls preload="metadata" poster="refs/frame10_lights_v1.webp" src="{ANIMATIC}"></video>
<p class="vidnote" style="display:none">The animatic ({tc(TOTAL)}) is a separate file sent with this document: shot-at-sea_animatic_v3.mp4.</p>
<p class="seam">Every beat of the storyboard on the film's clock, {tc(TOTAL)}.</p>
</div></section>

<section class="band" id="making"><div class="wrap two">
<div>
<h2>Making it</h2>
<p>Made on Higgsfield with Seedance 2.5, which renders up to 30 seconds in one generation. A long take is built from a chain of generations joined where the eye can't see a join: a body crossing the lens, the water line, a muzzle flash, a change of light. Each shot above lists its joins.</p>
<p>The faces and the boat are held across shots with reference stills: the three men from the character frames, the boat from a 3D model of MISS ALMA.</p>
</div>
<div>
<table>
<tr><td>Running time</td><td>{tc(TOTAL)}</td></tr>
<tr><td>Shots / cuts</td><td>{len(DATA["shots"])} / {len(DATA["shots"])-1}</td></tr>
<tr><td>Generations, one pass</td><td>{SEGMENTS}</td></tr>
<tr><td>One pass at 480p (3 credits/s)</td><td>{TOTAL*3:,} credits</td></tr>
<tr><td>One pass at 720p (7 credits/s)</td><td>{TOTAL*7:,} credits</td></tr>
</table>
<p class="seam">Prices from Higgsfield checks on 2026-11-09, to be checked again before any generation. A real shoot needs several takes per generation.</p>
</div>
<div style="grid-column:1/-1"><img src="boat/miss-alma_3d_v1_views.png" alt="" style="width:100%;display:block;margin-top:10px"><p class="seam">MISS ALMA, 3D model views (generated from a reference photo).</p></div>
</div></section>

<section class="script" id="script"><div class="page">
<h2>The screenplay, with the director's notes</h2>
<p style="font-family:Inter,sans-serif">Draft 13. The notes in orange boxes explain the boat, the facts and the intent behind each moment. Shot numbers at the right of each scene heading link to the storyboard.</p>
{script_html()}
</div></section>

<footer class="foot"><div class="wrap"><p class="pnote" style="display:none">The screenplay with the director's notes follows on the next pages.</p>Shot at Sea · pitch · {E(DATA["draft"])} · Leonard Menchiari</div></footer>
</body></html>
'''

open(os.path.join(HERE, "pitch.html"), "w").write(PAGE)
print("pitch.html", len(PAGE), "bytes; total", tc(TOTAL), "segments", SEGMENTS)
