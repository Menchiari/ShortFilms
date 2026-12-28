"""Miss Alma v22, the cockpit (Leonard, 2026-12-28, with his Midjourney helm frame: "cockpit looks better here check all details I want
improvement", "it's not just the colors I think it's the amount of details too").
Opens v21. Meshes hidden since earlier versions are left out here to make room (they stay in v21 and before).
Run: blender -b v21/miss_alma_boat_v21.blend -P cockpit_v22.py -- <boat_dir> [nosave]"""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, noise as mn
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; D = bpy.data; O = D.objects; F = .3048; rn = random.Random(1968)
P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); ft = lambda v: (v.x / F + 24, v.y / F, v.z / F)
upd = lambda: bpy.context.view_layer.update(); TAU = 6.28318530718

# ---------------- room in the file ----------------
gone = [o for o in O if o.type == "MESH" and o.hide_render and not o.children]
for o in gone: O.remove(o)
for _ in range(3): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
print("LEFT OUT", len(gone))
C = D.collections.new("COCKPIT_V22"); par = next(c for c in D.collections if "SMALL_THINGS" in c.children) if any("SMALL_THINGS" in c.children for c in D.collections) else None
for s in D.scenes:
    if "SMALL_THINGS" in s.collection.children: s.collection.children.link(C)
if par: par.children.link(C)
def bb(o):
    q = [o.matrix_world @ Vector(c) for c in o.bound_box]; q = [ft(v) for v in q]; return [min(v[k] for v in q) for k in range(3)], [max(v[k] for v in q) for k in range(3)]
def hide(*names):
    for n in names:
        for o in [o for o in O if o.name == n or (n.endswith("*") and o.name.startswith(n[:-1]))]:
            for q in [o] + list(o.children_recursive): q.hide_render = q.hide_viewport = True
def shift(o, dx=0, dy=0, dz=0): o.matrix_world = Matrix.Translation(Vector((dx, dy, dz)) * F) @ o.matrix_world

# ---------------- materials ----------------
def mat(name, c1, c2=None, rough=(.45, .75), metal=0., bump=.25, sc=14, wear=None, wear_amt=.5, stretch=None, emit=None, dirt=.6):
    m = D.materials.new("v22_" + name); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; c2 = c2 or tuple(v * .55 for v in c1)
    co = N.new("ShaderNodeTexCoord").outputs["Object"]
    if stretch: mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; K.new(co, mp.inputs[0]); co = mp.outputs[0]
    def noi(s, d=6, r=.62): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Roughness"].default_value = r; K.new(co, n.inputs["Vector"]); return n.outputs["Fac"]
    def rng(v, a, c, lo=0., hi=1.): r = N.new("ShaderNodeMapRange"); K.new(v, r.inputs["Value"]); [setattr(r.inputs[k], "default_value", x) for k, x in (("From Min", a), ("From Max", c), ("To Min", lo), ("To Max", hi))]; return r.outputs[0]
    def mix(f, a, c):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(f, q.inputs[0])
        for i, v in ((6, a), (7, c)): setattr(q.inputs[i], "default_value", (*v, 1)) if isinstance(v, tuple) else K.new(v, q.inputs[i])
        return q.outputs[2]
    n1, n2 = noi(sc), noi(sc * 9, 4); col = mix(rng(n1, .36, .66), c1, c2)
    if wear: g = N.new("ShaderNodeNewGeometry").outputs["Pointiness"]; w = N.new("ShaderNodeMath"); w.operation = "ADD"; K.new(rng(g, .505, .56, 0, .5), w.inputs[0]); K.new(rng(n2, .3, .8, 0, .5), w.inputs[1]); col = mix(rng(w.outputs[0], .98 - wear_amt, 1.03 - wear_amt), col, wear)
    if dirt: ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .03; col = mix(rng(ao.outputs["AO"], .95, .35, 0, dirt), col, (.030, .022, .014))
    K.new(col, b.inputs["Base Color"]); K.new(rng(n2, .3, .7, *rough), b.inputs["Roughness"]); b.inputs["Metallic"].default_value = metal
    if bump: p = N.new("ShaderNodeBump"); p.inputs["Strength"].default_value = bump; p.inputs["Distance"].default_value = .0015; K.new(n2, p.inputs["Height"]); K.new(p.outputs[0], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m
def tone(name, col, f, mode="MIX"):
    """pull one existing material toward a color, before its own salt and fade"""
    m = D.materials.get(name)
    if not m: print("no material", name); return
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); s = b.inputs["Base Color"]
    if s.is_linked and s.links[0].from_node.type == "GROUP" and "Color" in s.links[0].from_node.inputs: s = s.links[0].from_node.inputs["Color"]
    q = nt.nodes.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = mode; q.inputs[0].default_value = f; q.inputs[7].default_value = (*col, 1)
    if s.is_linked: nt.links.new(s.links[0].from_socket, q.inputs[6])
    else: q.inputs[6].default_value = s.default_value
    nt.links.new(q.outputs[2], s)
def grp(name, **kw):
    m = D.materials.get(name)
    for n in m.node_tree.nodes if m else ():
        if n.type == "GROUP" and "Salt amount" in n.inputs:
            for k, v in kw.items(): n.inputs[{"salt": "Salt amount", "fade": "Fade"}[k]].default_value = v
def bsdf(name): return next(n for n in D.materials[name].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def use(o, m): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
g = D.node_groups["AGE_paper"]; N, K = g.nodes, g.links; q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs[0].default_value = .30; q.label = q.name = "AGE, paper"
z = N.new("ShaderNodeMix"); z.data_type = "RGBA"; z.blend_type = "MULTIPLY"; z.inputs[0].default_value = 1; z.inputs[7].default_value = (.80, .79, .74, 1); K.new(N["Mix"].outputs[2], z.inputs[6]); K.new(z.outputs[2], q.inputs[6]); K.new(N["Mix.007"].outputs[2], q.inputs[7]); K.new(q.outputs[2], next(n for n in N if n.type == "GROUP_OUTPUT").inputs[0])      # paper is pale again, stained instead of brown
def image(mname, old, path):
    im = D.images.load(os.path.join(ROOT, path)); im.pack()
    for n in D.materials[mname].node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and old in n.image.name: n.image = im
image("wh_sounder", "sounder", "textures/wheelhouse_v22/sounder.jpg"); bsdf("wh_sounder").inputs["Emission Strength"].default_value = .42
image("wh_dial_face", "dial", "textures/wheelhouse_v22/dial.jpg"); bsdf("wh_dial_face").inputs["Emission Strength"].default_value = .03
CASE = mat("instrument_grey", (.112, .124, .108), (.070, .078, .067), (.34, .58), 0, .15, 5, (.24, .24, .20), .05); CASE2 = mat("instrument_dark", (.050, .056, .050), (.028, .032, .029), (.35, .6), 0, .12, 6, (.14, .14, .12), .04)
CHROME = mat("worn_chrome", (.62, .61, .57), (.40, .39, .35), (.10, .30), 1., .12, 7, dirt=.45); ALU = mat("aluminium_old", (.40, .39, .355), (.27, .255, .22), (.32, .62), .55, .20, 4, (.17, .10, .05), .06)
BLACK = mat("black_knob", (.012, .012, .012), (.022, .021, .019), (.16, .36), 0, .10, 12); TANW = mat("dash_edge_wood", (.200, .138, .082), (.070, .046, .028), (.55, .85), 0, .7, 5, (.34, .29, .21), .24, stretch=(1, .10, 1))
FRAME = mat("frame_old_alloy", (.255, .240, .195), (.150, .135, .105), (.45, .8), .15, .55, 16, (.42, .41, .37), .46); MOULD = mat("window_mould", (.020, .024, .014), (.050, .046, .028), (.7, .95), 0, .6, 40, dirt=0); BOLT = mat("frame_bolt", (.24, .19, .13), (.11, .07, .04), (.4, .7), .7, .3, 90)
for n, f in (("wh_wall_fwd", .52), ): tone(n, (.50, .46, .35), f)
grp("v8_glass", salt=.12); tone("wh_dash_front", (.030, .036, .034), .72); tone("v14_panel_grey", (.050, .060, .054), .72); grp("v14_panel_grey", salt=.35); grp("wh_window_alloy", salt=.5)
for m in D.materials:
    if m.name.startswith("v14_lens"): b = bsdf(m.name); b.inputs["Emission Strength"].default_value *= .035; b.inputs["Emission Color"].default_value = [.35 + .65 * v for v in b.inputs["Emission Color"].default_value[:3]] + [1]; c = b.inputs["Base Color"].default_value; b.inputs["Base Color"].default_value = (c[0] * .055 + .022, c[1] * .045 + .018, c[2] * .04 + .013, 1); b.inputs["Roughness"].default_value = .38
    if m.name.startswith("wh_dial") and m.name != "wh_dial_face": tone(m.name, (.34, .32, .25), .6)
for n in ("v16_vinyl_back", "v16_vinyl_seat"): tone(n, (.042, .020, .013), .90); grp(n, salt=.10, fade=.15)
for n in ("v16_vinyl_back", "v16_vinyl_seat"):
    b = bsdf(n); nt = D.materials[n].node_tree; l = b.inputs["Roughness"].links[0].from_socket; r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .16; r.inputs["To Max"].default_value = .62; nt.links.new(l, r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
tone("v14_green_plastic", (.030, .150, .045), .75); grp("v14_green_plastic", salt=.1)

# ---------------- builders (feet) ----------------
def obj(name, V, Fc, m, smooth=True, sub=None):
    me = D.meshes.new("v22_" + name); me.from_pydata([tuple(round(c, 5) for c in P(*v)) for v in V], [], Fc)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); me.validate(); o = O.new("v22_" + name, me); C.objects.link(o)
    if sub: b = o.modifiers.new("b", "BEVEL"); b.width = sub * F; b.segments = 2; b.limit_method = "ANGLE"; o.modifiers.new("w", "WEIGHTED_NORMAL")
    return o
def lathe(name, prof, at, ax, m, n=24, idx=None):
    q = Vector(ax).normalized().to_track_quat("Z", "Y"); at = Vector(at); V = [tuple(at + q @ Vector((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), h))) for h, r in prof for i in range(n)]
    Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; o = obj(name, V, Fc, m)
    if idx: o.data.polygons.foreach_set("material_index", [idx[j] for j in range(len(prof) - 1) for i in range(n)])
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges: e.smooth = len(e.link_faces) != 2 or e.calc_face_angle(0) < .7
    bm.to_mesh(o.data); bm.free(); return o
def tube(name, pts, r, m, n=7, close=False):
    pts = [Vector(p) for p in pts]; V, Fc = [], []; up = Vector((.13, .31, .94)); L = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]).normalized(); s = d.cross(up); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); u = s.cross(d); up = u; V += [tuple(p + (s * math.cos(TAU * k / n) + u * math.sin(TAU * k / n)) * r) for k in range(n)]
    for i in range(L - 1): Fc += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    return obj(name, V, Fc, m)
def spline(ps, k=8):
    ps = [Vector(p) for p in ps]; out = []
    for i in range(len(ps) - 1):
        a, b, c, d = ps[max(i - 1, 0)], ps[i], ps[i + 1], ps[min(i + 2, len(ps) - 1)]; out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (j / k for j in range(k))]
    return out + [ps[-1]]
def box(name, c, s, m, yaw=0, tilt=0, bev=.012):
    R = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(tilt), 3, "Y"); V = [tuple(Vector(c) + R @ Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return obj(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, True, bev)
def sheet(name, f, nu, nv, m, thick=.004):
    """a sheet of paper or tape: f(u, v) gives the point"""
    V = [tuple(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; o = obj(name, V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], m)
    uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[l], "uv", ((o.data.loops[l].vertex_index % (nu + 1)) / nu, (o.data.loops[l].vertex_index // (nu + 1)) / nv)) for l in range(len(o.data.loops))]
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick * F; s.offset = 1; return o
def helix(a, b, r, turns, sag=0, n=12):
    a, b = Vector(a), Vector(b); d = (b - a); s = d.cross(Vector((.2, .9, .1))).normalized(); u = d.normalized().cross(s); T = int(turns * n); return [a + d * (i / T) + Vector((0, 0, -sag * 4 * (i / T) * (1 - i / T))) + (s * math.cos(TAU * i / n) + u * math.sin(TAU * i / n)) * r for i in range(T + 1)]
def cloth(name, at, size, m, boxes, yaw=0, n=44, frames=46, seed=0, fold=.0):
    """a real cloth drop, frozen: at = where it is let go, boxes = what it falls on (center, size). The result is kept in _local/v22_cloth"""
    import json, hashlib; cp = os.path.join(ROOT, "_local", "v22_cloth", "%s_%s.json" % (name, hashlib.md5(repr((at, size, boxes, yaw, n, frames, seed, fold)).encode()).hexdigest()[:8])); fc = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    def done(W):
        r = obj(name, W, fc, m); q = r.modifiers.new("s", "SOLIDIFY"); q.thickness = .0016; q = r.modifiers.new("ss", "SUBSURF"); q.levels = q.render_levels = 1; return r
    if os.path.exists(cp): return done(json.load(open(cp)))
    keep = bpy.context.window.scene; S = D.scenes.new("sim"); bpy.context.window.scene = S; cl = []
    for c, s in boxes:
        bpy.ops.mesh.primitive_cube_add(size=1, location=P(*c)); o = bpy.context.object; o.scale = Vector(s) * F; o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .004; o.collision.cloth_friction = 25; cl.append(o)
    me = D.meshes.new("cl"); R = Matrix.Rotation(math.radians(yaw), 3, "Z"); V = []
    for j in range(n + 1):
        for i in range(n + 1): p = Vector(((i / n - .5) * size[0], (j / n - .5) * size[1], 0)); p.z = .16 * mn.noise(Vector((p.x * 2.2 + seed, p.y * 2.2, 3))) + fold * math.sin(p.x * 9 + seed); p.x *= 1 - fold; V.append(tuple((P(*at)) + (R @ p) * F))
    me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); o = O.new("cl", me); S.collection.objects.link(o); mc = o.modifiers.new("cloth", "CLOTH"); s = mc.settings; s.quality = 6; s.mass = .35; s.tension_stiffness = 12; s.bending_stiffness = .25; mc.collision_settings.distance_min = .004; mc.collision_settings.use_self_collision = True; mc.collision_settings.self_distance_min = .003; S.frame_end = frames
    for f in range(1, frames + 1): S.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); W = [ev.data.vertices[i].co.copy() for i in range(len(V))]; bpy.context.window.scene = keep; [O.remove(x) for x in cl + [o]]; D.scenes.remove(S)
    W = [ft(w) for w in W]; os.makedirs(os.path.dirname(cp), exist_ok=True); json.dump(W, open(cp, "w")); return done(W)
def scan(asset, only, x, y, z, yaw=0, k=1., tilt=(0, 0), size=512):
    old, oi = set(O), set(D.images); bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "props", "polyhaven_v22", asset, asset + ".gltf")); new = [o for o in O if o not in old]; upd(); keep = [o for o in new if o.type == "MESH" and (not only or any(t in o.name for t in only))]
    rt = O.new("v22_" + asset, None); C.objects.link(rt)
    for o in keep:
        w = o.matrix_world.copy(); o.parent = rt; o.matrix_world = w
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
    [O.remove(o) for o in new if o not in keep]
    for im in set(D.images) - oi:
        if im.size[0] > size: im.scale(size, size)
        p = os.path.join(ROOT, "_local", "v22_tex"); os.makedirs(p, exist_ok=True); im.filepath_raw = os.path.join(p, "%s_%s.jpg" % (asset, im.name.replace("/", "_"))); im.file_format = "JPEG"; im.save(); (im.unpack(method="REMOVE") if im.packed_file else None); im.filepath = im.filepath_raw; im.reload(); im.pack()
    place(rt, x, y, z, yaw, k, tilt); return rt
def place(rt, x, y, z, yaw=0, k=1., tilt=(0, 0)):
    rt.matrix_world = Matrix.Identity(4); rt.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); rt.scale = (k,) * 3; upd(); L = [bb(o) for o in rt.children_recursive if o.type == "MESH"]; a = [min(l[0][i] for l in L) for i in range(3)]; b = [max(l[1][i] for l in L) for i in range(3)]; rt.location = Vector((x - (a[0] + b[0]) / 2, y - (a[1] + b[1]) / 2, z - a[2])) * F; upd()
def again(rt, x, y, z, yaw=0, k=1., tilt=(0, 0)):
    n = O.new(rt.name, None); C.objects.link(n); rt_w = rt.matrix_world.copy()
    for o in rt.children_recursive: c = o.copy(); C.objects.link(c); c.parent = n; c.matrix_parent_inverse = Matrix.Identity(4); c.matrix_basis = rt_w.inverted() @ o.matrix_world
    place(n, x, y, z, yaw, k, tilt); return n

# ---------------- instruments ----------------
upd(); so = O["wh_sounder"]; z0 = bb(O["wh_snd_foot"])[0][2]; so.scale = (.80, .76, .76); upd(); shift(so, .10, -.04, z0 - bb(O["wh_snd_foot"])[0][2]); upd()
for n in ("wh_snd_case", "wh_snd_foot", "wh_snd_yoke", "wh_snd_yoke.001"): use(O[n], CASE)
use(O["wh_snd_bezel"], CASE); [use(o, CASE2 if k % 5 else mat("orange_key", (.42, .12, .03))) for k, o in enumerate(o for o in O if o.name.startswith("wh_snd_key"))]; [use(o, BLACK) for o in O if o.name.startswith("wh_snd_knob")]
M = O["wh_snd_bezel"]; a, b = bb(M); sa, sb = bb(O["wh_snd_screen"]); yc = (a[1] + b[1]) / 2
box("sounder_lip", (b[0] + .02, yc, a[2] + .075), (.17, b[1] - a[1] + .03, .15), CASE, 5, -6, .035)
for y0, y1, z1, z2 in ((sa[1] - .03, sb[1] + .03, sa[2] - .03, sa[2]), (sa[1] - .03, sb[1] + .03, sb[2], sb[2] + .03)): box("sounder_mask", (sb[0] - .035, (y0 + y1) / 2, (z1 + z2) / 2), (.05, y1 - y0, z2 - z1), CASE2, 5, 0, .006)
l = O["NL_sounder_screen"]; l.data.size *= .74; l.data.size_y *= .74; l.data.energy *= .75; l.location = P(sb[0] + .06, (sa[1] + sb[1]) / 2, (sa[2] + sb[2]) / 2)
use(O["wh_gauge"], CASE2); use(O["wh_gauge_ring"], CHROME); use(O["wh_column"], ALU); pale = mat("needle_pale", (.50, .47, .36)); use(O["wh_needle"], pale); hide("wh_tick*")
c = Vector(P(17.3, 0, 13.47)); T = Matrix.Translation(c + Vector((-.02, 0, -.03 * F))) @ Matrix.Rotation(math.radians(-16), 4, "Y") @ Matrix.Scale(.86, 4) @ Matrix.Translation(-c)
for n in ("wh_gauge", "wh_gauge_face", "wh_gauge_ring", "wh_needle"): O[n].matrix_world = T @ O[n].matrix_world
for zz, rr in ((12.60, .312), (12.98, .306)): lathe("column_strap", [(-.03, rr - .03), (-.03, rr), (.03, rr), (.03, rr - .03)], (17.2, 0, zz), (0, 0, 1), BOLT, 32)
use(O["wh_throttle"], CHROME); [use(o, BLACK) for o in O if o.name.startswith("wh_throttle_ball")]; [use(o, CHROME) for o in O if o.name.startswith(("wh_throttle_arm", "wh_throttle_hub"))]; lathe("throttle_drum", [(-.10, .0), (-.10, .20), (-.07, .23), (.05, .23), (.08, .20), (.08, .15), (.13, .13), (.13, 0)], (17.30, .98, 12.86), (0, -1, 0), CHROME, 36)
for o in O:
    if o.name.startswith("wh_rad_case"): use(o, CASE if o.name[-1] in "14e" else CASE2)
GL = mat("crt_glass", (.010, .017, .014), (.022, .032, .025), (.04, .16), 0, 0, 3, emit=((.30, .55, .40), .028), dirt=0); px, py, pz = 17.640, 2.622, 13.115
def crt(u, v): a, b_ = u - .5, v - .5; return (px - .06 * (a * a + b_ * b_) + .145 * a * .63, py + a * .63, pz + b_ * .54)
sheet("crt_glass", crt, 16, 12, GL, .002); l = O["NL_plotter_screen"]; l.data.color = (.55, 1., .68); shift(l, .02)
b = bsdf("tripo_material_59a6e2a1-086d-4d80-bef4-5d7a1eef0fcc.001"); nt = b.id_data; [nt.links.remove(l) for l in list(b.inputs["Emission Strength"].links)]; b.inputs["Emission Strength"].default_value = 0      # the bright color map is off: this is an old CRT now
hide("glow_prop_chart_plotter_*", "s_foamcup", "s_foamcup.001", "binoculars*", "wh_red_box", "wh_drop_1", "wh_drop_3", "wh_loop_2")
hide(*["r_cable.%03d" % k for k in (11, 13, 14, 16, 18)])
tube("crt_cord", helix((17.86, 2.20, 13.44), (17.84, 2.12, 12.72), .040, 15), .011, mat("cord_pale", (.42, .40, .33)), 6); box("crt_handle", (17.15, 2.72, 13.60), (.30, .92, .07), CASE, -8, 0, .025); [box("crt_handle_foot", (17.15, y, 13.55), (.26, .10, .10), CASE, -8, 0, .02) for y in (2.32, 3.12)]
r1 = O["wh_radio.001"]; a, b = bb(O["wh_rad_case.001"]); dv = (18.30 - (a[0] + b[0]) / 2, -4.25 - (a[1] + b[1]) / 2, 14.50 - b[2])
for l in O:
    if l.type == "LIGHT" and l.name.startswith("NL_radio"):
        q = ft(l.matrix_world.translation)
        if a[0] - .1 < q[0] < b[0] + .3 and a[1] < q[1] < b[1] and 12.4 < q[2] < 13: shift(l, *dv)
shift(r1, *dv); upd()                                      # this radio now hangs under the port shelf, like in his frame
for y in (-4.62, -3.88): box("radio_hanger", (18.35, y, 14.36), (.10, .02, .40), BOLT)

# ---------------- window frames: wide old alloy flanges, bolted, mould along the glass ----------------
MID = Vector((19.2, 0, 14.0)); SMALL, LINERS = {}, []
LIN = mat("lining_paint", (.52, .475, .355), (.36, .315, .215), (.42, .78), 0, .45, 5, (.20, .12, .06), .10); WEEP0 = mat("rust_weep_window", (.25, .15, .075), (.36, .26, .15), (.7, .9), 0, .4, 40, dirt=0); RUST = mat("rust_bloom", (.115, .040, .013), (.060, .022, .009), (.8, .97), 0, .7, 40, dirt=0)
for k in range(7):
    o = O["wh_slim_in_%d" % k]; vs = [Vector(ft(o.matrix_world @ v.co)) for v in o.data.vertices]; L = [vs[i * 120:(i + 1) * 120] for i in range(7)]; c = sum(vs, Vector()) / len(vs); n = Vector()
    for i in range(120): n += (L[0][i] - c).cross(L[0][(i + 1) % 120] - c)
    n.normalize(); n = n if n.dot(MID - c) > 0 else -n
    if k < 3:                                              # the big old panes were blanked down from inside with a painted panel: small windows in a thick wall
        big = [max((l[i] for l in L), key=lambda q: (q - c).length) for i in range(120)]; hz = [max((l[i] - big[i]).dot(n) for l in L) for i in range(120)]; s_ = Vector((0, 0, 1)).cross(n).normalized(); u_ = n.cross(s_); c2 = c + u_ * .17
        sm = [c2 + s_ * ((q - c).dot(s_) * (.80, .78, .78)[k]) + u_ * ((q - c).dot(u_) * .69) for q in big]; hide("wh_slim_in_%d" % k, "wh_slim_gasket_%d" % k); V = []; H_ = .045
        for i in range(120):
            o_ = (big[i] - c).normalized(); a_, b_ = big[i] + o_ * .10, sm[i]
            V += [tuple(a_ + n * -.03), tuple(a_ + n * H_)] + [tuple(a_.lerp(b_, t) + n * (H_ + .010 * mn.noise(a_.lerp(b_, t) * 2.3))) for t in (.2, .4, .6, .8, 1.)] + [tuple(b_ + n * -.10)]
            if i % 10 == 3: lathe("panel_screw", [(0, .022), (.007, .020), (.012, .011), (.012, 0)], a_ - o_ * .05 + n * (H_ + .002), n, BOLT, 7)
        LINERS.append(obj("window_panel_%d" % k, V, [(i * 8 + j, i * 8 + j + 1, ((i + 1) % 120) * 8 + j + 1, ((i + 1) % 120) * 8 + j) for i in range(120) for j in range(7)], LIN)); L = [[q + n * H_ for q in sm]] * 7; c = c2; SMALL[k] = sm
        for _ in range(7):                                 # rust weeping from the frame
            q = c2 + s_ * rn.uniform(-.8, .8) * (sm[0] - c2).length * .8; q = min(sm, key=lambda t: abs((t - q).dot(s_)) + (0 if (t - c2).dot(u_) < 0 else 9)) - u_ * .125 + n * (H_ + .012); w_, l_ = rn.uniform(.006, .022), rn.uniform(.16, .60)
            sheet("rust_run", lambda i, j: q + s_ * ((i - .5) * w_ * (.25 + .75 * j) + .008 * mn.noise(Vector((j * 5, w_ * 99, 1)))) - u_ * (1 - j) * l_, 3, 10, WEEP0, .0008)
    V, G, SC = [], [], [(-.075, -.01), (-.075, .040), (-.060, .052), (.090, .055), (.112, .046), (.118, -.01)]
    for i in range(120):
        p = max((l[i] for l in L), key=lambda q: (q - c).length); hgt = max((l[i] - p).dot(n) for l in L); t = max((l[(i + 2) % 120] for l in L), key=lambda q: (q - c).length) - max((l[i - 2] for l in L), key=lambda q: (q - c).length); s = n.cross(t).normalized(); s = s if s.dot(c - p) > 0 else -s
        for a_, h in SC: w = mn.noise(p * 3.1 + Vector((k, a_ * 5, 0))) * .010; V.append(tuple(p + s * (a_ + w) + n * (hgt + h + w * .5)))
        e = .118 + .010 + .030 * max(0, mn.noise(p * 6)) + .020 * abs(mn.noise(p * 19)) + (.03 if s.z > .6 else 0); G += [tuple(p + s * .110 + n * (hgt + .010)), tuple(p + s * e + n * (hgt - .012))]
        if i % 9 == 4: q = p + s * .012 + n * (hgt + .052); lathe("frame_bolt", [(0, .024), (.008, .024), (.015, .017), (.017, .001)], q, n + Vector((rn.uniform(-.1, .1),) * 3), BOLT, 8)
    m_ = len(SC); obj("window_frame_%d" % k, V, [(i * m_ + j, i * m_ + j + 1, ((i + 1) % 120) * m_ + j + 1, ((i + 1) % 120) * m_ + j) for i in range(120) for j in range(m_ - 1)], FRAME, True); obj("window_mould_%d" % k, G, [(i * 2, i * 2 + 1, ((i + 1) % 120) * 2 + 1, ((i + 1) % 120) * 2) for i in range(120)], MOULD)

def bvh(names):
    V, Fc = [], []
    for n in names: o = O[n]; b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; Fc += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, Fc)
BV = bvh(["wh_house_in"] + [o.name for o in LINERS])
def wall(y, z, x0=18.6, d=(-1, 0, 0)): h = BV.ray_cast(P(x0, y, z), Vector(d)); return (Vector(ft(h[0])), h[1] if h[1].dot(Vector(d)) < 0 else -h[1]) if h[0] else None
def pin(name, y, zt, w, h, m, seed, curl=.05, roll=0):
    """a paper on the front wall that follows the wall and lifts at the bottom"""
    r_ = math.radians(roll); q = wall(y, zt - h / 2)
    if not q or q[0].x < 15.2: print("pin missed", name); return
    n = q[1].normalized(); s_ = Vector((0, 0, 1)).cross(n).normalized(); u_ = n.cross(s_); a, b = s_ * math.cos(r_) + u_ * math.sin(r_), u_ * math.cos(r_) - s_ * math.sin(r_); sheet(name, lambda i, j: q[0] + a * (i - .5) * w + b * (j - .5) * h + n * (.055 + curl * (1 - j) ** 3 + .012 * mn.noise(Vector((i * 4, j * 5, seed)))), 10, 18, m)
    for i, j in ((.08, .97), (.92, .97)): lathe("tack", [(0, .010), (.012, .022), (.024, .020), (.028, 0)], q[0] + a * (i - .5) * w + b * (j - .5) * h + n * .06, n, BOLT, 9)
hide("wh_pinned_0", "wh_pinned_1", "wh_pinned_2", "wh_pinned_3", "wh_pinned_4")
pin("cruising_chart", -1.52, 14.78, .74, 1.02, D.materials["wh_poster"], 1., .06, -1); pin("tide_strip", 1.62, 15.0, .56, 1.62, D.materials["wh_tide_strip"], 4., .03, 1)
pin("chart_under_window", 1.0, 13.42, 1.35, .72, D.materials["wh_chart_b"], 7., .05, -2); pin("list_under_window", 2.35, 13.36, .42, .55, D.materials["wh_page_0"], 3., .10, 4); pin("list_port", -3.2, 13.36, .40, .52, D.materials["wh_page_2"], 5., .08, -5)
for k, (y, zz, w, h, m) in enumerate(((.62, 13.30, .30, .13, "wh_page_1"), (.98, 13.38, .26, .12, "wh_chart_a"), (1.32, 13.33, .22, .15, "wh_chart_c"), (-.05, 14.92, .52, .10, "wh_poster"), (-2.4, 13.28, .34, .10, "wh_page_3"))): pin("sticker", y, zz, w, h, D.materials[m], k * 3., .01, rn.uniform(-4, 4))

# ---------------- the dash edge, chewed by twenty years of hands and gear ----------------
hide("wh_dash_nose"); V = []; NY = 460; SEC = [(17.56, 12.485), (17.70, 12.490), (17.745, 12.470), (17.752, 12.40), (17.745, 12.30), (17.71, 12.255), (17.56, 12.25)]
for i in range(NY + 1):
    y = -5.75 + 11.5 * i / NY; ch = max(0, mn.noise(Vector((y * 1.9, 4, 0))) - .22) * .26 + max(0, mn.noise(Vector((y * 7, 9, 0))) - .30) * .10
    for j, (x, zz) in enumerate(SEC): e = (1., 1., .8, .3)[j - 1] if 1 <= j <= 4 else 0; V.append((x - ch * e * (1 if j > 1 else .6) + mn.noise(Vector((y * 14, j, 1))) * .004, y, zz - (ch * .55 if j in (1, 2) else 0) + mn.noise(Vector((y * 11, j, 5))) * .004))
obj("dash_edge", V, [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(NY) for j in range(6)], TANW)

# ---------------- the chair back: tape put on by hand, crumpled, over the top edge ----------------
hide("seat_tape*"); SB = bvh(["seat_back"]); TB, TT = mat("chair_tape_blue", (.028, .068, .125), (.085, .125, .155), (.12, .45), 0, .9, 13, dirt=.5), mat("chair_tape_tan", (.215, .140, .055), (.12, .075, .030), (.25, .55), 0, .8, 26, dirt=.4)
def strap(y, w, a0, a1, m, sd, skew=0):
    def f(i, j):
        th = math.radians(a0 + (a1 - a0) * j + 5 * mn.noise(Vector((i * 3, sd, j * 2)))); d = Vector((math.sin(th), 0, math.cos(th))); yy = y + (i - .5) * w + skew * (j - .5) + .012 * mn.noise(Vector((j * 6, sd, 2))); h = SB.ray_cast(P(*(Vector((19.72, yy, 12.42)) + d * 1.4)), -d); q = Vector(ft(h[0])) if h[0] else Vector((19.72, yy, 12.42)) + d * .25
        return q + d * (.010 + .016 * abs(mn.noise(Vector((i * 6, j * 9, sd)))) + .010 * abs(mn.noise(Vector((i * 17, j * 20, sd)))))
    return sheet("chair_tape", f, 20, 40, m, .003)
strap(-.42, .30, -62, 98, TB, 1., .05); strap(-.30, .17, -30, 112, TB, 6., -.07); strap(-.02, .34, -20, 72, TT, 3., .03); strap(.55, .16, -40, 58, mat("chair_tape_grey", (.17, .17, .16), (.10, .10, .09), (.25, .55), .2, .7, 26), 12., -.05)

# ---------------- port side: the big chart, with everything on it ----------------
def drape(cx, cy, w, d, yaw, z, seed, curl=0.):
    ca, sa_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def f(u, v):
        a, b_ = (u - .5) * w, (.5 - v) * d; x, y = cx + b_ * ca - a * sa_, cy + a * ca + b_ * sa_; q = Vector((x * 1.3 + seed, y * 1.3, 0)); h = z + .035 * mn.noise(q) + .012 * mn.noise(q * 4) + .018 * max(0, 1 - abs((u * 4) % 1 - .5) * 14) + .016 * max(0, 1 - abs((v * 2) % 1 - .5) * 10) + curl * max(0, v - .72) ** 2 * max(0, u - .55) * 40
        if x > 17.72: e = x - 17.72; return (17.765 + .10 * e + .03 * mn.noise(Vector((y * 2.4, e, seed))), y, h - e * 1.0)
        return (x, y, h)
    return f
for o in list(O):                                          # what lay on the old papers now lies on the chart
    if o.name.startswith(("s_", "wh_divider", "wh_pencil", "wh_cord_coil")) and o.type == "MESH" and not o.hide_render and o.parent is None:
        a, b = bb(o)
        if -4.55 < a[1] and b[1] < -2.05 and a[0] > 16.45 and 12.44 < a[2] < 12.60 and b[2] - a[2] < .25: (shift(o, 0, 0, .125) if o.name.startswith(("wh_", "s_pen", "s_coin", "s_sinker", "s_lighter", "s_matches", "s_hook")) or rn.random() < .35 else hide(o.name))
hide("wh_chart_main", "wh_dash_paper_0", "s_crumple"); sheet("chart_under", drape(17.12, -3.02, 2.0, 1.45, -9, 12.545, 7.), 40, 30, D.materials["wh_chart_c"]); sheet("big_chart", drape(17.18, -3.32, 2.55, 1.62, 6, 12.585, 2., .35), 64, 44, D.materials["wh_chart_a"]); sheet("red_folder", drape(17.35, -2.42, .95, 1.05, 14, 12.53, 5.), 14, 14, mat("folder_red", (.34, .085, .040), (.22, .06, .035), (.6, .9))); sheet("blue_folder", drape(17.30, -1.55, .95, .92, -12, 12.56, 9.), 14, 14, mat("folder_blue", (.055, .085, .130), (.035, .055, .085), (.55, .85)))
BR = mat("old_brass", (.40, .27, .10), (.20, .13, .055), (.22, .5), 1., .15, 30)
def dividers(x, y, z, yaw, sp, L=.62):
    c_ = Vector((x, y, z + .03)); [lathe("dividers", [(0, .017), (L * .55, .013), (L * .62, .009), (L * .97, .006), (L, .0006)], c_, (math.cos(math.radians(yaw + s * sp)), math.sin(math.radians(yaw + s * sp)), -.03), BR, 8) for s in (-1, 1)]; lathe("dividers_hinge", [(-.03, .0), (-.03, .034), (.03, .034), (.03, 0)], c_, (0, 0, 1), BR, 16)
dividers(16.95, -3.75, 12.63, 62, 7); dividers(17.42, -2.75, 12.62, 130, 11, .5); dividers(16.98, -2.62, 12.62, -20, 5, .45)
PLX = mat("ruler_wood", (.42, .29, .14), (.30, .19, .09), (.35, .6), 0, .2, 30); [box("parallel_ruler", (17.28 + dx, -4.02 + dx * .4, 12.655), (.14, 1.05, .022), PLX, 24, 0, .004) for dx in (0, .19)]; [box("ruler_arm", (17.375, y, 12.672), (.26, .035, .010), BR, 40, 0, .002) for y in (-4.28, -3.72)]
shift(O["wh_scan_oil_tin"], -.05, -.62, 0) if O.get("wh_scan_oil_tin") else None; upd()

# ---------------- port corner: tins, a jacket, a reel, the hailer ----------------
RED, WHT, ORG, YEL, LBL = mat("tin_red", (.30, .030, .022), (.19, .03, .02), (.3, .6), 0, .2, 20, (.42, .36, .28), .40), mat("tin_white", (.52, .49, .41), (.40, .36, .28), (.35, .65), 0, .2, 20, (.20, .10, .05), .34), mat("tin_orange", (.34, .110, .030), (.22, .065, .025), (.35, .7), 0, .3, 16, (.14, .06, .03), .42), mat("carton_yellow", (.46, .31, .055), (.35, .22, .05), (.5, .8), 0, .3, 16, (.50, .44, .32), .36), mat("label_blue", (.05, .09, .15), None, (.5, .8))
lathe("paint_tin", [(0, 0), (0, .235), (.02, .245), (.05, .235), (.17, .235), (.172, .236), (.33, .236), (.332, .235), (.47, .235), (.49, .245), (.51, .240), (.51, .215), (.485, .21), (.485, 0)], (17.10, -4.98, 12.49), (.03, 0, 1), [RED, WHT], 36, [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0]); lathe("orange_jar", [(0, 0), (0, .19), (.03, .20), (.50, .20), (.53, .19), (.53, .205), (.62, .205), (.63, .19), (.63, 0)], (17.52, -5.02, 12.49), (0, 0, 1), [ORG], 32); box("yellow_carton", (17.52, -4.60, 12.76), (.22, .36, .54), YEL, 17); box("yellow_label", (17.632, -4.63, 12.80), (.006, .20, .16), LBL, 17, 0, .001); lathe("yellow_spout", [(0, .07), (.09, .07), (.10, .06), (.10, 0)], (17.52, -4.50, 13.03), (0, 0, 1), RED, 18)
lathe("small_bottle", [(0, 0), (0, .10), (.02, .11), (.26, .11), (.32, .05), (.34, .05), (.34, .062), (.42, .062), (.43, .05), (.43, 0)], (17.64, -4.25, 12.63), (0, 0, 1), [mat("pink_bottle", (.42, .16, .14), (.30, .12, .10), (.3, .5)), WHT], 24, [0, 0, 0, 0, 0, 1, 1, 1, 1])
OIL = mat("black_oilskin", (.012, .014, .016), (.026, .028, .029), (.28, .62), 0, .5, 30, dirt=0); WOOL = mat("navy_wool", (.022, .030, .046), (.012, .016, .026), (.8, .97), 0, .9, 60, dirt=0); LINEN = mat("rag_linen", (.46, .42, .33), (.30, .25, .17), (.8, .97), 0, .7, 26, dirt=.2)
DASH = ((16.7, 0, 12.35), (2.2, 12, .26)); cloth("jacket", (16.62, -4.02, 13.45), (1.55, 1.25), OIL, [DASH, ((16.45, -4.15, 12.75), (.55, .75, .5)), ((16.62, -3.55, 12.62), (.4, .5, .26)), ((15.6, -3.9, 13.0), (.9, 3, 2.))], 20, seed=1, fold=.10)
cloth("shelf_cloth", (18.52, -4.05, 15.14), (.95, 1.35), LINEN, [((18.44, -4.08, 14.82), (.90, 1.24, .42)), ((18.44, -4.4, 14.40), (1.1, 2.2, .3))], 8, n=36, seed=4, fold=.05)
ROD = mat("rod_dark", (.030, .036, .032), (.06, .055, .04), (.25, .5)); CORK = mat("cork", (.30, .19, .10), (.16, .095, .05), (.7, .9), 0, .7, 50); RG = mat("reel_green", (.045, .060, .052), (.10, .10, .085), (.25, .5), .5, .2, 20, (.42, .40, .34), .42)
rx, ry = 17.66, -4.36; tube("rod", spline([(rx, ry, 12.5), (rx - .02, ry - .02, 13.6), (rx + .02, ry - .05, 14.6), (rx + .10, ry - .10, 15.12)], 10), .026, ROD, 9); lathe("rod_grip", [(0, .030), (.02, .052), (.55, .046), (.57, .030)], (rx, ry - .004, 12.72), (-.01, -.01, 1), CORK, 14); lathe("rod_grip", [(0, .030), (.02, .050), (.75, .044), (.77, .028)], (rx - .015, ry - .015, 13.72), (.01, -.02, 1), ROD, 14); tube("rod2", [(rx + .06, ry - .22, 12.5), (rx + .03, ry - .25, 13.8), (rx + .12, ry - .22, 15.12)], .021, ROD, 8)
rc = (rx + .17, ry + .10, 13.62); lathe("reel", [(-.11, 0), (-.11, .12), (-.10, .215), (-.075, .225), (-.06, .205), (-.06, .15), (.05, .15), (.05, .205), (.07, .225), (.09, .215), (.10, .10), (.13, .09), (.13, 0)], rc, (1, .25, .05), RG, 40); lathe("reel_line", [(-.06, .175), (.05, .175)], rc, (1, .25, .05), mat("line_pale", (.38, .40, .33), None, (.4, .7), 0, .9, 80), 40); [lathe("reel_hole", [(0, .022), (.004, .0)], Vector(rc) + Vector((.088, .02, 0)) + Vector((0, math.cos(TAU * k / 9) * .16, math.sin(TAU * k / 9) * .16)), (1, .25, .05), BLACK, 8) for k in range(9)]; tube("reel_crank", [Vector(rc) + Vector((.14, .03, 0)), Vector(rc) + Vector((.16, .09, .15)), Vector(rc) + Vector((.16, .11, .19))], .014, CHROME, 7); lathe("reel_knob", [(0, .012), (.01, .032), (.09, .036), (.10, .02), (.10, 0)], Vector(rc) + Vector((.16, .11, .19)), (1, .2, 0), BLACK, 14); box("reel_foot", (rx + .05, ry + .02, 13.62), (.10, .07, .42), CHROME, 0, 0, .012)
hx = (18.95, -5.30, 14.12); lathe("hailer", [(-.34, 0), (-.34, .085), (-.10, .095), (-.02, .11), (.10, .16), (.20, .235), (.26, .305), (.28, .315), (.28, .295), (.19, .215), (.05, .10), (.05, 0)], hx, (.55, .80, -.20), [WHT, RED], 40, [1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0]); tube("hailer_cord", spline([(18.85, -5.52, 14.05), (18.9, -5.50, 13.8), (18.93, -5.45, 13.6)], 4) + helix((18.93, -5.45, 13.6), (18.88, -5.42, 12.95), .045, 14), .013, mat("cord_white", (.55, .52, .43)), 6)
lathe("glass_float", [(.22 * math.cos(t * math.pi / 14), max(.0005, .22 * math.sin(t * math.pi / 14))) for t in range(15)], (18.42, -3.42, 14.05), (0, 0, 1), (lambda m: (setattr(next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Transmission Weight"], "default_value", .92), m)[1])(mat("float_glass", (.62, .40, .10), (.50, .30, .08), (.05, .16), 0, 0, 5, dirt=0)), 28); tube("float_cord", [(18.42, -3.42, 14.26), (18.43, -3.43, 14.54)], .010, mat("cord_tar", (.10, .075, .045)))

# ---------------- starboard: binoculars, papers, a jacket on the side table ----------------
bn = scan("vintage_binocular", None, 17.44, 1.98, 12.50, 96, 1.22, (0, 0)); [lathe("film_can", [(0, 0), (0, .062), (.06, .062), (.062, .068), (.085, .068), (.085, .055), (.075, .05), (.075, 0)], (17.62, y, 12.495), (0, 0, 1), CASE2, 18) for y in (1.50, 1.64)]
tube("binocular_strap", spline([(17.35, 2.20, 12.62), (17.5, 2.42, 12.52), (17.66, 2.62, 12.51), (17.755, 2.80, 12.47), (17.78, 2.86, 12.20), (17.80, 3.02, 11.96), (17.78, 3.16, 12.22), (17.74, 3.20, 12.50), (17.4, 3.26, 12.52)], 7), .017, OIL, 6)
def hang(name, x, y, z, w, h, m, face, seed, curl=.10):
    n = Vector(face).normalized(); s = Vector((0, 0, 1)).cross(n).normalized(); return sheet(name, lambda u, v: Vector((x, y, z)) + s * (u - .5) * w + Vector((0, 0, -(1 - v) * h)) + n * (.012 + curl * (1 - v) ** 2 * (1 + mn.noise(Vector((u * 2, seed, v * 3)))) + .012 * mn.noise(Vector((u * 5, v * 6, seed)))), 12, 24, m)
hang("form_long", 17.78, 4.44, 14.92, .40, 1.42, D.materials["wh_page_3"], (1, -.75, 0), 3., .13); hang("form_short", 17.83, 4.52, 14.70, .36, .80, D.materials["wh_page_0"], (1, -.75, 0), 8., .16);
sheet("paper_slid", lambda u, v: (17.62 + .55 * v * .4 + .10 * mn.noise(Vector((u * 3, v * 3, 1))), 3.42 + u * .62 + .10 * v, 13.25 - .78 * (1 - v) + .05 * mn.noise(Vector((u * 4, v * 2, 6)))), 12, 14, D.materials["wh_page_1"])
SIDE = ((19.0, 5.0, 11.75), (2.2, 1.7, .22)); cloth("side_jacket", (19.45, 4.62, 12.6), (1.25, 1.15), WOOL, [SIDE, ((19.45, 4.65, 12.0), (.5, .5, .35)), ((18.6, 4.6, 12.0), (.4, .4, .4))], 30, seed=9, fold=.12, n=40); box("blue_carton", (18.18, 5.10, 12.05), (.16, .82, .40), mat("carton_blue", (.05, .12, .24), (.04, .08, .16), (.5, .8), 0, .3, 12, (.46, .43, .35), .36), -6, -8, .01); box("carton_label", (18.272, 5.22, 12.06), (.004, .34, .14), WHT, -6, -8, .001)
scan("long_life_food", ("beans", "sardines"), 18.42, 4.95, 11.87, 40); scan("stationery_supplies", ("pencil_old", "pencil_used", "pen_red", "eraser", "pen_blue"), 17.25, -1.95, 12.60, 100); scan("tongue_groove_pliers", None, 17.40, -3.05, 12.62, 63); scan("screwdrivers_02", None, 17.18, .62, 12.50, 80); scan("magnifying_glass_01", None, 17.10, -4.10, 12.66, 0, .8, (0, 88)); t = scan("medical_tape", None, 17.50, -.62, 12.52, 20, 1.2); again(t, 17.55, 3.10, 12.50, 70, 1.2, (90, 0)); scan("leather_cleaner_can", None, 16.92, 1.95, 12.49, 200, .9); scan("retro_multimeter", None, 17.15, 4.75, 12.49, 118, .8, (-14, 0)); scan("cleaner_tin_01", None, 18.60, 5.32, 11.87, 0)
scan("pastic_torch_6v", None, 16.45, -5.00, 12.60, 60, .8)

# ---------------- wires, tape, labels, holes, crumbs ----------------
WC = [mat("wire_" + n, c, None, (.35, .6), 0, 0, 20, dirt=0) for n, c in (("red", (.17, .030, .020)), ("orange", (.27, .095, .025)), ("green", (.035, .085, .045)), ("yellow", (.24, .18, .06)), ("black", (.015, .015, .014)), ("buff", (.36, .32, .22)))]
for k in range(16):
    y0, y1, x = rn.uniform(.20, .50), rn.uniform(.85, 1.9), rn.uniform(16.55, 17.35); tube("wire", spline([(x - .2, y0 - .15, 12.62 + rn.uniform(0, .14)), (x + rn.uniform(-.1, .15), (y0 * 2 + y1) / 3 + rn.uniform(-.1, .1), 12.52 + rn.uniform(0, .10)), (x + rn.uniform(-.15, .15), (y0 + y1 * 2) / 3, 12.51 + rn.uniform(0, .06)), (x + rn.uniform(-.3, .1), y1, 12.52 + rn.uniform(0, .2))], 8), rn.choice((.008, .010, .013)), WC[k % 6], 5)
for k in range(9):                                         # the loom under the ceiling sags and has been added to
    a, b, s = rn.uniform(-3.8, -.6), rn.uniform(1.2, 4.4), rn.uniform(.06, .22); X = lambda y: 17.22 + .040 * y * y + rn.uniform(-.02, .02); ys = [a + (b - a) * i / 6 for i in range(7)]; tube("loom_wire" if k % 3 else "loom_wire_red", spline([(X(y), y, 15.03 - s * math.sin(math.pi * i / 6) * (1 + .4 * math.sin(i * 2.1 + k)) + rn.uniform(-.02, .02)) for i, y in enumerate(ys)], 7), rn.choice((.010, .014, .018)), WC[(4, 5, 4, 0, 4, 5, 4, 2, 4)[k]], 6)
tube("coax_coil", [(17.18 + .05 * math.sin(i * .9), 2.42 + .22 * math.cos(TAU * i / 22) * (1 + .1 * math.sin(i * .31)), 14.80 + .19 * math.sin(TAU * i / 22) + .0006 * i) for i in range(70)], .013, WC[4], 6); tube("aerial_lead", spline([(17.30, 2.44, 14.72), (17.55, 2.80, 14.1), (17.72, 3.12, 13.62), (17.76, 3.2, 13.52)], 6), .013, WC[4], 6); box("orange_plug", (17.77, 3.22, 13.47), (.10, .16, .09), WC[1], 20, 30, .015)
TAN, BLU, GAF = mat("tape_tan", (.40, .30, .16), (.28, .19, .09), (.5, .8), 0, .4, 30), mat("tape_blue", (.10, .19, .32), (.14, .23, .33), (.45, .75), 0, .4, 30), mat("tape_silver", (.24, .24, .22), (.15, .15, .13), (.35, .65), .2, .4, 30)
def tape(p, n, w, h, m, roll=0, name="tape"):
    n = Vector(n).normalized(); s = Vector((0, 0, 1)).cross(n).normalized(); u = n.cross(s); r = math.radians(roll); a, b = s * math.cos(r) + u * math.sin(r), u * math.cos(r) - s * math.sin(r); sd = rn.random() * 50
    return sheet(name, lambda i, j: Vector(p) + a * (i - .5) * w * (1 + .05 * mn.noise(Vector((j * 9, sd, 0)))) + b * (j - .5) * h + n * (.008 + .008 * mn.noise(Vector((i * 4, j * 4, sd))) + (.03 * max(0, i - .8) if sd > 25 else 0)), 8, 4, m, .003)
DY = mat("dymo_black", (.012, .012, .013), None, (.25, .45), 0, .1, 40); DR = mat("dymo_red", (.20, .015, .012), None, (.25, .45), 0, .1, 40); TXT = mat("dymo_text", (.62, .60, .52), None, (.6, .9), 0, 0, 40, dirt=0)
def dymo(p, n, t, m, roll=0):
    w = len(t) * .046 + .05; tape(p, n, w, .072, m, roll, "dymo"); c = D.curves.new("dymo", "FONT"); c.body = t; c.size = .064 * F; c.align_x = c.align_y = "CENTER"; c.resolution_u = 2; o = O.new("tmp", c); C.objects.link(o); n = Vector(n).normalized(); s = Vector((0, 0, 1)).cross(n).normalized(); u = n.cross(s); r = math.radians(roll); a, b = s * math.cos(r) + u * math.sin(r), u * math.cos(r) - s * math.sin(r); q = Vector(p) + n * .020
    o.matrix_world = Matrix(((a.x, b.x, n.x, P(*q).x), (a.y, b.y, n.y, P(*q).y), (a.z, b.z, n.z, P(*q).z), (0, 0, 0, 1))); upd(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e = O.new("v22_dymo_text", me); e.matrix_world = o.matrix_world.copy(); C.objects.link(e); me.materials.clear(); me.materials.append(TXT); O.remove(o)
for y, zz, t, m, r in ((-3.55, 13.02, "WIPER P", DY, 2), (-2.35, 13.00, "BILGE 2", DR, -3), (.35, 13.03, "HORN", DY, 1), (.92, 13.00, "ANCHOR LT", DY, -2), (3.45, 13.02, "WIPER S", DY, 3), (-4.05, 13.0, "CB CH 16", DR, 1), (2.30, 13.0, "RUN LTS", DY, 0)):
    h = wall(y, zz)
    if h: dymo(h[0], h[1], t, m, r)
HOLE = mat("screw_hole", (.012, .009, .006), None, (.8, .95), 0, 0, 30, dirt=0); PAT = mat("filler_patch", (.36, .33, .26), (.28, .25, .18), (.6, .85), 0, .5, 40); PTS = []; WEEP = mat("rust_weep", (.27, .165, .085), (.34, .235, .135), (.7, .9), 0, .4, 40, dirt=0)
for k in range(150):                                       # walls: old holes, screws, rust, filler, corners of paper left under a tack
    y, zz = rn.uniform(-5.0, 5.0), rn.choice((rn.uniform(12.55, 13.12), rn.uniform(12.55, 13.12), rn.uniform(13.2, 14.95))); h = wall(y, zz)
    if not h or not 15.6 < h[0].x < 18.5 or any(abs(h[0].x - ft(O["wh_glass_%d" % j].matrix_world @ O["wh_glass_%d" % j].data.vertices[0].co)[0]) > 9 for j in range(1)): continue
    p, n = h; t = k % 6
    if t in (0, 1): lathe("wall_screw", [(0, .020), (.007, .018), (.011, .010), (.011, 0)], p, n, BOLT, 7)
    elif t == 2: lathe("wall_hole", [(.003, .016), (.0035, 0)], p, n, HOLE, 7)
    elif t == 3: s = rn.uniform(.012, .03); sheet("rust_run", lambda i, j: p + n * .0045 + Vector((0, (i - .5) * s * (1 - .75 * (1 - j)) * (1 + .5 * mn.noise(Vector((j * 6, k, 0)))), (j - 1) * s * 9)), 3, 8, WEEP, .0008)
    elif t == 4: tape(p, n, rn.uniform(.08, .22), rn.uniform(.05, .10), rn.choice((TAN, TAN, GAF, D.materials["wh_white_label"])), rn.uniform(-40, 40))
    else: lathe("filler", [(.0, .05), (.006, .042), (.008, .02), (.008, 0)], p, n, PAT, 9)
a, b = bb(O["wh_snd_bezel"]); tape((b[0] + .012, a[1] + .10, b[2] - .06), (1, -.09, .1), .20, .10, TAN, 8); tape((17.53, -.10, 12.80), (1, -.2, 0), .34, .13, GAF, -4); tape((17.53, .06, 12.72), (1, .1, 0), .30, .10, TAN, 3)
for x, y, m, r in ((17.05, -4.38, TAN, 20), (16.75, -2.10, BLU, -30), (17.68, -2.25, TAN, 70), (17.66, -4.28, BLU, 15)): sheet("chart_tape", (lambda x, y, r: lambda i, j: (x + (i - .5) * .22 * math.cos(r) - (j - .5) * .09 * math.sin(r), y + (i - .5) * .22 * math.sin(r) + (j - .5) * .09 * math.cos(r), 12.645 + .012 * mn.noise(Vector((i * 3, j * 3, x)))))(x, y, math.radians(r)), 6, 3, m, .003)
V, Fc, MI = [], [], []; CR = [mat("crumb_" + n, c, None, (.7, .95), 0, 0, 60, dirt=0) for n, c in (("tan", (.30, .21, .11)), ("dark", (.04, .032, .024)), ("pale", (.50, .47, .39)), ("rust", (.16, .06, .025)))]
for k in range(900):                                       # crumbs, ash, shavings, flakes of paint, thickest at the back and in the corners
    y = rn.uniform(-5.4, 5.4); x = min(17.70, 17.72 - abs(rn.gauss(0, .55))); r = rn.choice((.006, .008, .012, .018)); a = rn.uniform(0, TAU); el = rn.choice((1, 1, 2.6)); zz = (12.615 if -4.45 < y < -2.1 else 12.487) + rn.uniform(0, .004); b = len(V)
    if rn.random() < .18: x, zz = rn.uniform(17.78, 18.1), 9.262
    q = [(x + r * el * math.cos(a), y + r * el * math.sin(a), zz), (x - r * math.sin(a), y + r * math.cos(a), zz), (x - r * el * math.cos(a), y - r * el * math.sin(a), zz), (x + r * math.sin(a), y - r * math.cos(a), zz), (x + r * .2, y, zz + r * .9)]; V += q; Fc += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]; MI += [k % 4] * 4
o = obj("crumbs", V, Fc, CR, False); o.data.polygons.foreach_set("material_index", MI)

# ---------------- hard sun through the side windows: window-shaped patches, one light each, day only ----------------
def patch(name, a, b, size, w, col=(1., .80, .52)):
    l = D.lights.new(name, "SPOT"); l.energy = w; l.color = col; l.spot_size = math.radians(size); l.spot_blend = .06; l.use_square = True; l.shadow_soft_size = .012; o = O.new(name, l); D.collections["DAY_ONLY"].objects.link(o); o.location = P(*a); o.rotation_euler = (P(*b) - P(*a)).to_track_quat("-Z", "Y").to_euler()
patch("cockpit_sun_wall", (20.4, -5.2, 14.75), (18.5, 5.6, 12.75), 11, 1700); patch("cockpit_sun_table", (21.2, -5.2, 14.9), (19.2, 4.9, 11.9), 9, 1500); patch("cockpit_sun_dash", (20.9, -5.0, 14.7), (16.6, 1.25, 13.0), 9, 1300); patch("cockpit_sun_chart", (20.6, 5.2, 14.7), (17.0, -3.4, 12.6), 8, 700); patch("cockpit_sun_pillar", (20.9, -5.0, 14.6), (17.7, 4.05, 14.25), 7, 1500)

# ---------------- his frame's camera, and the file ----------------
cd = D.cameras.new("cam_cockpit_front"); cam = O.new("cam_cockpit_front", cd); D.collections["CAMERAS"].objects.link(cam); cam.location = P(23.55, .12, 14.05); cam.rotation_euler = (P(17, .12, 13.22) - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = 21.5; cd.clip_start = .02
for k in O["cam_sh070"].keys():
    if k not in ("cycles",): cam[k] = O["cam_sh070"][k]
cam["shot"] = "his Midjourney helm frame"; cam["exposure"] = .85; cam["res"] = [1920, 804]; cam["sun"] = [.42, .74, -.50]; cam["gain"] = [1.01, 1.0, .965]; cd.dof.use_dof = True; cd.dof.focus_distance = 6.1 * F; cd.dof.aperture_fstop = 1.1
exec(compile(open(os.path.join(ROOT, "glass_lens_v22.py")).read(), "glass_lens_v22.py", "exec"))
bpy.context.preferences.filepaths.save_version = 0; D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); print("NEW", len(C.objects), "verts", sum(len(o.data.vertices) for o in C.objects if o.type == "MESH"))
f = os.path.join(ROOT, "_local", "v22_work.blend") if "nosave" in A else os.path.join(ROOT, "v22", "miss_alma_boat_v22.blend")
bpy.ops.wm.save_as_mainfile(filepath=f, compress="nosave" not in A); print("BLEND_MB %.2f" % (os.path.getsize(f) / 1e6)); print("DONE v22")
