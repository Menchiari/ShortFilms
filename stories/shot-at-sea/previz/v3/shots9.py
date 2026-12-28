"""Animatic v9 = animatic v7 plus Leonard's notes on v7 (idea.md), nothing else. A shot without a note IS the v7 function, untouched.
Where a note changes a shot, the v7 camera and staging stay and only what the note asks is different; the note is quoted above each shot.
Positions that follow from his notes and are used by several shots: HIDE_ (Ray behind the crates), DEAD (Brandt against the side, there until the end), DOOR."""
import shots7 as s7, shots8 as s8
from shots7 import *
from gray8 import *
from shots8 import burst, cloud, money, cuda, ex, SEAT, DOOR, GUNP, cam50
HIDE_ = (41.05, -1.3, 1.3); POOL8 = [(41.4, -1.4), (41.1, -2.9), (40.9, -4.0)]
gray7.PLAIN["CLIMBUP"] = "CLIMB"                                               # as in v7
DEAD = (44.2, 4.75, 1.3); PATH9 = [(48.2, 2.7), (45.8, 1.6), (43.4, -.2), (41.6, -.7)]; DS = [(44.2, 4.6), (43.9, 3.6)]; G9 = (42.4, -1.6, 1.42)
def dead(): b = who(B, [(0, DEAD, 270, "FLOORSIT")], 0); f = b.n[0]; return [b, Prop([cap(f + (0, -.42, .10), f + (0, -.42, -.35), .36)], BLOOD)]
def warp(t, K): return key([(a, (b,)) for a, b in K], t)[0]
# SH010 "much slower camera movement, much longer intro, brendth must go down at realistic scuba diver speed ... super cautious. The strings work"
CUT = 30.6
def s010(t):
    up = max(0, t - CUT); z = np.interp(up, [0, .5, 1.2, 6, 10], [0, .9, 3.4, 27.5, 31]); base = np.array((56, 6, -36.2 + z)); dr = np.array((-.55 * min(up, 6), .15 * min(up, 6), 0)); sp = 7 * up; w0 = CUT - 6.0; saw = math.sin(2 * math.pi * 1.45 * t) if w0 < t < CUT else 0; cutz = -38.15
    g = bale(base + dr + (-.05, -.85 - .12 * up, 0), 5 + sp, 3 * up) + bale(base + dr + (0, .9 + .14 * up, .05 * up), -6 - .6 * sp, 0, 3 * up) + bale(base + dr + (0, .05, 1.35 + .35 * min(up, 6)), 12 + .5 * sp, -2.5 * up, 0, True)
    g.append(Prop([bx(C10 + (0, 0, .3), (1.3, .7, .65), .05)], (.60, .59, .56))); rb = base + dr + (0, 0, -.65); e = C10 + (0, 0, .6)
    if up <= 0: g.append(Prop([cap(e, rb, .075)], BONE))
    else:
        w = .45 * math.exp(-up * .5); q = [rb, rb + (w * math.sin(9 * up), .1, -.6), rb + (-w * math.sin(9 * up + 1), 0, -1.2)]; g.append(Prop([cap(q[0], q[1], .07), cap(q[1], q[2], .07)], BONE, .05)); g.append(Prop([cap(e, e + (.15, .25, .9 * math.exp(-up)), .07), cap(e + (.15, .25, .9 * math.exp(-up)), e + (.5, .35, .15), .07)], BONE, .05))
    if CUT - 4.6 < t < CUT + .3:
        for i in range(int(min(5, t - CUT + 5.0))): a = i * 1.3; p = np.array((56 + .07 * math.cos(a), 6 + .07 * math.sin(a), cutz)); g += [Prop([cap(p, p + (.22 * math.cos(a), .22 * math.sin(a), .16), .018)], BONE), Prop([cap(p, p + (.20 * math.cos(a + .5), .20 * math.sin(a + .5), -.14), .018)], BONE)]
    hk = np.array((56.05 + .20 * saw, 6.52, cutz + .02)); K = [(0, (51.0, 10.4, -19.0), 325, "DOWN"), (19.0, (55.9, 10.0, -35.2), 300, "RISE"), (23.4, (56.1, 8.25, -39.95), 268, "KNEEL"), (CUT + .7, (56.1, 8.25, -39.95), 268, "KNEEL"), (CUT + 3.2, (56, 8.0, -38), 262, "RISE"), (44, (55.0, 7.7, -28.6), 250, "RISE")]
    K[0] = (*K[0][:3], "RISE"); b = who(B, K, t, label=t < CUT - 6 or t > CUT + 1.4); g.append(b)
    if CUT - 6.7 < t < CUT + .6: g += knife(hk + (.04, -.12, 0), (.35, -1, .02), .62)
    d = b.n[1] - b.n[2]; a = math.radians(key([(q[0], (q[2],)) for q in K], t)[0]); bk = unit(np.cross(np.cross(d, (-math.cos(a), -math.sin(a), 0)), d)) * .66; g.append(Prop([cap(b.n[1] + bk, b.n[2] + bk, .27)], (.72, .72, .70)))
    D = CUT - 13.7; a = key([(0, (56, 6.6, -33.6)), (7, (56, 6.6, -33.6)), (25.5, (56, 6.3, -38.0)), (CUT + .2, (56, 6.3, -38.0)), (CUT + 3.6, (55.7, 6.3, -34.2)), (CUT + 6.4, (54.8, 6.4, -27.5)), (CUT + 10.4, (53.2, 6.6, -14.0))], t); p = key([(0, (69.5, 18.5, -36.6)), (6, (69.4, 18.4, -36.6)), (26, (58.6, 8.7, -37.7)), (CUT + .2, (58.6, 8.7, -37.7)), (CUT + 10.4, (59.8, 9.8, -37.5))], t) + diver(t, .10)
    return camera(p, a + diver(t - .4, .10) * .7, 28, roll=.8 * math.sin(.6 * t)), g, []
# SH015 "longer. Have ray walk to the edge of the boat"
def s015(t):
    c, g, st = s7.s015(warp(t, [(0, 0), (10, 6)])); LABEL[:] = [q for q in LABEL if q[0] != R]
    g[0] = who(R, [(0, (23.5, 1.6, 9.23), 60, "STAND"), (1.4, (23.5, 1.6, 9.23), 10, "STAND"), (6.4, (30.0, -1.2, 9.23), -8, "STAND"), (10, (30.0, -1.2, 9.23), -8, "STAND")], t); return c, g, st
# SH020 "camera should be from the other side ... even closer to his face, and more 3/4 of the face, so we see already a tiny bit of the upper deck behind his face. Then just pan. Talk a bit more realistic and a tiny bit longer as he sits on the captain seat with ease ... chair already rotated towards him" + the pirate warning
def s020(t):
    A = (30.0, -1.2, 9.23); K = [(0, A, -8, "STAND"), (11.2, A, -8, "STAND"), (12.2, A, 178, "STAND"), (15.4, (21.6, .55, 9.23), 178, "STAND"), (16.3, (21.0, .45, 9.23), 25, "STAND"), (17.4, SEAT, 20, "SIT"), (17.8, SEAT, 20, "SIT"), (20.0, SEAT, 180, "SIT"), (34.6, SEAT, 180, "SIT"), (36.0, SEAT, 95, "SIT"), (40, SEAT, 95, "SIT")]
    chair = key([(0, (-160,)), (17.8, (-160,)), (20.0, (0,)), (34.6, (0,)), (36.0, (-85,)), (40, (-85,))], t)[0]; c, g, st = s7.s020(min(t, 8.0)); LABEL[:] = [q for q in LABEL if q[0] != R]; g[0] = who(R, K, t)
    p = key([(0, (25.6, 1.9, 14.5)), (1.6, (25.6, 1.9, 14.5)), (5.8, (29.6, 2.6, 14.5)), (10.6, (32.5, .35, 14.5))], t); az = key([(0, (-22,)), (1.0, (-22,)), (10.6, (-151,)), (12.0, (-151,)), (16.6, (-179,)), (40, (-179,))], t)[0]; pi = key([(0, (-18,)), (1.4, (-18,)), (9.6, (-2,)), (12.0, (-2,)), (16.6, (-4,))], t)[0]; a, b = math.radians(az), math.radians(pi)
    return camera(p, p + (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)), 30), g, st, None, ex(chair=chair)
# SH030 "sh30b is great ... it's important that we have a single long shot of the whole dialogue here. Let's move the come down here and get paid at the beginning of the next shot"
def s030(t):
    g = plan(t, [(0, (19.0, -.2, 2.35), 345, "STAND")], [(0, (22.3, -.1, 2.35), 180, "STAND"), (27.0, (22.3, -.1, 2.35), 180, "STAND"), (27.8, (23.2, .5, 2.35), 330, "STAND"), (29.4, (27.4, -1.4, 2.35), 330, "STAND")]); return camera((24.0, -1.65, 7.5), (19.2, .15, 7.38), 32), g, []
# SH035 "we cannot see the keys being taken out ... start the shot with a close up on his face, he hears teddy calling him (no audio in this shot) and he looks down and turns off the ship"
s035 = s8.s035
# SH040 "teddy should come out of the lower deck first, call ray then go in the position of the shot ... Ray needs to be a bit closer. Remove 40B and C, I want the whole scene from this angle. Brendt in the shot the whole time in the shadow, then he comes out, undecided. Teddy ... more close to brendt. Ray turns around, sees them ... gets pushed out screen left in the trajectory of the bullet while the money flies and the screen gets stained with blood"
HT = 28.4
def s040(t):
    RC, TC = (42.1, -2.1, 1.3), (43.0, 2.2, 1.3)
    KB = [(0, DOOR, 0, "STAND"), (19.4, DOOR, 0, "STAND"), (21.2, (30.6, -2.0, 1.4), 0, "STAND"), (24.2, (30.6, -2.0, 1.3), 0, "STAND"), (26.4, (32.2, -2.3, 1.3), -8, "STAND"), (30, (32.2, -2.3, 1.3), -8, "STAND")]
    KT = [(0, (28.9, -1.75, 2.35), 0, "STAND"), (1.4, (31.4, -1.7, 1.3), 0, "STAND"), (2.6, (34.6, -.6, 1.3), 60, "STAND"), (3.2, (34.8, -.4, 1.3), 180, "STAND"), (5.0, (34.8, -.4, 1.3), 180, "STAND"), (6.0, (36.0, 2.6, 1.3), 40, "STAND"), (8.8, (42.6, 3.0, 1.3), 0, "STAND"), (9.8, TC, 250, "STAND"), (20.6, TC, 250, "STAND"), (22.0, (41.4, 3.2, 1.3), 180, "STAND"), (25.6, (33.6, 1.2, 1.3), 190, "STAND"), (26.4, (33.6, 1.2, 1.3), 335, "STAND"), (30, (33.6, 1.2, 1.3), 335, "STAND")]
    KR = [(4.6, (29.3, -5.2, 9.3), 0, "STAND"), (5.4, (31.0, -5.2, 8.0), 0, "STAND"), (7.6, (34.4, -5.2, 1.3), 0, "STAND"), (9.6, (39.6, -5.0, 1.3), 5, "STAND"), (11.0, RC, 70, "STAND"), (26.6, RC, 70, "STAND"), (27.4, RC, 172, "STAND"), (27.8, RC, 172, "STAND"), (HT, (42.0, -3.3, 1.3), 150, "BACKOFF"), (HT + .4, (42.0, -5.4, 1.7), 120, "SITRAIL"), (HT + .8, (42.4, -7.2, 4.0), 95, "TIP"), (HT + 1.15, (42.6, -9.4, 1.6), 85, "FOLD"), (HT + 1.6, (42.8, -10.4, -4), 80, "FOLD")]
    g = deck_bales() + [who(B, KB, t), who(T, KT, t)]
    if t > 4.6: g.append(who(R, KR, t))
    if 11.2 < t < HT: g.append(Prop([bx(key([(11.4, (42.8, 1.2, 5.0)), (12.2, (42.6, -.2, 5.1)), (12.8, (42.7, -1.3, 5.1))], t), (.55, .30, .10), .02, 40)], (.72, .64, .46)))
    if t > 24.6: g.append(gun(key([(24.6, (32.6, -2.5, 3.6)), (26.6, (33.4, -2.6, 4.2)), (27.4, (33.6, -2.6, 5.0))], t), (1, -.12, -.03)))
    if HT <= t < HT + .09: g.append(Prop([cap((34.5, -2.75, 5.05), (35.2, -2.85, 5.0), .22, .05)], (1, .95, .7), glow=True))
    return camera((46.6, .9, 6.0), (40.6, -.9, 5.8), 21), g + money(t, HT, (42.3, -3.0, 4.9), (2.0, -4.0, 0), 22), stain([(42.2, -3.8), (42.4, -5.6)], 1.3, .4) if t > HT + .1 else [], None, ex(lens=t - HT - .04)
# SH050A "start with the camera straight below him dropping in the water, then continue slowly as it is now, him struggling with cloud of blood, he realizes he's been hit in a way that it's not deadly yet. Also, wasn't there a barracuda in there at some point?"
def s050a(t):
    K = [(0, (42.4, -10.2, 4.5), 80, "FOLD"), (.8, (42.4, -10.2, 1.0), 80, "FOLD"), (1.5, (42.3, -10.2, -2.6), 80, "FOLD"), (4.5, (42.2, -10.0, -5.9), 85, "FOLD"), (6.2, (42.2, -9.8, -6.9), 100, "LIMP"), (7.4, (42.2, -9.8, -7.1), 105, "CLUTCH"), (8.8, (42.2, -9.7, -7.0), 100, "LIMP"), (10.0, (42.3, -9.6, -7.2), 100, "CLUTCH"), (11.6, (42.4, -9.4, -7.2), 100, "CLUTCH"), (13.0, (42.6, -8.0, -6.9), 80, "SWIM"), (15.6, (44.2, -4.2, -5.6), 60, "SWIM"), (18.4, (47.6, -1.4, -5.4), 20, "SWIM"), (20.5, (50.8, -.6, -3.4), 5, "RISE")]; b = who(R, K, t); P = lambda q: key([(k[0], k[1]) for k in K], q) + (0, 0, -.4)
    f = cloud(t, 1.4, P, 60, .5, .22) + burst(t, 1.1, (42.4, -10.2, -3.4), 40, 2.6, 2, 2.2, 3, .13) + burst(t, 6.4, b.n[0], 14, .5, 6) + burst(t, 9.2, b.n[0], 10, .5, 7); g = [b]
    if t > 9.5: g.append(cuda(key([(9.5, (60, -19, -10.0)), (13.6, (50.4, -8.6, -7.6)), (16.6, (49.4, -6.4, -7.2)), (20.5, (56.0, -5.6, -7.4))], t), key([(9.5, (128,)), (14, (100,)), (17, (50,)), (20.5, (35,))], t)[0], t))
    p = key([(0, (42.3, -11.4, -17.5)), (2.4, (42.3, -11.4, -17.5)), (11.5, (47.4, -22.6, -7.8)), (20.5, (55.6, -15.5, -6.6))], t) + diver(t, .10); a = key([(0, (42.4, -10.2, 0)), (2.4, (42.4, -10.2, -2.6)), (11.5, (42.4, -9.4, -6.2)), (15.6, (44.2, -4.8, -5.0)), (18.4, (47.6, -1.6, -4.6)), (20.5, (50.6, -.6, -2.8))], t); return camera(p, a, 24, roll=math.sin(.5 * t)), g, [], None, ex(puffs=f)
# SH050B "ray needs to go underwater when teddy climbs out ... Teddy needs to climb out of the ship and crouch and look underwater, then bubbles arise, he is intrigued, then he sees the keys going up. 50c can be cut, all shot from this angle ... Teddy tries to reach the keys near the camera, then he's pulled down"
s050b = s8.s050b
# SH050D "make teddy struggle more, and make him sink slower"
def s050d(t):
    c, g, st, _, x = s8.s050d(t); g = [q for q in g if q.col != (.62, .68, .70)]; T7 = warp(t, [(0, 0), (22, 14)])
    return camera(key([(0, (59.0, 5.2, -5.0)), (9, (57.6, 4.4, -4.7)), (14, (58.0, 4.8, -4.7))], T7) + diver(t, .10), key([(0, (52.6, -.4, -3.4)), (6, (52.4, -.1, -3.9)), (10, (52.4, -.1, -3.9)), (14, (53.0, -.4, -4.8))], T7) + diver(t - .4, .10) * .7, 21, roll=1.2 * math.sin(.6 * t)), g, st, None, x
# SH055 "more struggle to get on the boat. a shot before 60A, could be the same angle as 50b"
s055 = s8.s055
# SH060 "make ray hide more behind the crates, so it's clear that he's hiding. 60B can be cut, same angle as 60A. He can be shot on the right side of the screen in 60A, doesn't have to get out of the ship ... die sitting down with the back to the side of the ship. His face can be torn off like a real gun"
F1, F2 = 17.4, 22.2
def s060(t):
    KR = [(0, (47.8, 2.6, 1.3), 185, "CRAWL"), (2.4, (44.6, .2, 1.3), 205, "CRAWL"), (3.8, (42.6, -.7, 1.3), 185, "CRAWL"), (5.2, HIDE_, 0, "FLOORSIT"), (30, HIDE_, 0, "FLOORSIT")]; g = deck_bales() + [who(R, KR, t)]
    KB = [(4.9, (26.0, 6.9, 5.2), 0, "STAND"), (6.0, (29.6, 6.0, 1.9), 0, "STAND"), (7.6, (34.5, 5.1, 1.3), 0, "STAND"), (11.2, (35.8, 5.0, 1.3), 0, "STAND"), (13.0, (38.6, 4.9, 1.3), 0, "STAND"), (14.0, (39.4, 4.9, 1.3), 0, "STAND"), (16.4, (43.0, 3.9, 1.3), -20, "STAND"), (17.0, (43.6, 3.5, 1.3), -115, "STAND"), (F1, (43.6, 3.4, 1.3), -115, "STAND"), (F1 + .5, (44.0, 4.4, 1.3), -95, "BACKOFF"), (F1 + 1.3, DEAD, -90, "FLOORSIT"), (30, DEAD, -90, "FLOORSIT")]
    if t > 4.9:
        b = who(B, KB, t); g.append(b); tp = key([(9.4, (0,)), (10.3, (1,))], t)[0]; q = b.n[1] * (1 - tp) + np.array((36.9, 5.9, 2.15)) * tp + (0, .75 * (1 - tp), .3 * (1 - tp)); g.append(Prop([cap(q + (0, 0, -.8), q + (0, 0, .8), .33)], (.72, .72, .70)))
        if 11.0 < t < F1 + .1: g += knife(b.n[1] + (.5, -.7, -.5), (.6, -.6, -.2))
        elif t > F1: g += knife(key([(F1, (43.8, 2.8, 4.2)), (F1 + .45, (43.3, 2.4, 1.42))], t), (.8, .4, -.02))
        if t > F2: h = b.n[0]; g.append(Prop([cap(h + (0, -.42, .10), h + (0, -.42, -.35), .36)], BLOOD))
    a = key([(0, (45.8, 2.2, 1.6)), (2.4, (42.9, -.7, 1.6)), (3.8, (41.0, -1.2, 1.7)), (5.2, (42.0, -.9, 3.0)), (F1 - .8, (42.0, -.7, 3.0)), (F1 - .2, (42.1, -.2, 3.7)), (F2 + 1.4, (42.1, -.2, 3.7)), (F2 + 2.6, G9)], t); d = np.array((-1, .1, .1) if t < 4.2 else (.3, .3, 1) if t < F1 - .8 else np.array((43.8, 3.8, 4.4)) - a if t < F2 + 1.4 else (.6, -.5, 0)); g.append(gun(a, d))
    for q in (F1, F2):
        if q <= t < q + .09: g.append(Prop([cap(a + unit(d) * .8, a + unit(d) * 1.6, .26, .06)], (1, .95, .7), glow=True))
    m = np.random.RandomState(2).rand(26, 4); f = [((44.3 + (q[0] - .5) * 2.4 * k, 4.9 + .5 * q[1], 4.3 + (q[2] - .35) * 2.4 * k - 2 * k * k), .10 + .16 * q[3], (.28, .02, .02), .8 * max(0, 1 - k * 1.1)) for k in [t - F2] if 0 < k < .9 for q in m]
    n = min(3, max(0, t / 1.5)); pts = [PATH9[0]] + [tuple(np.array(PATH9[i]) + (np.array(PATH9[i + 1]) - PATH9[i]) * min(1, max(0, n - i))) for i in range(3) if n > i]; return camera((47.1, -5.9, 4.9), (39.4, .9, 3.0), 19), g, stain(pts, 1.3, .30) + (stain(DS, 1.3, .7) if t > F2 + 1 else []), None, ex(puffs=f)
# SH070A "start with him in the same position hiding behind the crates, then make him drop, then you can have the timelapse. Brendt can still be showing legs on the top right side of the screen"
def s070a(t):
    k = smooth((t - 4.2) / 7.2); sun = (.35 - .25 * k, .85 - .78 * k, .32 + .62 * k); g = deck_bales() + [who(R, [(0, HIDE_, 0, "FLOORSIT"), (1.6, HIDE_, 0, "FLOORSIT"), (2.7, HIDE_, 0, "TOPPLE"), (13, HIDE_, 0, "TOPPLE")], t), gun(G9, (.6, -.5, 0))] + dead()
    wet = [((44.5 - 1.5 * i, -4.6 + 1.3 * j, 44.5 - 1.5 * i + .8, -4.4 + 1.3 * j, 1.3, 1.15 * (1 - k))) for i in range(4) for j in range(3)]; c = tuple(np.array(BLOOD) + (np.array(DRY) - BLOOD) * k); return camera((40.2, -2.2, 28), (40.2, -2.2, 1.3), 34, up=(0, 1, 0)), g, [(w, (.30, .30, .31), .7) for w in wet if w[5] > .05] + stain(PATH9, 1.3, .28, c) + stain(DS, 1.3, .7, c) + (stain(POOL8, 1.3, .08 + .54 * min(1, (t - 2.8) / 3), c) if t > 2.8 else []), sun
# SH070B no note: the v7 picture, turned with him because he now lies where he dropped
s070b = s8.s070b
# SH070C "maybe takes him longer?"
def s070c(t):
    P = (40.9, -4.0, 1.3); K = [(0, HIDE_, 0, "TOPPLE"), (.6, HIDE_, 0, "TOPPLE"), (2.8, HIDE_, 0, "FLOORSIT"), (4.8, HIDE_, 0, "FLOORSIT"), (6.0, (41.4, -2.6, 1.3), 90, "KNEEL"), (7.0, (41.3, -3.2, 1.3), 150, "KNEEL"), (8.2, P, 178, "STAND"), (8.9, P, 178, "STAND"), (9.8, P, 178, "KNEEL"), (10.4, (40.6, -4.0, 1.3), 178, "CRAWL"), (13.8, (40.6, -4.0, 1.3), 178, "CRAWL"), (15.0, (39.0, -4.2, 1.3), 170, "CRAWL"), (18.5, (32.6, -2.6, 1.4), 165, "CRAWL")]
    return camera((46.4, -2.3, 4.0), (35.0, -3.7, 6.0), 20), deck_bales() + [who(R, K, t), gun(G9, (.6, -.5, 0))] + dead(), stain(POOL8, 1.3, .62, DRY) + stain(PATH9, 1.3, .28, DRY)
# SH080 "should be all one shot, try to find an angle that feels great and cinematic, like a stage from a play"
def s080(t):
    red = 1. if t < 7.8 else max(0, 1 - (t - 7.8) / 1.2); g = table(t, red); K = [(0, (31.0, -2.1, 1.6), 175, "CRAWL"), (1.8, (28.4, -1.9, 2.35), 175, "CRAWL"), (4.8, (23.9, -.9, 2.35), 180, "CRAWL"), (6.0, (22.6, -.6, 2.35), 195, "KNEEL"), (11.6, (22.6, -.6, 2.35), 195, "KNEEL"), (12.8, (23.6, -.4, 2.35), 180, "KNEEL"), (14.2, (25.2, .1, 2.35), 180, "FLOORSIT"), (20.4, (25.2, .1, 2.35), 180, "FLOORSIT"), (21.8, (25.2, .1, 2.35), 180, "TOPPLE"), (24, (25.2, .1, 2.35), 180, "TOPPLE")]
    d = key([(6.4, (0, 0, 0)), (7.1, (.75, .5, .7)), (9.8, (.75, .5, .7)), (10.1, (.6, .3, .4)), (10.4, (.75, .5, .8)), (10.7, (.6, .3, .4)), (11.0, (.75, .5, .7)), (11.8, (.5, -.3, .0))], t)
    for q in g[:3]: q.rows[:, 1:4] += d; m = q.rows[:, 0] < .5; q.rows[m, 4:7] += d
    return camera((17.9, -.6, 6.1), (24.5, -.9, 5.15), 21), g + [Prop([cap(np.array((20.73, -1.74, 4.95)) + d, np.array((20.71, -1.74, 4.95)) + d, .05)], (1.0 * red + .12, .05, .04), glow=True)] + deck_bales() + [who(R, K, t)], stain([(28.4, -1.8), (24.8, -.8), (23.0, -.6)], 2.35, .16 if t > 3 else .01) + stain(PATH9, 1.3, .28, DRY)
# SH090A "Ray should be coming out of the lower deck, not from the top of the screen": he crawls out of the cabin door, then the v7 climb
def s090a(t):
    D = 3.6; K = [(0, (26.4, -1.8, 2.35), 0, "CRAWL"), (1.4, (28.8, -1.8, 2.2), 0, "CRAWL"), (3.8, (35.4, -2.6, 1.3), -10, "CRAWL"), (5.4, (37.2, -4.0, 1.3), -100, "CRAWL"), (6.4, (36.6, -5.1, 1.3), -180, "KNEEL")] + [(a + D, p, y - 360, q) for a, p, y, q in [(3.6, lp(1.3), 180, "CLIMB"), (4.6, lp(1.3), 180, "CLIMB"), (5.4, lp(rung(1)), 180, "CLIMB"), (5.9, lp(rung(1)), 180, "CLIMB"), (6.7, lp(rung(2)), 180, "CLIMB"), (7.2, lp(rung(2)), 180, "CLIMB"), (8.0, lp(rung(3)), 180, "CLIMB"), (8.5, lp(rung(3) - .25), 176, "HANG"), (9.2, (lad(3) + 1.0, -5.0, 2.7), 176, "HANG")]]
    return camera(*TOPC, up=(1, 0, 0)), deck_bales() + [who(R, K, t)] + dead(), stain(PATH9, 1.3, .28, DRY) + stain(DS, 1.3, .7, DRY)
# SH090C "needs to show Ray getting up again at the beginning of the shot. The camera should pan very slowly": he gets up where 90B left him, then the v7 climb; the v7 pan takes the whole climb
def s090c(t):
    D = 5.4; n = [(0, 0), (1.4, 0), (2.4, 1), (3.2, 1), (4.1, 2), (4.9, 2), (5.8, 3), (6.5, 3), (7.4, 4), (8.0, 4), (8.9, 5), (9.5, 5), (10.4, 6)]
    K = [(0, (37.1, -5.0, 1.3), 180, "BACK"), (1.0, (37.1, -5.0, 1.3), 180, "BACK"), (2.6, (36.8, -5.0, 1.3), 180, "FLOORSIT"), (3.6, (36.6, -5.0, 1.3), 180, "KNEEL"), (4.4, (35.8, -5.1, 1.3), 180, "KNEEL")] + [(a + D, lp(rung(b)), 180, "CLIMB") for a, b in n] + [(a + D, p, y, q) for a, p, y, q in [(10.9, lp(rung(6) - .5), 172, "HANG"), (12.7, lp(rung(6) - .5), 172, "HANG"), (13.4, lp(rung(6)), 180, "CLIMB"), (14.3, lp(rung(7)), 180, "CLIMB"), (15.0, lp(rung(7)), 180, "CLIMBUP"), (16.4, lp(rung(7.6)), 180, "CLIMBUP")]]
    return camera(TOPC[0], key([(0, TOPC[1]), (5.4, TOPC[1]), (21.8, (26.2, -5.1, 1.3))], t), TOPC[2], up=(1, 0, 0)), deck_bales() + [who(R, K, t)] + dead(), stain(PATH9, 1.3, .28, DRY) + stain([(36.2, -5.1), (37, -5.1)], 1.3, .4)
# SH100 "100B can be a slow continuation of 100A, like a curved dolly that moves slowly until it reaches him there. The fall off the chair must feel more realistic"
FA = 22.0
POSE.update(DROOP=((.95, .35, 2.35), (.35, .15, 1.65), (0, 0, .5), (1.45, 0, .45), (1.6, 0, -1.1)), TILT=((.3, 1.7, 1.75), (-.1, 1.0, 1.25), (-.1, .3, .45), (1.3, .1, .4), (1.55, .1, -1.1)), DOWNED=((-2.3, 1.0, .46), (-1.25, .55, .62), (0, 0, .6), (1.15, .2, .5), (1.6, -.9, .3)))
for q_ in ("DROOP", "TILT", "DOWNED"): POSE[q_] = tuple((x, -y, z) for x, y, z in POSE[q_])                    # to starboard, the side the camera is on
POSE["DOWNED2"] = tuple((-x, -y, z) for x, y, z in POSE["DOWNED"])                                                  # the same shape read from the other end
def s100(t):                                                                  # the bench behind the helm goes across the deck: he falls in front of it and goes around it by the starboard side
    f = (20.7, .9, 9.3); K = [(0, (22.8, -1.7, 9.23), 190, "STAND"), (1.6, (20.6, -1.3, 9.6), 182, "STAND"), (2.8, SEAT, 180, "SIT"), (6.2, SEAT, 180, "SIT"), (FA - 2.2, SEAT, 180, "SIT"), (FA - .9, SEAT, 180, "DROOP"), (FA - .2, SEAT, 180, "DROOP"), (FA + .45, (19.1, .35, 11.2), 180, "TILT"), (FA + .95, f, 180, "DOWNED"), (FA + 1.08, (20.72, .9, 9.40), 180, "DOWNED"), (FA + 1.25, f, 180, "DOWNED"), (FA + 3.6, f, 180, "DOWNED")]
    if t >= FA + 3.6: K = [(FA + 3.6, f, 0, "DOWNED2"), (FA + 5.2, (21.2, 1.7, 9.35), 40, "CRAWL"), (FA + 6.8, (22.0, 3.6, 9.35), 45, "CRAWL"), (FA + 8.4, (23.4, 4.9, 9.35), 8, "CRAWL"), (FA + 11, (27.0, 5.0, 9.35), 0, "CRAWL")]
    r0, a0, r1, a1 = 5.04, 60.9, 3.56, 107.2; k = key([(0, (0,)), (3.0, (0,)), (FA - 1, (1,))], t)[0]; a, r = math.radians(a0 + (a1 - a0) * k), r0 + (r1 - r0) * k; p = np.array((18.95 + r * math.cos(a), r * math.sin(a), 14.0 + .1 * k))
    q = key([(0, (18.6, -.7, 13.3)), (4, (18.6, -.7, 13.3)), (FA - 2, (20.0, -1.1, 12.9)), (FA + 2.4, (21.3, 0, 11.0)), (FA + 4, (21.3, 0, 11.0)), (FA + 9.5, (22.6, 1.4, 11.0))], t); return camera(p, q, 21), dials(max(0, t - 12.5)) + [who(R, K, t)], []
# SH110A "not sure if this works, perhaps just a shot of the radio?"
def s110a(t): return camera((20.6, 1.0, 13.9), (17.6, -1.0, 13.25), 40), dials(9), []
# SH110B no note: the v7 shot, with Brandt still where he died
def s110b(t): c, g, st = s7.s110b(t); return c, g + dead(), stain(PATH9, 1.3, .28, DRY) + stain(DS, 1.3, .7, DRY)
def s090b(t): c, g, st = s7.s090b(t); return c, g + dead(), st

F_ = "FISHERMAN (radio)"; V7 = {s[0]: s for s in s7.SHOTS}
SHOTS = [
 ("SH010", "The drop", "UNDERWATER", 41, "uw", s010, [], [(0, "Three bales pull on one rope. Brandt comes down out of the light, slowly."), (23.4, "One hand holds the rope. The saw edge cuts away from him, strand by strand."), (CUT, "The last strand parts. Up with the bales, Brandt after them.")]),
 ("SH015", "The boat", "SUNRISE", 10, "boat", s015, [], [(0, "The bales break the surface. Teddy gaffs the first one. Ray walks to the edge.")]),
 ("SH020", "Wreck divers", "SUNRISE", 39, "chair", s020, [(10.2, 12.7, F_, "Ray, you on here? Bank man was at the dock again."), (20.2, 21.6, R, "Yeah. Tell him Monday."), (22.0, 23.6, F_, "I'm headed in now. Where you at?"), (23.9, 25.3, R, "Cay Sal. Wreck divers."), (25.7, 26.9, F_, "That's your daddy's ground."), (27.1, 30.2, F_, "Listen, there's been reports of pirates out there. They're taking boats."), (30.4, 32.2, F_, "Be real careful. Keep your eyes open."), (32.5, 33.1, R, "I will."), (33.5, 34.3, F_, "Any fish?"), (36.2, 37.1, R, "Not today.")], [(0, "Ray watches them on his deck. Brown water. A cigarette on the teak."), (4.6, "Teddy looks up. Close on Ray: he isn't happy."), (11.2, "The camera only pans now, with him, to the helm."), (16.3, "The chair is already turned to him. He sits, it swings round to the wheel."), (34.6, "He looks back at the men. He hangs up the mic.")]),
 ("SH030", "The plan", "INSIDE", 29.5, "boat", s030, [(.8, 2.1, B, "He made us sandwiches."), (2.4, 3.3, T, "So eat one."), (4.6, 7, B, "Pay the man. He's not going to say anything."), (7.2, 9.2, T, "He saw the drop. They use it every month."), (9.4, 10.4, B, "So they move it."), (10.6, 14.6, T, "You want to tell them that? It's not your decision, Brandt. Or mine."), (15.0, 20.4, T, "I pay him five short, so he counts it twice. When I walk away from him, you shoot him."), (21.2, 22.2, B, "And the money?"), (22.4, 24.4, T, "Half's yours. Their boat's here tonight.")], [(0, "One take. Brandt over Teddy's shoulder, drying the pistol."), (24.4, "The magazine goes in. That's his yes."), (25.6, "The footsteps stop. The anchor chain roars out at the bow."), (27.2, "Teddy goes out. The radio stays on.")]),
 ("SH035", "The keys", "MORNING", 11, "boat", s035, [], [(0, "Ray's face. He hears Teddy calling (no audio)."), (3.4, "He looks down."), (5.0, "He turns off the ship."), (6.9, "The keys come out, on their orange float. Into his pocket.")]),
 ("SH040", "The count", "MORNING", 30, "boat", s040, [(3.2, 5.0, T, "Ray! Come down and get paid!"), (12.4, 13.1, T, "Count it."), (13.2, 14.0, R, "I trust you."), (14.1, 15.1, T, "Count it anyway."), (17.3, 18.9, R, "Twenty. We said twenty-five."), (19.1, 20.7, T, "Did we? Count it again."), (25.8, 26.6, R, "It's still --")], [(0, "Teddy comes out and calls Ray. Brandt stays in the shadow of the door."), (5.2, "Ray comes down the ladder without looking at it."), (12, "Close to each other for the money."), (19.4, "Brandt comes out. He stops, undecided."), (20.8, "Teddy walks off with a cigarette, toward Brandt."), (26.6, "Ray turns around and sees them."), (27.8, "He tries to get out of the way. The shot. Over the side with the money.")]),
 ("SH050A", "Under the hull", "UNDERWATER", 20.5, "boat", s050a, [], [(0, "Straight below him: he drops into the water."), (4.5, "A second shot dies above him. He struggles in a cloud of blood."), (7.2, "He finds the hole. It isn't going to kill him yet."), (11.8, "He swims under his own hull to the stern. A barracuda comes to look.")]),
 ("SH050B", "The gap", "MORNING", 31, "boat", s050b, [(1.8, 3.0, B, "He's got the keys on him."), (3.2, 4.4, T, "So go down and get them."), (4.6, 7.4, B, "Tank's dead. The other one's up front. Hold this. Watch the water."), (22.4, 23.9, T, "Brandt! Keys came up!"), (24.4, 25.0, B, "(from the bow) What?")], [(0, "Ray comes up under the platform. The two of them are right above him."), (8.6, "Brandt goes for his gear. Teddy climbs out. Ray goes under."), (13, "Teddy crouches and looks under the water."), (17, "Bubbles. He's intrigued."), (20.6, "The keys come up."), (24, "He puts the pistol on the teak and reaches."), (28.7, "He's pulled down.")]),
 ("SH050D", "The ladder rung", "UNDERWATER", 22, "boat", s050d, [], [(0, "Teddy comes in on top of him and grabs whatever there is."), (2.4, "His thumb goes into the bullet hole."), (5, "Ray hooks the ladder and holds them both down. Teddy fights."), (14.5, "Teddy stops. The store tag turns between their faces."), (16, "Ray lets go. Teddy sinks, slowly. The keys are already a long way off.")]),
 ("SH055", "Out of the water", "MORNING", 16, "boat", s055, [], [(0, "The same angle as 50B. Ray tries to climb out."), (4.1, "He slips back."), (6.9, "Again."), (11, "He's on the teak. He takes the pistol and crawls in through the transom door.")]),
 ("SH060", "Hide and seek", "MORNING", 26, "boat", s060, [(6.2, 7.2, B, "What came up?"), (8.4, 9, B, "Teddy?"), (19.6, 21.2, B, "Ray. It wasn't my --")], [(0, "Ray crawls in with the pistol. Footsteps."), (3.8, "He hides behind the crates."), (9.2, "Brandt sees the blood. He puts the tank down and takes out the knife."), (13, "He follows it around the crates."), (F1, "Ray fires. Brandt sits down against the side."), (F2, "Ray fires again, into his face.")]),
 ("SH070A", "Noon", "NOON", 12, "boat", s070a, [], [(0, "From high above. The same position, behind the crates."), (1.6, "He drops."), (4.2, "The deck dries around him, the shadow pulls back, until he lies in full sun.")]),
 (*V7["SH070B"][:5], s070b, *V7["SH070B"][6:]),
 ("SH070C", "Noon", "NOON", 18.5, "boat", s070c, [], [(0, "He sits up. He finds the hole."), (5, "He stands. His face goes grey. Down on his hands."), (10.4, "The ladder. The helm. The radio antenna."), (13.8, "The salon door is closer.")]),
 ("SH080", "The dead radio", "INSIDE", 23, "boat", s080, [(7.4, 9.0, R, "Mayday, mayday --")], [(0, "One shot, like a stage. Straight for the hand-held radio. It has been on since morning."), (7.8, "The red light fades while he's talking."), (9.8, "He shakes it. Nothing."), (14.2, "He packs the wound with the dish towel. He screams into the cushion. Tape."), (20.4, "His head goes down.")]),
 ("SH090A", "The ladder, 1", "SUNSET", 12.8, "boat", s090a, [], [(0, "Sunset. From the top of the ladder, straight down. He comes out of the lower deck."), (8.0, "He climbs like a healthy man."), (11.6, "The leg goes.")]),
 (*V7["SH090B"][:5], s090b, *V7["SH090B"][6:]), V7["SH095A"], V7["SH095B"],
 ("SH090C", "The ladder, 2", "SUNSET", 21.8, "boat", s090c, [], [(0, "He gets up."), (5.4, "One leg, both arms, forehead on the steel. Wait. Next rung."), (15.8, "His sight goes. He hangs by the elbow until it comes back."), (18.8, "Rung seven. His face fills the picture.")]),
 V7["SH090D"],
 ("SH100", "Mayday", "DUSK", 32, "boat", s100, [(14.1, 17.5, R, "Mayday. Miss Alma. Cay Sal Bank. I'm shot."), (19.0, 19.8, R, "Anybody.")], [(0, "The helm. He takes the mic. One slow curved dolly."), (4, "Nothing. No keys, no power."), (6.4, "He tears out the wires, strips two with his teeth, twists them."), (12.5, "The dials light up."), (17.6, "Hiss."), (20.2, "He feels it coming. He slides off the chair."), (25.6, "He drags himself out to the open deck, to lie flat.")]),
 ("SH110A", "The next sunrise", "SUNRISE", 6, "boat", s110a, [(2.4, 5.6, VO, "-- Alma, Miss Alma, say again your position --")], [(0, "Sunrise. Only the radio.")]),
 (*V7["SH110B"][:5], s110b, V7["SH110B"][6], [(0, "His eyelids open, barely. Up and away from him.")] + V7["SH110B"][7][1:]),
]
