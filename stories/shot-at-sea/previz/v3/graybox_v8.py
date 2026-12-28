"""Animatic v8 of Shot at Sea (draft 18), graybox with blobs. Needs previz/_local/geo_v24 (export_geo.py, no rendering) and: pip install embreex numba scipy
python3 graybox_v8.py sheet <out.jpg> <shot,shot|all> <frames per shot>     check the staging
python3 graybox_v8.py jumps <shot,shot|all>                                 largest move of any shape between two frames, in feet
python3 graybox_v8.py final                                                 lookbook/animatic/shot-at-sea_animatic_v8_graybox.mp4 (never overwritten)
python3 graybox_v8.py frames                                                lookbook/animatic/frames_v8/: start frame of every shot, end frame where the camera moves"""
import sys, subprocess, tempfile
from multiprocessing import Pool
from shots8 import *; import gray7, gray8
from PIL import Image, ImageDraw, ImageFont
OUTD = os.path.join(HERE, "..", "..", "lookbook", "animatic"); fb = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s); FT, FS, FL, FN = fb(26), fb(14), fb(20), fb(16); SHOTS = ALT if os.environ.get("ALT") else SHOTS; IDS = [s[0] for s in SHOTS]; T0 = [sum(s[3] for s in SHOTS[:i]) for i in range(len(SHOTS))]; SETS = {}; _ = [gray8.Set]
def run(i, t, memo, text=True):
    s = SHOTS[i]; r = gray7.staged(s[5], t, s[3]); lab = list(gray7.LABEL); st = SETS.get(s[4]) or SETS.setdefault(s[4], gray8.Set(s[4])); x = r[4] if len(r) > 4 else {}
    if x.get("chair", 0) != st.yaw: st.yaw = x.get("chair", 0); memo.clear()
    im = Image.fromarray(gray8.lens(gray8.puff(gray7.frame(st, r[0], r[1], s[2], t, r[2], memo, r[3] if len(r) > 3 else None), r[0], x.get("puffs", [])), x.get("lens", 0)))
    if not text: return im
    o = Image.new("RGB", (W, H + 52), (12, 12, 12)); o.paste(im, (0, 52)); q = ImageDraw.Draw(o); f = int(round((T0[i] + t) * 24)); q.text((16, 10), s[0], font=FT, fill=(255, 170, 60)); x = 16 + q.textlength(s[0], font=FT) + 16; q.text((x, 18), "%s  |  %s" % (s[1], "DAY" if s[4] == "1934" else "NOON" if s[0][:5] == "SH080" else "MORNING TO NOON" if s[0] == "SH070A" else "MORNING" if s[2] == "INSIDE" else s[2]), font=FS, fill=(190, 190, 190)); q.text((W - 16, 10), "%02d:%02d:%02d" % (f // 1440, f // 24 % 60, f % 24), font=FT, fill=(255, 255, 255), anchor="ra")
    a = [a for a in s[7] if a[0] <= t][-1][1]; q.text((W - 180, 18), a, font=FS, fill=(205, 205, 205), anchor="ra")
    for nm, p in lab:
        v = gray7.project(r[0], p)
        if v and -20 < v[0] < W + 20 and -30 < v[1] < H + 10: q.text((min(max(v[0], 45), W - 45), max(v[1], 22) + 50), nm, font=FN, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="ms")
    for a, b, who_, line in s[6]:
        if a <= t < b: z = "%s:  %s" % (who_, line); w = q.textlength(z, font=FL) / 2; q.rectangle((W / 2 - w - 10, H + 14, W / 2 + w + 10, H + 46), fill=(0, 0, 0)); q.text((W / 2 - w, H + 18), z, font=FL, fill=(255, 255, 255))
    return o
def part(a):
    i, f0, f1, out = a; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H + 52), "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", "-threads", "1", out + ".tmp.mp4"], stdin=subprocess.PIPE); m = {}
    for f in range(f0, f1): p.stdin.write(run(i, f / 24, m).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out); return i, f0
def cell(a): m = {}; return run(a[0], a[1], m).resize((480, 220), Image.LANCZOS)
def jump(i):
    s = SHOTS[i]; n = int(round(s[3] * 24)); old = None; w = []
    for f in range(n):
        r = gray7.staged(s[5], f / 24, s[3]); h = {a[0]: np.array(a[1]) for a in gray7.LABEL}; h.update({g.who + ' hand %d' % j: e for g in r[1] if hasattr(g, 'ends') for j, e in enumerate(g.ends)}); h["CAMERA"] = r[0][0]; h["LOOK"] = r[0][3] * 10
        if old: w += [(np.linalg.norm(h[k] - old[k]), k, round(f / 24, 2)) for k in h if k in old]
        old = h
    return s[0], [(round(float(a), 2), k, t) for a, k, t in sorted(w, key=lambda q: -q[0])[:3]]
def speed(i):                                                                 # how fast the camera turns and travels, at most
    s = SHOTS[i]; C = [s[5](k / 6)[0] for k in range(int(s[3] * 6))]; a = [(math.degrees(math.acos(min(1, p[3] @ q[3]))) * 6, k / 6) for k, (p, q) in enumerate(zip(C, C[1:]))]; v = [np.linalg.norm(p[0] - q[0]) * 6 for p, q in zip(C, C[1:])]; return s[0], "turn %.0f deg/s at %.1f s" % max(a), "travel %.1f ft/s" % max(v)
def ends(i):
    s = SHOTS[i]; o = []
    for t in (0, s[3] - 1 / 24): gray7.staged(s[5], t, s[3]); o.append({n: np.round(p, 1).tolist() for n, p in gray7.LABEL})
    return s[0], o
def moves(i): s = SHOTS[i]; a, b = s[5](0)[0], s[5](s[3] - 1 / 24)[0]; return np.linalg.norm(a[0] - b[0]) > .6 or a[3] @ b[3] < .996
def still(a):
    i, nm, t = a; f = os.path.join(OUTD, "frames_v8", "%s_%s.png" % (IDS[i], nm)); assert not os.path.exists(f), f; run(i, t, {}, False).save(f); return f
if __name__ == "__main__":
    mode = sys.argv[1]; pick = lambda a: range(len(SHOTS)) if a == "all" else [IDS.index(x) for x in a.split(",")]
    for k in {SHOTS[i][4] for i in (pick(sys.argv[3]) if mode == "sheet" else [] if mode in ("jumps", "speed", "chain") else range(len(SHOTS)))}: SETS[k] = gray8.Set(k)      # loaded once, shared by the workers
    with Pool(4) as P4:
        if mode == "sheet":
            n = int(sys.argv[4]); J = [(i, SHOTS[i][3] * (k + (.0 if n > 1 else .5)) / max(1, n - .05)) for i in pick(sys.argv[3]) for k in range(n)]; r = P4.map(cell, J, 1); c = 4; s = Image.new("RGB", (c * 484, (len(r) + c - 1) // c * 224)); [s.paste(x, (k % c * 484, k // c * 224)) for k, x in enumerate(r)]; s.save(sys.argv[2], quality=88); print("SHEET", len(r))
        elif mode == "speed": [print(*x) for x in P4.map(speed, range(len(SHOTS)))]
        elif mode == "chain":
            for n, (a, b) in P4.map(ends, range(len(SHOTS))): print(n, "\n   start", a, "\n   end  ", b)
        elif mode == "jumps": [print(*x) for x in P4.map(jump, pick(sys.argv[2]), 1)]
        elif mode == "frames": os.makedirs(os.path.join(OUTD, "frames_v8"), exist_ok=True); J = [(i, "start", 0) for i in range(len(SHOTS))] + [(i, "end", SHOTS[i][3] - 1 / 24) for i in range(len(SHOTS)) if moves(i)]; print("FRAMES", len(P4.map(still, J, 1)))
        else:
            out = os.path.join(OUTD, "shot-at-sea_animatic_v8_graybox.mp4" if not os.environ.get("ALT") else "shot-at-sea_SH030_coverage_v8b.mp4"); assert not os.path.exists(out), "exists: bump the version"
            with (tempfile.TemporaryDirectory() if not os.environ.get("PARTS") else __import__("contextlib").nullcontext(os.environ["PARTS"])) as Td:      # PARTS=<folder>: keep the finished parts and go on from them
                J = [(i, f, min(f + 72, int(round(s[3] * 24))), "%s/%02d_%04d.mp4" % (Td, i, f)) for i, s in enumerate(SHOTS) for f in range(0, int(round(s[3] * 24)), 72)]
                for n, _ in enumerate(P4.imap_unordered(part, [j for j in J if not os.path.exists(j[3])])): print("PART", n + 1, len(J), flush=True)
                open(Td + "/l.txt", "w").write("\n".join("file '%s'" % j[3] for j in J)); subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", Td + "/l.txt", "-c", "copy", "-movflags", "+faststart", out], check=True)
            print("DONE", sum(s[3] for s in SHOTS))
