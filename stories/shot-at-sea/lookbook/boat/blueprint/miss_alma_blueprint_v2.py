"""Miss Alma design blueprint v2: outboard profile, inboard profile, lower deck plan, stern view.
The interior follows Leonard's Midjourney frames: frame06_cabin and frame17_towel (the salon below),
frame16_waiting (the wheelhouse, with a door in its aft wall).
Units are feet, x from the bow, y up from the waterline. Writes miss-alma_blueprint_v2.svg next to this file.
Proportions are read from the chosen image (lookbook/boat/miss-alma_lobster1977_sd55_b.png) and typical
36-40 ft wooden lobster boats. Not measured.
"""
import os

S = 36.0  # px per foot
W, H = 2400, 2280
BG, FG, DIM, PROP, HID = "#0f2a4a", "#e8f1ff", "#9fc3ef", "#ffb347", "#7fa6d6"
out = []


def tx(ox, x):
    return ox + x * S


def ty(oy, y):
    return oy - y * S


def cr_path(pts, ox, oy, closed=False):
    """Catmull-Rom through pts (feet) as a cubic bezier SVG path."""
    P = [(tx(ox, x), ty(oy, y)) for x, y in pts]
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    d = f"M{P[1][0]:.1f},{P[1][1]:.1f}"
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + (" Z" if closed else "")


def poly(pts, ox, oy, closed=True):
    d = "M" + " L".join(f"{tx(ox, x):.1f},{ty(oy, y):.1f}" for x, y in pts)
    return d + (" Z" if closed else "")


def path(d, stroke=FG, w=2.0, fill="none", dash=None, op=1.0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}"{da} opacity="{op}" stroke-linejoin="round" stroke-linecap="round"/>')


def line(ox, oy, a, b, **k):
    path(poly([a, b], ox, oy, closed=False), **k)


def rect(ox, oy, x0, y0, x1, y1, **k):
    path(poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ox, oy), **k)


def circle(ox, oy, x, y, r, stroke=FG, w=2.0, dash=None, fill="none"):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<circle cx="{tx(ox, x):.1f}" cy="{ty(oy, y):.1f}" r="{r * S:.1f}" stroke="{stroke}" stroke-width="{w}" fill="{fill}"{da}/>')


def text(x, y, s, size=15, color=FG, anchor="start", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-family="DejaVu Sans Mono, monospace" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def label(ox, oy, at, to, s, color=DIM, size=14, anchor="start"):
    """Leader line from a feature (at) to the label position (to), both in feet."""
    line(ox, oy, at, to, stroke=color, w=1.2)
    circle(ox, oy, at[0], at[1], 0.06, stroke=color, fill=color)
    dx = 6 if anchor == "start" else -6
    text(tx(ox, to[0]) + dx, ty(oy, to[1]) + 5, s, size, color, anchor)


def interp(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]


# ---------------- hull geometry (shared) ----------------
SHEER = [(0, 6.2), (3, 5.6), (8, 4.8), (14, 4.1), (20, 3.65), (28, 3.3), (34, 3.35), (38, 3.55)]
STEM = [(0, 6.2), (0.45, 4.0), (1.3, 1.6), (2.5, -0.35), (4.1, -1.45), (6.0, -2.2)]
KEEL = [(6.0, -2.2), (18, -3.05), (31.0, -4.0)]
BUTTOCK = [(31.3, -1.3), (34.5, -0.85), (37.6, -0.5)]
DECK_AFT = [(11.0, 2.3), (20.5, 2.3), (20.5, 2.0), (38, 1.5)]
LOA, BEAM, DRAFT = 38, 13, 4.0


def hull_outline():
    return STEM + KEEL[1:] + [(31.3, -1.3)] + BUTTOCK[1:] + [(38, 3.55)] + SHEER[::-1][1:]


def hull(ox, oy, planks=True):
    # body as a smooth closed path made of its pieces
    d = cr_path(STEM, ox, oy) + " " + cr_path(KEEL, ox, oy).replace("M", "L", 1)
    d += " " + poly([(31.0, -4.0), (31.3, -1.3)], ox, oy, False).replace("M", "L", 1)
    d += " " + cr_path(BUTTOCK, ox, oy).replace("M", "L", 1)
    d += " " + poly([(37.6, -0.5), (38, 3.55)], ox, oy, False).replace("M", "L", 1)
    d += " " + cr_path(SHEER[::-1], ox, oy).replace("M", "L", 1) + " Z"
    path(d, w=2.6, fill="#14365e")
    # shoe, rudder, propeller
    rect(ox, oy, 31.0, -4.0, 35.1, -4.15, w=1.8)
    path(poly([(33.25, -1.0), (35.0, -1.05), (35.0, -3.85), (33.25, -3.85)], ox, oy), w=2.0, fill="#14365e")
    line(ox, oy, (33.4, -1.0), (33.4, 0.9), w=1.6, dash="6 4", stroke=HID)
    path(poly([(32.0, -1.4), (32.35, -2.4), (32.0, -3.4), (31.75, -2.4)], ox, oy), w=1.8, fill="#14365e")
    # waterline and boot top
    line(ox, oy, (1.55, 0), (37.75, 0), stroke=DIM, w=1.4)
    line(ox, oy, (1.25, 0.45), (37.8, 0.45), stroke=FG, w=1.0, op=0.7)
    # rabbet: where the planking meets the keel
    path(cr_path([(3.3, -1.0), (12, -1.5), (22, -1.6), (31.3, -1.3)], ox, oy), w=1.0, op=0.6)
    # rub rail and plank lines
    path(cr_path([(x, y - 0.35) for x, y in SHEER[1:]], ox, oy), w=2.4)
    for k in (range(1, 5) if planks else []):
        pts = [(x, y - 0.35 - k * 0.75) for x, y in SHEER[1:]]
        pts = [(max(x, 0.5 + k * 0.25), y) for x, y in pts]
        path(cr_path(pts, ox, oy), w=0.8, op=0.45)


def house(ox, oy, inboard=False):
    sheer_at = lambda x: interp(SHEER, x)
    # trunk cabin over the cuddy
    trunk = [(4.6, sheer_at(4.6) - 0.05), (5.05, 7.0), (11.0, 7.0), (11.0, sheer_at(11.0) - 0.05)]
    path(poly(trunk, ox, oy, closed=False), w=2.4)
    if not inboard:
        for px in (7.0, 9.2):
            rect(ox, oy, px - 0.35, 5.55, px + 0.35, 5.95, w=1.8)
    # wheelhouse: windshield raked aft, roof overhangs the open back
    wh = [(11.0, 7.0), (11.5, 8.55), (20.5, 8.55), (20.5, 3.65)]
    path(poly(wh, ox, oy, closed=False), w=2.4)
    rect(ox, oy, 11.3, 8.55, 21.3, 8.8, w=2.2)
    if not inboard:
        for x0, x1 in ((12.2, 14.4), (14.8, 17.0), (17.4, 19.6)):
            rect(ox, oy, x0, 6.95, x1, 8.2, w=1.8)
        # cracked pane in the aft window, as in the photo
        line(ox, oy, (18.4, 7.4), (18.9, 7.9), w=1.0)
        line(ox, oy, (18.4, 7.4), (18.0, 7.95), w=1.0)
        line(ox, oy, (18.4, 7.4), (18.6, 7.0), w=1.0)
    # mast with a break (top about 26 ft above the waterline)
    if not inboard:
        rect(ox, oy, 14.35, 8.8, 14.65, 12.6, w=1.8)
        path(poly([(14.2, 12.6), (14.5, 12.85), (14.5, 12.75), (14.8, 13.0)], ox, oy, False), w=1.4)
        line(ox, oy, (14.5, 12.4), (11.6, 8.8), w=0.9, op=0.7)
        line(ox, oy, (14.5, 12.4), (20.8, 8.8), w=0.9, op=0.7)
    # roof gear from the photo: crates, coil, spotlight, buoy
    rect(ox, oy, 12.0, 8.8, 13.9, 9.6, w=1.4)
    rect(ox, oy, 16.6, 8.8, 18.4, 9.55, w=1.4)
    rect(ox, oy, 17.0, 9.55, 18.4, 10.25, w=1.4)
    rect(ox, oy, 15.0, 8.8, 16.3, 9.15, w=1.4)
    circle(ox, oy, 13.0, 9.9, 0.25, w=1.4)
    circle(ox, oy, 19.3, 9.15, 0.35, w=1.4)


def proposed(ox, oy):
    # swim platform bolted to the transom, boarding ladder, roof ladder
    rect(ox, oy, 38.05, 1.0, 40.3, 1.25, stroke=PROP, w=2.0, dash="8 5")
    line(ox, oy, (38.05, 0.2), (39.4, 1.0), stroke=PROP, w=1.6, dash="8 5")
    for x in (39.85, 40.15):
        line(ox, oy, (x, 1.0), (x, -1.8), stroke=PROP, w=1.6, dash="8 5")
    for y in (0.4, -0.3, -1.0, -1.7):
        line(ox, oy, (39.85, y), (40.15, y), stroke=PROP, w=1.6)
    for x in (20.75, 21.15):
        line(ox, oy, (x, 2.0), (x, 8.55), stroke=PROP, w=1.6, dash="8 5")
    for i in range(9):
        y = 2.6 + i * 0.7
        line(ox, oy, (20.75, y), (21.15, y), stroke=PROP, w=1.6)


def person_standing(ox, oy, x, y0, h=6.0, stroke=DIM):
    circle(ox, oy, x, y0 + h - 0.45, 0.45, stroke=stroke, w=1.4)
    line(ox, oy, (x, y0 + h - 0.9), (x, y0 + 2.9), stroke=stroke, w=1.6)
    line(ox, oy, (x, y0 + 2.9), (x - 0.45, y0), stroke=stroke, w=1.6)
    line(ox, oy, (x, y0 + 2.9), (x + 0.45, y0), stroke=stroke, w=1.6)
    line(ox, oy, (x, y0 + 4.7), (x - 0.7, y0 + 3.2), stroke=stroke, w=1.6)
    line(ox, oy, (x, y0 + 4.7), (x + 0.7, y0 + 3.2), stroke=stroke, w=1.6)


def person_seated(ox, oy, x, seat, stroke=DIM):
    circle(ox, oy, x, seat + 2.9, 0.45, stroke=stroke, w=1.4)
    line(ox, oy, (x, seat + 2.45), (x, seat), stroke=stroke, w=1.6)
    line(ox, oy, (x, seat), (x + 1.5, seat), stroke=stroke, w=1.6)
    line(ox, oy, (x + 1.5, seat), (x + 1.5, seat - 1.5), stroke=stroke, w=1.6)
    line(ox, oy, (x, seat + 1.9), (x + 1.3, seat + 1.0), stroke=stroke, w=1.6)


def dim_h(ox, oy, x0, x1, y, s):
    line(ox, oy, (x0, y), (x1, y), stroke=DIM, w=1.2)
    for x in (x0, x1):
        line(ox, oy, (x, y - 0.25), (x, y + 0.25), stroke=DIM, w=1.2)
    text((tx(ox, x0) + tx(ox, x1)) / 2, ty(oy, y) - 7, s, 14, DIM, "middle")


def dim_v(ox, oy, x, y0, y1, s):
    line(ox, oy, (x, y0), (x, y1), stroke=DIM, w=1.2)
    for y in (y0, y1):
        line(ox, oy, (x - 0.25, y), (x + 0.25, y), stroke=DIM, w=1.2)
    text(tx(ox, x) + 8, (ty(oy, y0) + ty(oy, y1)) / 2 + 5, s, 14, DIM)


# ---------------- sheet ----------------
import math


def camera(ox, oy, x, y, heading_deg, name, lx, ly, anchor="start"):
    """Camera icon in plan: position (x, y), looking along heading (0 = toward the bow, -x)."""
    a = math.radians(heading_deg)
    for da in (-35, 35):
        b = a + math.radians(da)
        line(ox, oy, (x, y), (x - 3.2 * math.cos(b), y + 3.2 * math.sin(b)), stroke=PROP, w=1.2, dash="5 4")
    circle(ox, oy, x, y, 0.22, stroke=PROP, fill=PROP)
    text(tx(ox, lx), ty(oy, ly), name, 14, PROP, anchor)


out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
out.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
for gx in range(0, W, 36):
    out.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="#1b3d66" stroke-width="1"/>')
for gy in range(0, H, 36):
    out.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="#1b3d66" stroke-width="1"/>')
sheer_at = lambda x: interp(SHEER, x)

# 1. outboard profile
O1x, O1y = 110, 500
text(O1x, 70, "1  OUTBOARD PROFILE  (port side, bow left)", 20, FG, weight="bold")
hull(O1x, O1y)
house(O1x, O1y)
proposed(O1x, O1y)
text(tx(O1x, 38.2), ty(O1y, 0) + 5, "WL", 13, DIM)
dim_h(O1x, O1y, 0, LOA, -5.2, "LOA 38 ft")
dim_v(O1x, O1y, 43.0, 0, 8.8, "8.8 ft")
dim_v(O1x, O1y, 43.0, -4.15, 0, "draft 4 ft")
label(O1x, O1y, (7.0, 5.75), (3.2, 9.6), "ports: daylight into the salon below")
label(O1x, O1y, (14.5, 12.6), (16.0, 13.0), "mast, top ~26 ft above WL (cut)")
label(O1x, O1y, (32.1, -2.4), (36.2, -2.6), "prop")
label(O1x, O1y, (34.2, -3.0), (36.2, -3.5), "rudder")
label(O1x, O1y, (39.2, 1.25), (32.5, 6.6), "PROPOSED swim platform", PROP)
label(O1x, O1y, (40.0, -1.0), (32.5, 5.9), "PROPOSED boarding ladder", PROP)
label(O1x, O1y, (20.95, 7.5), (23.0, 10.6), "PROPOSED roof ladder", PROP)

# 2. inboard profile: centerline cut
O2x, O2y = 110, 1160
text(O2x, 745, "2  INBOARD PROFILE  (cut on the centerline)", 20, FG, weight="bold")
hull(O2x, O2y, planks=False)
house(O2x, O2y, inboard=True)
proposed(O2x, O2y)
path(cr_path([(1.2, 5.75), (3, 5.3), (4.6, sheer_at(4.6) - 0.35)], O2x, O2y), w=2.0)
path(poly(DECK_AFT, O2x, O2y, closed=False), w=2.4)
# salon: forward bulkhead, sole, ceiling, lamp
line(O2x, O2y, (4.6, 6.9), (4.6, -0.6), w=2.0)
line(O2x, O2y, (4.6, 0.0), (11.0, 0.0), w=2.4)
line(O2x, O2y, (4.6, 6.75), (11.0, 6.75), w=1.2, op=0.7)
line(O2x, O2y, (8.0, 6.75), (8.0, 6.45), w=1.4)
path(poly([(7.6, 6.45), (8.4, 6.45), (8.2, 6.25), (7.8, 6.25)], O2x, O2y), w=1.4)
# dinette (port, beyond the cut): bench, table, ports
rect(O2x, O2y, 4.8, 0.0, 8.6, 1.5, stroke=HID, w=1.4, dash="6 4")
rect(O2x, O2y, 4.8, 1.5, 5.4, 3.3, stroke=HID, w=1.4, dash="6 4")
rect(O2x, O2y, 5.6, 2.35, 7.8, 2.5, w=2.0)
line(O2x, O2y, (6.7, 2.35), (6.7, 0.0), w=1.4)
rect(O2x, O2y, 6.2, 2.5, 7.1, 3.3, w=1.2)
for px in (7.0, 9.2):
    circle(O2x, O2y, px, 5.75, 0.32, stroke=HID, w=1.4, dash="4 3")
# galley (starboard, beyond the cut): counter with sink, stove, cabinets
rect(O2x, O2y, 8.8, 0.0, 10.9, 3.0, stroke=HID, w=1.4, dash="6 4")
rect(O2x, O2y, 9.0, 4.4, 10.9, 5.6, stroke=HID, w=1.2, dash="6 4")
# electrical panel and shelves on the forward bulkhead
rect(O2x, O2y, 4.7, 4.2, 4.95, 5.4, w=1.4)
for y in (3.8, 5.8):
    line(O2x, O2y, (4.6, y), (5.4, y), w=1.2)
# companionway: 3 steps up from the salon sole (0.0) to the wheelhouse sole (2.3)
steps = [(11.0, 0.0), (11.0, 0.77), (11.6, 0.77), (11.6, 1.53), (12.2, 1.53), (12.2, 2.3), (12.8, 2.3)]
path(poly(steps, O2x, O2y, closed=False), w=2.2)
line(O2x, O2y, (12.8, 2.3), (12.8, -0.9), w=1.8)
# people for scale: Brandt seated at the table, Teddy standing at the porthole
person_seated(O2x, O2y, 5.2, 1.5)
person_standing(O2x, O2y, 9.6, 0.0)
dim_v(O2x, O2y, 3.7, 0.0, 6.75, "6'9\"")
# wheelhouse: helm console + wheel, helm chair, electronics, aft wall with door
rect(O2x, O2y, 11.6, 2.3, 12.9, 5.2, stroke=HID, w=1.4, dash="6 4")
circle(O2x, O2y, 12.4, 5.6, 0.7, stroke=HID, w=1.4, dash="6 4")
rect(O2x, O2y, 13.3, 2.3, 13.5, 4.2, stroke=HID, w=1.2, dash="6 4")
rect(O2x, O2y, 13.0, 4.2, 14.4, 4.5, stroke=HID, w=1.2, dash="6 4")
rect(O2x, O2y, 11.7, 6.2, 12.7, 6.9, stroke=HID, w=1.2, dash="6 4")
line(O2x, O2y, (20.5, 8.55), (20.5, 2.3), w=2.4)
path(poly([(20.5, 2.3), (20.5, 8.55)], O2x, O2y, False), w=2.4)
rect(O2x, O2y, 20.4, 2.4, 20.6, 8.0, w=1.0, fill=BG)
line(O2x, O2y, (20.5, 2.3), (20.5, 8.0), w=1.4, dash="10 4")
# below the wheelhouse and the aft deck
rect(O2x, O2y, 14.0, -0.9, 18.5, 1.55, w=2.0)
line(O2x, O2y, (18.5, -0.55), (31.9, -2.35), w=1.6)
line(O2x, O2y, (20.0, 2.3), (20.0, -1.5), w=1.8)
rect(O2x, O2y, 20.4, -0.9, 23.0, 1.6, w=1.8)
line(O2x, O2y, (23.4, 1.85), (23.4, -1.6), w=1.8)
line(O2x, O2y, (30.4, 1.68), (30.4, -1.25), w=1.8)
line(O2x, O2y, (25.0, 1.92), (27.6, 1.85), stroke=DIM, w=3.5)
line(O2x, O2y, (33.6, 1.62), (33.6, -0.95), w=1.8)
rect(O2x, O2y, 29.0, 1.7, 31.2, 3.0, w=1.4)
person_standing(O2x, O2y, 26.5, 1.85)
label(O2x, O2y, (6.7, 2.45), (1.2, 9.4), "SALON: dinette (red bench, table)", FG)
label(O2x, O2y, (9.85, 1.5), (5.0, -6.4), "galley: counter, sink, stove (stbd)")
label(O2x, O2y, (4.82, 4.8), (-1.6, 7.8), "electrical panel, shelves")
label(O2x, O2y, (11.9, 1.2), (9.5, -7.2), "3 steps up to the wheelhouse", FG)
label(O2x, O2y, (8.0, 6.3), (3.0, 10.6), "overhead lamp")
label(O2x, O2y, (13.4, 4.4), (14.0, 10.6), "WHEELHOUSE: helm, chair, electronics", FG)
label(O2x, O2y, (20.5, 5.0), (23.0, 6.8), "aft wall with door to the deck (frame 16)", FG)
label(O2x, O2y, (16.2, 0.4), (16.2, -6.4), "engine")
label(O2x, O2y, (21.7, 0.3), (21.0, -8.0), "fuel")
label(O2x, O2y, (26.9, 0.3), (26.5, -6.4), "fish hold, flush hatch")
label(O2x, O2y, (35.4, 0.3), (34.5, -7.2), "lazarette, steering")
text(tx(O2x, 26.5), ty(O2y, 8.3), "6 ft man", 13, DIM, "middle")

# 3. stern view
O3x, O3y = 2040, 1160
text(1720, 735, "3  STERN VIEW  (looking forward)", 20, FG, weight="bold")
side = lambda pts: [(-x, y) for x, y in pts[::-1]] + pts
path(cr_path(side([(0, -0.9), (3.0, -0.45), (5.4, 0.3), (6.3, 1.8), (6.5, 3.65)]), O3x, O3y), stroke=HID, w=1.2, dash="6 4")
tr = side([(0, -0.6), (4.6, -0.35), (5.35, 0.1), (5.6, 1.6), (5.4, 3.55)])
path(cr_path(tr, O3x, O3y), w=2.6, fill="#14365e")
line(O3x, O3y, (-5.4, 3.55), (5.4, 3.55), w=2.4)
line(O3x, O3y, (-5.55, 3.2), (5.55, 3.2), w=1.6, op=0.8)
line(O3x, O3y, (-6.2, 0), (6.2, 0), stroke=DIM, w=1.4)
line(O3x, O3y, (-5.35, 0.45), (5.35, 0.45), w=1.0, op=0.7)
line(O3x, O3y, (-5.3, 1.5), (5.3, 1.5), stroke=HID, w=1.2, dash="6 4")
rect(O3x, O3y, -0.35, -0.6, 0.35, -4.15, w=2.0, fill="#14365e")
rect(O3x, O3y, -0.14, -1.0, 0.14, -3.85, w=1.6)
circle(O3x, O3y, 0, -2.4, 1.1, stroke=HID, w=1.2, dash="6 4")
# wheelhouse aft wall with door, windows
rect(O3x, O3y, -4.6, 3.55, 4.6, 8.55, w=2.2, fill="#14365e")
rect(O3x, O3y, -5.0, 8.55, 5.0, 8.8, w=2.2)
rect(O3x, O3y, -1.2, 3.55, 1.2, 8.0, w=2.0, fill="#0b2140")
circle(O3x, O3y, 0.9, 5.6, 0.08, w=1.2)
rect(O3x, O3y, -4.0, 6.6, -2.0, 7.9, w=1.6)
rect(O3x, O3y, 2.0, 6.6, 4.0, 7.9, w=1.6)
rect(O3x, O3y, -0.15, 8.8, 0.15, 11.0, w=1.8)
rect(O3x, O3y, -3.6, 8.8, -1.8, 9.6, w=1.4)
rect(O3x, O3y, 1.2, 8.8, 3.0, 9.55, w=1.4)
circle(O3x, O3y, 4.0, 9.15, 0.35, w=1.4)
# salon hidden beyond (forward, below)
rect(O3x, O3y, -3.8, 0.0, 3.8, 6.75, stroke=HID, w=1.2, dash="6 4")
rect(O3x, O3y, -4.5, 1.0, 4.5, 1.25, stroke=PROP, w=2.0, dash="8 5")
for x in (3.3, 3.9):
    line(O3x, O3y, (x, 1.0), (x, -1.8), stroke=PROP, w=1.6, dash="8 5")
for y in (0.4, -0.3, -1.0, -1.7):
    line(O3x, O3y, (3.3, y), (3.9, y), stroke=PROP, w=1.6)
dim_h(O3x, O3y, -6.5, 6.5, -5.2, "beam 13 ft")
label(O3x, O3y, (0.0, 6.6), (-6.6, 10.4), "wheelhouse door (frame 16)", FG, anchor="end")
label(O3x, O3y, (-3.0, 0.6), (-6.6, -2.2), "salon, forward + below", HID, anchor="end")

# 4. lower deck plan
O4x, O4y = 110, 1860
text(O4x, 1500, "4  PLAN: LOWER DECK (salon) + WHEELHOUSE  (bow left, starboard up)", 20, FG, weight="bold")
SH = [(0, 0), (1.5, 2.2), (4, 3.9), (8, 5.3), (12, 6.1), (16, 6.5), (24, 6.45), (32, 6.1), (38, 5.6)]
WLB = [(2.3, 0), (5, 2.6), (8, 3.8), (12, 4.7), (18, 5.2), (28, 5.0), (37.7, 4.6)]
path(cr_path(SH, O4x, O4y) + " " + poly([(38, 5.6), (38, -5.6)], O4x, O4y, False).replace("M", "L", 1) + " " + cr_path([(x, -y) for x, y in SH[::-1]], O4x, O4y).replace("M", "L", 1), w=2.6, fill="#14365e")
path(cr_path(WLB, O4x, O4y), stroke=HID, w=1.0, dash="6 4")
path(cr_path([(x, -y) for x, y in WLB], O4x, O4y), stroke=HID, w=1.0, dash="6 4")
line(O4x, O4y, (0.5, 0), (38, 0), stroke=DIM, w=0.8, dash="12 4 2 4")
text(tx(O4x, 37.0), ty(O4y, 6.7), "STBD", 13, DIM)
text(tx(O4x, 37.0), ty(O4y, -7.3), "PORT", 13, DIM)
# trunk and wheelhouse walls
path(poly([(11.0, 4.2), (5.4, 4.2), (4.6, 3.0), (4.6, -3.0), (5.4, -4.2), (11.0, -4.2)], O4x, O4y, False), w=2.0)
path(poly([(11.0, 4.2), (11.0, 4.6), (20.5, 4.6), (20.5, 1.2)], O4x, O4y, False), w=2.0)
path(poly([(11.0, -4.2), (11.0, -4.6), (20.5, -4.6), (20.5, -1.2)], O4x, O4y, False), w=2.0)
path(f"M{tx(O4x, 20.5):.1f},{ty(O4y, 1.2):.1f} A{2.4 * S:.1f},{2.4 * S:.1f} 0 0 1 {tx(O4x, 22.9):.1f},{ty(O4y, -1.2):.1f}", w=1.0, dash="4 4")
line(O4x, O4y, (20.5, -1.2), (22.9, -1.2), w=1.6)
# salon contents
line(O4x, O4y, (4.6, 3.0), (4.6, -3.0), w=2.0)
path(poly([(4.8, -3.9), (8.6, -3.9), (8.6, -3.2), (5.5, -3.2), (5.5, 0.4), (4.8, 0.4)], O4x, O4y), w=1.8, fill="#3a1c22")
rect(O4x, O4y, 5.7, -3.0, 7.9, -0.8, w=2.0)
rect(O4x, O4y, 8.8, 2.4, 10.9, 4.0, w=1.8)
circle(O4x, O4y, 9.5, 3.2, 0.35, w=1.4)
for cx in (10.2, 10.6):
    circle(O4x, O4y, cx, 3.2, 0.15, w=1.0)
rect(O4x, O4y, 4.7, 0.8, 4.95, 2.8, w=1.4)
for px, s_ in ((7.0, 4.2), (9.2, 4.2), (7.0, -4.2), (9.2, -4.2)):
    circle(O4x, O4y, px, s_, 0.3, w=1.4)
for i in range(3):
    rect(O4x, O4y, 11.0 + i * 0.6, -2.6, 11.6 + i * 0.6, -0.4, w=1.4)
line(O4x, O4y, (12.8, -0.4), (12.8, -2.6), w=1.4)
person = lambda x, s_, n: (circle(O4x, O4y, x, s_, 0.45, stroke=DIM, w=1.4), text(tx(O4x, x), ty(O4y, s_) + 4, n, 11, DIM, "middle"))
person(6.0, -2.2, "B")
person(7.2, 3.0, "T")
# wheelhouse contents
rect(O4x, O4y, 11.6, 1.6, 12.9, 3.8, w=1.6)
circle(O4x, O4y, 13.6, 2.7, 0.55, w=1.6)
rect(O4x, O4y, 11.6, -4.4, 12.6, -2.9, w=1.4)
rect(O4x, O4y, 15.0, -4.5, 17.5, -3.3, w=1.4)
# aft deck
line(O4x, O4y, (25.0, 1.3), (27.6, 1.3), stroke=DIM, w=1.4)
rect(O4x, O4y, 25.0, -1.3, 27.6, 1.3, stroke=DIM, w=1.4)
rect(O4x, O4y, 34.6, -1.0, 36.2, 1.0, stroke=DIM, w=1.4)
rect(O4x, O4y, 29.0, -4.8, 31.2, -3.6, w=1.4)
rect(O4x, O4y, 38.05, -4.5, 40.3, 4.5, stroke=PROP, w=2.0, dash="8 5")
# cameras of Leonard's frames
camera(O4x, O4y, 11.3, -1.6, 0, "frame 06", 12.0, -6.2)
camera(O4x, O4y, 10.0, -0.2, 20, "frame 17", 9.4, -6.2, "end")
camera(O4x, O4y, 13.4, 0.6, 180, "frame 16", 16.0, 1.0)
label(O4x, O4y, (5.1, -3.6), (2.0, -8.2), "red dinette bench", FG, anchor="end")
label(O4x, O4y, (6.8, -1.9), (5.0, -9.2), "table", FG, anchor="end")
label(O4x, O4y, (9.85, 3.6), (7.0, 8.4), "galley: sink + stove", FG)
label(O4x, O4y, (7.0, 4.2), (2.5, 7.6), "portholes, 2 per side", FG, anchor="end")
label(O4x, O4y, (4.82, 1.8), (-0.6, 3.6), "panel", FG, anchor="end")
label(O4x, O4y, (12.1, -1.5), (14.5, -8.2), "steps up", FG)
label(O4x, O4y, (12.25, 2.7), (12.6, 7.6), "helm + wheel", FG)
label(O4x, O4y, (13.6, 2.7), (16.5, 8.4), "helm chair", FG)
label(O4x, O4y, (16.2, -3.9), (18.5, -8.2), "electronics, plotter", FG)
label(O4x, O4y, (21.7, -1.2), (24.0, -9.2), "door to the aft deck", FG)
label(O4x, O4y, (26.3, 0.0), (26.0, 8.4), "fish hold hatch", DIM)
label(O4x, O4y, (35.4, 0.0), (34.0, 8.4), "lazarette hatch", DIM)
text(tx(O4x, 3.0), ty(O4y, -10.4), "B = Brandt at the table, T = Teddy at the porthole (frame 06)", 13, DIM)

# scale bar and title block
sx, sy = 1720, 2230
for i in range(10):
    out.append(f'<rect x="{sx + i * S}" y="{sy}" width="{S}" height="10" fill="{FG if i % 2 == 0 else BG}" stroke="{FG}" stroke-width="1"/>')
text(sx, sy - 8, "0", 13)
text(sx + 5 * S, sy - 8, "5", 13, anchor="middle")
text(sx + 10 * S, sy - 8, "10 ft", 13, anchor="middle")
bx, by = 1790, 110
out.append(f'<rect x="{bx - 20}" y="{by - 50}" width="600" height="560" fill="none" stroke="{FG}" stroke-width="2"/>')
notes = [
    ("MISS ALMA  v2", 30, FG, "bold"),
    ("Wooden Downeast lobster boat, 1960s.", 15, FG, "normal"),
    ("Outside: miss-alma_lobster1977_sd55_b.", 15, FG, "normal"),
    ("Inside: frames 06 + 17 (salon), 16 (wheelhouse).", 15, FG, "normal"),
    ("", 10, FG, "normal"),
    ("LOA 38 ft    beam 13 ft    draft 4 ft", 16, FG, "bold"),
    ("Design blueprint for previz. NOT measured:", 15, DIM, "normal"),
    ("proportions read from the images and typical", 15, DIM, "normal"),
    ("36-40 ft lobster boats.", 15, DIM, "normal"),
    ("", 10, FG, "normal"),
    ("White      the boat", 15, FG, "normal"),
    ("Orange --  PROPOSED for the screenplay;", 15, PROP, "normal"),
    ("           cameras of Leonard's frames", 15, PROP, "normal"),
    ("Blue --    hidden or beyond the cut", 15, HID, "normal"),
    ("", 10, FG, "normal"),
    ("Salon: sole at the waterline, 6'9\" headroom", 14, DIM, "normal"),
    ("under the trunk cabin (roof raised to fit).", 14, DIM, "normal"),
    ("Route out: salon > 3 steps up > wheelhouse", 14, DIM, "normal"),
    ("> door in the aft wall > aft deck.", 14, DIM, "normal"),
]
yy = by
for s_, sz, c, wt in notes:
    text(bx, yy, s_, sz, c, weight=wt)
    yy += sz + 12

out.append("</svg>")
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "miss-alma_blueprint_v2.svg"), "w") as f:
    f.write("\n".join(out))
print("ok")
