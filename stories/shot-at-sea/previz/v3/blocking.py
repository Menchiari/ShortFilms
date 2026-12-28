"""Animatic v6, step 3: the staging of draft 16, shot by shot, in feet on Miss Alma. One function per setup returns the figures at time t.
Leonard's rules: few cuts, the camera stays, the actors move; real human speed; eyelines first; nobody appears from nowhere."""
from actors import *
osc = lambda t, p, a=1., ph=0.: a * math.sin(2 * math.pi * t / p + ph)
def vis(t, a, b): return a <= t < b
BALE = (.022, .024, .026); ORANGE = (.95, .28, .03); STEEL = (.35, .36, .38); BILL = (.42, .50, .36); ROPE = (.62, .52, .34)
def arm(a, b, col, w=.32): p, q = np.array(a, float), np.array(b, float); d = (q - p); L = np.linalg.norm(d); d = d / L; up = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([1., 0, 0]); s = np.cross(up, d); s /= np.linalg.norm(s); return [((P(p) + P(q)) / 2, np.stack([d, s, np.cross(d, s)], 1), np.array([L, w, w]) * F / 2, np.array(col, float))]
R, T, B = "RAY", "TEDDY", "BRANDT"

def f010b(t, pl):
    k = pl.at(.675, .93, .10); h = k + np.array([.05, -.02, .03]) * osc(t, .9); return [arm(k + (5.6, -3.4, -2.6), h, (.05, .13, .42), .24), box(h, (.30, .24, .24), (.03, .035, .04), 30, 20)]
def rise(t, t0, a, b, dur): k = min(1, max(0, (t - t0) / dur)); k = k * k * (2.2 - 1.2 * k); p = np.array(a, float) * (1 - k) + np.array(b, float) * k; return p + (osc(t, 3.1, .25, t0), osc(t, 3.7, .25, t0 * 2), 0)
def f010c(t, pl):
    g = []
    for i, (t0, a, b) in enumerate(((-3.0, (60.6, 8.6, -30), (54.0, 5.5, -.6)), (-.8, (61.6, 8.0, -33), (55.5, 3.0, -.6)), (1.6, (61.0, 9.6, -36), (53.5, 1.2, -.6)))): p = rise(t, t0, a, b, 11.5); g.append(box(p, (2.4, 1.7, 1.4), BALE, 20 * t * .6 + 70 * i, 14 * t * .5, 40 * i + 9 * t))
    if t > 4.5: p = key([(4.5, (64.5, 9.5, -34)), (14, (56.5, 5.5, -13)), (16, (55.6, 5.0, -10))], t); g.append(man(B, *p, yaw=205, lean=58 + osc(t, 1.6, 4)))
    return g
def f015(t, pl):
    g = [man(R, 23.5, 1.6, 9.23, yaw=key([(0, (60,)), (3, (20,))], t)[0])]; ten = key([(0, (45.2, 1.5, 1.3)), (2.5, (46.8, 3.0, 1.3)), (9, (46.8, 3.0, 1.3)), (10.5, (45.6, 2.6, 1.3)), (12.5, (46.8, 3.0, 1.3))], t); g.append(man(T, *ten, yaw=10, lean=key([(4, (0,)), (6, (32,)), (9, (32,)), (10.5, (5,)), (12.5, (30,))], t)[0]))
    for i, (t0, x, y) in enumerate(((.8, 53.0, 4.5), (2.2, 55.6, 3.0), (3.6, 58.0, 5.0))):
        z = key([(t0, (-3,)), (t0 + .7, (.9,)), (t0 + 1.4, (.15,))], t)[0] + osc(t, 2.6, .12, i); p = (x, y, z)
        if i == 0: p = tuple(key([(5.5, p), (8.5, (50.0, 3.0, .9)), (10.3, (46.4, 2.6, 5.2)), (11.2, (44.0, 2.4, 3.0))], t))
        g.append(box(p, (2.6, 1.8, 1.4), BALE, 25 * i + 8 * t))
    g.append(man(B, *key([(8.5, (54.5, 3.4, -8)), (9.6, (52.6, 3.4, -4.7)), (11, (52.0, 3.4, -4.4)), (14.5, (49.9, 3.4, .7))], t), yaw=180, lean=8)); return g
def f020(t, pl):
    hy = key([(0, (0,)), (17, (0,)), (18, (-52,)), (28.4, (-52,)), (29.2, (10,)), (33.4, (10,)), (34.4, (-50,))], t)[0]; hp = key([(0, (3,)), (17, (3,)), (18, (30,)), (28.4, (30,)), (29.2, (6,)), (33.4, (12,)), (34.4, (30,))], t)[0]
    near, hook = (28.75, -.55, 13.95), (28.3, -.2, 12.5); hand = key([(0, near), (15, near), (16.2, hook), (28.6, hook), (29.8, near), (32, near), (34, hook)], t)
    g = [man(R, 29.0, -1.7, 9.23, yaw=key([(0, (78,)), (17, (78,)), (18.4, (58,))], t)[0], hy=hy, hp=hp, lean=3, reach=(*hand, -1)), box(hand, (.25, .22, .32), (.02, .02, .02))]
    g.append(man(T, *key([(0, (45.4, 2.6, 1.3)), (4, (45.4, 2.6, 1.3)), (6, (42.6, 1.2, 1.3)), (9, (45.4, 2.0, 1.3)), (12, (42.4, .2, 1.3)), (15, (45.2, 1.6, 1.3)), (18, (42.8, 2.4, 1.3))], t), yaw=key([(0, (0,)), (4, (0,)), (6, (180,)), (8, (360,)), (10, (360,)), (12, (180,)), (14, (360,)), (16, (360,)), (18, (200,))], t)[0], lean=key([(1, (34,)), (4, (34,)), (6, (8,)), (8.5, (34,)), (10, (34,)), (12, (8,)), (14, (34,)), (16, (34,)), (18, (0,))], t)[0], hp=key([(24.5, (0,)), (25.5, (-38,))], t)[0]))
    g.append(man(B, *key([(0, (46.2, 4.6, 1.3)), (16, (46.2, 4.6, 1.3)), (22, (44.4, 5.0, 1.3))], t), yaw=250, sit=.5, hp=25))
    for i, (a, b) in enumerate(((2.5, 6), (9, 12), (15, 18))):
        q = [(41.2, 1.0, 1.9), (41.0, -1.2, 1.9), (41.4, 0, 3.1)][i]; g.append(box(key([(a - 1, (47.5, 2.4 - .3 * i, 2.4)), (a, (47.0, 2.3 - .3 * i, 4.4)), (b, q)], t), (2.4, 1.7, 1.25), BALE, 12 * i, 0))
    g.append(box((41.4, .3, 3.95), (.95, .2, .2), (.05, .05, .055), 20) if t > 18 else []); return [x for x in g if x]
def f030(t, pl):
    up = key([(37, (0,)), (37.7, (1,)), (42, (1,)), (43, (0,))], t)[0]; walk = 0
    g = [man(B, 18.7, -.4, 2.35, yaw=key([(0, (318,)), (8, (318,)), (9, (352,)), (12, (352,)), (13.2, (318,)), (33, (318,))], t)[0], sit=.55, hy=key([(0, (0,)), (8, (0,)), (8.8, (22,)), (13, (22,)), (14, (0,)), (20, (0,)), (21, (30,)), (29, (30,)), (30, (0,))], t)[0], hp=(1 - up) * key([(0, (30,)), (3, (30,)), (3.8, (6,)), (6, (6,)), (7, (30,)), (8, (8,)), (13, (8,)), (14, (32,)), (20, (30,)), (21, (4,)), (29, (4,)), (30, (34,)), (34, (34,)), (34.6, (18,)), (35.2, (34,))], t)[0] - 34 * up, reach=(19.9, -1.7, 5.35 + .05 * osc(t, 1.4)), gun=True)]
    x, y = key([(0, (25.6, 3.8)), (14, (25.6, 3.8)), (16, (24.3, 3.2)), (29.5, (24.3, 3.2)), (31, (23.8, 3.0))], t); g.append(man(T, x, y, 2.35, yaw=key([(0, (130,)), (4, (130,)), (5, (215,)), (10, (215,)), (14, (225,)), (30, (215,)), (43, (215,)), (44, (262,))], t)[0], hp=-36 * up + (0 if t < 43.5 else -22), hy=key([(0, (30,)), (4, (30,)), (5, (0,))], t)[0], lean=key([(16, (0,)), (18, (9,)), (30, (9,)), (32, (0,))], t)[0]))
    return g
def f035(t, pl):
    k = pl.at(.655, .66, .22); off = np.array((1.3, 1.5, -1.0)); h = key([(0, k + off), (1.6, k), (3.2, k), (4.2, k + (.35, .1, .28)), (5.4, k + (.35, .1, .28)), (6.7, k + off)], t); g = [arm(h + (1.5, 1.5, -1.1), h, COL[R], .20)]
    if t > 3.1: g.append(box(h + (-.12, -.10, -.12 + .02 * osc(t, .7)), (.13, .13, .28), ORANGE, 20, 12))
    return g
def f040(t, pl):
    rx, ry, rz = key([(3.0, (29.6, -5.2, 9.25)), (4.0, (30.7, -5.2, 8.2)), (9.2, (34.3, -5.2, 1.3)), (10.0, (34.8, -4.8, 1.3)), (13.0, (40.2, -2.4, 1.3))], t); fall = t > 37.6
    ryaw = key([(9.4, (180,)), (12.2, (64,)), (37.0, (64,)), (37.7, (185,))], t)[0]; hp = key([(14, (0,)), (18, (0,)), (18.7, (32,)), (22, (32,)), (22.5, (-2,)), (25, (-2,)), (25.7, (32,)), (30, (32,)), (30.5, (-2,)), (32, (-2,)), (32.6, (32,)), (36, (32,)), (36.4, (-4,))], t)[0]
    lean = 0
    if fall: rx, ry, rz = key([(37.7, (40.2, -2.4, 1.3)), (38.2, (39.9, -3.2, 1.3)), (38.9, (38.4, -5.6, 1.9)), (39.5, (37.3, -8.0, 1.0)), (40.0, (37.0, -9.2, -7))], t); lean = key([(37.9, (0,)), (38.9, (-52,)), (39.5, (-98,))], t)[0]; hp = 0
    env = vis(t, 10.5, 38.0); eh = key([(10.5, (41.9, .9, 4.4)), (13.2, (41.3, -.5, 4.5)), (14.4, (40.9, -1.5, 4.35)), (36.8, (40.9, -1.5, 4.35)), (37.5, (39.4, -3.3, 4.6)), (38.0, (38.6, -3.0, 4.7))], t)
    g = [man(R, rx, ry, rz, yaw=ryaw, lean=lean, hp=hp, reach=(*eh, -1) if vis(t, 13.6, 38) else None)] if t < 40 else []
    if vis(t, 1.2, 60) and env: g.append(box(eh + (0, 0, .1), (.55, .30, .06), (.75, .73, .62), 60, 10))
    tx, ty, tz = key([(0, (25.2, -1.75, 2.35)), (1.6, (28.6, -1.75, 2.35)), (2.4, (30.2, -1.7, 1.3)), (6.5, (38.6, .8, 1.3)), (8.2, (42.3, 1.9, 1.3)), (36.9, (42.3, 1.9, 1.3)), (37.7, (42.0, 4.4, 1.3)), (39.8, (42.0, 4.2, 1.3)), (42.0, (38.4, -2.4, 1.3))], t)
    g.append(man(T, tx, ty, tz, yaw=key([(0, (0,)), (2.2, (0,)), (3, (25,)), (6.5, (35,)), (8.2, (250,)), (9.2, (222,)), (12, (244,)), (37.7, (244,)), (39.9, (250,)), (42, (270,))], t)[0], hp=key([(2.6, (0,)), (3.4, (-24,)), (4.4, (0,)), (18, (8,)), (22, (8,)), (22.3, (14,)), (22.7, (0,)), (30.6, (0,)), (31.0, (16,)), (31.5, (0,)), (36, (0,)), (36.25, (24,)), (36.6, (0,)), (42, (0,)), (42.6, (42,))], t)[0], hy=key([(21.6, (0,)), (22.0, (-34,)), (22.8, (-34,)), (23.2, (0,)), (35.8, (0,)), (36.0, (-34,)), (37, (-34,)), (38, (0,))], t)[0], reach=(*eh, 1) if vis(t, 10.5, 13.9) else None))
    if t > 17.5:
        bx, by, bz = key([(17.5, (24.8, -1.75, 2.35)), (20.0, (28.2, -1.75, 2.35)), (25.2, (28.2, -1.75, 2.35)), (26.4, (29.8, -1.75, 1.3)), (30.0, (32.6, -1.9, 1.3)), (32.4, (32.6, -1.9, 1.3)), (34.6, (35.2, -2.1, 1.3)), (39.9, (35.2, -2.1, 1.3)), (42.6, (36.0, -5.1, 1.3))], t); aimk = key([(35.0, (0,)), (35.8, (1,)), (38.6, (1,)), (39.4, (0,))], t)[0]
        hand = np.array((bx, by, bz)) + (np.array((-.4, .7, 2.7)) * (1 - aimk) + np.array((2.6, .25, 4.55)) * aimk) + (0, 0, .25 if vis(t, 38.0, 38.15) else 0); g.append(man(B, bx, by, bz, yaw=key([(17.5, (0,)), (39.9, (2,)), (41, (-25,)), (42.6, (-90,))], t)[0], hp=0 if t < 42.6 else 40, reach=(*hand, 1), gun=True))
    if t > 37.95:
        for i in range(16):
            r = np.random.RandomState(i); a = t - 38.0; v = r.uniform((-1.5, -4, 3), (4, 2.5, 6.5)); k = 1 - math.exp(-a * 2.2); p = np.array((39.2, -3.0, 4.7)) + v * k * .55 + (osc(a, 1.1, .22, i), osc(a, 1.4, .22, i * 2), 0); p[2] = max(1.6, p[2] - .9 * max(0, a - .2) ** 1.05); g.append(box(p, (.5, .21, .015), BILL, 90 * i + 160 * a * (p[2] > 1.65), 40 * osc(a, .9, 1, i) * (p[2] > 1.65), 50 * osc(a, .7, 1, i) * (p[2] > 1.65)))
    return g
def f050a(t, pl):
    p = key([(0, (45.5, -7.0, 0)), (.9, (46.0, -6.4, -4.2)), (3.5, (46.2, -5.6, -6.2)), (6, (46.4, -4.8, -4.7)), (11, (48.4, -.6, -4.9)), (15.5, (49.8, 1.2, -6.2))], t); g = [man(R, *p, yaw=key([(0, (200,)), (4, (200,)), (6.5, (420,))], t)[0], lean=key([(0, (-60,)), (3.5, (-42,)), (6.5, (62,)), (11, (58,)), (15.5, (8,))], t)[0], hp=key([(0, (0,)), (6, (0,)), (14, (-35,))], t)[0])]
    if vis(t, 4.0, 5.2): e = min(1, (t - 4.0) / .22); a, b = np.array((44.6, -8.2, 0)), np.array((46.0, -6.0, -3.6)); g.append(arm(a, a + (b - a) * e + 1e-3, (.80, .92, .90), .07))
    if t > 3: g += [arm(np.array(p) + (0, 0, 3.0), np.array(p) + (.5, -1.2, 3.8) + 1e-3, (.30, .02, .02), .12)]
    for i in range(12): a = (t * .8 + i * .37) % 4.2; g.append(box(np.array(p) + (.5 * math.sin(i * 9), .5 * math.cos(i * 7), 5 + a * 1.4), (.13,) * 3, (.6, .8, .78), 30 * i, 20)) if p[2] + 5 + a * 1.4 < -.2 else None
    return g
def f050b(t, pl):
    rx, ry, rz = key([(0, (51.5, .2, -7.4)), (2.2, (51.8, .2, -4.7)), (16.5, (51.8, .2, -4.7)), (18.5, (51.7, -.2, -5.0)), (27.5, (51.7, -.2, -5.0)), (29, (51.8, -.8, -4.8)), (34, (51.8, -.8, -4.8)), (36, (51.8, .3, -5.0)), (38, (51.8, -.2, -4.8)), (39, (51.9, -1.0, -4.8)), (41, (52.4, -1.6, -8.4))], t); g = [man(R, rx, ry, rz + .04 * osc(t, 3), yaw=key([(0, (200,)), (3, (200,)), (5, (330,)), (28, (330,)), (30, (380,))], t)[0], hp=key([(0, (-24,)), (16, (-24,)), (18, (-34,)), (28, (-24,)), (29, (0,)), (34, (0,)), (36, (-18,))], t)[0], reach=(53.0, -2.1, .55, -1) if vis(t, 37.8, 41) else None)]
    if t < 25: g.append(man(B, *key([(0, (46.0, -3.4, 1.3)), (5, (46.0, -3.4, 1.3)), (8, (45.2, -.6, 1.3)), (12, (45.2, -.6, 1.3)), (14, (45.6, 1.2, 1.3)), (16.4, (45.6, 1.2, 1.3)), (19.6, (44.4, 5.0, 1.3)), (21.0, (44.4, 6.0, 2.2)), (21.7, (45.0, 8.2, 3.2)), (22.4, (45.6, 10.4, -7))], t), yaw=key([(0, (20,)), (5, (20,)), (8, (45,)), (15, (20,)), (17, (90,))], t)[0], lean=key([(20.6, (0,)), (21.7, (70,)), (22.4, (120,))], t)[0], hp=key([(0, (24,)), (5, (24,)), (6, (0,)), (9, (0,)), (10, (24,)), (12, (0,))], t)[0], reach=(46.4, 2.2, 4.8, 1) if vis(t, 13.6, 16) else None))
    tp = key([(0, (44.6, 3.6, 1.3)), (9, (44.6, 3.6, 1.3)), (12, (46.4, 2.8, 1.3)), (16.8, (47.2, 2.6, 1.3)), (18.2, (48.3, 2.2, 4.4)), (19.6, (49.7, 1.6, .72)), (21, (49.7, .8, .72)), (33.5, (49.7, .8, .72)), (36, (49.3, 2.6, .95)), (38.7, (49.4, 2.3, .95)), (39.6, (50.8, .6, .4)), (40.6, (52.2, -1.2, -6.5))], t); down = key([(33.5, (0,)), (36, (88,)), (38.9, (90,)), (39.8, (122,))], t)[0]
    if t < 41: g.append(man(T, *tp, yaw=key([(0, (200,)), (9, (200,)), (12, (215,)), (16.0, (215,)), (18.2, (0,)), (21, (20,)), (24, (45,)), (27, (45,)), (29.5, (-10,)), (33.5, (-10,)), (35.5, (-58,))], t)[0], lean=down, sit=key([(19.5, (0,)), (21, (.95,)), (33, (.95,)), (35.5, (.0,))], t)[0], hp=key([(19, (10,)), (22, (-6,)), (28.6, (-6,)), (29.6, (30,)), (31, (30,)), (31.4, (-10,)), (33, (-10,)), (36, (-10,))], t)[0], reach=(51.1, 1.9, 2.3, 1) if vis(t, 20, 33) else ((53.4, -2.2, .7, 1) if vis(t, 35.5, 40) else (50.6, 1.0, 2.5, -1) if t > 40 else None)))
    if vis(t, 13.6, 20): g.append(box((46.4, 2.2, 4.9) if t < 16 else tuple(tp + (.9, -.5, 2.7)), (.62, .10, .16), (.02, .02, .022), 15))
    if vis(t, 20, 38.9): g.append(box(key([(20, (51.0, 1.75, 2.45)), (33, (51.0, 1.75, 2.45)), (35, (50.6, 3.1, .85))], t), (.62, .10, .16), (.02, .02, .022), 15))
    if t >= 38.9: g.append(box((50.6, 3.1, .85), (.62, .16, .10), (.02, .02, .022), 60))
    if t > 28.5: g.append(box(key([(28.5, (51.6, -1.2, -.5)), (29.6, (52.6, -1.6, .85)), (34, (54.0, -2.5, .85)), (50, (55.0, -3.1, .85))], t) + (0, 0, .06 * osc(t, 1.9)), (.80, .42, .42), ORANGE, 40 + 6 * osc(t, 2.3), 8 * osc(t, 1.9)))
    if vis(t, 23.5, 34):
        for i in range(9): x, y = key([(23.5, (47.5, 7.6)), (26, (46.0, 9.0)), (33, (54.0, 5.6))], t - .10 * i); g.append(box((x + .5 * math.sin(i * 5 + t * 3), y + .4 * math.cos(i * 3 + t * 4), .22), (.22, .22, .10), (.72, .82, .80), 40 * i))
    return g
def f050c(t, pl):
    st = max(0, 1 - max(0, t - 21) / 5); sk = max(0, t - 29); rp = np.array(key([(0, (51.6, .2, -6.6)), (6, (51.8, .8, -7.2)), (12, (51.8, 1.6, -8.4)), (30, (51.8, 1.6, -8.4)), (33, (51.4, 1.6, -7.2)), (37, (51.0, 1.8, -6.6))], t)) + (osc(t, .9, .12) * st, osc(t, 1.3, .14) * st, osc(t, 1.1, .12) * st)
    tp = np.array(key([(0, (53.2, -1.6, -5.2)), (3, (52.9, -.9, -6.4)), (6, (52.8, -.4, -5.8)), (12, (53.0, .6, -8.0)), (29, (53.0, .6, -8.0)), (36, (55.0, .2, -21))], t)) + (osc(t, .6, .20) * st, osc(t, .8, .22) * st, osc(t, .7, .16) * st); j = 14 * st if vis(t, 15, 23) else 5 * st
    g = [man(R, *rp, yaw=205 - 180, lean=6 + osc(t, 1.2, 5 * st), hp=key([(12, (0,)), (22, (10,)), (26, (30,)), (31, (-20,))], t)[0], reach=(51.2, 3.4, -1.9, 1) if vis(t, 11, 30) else tuple(tp + (0, 0, 4.2))), man(T, *tp, yaw=key([(0, (190,)), (12, (190,)), (14, (28,)), (29, (28,)), (36, (60,))], t)[0], lean=osc(t, .55, j) + key([(27, (0,)), (36, (-62,))], t)[0], hp=key([(0, (-20,)), (22, (-25,)), (27, (15,)), (31, (-20,))], t)[0], reach=tuple(rp + (0, 0, 2.6 if vis(t, 3, 12) else 5.2)) if t < 24 else None)]
    if vis(t, 14.0, 24):
        for i in range(22): a = (t - 14 - i * .10); g.append(box(tp + (.4 * math.sin(i * 7), .4 * math.cos(i * 5), 5.2 + a * 1.9), (.10 + .10 * (i % 3),) * 3, (.72, .88, .86), 25 * i, 40)) if a > 0 and tp[2] + 5.2 + a * 1.9 < -.3 else None
    if t > 23: g.append(box(tp + (.3 + .1 * osc(t, 3), .3, 4.2 + .25 * osc(t, 4)), (.03, .32, .5), (.92, .90, .80), 40 * osc(t, 5), 10))
    if t > 30.5: g.append(man(B, *key([(30.5, (49, -10, -14)), (36.0, (51, -4, -6.6))], t), yaw=40, lean=34))
    return g
def f060(t, pl):
    lay = key([(0, (52.0, -1.6, -6.0)), (1.6, (51.8, -2.2, -3.6)), (3.6, (49.4, -3.5, .9))], t); g = []; dead = t > 19.5
    hand = key([(3.6, (50.3, .9, 1.3)), (5.2, (50.4, .6, 1.2)), (6.2, (51.3, .9, 2.7)), (12.6, (51.4, 1.0, 2.8)), (15, (51.0, 2.4, 2.9)), (16.5, (51.1, 3.0, 2.6)), (18, (51.1, 3.0, 2.6)), (20, (50.6, .9, 1.0))], t)
    crawl = key([(8.6, (0,)), (11.6, (.5,))], t)[0]; ln = key([(0, (0,)), (1.6, (20,)), (3.6, (58,)), (20, (60,)), (21.5, (90,))], t)[0]; g.append(man(R, lay[0], lay[1] + crawl, lay[2], yaw=78, lean=ln, sit=key([(1.6, (0,)), (3.6, (.35,)), (20, (.35,)), (21.5, (.1,))], t)[0], hp=key([(3.6, (-30,)), (20, (-34,)), (21.5, (4,))], t)[0], hy=key([(19.8, (0,)), (21.4, (20,))], t)[0], reach=(*(hand + (0, crawl * .4, .2 if vis(t, 7.0, 7.15) or vis(t, 12.8, 12.95) else 0)), -1) if t > 3.6 else None, gun=t > 5 and t < 15.4))
    bz = key([(3.8, (-9,)), (5.2, (-4.6,)), (6.6, (-2.6,)), (7.05, (-2.4,)), (7.8, (-3.0,)), (12.8, (-3.1,)), (17.2, (-3.3,)), (19, (-10,))], t)[0]; bl = key([(5.2, (6,)), (7.0, (12,)), (7.5, (-14,)), (9.5, (-4,)), (12.8, (-4,)), (13.3, (-20,)), (17.2, (-22,)), (19, (-50,))], t)[0]
    if t < 19: g.append(man(B, 52.3, 3.5, bz, yaw=250, lean=bl, hp=key([(12.8, (0,)), (13.3, (-30,)), (15, (20,))], t)[0], reach=(51.5, 2.0, 4.2, 1) if t < 7.1 else (51.1, 3.05, 2.5, -1) if t < 17.2 else None))
    if t < 7.8: k = key([(5.2, (52.0, 2.3, 2.6)), (6.8, (51.5, 2.0, 4.4)), (7.1, (51.5, 2.0, 4.4)), (7.8, (52.8, 1.2, -1))], t); g.append(box(k, (.08, .10, .85), STEEL, 0, 25)) if t > 5.2 else None
    return g
def f065(t, pl):
    y = key([(8.5, (-4.4 + 1,)), (14, (-1.6,)), (18, (1.6,))], t)[0]; return [man(R, key([(8.5, (50.0,)), (14, (50.0,)), (18, (47.4,))], t)[0], y, key([(14, (.98,)), (18, (1.5,))], t)[0], yaw=key([(0, (78,)), (12, (78,)), (18, (150,))], t)[0], lean=key([(0, (90,)), (2.5, (90,)), (3.3, (85,)), (4, (90,)), (5.6, (90,)), (6.5, (78,)), (9, (80,)), (18, (84,))], t)[0], hp=key([(1, (4,)), (3.3, (-14,)), (4, (4,)), (5.6, (0,)), (6.4, (-34,)), (18, (-28,))], t)[0])]
def f070a(t, pl): 
    x, y = key([(0, (42.8, 3.2)), (3.5, (38.4, 2.2)), (12, (38.4, 2.2))], t); g = [man(R, x if t < 3.5 else key([(3.5, (38.4,)), (6.6, (33.6,)), (9.0, (33.6,))], t)[0], y, 1.55 if t < 4.5 else 1.35, yaw=188, lean=key([(0, (84,)), (3.5, (84,)), (6.6, (10,)), (7.6, (2,)), (8.4, (4,)), (9.1, (88,))], t)[0], sit=key([(4, (0,)), (6.4, (.56,)), (8.3, (.56,)), (9.1, (0,))], t)[0], hp=key([(0, (-30,)), (6.6, (-5,)), (8.2, (6,)), (9.1, (6,))], t)[0], roll=key([(8.3, (0,)), (9.1, (14,))], t)[0], reach=(32.0, 2.8, 3.4, 1) if vis(t, 3.4, 8.2) else None)]; return g
def f070b(t, pl):
    p = key([(4, (33.6, 2.2, 1.55)), (8, (33.6, .4, 1.55)), (12, (34.0, -1.4, 1.55)), (16, (30.6, -1.8, 2.0)), (18, (28.0, -1.8, 2.6))], t); return [man(R, *p, yaw=key([(0, (188,)), (4, (188,)), (8, (205,)), (13, (190,)), (16, (180,))], t)[0], lean=88, roll=key([(2, (14,)), (4, (0,))], t)[0] + osc(t, 2.0, 5 if t > 4 else 0), hp=key([(1.5, (6,)), (3, (-30,)), (18, (-26,))], t)[0])]
def f080(t, pl):
    if t < 5: return [man(R, *key([(0, (28.6, -.6, 2.6)), (3.4, (27.6, 1.4, 2.6)), (5, (26.9, 3.4, 2.4))], t), yaw=92, lean=key([(0, (82,)), (3.0, (80,)), (5, (30,))], t)[0], hp=-20)]
    cry = vis(t, 15.0, 18.2); hand = key([(7, (26.2, 3.7, 5.0)), (8.4, (26.4, 3.9, 6.0)), (10.5, (26.4, 3.9, 6.0)), (12, (26.6, 3.9, 4.3)), (24.5, (26.6, 3.9, 4.3)), (26, (26.1, 3.4, 5.1)), (27.4, (26.4, 3.9, 6.0)), (33, (26.4, 3.9, 5.9))], t) + (0, 0, .10 * osc(t, .8) if vis(t, 12, 24) else 0)
    x, y, z = key([(5, (26.9, 3.4, 2.4)), (6.8, (26.4, 5.0, 2.35))], t); return [man(R, x, y, z, yaw=key([(5, (92,)), (7.0, (262,))], t)[0], sit=key([(5, (0,)), (6.8, (.47,))], t)[0], lean=key([(5, (30,)), (6.8, (0,)), (12, (0,)), (13.5, (14,)), (15, (14,)), (15.4, (30,)), (18, (30,)), (19.5, (14,)), (24, (14,)), (25.5, (2,))], t)[0], roll=key([(15, (0,)), (15.4, (-22,)), (18, (-22,)), (19, (0,))], t)[0] + (osc(t, .28, 1.6) if cry else 0), hp=key([(5, (-20,)), (7, (-12,)), (11, (-12,)), (12.5, (34,)), (24, (34,)), (25.5, (0,))], t)[0], reach=(*hand, -1) if t > 7 else None)]
def lad(z): return 34.2 - (z - 1.3) * .43                                     # the ladder leans forward as it goes up: x for a height
def climber(t, z, lean=-22, **k): return man(R, lad(z) + 1.0, -5.2, z, yaw=180, lean=-lean, **k)
def f090a(t, pl):
    sh = osc(t, .23, 1.2); 
    if t < 4.5: return [man(R, lad(1.35) + 1.0, -5.0, 1.35, yaw=184, sit=.6, lean=key([(3, (-4,)), (4.5, (0,))], t)[0], roll=sh, hp=key([(0, (14,)), (2, (14,)), (3.2, (-34,))], t)[0])]
    z = key([(4.5, (1.35,)), (7, (1.6,)), (9.5, (2.9,)), (11.2, (2.9,)), (12.4, (1.35,))], t)[0]; ln = key([(4.5, (0,)), (7, (22,)), (11.4, (22,)), (12.6, (-14,)), (13.6, (-24,))], t)[0]; return [man(R, lad(z) + 1.0 if t < 12.4 else 35.2, -5.0, z, yaw=184, lean=ln, sit=key([(4.5, (.6,)), (6.5, (0,)), (12, (0,)), (13.4, (.65,))], t)[0], roll=key([(10.2, (0,)), (10.6, (12,)), (13.6, (26,))], t)[0] + sh * (t < 9), hp=key([(6, (-20,)), (10.5, (-24,)), (12, (10,)), (13.8, (40,))], t)[0], reach=(lad(z + 4.4) - .3, -4.6, z + 5.0, 1) if vis(t, 6, 11.2) else None)]
def f095(t, pl):
    ly = key([(10.4, (1,)), (13.6, (0,))], t)[0]; g = [man("BOY", 32.6, -.4 + .4 * ly, 1.32 + .25 * ly, yaw=key([(10.4, (-80,)), (13.6, (40,))], t)[0], lean=88 * ly, hp=key([(0, (6,)), (4.2, (6,)), (5, (-32,)), (10.4, (-32,)), (13.4, (-12,))], t)[0], hy=key([(4.2, (0,)), (5, (-50,)), (10.4, (-50,)), (13, (20,))], t)[0])]
    pull = osc(t, 1.5); g.append(man("FATHER", 32.6, 4.0, 1.3, yaw=92, sit=.46, lean=22 + 5 * pull, hy=0, reach=(32.9, 6.4 + .25 * pull, 3.8 + .5 * pull, 1)))
    if t < 16.8:
        p = np.array(key([(0, (33.6, 1.9, 1.55)), (8.6, (33.6, 1.9, 1.55)), (14.6, (34.2, 4.8, 1.6)), (15.6, (34.3, 6.6, 4.9)), (16.7, (34.4, 8.6, 1))], t)) + (0, 0, abs(math.sin(t * 6.2)) * .7 if t < 14.6 and int(t * 1.1) % 3 else 0); g.append(box(p, (1.25, .22, .48), (.78, .10, .06), 90 + 25 * osc(t, .5), 20 * osc(t, .4), 70))
    return g
def f090c(t, pl):
    ks = [(0, (1.35,)), (5, (1.35,)), (7.5, (2.6,)), (11, (2.6,)), (12.5, (3.8,)), (16, (3.8,)), (16.6, (3.3,)), (22, (3.3,)), (24, (4.4,)), (27, (4.4,)), (28.6, (5.5,)), (31.6, (5.5,)), (33.4, (6.6,)), (36, (6.6,))]; z = key(ks, t)[0]; out = vis(t, 16.2, 21.4)
    if t < 3: return [man(R, 35.2, -5.0, 1.4, yaw=184, lean=-24, roll=key([(1.6, (26,)), (3, (4,))], t)[0], sit=.65, hp=key([(0, (40,)), (1.4, (40,)), (2.8, (-20,))], t)[0])]
    ln = key([(3, (-24,)), (5, (20,)), (16, (22,)), (16.8, (8,)), (21, (8,)), (22, (22,))], t)[0]; g = [man(R, lad(z) + 1.0, -5.2, z, yaw=182, lean=ln, roll=osc(t, 2.6, 5) if out else key([(3, (4,)), (4.5, (0,))], t)[0], sit=key([(3, (.65,)), (5, (0,))], t)[0], hp=key([(5, (10,)), (15, (10,)), (16.4, (42,)), (21, (42,)), (21.8, (-20,)), (27.4, (-20,)), (28, (24,)), (31, (24,)), (32, (-24,))], t)[0], reach=None if out else (lad(z + 4.2) - .3, -4.7, z + 4.5 + (.5 * osc(t, 1.7)), 1))]
    if t > 5: c = P((lad(z) + 1.0, -5.2, z)); q = ((lad(z) + 1.0) - .55 * (ln / 22) * 1.0 - .9, -5.2, z + 3.7); g.append(box((q[0] + .55, -5.2, q[2]), (1.25, 1.65, .16), ROPE, 0, 20)); g.append(arm((q[0] + .1, -5.2, q[2] + .1), (lad(q[2] + 1.3) + .1, -5.2, q[2] + 1.35), ROPE, .09))
    return g
def f090b(t, pl):
    if t < 5: z = key([(0, (3.4,)), (2.2, (4.8,)), (3.2, (4.8,)), (5, (6.6,))], t)[0]; return [man(R, lad(z) + .7, -5.2, z, yaw=180, lean=20, hp=-10, reach=(29.4, -4.6, 10.8, 1))]
    x, y, z = key([(5, (lad(6.6) + .7, -5.2, 6.6)), (7, (33.0, -5.1, 9.6)), (8.5, (32.0, -4.9, 9.65)), (11, (32.0, -4.3, 9.65))], t); return [man(R, x, y, z, yaw=key([(5, (180,)), (11, (172,))], t)[0], lean=key([(5, (20,)), (7, (76,)), (8.5, (88,))], t)[0], spin=key([(9, (0,)), (10.8, (160,))], t)[0], hp=key([(5, (-20,)), (9, (4,))], t)[0])]
def seated(t, hy=-24, **k): return man(R, 20.45, 0, 9.35, yaw=180, sit=.34, hy=hy, **k)
def f100a(t, pl):
    if t < 4: return [man(R, *key([(0, (24.8, 1.8, 9.23)), (2.6, (21.6, 1.5, 9.23)), (4, (20.45, 0, 9.35))], t), yaw=180, lean=key([(0, (34,)), (2.6, (30,)), (4, (4,))], t)[0], sit=key([(2.6, (0,)), (4, (.34,))], t)[0], hy=key([(2.6, (0,)), (4, (-24,))], t)[0], hp=key([(2.6, (10,)), (4, (8,))], t)[0])]
    h = (18.2 + .05 * osc(t, .9), -.4 + .1 * osc(t, 1.3), 12.0 + .08 * osc(t, .7)); return [seated(t, lean=key([(4, (4,)), (6, (26,)), (14, (26,)), (15, (24,))], t)[0], hp=key([(4, (8,)), (6, (34,)), (15, (30,))], t)[0], reach=(*h, 1))]
def f100b(t, pl): return [seated(t, hy=key([(3.3, (-24,)), (4.5, (-92,)), (7.2, (-92,)), (8.4, (-24,))], t)[0], lean=key([(0, (24,)), (3.2, (24,)), (4.4, (0,))], t)[0] , hp=key([(0, (32,)), (3.0, (32,)), (4.2, (-8,))], t)[0], roll=osc(t, .14, .5) if t > 3 else 0, reach=(18.1, -.4, 12.1, 1) if t < 3.6 else (18.0, .5, 12.9, 1))]
def f100c(t, pl):
    mic = np.array((19.2, -.55, 13.1)); up = np.array((19.3, .6, 15.0)); h = key([(0, (18.4, .7, 13.6)), (1.2, mic), (11, mic), (12.2, up), (14, up), (15.4, (18.6, .2, 12.9)), (18, (18.6, .2, 12.9)), (18.8, (18.1, .9, 13.0))], t); s = t > 19.4
    g = [man(R, *key([(19.6, (20.45, 0, 9.35)), (21.4, (20.9, -1.7, 9.0)), (22.4, (21.4, -2.6, 8.2))], t), yaw=180, sit=key([(19, (.30,)), (22, (.45,))], t)[0], lean=key([(0, (0,)), (18, (3,)), (19.4, (8,)), (21.4, (-18,))], t)[0], roll=key([(19.4, (0,)), (21.6, (58,))], t)[0], hp=key([(0, (0,)), (8, (0,)), (9, (-14,)), (11, (-26,)), (14, (4,)), (18.6, (4,)), (19.6, (34,))], t)[0], reach=(*h, 1) if not s else None)]
    if t < 11.4: g.append(box(mic, (.22, .22, .32), (.02, .02, .02)))
    e = up + (0, 0, .25) if t < 13.4 else key([(13.4, up + (0, 0, .2)), (15.4, (18.4, -.1, 12.95))], t); g.append(box(e, (.30, .30, .62), ORANGE)); g.append(box(e + (0, 0, .42), (.13, .13, .13), (1.6, 1.4, 1.0) if t > 15.8 and (t * 1.0) % 1 < .3 else (.6, .6, .55))); return g
def f110a(t, pl): return [man(R, 25.3, -1.8, 9.3, yaw=178, lean=90, spin=-90, hp=key([(0, (14,)), (6.6, (14,)), (8.8, (-4,))], t)[0], hy=key([(7.4, (0,)), (9.4, (14,))], t)[0])]
def f110b(t, pl):
    k = t / 18; g = [];
    for x, y, v in ((-900, -330, 1), (-1050, -150, .8)): q = np.array((x + 130 * k * v, y + 30 * k, 3.)); g += [box(q, (42, 13, 9), (.75, .75, .72), -15), box(q + (0, 0, 9), (14, 10, 9), (.6, .6, .58), -15)]
    return g

CG = "COAST GUARD (radio)"; FM = "FISHERMAN (radio)"
# id, plate, seconds, title, staging, dialogue [(from, to, who, line)], action [(from, text)], plate options, drift (px, period, push from -> to)
SEQ = [
 ("SH010", "010a", 7, "The drop", None, [], [(0, "Forty feet down. A transmitter taped to a bale.")], {}, (5, 7, 1.10, 1.16)),
 ("SH010", "010b", 7, "The drop", f010b, [], [(0, "A knife saws the lashing.")], {}, (5, 6, 1.05, 1.08)),
 ("SH010", "010c", 16, "The drop", f010c, [(4, 7.5, CG, "Securité, securité, securité. Coast Guard Group Key West."), (7.8, 11.5, CG, "Armed boarding of a recreational vessel near Cay Sal Bank.")], [(0, "Three bales tear loose and rise. The diver follows.")], {}, (8, 8, 1.05, 1.05)),
 ("SH015", "015", 15, "The boat", f015, [], [(0, "The bales break the surface. Teddy hauls them in, Brandt climbs aboard. Ray holds the boat.")], dict(sun=(.45, -.62, -.5)), (6, 6, 1.04, 1.07)),
 ("SH020", "020", 36, "Wreck divers", f020, [(.5, 3.6, FM, "Ray. Bank man was on the dock again. Asking where you keep her."), (3.9, 5.2, R, "Tell him Monday."), (5.6, 7.6, FM, "What are you doing out at Cay Sal anyway?"), (8, 9.2, R, "Wreck divers."), (9.8, 12.6, FM, "Your daddy fished that bank thirty years. Never needed divers."), (13, 14.8, R, "Daddy didn't owe the bank.")], [(0, "Ray on the radio above. Below, the two bring the bales in."), (17.5, "He sees the cargo: it isn't from a wreck."), (25, "Teddy looks up at him."), (28.6, "Ray picks up the mic. He hangs it back up.")], dict(gain=1.3, top=True), (4, 6, 1.03, 1.10)),
 ("SH030", "030", 48, "The plan", f030, [(3.6, 5, B, "He made us sandwiches."), (5.4, 6.4, T, "So eat one."), (8.4, 11, B, "We could just pay him. He's a fisherman."), (11.6, 14.4, T, "He's a man who knows where the drop is. They use this spot every month."), (15.4, 17.6, T, "It's not your decision, Brandt. Or mine."), (17.9, 20.2, T, "I pay him. Five short, so he counts it twice."), (20.4, 23.6, T, "While he counts, I step out of the way. You walk up behind him and shoot him."), (23.8, 25.8, T, "A man counting money doesn't turn around."), (26.4, 27.4, B, "And the money?"), (27.8, 31, T, "Comes back to us. Your end too. We meet their boat at dark."), (44.6, 46.8, T, "Ray! Come down and get paid!")], [(0, "Brandt dries a pistol. Ray's footsteps cross the ceiling."), (31.4, "Brandt looks at the pistol. He nods."), (37, "The footsteps stop. Both look up. The anchor chain roars out.")], dict(sun=(-.25, .75, -.6), gain=.72), (3, 9, 1.02, 1.05)),
 ("SH030", "035", 7, "Insert: the keys", f035, [], [(0, "Ray shuts the engines down and pockets the keys on their orange float.")], dict(sun=(.42, .74, -.5)), (2, 5, 1.04, 1.06)),
 ("SH040", "040", 46, "The count", f040, [(14, 15, T, "Count it."), (15.1, 16.3, R, "I trust you."), (16.5, 18, T, "Just count it, Ray."), (22.6, 24.2, R, "Twenty. We said twenty-five."), (24.3, 25.4, T, "Count it again.")], [(0, "Teddy comes out with the envelope. Ray comes down the ladder."), (18.4, "Ray counts to humor him. Brandt appears in the door behind him."), (25.7, "Ray counts again. Brandt sneaks closer, and stops when Ray looks up."), (35, "The gun comes up. Teddy nods. Ray sees it."), (37.9, "The shot goes low. Ray goes over the side.")], {}, (3, 6, 1.03, 1.03)),
 ("SH050", "050a", 16, "The keys came up", f050a, [], [(0, "He sinks. A second shot dies an arm's length away."), (6, "He swims under his own hull to the stern.")], {}, (9, 7, 1.06, 1.06)),
 ("SH050", "050b", 41, "The keys came up", f050b, [(6, 9, B, "Keys are gone. He's down there in the coral with them."), (12.6, 15.4, B, "I'll go down for them. Take this. Watch the water."), (31, 33, T, "Brandt! The keys came up!")], [(0, "Ray hides in the gap under the swim platform."), (17, "Teddy kneels a foot above him. Brandt dives for the keys."), (24, "Brandt's bubbles go out, then turn back toward the stern."), (28.3, "Ray lets the orange float go."), (34, "Teddy lies down and reaches for it."), (38, "Ray takes his wrist.")], {}, (6, 5, 1.05, 1.12)),
 ("SH050", "050a", 37, "The keys came up", f050c, [], [(0, "Teddy grabs him and climbs him. His thumb goes into the wound."), (11.5, "Ray hooks the ladder and pulls them both under."), (14, "The air comes out of him."), (22, "Teddy's hands slow. The store tag turns in the water."), (29, "Ray lets go. Below, a diver looks up.")], {}, (9, 7, 1.10, 1.22)),
 ("SH060", "060", 24, "Two shots", f060, [(9.6, 11.6, B, "Ray. It wasn't my --")], [(0, "Ray drags himself onto the platform. The pistol."), (4.4, "Brandt comes up the ladder with the knife."), (7, "First shot: the chest."), (12.8, "Second shot: the throat."), (14.4, "Ray opens the locked fingers. Brandt slides away."), (20, "Ray faints.")], {}, (8, 5, 1.05, 1.08)),
 ("SH070", "060", 17, "The shadow: afternoon", f065, [], [(0, "Hours later. His cheek is glued to the wood by his own blood."), (5.6, "He finds both holes in his thigh, then crawls for the transom door.")], dict(gain=.95), (8, 6, 1.05, 1.05)),
 ("SH070", "070a", 13, "The shadow: afternoon", f070a, [], [(0, "He pulls himself upright. His face goes grey. He drops.")], {}, (3, 6, 1.03, 1.05)),
 ("SH070", "070b", 18, "The shadow: sunset", f070b, [], [(0, "He opens his eyes at sunset and crawls to the salon door.")], {}, (3, 6, 1.05, 1.05)),
 ("SH080", "080", 34, "The towel", f080, [], [(0, "He gets to the couch."), (7, "Water, in sips."), (12, "He packs the wound with the dish towel."), (15, "He screams into the cushion."), (25, "He eats the sandwich he made for them.")], dict(gain=1.35), (3, 9, 1.02, 1.05)),
 ("SH090", "090a", 16, "Eight rungs", f090a, [], [(0, "Night. The foot of the ladder, shivering."), (5, "Rung two. The wound tears open. He slides back down.")], dict(gain=1.9), (3, 6, 1.03, 1.05)),
 ("SH095", "070a", 19, "1934 (stand-in set)", f095, [(4.6, 5.8, "FATHER", "Get up."), (7.2, 10.4, "FATHER", "Nobody comes out here for you, Ray. You get up yourself.")], [(0, "Inside the faint: Ray, 8, on his father's snapper boat."), (10.6, "The snapper fights until it goes over the side. The boy gets up.")], dict(old=True), (6, 5, 1.12, 1.16)),
 ("SH090", "090a", 36, "Eight rungs", f090c, [], [(0, "The stars have moved."), (4, "He ties himself to the ladder, one knot for every rung."), (16, "He faints. The rope holds him."), (21.6, "Rung five. Rung six. Rung seven.")], dict(gain=1.9), (3, 6, 1.05, 1.02)),
 ("SH090", "090b", 13, "Eight rungs", f090b, [], [(0, "He rolls over the top.")], dict(gain=1.7), (3, 6, 1.03, 1.05)),
 ("SH100", "100a", 15, "Wires", f100a, [], [(0, "The helm. He strips the torn wires with his teeth.")], dict(gain=1.35), (3, 7, 1.03, 1.06)),
 ("SH100", "100b", 9, "Wires", f100b, [], [(0, "He finds the pairs and twists them."), (3, "The diesels cough and catch.")], dict(gain=1.35), (3, 7, 1.04, 1.06)),
 ("SH100", "100c", 24, "Wires", f100c, [(1.6, 5.4, R, "Mayday. Miss Alma. Cay Sal Bank. Man shot.")], [(0, "Channel 16."), (6, "Static. No answer."), (11, "He turns on the emergency beacon."), (18, "He reaches for the throttles, and slides to the floor.")], dict(gain=1.35), (3, 7, 1.03, 1.05)),
 ("SH110", "110a", 14, "One", f110a, [(3, 6, "VOICE (radio)", "-- Alma, Miss Alma, do you --"), (7.5, 10.5, "VOICE (radio)", "-- position -- Miss Alma --")], [(0, "Full sun. His eyelids open a crack.")], {}, (3, 8, 1.03, 1.12)),
 ("SH110", "110b", 18, "One", f110b, [], [(0, "Two boats come across the bank. Too far to tell whose they are.")], {}, ("crane",)),
]
