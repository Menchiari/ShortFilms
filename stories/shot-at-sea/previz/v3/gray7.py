"""Animatic v7 engine: gray boat ray traced from its triangles (the camera is free to move), characters as soft blobs that bend.
Units: feet on Miss Alma, x from the bow (aft is larger), y starboard, z up. yaw 0 faces the stern, 90 starboard, 180 the bow, 270 port."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("NUMBA_NUM_THREADS", "1")
import json, math, re, numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
HERE = os.path.dirname(os.path.abspath(__file__)); GEO = os.path.join(HERE, "..", "_local", "geo_v24"); F = .3048; W, H = 1280, 536
HIDE = re.compile(r"^(v8_sea|v9_sea|sea_|plastic_monobloc|tripo_node_520ad|trashbag|plastic_crate|plastic_jerrycan|metal_jerrycan|wooden_crate_02|wicker|v9_rope_ladder|v14_bale|band|lash|transmitter|tape|v14_cb|line$|line\.|fd_|dive_knife|bubble|portable_searchlight|crowbar|clipboard|plastic_container|r18_deck|r18_port|v10_hang)"); FIX = re.compile(r"^(ladder|step|rail|lining|sidedeck|cockpit|e_|hull|rub|toe|enginehatch|fishbox|transom|roof|strake)")
def loose(q):                                                                # small things lying where the staging happens
    a, b = np.array(q[5:8]) / F + (24, 0, 0), np.array(q[8:11]) / F + (24, 0, 0); c = (a + b) / 2; return not FIX.match(q[0]) and (b - a).max() < 4 and ((35 < c[0] < 46.5 and -6.6 < c[1] < -2.2 and c[2] < 3) or (27.4 < c[0] < 30.8 and -3.4 < c[1] < 4.6 and 9.2 < c[2] < 11.5))

# ---------------------------------------------------------------- sets
def boxes(L):
    v, t = [], []
    for a, b in L:
        n = len(v) * 1; c = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; v += c
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): t += [(n + q[0], n + q[1], n + q[2]), (n + q[0], n + q[2], n + q[3])]
    return np.array(v, np.float32), np.array(t, np.int32)
def snapper():                                                               # the father's boat, 1934: planks, bulwarks with a gap under the rail, a fish box, a mast foot
    L = [((0, -4.5 + .75 * i, 2.35), (20, -4.5 + .75 * i + .71, 2.5)) for i in range(12)] + [((0, -4.5, 1), (20, 4.5, 2.4))]
    L += [((0, -4.8, 1), (20, -4.5, 4.3)), ((0, -5.0, 4.3), (20, -4.3, 4.5)), ((0, 4.5, 3.1), (20, 4.8, 4.3)), ((0, 4.3, 4.3), (20, 5.0, 4.5)), ((0, 4.5, 1), (7.9, 4.8, 3.1)), ((9.6, 4.5, 1), (20, 4.8, 3.1))]
    L += [((x, y, 2.5), (x + .25, y + .3, 4.3)) for x in range(1, 20, 3) for y in (-4.5, 4.2) if not (y > 0 and 7 < x < 10)] + [((13, -3.8, 2.5), (16.4, -1.4, 4.0)), ((12.9, -3.9, 4.0), (16.5, -1.3, 4.15)), ((17, -.4, 2.5), (17.8, .4, 14)), ((1, 1.6, 2.5), (2.6, 3.4, 3.7))]
    return boxes(L)
class Set:
    def __init__(s, kind):
        if kind == "1934": v, t = snapper()
        else:
            d = GEO if kind == "boat" else os.path.join(GEO, "uw"); v = np.load(d + "/v.npy") / F; v[:, 0] += 24; t = np.load(d + "/t.npy"); keep = np.ones(len(t), bool); seen = set()
            for q in json.load(open(d + "/r.json")):
                k = (q[1], tuple(np.round(q[5:11], 3)))
                if q[2] or HIDE.match(q[0]) or HIDE.match(q[1]) or k in seen or loose(q): keep[q[3]:q[4]] = False
                seen.add(k)
            t = t[keep]
        s.kind = kind; s.scene = EmbreeScene(); s.mesh = TriangleMesh(s.scene, v.astype(np.float32), t.astype(np.int32))
    def hit(s, o, d):
        r = s.scene.run(o, d, output=True); return r["tfar"], r["Ng"], r["primID"] >= 0
    def dark(s, o, d): return s.scene.run(o, d, query="OCCLUDED") >= 0

# ---------------------------------------------------------------- blobs: groups of round capsules (kind 0) or rounded boxes (kind 1), melted together inside a group
@njit(cache=True, fastmath=True)
def sd(p0, p1, p2, Q, a, b, k):
    best = 1e9
    for i in range(a, b):
        q = Q[i]
        if q[0] < .5:
            x, y, z = p0 - q[1], p1 - q[2], p2 - q[3]; bx, by, bz = q[4] - q[1], q[5] - q[2], q[6] - q[3]; h = (x * bx + y * by + z * bz) / (bx * bx + by * by + bz * bz + 1e-9); h = min(1., max(0., h)); d = math.sqrt((x - h * bx) ** 2 + (y - h * by) ** 2 + (z - h * bz) ** 2) - (q[7] + (q[8] - q[7]) * h)
        else:
            x, y, z = p0 - q[1], p1 - q[2], p2 - q[3]; u = abs(x * q[10] + y * q[13] + z * q[16]) - q[4]; v = abs(x * q[11] + y * q[14] + z * q[17]) - q[5]; w = abs(x * q[12] + y * q[15] + z * q[18]) - q[6]; d = math.sqrt(max(u, 0.) ** 2 + max(v, 0.) ** 2 + max(w, 0.) ** 2) + min(max(u, max(v, w)), 0.) - q[7]
        if k > 0 and best < 1e8: h = max(k - abs(best - d), 0.) / k; best = min(best, d) - h * h * k * .25
        else: best = min(best, d)
    return best
@njit(cache=True, fastmath=True)
def trace(O, D, T, Q, G, N, I):                                              # G: start, end, k, cx, cy, cz, radius
    for r in range(D.shape[0]):
        d0, d1, d2 = D[r]; o0, o1, o2 = O[r] if O.shape[0] > 1 else O[0]
        for g in range(G.shape[0]):
            x, y, z = G[g, 3] - o0, G[g, 4] - o1, G[g, 5] - o2; b = x * d0 + y * d1 + z * d2; c = x * x + y * y + z * z - b * b; R2 = G[g, 6] ** 2
            if c > R2: continue
            s = math.sqrt(R2 - c); t, e = max(b - s, .02), min(b + s, T[r])
            if t > e: continue
            a, f, k = int(G[g, 0]), int(G[g, 1]), G[g, 2]
            for _ in range(70):
                h = sd(o0 + t * d0, o1 + t * d1, o2 + t * d2, Q, a, f, k)
                if h < .002 + .0004 * t:
                    p0, p1, p2 = o0 + t * d0, o1 + t * d1, o2 + t * d2; n0 = sd(p0 + .01, p1, p2, Q, a, f, k) - sd(p0 - .01, p1, p2, Q, a, f, k); n1 = sd(p0, p1 + .01, p2, Q, a, f, k) - sd(p0, p1 - .01, p2, Q, a, f, k); n2 = sd(p0, p1, p2 + .01, Q, a, f, k) - sd(p0, p1, p2 - .01, Q, a, f, k); L = math.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-9
                    T[r] = t; N[r, 0], N[r, 1], N[r, 2] = n0 / L, n1 / L, n2 / L; I[r] = g; break
                t += h * .92
                if t > e: break
@njit(cache=True, fastmath=True)
def shade(P, L, S, Q, G):                                                    # soft shadow of the blobs
    for r in range(P.shape[0]):
        if S[r] <= 0: continue
        for g in range(G.shape[0]):
            x, y, z = G[g, 3] - P[r, 0], G[g, 4] - P[r, 1], G[g, 5] - P[r, 2]; b = x * L[0] + y * L[1] + z * L[2]; c = x * x + y * y + z * z - b * b; R2 = (G[g, 6] + .1) ** 2
            if c > R2: continue
            s = math.sqrt(R2 - c); t, e = max(b - s, .08), b + s; m = 1.
            for _ in range(40):
                if t > e: break
                h = sd(P[r, 0] + t * L[0], P[r, 1] + t * L[1], P[r, 2] + t * L[2], Q, int(G[g, 0]), int(G[g, 1]), G[g, 2]); m = min(m, 14 * h / t)
                if m < .01: m = 0.; break
                t += max(h, .03)
            S[r] = min(S[r], max(m, 0.))
@njit(cache=True, fastmath=True)
def paint(P, C, A, B, K):                                                    # stains: segments on a floor. A: x0 y0 x1 y1 z r
    for r in range(P.shape[0]):
        for i in range(A.shape[0]):
            a = A[i]
            if abs(P[r, 2] - a[4]) > .22: continue
            x, y = P[r, 0] - a[0], P[r, 1] - a[1]; bx, by = a[2] - a[0], a[3] - a[1]; h = min(1., max(0., (x * bx + y * by) / (bx * bx + by * by + 1e-9))); d = math.sqrt((x - h * bx) ** 2 + (y - h * by) ** 2) + .06 * math.sin(7 * P[r, 0]) * math.sin(9 * P[r, 1])
            if d < a[5]:
                m = min(1., (a[5] - d) / .05) * K[i]
                for k in range(3): C[r, k] = C[r, k] * (1 - m) + B[i, k] * m

class Prop:                                                                  # one melted group
    def __init__(s, rows, col, k=0., glow=False, shadow=True): s.rows, s.col, s.k, s.glow, s.shadow = np.array(rows, float), col, k, glow, shadow
def cap(a, b, ra, rb=None): return [0, *a, *b, ra, ra if rb is None else rb] + [0] * 10
def rot(yaw=0, pitch=0, roll=0):
    a, b, c = (math.radians(q) for q in (yaw, pitch, roll)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, cc, -sc], [0, sc, cc]])
def bx(p, size, r=.05, yaw=0, pitch=0, roll=0): return [1, *p, *(np.array(size, float) / 2 - r), r, 0, 0, *rot(yaw, pitch, roll).ravel()][:19]

# ---------------------------------------------------------------- bodies: head, chest, hip, knee, foot as (forward, side, up); in between two poses everything bends
POSE = dict(
    CLIMBUP=((-.35, 0, 5.05), (1.15, 0, 4.0), (.35, 0, 2.95), (.75, 0, 1.6), (.05, 0, .26)),
    STAND=((.08, 0, 5.40), (0, 0, 4.25), (0, 0, 3.0), (.05, 0, 1.55), (.05, 0, .26)), LOOKDOWN=((.42, 0, 5.22), (.05, 0, 4.2), (-.05, 0, 3.0), (.05, 0, 1.55), (.05, 0, .26)), LOOKUP=((-.28, 0, 5.38), (.0, 0, 4.25), (.05, 0, 3.0), (.05, 0, 1.55), (.05, 0, .26)),
    LEAN=((1.05, 0, 4.95), (.55, 0, 4.05), (-.15, 0, 3.0), (-.1, 0, 1.55), (-.1, 0, .26)), BEND=((2.0, 0, 3.7), (1.2, 0, 3.6), (-.1, 0, 3.0), (.05, 0, 1.55), (0, 0, .26)), STALK=((.75, 0, 4.75), (.38, 0, 3.75), (-.1, 0, 2.65), (.45, 0, 1.45), (-.1, 0, .26)),
    SIT=((.15, 0, 2.9), (0, 0, 1.8), (0, 0, .5), (1.45, 0, .45), (1.6, 0, -1.1)), FLOORSIT=((-.05, 0, 2.95), (-.2, 0, 1.85), (0, 0, .55), (1.4, 0, 1.35), (2.5, 0, .3)), SLUMP=((.75, .3, 2.5), (.15, .1, 1.75), (0, 0, .55), (1.5, 0, .95), (2.8, 0, .3)),
    KNEEL=((.5, 0, 3.85), (.15, 0, 2.85), (0, 0, 1.6), (.25, 0, .35), (-1.3, 0, .3)), HANDS=((2.3, 0, 1.75), (1.45, 0, 1.75), (0, 0, 1.8), (.0, 0, .4), (-1.5, 0, .3)), CRAWL=((2.55, 0, 1.25), (1.55, 0, 1.0), (0, 0, .95), (-1.0, .35, .38), (-2.4, .1, .28)),
    BACK=((-2.6, 0, .46), (-1.45, 0, .62), (0, 0, .55), (1.45, .15, .62), (2.85, 0, .28)), BELLY=((2.6, 0, .55), (1.45, 0, .62), (0, 0, .58), (-1.45, 0, .38), (-2.85, 0, .28)), SIDE=((1.75, 1.05, .46), (1.25, .1, .62), (0, -.35, .6), (-.35, 1.05, .4), (-1.65, .75, .28)),
    FOLD=((-1.15, 0, 1.55), (-1.05, 0, .55), (0, 0, 0), (.95, 0, 1.15), (1.25, 0, 2.5)), SWIM=((2.6, 0, .3), (1.5, 0, .0), (0, 0, 0), (-1.4, 0, -.35), (-2.75, 0, .15)), DOWN=((.75, 0, -2.4), (.5, 0, -1.4), (0, 0, 0), (-.1, 0, 1.45), (-.7, 0, 2.7)), RISE=((.5, 0, 2.5), (.35, 0, 1.4), (0, 0, 0), (-.35, 0, -1.4), (-.95, 0, -2.7)),
    CLIMB=((1.7, 0, 5.1), (1.35, 0, 4.1), (.95, 0, 3.0), (.5, 0, 1.6), (.05, 0, .26)), HANG=((1.45, .25, 4.0), (1.05, .1, 3.25), (.1, 0, 2.3), (.3, 0, 1.0), (.0, .2, -.35)), OVER=((2.0, 0, -.9), (1.35, 0, .1), (0, 0, .35), (-1.2, 0, .55), (-2.5, 0, .9)), SITRAIL=((-.35, 0, 2.65), (-.2, 0, 1.6), (0, 0, .4), (1.3, 0, .1), (1.35, 0, -1.6)), TIP=((-2.1, 0, .2), (-1.3, 0, .55), (0, 0, .5), (1.0, 0, 1.4), (1.5, 0, 2.6)),
    CLUTCH=((.7, 0, 1.75), (.0, 0, 1.15), (-.35, 0, 0), (.65, 0, -.75), (-.1, 0, -1.9)), LIMP=((-.9, 0, 1.55), (-.35, 0, .9), (0, 0, 0), (-.25, 0, -1.4), (-1.05, 0, -2.5)))
TALL = dict(RAY=5.85, TEDDY=5.85, BRANDT=5.95, BOY=4.1, FATHER=5.9); COL = dict(RAY=(.62, .085, .06), TEDDY=(.82, .60, .08), BRANDT=(.08, .20, .66), BOY=(.80, .33, .26), FATHER=(.50, .33, .20)); RAD = (.44, .64, .60, .37, .27)
def key(K, t):
    """smooth path through [(t, value), ...], still at both ends, no overshoot"""
    if len(K) == 1 or t <= K[0][0]: return np.array(K[0][1], float).ravel()
    if t >= K[-1][0]: return np.array(K[-1][1], float).ravel()
    ts = [K[0][0] - .7] + [q[0] for q in K] + [K[-1][0] + .7]; v = np.stack([np.array(q[1], float).ravel() for q in K]); return PchipInterpolator(ts, np.concatenate([v[:1], v, v[-1:]]))(t)
LABEL = []
PLAIN = dict(LOOKDOWN="STAND", LOOKUP="STAND", LEAN="STAND", BEND="STAND", STALK="STAND", HANG="CLIMB", CLIMBUP="CLIMB", SLUMP="FLOORSIT", HANDS="CRAWL")
def who(name, K, t, arms=(), label=True):
    """K: [(t, (x, y, z), yaw, pose), ...]. One plain shape that bends, nothing else: it shows where the actor is (Leonard, 2026-12-28: no acting, no arms, no faces). arms is ignored."""
    s = TALL[name] / 5.85; v = key([(q[0], np.concatenate([q[1], [q[2]], np.array(POSE[PLAIN.get(q[3], q[3])]).ravel()])) for q in K], t); a = math.radians(v[3]); f, l, u = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)), np.array((0, 0, 1.))
    n = [v[:3] + s * (q[0] * f + q[1] * l + q[2] * u) for q in v[4:].reshape(5, 3)]; R_ = .66 * s; e = [n[0] - unit(n[0] - n[1]) * .2 * s, (n[1] + n[2]) / 2, n[3], n[4] + unit(n[3] - n[4]) * .4 * s]; r = [cap(p, q, R_, R_) for p, q in zip(e, e[1:])]
    if label: LABEL.append((name if name != "BOY" else "RAY, 8", n[0] + (0, 0, .62 * s)))
    g = Prop(r, COL[name], .1 * s); g.n, g.who, g.axis, g.r = n, name, e, R_; return g
def staged(fn, t, dur):
    """the shot at time t; a gun or a knife sits against the shape that carries it"""
    LABEL.clear(); now = fn(t); B = [g for g in now[1] if hasattr(g, "axis")]
    for g in now[1]:
        if not getattr(g, "held", False) or g.at[2] < 1.55 or not B: continue
        best = min(((np.linalg.norm(g.at - q), tuple(q), b.r) for b in B for p0, p1 in zip(b.axis, b.axis[1:]) for q in [p0 + (p1 - p0) * np.clip((g.at - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0) + 1e-9), 0, 1)]))
        if best[2] < best[0] < 4: d = (np.array(best[1]) - g.at) * (1 - best[2] / best[0]); g.rows[:, 1:4] += d; m = g.rows[:, 0] < .5; g.rows[m, 4:7] += d
    return now

# ---------------------------------------------------------------- light by time of day: toward the sun, sun, ambient, tint, sky up, horizon
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
LOOK = dict(SUNRISE=(unit((.35, .85, .32)), .62, .42, (1.04, 1.0, .93), .60, .84), INSIDE=(unit((.2, .75, .62)), .34, .52, (1.0, 1.0, .98), .60, .88), MORNING=(unit((.2, .75, .62)), .66, .30, (1.0, 1.0, .98), .56, .80), NOON=(unit((.12, .10, .98)), .60, .30, (1.03, 1.02, .97), .62, .90), SUNSET=(unit((.72, -.62, .26)), .62, .36, (1.12, .96, .80), .46, .86), DUSK=(unit((.72, -.62, .10)), .16, .34, (.86, .93, 1.12), .24, .52), UNDERWATER=(unit((.25, .35, .9)), .36, .26, (.90, 1.03, 1.05), .55, .30))
def camera(pos, aim, mm, up=(0, 0, 1), roll=0):
    f = unit(np.array(aim, float) - pos); r = unit(np.cross(f, up)); u = np.cross(r, f)
    if roll: c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); r, u = c * r + s * u, c * u - s * r
    return np.array(pos, float), r, u, f, mm
_x, _y = np.meshgrid((np.arange(W) + .5 - W / 2) / W * 36, -(np.arange(H) + .5 - H / 2) / W * 36)
def project(c, p): d = np.array(p) - c[0]; z = d @ c[3]; return None if z < .1 else (W / 2 + d @ c[1] / z * c[4] / 36 * W, H / 2 - d @ c[2] / z * c[4] / 36 * W)
def pack(props):
    Q, G, i = [], [], 0
    for g in props:
        r = g.rows; pts = np.concatenate([np.concatenate([r[r[:, 0] < .5][:, 1:4], r[r[:, 0] < .5][:, 4:7]]), r[r[:, 0] > .5][:, 1:4]]); c = (pts.min(0) + pts.max(0)) / 2; rad = max([np.linalg.norm(q[1:4] - c) + max(q[7], q[8]) if q[0] < .5 else np.linalg.norm(q[1:4] - c) + np.linalg.norm(q[4:7]) + q[7] for q in r] + [np.linalg.norm(q[4:7] - c) + max(q[7], q[8]) for q in r if q[0] < .5]) + g.k * .3
        Q.append(r); G.append((i, i + len(r), g.k, *c, rad)); i += len(r)
    return (np.concatenate(Q), np.array(G, float)) if G else (np.zeros((0, 19)), np.zeros((0, 7)))
def frame(st, cam, props, look, t=0., stains=(), memo=None, sun=None):
    L, si, am, tint, s1, s0 = LOOK[look]; L = L if sun is None else unit(sun); o, r, u, f, mm = cam; under = o[2] < 0; n = W * H; k = repr((np.round(o, 4).tolist(), np.round(f, 5).tolist(), np.round(u, 5).tolist(), mm))
    if memo is not None and memo.get("k") == k: D, T0, N0, K0 = memo["g"]
    else:
        D = ((_x / mm)[..., None] * r + (_y / mm)[..., None] * u + f).reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True); D32 = D.astype(np.float32); T0, N0, ok = st.hit(np.broadcast_to(o.astype(np.float32), D32.shape).copy(), D32); T0 = np.where(ok, T0, 1e5).astype(np.float64); N0 = N0.astype(np.float64); N0 /= np.linalg.norm(N0, axis=1, keepdims=True) + 1e-12; N0 *= -np.sign((N0 * D).sum(1, keepdims=True)); K0 = np.where(ok, 1, 0).astype(np.int8)
        if under and st.kind != "1934": q = np.where(D[:, 2] < -1e-4, (-40.2 - o[2]) / np.minimum(D[:, 2], -1e-4), 1e5); b = q < T0; T0[b] = q[b]; N0[b] = (0, 0, 1); K0[b] = 1
        if memo is not None: memo.clear(); memo.update(k=k, g=(D, T0, N0, K0))
    w = np.where(D[:, 2] * (1 if under else -1) > 1e-5, -o[2] / np.where(np.abs(D[:, 2]) < 1e-9, 1e-9, D[:, 2]), 1e5); T, N, K = T0.copy(), N0.copy(), K0.copy(); b = (w < T) & (w > 0); T[b] = w[b]; K[b] = 2; Q, G = pack(props); I = np.full(n, -1, np.int32)
    if len(G): trace(o[None], D, T, Q, G, N, I); K[I >= 0] = 3
    P = o + D * np.minimum(T, 9e4)[:, None]; b = K == 2                       # the water: small moving waves, flatter with distance
    if b.any(): x, y = P[b, 0], P[b, 1]; a = np.clip(18 / np.maximum(T[b], 1), 0, 1) ** .8 * (.055 if not under else .22); gx = np.cos(.55 * x + .3 * y + 1.3 * t) + .6 * np.cos(1.3 * x - .9 * y + 2.1 * t) + .4 * np.cos(2.9 * x + 1.7 * y - 2.6 * t); gy = np.cos(.45 * y - .35 * x + 1.1 * t) + .6 * np.cos(1.5 * y + .8 * x - 1.9 * t) + .4 * np.cos(3.1 * y - 1.9 * x + 2.9 * t); q = np.stack([-a * gx, -a * gy, np.ones_like(x)], 1); N[b] = q / np.linalg.norm(q, axis=1, keepdims=True)
    C = np.full((n, 3), .0); C[K == 1] = .50; C[K == 2] = .30
    for i, g in enumerate(props): C[I == i] = g.col
    glow = np.isin(I, [i for i, g in enumerate(props) if g.glow])
    if len(stains): A = np.array([q[0] for q in stains], float); m = np.nonzero(K == 1)[0]; c = C[m]; paint(P[m], c, A, np.array([q[1] for q in stains], float), np.array([q[2] for q in stains], float)); C[m] = c
    nl = np.clip(N @ L, 0, 1); S = np.zeros(n); m = np.nonzero((nl > 0) & ((K == 1) | (K == 3) | ((K == 2) & (T < 150))) & (T < 400))[0]
    if len(m) and not under:
        S[m] = np.where(st.dark((P[m] + N[m] * .02).astype(np.float32), np.broadcast_to(L.astype(np.float32), (len(m), 3)).copy()), 0, 1); m = m[S[m] > 0]; sh = [g for g in props if g.shadow]
        if sh and len(m): Q2, G2 = pack(sh); q = S[m]; shade(P[m] + N[m] * .03, L, q, Q2, G2); S[m] = q
    else: S[:] = 1
    S[T >= 400] = 1; face = np.clip(-(N * D).sum(1), 0, 1); lit = am * (.55 + .45 * (N[:, 2] * .5 + .5)) + si * nl * S + .16 * face + .06; col = C * lit[:, None] * 1.55
    if (K == 2).any(): b = K == 2; col[b] = (((.42 + .55 * N[b, 0] + .45 * N[b, 1]) if not under else (.46 + .55 * (N[b, 0] + N[b, 1]))) * (.75 + .25 * S[b]))[:, None] * (s0 / .84 if not under else 1)
    col[glow] = C[glow]; sky = s0 + (s1 - s0) * np.clip(D[:, 2] * 2.2, 0, 1) if not under else np.full(n, s0); fog = np.where(K == 0, 1, 1 - np.exp(-(T / (75 if under else 2600)) ** (1.3 if under else 1)))[:, None]; col = col * (1 - fog) + np.broadcast_to(sky[:, None], col.shape) * fog
    z = np.log(np.minimum(T, 5e3)).reshape(H, W); e = np.zeros((H, W)); e[1:-1, 1:-1] = np.maximum(np.abs(z[1:-1, 2:] + z[1:-1, :-2] - 2 * z[1:-1, 1:-1]), np.abs(z[2:, 1:-1] + z[:-2, 1:-1] - 2 * z[1:-1, 1:-1])); NN = N.reshape(H, W, 3); e[1:, 1:] += .035 * np.clip(1 - np.minimum((NN[1:, 1:] * NN[:-1, 1:]).sum(-1), (NN[1:, 1:] * NN[1:, :-1]).sum(-1)) - .25, 0, 1) * (K.reshape(H, W)[1:, 1:] == 1)
    im = np.clip(col.reshape(H, W, 3) * (1 - .5 * np.clip(e * 13, 0, 1)[..., None] * (1 - fog.reshape(H, W, 1))) * tint, 0, 1); return (im * 255).astype(np.uint8)
