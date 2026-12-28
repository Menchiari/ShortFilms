"""Animatic v7: the staging of draft 17, one function per shot. Each returns (camera, props, stains[, sun]) at time t.
Rules (Leonard): start, middle, end; eyelines first; people enter from somewhere; blobs bend with what happens to the body; the camera has weight."""
from gray7 import *
R, T, B = "RAY", "TEDDY", "BRANDT"; BLACK, ORANGE, STEEL, BONE, WOOD = (.055, .058, .062), (.95, .36, .04), (.55, .56, .58), (.80, .76, .62), (.42, .33, .22); BLOOD, DRY = (.30, .02, .02), (.085, .02, .018)
def smooth(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)
def cam(K, t, **kw): v = key([(q[0], [*q[1], *q[2], q[3]]) for q in K], t); return camera(v[:3], v[3:6], v[6], **kw)
def bale(p, y=0, pi=0, r=0, top=False):
    M = rot(y, pi, r); p = np.array(p, float); g = [Prop([bx(p, (2.4, 1.7, 1.3), .2, y, pi, r)], BLACK)]
    for q in (-.6, .6): g.append(Prop([bx(p + M @ (q, 0, 0), (.16, 1.74, 1.34), .03, y, pi, r)], (.33, .33, .30)))
    if top: a, b = p + M @ (-.45, 0, .82), p + M @ (.45, 0, .82); g += [Prop([cap(a, b, .13)], (.02, .02, .022)), Prop([cap(b, b + M @ (.05, 0, 1.25), .022)], STEEL)]
    return g
def deck_bales(): return bale((39, -.9, 1.95), 5) + bale((39.1, 1.0, 1.95), -7) + bale((39, .05, 3.25), 14, top=True)
def floaty(p, t): p = np.array(p, float) + (0, 0, .05 * math.sin(2.2 * t)); return [Prop([cap(p + (0, 0, -.12), p + (0, 0, .22), .17)], ORANGE), Prop([cap(p + (0, 0, -.2), p + (.05, 0, -.75), .035)], STEEL), Prop([cap(p + (0, 0, -.2), p + (-.12, .05, -.7), .035)], STEEL)]
def gun(p, d): p, d = np.array(p, float), unit(d); g = Prop([cap(p, p + d * .62, .055), cap(p, p + (0, 0, -.32), .06)], (.02, .02, .022)); g.held, g.at = True, p; return g
def knife(p, d, n=.75): p, d = np.array(p, float), unit(d); return [Prop([cap(p, p + d * n, .045, .012)], (.85, .86, .88)), Prop([cap(p - d * .4, p, .06)], (.02, .02, .022))]
def stain(pts, z, r, c=BLOOD, k=1.): return [((a[0], a[1], b[0], b[1], z, r), c, k) for a, b in zip(pts, pts[1:] or pts)]
def bubbles(*a, **k): return []                                                 # cut: positions only
def bills(*a, **k): return []                                                 # cut: positions only
# ------------------------------------------------------------------ SH010 one shot: wide on the drop, the diver comes down, the knife, up with the bales
C10 = np.array((56., 6., -40.1))
def s010(t):
    cut = 13.6; up = max(0, t - cut); z = np.interp(up, [0, .5, 1.2, 6], [0, .9, 3.4, 27.5]); lz = -36.2 + z; dr = np.array((-.55 * up, .15 * up, 0)); base = np.array((56, 6, lz)); sp = 7 * up; saw = math.sin(2 * math.pi * 1.45 * t) if 7.6 < t < cut else 0; cutz = -38.15
    g = bale(base + dr + (-.05, -.85 - .12 * up, 0), 5 + sp, 3 * up) + bale(base + dr + (0, .9 + .14 * up, .05 * up), -6 - .6 * sp, 0, 3 * up) + bale(base + dr + (0, .05, 1.35 + .35 * up), 12 + .5 * sp, -2.5 * up, 0, True)
    g.append(Prop([bx(C10 + (0, 0, .3), (1.3, .7, .65), .05)], (.60, .59, .56))); rb = base + dr + (0, 0, -.65)
    if up <= 0: g.append(Prop([cap(C10 + (0, 0, .6), rb, .075)], BONE))
    else:
        w = .45 * math.exp(-up * .5); q = [rb, rb + (w * math.sin(9 * up), .1, -.6), rb + (-w * math.sin(9 * up + 1), 0, -1.2)]; g.append(Prop([cap(q[0], q[1], .07), cap(q[1], q[2], .07)], BONE, .05)); e = C10 + (0, 0, .6); g.append(Prop([cap(e, e + (.15, .25, .9 * math.exp(-up)), .07), cap(e + (.15, .25, .9 * math.exp(-up)), e + (.5, .35, .15), .07)], BONE, .05))
    if 9 < t < cut + .3:                                                      # strands that have already let go
        for i in range(int(min(5, (t - 8.6) / 1.0))): a = i * 1.3; p = np.array((56 + .07 * math.cos(a), 6 + .07 * math.sin(a), cutz)); g += [Prop([cap(p, p + (.22 * math.cos(a), .22 * math.sin(a), .16), .018)], BONE), Prop([cap(p, p + (.20 * math.cos(a + .5), .20 * math.sin(a + .5), -.14), .018)], BONE)]
    grip = (56.0, 6.06, cutz - .42); hk = np.array((56.05 + .20 * saw, 6.52, cutz + .02)); K = [(0, (47, 9.5, -9), 330, "DOWN"), (2.8, (52.5, 10.2, -23), 325, "DOWN"), (5.2, (56, 10.0, -35.5), 300, "RISE"), (6.8, (56.1, 8.25, -39.95), 268, "KNEEL"), (14.3, (56.1, 8.25, -39.95), 268, "KNEEL"), (16.0, (56, 8.0, -36), 262, "RISE"), (20, (53.6, 7.3, -21), 240, "RISE")]
    arms = [grip, hk] if 6.9 < t < 13.9 else []; b = who(B, K, t, arms, label=t < 7.5 or t > 15); g.append(b)
    if 6.9 < t < 14.2: g += knife(hk + (.04, -.12, 0), (.35, -1, .02), .62)
    tk = b.n[1] + (b.n[1] - b.n[2]) * .1 + np.cross(b.n[1] - b.n[2], (math.sin(4.7), 0, 0)) * 0; bk = unit(np.cross(np.cross(b.n[1] - b.n[2], (0, -1, .01)), b.n[1] - b.n[2])) * -.62 if abs(unit(b.n[1] - b.n[2])[1]) < .9 else np.array((0, 0, .6)); g.append(Prop([cap(b.n[1] + bk, b.n[2] + bk, .27)], (.72, .72, .70)))
    for i in range(6): g += bubbles(b.n[0] + (0, 0, .5), t, 1.5 + i * 3.1, 7, 3.4, 3.5, .3)
    cz = key([(13.7, (-38.2,)), (15.6, (-33,)), (19.5, (-15,))], t)[0]; cx = key([(13.7, (56,)), (19.5, (53.8,))], t)[0]
    c = cam([(0, (71, 20, -36.6), (56, 6.6, -33.2), 26), (3.0, (69.5, 18.6, -36.8), (56, 6.8, -34.2), 26), (8.6, (59.4, 9.6, -37.5), (56, 6.4, -38.2), 30), (12.4, (58.0, 8.1, -37.9), (56, 6.25, -38.15), 36), (13.71, (58.0, 8.1, -37.9), (56, 6.25, -38.1), 36), (19.5, (59.8, 9.5, -36.8), (cx, 6.6, cz), 26)], t) if t < 13.7 else cam([(13.7, (58.0, 8.1, -37.9), (56, 6.25, -38.1), 36), (14.4, (58.7, 8.5, -37.8), (55.9, 6.3, -35.6), 30), (15.5, (59.2, 9.0, -37.6), (55.6, 6.3, -32.0), 27), (19.5, (60.4, 9.8, -37.2), (53.6, 6.6, -17), 24)], t)
    return c, g, []
def s015(t):
    g = [who(R, [(0, (23.5, 1.6, 9.23), 60, "STAND")], t)]
    for i, (t0, x, y) in enumerate(((.3, 54, 4.6), (1.3, 56.6, 3.0), (2.3, 59, 5.0))):
        z = key([(t0, (-3,)), (t0 + .6, (1.0,)), (t0 + 1.4, (.1,)), (t0 + 2.2, (.3,))], t)[0]
        if i == 0: q = key([(2.8, (x, y, z)), (4.6, (51.2, 3.4, .6)), (6, (48.8, 3.2, 3.8))], t); g += bale(q, 20, 25 * smooth((t - 4.4) / 1.4))
        else: g += bale((x, y, z), 30 * i + 4 * t)
    hook = key([(0, (50.5, 3.4, 4)), (2.6, (53, 4.2, 1.2)), (4.6, (50.6, 3.4, 1.6)), (6, (48.6, 3.2, 4.9))], t); m = who(T, [(0, (46.4, 3, 1.3), 5, "LEAN"), (2.6, (46.7, 3, 1.3), 5, "BEND"), (6, (46.0, 3, 1.3), 5, "STAND")], t, [hook + (np.array((46.8, 3, 5)) - hook) * .4]); g += [m, ]
    return camera((38, 118, 2.1 + .35 * math.sin(.9 * t)), (31, 0, 8.6 + .5 * math.sin(.9 * t + .5)), 52, roll=.6 * math.sin(.7 * t)), g, []
# ------------------------------------------------------------------ SH020 one shot: Ray over his deck, dolly to his face, pan with him to the radio
def s020(t):
    K = [(0, (30.0, -1.2, 9.23), -8, "LEAN"), (8.6, (30.0, -1.2, 9.23), -8, "LEAN"), (9.8, (29.5, -1.0, 9.23), 90, "STAND"), (10.8, (27.6, -.4, 9.23), 172, "STAND"), (13.2, (21.7, 1.2, 9.23), 186, "STAND"), (19.6, (21.7, 1.2, 9.23), 186, "STAND"), (20.5, (21.7, 1.2, 9.23), 40, "STAND"), (22.4, (21.7, 1.2, 9.23), 40, "STAND"), (24, (21.7, 1.2, 9.23), 170, "LOOKDOWN")]
    mic = (19.6, .9, 13.6); a = [mic] if 13 < t < 14 else [np.array((21.2, .9, 14.0)) if t < 20 else np.array((21.9, 1.9, 13.9))] if 14 <= t < 23 else [mic] if t >= 23 else [(31.0, -1.9, 12.0)] if t < 8.8 else []
    g = [who(R, K, t, a)]; g += bale((39, -.9, 1.95), 5) + bale((39.1, 1.0, 1.95), -7) if t > 0 else []
    q = key([(0, (42.4, .6, 4.6)), (1.0, (41, .3, 4.6)), (1.7, (39, .05, 3.25))], t); g += bale(q, 14, 0, 0, True); g.append(who(T, [(0, (43.6, .8, 1.3), 180, "BEND"), (1.7, (42.4, .6, 1.3), 180, "BEND"), (2.8, (42.8, .8, 1.3), 185, "STAND"), (4.6, (42.8, .8, 1.3), 185, "STAND"), (5.4, (42.8, .8, 1.3), 190, "LOOKUP"), (24, (42.8, .8, 1.3), 190, "LOOKUP")], t, [q + (.8, 0, .2)] if t < 1.7 else [(41.7, 1.4, 5.6)] if 2.6 < t < 3.9 else []))
    g.append(who(B, [(0, (45.6, 4.4, 1.3), 200, "FLOORSIT")], t))
    st = stain([(39 - 1.2, 1.9), (40.6, 2.6)], 1.3, .25 + .9 * smooth((t - 1.5) / 5), (.20, .14, .08), .8)
    if t < 9.4: c = cam([(0, (25.2, -3.9, 14.8), (36.0, .9, 11.5), 21), (3.2, (25.2, -3.9, 14.8), (36.0, .9, 11.5), 21), (8.0, (30.5, -4.6, 14.3), (30.1, -1.2, 14.1), 26), (9.4, (30.5, -4.6, 14.3), (30.1, -1.2, 14.1), 26)], t)
    else:
        q = key([(9.4, (30.1, -1.2, 14.1)), (10.8, (28.0, -.6, 14.1)), (13.4, (21.6, .9, 13.9)), (24, (21.6, .9, 13.9))], t); c = camera((30.5, -4.6, 14.3), q, key([(9.4, (26,)), (13.4, (32,)), (20, (34,))], t)[0])
    return c, g, st
# ------------------------------------------------------------------ SH030 the plan
def table(t, red=1.): return [Prop([bx((20.9, -1.75, 4.75), (.32, .24, .62), .04)], (.05, .05, .055)), Prop([cap((20.9, -1.68, 5.05), (20.9, -1.66, 5.75), .025)], (.05, .05, .055)), Prop([cap((20.86, -1.90, 4.93), (20.87, -1.90, 4.93), .045)], (1.0 * red + .12, .05, .04), glow=True)]
def plan(t, bk, tk, gunp=True):
    dry = 0; h = np.array((19.55 + dry, -1.0, 6.0)); g = table(t) + [who(B, bk, t, [h, h + (.25, .1, .05)]), who(T, tk, t)]
    if gunp: g.append(gun(h + (-.05, -.15, .05), (1, -.25, .1)))
    return g
def s030a(t):
    g = plan(t, [(0, (19.0, -.2, 2.35), 325, "LOOKDOWN")], [(0, (23.7, -.1, 2.35), 180, "STAND")]); return cam([(0, (21.6, -5.35, 5.7), (21.35, .6, 6.15), 17.5), (15, (21.6, -5.2, 5.7), (21.35, .6, 6.15), 17.5)], t), g, []
def s030b(t):
    g = plan(t, [(0, (19.0, -.2, 2.35), 345, "LOOKDOWN"), (6.0, (19.0, -.2, 2.35), 345, "LOOKDOWN"), (6.6, (19.0, -.2, 2.35), 350, "STAND"), (8.6, (19.0, -.2, 2.35), 350, "STAND"), (9.3, (19.0, -.2, 2.35), 345, "LOOKDOWN")], [(0, (22.3, -.1, 2.35), 180, "STAND")])
    return cam([(0, (24.0, -1.65, 7.5), (19.2, -.3, 7.35), 32), (11, (23.6, -1.55, 7.5), (19.2, -.3, 7.4), 36)], t), g, []
def s030c(t):
    g = plan(t, [(0, (19.0, -.2, 2.35), 325, "LOOKDOWN"), (.6, (19.0, -.2, 2.35), 325, "LOOKUP"), (6.5, (19.0, -.2, 2.35), 325, "LOOKUP")], [(0, (23.7, -.1, 2.35), 180, "STAND"), (.7, (23.7, -.1, 2.35), 180, "LOOKUP"), (4.9, (23.7, -.1, 2.35), 180, "LOOKUP"), (5.4, (24.4, .4, 2.35), 330, "STAND"), (6.6, (27.4, -1.4, 2.35), 330, "STAND")]); return camera((21.6, -5.2, 5.7), (21.35, .6, 6.15), 17.5), g, []
def s035(t):
    k = np.array((18.3, .25, 13.2)); off = np.array((1.0, 1.2, -1.1)); h = key([(0, k + off), (1.2, k), (2.0, k), (2.9, k + (.4, .15, .3)), (3.8, k + (.4, .15, .3)), (5, k + off)], t); on = t < 1.9; g = []
    if t > 1.0: g += [Prop([cap(h + (-.08, -.12, -.02), h + (-.08, -.12, -.36), .09)], ORANGE)]
    for i in range(3): q = np.array((17.95, -1.45 + .27 * i, 13.36)); g.append(Prop([cap(q, q + (.02, 0, 0), .08)], (1.0, .85, .35) if on else (.10, .10, .10), glow=on))
    return camera((19.9, 1.5, 14.0), (17.2, -.55, 12.95), 38), g, []
# ------------------------------------------------------------------ SH040 the count
RY = (41.2, -5.2, 1.3)
def s040a(t):
    K = [(0, (31.0, -5.2, 8.0), 0, "STAND"), (2.2, (34.4, -5.2, 1.3), 0, "STAND"), (4.2, (39.6, -5.0, 1.3), 5, "STAND"), (5.0, RY, 62, "STAND"), (7.6, RY, 62, "STAND"), (8.2, RY, 62, "LOOKDOWN"), (11.2, RY, 62, "LOOKDOWN"), (11.7, RY, 62, "STAND"), (13.6, RY, 62, "STAND"), (14.2, RY, 62, "LOOKDOWN"), (19, RY, 62, "LOOKDOWN")]; e = key([(4.4, (42.0, 1.4, 5.0)), (5.6, (41.9, -2.0, 5.3)), (6.6, (41.6, -3.7, 5.2))], t); f = (34.4 + 0, -5.9, 3.9)
    g = [who(R, K, t, [e] if t > 5.4 else [])] + deck_bales(); T0_ = [(0, (43.0, 2.2, 1.3), 215, "STAND"), (15.2, (43.0, 2.2, 1.3), 215, "STAND"), (16.2, (43.0, 2.9, 1.3), 120, "LOOKDOWN"), (18.6, (42.4, 5.2, 1.3), 70, "LOOKDOWN")]; lip = [(43.2, 4.2, 6.2), (42.5, 3.9, 6.2)] if t > 16.4 else [e] if t < 6 else []; g.append(who(T, T0_, t, lip if t < 6 or t > 16.4 else []))
    if t > 14.0: g.append(who(B, [(14.0, (24.5, -1.75, 2.35), 0, "STAND"), (15.6, (28.8, -1.75, 2.35), 0, "STAND"), (16.5, (31.0, -2.1, 1.3), -4, "STAND"), (19, (35.0, -3.7, 1.3), -10, "STAND")], t))
    return cam([(0, (46.7, .9, 6.1), (40.4, -1.0, 6.1), 21), (4, (46.7, .9, 6.1), (40.6, -.9, 5.7), 21), (19, (46.5, .8, 6.0), (40.6, -.9, 5.6), 21)], t), g, []
def s040b(t):
    K = [(0, RY, 62, "LOOKDOWN"), (.9, RY, 62, "LOOKDOWN"), (1.3, RY, 66, "STAND"), (1.8, RY, 70, "STAND"), (2.45, RY, 150, "STAND"), (2.62, RY, 172, "STAND"), (3.0, (41.6, -5.7, 1.9), 185, "SITRAIL"), (3.5, (41.8, -7.1, 4.3), 80, "TIP"), (3.95, (41.9, -9.6, 1.6), 80, "FOLD"), (4.3, (42.0, -10.3, -4), 80, "FOLD")]; e = (41.9, -4.0, 4.9); g = deck_bales()
    if t < 4.3: g.append(who(R, K, t, [e] if t < 2.2 else []))
    g.append(who(B, [(0, (35.0, -3.7, 1.3), -12, "STAND"), (1.4, (36.6, -4.6, 1.3), -8, "STAND"), (4.8, (36.6, -4.6, 1.3), -8, "STAND")], t, [(39.2, -5.0, key([(1.6, (3.4,)), (2.2, (4.7,)), (2.72, (4.7,)), (2.8, (5.0,)), (3.2, (4.7,))], t)[0])] if t > 1.5 else []))
    if t > 1.5: h = np.array((38.9, -5.0, key([(1.6, (3.4,)), (2.2, (4.7,)), (2.72, (4.7,)), (2.8, (5.0,)), (3.2, (4.7,))], t)[0])); g.append(gun(h, (1, -.1, -.12)))
    if 2.70 < t < 2.80: g.append(Prop([cap((39.7, -5.1, 4.65), (40.3, -5.15, 4.55), .20, .05)], (1, .95, .7), glow=True))
    return camera((42.6, 3.9, 5.7), (39.6, -5.2, 4.5), 23), g, []
def s040c(t):
    g = [who(B, [(0, (37.2, -5.2, 1.3), 330, "STAND"), (1.4, (40.4, -5.9, 1.3), 300, "LEAN")], t, [(41.3, -8.2, 4.8)] if t > .9 else []), who(T, [(0, (42.6, 1.5, 1.3), 270, "STAND"), (1.9, (43.6, -5.6, 1.3), 270, "LEAN")], t)]
    if t < .95: g.append(who(R, [(0, (41.8, -7.3, 4.5), 80, "TIP"), (.45, (41.9, -9.5, 2.2), 78, "FOLD"), (.95, (42.0, -10.4, -3.6), 78, "FOLD")], t))
    if t > .9: g.append(gun((41.3, -8.0, 4.75), (.15, -.8, -1)))
    return camera((49.5, -24, 1.7 + .12 * math.sin(1.7 * t)), (41.8, -8.6, 2.6), 27, roll=1.2 * math.sin(1.2 * t)), g + bills(t, 0, (41.8, -8.0, 4.8), 16), []
# ------------------------------------------------------------------ SH050 the keys
def trail(*a, **k): return []                                                 # cut: positions only
def s050a(t):
    K = [(0, (41.9, -10.2, -1.0), 80, "FOLD"), (1.4, (42.0, -10.0, -5.6), 85, "FOLD"), (3.0, (42.2, -9.8, -7.4), 100, "FOLD"), (4.4, (42.4, -8.6, -7.2), 120, "SWIM"), (6.6, (44.2, -4.2, -5.6), 60, "SWIM"), (9.0, (47.6, -1.4, -5.4), 20, "SWIM"), (11, (50.8, -.6, -3.4), 5, "RISE")]; b = who(R, K, t, []); g = [b] + trail(K, t) + bubbles((41.9, -10.1, -2.5), t, .1, 18, 1.5, 3, .8) + bubbles(b.n[0], t, 5, 8) + bubbles(b.n[0], t, 8, 6); g += bills(0.9 + t * .15, 0, (42, -9.6, -1.6), 9, -9)
    p = key([(0, (42.0, -10.0, -3.6)), (3, (42.2, -9.6, -6.2)), (5.5, (43.2, -6.2, -5.4)), (9, (47.6, -1.6, -4.6)), (11, (50.6, -.6, -2.8))], t); return cam([(0, (47.0, -23, -7.6), p, 24), (4, (48.6, -21.5, -8.2), p, 24), (11, (57.6, -11.5, -6.0), p, 24)], t, roll=3 * math.sin(.5 * t)), g, []
def s050b(t):
    g = [who(R, [(0, (51.0, -.9, -5.9), 5, "RISE"), (1.4, (51.5, -.9, -4.62), 5, "STAND"), (14, (51.5, -.9, -4.62), 5, "STAND")], t, [(52.6, -.9, key([(8.8, (-.8,)), (10.4, (-.12,)), (12, (-.12,))], t)[0])] if t > 8.8 else [])]
    if t < 9.6: g.append(who(B, [(0, (46.2, -2.6, 1.3), 10, "LEAN"), (5.6, (46.2, -2.6, 1.3), 10, "STAND"), (6.4, (45.8, -2.2, 1.3), 150, "STAND"), (9.6, (34.5, 4.8, 1.3), 170, "STAND")], t, [(46.6, .6, 4.9)] if 4.8 < t < 6 else []))
    g.append(who(T, [(0, (45.6, 1.6, 1.3), 10, "STAND"), (6.0, (45.6, 1.6, 1.3), 330, "STAND"), (7.2, (47.4, 2.7, 1.3), 0, "STAND"), (8.6, (49.9, 2.4, .70), 0, "STAND"), (9.6, (50.0, 1.4, .70), 0, "LOOKUP")], t, [(50.6, 2.2, 3.1)] if t > 8.6 else [(46.7, .7, 4.9)] if 5 < t < 6 else []));
    if t > 5.4: g.append(gun((46.7, .7, 4.9) if t < 6 else key([(6, (46.7, .7, 4.9)), (8.6, (50.8, .6, 4.0))], t), (1, 0, -.6)))
    if t > 10.2: g += floaty((52.75 + .10 * max(0, t - 12), -1.0, -.02), t)
    zc = .14 * math.sin(1.1 * t); return cam([(0, (62.5, -5.4, 1.5 + zc), (49.5, .2, 3.3), 27), (4.5, (62.5, -5.4, 1.5 + zc), (49.5, .2, 3.3), 27), (10.2, (56.6, -2.9, .62 + zc * .3), (51.4, -.5, .75), 29), (14, (56.2, -2.7, .60 + zc * .3), (51.4, -.6, .65), 29)], t, roll=1.0 * math.sin(.8 * t)), g, []
def s050c(t):
    fl = key([(0, (53.0, -1.2, .05)), (1.0, (53.5, -1.5, .1)), (10.5, (54.9, -2.6, .1))], t); K = [(0, (50.0, 1.4, .70), 340, "STAND"), (1.0, (50.0, 1.4, .70), 325, "LOOKDOWN"), (1.6, (50.0, 1.4, .70), 170, "STAND"), (3.2, (50.0, 1.4, .70), 170, "STAND"), (4.2, (50.0, 1.4, .70), 325, "LOOKDOWN"), (5.4, (50.3, 1.2, .70), 325, "KNEEL"), (6.6, (50.3, 1.0, .72), 322, "BELLY"), (8.9, (50.7, .7, .72), 322, "BELLY"), (9.5, (51.6, .0, .55), 322, "OVER"), (10.3, (53.0, -1.1, -3.4), 322, "DOWN")]
    a = [(50.6, 2.3, 3.0), (51.0, .6, 3.6)] if t < 4.4 else [key([(6.4, (53.0, -1.0, .8)), (8.6, (54.0, -1.75, .32)), (8.9, (53.8, -1.7, .2)), (9.6, (54.0, -1.9, -2))], t)] if t > 6.2 else []; g = floaty(fl, t)
    if t < 10.3: g.append(who(T, K, t, a))
    g.append(gun((51.0, .6, 3.6) if t < 4.6 else key([(4.6, (51.0, .6, 3.6)), (6.2, (50.6, 2.4, .82))], t), (1, -.2, -.3) if t < 6 else (.4, 1, 0)))
    return cam([(0, (58.2, 6.2, 5.4), (51.4, -.2, 2.9), 21), (4.4, (58.2, 6.2, 5.4), (51.4, -.2, 2.9), 21), (7.5, (57.6, 3.8, 3.3), (52.5, -.6, .9), 26)], t, roll=.8 * math.sin(.9 * t)), g, []
def s050d(t):
    st = 1 - smooth((t - 8.2) / 1.6); w = lambda p, a, f=0: 0.; RP = [(0, (52.0, -.8, -3.6), 20, "RISE"), (1.2, (52.0, -.3, -4.6), 25, "CLUTCH"), (3.6, (51.8, .2, -5.4), 40, "CLUTCH"), (5.0, (51.7, .8, -4.9), 60, "CLUTCH"), (11, (51.7, .8, -5.0), 60, "CLUTCH"), (13, (51.6, .9, -4.4), 60, "RISE")]; TP = [(0, (54.4, -2.2, -2.2), 200, "DOWN"), (1.2, (53.3, -1.2, -4.2), 200, "CLUTCH"), (3.6, (53.0, -.6, -4.2), 215, "CLUTCH"), (5.0, (52.8, -.1, -4.8), 230, "CLUTCH"), (8.4, (52.8, -.1, -4.8), 230, "CLUTCH"), (10, (52.8, -.1, -4.9), 230, "LIMP"), (11, (53.0, -.2, -5.2), 230, "LIMP"), (14, (54.6, -1.0, -11.5), 250, "LIMP")]
    j = lambda K, a: [(q[0], np.array(q[1]) + (w(.62, a), w(.8, a, 1), w(.7, a * .8, 2)), q[2] + w(.9, 60 * a), q[3]) for q in K]; lad_ = np.array((51.4, 2.2, -2.4)); tb = who(T, j(TP, .16), t, [(51.9, .1, -5.2 + w(.5, .3))] if 1 < t < 4.6 else [(52.4 + w(.45, .5), 1.0, -3.4 + w(.5, .5))] if t < 8.6 else []); rb = who(R, j(RP, .10), t, [tb.n[1]] + ([lad_] if 4.4 < t < 11.2 else [])); g = [rb, tb] + bubbles(rb.n[0], t, 2.6, 14, 2.4, 2.5, .3) + bubbles(tb.n[0] + (0, 0, .3), t, 6.6, 26, 2.2, 3, .5) + trail([(0, (51.9, -.5, -5.6)), (14, (52.0, -.2, -5.4))], t, 8)
    g += floaty(key([(0, (54.6, -2.8, -.1)), (14, (66, -9, -.1))], t), t); c = cam([(0, (59.0, 5.2, -5.0), (52.6, -.4, -3.4), 22), (6, (57.6, 4.4, -5.0), (52.4, -.1, -3.9), 24), (10, (56.9, 4.0, -4.6), (52.4, -.1, -3.9), 25), (14, (58.4, 5.2, -4.3), (53.0, -.4, -5.0), 18)], t, roll=5 + 3 * math.sin(.6 * t)); return c, g, []
# ------------------------------------------------------------------ SH060 hide and seek
PATH = [(48.2, 2.7), (45.6, 1.2), (43.6, -2.2), (42.0, -4.0)]; HID = (41.6, -3.9, 1.3)
def s060a(t):
    K = [(0, (50.3, 2.7, .75), 180, "BELLY"), (1.6, (47.6, 2.5, 1.35), 195, "CRAWL"), (3.2, (44.6, -.6, 1.3), 225, "CRAWL"), (4.6, (42.6, -3.6, 1.3), 200, "CRAWL"), (5.4, HID, 182, "BELLY"), (13, HID, 182, "BELLY")]; a = key([(0, (47.6, 2.4, 1.6)), (2, (45.4, 1.2, 1.5)), (5.4, (39.4, -4.4, 1.6))], t); g = deck_bales() + [who(R, K, t, [a]), gun(a, (-1, .1, .1))]
    if t > 4.9:
        BK = [(4.9, (26.0, 6.9, 5.2), 0, "STAND"), (6.0, (29.6, 6.0, 1.9), 0, "STAND"), (7.6, (34.5, 4.4, 1.3), 0, "STAND"), (8.6, (35.6, 4.2, 1.3), 0, "STAND"), (9.4, (35.8, 4.2, 1.3), 0, "LOOKDOWN"), (10.4, (35.8, 4.2, 1.3), 0, "BEND"), (11.2, (36.2, 4.2, 1.3), 0, "STALK"), (13, (38.6, 4.4, 1.3), 0, "STALK")]; tp = key([(9.4, (0, 0, 0)), (10.3, (0, 0, 1))], t)[2]; b = who(B, BK, t, [(39.4, 4.6, 3.3)] if t > 11.4 else []); g.append(b); q = b.n[1] * (1 - tp) + np.array((36.9, 5.3, 2.4)) * tp + (0, .75 * (1 - tp), .3 * (1 - tp)); g.append(Prop([cap(q + (0, 0, -.8), q + (0, 0, .8), .33)], (.72, .72, .70)))
        if t > 11.4: g += knife(b.n[1] + (1.9, .5, -.6), (1, 0, -.1))
    n = min(3, max(0, (t - .6) / 1.5)); pts = [PATH[0]] + [tuple(np.array(PATH[i]) + (np.array(PATH[i + 1]) - PATH[i]) * min(1, max(0, n - i))) for i in range(3) if n > i]; return cam([(0, (47.2, -5.9, 5.0), (39.6, .9, 2.9), 19), (13, (47.0, -5.8, 4.7), (39.0, .8, 3.1), 20)], t), g, stain(pts, 1.3, .30)
def s060b(t):
    b = who(B, [(0, (37.6, 5.6, 1.3), 340, "STALK"), (1.0, (39.8, 4.6, 1.3), 335, "STALK"), (2.2, (41.6, 3.4, 1.3), 320, "STALK"), (3.6, (41.9, 3.2, 1.3), 300, "STALK"), (4.6, (40.8, 4.0, 1.3), 190, "STALK"), (5.8, (36.0, 5.8, 1.3), 190, "STALK")], t, label=False); return camera((43.7, -4.6, 1.78), (41.2, 2.6, 2.05), 34, roll=-4), deck_bales() + [b, who(R, [(0, (43.9, -3.6, 1.3), 100, "BELLY")], t, label=False)][:1], stain(PATH, 1.3, .30)
def s060c(t):
    K = [(0, HID, 182, "BELLY"), (1.5, HID, 182, "BELLY"), (2.2, HID, 0, "BACK"), (9.4, HID, 0, "BACK"), (10.8, HID, 20, "SIDE"), (12, HID, 20, "SIDE")]; aim = key([(1.5, (39.0, -4.2, 1.6)), (2.2, (39.6, -4.4, 3.9)), (8.6, (39.6, -5.0, 3.9)), (10.2, (40.2, -5.4, 1.45))], t); d = np.array((-1.0, -.4, .7)) if t < 9 else np.array((-1, -.4, .1)); r = who(R, K, t, [aim]); g = deck_bales() + [r, gun(aim, d)]
    if 1.0 < t < 9.2: g.append(who(B, [(1.0, (35.2, .4, 1.3), 330, "STALK"), (1.9, (36.3, -2.6, 1.3), 320, "STALK"), (2.5, (36.9, -3.7, 1.3), 330, "STALK"), (2.75, (36.9, -3.8, 1.3), 335, "STALK"), (3.4, (36.6, -5.8, 1.9), 40, "STAND"), (4.0, (36.6, -6.7, 4.25), 55, "SITRAIL"), (7.55, (36.6, -6.7, 4.25), 55, "SITRAIL"), (8.1, (36.6, -7.5, 4.5), 70, "TIP"), (8.9, (36.6, -10.0, -3.5), 75, "FOLD")], t, [(38.2, -3.7, 5.3)] if t < 2.8 else [(36.9, -5.9, 5.4)] if 4.4 < t < 7.4 else []))
    if t < 2.85: g += knife((38.4, -3.7, 5.4), (.8, -.2, -.8)) if t > 1.6 else []
    else: g += knife(key([(2.85, (38.4, -3.9, 5.0)), (3.4, (37.8, -4.6, 1.42))], t), (.8, .4, -.02))
    for f in (2.72, 7.5):
        if f < t < f + .09: g.append(Prop([cap(aim + unit(d) * .7, aim + unit(d) * 1.3, .22, .05)], (1, .95, .7), glow=True))
    return camera((46.6, -5.4, 2.7), (38.2, -4.5, 3.7), 22), g, stain(PATH, 1.3, .30)
# ------------------------------------------------------------------ SH070 noon
POOL = [(43.0, -4.1), (41.4, -4.4), (40.0, -4.6)]; LIE = (41.6, -4.0, 1.3)
def s070a(t):
    k = smooth(t / 7.2); sun = (.35 - .25 * k, .85 - .78 * k, .32 + .62 * k); g = deck_bales() + [who(R, [(0, LIE, 175, "SIDE")], t), gun((39.3, -5.0, 1.42), (-1, -.4, 0))]
    wet = [((44.5 - 1.5 * i, -4.6 + 1.3 * j, 44.5 - 1.5 * i + .8, -4.4 + 1.3 * j, 1.3, 1.15 * (1 - k))) for i in range(4) for j in range(3)]; c = tuple(np.array(BLOOD) + (np.array(DRY) - BLOOD) * k); return cam([(0, (39.6, -.6, 31), (39.6, -.6, 1.3), 34), (8, (40.4, -1.8, 24), (40.4, -1.8, 1.3), 34)], t, up=(0, 1, 0)), g, [(w, (.30, .30, .31), .7) for w in wet if w[5] > .05] + stain(PATH, 1.3, .28, c) + stain(POOL, 1.3, .62, c), sun
FACE = np.array((39.85, -4.3, 1.74))
def s070b(t):                                                               # extreme close-up: the end of the plain shape on the deck, the dried blood under it, then it comes up
    lift = smooth((t - 4.6) / .8) * .10 + smooth((t - 6.0) / .7) * .55; g = [Prop([cap(FACE + (0, 0, lift), FACE + (2.4, .35, 0), .42, .6)], COL[R]), Prop([cap(FACE + (-.06 + .12 * i, -.14, -.31 + lift), FACE + (0 + .12 * i, -.12, -.33 + lift), .13) for i in range(3)], DRY, .05)]
    return cam([(0, FACE + (-.25, -2.05, .30), FACE + (.05, 0, .0), 40), (4.4, FACE + (-.2, -1.75, .26), FACE + (.02, 0, .02), 44), (7.5, FACE + (-.2, -2.0, .34), FACE + (.02, 0, .40), 34)], t), g, stain(POOL + [(39.4, -4.4)], 1.3, .62, DRY) + stain(PATH, 1.3, .28, DRY)
def s070c(t):
    P = (41.2, -4.0, 1.3); K = [(0, P, 175, "FLOORSIT"), (2.2, P, 175, "FLOORSIT"), (3.4, (40.9, -4.0, 1.3), 178, "BEND"), (3.9, (40.9, -4.0, 1.3), 178, "STAND"), (4.5, (40.9, -4.0, 1.3), 178, "BEND"), (5.1, (40.6, -4.0, 1.3), 178, "HANDS"), (8.2, (40.6, -4.0, 1.3), 178, "HANDS"), (9.2, (39.0, -4.2, 1.3), 170, "CRAWL"), (12, (32.6, -2.6, 1.4), 165, "CRAWL")]; return camera((46.4, -2.3, 4.0), (35.0, -3.7, 6.0), 20), deck_bales() + [who(R, K, t, [(39.6, -4.5, 2.4)] if t < 2.2 else []), gun((39.3, -5.0, 1.42), (-1, -.4, 0))], stain(POOL, 1.3, .62, DRY) + stain(PATH, 1.3, .28, DRY)
# ------------------------------------------------------------------ SH080 the dead radio
def s080a(t):
    red = 1. if t < 4.4 else max(0, 1 - (t - 4.4) / 1.2) if t < 5.9 else 0; g = table(t, red); K = [(0, (28.4, -1.9, 2.35), 175, "CRAWL"), (2.2, (24.4, -.6, 2.35), 185, "CRAWL"), (3.3, (22.6, -.2, 2.35), 205, "KNEEL"), (9, (22.6, -.2, 2.35), 215, "KNEEL")]; h = key([(2.6, (22.0, -1.2, 5.0)), (3.4, (20.95, -1.6, 4.9)), (4.2, (22.2, -1.05, 5.95)), (6.4, (22.2, -1.05, 5.95)), (6.7, (22.1, -1.2, 5.6)), (7.0, (22.2, -1.0, 6.0)), (7.3, (22.1, -1.2, 5.6)), (7.7, (22.2, -1.05, 5.95)), (9, (21.7, -1.6, 4.9))], t); d = h - (20.95, -1.6, 4.9) if t > 3.4 else np.zeros(3)
    for q in g[:3]: q.rows[:, 1:4] += d; m = q.rows[:, 0] < .5; q.rows[m, 4:7] += d
    g.append(who(R, K, t, [h] if t > 2.6 else [])); return camera((20.9, -5.1, 5.6), (22.0, .2, 5.0), 19), g, stain([(28.4, -1.8), (24.8, -.6), (22.8, -.2)], 2.35, .16 if t > 2 else .01)
def s080b(t):
    P = (27.2, -3.3, 2.4); K = [(0, P, 98, "FLOORSIT"), (1.2, P, 98, "SLUMP"), (3.0, P, 98, "SLUMP"), (3.8, P, 60, "SLUMP"), (5.0, P, 60, "SLUMP"), (5.8, P, 98, "FLOORSIT"), (7.4, P, 98, "FLOORSIT"), (8.6, P, 75, "SLUMP")]; h = np.array((27.0, -1.9, 4.0)) + np.array((0, .12, .08)) * math.sin(6 * t) * (t < 3.3) + np.array((.3 * math.sin(5 * t), 0, .2 * math.sin(5 * t + 1.5))) * smooth((t - 5.7) / .4) * smooth((7.5 - t) / .4); return camera((25.3, 1.8, 5.3), (27.2, -3.0, 4.0), 23), [who(R, K, t, [h])], stain([(27.1, -2.4), (27.0, -1.6)], 2.35, .35)
# ------------------------------------------------------------------ SH090 the ladder at sunset, from the top
lad = lambda z: 33.9 - (z - 1.3) * .411
def lp(z): return (lad(z) + .55, -5.2, z)
def rung(n): return 1.3 + .92 * n
TOPC = ((30.6, -5.2, 16.6), (34.0, -5.0, 1.3), 15)
def hold(z, a=0, b=0): return [(lad(z + 4.7 + a), -4.75, z + 4.7 + a), (lad(z + 4.7 + b), -5.65, z + 4.7 + b)]
def s090a(t):
    K = [(0, (41.5, -4.2, 1.3), 182, "CRAWL"), (2.4, (37.0, -5.0, 1.3), 182, "CRAWL"), (3.6, lp(1.3), 180, "CLIMB"), (4.6, lp(1.3), 180, "CLIMB"), (5.4, lp(rung(1)), 180, "CLIMB"), (5.9, lp(rung(1)), 180, "CLIMB"), (6.7, lp(rung(2)), 180, "CLIMB"), (7.2, lp(rung(2)), 180, "CLIMB"), (8.0, lp(rung(3)), 180, "CLIMB"), (8.5, lp(rung(3) - .25), 176, "HANG"), (9.2, (lad(3) + 1.0, -5.0, 2.7), 176, "HANG")]; z = key([(q[0], q[1]) for q in K], t)[2]
    return camera(*TOPC), deck_bales() + [who(R, K, t, hold(z, .3 * math.sin(4 * t) * (t < 8)) if t > 3.2 and t < 8.8 else [(33.0, -4.6, 5.8)] if t > 8.7 else [])], stain([(39.5, -4.6), (36, -5.0)], 1.3, .12, DRY)
def s090b(t):
    K = [(0, (35.0, -5.1, 3.4), 180, "TIP"), (.55, (37.0, -5.0, 1.3), 180, "BACK"), (.8, (37.05, -5.0, 1.42), 180, "BACK"), (1.05, (37.1, -5.0, 1.3), 180, "BACK"), (4.5, (37.1, -5.0, 1.3), 180, "BACK")]; return cam([(0, (37.4, -4.3, 20), (37.4, -4.3, 1.3), 34), (1, (37.4, -4.3, 20), (37.4, -4.3, 1.3), 34), (4.5, (38.4, -4.8, 13.2), (38.4, -4.8, 1.3), 34)], t, up=(0, 1, 0)), deck_bales() + [who(R, K, t)], stain([(35.6, -5.0), (36.0, -5.2)], 1.3, .15 + .25 * smooth((t - 1) / 3))
# ------------------------------------------------------------------ SH095 1934
def fish(t, flop):
    P = [(0, (9.0, .9, 2.72)), (3.4, (9.0, .9, 2.72)), (5.2, (9.0, 1.9, 2.72)), (6.6, (8.5, 3.0, 2.72)), (7.8, (8.7, 4.2, 2.72)), (8.4, (8.75, 5.4, 2.6)), (8.9, (8.8, 6.0, .2))]; p = key(P, t); b = abs(math.sin(5.2 * t)) * flop; s = math.sin(5.2 * t) * flop; p = p + (0, 0, .55 * b * (t < 7.9)); a = math.radians(70 + 25 * s); d = np.array((math.cos(a), math.sin(a), 0)); u = np.array((0, 0, .45 * b)); return Prop([cap(p - d * .15, p + d * .55 + u, .27, .16), cap(p - d * .15, p - d * .75 + u, .24, .07), cap(p - d * .75 + u, p - d * 1.0 + u + (0, 0, .22), .06, .05), cap(p - d * .75 + u, p - d * 1.0 + u - (0, 0, .1), .06, .05)], (.78, .20, .15), .15)
BOYP = (5.6, -.6, 2.5)
def s095a(t): return cam([(0, (6.6, -.4, 11.0), (6.6, -.4, 2.5), 34), (3.5, (6.55, -.4, 10.3), (6.55, -.4, 2.5), 34)], t, up=(0, 1, 0)), [who("BOY", [(0, BOYP, 180, "BACK")], t), fish(t, 1), who("FATHER", [(0, (11.6, 2.7, 2.5), 90, "LEAN")], t, [(11.4, 4.6, 5.9 + .3 * math.sin(3 * t)), (11.9, 4.4, 5.4 - .3 * math.sin(3 * t))])], stain([(7.1, -.6), (7.6, -.4)], 2.5, .22)
def s095b(t):
    K = [(0, (4.7, -.5, 2.5), 180, "BACK"), (8.9, (4.7, -.5, 2.5), 180, "BACK"), (9.9, (4.9, -.3, 2.5), 175, "FLOORSIT"), (11, (5.4, .4, 2.5), 80, "STAND")]; p = 3 * t; g = [who("BOY", K, t, []), fish(t, 1), who("FATHER", [(0, (11.6, 2.7, 2.5), 90, "LEAN"), (3.0, (11.6, 2.7, 2.5), 90, "LEAN")], t, [(11.4, 4.6, 5.9 + .3 * math.sin(p)), (11.9, 4.4, 5.4 - .3 * math.sin(p))])]; return cam([(0, (6.0, -3.1, 3.1), (9.1, 1.6, 3.75), 20), (8.6, (6.0, -3.1, 3.1), (9.1, 1.6, 3.75), 20), (11, (6.0, -3.1, 3.3), (8.6, 1.6, 4.5), 20)], t), g, stain([(7.1 - .9, -.5), (6.8, -.3)], 2.5, .2)
def s090c(t):
    n = [(0, 0), (1.4, 0), (2.4, 1), (3.2, 1), (4.1, 2), (4.9, 2), (5.8, 3), (6.5, 3), (7.4, 4), (8.0, 4), (8.9, 5), (9.5, 5), (10.4, 6)]; K = [(a, lp(rung(b)), 180, "CLIMB") for a, b in n] + [(10.9, lp(rung(6) - .5), 172, "HANG"), (12.7, lp(rung(6) - .5), 172, "HANG"), (13.4, lp(rung(6)), 180, "CLIMB"), (14.3, lp(rung(7)), 180, "CLIMB"), (15.0, lp(rung(7)), 180, "CLIMBUP"), (16.4, lp(rung(7.8)), 180, "CLIMBUP")]; z = key([(q[0], q[1]) for q in K], t)[2]; h = [(lad(z + 4.0), -5.15, z + 4.0)] if 10.7 < t < 12.9 else [(29.6, -4.7, 13.0), (29.9, -5.7, 12.4)] if t > 14.2 else [(lad(z + 4.6), -4.75, z + 4.6), (lad(z + 4.2), -5.65, z + 4.2)]
    return cam([(0, *TOPC), (12.9, *TOPC), (15.2, (29.7, -5.2, 16.7), (31.6, -5.2, 11.8), 19), (16.4, (29.0, -5.2, 16.6), (30.6, -5.2, 13.2), 24)], t), deck_bales() + [who(R, K, t, h)], stain([(39.5, -4.6), (36, -5.0)], 1.3, .12, DRY) + stain([(36.2, -5.1), (37, -5.1)], 1.3, .4)
def s090d(t):
    K = [(0, (30.9, -5.2, 6.9), 180, "CLIMB"), (1.4, (30.2, -5.2, 8.9), 180, "CLIMB"), (2.6, (29.0, -4.6, 9.35), 185, "BELLY"), (3.6, (28.6, -4.0, 9.35), 190, "BELLY"), (4.4, (28.4, -3.4, 9.35), 12, "BACK"), (6.5, (28.4, -3.4, 9.35), 12, "BACK")]; return camera((24.4, -1.6, 11.3), (31.6, -5.6, 10.6), 24), [who(R, K, t, [(28.2, -4.6, 9.8)] if t < 3 else [])], []
# ------------------------------------------------------------------ SH100 the helm at dusk
SEAT = (18.95, 0, 11.45)
def dials(on):
    g = []
    for i in range(4): k = smooth((on - .35 * i) / .3); q = np.array((17.95, -1.45 + .27 * i, 13.36)); g.append(Prop([cap(q, q + (.02, 0, 0), .08)], tuple(np.array((1.0, .82, .35)) * k + np.array((.10, .10, .10)) * (1 - k)), glow=k > .3))
    return g
def s100a(t):
    K = [(0, (22.8, -1.7, 9.23), 190, "BEND"), (1.6, (20.6, -1.3, 9.6), 182, "BEND"), (2.8, SEAT, 180, "SIT"), (6.2, SEAT, 180, "SIT"), (7.0, SEAT, 180, "SLUMP"), (8.6, SEAT, 180, "SLUMP"), (9.4, SEAT, 180, "SIT"), (13, SEAT, 180, "SIT")]; mic = key([(2.6, (17.3, -1.0, 13.1)), (3.4, (17.3, -1.0, 13.1)), (4.0, (18.2, -.6, 13.9)), (5.4, (18.2, -.6, 13.9)), (6.0, (17.8, -.9, 12.6))], t); w = key([(6.4, (17.5, .3, 11.6)), (8.0, (17.4, .3, 11.8)), (8.8, (17.9, .3, 13.2)), (9.4, (18.4, .1, 14.1)), (10.6, (18.4, .1, 14.1)), (11.2, (17.9, .1, 13.1)), (13, (17.9, .1, 13.1))], t); g = dials(0) + [who(R, K, t, [mic] if 2.6 < t < 6.2 else [w, w + (.05, -.3, .02)] if t >= 6.2 else [])]
    return cam([(0, (21.4, 4.4, 14.0), (18.7, -.9, 13.3), 22), (6, (21.4, 4.4, 14.0), (18.7, -.9, 13.3), 22), (12, (20.9, 3.7, 14.0), (18.3, -.4, 13.3), 24)], t), g, []
def s100b(t):
    flat = (27.6, .2, 9.3); K = [(0, SEAT, 180, "SIT"), (8.2, SEAT, 180, "SIT"), (8.9, SEAT, 180, "SLUMP"), (10.4, (20.8, .6, 9.6), 60, "KNEEL"), (11.8, (24.2, .5, 9.35), 5, "CRAWL"), (13.0, (26.8, .3, 9.35), 2, "CRAWL")]; b = key([(0, (17.4, -.9, 13.1)), (.9, (18.2, -.55, 13.95)), (8.4, (18.2, -.55, 13.95)), (9.2, (19.4, .2, 12.2)), (13, (28.4, .4, 10.0))], t); g = dials(t + .4) + [who(R, K, t, [b])]; return camera((17.9, 3.4, 14.1), (21.8, -1.6, 12.9), 19), g, []
# ------------------------------------------------------------------ SH110 the next sunrise
FL = (29.1, 1.5, 9.3)
def lying(t, label=True): return [who(R, [(0, FL, 90, "BACK")], t, [(29.1, .35, 10.35)], label=label)]
def s110a(t):
    b = lying(t, False); h = b[0].n[0]; return cam([(0, h + (-2.6, -1.5, 2.2), h + (.1, 1.2, .1), 30), (8, h + (-2.2, -1.2, 1.9), h + (.1, 1.0, .1), 32)], t), b, []
def s110b(t):
    k = min(t, 22) / 22; g = lying(t) + deck_bales() + dials(9)
    for x, y, v in ((-760, -30, 1.), (-930, -330, .85)): q = np.array((x + 260 * k * v, y + 40 * k * v, 3.)); g += [Prop([bx(q, (42, 13, 8), 1.5, 20)], (.06, .06, .065), shadow=False), Prop([bx(q + (2, 0, 9), (13, 10, 11), 1, 20)], (.07, .07, .075), shadow=False)]
    return cam([(0, (30.6, -.2, 14.6), (29.1, .0, 9.8), 28), (1.6, (31.0, -.1, 14.9), (29.1, .1, 9.8), 28), (5, (38.5, 2.0, 18.6), (28.4, .4, 9.8), 26), (13, (62, 8, 26.5), (22, -1.2, 16.6), 26), (22, (62.8, 8.2, 26.9), (22, -1.2, 16.6), 26)], t), g, stain(PATH, 1.3, .28, DRY) + stain(POOL, 1.3, .5, DRY)

FM, VO = "FISHERMAN (radio)", "VOICE (radio)"
# id, title, light, seconds, set, staging, dialogue, action
SHOTS = [
 ("SH010", "The drop", "UNDERWATER", 19.5, "uw", s010, [], [(0, "Three bales pull on one rope. Brandt comes down out of the light."), (7.2, "One hand holds the rope. The saw edge cuts away from him, strand by strand."), (13.6, "The last strand parts. Up with the bales, Brandt after them.")]),
 ("SH015", "The boat", "SUNRISE", 6, "boat", s015, [], [(0, "The bales break the surface. Teddy gaffs the first one.")]),
 ("SH020", "Wreck divers", "SUNRISE", 24.5, "boat", s020, [(8.6, 10.9, FM, "Ray, you on here? Bank man was at the dock again."), (13.6, 14.7, R, "Tell him Monday."), (15, 16.6, FM, "I'm headed in now. Where you at?"), (16.9, 18.3, R, "Cay Sal. Wreck divers."), (18.6, 20.6, FM, "That's your daddy's ground. Any fish?"), (21.6, 22.5, R, "Not today.")], [(0, "Ray watches them on his deck. Brown water. A cigarette on the teak."), (4.6, "Teddy looks up. Close on Ray: he isn't happy."), (9.4, "The camera pans with him to the radio."), (20.4, "He looks back at the men. He hangs up the mic.")]),
 ("SH030A", "The plan", "INSIDE", 15, "boat", s030a, [(.8, 2.1, B, "He made us sandwiches."), (2.4, 3.3, T, "So eat one."), (4.6, 7, B, "Pay the man. He's not going to say anything."), (7.2, 9.2, T, "He saw the drop. They use it every month."), (9.4, 10.4, B, "So they move it."), (10.6, 14.6, T, "You want to tell them that? It's not your decision, Brandt. Or mine.")], [(0, "Same height, across the table. Brandt dries a pistol. The hand-held radio is on.")]),
 ("SH030B", "The plan", "INSIDE", 11, "boat", s030b, [(.4, 5.8, T, "I pay him five short, so he counts it twice. When I walk away from him, you shoot him."), (6.6, 7.6, B, "And the money?"), (7.8, 9.8, T, "Half's yours. Their boat's here tonight.")], [(0, "Close on Brandt over Teddy's shoulder. He goes on drying the pistol."), (9.8, "The magazine goes in. That's his yes.")]),
 ("SH030C", "The plan", "INSIDE", 6.5, "boat", s030c, [(3.4, 5, T, "Ray! Come down and get paid!")], [(0, "The footsteps stop. Both look up."), (1.4, "The anchor chain roars out at the bow."), (5, "Teddy goes out. The radio stays on.")]),
 ("SH035", "Insert: the keys", "INSIDE", 5, "boat", s035, [], [(0, "The radio is talking. He turns the keys: the dials go dark, the radio stops."), (2.2, "Keys on an orange float, into his pocket.")]),
 ("SH040A", "The count", "MORNING", 19, "boat", s040a, [(6.4, 7.1, T, "Count it."), (7.2, 8, R, "I trust you."), (8.1, 9.1, T, "Count it anyway."), (11.5, 13.1, R, "Twenty. We said twenty-five."), (13.3, 14.9, T, "Did we? Count it again.")], [(0, "Ray comes down the ladder without looking at it."), (9.2, "He counts, to get it over with."), (14.4, "Brandt comes out of the door and keeps walking."), (15.8, "Teddy turns out of the breeze to light a cigarette.")]),
 ("SH040B", "The shot", "MORNING", 4.8, "boat", s040b, [(.3, 1.1, R, "It's still --")], [(0, "He looks up. Teddy is looking past his shoulder."), (1.9, "He turns. The shot takes his leg."), (3, "He goes over the rail beside him.")]),
 ("SH040C", "The shot", "MORNING", 3.2, "boat", s040c, [], [(0, "He hits the water, folded around his leg.")]),
 ("SH050A", "Under the hull", "UNDERWATER", 11, "boat", s050a, [], [(0, "He sinks on his back in his own bubbles."), (2.4, "A second shot dies above him."), (4, "He rolls over and swims under his own hull to the stern. The camera goes with him.")]),
 ("SH050B", "The gap", "MORNING", 13.5, "boat", s050b, [(.8, 2, B, "He's got the keys on him."), (2.2, 3.4, T, "So go down and get them."), (3.6, 6.4, B, "Tank's dead. The other one's up front. Hold this. Watch the water.")], [(0, "Ray comes up under the platform. The two of them are right above him."), (6.4, "Brandt goes forward for his gear. Teddy steps down onto the platform."), (10.2, "Ray opens his hand. The float slips out.")]),
 ("SH050C", "The lure", "MORNING", 10.3, "boat", s050c, [(1.5, 3, T, "Brandt! Keys came up!"), (3.5, 4.1, B, "(from the bow) What?")], [(0, "The orange float, two keys under it."), (4.2, "It drifts. Teddy lets go of the rail, lies down, puts the pistol on the teak."), (8.4, "A hand comes out of the water.")]),
 ("SH050D", "The ladder rung", "UNDERWATER", 14, "boat", s050d, [], [(0, "Teddy comes in on top of him and grabs whatever there is."), (2.4, "His thumb goes into the bullet hole."), (4.6, "Ray hooks the ladder and holds them both down."), (8.6, "Teddy stops. The store tag turns between their faces."), (11, "Ray lets go. The keys are already a long way off.")]),
 ("SH060A", "Hide and seek", "MORNING", 13, "boat", s060a, [(6.2, 7.2, B, "What came up?"), (8.4, 9, B, "Teddy?")], [(0, "Ray crawls in through the transom door with the pistol. Footsteps."), (3.8, "He gets behind the bales."), (9.2, "Brandt sees the blood. He puts the tank down and takes out the knife.")]),
 ("SH060B", "Hide and seek", "MORNING", 5.8, "boat", s060b, [], [(0, "What Ray sees: bare feet, following the blood."), (3, "They stop. They step out of sight.")]),
 ("SH060C", "Hide and seek", "MORNING", 12, "boat", s060c, [(5.2, 6.8, B, "Ray. It wasn't my --")], [(0, "Ray listens."), (1.4, "Brandt, from the other side. Ray fires."), (3.4, "Brandt sits down on the rail."), (7.4, "Ray fires again. Brandt goes over."), (9.2, "Ray's arm comes down. He turns on his side. His eyes close.")]),
 ("SH070A", "Noon", "NOON", 8, "boat", s070a, [], [(0, "From high above. The deck dries around him, the shadow pulls back, until he lies in full sun.")]),
 ("SH070B", "Noon", "NOON", 7.5, "boat", s070b, [], [(0, "Extreme close-up. Dry blood on his cheek."), (2.7, "The eye opens."), (4.6, "The skin stays on the wood. He pulls it off.")]),
 ("SH070C", "Noon", "NOON", 11.5, "boat", s070c, [], [(0, "He finds the hole."), (2.4, "He stands. His face goes grey. Down on his hands."), (5.4, "The ladder. The helm. The radio antenna."), (8.2, "The salon door is closer.")]),
 ("SH080A", "The dead radio", "INSIDE", 9, "boat", s080a, [(4.0, 5.6, R, "Mayday, mayday --")], [(0, "Straight for the hand-held radio. It has been on since morning."), (4.5, "The red light fades while he's talking."), (6.3, "He shakes it. Nothing.")]),
 ("SH080B", "The dead radio", "INSIDE", 9, "boat", s080b, [], [(0, "He packs the wound with Brandt's dish towel."), (3.4, "He screams into the cushion."), (5.7, "Tape, around and around."), (7.4, "He goes out.")]),
 ("SH090A", "The ladder, 1", "SUNSET", 9.2, "boat", s090a, [], [(0, "Sunset. From the top of the ladder, straight down: he's very small."), (4.4, "He climbs like a healthy man."), (8, "The leg goes.")]),
 ("SH090B", "The ladder, 1", "SUNSET", 4.5, "boat", s090b, [], [(0, "From above: he lands on his back. His eyes close.")]),
 ("SH095A", "1934", "NOON", 3.5, "1934", s095a, [], [(0, "The same picture: Ray, 8, on his father's boat.")]),
 ("SH095B", "1934", "NOON", 11, "1934", s095b, [(.8, 2, "FATHER", "You break anything?"), (2.5, 3, R + ", 8", "No."), (3.5, 4.8, "FATHER", "Then get the gaff.")], [(0, "At the height of the deck: the boy, the snapper, the father hauling."), (5, "The snapper slaps its way to the gap and drops into the sea."), (8.9, "The boy gets up.")]),
 ("SH090C", "The ladder, 2", "SUNSET", 16.4, "boat", s090c, [], [(0, "One leg, both arms, forehead on the steel. Wait. Next rung."), (10.4, "His sight goes. He hangs by the elbow until it comes back."), (13.4, "Rung seven. His face fills the picture.")]),
 ("SH090D", "The top", "SUNSET", 6.5, "boat", s090d, [], [(0, "He rolls over the top.")]),
 ("SH100A", "Wires", "DUSK", 12.5, "boat", s100a, [], [(0, "The helm. He takes the mic."), (4, "Nothing. No keys, no power."), (6.4, "He tears out the wires, strips two with his teeth, twists them.")]),
 ("SH100B", "Mayday", "DUSK", 13, "boat", s100b, [(1.6, 5, R, "Mayday. Miss Alma. Cay Sal Bank. I'm shot."), (7, 7.8, R, "Anybody.")], [(0, "The dials light up."), (5.2, "Hiss."), (8.4, "He feels it coming. He takes the mic down to the deck with him, to lie flat.")]),
 ("SH110A", "The next sunrise", "SUNRISE", 8, "boat", s110a, [(4.4, 7.6, VO, "-- Alma, Miss Alma, say again your position --")], [(0, "Sunrise. The mic on his chest."), (3.2, "His eyelids open, barely.")]),
 ("SH110B", "The next sunrise", "SUNRISE", 22, "boat", s110b, [(7, 9, VO, "-- Miss Alma --")], [(0, "Up and away from him."), (12, "Two boats, coming across the bank. No markings we can read."), (15, "We stay. Ray is still in the picture.")]),
]
