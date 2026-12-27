"""Miss Alma v13: the flybridge wheelhouse with a rounded front, like a boat (Leonard, 2026-12-27). Models: 1977 Alaskan raised
pilothouse trawler (rounded nose, wood cap, windows wrapping round the curve), 1980s Hatteras 60 with enclosed bridge (rake).
The nose of v10 comes back; the wheelhouse grows out of its curve; the roof edge follows the same curve.
Run: blender -b v11/miss_alma_boat_v11.blend -P wheelhouse_v13.py -- <boat_dir> [nosave]"""
import bpy, sys, os, math, re, bmesh
import numpy as np
HERE = sys.argv[sys.argv.index("--") + 1]
exec(open(os.path.join(HERE, "wheelhouse_v12.py")).read().split("# ---------------- 3. close the room")[0])      # lift the room, hide the old console

# ---------------- 3. the curve of the house ----------------
ZS, ZT, ZB = 12.05, 15.40, 9.2
def spline(p, n=40):
    q = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [p[-1]])
half = spline([np.array(p, float) for p in ((15.60, 0), (15.66, 1.5), (15.86, 3.0), (16.27, 4.3), (17.0, 5.25), (18.1, 5.72), (19.3, 5.85), (20.5, 5.88))])
arc = np.r_[0, np.cumsum(np.hypot(*np.diff(half, axis=0).T))]; SMAX = min(9.4, arc[-1])
def plan(s):
    a = abs(s); x, y = np.interp(a, arc, half[:, 0]), np.interp(a, arc, half[:, 1]); e = .06; dx = np.interp(a + e, arc, half[:, 0]) - np.interp(max(a - e, 0), arc, half[:, 0]); dy = np.interp(a + e, arc, half[:, 1]) - np.interp(max(a - e, 0), arc, half[:, 1])
    if a < .06: dx = 0
    l = math.hypot(dx, dy); g = 1 if s >= 0 else -1; return x, y * g, -dy / l, dx / l * g
def M(s, z, d=0.):
    """s: feet round the curve from the centre, z: height, d: feet outward"""
    x, y, nx, ny = plan(s); w = max(0, -nx); k = max(0, z - ZS); up = .40 * w; l = math.sqrt(nx * nx + ny * ny + up * up)
    return P(x + .42 * k * w + d * nx / l, y * (1 - .012 * k) + d * ny / l, z + d * up / l)
sg = np.linspace(0, SMAX, 200)
def xin(y, z, d=-.10):
    q = [M(s, z, d) for s in sg[::4]]; return float(np.interp(abs(y), [v.y / F for v in q], [v.x / F + 24 for v in q]))
XI = {}
def xi(y, z):
    k = (round(abs(y), 1), round(z, 1))
    if k not in XI: XI[k] = xin(*k)
    return XI[k]

# ---------------- 4. walls, windows, glass ----------------
WZ, WH = 14.12, 1.72                                      # window centre height and size: twice the glass of v12
WIN = [(0, 2.6), (3.15, 2.4), (-3.15, 2.4), (5.62, 1.5), (-5.62, 1.5), (7.95, 2.2), (-7.95, 2.2)]; RC = .26
def inside(s, z, m=0.):
    for c, w in WIN:
        a, b = abs(s - c) - (w / 2 - RC), abs(z - WZ) - (WH / 2 - RC)
        if math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) < RC - m: return True
    return False
def newmesh(name, v, f, m, uv=None, smooth=True):
    me = D.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(m); o = O.new("wh_" + name, me); C.objects.link(o)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv:
        l_ = me.uv_layers.new()
        for l in me.loops: l_.data[l.index].uv = uv[l.vertex_index]
    return o
S_ = np.linspace(-SMAX, SMAX, 377); Z_ = np.r_[ZB, 10.4, 11.4, 12.0, 12.4, 12.8, np.arange(13.1, 15.16, .05), 15.28, ZT]
def sheet(name, d, m, uvf):
    v, uv = [], []
    for z in Z_:
        for s in S_: v.append(M(s, z, d)); uv.append(uvf(s, z))
    n = len(S_); f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(Z_) - 1) for i in range(n - 1) if not inside((S_[i] + S_[i + 1]) / 2, (Z_[j] + Z_[j + 1]) / 2)]
    o = newmesh(name, v, f, m, uv); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free(); return o
def paint(name, path):
    m = D.materials.new("wh_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 8; ge = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(ge.outputs["Position"], n.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .32; mr.inputs["To Max"].default_value = .75; nt.links.new(n.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .006; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m
WALL, ALU, WORN, CEIL = (O[n].data.materials[0] for n in ("wh_front", "wh_fwd_frame_0", "wh_dash_plank_1", "wh_ceiling")); WHITE = O["fbwall"].data.materials[0]; WD = O["fbtrim"].data.materials[0]; ST = O["rail"].data.materials[0]; GL = O["glassplexi"].data.materials[0]; BK = D.materials["wh_black_plastic"]
for o in list(C.objects):
    if re.match(r"wh_(front|fwd_frame_\d|side_s|side_p|side_frame_[sp]|screw.*|beam2|ceiling|dash_plank_\d|pinned_7|pinned_s0|pinned_s1|pinned_p)$", o.name): hide(o)
sheet("house_out", .07, paint("skin13", os.path.join(HERE, "textures", "wheelhouse_v13", "skin.jpg")), lambda s, z: ((s + 9.4) / 18.8, (z - 12.0) / 3.4)); sheet("house_in", -.07, WALL, lambda s, z: ((s + 9.4) / 18.8, (z - 12.3) / 3.1))
def ring(c, w, h, r, n=10):
    o = []
    for qx, qz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); o.append((c + qx * (w / 2 - r) + r * math.cos(a), WZ + qz * (h / 2 - r) + r * math.sin(a)))
    q = []                                                # extra points so the long sides follow the curve
    for a, b in zip(o, o[1:] + o[:1]):
        m = max(1, int(math.dist(a, b) / .12)); q += [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for k in range(m)]
    return q
def framed(k, c, w, side, m, wd, tag):
    """moulded frame: a rounded section swept round the opening; side +1 outside, -1 inside"""
    prof = [(-.05, .02), (-.05, .12), (-.02, .165), (.04, .175), (wd - .03, .15), (wd, .10), (wd, .02)]; v, n = [], 120
    for off, d in prof: v += [M(s, z, side * d) for s, z in ring120(c, w + 2 * off, WH + 2 * off, RC + off)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]; o = newmesh("%s_%d" % (tag, k), v, f if side > 0 else [q[::-1] for q in f], m); return o
def ring120(c, w, h, r, count=120):                       # same point count on every loop of one frame
    q = ring(c, w, h, r); per = [0]
    for a, b in zip(q, q[1:] + q[:1]): per.append(per[-1] + math.dist(a, b))
    q = q + q[:1]; return [(float(np.interp(per[-1] * i / count, per, [p[0] for p in q])), float(np.interp(per[-1] * i / count, per, [p[1] for p in q]))) for i in range(count)]
RUB = D.materials.new("wh_gasket"); RUB.use_nodes = True; RUB.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .012, .012, 1); RUB.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .8
SCR = bpy.data.meshes.new("wh_screw13"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=.024 * F); bm.to_mesh(SCR); bm.free(); SCR.materials.append(ST)
for k, (c, w) in enumerate(WIN):
    framed(k, c, w, 1, ALU, .15, "frame_out"); framed(k, c, w, -1, ALU, .15, "frame_in")
    v = [M(c + (i / 12 - .5) * (w + .06), WZ + (j / 4 - .5) * (WH + .06), 0) for j in range(5) for i in range(13)]; newmesh("glass_%d" % k, v, [[j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i] for j in range(4) for i in range(12)], GL)
    q = ring120(c, w + .17, WH + .17, RC + .08)
    v = [M(s, z, d) for d, g_ in ((.03, -.10), (.03, -.02)) for s, z in ring120(c, w + 2 * g_, WH + 2 * g_, RC + g_)]; newmesh("gasket_%d" % k, v, [[i, (i + 1) % 120, 120 + (i + 1) % 120, 120 + i] for i in range(120)], RUB)
    for i in range(0, 120, 10):
        for d in (.172, -.172): o = O.new("wh_fscrew", SCR); C.objects.link(o); o.location = M(q[i][0], q[i][1], d)

# ---------------- 5. what follows the curve: caps, rail, roof, dash, ceiling ----------------
def rod(name, pts, r_, m, flat=1.):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r_ * F; cu.bevel_resolution = 4; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(m); sp.use_smooth = True; o = O.new("wh_" + name, cu); C.objects.link(o); return o
sr = lambda a, b, n=70: np.linspace(a, b, n)
rod("cap_low", [M(s, 12.14, .09) for s in sr(-SMAX, SMAX)], .075, WD); rod("cap_high", [M(s, 15.20, .09) for s in sr(-SMAX, SMAX)], .06, WD)
rod("grab13", [M(-4.6, 12.62, .06)] + [M(s, 12.70, .24) for s in sr(-4.5, 4.5, 50)] + [M(4.6, 12.62, .06)], .045, ST)
for s in (-3, -1.5, 0, 1.5, 3): rod("grab13_post", [M(s, 12.56, .05), M(s, 12.70, .24)], .035, ST)
for k, (c, a) in enumerate(((-3.15, -36), (0, 24), (3.15, 41))):
    t = lambda r_: (c + r_ * math.sin(math.radians(a)), 13.16 + r_ * math.cos(math.radians(a))); rod("wiper13", [M(c, 13.12, .14), M(*t(1.0), .20)], .02, BK); rod("wiperblade13", [M(t(.55)[0] - .08, t(.55)[1], .06), M(t(1.35)[0] - .08, min(t(1.35)[1], 14.9), .06)], .026, BK)
for g, rgb in ((1, (.02, .30, .08)), (-1, (.45, .015, .01))):           # running lights on the coaming shoulders
    m = D.materials.new("wh_nav13"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .15
    rod("navbase13", [M(g * 6.62, 12.44, .06), M(g * 6.62, 12.92, .06)], .13, BK); rod("navlens13", [M(g * 6.62, 12.52, .13), M(g * 6.62, 12.84, .13)], .11, m)
front = lambda y: 15.95 + .046 * y * y                    # roof edge in plan
def roofx(x, y): return x + (front(y) - 14.75) * max(0, min(1, (20.5 - x) / (20.5 - 14.75))) if x < 20.5 else x
for o in list(O):
    if re.match(r"(hardtop|hthoop|htside|v10_lacing)(\.\d+)?$", o.name):
        iv = o.matrix_world.inverted(); pts = o.data.vertices if o.type == "MESH" else [p for s in o.data.splines for p in (s.points if s.type != "BEZIER" else s.bezier_points)]
        for p in pts:
            q = ft(o.matrix_world @ Vector(p.co[:3])); w = iv @ P(roofx(q[0], q[1]), q[1], q[2]); p.co = (*w, p.co[3]) if len(p.co) == 4 else w
for n, d in (("whip.001", (1.75, .5, 0)), ("prop_searchlight", (1.0, 0, 0)), ("wh_beam", (.35, 0, 0))): O[n].matrix_world = Matrix.Translation(Vector(d) * F) @ O[n].matrix_world
ht = O["hardtop"]; dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); e = [ft(ht.matrix_world @ v.co) for v in ht.data.vertices]
def edge(y): c = [q for q in e if abs(q[1] - y) < .4 and q[0] < front(y) + .35]; return (min(q[2] for q in c) + max(q[2] for q in c)) / 2 if c else None
ed = [(y, edge(y)) for y in np.linspace(-5.6, 5.6, 33)]; ed = [(y, z) for y, z in ed if z]; v = []
FAS = D.materials.new("wh_fascia"); FAS.use_nodes = True; nt = FAS.node_tree; b = nt.nodes["Principled BSDF"]; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 14; n.inputs["Detail"].default_value = 9; cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .42; cr.color_ramp.elements[0].color = (.035, .06, .075, 1); cr.color_ramp.elements[1].position = .68; cr.color_ramp.elements[1].color = (.20, .19, .16, 1); ge = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(ge.outputs["Position"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7
sec = [(.06, .09), (-.07, .07), (-.10, 0), (-.08, -.17), (0, -.20), (.07, -.15)]        # dark painted board bent round the roof edge
for y, z in ed: v += [P(front(y) + a, y, z + h) for a, h in sec]
k = len(sec); newmesh("fascia", v, [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(len(ed) - 1) for i in range(k)] + [list(range(k))[::-1], [(len(ed) - 1) * k + i for i in range(k)]], FAS)
def deck(name, z, x1, th, m, d=-.06, sc=6.):               # a level board whose front edge follows the wall
    ys = np.linspace(-5.78, 5.78, 80); a = [P(min(xin(y, z, d), x1), y, z) for y in ys]; c = [P(x1, y, z) for y in ys]; n = len(ys); dn = Vector((0, 0, -th * F)); v = a + c + [q + dn for q in a + c]
    f = [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)]; f += [[q + 2 * n for q in r][::-1] for r in f] + [[n + i, 3 * n + i, 3 * n + i + 1, n + i + 1] for i in range(n - 1)]; return newmesh(name, v, f, m, [((q.x / F + 24) / sc, q.y / F / sc) for q in v], False)
deck("dash13", 12.475, 17.58, .12, WORN); deck("ceiling13", 15.30, 20.4, .03, CEIL, 0., 11.6)
for g in (1, -1):
    v = [P(x, g * y, z) for x in (20.26, 20.54) for y, z in ((5.60, 9.2), (5.88, 9.2), (5.74, 15.22), (5.46, 15.22))]; o = newmesh("aftpost", v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], WHITE, None, False); bv_ = o.modifiers.new("b", "BEVEL"); bv_.width = .06 * F; bv_.segments = 4
    o.data.validate(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()

# ---------------- 6. everything on the dash and the walls finds its place inside the curve ----------------
bpy.context.view_layer.update(); GRP = {}; skip = re.compile(r"wh_(house|frame_|glass|gasket|fscrew|cap_|grab|wiper|nav|fascia|dash13|ceiling13|aftpost|dash_|beam|side_|chair|tape_|column|loom_tie)")
soft = re.compile(r"wh_(loom_\d|pinned|label|drop_|dash_wire|bulb_wire|cord_|crt_cord|loop_|vhf_cord)"); clip = re.compile(r"wh_(chart_(main|under|stbd|wheel)|dash_paper)")
for o in [o for o in up if o.name in O and not o.hide_render and o.type in ("MESH", "CURVE", "EMPTY")]:
    if skip.match(o.name) and not clip.match(o.name) and not soft.match(o.name): continue
    if clip.match(o.name):
        o.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o.data); bad = [q for q in bm.verts if (lambda p: p[0] < xi(p[1], p[2]) - .02 or abs(p[1]) > 5.75)(ft(o.matrix_world @ q.co))]; bmesh.ops.delete(bm, geom=bad, context="VERTS"); bm.to_mesh(o.data); bm.free()
    elif soft.match(o.name):
        iv = o.matrix_world.inverted(); r0 = .03
        for p in (o.data.vertices if o.type == "MESH" else [p for s in o.data.splines for p in s.points]):
            q = ft(o.matrix_world @ Vector(p.co[:3])); y = max(-5.6, min(5.6, q[1])); w = iv @ P(max(q[0], xi(y, q[2]) + r0), y, q[2]); p.co = (*w, 1) if len(p.co) == 4 else w
    else:
        k = "bag" if re.match(r"wh_(pile|green_bag)", o.name) else "shelf" if o.name in ("wh_shelf", "wh_shelf_lip", "wh_radio.003", "wh_radio.004", "wh_rag", "wh_bulb", "wh_bulb_cap") else "rolls" if re.match(r"wh_(chart_roll|roll_rack)", o.name) else "logs" if re.match(r"wh_log", o.name) else "jbox" if "jbox" in o.name else "vhf" if re.match(r"wh_vhf_?(face|knob|led|slot|$)", o.name) else o.name
        GRP.setdefault(k, []).append(o)
for k, L in GRP.items():
    b = box_of([q for o in L for q in tree(o)])
    if not b: continue
    lo, hi = ft(b[0]), ft(b[1]); dy = max(0, -5.5 - lo[1]) - max(0, hi[1] - 5.5); dy += {"bag": -.75, "wh_scan_oil_tin": .9, "wh_carton": -1.1, "prop_life_modified_thermos_dash": 0, "wh_scan_russian_food_cans_01": .5, "jbox": .5}.get(k, 0); y0, y1 = lo[1] + dy, hi[1] + dy; inset = .18 * (hi[1] - lo[1])
    need = max(xi(y, z) + .05 - lo[0] for y in (y0 + inset, y1 - inset) for z in (lo[2], hi[2])) if lo[2] > 12.3 and lo[0] < 17.6 else 0
    if need > .01 or dy: t = Vector((max(0, need), dy, 0)) * F; print("MOVE", k, [round(q / F, 2) for q in t]); [setattr(o, "matrix_world", Matrix.Translation(t) @ o.matrix_world) for o in L]
for o in C.objects:                                       # cable ties sit on the bent loom
    if o.name.startswith("wh_loom_tie"): y = ft(o.matrix_world.translation)[1]; b = box_of([o]); yy = (b[0].y + b[1].y) / 2 / F; o.matrix_world = Matrix.Translation(Vector((max(0, xi(yy, 15.1) + .02 - ft(b[0])[0]) * F, 0, 0))) @ o.matrix_world

for o in O:                                               # the helper lights never show up as shapes in the glass
    if o.name.startswith("whl_"): o.visible_glossy = False
ys = np.linspace(-5.62, 5.62, 40); arch = lambda y: 15.30 + .38 * (1 - (y / 5.7) ** 2); v = [P(x, y, z) for x in (20.30, 20.48) for z_ in (0, 1) for y in ys for z in ((15.16 if not z_ else arch(y)),)]; n = 40
newmesh("header", v, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)] + [[2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1] for i in range(n - 1)] + [[i, 2 * n + i, 2 * n + i + 1, i + 1] for i in range(n - 1)], CEIL, [(q.y / F / 12 + .5, q.z / F / 12) for q in v])
cf = O["wh_chair_foot"]; cf.matrix_world = Matrix.Translation(Vector((0, 0, .38 * F))) @ cf.matrix_world      # the foot plate sits on the deck, not under it

# ---------------- 7. cameras, save ----------------
ref = O["cam_ext_quarter"]
def cam(name, loc, look, lens, expo, res):
    cd = ref.data.copy(); c = O.new("cam_" + name, cd); D.collections["CAMERAS"].objects.link(c)
    for h, s in ((c, ref), (cd, ref.data)):
        for k in s.keys():
            if not k.startswith("_") and k != "cycles": h[k] = s[k]
    c.location = P(*loc); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y"); cd.lens = lens; cd.dof.use_dof = False; cd.clip_start = .05
    for h in (c, cd):
        if "exposure" in h: h["exposure"] = expo
        if "res" in h: h["res"] = res
cam("flybridge", (33.5, -13.5, 17.0), (20.3, .6, 11.9), 30, .62, (1344, 756)); cam("flybridge_aft", (30.3, -2.6, 14.2), (16, .8, 12.4), 24, .62, (1344, 563)); cam("nose", (-4, -14.5, 14.5), (17.6, 0, 12.6), 48, .55, (1344, 756))
S.camera = O["cam_wheelhouse"]; bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v13_work.blend"))
else:
    tmp = os.path.join(ROOT, "_local", "v12_slim"); os.makedirs(tmp, exist_ok=True)
    for n in ("sole_1.jpg", "nonskid_1.jpg", "nonskid_2.jpg"):        # under 95 MB: the big deck maps at 80 percent
        im = D.images.get(n)
        if im and im.packed_file: im.scale(int(im.size[0] * .8), int(im.size[1] * .8)); im.filepath_raw = os.path.join(tmp, n); im.file_format = "JPEG"; im.save(quality=80); im.unpack(method="REMOVE"); im.filepath = im.filepath_raw; im.reload()
    bpy.ops.file.pack_all(); os.makedirs(os.path.join(ROOT, "v13"), exist_ok=True); f = os.path.join(ROOT, "v13", "miss_alma_boat_v13.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v13")
