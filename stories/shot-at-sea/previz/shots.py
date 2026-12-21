"""Shot at Sea previz, part 2: the eleven shots.
Run: blender -b set.blend -P shots.py -- SH040 <out_dir> [sheet]
To look at a shot in Blender: blender set.blend -P shots.py -- SH040 . open
Renders one shot (clean, no text) to <out_dir>/SH040.mp4, or with 'sheet' a few stills for checking.
Coordinates: metres, waterline z=0, bow toward -x, starboard +y. Deck heights: foredeck 1.6, side deck 1.25,
cockpit 0.62, flybridge 2.75, swim platform 0.23, salon floor 0.55."""
import bpy, math, sys
from mathutils import Vector, Euler, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = ARGS[0], ARGS[1]
SHEET = len(ARGS) > 2 and ARGS[2] == "sheet"
OPEN = len(ARGS) > 2 and ARGS[2] == "open"  # build the shot in the Blender window, no render
FPS = 24
S = bpy.context.scene
D = bpy.data
OB = D.objects
CK, FB, PL, SD, FD, SAL = 0.62, 2.75, 0.23, 1.25, 1.6, 0.55
H = {"RAY": 1.78, "TEDDY": 1.72, "BRANDT": 1.85}
R, T, B = "RAY", "TEDDY", "BRANDT"


def F(t):
    return int(round(t * FPS)) + 1


# ---------- rig ----------
cam = OB.new("CAM", D.cameras.new("CAM")); S.collection.objects.link(cam); S.camera = cam
cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.clip_start = 0.03; cam.data.clip_end = 5000
aim = OB.new("AIM", None); S.collection.objects.link(aim)
tc = cam.constraints.new("TRACK_TO"); tc.target = aim; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"


def C(t, pos, target, lens=35):
    cam.location = pos; cam.keyframe_insert("location", frame=F(t))
    aim.location = target; aim.keyframe_insert("location", frame=F(t))
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=F(t))


POSES = {  # rx, ry, scale z, lift, yaw offset
    "stand": (0, 0, 1, 0, 0), "crouch": (0, 0, 0.62, 0, 0), "sit": (0, 0, 0.72, 0, 0),
    "kneel": (0, 0, 0.6, 0, 0), "lean": (0, -0.45, 1, 0, 0), "fall": (0, -1.0, 1, 0, 0),
    "down": (0, -math.pi / 2, 1, 0.2, 0), "up": (0, math.pi / 2, 1, 0.2, math.pi),
    "slump": (0, -0.25, 0.72, 0, 0),
}


def yaw(f):
    return math.atan2(-f[1], -f[0])


def pose_mat(pos, f, pose):
    rx, ry, sz, lift, yo = POSES[pose]
    return Matrix.LocRotScale(Vector(pos) + Vector((0, 0, lift)), Euler((rx, ry, yaw(f) + yo)), Vector((1, 1, sz)))


def A(name, t, pos, f=(-1, 0), pose="stand", carry=()):
    """Actor: feet at pos, facing direction f (x, y), a pose; props in carry are keyed at the hand."""
    o = OB[name]; rx, ry, sz, lift, yo = POSES[pose]
    o.location = Vector(pos) + Vector((0, 0, lift)); o.rotation_euler = (rx, ry, yaw(f) + yo); o.scale = (1, 1, sz)
    for p in ("location", "rotation_euler", "scale"):
        o.keyframe_insert(p, frame=F(t))
    hand = pose_mat(pos, f, pose) @ Vector((-0.45, 0, H[name] - 0.55))
    for i, pr in enumerate(carry):
        P(pr, t, hand + Vector((0, 0, 0.06 * i)))


def head(name, pos, pose="stand"):
    return pose_mat(pos, (-1, 0), pose) @ Vector((0, 0, H[name] - 0.12)) if pose not in ("down", "up") else Vector(pos) + Vector((0, 0, 0.35))


def P(name, t, pos, rot=None):
    o = OB[name]; o.location = pos; o.keyframe_insert("location", frame=F(t))
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=F(t))


def V(name, t, on):
    """Show or hide an object (or an actor and its children) from time t."""
    o = OB[name]
    for x in [o] + list(o.children):
        x.hide_render = not on; x.keyframe_insert("hide_render", frame=F(t))


def flash(name, t, pos, dur=0.12):
    P(name, t - 0.05, pos); V(name, t - 0.05, False); V(name, t, True); V(name, t + dur, False)


def blink(name, t0, t1, every=2.0, on=0.25):
    t = t0
    while t < t1:
        V(name, t, True); V(name, t + on, False); t += every


# ---------- environment: tint per time of day, underwater by camera depth ----------
ENV = {"day": ((1, 1, 1), (0.55, 0.72, 0.88)), "afternoon": ((1, 0.9, 0.75), (0.8, 0.72, 0.55)),
       "red": ((0.95, 0.5, 0.38), (0.85, 0.35, 0.2)), "dusk": ((0.55, 0.55, 0.7), (0.2, 0.2, 0.34)),
       "night": ((0.2, 0.23, 0.32), (0.01, 0.012, 0.025)), "salon": ((0.95, 0.85, 0.7), (0.3, 0.3, 0.3))}
GLOW = {"farlight", "navred", "navgreen", "screen", "wake", "strobe", "flash", "reddot", "porthole", "trail"}
ORIG = {m.name: tuple(m.diffuse_color) for m in D.materials}
ENVKEYS = []


def env(t, name):
    ENVKEYS.append((t, name))


def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def apply_env(scene, *_):
    t = (scene.frame_current - 1) / FPS
    ks = sorted(ENVKEYS)
    a = [k for k in ks if k[0] <= t] or ks[:1]; b = [k for k in ks if k[0] > t] or ks[-1:]
    a, b = a[-1], b[0]
    k = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
    mul = lerp(ENV[a[1]][0], ENV[b[1]][0], k); sky = lerp(ENV[a[1]][1], ENV[b[1]][1], k)
    z = [fc for fc in cam.animation_data.action.fcurves if fc.data_path == 'location' and fc.array_index == 2][0].evaluate(scene.frame_current)
    under = z < -0.03; depth = min(1.0, max(0.0, -z / 14))
    for m in D.materials:
        if m.name not in ORIG: continue
        c = ORIG[m.name][:3]
        if m.name not in GLOW:
            c = tuple(x * y for x, y in zip(c, mul))
            if under:
                c = lerp(c, (0.08, 0.36, 0.4), 0.3 + 0.3 * depth)
        m.diffuse_color = (*c, 1)
    scene.world.color = tuple(x * y for x, y in zip((0.22, 0.5, 0.55), mul)) if under else sky


# ---------- shot setup helpers ----------
def setup(dur, sets):
    S.frame_start, S.frame_end = 1, int(dur * FPS)
    for n in ("BOAT", "SEA", "UNDERWATER", "SALON", "FAR"):
        D.collections[n].hide_render = n not in sets
    for o in D.collections["PROPS"].objects:
        V(o.name, 0, False)
    for n in (R, T, B):
        V(n, 0, False)


def cast(*names):
    for n in names: V(n, 0, True)


def props(*names):
    for n in names: V(n, 0, True)


SHOTS = {}


def shot(f):
    SHOTS[f.__name__.upper()] = f; return f


# =====================================================================================
@shot
def sh010():  # The drop. Beginning: the pulse in the dark. Middle: the cargo climbs into the light. End: one small boat.
    setup(40, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    sx, sy = 7.6, 3.2
    cast(R, T, B); props("cinder_block", "strobe", "tracker", "bale0", "bale1", "bale2", "knife")
    P("cinder_block", 0, (sx, sy, -12.0)); P("tracker", 0, (sx + 0.55, sy - 0.1, -12.17))
    P("strobe", 0, (sx + 0.5, sy - 0.35, -12.16)); V("strobe", 0, False); blink("strobe", 0.5, 40)
    bz = [-11.55, -11.05, -10.55]
    for i, (x, y, z1, t0, t1, t2, dx, dy) in enumerate([(7.3, 2.6, -0.2, 13, 27, 29, 5.2, 1.6), (7.4, 2.9, -0.2, 14, 30, 32, 5.3, 0.6),
                                                         (7.5, 3.1, -0.15, 16, 33, 36, 4.6, 1.2)]):
        n = f"bale{i}"
        P(n, 0, (sx, sy, bz[i]), (0, 0, 0.1 * i)); P(n, t0, (sx, sy, bz[i]), (0, 0, 0.1 * i))
        P(n, t1, (x, y, z1), (0.3, 0.2, 2.4 + i)); P(n, t2, (dx, dy, CK + 0.25), (0, 0, 2.6 + i))
    A(B, 0, (sx - 1.2, sy + 0.5, -11.7), (1, -0.4), "down"); A(B, 8, (sx - 0.8, sy + 0.3, -11.6), (1, -0.4), "down")
    P("knife", 8, (sx - 0.3, sy + 0.15, -11.2)); P("knife", 10, (sx - 0.2, sy + 0.1, -11.0)); P("knife", 12, (sx - 0.3, sy + 0.15, -11.2))
    A(B, 16, (sx - 0.9, sy + 0.4, -11.5), (1, -0.4), "down"); A(B, 40, (sx - 1.5, sy + 1.0, -9.0), (0.3, -1), "up")
    P("knife", 16, (sx - 0.6, sy + 0.3, -11.3)); P("knife", 40, (sx - 1.3, sy + 0.9, -8.8))
    A(R, 0, (5.6, 2.0, CK), (1, 0.3)); A(R, 26, (5.8, 2.0, CK), (1, 0.4), "crouch"); A(R, 30, (5.5, 1.6, CK), (1, 0.4)); A(R, 40, (5.6, 1.8, CK), (1, 0.6), "crouch")
    A(T, 0, (6.9, 2.4, PL), (0.2, 1), "kneel"); A(T, 40, (6.9, 2.5, PL), (0.3, 1), "kneel")
    C(0, (sx + 1.7, sy - 1.3, -11.55), (sx + 0.5, sy - 0.35, -12.1), 40)
    C(8, (sx + 1.9, sy - 1.7, -11.2), (sx, sy, -11.2), 35)
    C(16, (sx + 2.3, sy - 1.9, -10.6), (sx, sy, -10.4), 35)
    C(28, (sx + 2.4, sy - 2.0, -1.6), (7.5, 3.1, -3.4), 32)
    C(32, (10.6, 0.8, -0.005), (6.0, 1.5, -0.005), 30)
    C(40, (44, 15, -0.005), (3, 0.5, -0.005), 35)


@shot
def sh020():  # Wreck divers. Beginning: the easy lie. Middle: what he is carrying. End: he turns the world off.
    setup(37, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T); props("bale0", "stain")
    rp = (-1.0, 1.55, FB); hd = head(R, rp)
    A(R, 0, rp, (-0.6, -1)); A(R, 18, rp, (-0.6, -1)); A(R, 26, rp, (-1, 0.1)); A(R, 32, rp, (-1, -0.3)); A(R, 37, rp, (-0.2, -1))
    A(T, 0, (-1.5, 2.15, SD), (-1, 0)); A(T, 20, (-3.6, 1.5, FD), (-1, -0.4), "crouch"); A(T, 25, (-3.6, 1.5, FD), (-1, -0.6), "crouch"); A(T, 37, (-3.2, 1.9, SD + 0.05), (1, 0))
    P("bale0", 0, (-1.0, 2.4, SD + 0.9)); P("bale0", 19, (-3.3, 1.6, FD + 0.6)); P("bale0", 22, (-4.6, 0.5, FD + 0.25), (0, 0.15, 0.4))
    P("stain", 0, (-4.6, 0.5, FD + 0.01)); OB["stain"].scale = (0.05, 0.05, 1); OB["stain"].keyframe_insert("scale", frame=F(22))
    OB["stain"].scale = (1, 1, 1); OB["stain"].keyframe_insert("scale", frame=F(30)); V("stain", 22, True)
    C(0, (hd.x - 0.6, hd.y - 1.6, hd.z + 0.05), hd, 45)
    C(18, (hd.x - 0.7, hd.y - 1.55, hd.z + 0.1), hd, 42)
    C(24, (hd.x + 0.6, hd.y + 0.55, hd.z + 0.45), (-4.5, 0.6, FD + 0.2), 35)
    C(29, (hd.x + 0.55, hd.y + 0.5, hd.z + 0.4), (-4.5, 0.6, FD), 45)
    C(33, (hd.x - 0.55, hd.y - 1.3, hd.z + 0.05), hd, 50)
    C(37, (hd.x - 0.5, hd.y - 1.15, hd.z), hd, 55)


@shot
def sh030():  # The plan. Beginning: the host above, the meal below. Middle: the price of a man. End: the friendly voice.
    setup(62, {"SALON"}); env(0, "salon")
    cast(T, B); props("pistol", "envelope")
    A(B, 0, (1.55, -1.65, SAL), (0, 1), "sit"); A(B, 62, (1.55, -1.65, SAL), (0, 1), "sit")
    P("pistol", 0, (1.45, -1.25, SAL + 0.85)); P("pistol", 34, (1.45, -1.25, SAL + 0.85)); P("pistol", 36, (1.4, -1.2, SAL + 0.95))
    P("envelope", 0, (1.1, -0.95, SAL + 0.76))
    A(T, 0, (0.5, 1.45, SAL), (0, 1)); A(T, 12, (0.5, 1.45, SAL), (0.2, -1)); A(T, 22, (0.6, 1.2, SAL), (0.4, -1))
    A(T, 30, (0.75, -0.3, SAL), (0.5, -1)); A(T, 44, (0.8, -0.45, SAL), (0.3, -1)); A(T, 50, (0.8, -0.45, SAL), (0.3, -1))
    A(T, 53, (0.8, -0.45, SAL), (0.6, -0.3)); A(T, 58, (2.25, -0.85, SAL), (1, 0)); A(T, 62, (2.3, -0.85, SAL), (0.6, 0.6))
    th = head(T, (2.3, -0.85, SAL))
    C(0, (1.15, -0.2, 1.5), (1.0, 0.25, 2.7), 24)
    C(9, (1.2, -0.05, 1.75), (1.25, -1.1, 1.3), 28)
    for i, a in enumerate((200, 165, 125, 85, 50)):
        r = math.radians(a)
        C(14 + i * 9, (1.1 + 1.5 * math.cos(r), -0.2 + 1.5 * math.sin(r), 1.55), (1.15, -0.9, 1.25), 28)
    C(56, (0.9, -0.2, 1.8), th, 32)
    C(62, (1.2, -0.35, 1.9), th, 40)


@shot
def sh040():  # The count. Beginning: a habit. Middle: a man embarrassed by money. End: the boat hides him.
    setup(92, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, T, B); props("keys_float", "envelope", "pistol")
    for i in range(12): V(f"bill{i}", 0, False)
    # Ray: helm, keys, ladder, side deck, the count, the shot, over the rail, under
    A(R, 0, (-0.35, -0.2, FB), (-1, 0), carry=["keys_float"]); A(R, 6, (-0.35, -0.2, FB), (-1, 0.3), carry=["keys_float"])
    P("keys_float", 9, (-0.15, 0.1, FB + 0.9)); V("keys_float", 9.5, False)
    A(R, 11, (-0.2, -0.1, FB), (1, 0.4)); A(R, 13, (2.4, 1.35, FB), (1, 0))
    A(R, 14, (3.1, 1.4, FB - 0.2), (-1, 0)); A(R, 18, (3.15, 1.4, CK), (-1, 0)); A(R, 19, (3.4, 1.95, CK), (-0.3, 1))
    A(R, 20, (2.6, 2.15, SD - 0.1), (-1, 0)); A(R, 23, (-2.6, 2.05, SD + 0.05), (-1, -0.1)); A(R, 25, (-4.2, 1.0, FD), (-1, -0.6))
    A(R, 26, (-4.2, 1.0, FD), (-1.2, -0.8), carry=["envelope"]); A(R, 44, (-4.2, 1.0, FD), (-1.2, -0.75), carry=["envelope"])
    A(R, 47, (-4.2, 1.0, FD), (-1.2, -0.85), carry=["envelope"]); A(R, 57, (-4.2, 1.0, FD), (-1.2, -0.8), carry=["envelope"])
    A(R, 59, (-4.2, 1.0, FD), (-0.6, -1)); A(R, 60.5, (-4.1, 1.1, FD), (1, 0.4), carry=["envelope"])
    A(R, 62, (-4.05, 1.4, FD), (0.6, 1), "lean"); A(R, 65, (-4.0, 1.9, FD - 0.2), (0.2, 1), "lean")
    A(R, 66.5, (-4.0, 2.4, 1.5), (0, 1), "fall"); A(R, 68, (-4.0, 3.0, -0.4), (0, 1), "down"); V("envelope", 66.5, False)
    A(R, 71, (-4.1, 3.2, -1.8), (0, 1), "up"); A(R, 80, (-4.0, 3.1, -1.7), (0.3, 1), "up")
    A(R, 84, (-3.6, 2.6, -1.9), (0.3, -1), "down"); A(R, 92, (-3.1, 1.9, -1.5), (0.3, -1), "down")
    # Teddy: waiting with the envelope, steps out of the way
    A(T, 0, (-5.4, 0.2, FD), (1, 0.3)); A(T, 24, (-5.4, 0.2, FD), (1.2, 0.8), carry=["envelope"])
    P("envelope", 0, (-5.0, 0.35, FD + 1.15)); A(T, 26, (-5.4, 0.2, FD), (1.2, 0.8)); A(T, 55, (-5.4, 0.25, FD), (1.2, 0.8))
    A(T, 57.5, (-5.4, 1.4, FD - 0.2), (1, -0.3)); A(T, 92, (-5.4, 1.4, FD - 0.2), (1, 0.5))
    # Brandt: out of the side door, ten feet, then four; then at the rail
    A(B, 0, (-0.2, 1.6, CK), (0, 1)); A(B, 31, (-0.2, 1.6, CK), (0, 1), carry=["pistol"]); A(B, 33, (-0.2, 2.15, SD), (-1, 0), carry=["pistol"])
    A(B, 45, (-1.2, 2.1, SD), (-1, -0.2), carry=["pistol"]); A(B, 54, (-3.1, 1.7, SD + 0.1), (-1, -0.4), carry=["pistol"])
    A(B, 59, (-3.2, 1.6, SD + 0.1), (-1, -0.5), carry=["pistol"]); A(B, 61, (-3.3, 1.55, SD + 0.1), (-0.8, -0.6), carry=["pistol"])
    A(B, 66, (-3.7, 1.8, SD + 0.15), (0, 1), carry=["pistol"]); A(B, 70, (-3.9, 2.05, SD + 0.15), (0, 1), "lean", carry=["pistol"])
    A(B, 80, (-3.9, 2.05, SD + 0.15), (0, 1), "lean", carry=["pistol"]); A(B, 92, (-3.4, 1.9, SD + 0.15), (1, 0.4), carry=["pistol"])
    flash("muzzle", 61.0, (-3.75, 1.3, FD + 1.1)); flash("muzzle", 75.0, (-3.9, 2.55, FD + 0.9))
    V("bullet_trail", 0, False); P("bullet_trail", 75.0, (-4.0, 3.05, -0.75)); V("bullet_trail", 75.0, True); V("bullet_trail", 75.6, False)
    import random; random.seed(7)
    for i in range(12):
        n = f"bill{i}"; V(n, 66.5, True)
        P(n, 66.5, (-4.0, 2.3, FD + 1.0), (0, 0, 0))
        P(n, 67.4, (-4.0 + random.uniform(-1.2, 1.2), 2.8 + random.uniform(-0.2, 1.0), FD + random.uniform(0.8, 1.8)), (1, 2, 1))
        P(n, 69.5, (-4.0 + random.uniform(-1.8, 1.8), 3.2 + random.uniform(-0.3, 1.8), 0.012), (0, 0, random.uniform(0, 3)))
        P(n, 92, (-4.0 + random.uniform(-2.5, 2.5), 3.6 + random.uniform(-0.3, 2.5), 0.012), (0, 0, random.uniform(0, 3)))
    rk = Vector((-0.35, -0.2, FB + 1.25))
    C(0, (-1.3, -1.2, FB + 1.55), rk + Vector((-0.45, 0, -0.25)), 35)
    C(10, (0.6, -0.9, FB + 1.65), (0.3, 0.3, FB + 1.1), 30)
    C(14, (5.2, 3.6, 2.6), (3.1, 1.4, 2.6), 30)
    C(18, (2.6, 4.2, 2.7), (2.6, 2.1, 2.3), 30)
    C(23, (-1.6, 4.4, 3.0), (-2.6, 2.0, 2.6), 30)
    C(26, (-6.6, -1.4, 3.1), (-3.6, 1.3, 2.9), 28)
    rh = head(R, (-4.2, 1.0, FD))
    C(40, (-6.3, -1.1, 3.15), (-3.7, 1.3, 2.95), 30)
    C(56, (-5.5, -0.6, 3.25), rh, 45)
    C(60, (-5.45, -0.55, 3.25), rh + Vector((0.2, 0.2, 0)), 42)
    C(64, (-5.3, -0.2, 3.4), (-3.9, 2.0, 2.4), 30)
    C(67, (-4.8, 0.9, 3.6), (-4.0, 2.9, 0.5), 28)
    C(69, (-4.3, 4.2, 1.4), (-4.0, 3.0, -0.3), 28)
    C(71.5, (-4.4, 3.9, -3.0), (-3.95, 2.2, 2.0), 24)
    C(80, (-4.5, 3.95, -3.1), (-3.9, 2.2, 2.0), 24)
    C(86, (-3.4, 4.4, -2.4), (-3.3, 2.0, -1.3), 28)
    C(92, (-3.2, 3.9, -2.3), (-3.0, 1.2, -1.0), 28)


@shot
def sh050():  # The keys came up. Beginning: one breath at a time. Middle: two terrified men a foot apart. End: the diver looks up.
    setup(112, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, T, B); props("keys_float", "pistol", "store_tag", "muzzle")
    rp = (6.8, 0.42, -1.62)
    A(R, 0, rp, (1, 0)); A(R, 60, rp, (1, 0)); A(R, 63, (7.6, 0.55, -1.55), (1, 0.3))
    A(R, 75, (7.7, 0.6, -1.55), (1, 0.3)); A(R, 80, (7.55, 0.9, -3.0), (0.2, 1)); A(R, 102, (7.6, 0.9, -3.0), (0.2, 1))
    A(R, 112, (7.6, 0.7, -1.9), (0.2, 1))
    P("keys_float", 0, (6.95, 0.55, -0.6)); P("keys_float", 4, (6.95, 0.6, -0.25)); P("keys_float", 6, (6.9, 0.55, -0.55))
    P("keys_float", 50, (6.9, 0.55, -0.55)); P("keys_float", 52, (7.0, 0.6, 0.0)); P("keys_float", 56, (7.7, 0.75, 0.0))
    P("keys_float", 112, (8.6, 1.3, 0.0))
    # Brandt on the flybridge at the torn panel, then down, then into the water
    A(B, 0, (-0.5, 0.0, FB), (-1, 0), "crouch"); flash("muzzle", 18, (-0.75, 0.0, FB + 0.4), 0.1)
    A(B, 20, (-0.3, 0.2, FB), (1, 0)); A(B, 23, (2.4, 1.35, FB), (1, 0)); A(B, 26, (3.15, 1.4, CK), (-1, 0))
    A(B, 30, (5.6, -0.9, CK), (1, 0)); A(B, 33, (6.9, -1.1, PL), (1, 0)); A(B, 35, (7.8, -1.3, -1.2), (1, 0), "down")
    A(B, 40, (12, -3, -4), (1, -0.4), "down"); A(B, 45, (16, -2, -6), (1, 0.2), "down"); A(B, 50, (11, -1, -4), (-1, 0.3), "down")
    A(B, 58, (10, 2, -10), (-0.3, 1), "down"); A(B, 105, (10.5, 2.5, -11.6), (-1, -0.5), "down"); A(B, 112, (10.3, 2.3, -9.8), (-1, -0.5), "up")
    bub = [(12, -3), (16, -2), (11, -1), (8.5, -0.5)]
    for i in range(8):
        n = f"bubble{i}"; V(n, 36 + i * 0.6, True); V(n, 60, False)
        P(n, 36, (7.9, -1.3, 0.01)); P(n, 42 + i * 0.3, (12 + i * 0.3, -3 + i * 0.2, 0.01))
        P(n, 47, (16 - i * 0.2, -2, 0.01)); P(n, 53, (8.8 + i * 0.2, -0.4 + i * 0.1, 0.01))
    # Teddy: platform, the ladder, the reach, the water
    A(T, 0, (5.4, -0.6, CK), (1, 0)); A(T, 22, (5.6, -0.4, CK), (1, 0), carry=["pistol"])
    A(T, 26, (6.75, 0.85, PL), (1, -0.3), "kneel", carry=["pistol"]); A(T, 50, (6.75, 0.85, PL), (1, -0.5), "kneel", carry=["pistol"])
    A(T, 54, (6.75, 0.85, PL), (1, 0), "kneel"); A(T, 57, (6.5, 0.75, PL), (1, 0), "down"); A(T, 62, (6.5, 0.75, PL), (1, 0), "down")
    P("pistol", 54, (6.6, 0.3, PL + 0.03)); P("pistol", 112, (6.6, 0.3, PL + 0.03))
    A(T, 64, (7.9, 0.6, -1.4), (-1, 0)); A(T, 75, (7.95, 0.55, -1.45), (-1, 0.1)); A(T, 80, (7.95, 0.75, -3.0), (-0.2, -1))
    A(T, 96, (8.0, 0.8, -3.0), (-0.2, -1)); A(T, 101, (8.0, 0.75, -3.3), (-0.2, -1), "up"); A(T, 112, (8.4, 1.4, -11.7), (-0.2, -1), "up")
    P("store_tag", 0, (8.0, 0.7, -2.0)); P("store_tag", 88, (7.8, 0.8, -1.4)); P("store_tag", 100, (7.75, 0.8, -0.6)); V("store_tag", 88, True)
    rh = Vector((6.8, 0.42, 0.06))
    C(0, (7.75, 1.05, 0.03), rh, 38)
    C(11, (7.65, 0.95, 0.04), rh, 45)
    C(17, (9.0, 1.6, 0.6), (4.0, 0.0, 2.6), 28)
    C(23, (8.9, 1.5, 0.55), (5.3, 0.0, 1.0), 30)
    C(30, (7.75, 1.05, 0.04), (6.75, 0.6, 0.35), 30)
    C(36, (7.7, 1.0, 0.03), (6.8, 0.5, 0.25), 32)
    C(40, (8.2, 1.3, -0.4), (12, -2.0, 0.0), 30)
    C(49, (8.2, 1.3, -0.4), (10, -0.8, 0.0), 30)
    C(52, (8.9, 1.2, 0.08), (7.2, 0.65, 0.15), 35)
    C(62, (9.4, 1.6, 0.1), (7.4, 0.7, 0.1), 32)
    C(70, (9.6, 2.0, 0.1), (7.8, 0.6, 0.1), 35)
    C(78, (9.1, 1.6, -1.2), (7.8, 0.75, -1.5), 35)
    C(88, (8.6, 2.1, -1.45), (7.8, 0.85, -1.45), 50)
    C(100, (8.7, 2.2, -1.5), (7.8, 0.85, -1.4), 55)
    C(106, (9.6, 2.4, -3.2), (8.2, 1.2, -8.0), 30)
    C(112, (11.8, 4.4, -7.4), (9.6, 2.0, -11.0), 28)


@shot
def sh060():  # Two shots. Beginning: a hand finds a gun. Middle: the second shot is a choice. End: a laugh he cannot stop.
    setup(60, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, B); props("pistol", "knife", "keys_float", "hundred")
    A(R, 0, (7.0, -3.3, -0.4), (0, 1), "down"); A(R, 5, (7.0, -2.6, 0.08), (0, 1), "down"); A(R, 9, (7.0, -2.6, 0.08), (0.3, 1), "down")
    A(R, 18, (7.0, -2.5, 0.08), (0.3, 1), "down"); A(R, 26, (7.1, -1.0, 0.08), (0.3, 1), "down"); A(R, 36, (7.1, -1.0, 0.08), (0.3, 1), "down")
    A(R, 40, (6.75, -1.6, 0.08), (0, 1), "up"); A(R, 60, (6.75, -1.6, 0.08), (0, 1), "up")
    for k, t in enumerate(range(42, 52)):
        OB[R].scale = (1, 1, 1.0 + (0.04 if k % 2 else -0.03)); OB[R].keyframe_insert("scale", frame=F(t + 0.5))
    P("pistol", 0, (6.75, -0.5, PL + 0.03)); P("pistol", 6, (6.75, -0.5, PL + 0.03)); P("pistol", 7.5, (7.1, -0.55, PL + 0.2))
    P("pistol", 18, (7.2, -0.5, PL + 0.2)); P("pistol", 26, (7.4, 0.95, PL + 0.25)); P("pistol", 38, (7.3, 0.9, PL + 0.1))
    P("pistol", 41, (6.75, -0.45, PL + 0.45)); P("pistol", 60, (6.75, -0.45, PL + 0.45))
    A(B, 0, (7.55, 1.45, -3.5), (-1, -0.2)); A(B, 8, (7.55, 1.45, -1.9), (-1, -0.2)); A(B, 10, (7.5, 1.45, -1.1), (-0.3, -1), carry=["knife"])
    A(B, 10.6, (7.5, 1.45, -1.15), (-0.3, -1), "lean"); A(B, 30, (7.55, 1.45, -1.35), (-0.3, -1), "lean"); A(B, 36, (7.6, 1.5, -1.4), (-0.3, -1), "lean")
    A(B, 40, (8.8, 2.5, -2.6), (0, 1), "down"); A(B, 60, (9.4, 3.0, -4), (0, 1), "down")
    P("knife", 10.7, (7.5, 1.0, 0.3)); P("knife", 12, (7.6, 1.1, -1.5)); V("knife", 13, False)
    for i in range(6):
        V(f"bubble{i}", 6.5, True); V(f"bubble{i}", 10, False); P(f"bubble{i}", 6.5, (7.55 + 0.15 * (i % 3), 1.35 + 0.12 * i, 0.01))
    flash("muzzle", 10.5, (7.25, -0.2, 0.5)); flash("muzzle", 27, (7.45, 1.15, 0.45))
    V("hundred", 0, True); P("hundred", 0, (7.0, -1.0, PL + 0.01)); P("hundred", 53, (7.0, -1.0, PL + 0.01)); P("hundred", 55, (6.75, -0.9, PL + 0.45)); V("hundred", 55.5, False)
    P("keys_float", 0, (7.7, -1.2, 0.0)); P("keys_float", 56, (7.6, -1.0, 0.0)); P("keys_float", 58.5, (6.95, -0.7, PL + 0.5))
    C(0, (8.3, -4.8, 0.8), (7.25, 1.2, 0.3), 28)
    C(8, (8.3, -4.7, 0.8), (7.3, 1.3, 0.35), 28)
    C(18, (8.25, -4.3, 0.78), (7.35, 1.3, 0.35), 30)
    C(28, (8.2, -3.5, 0.75), (7.45, 1.3, 0.35), 32)
    C(38, (8.2, -3.3, 0.75), (7.0, 0.3, 0.3), 30)
    C(46, (7.65, 0.95, 0.55), (6.75, 0.0, 0.35), 32)
    C(60, (7.55, 0.85, 0.55), (6.75, 0.05, 0.35), 38)


@shot
def sh070():  # The shadow. Beginning: he reaches his own deck. Middle: time passes over him. End: he tears himself free.
    setup(35, {"BOAT", "SEA"}); env(0, "day"); env(10, "day"); env(22, "afternoon"); env(35, "afternoon")
    cast(R); props("transom_door_open")
    A(R, 0, (7.3, -0.85, PL), (-1, 0), "down"); A(R, 4, (5.8, -0.6, CK), (-1, 0.3), "down"); A(R, 6, (5.0, 0.45, CK), (-1, -0.2), "crouch")
    A(R, 7.5, (5.0, 0.5, CK), (-1, -0.4), "stand"); A(R, 9, (5.1, 0.7, CK), (-1, -0.2), "down"); A(R, 28, (5.1, 0.7, CK), (-1, -0.2), "down")
    A(R, 30, (5.1, 0.7, CK), (-1, -0.1), "down"); A(R, 31, (5.15, 0.7, CK + 0.05), (-1, -0.3), "down"); A(R, 32, (5.1, 0.7, CK), (-1, 0), "down")
    A(R, 35, (5.6, 0.7, CK), (-1, 0), "slump")
    P("transom_door_open", 0, (6.2, -0.85, CK + 0.4)); V("transom_door_open", 0, False); V("transom_door_open", 1, True)
    OB["transom_door"].hide_render = False; OB["transom_door"].keyframe_insert("hide_render", frame=F(0))
    OB["transom_door"].hide_render = True; OB["transom_door"].keyframe_insert("hide_render", frame=F(1))
    P("chair_shadow", 0, (4.6, 0.85, CK + 0.012)); P("chair_shadow", 10, (4.6, 0.85, CK + 0.012)); P("chair_shadow", 22, (4.5, 1.75, CK + 0.012))
    P("chair_shadow", 35, (4.5, 1.8, CK + 0.012)); V("chair_shadow", 0, True)
    C(0, (4.6, 0.25, 13), (4.6, 0.26, 0.6), 38)
    C(28, (4.6, 0.25, 13), (4.6, 0.26, 0.6), 38)
    C(35, (4.9, 0.6, 4.2), (5.1, 0.62, 0.6), 38)


@shot
def sh080():  # The towel. Beginning: the empty table. Middle: he dresses his own wound. End: he eats the sandwich he made for them.
    setup(47, {"SALON"}); env(0, "salon")
    cast(R)
    A(R, 0, (3.3, -0.85, SAL), (-1, 0), "down"); A(R, 4, (2.3, -0.4, SAL), (-1, 0.5), "down"); A(R, 6, (2.05, 1.0, SAL), (-0.1, 1), "sit")
    A(R, 10, (2.05, 1.0, SAL), (-0.4, -1), "sit"); A(R, 13, (1.3, -1.6, SAL), (0, 1), "sit"); A(R, 18, (1.3, -1.6, SAL), (0, 1), "sit")
    A(R, 20, (1.3, -1.7, SAL), (0.2, 1), "slump"); A(R, 24, (1.3, -1.7, SAL), (0.2, 1), "slump"); A(R, 26, (1.3, -1.6, SAL), (0, 1), "sit")
    A(R, 47, (1.3, -1.6, SAL), (0, 1), "sit")
    P("towel", 0, (1.15, -0.78, SAL + 0.76)); P("towel", 12, (1.15, -0.78, SAL + 0.76)); P("towel", 15, (1.35, -1.3, SAL + 0.5))
    P("sandwich0", 0, (0.95, -1.17, SAL + 0.78)); P("sandwich0", 36, (0.95, -1.17, SAL + 0.78)); P("sandwich0", 38, (1.3, -1.45, SAL + 1.15))
    V("sandwich0", 0, True); V("sandwich0", 46, False)
    rh = head(R, (1.3, -1.6, SAL), "sit")
    C(0, (-0.35, 0.95, 1.7), (1.4, -0.9, 1.15), 26)
    C(36, (-0.35, 0.95, 1.7), (1.4, -0.9, 1.15), 26)
    C(47, (0.55, -0.35, rh.z + 0.05), rh, 40)


@shot
def sh090():  # Eight rungs. Beginning: the leg refuses. Middle: the rope catches him. End: under the sky.
    setup(75, {"BOAT", "SEA"}); env(0, "afternoon"); env(42, "afternoon"); env(46, "red"); env(75, "red")
    cast(R); props("rope_coil")
    lx, ly = 3.15, 1.38
    rung = lambda k: CK + k * (FB - CK) / 8.6
    A(R, 0, (lx + 0.3, ly, CK), (-1, 0), "crouch"); A(R, 4, (lx, ly, CK), (-1, 0)); A(R, 6, (lx, ly, rung(1)), (-1, 0)); A(R, 8, (lx, ly, rung(2)), (-1, 0))
    A(R, 10, (lx + 0.1, ly, CK), (-1, 0), "slump"); A(R, 15, (lx + 0.2, ly, CK), (-1, 0), "sit")
    A(R, 17, (lx + 0.2, ly, CK), (1, 0.2), "sit"); A(R, 20, (5.4, 1.6, CK), (1, 0.1), "crouch"); A(R, 24, (lx + 0.25, ly + 0.1, CK), (-1, 0), "crouch")
    A(R, 30, (lx, ly, CK), (-1, 0)); A(R, 34, (lx, ly, rung(1)), (-1, 0)); A(R, 38, (lx, ly, rung(2)), (-1, 0))
    A(R, 41, (lx, ly, rung(3)), (-1, 0)); A(R, 43, (lx + 0.15, ly, rung(3) - 0.15), (-1, 0), "fall"); A(R, 46, (lx + 0.15, ly, rung(3) - 0.15), (-1, 0), "fall")
    A(R, 48, (lx, ly, rung(3)), (-1, 0)); A(R, 51, (lx, ly, rung(4)), (-1, 0)); A(R, 54, (lx, ly, rung(5)), (-1, 0))
    A(R, 58, (lx, ly, rung(6)), (-1, 0), "lean"); A(R, 61, (lx, ly, rung(7)), (-1, 0)); A(R, 65, (lx, ly, rung(8)), (-1, 0))
    A(R, 68, (2.6, ly, FB), (-1, 0), "down"); A(R, 71, (2.55, ly, FB), (-1, -0.3), "up"); A(R, 75, (2.55, ly, FB), (-1, -0.3), "up")
    P("rope_coil", 0, (5.8, 1.75, CK + 0.06)); P("rope_coil", 20, (5.8, 1.75, CK + 0.06)); P("rope_coil", 24, (lx + 0.4, ly + 0.3, CK + 0.06))
    rh6 = Vector((lx, ly, rung(6) + 1.65))
    C(0, (6.1, 2.2, 1.45), (2.9, 1.1, 2.6), 20)
    C(50, (6.1, 2.2, 1.45), (2.9, 1.1, 2.6), 20)
    C(56, (3.05, 2.6, rh6.z), rh6, 45)
    C(61, (3.05, 2.55, rh6.z + 0.1), rh6, 45)
    C(66, (6.1, 2.2, 1.45), (2.9, 1.1, 2.6), 20)
    C(69, (6.1, 2.2, 1.5), (2.9, 1.1, 2.7), 20)
    C(75, (5.2, 2.6, 6.2), (2.3, 1.2, 2.9), 26)


@shot
def sh100():  # Wires. Beginning: nothing. Middle: the engines catch. End: home, and his head on the wheel.
    setup(40, {"BOAT", "SEA"}); env(0, "dusk")
    cast(R)
    A(R, 0, (0.2, -0.2, FB), (-1, 0), "sit"); A(R, 6, (0.2, -0.2, FB), (-1, 0), "sit"); A(R, 9, (-0.35, -0.05, FB), (-1, 0), "crouch")
    A(R, 17, (-0.35, -0.05, FB), (-1, 0), "crouch"); A(R, 20, (0.2, -0.2, FB), (-1, 0.2), "sit"); A(R, 32, (0.2, -0.2, FB), (-1, -0.4), "sit")
    A(R, 35, (0.2, -0.2, FB), (-1, 0), "sit"); A(R, 38, (0.15, -0.2, FB), (-1, 0), "slump"); A(R, 40, (0.15, -0.2, FB), (-1, 0), "slump")
    C(0, (1.6, 0.75, 4.6), (-0.9, 0.0, 3.8), 30)
    C(14, (1.35, 0.6, 4.55), (-0.75, -0.1, 3.4), 32)
    C(28, (1.1, 0.5, 4.5), (-0.9, 0.35, 3.95), 36)
    C(40, (0.9, 0.45, 4.45), (-0.9, 0.3, 3.95), 40)


@shot
def sh110():  # One. Beginning: the glowing wake behind him. Middle: one person on board. End: two lights, and he runs at them.
    setup(62, {"BOAT", "SEA", "FAR"}); env(0, "night")
    cast(R); props("wake", "bale0", "bale1", "bale2", "strobe", "pistol", "nav_red", "nav_green")
    P("wake", 0, (6.3, 0, 0))
    for i, p in enumerate([(4.4, 0.5), (4.4, -0.4), (5.2, 0.05)]):
        P(f"bale{i}", 0, (p[0], p[1], CK + 0.25), (0, 0, 0.3 * i))
    P("strobe", 0, (4.4, 0.5, CK + 0.55)); V("strobe", 0, False); blink("strobe", 0.3, 62)
    V("nav_red", 0, False); V("nav_green", 0, False); V("nav_red", 35, True); V("nav_green", 35, True)
    P("nav_red", 0, (-5.6, -1.6, 1.9)); P("nav_green", 0, (-5.6, 1.6, 1.9))
    A(R, 0, (0.2, -0.2, FB), (-1, 0), "slump"); A(R, 10, (0.2, -0.2, FB), (-1, 0), "slump"); A(R, 12, (0.2, -0.2, FB), (-1, 0), "sit")
    A(R, 15, (0.2, -0.2, FB), (1, 0.4), "sit"); A(R, 20, (0.2, -0.2, FB), (-1, 0), "sit"); A(R, 25, (0.2, -0.2, FB), (1, -0.2), "sit")
    A(R, 32, (0.2, -0.2, FB), (1, -0.25), "sit"); A(R, 34, (0.2, -0.2, FB), (-1, 0), "sit"); A(R, 62, (0.2, -0.2, FB), (-1, 0), "sit")
    P("pistol", 0, (0.0, -0.35, FB + 1.0)); P("pistol", 48, (0.0, -0.35, FB + 1.0)); P("pistol", 50, (0.35, 0.2, FB + 0.58))
    for i, y in enumerate((-9, 9)):
        P(f"far_hull{i}", 0, (-560 - 15 * i, y, 0)); P(f"far_hull{i}", 62, (-430 - 15 * i, y, 0))
        P(f"far_light{i}", 0, (-560 - 15 * i, y, 4.2)); P(f"far_light{i}", 62, (-430 - 15 * i, y, 4.2))
    for i in range(2): OB[f"far_light{i}"].scale = (1.6, 1.6, 1.6)
    root = OB["BOAT_ROOT"]; OB[R].parent = root
    for nm in ("bale0", "bale1", "bale2", "strobe", "pistol", "nav_red", "nav_green"):
        OB[nm].parent = root
    root.rotation_euler = (0, 0, 0); root.keyframe_insert("rotation_euler", frame=F(54))
    root.rotation_euler = (0, math.radians(4), 0); root.keyframe_insert("rotation_euler", frame=F(61))
    rh = head(R, (0.2, -0.2, FB), "sit")
    C(0, (26, 0.5, 0.45), (6, 0, 1.6), 30)
    C(10, (9.5, 2.3, 2.3), (1.0, 0, 3.6), 30)
    C(18, (2.2, 1.8, 5.0), rh, 32)
    C(24, (-0.55, 1.1, 4.35), rh, 42)
    C(34, (-0.6, 1.05, 4.35), rh, 45)
    C(40, (-0.3, 0.35, 4.25), (-60, 0, 3.0), 35)
    C(48, (-0.35, 0.35, 4.25), (-60, 0, 3.0), 35)
    C(53, (0.6, 0.3, 6.5), (-150, 0, -3), 32)
    C(62, (16, 0, 9.5), (-150, 0, -6), 30)


# ---------- extra objects some shots need ----------
def extra():
    def b(name, lo, hi, rgb, col="PROPS"):
        me = D.meshes.new(name); import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); D.collections[col].objects.link(o); lo, hi = Vector(lo), Vector(hi)
        o.scale = hi - lo; o.location = (lo + hi) / 2
        m = D.materials.get(name) or D.materials.new(name); m.diffuse_color = (*rgb, 1); o.data.materials.append(m)
        ORIG[m.name] = (*rgb, 1)
    b("chair_shadow", (-0.35, -0.35, 0), (0.35, 0.35, 0.004), (0.2, 0.2, 0.22))
    b("transom_door_open", (-0.35, -0.05, -0.37), (0.35, 0.05, 0.37), (0.35, 0.25, 0.15))


extra()
SHOTS[SHOT]()
for o in list(OB):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER" if o.name in ("CAM", "AIM") else ("CONSTANT" if fc.data_path == "hide_render" else "LINEAR")
bpy.app.handlers.frame_change_pre.append(apply_env)

S.render.engine = "BLENDER_WORKBENCH"
sh = S.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_backface_culling = True; sh.show_cavity = False
S.display.render_aa = "FXAA"
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1344, 576, 100
S.render.fps = FPS
if OPEN:
    S.frame_set(1)
elif SHEET:
    S.render.image_settings.file_format = "JPEG"
    n = 8
    for i in range(n):
        f = 1 + int((S.frame_end - 1) * i / (n - 1))
        S.frame_set(f); apply_env(S)
        S.render.filepath = f"{OUT}/{SHOT}_sheet_{i}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.render.image_settings.file_format = "FFMPEG"
    S.render.ffmpeg.format = "MPEG4"; S.render.ffmpeg.codec = "H264"; S.render.ffmpeg.constant_rate_factor = "HIGH"
    S.render.filepath = f"{OUT}/{SHOT}.mp4"
    bpy.ops.render.render(animation=True)
