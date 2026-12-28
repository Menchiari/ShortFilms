"""Animatic v8 engine: gray7 plus a helm chair that swivels, soft puffs (blood cloud, bubbles) and blood on the lens."""
import gray7
from gray7 import *
CH = np.array((18.95, 0., 0.))
class Set(gray7.Set):
    def __init__(s, kind):
        super().__init__("boat" if kind == "chair" else kind); s.yaw = 0.; s.chair = kind == "chair"
        if s.chair:
            v = np.load(GEO + "/v.npy") / F; v[:, 0] += 24; t = np.load(GEO + "/t.npy"); a, b = np.zeros(len(t), bool), np.ones(len(t), bool); seen = set()
            for q in json.load(open(GEO + "/r.json")):
                k = (q[1], tuple(np.round(q[5:11], 3)))
                if q[2] or HIDE.match(q[0]) or HIDE.match(q[1]) or k in seen or loose(q): b[q[3]:q[4]] = False
                elif re.match(r"(e_)?seat_", q[0]): a[q[3]:q[4]] = True; b[q[3]:q[4]] = False
                seen.add(k)
            s.a, s.b = EmbreeScene(), EmbreeScene(); s.m = [TriangleMesh(s.a, v.astype(np.float32), t[a].astype(np.int32)), TriangleMesh(s.b, v.astype(np.float32), t[b].astype(np.int32))]
    def turn(s, o, d): R = rot(-s.yaw); return ((o - CH) @ R.T + CH).astype(np.float32), (d @ R.T).astype(np.float32)
    def hit(s, o, d):
        if not s.chair: return super().hit(o, d)
        r = s.b.run(o, d, output=True); T, N, K = r["tfar"].copy(), r["Ng"].copy(), r["primID"] >= 0; r = s.a.run(*s.turn(o, d), output=True); m = (r["primID"] >= 0) & (r["tfar"] < T); T[m] = r["tfar"][m]; N[m] = r["Ng"][m] @ rot(s.yaw).T; return T, N, K | m
    def dark(s, o, d):
        if not s.chair: return super().dark(o, d)
        return (s.b.run(o, d, query="OCCLUDED") >= 0) | (s.a.run(*s.turn(o, d), query="OCCLUDED") >= 0)
def puff(im, c, L):                                                           # L: (point, radius in feet, colour, strength)
    a = np.asarray(im).astype(np.float32) / 255
    for p, r, col, k in L:
        v = project(c, p)
        if v is None or k <= 0: continue
        z = (np.array(p) - c[0]) @ c[3]; R_ = r / z * c[4] / 36 * W; x0, x1, y0, y1 = [int(q) for q in (max(0, v[0] - 1.6 * R_), min(W, v[0] + 1.6 * R_ + 1), max(0, v[1] - 1.6 * R_), min(H, v[1] + 1.6 * R_ + 1))]
        if x1 <= x0 or y1 <= y0: continue
        y, x = np.mgrid[y0:y1, x0:x1]; m = (k * np.exp(-2.2 * ((x - v[0]) ** 2 + (y - v[1]) ** 2) / (R_ * R_ + 1e-6)))[..., None]; a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + np.array(col) * m
    return (a * 255).astype(np.uint8)
def lens(im, k):                                                              # blood on the glass, arriving within a few frames, then running a little
    if k <= 0: return im
    a = np.asarray(im).astype(np.float32); y, x = np.mgrid[0:H, 0:W]; r = np.random.RandomState(4); d = np.zeros((H, W), np.float32)
    for i in range(46):
        q = r.rand(5); cx, cy, R_ = W * (.02 + .75 * q[0] ** 1.3), H * q[1], (8 + 95 * q[2] ** 4) * min(1, k * 9 - q[3] * 1.5)
        if R_ > 1: d = np.maximum(d, np.clip((R_ - np.hypot(x - cx + 6 * np.sin(y / 9. + i), (y - cy) * (1 - .25 * q[4]))) / 5, 0, 1)); run_ = 60 * q[2] * max(0, k - .2); d = np.maximum(d, np.clip((R_ * .13 - np.abs(x - cx)) / 3, 0, 1) * (y > cy) * (y < cy + R_ + run_))
    m = (.90 * d)[..., None]; return (a * (1 - m) + np.array((74, 5, 6)) * m).astype(np.uint8)
