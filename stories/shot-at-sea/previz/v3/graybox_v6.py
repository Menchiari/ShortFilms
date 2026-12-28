"""Animatic v6, graybox (Leonard, 2026-12-28): gray boat, one plain shape per character that only says where they are, shot number and timecode burned in. No acting, no limbs.
python3 graybox_v6.py sheet <out.jpg> <seconds> [index,index]   check the staging
python3 graybox_v6.py final                                     lookbook/animatic/shot-at-sea_animatic_v6_graybox.mp4 (never overwritten)
python3 graybox_v6.py frames                                    lookbook/animatic/frames_v6/: the start frame of every shot, and the end frame where the camera moves (finished boat, no text)"""
import sys, os, tempfile; os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import blocking as bk
from blocking import *
OUTD = os.path.join(HERE, "..", "..", "lookbook", "animatic"); fb = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s); FT, FS, FL, FN = fb(26), fb(15), fb(20), fb(16)
Plate.at = lambda s, u, v, up=0.: (lambda w: np.array([w[0] / F + 24, w[1] / F, w[2] / F]))(s.o + (s.dc[int(v * H), int(u * W)] * (s.z[int(v * H), int(u * W)] - up * F)) @ s.M.T)
NAMES = []
def shape(name, x, y, z, yaw=0, lean=0, sit=0, **k):
    """standing, seated or lying block: position only"""
    h = TALL[name] * F * (1 if sit < .25 else .8 if sit < .5 else .62); c = np.array(COL[name], float); o = P((x, y, z)); lying = abs(lean) > 45
    if lying: d = Rz(math.radians(round(yaw / 45) * 45)); p = o + d @ np.array([h / 2 * (1 if lean > 0 else -1), 0, .18]); b = (p, d, np.array((h / 2, .2, .18)), c); top = p + (0, 0, .3)
    else: b = (o + (0, 0, h / 2), np.eye(3), np.array((.2, .2, h / 2)), c); top = o + (0, 0, h + .06)
    NAMES.append((name, top, c)); return [b]
def thing(p, size, col, yaw=0, pitch=0, roll=0): return [(P(p), np.eye(3), np.array(size) * F / 2, np.array(col, float) + (.10 if col == BALE else 0))] if col in (BALE, ORANGE, (.78, .10, .06), (.75, .75, .72), (.6, .6, .58)) else []
_arm = bk.arm
bk.man, bk.box, bk.osc = shape, thing, lambda t, p, a=1., ph=0.: 0.
bk.arm = lambda a, b, col, w=.32: _arm(a, b, col, w) if w in (.20, .24) else []
n = {}; IDS = []
for s in SEQ: n[s[0]] = n.get(s[0], 0) + 1
m = {}
for s in SEQ: m[s[0]] = m.get(s[0], -1) + 1; IDS.append(s[0] + ("ABCDEFG"[m[s[0]]] if n[s[0]] > 1 else ""))
T0 = [sum(s[2] for s in SEQ[:i]) for i in range(len(SEQ))]; WHEN = {"Scene": "DAY", "SUNSET": "SUNSET", "DUSK": "BEFORE DAWN", "NIGHT": "NIGHT", "UNDERWATER": "UNDERWATER"}
def median(z): p = np.pad(z, 2, mode="edge"); return np.median(np.stack([p[a:a + H, b:b + W] for a in range(5) for b in range(5)]), 0)     # takes out the lens-blur speckle
def plate(i, gray=True):
    pl = Plate(SEQ[i][1], **({} if gray else {k: v for k, v in SEQ[i][7].items() if k not in ("old", "top")})); pl.when = "1934" if SEQ[i][0] == "SH095" else WHEN[pl.kind]
    if SEQ[i][1] == "080": pl.when = "DUSK"
    if gray:
        z = np.load(os.path.join(PDIR, "z_%s_f32.npy" % SEQ[i][1])); z = median(z) if SEQ[i][1] in ("035", "080", "100a", "100b", "100c", "110a") else z; w = (pl.dc * z[..., None]) @ pl.M.T; a, b = np.zeros_like(w), np.zeros_like(w); a[:, 1:-1] = w[:, 2:] - w[:, :-2]; b[1:-1] = w[:-2] - w[2:]; nn = np.cross(a, b); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-12
        L = np.array((.35, -.45, .82)); L /= np.linalg.norm(L); g = .20 + .42 * np.clip(nn @ L, 0, 1) + .16 * np.clip(-(nn * ((pl.dc @ pl.M.T))).sum(-1) / np.linalg.norm(pl.dc, axis=-1), 0, 1); lim = 45 if pl.kind == "UNDERWATER" else 200; fade = np.clip(z / lim, 0, 1) ** 1.2; g = g * (1 - fade) + .62 * fade
        lz = np.log(z); e = np.zeros_like(z); e[1:-1, 1:-1] = np.maximum(np.abs(lz[1:-1, 2:] + lz[1:-1, :-2] - 2 * lz[1:-1, 1:-1]), np.abs(lz[2:, 1:-1] + lz[:-2, 1:-1] - 2 * lz[1:-1, 1:-1])); g = g * (1 - .55 * np.clip(e * 14, 0, 1) * (1 - fade)); im = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)); g = np.asarray(im.resize((W * 2 // 3, H * 2 // 3), Image.BOX).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255 * .6 + np.asarray(im).astype(np.float32) / 255 * .4
        pl.lin = np.repeat((g ** 2.2)[..., None], 3, -1).astype(np.float32); pl.kind = "Scene"; pl.cast = pl.when != "UNDERWATER"; pl.L = L; pl.sc, pl.ac, pl.shade = np.array((.55,) * 3), np.array((.42,) * 3), .5
    return pl
def move(sg, t):                                                              # every camera is locked; only the last one cranes
    if sg[8][0] != "crane": return (0, 0, sg[8][2])
    k = ease(min(1, t / sg[2])); z = 1.75 - .75 * k; return (-60 * (1 - k), min(150 * (1 - k), (H - H / z) / 2), z)
def one(pl, i, t, memo={}):
    sg = SEQ[i]; NAMES.clear(); g = [x for x in sg[4](t, pl) if x] if sg[4] else []; d = move(sg, t); key_ = (i, repr(d), repr([np.round(b[0], 3).tolist() + np.round(b[2], 3).tolist() for x in g for b in x]))
    if memo.get("k") != key_: memo["k"], memo["im"] = key_, pl.frame(g, d)
    out = Image.new("RGB", (W, H + 52), (12, 12, 12)); out.paste(memo["im"], (0, 52)); q = ImageDraw.Draw(out); tt = T0[i] + t; f = int(round(tt * 24)); q.text((16, 10), IDS[i], font=FT, fill=(255, 170, 60)); x = 16 + q.textlength(IDS[i], font=FT) + 18
    q.text((x, 18), "%s  |  %s" % (sg[3], pl.when), font=FS, fill=(190, 190, 190)); q.text((W - 16, 10), "%02d:%02d:%02d" % (f // 1440, f // 24 % 60, f % 24), font=FT, fill=(255, 255, 255), anchor="ra"); ac = [a for a in sg[6] if a[0] <= t]
    if ac: q.text((W - 190, 18), ac[-1][1], font=FS, fill=(190, 190, 190), anchor="ra")
    for nm, p, c in NAMES:
        v = (p - pl.o) @ pl.M
        if v[2] > -.2: continue
        X, Y = (v[0] / -v[2] * pl.f - d[0]) * d[2] + W / 2, (v[1] / v[2] * pl.f - d[1]) * d[2] + H / 2
        if -40 < X < W + 40 and -260 < Y < H: q.text((min(max(X, 45), W - 45), max(Y, 24) + 50), nm, font=FN, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="ms")
    for a, b, who, line in sg[5]:
        if a <= t < b: s = "%s:  %s" % (who, line); wd = q.textlength(s, font=FL) / 2; Y = H + 22 if not sg[7].get("top") else 100; q.rectangle((W / 2 - wd - 10, Y - 6, W / 2 + wd + 10, Y + 28), fill=(0, 0, 0)); q.text((W / 2 - wd, Y), s, font=FL, fill=(255, 255, 255))
    return out
def seg(a):
    i, f = a; pl = plate(i); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H + 52), "-r", "12", "-i", "-", "-r", "24", "-c:v", "libx264", "-crf", "21", "-preset", "fast", "-pix_fmt", "yuv420p", "-threads", "1", f], stdin=subprocess.PIPE)
    for k in range(SEQ[i][2] * 12): p.stdin.write(one(pl, i, k / 12).tobytes())
    p.stdin.close(); assert p.wait() == 0; return i
def sheet(a): pl = plate(a[0]); return [one(pl, a[0], t).resize((480, 220)) for t in a[1]]
def still(i):
    pl = plate(i, False); o = []
    for nm, t in [("start", 0)] + ([("end", SEQ[i][2])] if SEQ[i][8][0] == "crane" else []):
        f = os.path.join(OUTD, "frames_v6", "%s_%s.png" % (IDS[i], nm)); assert not os.path.exists(f), f; pl.frame([x for x in SEQ[i][4](t, pl) if x] if SEQ[i][4] else [], move(SEQ[i], t)).save(f); o.append(f)
    return o
if __name__ == "__main__":
    mode = sys.argv[1]
    with Pool(4) as P4:
        if mode == "sheet":
            st = float(sys.argv[3]); ix = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(len(SEQ)); r = [x for y in P4.map(sheet, [(i, list(np.arange(0 if st > 90 else st / 2, SEQ[i][2], st))) for i in ix], 1) for x in y]
            s = Image.new("RGB", (4 * 484, (len(r) + 3) // 4 * 224)); [s.paste(x, (k % 4 * 484, k // 4 * 224)) for k, x in enumerate(r)]; s.save(sys.argv[2], quality=88); print("SHEET", len(r))
        elif mode == "frames": os.makedirs(os.path.join(OUTD, "frames_v6"), exist_ok=True); print(sum(P4.map(still, range(len(SEQ)), 1), []))
        else:
            out = os.path.join(OUTD, "shot-at-sea_animatic_v6_graybox.mp4"); assert not os.path.exists(out), "exists: bump the version"
            with tempfile.TemporaryDirectory() as Td:
                J = [(i, "%s/%02d.mp4" % (Td, i)) for i in range(len(SEQ))]
                for i in P4.imap_unordered(seg, sorted(J, key=lambda j: -SEQ[j[0]][2])): print("SEG", IDS[i], flush=True)
                open(Td + "/l.txt", "w").write("\n".join("file '%s'" % j[1] for j in J)); subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", Td + "/l.txt", "-c", "copy", "-movflags", "+faststart", out], check=True)
            print("DONE", sum(s[2] for s in SEQ))
