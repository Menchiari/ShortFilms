"""Animatic v6, step 4: every shot of draft 16 on Miss Alma, timed, with dialogue. Silent, 1280 x 576, 12 fps staging in a 24 fps file. Never overwrites.
Run: python3 build_animatic_v6.py final           (writes ../../lookbook/animatic/shot-at-sea_animatic_v6.mp4)
     python3 build_animatic_v6.py sheet <out.jpg> <seconds> [SEQ index,index]     (contact sheet to check the staging)"""
import sys, os, tempfile; os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from blocking import *
OUTF = os.path.join(HERE, "..", "..", "lookbook", "animatic", "shot-at-sea_animatic_v6.mp4"); fb = lambda s, b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
WHO = {R: (255, 120, 105), T: (250, 215, 90), B: (130, 170, 255)}; F1, F2, F3 = fb(16), fb(16, False), fb(21)
Plate.at = lambda s, u, v, up=0.: (lambda w: np.array([w[0] / F + 24, w[1] / F, w[2] / F]))(s.o + (s.dc[int(v * H), int(u * W)] * (s.z[int(v * H), int(u * W)] - up * F)) @ s.M.T)
def one(pl, sg, t):
    sid, _, dur, title, fn, dlg, act, opt, dr = sg; k = ease(min(1, max(0, t / dur)))
    if dr[0] == "crane": z = 1.75 - .75 * k; d = (-60 * (1 - k), 150 * (1 - k), z); d = (d[0], min(d[1], (H - H / z) / 2), z)
    else: a, p, z0, z1 = dr; z = z0 + (z1 - z0) * k; mx, my = (W - W / z) / 2, (H - H / z) / 2; d = (max(-mx, min(mx, a * math.sin(2 * math.pi * t / p) * .8)), max(-my, min(my, a * math.sin(2 * math.pi * t / (p * 1.37) + 1))), z)
    if sid == "SH040" and 38.85 < t < 39.6: d = (d[0] + 9 * math.sin(t * 40) * (39.6 - t), d[1] + 12 * math.cos(t * 34) * (39.6 - t), d[2])
    im = pl.frame([g for g in fn(t, pl) if g] if fn else [], d)
    if opt.get("old"): g = np.asarray(im.convert("L")).astype(np.float32)[..., None] / 255; im = Image.fromarray((np.clip((np.asarray(im) / 255 * .35 + g * np.array([1.08, .92, .68]) * .65) * 1.02 + .02, 0, 1) * 255).astype(np.uint8))
    out = Image.new("RGB", (W, H + 40), (10, 13, 15)); out.paste(im, (0, 40)); q = ImageDraw.Draw(out); q.text((18, 11), "%s  %s" % (sid, title), font=F1, fill=(242, 160, 60)); tx = [a for a in act if a[0] <= t]
    if tx: q.text((W - 18, 11), tx[-1][1], font=F2, fill=(205, 210, 210), anchor="ra")
    for a, b, who, line in dlg:
        if a <= t < b:
            w1 = q.textlength(who + "  ", font=F1); w2 = q.textlength(line, font=F3); x = (W - w1 - w2) / 2; Y = H if not opt.get("top") else 78; ov = Image.new("L", out.size, 0); ImageDraw.Draw(ov).rounded_rectangle((x - 14, Y - 12, x + w1 + w2 + 14, Y + 26), 6, fill=150); out.paste(Image.new("RGB", out.size, (0, 0, 0)), (0, 0), ov); q.text((x, Y - 1), who, font=F1, fill=WHO.get(who, (190, 200, 200))); q.text((x + w1, Y - 6), line, font=F3, fill=(255, 255, 255))
    return out
def seg(a):
    i, f, lo, hi = a; sg = SEQ[i]; pl = Plate(sg[1], **{k: v for k, v in sg[7].items() if k not in ("old", "top")}); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H + 40), "-r", str(FPS), "-i", "-", "-r", "24", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", "-threads", "1", f], stdin=subprocess.PIPE)
    for n in range(lo, hi): p.stdin.write(one(pl, sg, n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; return f
def sheet(a): i, ts = a; pl = Plate(SEQ[i][1], **{k: v for k, v in SEQ[i][7].items() if k not in ("old", "top")}); return [one(pl, SEQ[i], t).resize((480, 216)) for t in ts]
if __name__ == "__main__":
    tot = sum(s[2] for s in SEQ)
    if sys.argv[1] == "sheet":
        st = float(sys.argv[3]); idx = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(len(SEQ)); J = [(i, list(np.arange(st / 2, SEQ[i][2], st))) for i in idx]
        with Pool(3) as p: r = [x for y in p.map(sheet, J, 1) for x in y]
        c = 4; s = Image.new("RGB", (c * 484, (len(r) + c - 1) // c * 220)); [s.paste(x, (n % c * 484, n // c * 220)) for n, x in enumerate(r)]; s.save(sys.argv[2], quality=88); print("SHEET", len(r), s.size)
    else:
        if os.path.exists(OUTF): sys.exit("exists: bump the version")
        with tempfile.TemporaryDirectory() as Td:
            J = [(i, "%s/%02d_%03d.mp4" % (Td, i, a), a, min(a + 120, s[2] * FPS)) for i, s in enumerate(SEQ) for a in range(0, s[2] * FPS, 120)]
            with Pool(4) as p:
                for f in p.imap(seg, J): print("SEG", os.path.basename(f), flush=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=%dx%d:r=24:d=2" % (W, H + 40), "-c:v", "libx264", "-pix_fmt", "yuv420p", Td + "/z.mp4"], check=True); open(Td + "/l.txt", "w").write("\n".join("file '%s'" % j[1] for j in J) + "\nfile '%s/z.mp4'" % Td); subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", Td + "/l.txt", "-c", "copy", "-movflags", "+faststart", OUTF], check=True)
        print("DONE", tot, "s")
