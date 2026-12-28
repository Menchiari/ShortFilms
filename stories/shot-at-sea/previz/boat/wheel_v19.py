"""Miss Alma v19 (Leonard, 2026-12-28: "Maybe the ship wheel looks too fake. Find or make a decent realistic one").
The old wheel was one melted generated mesh. This one is built like a real one: eight turned teak spokes through a rim of eight jointed
pieces with plugs, a bronze hub plate with screws and a cap nut, a shaft into the column, a cord knot on the king spoke, one replaced handle.
Opens v18; the old wheel is hidden, not deleted. Run: blender -b v18/miss_alma_boat_v18.blend -P wheel_v19.py -- <boat_dir> [nosave]"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; D = bpy.data; O = D.objects; F = .3048; rn = random.Random(1977)
CTR, TIP = (18.12, 0., 12.80), .895                      # feet: the place and reach of the old wheel
for o in O["prop_steering_wheel"].children_recursive: o.hide_render = o.hide_viewport = True

# ---------------- materials ----------------
def nodes(name):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]
    def noise(v, sc, det=6, r=.6): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = r; K.new(v, n.inputs["Vector"]); return n.outputs["Fac"]
    def rng(v, a, c, lo=0., hi=1.): r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; K.new(v, r.inputs["Value"]); [setattr(r.inputs[k], "default_value", x) for k, x in (("From Min", a), ("From Max", c), ("To Min", lo), ("To Max", hi))]; return r.outputs[0]
    def mix(f, a, c, mode="MIX"):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = mode; K.new(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], "default_value", f)
        for i, v in ((6, a), (7, c)): setattr(q.inputs[i], "default_value", (*v, 1)) if isinstance(v, tuple) else K.new(v, q.inputs[i])
        return q.outputs[2]
    def ma(op, a, c=0.):
        q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = op != "SUBTRACT"
        for i, v in enumerate((a, c)): setattr(q.inputs[i], "default_value", v) if isinstance(v, float) else K.new(v, q.inputs[i])
        return q.outputs[0]
    def bump(h, st, dist, nrm=None): p = N.new("ShaderNodeBump"); p.inputs["Strength"].default_value = st; p.inputs["Distance"].default_value = dist; K.new(h, p.inputs["Height"]); K.new(nrm, p.inputs["Normal"]) if nrm else None; return p.outputs[0]
    return m, N, K, b, noise, rng, mix, ma, bump
def attr(N, name, out): a = N.new("ShaderNodeAttribute"); a.attribute_name = name; return a.outputs[out]
def wood(name, dark, mid, light):
    m, N, K, b, noise, rng, mix, ma, bump = nodes(name); g = attr(N, "grain", "Vector"); hand = attr(N, "hand", "Fac"); obj = N.new("ShaderNodeTexCoord").outputs["Object"]
    big, pore, fine = noise(g, 26, 5, .55), noise(g, 210, 3, .6), noise(obj, 60, 8, .7); blot = noise(obj, 9, 4, .5)
    varn = mix(rng(big, .36, .66), dark, mid); varn = mix(rng(big, .60, .74), varn, light); varn = mix(ma("MULTIPLY", rng(pore, .56, .68), .75), varn, tuple(v * .28 for v in dark))
    bare = mix(rng(big, .35, .65), (.070, .045, .028), (.120, .084, .055)); bare = mix(ma("MULTIPLY", rng(pore, .54, .68), .7), bare, (.055, .038, .025))      # dry teak where the varnish is gone
    lost = rng(ma("ADD", ma("MULTIPLY", hand, .20), ma("ADD", ma("MULTIPLY", fine, .46), ma("MULTIPLY", blot, .52))), .625, .665); lip = ma("MULTIPLY", rng(lost, .02, .4), rng(lost, .98, .6)); col = mix(lost, varn, bare)
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .012; dirt = rng(ao.outputs["AO"], .92, .45); col = mix(ma("MULTIPLY", dirt, .85), col, (.020, .014, .010)); col = mix(ma("MULTIPLY", ma("MULTIPLY", hand, rng(blot, .40, .60)), .60), col, (.045, .028, .017))   # grime in the corners, hand grease
    K.new(col, b.inputs["Base Color"]); K.new(ma("ADD", ma("MULTIPLY", lost, .42), ma("ADD", ma("MULTIPLY", fine, .34), .16)), b.inputs["Roughness"]); nr = bump(lost, .55, -.0004); nr = bump(pore, .35, -.0004, nr); K.new(bump(fine, .16, .0010, nr), b.inputs["Normal"]); return m
def metal(name, c, c2, green):
    m, N, K, b, noise, rng, mix, ma, bump = nodes(name); obj = N.new("ShaderNodeTexCoord").outputs["Object"]; n1, n2 = noise(obj, 22, 8, .65), noise(obj, 150, 4, .6); ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .010; dirt = rng(ao.outputs["AO"], .95, .5)
    f = ma("MULTIPLY", ma("ADD", rng(n1, .52, .66), dirt), .8); col = mix(rng(n1, .35, .62), c, c2); col = mix(f, col, green); K.new(col, b.inputs["Base Color"]); K.new(rng(f, 0., .6, 1., .15), b.inputs["Metallic"]); K.new(ma("ADD", ma("MULTIPLY", f, .40), ma("ADD", ma("MULTIPLY", n2, .28), .18)), b.inputs["Roughness"]); K.new(bump(n2, .22, .0006), b.inputs["Normal"]); return m
TEAK = wood("v19_teak_varnish", (.050, .017, .0075), (.104, .043, .020), (.160, .076, .036)); NEW_ = wood("v19_replaced_handle", (.150, .080, .036), (.235, .140, .070), (.310, .200, .110))
BRZ = metal("v19_bronze", (.36, .22, .095), (.17, .095, .042), (.050, .062, .046)); PLUG = wood("v19_plug", (.030, .012, .006), (.060, .024, .011), (.085, .036, .017)); CORD = metal("v19_old_cord", (.23, .19, .135), (.12, .092, .060), (.050, .038, .026)); CORD.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0; [CORD.node_tree.links.remove(l) for l in list(CORD.node_tree.nodes["Principled BSDF"].inputs["Metallic"].links)]

# ---------------- geometry: x = toward the helmsman, y z = the wheel's plane ----------------
V, FA, MI, GR, HA, MATS = [], [], [], [], [], [TEAK, NEW_, BRZ, PLUG, CORD]
def turn(prof, at, ax, m, n=20, piece=0., hand=lambda h: 0., wob=0.):
    """a lathe profile (height, radius). grain runs along the axis"""
    q = Vector(ax).normalized().to_track_quat("Z", "Y"); b = len(V); at = Vector(at); p1, p2 = rn.uniform(0, 6), rn.uniform(0, 6)
    for h, r in prof:
        for i in range(n): a = 6.28319 * i / n; r_ = r * (1 + wob * math.sin(2 * a + p1) + wob * .6 * math.sin(3 * a + p2 + h * 9)); l = Vector((r_ * math.cos(a), r_ * math.sin(a), h)); V.append(at + q @ l); GR.append((l.x * F + piece, l.y * F + piece * 1.7, l.z * F * .055)); HA.append(hand(h))
    for j in range(len(prof) - 1):
        for i in range(n): FA.append((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)); MI.append(m)
def curve(pts, k=4):                                       # rounds a profile between its points; a repeated point stays a sharp edge
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        if p1 == p2: continue
        n = 1 if abs(p1[0] - p2[0]) < .004 else k
        for j in range(n): t = j / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [pts[-1]]
RI, RO, TH = .505, .632, .056                              # rim: inner and outer radius, half thickness
SEC = [(RI + .010, -TH), (RI + .032, -TH - .004), (RO - .032, -TH - .004), (RO - .010, -TH), (RO, -TH + .014), (RO + .003, 0), (RO, TH - .014), (RO - .010, TH), (RO - .024, TH + .003), (RO - .031, TH - .004), (RO - .038, TH + .005), (RI + .038, TH + .005), (RI + .031, TH - .004), (RI + .024, TH + .003), (RI + .010, TH), (RI, TH - .014), (RI - .002, 0), (RI, -TH + .014)]
for k in range(8):                                         # the rim's eight pieces, a thin open joint between them, each with straight grain
    a0, a1 = math.radians(k * 45 + 22.5) + .0022, math.radians(k * 45 + 67.5) - .0022; am = (a0 + a1) / 2; b = len(V); ns = len(SEC); off = rn.uniform(0, 9); dx = rn.uniform(-.0022, .0022); T = [0, .012] + [i / 12 for i in range(1, 12)] + [.988, 1]; cr = sum(q[0] for q in SEC) / ns
    for j, t in enumerate(T):
        a = a0 + (a1 - a0) * t; sh = .94 if j in (0, len(T) - 1) else 1
        for r, x in SEC:
            r_, x_ = cr + (r - cr) * sh, x * sh + dx; V.append(Vector((x_, r_ * math.cos(a), r_ * math.sin(a)))); s = r_ * math.sin(a - am); c = r_ * math.cos(a - am); GR.append((c * F + off, x_ * F + off * 1.3, s * F * .055)); HA.append(.55 + .45 * max(0, math.sin(a)) if r > RI + .05 else .15)
    for j in range(len(T) - 1):
        for i in range(ns): FA.append((b + j * ns + i, b + j * ns + (i + 1) % ns, b + (j + 1) * ns + (i + 1) % ns, b + (j + 1) * ns + i)); MI.append(0)
    e = b + (len(T) - 1) * ns; FA.extend([tuple(b + i for i in range(ns))[::-1], tuple(e + i for i in range(ns))]); MI.extend([0, 0])
    for s, r in ((a0 + .055, .545), (a0 + .055, .592), (a1 - .055, .545), (a1 - .055, .592)): turn([(-.01, .0085), (.0015, .0085), (.0025, .0068), (.0025, .0002)], (TH + .004 + dx, r * math.cos(s), r * math.sin(s)), (1, 0, 0), 3, 10, rn.uniform(0, 9))
IN = [(.115, .034), (.150, .034), (.150, .042), (.163, .046), (.176, .042), (.176, .032), (.205, .027), (.260, .034), (.330, .042), (.385, .034), (.420, .027), (.436, .030), (.436, .041), (.450, .045), (.464, .041), (.464, .033), (.515, .036)]
HD = [(.622, .034), (.634, .034), (.634, .044), (.646, .047), (.658, .042), (.658, .030), (.676, .0265), (.705, .031), (.750, .041), (.795, .0465), (.835, .043), (.866, .036), (.884, .0265), (.893, .013), (.895, .0004)]
for k in range(8):
    a = math.radians(90 + 45 * k + rn.uniform(-.5, .5)); d = Vector((rn.uniform(-.006, .006), math.cos(a), math.sin(a))); new = k == 6
    turn(curve(IN), (0, 0, 0), d, 0, 20, rn.uniform(0, 9), lambda h: .12, .010); turn(curve(HD), (0, 0, 0), d, 1 if new else 0, 20, rn.uniform(0, 9), lambda h: 0 if h < .67 else .25 if new else .95, .012)
turn([(-.075, .0004), (-.075, .150), (-.066, .160), (.050, .160), (.060, .152), (.060, .130)], (0, 0, 0), (1, 0, 0), 0, 48, 3.3, lambda h: .3)                                      # the wooden hub, bronze plate, cap nut
turn([(.058, .137), (.066, .137), (.071, .131), (.072, .120), (.070, .116), (.070, .070), (.074, .064), (.088, .060), (.092, .052), (.092, .0004)], (0, 0, 0), (1, 0, 0), 2, 48)
turn([(.090, .038), (.094, .040), (.120, .040), (.124, .037)], (0, 0, 0), (1, 0, 0), 2, 6); turn(curve([(.122, .033), (.135, .032), (.150, .024), (.158, .010), (.159, .0004)], 3), (0, 0, 0), (1, 0, 0), 2, 20)
for k in range(8): a = math.radians(45 * k + 22.5); turn([(.066, .0105), (.0735, .0100), (.0755, .0070), (.0755, .0003)], (0, .096 * math.cos(a), .096 * math.sin(a)), (1, 0, 0), 2, 12)
turn([(0, .062), (.05, .062), (.055, .044), (.70, .044)], (-.072, 0, 0), (-1, 0, 0), 2, 24); turn([(0, .10), (.03, .10), (.04, .08), (.05, .045)], (17.51 - CTR[0], 0, 0), (1, 0, 0), 2, 24)      # shaft and flange on the column
q = Vector((0, 0, 1))                                      # a cord knot on the king spoke: the one that is up when the rudder is straight
for w in range(3):
    n = 72; b = len(V); m = 8; pts = [Vector(((.0500 + .0035 * math.sin(6.28319 * 5 * i / n * 1.0 + w * 2.1)) * math.cos(12.56637 * i / n), (.0500 + .0035 * math.sin(6.28319 * 5 * i / n + w * 2.1)) * math.sin(12.56637 * i / n), .700 + .022 * math.sin(6.28319 * 5 * i / n + w * 2.0944))) for i in range(n)]
    for i in range(n):
        d = (pts[(i + 1) % n] - pts[i - 1]).normalized(); u = Vector((pts[i].x, pts[i].y, 0)).normalized(); s = d.cross(u)
        for j in range(m): p = pts[i] + (u * math.cos(6.28319 * j / m) + s * math.sin(6.28319 * j / m)) * .0068; V.append(p); GR.append(tuple(p * F)); HA.append(1.)
    for i in range(n):
        for j in range(m): FA.append((b + i * m + j, b + i * m + (j + 1) % m, b + ((i + 1) % n) * m + (j + 1) % m, b + ((i + 1) % n) * m + j)); MI.append(4)
me = D.meshes.new("helm_wheel"); me.from_pydata([tuple(v * F) for v in V], [], FA); [me.materials.append(m) for m in MATS]; me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", [True] * len(FA)); me.validate()
g = me.attributes.new("grain", "FLOAT_VECTOR", "POINT"); g.data.foreach_set("vector", [c for v in GR for c in v]); h = me.attributes.new("hand", "FLOAT", "POINT"); h.data.foreach_set("value", HA)
bpy.context.view_layer.update(); w = O.new("helm_wheel_v19", me); O["prop_steering_wheel"].users_collection[0].objects.link(w); w.location = ((CTR[0] - 24) * F, CTR[1] * F, CTR[2] * F); w.rotation_euler = (math.radians(-7), 0, 0)     # left where he last let go of it
import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for e in bm.edges: e.smooth = len(e.link_faces) != 2 or e.calc_face_angle(0) < .75
bm.to_mesh(me); bm.free(); print("WHEEL verts", len(me.vertices), flush=True)
t = os.path.join(ROOT, "_local", "v19_slim"); os.makedirs(t, exist_ok=True)      # three relief maps a little smaller, to stay under the size limit
for n in ("seat_h.jpg", "back_h.jpg", "sole_1_h.jpg"): i = D.images[n]; i.scale(int(i.size[0] * .75), int(i.size[1] * .75)); i.filepath_raw = os.path.join(t, n); i.file_format = "JPEG"; i.save(); i.unpack(method="REMOVE"); i.filepath = i.filepath_raw; i.reload(); i.pack()
bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v19_work.blend"))
else: f = os.path.join(ROOT, "v19", "miss_alma_boat_v19.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.2f" % (os.path.getsize(f) / 1e6))
print("DONE v19")
