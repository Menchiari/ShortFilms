"""Animatic v6, step 2: block actors traced straight into the photoreal plates, with the plate's own camera, depth and sun.
Plain blocks with a face mark (Leonard's rule): RAY red with a dark cap, TEDDY yellow, BRANDT blue. No jointed arms; one straight arm only when a hand does something.
Units: feet on Miss Alma, x from the bow (aft is larger), y starboard, z up. yaw: 0 faces the stern, 90 starboard, 180 the bow, 270 port."""
import numpy as np, json, math, os, subprocess, sys, ctypes, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PDIR = os.path.join(HERE, "..", "_local", "plates_v24"); F = .3048; FPS = 12; W, H = 1280, 536
_so = os.path.join(tempfile.gettempdir(), "sas_tracer_%d.so" % os.getpid()); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", _so, os.path.join(HERE, "tracer.c"), "-lm"], check=True); TR = ctypes.CDLL(_so); os.remove(_so)
COL = dict(RAY=(.62, .075, .055), TEDDY=(.86, .66, .08), BRANDT=(.07, .20, .72), BOY=(.80, .30, .24), FATHER=(.45, .28, .16)); TALL = dict(RAY=5.85, TEDDY=5.65, BRANDT=6.1, BOY=4.1, FATHER=5.9)
P = lambda p: np.array([(p[0] - 24) * F, p[1] * F, p[2] * F], float)
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
ease = lambda k: k * k * (3 - 2 * k)

def key(keys, t):
    """keys: [(t, value tuple), ...]; eased between keys, held outside. Yaw is unwound by the caller's numbers: write 350 -> 370 to go the short way."""
    if t <= keys[0][0]: return np.array(keys[0][1], float)
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t < b: return np.array(u, float) + (np.array(v, float) - np.array(u, float)) * ease((t - a) / (b - a))
    return np.array(keys[-1][1], float)

def man(name, x, y, z, yaw=0, lean=0, roll=0, hy=0, hp=0, sit=0, reach=None, gun=False, col=None, spin=0):
    """Boxes of one figure: (center, axes, half sizes, color). lean: + forward, 90 lies on his face, -90 on his back; sit 0..1 shortens the block to a seated man."""
    c = np.array(col or COL[name]); T = TALL[name] * F; k = T / 1.78; bh = (T - .30 * k) * (1 - .42 * sit); R = Rz(math.radians(yaw)) @ Ry(math.radians(lean)) @ Rx(math.radians(roll)) @ Rz(math.radians(spin)); o = P((x, y, z)); out = []
    def add(R_, p, h, col_): out.append((p, R_, np.array(h) * k, np.array(col_, float)))
    add(R, o + R @ np.array([0, 0, bh / 2]), (.14, .225, bh / 2 / k), c); nk = o + R @ np.array([.01, 0, bh + .02]); Rh = R @ Rz(math.radians(hy)) @ Ry(math.radians(hp))
    add(Rh, nk + Rh @ np.array([0, 0, .135 * k]), (.105, .095, .125), c * .82 + .05); add(Rh, nk + Rh @ np.array([.10, 0, .15]) * k, (.012, .07, .035), (.012, .012, .012))
    if name == "RAY": add(Rh, nk + Rh @ np.array([.035, 0, .275]) * k, (.15, .105, .028), (.10, .018, .015))
    if name == "FATHER": add(Rh, nk + Rh @ np.array([.0, 0, .275]) * k, (.16, .15, .02), (.30, .22, .10))
    if reach is not None:
        s = o + R @ np.array([.05, .20 * k * (-1 if reach[3] < 0 else 1) if len(reach) > 3 else .20 * k, bh - .12]); e = P(reach[:3]); d = e - s; L = np.linalg.norm(d); d = d / max(L, 1e-6); L = min(L, .95 * k); e = s + d * L; up = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([1., 0, 0]); a2 = np.cross(up, d); a2 /= np.linalg.norm(a2); A = np.stack([d, a2, np.cross(d, a2)], 1)
        out.append(((s + e) / 2, A, np.array((L / 2, .042 * k, .042 * k)), c * .9))
        if gun: out.append((e + d * .10, A, np.array((.11, .018, .03)), np.array((.02, .02, .022))))
    return out
def box(p, size, col, yaw=0, pitch=0, roll=0): return [(P(p), Rz(math.radians(yaw)) @ Ry(math.radians(pitch)) @ Rx(math.radians(roll)), np.array(size) * F / 2, np.array(col, float))]

LIGHT = {"Scene": dict(sun=(1.0, .96, .88), amb=(.40, .42, .45)), "SUNSET": dict(sun=(1.15, .55, .25), amb=(.34, .24, .20)), "DUSK": dict(sun=(.55, .42, .30), amb=(.17, .15, .16)), "NIGHT": dict(sun=(.60, .46, .28), amb=(.075, .085, .11)), "UNDERWATER": dict(sun=(.62, .70, .62), amb=(.34, .42, .40))}
class Plate:
    def __init__(s, n, sun=None, gain=1.0, shade=.52):
        q = os.path.join(PDIR, "cams_%s.json" % n); s.c = json.load(open(q if os.path.exists(q) else os.path.join(PDIR, "cams_all.json")))[n]; s.im = np.asarray(Image.open(os.path.join(PDIR, "p_%s.png" % n)).convert("RGB")).astype(np.float32) / 255; s.lin = s.im ** 2.2; s.z = np.load(os.path.join(PDIR, "z_%s.npz" % n))["z"].astype(np.float32)
        m = np.array(s.c["m"]); s.o = m[:3, 3]; s.M = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0); s.f = s.c["lens"] / s.c["sensor"] * W; s.kind = s.c["scene"]; s.gain, s.shade = gain, shade; L = LIGHT[s.kind]; s.sc, s.ac = np.array(L["sun"]) * gain, np.array(L["amb"]) * gain
        d = np.array(sun if sun else {"Scene": (-.83, .33, -.45), "SUNSET": (-.85, .3, -.2), "UNDERWATER": (.1, .1, -1), "DUSK": (-.3, .5, -.7), "NIGHT": (.3, -.45, -.8)}[s.kind], float); s.L = -d / np.linalg.norm(d); s.cast = s.kind in ("Scene", "SUNSET", "NIGHT", "DUSK")
        X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); s.dc = np.stack([(X - W / 2) / s.f, -(Y - H / 2) / s.f, -np.ones_like(X)], -1); s.wp = (s.dc * s.z[..., None]) @ s.M.T + s.o; s.fog = np.median(s.lin[int(H * .2):int(H * .8), :int(W * .2)].reshape(-1, 3), 0)
    def rect(s, bs, pad=2):
        pts = np.concatenate([p + (np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * h) @ R.T for p, R, h, _ in bs]); q = (pts - s.o) @ s.M; 
        if (q[:, 2] > -.05).all(): return None
        zz = np.maximum(-q[:, 2], .05); x, y = q[:, 0] / zz * s.f + W / 2, -q[:, 1] / zz * s.f + H / 2; a, b, c, d = int(max(0, x.min() - pad)), int(min(W, x.max() + pad)), int(max(0, y.min() - pad)), int(min(H, y.max() + pad)); return (a, b, c, d) if b > a and d > c else None
    def hit(s, o, d, bs, normal=True):
        """nearest box along rays; o (3,) or (n,3), d (n,3) -> t, index, normal"""
        d = np.ascontiguousarray(d, np.float64); o = np.ascontiguousarray(o, np.float64); n = len(d); A = np.concatenate([np.concatenate([p, R.ravel(), h]) for p, R, h, _ in bs]).astype(np.float64); T = np.empty(n, np.float32); I = np.empty(n, np.int32); N = np.empty((n, 3), np.float32); v = lambda x: x.ctypes.data_as(ctypes.c_void_p)
        TR.hit(n, v(o), int(o.ndim == 2), v(d), len(bs), v(A), v(T), v(I), v(N) if normal else None, int(not normal)); return T, I, N
    def frame(s, groups, drift=(0, 0, 1)):
        img = s.lin.copy(); bs = [b for g in groups for b in g]
        if bs:
            if s.cast:                                                       # their shadows on the real deck
                ground = s.z < 60; ctr = np.mean([b[0] for b in bs], 0)
                for g in groups:
                    far = [(p - s.L * k, R, h, c) for p, R, h, c in g for k in (0, 1.2, 3.0)]; r = s.rect([(p, np.eye(3), np.full(3, np.linalg.norm(h)), c) for p, R, h, c in far], 6)
                    if not r: continue
                    x0, x1, y0, y1 = r; wp = s.wp[y0:y1:2, x0:x1:2].reshape(-1, 3); gm = ground[y0:y1:2, x0:x1:2].reshape(-1); near = gm & (np.abs((wp - g[0][0])).max(-1) < 4.5); m = np.zeros(len(wp), np.float32)
                    if near.any(): T, I, _ = s.hit(wp[near] + s.L * .02, np.broadcast_to(s.L, (near.sum(), 3)), g, False); m[near] = I >= 0
                    m = m.reshape(len(range(y0, y1, 2)), -1); m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.BILINEAR)).astype(np.float32) / 255; img[y0:y1, x0:x1] *= (1 - (1 - s.shade) * m)[..., None]
            r = s.rect(bs)
            if r:
                x0, x1, y0, y1 = r; acc = np.zeros((y1 - y0, x1 - x0, 4), np.float32); base = s.dc[y0:y1, x0:x1]; zpl = s.z[y0:y1, x0:x1]
                for ox, oy in ((-.25, -.25), (.25, .25), (.25, -.25), (-.25, .25)):
                    dc = base + np.array([ox / s.f, -oy / s.f, 0]); d = (dc @ s.M.T).reshape(-1, 3); T, I, N = s.hit(s.o, d, bs); vis = (I >= 0) & (T < zpl.reshape(-1) + .02)
                    if not vis.any(): continue
                    w = np.where(vis)[0]; C = np.array([b[3] for b in bs])[I[w]]; n = N[w]; dif = np.clip(n @ s.L, 0, 1)[:, None]; sky = (.62 + .38 * n[:, 2:3]); hp = s.o + d[w] * T[w, None]
                    if s.cast: Q, J, _ = s.hit(hp + n * .01, np.broadcast_to(s.L, hp.shape), bs, False); dif = dif * (J < 0)[:, None]
                    rgb = C * (dif * s.sc + sky * s.ac) * 1.25
                    if s.kind == "UNDERWATER": k = np.exp(-T[w, None] / 11); rgb = rgb * k + s.fog * (1 - k)
                    buf = np.zeros((len(d), 4), np.float32); buf[w, :3] = rgb; buf[w, 3] = 1; acc += buf.reshape(acc.shape) / 4
                img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - acc[..., 3:]) + acc[..., :3]
        im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); dx, dy, z = drift; w, h = W / z, H / z; cx, cy = W / 2 + dx, H / 2 + dy; return im.transform((W, H), Image.AFFINE, (w / W, 0, cx - w / 2, 0, h / H, cy - h / 2), Image.BICUBIC)
