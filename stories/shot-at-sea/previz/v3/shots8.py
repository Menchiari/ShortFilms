"""Animatic v8: the staging of draft 18 (Leonard's notes on v7, 2026-12-28), one function per shot. Each returns (camera, props, stains, sun or None, extra) at time t.
extra: chair (degrees the helm chair is turned), puffs, lens (seconds since the blood hit the glass).
CONTINUITY: where a person is at the end of a shot is where they are at the start of the next one. Places used by more than one shot are the constants below; graybox_v8.py chain checks them.
CAMERA: a real, heavy 35mm camera. One lens per shot, one rig per shot, no zoom. Pans and moves are slow (graybox_v8.py speed checks them)."""
import shots7 as s7
from shots7 import *
from gray8 import *
HIDE_ = (41.05, -.75, 1.3); DEAD = (43.6, 4.75, 1.3); DOOR = (27.3, -1.75, 2.35); SEAT = (18.95, 0, 11.45); REST = (26.8, .5, 9.3); KEYS = np.array((18.0, 1.15, 13.05)); GUNP = (50.0, 2.5, .82)
POSE.update(
    TOPPLE=((-.2, -2.7, .5), (-.15, -1.45, .6), (0, -.2, .6), (1.2, .2, .45), (2.3, -.2, .3)), CROUCH=((.75, 0, 3.3), (.35, 0, 2.4), (-.3, 0, 1.3), (.75, 0, 1.45), (.05, 0, .26)), PEER=((2.1, 0, 1.35), (1.2, 0, 1.6), (-.2, 0, 1.55), (.55, 0, .55), (-.9, 0, .3)),
    NOD=((.95, -.25, 2.35), (.35, -.1, 1.65), (0, 0, .5), (1.45, 0, .45), (1.6, 0, -1.1)), SLIDE=((-1.1, 1.7, 1.25), (-.55, 1.05, .95), (-.1, .4, .4), (1.2, .2, .3), (1.5, .1, -1.1)), FALLEN=((-2.35, .35, .46), (-1.2, .2, .62), (0, 0, .6), (1.1, .4, .5), (1.4, -.8, .3)),
    ONRAIL=((1.25, 0, 4.25), (.75, 0, 3.6), (-.05, 0, 2.75), (.05, 0, 1.5), (0, 0, .26)), BACKOFF=((-.5, 0, 5.1), (-.25, 0, 4.0), (.1, 0, 2.8), (.45, 0, 1.5), (.0, 0, .26)), HALFUP=((1.3, 0, 2.2), (.6, 0, 1.6), (-.3, 0, .9), (-1.4, 0, .1), (-2.2, 0, -1.3)))
gray7.PLAIN.pop("CLIMBUP", None)
def dead(): b = who(B, [(0, DEAD, 270, "FLOORSIT")], 0); f = b.n[0]; return [b, Prop([cap(f + (0, -.42, .10), f + (0, -.42, -.35), .36)], BLOOD)]
DSTAIN = stain([(43.6, 4.6), (43.3, 3.6)], 1.3, .7)
def burst(t, t0, p, n=10, spread=.6, seed=1, up=1.6, life=2.6, r=.09):        # bubbles
    R_ = np.random.RandomState(seed); L = []
    for i in range(n):
        q = R_.rand(4); a = t - t0 - .9 * q[3]
        if 0 < a < life: L.append((np.array(p) + ((q[0] - .5) * spread + .1 * math.sin(5 * a + i), (q[1] - .5) * spread, up * a), r * (.5 + q[2]), (.86, .95, .98), .85 * (1 - a / life)))
    return [q for q in L if q[0][2] < .05]
def cloud(t, t0, P, n, r0=.35, grow=.16, k=.42, seed=3):                      # blood let out along the path P(t)
    R_ = np.random.RandomState(seed); L = []
    for i in range(n):
        b = t0 + i * .32; a = t - b
        if a > 0: q = R_.rand(3) - .5; L.append((np.array(P(b)) + q * .5 + q * .30 * a + (0, 0, .05 * a), r0 + grow * a ** .8, (.26, .015, .02), k * math.exp(-a / 9)))
        else: break
    return L
def money(t, t0, p, d, n=18, floor=1.34, seed=5):
    R_ = np.random.RandomState(seed); g = []; a = t - t0
    if a <= 0: return g
    for i in range(n):
        q = R_.rand(6); v = np.array(d) * (.35 + q[0]) + ((q[1] - .5) * 5, (q[2] - .5) * 5, 2 + 4.5 * q[3]); s = 1 - math.exp(-1.5 * a); x = np.array(p) + v * s / 1.5; x[2] = max(floor if x[1] > -6.3 else -9, p[2] + v[2] * s / 1.5 - 2.3 * max(0, a - .25) ** 1.25 + .15 * math.sin(6 * a + i)); g.append(Prop([bx(x, (.52, .22, .02), .008, 360 * q[4] + 150 * a, 40 * math.sin(5 * a + i), 50 * math.sin(4 * a + 2 * i))], (.50, .60, .42)))
    return g
def cuda(p, y, t): d = np.array((math.cos(math.radians(y)), math.sin(math.radians(y)), 0)); l = np.array((-d[1], d[0], 0)); p = np.array(p, float); w = .10 * math.sin(3 * t); return Prop([cap(p + d * 2.1, p + d * 1.1, .07, .21), cap(p + d * 1.1, p - d * 1.2 + l * w, .21, .16), cap(p - d * 1.2 + l * w, p - d * 2.1 + l * 2.2 * w, .15, .05), cap(p - d * 2.1 + l * 2.2 * w, p - d * 2.55 + l * 3 * w + (0, 0, .34), .05, .03), cap(p - d * 2.1 + l * 2.2 * w, p - d * 2.55 + l * 3 * w - (0, 0, .34), .05, .03)], (.62, .68, .70), .06)
def ex(**k): return k
# ------------------------------------------------------------------ SH010 one shot: the load alone, a careful diver, the knife, up with the bales
def s010(t):
    cut = 32.0; up = max(0, t - cut); z = key([(0, (0,)), (1.0, (.5,)), (2.5, (1.9,)), (5, (5.2,)), (8, (10.2,)), (14, (20.6,))], up)[0]; lz = -36.2 + z; dr = np.array((-.30 * up, .10 * up, 0)); base = np.array((56, 6, lz)); sp = 5 * up; sawing = 24.6 < t < cut; saw = math.sin(2 * math.pi * 1.2 * t) if sawing else 0; cutz = -38.15; sway = .8 * math.sin(.5 * t)
    g = bale(base + dr + (-.05, -.85 - .06 * up, 0), 5 + sp + sway, 2 * up) + bale(base + dr + (0, .9 + .07 * up, .05 * up), -6 - .6 * sp - sway, 0, 2 * up) + bale(base + dr + (0, .05, 1.35 + .18 * up), 12 + .5 * sp, -1.5 * up, 0, True)
    g.append(Prop([bx(C10 + (0, 0, .3), (1.3, .7, .65), .05)], (.60, .59, .56))); rb = base + dr + (0, 0, -.65)
    if up <= 0: g.append(Prop([cap(C10 + (0, 0, .6), rb, .075)], BONE))
    else:
        w = .35 * math.exp(-up * .5); q = [rb, rb + (w * math.sin(5 * up), .1, -.6), rb + (-w * math.sin(5 * up + 1), 0, -1.2)]; g.append(Prop([cap(q[0], q[1], .07), cap(q[1], q[2], .07)], BONE, .05)); e = C10 + (0, 0, .6); g.append(Prop([cap(e, e + (.15, .25, .9 * math.exp(-up)), .07), cap(e + (.15, .25, .9 * math.exp(-up)), e + (.5, .35, .15), .07)], BONE, .05))
    if 25.4 < t < cut + .3:
        for i in range(int(min(6, (t - 24.6) / 1.15))): a = i * 1.1; p = np.array((56 + .07 * math.cos(a), 6 + .07 * math.sin(a), cutz)); g += [Prop([cap(p, p + (.22 * math.cos(a), .22 * math.sin(a), .16), .018)], BONE), Prop([cap(p, p + (.20 * math.cos(a + .5), .20 * math.sin(a + .5), -.14), .018)], BONE)]
    hk = np.array((56.05 + .20 * saw, 6.52, cutz + .02)); K = [(0, (52.6, 10.8, -20.4), 312, "RISE"), (20.0, (55.8, 9.4, -36.2), 300, "RISE"), (23.0, (56.1, 8.25, -39.95), 268, "KNEEL"), (33.4, (56.1, 8.25, -39.95), 268, "KNEEL"), (36.5, (55.8, 8.2, -36.6), 262, "RISE"), (46, (54.2, 7.8, -28.6), 250, "RISE")]
    b = who(B, K, t); g.append(b)
    if 23.6 < t < cut + .6: g += knife(hk + (.04, -.12, 0), (.35, -1, .02), .62)
    d = b.n[1] - b.n[2]; a = math.radians(key([(q[0], (q[2],)) for q in K], t)[0]); bk = unit(np.cross(np.cross(d, (-math.cos(a), -math.sin(a), 0)), d)) * .66; g.append(Prop([cap(b.n[1] + bk, b.n[2] + bk, .27)], (.72, .72, .70)))
    P = sum([burst(t, 1.2 + 4.1 * i, b.n[0] + (0, 0, .5), 9, .5, i, 1.9, 4.) for i in range(11)], [])
    p = key([(0, (77.0, 23.5, -36.2)), (3, (77.0, 23.5, -36.2)), (24.5, (59.8, 9.9, -37.5)), (33, (59.8, 9.9, -37.5)), (46, (62.4, 12.2, -35.6))], t) + diver(t, .10); a = key([(0, (55.6, 7.2, -30.4)), (8, (55.6, 7.2, -30.6)), (17, (55.9, 7.0, -33.8)), (24.4, (56, 6.5, -37.9)), (32.6, (56, 6.5, -37.9)), (37.5, (55.2, 6.7, -32.8)), (41, (54.6, 6.8, -28.2)), (46, (54.0, 6.8, -21.0))], t)
    return camera(p, a + diver(t - .4, .10) * .7, 28, roll=.8 * math.sin(.6 * t)), g, [], None, ex(puffs=P)
def s015(t):
    g = [who(R, [(0, (21.4, 1.4, 9.23), 10, "STAND"), (1.8, (21.4, 1.4, 9.23), 0, "STAND"), (5.6, (28.9, -1.3, 9.23), 0, "STAND"), (10, (28.9, -1.3, 9.23), 0, "STAND")], t)]
    for i, (t0, x, y) in enumerate(((1.2, 54, 4.6), (2.4, 56.6, 3.0), (3.6, 59, 5.0))):
        z = key([(t0, (-3,)), (t0 + .8, (1.0,)), (t0 + 1.7, (.1,)), (t0 + 2.6, (.3,))], t)[0]
        if i == 0: q = key([(5.0, (x, y, z)), (7.4, (51.2, 3.4, .6)), (10, (47.6, 3.0, 3.9))], t); g += bale(q, 20, 25 * smooth((t - 7.2) / 1.6))
        else: g += bale((x, y, z), 30 * i + 4 * t)
    g.append(who(T, [(0, (46.4, 3, 1.3), 5, "STAND"), (10, (45.4, 3, 1.3), 5, "STAND")], t)); g.append(who(B, [(0, (60, 6.5, -6), 180, "RISE"), (3.8, (60, 6.5, -6), 180, "RISE"), (5.6, (59.5, 6.2, -4.4), 180, "RISE"), (10, (53.5, 5.4, -4.3), 180, "RISE")], t, label=False))
    return camera((38, 112, 2.1 + .3 * math.sin(.8 * t)), (32, 0, 8.4 + .4 * math.sin(.8 * t + .5)), 54, roll=.5 * math.sin(.7 * t)), g, []
# ------------------------------------------------------------------ SH020 one shot from the starboard side (same side as SH015): past his shoulder to a close 3/4 of his face, then only a pan to the helm
def s020(t):
    A = (28.9, -1.3, 9.23); K = [(0, A, 0, "ONRAIL"), (3.4, A, 0, "ONRAIL"), (6.4, A, 0, "STAND"), (12.6, A, 0, "STAND"), (13.8, A, 178, "STAND"), (17.2, (21.6, .55, 9.23), 178, "STAND"), (18.3, (21.0, .45, 9.23), 25, "STAND"), (19.5, SEAT, 20, "SIT"), (20.1, SEAT, 20, "SIT"), (22.6, SEAT, 180, "SIT"), (45.4, SEAT, 180, "SIT"), (46.8, SEAT, 95, "SIT"), (50, SEAT, 95, "SIT")]
    chair = key([(0, (-160,)), (20.1, (-160,)), (22.6, (0,)), (45.4, (0,)), (46.8, (-85,)), (50, (-85,))], t)[0]; g = [who(R, K, t)] + bale((39, -.9, 1.95), 5) + bale((39.1, 1.0, 1.95), -7) + bale(key([(0, (43.4, .6, 4.6)), (1.4, (41, .3, 4.6)), (2.4, (39, .05, 3.25))], t), 14, 0, 0, True)
    g.append(who(T, [(0, (44.6, .8, 1.3), 180, "STAND"), (2.4, (42.6, .8, 1.3), 180, "STAND"), (50, (42.6, .8, 1.3), 190, "STAND")], t)); g.append(who(B, [(0, (45.4, 4.6, 1.3), 270, "FLOORSIT")], t))
    p = key([(0, (25.2, 1.9, 14.7)), (1.4, (25.2, 1.9, 14.7)), (12.0, (31.7, .25, 14.7))], t); az = key([(0, (-22,)), (1.0, (-22,)), (12.0, (-151,)), (13.4, (-151,)), (18.4, (-179,)), (50, (-179,))], t)[0]; pi = key([(0, (-19.5,)), (1.4, (-19.5,)), (10.0, (-2,)), (13.0, (-2,)), (18.4, (-4,))], t)[0]; a, b = math.radians(az), math.radians(pi)
    return camera(p, p + (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)), 32), g, stain([(37.8, 1.9), (40.6, 2.6)], 1.3, .25 + .9 * smooth((t - 2) / 6), (.20, .14, .08), .8), None, ex(chair=chair)
# ------------------------------------------------------------------ SH030 the plan: one long take of the whole dialogue
BP, TP_ = [(0, (19.0, -.2, 2.35), 345, "STAND")], [(0, (22.6, -.1, 2.35), 180, "STAND")]
def s030(t): p = key([(0, (22.0, -5.0, 6.9)), (7, (22.0, -5.0, 6.9)), (22, (24.1, -1.75, 6.9)), (30, (24.1, -1.75, 6.9))], t); a = key([(0, (20.9, .3, 6.7)), (7, (20.9, .3, 6.7)), (22, (19.4, .05, 6.95)), (30, (19.4, .05, 6.95))], t); return camera(p, a, 19), plan(t, BP, TP_), []
def s030x(t): return camera((24.1, -1.65, 7.4), (19.2, .15, 7.3), 32), plan(t, BP, TP_), []
def s030y(t): return camera((17.75, -1.7, 7.4), (22.6, .1, 7.3), 32), plan(t, BP, TP_), []
# ------------------------------------------------------------------ SH035 his face, then down to the keys
def keyset(t, t0, on=True):                                                   # two switches on the panel; the keys turn, come straight out, go down to his pocket
    g = [Prop([bx(KEYS + (-.05, 0, -.02), (.06, .62, .62), .02)], (.30, .30, .31))] + [Prop([cap(KEYS + (-.02, s, 0), KEYS + (.02, s, 0), .075)], STEEL) for s in (-.15, .15)] + [Prop([cap(KEYS + (-.02, s, .2), KEYS + (.01, s, .2), .05)], (1., .85, .35) if t < t0 + .2 + .7 * i else (.10, .10, .10), glow=t < t0 + .2 + .7 * i) for i, s in enumerate((-.15, .15))]
    tw = [90 * smooth((t - t0 - .7 * i) / .35) for i in range(2)]; o = key([(t0 + 1.9, (0, 0, 0)), (t0 + 2.9, (.55, .05, .05)), (t0 + 3.9, (.60, .10, .10)), (t0 + 5.4, (.9, -.35, -1.5))], t)
    for i, s in enumerate((-.15, .15)): c = KEYS + (.04, s, 0) + o; g += [Prop([cap(c - (.14, 0, 0), c + (.12, 0, 0), .018)], (.80, .66, .28)), Prop([bx(c + (.20, 0, 0), (.17, .17, .035), .015, 0, 0, tw[i])], (.80, .66, .28))]
    e = KEYS + (.24, 0, 0) + o; f = e + (.10 + .02 * math.sin(3 * t), .02, -.30); return g + [Prop([cap(e + (0, -.15, 0), f, .012), cap(e + (0, .15, 0), f, .012)], (.7, .7, .7)), Prop([cap(f, f + (.02, 0, -.34), .10)], ORANGE)]
def dial(k): return [Prop([cap(np.array((17.95, -1.45 + .27 * i, 13.36)), np.array((17.97, -1.45 + .27 * i, 13.36)), .08)], (1., .85, .35) if k > i else (.10, .10, .10), glow=k > i) for i in range(4)]
def s035(t):
    t0 = 5.0; on = 4 if t < t0 + .25 else 0; K = [(0, SEAT, 180, "SIT"), (1.4, SEAT, 180, "SIT"), (2.2, SEAT, 160, "SIT"), (3.2, SEAT, 160, "SIT"), (4.0, SEAT, 180, "SIT")]
    p = np.array((20.6, 3.0, 14.15)); a = key([(0, (18.7, .1, 14.35)), (2.6, (18.7, .1, 14.35)), (5.2, (18.05, .95, 12.95))], t); return camera(p, a, 40), [who(R, K, t)] + keyset(t, t0) + dial(on), [], None, ex()
# ------------------------------------------------------------------ SH040 the count, all of it from one angle
def s040(t):
    HT = 34.2; RC = (40.3, -3.7, 1.3)
    KB = [(0, DOOR, 0, "STAND"), (20.5, DOOR, 0, "STAND"), (22.0, (29.0, -1.75, 2.35), 0, "STAND"), (24.6, (29.0, -1.75, 2.35), 0, "STAND"), (25.6, (28.4, -1.75, 2.35), 0, "STAND"), (27.4, (28.4, -1.75, 2.35), 0, "STAND"), (29.4, (31.4, -2.0, 1.3), -5, "STAND"), (31.4, (31.4, -2.0, 1.3), -8, "STAND"), (32.8, (32.6, -2.2, 1.3), -10, "STAND"), (38, (32.6, -2.2, 1.3), -10, "STAND")]
    KT = [(0, (28.9, -1.75, 2.35), 0, "STAND"), (1.8, (31.4, -1.7, 1.3), 0, "STAND"), (3.4, (35.2, -1.8, 1.3), 40, "STAND"), (4.2, (35.4, -1.9, 1.3), 175, "STAND"), (6.0, (35.4, -1.9, 1.3), 175, "STAND"), (6.6, (36.2, -1.45, 1.3), 175, "STAND"), (11.0, (36.2, -1.45, 1.3), 195, "STAND"), (11.8, (37.0, -1.9, 1.3), 10, "STAND"), (13.4, (40.6, -1.7, 1.3), 10, "STAND"), (14.2, (41.0, -.95, 1.3), 255, "STAND"), (24.6, (41.0, -.95, 1.3), 255, "STAND"), (25.8, (40.7, -2.0, 1.3), 190, "STAND"), (28.6, (36.4, -2.5, 1.3), 180, "STAND"), (31.0, (33.4, .9, 1.3), 200, "STAND"), (32.0, (33.4, .9, 1.3), 340, "STAND"), (38, (33.4, .9, 1.3), 340, "STAND")]
    KR = [(8.0, (29.3, -5.2, 9.3), 0, "STAND"), (8.8, (31.0, -5.2, 8.0), 0, "STAND"), (11.2, (34.4, -5.2, 1.3), 0, "STAND"), (13.6, RC, 45, "STAND"), (32.0, RC, 45, "STAND"), (33.0, RC, 172, "STAND"), (33.6, RC, 172, "STAND"), (HT, (40.5, -4.3, 1.3), 150, "BACKOFF"), (HT + .35, (41.4, -5.6, 1.7), 120, "SITRAIL"), (HT + .75, (42.6, -7.2, 4.0), 95, "TIP"), (HT + 1.15, (43.4, -9.4, 1.6), 85, "FOLD"), (HT + 1.6, (43.8, -10.4, -4), 80, "FOLD")]
    g = deck_bales() + [who(B, KB, t), who(T, KT, t)]
    if 8.0 < t < HT + 1.6: g.append(who(R, KR, t))
    if t > 10: e = key([(14.0, (41.1, -1.6, 4.9)), (14.6, (41.0, -2.4, 5.0)), (15.2, (40.9, -3.1, 5.0))], t); g += [Prop([bx(e, (.55, .30, .10), .02, 40)], (.72, .64, .46))] if 13.8 < t < HT else []
    if t > 28.8: h = key([(28.8, (32.0, -2.4, 3.6)), (32.8, (34.0, -2.7, 4.2)), (33.5, (34.0, -2.7, 5.0))], t); g.append(gun(h, (1, -.18, -.06)))
    if HT <= t < HT + .09: g.append(Prop([cap((34.9, -2.85, 5.05), (35.6, -2.95, 5.0), .22, .05)], (1, .95, .7), glow=True))
    return camera((46.6, .9, 6.0), (40.6, -.9, 5.5), 21), g + money(t, HT, (41.0, -4.2, 4.8), (4.0, -1.2, 0), 22), stain([(41.4, -4.8), (42.4, -5.6)], 1.3, .5) if t > HT + .1 else [], None, ex(lens=t - HT - .04)
# ------------------------------------------------------------------ SH050 under water, the platform, the drowning
def s050a(t):
    K = [(0, (43.4, -10.0, 4.5), 85, "FOLD"), (.8, (43.4, -10.0, 1.0), 85, "FOLD"), (1.5, (43.4, -10.0, -3.0), 85, "FOLD"), (4.5, (43.3, -9.9, -6.4), 92, "FOLD"), (6.0, (43.2, -9.8, -7.2), 100, "LIMP"), (7.4, (43.2, -9.8, -7.3), 110, "CLUTCH"), (9.0, (43.3, -9.6, -7.2), 100, "LIMP"), (10.4, (43.3, -9.6, -7.3), 95, "CLUTCH"), (12.6, (43.4, -9.4, -7.2), 85, "CLUTCH"), (14.4, (44.0, -7.8, -6.8), 60, "SWIM"), (17.6, (47.2, -3.2, -5.8), 40, "SWIM"), (20.4, (50.6, -1.2, -5.6), 10, "SWIM"), (22, (51.6, -.9, -5.4), 5, "RISE")]
    b = who(R, K, t); P = lambda q: key([(k[0], k[1]) for k in K], q) + (0, 0, -.4); f = cloud(t, 1.4, P, 64, .5, .22) + burst(t, 1.1, (43.4, -10, -3.4), 40, 2.6, 2, 2.2, 3, .13) + burst(t, 6.6, b.n[0], 14, .5, 6) + burst(t, 9.6, b.n[0], 10, .5, 7)
    g = [b] + ([cuda(key([(9.5, (58, -20, -10.5)), (14.5, (49.6, -13.2, -8.4)), (18.0, (50.4, -10.2, -7.6)), (22, (55.0, -7.0, -7.2))], t), key([(9.5, (128,)), (14.5, (95,)), (18, (50,)), (22, (35,))], t)[0], t)] if t > 9.5 else [])
    p = key([(0, (43.3, -11.3, -17.5)), (2.6, (43.3, -11.3, -17.5)), (12.5, (45.6, -23.0, -9.2)), (22, (55.0, -17.5, -7.0))], t) + diver(t, .10); a = key([(0, (43.4, -10.0, 0)), (2.6, (43.4, -10.0, -3.0)), (12.5, (43.4, -9.5, -6.6)), (22, (51.2, -1.4, -4.2))], t); return camera(p, a, 24, roll=1. * math.sin(.5 * t)), g, [], None, ex(puffs=f)
def cam50(t): zc = .10 * math.sin(1.1 * t); return key([(0, (62.5, -5.4, 1.55)), (9, (62.5, -5.4, 1.55)), (24, (60.4, -4.9, 1.55))], t) + (0, 0, zc), key([(0, (49.5, .2, 3.0)), (9, (49.5, .2, 3.0)), (24, (51.6, -.6, 1.25))], t)
def s050b(t):
    G = 28.8; KR = [(0, (51.6, -.9, -5.4), 5, "RISE"), (1.6, (51.6, -.9, -4.62), 5, "STAND"), (9.4, (51.6, -.9, -4.62), 5, "STAND"), (11.0, (51.8, -1.0, -7.6), 5, "STAND"), (G - .7, (54.2, -2.0, -7.6), 160, "RISE"), (G, (54.0, -1.9, -2.6), 160, "RISE"), (G + .7, (53.8, -1.7, -4.2), 160, "RISE"), (G + 1.6, (53.6, -1.6, -8), 160, "RISE")]
    KT = [(0, (45.6, 1.6, 1.3), 10, "STAND"), (8.4, (45.6, 1.6, 1.3), 10, "STAND"), (10.0, (47.4, 2.7, 1.3), 0, "STAND"), (11.6, (49.9, 2.4, .70), 0, "STAND"), (12.8, (50.0, 1.4, .70), 340, "STAND"), (14.2, (50.2, .9, .70), 335, "CROUCH"), (15.2, (50.2, .9, .70), 335, "CROUCH"), (16.4, (50.2, .9, .70), 335, "PEER"), (18.4, (50.2, .9, .70), 335, "PEER"), (19.6, (50.2, .9, .70), 335, "CROUCH"), (23.4, (50.2, .9, .70), 335, "CROUCH"), (24.6, (50.2, .9, .70), 330, "PEER"), (26.4, (50.5, .5, .72), 325, "BELLY"), (G - .1, (51.0, .15, .72), 325, "BELLY"), (G + .35, (52.2, -.7, .3), 325, "OVER"), (G + .9, (53.6, -1.6, -4.2), 325, "DOWN"), (G + 1.6, (53.8, -1.8, -8), 325, "DOWN")]
    g = []; f = []
    if t < 11.4 or t > G - .8: g.append(who(R, KR, t))
    if t < 11.4: g.append(who(B, [(0, (46.2, -2.6, 1.3), 10, "STAND"), (6.6, (46.2, -2.6, 1.3), 10, "STAND"), (7.6, (45.8, -2.2, 1.3), 150, "STAND"), (11.4, (34.5, 4.6, 1.3), 170, "STAND")], t))
    if t < G + 1.6: g.append(who(T, KT, t))
    g.append(gun(key([(0, (46.7, -2.0, 5.0)), (5.8, (46.7, -1.6, 5.0)), (6.6, (46.4, .8, 4.9)), (8.4, (46.4, .8, 4.9)), (11.6, (50.7, 1.7, 3.8)), (13.0, (50.8, 1.0, 3.6)), (14.2, (51.0, 1.5, 2.7)), (23.6, (51.0, 1.5, 2.7)), (24.8, GUNP)], t), (1, 0, -.4) if t < 24 else (.4, 1, 0)))
    for q in (17.0, 18.2, 19.4): f += [((p[0][0], p[0][1], .02), p[1] * 1.6, p[2], p[3]) for p in burst(t, q, (53.6, -1.7, 0), 12, .8, int(q * 10), 0, 1.6)]
    if t > 20.6: g += floaty(key([(20.6, (53.4, -1.6, -1.6)), (21.8, (53.4, -1.6, .06)), (G - .2, (54.7, -2.5, .06)), (G + .4, (54.4, -2.3, -.4)), (31, (55.6, -3.2, .06))], t), t)
    if t > G - .1: f += [((54.0 + 1.6 * (q[0] - .5) * k, -1.9 + 1.6 * (q[1] - .5) * k, .1 + 3.0 * q[2] * k * max(0, 1 - k * .7)), .16 + .25 * k * q[3], (.90, .93, .94), .8 * max(0, 1 - k * .75)) for q in np.random.RandomState(9).rand(50, 4) for k in [t - G + .1]]
    c = cam50(t); return camera(*c, 28, roll=.7 * math.sin(.8 * t)), g, [], None, ex(puffs=f)
def s050d(t):
    E = 14.5; k = (1 - smooth((t - 12.0) / 2.5)) * smooth(t / .8); w = lambda a, f=0: a * k * (math.sin(5.1 * t + f) + .6 * math.sin(8.3 * t + 2 * f))
    KT = [(0, (54.2, -2.0, -2.0), 200, "DOWN"), (.9, (54.4, -1.8, -4.4), 200, "SWIM"), (1.8, (53.3, -1.1, -4.0), 200, "CLUTCH"), (3.0, (53.4, -1.0, -3.6), 215, "RISE"), (3.8, (53.0, -.6, -4.4), 225, "CLUTCH"), (5.0, (53.2, -.9, -3.5), 200, "RISE"), (6.0, (53.0, -.4, -4.6), 235, "CLUTCH"), (7.2, (53.4, -.4, -4.2), 200, "LIMP"), (8.0, (53.0, -.3, -4.6), 230, "CLUTCH"), (9.2, (53.2, -.5, -4.0), 215, "RISE"), (10.4, (53.0, -.2, -4.7), 230, "CLUTCH"), (11.6, (53.0, -.3, -4.6), 225, "RISE"), (12.8, (52.9, -.2, -4.8), 230, "CLUTCH"), (E, (52.9, -.2, -4.9), 230, "LIMP"), (16.0, (53.0, -.25, -5.0), 230, "LIMP"), (23, (53.5, -.6, -8.4), 245, "LIMP")]
    KR = [(0, (52.6, -1.2, -4.2), 20, "RISE"), (1.4, (52.0, -.3, -4.8), 25, "CLUTCH"), (3.6, (51.8, .2, -5.4), 40, "CLUTCH"), (5.0, (51.7, .8, -4.9), 60, "CLUTCH"), (16.0, (51.7, .8, -5.0), 60, "CLUTCH"), (18.0, (51.6, .5, -4.4), 40, "RISE"), (20.4, (51.9, -.4, -3.8), 10, "RISE"), (23, (52.0, -.6, -3.2), 5, "RISE")]
    J = lambda K, a: [(q[0], np.array(q[1]) + (w(.30 * a), w(.34 * a, 1), w(.26 * a, 2)), q[2] + w(16 * a, .5), q[3]) for q in K]; tb, rb = who(T, J(KT, 1), t), who(R, J(KR, .35), t); P = lambda q: key([(a[0], a[1]) for a in KR], q) + (0, 0, -.6)
    f = cloud(t, .5, P, 70, .3, .10, .30) + burst(t, 0, (53.8, -1.7, -2.5), 30, 2, 3, 2.2, 2.5, .13) + burst(t, 3.4, rb.n[0], 16, .5, 4) + burst(t, 7.0, tb.n[0], 14, .5, 5) + burst(t, 11.4, tb.n[0], 26, .6, 8, 2.0, 3) + burst(t, 13.4, tb.n[0], 6, .3, 9)
    g = [rb, tb] + floaty(key([(0, (55.0, -2.8, -.1)), (23, (68, -10, -.1))], t), t) + ([cuda(key([(15.5, (43.0, -9.0, -9.6)), (23, (49.4, -4.6, -9.4))], t), 35, t)] if t > 15.5 else [])
    return camera(np.array((58.6, 5.0, -5.0)) + diver(t, .10), key([(0, (52.7, -.5, -3.7)), (15.0, (52.6, -.3, -4.0)), (23, (52.8, -.4, -5.0))], t), 21, roll=1.2 * math.sin(.6 * t)), g, [], None, ex(puffs=f)
def s055(t):
    A, D_ = (52.9, -.6, -2.75), (52.2, -.2, -2.0); K = [(0, (52.6, -.7, -4.8), 180, "RISE"), (.9, A, 180, "RISE"), (2.6, A, 180, "RISE"), (3.4, D_, 180, "HALFUP"), (4.1, (52.3, -.2, -2.2), 180, "HALFUP"), (4.7, (53.2, -.8, -5.2), 180, "RISE"), (5.8, A, 180, "RISE"), (6.9, (52.6, -.3, -2.9), 180, "RISE"), (7.9, (51.9, .1, -1.2), 180, "HALFUP"), (9.4, (51.8, .1, -1.0), 180, "HALFUP"), (11.0, (50.6, .8, .55), 172, "BELLY"), (12.8, (50.6, .8, .70), 172, "BELLY"), (14.4, (50.4, 1.8, .72), 160, "CRAWL"), (16.4, (47.8, 2.6, 1.3), 185, "CRAWL")]
    f = [((53.0 + 2 * (q[0] - .5) * k, -.7 + 2 * (q[1] - .5) * k, .05 + 1.6 * q[2] * k * max(0, 1 - k)), .14 + .2 * k, (.90, .93, .94), .7 * max(0, 1 - k)) for t0 in (.9, 4.5) if 0 < t - t0 < 1 for q in np.random.RandomState(int(t0 * 10)).rand(30, 3) for k in [t - t0]]
    gp = key([(14.0, GUNP), (14.8, (48.9, 2.6, 1.2)), (16.4, (45.6, 2.2, 1.6))], t); p, a = cam50(99); p = p + (0, 0, .10 * math.sin(1.1 * t)); return camera(p, a, 28, roll=.7 * math.sin(.8 * t)), [who(R, K, t), gun(gp, (.4, 1, 0) if t < 14.3 else (-1, 0, .1))], stain([(51.2, .4), (50.4, 1.8), (49.0, 2.6)], .70, .22) if t > 10 else [], None, ex(puffs=f)
# ------------------------------------------------------------------ SH060 hide and seek, one shot. Brandt dies sitting against the side and stays there for the rest of the film
PATH8 = [(48.2, 2.7), (45.8, 1.6), (43.4, -.2), (41.6, -.7)]
def s060(t):
    F1, F2 = 22.6, 27.0; KR = [(0, (47.8, 2.6, 1.3), 185, "CRAWL"), (3.2, (44.6, .4, 1.3), 205, "CRAWL"), (4.8, (42.6, -.7, 1.3), 185, "CRAWL"), (6.4, HIDE_, 0, "FLOORSIT"), (31, HIDE_, 0, "FLOORSIT")]; r = who(R, KR, t); g = deck_bales() + [r]
    KB = [(7.0, (24.0, 6.9, 5.2), 0, "STAND"), (9.0, (29.6, 6.0, 1.9), 0, "STAND"), (11.0, (34.0, 4.6, 1.3), 0, "STAND"), (16.0, (34.2, 4.6, 1.3), 0, "STAND"), (18.6, (37.6, 4.7, 1.3), 0, "STAND"), (19.6, (37.6, 4.7, 1.3), 0, "STAND"), (21.6, (42.2, 4.2, 1.3), -10, "STAND"), (22.3, (43.2, 3.6, 1.3), 245, "STAND"), (F1, (43.2, 3.5, 1.3), 250, "STAND"), (F1 + .5, (43.5, 4.5, 1.3), 268, "BACKOFF"), (F1 + 1.3, DEAD, 270, "FLOORSIT"), (31, DEAD, 270, "FLOORSIT")]
    if t > 7:
        b = who(B, KB, t); g.append(b); q = key([(13.6, (0,)), (14.8, (1,))], t)[0]; c = (b.n[1] + (-.4, .8, .4)) * (1 - q) + np.array((35.2, 5.5, 2.15)) * q; g.append(Prop([cap(c + (0, 0, -.8), c + (0, 0, .8), .33)], (.72, .72, .70)))
        if 15.4 < t < F1 + .1: v = b.n[1] - b.n[2]; g += knife(b.n[1] + (.5, -.6, -.5), (.6, -.6, -.2))
        elif t > F1: g += knife(key([(F1, (43.4, 2.9, 4.2)), (F1 + .45, (42.9, 2.5, 1.42))], t), (.8, .4, -.02))
        if t > F2: h = b.n[0]; g.append(Prop([cap(h + (0, -.42, .10), h + (0, -.42, -.35), .36)], BLOOD))
    a = key([(0, (45.8, 2.3, 1.6)), (3.2, (42.9, -.6, 1.6)), (4.8, (41.0, -1.2, 1.7)), (6.4, (42.0, -.9, 3.0)), (F1 - .8, (42.0, -.7, 3.0)), (F1 - .2, (42.1, -.2, 3.7)), (28.6, (42.1, -.2, 3.7)), (29.8, (42.4, -1.2, 1.5))], t); d = (-1, .1, .1) if t < 5.2 else (.3, .3, 1) if t < F1 - .8 else np.array((43.4, 3.9, 4.6)) - a if t < 28.6 else (.6, -.5, 0); g.append(gun(a, d))
    for q in (F1, F2):
        if q <= t < q + .09: d = unit(d); g.append(Prop([cap(a + d * .8, a + d * 1.6, .26, .06)], (1, .95, .7), glow=True))
    m = np.random.RandomState(2).rand(26, 4); f = [((43.7 + (q[0] - .5) * 2.4 * k, 4.9 + .5 * q[1], 4.3 + (q[2] - .35) * 2.4 * k - 2 * k * k), .10 + .16 * q[3], (.28, .02, .02), .8 * max(0, 1 - k * 1.1)) for k in [t - F2] if 0 < k < .9 for q in m]
    n = min(3, max(0, t / 1.8)); pts = [PATH8[0]] + [tuple(np.array(PATH8[i]) + (np.array(PATH8[i + 1]) - PATH8[i]) * min(1, max(0, n - i))) for i in range(3) if n > i]; return camera((47.7, -2.9, 5.0), (42.3, 1.35, 3.35), 19), g, stain(pts, 1.3, .28) + (DSTAIN if t > F2 + 1 else []), None, ex(puffs=f)
# ------------------------------------------------------------------ SH070 noon
G7 = (42.4, -1.6, 1.42); POOL8 = [(41.4, -.9), (41.1, -2.4), (40.9, -3.5)]
def s070a(t):
    k = smooth((t - 4.4) / 7.6); sun = (.35 - .25 * k, .85 - .78 * k, .32 + .62 * k); g = deck_bales() + [who(R, [(0, HIDE_, 0, "FLOORSIT"), (1.8, HIDE_, 0, "FLOORSIT"), (2.9, HIDE_, 0, "TOPPLE"), (13, HIDE_, 0, "TOPPLE")], t), gun(G7, (.6, -.5, 0))] + dead()
    c = tuple(np.array(BLOOD) + (np.array(DRY) - BLOOD) * k); wet = [((45.5 - 1.5 * i, -4.6 + 1.3 * j, 46.3 - 1.5 * i, -4.4 + 1.3 * j, 1.3, 1.15 * (1 - k))) for i in range(4) for j in range(4)]; pr = min(1, max(0, (t - 3) / 3)); return camera((38.4, -2.0, 28), (38.4, -2.0, 1.3), 34, up=(0, 1, 0)), g, [(w, (.30, .30, .31), .7) for w in wet if w[5] > .05] + stain(PATH8, 1.3, .28, c) + stain(DSTAIN and [(43.6, 4.6), (43.3, 3.6)], 1.3, .7, c) + (stain(POOL8, 1.3, .08 + .55 * pr, c) if t > 3 else []), sun
F8 = np.array((40.85, -3.4, 1.74))
def s070b(t):
    lift = smooth((t - 4.6) / .8) * .10 + smooth((t - 6.0) / .7) * .55; g = [Prop([cap(F8 + (0, 0, lift), F8 + (.05, 2.4, 0), .42, .6)], COL[R]), Prop([cap(F8 + (.14, -.06 + .12 * i, -.31 + lift), F8 + (.12, .12 * i, -.33 + lift), .13) for i in range(3)], DRY, .05)]
    return camera(F8 + (1.9, -.2, .28), F8 + (0, .02, .02 + .5 * lift), 42), g, stain(POOL8, 1.3, .62, DRY)
def s070c(t):
    U = (40.8, -1.5, 1.3); K = [(0, HIDE_, 0, "TOPPLE"), (1.0, HIDE_, 0, "TOPPLE"), (3.4, HIDE_, 0, "FLOORSIT"), (5.4, HIDE_, 0, "FLOORSIT"), (6.6, (41.4, -2.4, 1.3), 90, "KNEEL"), (7.6, (41.4, -2.6, 1.3), 150, "KNEEL"), (8.9, (39.8, -3.2, 1.3), 178, "STAND"), (9.7, (39.8, -3.2, 1.3), 178, "STAND"), (10.7, (40.0, -3.1, 1.3), 178, "KNEEL"), (11.4, (40.4, -3.0, 1.3), 178, "CRAWL"), (14.6, (40.8, -3.0, 1.3), 178, "CRAWL"), (16.0, (39.0, -3.2, 1.3), 175, "CRAWL"), (20, (33.4, -2.3, 1.3), 170, "CRAWL")]
    return camera((47.4, -2.2, 4.3), (35.0, -3.6, 4.9), 18), deck_bales() + [who(R, K, t), gun(G7, (.6, -.5, 0))] + dead(), stain(POOL8, 1.3, .62, DRY) + stain(PATH8, 1.3, .28, DRY)
# ------------------------------------------------------------------ SH080 one fixed picture, like a stage: the bright door at the back, the table in front
def s080(t):
    red = 1. if t < 9.6 else max(0, 1 - (t - 9.6) / 1.6); g = table(t, red); K = [(0, (33.4, -2.3, 1.3), 175, "CRAWL"), (3.2, (28.6, -1.9, 2.35), 175, "CRAWL"), (6.6, (23.9, -.9, 2.35), 180, "CRAWL"), (8.0, (22.6, -.6, 2.35), 195, "KNEEL"), (14.0, (22.6, -.6, 2.35), 195, "KNEEL"), (15.6, (23.6, -.4, 2.35), 180, "KNEEL"), (17.4, (25.2, .1, 2.35), 180, "FLOORSIT"), (25.4, (25.2, .1, 2.35), 180, "FLOORSIT"), (26.8, (25.2, .1, 2.35), 180, "TOPPLE"), (29, (25.2, .1, 2.35), 180, "TOPPLE")]
    d = key([(8.4, (0, 0, 0)), (9.2, (.75, .5, .7)), (11.8, (.75, .5, .7)), (12.1, (.6, .3, .4)), (12.4, (.75, .5, .8)), (12.7, (.6, .3, .4)), (13.0, (.75, .5, .7)), (14.2, (.5, -.3, .0))], t)
    for q in g[:3]: q.rows[:, 1:4] += d; m = q.rows[:, 0] < .5; q.rows[m, 4:7] += d
    return camera((17.9, -.6, 6.1), (24.5, -.9, 5.15), 21), g + [Prop([cap(np.array((20.73, -1.74, 4.95)) + d, np.array((20.71, -1.74, 4.95)) + d, .05)], (1.0 * red + .12, .05, .04), glow=True)] + deck_bales() + [who(R, K, t)], stain([(28.4, -1.8), (24.8, -.8), (23.0, -.6)], 2.35, .16 if t > 4 else .01) + stain(PATH8, 1.3, .28, DRY)
# ------------------------------------------------------------------ SH090 the ladder at sunset
def s090a(t):
    K = [(0, (26.4, -1.8, 2.35), 0, "CRAWL"), (1.6, (28.8, -1.8, 2.2), 0, "CRAWL"), (4.6, (35.6, -2.6, 1.3), 350, "CRAWL"), (6.2, (37.4, -4.4, 1.3), 260, "CRAWL"), (7.4, (36.6, -5.1, 1.3), 180, "KNEEL"), (8.8, lp(1.3), 180, "CLIMB"), (9.6, lp(1.3), 180, "CLIMB"), (10.5, lp(rung(1)), 180, "CLIMB"), (11.1, lp(rung(1)), 180, "CLIMB"), (12.0, lp(rung(2)), 180, "CLIMB"), (12.6, lp(rung(2)), 180, "CLIMB"), (13.5, lp(rung(3)), 180, "CLIMB"), (14.0, lp(rung(3) - .25), 176, "HANG"), (14.7, (lad(3) + 1.0, -5.0, 2.7), 176, "HANG")]
    return camera(*TOPC, up=(1, 0, 0)), deck_bales() + [who(R, K, t)] + dead(), DSTAIN + stain(PATH8, 1.3, .28, DRY)
def s090b(t): c, g, st = s7.s090b(t); return c, g + dead(), st + stain(PATH8, 1.3, .28, DRY)
def s090c(t):
    q = [(0, 0), (1.0, 0), (2.0, 1), (3.0, 1), (4.1, 2), (5.1, 2), (6.2, 3), (7.1, 3), (8.2, 4), (9.0, 4), (10.1, 5), (10.9, 5), (12.0, 6)]; D0 = 6.4; K = [(0, (37.1, -5.0, 1.3), 180, "BACK"), (1.4, (37.1, -5.0, 1.3), 180, "BACK"), (3.0, (36.8, -5.0, 1.3), 180, "FLOORSIT"), (4.0, (36.6, -5.0, 1.3), 180, "KNEEL"), (5.2, (35.8, -5.1, 1.3), 180, "KNEEL")] + [(a + D0, lp(rung(b)), 180, "CLIMB") for a, b in q] + [(18.9, lp(rung(6) - .5), 172, "HANG"), (21.2, lp(rung(6) - .5), 172, "HANG"), (22.2, lp(rung(6)), 180, "CLIMB"), (23.4, lp(rung(7)), 180, "CLIMB"), (24.2, lp(rung(7)), 180, "CLIMB"), (26, lp(rung(7.6)), 180, "CLIMB")]
    a = key([(0, TOPC[1]), (7.0, TOPC[1]), (26, (27.6, -5.1, 1.3))], t); return camera(TOPC[0], a, TOPC[2], up=(1, 0, 0)), deck_bales() + [who(R, K, t)] + dead(), DSTAIN + stain(PATH8, 1.3, .28, DRY) + stain([(36.2, -5.1), (37, -5.1)], 1.3, .4)
def s090d(t):
    K = [(0, (31.0, -5.2, 6.4), 180, "CLIMB"), (1.8, (30.6, -5.2, 8.2), 180, "CLIMB"), (3.4, (28.6, -5.2, 9.35), 180, "BELLY"), (5.4, (27.4, -5.2, 9.35), 180, "BELLY"), (7, (27.4, -5.2, 9.35), 180, "BELLY")]; return camera((23.0, -4.6, 11.7), (31.0, -5.3, 10.6), 24), [who(R, K, t)], []
# ------------------------------------------------------------------ SH100 the helm at dusk: one shot on a curved track
def slots(t, t0): return [Prop([bx(KEYS + (-.05, 0, -.02), (.06, .62, .34), .02)], (.30, .30, .31))] + [Prop([cap(KEYS + (-.02, s, 0), KEYS + (.02, s, 0), .075)], STEEL) for s in (-.15, .15)]
def s100(t):
    FT_ = 22.4; f = (20.75, -1.0, 9.3); K = [(0, (22.8, -2.0, 9.23), 190, "KNEEL"), (1.8, (21.0, -1.6, 9.23), 185, "STAND"), (3.4, SEAT, 180, "SIT"), (FT_ - 1.8, SEAT, 180, "SIT"), (FT_ - .7, SEAT, 180, "NOD"), (FT_, SEAT, 180, "NOD"), (FT_ + .6, (19.4, -.3, 11.2), 180, "SLIDE"), (FT_ + 1.05, f, 180, "FALLEN"), (FT_ + 1.2, (20.8, -1.0, 9.42), 180, "FALLEN"), (FT_ + 1.4, f, 180, "FALLEN"), (32, f, 180, "FALLEN")]
    mic = key([(3.2, (17.4, -1.0, 13.1)), (4.0, (17.4, -1.0, 13.1)), (4.8, (18.1, .35, 13.9)), (6.6, (18.1, .35, 13.9)), (7.4, (17.8, -.7, 12.9)), (13.4, (17.8, -.7, 12.9)), (14.2, (18.1, .35, 13.9)), (FT_ - .8, (18.1, .35, 13.9)), (FT_ + 1.0, (21.5, -.2, 9.6)), (32, (21.6, -.2, 9.6))], t); o = np.array((17.3, -1.0, 13.0))
    g = dials(max(0, t - 12.0)) + slots(t, 0) + [who(R, K, t), Prop([cap(mic - (0, 0, .13), mic + (0, 0, .13), .10)], (.05, .05, .055)), Prop([cap(o, (o + mic) / 2 - (0, 0, .4), .025), cap((o + mic) / 2 - (0, 0, .4), mic, .025)], (.05, .05, .055))]
    a = math.radians(key([(0, (88,)), (4, (88,)), (30, (50,))], t)[0]); p = np.array((19.5, .1, 0)) + 3.75 * np.array((math.cos(a), math.sin(a), 0)) + (0, 0, key([(0, (14.4,)), (19, (14.4,)), (30, (13.4,))], t)[0]); q = key([(0, (18.6, -.6, 13.3)), (19, (18.9, 0, 13.2)), (21.6, (19.3, -.2, 12.6)), (25.2, (21.0, -.8, 10.5)), (29, (21.5, -.9, 10.1))], t); return camera(p, q, 22), g, []
# ------------------------------------------------------------------ SH110 the next sunrise
def lying8(t): return [who(R, [(0, REST, 180, "BACK")], t)]
def s110a(t): m = np.array((27.8, .5, 10.6)); o = np.array((17.3, -1.0, 13.0)); return camera((20.6, 1.0, 13.9), (17.6, -1.0, 13.25), 40), dials(9) + slots(t, 0) + [Prop([cap(o, (18.6, -1.3, 12.3), .03), cap((18.6, -1.3, 12.3), (21.6, -1.2, 11.4), .03), cap((21.6, -1.2, 11.4), m, .03)], (.05, .05, .055), .1)] + lying8(t), []
def s110b(t):
    k = min(t, 22) / 22; g = lying8(t) + deck_bales() + dials(9) + dead()
    for x, y, v in ((-560, -20, 1.), (-700, -250, .95)): q = np.array((x + 370 * k * v, y + 40 * k * v, 3.)); g += [Prop([bx(q, (42, 13, 8), 1.5, 8)], (.06, .06, .065), shadow=False), Prop([bx(q + (2, 0, 9), (13, 10, 11), 1, 8)], (.07, .07, .075), shadow=False), Prop([bx(q + (-46, 0, -2.95), (64, 15, .1), .04, 8), bx(q + (22, 0, -2.6), (5, 17, .8), .3, 8)], (.80, .80, .78), shadow=False)]
    return camera(key([(0, (30.4, -.3, 14.7)), (2.5, (30.4, -.3, 14.7)), (19, (78, 9.5, 27.5))], t), key([(0, (28.6, .35, 9.8)), (2.5, (28.6, .35, 9.8)), (9.0, (27.0, .2, 9.8)), (19, (22, -.6, 7.9))], t), 22), g, stain(PATH8, 1.3, .28, DRY) + stain(POOL8, 1.3, .5, DRY) + stain([(43.6, 4.6), (43.3, 3.6)], 1.3, .7, DRY)

F_ = "FISHERMAN (radio)"
SHOTS = [
 ("SH010", "The drop", "UNDERWATER", 45, "uw", s010, [], [(0, "Three bales pull on one rope."), (5, "A diver comes down, slowly, breathing out."), (23, "He checks the rope, then saws it, strand by strand."), (32, "The last strand parts. The load goes up. He follows at his own speed.")]),
 ("SH015", "The boat", "SUNRISE", 10, "boat", s015, [], [(0, "The bales break the surface. Ray walks to the edge to look.")]),
 ("SH020", "Wreck divers", "SUNRISE", 50, "chair", s020, [(12.2, 13.6, F_, "Ray, you on here?"), (22.8, 23.7, R, "Go ahead."), (24.0, 25.7, F_, "Bank man was at the dock again."), (26.0, 26.9, R, "Tell him Monday."), (27.2, 29.0, F_, "That's what I told him. Where you at?"), (29.4, 30.9, R, "Cay Sal. Wreck divers."), (31.3, 32.7, F_, "That's your daddy's ground."), (32.9, 34.4, F_, "Listen, keep your eyes open."), (34.6, 37.2, F_, "Coast Guard says there's pirates working the bank."), (37.4, 40.0, F_, "They found the Betty Lou off Elbow Cay, nobody on her."), (40.4, 41.0, R, "When?"), (41.2, 42.9, F_, "Tuesday. Third boat this year."), (43.0, 45.4, F_, "You see one with no name on her, you run."), (47.0, 48.2, R, "Yeah. I will.")], [(0, "Ray watches the men on his deck."), (11.2, "Close on his face, the upper deck behind him."), (13.8, "Only a pan now. The chair is already turned to him."), (20.1, "He sits and swings round to the wheel. A thousand times."), (45.4, "He turns to look back at the men.")]),
 ("SH030", "The plan", "INSIDE", 28, "boat", s030, [(.8, 2.1, B, "He made us sandwiches."), (2.4, 3.3, T, "So eat one."), (4.4, 6.8, B, "Pay the man. He's not going to say anything."), (7.0, 9.0, T, "He saw the drop. They use it every month."), (9.2, 10.2, B, "So they move it."), (10.4, 14.0, T, "You want to tell them that? It's not your decision, Brandt. Or mine."), (14.8, 20.2, T, "I pay him five short, so he counts it twice. When I walk away from him, you shoot him."), (21.2, 22.2, B, "And the money?"), (22.5, 24.6, T, "Half's yours. Their boat's here tonight.")], [(0, "One long take. Both men across the table, the hand-held radio on."), (7, "A slow track, around to Brandt over Teddy's shoulder."), (25.4, "He closes the cylinder. That's his yes.")]),
 ("SH035", "The keys", "MORNING", 11, "boat", s035, [], [(0, "Ray's face. He hears somebody calling (we don't)."), (3.4, "He looks down at the panel."), (5.0, "Two keys, one turn each. Engines, dials and radio die."), (6.9, "The keys come out, on their orange float. Into his pocket.")]),
 ("SH040", "The count", "MORNING", 37, "boat", s040, [(4.2, 6.0, T, "Ray! Come down and get paid!"), (14.0, 14.8, T, "Count it."), (15.0, 15.8, R, "I trust you."), (16.0, 17.0, T, "Count it anyway."), (20.6, 22.2, R, "Twenty. We said twenty-five."), (22.4, 24.0, T, "Did we? Count it again."), (31.2, 32.0, R, "It's still --")], [(0, "Teddy comes out first. Brandt stays inside, in the shadow."), (8, "Ray comes down the ladder without looking at it."), (12.6, "Close to each other for the money."), (20.5, "Brandt comes to the door. Goes back. Can't decide."), (24.6, "Teddy walks away, to Brandt. That's the signal."), (32, "Ray turns around and sees them both."), (33.6, "He throws himself out of the way. The shot. Money, blood on the lens.")]),
 ("SH050A", "Under water", "UNDERWATER", 22, "boat", s050a, [], [(0, "Straight below him. He comes through the surface."), (4.5, "The blood comes out in a cloud."), (7, "He finds the hole. His thigh. He isn't dying yet."), (12.6, "He swims under his own hull. A barracuda comes to look, and follows.")]),
 ("SH050B", "The keys, floating", "MORNING", 31, "boat", s050b, [(1.8, 3.0, B, "He's got the keys on him."), (3.2, 4.4, T, "So go down and get them."), (4.6, 7.4, B, "Tank's dead. The other one's up front. Hold this. Watch the water."), (22.4, 23.9, T, "Brandt! Keys came up!"), (24.4, 25.0, B, "(from the bow) What?")], [(0, "Ray comes up at the platform, right under them."), (8.6, "Teddy climbs out over the stern. Ray goes under."), (13, "Teddy crouches, looks into the water."), (17, "Bubbles."), (20.6, "Then the keys come up."), (24, "He puts the gun down on the wood and reaches."), (28.7, "He's pulled in.")]),
 ("SH050D", "The ladder rung", "UNDERWATER", 23, "boat", s050d, [], [(0, "Teddy comes in on top of him and fights."), (5, "Ray hooks the ladder and holds them both down."), (11.4, "The air goes out of him."), (16, "Ray lets go. Teddy sinks, slowly.")]),
 ("SH055", "Out of the water", "MORNING", 16, "boat", s055, [], [(0, "The same angle. Ray tries to climb out."), (4.1, "He slips back."), (6.9, "Again, with his arms."), (11, "He lies on the wood."), (13.6, "The gun is where Teddy left it. He crawls in through the stern door.")]),
 ("SH060", "Hide and seek", "MORNING", 31, "boat", s060, [(9.6, 10.6, B, "What came up?"), (12.6, 13.2, B, "Teddy?"), (24.6, 26.6, B, "Ray. It wasn't my --")], [(0, "Ray crawls behind the bales, leaving blood."), (6.4, "He sits with his back against them, out of sight."), (13.6, "Brandt sees the blood. Tank down. Knife out."), (18.6, "He follows it around the bales."), (22.6, "Ray fires first. Brandt sits down against the side."), (27, "The second shot takes his face.")]),
 ("SH070A", "Noon", "NOON", 13, "boat", s070a, [], [(0, "From high above. Still sitting, still holding on."), (1.8, "He drops."), (4.4, "The hours pass: the deck dries, the shadow leaves him in full sun.")]),
 ("SH070B", "Noon", "NOON", 7.5, "boat", s070b, [], [(0, "Extreme close-up. Dry blood on his cheek."), (2.7, "The eye opens."), (4.6, "The skin stays on the wood. He pulls it off.")]),
 ("SH070C", "Noon", "NOON", 20, "boat", s070c, [], [(0, "It takes him a long time to sit up."), (3.4, "He finds the hole."), (6.2, "He gets to his feet. His face goes grey. Down again."), (11.4, "He waits for his sight. The ladder, the helm, the antenna."), (14.6, "The door is closer.")]),
 ("SH080", "The dead radio", "INSIDE", 29, "boat", s080, [(9.4, 11.0, R, "Mayday, mayday --")], [(0, "One picture, like a stage. He comes in from the light."), (6.6, "Straight for the hand-held radio."), (9.8, "The red light fades while he's talking."), (12, "He shakes it. Nothing."), (17.4, "He packs the wound with the dish towel. Tape."), (25.4, "He faints.")]),
 ("SH090A", "The ladder, 1", "SUNSET", 14.8, "boat", s090a, [], [(0, "Sunset. From the top of the ladder, straight down. He comes out of the cabin."), (8.8, "He climbs like a healthy man."), (13.5, "The leg goes.")]),
 ("SH090B", "The ladder, 1", "SUNSET", 4.5, "boat", s090b, [], [(0, "From above: he lands on his back. His eyes close.")]),
 [s for s in s7.SHOTS if s[0] == "SH095A"][0], [s for s in s7.SHOTS if s[0] == "SH095B"][0],
 ("SH090C", "The ladder, 2", "SUNSET", 26, "boat", s090c, [], [(0, "The same place, the same back. He gets up."), (6.4, "One leg, both arms, forehead on the steel. Wait. Next rung."), (18.4, "His sight goes. He hangs by the elbow until it comes back."), (22.2, "Rung seven. His face fills the picture.")]),
 ("SH090D", "The top", "SUNSET", 6.5, "boat", s090d, [], [(0, "He drags himself over the top.")]),
 ("SH100", "Mayday", "DUSK", 31, "boat", s100, [(14.4, 17.8, R, "Mayday. Miss Alma. Cay Sal Bank. I'm shot."), (19.4, 20.2, R, "Anybody.")], [(0, "The helm. One slow curved track, all the way round."), (4.8, "He takes the mic. Nothing. No keys, no power."), (7.4, "He tears out the wires and twists two together."), (12, "The dials light up."), (17.8, "Hiss."), (20.6, "His head goes down. He slides off the chair."), (25, "The camera gets to him.")]),
 ("SH110A", "The next sunrise", "SUNRISE", 7, "boat", s110a, [(3.0, 6.6, VO, "-- Alma, Miss Alma, say again your position --")], [(0, "Only the radio, still lit. The cord goes out of the picture.")]),
 ("SH110B", "The next sunrise", "SUNRISE", 22, "boat", s110b, [(7, 9, VO, "-- Miss Alma --")], [(0, "Ray, flat on the open deck. His eyes open, barely."), (2.5, "Up and away from him."), (11, "Two dark boats, coming straight at us. Too far to read a name."), (15.5, "We stay. Ray is still in the picture.")]),
]
ALT = [("SH030-B", "Coverage: over Teddy's shoulder", "INSIDE", 28, "boat", s030x, SHOTS[3][6], [(0, "Same dialogue, on Brandt.")]), ("SH030-T", "Coverage: over Brandt's shoulder", "INSIDE", 28, "boat", s030y, SHOTS[3][6], [(0, "Same dialogue, on Teddy.")])]
