"""Shot at Sea previz v2: the eleven shots, staged like a 35mm film of the late 1970s.
Run: blender -b set_v2.blend -P shots_v2.py -- SH040 <out_dir> [sheet|open]
Rules of this version: the camera is a heavy 35mm rig. It is bolted to the boat (the sea and horizon rock
against it), on a tripod on the sea floor, or held still by a diver. It pans, tilts and zooms on eased moves;
it does not fly. The actors move to the lens. Hidden joins between setups only at the listed seams.
Everything that floats, falls, rises or sinks follows a physical law, keyed frame by frame.
Cast colors: RAY red (with a dark red cap), TEDDY yellow, BRANDT blue. Faces point the way the nose points."""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Euler, Matrix, Quaternion

ARGS = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = ARGS[0], ARGS[1]
MODE = ARGS[2] if len(ARGS) > 2 else "render"
FPS = 24
S = bpy.context.scene
D = bpy.data
OB = D.objects
CK, FB, PL, SD, FD, SAL = 0.62, 2.75, 0.23, 1.25, 1.6, 0.55
R, T, B = "RAY", "TEDDY", "BRANDT"
HGT = {R: 1.78, T: 1.72, B: 1.86}
LEG = {k: v * 0.52 for k, v in HGT.items()}
rad = math.radians
random.seed(11)


def F(t):
    return int(round(t * FPS)) + 1


def frange(t0, t1, step=1 / FPS):
    n = int(round((t1 - t0) / step))
    return [t0 + i * step for i in range(n + 1)]


# ---------- cameras: one object per setup, switched by timeline markers ----------
SETUPS = []


def camera(name, t_start, parent=None):
    c = OB.new(name, D.cameras.new(name)); S.collection.objects.link(c)
    c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 36; c.data.clip_start = 0.05; c.data.clip_end = 6000
    a = OB.new(name + "_aim", None); S.collection.objects.link(a)
    if parent:
        c.parent = OB[parent]; a.parent = OB[parent]
    tc = c.constraints.new("TRACK_TO"); tc.target = a; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    m = S.timeline_markers.new(name, frame=F(t_start)); m.camera = c
    SETUPS.append((t_start, c))
    return c


def C(c, t, pos, aim, lens):
    """Key a camera: mount position, the point it looks at (pan and tilt), and the focal length (zoom)."""
    c.location = pos; c.keyframe_insert("location", frame=F(t))
    a = OB[c.name + "_aim"]; a.location = aim; a.keyframe_insert("location", frame=F(t))
    c.data.lens = lens; c.data.keyframe_insert("lens", frame=F(t))


# ---------- the cast: poses on a simple joint rig ----------
P_ = dict(hz=0, hx=0, hy=0, sp=0, spx=0, nk=0, aL=0.07, aR=0.07, aLx=0.08, aRx=-0.08, lL=0, lR=0, yo=0)


def pose(**k):
    p = dict(P_); p.update(k); return p


POSES = {
    "stand": pose(), "count": pose(sp=rad(-10), nk=rad(-20), aL=rad(55), aR=rad(65), aLx=-0.15, aRx=0.15),
    "aim": pose(aR=rad(88), aRx=0.25), "swing": pose(sp=rad(-12), aR=rad(130), aRx=-0.6),
    "reach_up": pose(aR=rad(165)), "reach_down": pose(sp=rad(-45), aR=rad(60), aL=rad(60)),
    "mic": pose(aR=rad(95), aRx=0.5, nk=rad(-5)), "look_down": pose(nk=rad(-30)), "look_up": pose(nk=rad(35), aL=rad(20), aLx=0.6),
    "sit": pose(hz=-1, lL=rad(80), lR=rad(80)), "slump": pose(hz=-1, lL=rad(75), lR=rad(70), sp=rad(-30), nk=rad(-25), aL=0.2, aR=0.2),
    "eat": pose(hz=-1, lL=rad(80), lR=rad(80), sp=rad(-12), aR=rad(150), aRx=0.55, aL=rad(50)),
    "crouch": pose(hz=-0.45, sp=rad(-35), lL=rad(55), lR=rad(55), aL=rad(40), aR=rad(40)),
    "kneel": pose(hz=-2, lL=rad(-90), lR=rad(-90), sp=rad(-10)),
    "kneel_reach": pose(hz=-2, lL=rad(-90), lR=rad(-90), sp=rad(-40), aR=rad(70), aL=rad(20)),
    "prone": pose(hz=-3, hy=rad(-90), aL=rad(150), aR=rad(150), nk=rad(40)),
    "crawl": pose(hz=-4, hy=rad(-90), aL=rad(95), aR=rad(115), lL=rad(-20), nk=rad(45)),
    "prone_aim": pose(hz=-3, hy=rad(-90), aL=rad(95), aR=rad(170), nk=rad(50)),
    "prone_reach": pose(hz=-3, hy=rad(-90), aL=rad(100), aR=rad(95), nk=rad(20)),
    "supine": pose(hz=-3, hy=rad(90), yo=math.pi, aL=rad(10), aR=rad(25)),
    "supine_laugh": pose(hz=-3, hy=rad(90), yo=math.pi, aL=rad(40), aR=rad(70), aRx=0.4, sp=rad(10), nk=rad(15)),
    "tread": pose(aL=rad(70), aR=rad(70), aLx=1.1, aRx=-1.1, lL=rad(15), lR=rad(-10)),
    "cling": pose(aR=rad(125), aL=rad(60), lL=rad(20), nk=rad(25)),
    "swim": pose(hz=-3, hy=rad(-80), aL=rad(165), aR=rad(165), nk=rad(30)),
    "drown": pose(hz=-3, hy=rad(70), yo=math.pi, aL=rad(110), aR=rad(110), aLx=1.2, aRx=-1.2, lL=rad(20)),
    "fall": pose(hy=rad(55), yo=math.pi, aL=rad(150), aR=rad(130), lL=rad(30)),
    "hit": pose(sp=rad(-20), aL=rad(40), aR=rad(110), lR=rad(25)),
    "hang": pose(sp=rad(18), nk=rad(-35), aL=rad(10), aR=rad(20), lL=rad(10)),
    "climb": pose(aL=rad(150), aR=rad(120), lL=rad(45)), "climb2": pose(aL=rad(120), aR=rad(150), lR=rad(45)),
    "hand_hip": pose(aL=rad(15), aLx=0.6, nk=rad(30)),
    # a scuba flutter kick: body leaning into the climb, arms in, legs alternating from the hip
    "fin_a": pose(hy=rad(-45), aL=rad(15), aR=rad(25), lL=rad(2), lR=rad(-24), nk=rad(35)),
    "fin_b": pose(hy=rad(-45), aL=rad(15), aR=rad(25), lL=rad(-24), lR=rad(2), nk=rad(35)),
    # hovering flat beside the work: the left hand holds the line, only the right forearm saws
    "cut_a": pose(hz=-3, hy=rad(-78), nk=rad(40), aL=rad(122), aLx=-0.02, aR=rad(115), aRx=-0.08, lL=rad(3), lR=rad(-3)),
    "cut_b": pose(hz=-3, hy=rad(-78), nk=rad(40), aL=rad(122), aLx=-0.02, aR=rad(119), aRx=-0.08, lL=rad(3), lR=rad(-3)),
}
JOINTS = ("hip", "spine", "neck", "armL", "armR", "legL", "legR")


def yaw(f):
    return math.atan2(-f[1], -f[0])


def A(n, t, pos, f=(-1, 0), p="stand", ease=True):
    """Actor n at time t: feet at pos, facing direction f, in pose p."""
    q = POSES[p]; o = OB[n]; leg = LEG[n]
    hz = q["hz"]
    if hz == -1: hz = 0.5 - leg            # sitting: hips at seat height
    elif hz == -2: hz = 0.5 - leg          # kneeling
    elif hz == -3: hz = 0.13 - leg         # lying
    elif hz == -4: hz = 0.42 - leg         # crawling
    o.location = pos; o.rotation_euler = (0, 0, yaw(f) + q["yo"])
    o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    hip = OB[n + "_hip"]; hip.location = (0, 0, leg + hz); hip.rotation_euler = (q["hx"], q["hy"], 0)
    sp = OB[n + "_spine"]; sp.rotation_euler = (q["spx"], q["sp"], 0)
    nk = OB[n + "_neck"]; nk.rotation_euler = (0, q["nk"], 0)
    OB[n + "_armL"].rotation_euler = (q["aLx"], q["aL"], 0); OB[n + "_armR"].rotation_euler = (q["aRx"], q["aR"], 0)
    OB[n + "_legL"].rotation_euler = (0, q["lL"], 0); OB[n + "_legR"].rotation_euler = (0, q["lR"], 0)
    hip.keyframe_insert("location", frame=F(t))
    for j in JOINTS:
        OB[f"{n}_{j}"].keyframe_insert("rotation_euler", frame=F(t))


def walk(n, t0, t1, step=0.55, arms=True):
    """Leg and arm swing between two actor keys (the keys at t0 and t1 set where he starts and stops)."""
    k = 0; t = t0 + step / 2
    while t < t1 - step / 3:
        s = 1 if k % 2 else -1
        OB[n + "_legL"].rotation_euler = (0, s * rad(24), 0); OB[n + "_legR"].rotation_euler = (0, -s * rad(24), 0)
        OB[n + "_legL"].keyframe_insert("rotation_euler", frame=F(t)); OB[n + "_legR"].keyframe_insert("rotation_euler", frame=F(t))
        if arms:
            OB[n + "_armL"].rotation_euler = (0.08, -s * rad(18), 0); OB[n + "_armR"].rotation_euler = (-0.08, s * rad(18), 0)
            OB[n + "_armL"].keyframe_insert("rotation_euler", frame=F(t)); OB[n + "_armR"].keyframe_insert("rotation_euler", frame=F(t))
        t += step; k += 1


def path_actor(n, t0, t1, fn, f_fn, p):
    """Actor carried along a physical path: fn(dt) gives the feet position, f_fn(dt) the facing."""
    for t in frange(t0, t1, 2 / FPS):
        A(n, t, fn(t - t0), f_fn(t - t0), p)


# ---------- props, visibility, holding ----------
def P(name, t, pos, rot=None):
    o = OB[name]; o.location = pos; o.keyframe_insert("location", frame=F(t))
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=F(t))


def V(name, t, on):
    o = OB[name]
    for x in [o] + list(o.children_recursive):
        x.hide_render = not on; x.keyframe_insert("hide_render", frame=F(t))


def hold(prop, n, t0, t1, side="R"):
    """A copy of the prop rides in the actor's hand from t0 to t1; the free prop is hidden meanwhile."""
    src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
    c.name = f"{prop}_in_{n}"; c.parent = OB[f"{n}_arm{side}"]; c.location = (0, 0, -HGT[n] * 0.4); c.rotation_euler = (0, 0, 0)
    V(c.name, 0, False); V(c.name, t0, True); V(c.name, t1, False)
    V(prop, t0, False); V(prop, t1, True)


def flash(t, pos, size=0.18):
    o = OB["muzzle"]; o.scale = (size, size, size); P("muzzle", t - 0.05, pos); V("muzzle", t - 0.05, False); V("muzzle", t, True); V("muzzle", t + 2 / FPS, False)


# ---------- physics ----------
G = 9.81


def rise(o, t0, p0, ztop, vt=0.9, tau=1.2, drift=(0, 0), spin=(0.6, 0.4, 1.2), until=None):
    """Something buoyant let go under water: it accelerates to a terminal speed, tumbling, and stops at the surface,
    where it bobs with a decaying oscillation. Keyed every frame."""
    p0 = Vector(p0); t_end = until or t0 + 60; reached = None
    for t in frange(t0, t_end):
        dt = t - t0
        if reached is None:
            z = p0.z + vt * (dt - tau * (1 - math.exp(-dt / tau)))
            if z >= ztop: reached = dt; z = ztop
            x = p0.x + drift[0] * dt; y = p0.y + drift[1] * dt
            rot = (spin[0] * dt * 0.3, spin[1] * dt * 0.3, spin[2] * dt * 0.3)
            last = (x, y, rot)
        else:
            ds = dt - reached; x, y, rot = last
            z = ztop + 0.12 * math.exp(-ds / 1.6) * math.sin(2 * math.pi * ds / 1.5) + 0.03 * math.sin(2 * math.pi * ds / 4.1)
        o.location = (x, y, z); o.keyframe_insert("location", frame=F(t))
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=F(t))
        if until is None and reached is not None and dt - reached > 8: break
    return t0 + (reached or 0)


def float_at(o, t0, t1, p, amp=0.04, period=3.7, drift=(0, 0)):
    for t in frange(t0, t1, 2 / FPS):
        dt = t - t0
        o.location = (p[0] + drift[0] * dt, p[1] + drift[1] * dt, p[2] + amp * math.sin(2 * math.pi * dt / period))
        o.keyframe_insert("location", frame=F(t))


def ballistic(o, t0, p0, v0, z_water=0.0, sink=0.9, tau=0.35, spin=(0, 0, 0), t_max=4, rest=None):
    """A thrown or falling body: a parabola in air; in the water it brakes hard and settles at a depth."""
    p0, v0 = Vector(p0), Vector(v0); hit = None
    for t in frange(t0, t0 + t_max):
        dt = t - t0
        if hit is None:
            p = p0 + v0 * dt + Vector((0, 0, -0.5 * G * dt * dt))
            if p.z <= z_water: hit = (dt, p.copy(), v0 + Vector((0, 0, -G * dt)))
        if hit is not None:
            ds = dt - hit[0]; hp, hv = hit[1], hit[2]
            k = 1 - math.exp(-ds / tau)
            settle = rest if rest is not None else z_water - sink
            p = Vector((hp.x + hv.x * tau * k, hp.y + hv.y * tau * k, hp.z + (settle - hp.z) * k))
        o.location = p; o.keyframe_insert("location", frame=F(t))
        o.rotation_euler = (spin[0] * dt, spin[1] * dt, spin[2] * dt); o.keyframe_insert("rotation_euler", frame=F(t))
    return hit[0] + t0 if hit else None


def flutter(o, t0, p0, v0, z_water=0.012, t_max=12, seed=0):
    """A bill in the air: drag brings it to a slow terminal fall; it sways and turns, lands and floats."""
    rnd = random.Random(seed); ph = rnd.uniform(0, 6); p = Vector(p0); v = Vector(v0); landed = None
    for t in frange(t0, t0 + t_max):
        dt = t - t0
        if landed is None:
            v.x *= math.exp(-1 / FPS / 0.5); v.y *= math.exp(-1 / FPS / 0.5)
            v.z += (-0.7 - v.z) * (1 - math.exp(-1 / FPS / 0.25))
            p += v / FPS + Vector((0.35 * math.cos(3 * dt + ph), 0.35 * math.sin(2.3 * dt + ph), 0)) / FPS
            if p.z <= z_water: landed = dt; p.z = z_water
            rot = (0.9 * math.sin(4 * dt + ph), 0.7 * math.cos(3.3 * dt + ph), dt * 2 + ph)
        else:
            ds = dt - landed; p.z = z_water + 0.02 * math.sin(2 * math.pi * ds / 3.7); rot = (0, 0, rot[2])
        o.location = p; o.keyframe_insert("location", frame=F(t)); o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=F(t))


def puff(o, t0, p0, vel, grow=(0.2, 1.6), life=3.0, col=None):
    """Smoke or sand: drifts and spreads, slows, and thins out (object alpha), then disappears."""
    V(o.name, 0, False); V(o.name, t0, True); V(o.name, t0 + life, False)
    if col: o.color = (*col, 1)
    for t in frange(t0, t0 + life, 2 / FPS):
        dt = t - t0; k = 1 - math.exp(-dt / (life * 0.35))
        o.location = Vector(p0) + Vector(vel) * life * 0.35 * k
        s = grow[0] + (grow[1] - grow[0]) * k; o.scale = (s, s, s * 0.8)
        o.color[3] = max(0.0, 0.85 * (1 - dt / life)); o.keyframe_insert("color", frame=F(t))
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("scale", frame=F(t))


def new_puff(name, rgb):
    import bmesh
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5); bm.to_mesh(me); bm.free()
    o = OB.new(name, me); D.collections["PROPS"].objects.link(o)
    m = D.materials.get("puff_" + name[:4])
    if m is None:
        m = D.materials.new("puff_" + name[:4]); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); oi = nt.nodes.new("ShaderNodeObjectInfo")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (*rgb, 1); bs.inputs["Roughness"].default_value = 1
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(oi.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0]); m.surface_render_method = "BLENDED"
    o.data.materials.append(m); return o


# ---------- light and water by time of day; fog when the active camera is under water ----------
ENV = {  # sun energy, sun color, sun elevation, sun azimuth, world color, world strength, fog color, helm lamp
    "day": (3.4, (1, 0.97, 0.9), 62, -30, (0.45, 0.62, 0.85), 0.55, (0.06, 0.34, 0.36), 0),
    "afternoon": (3.0, (1, 0.88, 0.7), 38, -60, (0.55, 0.6, 0.7), 0.5, (0.05, 0.3, 0.32), 0),
    "red": (2.2, (1, 0.5, 0.3), 9, -95, (0.7, 0.42, 0.32), 0.4, (0.02, 0.1, 0.12), 0),
    "dusk": (0.6, (1, 0.45, 0.3), 2, -100, (0.22, 0.24, 0.38), 0.35, (0.01, 0.05, 0.07), 6),
    "night": (0.9, (0.6, 0.7, 1), 30, 60, (0.03, 0.045, 0.09), 1.0, (0.0, 0.01, 0.015), 14),
    "salon": (1.2, (1, 0.9, 0.75), 40, -40, (0.55, 0.5, 0.45), 0.9, (0.06, 0.34, 0.36), 0),
}
ENVKEYS = []


def env(t, name):
    ENVKEYS.append((t, name))


def lerp(a, b, k):
    if isinstance(a, (int, float)): return a + (b - a) * k
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def active_cam(frame):
    c = SETUPS[0][1]
    for t, cc in SETUPS:
        if F(t) <= frame: c = cc
    return c


def apply_env(scene, *_):
    fr = scene.frame_current; t = (fr - 1) / FPS
    ks = sorted(ENVKEYS); a = [k for k in ks if k[0] <= t] or ks[:1]; b = [k for k in ks if k[0] > t] or ks[-1:]
    a, b = a[-1], b[0]; k = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
    e = [lerp(x, y, k) for x, y in zip(ENV[a[1]], ENV[b[1]])]
    sun = OB["SUN"]; sun.data.energy = e[0]; sun.data.color = e[1]
    sun.rotation_euler = (rad(90 - e[2]), 0, rad(e[3]))
    bg = scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*e[4], 1); bg.inputs[1].default_value = e[5]
    OB["HELM_LAMP"].data.energy = e[7]
    c = active_cam(fr)
    acts = c.animation_data.action.fcurves
    pos = Vector([acts.find("location", index=i).evaluate(fr) for i in range(3)])
    if c.parent is None:  # boat-mounted: bring the mount into the frame of the rocking sea
        sf = OB["SWELL"].animation_data.action.fcurves
        sl = Vector([sf.find("location", index=i).evaluate(fr) for i in range(3)])
        sr = Euler([sf.find("rotation_euler", index=i).evaluate(fr) for i in range(3)])
        pos = (Matrix.Translation(sl) @ sr.to_matrix().to_4x4()).inverted() @ pos
    z = pos.z
    g = D.node_groups["UWFOG"].nodes
    g["under"].outputs[0].default_value = 1.0 if z < -0.04 else 0.0
    g["fogcolor"].outputs[0].default_value = (*e[6], 1)


def swell(dur, roll=1.1, pitch=0.45, heave=0.035):
    sw = OB["SWELL"]
    for t in frange(0, dur, 0.25):
        sw.rotation_euler = (rad(roll) * math.sin(2 * math.pi * t / 6.4) + rad(0.3) * math.sin(2 * math.pi * t / 2.9 + 1),
                             rad(pitch) * math.sin(2 * math.pi * t / 4.7 + 0.7), 0)
        sw.location = (0, 0, heave * math.sin(2 * math.pi * t / 5.3 + 2.1))
        sw.keyframe_insert("rotation_euler", frame=F(t)); sw.keyframe_insert("location", frame=F(t))


def setup(dur, sets):
    S.frame_start, S.frame_end = 1, int(dur * FPS)
    for n in ("BOAT", "SEA", "UNDERWATER", "SALON", "FAR"):
        D.collections[n].hide_render = n not in sets
    for o in D.collections["PROPS"].objects:
        V(o.name, 0, False)
    for n in (R, T, B):
        V(n, 0, False)
    for n in ("sea", "under_volume"):  # the water surface must not shade everything below it
        OB[n].visible_shadow = False
    g = D.node_groups["UWFOG"].nodes; g["vis"].outputs[0].default_value = 16.0
    swell(dur)


def cast(*names):
    for n in names: V(n, 0, True)


def props(*names):
    for n in names: V(n, 0, True)


SHOTS = {}


def shot(f):
    SHOTS[f.__name__.upper()] = f; return f


# =====================================================================================
@shot
def sh010():  # Shot 1 (Leonard, 2026-12-22): "beacon first, knife reveal later, then as the rope snaps camera follows
    # the boxes as they rapidly move up with bubbles." One camera, one continuous move with weight. The diver's body stays
    # out of frame (the block mannequin cannot play a diver): only his forearms and gloves enter, and the cut is animated
    # as a real saw stroke along the blade.
    DUR, CUT = 27, 13.5
    setup(DUR, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    sx, sy, sz = 8.3, 2.6, -12.2
    props("cinder_block", "strobe", "tracker", "bale0", "bale1", "bale2")
    import bmesh
    def blk(name, rgb, loc, scale, parent="SWELL", col="PROPS", rot=None):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); D.collections[col].objects.link(o)
        m = D.materials.get("m_" + name.rstrip("0123456789")) or D.materials.new("m_" + name.rstrip("0123456789"))
        m.diffuse_color = (*rgb, 1); o.data.materials.append(m)
        if parent: o.parent = OB[parent]
        o.location = loc; o.scale = scale
        if rot is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot
        return o
    def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
    sea = D.materials["sea"]; nt = sea.node_tree
    em = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeEmission"); mx = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); m2 = nt.nodes.new("ShaderNodeMixShader"); m2.inputs[0].default_value = 0.5
    nt.links.new(em.outputs[0], m2.inputs[1]); nt.links.new(tr.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], mx.inputs[2])
    sea.surface_render_method = "BLENDED"
    for o in ("cinder_block", "strobe", "tracker", "bale0", "bale1", "bale2"):
        OB[o].parent = OB["SWELL"]
    P("cinder_block", 0, (sx, sy, sz + 0.1)); P("tracker", 0, (sx + 0.14, sy - 0.3, sz + 1.06))
    BX, BY, BZ = sx + 0.44, sy - 0.25, sz + 0.86  # the beacon, strapped to the near face of the middle bale
    blk("strobe_body", (0.95, 0.42, 0.05), (BX, BY, BZ), (0.08, 0.08, 0.16))
    OB["strobe"].scale = (0.07, 0.07, 0.05); OB["strobe"].location = (BX, BY, BZ + 0.105); V("strobe", 0, False)
    t = 0.8
    while t < DUR: V("strobe", t, True); V("strobe", t + 0.15, False); t += 2.0
    blk("strobe_dome", (0.75, 0.8, 0.82), (BX, BY, BZ + 0.105), (0.06, 0.06, 0.04))
    stack = [(sx - 0.05, sy, sz + 0.45), (sx + 0.05, sy + 0.05, sz + 0.95), (sx, sy - 0.04, sz + 1.45)]
    for i, p in enumerate(stack): P(f"bale{i}", 0, p, (0, 0, 0.15 * i))
    # the lashing: a rope up the face of the stack; it parts at the seam between the two lower bales
    rope = (0.78, 0.68, 0.45); rx, ry, zc = sx - 0.2, sy - 0.33, sz + 0.72
    low = blk("rope_low", rope, (rx, ry, (sz + 0.2 + zc) / 2), (0.03, 0.03, zc - sz - 0.2))
    up = blk("rope_up", rope, (rx, ry, (zc + sz + 1.68) / 2), (0.03, 0.03, sz + 1.68 - zc))
    S.frame_set(F(0))
    for o in (up, OB["strobe_body"], OB["strobe_dome"], OB["strobe"], OB["tracker"]):  # these ride on the middle bale
        if o.animation_data and o.animation_data.action:
            for c in [c for c in o.animation_data.action.fcurves if c.data_path == "location"]: o.animation_data.action.fcurves.remove(c)
        o.parent = OB["bale1"]; o.matrix_parent_inverse = OB["bale1"].matrix_world.inverted() @ OB["SWELL"].matrix_world
    low.keyframe_insert("location", frame=F(CUT)); low.keyframe_insert("rotation_euler", frame=F(CUT)); low.keyframe_insert("scale", frame=F(CUT))
    low.location = (rx + 0.06, ry - 0.12, sz + 0.25); low.rotation_euler = (0.9, 0.35, 0); low.scale = (0.03, 0.03, 0.25)
    for k in ("location", "rotation_euler", "scale"): low.keyframe_insert(k, frame=F(CUT + 1.8))
    # marine snow
    rnd = random.Random(7)
    for i in range(300):
        p0 = Vector((sx + rnd.uniform(-1.5, 3.0), sy + rnd.uniform(-3.0, 1.0), sz + rnd.uniform(0.0, 6.0)))
        if (p0 - Vector((BX + 1.2, BY - 0.9, sz + 0.95))).length < 0.9: continue
        r_ = rnd.uniform(0.005, 0.011); o = blk(f"snow{i}", (0.78, 0.84, 0.8), p0, (r_, r_, r_))
        o.keyframe_insert("location", frame=F(0)); o.location = p0 + Vector((rnd.uniform(0.1, 0.3), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.05, 0.12)))
        o.keyframe_insert("location", frame=F(DUR))
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    # the diver's hands. Right fist holds the knife; the blade lies across the rope, edge in; each stroke slides the
    # blade along its own length a few centimetres. Left fist grips the rope just above the cut. Forearms run back out of
    # frame toward the diver. His exhaled bubbles drift up through the frame from below.
    sleeve, glove = (0.12, 0.25, 0.62), (0.04, 0.04, 0.045)
    def hand(name, fist, adir, length=0.62):
        h = OB.new(name, None); D.collections["PROPS"].objects.link(h); h.parent = OB["SWELL"]; h.location = fist
        adir = Vector(adir).normalized(); q = adir.to_track_quat("Z", "Y")
        blk(name + "_glove", glove, (0, 0, 0), (0.09, 0.1, 0.1), name, rot=q)
        blk(name + "_arm", sleeve, tuple(adir * (length / 2 + 0.05)), (0.075, 0.085, length), name, rot=q)
        return h
    hr = hand("handR", (rx - 0.12, ry - 0.035, zc), (-0.45, -0.75, -0.45))
    blk("knife_handle", (0.02, 0.02, 0.02), (0.0, 0, 0), (0.11, 0.03, 0.026), "handR")
    blk("knife_blade", (0.85, 0.87, 0.9), (0.125, 0.012, 0), (0.14, 0.004, 0.028), "handR")
    hl = hand("handL", (rx, ry - 0.04, zc + 0.15), (-0.3, -0.85, -0.3))
    STROKE = 0.24; k = 0; t = 0.0
    while t < CUT:
        dxs = 0.035 if k % 2 else -0.035
        hr.location = (rx - 0.12 + dxs, ry - 0.035 + (0.004 if k % 2 else 0.0), zc - 0.004 * (k % 2)); hr.keyframe_insert("location", frame=F(t))
        hr.rotation_euler = (0, 0, rad(2 if k % 2 else -2)); hr.keyframe_insert("rotation_euler", frame=F(t))
        k += 1; t += STROKE
    hr.location = (rx - 0.12 + 0.11, ry + 0.01, zc - 0.02); hr.keyframe_insert("location", frame=F(CUT + 0.15))  # follows through
    hr.location = (rx - 0.2, ry - 0.2, zc - 0.12); hr.keyframe_insert("location", frame=F(CUT + 2.5))
    hl.keyframe_insert("location", frame=F(0)); hl.keyframe_insert("location", frame=F(CUT))
    hl.location = (rx - 0.03, ry - 0.12, zc + 0.08); hl.keyframe_insert("location", frame=F(CUT + 0.4))   # the rope tears out of his grip
    hl.location = (rx - 0.15, ry - 0.3, zc - 0.05); hl.keyframe_insert("location", frame=F(CUT + 3.0))
    for i in range(4):
        pz = new_puff(f"breath{i}", (0.85, 0.95, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 1.0 + 3.3 * i, (rx - 0.45, ry - 0.6, zc + 0.2), (0.04, 0.05, 1.0), grow=(0.05, 0.16), life=3.0)
    # the diver after the snap, as a placeholder that only says where he is, how big, which way he faces and where he
    # goes (Leonard, 2026-12-22): one capsule for the body (blue), a pale cap for the head, one flat wedge for the fins
    # that flexes slowly. No arms, no legs: the prompt describes the swimming.
    SWAP = CUT + 3.4  # the camera is off the hands and has not found him yet
    V("handR", 0, True); V("handL", 0, True); V("handR", SWAP, False); V("handL", SWAP, False)
    dv = OB.new("diver", None); D.collections["PROPS"].objects.link(dv); dv.parent = OB["SWELL"]; dv.rotation_mode = "QUATERNION"
    me = D.meshes.new("diver_body"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    body = OB.new("diver_body", me); D.collections["PROPS"].objects.link(body); body.parent = dv; body.scale = (0.2, 0.16, 0.72)
    mb = D.materials.new("m_diver_body"); mb.diffuse_color = (0.12, 0.28, 0.75, 1); me.materials.append(mb)
    hm = me.copy(); hd = OB.new("diver_head", hm); D.collections["PROPS"].objects.link(hd); hd.parent = dv
    hd.location = (0, 0, 0.8); hd.scale = (0.12, 0.12, 0.14)
    mh = D.materials.new("m_diver_head"); mh.diffuse_color = (0.8, 0.78, 0.72, 1); hm.materials.clear(); hm.materials.append(mh)
    fp = OB.new("diver_finpivot", None); D.collections["PROPS"].objects.link(fp); fp.parent = dv; fp.location = (0, 0, -0.68)
    blk("diver_fins", (0.03, 0.03, 0.035), (0, 0, -0.27), (0.42, 0.025, 0.55), "diver_finpivot")
    for o in ("diver", "diver_body", "diver_head", "diver_fins"): V(o, 0, False); V(o, SWAP, True)
    f = Vector((0.6, 0.8)); head = Vector((rx + 0.1, ry - 0.42)); root = head - 0.72 * f
    hip0 = Vector((root.x, root.y, sz + 1.04 + 0.13))
    def hipw(t):  # a beat of hang after the snap, then a steady climb of about 0.7 m/s, drifting toward the stack
        d = max(0.0, t - (CUT + 0.6)); g = 1 - math.exp(-d / 4)
        return hip0 + Vector((0.3 * g, 0.4 * g, 0.7 * (d - 1.5 * (1 - math.exp(-d / 1.5)))))
    fx = Vector((f.y, -f.x, 0)).normalized()
    def axis(t):  # from level (working at the stack) to head-up, about 55 degrees, as he climbs
        pz_ = rad(8 + 47 * sm((t - CUT - 0.6) / 3.0)); return Vector((f.x * math.cos(pz_), f.y * math.cos(pz_), math.sin(pz_)))
    t = SWAP - 0.5
    while t <= DUR + 0.2:
        z = axis(t); y = z.cross(fx).normalized(); x = y.cross(z)
        rl = rad(4) * math.sin(2 * math.pi * t / 2.8)
        dv.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), rl)
        dv.location = hipw(t) + z * 0.1; dv.keyframe_insert("location", frame=F(t)); dv.keyframe_insert("rotation_quaternion", frame=F(t))
        fp.rotation_euler = (rad(14) * math.sin(2 * math.pi * t / 1.4), 0, 0); fp.keyframe_insert("rotation_euler", frame=F(t))
        t += 1 / 6
    rnd2 = random.Random(3)
    for i in range(8):  # his exhaled bubbles on the way up
        tb = SWAP + 0.5 + 1.4 * i; pz = new_puff(f"dbub{i}", (0.85, 0.95, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, tb, tuple(hipw(tb) + axis(tb) * 1.0), (rnd2.uniform(-0.05, 0.05), 0.03, 1.3), grow=(0.06, 0.25), life=2.5)
    # the snap: the bales tear free, top first, and race up (buoyant: about 1.6 m/s at terminal speed), tumbling and
    # pouring bubbles; silt lifts off the bottom
    rel = [(CUT + 0.3, (0.05, 0.08), 0), (CUT + 0.12, (-0.08, 0.06), 1), (CUT, (-0.04, 0.1), 2)]  # drifting away from the lens
    for t0, dr, i in rel:
        rise(OB[f"bale{i}"], t0, stack[i], -0.18, vt=1.6, tau=0.7, drift=dr, spin=(0.7 + 0.2 * i, 0.4, 0.9 - 0.3 * i), until=DUR)
    def bale_at(i, t):
        o = OB[f"bale{i}"]; fc = [o.animation_data.action.fcurves.find("location", index=j) for j in range(3)]
        return Vector([c.evaluate(t * FPS + 1) for c in fc])
    n = 0
    for i in range(3):
        t = CUT + 0.1
        while t < min(DUR, CUT + 9.0):
            pz = new_puff(f"bub{n}", (0.85, 0.95, 1.0)); pz.parent = OB["SWELL"]; n += 1
            p = bale_at(i, t) + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.3, 0.0)))
            puff(pz, t, tuple(p), (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 1.9), grow=(0.05, 0.22), life=2.2)
            t += rnd.uniform(0.18, 0.32)
    for i in range(6):
        pz = new_puff(f"silt{i}", (0.62, 0.58, 0.48)); pz.parent = OB["SWELL"]
        puff(pz, CUT + 0.2 + 0.1 * i, (sx + rnd.uniform(-0.5, 0.5), sy + rnd.uniform(-0.4, 0.4), sz + 0.1), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0.15), grow=(0.2, 0.9), life=5.0)
    # the camera: a heavy housing floating 1.5 m off the beacon. Beginning: the beacon alone. Middle: it eases left and
    # down to the hand and the knife (focus follows). End: at the snap it follows the bales up, tilting and rising after
    # them, the lens opening. Framing is solved per phase (subject and its place in frame); a soft spring gives weight.
    Bp = Vector((BX, BY, BZ + 0.04)); Kp = Vector((rx - 0.03, ry - 0.03, zc + 0.03))
    P0 = Bp + Vector((1.2, -0.9, 0.06)); Pk = P0 + Vector((-0.25, -0.12, -0.08)); Pe = Pk + Vector((1.8, -1.4, 1.4))
    def pos_at(t): return P0 + (Pk - P0) * sm(t / 12.0) + (Pe - Pk) * sm((t - CUT - 0.3) / 10.0)
    def lens_at(t): return math.exp(math.log(85) + (math.log(70) - math.log(85)) * sm((t - 4) / 6) + (math.log(22) - math.log(70)) * sm((t - CUT) / 5.5))
    def centroid(t): return (bale_at(0, t) + bale_at(1, t) + bale_at(2, t)) / 3
    def frame_on(c, X, u, v, L):
        d = X - c; yw = math.atan2(d.y, d.x); pt = math.atan2(d.z, d.xy.length)
        return yw + math.atan((u - 0.5) * 36 / L), pt - math.atan((v - 0.5) * 36 * (370 / 864) / L)
    phases = [  # (blend from, blend to, subject, u, v)
        (0.0, 0.0, lambda t: Bp, 0.44, 0.5),                       # the beacon alone
        (4.0, 8.5, lambda t: Kp, 0.5, 0.5),                       # the knife on the rope, the left fist above it
        (CUT + 0.3, CUT + 2.2, lambda t: centroid(t + 0.7), 0.5, 0.45),
        (CUT + 3.5, CUT + 6.5, lambda t: [centroid(t), hipw(t) + Vector((0, 0, 0.4))], 0.5, 0.5),  # the diver rises into frame under them  # the bales race out of the top; it tilts after them
    ]
    def target(t):
        c = pos_at(t); L = lens_at(t); cur = None
        for t0, t1, subj, u, v in phases:
            X = subj(t)
            if isinstance(X, list):  # two subjects: aim between them
                gs = [frame_on(c, x_, u, v, L) for x_ in X]; g = (sum(q[0] for q in gs) / len(gs), sum(q[1] for q in gs) / len(gs))
            else: g = frame_on(c, X, u, v, L)
            if cur is None: cur = g; continue
            w = sm((t - t0) / (t1 - t0)); cur = (cur[0] + (g[0] - cur[0]) * w, cur[1] + (g[1] - cur[1]) * w)
        return (cur[0], cur[1], math.log(L))
    def wob(t, amp, per):
        return amp * (0.6 * math.sin(2 * math.pi * t / per + 1.3) + 0.3 * math.sin(2 * math.pi * t / (per * 0.613) + 0.4) + 0.1 * math.sin(2 * math.pi * t / (per * 0.377) + 2.2))
    def focus_at(t, c):
        fb, fk, fc_ = (Bp - c).length, (Kp - c).length, (centroid(t) - c).length
        x = fb + (fk - fb) * sm((t - 5.0) / 2.5); return x + (fc_ - x) * sm((t - CUT) / 1.5)
    W, Z, SUB = 2.0, 0.85, 10
    x = list(target(0)); v = [0.0, 0.0, 0.0]; dt = 1 / (FPS * SUB)
    ca = camera("SH010_A", 0, "SWELL"); ca.constraints.clear(); ca.rotation_mode = "XYZ"; prev = None
    ca.data.dof.use_dof = True; ca.data.dof.aperture_fstop = 1.4
    for fr in range(0, int(DUR * FPS) + 1):
        t = fr / FPS
        for k in range(SUB):
            g = target(t + k * dt)
            for i in range(3):
                acc = W * W * (g[i] - x[i]) - 2 * Z * W * v[i]; v[i] += acc * dt; x[i] += v[i] * dt
        yw = x[0] + math.radians(wob(t, 0.2, 9.1)); pt = x[1] + math.radians(wob(t + 3, 0.15, 7.3)); rl = math.radians(wob(t + 7, 0.5, 11.7))
        d = Vector((math.cos(yw) * math.cos(pt), math.sin(yw) * math.cos(pt), math.sin(pt)))
        q = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), rl)
        eu = q.to_euler("XYZ", prev) if prev else q.to_euler("XYZ"); prev = eu
        pos = pos_at(t) + Vector((wob(t + 1, 0.02, 8.3), wob(t + 5, 0.02, 10.1), wob(t + 2, 0.015, 4.6)))
        ca.location = pos; ca.keyframe_insert("location", frame=F(t))
        ca.rotation_euler = eu; ca.keyframe_insert("rotation_euler", frame=F(t))
        ca.data.lens = math.exp(x[2]); ca.data.keyframe_insert("lens", frame=F(t))
        ca.data.dof.focus_distance = focus_at(t, pos); ca.data.dof.keyframe_insert("focus_distance", frame=F(t))

@shot
def sh015():  # Shot 2 (Leonard's frame 2, "the stuff coming up and the snorkler also coming up on the boat from afar").
    # A floating camera at the waterline, about 42 m off the starboard side: the boat small and broadside, bow at right.
    # Beginning: the empty calm, Ray on the flybridge, Teddy at the stern. Middle: the three bales burst up beside the
    # stern. End: Brandt's head breaks the surface, he swims to the dive ladder and climbs onto the platform.
    DUR = 24
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("bale0", "bale1", "bale2", "strobe")
    import bmesh
    for o in ("bale0", "bale1", "bale2"): OB[o].parent = OB["SWELL"]
    # the bales come up from the drop one after another, top bale first, and bob in a loose group off the stern
    starts = [(3.2, (5.4, 4.6), (0.05, 0.04)), (3.6, (4.7, 5.2), (-0.03, 0.06)), (4.2, (6.0, 5.0), (0.06, 0.02))]
    rnd = random.Random(5)
    # Teddy kneels at the cockpit side and hooks them in to the hull one by one, then lifts each aboard (Leonard, 2026-12-22)
    pulls = [(9.0, 11.6, (5.2, 2.45)), (13.0, 15.6, (5.0, 2.45)), (17.4, 20.0, (5.3, 2.45))]
    deck = [(5.4, 0.9), (4.9, 0.6), (5.6, 0.3)]
    for i, (t0, xy, dr) in enumerate(starts):
        o = OB[f"bale{i}"]; th, tl, dest = pulls[i]
        tt = rise(o, t0, (xy[0], xy[1], -3.2), -0.06, vt=1.6, tau=0.7, drift=dr, spin=(0.3, 0.2, 0.5), until=th)
        S.frame_set(F(th)); p0 = o.location.copy(); p1 = Vector((dest[0], dest[1], -0.06))
        for t in frange(th, tl, 2 / FPS):
            k = (t - th) / (tl - th); k = k * k * (3 - 2 * k)
            o.location = p0.lerp(p1, k) + Vector((0, 0, 0.03 * math.sin(2 * math.pi * (t - th) / 1.3))); o.keyframe_insert("location", frame=F(t))
        float_at(o, tl, tl + 0.6, tuple(p1), amp=0.03, period=3.1)
        hold(f"bale{i}", T, tl + 0.6, tl + 1.6)
        P(f"bale{i}", tl + 1.6, (deck[i][0], deck[i][1], CK + 0.25))
        for k in range(3):  # the splash where it breaks the surface
            pz = new_puff(f"spl{i}{k}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
            puff(pz, tt + 0.05 * k, (xy[0] + dr[0] * (tt - t0) + rnd.uniform(-0.3, 0.3), xy[1] + dr[1] * (tt - t0) + rnd.uniform(-0.3, 0.3), 0.1),
                 (0, 0, 0.6), grow=(0.3, 1.1), life=1.4)
    OB["strobe"].parent = OB["bale1"]; OB["strobe"].location = (0, 0, 0.3); OB["strobe"].scale = (0.07, 0.07, 0.05); V("strobe", 0, False)
    t = 0.8
    while t < DUR: V("strobe", t, True); V("strobe", t + 0.15, False); t += 2.0
    # Ray at the helm on the flybridge, still. Teddy grabs the boathook, kneels at the cockpit side and hooks the bales
    # in. Brandt needs no help: he climbs out on his own by the dive ladder at the stern.
    rp = (2.35, 0.3, FB)
    A(R, 0, rp, (0.5, 1)); A(R, 4.5, rp, (0.5, 1)); A(R, 6, rp, (1, 0.6), "look_down"); A(R, DUR, rp, (1, 0.6), "look_down")
    tp = (6.05, 1.1, CK)
    pp = (5.15, 1.5, CK)
    A(T, 0, tp, (1, 0.3)); A(T, 4.0, tp, (1, 0.3)); A(T, 5.0, tp, (0.3, 1), "look_down"); A(T, 5.8, tp, (0, 1))
    A(T, 7.0, pp, (0, 1)); walk(T, 5.8, 7.0, 0.5); A(T, 7.8, pp, (0, 1), "kneel")
    for th, tl, _ in pulls:  # reach out with the hook, catch, pull it in to the hull, lift it aboard, put it down behind him
        A(T, th - 0.6, pp, (0, 1), "kneel"); A(T, th, pp, (0.1, 1), "kneel_reach"); A(T, tl - 0.3, pp, (0, 1), "kneel")
        A(T, tl + 0.5, pp, (0, 1), "kneel_reach"); A(T, tl + 1.1, pp, (0, 1), "kneel"); A(T, tl + 1.6, pp, (0.3, -1), "kneel")
        A(T, tl + 2.0, pp, (0, 1), "kneel")
    A(T, 22.0, pp, (0, 1), "kneel"); A(T, 23.0, pp, (0.6, 0.8)); A(T, DUR, pp, (0.6, 0.8))
    import bmesh as _bm
    me = D.meshes.new("boathook"); bm = _bm.new(); _bm.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co.z -= 0.5
    bm.to_mesh(me); bm.free()
    hk = OB.new("boathook", me); D.collections["PROPS"].objects.link(hk); hk.parent = OB[f"{T}_armR"]
    hk.location = (0, 0, -HGT[T] * 0.4 + 0.25); hk.scale = (0.09, 0.09, 2.6)  # a real pole is thinner; at 42 m it would vanish
    mh = D.materials.new("m_boathook"); mh.diffuse_color = (0.85, 0.85, 0.8, 1); me.materials.append(mh)
    V("boathook", 0, False); V("boathook", 5.8, True)
    for sd in ("L", "R"): V(f"{B}_arm{sd}", 0, False)  # Brandt without arms: the arm animation doesn't read (Leonard, 2026-12-22)
    # Brandt: hidden until his head breaks the surface beside the bales; a few strokes to the ladder; four rungs up
    lx, ly = 7.6, 1.42; hd = HGT[B]
    sw = Vector((lx + 0.2, ly + 0.05)) - Vector((8.6, 2.7)); fsw = (sw.x, sw.y)
    A(B, 0, (8.6, 2.7, -3.0), fsw, "hang"); A(B, 9.5, (8.6, 2.7, -2.6), fsw, "hang")
    A(B, 11.0, (8.6, 2.7, 0.12 - hd), fsw, "hang"); A(B, 12.2, (8.6, 2.7, 0.12 - hd), fsw, "hang")
    A(B, 13.2, (8.45, 2.5, -0.2), fsw, "swim"); A(B, 15.6, (lx + 0.35, ly + 0.1, -0.2), fsw, "swim")
    rung = lambda k: -1.2 + 0.4 * k
    A(B, 16.6, (lx, ly, rung(0)), (-1, 0), "hang"); A(B, 17.6, (lx, ly, rung(1)), (-1, 0), "climb")
    A(B, 18.9, (lx - 0.02, ly, rung(2)), (-1, 0), "climb2"); A(B, 20.2, (lx - 0.05, ly, rung(3)), (-1, 0), "climb")
    A(B, 21.6, (6.95, ly, PL), (-1, 0)); A(B, 23.0, (6.95, ly, PL), (1, 0.6)); A(B, DUR, (6.95, ly, PL), (1, 0.6))
    for i in range(4):  # the air he dumps on the way up, then the bubbles off the ladder
        pz = new_puff(f"bb{i}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 10.6 + 0.12 * i, (8.6 + rnd.uniform(-0.2, 0.2), 2.7 + rnd.uniform(-0.2, 0.2), 0.08), (0, 0, 0.4), grow=(0.2, 0.7), life=1.2)
    # a band of small waves in front of the lens, so the camera sits in the sea, not on a mirror
    me = D.meshes.new("near_sea"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=240, y_segments=240, size=30); bm.to_mesh(me); bm.free()
    ns = OB.new("near_sea", me); D.collections["PROPS"].objects.link(ns); ns.parent = OB["SWELL"]; ns.location = (2.0, 32.0, 0.02)
    me.materials.append(D.materials["sea"])
    for poly in me.polygons: poly.use_smooth = True
    tex = D.textures.new("near_sea_tex", "CLOUDS"); tex.noise_scale = 1.4
    mv = OB.new("near_sea_flow", None); D.collections["PROPS"].objects.link(mv)
    mv.location = (0, 0, 0); mv.keyframe_insert("location", frame=F(0)); mv.location = (3.0, -5.0, 0.6); mv.keyframe_insert("location", frame=F(DUR))
    for fc in mv.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    dm = ns.modifiers.new("waves", "DISPLACE"); dm.texture = tex; dm.texture_coords = "OBJECT"; dm.texture_coords_object = mv; dm.strength = 0.22
    # the camera: a float at the waterline, bobbing with the sea; a near-imperceptible push in over the whole shot
    fl = OB.new("FLOAT", None); S.collection.objects.link(fl); fl.parent = OB["SWELL"]  # rides the sea plane (it tilts with SWELL)
    c = camera("SH015_A", 0, "FLOAT")
    for t in frange(0, DUR, 2 / FPS):
        k = t / DUR; k = k * k * (3 - 2 * k)
        bob = 0.08 * math.sin(2 * math.pi * t / 3.3) + 0.035 * math.sin(2 * math.pi * t / 1.9 + 1.1)
        sway = 0.25 * math.sin(2 * math.pi * t / 5.1 + 0.4)
        C(c, t, (3.0 + 0.3 * math.sin(2 * math.pi * t / 7.3), 42.0, 0.3 + bob), (2.0, 0.0, 3.9 + sway), 36 + 8 * k)

@shot
def sh020():  # Shot 3, Wreck divers (Leonard's frame 3 note: "camera angle up above, close up of Ray ... while below the
    # two finish the work. A close-up of him on one side, and the two in the distance. He's in charge; the two below are
    # very distant but allies."). High on the flybridge: Ray close at frame right at the aft rail by the radio, the cockpit
    # below and behind him at left. Locked, a slow focus pull between him and them.
    # Beginning: Ray at the rail, the radio, "Tell him Monday." Middle: below, Brandt hands the bales up over the transom
    # and Teddy drops them on the deck; brown water spreads; the cigarette. End: Ray looks at it; Teddy looks up at him;
    # Ray picks up the mic, hangs it back up, and turns back to the lens.
    DUR = 35
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("bale0", "bale1", "bale2", "stain")
    import bmesh
    def gadget(name, size, rgb, glow=0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); D.collections["PROPS"].objects.link(o); o.scale = size
        m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*rgb, 1)
        if glow: bs.inputs["Emission Color"].default_value = (*rgb, 1); bs.inputs["Emission Strength"].default_value = glow
        o.data.materials.append(m); return o
    gadget("radio_box", (0.12, 0.3, 0.16), (0.05, 0.05, 0.05)).location = (2.66, 0.75, FB + 1.02)
    lamp = gadget("radio_lamp", (0.02, 0.05, 0.04), (1, 0.1, 0.05), glow=8); lamp.location = (2.59, 0.7, FB + 1.06)
    gadget("mic", (0.05, 0.05, 0.12), (0.03, 0.03, 0.03)).location = (2.6, 0.95, FB + 0.98)
    hold("mic", R, 3.0, 12.0); hold("mic", R, 28.0, 31.0)
    rp = (2.3, 0.55, FB); fwd = (-1, 0.15); aft = (1, -0.35)
    A(R, 0, rp, fwd); A(R, 3.0, rp, (-0.6, 0.6), "mic"); A(R, 8, rp, (-0.6, 0.6), "mic"); A(R, 11, rp, (-0.6, 0.6), "mic")
    A(R, 12.5, rp, fwd); A(R, 15.5, rp, fwd); A(R, 16.8, rp, aft); A(R, 17.6, rp, aft, "look_down"); A(R, 27, rp, aft, "look_down")
    A(R, 28.0, rp, (-0.6, 0.6), "mic"); A(R, 30.0, rp, (-0.6, 0.6), "mic"); A(R, 31.2, rp, (-0.3, 0.9)); A(R, 33, rp, fwd); A(R, DUR, rp, fwd)
    # below: Brandt on the swim platform lifts each bale out of the sea and hands it over the transom; Teddy takes it,
    # turns and drops it on the white deck by the fighting chair
    bp, tp = (6.95, 0.4, PL), (5.95, 0.3, CK)
    A(B, 0, bp, (1, 0)); A(T, 0, tp, (1, 0))
    land = [(5.35, 0.55), (5.3, 0.0), (5.6, 0.3)]
    for i, t0 in enumerate((5.0, 13.0, 21.0)):
        o = OB[f"bale{i}"]; P(f"bale{i}", 0, (7.8, 0.6 - 0.5 * i, -0.06))
        A(B, t0, bp, (1, 0), "reach_down"); A(B, t0 + 1.2, bp, (-1, 0), "reach_up"); hold(f"bale{i}", B, t0 + 0.8, t0 + 2.2)
        A(T, t0 + 1.0, tp, (1, 0)); A(T, t0 + 2.0, tp, (1, 0), "reach_up"); hold(f"bale{i}", T, t0 + 2.2, t0 + 3.6)
        A(T, t0 + 3.2, tp, (-1, 0.3)); A(T, t0 + 3.6, tp, (-1, 0.3), "reach_down")
        P(f"bale{i}", t0 + 3.6, (land[i][0], land[i][1], CK + 0.25 + 0.35 * (i == 2)))
        A(B, t0 + 2.6, bp, (1, 0)); A(T, t0 + 4.6, tp, (1, 0))
    V("stain", 0, False); V("stain", 8.7, True)
    P("stain", 0, (5.35, 0.35, CK + 0.01)); OB["stain"].scale = (0.05, 0.05, 1); OB["stain"].keyframe_insert("scale", frame=F(8.7))
    for tt, sc in ((11, 0.45), (17, 0.75), (25, 0.95), (DUR, 1.0)):
        OB["stain"].scale = (1.8 * sc, 1.4 * sc, 1); OB["stain"].keyframe_insert("scale", frame=F(tt))
    A(T, 22.5, tp, (-1, 0.2), "hand_hip"); A(T, 24.5, tp, (-1, 0.2), "hand_hip")   # the cigarette goes on the teak
    A(T, 26.0, tp, (-0.9, 0.3), "look_up"); A(T, DUR, tp, (-0.9, 0.3), "look_up")   # and he looks up at Ray
    A(B, 27, bp, (1, 0)); A(B, DUR, bp, (0.6, -0.8))
    c = camera("SH020_A", 0)
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 2.8
    M, AIM = (1.55, 1.85, FB + 2.3), (4.8, -0.5, 2.4)  # above and beside him: Ray close at frame right, the cockpit at left
    C(c, 0, M, AIM, 20); C(c, DUR, M, AIM, 20)
    fr_, fc_ = (Vector(rp) + Vector((0, 0, 1.6)) - Vector(M)).length, (Vector((5.6, 0.3, CK + 1.2)) - Vector(M)).length
    for t, fd in ((0, fr_), (12.5, fr_), (14.5, fc_), (26.5, fc_), (28.0, fr_), (DUR, fr_)):
        c.data.dof.focus_distance = fd; c.data.dof.keyframe_insert("focus_distance", frame=F(t))


@shot
def sh020_v1():  # (first staging, kept) Wreck divers. Locked, bolted aft of the wheelhouse (the radio frame): Ray at the rail at right, the cockpit
    # below at left. Beginning: Ray easy at the rail, the mic. Middle: below him the bale lands, the stain spreads.
    # End: he steps to the radio, close to the lens, and turns it down to nothing.
    setup(37, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("bale0", "stain")
    import bmesh
    def gadget(name, size, rgb, glow=0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); D.collections["PROPS"].objects.link(o); o.scale = size
        m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*rgb, 1)
        if glow: bs.inputs["Emission Color"].default_value = (*rgb, 1); bs.inputs["Emission Strength"].default_value = glow
        o.data.materials.append(m); return o
    gadget("radio_box", (0.12, 0.3, 0.16), (0.05, 0.05, 0.05)).location = (2.66, 0.75, FB + 1.02)
    lamp = gadget("radio_lamp", (0.02, 0.05, 0.04), (1, 0.1, 0.05), glow=8); lamp.location = (2.59, 0.7, FB + 1.06)
    V("radio_lamp", 0, True); V("radio_lamp", 34.8, False)
    gadget("mic", (0.05, 0.05, 0.12), (0.03, 0.03, 0.03)).location = (0, 0, 0); V("mic", 0, False)
    hold("mic", R, 0, 31)
    rp = (2.35, 0.3, FB)
    A(R, 0, rp, (-0.4, 1), "mic"); A(R, 9, rp, (-0.3, 1), "mic"); A(R, 13, rp, (-0.5, 1), "mic"); A(R, 19, rp, (-0.4, 1), "mic")
    A(R, 21, rp, (1, 0.05), "look_down"); A(R, 31, rp, (1, 0.1), "look_down")
    A(R, 33, rp, (0.6, 0.8)); A(R, 34.2, rp, (0.6, 0.8), "reach_down"); A(R, 35.2, rp, (0.6, 0.8), "reach_down")
    A(R, 36, rp, (0.7, 0.6), "look_down"); A(R, 37, rp, (0.75, 0.55), "look_down")
    # Brandt on the platform hands the bale up; Teddy carries it forward into the light and drops it; it splits
    A(B, 0, (6.8, -0.6, PL), (-1, 0)); A(B, 13, (6.8, -0.6, PL), (-1, 0.3), "reach_down"); A(B, 16, (6.8, -0.6, PL), (-1, 0)); A(B, 37, (6.8, -0.6, PL), (-1, 0.2))
    A(T, 0, (6.0, -0.6, CK), (1, 0)); A(T, 13, (6.0, -0.6, CK), (1, 0)); A(T, 15, (6.1, -0.5, CK), (1, 0), "reach_down")
    hold("bale0", T, 15, 20.4)
    A(T, 16.5, (6.1, -0.5, CK), (-1, 0.4)); A(T, 20.2, (6.0, 0.15, CK), (-1, 0.4), "reach_down"); walk(T, 16.5, 20, 0.7)
    A(T, 22, (5.95, -0.1, CK), (-0.7, 0.6), "look_up"); A(T, 30, (5.95, -0.1, CK), (-0.7, 0.6), "look_up"); A(T, 33, (6.1, -0.4, CK), (1, 0)); A(T, 37, (6.1, -0.4, CK), (1, 0), "reach_down")
    P("bale0", 0, (6.6, -0.5, -0.1))
    ballistic(OB["bale0"], 20.4, (5.6, 0.3, CK + 0.7), (-0.3, 0.1, 0), z_water=CK + 0.25, sink=0, tau=0.06, rest=CK + 0.25, t_max=1.5)
    P("bale0", 37, (5.5, 0.33, CK + 0.25))
    P("stain", 0, (5.45, 0.35, CK + 0.01)); OB["stain"].scale = (0.05, 0.05, 1); OB["stain"].keyframe_insert("scale", frame=F(20.6))
    for tt, sc in ((22, 0.5), (25, 0.8), (30, 0.95), (37, 1.0)):
        OB["stain"].scale = (1.8 * sc, 1.4 * sc, 1); OB["stain"].keyframe_insert("scale", frame=F(tt))
    V("stain", 0, False); V("stain", 20.6, True)
    c = camera("SH020_A", 0)
    C(c, 0, (1.35, 2.05, FB + 1.9), (4.42, -0.78, 3.0), 18)
    C(c, 37, (1.35, 2.05, FB + 1.9), (4.42, -0.78, 3.0), 18)


@shot
def sh030():
    OB["SALON_LAMP"].data.energy = 55  # The plan. Locked in the salon's aft corner by the door: Brandt left at the table, Teddy right under the porthole
    # (the cabin frame). Tilts down from the ceiling; Teddy comes to the lens and calls up.
    setup(62, {"SALON"}); env(0, "salon")
    cast(T, B); props("pistol", "envelope", "towel")
    A(B, 0, (0.45, -1.05, SAL), (0.75, 0.65)); A(B, 30, (0.45, -1.05, SAL), (0.75, 0.6)); A(B, 34, (0.45, -1.05, SAL), (0.8, 0.5), "aim")
    A(B, 36, (0.45, -1.05, SAL), (0.75, 0.65)); A(B, 50, (0.45, -1.05, SAL), (0.75, 0.65)); A(B, 52, (0.45, -1.05, SAL), (0.6, 0.6), "look_up")
    A(B, 62, (0.45, -1.05, SAL), (0.6, 0.6), "look_up")
    hold("pistol", B, 0, 62); hold("towel", B, 0, 30, "L")
    P("towel", 0, (1.15, -0.8, 1.31)); P("envelope", 0, (1.35, -0.95, 1.31))
    A(T, 0, (0.6, 1.55, SAL), (0.2, 1), "look_up"); A(T, 8, (0.6, 1.55, SAL), (0.5, 0.6), "hand_hip"); A(T, 20, (0.6, 1.55, SAL), (0.3, -1), "hand_hip")
    A(T, 22, (0.5, 1.4, SAL), (-0.3, -1)); A(T, 26, (0.15, -0.35, SAL), (0.6, -0.4)); walk(T, 22, 26)
    A(T, 36, (0.15, -0.35, SAL), (0.7, -0.5), "look_down"); A(T, 44, (0.15, -0.35, SAL), (0.8, -0.4), "look_down")
    A(T, 48, (0.15, -0.35, SAL), (1, -0.3)); A(T, 51, (0.15, -0.35, SAL), (1, -0.2), "look_up")
    A(T, 54, (0.2, -0.3, SAL), (1, -0.1)); A(T, 58, (1.44, -0.5, SAL), (1, -1.1)); walk(T, 54, 58)
    A(T, 60, (1.44, -0.5, SAL), (1, -1.1), "look_up"); A(T, 62, (1.44, -0.5, SAL), (1, -1.1), "look_up")
    c = camera("SH030_A", 0)  # aft corner, one tilt from the ceiling to the table, then locked: Teddy walks into his close single
    M = (2.5, -1.7, 1.9)
    C(c, 0, M, (0.3, 0.8, 2.9), 20)
    C(c, 4, M, (0.3, 0.8, 2.9), 20)
    C(c, 12, M, (0.3, 0.8, 1.6), 20)
    C(c, 62, M, (0.3, 0.8, 1.6), 20)


@shot
def sh040_r1():  # (first cockpit staging, kept; wide from the platform, not frame 5)  # Shot 5, the count and the shot (Leonard's frame 5 note: "static shot, Ray goes from getting off the stairs to
    # walking into the foreground where he is now so that we as audience see everything"; draft 16: the count is in the
    # cockpit). Locked, eye height in the aft port corner of the cockpit, looking forward. Ray foreground left, Teddy
    # foreground right, the salon door deep between them: Brandt comes out of it behind Ray.
    # Beginning: Ray climbs down from the flybridge and walks into the foreground; Teddy hands him the envelope.
    # Middle: he counts; Brandt comes out barefoot, pistol behind his back; "Twenty. We said twenty-five." He counts again.
    # End: Teddy steps out of the way; Ray sees it, turns, swings the envelope; the shot; he goes over the port gunwale;
    # the bills; Brandt at the rail fires down into the water.
    DUR = 46
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(5.35, 0.55), (5.3, 0.0), (5.6, 0.3)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))  # as SH020 left them
    P("stain", 0, (5.35, 0.35, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    rc, tc = (5.0, -0.75, CK), (5.85, 1.05, CK)
    toT, toB = (0.45, 1.0), (-1.0, 0.45)
    # Ray down the flybridge ladder (starboard, forward), then into the foreground
    lx, ly = 3.15, 1.38
    A(R, 0, (lx - 0.05, ly, FB - 0.3), (-1, 0), "climb"); A(R, 1.6, (lx, ly, 1.9), (-1, 0), "climb2")
    A(R, 3.2, (lx, ly, 1.2), (-1, 0), "climb"); A(R, 4.6, (lx + 0.1, ly, CK), (-1, 0))
    A(R, 5.4, (lx + 0.3, ly - 0.1, CK), (1, -0.6)); A(R, 9.4, rc, toT); walk(R, 5.4, 9.4)
    # Teddy waits by the bales, takes the envelope out, hands it over
    td = (4.3, -1.4, CK)  # by the salon, watching Ray come down; then to the bales
    A(T, 0, td, (-0.3, 1)); A(T, 4.8, td, (-0.3, 1)); A(T, 5.4, td, (1, 0.8)); A(T, 8.6, tc, (-0.45, -1.0)); walk(T, 5.4, 8.6, 0.5)
    hold("envelope", T, 0, 10.6); A(T, 10.0, tc, (-0.45, -1.0), "count"); A(T, 10.8, tc, (-0.45, -1.0))
    hold("envelope", R, 10.6, 39.6)
    A(R, 10.6, rc, toT, "count"); A(R, 12.0, rc, toT); A(R, 15.8, rc, toT)       # "Count it." "I trust you." "Just count it, Ray."
    for k, tt in enumerate([x * 0.5 for x in range(33, 57)]):                     # counting, 16.5 to 28
        A(R, tt, rc, (0.75 + 0.05 * (k % 2), 1.0), "count")
    A(R, 28.6, rc, toT); A(R, 31.0, rc, toT)                                     # "Twenty. We said twenty-five." "Count it again."
    for k, tt in enumerate([x * 0.5 for x in range(63, 74)]):                     # again, 31.5 to 36.5
        A(R, tt, rc, (0.75 + 0.05 * (k % 2), 1.0), "count")
    A(T, 30.6, tc, (-0.45, -1.0), "hand_hip"); A(T, 31.4, tc, (-0.45, -1.0))
    # Teddy steps out of the line of fire; Ray sees him do it
    A(T, 36.0, tc, (-0.45, -1.0)); A(T, 37.0, (6.35, 1.7, CK), (-0.9, -0.8)); walk(T, 36.0, 37.0, 0.45)
    A(R, 37.2, rc, toT, "count"); A(R, 37.6, rc, (0.7, 1.0))
    A(R, 38.3, rc, toB); A(R, 38.7, rc, toB, "swing"); A(R, 39.0, rc, toB, "hit")
    # the leg folds; he goes into the port gunwale and over it
    A(R, 39.5, (5.1, -1.7, CK - 0.15), (-0.4, 1), "fall")
    z0 = CK - 0.15
    path_actor(R, 39.6, 40.9, lambda d: Vector((5.1, -1.85 - 0.9 * d, max(z0 + 1.0 * d - 0.5 * G * d * d, -0.7))), lambda d: (-0.2, 1), "fall")
    V(R, 41.2, False)
    for k in range(4):
        pz = new_puff(f"spl{k}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 40.5 + 0.05 * k, (5.1 + 0.2 * (k - 1.5), -2.75, 0.1), (0, -0.2, 1.0), grow=(0.3, 1.2), life=1.4)
    for i in range(12):
        n = f"bill{i}"; V(n, 0, False); V(n, 39.6, True)
        flutter(OB[n], 39.6, (5.1, -1.9, CK + 1.2), (random.uniform(-1.0, 1.0), random.uniform(-2.2, -0.6), random.uniform(0.6, 2.0)), t_max=DUR - 39.6, seed=i)
    # Brandt: out of the salon door at 21, barefoot, the pistol behind his back; to Ray's back; the shot; to the rail
    bd, be = (3.3, -0.2, CK), (4.25, -0.15, CK)
    A(B, 0, bd, (1, -0.3)); V(B, 0, False); V(B, 21.0, True)
    A(B, 22.0, bd, (1, -0.3)); A(B, 33.0, be, (1, -0.3)); walk(B, 22.0, 33.0, 0.8)
    hold("pistol", B, 21.0, DUR, "L")
    A(B, 37.8, be, (1, -0.3)); A(B, 38.4, be, (1, -0.75), "aim"); A(B, 39.2, be, (1, -0.75), "aim")
    flash(38.8, (4.75, -0.65, CK + 1.3))
    A(B, 40.0, be, (0.5, -1)); A(B, 41.4, (4.85, -1.7, CK), (0.1, -1)); walk(B, 40.0, 41.4, 0.5)
    A(B, 42.2, (4.85, -1.7, CK), (0.1, -1), "aim"); A(B, DUR, (4.85, -1.7, CK), (0.1, -1), "aim")
    flash(43.6, (4.9, -2.3, CK + 1.1))
    A(T, 40.0, (6.35, 1.7, CK), (-0.6, -1)); A(T, 41.0, (6.35, 1.7, CK), (-0.6, -1), "look_down"); A(T, DUR, (6.35, 1.7, CK), (-0.6, -1), "look_down")
    c = camera("SH040R1_A", 0)
    M, AIM = (7.2, -0.45, 2.35), (3.4, 0.1, 1.4)  # on the swim platform, over the transom, looking forward
    C(c, 0, M, AIM, 18); C(c, DUR, M, AIM, 18)


@shot
def sh040():  # Shot 5, the count and the shot. Frame 5 angle, locked on the boat. Leonard (2026-12-24): real speed, weight
    # and acting; Brandt comes up from below and waits on the steps watching before he moves; he sneaks up behind Ray in
    # two slow moves; the moment he raises the gun, Ray turns; Ray falls back toward the camera, hits the transom under the
    # lens (the camera jolts) and goes over with his weight. Blocks with a head (no arms) so looks and nods read.
    # Real speed everywhere (Leonard: the uniform speed-up made the opening "comically fast"). Shorter by overlapping
    # actions instead: Ray starts down the ladder while Teddy is still walking aft; W() moves everything after it earlier.
    DUR = 45
    W = lambda t: t if t < 12.2 else t - 1.2
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None, lift=0.0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        if lift: bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, lift))
        bm.to_mesh(me); bm.free(); o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; bh = h - 0.28
        box(n + "_blk", COLS[n], n, (0, 0, bh / 2), (0.3, 0.46, bh))
        hd = box(n + "_hd", tuple(c * 0.85 for c in COLS[n]), n, (0, 0, bh + 0.02), (0.21, 0.2, 0.24), lift=0.5)
        box(n + "_face", None, n + "_hd", (-0.52, 0, 0.6), (0.08, 0.75, 0.32), mark)    # face mark on the head: front is -x
        V(n, 0, True); V(n + "_hip", 0, False)
    LAST = {}
    def K(n, t, pos, f, tilt=0.0, raw=False):
        """Body of n at t: feet at pos, facing f, lean tilt (+ back, - forward). Yaw takes the short way round."""
        y = math.atan2(-f[1], -f[0]) if isinstance(f, tuple) else f
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y); fr = F(t if raw else W(t))
        o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
    def H(n, t, turn=0.0, look=0.0, raw=False):
        """Head of n: turn (radians, + to his left), look (+ up, - down)."""
        o = OB[n + "_hd"]; o.rotation_euler = (0, look, turn); o.keyframe_insert("rotation_euler", frame=F(t if raw else W(t)))  # y+ tips the face down
    def go(n, t0, t1, p0, p1, f, step=0.55, bob=0.025, raw=False):
        """Walk with weight: eased start and stop, the body dips a little on each step."""
        k = max(1, round((t1 - t0) / (step / 2)))
        for i in range(k + 1):
            u = i / k; e = u * u * (3 - 2 * u); t = t0 + (t1 - t0) * u
            z = p0[2] + (p1[2] - p0[2]) * e - (bob if i % 2 and 0 < i < k else 0)
            K(n, t, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e, z), f, raw=raw)
    def copy_on(prop, n, name):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = name; c.parent = OB[n]; c.rotation_euler = (0, 0, 0); V(name, 0, False); return c
    def E(o, t, loc, raw=False):
        o.location = loc; o.keyframe_insert("location", frame=F(t if raw else W(t)))
    V("envelope", 0, False); V("pistol", 0, False)
    rc, tc = (5.0, -0.2, CK), (6.1, 0.6, CK)
    toT, toR_T, toBn = (1.1, 0.8), (-1.1, -0.8), (-0.9, 0.95)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.95 * (1 - k))       # the companionway from below, by the ladder
    # 0-8: the empty cockpit; Teddy comes up from below, looks up for Ray on the flybridge, walks aft, gets the envelope out
    K(T, 0, hatch(0), (1, 0)); K(T, 1.0, hatch(0), (1, 0)); H(T, 0)
    for i, k in enumerate((0.3, 0.55, 0.8, 1.0)): K(T, 1.6 + 0.7 * i, hatch(k), (1, 0))
    H(T, 3.8, 0); H(T, 4.4, 0.6, 0.5); H(T, 5.4, 0.6, 0.5); H(T, 5.9, 0, 0)
    go(T, 5.9, 8.6, hatch(1.0), tc, (1, -0.15)); K(T, 8.9, tc, (1, -0.15)); K(T, 9.6, tc, (0.26, 0.97)); K(T, 10.3, tc, (-1, 0.4)); H(T, 10.3, 0, 0.35)  # a human turn: 1.4 s   # turns, looks up at the ladder
    et = copy_on("envelope", T, "env_T"); V("env_T", W(9.8), True); E(et, 9.8, (0.1, 0.1, 0.95)); E(et, 10.3, (-0.25, 0.1, 1.05))
    E(et, 11.0, (-0.25, 0.1, 1.08)); E(et, 11.3, (-0.25, 0.1, 1.02)); E(et, 11.6, (-0.25, 0.1, 1.08)); E(et, 11.9, (-0.25, 0.1, 1.02))
    # 7-15: Ray down the ladder rung by rung, a look aft at the bottom, then aft into his place, his back to the cabin
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 5.6, (lx, ly, FB + 0.9), (-1, 0)); H(R, 0)
    zs = [FB + 0.9 - (FB + 0.9 - CK) * (i + 1) / 7 for i in range(7)]       # seven rungs, 0.7 s each
    for i, z in enumerate(zs): K(R, 5.6 + 0.7 * i + 0.45, (lx, ly, z), (-1, 0)); K(R, 5.6 + 0.7 * (i + 1), (lx, ly, z), (-1, 0))
    K(R, 12.2, (lx + 0.05, ly, CK), (-1, 0)); K(R, 12.9, (lx + 0.1, ly - 0.02, CK), (-0.27, -0.96)); K(R, 13.5, (lx + 0.15, ly - 0.05, CK), (1, -0.6))
    go(R, 13.5, 15.9, (lx + 0.15, ly - 0.05, CK), rc, (1, -0.9)); K(R, 16.4, rc, toT)
    K(T, 12.4, tc, (-1, 0.4)); K(T, 13.4, tc, (-1, -0.2)); H(T, 13.4, 0, 0); K(T, 15.8, tc, toR_T)       # Teddy follows him with his eyes
    # 16-19: "Count it." "I trust you." "Just count it, Ray." Teddy holds it out; Ray shakes his head; Teddy leans in
    E(et, 16.2, (-0.25, 0.1, 1.05)); E(et, 16.7, (-0.42, 0.1, 1.12)); E(et, 18.2, (-0.42, 0.1, 1.12)); E(et, 18.6, (-0.5, 0.1, 1.12))
    H(R, 16.4, 0); H(R, 16.8, 0.2); H(R, 17.2, -0.2); H(R, 17.6, 0.15); H(R, 18.0, 0)
    K(T, 18.0, tc, toR_T); K(T, 18.6, tc, toR_T, -0.07); K(T, 19.6, tc, toR_T, -0.07); K(T, 20.3, tc, toR_T)
    er = copy_on("envelope", R, "env_R"); V("env_T", W(19.2), False); V("env_R", W(19.2), True)
    E(er, 19.2, (-0.45, 0.0, 1.12)); E(er, 19.8, (-0.28, 0.0, 1.05))
    # 19-23: he sighs and counts, head down, thumb going; Teddy shifts his weight, looks out to sea
    K(R, 19.6, rc, toT); K(R, 20.2, (5.0, -0.2, CK - 0.035), toT); K(R, 21.0, rc, toT)
    H(R, 20.4, 0, 0); H(R, 21.0, 0, -0.45)
    def count(t0, t1):
        for i, t in enumerate(frange(t0, t1, 0.35)): E(er, t, (-0.28, 0.0, 1.05 + 0.018 * (i % 2)))
        for i, t in enumerate(frange(t0, t1, 1.4)): H(R, t, 0.05 * (1 if i % 2 else -1), -0.45 - 0.04 * (i % 2))
    count(21.2, 23.4)
    K(T, 20.8, tc, toR_T); go(T, 20.8, 21.6, tc, (6.2, 0.68, CK), toR_T, step=0.8, bob=0.01)
    H(T, 21.2, 0); H(T, 21.8, -0.7, 0.05); H(T, 22.6, -0.7, 0.05)
    # Brandt comes up the steps from below and stops halfway, head and shoulders above the sole, and watches
    K(B, 0, hatch(0), (1, -0.4)); H(B, 0); K(B, 20.0, hatch(0), (1, -0.4))
    K(B, 21.0, hatch(0.25), (1, -0.4)); K(B, 21.7, hatch(0.4), (1, -0.4)); K(B, 22.4, hatch(0.5), (1, -0.5))
    H(B, 22.4, 0); H(B, 23.2, -0.35); H(B, 24.4, -0.35); H(B, 25.0, 0.25); H(B, 25.8, 0.25); H(B, 26.4, 0)     # Ray, then Teddy
    pg = copy_on("pistol", B, "pistol_B"); V("pistol_B", W(20.0), True); E(pg, 20.0, (0.2, 0.12, 0.95))
    # Teddy sees him: a glance past Ray, the smallest nod, eyes straight back
    H(T, 23.0, 0); H(T, 23.4, 0.95, 0); H(T, 23.9, 0.95, -0.15); H(T, 24.2, 0.95, 0.02); H(T, 24.6, 0, 0)
    # 23-28: "Twenty. We said twenty-five." He looks up at Teddy and holds it. "Count it again." A shrug. Ray looks at
    # the bales, a long beat, and starts again.
    H(R, 23.5, 0, -0.45); H(R, 23.9, 0, 0.05); H(R, 26.0, 0, 0.05)
    K(T, 25.0, (6.2, 0.68, CK), toR_T); K(T, 25.4, (6.2, 0.68, CK - 0.05), toR_T); K(T, 25.9, (6.2, 0.68, CK), toR_T)
    H(T, 25.0, 0); H(T, 25.4, 0.15, 0.1); H(T, 26.0, 0, 0)
    H(R, 26.3, -0.9, -0.3); H(R, 27.6, -0.9, -0.3); H(R, 28.2, 0, -0.45); count(28.3, 31.0)
    # Brandt climbs out onto the sole while Ray looks away at the bales; stands; the gun behind his back
    K(B, 26.4, hatch(0.5), (1, -0.5)); K(B, 27.1, hatch(0.75), (1, -0.5)); K(B, 27.8, hatch(1.0), (1, -0.6)); K(B, 29.0, hatch(1.0), (1, -0.6))
    # the first move: barefoot, slow
    b1, b2 = (3.6, 0.95, CK), (3.85, 0.85, CK)      # he stops five feet behind Ray, not on top of him
    go(B, 29.0, 30.8, hatch(1.0), b1, (1, -0.75), step=0.8, bob=0.012)
    # 31-33: Ray stops counting; his head comes up, half a turn toward Teddy; Brandt freezes; Teddy talks him on
    H(R, 31.2, 0, -0.45); H(R, 31.7, 0.25, 0); H(R, 32.9, 0.25, 0); K(B, 33.4, b1, (1, -0.75))
    K(T, 31.4, (6.2, 0.68, CK), toR_T); K(T, 31.9, (6.2, 0.68, CK), toR_T, -0.06); K(T, 33.0, (6.2, 0.68, CK), toR_T)
    H(T, 31.9, 0, -0.1); H(T, 32.3, 0, 0.08); H(T, 32.7, 0, -0.1); H(T, 33.1, 0, 0)
    H(R, 33.3, 0, -0.45); count(33.4, 37.6)
    # the second move: five feet behind him
    go(B, 33.6, 35.8, b1, b2, (1, -1.0), step=0.8, bob=0.012); K(B, 36.6, b2, (0.95, -1.0))
    # 36.6: he raises the gun, and hesitates. Teddy, watching over Ray's shoulder, loses patience: a hard look past Ray
    # and a sharp nod, "do it". Ray feels Teddy's eyes leave him and looks up; Teddy steps out of the way; Ray follows
    # Teddy's look and turns all the way round. Brandt fires as Ray swings at him.
    E(pg, 36.6, (0.2, 0.12, 0.95)); E(pg, 37.1, (-0.42, 0.04, 1.28))
    K(B, 37.1, b2, (0.95, -1.0)); H(B, 37.1, 0); H(B, 37.7, 0.1, -0.08); H(B, 38.6, 0.1, -0.08); H(B, 38.9, 0, 0)
    t_aside = (6.4, 1.0, CK); tp = (6.2, 0.68, CK)
    H(T, 37.0, 0); H(T, 37.3, 0.95, 0.0); H(T, 37.85, 0.95, 0.0); H(T, 38.0, 0.95, -0.28); H(T, 38.15, 0.95, 0.05)
    K(T, 37.85, tp, toR_T); K(T, 38.0, tp, toR_T, -0.07); K(T, 38.2, tp, toR_T)
    go(T, 38.3, 39.0, tp, t_aside, (-0.6, -1), step=0.4, bob=0.015)
    H(R, 37.75, 0, -0.45); H(R, 38.0, 0, 0.02); H(R, 38.45, 0, 0.02); H(R, 38.65, 0.75, 0.0); H(R, 39.25, 0, 0)
    sw = (4.9, -0.1, CK)
    K(R, 38.6, rc, toT); K(R, 39.25, sw, toBn)
    E(er, 38.9, (-0.28, 0.0, 1.05)); E(er, 39.3, (-0.42, 0.1, 1.35))          # he swings the envelope at the gun
    # 38: the shot (real time from here to the splash, not the staging clock). It hits low, but he was off balance from
    # the swing: it throws him back hard (Leonard: "blast back more, like the gun used force"), three stumbling steps
    # in half a second into the transom at the port corner, screen left; over it fast with his weight.
    th = W(39.35)
    flash(th, (4.55, 0.32, CK + 1.1))
    fF = (-1.0, 0.35)
    K(R, th + 0.04, (4.97, -0.13, CK - 0.03), toBn, 0.32, raw=True)
    K(R, th + 0.18, (5.28, -0.3, CK - 0.12), fF, 0.48, raw=True)
    K(R, th + 0.33, (5.6, -0.47, CK - 0.22), fF, 0.5, raw=True)
    K(R, th + 0.5, (5.93, -0.64, CK - 0.12), fF, 0.56, raw=True)
    H(R, th + 0.05, 0, 0.25, raw=True); H(R, th + 0.5, 0, -0.3, raw=True)
    ti = th + 0.52                                               # his back hits the transom
    nb = math.hypot(1.0, -0.45); back = (1.0 / nb, -0.45 / nb)
    piv = (6.15, -0.74, CK + 0.78); sL = 0.8
    for t in frange(ti, ti + 0.3, 1 / FPS):
        tau = (t - ti) / 0.3; thx = 0.56 + 1.4 * tau * (0.6 + 0.4 * tau)
        ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] - sL * ax[0], piv[1] - sL * ax[1], piv[2] - sL * ax[2]), fF, thx, raw=True)
    for t in frange(ti + 0.3, ti + 0.8, 1 / FPS):
        d = t - ti - 0.3; thx = 1.96 + 3.0 * d; ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] + 1.0 * back[0] * d - sL * ax[0], piv[1] + 1.0 * back[1] * d - sL * ax[1], piv[2] - sL * ax[2] - 0.5 * G * d * d), fF, thx, raw=True)
    V(R, ti + 0.85, False); V("env_R", th + 0.04, False)
    for i in range(12):  # the bills burst up into the middle of the frame and come down over the cockpit
        nm = f"bill{i}"; V(nm, 0, False); V(nm, th + 0.04, True)
        flutter(OB[nm], th + 0.04, (4.95, 0.0, CK + 1.3), (random.uniform(0.0, 0.9), random.uniform(0.6, 1.8), random.uniform(1.0, 2.2)), z_water=CK + 0.01, t_max=DUR - th, seed=i)
    # After the fall both go at once to the stern to see if he is dead: Teddy first, Brandt right behind him, gun down.
    K(T, th + 0.1, t_aside, (-0.6, -1), 0.06, raw=True); K(T, th + 0.3, t_aside, (-0.6, -1), raw=True)
    H(T, th + 0.1, 0, 0, raw=True); H(T, th + 0.55, 0.5, -0.1, raw=True)
    tl = (6.15, 0.5, CK)
    K(T, th + 1.1, t_aside, (1, -0.35), raw=True)                 # he turns to the stern over 0.8 s, then goes
    go(T, th + 1.1, th + 1.7, t_aside, tl, (1, -0.35), step=0.35, bob=0.02, raw=True)
    K(T, th + 2.4, tl, (0.35, -1), -0.15, raw=True); H(T, th + 2.4, 0, -0.55, raw=True)   # both end looking screen left, toward where he went over (Leonard)
    K(B, th + 0.6, b2, (0.95, -1.0), raw=True); E(pg, th + 0.6, (-0.42, 0.04, 1.28), raw=True); E(pg, th + 1.0, (-0.3, 0.06, 1.05), raw=True)
    H(B, th + 0.2, 0, -0.1, raw=True); H(B, th + 1.0, 0, 0, raw=True)
    bl = (6.05, -0.25, CK)
    go(B, th + 1.1, th + 2.5, b2, bl, (1, -0.5), step=0.45, bob=0.025, raw=True)
    K(B, th + 3.2, bl, (0.65, -0.75), -0.15, raw=True)   # both face the water where he went in; H(B, th + 3.2, 0, -0.55, raw=True); E(pg, th + 2.85, (-0.4, 0.0, 1.0), raw=True)
    # the camera is bolted to the boat: a jolt when his back hits the transom, a second when he goes off it, then the
    # stern rocks under the shifted weight and settles
    c = camera("SH040_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, ti - 0.04, M, AIM, 32)
    for t in frange(ti, ti + 3.4, 1 / FPS):
        d = t - ti; d2 = t - ti - 0.42
        j = 0.03 * math.exp(-d / 0.22) * math.sin(2 * math.pi * 9 * d)
        j2 = 0.014 * math.exp(-d2 / 0.18) * math.sin(2 * math.pi * 11 * d2) if d2 > 0 else 0
        rock = 0.06 * math.sin(2 * math.pi * d / 1.7) * math.exp(-d / 1.3)
        C(c, t, (M[0], M[1], M[2] + j + j2 + 0.3 * rock), (AIM[0], AIM[1] + 4 * (j + j2), AIM[2] + 4 * (j + j2) + rock), 32)
    C(c, ti + 3.6, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r9():  # (kept; Leonard 2026-12-24: turns too fast for a human, both should look right at the end)  # Shot 5, the count and the shot. Frame 5 angle, locked on the boat. Leonard (2026-12-24): real speed, weight
    # and acting; Brandt comes up from below and waits on the steps watching before he moves; he sneaks up behind Ray in
    # two slow moves; the moment he raises the gun, Ray turns; Ray falls back toward the camera, hits the transom under the
    # lens (the camera jolts) and goes over with his weight. Blocks with a head (no arms) so looks and nods read.
    # Real speed everywhere (Leonard: the uniform speed-up made the opening "comically fast"). Shorter by overlapping
    # actions instead: Ray starts down the ladder while Teddy is still walking aft; W() moves everything after it earlier.
    DUR = 45
    W = lambda t: t if t < 12.2 else t - 1.2
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None, lift=0.0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        if lift: bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, lift))
        bm.to_mesh(me); bm.free(); o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; bh = h - 0.28
        box(n + "_blk", COLS[n], n, (0, 0, bh / 2), (0.3, 0.46, bh))
        hd = box(n + "_hd", tuple(c * 0.85 for c in COLS[n]), n, (0, 0, bh + 0.02), (0.21, 0.2, 0.24), lift=0.5)
        box(n + "_face", None, n + "_hd", (-0.52, 0, 0.6), (0.08, 0.75, 0.32), mark)    # face mark on the head: front is -x
        V(n, 0, True); V(n + "_hip", 0, False)
    LAST = {}
    def K(n, t, pos, f, tilt=0.0, raw=False):
        """Body of n at t: feet at pos, facing f, lean tilt (+ back, - forward). Yaw takes the short way round."""
        y = math.atan2(-f[1], -f[0]) if isinstance(f, tuple) else f
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y); fr = F(t if raw else W(t))
        o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
    def H(n, t, turn=0.0, look=0.0, raw=False):
        """Head of n: turn (radians, + to his left), look (+ up, - down)."""
        o = OB[n + "_hd"]; o.rotation_euler = (0, look, turn); o.keyframe_insert("rotation_euler", frame=F(t if raw else W(t)))  # y+ tips the face down
    def go(n, t0, t1, p0, p1, f, step=0.55, bob=0.025, raw=False):
        """Walk with weight: eased start and stop, the body dips a little on each step."""
        k = max(1, round((t1 - t0) / (step / 2)))
        for i in range(k + 1):
            u = i / k; e = u * u * (3 - 2 * u); t = t0 + (t1 - t0) * u
            z = p0[2] + (p1[2] - p0[2]) * e - (bob if i % 2 and 0 < i < k else 0)
            K(n, t, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e, z), f, raw=raw)
    def copy_on(prop, n, name):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = name; c.parent = OB[n]; c.rotation_euler = (0, 0, 0); V(name, 0, False); return c
    def E(o, t, loc, raw=False):
        o.location = loc; o.keyframe_insert("location", frame=F(t if raw else W(t)))
    V("envelope", 0, False); V("pistol", 0, False)
    rc, tc = (5.0, -0.2, CK), (6.1, 0.6, CK)
    toT, toR_T, toBn = (1.1, 0.8), (-1.1, -0.8), (-0.9, 0.95)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.95 * (1 - k))       # the companionway from below, by the ladder
    # 0-8: the empty cockpit; Teddy comes up from below, looks up for Ray on the flybridge, walks aft, gets the envelope out
    K(T, 0, hatch(0), (1, 0)); K(T, 1.0, hatch(0), (1, 0)); H(T, 0)
    for i, k in enumerate((0.3, 0.55, 0.8, 1.0)): K(T, 1.6 + 0.7 * i, hatch(k), (1, 0))
    H(T, 3.8, 0); H(T, 4.4, 0.6, 0.5); H(T, 5.4, 0.6, 0.5); H(T, 5.9, 0, 0)
    go(T, 5.9, 8.6, hatch(1.0), tc, (1, -0.15)); K(T, 9.4, tc, (-1, 0.4)); H(T, 9.4, 0, 0.35)   # turns, looks up at the ladder
    et = copy_on("envelope", T, "env_T"); V("env_T", W(9.8), True); E(et, 9.8, (0.1, 0.1, 0.95)); E(et, 10.3, (-0.25, 0.1, 1.05))
    E(et, 11.0, (-0.25, 0.1, 1.08)); E(et, 11.3, (-0.25, 0.1, 1.02)); E(et, 11.6, (-0.25, 0.1, 1.08)); E(et, 11.9, (-0.25, 0.1, 1.02))
    # 7-15: Ray down the ladder rung by rung, a look aft at the bottom, then aft into his place, his back to the cabin
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 5.6, (lx, ly, FB + 0.9), (-1, 0)); H(R, 0)
    zs = [FB + 0.9 - (FB + 0.9 - CK) * (i + 1) / 7 for i in range(7)]       # seven rungs, 0.7 s each
    for i, z in enumerate(zs): K(R, 5.6 + 0.7 * i + 0.45, (lx, ly, z), (-1, 0)); K(R, 5.6 + 0.7 * (i + 1), (lx, ly, z), (-1, 0))
    K(R, 12.2, (lx + 0.05, ly, CK), (-1, 0)); K(R, 13.0, (lx + 0.15, ly - 0.05, CK), (1, -0.6))
    go(R, 13.0, 15.6, (lx + 0.15, ly - 0.05, CK), rc, (1, -0.9)); K(R, 16.2, rc, toT)
    K(T, 12.4, tc, (-1, 0.4)); K(T, 13.4, tc, (-1, -0.2)); H(T, 13.4, 0, 0); K(T, 15.8, tc, toR_T)       # Teddy follows him with his eyes
    # 16-19: "Count it." "I trust you." "Just count it, Ray." Teddy holds it out; Ray shakes his head; Teddy leans in
    E(et, 16.2, (-0.25, 0.1, 1.05)); E(et, 16.7, (-0.42, 0.1, 1.12)); E(et, 18.2, (-0.42, 0.1, 1.12)); E(et, 18.6, (-0.5, 0.1, 1.12))
    H(R, 16.4, 0); H(R, 16.8, 0.2); H(R, 17.2, -0.2); H(R, 17.6, 0.15); H(R, 18.0, 0)
    K(T, 18.0, tc, toR_T); K(T, 18.6, tc, toR_T, -0.07); K(T, 19.6, tc, toR_T, -0.07); K(T, 20.3, tc, toR_T)
    er = copy_on("envelope", R, "env_R"); V("env_T", W(19.2), False); V("env_R", W(19.2), True)
    E(er, 19.2, (-0.45, 0.0, 1.12)); E(er, 19.8, (-0.28, 0.0, 1.05))
    # 19-23: he sighs and counts, head down, thumb going; Teddy shifts his weight, looks out to sea
    K(R, 19.6, rc, toT); K(R, 20.2, (5.0, -0.2, CK - 0.035), toT); K(R, 21.0, rc, toT)
    H(R, 20.4, 0, 0); H(R, 21.0, 0, -0.45)
    def count(t0, t1):
        for i, t in enumerate(frange(t0, t1, 0.35)): E(er, t, (-0.28, 0.0, 1.05 + 0.018 * (i % 2)))
        for i, t in enumerate(frange(t0, t1, 1.4)): H(R, t, 0.05 * (1 if i % 2 else -1), -0.45 - 0.04 * (i % 2))
    count(21.2, 23.4)
    K(T, 20.8, tc, toR_T); go(T, 20.8, 21.6, tc, (6.2, 0.68, CK), toR_T, step=0.8, bob=0.01)
    H(T, 21.2, 0); H(T, 21.8, -0.7, 0.05); H(T, 22.6, -0.7, 0.05)
    # Brandt comes up the steps from below and stops halfway, head and shoulders above the sole, and watches
    K(B, 0, hatch(0), (1, -0.4)); H(B, 0); K(B, 20.0, hatch(0), (1, -0.4))
    K(B, 21.0, hatch(0.25), (1, -0.4)); K(B, 21.7, hatch(0.4), (1, -0.4)); K(B, 22.4, hatch(0.5), (1, -0.5))
    H(B, 22.4, 0); H(B, 23.2, -0.35); H(B, 24.4, -0.35); H(B, 25.0, 0.25); H(B, 25.8, 0.25); H(B, 26.4, 0)     # Ray, then Teddy
    pg = copy_on("pistol", B, "pistol_B"); V("pistol_B", W(20.0), True); E(pg, 20.0, (0.2, 0.12, 0.95))
    # Teddy sees him: a glance past Ray, the smallest nod, eyes straight back
    H(T, 23.0, 0); H(T, 23.4, 0.95, 0); H(T, 23.9, 0.95, -0.15); H(T, 24.2, 0.95, 0.02); H(T, 24.6, 0, 0)
    # 23-28: "Twenty. We said twenty-five." He looks up at Teddy and holds it. "Count it again." A shrug. Ray looks at
    # the bales, a long beat, and starts again.
    H(R, 23.5, 0, -0.45); H(R, 23.9, 0, 0.05); H(R, 26.0, 0, 0.05)
    K(T, 25.0, (6.2, 0.68, CK), toR_T); K(T, 25.4, (6.2, 0.68, CK - 0.05), toR_T); K(T, 25.9, (6.2, 0.68, CK), toR_T)
    H(T, 25.0, 0); H(T, 25.4, 0.15, 0.1); H(T, 26.0, 0, 0)
    H(R, 26.3, -0.9, -0.3); H(R, 27.6, -0.9, -0.3); H(R, 28.2, 0, -0.45); count(28.3, 31.0)
    # Brandt climbs out onto the sole while Ray looks away at the bales; stands; the gun behind his back
    K(B, 26.4, hatch(0.5), (1, -0.5)); K(B, 27.1, hatch(0.75), (1, -0.5)); K(B, 27.8, hatch(1.0), (1, -0.6)); K(B, 29.0, hatch(1.0), (1, -0.6))
    # the first move: barefoot, slow
    b1, b2 = (3.6, 0.95, CK), (3.85, 0.85, CK)      # he stops five feet behind Ray, not on top of him
    go(B, 29.0, 30.8, hatch(1.0), b1, (1, -0.75), step=0.8, bob=0.012)
    # 31-33: Ray stops counting; his head comes up, half a turn toward Teddy; Brandt freezes; Teddy talks him on
    H(R, 31.2, 0, -0.45); H(R, 31.7, 0.25, 0); H(R, 32.9, 0.25, 0); K(B, 33.4, b1, (1, -0.75))
    K(T, 31.4, (6.2, 0.68, CK), toR_T); K(T, 31.9, (6.2, 0.68, CK), toR_T, -0.06); K(T, 33.0, (6.2, 0.68, CK), toR_T)
    H(T, 31.9, 0, -0.1); H(T, 32.3, 0, 0.08); H(T, 32.7, 0, -0.1); H(T, 33.1, 0, 0)
    H(R, 33.3, 0, -0.45); count(33.4, 37.6)
    # the second move: five feet behind him
    go(B, 33.6, 35.8, b1, b2, (1, -1.0), step=0.8, bob=0.012); K(B, 36.6, b2, (0.95, -1.0))
    # 36.6: he raises the gun, and hesitates. Teddy, watching over Ray's shoulder, loses patience: a hard look past Ray
    # and a sharp nod, "do it". Ray feels Teddy's eyes leave him and looks up; Teddy steps out of the way; Ray follows
    # Teddy's look and turns all the way round. Brandt fires as Ray swings at him.
    E(pg, 36.6, (0.2, 0.12, 0.95)); E(pg, 37.1, (-0.42, 0.04, 1.28))
    K(B, 37.1, b2, (0.95, -1.0)); H(B, 37.1, 0); H(B, 37.7, 0.1, -0.08); H(B, 38.6, 0.1, -0.08); H(B, 38.9, 0, 0)
    t_aside = (6.4, 1.0, CK); tp = (6.2, 0.68, CK)
    H(T, 37.0, 0); H(T, 37.3, 0.95, 0.0); H(T, 37.85, 0.95, 0.0); H(T, 38.0, 0.95, -0.28); H(T, 38.15, 0.95, 0.05)
    K(T, 37.85, tp, toR_T); K(T, 38.0, tp, toR_T, -0.07); K(T, 38.2, tp, toR_T)
    go(T, 38.3, 39.0, tp, t_aside, (-0.6, -1), step=0.4, bob=0.015)
    H(R, 37.75, 0, -0.45); H(R, 38.0, 0, 0.02); H(R, 38.45, 0, 0.02); H(R, 38.65, 0.75, 0.0); H(R, 39.25, 0, 0)
    sw = (4.9, -0.1, CK)
    K(R, 38.6, rc, toT); K(R, 39.25, sw, toBn)
    E(er, 38.9, (-0.28, 0.0, 1.05)); E(er, 39.3, (-0.42, 0.1, 1.35))          # he swings the envelope at the gun
    # 38: the shot (real time from here to the splash, not the staging clock). It hits low, but he was off balance from
    # the swing: it throws him back hard (Leonard: "blast back more, like the gun used force"), three stumbling steps
    # in half a second into the transom at the port corner, screen left; over it fast with his weight.
    th = W(39.35)
    flash(th, (4.55, 0.32, CK + 1.1))
    fF = (-1.0, 0.35)
    K(R, th + 0.04, (4.97, -0.13, CK - 0.03), toBn, 0.32, raw=True)
    K(R, th + 0.18, (5.28, -0.3, CK - 0.12), fF, 0.48, raw=True)
    K(R, th + 0.33, (5.6, -0.47, CK - 0.22), fF, 0.5, raw=True)
    K(R, th + 0.5, (5.93, -0.64, CK - 0.12), fF, 0.56, raw=True)
    H(R, th + 0.05, 0, 0.25, raw=True); H(R, th + 0.5, 0, -0.3, raw=True)
    ti = th + 0.52                                               # his back hits the transom
    nb = math.hypot(1.0, -0.45); back = (1.0 / nb, -0.45 / nb)
    piv = (6.15, -0.74, CK + 0.78); sL = 0.8
    for t in frange(ti, ti + 0.3, 1 / FPS):
        tau = (t - ti) / 0.3; thx = 0.56 + 1.4 * tau * (0.6 + 0.4 * tau)
        ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] - sL * ax[0], piv[1] - sL * ax[1], piv[2] - sL * ax[2]), fF, thx, raw=True)
    for t in frange(ti + 0.3, ti + 0.8, 1 / FPS):
        d = t - ti - 0.3; thx = 1.96 + 3.0 * d; ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] + 1.0 * back[0] * d - sL * ax[0], piv[1] + 1.0 * back[1] * d - sL * ax[1], piv[2] - sL * ax[2] - 0.5 * G * d * d), fF, thx, raw=True)
    V(R, ti + 0.85, False); V("env_R", th + 0.04, False)
    for i in range(12):  # the bills burst up into the middle of the frame and come down over the cockpit
        nm = f"bill{i}"; V(nm, 0, False); V(nm, th + 0.04, True)
        flutter(OB[nm], th + 0.04, (4.95, 0.0, CK + 1.3), (random.uniform(0.0, 0.9), random.uniform(0.6, 1.8), random.uniform(1.0, 2.2)), z_water=CK + 0.01, t_max=DUR - th, seed=i)
    # After the fall both go at once to the stern to see if he is dead: Teddy first, Brandt right behind him, gun down.
    K(T, th + 0.1, t_aside, (-0.6, -1), 0.06, raw=True); K(T, th + 0.3, t_aside, (-0.6, -1), raw=True)
    H(T, th + 0.1, 0, 0, raw=True); H(T, th + 0.55, 0.5, -0.1, raw=True)
    tl = (6.15, 0.65, CK)
    go(T, th + 0.85, th + 1.45, t_aside, tl, (1, -0.35), step=0.35, bob=0.02, raw=True)
    K(T, th + 1.8, tl, (1, -0.35), -0.15, raw=True); H(T, th + 1.8, 0.35, -0.6, raw=True)
    K(B, th + 0.6, b2, (0.95, -1.0), raw=True); E(pg, th + 0.6, (-0.42, 0.04, 1.28), raw=True); E(pg, th + 1.0, (-0.3, 0.06, 1.05), raw=True)
    H(B, th + 0.2, 0, -0.1, raw=True); H(B, th + 1.0, 0, 0, raw=True)
    bl = (6.05, -0.25, CK)
    go(B, th + 1.1, th + 2.5, b2, bl, (1, -0.5), step=0.45, bob=0.025, raw=True)
    K(B, th + 2.85, bl, (1, -0.35), -0.15, raw=True); H(B, th + 2.9, 0.1, -0.6, raw=True); E(pg, th + 2.85, (-0.4, 0.0, 1.0), raw=True)
    # the camera is bolted to the boat: a jolt when his back hits the transom, a second when he goes off it, then the
    # stern rocks under the shifted weight and settles
    c = camera("SH040R9_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, ti - 0.04, M, AIM, 32)
    for t in frange(ti, ti + 3.4, 1 / FPS):
        d = t - ti; d2 = t - ti - 0.42
        j = 0.03 * math.exp(-d / 0.22) * math.sin(2 * math.pi * 9 * d)
        j2 = 0.014 * math.exp(-d2 / 0.18) * math.sin(2 * math.pi * 11 * d2) if d2 > 0 else 0
        rock = 0.06 * math.sin(2 * math.pi * d / 1.7) * math.exp(-d / 1.3)
        C(c, t, (M[0], M[1], M[2] + j + j2 + 0.3 * rock), (AIM[0], AIM[1] + 4 * (j + j2), AIM[2] + 4 * (j + j2) + rock), 32)
    C(c, ti + 3.6, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r8():  # (kept; Leonard 2026-12-24: opening comically fast, Ray noticing not believable, they must check the side fast)  # Shot 5, the count and the shot. Frame 5 angle, locked on the boat. Leonard (2026-12-24): real speed, weight
    # and acting; Brandt comes up from below and waits on the steps watching before he moves; he sneaks up behind Ray in
    # two slow moves; the moment he raises the gun, Ray turns; Ray falls back toward the camera, hits the transom under the
    # lens (the camera jolts) and goes over with his weight. Blocks with a head (no arms) so looks and nods read.
    DUR = 48                     # the staging below is written on this clock; KS plays it faster (Leonard: a little shorter)
    KS = 0.87
    setup(round(DUR * KS), {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None, lift=0.0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        if lift: bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, lift))
        bm.to_mesh(me); bm.free(); o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; bh = h - 0.28
        box(n + "_blk", COLS[n], n, (0, 0, bh / 2), (0.3, 0.46, bh))
        hd = box(n + "_hd", tuple(c * 0.85 for c in COLS[n]), n, (0, 0, bh + 0.02), (0.21, 0.2, 0.24), lift=0.5)
        box(n + "_face", None, n + "_hd", (-0.52, 0, 0.6), (0.08, 0.75, 0.32), mark)    # face mark on the head: front is -x
        V(n, 0, True); V(n + "_hip", 0, False)
    LAST = {}
    def K(n, t, pos, f, tilt=0.0, raw=False):
        """Body of n at t: feet at pos, facing f, lean tilt (+ back, - forward). Yaw takes the short way round."""
        y = math.atan2(-f[1], -f[0]) if isinstance(f, tuple) else f
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y); fr = F(t if raw else t * KS)
        o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
    def H(n, t, turn=0.0, look=0.0):
        """Head of n: turn (radians, + to his left), look (+ up, - down)."""
        o = OB[n + "_hd"]; o.rotation_euler = (0, look, turn); o.keyframe_insert("rotation_euler", frame=F(t * KS))  # y+ tips the face down
    def go(n, t0, t1, p0, p1, f, step=0.55, bob=0.025):
        """Walk with weight: eased start and stop, the body dips a little on each step."""
        k = max(1, round((t1 - t0) / (step / 2)))
        for i in range(k + 1):
            u = i / k; e = u * u * (3 - 2 * u); t = t0 + (t1 - t0) * u
            z = p0[2] + (p1[2] - p0[2]) * e - (bob if i % 2 and 0 < i < k else 0)
            K(n, t, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e, z), f)
    def copy_on(prop, n, name):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = name; c.parent = OB[n]; c.rotation_euler = (0, 0, 0); V(name, 0, False); return c
    def E(o, t, loc):
        o.location = loc; o.keyframe_insert("location", frame=F(t * KS))
    V("envelope", 0, False); V("pistol", 0, False)
    rc, tc = (5.0, -0.2, CK), (6.1, 0.6, CK)
    toT, toR_T, toBn = (1.1, 0.8), (-1.1, -0.8), (-0.9, 0.95)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.95 * (1 - k))       # the companionway from below, by the ladder
    # 0-8: the empty cockpit; Teddy comes up from below, looks up for Ray on the flybridge, walks aft, gets the envelope out
    K(T, 0, hatch(0), (1, 0)); K(T, 1.0, hatch(0), (1, 0)); H(T, 0)
    for i, k in enumerate((0.3, 0.55, 0.8, 1.0)): K(T, 1.6 + 0.7 * i, hatch(k), (1, 0))
    H(T, 3.8, 0); H(T, 4.4, 0.6, 0.5); H(T, 5.4, 0.6, 0.5); H(T, 5.9, 0, 0)
    go(T, 5.9, 8.6, hatch(1.0), tc, (1, -0.15)); K(T, 9.4, tc, (-1, 0.4)); H(T, 9.4, 0, 0.35)   # turns, looks up at the ladder
    et = copy_on("envelope", T, "env_T"); V("env_T", 9.8 * KS, True); E(et, 9.8, (0.1, 0.1, 0.95)); E(et, 10.3, (-0.25, 0.1, 1.05))
    E(et, 11.0, (-0.25, 0.1, 1.08)); E(et, 11.3, (-0.25, 0.1, 1.02)); E(et, 11.6, (-0.25, 0.1, 1.08)); E(et, 11.9, (-0.25, 0.1, 1.02))
    # 7-15: Ray down the ladder rung by rung, a look aft at the bottom, then aft into his place, his back to the cabin
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 7.0, (lx, ly, FB + 0.9), (-1, 0)); H(R, 0)
    zs = [FB + 0.9 - (FB + 0.9 - CK) * (i + 1) / 8 for i in range(8)]
    for i, z in enumerate(zs): K(R, 7.0 + 0.55 * i + 0.35, (lx, ly, z), (-1, 0)); K(R, 7.0 + 0.55 * (i + 1), (lx, ly, z), (-1, 0))
    K(R, 12.2, (lx + 0.05, ly, CK), (-1, 0)); K(R, 13.0, (lx + 0.15, ly - 0.05, CK), (1, -0.6))
    go(R, 13.0, 15.6, (lx + 0.15, ly - 0.05, CK), rc, (1, -0.9)); K(R, 16.2, rc, toT)
    K(T, 12.4, tc, (-1, 0.4)); K(T, 13.4, tc, (-1, -0.2)); H(T, 13.4, 0, 0); K(T, 15.8, tc, toR_T)       # Teddy follows him with his eyes
    # 16-19: "Count it." "I trust you." "Just count it, Ray." Teddy holds it out; Ray shakes his head; Teddy leans in
    E(et, 16.2, (-0.25, 0.1, 1.05)); E(et, 16.7, (-0.42, 0.1, 1.12)); E(et, 18.2, (-0.42, 0.1, 1.12)); E(et, 18.6, (-0.5, 0.1, 1.12))
    H(R, 16.4, 0); H(R, 16.8, 0.2); H(R, 17.2, -0.2); H(R, 17.6, 0.15); H(R, 18.0, 0)
    K(T, 18.0, tc, toR_T); K(T, 18.6, tc, toR_T, -0.07); K(T, 19.6, tc, toR_T, -0.07); K(T, 20.3, tc, toR_T)
    er = copy_on("envelope", R, "env_R"); V("env_T", 19.2 * KS, False); V("env_R", 19.2 * KS, True)
    E(er, 19.2, (-0.45, 0.0, 1.12)); E(er, 19.8, (-0.28, 0.0, 1.05))
    # 19-23: he sighs and counts, head down, thumb going; Teddy shifts his weight, looks out to sea
    K(R, 19.6, rc, toT); K(R, 20.2, (5.0, -0.2, CK - 0.035), toT); K(R, 21.0, rc, toT)
    H(R, 20.4, 0, 0); H(R, 21.0, 0, -0.45)
    def count(t0, t1):
        for i, t in enumerate(frange(t0, t1, 0.35)): E(er, t, (-0.28, 0.0, 1.05 + 0.018 * (i % 2)))
        for i, t in enumerate(frange(t0, t1, 1.4)): H(R, t, 0.05 * (1 if i % 2 else -1), -0.45 - 0.04 * (i % 2))
    count(21.2, 23.4)
    K(T, 20.8, tc, toR_T); go(T, 20.8, 21.6, tc, (6.2, 0.68, CK), toR_T, step=0.8, bob=0.01)
    H(T, 21.2, 0); H(T, 21.8, -0.7, 0.05); H(T, 22.6, -0.7, 0.05)
    # Brandt comes up the steps from below and stops halfway, head and shoulders above the sole, and watches
    K(B, 0, hatch(0), (1, -0.4)); H(B, 0); K(B, 20.0, hatch(0), (1, -0.4))
    K(B, 21.0, hatch(0.25), (1, -0.4)); K(B, 21.7, hatch(0.4), (1, -0.4)); K(B, 22.4, hatch(0.5), (1, -0.5))
    H(B, 22.4, 0); H(B, 23.2, -0.35); H(B, 24.4, -0.35); H(B, 25.0, 0.25); H(B, 25.8, 0.25); H(B, 26.4, 0)     # Ray, then Teddy
    pg = copy_on("pistol", B, "pistol_B"); V("pistol_B", 20.0 * KS, True); E(pg, 20.0, (0.2, 0.12, 0.95))
    # Teddy sees him: a glance past Ray, the smallest nod, eyes straight back
    H(T, 23.0, 0); H(T, 23.4, 0.95, 0); H(T, 23.9, 0.95, -0.15); H(T, 24.2, 0.95, 0.02); H(T, 24.6, 0, 0)
    # 23-28: "Twenty. We said twenty-five." He looks up at Teddy and holds it. "Count it again." A shrug. Ray looks at
    # the bales, a long beat, and starts again.
    H(R, 23.5, 0, -0.45); H(R, 23.9, 0, 0.05); H(R, 26.0, 0, 0.05)
    K(T, 25.0, (6.2, 0.68, CK), toR_T); K(T, 25.4, (6.2, 0.68, CK - 0.05), toR_T); K(T, 25.9, (6.2, 0.68, CK), toR_T)
    H(T, 25.0, 0); H(T, 25.4, 0.15, 0.1); H(T, 26.0, 0, 0)
    H(R, 26.3, -0.9, -0.3); H(R, 27.6, -0.9, -0.3); H(R, 28.2, 0, -0.45); count(28.3, 31.0)
    # Brandt climbs out onto the sole while Ray looks away at the bales; stands; the gun behind his back
    K(B, 26.4, hatch(0.5), (1, -0.5)); K(B, 27.1, hatch(0.75), (1, -0.5)); K(B, 27.8, hatch(1.0), (1, -0.6)); K(B, 29.0, hatch(1.0), (1, -0.6))
    # the first move: barefoot, slow
    b1, b2 = (3.75, 0.9, CK), (4.1, 0.75, CK)
    go(B, 29.0, 31.4, hatch(1.0), b1, (1, -0.75), step=0.8, bob=0.012)
    # 31-33: Ray stops counting; his head comes up, half a turn toward Teddy; Brandt freezes; Teddy talks him on
    H(R, 31.2, 0, -0.45); H(R, 31.7, 0.25, 0); H(R, 32.9, 0.25, 0); K(B, 33.4, b1, (1, -0.75))
    K(T, 31.4, (6.2, 0.68, CK), toR_T); K(T, 31.9, (6.2, 0.68, CK), toR_T, -0.06); K(T, 33.0, (6.2, 0.68, CK), toR_T)
    H(T, 31.9, 0, -0.1); H(T, 32.3, 0, 0.08); H(T, 32.7, 0, -0.1); H(T, 33.1, 0, 0)
    H(R, 33.3, 0, -0.45); count(33.4, 37.0)
    # the second move: four feet behind him
    go(B, 33.6, 36.2, b1, b2, (1, -1.0), step=0.8, bob=0.012); K(B, 36.6, b2, (0.95, -1.0))
    # 36.6: he raises the gun; Teddy steps out of the way; Ray sees Teddy move and turns all the way round into the gun
    E(pg, 36.6, (0.2, 0.12, 0.95)); E(pg, 37.1, (-0.42, 0.04, 1.28))
    t_aside = (6.4, 1.0, CK)
    K(T, 36.8, (6.2, 0.68, CK), toR_T); go(T, 36.8, 37.6, (6.2, 0.68, CK), t_aside, (-0.6, -1), step=0.4, bob=0.015)
    H(R, 37.0, 0, -0.45); H(R, 37.25, 0.0, 0.0); H(R, 37.45, 0.6, 0.0); H(R, 38.0, 0, 0)
    sw = (4.9, -0.1, CK)
    K(R, 37.35, rc, toT); K(R, 37.95, sw, toBn)
    E(er, 37.6, (-0.28, 0.0, 1.05)); E(er, 37.95, (-0.42, 0.1, 1.35))          # he swings the envelope at the gun
    # 38: the shot (real time from here to the splash, not the staging clock). It hits low, but he was off balance from
    # the swing: it throws him back hard (Leonard: "blast back more, like the gun used force"), three stumbling steps
    # in half a second into the transom at the port corner, screen left; over it fast with his weight.
    th = 38.05 * KS
    flash(th, (4.55, 0.32, CK + 1.1))
    fF = (-1.0, 0.35)
    K(R, th + 0.04, (4.97, -0.13, CK - 0.03), toBn, 0.32, raw=True)
    K(R, th + 0.18, (5.28, -0.3, CK - 0.12), fF, 0.48, raw=True)
    K(R, th + 0.33, (5.6, -0.47, CK - 0.22), fF, 0.5, raw=True)
    K(R, th + 0.5, (5.93, -0.64, CK - 0.12), fF, 0.56, raw=True)
    H(R, (th + 0.05) / KS, 0, 0.25); H(R, (th + 0.5) / KS, 0, -0.3)
    ti = th + 0.52                                               # his back hits the transom
    nb = math.hypot(1.0, -0.45); back = (1.0 / nb, -0.45 / nb)
    piv = (6.15, -0.74, CK + 0.78); sL = 0.8
    for t in frange(ti, ti + 0.3, 1 / FPS):
        tau = (t - ti) / 0.3; thx = 0.56 + 1.4 * tau * (0.6 + 0.4 * tau)
        ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] - sL * ax[0], piv[1] - sL * ax[1], piv[2] - sL * ax[2]), fF, thx, raw=True)
    for t in frange(ti + 0.3, ti + 0.8, 1 / FPS):
        d = t - ti - 0.3; thx = 1.96 + 3.0 * d; ax = (back[0] * math.sin(thx), back[1] * math.sin(thx), math.cos(thx))
        K(R, t, (piv[0] + 1.0 * back[0] * d - sL * ax[0], piv[1] + 1.0 * back[1] * d - sL * ax[1], piv[2] - sL * ax[2] - 0.5 * G * d * d), fF, thx, raw=True)
    V(R, ti + 0.85, False); V("env_R", th + 0.04, False)
    for i in range(12):  # the bills burst up into the middle of the frame and come down over the cockpit
        nm = f"bill{i}"; V(nm, 0, False); V(nm, th + 0.04, True)
        flutter(OB[nm], th + 0.04, (4.95, 0.0, CK + 1.3), (random.uniform(0.0, 0.9), random.uniform(0.6, 1.8), random.uniform(1.0, 2.2)), z_water=CK + 0.01, t_max=DUR * KS - th, seed=i)
    # 38-48: Teddy flinches and freezes; then goes to the transom and looks over; Brandt holds his aim, lowers it,
    # stands a moment, then walks aft to look too. They lean over the stern, looking down at the water under the lens.
    K(T, 37.6, t_aside, (-0.6, -1)); K(T, 38.2, t_aside, (-0.6, -1), 0.06); K(T, 38.6, t_aside, (-0.6, -1))
    H(T, 38.2, 0, 0); H(T, 39.6, 0.5, -0.1); K(T, 40.9, t_aside, (-0.6, -1))
    tl = (6.2, 0.82, CK)
    go(T, 41.0, 42.2, t_aside, tl, (-0.2, -1), step=0.5, bob=0.02); K(T, 42.6, tl, (-1, -0.5)); K(T, 43.0, tl, (-1, -0.5), 0.0)
    K(T, 43.4, tl, (-1, -0.2), 0.0); H(T, 42.6, 0, 0); H(T, 43.2, -0.6, -0.6); H(T, DUR, -0.6, -0.65)
    K(B, 37.1, b2, (0.95, -1.0)); K(B, 39.8, b2, (0.95, -1.0)); E(pg, 39.8, (-0.42, 0.04, 1.28)); E(pg, 40.6, (-0.3, 0.06, 1.05))
    H(B, 37.1, 0); H(B, 39.6, 0, -0.1); K(B, 42.2, b2, (1, -0.7))
    bl = (6.1, -0.25, CK)
    go(B, 42.6, 45.0, b2, bl, (1, -0.45), step=0.6, bob=0.02); K(B, 45.5, bl, (1, -0.1)); H(B, 45.0, 0, 0); H(B, 45.6, 0, -0.7)
    E(pg, 45.0, (-0.3, 0.06, 1.05)); E(pg, 45.6, (-0.35, 0.0, 1.0)); H(B, DUR, 0, -0.72)
    # the camera is bolted to the boat: a jolt when his back hits the transom, a second when he goes off it, then the
    # stern rocks under the shifted weight and settles
    c = camera("SH040R8_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, ti - 0.04, M, AIM, 32)
    for t in frange(ti, ti + 3.4, 1 / FPS):
        d = t - ti; d2 = t - ti - 0.42
        j = 0.03 * math.exp(-d / 0.22) * math.sin(2 * math.pi * 9 * d)
        j2 = 0.014 * math.exp(-d2 / 0.18) * math.sin(2 * math.pi * 11 * d2) if d2 > 0 else 0
        rock = 0.06 * math.sin(2 * math.pi * d / 1.7) * math.exp(-d / 1.3)
        C(c, t, (M[0], M[1], M[2] + j + j2 + 0.3 * rock), (AIM[0], AIM[1] + 4 * (j + j2), AIM[2] + 4 * (j + j2) + rock), 32)
    C(c, ti + 3.6, M, AIM, 32); C(c, DUR * KS, M, AIM, 32)


@shot
def sh040_r7():  # (kept; Leonard 2026-12-24: heads looked up for down, a bit slow, fall too slow and under the lens)  # Shot 5, the count and the shot. Frame 5 angle, locked on the boat. Leonard (2026-12-24): real speed, weight
    # and acting; Brandt comes up from below and waits on the steps watching before he moves; he sneaks up behind Ray in
    # two slow moves; the moment he raises the gun, Ray turns; Ray falls back toward the camera, hits the transom under the
    # lens (the camera jolts) and goes over with his weight. Blocks with a head (no arms) so looks and nods read.
    DUR = 48
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None, lift=0.0):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        if lift: bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, lift))
        bm.to_mesh(me); bm.free(); o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; bh = h - 0.28
        box(n + "_blk", COLS[n], n, (0, 0, bh / 2), (0.3, 0.46, bh))
        hd = box(n + "_hd", tuple(c * 0.85 for c in COLS[n]), n, (0, 0, bh + 0.02), (0.21, 0.2, 0.24), lift=0.5)
        box(n + "_face", None, n + "_hd", (-0.52, 0, 0.6), (0.08, 0.75, 0.32), mark)    # face mark on the head: front is -x
        V(n, 0, True); V(n + "_hip", 0, False)
    LAST = {}
    def K(n, t, pos, f, tilt=0.0):
        """Body of n at t: feet at pos, facing f, lean tilt (+ back, - forward). Yaw takes the short way round."""
        y = math.atan2(-f[1], -f[0]) if isinstance(f, tuple) else f
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y)
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    def H(n, t, turn=0.0, look=0.0):
        """Head of n: turn (radians, + to his left), look (+ up, - down)."""
        o = OB[n + "_hd"]; o.rotation_euler = (0, -look, turn); o.keyframe_insert("rotation_euler", frame=F(t))
    def go(n, t0, t1, p0, p1, f, step=0.55, bob=0.025):
        """Walk with weight: eased start and stop, the body dips a little on each step."""
        k = max(1, round((t1 - t0) / (step / 2)))
        for i in range(k + 1):
            u = i / k; e = u * u * (3 - 2 * u); t = t0 + (t1 - t0) * u
            z = p0[2] + (p1[2] - p0[2]) * e - (bob if i % 2 and 0 < i < k else 0)
            K(n, t, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e, z), f)
    def copy_on(prop, n, name):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = name; c.parent = OB[n]; c.rotation_euler = (0, 0, 0); V(name, 0, False); return c
    def E(o, t, loc):
        o.location = loc; o.keyframe_insert("location", frame=F(t))
    V("envelope", 0, False); V("pistol", 0, False)
    rc, tc = (5.0, -0.2, CK), (6.1, 0.6, CK)
    toT, toR_T, toBn = (1.1, 0.8), (-1.1, -0.8), (-0.9, 0.95)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.95 * (1 - k))       # the companionway from below, by the ladder
    # 0-8: the empty cockpit; Teddy comes up from below, looks up for Ray on the flybridge, walks aft, gets the envelope out
    K(T, 0, hatch(0), (1, 0)); K(T, 1.0, hatch(0), (1, 0)); H(T, 0)
    for i, k in enumerate((0.3, 0.55, 0.8, 1.0)): K(T, 1.6 + 0.7 * i, hatch(k), (1, 0))
    H(T, 3.8, 0); H(T, 4.4, 0.6, 0.5); H(T, 5.4, 0.6, 0.5); H(T, 5.9, 0, 0)
    go(T, 5.9, 8.6, hatch(1.0), tc, (1, -0.15)); K(T, 9.4, tc, (-1, 0.4)); H(T, 9.4, 0, 0.35)   # turns, looks up at the ladder
    et = copy_on("envelope", T, "env_T"); V("env_T", 9.8, True); E(et, 9.8, (0.1, 0.1, 0.95)); E(et, 10.3, (-0.25, 0.1, 1.05))
    E(et, 11.0, (-0.25, 0.1, 1.08)); E(et, 11.3, (-0.25, 0.1, 1.02)); E(et, 11.6, (-0.25, 0.1, 1.08)); E(et, 11.9, (-0.25, 0.1, 1.02))
    # 7-15: Ray down the ladder rung by rung, a look aft at the bottom, then aft into his place, his back to the cabin
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 7.0, (lx, ly, FB + 0.9), (-1, 0)); H(R, 0)
    zs = [FB + 0.9 - (FB + 0.9 - CK) * (i + 1) / 8 for i in range(8)]
    for i, z in enumerate(zs): K(R, 7.0 + 0.55 * i + 0.35, (lx, ly, z), (-1, 0)); K(R, 7.0 + 0.55 * (i + 1), (lx, ly, z), (-1, 0))
    K(R, 12.2, (lx + 0.05, ly, CK), (-1, 0)); K(R, 13.0, (lx + 0.15, ly - 0.05, CK), (1, -0.6))
    go(R, 13.0, 15.6, (lx + 0.15, ly - 0.05, CK), rc, (1, -0.9)); K(R, 16.2, rc, toT)
    K(T, 12.4, tc, (-1, 0.4)); K(T, 13.4, tc, (-1, -0.2)); H(T, 13.4, 0, 0); K(T, 15.8, tc, toR_T)       # Teddy follows him with his eyes
    # 16-19: "Count it." "I trust you." "Just count it, Ray." Teddy holds it out; Ray shakes his head; Teddy leans in
    E(et, 16.2, (-0.25, 0.1, 1.05)); E(et, 16.7, (-0.42, 0.1, 1.12)); E(et, 18.2, (-0.42, 0.1, 1.12)); E(et, 18.6, (-0.5, 0.1, 1.12))
    H(R, 16.4, 0); H(R, 16.8, 0.2); H(R, 17.2, -0.2); H(R, 17.6, 0.15); H(R, 18.0, 0)
    K(T, 18.0, tc, toR_T); K(T, 18.6, tc, toR_T, -0.07); K(T, 19.6, tc, toR_T, -0.07); K(T, 20.3, tc, toR_T)
    er = copy_on("envelope", R, "env_R"); V("env_T", 19.2, False); V("env_R", 19.2, True)
    E(er, 19.2, (-0.45, 0.0, 1.12)); E(er, 19.8, (-0.28, 0.0, 1.05))
    # 19-23: he sighs and counts, head down, thumb going; Teddy shifts his weight, looks out to sea
    K(R, 19.6, rc, toT); K(R, 20.2, (5.0, -0.2, CK - 0.035), toT); K(R, 21.0, rc, toT)
    H(R, 20.4, 0, 0); H(R, 21.0, 0, -0.45)
    def count(t0, t1):
        for i, t in enumerate(frange(t0, t1, 0.35)): E(er, t, (-0.28, 0.0, 1.05 + 0.018 * (i % 2)))
        for i, t in enumerate(frange(t0, t1, 1.4)): H(R, t, 0.05 * (1 if i % 2 else -1), -0.45 - 0.04 * (i % 2))
    count(21.2, 23.4)
    K(T, 20.8, tc, toR_T); go(T, 20.8, 21.6, tc, (6.2, 0.68, CK), toR_T, step=0.8, bob=0.01)
    H(T, 21.2, 0); H(T, 21.8, -0.7, 0.05); H(T, 22.6, -0.7, 0.05)
    # Brandt comes up the steps from below and stops halfway, head and shoulders above the sole, and watches
    K(B, 0, hatch(0), (1, -0.4)); H(B, 0); K(B, 20.0, hatch(0), (1, -0.4))
    K(B, 21.0, hatch(0.25), (1, -0.4)); K(B, 21.7, hatch(0.4), (1, -0.4)); K(B, 22.4, hatch(0.5), (1, -0.5))
    H(B, 22.4, 0); H(B, 23.2, -0.35); H(B, 24.4, -0.35); H(B, 25.0, 0.25); H(B, 25.8, 0.25); H(B, 26.4, 0)     # Ray, then Teddy
    pg = copy_on("pistol", B, "pistol_B"); V("pistol_B", 20.0, True); E(pg, 20.0, (0.2, 0.12, 0.95))
    # Teddy sees him: a glance past Ray, the smallest nod, eyes straight back
    H(T, 23.0, 0); H(T, 23.4, 0.95, 0); H(T, 23.9, 0.95, -0.15); H(T, 24.2, 0.95, 0.02); H(T, 24.6, 0, 0)
    # 23-28: "Twenty. We said twenty-five." He looks up at Teddy and holds it. "Count it again." A shrug. Ray looks at
    # the bales, a long beat, and starts again.
    H(R, 23.5, 0, -0.45); H(R, 23.9, 0, 0.05); H(R, 26.0, 0, 0.05)
    K(T, 25.0, (6.2, 0.68, CK), toR_T); K(T, 25.4, (6.2, 0.68, CK - 0.05), toR_T); K(T, 25.9, (6.2, 0.68, CK), toR_T)
    H(T, 25.0, 0); H(T, 25.4, 0.15, 0.1); H(T, 26.0, 0, 0)
    H(R, 26.3, -0.9, -0.3); H(R, 27.6, -0.9, -0.3); H(R, 28.2, 0, -0.45); count(28.3, 31.0)
    # Brandt climbs out onto the sole while Ray looks away at the bales; stands; the gun behind his back
    K(B, 26.4, hatch(0.5), (1, -0.5)); K(B, 27.1, hatch(0.75), (1, -0.5)); K(B, 27.8, hatch(1.0), (1, -0.6)); K(B, 29.0, hatch(1.0), (1, -0.6))
    # the first move: barefoot, slow
    b1, b2 = (3.75, 0.9, CK), (4.1, 0.75, CK)
    go(B, 29.0, 31.4, hatch(1.0), b1, (1, -0.75), step=0.8, bob=0.012)
    # 31-33: Ray stops counting; his head comes up, half a turn toward Teddy; Brandt freezes; Teddy talks him on
    H(R, 31.2, 0, -0.45); H(R, 31.7, 0.25, 0); H(R, 32.9, 0.25, 0); K(B, 33.4, b1, (1, -0.75))
    K(T, 31.4, (6.2, 0.68, CK), toR_T); K(T, 31.9, (6.2, 0.68, CK), toR_T, -0.06); K(T, 33.0, (6.2, 0.68, CK), toR_T)
    H(T, 31.9, 0, -0.1); H(T, 32.3, 0, 0.08); H(T, 32.7, 0, -0.1); H(T, 33.1, 0, 0)
    H(R, 33.3, 0, -0.45); count(33.4, 37.0)
    # the second move: four feet behind him
    go(B, 33.6, 36.2, b1, b2, (1, -1.0), step=0.8, bob=0.012); K(B, 36.6, b2, (0.95, -1.0))
    # 36.6: he raises the gun; Teddy steps out of the way; Ray sees Teddy move and turns all the way round into the gun
    E(pg, 36.6, (0.2, 0.12, 0.95)); E(pg, 37.1, (-0.42, 0.04, 1.28))
    t_aside = (6.4, 1.0, CK)
    K(T, 36.8, (6.2, 0.68, CK), toR_T); go(T, 36.8, 37.6, (6.2, 0.68, CK), t_aside, (-0.6, -1), step=0.4, bob=0.015)
    H(R, 37.0, 0, -0.45); H(R, 37.25, 0.0, 0.0); H(R, 37.45, 0.6, 0.0); H(R, 38.0, 0, 0)
    sw = (4.9, -0.1, CK)
    K(R, 37.35, rc, toT); K(R, 37.95, sw, toBn)
    E(er, 37.6, (-0.28, 0.0, 1.05)); E(er, 37.95, (-0.42, 0.1, 1.35))          # he swings the envelope at the gun
    flash(38.05, (4.55, 0.32, CK + 1.1))
    # 38-40: the shot goes low; the leg folds; three stumbling steps back toward the lens; his back hits the transom
    K(R, 38.15, (4.95, -0.12, CK - 0.07), toBn, 0.12); K(R, 38.5, (5.15, -0.18, CK - 0.2), (-1, 0.5), 0.22)
    K(R, 38.85, (5.45, -0.22, CK - 0.08), (-1, 0.3), 0.12); K(R, 39.15, (5.75, -0.26, CK - 0.2), (-1, 0.15), 0.25)
    K(R, 39.42, (6.0, -0.3, CK - 0.1), (-1, 0.1), 0.2); H(R, 38.4, 0, -0.25); H(R, 39.4, 0, 0.2)
    V("env_R", 38.15, False)
    for i in range(12):  # the bills burst up into the middle of the frame and come down over the cockpit
        n = f"bill{i}"; V(n, 0, False); V(n, 38.15, True)
        flutter(OB[n], 38.15, (4.9, 0.0, CK + 1.3), (random.uniform(0.0, 0.9), random.uniform(0.6, 1.8), random.uniform(1.0, 2.2)), z_water=CK + 0.01, t_max=DUR - 38.15, seed=i)
    # 39.4-40.5: over the transom with his weight: hips on the coaming, the body rotates back over it, then drops
    fx, fy = -1.0, 0.1; nb = math.hypot(fx, fy); back = (-fx / nb, -fy / nb)
    piv = (6.15, -0.3, CK + 0.78); sL = 0.8
    for t in frange(39.45, 40.15, 1 / FPS):
        tau = (t - 39.45) / 0.7; th = 0.2 + 1.7 * tau * tau
        ax = (back[0] * math.sin(th), back[1] * math.sin(th), math.cos(th))
        K(R, t, (piv[0] - sL * ax[0], piv[1] - sL * ax[1], piv[2] - sL * ax[2]), (fx, fy), th)
    for t in frange(40.15, 40.8, 1 / FPS):
        d = t - 40.15; th = 1.9 + 2.5 * d; ax = (back[0] * math.sin(th), back[1] * math.sin(th), math.cos(th))
        K(R, t, (piv[0] + 0.5 * d - sL * ax[0], piv[1] - sL * ax[1], piv[2] - sL * ax[2] - 0.5 * G * d * d), (fx, fy), th)
    V(R, 40.9, False)
    # 38-48: Teddy flinches and freezes; then goes to the transom and looks over; Brandt holds his aim, lowers it,
    # stands a moment, then walks aft to look too. They lean over the stern, looking down at the water under the lens.
    K(T, 37.6, t_aside, (-0.6, -1)); K(T, 38.2, t_aside, (-0.6, -1), 0.06); K(T, 38.6, t_aside, (-0.6, -1))
    H(T, 38.2, 0, 0); H(T, 39.6, 0.5, -0.1); K(T, 40.9, t_aside, (-0.6, -1))
    tl = (6.2, 0.82, CK)
    go(T, 41.0, 42.2, t_aside, tl, (-0.2, -1), step=0.5, bob=0.02); K(T, 42.6, tl, (-1, -0.5)); K(T, 43.0, tl, (-1, -0.5), 0.0)
    K(T, 43.4, tl, (-1, -0.2), 0.0); H(T, 42.6, 0, 0); H(T, 43.2, -0.6, -0.6); H(T, DUR, -0.6, -0.65)
    K(B, 37.1, b2, (0.95, -1.0)); K(B, 39.8, b2, (0.95, -1.0)); E(pg, 39.8, (-0.42, 0.04, 1.28)); E(pg, 40.6, (-0.3, 0.06, 1.05))
    H(B, 37.1, 0); H(B, 39.6, 0, -0.1); K(B, 42.2, b2, (1, -0.7))
    bl = (6.1, -0.25, CK)
    go(B, 42.6, 45.0, b2, bl, (1, -0.45), step=0.6, bob=0.02); K(B, 45.5, bl, (1, -0.1)); H(B, 45.0, 0, 0); H(B, 45.6, 0, -0.7)
    E(pg, 45.0, (-0.3, 0.06, 1.05)); E(pg, 45.6, (-0.35, 0.0, 1.0)); H(B, DUR, 0, -0.72)
    # the camera is bolted to the boat: a jolt when his back hits the transom, a second when he goes off it, then the
    # stern rocks under the shifted weight and settles
    c = camera("SH040R7_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, 39.4, M, AIM, 32)
    for t in frange(39.45, 43.0, 1 / FPS):
        d = t - 39.45; d2 = t - 40.3
        j = 0.03 * math.exp(-d / 0.22) * math.sin(2 * math.pi * 9 * d)
        j2 = 0.012 * math.exp(-d2 / 0.18) * math.sin(2 * math.pi * 11 * d2) if d2 > 0 else 0
        rock = 0.06 * math.sin(2 * math.pi * d / 1.7) * math.exp(-d / 1.3)
        C(c, t, (M[0], M[1], M[2] + j + j2 + 0.3 * rock), (AIM[0], AIM[1] + 4 * (j + j2), AIM[2] + 4 * (j + j2) + rock), 32)
    C(c, 43.2, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r6():  # (kept; Leonard 2026-12-24: too fast and goofy, Brandt arrives at once, no acting, fall too far)  # Shot 5, the count and the shot. Frame 5 angle. Leonard (2026-12-24): plain blocks, no arms; nobody in front of
    # anybody; Brandt comes up out of the boat far behind Ray, deep between him and Teddy, and sneaks up on his back;
    # Ray hesitates while Teddy acts as if all is fine; Ray falls at frame left, the money flies in the middle; Teddy, then
    # Brandt, run left to the rail to look. Each block has a dark face mark so its facing reads.
    DUR = 34
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; box(n + "_blk", COLS[n], n, (0, 0, h / 2), (0.3, 0.46, h))
        box(n + "_face", None, n, (-0.155, 0, h - 0.17), (0.02, 0.22, 0.09), mark)   # face mark: the block's front is -x
        V(n, 0, True); V(n + "_hip", 0, False)                       # the jointed figure stays hidden; the block stands in
    LAST = {}
    def K(n, t, pos, f, tilt=0.0):
        """Block n at t: feet at pos, facing f, leaning by tilt (+ back, - forward). Yaw takes the short way round."""
        y = yaw(f)
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y)
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    def carry(prop, n, t0, t1):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = f"{prop}_on_{n}"; c.parent = OB[n]; c.location = (-0.24, 0.1, 1.12); c.rotation_euler = (0, 0, 0)
        V(c.name, 0, False); V(c.name, t0, True); V(c.name, t1, False); V(prop, 0, False)
    # Eyelines first (the scene: "Behind him, Brandt comes out of the salon door"; "Brandt is ten feet behind him. Then
    # four."; Leonard: "the moment Brandt raises the weapon, Ray turns around"). Ray faces Teddy, aft and to the right, so
    # his back is to the cabin; Brandt stays in the 100-110 degrees behind him the whole approach. Teddy can see Brandt.
    rc, tc = (5.0, -0.2, CK), (6.1, 0.6, CK)
    toT, toR_T = (1.1, 0.8), (-1.1, -0.8)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.9 * (1 - k))     # up the companionway from below, by the ladder
    # Teddy comes up from below and walks aft to his place, the envelope ready
    K(T, 0, hatch(0), (1, 0)); K(T, 0.4, hatch(0), (1, 0))
    for k in (0.33, 0.66, 1.0): K(T, 0.4 + 2.0 * k, hatch(k), (1, 0))
    K(T, 5.4, tc, (1, -0.3)); K(T, 6.2, tc, toR_T)
    # Ray down the flybridge ladder, then aft into his place, his back to the cabin
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 3.6, (lx, ly, FB + 0.9), (-1, 0))
    for t, z in ((4.4, FB - 0.3), (5.6, 1.9), (6.8, 1.2), (7.8, CK)): K(R, t, (lx, ly, z), (-1, 0))
    K(R, 8.4, (lx + 0.3, ly - 0.2, CK), (1, -0.9)); K(R, 10.4, rc, (1, -0.6)); K(R, 10.9, rc, toT)
    carry("envelope", T, 2.6, 11.4); carry("envelope", R, 11.4, 28.2)
    def count(t0, t1):
        for k, tt in enumerate(frange(t0, t1, 0.5)): K(R, tt, rc, (1.1, 0.8 + 0.25 * (k % 2)))   # small turns over the bills
    K(R, 11.8, rc, toT); count(12.4, 18.6)                                       # "Count it." "I trust you." "Just count it, Ray."
    K(R, 19.0, rc, toT); K(R, 20.4, rc, toT)                                     # "Twenty. We said twenty-five."
    count(20.8, 27.2)                                                            # "Count it again." He starts again.
    # Teddy: easy, a weight shift; when Brandt is up his eyes go past Ray once, then straight back
    K(T, 11.4, tc, toR_T); K(T, 14.0, tc, toR_T); K(T, 14.6, (6.25, 0.75, CK), toR_T); K(T, 17.6, (6.25, 0.75, CK), toR_T)
    K(T, 18.2, tc, toR_T); K(T, 19.6, tc, toR_T); K(T, 20.0, tc, (-1, 0.3)); K(T, 20.6, tc, (-1, 0.3)); K(T, 21.0, tc, toR_T)
    K(T, 27.0, tc, toR_T)
    # Brandt: up from below, far back by the cabin; he waits; then barefoot, slow, two moves: ten feet, then four
    K(B, 0, hatch(0), (1, -0.3)); K(B, 15.6, hatch(0), (1, -0.3))
    for k in (0.33, 0.66, 1.0): K(B, 15.6 + 2.4 * k, hatch(k), (1, -0.3))
    b1, b2 = (3.6, 1.1, CK), (3.9, 1.15, CK)
    K(B, 21.2, hatch(1.0), (1, -0.6)); K(B, 23.4, b1, (1, -1.0)); K(B, 24.6, b1, (1, -1.0)); K(B, 26.4, b2, (1, -1.2))
    # he raises the pistol; Teddy steps out of the way; Ray sees Teddy move and turns all the way round into the gun
    V("pistol", 0, False); src = OB["pistol"]; g = src.copy(); g.data = src.data; g.animation_data_clear(); S.collection.objects.link(g)
    g.name = "pistol_on_B"; g.parent = OB[B]; g.location = (-0.35, 0.08, 1.25); g.rotation_euler = (0, 0, 0)
    V(g.name, 0, False); V(g.name, 27.0, True)
    K(T, 27.1, tc, toR_T); K(T, 27.8, (6.3, 1.15, CK), (-0.6, -1))
    toBn = (-1.1, 1.35)
    K(R, 27.3, rc, toT); K(R, 27.9, (4.92, -0.14, CK), toBn)                       # the turn and the swing at the gun
    K(B, 27.0, b2, (1, -1.2)); K(B, 30.4, b2, (1, -1.2))
    flash(28.05, (4.25, 0.72, CK + 1.0))
    # the shot goes low: the leg folds, he drops into the port rail and over it, out of frame left; the bills burst
    K(R, 28.2, (4.98, -0.3, CK - 0.12), toBn, 0.25); K(R, 28.55, (5.15, -0.95, CK - 0.3), toBn, 0.45)
    for t in frange(28.6, 29.5, 2 / FPS):
        d = t - 28.6; K(R, t, (5.2 + 0.05 * d, -1.05 - 1.3 * d, max(CK - 0.3 + 0.5 * d - 0.5 * G * d * d, -0.8)), toBn, min(0.45 + 2.4 * d, 1.6))
    V(R, 29.6, False)
    for i in range(12):
        n = f"bill{i}"; V(n, 0, False); V(n, 28.2, True)
        flutter(OB[n], 28.2, (4.95, -0.25, CK + 1.1), (random.uniform(0.2, 1.0), random.uniform(0.6, 1.8), random.uniform(1.2, 2.4)), z_water=CK + 0.01, t_max=DUR - 28.2, seed=i)
    # a second later Teddy runs to the rail to look; then Brandt, the pistol still up; both leave the frame at left
    K(T, 29.4, (6.3, 1.15, CK), (-0.6, -1)); K(T, 30.4, (6.35, -1.6, CK), (0, -1)); K(T, DUR, (6.35, -1.6, CK), (0, -1))
    K(B, 30.4, b2, (0.3, -1)); K(B, 31.8, (4.6, -1.55, CK), (0.2, -1)); K(B, DUR, (4.6, -1.55, CK), (0, -1))
    c = camera("SH040R6_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r5():  # (kept; Leonard 2026-12-24: Brandt walked up in Ray's eyeline, no sneaking)  # Shot 5, the count and the shot. Frame 5 angle. Leonard (2026-12-24): plain blocks, no arms; nobody in front of
    # anybody; Brandt comes out between Ray and Teddy, later, during the count; they come up out of the boat, never pop in;
    # Ray hesitates while Teddy acts as if all is fine; Ray falls at frame left, the money flies in the middle; Teddy, then
    # Brandt, run left to the rail to look. Each block has a dark face mark so its facing reads.
    DUR = 39
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    COLS = {R: (0.62, 0.1, 0.08), T: (0.85, 0.74, 0.15), B: (0.12, 0.25, 0.75)}
    mark = D.materials.get("m_facemark") or D.materials.new("m_facemark"); mark.diffuse_color = (0.04, 0.04, 0.04, 1)
    def box(name, rgb, parent, loc, scale, mat=None):
        me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
        o = OB.new(name, me); S.collection.objects.link(o)
        if mat is None: mat = D.materials.new("m_" + name); mat.diffuse_color = (*rgb, 1)
        o.data.materials.append(mat); o.parent = OB[parent]; o.location = loc; o.scale = scale
        return o
    for n in (R, T, B):
        h = HGT[n]; box(n + "_blk", COLS[n], n, (0, 0, h / 2), (0.3, 0.46, h))
        box(n + "_face", None, n, (-0.155, 0, h - 0.17), (0.02, 0.22, 0.09), mark)   # face mark: the block's front is -x
        V(n, 0, True); V(n + "_hip", 0, False)                       # the jointed figure stays hidden; the block stands in
    LAST = {}
    def K(n, t, pos, f, tilt=0.0):
        """Block n at t: feet at pos, facing f, leaning by tilt (+ back, - forward). Yaw takes the short way round."""
        y = yaw(f)
        if n in LAST:
            while y - LAST[n] > math.pi: y -= 2 * math.pi
            while y - LAST[n] < -math.pi: y += 2 * math.pi
        LAST[n] = y; o = OB[n]; o.location = pos; o.rotation_euler = (0, tilt, y)
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    def carry(prop, n, t0, t1):
        src = OB[prop]; c = src.copy(); c.data = src.data; c.animation_data_clear(); S.collection.objects.link(c)
        c.name = f"{prop}_on_{n}"; c.parent = OB[n]; c.location = (-0.24, 0.1, 1.12); c.rotation_euler = (0, 0, 0)
        V(c.name, 0, False); V(c.name, t0, True); V(c.name, t1, False); V(prop, 0, False)
    rc, tc, be = (5.6, -0.5, CK), (5.8, 1.0, CK), (5.4, 0.5, CK)
    toT, toB, toR_T, toR_B = (0.13, 1), (-0.2, 1), (-0.13, -1), (0.2, -1)
    hatch = lambda k: (2.6 + 0.8 * k, 1.0, CK - 1.9 * (1 - k))     # up the companionway from below, out by the ladder
    # Teddy comes up from below and walks aft to his place, the envelope ready
    K(T, 0, hatch(0), (1, 0)); K(T, 0.4, hatch(0), (1, 0))
    for k in (0.33, 0.66, 1.0): K(T, 0.4 + 2.0 * k, hatch(k), (1, 0))
    K(T, 5.0, tc, (1, 0)); K(T, 5.8, tc, toR_T)
    # Ray down the flybridge ladder, then aft into his place at left
    lx, ly = 3.15, 1.38
    K(R, 0, (lx, ly, FB + 0.9), (-1, 0)); K(R, 3.6, (lx, ly, FB + 0.9), (-1, 0))
    for t, z in ((4.4, FB - 0.3), (5.6, 1.9), (6.8, 1.2), (7.8, CK)): K(R, t, (lx, ly, z), (-1, 0))
    K(R, 8.4, (lx + 0.3, ly - 0.1, CK), (1, -0.8)); K(R, 10.6, rc, (1, -0.4)); K(R, 11.0, rc, toT)
    carry("envelope", T, 2.6, 11.4); carry("envelope", R, 11.4, 31.7)
    # the count: Ray's head down over the bills; he stops, looks up, at the bales, up again; Teddy keeps it light
    def count(t0, t1):
        for k, tt in enumerate(frange(t0, t1, 0.5)): K(R, tt, rc, (0.13 + 0.12 * (k % 2), 1))   # small turns over the bills, no lean
    K(R, 11.8, rc, toT); count(12.4, 16.0)
    K(R, 16.4, rc, toT); K(R, 18.2, rc, toT)                                     # he stops, looks at Teddy
    K(R, 18.8, rc, (-1, -0.35)); K(R, 19.8, rc, (-1, -0.35))              # at the bales
    K(R, 20.4, rc, toT); count(20.8, 22.4)
    K(R, 22.8, rc, toT); K(R, 24.4, rc, toT)                                     # "Twenty. We said twenty-five."
    K(R, 25.0, rc, toB); K(R, 26.0, rc, toB)                                     # he sees Brandt coming
    K(R, 26.6, rc, toT); count(27.0, 29.6)                                       # Teddy talks him back to the money
    # Teddy shifts his weight and turns, never toward the middle of the frame (Brandt's lane)
    t2, t3 = (5.95, 1.1, CK), (5.7, 1.05, CK)
    K(T, 11.4, tc, toR_T); K(T, 13.4, tc, toR_T); K(T, 14.0, t3, toR_T); K(T, 15.4, t3, toR_T)
    K(T, 16.0, t2, (-0.6, -1)); K(T, 17.6, t2, (-0.6, -1)); K(T, 18.4, t2, (1, -0.3)); K(T, 20.6, t2, (1, -0.3))   # a look out to sea
    K(T, 21.4, tc, toR_T); K(T, 23.2, tc, toR_T); K(T, 23.8, t3, toR_T); K(T, 25.6, t3, toR_T)
    K(T, 26.2, tc, (-0.4, -1)); K(T, 29.6, tc, toR_T)
    # Brandt comes up from below at 18, between them, and walks straight down to Ray, unhurried
    K(B, 0, hatch(0), (1, -0.2)); K(B, 18.0, hatch(0), (1, -0.2))
    for k in (0.33, 0.66, 1.0): K(B, 18.0 + 2.0 * k, hatch(k), (1, -0.2))
    K(B, 25.0, be, toR_B); K(B, 30.6, be, toR_B)
    # Teddy steps out of the way, behind Brandt; Ray looks up into Brandt's face; one step; the shot
    K(T, 30.6, (4.75, 1.6, CK), (-0.4, -1)); K(T, 33.2, (4.75, 1.6, CK), (-0.4, -1))
    K(R, 30.0, rc, toT); K(R, 30.6, rc, toB); K(R, 31.6, rc, toB)
    K(B, 31.2, (5.45, 0.35, CK), toR_B); K(B, 34.4, (5.45, 0.35, CK), toR_B)
    flash(31.6, (5.5, 0.15, CK + 1.25))
    # he is knocked back, two staggering steps, and goes over the port rail out of frame left
    K(R, 31.75, (5.63, -0.6, CK), toB, 0.18); K(R, 32.2, (5.75, -0.95, CK), toB, 0.5)
    z0 = CK
    for t in frange(32.3, 33.3, 2 / FPS):
        d = t - 32.3; K(R, t, (5.8 + 0.1 * d, -1.05 - 1.2 * d, max(z0 + 0.6 * d - 0.5 * G * d * d, -0.8)), toB, min(0.5 + 2.2 * d, 1.6))
    V(R, 33.4, False)
    for i in range(12):  # the bills burst up into the middle of the frame and come down over the cockpit
        n = f"bill{i}"; V(n, 0, False); V(n, 31.7, True)
        flutter(OB[n], 31.7, (5.6, -0.4, CK + 1.2), (random.uniform(-0.5, 0.3), random.uniform(1.0, 2.2), random.uniform(1.2, 2.4)), z_water=CK + 0.01, t_max=DUR - 31.7, seed=i)
    # a second later Teddy runs left to the rail, behind Brandt; then Brandt follows; both leave the frame at left
    K(T, 33.4, (4.75, 1.6, CK), (-0.44, -1)); K(T, 35.0, (3.6, -0.9, CK), (-0.44, -1)); K(T, 35.6, (3.6, -1.6, CK), (0, -1), -0.2)
    K(B, 34.8, (5.45, 0.35, CK), (-0.1, -1)); K(B, 35.9, (5.3, -1.1, CK), (-0.1, -1)); K(B, 36.4, (5.25, -1.6, CK), (-0.1, -1), -0.2)
    c = camera("SH040R5_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r4():  # (kept; Leonard 2026-12-24: rotation off, arms awkward, they pop in, the shot is awkward)  # Shot 5, the count and the shot. Frame 5 layout, with Leonard's notes (2026-12-24): Brandt comes out first and
    # hides at the back before Ray can see him; less counting, more interaction; Ray hesitates while he counts, Teddy acts
    # as if it's all fine and keeps him busy; Ray falls on the left of the frame, the money flies in the middle; a second or
    # two later both run to look, Teddy first, then Brandt. Static, eye level over the transom, looking forward: the port
    # rail at left, the cabin left of center, the starboard side deck and the sea at right.
    DUR = 40  # ends on the empty cockpit, the bills settling, the second shot off frame
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.2, -1.0), (4.5, -1.35), (4.1, -1.45)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.35, -1.15, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    rc, tc = (5.6, -0.5, CK), (5.8, 1.0, CK)
    toT, toBn = (0.25, 1.0), (-0.9, 1.0)
    # Frame 5 angle again (Leonard, 2026-12-24: "I want the camera angle from the midjourney screenshot"). Teddy and
    # Brandt both come up from below by the salon door; Brandt only later, during the count ("make him come out later").
    # Framed so Brandt comes out in the middle of them, and nobody stands in front of anybody (Leonard, 2026-12-24).
    door = (3.4, 1.15, CK)
    # Ray down the flybridge ladder, then forward into his place at left
    lx, ly = 3.15, 1.38
    A(R, 0, (lx - 0.05, ly, FB + 0.9), (-1, 0)); A(R, 3.6, (lx - 0.05, ly, FB + 0.9), (-1, 0))
    A(R, 4.4, (lx - 0.05, ly, FB - 0.3), (-1, 0), "climb"); A(R, 5.6, (lx, ly, 1.9), (-1, 0), "climb2")
    A(R, 6.8, (lx, ly, 1.2), (-1, 0), "climb"); A(R, 7.8, (lx + 0.1, ly, CK), (-1, 0))
    A(R, 8.4, (lx + 0.3, ly - 0.2, CK), (1, -1)); A(R, 11.0, rc, toT); walk(R, 8.4, 11.0)
    # Teddy, easy and friendly: the envelope held out before Ray reaches him
    A(T, 0, door, (1, 0.3)); V(T, 0, False); V(T, 0.8, True); A(T, 1.0, door, (1, 0.3)); A(T, 4.6, tc, (-1, -0.1)); walk(T, 1.0, 4.6, 0.55)
    A(T, 8.0, tc, (-1, -0.1)); A(T, 10.0, tc, (-0.13, -1), "count")
    hold("envelope", T, 0, 11.4); hold("envelope", R, 11.4, 32.9)
    A(R, 11.4, rc, toT, "count"); A(R, 12.2, rc, toT)                            # "Count it." "I trust you."
    A(T, 11.8, tc, (-0.13, -1)); A(T, 12.6, tc, (-0.13, -1), "hand_hip"); A(T, 13.6, tc, (-0.13, -1), "count")  # "Just count it, Ray."
    def count(t0, t1):
        for k, tt in enumerate(frange(t0, t1, 0.5)):
            A(R, tt, rc, (0.25 + 0.08 * (k % 2), 1.0), "count")
    count(14.2, 16.2)
    A(R, 16.6, rc, toT); A(R, 18.4, rc, toT)                                     # he stops, looks at Teddy
    A(T, 16.4, tc, (-0.13, -1), "hand_hip"); A(T, 17.4, tc, (-0.3, -1), "count"); A(T, 18.4, tc, (-0.13, -1), "hand_hip")
    A(R, 19.0, rc, (-0.8, -0.6), "look_down"); A(R, 20.0, rc, (-0.8, -0.6), "look_down")  # the bales
    count(20.4, 22.4)
    A(R, 22.8, rc, toT); A(R, 24.4, rc, toT)                                     # "Twenty. We said twenty-five."
    A(T, 22.6, tc, (-0.13, -1), "hand_hip"); A(T, 23.6, tc, (-0.13, -1), "count"); A(T, 24.4, tc, (-0.13, -1))  # "Count it again."
    count(24.8, 26.8)
    A(R, 27.2, rc, toT); A(R, 28.0, rc, toT)                                     # once more he looks up; Teddy nods him on
    A(T, 27.2, tc, (-0.13, -1), "look_down"); A(T, 27.8, tc, (-0.13, -1))
    count(28.4, 29.6)
    # Brandt comes up from below while Teddy keeps Ray busy, barefoot, the pistol behind his back, straight toward the lens
    be = (4.3, 0.95, CK)
    A(B, 0, door, (1, -0.5)); V(B, 0, False); V(B, 18.0, True); hold("pistol", B, 18.0, DUR, "L")
    A(B, 18.4, door, (1, -0.5)); A(B, 25.0, be, (0.9, -1.0)); walk(B, 18.4, 25.0, 0.85)
    A(B, 29.6, be, (0.9, -1.0))
    # Teddy steps out of the line; Ray sees it, turns, swings; the shot; he falls back over the port rail
    A(T, 29.6, tc, (-0.13, -1)); A(T, 30.6, (6.1, 1.45, CK), (-0.8, -0.6)); walk(T, 29.6, 30.6, 0.45)
    A(R, 30.8, rc, (0.9, 0.7)); A(R, 31.4, rc, toBn); A(R, 31.8, rc, toBn, "swing"); A(R, 32.1, rc, toBn, "hit")
    A(B, 31.2, be, (0.9, -1.0), "aim"); A(B, 32.4, be, (0.9, -1.0), "aim"); flash(32.0, (4.75, 0.45, CK + 1.3))
    A(R, 32.8, (5.95, -1.0, CK - 0.1), (-0.9, 1.0), "fall")     # he staggers out of frame left, to the port rail
    z0 = CK - 0.1
    path_actor(R, 32.9, 34.2, lambda d: Vector((6.0 + 0.05 * d, -1.15 - 1.3 * d, max(z0 + 1.0 * d - 0.5 * G * d * d, -0.7))), lambda d: (-0.9, 1.0), "fall")
    V(R, 34.5, False)
    for k in range(4):
        pz = new_puff(f"spl{k}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 33.8 + 0.05 * k, (6.05 + 0.2 * (k - 1.5), -2.7, 0.1), (0, -0.2, 1.0), grow=(0.3, 1.2), life=1.4)
    for i in range(14):  # the bills burst toward the middle of the frame
        n = f"bill{i % 12}" if i < 12 else None
        if n is None: break
        V(n, 0, False); V(n, 32.8, True)
        flutter(OB[n], 32.8, (5.7, -0.6, CK + 1.5), (random.uniform(-1.4, -0.5), random.uniform(1.6, 3.0), random.uniform(1.4, 2.8)), t_max=DUR - 32.8, seed=i)
    # a second later Teddy runs to the rail to look; then Brandt, and the second shot down into the water
    # a second later Teddy runs left to the rail to look, out of frame; then Brandt; the second shot is heard off frame
    A(T, 35.2, (6.1, 1.45, CK), (-0.8, -0.6)); A(T, 36.8, (6.0, -1.6, CK), (0, -1)); walk(T, 35.2, 36.8, 0.4)
    A(T, 37.2, (6.0, -1.6, CK), (0, -1), "look_down"); A(T, DUR, (6.0, -1.6, CK), (0, -1), "look_down")
    A(B, 32.4, be, (0.9, -1.0)); A(B, 36.8, be, (0.5, -1)); A(B, 37.8, (4.9, -1.55, CK), (0.1, -1)); walk(B, 36.8, 37.8, 0.45)
    A(B, 38.2, (4.9, -1.55, CK), (0.1, -1), "aim"); A(B, DUR, (4.9, -1.55, CK), (0.1, -1), "aim")
    flash(38.8, (4.95, -2.15, CK + 1.1))
    c = camera("SH040R4_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # frame 5: over the transom's port corner, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_r3():  # (kept; Leonard 2026-12-24: wrong angle, back to frame 5)  # Shot 5, the count and the shot. Frame 5 layout, with Leonard's notes (2026-12-24): Brandt comes out first and
    # hides at the back before Ray can see him; less counting, more interaction; Ray hesitates while he counts, Teddy acts
    # as if it's all fine and keeps him busy; Ray falls on the left of the frame, the money flies in the middle; a second or
    # two later both run to look, Teddy first, then Brandt. Static, eye level over the transom, looking forward: the port
    # rail at left, the cabin left of center, the starboard side deck and the sea at right.
    DUR = 42
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(4.45, 1.05), (4.4, 0.5), (4.7, 0.8)]): P(f"bale{i}", 0, (xy[0], xy[1], CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.5, 0.85, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    rc, tc = (4.5, -0.9, CK), (5.9, 0.85, CK)
    toT, toBn = (0.62, 0.78), (-0.7, 0.8)
    # Brandt first: out onto the starboard side deck, aft along it, and down in a crouch against the cabin, hidden
    hd = (1.8, 2.1, SD)
    A(B, 0, (-0.6, 2.1, SD), (1, 0)); A(B, 3.2, hd, (1, 0)); walk(B, 0.2, 3.2, 0.7); A(B, 3.9, hd, (1, -0.3), "crouch")
    hold("pistol", B, 0, DUR, "L")
    # Ray down the flybridge ladder, then forward into his place at left
    lx, ly = 3.15, 1.38
    A(R, 0, (lx - 0.05, ly, FB + 0.9), (-1, 0)); A(R, 3.6, (lx - 0.05, ly, FB + 0.9), (-1, 0))
    A(R, 4.4, (lx - 0.05, ly, FB - 0.3), (-1, 0), "climb"); A(R, 5.6, (lx, ly, 1.9), (-1, 0), "climb2")
    A(R, 6.8, (lx, ly, 1.2), (-1, 0), "climb"); A(R, 7.8, (lx + 0.1, ly, CK), (-1, 0))
    A(R, 8.4, (lx + 0.3, ly - 0.2, CK), (1, -1)); A(R, 11.0, rc, toT); walk(R, 8.4, 11.0)
    # Teddy, easy and friendly: the envelope held out before Ray reaches him
    A(T, 0, tc, (-1, -0.1)); A(T, 8.0, tc, (-1, -0.1)); A(T, 10.0, tc, (-0.62, -0.78), "count")
    hold("envelope", T, 0, 11.4); hold("envelope", R, 11.4, 32.9)
    A(R, 11.4, rc, toT, "count"); A(R, 12.2, rc, toT)                            # "Count it." "I trust you."
    A(T, 11.8, tc, (-0.62, -0.78)); A(T, 12.6, tc, (-0.62, -0.78), "hand_hip"); A(T, 13.6, tc, (-0.62, -0.78), "count")  # "Just count it, Ray."
    def count(t0, t1):
        for k, tt in enumerate(frange(t0, t1, 0.5)):
            A(R, tt, rc, (0.62, 0.78 + 0.07 * (k % 2)), "count")
    count(14.2, 16.2)
    A(R, 16.6, rc, toT); A(R, 18.4, rc, toT)                                     # he stops, looks at Teddy
    A(T, 16.4, tc, (-0.62, -0.78), "hand_hip"); A(T, 17.4, tc, (-0.5, -0.86), "count"); A(T, 18.4, tc, (-0.62, -0.78), "hand_hip")
    A(R, 19.0, rc, (0.1, 1), "look_down"); A(R, 20.0, rc, (0.1, 1), "look_down")  # the bales
    count(20.4, 22.4)
    A(R, 22.8, rc, toT); A(R, 24.4, rc, toT)                                     # "Twenty. We said twenty-five."
    A(T, 22.6, tc, (-0.62, -0.78), "hand_hip"); A(T, 23.6, tc, (-0.62, -0.78), "count"); A(T, 24.4, tc, (-0.62, -0.78))  # "Count it again."
    count(24.8, 26.8)
    A(R, 27.2, rc, toT); A(R, 28.0, rc, toT)                                     # once more he looks up; Teddy nods him on
    A(T, 27.2, tc, (-0.62, -0.78), "look_down"); A(T, 27.8, tc, (-0.62, -0.78))
    count(28.4, 29.6)
    # Brandt leaves his hiding place while Teddy keeps Ray busy: aft along the side deck, down into the cockpit, behind Ray
    be = (3.8, -0.1, CK)
    A(B, 16.4, hd, (1, -0.3), "crouch"); A(B, 17.2, hd, (1, 0)); A(B, 20.6, (2.7, 2.1, SD), (1, 0)); walk(B, 17.2, 20.6, 0.8)
    A(B, 21.4, (3.3, 1.8, CK + 0.3), (1, -0.4)); A(B, 22.2, (3.5, 1.5, CK), (0.6, -1)); A(B, 26.0, be, (0.7, -0.8)); walk(B, 22.2, 26.0, 0.8)
    A(B, 29.6, be, (0.7, -0.8))
    # Teddy steps out of the line; Ray sees it, turns, swings; the shot; he falls back over the port rail
    A(T, 29.6, tc, (-0.62, -0.78)); A(T, 30.6, (6.35, 1.55, CK), (-0.8, -0.6)); walk(T, 29.6, 30.6, 0.45)
    A(R, 30.8, rc, (0.8, 0.6)); A(R, 31.4, rc, toBn); A(R, 31.8, rc, toBn, "swing"); A(R, 32.1, rc, toBn, "hit")
    A(B, 31.2, be, (0.7, -0.8), "aim"); A(B, 32.4, be, (0.7, -0.8), "aim"); flash(32.0, (4.15, -0.45, CK + 1.3))
    A(R, 32.8, (4.95, -1.6, CK - 0.1), (-0.7, 0.8), "fall")
    z0 = CK - 0.1
    path_actor(R, 32.9, 34.2, lambda d: Vector((4.95 + 0.25 * d, -1.7 - 0.9 * d, max(z0 + 1.0 * d - 0.5 * G * d * d, -0.7))), lambda d: (-0.7, 0.8), "fall")
    V(R, 34.5, False)
    for k in range(4):
        pz = new_puff(f"spl{k}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 33.8 + 0.05 * k, (5.1 + 0.2 * (k - 1.5), -2.7, 0.1), (0, -0.2, 1.0), grow=(0.3, 1.2), life=1.4)
    for i in range(14):  # the bills burst toward the middle of the frame
        n = f"bill{i % 12}" if i < 12 else None
        if n is None: break
        V(n, 0, False); V(n, 32.8, True)
        flutter(OB[n], 32.8, (4.6, -0.9, CK + 1.5), (random.uniform(-0.9, 0.0), random.uniform(1.8, 3.6), random.uniform(1.2, 2.6)), t_max=DUR - 32.8, seed=i)
    # a second later Teddy runs to the rail to look; then Brandt, and the second shot down into the water
    A(T, 35.2, (6.35, 1.55, CK), (-0.8, -0.6)); A(T, 36.6, (4.75, -1.6, CK), (0, -1)); walk(T, 35.2, 36.6, 0.4)
    A(T, 37.0, (4.75, -1.6, CK), (0, -1), "look_down"); A(T, DUR, (4.75, -1.6, CK), (0, -1), "look_down")
    A(B, 32.4, be, (0.7, -0.8)); A(B, 36.2, be, (0.3, -1)); A(B, 37.4, (4.05, -1.55, CK), (0.1, -1)); walk(B, 36.2, 37.4, 0.45)
    A(B, 38.0, (4.05, -1.55, CK), (0.1, -1), "aim"); A(B, DUR, (4.05, -1.55, CK), (0.1, -1), "aim")
    flash(38.6, (4.1, -2.15, CK + 1.1))
    c = camera("SH040R3_A", 0)
    M, AIM = (7.5, 0.0, 2.32), (2.5, 0.0, 1.67)  # over the transom, a little above eye level, straight forward
    C(c, 0, M, AIM, 20); C(c, DUR, M, AIM, 20)


@shot
def sh040_r2():  # (frame 5 match, kept; superseded by Leonard's 2026-12-24 notes)  # Shot 5, the count and the shot, matched to Leonard's frame 5: eye level, tight, waist-up two-shot. Ray close
    # at left counting, Teddy closer at right in profile facing him, the cabin at left behind them, the starboard side deck
    # and the sea at right, and Brandt walking down the side deck straight toward the lens between them. Static ("static
    # shot, Ray goes from getting off the stairs to walking into the foreground where he is now"). In the cockpit (draft 16).
    DUR = 46
    setup(DUR, {"BOAT", "SEA"}); env(0, "day")
    cast(R, T, B); props("envelope", "pistol", "bale0", "bale1", "bale2", "stain")
    for i, xy in enumerate([(5.35, 0.55), (5.3, 0.0), (5.6, 0.3)]): P(f"bale{i}", 0, (xy[0] - 0.9, xy[1] + 0.5, CK + 0.25 + 0.35 * (i == 2)))
    P("stain", 0, (4.5, 0.85, CK + 0.01)); OB["stain"].scale = (1.8, 1.4, 1)
    rc, tc = (5.0, 0.0, CK), (5.8, 1.0, CK)
    toT, toB = (1.0, 0.45), (-1.0, -0.4)
    # Ray down the flybridge ladder (deep, between them), then forward into his place at left
    lx, ly = 3.15, 1.38
    A(R, 0, (lx - 0.05, ly, FB - 0.3), (-1, 0), "climb"); A(R, 1.6, (lx, ly, 1.9), (-1, 0), "climb2")
    A(R, 3.2, (lx, ly, 1.2), (-1, 0), "climb"); A(R, 4.6, (lx + 0.1, ly, CK), (-1, 0))
    A(R, 5.4, (lx + 0.3, ly - 0.1, CK), (1, -0.8)); A(R, 9.4, rc, toT); walk(R, 5.4, 9.4)
    A(T, 0, tc, (-1, -0.2)); A(T, 8.6, tc, (-0.4, -1))
    hold("envelope", T, 0, 10.6); A(T, 10.0, tc, (-0.4, -1), "count"); A(T, 10.8, tc, (-0.4, -1))
    hold("envelope", R, 10.6, 39.6)
    A(R, 10.6, rc, toT, "count"); A(R, 12.0, rc, toT); A(R, 15.8, rc, toT)       # "Count it." "I trust you." "Just count it, Ray."
    for k, tt in enumerate([x * 0.5 for x in range(33, 57)]):                     # counting, 16.5 to 28
        A(R, tt, rc, (1.0, 0.45 + 0.08 * (k % 2)), "count")
    A(R, 28.6, rc, toT); A(R, 31.0, rc, toT)                                     # "Twenty. We said twenty-five." "Count it again."
    for k, tt in enumerate([x * 0.5 for x in range(63, 74)]):                     # again, 31.5 to 36.5
        A(R, tt, rc, (1.0, 0.45 + 0.08 * (k % 2)), "count")
    A(T, 30.6, tc, (-0.4, -1), "hand_hip"); A(T, 31.4, tc, (-0.4, -1))
    # Teddy steps out of the line of fire, out of frame right; Ray sees him do it
    A(T, 36.0, tc, (-0.4, -1)); A(T, 37.0, (6.45, 1.45, CK), (-1, -0.6)); walk(T, 36.0, 37.0, 0.45)
    A(R, 37.2, rc, toT, "count"); A(R, 37.6, rc, (0.8, 1.0))
    A(R, 38.3, rc, toB); A(R, 38.7, rc, toB, "swing"); A(R, 39.0, rc, toB, "hit")
    # the leg folds; he staggers into the starboard gunwale and goes over it
    A(R, 39.7, (5.0, 1.65, CK - 0.15), (-0.3, -1), "fall")
    z0 = CK - 0.15
    path_actor(R, 39.8, 41.1, lambda d: Vector((5.0, 1.75 + 0.9 * d, max(z0 + 1.0 * d - 0.5 * G * d * d, -0.7))), lambda d: (0.2, -1), "fall")
    V(R, 41.4, False)
    for k in range(4):
        pz = new_puff(f"spl{k}", (0.95, 0.97, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 40.7 + 0.05 * k, (5.0 + 0.2 * (k - 1.5), 2.75, 0.1), (0, 0.2, 1.0), grow=(0.3, 1.2), life=1.4)
    for i in range(12):
        n = f"bill{i}"; V(n, 0, False); V(n, 39.8, True)
        flutter(OB[n], 39.8, (5.0, 1.8, CK + 1.2), (random.uniform(-1.0, 1.0), random.uniform(0.6, 2.2), random.uniform(0.6, 2.0)), t_max=DUR - 39.8, seed=i)
    # Brandt: out of the forward hatch, aft along the starboard side deck toward the lens, down into the cockpit, to Ray's back
    sd0, sd1, st = (-1.5, 2.1, SD), (2.6, 2.1, SD), (3.25, 1.85, CK + 0.3)
    be = (4.1, -0.35, CK)
    A(B, 0, sd0, (1, 0)); V(B, 0, False); V(B, 19.0, True)
    hold("pistol", B, 19.0, DUR, "L")
    A(B, 19.5, sd0, (1, 0)); A(B, 27.5, sd1, (1, 0)); walk(B, 19.5, 27.5, 0.8)
    A(B, 28.6, st, (1, -0.3)); A(B, 29.4, (3.6, 1.55, CK), (1, -0.6))
    A(B, 34.5, be, (1.0, 0.4)); walk(B, 29.4, 34.5, 0.8)
    A(B, 37.8, be, (1.0, 0.4)); A(B, 38.4, be, (1.0, 0.4), "aim"); A(B, 39.2, be, (1.0, 0.4), "aim")
    flash(38.8, (4.5, -0.2, CK + 1.3))
    A(B, 40.0, be, (0.3, 1)); A(B, 41.6, (4.7, 1.6, CK), (0.1, 1)); walk(B, 40.0, 41.6, 0.5)
    A(B, 42.2, (4.7, 1.6, CK), (0.1, 1), "aim"); A(B, DUR, (4.7, 1.6, CK), (0.1, 1), "aim")
    flash(43.6, (4.75, 2.25, CK + 1.1))
    A(T, 40.0, (6.45, 1.45, CK), (-0.8, 0.3)); A(T, 41.0, (6.45, 1.45, CK), (-0.8, 0.3), "look_down"); A(T, DUR, (6.45, 1.45, CK), (-0.8, 0.3), "look_down")
    c = camera("SH040R2_A", 0)
    M, AIM = (7.5, -0.6, 2.32), (2.0, 1.9, CK + 1.05)  # over the transom's port corner, a little above eye level, looking forward along the starboard side
    C(c, 0, M, AIM, 32); C(c, DUR, M, AIM, 32)


@shot
def sh040_v1():  # (first staging, kept) The count. A: bolted on the bow, looking aft. B: a diver's camera under the starboard side.
    setup(92, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, T, B); props("keys_float", "envelope", "pistol")
    # Ray at the helm behind the front windows, keys into the pocket; out the back door, down the ladder, along the
    # starboard side deck to the bow (frame left), into the count
    A(R, 0, (-0.6, -0.35, FB), (-1, 0)); A(R, 4, (-0.6, -0.35, FB), (-1, 0), "reach_down"); A(R, 6.5, (-0.6, -0.35, FB), (-1, 0.2))
    hold("keys_float", R, 0, 7); V("keys_float", 7, False)
    A(R, 8, (-0.5, -0.2, FB), (1, 0.5)); A(R, 11, (1.1, 1.05, FB), (1, 0)); walk(R, 8, 11)
    A(R, 12, (2.45, 1.38, FB), (1, 0)); A(R, 13, (3.1, 1.38, FB - 0.3), (-1, 0), "climb")
    A(R, 15, (3.15, 1.38, 1.4), (-1, 0), "climb2"); A(R, 16.5, (3.15, 1.38, CK), (-1, 0), "climb")
    A(R, 17.5, (3.2, 1.95, CK + 0.3), (-1, 0.2)); A(R, 18.5, (2.4, 2.15, SD - 0.12), (-1, 0))
    A(R, 23, (-2.6, 2.1, SD + 0.05), (-1, -0.1)); walk(R, 18.5, 23)
    A(R, 25, (-4.6, 1.45, FD), (-1, -0.9)); walk(R, 23, 25)
    A(R, 26, (-4.6, 1.45, FD), (-1, -1.1)); hold("envelope", R, 26, 66.2)
    A(R, 27, (-4.6, 1.45, FD), (-1, -1.1), "count")
    for k, tt in enumerate(range(28, 56, 2)):
        A(R, tt, (-4.6, 1.45, FD), (-1, -1.1 + 0.08 * (k % 2)), "count")
    A(R, 57, (-4.6, 1.45, FD), (-1, -0.8), "count"); A(R, 59, (-4.6, 1.45, FD), (-1, -0.3), "count")
    A(R, 60.3, (-4.5, 1.5, FD), (1, 0.4), "swing"); A(R, 61, (-4.45, 1.55, FD), (1, 0.6), "hit")
    A(R, 63.5, (-4.2, 1.85, FD - 0.1), (0.5, 1), "hit"); A(R, 65.2, (-4.0, 2.1, FD - 0.2), (0.2, 1), "fall")
    # over the rail: a fall, then the water brakes him
    path_actor(R, 65.3, 67.0, lambda d: Vector((-4.0, 2.1 + 1.4 * d, FD - 0.2 + 1.2 * d - 0.5 * G * d * d)) if FD - 0.2 + 1.2 * d - 0.5 * G * d * d > -0.6
               else Vector((-4.0, 2.1 + 1.4 * d, -0.6)), lambda d: (0.2, 1), "fall")
    # Teddy waits at the bow on the port side (frame right), steps out of the line at the count's end
    A(T, 0, (-5.5, 0.1, FD), (-1, 0.3)); A(T, 20, (-5.5, 0.1, FD), (1, 0.4)); A(T, 24, (-5.1, -0.4, FD), (0.5, 1)); walk(T, 21, 24); A(T, 26, (-5.1, -0.4, FD), (0.6, 1.2))
    A(T, 55, (-5.1, -0.4, FD), (0.6, 1.2)); A(T, 57.5, (-5.2, -1.3, FD), (1, 1)); walk(T, 55.3, 57.5)
    A(T, 66, (-5.25, -1.35, FD), (0.6, 1.4)); A(T, 92, (-5.25, -1.3, FD), (0.4, 1.5))
    # Brandt: out of the wheelhouse door, down the ladder unseen, along the starboard side deck behind Ray
    A(B, 0, (-0.3, 0.5, FB), (1, 0)); A(B, 28, (-0.3, 0.5, FB), (1, 0)); hold("pistol", B, 30, 92)
    A(B, 33, (-1.0, 2.15, SD + 0.02), (-1, 0)); A(B, 46, (-2.2, 2.1, SD + 0.05), (-1, -0.1)); walk(B, 33, 46, 0.7)
    A(B, 54, (-3.3, 1.75, SD + 0.15), (-1, -0.4)); walk(B, 46, 54, 0.7)
    A(B, 59, (-3.35, 1.7, SD + 0.15), (-1, -0.5)); A(B, 60.6, (-3.4, 1.6, SD + 0.15), (-1, -0.5), "aim")
    A(B, 63, (-3.5, 1.7, SD + 0.15), (-0.6, 0.6), "aim"); A(B, 66, (-3.9, 2.0, SD + 0.15), (0, 1), "aim")
    A(B, 70, (-3.95, 2.1, SD + 0.2), (0, 1), "aim"); A(B, 92, (-3.9, 2.0, SD + 0.2), (0.4, 1), "aim")
    flash(61.0, (-3.75, 1.2, FD + 1.2)); flash(75.0, (-3.95, 2.8, SD + 1.35))
    for i in range(12):
        n = f"bill{i}"; V(n, 0, False); V(n, 65.4, True)
        flutter(OB[n], 65.4, (-4.0, 2.4, FD + 1.0), (random.uniform(-1.2, 1.2), random.uniform(0.6, 2.2), random.uniform(0.6, 2.0)), t_max=26.6, seed=i)
    ca = camera("SH040_A", 0)  # locked on the port bow quarter, eye height: Ray left, Teddy right foreground, Brandt deep between
    Q = (-6.3, -0.9, 3.25)
    C(ca, 0, Q, (-2.5, 2.0, 3.1), 24)
    C(ca, 67, Q, (-2.5, 2.0, 3.1), 24)
    # B: under the starboard side; he plunges in, the bills float above, Brandt at the rail, the second shot, the keel
    rd = Vector((-4.0, 3.5, -0.6))
    path_actor(R, 67.0, 70.0, lambda d: rd + Vector((0, 0.1 * d, -0.9 * (1 - math.exp(-d / 0.6)))), lambda d: (0.2, 1), "drown")
    A(R, 74, (-4.0, 3.65, -1.7), (0.1, 1), "drown"); A(R, 76, (-4.05, 3.6, -1.75), (0.1, 1), "drown")
    A(R, 80, (-4.0, 3.4, -1.9), (0.3, -1), "swim"); A(R, 86, (-3.6, 2.2, -2.0), (0.3, -1), "swim"); A(R, 92, (-3.2, 0.9, -1.6), (0.3, -1), "swim")
    V("bullet_trail", 0, False)
    for tt, dz in [(75.0, 0.0), (75.2, -0.7), (75.5, -0.95), (76.0, -1.02)]:
        P("bullet_trail", tt, (-3.98, 3.6, dz - 0.05))
    V("bullet_trail", 75.0, True); V("bullet_trail", 77.0, False); OB["bullet_trail"].scale = (1, 1, 0.12)
    for i in range(5):
        pz = new_puff(f"bub{i}", (0.85, 0.95, 1.0))
        puff(pz, 67.0 + 0.15 * i, (-4.0, 3.5 + 0.1 * i, -0.5), (0.05, 0.05, 0.6), grow=(0.15, 0.6), life=2.5)
    cb = camera("SH040_B", 67, "SWELL")
    C(cb, 67, (-4.6, 6.2, -2.9), (-4.0, 3.3, -0.3), 24)
    C(cb, 72, (-4.6, 6.2, -2.9), (-4.0, 3.2, -0.6), 24)
    C(cb, 82, (-4.6, 6.2, -2.9), (-3.8, 2.6, -1.2), 24)
    C(cb, 92, (-4.6, 6.2, -2.9), (-3.3, 1.2, -1.2), 24)


@shot
def sh050():  # The keys came up. A: at the waterline off the starboard quarter. B: under the stern, the ladder.
    setup(112, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, T, B); props("keys_float", "pistol", "store_tag")
    swell(112, roll=0.4, pitch=0.15, heave=0.012)  # a calm hour; the gap is a hand high
    rp = (6.95, 0.42, -1.56)
    for tt in range(0, 61, 4):
        A(R, tt, (rp[0], rp[1], rp[2] + 0.015 * math.sin(tt)), (-0.5, -0.85), "cling")
    A(R, 46, rp, (-0.5, -0.85), "cling"); A(R, 49.5, rp, (-0.3, -0.9), "cling")
    OB["keys_float"].scale = (0.3, 0.1, 0.15)
    P("keys_float", 0, (6.95, 0.5, -0.45)); P("keys_float", 3, (6.97, 0.52, -0.3)); P("keys_float", 4.2, (6.95, 0.5, -0.45))
    P("keys_float", 50, (6.95, 0.5, -0.45))
    rise(OB["keys_float"], 50.3, (6.95, 0.5, -0.45), 0.0, vt=0.5, tau=0.3, drift=(0.05, 0.0), spin=(0, 0, 0.5), until=51.6)
    for t in frange(51.6, 112, 2 / FPS):
        d = t - 51.6; OB["keys_float"].location = (7.0 + 0.7 * (1 - math.exp(-d / 2.5)), 0.5 + 0.3 * (1 - math.exp(-d / 2.5)), 0.02 * math.sin(2 * math.pi * d / 3.7))
        OB["keys_float"].keyframe_insert("location", frame=F(t))
    # Brandt: on the upper deck, then down to the platform, into the water; his bubbles go away and come back
    A(B, 0, (2.1, -0.6, FB), (1, 0)); A(B, 12, (2.1, -0.6, FB), (1, 0.3)); A(B, 20, (2.4, -1.2, FB), (1, 0.6))
    A(B, 26, (4.8, -1.1, CK), (1, 0)); A(B, 32, (6.7, -1.2, PL), (1, 0)); walk(B, 26, 32)
    A(B, 33.5, (7.2, -1.3, PL), (1, 0), "crouch")
    path_actor(B, 34.0, 36.0, lambda d: Vector((7.4 + 1.2 * d, -1.3, PL + 1.0 * d - 0.5 * G * d * d)) if PL + 1.0 * d - 0.5 * G * d * d > -1.5 else Vector((7.4 + 1.2 * d, -1.3, -1.5)), lambda d: (-1, 0), "swim")
    route = [(36, (8.6, -1.4)), (40, (9.5, -4.5)), (44, (11.0, -7.0)), (48, (10.0, -4.0)), (52, (8.8, -1.5)), (56, (8.0, 0.0)), (62, (7.8, 1.5))]
    for tt, (x, y) in route:
        A(B, tt, (x, y, -3.0), (-1, 0), "swim")
    for i in range(10):
        pz = new_puff(f"boil{i}", (0.92, 0.96, 1.0)); pz.parent = OB["SWELL"]
        tt = 37 + 2.5 * i; seg = [r for r in route if r[0] <= tt][-1][1]
        puff(pz, tt, (seg[0], seg[1], 0.0), (0, 0, 0), grow=(0.12, 0.45), life=3.0)
    # Teddy kneels on the platform with the pistol, hand locked on the dive ladder; the reach; the pull
    A(T, 0, (4.8, 0.6, CK), (1, 0)); A(T, 24, (5.2, 0.6, CK), (1, 0)); A(T, 27, (6.8, 0.95, PL), (1, -0.4)); walk(T, 24, 27)
    A(T, 28, (6.8, 0.95, PL), (1, -0.4), "kneel"); hold("pistol", T, 0, 52.5)
    for k, tt in enumerate(range(30, 52, 3)):
        A(T, tt, (6.8, 0.95, PL), (1, -0.6 + 0.2 * (k % 2)), "kneel_reach")
    P("pistol", 52.5, (7.0, -1.15, PL + 0.03))
    A(T, 53, (6.8, 0.9, PL), (1, -0.3), "kneel"); A(T, 55.5, (6.75, 1.15, PL + 0.02), (1, -0.5), "prone_reach")
    A(T, 61.5, (6.75, 1.15, PL + 0.02), (1, -0.5), "prone_reach"); A(T, 62.3, (6.85, 1.1, PL + 0.02), (1, -0.5), "prone_reach")
    path_actor(T, 62.6, 64.0, lambda d: Vector((7.3 + 0.4 * d, 0.9, PL - 0.5 * G * d * d)) if PL - 0.5 * G * d * d > -1.4 else Vector((7.3 + 0.4 * d, 0.9, -1.4)), lambda d: (-1, 0), "drown")
    A(R, 61.8, rp, (-0.3, -0.9), "cling"); A(R, 62.4, (7.0, 0.6, -1.6), (1, 0.4), "reach_up")

    ca = camera("SH050_A", 0, "SWELL")
    M = (9.6, 0.2, 0.12)  # locked at the waterline off the transom: Teddy above the teak, Ray's head in the gap below
    C(ca, 0, M, (6.8, 0.6, 0.6), 24)
    C(ca, 64, M, (6.8, 0.6, 0.6), 24)
    # B: under water, the struggle; Ray hooks the ladder and pulls them down; face to face; Teddy sinks
    A(R, 64, (7.4, 0.55, -1.55), (1, 0.2), "tread"); A(T, 64.1, (7.75, 0.6, -1.5), (-1, -0.2), "drown")
    for k, tt in enumerate(range(65, 76)):
        A(T, tt, (7.75 + 0.06 * (k % 2), 0.62, -1.45 - 0.05 * (k % 3)), (-1, -0.2 + 0.15 * (k % 2)), "drown" if k % 2 else "tread")
        A(R, tt + 0.5, (7.42, 0.55 + 0.04 * (k % 2), -1.6), (1, 0.2), "tread")
    A(R, 77, (7.42, 1.2, -1.8), (1, 0.4), "cling"); A(T, 77, (7.72, 1.0, -1.7), (-1, -0.2), "drown")
    A(R, 82, (7.45, 1.15, -2.9), (1, 0.2), "cling"); A(T, 82, (7.72, 1.0, -2.85), (-1, -0.2), "tread")
    for k, tt in enumerate(range(84, 101, 2)):
        A(T, tt, (7.72 + 0.03 * (k % 2), 1.0, -2.85 + 0.03 * (k % 2)), (-1, -0.2), "tread")  # upright, face to face; the convulsions
        A(R, tt, (7.44, 1.15, -2.9), (1, 0.2), "cling")
    for t in frange(101, 112, 2 / FPS):
        d = t - 101; z = -2.8 - 0.55 * (d - 2.0 * (1 - math.exp(-d / 2.0)))
        A(T, t, (7.76 + 0.08 * d, 1.0 + 0.05 * d, z), (-1, -0.2), "drown")
    A(R, 104, (7.44, 1.15, -2.6), (1, 0.2), "cling"); A(R, 112, (7.4, 1.1, -1.6), (1, 0.2), "tread")
    rise(OB["store_tag"], 88.0, (7.6, 1.05, -1.95), -0.02, vt=0.12, tau=0.8, drift=(0, 0.01), spin=(1.5, 0.8, 2.5), until=112)
    V("store_tag", 0, False); V("store_tag", 88, True)
    A(B, 100, (8.5, 2.5, -11.9), (-1, -0.5), "swim"); A(B, 108, (8.4, 2.4, -11.8), (-1, -0.5), "swim")
    A(B, 112, (8.3, 2.3, -10.4), (-0.3, -1), "tread")
    cb = camera("SH050_B", 64, "SWELL")
    cp = (7.65, 4.2, -1.9)  # beside them: both faces in profile, the ladder and the hull behind
    C(cb, 64, cp, (7.55, 0.6, -0.5), 28)
    C(cb, 76, cp, (7.55, 0.8, -0.7), 28)
    C(cb, 84, cp, (7.6, 1.05, -1.3), 32)
    C(cb, 100, cp, (7.6, 1.05, -1.3), 32)
    C(cb, 106, cp, (8.0, 1.4, -5.0), 26)
    C(cb, 112, cp, (8.2, 1.8, -8.5), 24)


@shot
def sh060():  # Two shots. A floating camera at water level off the platform's port end, looking along the teak to the dive ladder.
    # Locked at his level; after the second shot it drifts in once until it holds only his face.
    setup(60, {"BOAT", "SEA", "UNDERWATER"}); env(0, "day")
    cast(R, B); props("pistol", "knife", "keys_float", "hundred")
    A(R, 0, (7.65, -1.6, -1.45), (-1, 0.3), "tread"); A(R, 2.5, (7.6, -1.6, -1.05), (-1, 0.3), "tread")
    A(R, 5, (7.1, -1.7, PL - 0.06), (0, 1), "prone_reach"); A(R, 7, (7.0, -1.7, PL), (0, 1), "prone_reach")
    P("pistol", 0, (7.0, -1.15, PL + 0.03)); hold("pistol", R, 7.2, 60)
    A(R, 8, (7.0, -1.7, PL), (0.1, 1), "prone_aim"); A(R, 16, (7.0, -1.7, PL), (0.1, 1), "prone_aim")
    A(R, 18, (7.0, -1.7, PL), (0, 1), "crawl"); A(R, 25, (7.0, -1.2, PL), (0.1, 1), "crawl")
    A(R, 26.6, (7.0, -1.2, PL), (0.15, 1), "prone_aim"); A(R, 28, (7.0, -1.2, PL), (0.15, 1), "prone_aim")
    A(R, 30, (7.0, -0.05, PL), (0.15, 1), "prone_reach"); A(R, 36, (7.0, -0.05, PL), (0.15, 1), "prone_reach")
    A(R, 38, (7.0, -0.2, PL), (0.05, 1), "prone"); A(R, 40, (7.05, -0.2, PL), (0, 1), "supine"); A(R, 41, (7.05, -0.2, PL), (0, 1), "supine")
    for k, tt in enumerate([42, 43, 44, 45, 46, 47, 48, 49, 50]):
        A(R, tt, (7.05, -0.2, PL + 0.02 * (k % 2)), (0, 1), "supine_laugh" if k % 2 else "supine")
    A(R, 52, (7.05, -0.2, PL), (0, 1), "supine"); A(R, 54, (7.05, -0.2, PL), (0, 1), "supine_laugh")
    A(R, 56, (7.05, -0.2, PL), (0, 1), "supine"); A(R, 58, (7.05, -0.2, PL), (0, 1), "supine_laugh"); A(R, 60, (7.05, -0.2, PL), (0, 1), "supine")
    P("hundred", 0, (6.75, 1.1, PL + 0.01)); V("hundred", 0, True); V("hundred", 54, False)
    OB["keys_float"].scale = (0.3, 0.1, 0.15)
    float_at(OB["keys_float"], 0, 56, (7.7, 1.0, 0.02), drift=(0.004, -0.004)); V("keys_float", 57.5, False)
    A(B, 0, (7.55, 1.42, -3.2), (-1, 0), "swim"); A(B, 7.0, (7.55, 1.42, -2.2), (-1, 0), "cling")
    A(B, 8.5, (7.55, 1.42, -1.1), (-1, -0.3), "cling"); hold("knife", B, 0, 10.4); A(B, 9.8, (7.55, 1.42, -0.95), (-1, -0.5), "swing")
    A(B, 10.6, (7.6, 1.45, -1.05), (-1, -0.3), "hang")
    ballistic(OB["knife"], 10.4, (7.3, 1.2, 0.9), (0.4, -0.2, 0.5), z_water=0.0, sink=3.0, tau=1.5, spin=(4, 2, 1), t_max=5)
    V("knife", 15, False)
    A(B, 26, (7.6, 1.45, -1.15), (-1, -0.3), "hang"); A(B, 27.3, (7.6, 1.5, -1.25), (-1, -0.1), "hang")
    A(B, 35, (7.62, 1.5, -1.3), (-1, -0.1), "hang")
    path_actor(B, 35.5, 42, lambda d: Vector((7.62 + 0.15 * d, 1.5 + 0.1 * d, -1.3 - 0.45 * (d - 1.2 * (1 - math.exp(-d / 1.2))))), lambda d: (-1, 0), "drown")
    flash(10.5, (7.05, -1.05, 0.45)); flash(27.0, (7.1, 0.55, 0.45))
    for i in range(5):
        pz = new_puff(f"boil{i}", (0.92, 0.96, 1.0)); pz.parent = OB["SWELL"]
        puff(pz, 5.5 + 0.4 * i, (7.6 + 0.1 * i, 1.4, 0.0), (0, 0, 0), grow=(0.2, 0.8), life=3)
    c = camera("SH060_A", 0, "SWELL")  # floating in the water aft, at his level: Ray in profile on the teak, the ladder at right
    M = (9.8, -0.1, 0.45)
    C(c, 0, M, (7.0, 0.2, 0.4), 28)
    C(c, 39, M, (7.0, 0.2, 0.4), 28)
    C(c, 50, (8.3, 0.4, 0.6), (7.05, 0.52, 0.38), 32)  # the only move: it drifts in until it holds only his face
    C(c, 60, (8.3, 0.4, 0.6), (7.05, 0.52, 0.38), 32)


@shot
def sh070():  # The shadow. High on the upper deck, looking down into the cockpit. The sun moves; the lens holds.
    setup(35, {"BOAT", "SEA"}); env(0, "day"); env(10, "day"); env(22, "afternoon"); env(35, "afternoon")
    cast(R)
    OB["transom_door"].rotation_euler = (0, 0, 0); OB["transom_door"].keyframe_insert("rotation_euler", frame=F(0))
    OB["transom_door"].rotation_euler = (0, 0, rad(80)); OB["transom_door"].keyframe_insert("rotation_euler", frame=F(1.5))
    A(R, 0, (7.3, -0.85, PL), (-1, 0), "crawl"); A(R, 4, (5.7, -0.75, CK), (-1, 0.2), "crawl")
    A(R, 5.5, (5.0, -0.2, CK), (-1, 0.4), "crouch"); A(R, 7, (4.95, -0.1, CK), (-1, 0.5), "reach_up")
    A(R, 8.2, (4.95, -0.1, CK), (-1, 0.5), "stand")
    path_actor(R, 8.5, 9.6, lambda d: Vector((4.95 + 0.6 * d, -0.1 - 0.6 * d, CK)), lambda d: (-1, 0.5), "fall")
    A(R, 9.8, (5.7, -0.85, CK), (-1, 0.5), "supine")
    for tt in (12, 16, 20, 24, 28):
        A(R, tt, (5.7, -0.85, CK), (-1, 0.5), "supine")
    A(R, 29, (5.7, -0.85, CK), (-1, 0.5), "supine_laugh"); A(R, 30, (5.7, -0.85, CK), (-1, 0.5), "supine")
    A(R, 31.5, (5.7, -0.85, CK), (-1, 0.5), "supine_laugh"); A(R, 33, (5.7, -0.85, CK), (-1, 0.4), "slump"); A(R, 35, (5.7, -0.85, CK), (-1, 0.4), "slump")
    c = camera("SH070_A", 0)
    C(c, 0, (2.55, -1.55, FB + 1.5), (5.6, -0.5, CK), 32)
    C(c, 22, (2.55, -1.55, FB + 1.5), (5.6, -0.5, CK), 32)
    C(c, 35, (2.55, -1.55, FB + 1.5), (5.6, -0.5, CK), 32)


@shot
def sh080():  # The towel. Locked across the table; Ray drags himself in from the door to the couch.
    setup(47, {"SALON"}); env(0, "salon")
    cast(R)
    OB["porthole"].location = (2.25, -1.96, 1.75); OB["PORT_LIGHT"].location = (2.25, -2.6, 2.0)
    OB["PORT_LIGHT"].rotation_euler = (rad(-70), 0, 0)
    OB["fridge"].location = (-0.3, -1.65, SAL + 0.7)
    props("towel", "sandwich0"); V("salon_door", 0, False)
    A(R, 0, (3.4, -0.85, SAL), (-1, 0), "crawl"); A(R, 5, (0.4, -1.1, SAL), (-1, -0.2), "crawl")
    A(R, 6.5, (0.25, -1.25, SAL), (-1, -0.4), "crouch"); A(R, 10, (0.25, -1.25, SAL), (-0.3, -1), "crouch")
    A(R, 12, (1.15, -1.6, SAL), (0, 1), "sit"); A(R, 16, (1.15, -1.6, SAL), (0, 1), "slump")
    A(R, 19, (1.15, -1.6, SAL), (0, 1), "slump"); A(R, 21, (1.1, -1.65, SAL), (0.3, 1), "slump")
    A(R, 25, (1.15, -1.6, SAL), (0, 1), "sit"); A(R, 34, (1.15, -1.6, SAL), (0, 1), "slump")
    A(R, 36, (1.15, -1.6, SAL), (0, 1), "sit"); A(R, 37.5, (1.15, -1.6, SAL), (0, 1), "eat")
    for k, tt in enumerate(range(39, 48, 2)):
        A(R, tt, (1.15, -1.6, SAL), (0, 1), "eat" if k % 2 else "sit")
    P("towel", 0, (1.0, -0.85, SAL + 0.77)); hold("towel", R, 13, 22, "L")
    P("sandwich0", 0, (0.95, -1.17, SAL + 0.78)); hold("sandwich0", R, 37, 47)
    c = camera("SH080_A", 0)
    M = (1.45, 0.8, 1.5)
    C(c, 0, M, (1.3, -1.4, 1.45), 40)  # locked: he drags himself into the frame from the right; leaning in to eat brings his face to us
    C(c, 47, M, (1.3, -1.4, 1.45), 40)


@shot
def sh090():  # Eight rungs. A: low in the cockpit corner on the whole ladder. B: at the top, looking down the ladder.
    setup(75, {"BOAT", "SEA"}); env(0, "afternoon"); env(42, "afternoon"); env(46, "red"); env(75, "red")
    cast(R); props("rope_coil")
    lx, ly = 3.15, 1.38
    rung = lambda k: CK + k * (FB - CK) / 8.6
    A(R, 0, (lx + 0.25, ly, CK), (1, 0), "hang"); A(R, 4, (lx + 0.25, ly, CK), (1, 0.2), "hang")
    A(R, 6, (lx, ly, CK), (-1, 0), "climb"); A(R, 8, (lx, ly, rung(1)), (-1, 0), "climb2"); A(R, 10, (lx, ly, rung(2)), (-1, 0), "climb")
    path_actor(R, 10.5, 11.3, lambda d: Vector((lx + 0.2 * d, ly, rung(2) - 0.5 * G * d * d if rung(2) - 0.5 * G * d * d > CK else CK)), lambda d: (-1, 0), "climb")
    A(R, 12, (lx + 0.3, ly, CK), (1, 0), "slump"); A(R, 16, (lx + 0.3, ly, CK), (1, 0.4), "slump")
    A(R, 18, (lx + 0.5, ly, CK), (1, 0.2), "crawl"); A(R, 21, (5.3, 1.7, CK), (1, 0.2), "crawl")
    A(R, 22, (5.3, 1.7, CK), (-1, -0.2), "crouch"); A(R, 26, (lx + 0.4, ly + 0.1, CK), (-1, 0), "crouch")
    P("rope_coil", 0, (5.85, 1.8, CK + 0.06)); P("rope_coil", 21.8, (5.85, 1.8, CK + 0.06)); P("rope_coil", 26, (lx + 0.6, ly + 0.25, CK + 0.06))
    A(R, 29, (lx + 0.3, ly, CK), (-1, 0), "stand"); A(R, 31, (lx, ly, CK), (-1, 0), "climb")
    for k, tt in enumerate((34, 38, 41)):
        A(R, tt - 1.5, (lx, ly, rung(k)), (-1, 0), "reach_up"); A(R, tt, (lx, ly, rung(k + 1)), (-1, 0), "climb" if k % 2 else "climb2")
    A(R, 42.5, (lx + 0.05, ly, rung(3)), (-1, 0), "hang"); A(R, 43.5, (lx + 0.25, ly, rung(3) - 0.12), (-1, 0), "hang")
    A(R, 45, (lx + 0.25, ly, rung(3) - 0.12), (-1, 0), "hang")
    ca = camera("SH090_A", 0)
    C(ca, 0, (3.15, -1.75, 0.95), (3.25, 1.38, 2.0), 22)  # locked: the whole ladder; he climbs through the frame
    C(ca, 45, (3.15, -1.75, 0.95), (3.25, 1.38, 2.0), 22)
    # B: at the top of the ladder. Red light. Rungs five to seven come up to the lens; he rolls over onto the deck
    A(R, 47, (lx + 0.25, ly, rung(3) - 0.12), (-1, 0), "hang"); A(R, 49, (lx, ly, rung(4)), (-1, 0), "climb")
    A(R, 53, (lx, ly, rung(5)), (-1, 0), "climb2"); A(R, 57, (lx, ly, rung(6)), (-1, 0), "hang")
    A(R, 60, (lx, ly, rung(6)), (-1, 0), "climb"); A(R, 64, (lx, ly, rung(7)), (-1, 0), "climb2")
    A(R, 66.5, (lx - 0.1, ly, rung(8)), (-1, 0), "prone_reach"); A(R, 68.5, (2.5, ly, FB), (-1, 0), "crawl")
    A(R, 70, (2.3, ly - 0.2, FB), (-1, -0.4), "supine"); A(R, 75, (2.3, ly - 0.2, FB), (-1, -0.4), "supine")
    cb = camera("SH090_B", 45)
    M = (1.55, -0.45, FB + 1.75)
    C(cb, 45, M, (3.1, 1.4, rung(6) + 0.9), 28)  # locked down the ladder: he climbs up into his close-up at rung six
    C(cb, 75, M, (3.1, 1.4, rung(6) + 0.9), 28)


@shot
def sh100():  # Wires. Inside the wheelhouse, locked in the aft port corner.
    setup(40, {"BOAT", "SEA"}); env(0, "dusk")
    cast(R)
    OB["panel_door"].rotation_euler = (0, rad(-70), 0)
    A(R, 0, (-0.25, -0.35, FB), (-1, 0), "sit"); A(R, 4, (-0.25, -0.35, FB), (-1, 0), "reach_down")
    A(R, 7, (-0.25, -0.35, FB), (-1, 0), "sit"); A(R, 9, (-0.7, -0.35, FB), (-1, 0), "crouch")
    for k, tt in enumerate(range(10, 18)):
        A(R, tt, (-0.7, -0.35, FB), (-1, 0.1 * (k % 2)), "crouch")
    A(R, 19, (-0.25, -0.35, FB), (-1, 0), "slump"); A(R, 21, (-0.25, -0.35, FB), (-1, -0.5), "sit")
    A(R, 24, (-0.25, -0.35, FB), (-1, -0.7), "reach_up"); A(R, 27, (-0.25, -0.35, FB), (-1, 0.3), "sit")
    A(R, 32, (-0.25, -0.35, FB), (-1, 0.3), "sit"); A(R, 35, (-0.25, -0.35, FB), (-1, 0), "slump"); A(R, 40, (-0.25, -0.35, FB), (-1, 0), "slump")
    for i in range(10):
        pz = new_puff(f"smoke{i}", (0.05, 0.05, 0.05))
        puff(pz, 16 + 1.2 * i, (4.8, -1.4, 2.4), (-2.2, -0.6, 0.6), grow=(0.5, 3.0), life=9)
    c = camera("SH100_A", 0)
    M = (-0.35, 1.3, FB + 1.35)
    C(c, 0, M, (-0.45, -0.4, FB + 1.2), 30)  # locked; he leans in to the screen
    C(c, 40, M, (-0.45, -0.4, FB + 1.2), 30)


@shot
def sh110():  # One. A: locked over the wake on the lit flybridge. B: inside, locked on him. C: the crane up.
    setup(62, {"BOAT", "SEA", "FAR"}); env(0, "night")
    cast(R); props("wake", "bale0", "bale1", "bale2", "strobe", "pistol")
    P("wake", 0, (26.3, 0, 0.02))
    for nd in D.materials["wake"].node_tree.nodes:
        if nd.type == "EMISSION": nd.inputs["Strength"].default_value = 0.35
    for i, p in enumerate([(4.4, 0.5), (4.4, -0.4), (5.2, 0.05)]):
        P(f"bale{i}", 0, (p[0], p[1], CK + 0.25), (0, 0, 0.3 * i))
    P("strobe", 0, (4.4, 0.5, CK + 0.55)); V("strobe", 0, False)
    t = 0.3
    while t < 62: V("strobe", t, True); V("strobe", t + 0.15, False); t += 2.0
    for nm in ("roof_nav_red", "roof_nav_green"):
        OB[nm].hide_render = True; OB[nm].keyframe_insert("hide_render", frame=1)
        OB[nm].hide_render = False; OB[nm].keyframe_insert("hide_render", frame=F(35))
    A(R, 0, (-0.25, -0.35, FB), (-1, 0), "slump"); A(R, 10, (-0.25, -0.35, FB), (-1, 0), "slump"); A(R, 12, (-0.25, -0.35, FB), (-1, 0), "sit")
    A(R, 15, (-0.25, -0.35, FB), (1, 0.6), "sit"); A(R, 20, (-0.25, -0.35, FB), (-1, 0), "sit")
    A(R, 25, (-0.25, -0.35, FB), (1, -0.1), "sit"); A(R, 33, (-0.25, -0.35, FB), (1, -0.15), "sit"); A(R, 35, (-0.25, -0.35, FB), (-1, 0), "sit")
    A(R, 49, (-0.25, -0.35, FB), (-1, 0), "sit"); A(R, 51, (-0.25, -0.35, FB), (-1, 0.3), "reach_down")
    A(R, 53, (-0.25, -0.35, FB), (-1, 0), "sit"); A(R, 55, (-0.4, -0.35, FB), (-1, 0), "aim"); A(R, 62, (-0.4, -0.35, FB), (-1, 0), "aim")
    hold("pistol", R, 0, 51); P("pistol", 0, (-0.25, 0.0, FB + 0.62))
    for i, y in enumerate((-10, 8)):
        for t, x in ((0, -620), (62, -470)):
            P(f"far_hull{i}", t, (x - 15 * i, y, 0)); P(f"far_light{i}", t, (x - 15 * i, y, 4.2))
        OB[f"far_light{i}"].scale = (1.6, 1.6, 1.6)
    # the water runs past: the sea texture slides aft
    sea = D.materials["sea"]; nt = sea.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nz = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=1)
    mp.inputs["Location"].default_value = (-62 * 5.0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=F(62))
    for fc in nt.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    root = OB["BOAT_ROOT"]
    root.rotation_euler = (0, 0, 0); root.keyframe_insert("rotation_euler", frame=F(55))
    root.rotation_euler = (0, rad(3.5), 0); root.keyframe_insert("rotation_euler", frame=F(61))
    ca = camera("SH110_A", 0)
    C(ca, 0, (9.6, -1.1, 2.3), (-0.3, -0.3, FB + 1.2), 30)  # locked on a boom over the wake: the wake below, the lit flybridge ahead
    C(ca, 22, (9.6, -1.1, 2.3), (-0.3, -0.3, FB + 1.2), 30)
    cb = camera("SH110_B", 22)
    C(cb, 22, (0.95, 1.15, FB + 1.5), (-0.3, -0.38, FB + 1.3), 38)  # locked on him, lit by the panel
    C(cb, 48, (0.95, 1.15, FB + 1.5), (-0.3, -0.38, FB + 1.3), 38)
    cc = camera("SH110_C", 48)
    C(cc, 48, (2.2, -0.35, FB + 1.45), (-60, -0.5, 3.0), 32)
    C(cc, 52, (2.2, -0.35, FB + 1.45), (-60, -0.5, 3.0), 32)
    C(cc, 58, (2.6, -0.3, FB + 4.5), (-150, -0.5, -2.0), 30)
    C(cc, 62, (4.5, -0.2, FB + 7.5), (-150, -0.5, -6.0), 28)


# ---------- run ----------
SHOTS[SHOT]()
for o in list(OB):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            dense = len(fc.keyframe_points) > 3 and (fc.keyframe_points[-1].co.x - fc.keyframe_points[0].co.x) / len(fc.keyframe_points) < 3
            for kp in fc.keyframe_points:
                if fc.data_path == "hide_render":
                    kp.interpolation = "CONSTANT"
                elif dense and not o.name.endswith("_aim") and o.type != "CAMERA":
                    kp.interpolation = "LINEAR"
                else:
                    kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
bpy.app.handlers.frame_change_pre.append(apply_env)
# render cost: coarse sun shadow maps (no visible change at this size), no shadows from the reef and the sea volume
OB["SUN"].data.shadow_maximum_resolution = 0.02
for o in OB:
    if o.type == "MESH" and (o.name.startswith("coral") or o.name in ("seabed", "under_volume")):
        o.visible_shadow = False
OB["HELM_LAMP"].hide_render = SHOT not in ("SH100", "SH110")
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 864, 370, 100
S.render.fps = FPS
S.camera = SETUPS[0][1]
if MODE == "where":  # where t: world positions of the cast's heads and roots
    S.frame_set(F(float(ARGS[3])))
    for o in OB:
        if any(k in o.name.lower() for k in ("head", "root", "_in_")) and o.type in ("MESH", "EMPTY"):
            print("WHERE", o.name, tuple(round(c, 2) for c in o.matrix_world.translation))
elif MODE == "probe":  # probe t u,v;u,v: name the object seen at frame-relative points (0..1 from bottom left)
    t = float(ARGS[3]); f = F(t); S.frame_set(f); apply_env(S); cam = active_cam(f); dg = bpy.context.evaluated_depsgraph_get()
    fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=S)]  # top right, bottom right, bottom left, top left
    for uv in ARGS[4].split(";"):
        u, v = map(float, uv.split(","))
        pt = fr[2] + (fr[1] - fr[2]) * u + (fr[3] - fr[2]) * v
        o = cam.matrix_world.translation; hit = S.ray_cast(dg, o, (pt - o).normalized())
        print("PROBE", uv, hit[4].name if hit[0] else None, tuple(round(c, 2) for c in hit[1]) if hit[0] else "")
elif MODE == "stills":  # the frames at the given times, for a beginning / middle / end board
    S.render.image_settings.file_format = "JPEG"
    for t in ARGS[3].split(","):
        f = F(float(t)); S.frame_set(f); apply_env(S); S.camera = active_cam(f)
        S.render.filepath = f"{OUT}/{SHOT}_t{float(t):05.1f}.jpg"; bpy.ops.render.render(write_still=True)
elif MODE == "frames":  # a chunk as JPEG stills in a fresh process (Blender leaks memory over long animation renders)
    S.frame_start, S.frame_end = int(ARGS[3]), min(int(ARGS[4]), S.frame_end)
    S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
    S.render.filepath = f"{OUT}/{SHOT}/f_#####"; S.render.use_overwrite = False  # resume: skip frames on disk
    bpy.ops.render.render(animation=True)
elif MODE == "open":
    S.frame_set(1)
elif MODE == "sheet":
    S.render.image_settings.file_format = "JPEG"
    n = 8
    for i in range(n):
        f = 1 + int((S.frame_end - 1) * i / (n - 1)); S.frame_set(f); apply_env(S)
        S.camera = active_cam(f)
        S.render.filepath = f"{OUT}/{SHOT}_sheet_{i}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.render.image_settings.file_format = "FFMPEG"
    S.render.ffmpeg.format = "MPEG4"; S.render.ffmpeg.codec = "H264"; S.render.ffmpeg.constant_rate_factor = "HIGH"
    S.render.filepath = f"{OUT}/{SHOT}.mp4"
    bpy.ops.render.render(animation=True)
