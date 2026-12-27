"""Miss Alma v11: opens the v10 blend and rebuilds the wheelhouse after lookbook/refs/wheelhouse_forward_v1.webp.
Everything outside the wheelhouse stays as in v10. New objects are named wh_*, new lights whl_*.
Run: blender -b v10/miss_alma_boat_v10.blend -P wheelhouse_v11.py -- <boat_dir> [nosave]"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; F = .3048; D, S = bpy.data, bpy.context.scene
TX = os.path.join(ROOT, "textures", "wheelhouse_v11"); PROPS = os.path.join(ROOT, "props"); rnd = random.Random(16)
P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F))
C = D.collections.new("WHEELHOUSE"); S.collection.children.link(C)
xw = lambda z: 13.27 + (z - 7.0) * .44            # just inside the raked front of the house (measured by ray cast)


def link(o): C.objects.link(o); return o


# ---------------- materials ----------------
def mat(name, rgb, rough=.5, metal=0., wear=.0, coat=0., emit=None, trans=0.):
    m = D.materials.new("wh_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    if wear:                                              # dust, handling, uneven colour: nothing on a boat is one flat tone
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 38; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .68; tc = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(tc.outputs["Position"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .42; r.inputs["From Max"].default_value = .72; r.inputs["To Max"].default_value = wear; nt.links.new(n.outputs["Fac"], r.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*rgb, 1); mx.inputs["B"].default_value = (.26, .20, .13, 1); nt.links.new(r.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
        q = nt.nodes.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = max(rough - .15, .05); q.inputs["To Max"].default_value = min(rough + .3, 1); nt.links.new(n.outputs["Fac"], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"])
    return m


def plate(name, img, bump=.5, rough=.6, sheet=False, emit=0., tint=None):
    m = D.materials.new("wh_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    def im(tag, data):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(TX, img + tag + ".jpg"), check_existing=True); t.extension = "EXTEND"
        if data: t.image.colorspace_settings.name = "Non-Color"
        return t.outputs["Color"]
    c = im("", False); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Base Color"].default_value = (.01, .01, .01, 1); b.inputs["Roughness"].default_value = .12; return m
    if os.path.exists(os.path.join(TX, img + "_h.jpg")):
        bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .004; nt.links.new(im("_h", True), bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"]); nt.links.new(im("_r", True), b.inputs["Roughness"])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .16; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = .7
        nt.links.new(c, mx.inputs["A"]); nt.links.new(ao.outputs["Color"], mx.inputs["B"]); c = mx.outputs["Result"]
    nt.links.new(c, b.inputs["Base Color"])
    if sheet:                                             # paper lets some window light through
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = .28; nt.links.new(c, tr.inputs["Color"]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


BLACK = mat("black_plastic", (.018, .018, .02), .42, wear=.35); GREY = mat("grey_metal", (.16, .18, .17), .45, .3, wear=.5); ALU = mat("window_alloy", (.20, .20, .19), .5, .7, wear=.55); CHROME = mat("chrome", (.62, .62, .60), .16, 1., wear=.12)
BRASS = mat("brass", (.55, .38, .14), .3, 1., wear=.4); CREAM = mat("cream_enamel", (.62, .58, .46), .45, wear=.55, coat=.2); RED = mat("red_plastic", (.42, .045, .03), .4, wear=.3); YEL = mat("yellow_tin", (.62, .42, .05), .4, wear=.45); WHITE = mat("white_label", (.72, .70, .62), .7, wear=.4)
BLUET = mat("blue_tape", (.10, .25, .52), .55, wear=.3); TANT = mat("tan_tape", (.48, .36, .16), .6, wear=.5); CLOTH = mat("red_cloth", (.30, .035, .025), .95, wear=.4); BAG = mat("green_bag", (.05, .24, .06), .35, wear=.2); GLASS = mat("jar_glass", (.75, .85, .78), .05, trans=.92); MUGM = mat("mug", (.58, .44, .29), .3, coat=.5, wear=.35)
WIRES = [mat("wire_%d" % k, c, .5, wear=.25) for k, c in enumerate(((.02, .02, .02), (.42, .36, .22), (.35, .05, .03), (.03, .03, .035), (.55, .50, .38), (.05, .12, .28)))]
WOOD = D.materials["v9_wood_panel"]; WORN = D.materials["v9_teak_worn"]
BULB = mat("bulb", (1, .8, .5), emit=((1, .62, .25), 5)); LED = mat("led_red", (.8, .05, .02), emit=((1, .08, .02), 5)); LEDG = mat("led_green", (.1, .8, .1), emit=((.1, 1, .2), 3))


# ---------------- shapes ----------------
def bev(o, w=.02, seg=2):
    b = o.modifiers.new("bev", "BEVEL"); b.width = w * F; b.segments = seg; b.limit_method = "ANGLE"
    for p in o.data.polygons: p.use_smooth = True
    o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o


def box(name, c, s, m, yaw=0, pitch=0, roll=0, b=.02):
    me = D.meshes.new(name); h = [v * F / 2 for v in s]
    me.from_pydata([(i * h[0], j * h[1], k * h[2]) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = link(D.objects.new("wh_" + name, me)); o.location = P(*c); o.rotation_euler = [math.radians(v) for v in (roll, pitch, yaw)]; return bev(o, b)


def cyl(name, p0, p1, r, m, n=28, b=.012, r2=None):
    a, e = P(*p0), P(*p1); d = e - a; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r * F, radius2=(r2 if r2 is not None else r) * F, depth=d.length); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(D.objects.new("wh_" + name, me)); o.location = (a + e) / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return bev(o, b) if b else o


BALLS = {}


def ball(name, c, r, m, sz=(1, 1, 1)):
    key = (r, m.name); me = BALLS.get(key) if r < .03 else None
    if me is None: bm = bmesh.new(); q = (10, 6) if r < .03 else (28, 16); bmesh.ops.create_uvsphere(bm, u_segments=q[0], v_segments=q[1], radius=r * F); me = BALLS[key] = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = link(D.objects.new("wh_" + name, me)); o.location = P(*c); o.scale = sz; return o


def wire(name, pts, r, m):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 3; cu.use_fill_caps = True; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4 if len(pts) > 3 else 3
    for p, q in zip(sp.points, pts): p.co = (*P(*q), 1)
    cu.materials.append(m); return link(D.objects.new("wh_" + name, cu))


def coilcord(name, pts, r=.045, turns=34, m=BLACK, t=.013):
    """telephone cord: a helix around a hanging path"""
    n = turns * 12; V = [Vector(p) for p in pts]; out = []
    def at(u):
        k = len(V) - 1; q = V[:]
        for _ in range(k): q = [a.lerp(b, u) for a, b in zip(q, q[1:])]
        return q[0]
    for i in range(n + 1):
        u = i / n; c = at(u); d = (at(min(u + .01, 1)) - at(max(u - .01, 0))).normalized(); a = d.orthogonal().normalized(); b_ = d.cross(a); w = u * turns * 2 * math.pi; out.append(c + a * r * math.cos(w) + b_ * r * math.sin(w))
    return wire(name, out, t, m)


def rrect(cu, cx, cy, w, h, r, seg=8):
    sp = cu.splines.new("POLY"); pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(seg + 1): a = math.radians(a0 + 90 * k / seg); pts.append((cx + qx * (w / 2 - r) + r * math.cos(a), cy + qy * (h / 2 - r) + r * math.sin(a)))
    sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p, q in zip(sp.points, pts): p.co = (q[0] * F, q[1] * F, 0, 1)


def panel(name, mw, size, holes, m, thick=.05, r=.14, bevel=.012):
    """flat sheet in its own XY plane (feet, origin at the lower left corner) with rounded openings; UV 0..1 over the sheet"""
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = thick * F / 2; cu.bevel_depth = bevel * F; cu.bevel_resolution = 2; rrect(cu, size[0] / 2, size[1] / 2, size[0], size[1], min(r, .02) if holes else r)
    for h in holes: rrect(cu, *h, r)
    t = D.objects.new("tmp", cu); S.collection.objects.link(t); bpy.context.view_layer.update(); me = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(t); me.materials.clear(); me.materials.append(m)
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / F / size[0], v.y / F / size[1])
    o = link(D.objects.new("wh_" + name, me)); o.matrix_world = mw; return o


def frame(name, mw, hole, m, wd=.15, thick=.10, r=.16):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = thick * F / 2; cu.bevel_depth = .018 * F; cu.bevel_resolution = 3; cx, cy, w, h = hole
    rrect(cu, cx, cy, w + wd * 1.4, h + wd * 1.4, r + .06); rrect(cu, cx, cy, w - wd * .6, h - wd * .6, r); cu.materials.append(m); o = link(D.objects.new("wh_" + name, cu)); o.matrix_world = mw @ Matrix.Translation((0, 0, thick * F / 2))
    for k in range(14):                                   # screws round the frame
        a = k / 14; per = 2 * (w + h); s = a * per; x, y = (s - w / 2, -h / 2) if s < w else (w / 2, s - w - h / 2) if s < w + h else (w / 2 - (s - w - h), h / 2) if s < 2 * w + h else (-w / 2, h / 2 - (s - 2 * w - h))
        x, y = cx + x * (1 + wd * .85 / w), cy + y * (1 + wd * .85 / h); q = mw @ Vector((x * F, y * F, thick * F * 1.05)); b = ball("screw", (0, 0, 0), .022, GREY, (1, 1, 1)); b.location = q
    return o


def axes(o, x, y):                                        # sheet space: origin, right, up (feet) -> matrix
    x, y = Vector(x).normalized(), Vector(y).normalized(); return Matrix.Translation(P(*o)) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()


def sheet(name, c, w, h, m, yaw=0, curl=.05, normal="up", seed=0, base=None, sag=None):
    """paper: a fine grid, corners lifted, slightly buckled"""
    r = random.Random(seed); nx, ny = 26, 20; me = D.meshes.new(name); ph = [r.uniform(0, 6.3) for _ in range(4)]; cc = [r.uniform(.2, 1) * curl for _ in range(4)]; vs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; z = .008 * curl / .05 * (math.sin(u * 7 + ph[0]) * math.sin(v * 5 + ph[1]) + 1)
            for k, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): z += cc[k] * max(0, 1 - math.hypot((u - a) * w, (v - b) * h) / (.34 * min(w, h))) ** 2 * 2.2
            z = max(z, 0) + .004; vs.append(((u - .5) * w * F, (v - .5) * h * F, z * F))
    me.from_pydata(vs, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); uv = me.uv_layers.new()
    for l in me.loops: q = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (q.x / F / w + .5, q.y / F / h + .5)
    me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = link(D.objects.new("wh_" + name, me))
    if base is None: o.location = P(*c); o.rotation_euler = (0, 0, math.radians(yaw - 90))
    else: o.matrix_world = base @ Matrix.Translation((c[0] * F, c[1] * F, .05 * F)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    return o


bv = lambda root: [o for o in root.children_recursive if o.type == "MESH"]
def bounds(objs):
    bpy.context.view_layer.update(); q = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]; lo = [min(v[i] for v in q) for i in range(3)]; hi = [max(v[i] for v in q) for i in range(3)]; return Vector(lo), Vector(hi)


def root_of(o):
    while o.parent: o = o.parent
    return o


def move(root, x=None, y=None, z=None, k=None, yaw=None):
    """centre of the footprint to (x, y), underside to z, in feet"""
    if k: root.scale = root.scale * k
    if yaw is not None: root.rotation_euler.z += math.radians(yaw)
    lo, hi = bounds(bv(root)); c = (lo + hi) / 2; t = P(x, y, z); root.location += Vector((t.x - c.x, t.y - c.y, t.z - lo.z)); return root


# ---------------- 1. clear the old helm (hidden, never deleted) ----------------
for n in ("i_helm", "i_helmtop", "i_plotterW", "i_plotscreen"):
    if n in D.objects: D.objects[n].hide_render = D.objects[n].hide_viewport = True
R = {o.name: o for o in D.objects if o.type == "EMPTY" and not o.parent}
in_wh = lambda r: (lambda b: b[0].x / F + 24 > 12.2 and b[1].x / F + 24 < 17.75 and b[1].z / F < 8.9 and b[0].z / F > 2)(bounds(bv(r))) if bv(r) else False
W = [r for r in R.values() if in_wh(r)]; print("WH PROPS", [r.name for r in W]); G = {}
for r in W:
    for k in ("steering", "helm_chair", "chart_plotter", "wiring", "crt_tv", "meter_box", "binoculars", "compass", "thermos", "notepads", "cigarette", "flashlight", "can_rusted", "measuring", "screwdriver"):
        if k in r.name: G.setdefault(k, r)

# ---------------- 2. walls, windows ----------------
WF, WS, WC, DF = plate("wall_fwd", "wall_fwd"), plate("wall_side", "wall_side"), plate("ceiling", "ceiling"), plate("dash_front", "dash_front", bump=.8)
Z0, Z1 = 5.85, 8.82; sl = math.hypot(xw(Z1) - xw(Z0), Z1 - Z0); up = P(xw(Z1), 0, Z1) - P(xw(Z0), 0, Z0)
FM = axes((xw(Z0), 5.86, Z0), (0, -1, 0), up); FM = axes((xw(Z0), -5.86, Z0), (0, 1, 0), up)     # x to starboard, y up the rake
if (FM.to_3x3() @ Vector((0, 0, 1))).x < 0: FM = axes((xw(Z0), 5.86, Z0), (0, -1, 0), up)
flip = (FM.to_3x3() @ Vector((1, 0, 0))).y < 0; U = lambda y: (5.86 - y) if flip else (y + 5.86)
vz = lambda z: (z - Z0) / (Z1 - Z0) * sl; hz = (vz(8.42) + vz(7.12)) / 2; hh = vz(8.42) - vz(7.12)
WIN = [(U(-3.62), hz, 2.55, hh), (U(0), hz, 2.55, hh), (U(3.62), hz, 2.55, hh)]
panel("front", FM, (11.72, sl), WIN, WF)
for k, h in enumerate(WIN): frame("fwd_frame_%d" % k, FM, h, ALU)
PS = axes((17.55, 5.80, 2.35), (-1, 0, 0), (0, 0, 1)); PP = axes((12.45, -5.80, 2.35), (1, 0, 0), (0, 0, 1))
if (PS.to_3x3() @ Vector((0, 0, 1))).y > 0: PS = axes((12.45, 5.80, 2.35), (1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(0, 4, "X")
sx = (lambda x: 17.55 - x) if abs((PS.translation.x / F + 24) - 17.55) < .1 else (lambda x: x - 12.45)
SW = (sx(15.3), 4.45, 3.35, 1.8); panel("side_s", PS, (5.1, 6.45), [SW], WS); frame("side_frame_s", PS, SW, ALU)
if (PP.to_3x3() @ Vector((0, 0, 1))).y < 0: PP = axes((17.55, -5.80, 2.35), (-1, 0, 0), (0, 0, 1))
px = (lambda x: x - 12.45) if abs((PP.translation.x / F + 24) - 12.45) < .1 else (lambda x: 17.55 - x)
PW = (px(13.86), 4.45, .62, 1.8); panel("side_p", PP, (5.1, 6.45), [PW, (px(15.4), 4.1, 1.72, 4.45)], WS); frame("side_frame_p", PP, PW, ALU, wd=.12)
CM = axes((12.95, -5.8, 8.74), (0, 1, 0), (1, 0, 0)); CM = CM if (CM.to_3x3() @ Vector((0, 0, 1))).z < 0 else axes((12.95, 5.8, 8.74), (0, -1, 0), (1, 0, 0)); panel("ceiling", CM, (11.6, 4.62), [], WC, .03, .02)
box("beam", (15.2, 0, 8.66), (.16, 11.5, .16), CREAM); box("beam2", (13.55, 0, 8.66), (.13, 11.5, .13), CREAM); box("beam_fa", (15.2, .15, 8.67), (4.5, .22, .12), CREAM)

# ---------------- 3. the dash ----------------
DZ = 5.92
for k, (a, b_) in enumerate(((12.2, 13.06), (13.08, 13.94), (13.96, 14.72))): box("dash_plank_%d" % k, ((a + b_) / 2, 0, DZ - .06 + .006 * k), (b_ - a, 11.5, .12), WORN, b=.025)
box("dash_nose", (14.80, .0, DZ - .11), (.16, 11.5, .24), WORN, b=.06); FP = axes((14.66, -4.5, 2.36), (0, 1, 0), (0, 0, 1)); FP = FP if (FP.to_3x3() @ Vector((0, 0, 1))).x > 0 else axes((14.66, 5.75, 2.36), (0, -1, 0), (0, 0, 1)); panel("dash_front", FP, (10.25, 3.45), [], DF, .06, .03)
for y in (-4.4, -2.0, 1.6, 4.2): box("dash_strap", (14.71, y, 4.1), (.05, .14, 3.4), GREY)
for k in range(16): ball("dash_bolt", (14.75, rnd.choice((-4.4, -2.0, 1.6, 4.2)) + rnd.uniform(-.02, .02), 2.7 + k * .2), .028, GREY)

# wheel, column, chair in the middle
lo, hi = bounds(bv(G["steering"])); move(G["steering"], 15.12, 0, lo.z / F + .12, 1.12)
cyl("column", (14.35, 0, DZ), (14.35, 0, DZ + .72), .30, GREY, 36, .03); cyl("gauge", (14.28, 0, DZ + .95), (14.62, 0, DZ + 1.05), .30, BLACK, 40, .03); cyl("gauge_ring", (14.60, 0, DZ + 1.045), (14.66, 0, DZ + 1.062), .31, GREY, 40, .02); cyl("gauge_face", (14.655, 0, DZ + 1.06), (14.668, 0, DZ + 1.064), .26, mat("dial_face", (.07, .066, .052), .65, wear=.4), 40, 0)
for k in range(24): a = math.radians(-130 + k * 260 / 23); box("tick", (14.672 - .008 * math.cos(a), .21 * math.sin(a), DZ + 1.066 + .21 * math.cos(a)), (.004, .012, .035 if k % 3 else .06), BLACK, roll=-math.degrees(a), b=.001)
box("needle", (14.676, .05, DZ + 1.12), (.004, .014, .2), RED, roll=-28, b=.001); lo, hi = bounds(bv(G["helm_chair"])); ch = move(G["helm_chair"], 15.95, 0, lo.z / F + .85, 1.32); cyl("chair_post", (15.95, 0, 2.35), (15.95, 0, 3.6), .16, GREY); cyl("chair_foot", (15.95, 0, 2.35), (15.95, 0, 2.42), .55, GREY)
def grime(root, tint, rough):                             # own copy of the material: darker, handled, no shine
    for o in bv(root):
        for sl_ in o.material_slots:
            m = sl_.material.copy(); sl_.material = m; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); k = b.inputs["Base Color"]
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (*tint, 1)
            if k.links: nt.links.new(k.links[0].from_socket, mx.inputs["A"])
            else: mx.inputs["A"].default_value = k.default_value
            nt.links.new(mx.outputs["Result"], k)
            for l in list(b.inputs["Roughness"].links): nt.links.remove(l)
            b.inputs["Roughness"].default_value = rough
grime(G["steering"], (.42, .36, .32), .62)
LEA = mat("leather", (.115, .045, .022), .42, wear=.45, coat=.15); nt_ = LEA.node_tree; bu_ = nt_.nodes.new("ShaderNodeBump"); bu_.inputs["Strength"].default_value = .35; bu_.inputs["Distance"].default_value = .003; vo_ = nt_.nodes.new("ShaderNodeTexVoronoi"); vo_.feature = "DISTANCE_TO_EDGE"; vo_.inputs["Scale"].default_value = 60; ge_ = nt_.nodes.new("ShaderNodeNewGeometry")
nt_.links.new(ge_.outputs["Position"], vo_.inputs["Vector"]); nt_.links.new(vo_.outputs["Distance"], bu_.inputs["Height"]); nt_.links.new(bu_.outputs["Normal"], nt_.nodes["Principled BSDF"].inputs["Normal"])
for o in bv(G["helm_chair"]):
    for sl_ in o.material_slots: sl_.material = LEA
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); lo, hi = bounds(bv(ch)); top = hi.z / F
def tape(name, y, z0, z1, wd, m, tilt=0):
    """tape pressed on the back of the seat and over its top edge"""
    vs, fs = [], []; n = 18; nm = 5
    for i in range(n + 1):
        for j in range(nm + 1):
            t = i / n; zz = z0 + (z1 - z0) * t; yy = y + (j / nm - .5) * wd + tilt * (t - .5); o_ = P(19, yy, zz); best = None
            for o in bv(ch):
                iv = o.matrix_world.inverted(); q = o.ray_cast(iv @ o_, (iv.to_3x3() @ Vector((-1, 0, 0))).normalized())
                if q[0]: w_ = o.matrix_world @ q[1]; best = w_ if best is None or w_.x > best.x else best
            vs.append(tuple((best if best else P(16.9, yy, zz)) + Vector((.004, 0, 0))))
    for i in range(n):
        for j in range(nm): a = i * (nm + 1) + j; fs.append((a, a + 1, a + nm + 2, a + nm + 1))
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); link(D.objects.new("wh_" + name, me))
tape("tape_blue", -.34, top - .62, top - .07, .30, BLUET, .05); tape("tape_tan", .08, top - .34, top - .10, .42, TANT, .02); tape("tape_blue2", -.78, top - 1.3, top - .8, .2, BLUET, -.1)

# ---------------- 4. instruments ----------------
P0 = P
def P(x, y, z):                                           # the front leans in: whatever stands near it moves aft with the wall behind it
    w = min(1, max(0, (15.0 - x) / 1.3)) if x > 12.2 else 0; return P0(x + w * (.28 + .11 * (z - 6)), y, z)
SND = plate("sounder", "sounder", emit=1.9)
def crt(x, y, z, w=1.32, h=1.0, dp=.95, yaw=0, tilt=-6):
    """1970s-80s colour sounder: rounded metal case, deep bezel, glass, buttons down the right, knobs"""
    r_ = D.objects.new("wh_sounder", None); link(r_); K = []
    K.append(box("snd_case", (24, 0, 0), (dp, w, h), GREY, b=.07)); K.append(box("snd_bezel", (24 + dp / 2, 0, 0), (.09, w * .97, h * .95), BLACK, b=.045)); K.append(box("snd_strip", (24 + dp / 2 + .05, 0, h * .39), (.02, w * .86, h * .09), mat("snd_strip", (.10, .20, .11), .4, wear=.3), b=.006))
    n = 14; me = D.meshes.new("snd_screen"); sw, sh = w * .66, h * .64; vs = [(.03 * F * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2), (i / n - .5) * sw * F, (j / n - .5) * sh * F) for j in range(n + 1) for i in range(n + 1)]
    me.from_pydata(vs, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); uv = me.uv_layers.new(); me.materials.append(SND)
    for l in me.loops: q = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (q.y / F / sw + .5, q.z / F / sh + .5)
    o = link(D.objects.new("wh_snd_screen", me)); o.location = P(24 + dp / 2 + .052, -w * .11, -h * .03); K.append(o)
    for i in range(6):
        for j in range(2): K.append(box("snd_key", (24 + dp / 2 + .06, w * (.31 + .075 * j), h * (.24 - .085 * i)), (.03, .065, .05), WHITE if (i + j) % 3 else RED, b=.008))
    for i in range(2): K.append(cyl("snd_knob", (24 + dp / 2 + .04, w * (.30 + .1 * i), -h * .37), (24 + dp / 2 + .14, w * (.30 + .1 * i), -h * .37), .05, BLACK))
    for sd in (-1, 1): K.append(box("snd_yoke", (24, sd * (w / 2 + .03), -h * .25), (.16, .04, h * .8), GREY))
    K.append(box("snd_foot", (24, 0, -h * .64), (.4, w + .1, .04), GREY))
    bpy.context.view_layer.update()
    for o in K: o.parent = r_
    r_.location = P(x, y, z); r_.rotation_euler = (0, math.radians(tilt), math.radians(yaw)); return r_
def radio(x, y, z, w, h, dp, yaw=0, m=GREY, knobs=3):
    r_ = link(D.objects.new("wh_radio", None)); K = [box("rad_case", (24, 0, 0), (dp, w, h), m, b=.03), box("rad_face", (24 + dp / 2, 0, 0), (.05, w * .94, h * .86), BLACK, b=.015), box("rad_dial", (24 + dp / 2 + .03, -w * .22, h * .1), (.015, w * .36, h * .4), mat("dial", (.5, .4, .2), .3, emit=((1, .55, .18), .5)), b=.004)]
    for i in range(knobs): q = w * (.06 + .36 * i / max(1, knobs - 1)); K.append(cyl("rad_knob", (24 + dp / 2, q, -h * .12), (24 + dp / 2 + .12, q, -h * .12), .05 + .02 * (i == 0), BLACK if i % 2 else CHROME))
    for sd in (-1, 1): K.append(cyl("rad_screw", (24 + dp / 2 + .02, sd * w * .44, h * .34), (24 + dp / 2 + .04, sd * w * .44, h * .34), .02, CHROME, 12, 0))
    K.append(ball("rad_led", (24 + dp / 2 + .03, w * .02, h * .28), .016, LED)); bpy.context.view_layer.update()
    for o in K: o.parent = r_
    r_.location = P(x, y, z); r_.rotation_euler = (0, 0, math.radians(yaw)); return r_
radio(13.75, -1.42, DZ + .25, 1.25, .44, .9, 4); radio(13.7, -2.9, DZ + .2, .75, .36, .7, 14, CREAM, 2); crt(13.7, -1.38, DZ + 1.10, yaw=5)
move(G["chart_plotter"], 13.75, 2.75, DZ, 1.12, yaw=-8); radio(13.35, 3.95, DZ + .19, .9, .36, .8, -12)
box("jbox", (12.62, -3.55, DZ + .30), (.3, .72, .44), GREY, b=.04); [cyl("jbox_gland", (12.74, -3.75 + .2 * k, DZ + .08), (12.80, -3.75 + .2 * k, DZ - .02), .05, BLACK) for k in range(3)]
box("throttle", (14.3, 1.35, DZ + .36), (.5, .62, .7), CHROME, b=.09); box("throttle_base", (14.3, 1.35, DZ + .03), (.68, .84, .06), GREY)
for sd, tip in ((-1, .24), (1, -.10)): cyl("throttle_arm", (14.3, 1.35 + sd * .34, DZ + .42), (14.3 + tip, 1.35 + sd * .40, DZ + .98), .028, CHROME, 16); ball("throttle_ball", (14.3 + tip, 1.35 + sd * .40, DZ + 1.03), .085, BLACK if sd > 0 else RED); cyl("throttle_hub", (14.3, 1.35 + sd * .30, DZ + .42), (14.3, 1.35 + sd * .37, DZ + .42), .13, CHROME)
box("red_box", (14.35, 2.0, DZ + .10), (.3, .5, .2), RED, yaw=-8, b=.02)
# VHF on the ceiling with its cord to the dash
_P = P; P = lambda x, y, z: P0(x + .52, y, z)
box("vhf", (13.72, .42, 8.40), (.62, .72, .42), BLACK, b=.07); box("vhf_face", (14.03, .42, 8.40), (.05, .60, .32), GREY, b=.03); [cyl("vhf_knob", (14.03, .42 + d_, 8.33), (14.14, .42 + d_, 8.33), .055, BLACK) for d_ in (-.2, .2)]; [box("vhf_slot", (14.06, .42, 8.42 + .035 * k), (.01, .26, .012), BLACK, b=.002) for k in range(4)]; ball("vhf_led", (14.06, .22, 8.50), .014, LEDG); P = _P
coilcord("vhf_cord", [(13.95, .52, 8.18), (14.0, .62, 7.4), (14.05, .50, 6.7), (14.0, -.2, 6.75), (13.9, -.62, 6.98)], turns=46); move(G["compass"], 14.3, -.62, DZ, 1.0) if "compass" in G else None

# ---------------- 5. charts and paper ----------------
CH = {k: plate(k, k, sheet=True, rough=.75) for k in ("chart_a", "chart_b", "chart_c", "tide_strip", "poster", *("page_%d" % i for i in range(6)))}
sheet("chart_main", (13.95, -3.75, DZ + .01), 2.75, 1.85, CH["chart_a"], yaw=188, curl=.05, seed=1); sheet("chart_under", (14.0, -4.55, DZ), 1.9, 1.4, CH["chart_c"], yaw=164, curl=.09, seed=2); sheet("chart_wheel", (14.25, -.95, DZ + .012), 1.5, 1.05, CH["chart_b"], yaw=170, curl=.03, seed=3); sheet("chart_stbd", (14.2, 3.6, DZ + .01), 1.8, 1.1, CH["chart_c"], yaw=192, curl=.06, seed=4)
for k, (y, z, w, h, m, yw) in enumerate(((-1.81, 7.72, .84, 1.08, "poster", 1.5), (1.82, 7.55, .74, 2.05, "tide_strip", -.8), (.75, 6.48, 1.9, .78, "chart_b", 1.5), (2.1, 6.55, .5, .62, "page_0", -4), (-2.65, 6.55, .42, .52, "page_2", 3), (-4.95, 7.35, .55, .8, "page_4", -3), (5.3, 7.5, .5, .95, "page_1", 2), (5.32, 6.9, .42, .55, "page_5", 6))): sheet("pinned_%d" % k, (U(y), vz(z)), w, h, CH[m], yaw=yw, curl=.055, seed=20 + k, base=FM)
sheet("pinned_s0", (sx(13.15), 4.55), .62, 1.15, CH["page_1"], yaw=2, curl=.12, seed=40, base=PS); sheet("pinned_s1", (sx(13.0), 5.6), .5, .66, CH["page_3"], yaw=-5, curl=.08, seed=41, base=PS); sheet("pinned_s2", (sx(15.2), 2.6), 2.1, 1.4, CH["chart_a"], yaw=1.5, curl=.10, seed=42, base=PS); sheet("pinned_p", (px(16.9), 4.9), .75, 1.05, CH["page_0"], yaw=-3, curl=.08, seed=43, base=PP)
for k, (y, z, w, h, m) in enumerate(((1.05, 6.93, .32, .10, BLUET), (1.45, 6.94, .22, .11, WHITE), (.62, 6.95, .2, .09, YEL), (0, 8.60, .75, .13, TANT), (-3.0, 6.62, .42, .13, WHITE), (-3.0, 6.42, .26, .1, BLACK), (3.5, 6.8, .3, .16, RED))): o = panel("label_%d" % k, FM @ Matrix.Translation(((U(y) - w / 2) * F, (vz(z) - h / 2) * F, .045 * F)), (w, h), [], m, .006, .015, .002)
for k in range(13): sheet("pile_%d" % k, (13.45 + rnd.uniform(-.06, .06), 4.95 + rnd.uniform(-.08, .08), DZ + .72 + k * .032), .9 + rnd.uniform(-.15, .25), 1.15, CH[rnd.choice(["page_0", "page_1", "page_3", "page_4", "chart_c", "chart_b"])], yaw=rnd.uniform(-22, 22), curl=rnd.uniform(.05, .2), seed=60 + k)
b_ = ball("green_bag", (13.55, 4.95, DZ + .36), .5, BAG, (1.0, 1.15, .74)); t_ = D.textures.new("wh_crumple", "CLOUDS"); t_.noise_scale = .06; t_.noise_depth = 3
def crumple(o, s, lv=2): sd = o.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = lv; d_ = o.modifiers.new("d", "DISPLACE"); d_.texture = t_; d_.texture_coords = "GLOBAL"; d_.strength = s
crumple(b_, .05)
for k, (x, y, r_) in enumerate(((14.35, -3.4, 25), (14.15, -4.3, -40))):                # dividers
    a = math.radians(r_); q = lambda l, o_: (x + l * math.cos(a + o_), y + l * math.sin(a + o_), DZ + .055)
    for o_ in (-.14, .14): cyl("divider", (x, y, DZ + .07), q(.62, o_), .018, BRASS, 10, 0, .005)
    cyl("divider_pin", (x, y, DZ + .04), (x, y, DZ + .12), .035, BRASS, 16)
for k, (x, y, r_, m) in enumerate(((14.1, -3.0, 70, YEL), (14.4, .75, 15, YEL), (14.35, 3.1, 100, BLACK))): a = math.radians(r_); cyl("pencil", (x, y, DZ + .05), (x + .45 * math.cos(a), y + .45 * math.sin(a), DZ + .05), .013, m, 6, 0)
for k in range(5): z = 8.45 + rnd.uniform(-.03, .06); cyl("chart_roll", (13.55 + .15 * k, 3.4 + rnd.uniform(-.3, .3), z), (13.6 + .15 * k, 5.6 + rnd.uniform(-.1, .1), z + .02), .062, CH[("chart_a", "page_1", "chart_b", "page_0", "chart_c")[k]], 20, 0)
for y in (3.9, 5.0): box("roll_rack", (13.9, y, 8.36), (.9, .05, .03), WOOD)

# ---------------- 6. twenty years of things ----------------
def scan(asset, x, y, z, yaw=0, k=1.0, tilt=0):
    """scanned CC0 model from Poly Haven at real size"""
    old = set(D.objects); oi = set(D.images); bpy.ops.import_scene.gltf(filepath=os.path.join(PROPS, "polyhaven", asset, asset + ".gltf")); new = [o for o in D.objects if o not in old]; rt = link(D.objects.new("wh_scan_" + asset, None))
    for im in set(D.images) - oi: im["wh_scan"] = 1        # shrunk before packing
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
        if o.parent is None: o.parent = rt
    rt.rotation_euler = (math.radians(tilt), 0, math.radians(yaw)); rt.scale = (k,) * 3; b = bounds(bv(rt)); print("SCAN", asset, [round((b[1][i] - b[0][i]) / F, 2) for i in range(3)]); return move(rt, x, y, z)
scan("oil_tin", 13.2, -5.0, DZ + .01, 70); scan("spray_paint_bottles", 13.15, -2.65, DZ + .01, 85, .8); scan("lubricant_spray", 13.2, .95, DZ + .01, 60); scan("russian_food_cans_01", 13.9, -5.25, DZ + .01, 20, .8); scan("bleach_bottle", 13.1, 4.3, DZ + .01, 95, .75)
scan("clipboard", 14.2, 4.35, DZ + .03, 100); scan("pliers", 14.5, -1.0, DZ + .02, 35, 1, 90); scan("adjustable_wrench", 14.45, 2.35, DZ + .02, 15); scan("portable_cassette_player", 16.8, 5.1, 5.33, 100, .8); scan("vintage_lighter", 14.5, .55, DZ + .02, 30)
if "binoculars" in G: move(G["binoculars"], 14.32, 2.95, DZ + .01, 1.15, yaw=-60)
for k, (x, y, yw) in dict(thermos=(12.85, 1.9, 0), cigarette=(14.45, .95, 30), can_rusted=(12.95, -2.2, 0), measuring=(14.4, 4.4, 20), flashlight=(13.9, 4.05, 0), screwdriver=(14.45, -2.4, 40)).items():
    if k in G: move(G[k], x, y, DZ + .01, yaw=yw)
if "notepads" in G:
    for o in [G["notepads"], *G["notepads"].children_recursive]: o.hide_render = o.hide_viewport = True
for n_, x, y, z in (("extinguisher", 17.2, -5.35, 4.6),):
    for r_ in W:
        if n_ in r_.name: move(r_, x, y, z)
# the dash is where everything he touches ends up
LOG = [mat("cover_%d" % k, c, .7, wear=.45) for k, c in enumerate(((.05, .08, .17), (.22, .05, .035), (.05, .12, .09), (.33, .25, .14)))]
for k in range(4): box("logbook", (12.95, -.62 + .02 * k, DZ + .05 + .085 * k), (.62, .86 - .05 * k, .08), LOG[k], yaw=rnd.uniform(-9, 9), b=.012); box("log_pages", (12.96, -.62 + .02 * k, DZ + .05 + .085 * k), (.60, .84 - .05 * k, .055), WHITE, yaw=0, b=.004)
for k in range(26):                                       # small change of a working life: fuses, bolts, shells, caps, batteries
    x, y = rnd.uniform(13.2, 14.6), rnd.choice((rnd.uniform(-2.6, -.4), rnd.uniform(.4, 5.3))); a = rnd.uniform(0, 6.3); l_ = rnd.uniform(.05, .14); cyl("bit", (x, y, DZ + .045), (x + l_ * math.cos(a), y + l_ * math.sin(a), DZ + .045), rnd.uniform(.016, .034), rnd.choice((BRASS, GREY, BLACK, CHROME, RED)), 12, 0)
for x, y, r0, m in ((13.55, .72, .16, BLACK), (13.55, .74, .15, BLUET), (14.5, -1.75, .14, WHITE)):       # tape rolls
    bpy.ops.mesh.primitive_torus_add(major_radius=r0 * F, minor_radius=.05 * F, major_segments=36, minor_segments=8); o = bpy.context.object; o.name = "wh_tape_roll"; o.location = P(x, y, DZ + .06 + (.1 if m is BLUET else 0)); o.scale = (1, 1, 1.3); o.data.materials.append(m); bpy.ops.object.shade_smooth()
SCANNED = True
for k, (x, y, w, h, m, yw) in enumerate(((14.3, -2.2, .7, .95, "page_2", 30), (14.45, .55, .62, .8, "page_0", -18), (14.35, 2.35, .7, .9, "page_4", 12), (14.35, 4.6, .8, 1.0, "page_3", -28), (14.5, -5.1, .7, .9, "page_5", 14), (13.3, -2.3, .8, 1.0, "page_1", -8))): sheet("dash_paper_%d" % k, (x, y, DZ + .018 + .003 * k), w, h, CH[m], yaw=yw, curl=.07, seed=100 + k)
wire("fish_line", [(14.2 + .22 * math.sin(k * 1.3) * (1 - k / 60), 1.95 + .26 * math.cos(k * 1.27), DZ + .05 + .012 * (k % 5)) for k in range(44)], .006, WIRES[4]); wire("cord_coil", [(14.25 + .2 * math.cos(k * .7), -2.75 + .24 * math.sin(k * .7), DZ + .05 + .008 * k / 3) for k in range(34)], .022, D.materials["v9_rope"])
box("carton", (13.1, 5.1, DZ + .16), (.8, .9, .3), LOG[3], yaw=8); mug2 = cyl("mug2", (14.2, 1.95 - 1.2 + .02, DZ), (14.2, .77, DZ + .38), .16, CREAM, 36, .02, .17)
# overhead shelf, port: gear, a red rag, a bare bulb
box("shelf", (13.75, -4.55, 8.02), (1.0, 2.1, .06), WOOD); box("shelf_lip", (14.24, -4.55, 8.08), (.05, 2.1, .16), WOOD); radio(13.75, -4.2, 8.27, 1.15, .40, .8, 3, BLACK, 4); radio(13.75, -5.25, 8.22, .7, .32, .7, -5, GREY, 2)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=34, y_segments=34, size=.36 * F)
for v in bm.verts:
    x, y = v.co.x / F, v.co.y / F; e = max(0, x - .06); v.co = Vector((min(x, .10) * F * 1.4, y * F * 1.5, (-e * 1.5 + .03 * math.sin(y * 17 + 4 * x) * (1 + 2 * e)) * F))
me = D.meshes.new("rag"); bm.to_mesh(me); bm.free(); me.materials.append(CLOTH); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = link(D.objects.new("wh_rag", me)); o.location = P(14.18, -4.1, 8.52); crumple(o, .02, 1)
cyl("bulb_cap", (14.45, -4.05, 7.86), (14.45, -4.05, 7.72), .055, BLACK); ball("bulb", (14.45, -4.05, 7.62), .10, BULB, (1, 1, 1.15)); wire("bulb_wire", [(14.45, -4.05, 7.85), (14.42, -4.0, 8.2), (14.3, -3.7, 8.55), (14.0, -3.2, 8.62)], .012, BLACK)
cyl("dome_ring", (15.0, -.75, 8.70), (15.0, -.75, 8.64), .28, CREAM, 40, .02); ball("dome", (15.0, -.75, 8.64), .24, mat("dome_glass", (.8, .78, .68), .25, wear=.25, coat=.5), (1, 1, .55))
P = lambda x, y, z: P0(x, y, z + .55)
# starboard side table: mug, jar, tackle
box("side_top", (16.1, 4.95, 4.72), (2.1, 1.55, .09), WORN, b=.03); box("side_body", (16.1, 5.05, 3.5), (1.95, 1.35, 2.5), D.materials["wh_dash_front"], b=.03); box("side_door", (16.1, 4.36, 3.5), (1.6, .04, 1.9), WOOD); cyl("mug", (15.65, 4.6, 4.77), (15.65, 4.6, 5.17), .17, MUGM, 40, .02, .18); cyl("coffee", (15.65, 4.6, 5.165), (15.65, 4.6, 5.178), .15, mat("coffee", (.03, .015, .008), .05), 32, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=.12 * F, minor_radius=.027 * F, major_segments=32, minor_segments=10); o = bpy.context.object; o.name = "wh_mug_handle"; o.location = P(15.72, 4.40, 4.97); o.rotation_euler = (math.radians(90), 0, math.radians(70)); o.data.materials.append(MUGM); bpy.ops.object.shade_smooth()
cyl("jar", (15.9, 5.35, 4.77), (15.9, 5.35, 5.27), .17, GLASS, 36, .03); cyl("jar_lid", (15.9, 5.35, 5.27), (15.9, 5.35, 5.35), .175, GREY); [cyl("jar_bolt", (15.9 + rnd.uniform(-.08, .08), 5.35 + rnd.uniform(-.08, .08), 4.80 + .05 * k), (15.9 + rnd.uniform(-.1, .1), 5.35 + rnd.uniform(-.1, .1), 4.86 + .05 * k), .022, BRASS if k % 2 else GREY, 8, 0) for k in range(8)]
sheet("side_paper", (16.45, 4.75, 4.78), .9, .7, CH["page_5"], yaw=30, seed=81); sheet("side_paper2", (16.75, 5.2, 4.79), .95, .7, CH["page_3"], yaw=-14, seed=82); box("matchbox", (16.25, 5.35, 4.86), (.4, .6, .16), mat("blue_card", (.08, .18, .40), .7, wear=.35), yaw=14)
P = _P
# mooring line hung on a hook by the port window, and his spare cap line
wire("hook_rope", [(14.9, -5.68, 8.3)] + [(14.9 + .16 * math.sin(k * 1.9), -5.62 + .03 * (k % 3), 8.2 - 1.5 * abs(math.sin(k * .8))) for k in range(1, 18)] + [(14.8, -5.6, 5.95)], .032, D.materials["v9_rope"])

# ---------------- 7. wiring: a loom along the ceiling that was added to for twenty years ----------------
for k in range(11):
    ph = rnd.uniform(0, 6); y0, y1 = -5.6 + rnd.uniform(0, .6), 5.6 - rnd.uniform(0, 1.2); wire("loom_%d" % k, [(13.62 + .03 * (k % 4), y0 + (y1 - y0) * i / 26, 8.54 + .02 * (k // 4) - (.05 + .045 * (k % 3)) * abs(math.sin(i * .62 + (k % 2) * .25)) + .012 * math.sin(i * 1.7 + ph)) for i in range(27)], .013 + .005 * (k % 3), WIRES[k % 6])
for i in range(9): y = -5.1 + 1.22 * i; box("loom_tie", (13.67, y, 8.52), (.16, .04, .12), WHITE if i % 2 else BLACK, b=.01)
for k, (a, b_) in enumerate((((13.65, -2.3, 8.5), (13.4, -1.7, 6.5)), ((13.65, -4.9, 8.4), (13.0, -4.7, 6.0)), ((13.65, 2.9, 8.5), (13.3, 3.1, 6.7)), ((13.65, 3.0, 8.5), (13.3, 3.9, 6.2)), ((13.65, -3.4, 8.5), (12.72, -3.6, 6.4)))): wire("drop_%d" % k, [a, (a[0] - .1, a[1] + .1, a[2] - .5), ((a[0] + b_[0]) / 2 + .2, (a[1] + b_[1]) / 2 + rnd.uniform(-.2, .2), 7.1), (b_[0] + .1, b_[1], b_[2] + .3), b_], .016, WIRES[k % 6])
for k in range(3): y = 2.4 + .3 * k; wire("loop_%d" % k, [(13.7, y, 8.5)] + [(13.75, y + .25 * math.sin(i * 1.05), 8.2 - .2 * math.cos(i * 1.05) - .1) for i in range(8)] + [(13.7, y + .2, 8.5)], .013, WIRES[(k * 2) % 6])
for k in range(9): y = rnd.uniform(.7, 2.4); wire("dash_wire_%d" % k, [(12.8, y, DZ + .1), (13.3, y + rnd.uniform(-.4, .4), DZ + .2), (13.8, y + rnd.uniform(-.6, .6), DZ + .06), (14.05, y + rnd.uniform(-.5, .5), DZ + .18), (13.6, y + rnd.uniform(-1, 1), DZ + .05)], .015, WIRES[(k * 5 + 2) % 6])
coilcord("crt_cord", [(13.9, 2.15, DZ + 1.0), (14.35, 2.05, DZ + .9), (14.4, 2.25, DZ + .2), (14.45, 2.5, DZ + .06)], .035, 26, WHITE, .011)

# ---------------- 8. light and camera (all in the outliner: whl_*) ----------------
P = P0
def area(n, c, aim, s, w, rgb, spread=180):
    l = D.lights.new(n, "AREA"); l.energy = w; l.size = s * F; l.color = rgb; l.spread = math.radians(spread); o = D.objects.new(n, l); D.collections["LIGHTS"].objects.link(o); o.location = P(*c); o.rotation_euler = (P(*aim) - P(*c)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
area("whl_salon_bounce", (17.3, 1.2, 7.9), (13.6, -.5, 6.0), 2.4, 9, (1, .95, .86)); area("whl_sun_stbd", (15.4, 5.55, 7.55), (14.1, -2.6, 6.0), 1.25, 24, (1, .86, .65), 26); area("whl_sun_wall", (15.0, 5.5, 7.6), (13.4, -3.4, 7.0), .5, 7, (1, .84, .60), 16)
area("whl_window_sky", (13.95, 0, 7.75), (15.8, 0, 4.6), 2.6, 15, (.74, .87, 1.0)); area("whl_chair", (17.45, -1.6, 7.6), (16.6, 0, 5.0), .5, 2.5, (1, .9, .75), 90)
l = D.lights.new("whl_bulb", "POINT"); l.energy = 1.0; l.color = (1, .62, .28); l.shadow_soft_size = .03; o = D.objects.new("whl_bulb", l); D.collections["LIGHTS"].objects.link(o); o.location = P(14.6, -4.05, 7.5)
def cam(name, loc, look, lens, expo, res, clip, fs=2.8, focus=None, shift=0.):
    cd = D.cameras.new("cam_" + name); c = D.objects.new("cam_" + name, cd); D.collections["CAMERAS"].objects.link(c); c.location = P(*loc); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y"); cd.lens = lens; cd.shift_y = shift; cd.clip_start = clip * F; cd.clip_end = 800
    cd.dof.use_dof = True; cd.dof.focus_distance = (P(*(focus or look)) - P(*loc)).length; cd.dof.aperture_fstop = fs; c["exposure"] = expo; c["exterior"] = True; c["res"] = res; c["lift"], c["gain"] = (1.02, 1.022, 1.0), (1.0, 1.0, .95)
cam("wheelhouse", (21.4, .12, 7.8), (13.9, .12, 7.8), 22.5, .62, (1344, 563), 3.95, shift=-.118); cam("chart_table", (16.6, -2.2, 7.7), (13.8, -3.9, 6.0), 28, .6, (1344, 563), .05); cam("wheelhouse_stbd", (16.9, -3.2, 7.3), (13.8, 3.6, 6.4), 22, .6, (1344, 563), .05)
S.camera = D.objects["cam_wheelhouse"]
OUT = os.path.join(ROOT, "v11"); os.makedirs(OUT, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v11_work.blend"))
else:
    tmp = os.path.join(ROOT, "_local", "v11_slim"); os.makedirs(tmp, exist_ok=True)       # tiled background maps a little smaller: the file must stay under 95 MB
    for im in list(D.images):
        if im.packed_file and "_s" in os.path.splitext(im.name)[0][-4:] and im.size[0] >= 1024:
            n = 800 if im.size[0] > 1100 else 600; im.scale(n, n); im.filepath_raw = os.path.join(tmp, bpy.path.clean_name(os.path.splitext(im.name)[0]) + ".jpg"); im.file_format = "JPEG"; im.save(); im.unpack(method="REMOVE"); im.filepath = im.filepath_raw; im.reload()
    for im in list(D.images):
        if im.get("wh_scan") and im.size[0] > 320:
            im.scale(320, 320); im.filepath_raw = os.path.join(tmp, "scan_" + bpy.path.clean_name(os.path.splitext(im.name)[0]) + ".jpg"); im.file_format = "JPEG"; im.save()
            if im.packed_file: im.unpack(method="REMOVE")
            im.filepath = im.filepath_raw; im.reload()
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); f_ = os.path.join(OUT, "miss_alma_boat_v11.blend"); bpy.ops.wm.save_as_mainfile(filepath=f_, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f_) / 1e6))
print("DONE v11")
