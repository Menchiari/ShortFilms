"""Miss Alma v10: hull lines and the position of every fitting, in feet (x from the bow, y+ starboard, z up from the
waterline). Shared by build_boat_v10.py, make_plates_v10.py and dress_v10.py, so a rust run is always painted
under the fitting that caused it. Pure Python, no Blender."""
import math


def curve(T, x):
    """monotone cubic through the points: fair lines without overshoot"""
    xs = [p[0] for p in T]; ys = [p[1] for p in T]; n = len(T)
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = max(j for j in range(n - 1) if x >= xs[j]); t = (x - xs[i]) / h[i]
    return ((2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i]
            + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h[i] * m[i + 1])


LOA = 48.0
KEEL = [(0, 7.0), (0.9, 5.3), (2.0, 3.3), (3.2, 1.2), (4.5, -0.5), (7, -1.9), (14, -2.6), (29, -2.4), (41, -1.9), (48, -1.4)]
CHINE = [(0, 7.0), (1.6, 4.6), (3.6, 2.2), (8.4, 0.6), (17, 0.0), (48, -0.2)]
BEAM = [(0, 0.12), (0.6, 1.3), (2.4, 3.5), (6, 5.65), (12, 7.25), (19, 7.75), (31, 7.75), (41, 7.5), (48, 7.1)]
SHEER = [(0, 7.0), (4, 6.5), (8, 6.02), (12, 5.6), (16, 5.22), (20, 4.88), (25, 4.55), (31, 4.28), (38, 4.15), (44, 4.17), (48, 4.28)]
zs = lambda x: curve(SHEER, x)
hb = lambda x: curve(BEAM, x)
kz = lambda x: curve(KEEL, x)
N_SIDE = 24


def flare(x):
    t = min(1, max(0, (24.0 - x) / 22.0)); return t * t * (3 - 2 * t)


def section(x):
    """half section from keel to sheer: hollow flare forward, slight tumblehome aft"""
    zk, z_s, b = kz(x), zs(x), hb(x); fl = flare(x)
    bc = b * (0.94 - 0.46 * fl)
    zc = min(max(curve(CHINE, x), zk + 0.05), z_s - 0.3) if b > 0.05 else zk
    pts = [(0, zk), (0.5 * bc, zk + 0.45 * (zc - zk)), (bc, zc)]
    aft = min(1, max(0, (x - 26) / 14.0))
    for k in range(1, N_SIDE + 1):
        t = k / N_SIDE
        y = bc + (b - bc) * t ** (1 + 0.9 * fl) + 0.28 * aft * math.sin(math.pi * t) + 0.10 * (1 - aft) * (1 - fl) * math.sin(math.pi * t)
        pts.append((y, zc + (z_s - zc) * t))
    return pts


def hw(x, z, skin=0.25):
    """half width of the hull at station x and height z, less the skin"""
    sec = section(x)
    for (y0, z0), (y1, z1) in zip(sec, sec[1:]):
        if z0 <= z <= z1:
            return max(0.0, y0 + (y1 - y0) * (z - z0) / max(z1 - z0, 1e-6) - skin)
    return 0.0 if z < sec[0][1] else sec[-1][0] - skin


hy = lambda x, z: hw(x, z, 0.0)
knuckle_z = lambda x: 0.62 * zs(x) - 0.012 * x          # the spray rail that runs the length of the topsides

CK = 1.3
SCUPPERS = [30.6, 34.4, 38.7, 42.4, 46.1]               # flush oval slots at cockpit deck level
SCUPPER_Z = CK + 0.42
PORTS = [(9.4, 4.55, 0.42), (13.2, 4.0, 0.36)]          # round bronze ports in the topsides
DISCHARGES = {-1: [(20.4, 1.5), (25.2, 1.1), (27.8, 2.1)], 1: [(18.7, 1.4), (23.9, 2.0), (29.0, 1.1)]}  # bilge, sink, generator
CLEATS = [31.0, 38.5, 46.6]
CHOCKS = [3.6, 9.8, 16.4]
# repairs: bolted plates and a scarfed-in plank (side, x0, x1, z0, z1, kind)
REPAIRS = [(-1, 15.6, 17.5, 1.9, 2.9, "steel"), (-1, 35.2, 37.4, 2.3, 3.2, "ply"), (-1, 43.6, 44.7, 0.9, 1.9, "lead"),
           (1, 12.4, 14.0, 1.6, 2.5, "lead"), (1, 26.0, 28.6, 2.2, 3.1, "ply"), (1, 40.2, 41.6, 1.2, 2.1, "steel")]
# loose fastenings weeping rust (side, x, z)
WEEPS = [(-1, x, z) for x, z in ((5.2, 4.4), (7.1, 5.2), (11.3, 3.4), (14.6, 4.6), (18.2, 3.5), (22.3, 3.1), (24.1, 3.9),
                                 (29.4, 2.7), (32.6, 3.5), (36.8, 1.7), (40.7, 3.4), (45.1, 2.9), (47.3, 3.6))] + \
        [(1, x, z) for x, z in ((4.6, 4.9), (8.3, 3.7), (10.9, 4.9), (16.0, 3.0), (19.8, 4.0), (21.5, 2.4), (27.4, 3.6),
                                (31.7, 2.5), (33.5, 3.7), (37.6, 2.6), (42.9, 3.5), (46.7, 2.2))]
# dents: (side, x, z, radius ft, depth ft)
DENTS = [(-1, 6.6, 3.7, 0.7, .05), (-1, 12.6, 2.6, 0.9, .06), (-1, 19.6, 2.2, 1.3, .06), (-1, 23.4, 3.5, 0.6, .05),
         (-1, 28.2, 3.2, 1.0, .07), (-1, 33.6, 1.7, 0.8, .06), (-1, 39.4, 2.5, 1.5, .08), (-1, 42.3, 3.3, 0.6, .06),
         (-1, 46.4, 1.6, 0.9, .07), (1, 5.4, 4.0, 0.6, .05), (1, 10.4, 2.9, 1.0, .06), (1, 17.5, 2.5, 0.9, .06),
         (1, 22.6, 3.4, 1.2, .07), (1, 30.2, 2.0, 0.8, .06), (1, 35.4, 3.0, 1.4, .08), (1, 44.4, 2.6, 1.0, .07)]
