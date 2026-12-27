"""Miss Alma v14 (Leonard, 2026-12-27): five fixes on the wheelhouse, older paint on the top front, three rods on one side,
the lower deck filled, and a NIGHT scene lit only by the boat: screens, buttons, lamps and running lights.
Opens v13, hides what it replaces, never deletes. In the file: scene menu at the top right, "Scene" is day, "NIGHT" is night.
Run: blender -b v13/miss_alma_boat_v13.blend -P boat_v14.py -- <boat_dir> [nosave]"""
import bpy, bmesh, sys, os, math, re
import numpy as np
from mathutils import Vector, Matrix, noise as mnoise
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; F = .3048; D, S = bpy.data, bpy.context.scene; O = D.objects; HERE = ROOT
P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); ft = lambda v: (v.x / F + 24, v.y / F, v.z / F)
C = D.collections["WHEELHOUSE"]; TEX = os.path.join(ROOT, "textures", "wheelhouse_v14")
src = open(os.path.join(ROOT, "wheelhouse_v13.py")).read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut("ZS, ZT, ZB =", "# ---------------- 4.")); exec(cut("WZ, WH =", "S_ = np.linspace")); exec(cut("def rod(", 'rod("cap_low"'))
def col(name, par=None):
    c = D.collections.get(name) or D.collections.new(name); p = par or S.collection
    if c.name not in p.children: p.children.link(c)
    return c
def tree(r): return [r] + list(r.children_recursive)
def hide(o):
    for q in tree(o): q.hide_render = q.hide_viewport = True
def bnd(o):
    q = [ft(p.matrix_world @ Vector(c)) for p in tree(o) if p.type in ("MESH", "CURVE") for c in p.bound_box]; return [min(v[i] for v in q) for i in range(3)], [max(v[i] for v in q) for i in range(3)]
bpy.context.view_layer.update(); R = np.random.default_rng(14)

# ---------------- materials ----------------
def mat(name, c, rough=.6, metal=0., emit=0.):
    m = D.materials.new("v14_" + name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def worn(name, c, c2, scale=5., rough=(.4, .8), lo=.44, hi=.66, bump=.3, stripe=None, weave=0., use_uv=False):
    """a colour that has lived: c, with patches of c2 where it wore through; optional stripes and weave for cloth"""
    m = mat(name, c); nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); v = tc.outputs["UV" if use_uv else "Object"]
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .62; K.new(v, n.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi; r.color_ramp.elements[0].color = (*c, 1); r.color_ramp.elements[1].color = (*c2, 1); K.new(n.outputs["Fac"], r.inputs[0]); out = r.outputs[0]
    if stripe:
        w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = stripe[0]; w.inputs["Distortion"].default_value = .3; w.bands_direction = stripe[2]; K.new(v, w.inputs["Vector"]); rr = N.new("ShaderNodeValToRGB"); rr.color_ramp.interpolation = "CONSTANT"; rr.color_ramp.elements[1].position = .72; rr.color_ramp.elements[0].color = (0, 0, 0, 1); rr.color_ramp.elements[1].color = (1, 1, 1, 1); K.new(w.outputs["Fac"], rr.inputs[0])
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (*stripe[1], 1); K.new(rr.outputs[0], x.inputs[0]); K.new(out, x.inputs[6]); out = x.outputs[2]
    K.new(out, b.inputs["Base Color"]); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough; K.new(n.outputs["Fac"], mr.inputs["Value"]); K.new(mr.outputs[0], b.inputs["Roughness"])
    h = n.outputs["Fac"]
    if weave: n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = weave; n2.inputs["Detail"].default_value = 3; K.new(v, n2.inputs["Vector"]); h = n2.outputs["Fac"]; b.inputs["Sheen Weight"].default_value = .25
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .004; K.new(h, bp.inputs["Height"]); K.new(bp.outputs[0], b.inputs["Normal"]); return m
def painted(name, img, hmap=None, bump=.5):
    m = mat(name, (1, 1, 1)); nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(TEX, img), check_existing=True); K.new(t.outputs[0], b.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 8; g = N.new("ShaderNodeNewGeometry"); K.new(g.outputs["Position"], n.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .35; mr.inputs["To Max"].default_value = .85; K.new(n.outputs["Fac"], mr.inputs["Value"]); K.new(mr.outputs[0], b.inputs["Roughness"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .008
    if hmap: h = N.new("ShaderNodeTexImage"); h.image = D.images.load(os.path.join(TEX, hmap), check_existing=True); h.image.colorspace_settings.name = "Non-Color"; K.new(h.outputs[0], bp.inputs["Height"])
    else: K.new(n.outputs["Fac"], bp.inputs["Height"])
    K.new(bp.outputs[0], b.inputs["Normal"]); return m
WORN, WD, ST, BK = O["wh_dash_plank_1"].data.materials[0], O["fbtrim"].data.materials[0], O["rail"].data.materials[0], D.materials["wh_black_plastic"]
CREAM = worn("cream_paint", (.62, .57, .42), (.30, .22, .13), 6, (.35, .8), .60, .70); TEAL = worn("green_paint", (.13, .20, .17), (.33, .24, .15), 7, (.35, .8), .60, .70); CHROME = worn("chrome", (.62, .62, .60), (.20, .13, .08), 9, (.18, .7), .55, .75, .1); CHROME.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .9; PLATE = worn("plate_white", (.60, .59, .53), (.27, .12, .05), 11, (.4, .85), .58, .72)

# ---------------- shapes: nothing with a sharp edge ----------------
def soft(name, lo, hi, r, m, coll, lump=0., cuts=None, uv=6., seed=0.):
    """a box with round edges, feet; lump pushes the surface about, for mattresses and old boards"""
    lo, hi = Vector(lo), Vector(hi); d = hi - lo; r = min(r, min(d) * .49); ax = []
    for i in range(3): n = cuts or max(2, min(40, int(d[i] / .5))); a = [0, r * .3, r * .65, r]; ax.append([*a, *[r + (d[i] - 2 * r) * k / n for k in range(1, n)], *[d[i] - q for q in reversed(a)]])
    v, f, ix = [], [], {}
    def vid(p):
        k = tuple(round(q, 5) for q in p)
        if k not in ix:
            c = Vector([min(max(p[i], r), d[i] - r) for i in range(3)]); q = Vector(p) - c; q = c + (q.normalized() * r if q.length > 1e-6 else q)
            if lump: q += (q - d / 2).normalized() * lump * mnoise.noise(Vector((q.x * 1.3 + seed, q.y * 1.3, q.z * 1.3)))
            ix[k] = len(v); v.append(P(*(lo + q)))
        return ix[k]
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s, g in ((0, 0), (1, d[a])):
            for i in range(len(ax[b]) - 1):
                for j in range(len(ax[c]) - 1):
                    q = []
                    for u, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): p = [0, 0, 0]; p[a] = g; p[b] = ax[b][u]; p[c] = ax[c][w]; q.append(vid(p))
                    if len(set(q)) == 4: f.append(q if s else q[::-1])
    me = D.meshes.new("v14_" + name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); l_ = me.uv_layers.new()
    for p in me.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i])); b, c = [i for i in range(3) if i != a]
        if d[b] < d[c]: b, c = c, b                       # grain runs along the length
        for l in p.loop_indices: q = me.vertices[me.loops[l].vertex_index].co / F; l_.data[l].uv = (q[b] / uv + seed * .37, q[c] / uv + seed * .61)
    o = O.new("v14_" + name, me); coll.objects.link(o); return o
def tube(name, pts, r, m, coll, radii=None):
    cu = D.curves.new("v14_" + name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 4; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (p, q) in enumerate(zip(sp.points, pts)): p.co = (*q, 1); p.radius = radii[i] if radii else 1
    sp.use_smooth = True; cu.materials.append(m); o = O.new("v14_" + name, cu); coll.objects.link(o); return o
def lathe(name, prof, at, axis, m, coll, n=40):
    """turned part: profile (along, radius) in feet"""
    q = Vector(axis).normalized().to_track_quat("Z", "Y"); at = P(*at); v = [at + q @ Vector((r * math.cos(6.28319 * k / n), r * math.sin(6.28319 * k / n), h)) * F for h, r in prof for k in range(n)]; f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]
    me = D.meshes.new("v14_" + name); me.from_pydata([tuple(k) for k in v], [], f); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = O.new("v14_" + name, me); coll.objects.link(o); return o
def scan(asset, x, y, z, yaw=0, k=1., tilt=(0, 0), coll=None, size=512):
    """CC0 model from Poly Haven at real size, base on z"""
    oi, old = set(D.images), set(O); bpy.ops.import_scene.gltf(filepath=next(os.path.join(ROOT, "props", "polyhaven", asset, q) for q in os.listdir(os.path.join(ROOT, "props", "polyhaven", asset)) if q.endswith(".gltf"))); new = [o for o in O if o not in old]; rt = O.new("v14_" + asset, None); coll.objects.link(rt)
    for im in set(D.images) - oi: im["v14_scan"] = size
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None: o.parent = rt
    return place(rt, x, y, z, yaw, k, tilt)
def place(rt, x, y, z, yaw=0, k=1., tilt=(0, 0)):
    rt.matrix_world = Matrix.Identity(4); rt.rotation_mode = "XYZ"; rt.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); rt.scale = (k,) * 3; rt.location = (0, 0, 0); bpy.context.view_layer.update(); a, b = bnd(rt); rt.location = Vector((x - (a[0] + b[0]) / 2, y - (a[1] + b[1]) / 2, z - a[2])) * F; bpy.context.view_layer.update(); return rt
def dup(name, x, y, z, yaw=0, k=1., tilt=(0, 0), coll=None):
    """a second one of something already aboard, same mesh, so it costs no space"""
    s = O[name]; mp = {}
    for o in tree(s): c = o.copy(); mp[o] = c; coll.objects.link(c); c.hide_render = c.hide_viewport = False
    for o, c in mp.items():
        if o in mp and o.parent in mp: c.parent = mp[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    rt = O.new("v14_" + name, None); coll.objects.link(rt); top = mp[s]; top.parent = None; top.matrix_world = s.matrix_world.copy(); bpy.context.view_layer.update(); a, b = bnd(top); top.parent = rt; top.matrix_parent_inverse = Matrix.Translation(-P(*[(a[i] + b[i]) / 2 for i in range(3)])); return place(rt, x, y, z, yaw, k, tilt)
import time; T0 = time.time()
def hit(names, a, d):
    """first point of the named meshes seen from a in direction d"""
    best = None
    for n in names:
        if n not in BV: o = O[n]; BV[n] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
        h = BV[n].ray_cast(P(*a), Vector(d).normalized())
        if h[0] and (best is None or h[3] < best[2]): best = (h[0], h[1] if h[1].dot(Vector(d)) < 0 else -h[1], h[3])
    return best
BV = {}
def drape(name, w, l, at, m, coll, colliders=(), pins=None, frames=45, res=.085, yaw=0, vertical=None, seed=0, shrink=-.04, thick=.012):
    """cloth that really falls: simulated on simple stand-ins, then frozen into a mesh. vertical=(ax,ay): starts hanging, width along that direction"""
    T = D.scenes.new("sim"); nx, ny = int(w / res), int(l / res); r = np.random.default_rng(seed); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); v = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, q = (i / nx - .5) * w, (j / ny - .5) * l; n = .05 * mnoise.noise(Vector((u * 2 + seed, q * 2, seed)))
            v.append(P(at[0] + vertical[0] * u + n, at[1] + vertical[1] * u + n, at[2] - (q + l / 2)) if vertical else P(at[0] + u * c - q * s, at[1] + u * s + q * c, at[2] + n * 2))
    f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)]; me = D.meshes.new("cl"); me.from_pydata([tuple(q) for q in v], [], f); l_ = me.uv_layers.new()
    for q in me.loops: i, j = q.vertex_index % (nx + 1), q.vertex_index // (nx + 1); l_.data[q.index].uv = (i / nx * w, j / ny * l)
    o = O.new("cl", me); T.collection.objects.link(o)
    if pins:
        g = o.vertex_groups.new(name="pin"); g.add([k for k in range(len(v)) if any(abs(((k % (nx + 1)) / nx - .5) * w - pu) < .10 and (k // (nx + 1)) / ny * l < pq for pu, pq in pins)], 1., "ADD")
    cm = o.modifiers.new("Cloth", "CLOTH"); cs = cm.settings; cs.quality = 6; cs.mass = .35; cs.tension_stiffness = cs.compression_stiffness = 12; cs.bending_stiffness = .25; cs.air_damping = 2; cs.shrink_min = shrink; cm.collision_settings.distance_min = .006; cm.collision_settings.use_self_collision = True; cm.collision_settings.self_distance_min = .004; cm.point_cache.frame_end = frames
    if pins: cs.vertex_group_mass = "pin"
    for k in colliders: k2 = O.new("col", k.data); k2.matrix_world = k.matrix_world.copy(); T.collection.objects.link(k2); q = k2.modifiers.new("c", "COLLISION"); k2.collision.thickness_outer = .006; k2.collision.cloth_friction = 25
    vl = T.view_layers[0]
    with bpy.context.temp_override(scene=T, view_layer=vl):
        for k in range(1, frames + 1): T.frame_set(k)
        dg = vl.depsgraph; dg.update(); ev = o.evaluated_get(dg); nm = D.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    nm.materials.clear(); nm.materials.append(m); nm.polygons.foreach_set("use_smooth", [True] * len(nm.polygons)); q = O.new("v14_" + name, nm); coll.objects.link(q); md = q.modifiers.new("t", "SOLIDIFY"); md.thickness = thick; md.offset = 0; sb = q.modifiers.new("s", "SUBSURF"); sb.levels = 1; sb.render_levels = 1
    for k in list(T.collection.objects): O.remove(k)      # the temporary stand-ins of the simulation
    D.scenes.remove(T); print("CLOTH", name, "%.0fs" % (time.time() - T0), flush=True); return q

# ---------------- 1. the five fixes ----------------
O["whl_sun_stbd"].data.energy *= .35; O["whl_sun_wall"].data.energy *= .4                    # 1. the burnt paper: less lamp, and no paper on the starboard glass
hide(O["wh_pinned_6"])                                     # the chart that hung across two starboard windows and burnt white
gb = bnd(O["wh_green_bag"]); hide(O["wh_green_bag"]); g = scan_ = None                          # 2. the green bag: a scanned rubbish bag, thin green plastic
bag = dup("prop_life_trashbag", (gb[0][0] + gb[1][0]) / 2, (gb[0][1] + gb[1][1]) / 2, gb[0][2], 40, .52, coll=C); GB = mat("green_bag", (.045, .17, .075), .28); q = GB.node_tree.nodes["Principled BSDF"]; q.inputs["Transmission Weight"].default_value = .12; q.inputs["Coat Weight"].default_value = .3
for o in tree(bag):
    if o.type == "MESH":
        o.data = o.data.copy(); m0 = o.data.materials[0]; m = m0.copy(); m.name = "v14_green_plastic"; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); [nt.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = (.05, .20, .085, 1); b.inputs["Transmission Weight"].default_value = .15; [nt.links.remove(l) for l in list(b.inputs["Metallic"].links)]; b.inputs["Metallic"].default_value = 0; o.data.materials[0] = m
a, b = bnd(bag); top = min(bnd(O["wh_pile_%d" % k])[0][2] for k in range(13)); dz = b[2] - .10 - top
for k in range(13):                                       # the charts on the bag: corners bent, not spikes
    o = O["wh_pile_%d" % k]; o.data = o.data.copy(); z = np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]); md = float(np.median(z)); iv = o.matrix_world.inverted()
    for v, zz in zip(o.data.vertices, z): w = o.matrix_world @ v.co; w.z = md + math.tanh((zz - md) / (.09 * F)) * .09 * F; v.co = iv @ w
    o.location.z += dz * F
O["wh_header"].data.materials[0] = CREAM                                                       # 3. the stretched board under the roof
t = O["fbtrim"]; t.data = t.data.copy(); bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if ft(t.matrix_world @ v.co)[2] > 11.80], context="VERTS"); bm.to_mesh(t.data); bm.free()     # 4. one wood cap, not two
O["wh_house_out"].data.materials[0] = painted("house_old", "house.jpg", "house_h.jpg")

# ---------------- 2. the coaming: older paint, name board, horns, vent, repairs ----------------
w = O["fbwall"]; w.data = w.data.copy(); me = w.data; uvl = me.uv_layers.active or me.uv_layers.new(); U = {}
for v in me.vertices:
    x, y, z = ft(w.matrix_world @ v.co); k = int(np.argmin((half[:, 0] - max(x, 14.4)) ** 2 + (half[:, 1] - abs(y)) ** 2)); s = arc[k] + max(0, x - 20.5); U[v.index] = ((15 + math.copysign(s, y)) / 30, (z - 9.0) / 3.4)
for l in me.loops: uvl.data[l.index].uv = U[l.vertex_index]
me.materials[0] = painted("coaming_old", "coaming.jpg", "coaming_h.jpg")
def onwall(y, z): h = hit(["fbwall"], (8, y, z), (1, 0, 0)); return h[0], h[1]
def wallsheet(name, y0, y1, z0, z1, off, th, m, n=48, k=6):
    """a plate bent to the coaming: front face plus rounded rim"""
    v, uv, f = [], [], []; e = min(.05, (z1 - z0) / 5)
    zs = [z0, z0 + e * .3, *np.linspace(z0 + e, z1 - e, k), z1 - e * .3, z1]; ys = [y0, y0 + e * .3, *np.linspace(y0 + e, y1 - e, n), y1 - e * .3, y1]
    for z in zs:
        for y in ys: p, nn = onwall(y, z); d = min(y - y0, y1 - y, z - z0, z1 - z); h = off + (th if d >= e * .99 else th * .75 if d > 1e-6 else 0); v.append(p + nn * h * F); uv.append(((y1 - y) / (y1 - y0), (z - z0) / (z1 - z0)))
    W_ = len(ys); f = [[j * W_ + i, j * W_ + i + 1, (j + 1) * W_ + i + 1, (j + 1) * W_ + i] for j in range(len(zs) - 1) for i in range(W_ - 1)]; o = newmesh(name, v, f, m, uv)
    if o.data.polygons[len(f) // 2].normal.x > 0: o.data.flip_normals()
    return o
NB = painted("nameboard", "nameboard.jpg", None, .15); wallsheet("nameboard", -2.75, 2.75, 10.72, 11.36, .0, .10, NB)   # 5. the blank band: her name
def bolts(L, r=.028):
    for y, z, off in L: p, nn = onwall(y, z); lathe("bolt", [(0, r * 1.5), (r * .5, r * 1.5), (r * 1.1, r), (r * 1.4, .001)], ft(p + nn * off * F), nn, ST, C, 12)
bolts([(y, z, .10) for y in (-2.62, 2.62) for z in (10.80, 11.28)] + [(0, 11.30, .10), (0, 10.78, .10)])
wallsheet("vent", -4.75, -3.75, 9.75, 10.45, 0, .06, PLATE, 14, 5); bolts([(y, z, .06) for y in (-4.68, -3.82) for z in (9.82, 10.38)])
for z in np.linspace(9.88, 10.30, 6): tube("vent_slat", [onwall(y, z)[0] + onwall(y, z)[1] * .075 * F for y in np.linspace(-4.62, -3.88, 12)], .032, BK if False else PLATE, C); tube("vent_slot", [onwall(y, z - .035)[0] + onwall(y, z - .035)[1] * .062 * F for y in np.linspace(-4.62, -3.88, 12)], .018, BK, C)
wallsheet("patch", 3.55, 4.55, 9.45, 10.35, 0, .035, worn("patch_alloy", (.34, .34, .32), (.16, .09, .05), 8, (.35, .8), .5, .75)); bolts([(y, z, .035) for y in np.linspace(3.63, 4.47, 4) for z in (9.53, 10.27)] + [(y, 9.9, .035) for y in (3.63, 4.47)], .022)
tz = lambda x, y: ft(hit(["hardtop"], (x, y, 19), (0, 0, -1))[0])[2]
for y, L in ((-2.35, 1.35), (-2.72, 1.05)):               # twin horns on the roof
    z = tz(17.6, y) + .30; lathe("horn", [(0, .09), (.12, .11), (.2, .07), (.35, .055), (L * .7, .085), (L * .88, .13), (L * .97, .20), (L, .235), (L * 1.005, .24), (L * .99, .225), (L * .9, .12), (L * .5, .04)], (18.1, y, z), (-1, 0, .03), CHROME, C); tube("horn_foot", [P(17.95, y, z - .32), P(17.95, y, z - .05)], .05, CHROME, C)
tube("horn_hose", [P(18.1, -2.35, tz(18.1, -2.35) + .28), P(18.5, -2.4, tz(18.5, -2.4) + .10), P(19.2, -2.7, tz(19.2, -2.7) + .03), P(20.6, -3.4, tz(20.6, -3.4) + .03)], .025, BK, C)

# ---------------- 3. rods: the six thin ones go, three real ones stand together on the port side ----------------
for o in list(O):
    if re.match(r"(rod|reel|reelcrank)(\.\d+)?$", o.name): hide(o)
RD = col("RODS"); BLANK = mat("rod_blank", (.035, .018, .012), .25); CORK = worn("rod_grip", (.05, .045, .04), (.13, .11, .09), 30, (.7, .95), .4, .7); GOLD = mat("reel_gold", (.55, .36, .10), .3, 1.); WRAP = mat("rod_wrap", (.30, .03, .02), .4); LINE = mat("line", (.45, .52, .42), .3)
def fishing_rod(base, lean, L, seed):
    r = np.random.default_rng(seed); b = P(*base); d = Vector(lean).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d).normalized(); at = lambda t: b + (d * t + Vector((0, 0, -1)) * .055 * max(0, t - 2.4) ** 2 * .35 + side * .01 * r.normal()) * F
    tube("rod_butt", [b - d * .35 * F, b + d * 1.0 * F], .058, CHROME, RD); tube("rod_grip", [b + d * .98 * F, b + d * 1.06 * F, b + d * 2.0 * F, b + d * 2.08 * F], .075, CORK, RD, [.75, 1, 1, .7]); ts = np.linspace(1.9, L, 26); path = [b + (d * t + Vector((0, 0, -1)) * .02 * max(0, t - 2.4) ** 2) * F for t in ts]; tube("rod_blank", path, .042, BLANK, RD, list(np.linspace(1, .26, 26)))
    pa = lambda t: path[min(25, int(round((t - 1.9) / (L - 1.9) * 25)))]; c = b + (d * 1.25 + up * .24) * F          # reel, trolling type: black side plates, chrome rings, gold spool
    for sg_ in (-1, 1): lathe("reel_plate", [(0, .001), (0, .19), (.03, .215), (.07, .215), (.09, .19), (.10, .001)], ft(c + side * sg_ * .15 * F), side * sg_, BK, RD); lathe("reel_ring", [(-.02, .20), (-.015, .225), (.015, .225), (.02, .20)], ft(c + side * sg_ * .15 * F), side * sg_, CHROME, RD)
    lathe("reel_spool", [(-.15, .19), (-.12, .19), (-.10, .135), (0, .15), (.10, .135), (.12, .19), (.15, .19)], ft(c), side, GOLD, RD); lathe("reel_line", [(-.115, .13), (-.09, .165), (0, .172), (.09, .165), (.115, .13)], ft(c), side, LINE, RD); k = c + side * .27 * F; e = k + (d * .16 + up * .12) * F; tube("reel_crank", [c + side * .2 * F, k, e], .018, CHROME, RD); tube("reel_knob", [e, e + side * .13 * F], .038, BK, RD); tube("reel_foot", [b + (d * 1.25 + up * .05) * F, c], .035, CHROME, RD)
    ln = [c + up * .16 * F]
    for t in np.linspace(2.7, L, 6):
        p = pa(t); rr = .085 * (1 - .6 * (t - 2.7) / (L - 2.7)); q = p + up * (rr + .03) * F; tube("rod_guide", [q + (up * math.cos(a) + side * math.sin(a)) * rr * F for a in np.linspace(0, 6.3, 13)], .009, CHROME, RD); tube("rod_foot", [p - d * .07 * F, q - up * rr * F, p + d * .07 * F], .009, CHROME, RD); tube("rod_wrap", [p - d * .09 * F, p + d * .09 * F], .03, WRAP, RD); ln.append(q)
    tube("rod_line", ln + [b + (d * 2.0 + up * .09) * F], .0035, LINE, RD)
hz = bnd(O["rodholder.001"])[1][2]
for x, lean, L, sd in ((36.35, (.20, -.16, 1), 6.3, 1), (37.0, (.27, -.10, 1), 5.7, 2), (37.72, (.36, -.20, 1), 6.6, 3)):
    fishing_rod((x, -7.33, hz - .02), lean, L, sd); lathe("rod_cup", [(-.05, .13), (.02, .15), (.05, .13), (.05, .075), (-.3, .07)], (x, -7.33, hz), lean, CHROME, RD)

# ---------------- 4. lower deck, forward: two bunks, a desk, wet gear, twenty years of things ----------------
LD = col("LOWER_DECK")
for n in ("i_helm", "i_helmtop", "i_step1", "i_step2", "wh_mug_handle", "wh_tape_roll", "wh_tape_roll.001", "wh_tape_roll.002"):
    if n in O: hide(O[n])
FZ = 2.36; TICK = worn("ticking", (.55, .51, .42), (.36, .28, .18), 3, (.8, .95), .5, .8, .25, (9., (.10, .13, .22), "X"), 260); WOOL = worn("wool_navy", (.035, .05, .085), (.09, .09, .10), 5, (.9, 1), .45, .8, .6, (.42, (.36, .31, .22), "Y"), 330, True); PLAID = worn("wool_red", (.20, .035, .025), (.10, .03, .03), 5, (.9, 1), .4, .8, .6, (3.2, (.03, .035, .05), "X"), 330, True); LINEN = worn("linen", (.50, .47, .39), (.36, .30, .21), 3, (.85, 1), .45, .8, .3, None, 300); OIL = worn("oilskin", (.62, .36, .02), (.30, .17, .03), 6, (.25, .6), .5, .8, .2); TOWEL = worn("towel", (.45, .50, .48), (.33, .32, .27), 4, (.95, 1), .4, .8, .8, (2.4, (.12, .22, .28), "Y"), 420, True); DENIM = worn("workshirt", (.09, .12, .17), (.17, .19, .22), 4, (.85, 1), .4, .75, .4, None, 380); CURT = worn("curtain", (.33, .30, .17), (.22, .17, .09), 3, (.85, 1), .45, .8, .3, (1.6, (.40, .22, .08), "X"), 300, True); CANVAS = worn("canvas", (.17, .19, .11), (.27, .25, .17), 5, (.85, 1), .45, .75, .5, None, 340)
bx0, bx1, by0, by1 = 12.98, 15.25, -1.95, 5.62
for z in (3.45, 5.72):                                    # deck of each bunk, lee board, end board
    soft("bunk_base", (bx0, by0, z - .16), (bx1, by1, z), .03, WORN, LD, seed=z); soft("bunk_lee", (bx1 - .06, by0 - .05, z - .20), (bx1 + .07, by1, z + .42), .045, WD, LD, uv=4, seed=z + 1); soft("bunk_end", (bx0, by0 - .09, z - .2), (bx1, by0 + .02, z + .42), .045, WD, LD, uv=4, seed=z + 2)
for x, y in ((bx1 + .02, by0 - .03), (bx1 + .02, 1.55), (bx1 + .02, by1 - .08)): soft("bunk_post", (x - .10, y - .10, FZ), (x + .10, y + .10, 6.9), .04, CREAM, LD, uv=3, seed=y)
for k, y in enumerate((-1.75, 1.72)):                      # drawers under the lower bunk
    for j, z in enumerate((2.42, 2.86)): a = .03 * (k + j); soft("drawer", (bx1 - .09 + a, y, z), (bx1 + .03 + a, y + 3.15, z + .40), .03, TEAL, LD, uv=5, seed=k + j * 2.); tube("drawer_pull", [P(bx1 + .03 + a, y + 1.3, z + .22), P(bx1 + .11 + a, y + 1.36, z + .22), P(bx1 + .11 + a, y + 1.79, z + .22), P(bx1 + .03 + a, y + 1.85, z + .22)], .02, CHROME, LD)
m1 = soft("mattress_low", (bx0 + .03, by0 + .06, 3.45), (bx1 - .08, by1 - .03, 3.93), .16, TICK, LD, .09, 26, 1.0, 1.); m2 = soft("mattress_top", (bx0 + .03, by0 + .06, 5.72), (bx1 - .08, by1 - .03, 6.14), .15, TICK, LD, .08, 26, 1.0, 2.)
def lump(L):                                              # what lies under a blanket and gives it its folds
    r = []
    for x, y, z, a, b, c, yw in L: me = D.meshes.new("lump"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); bm.to_mesh(me); bm.free(); o = O.new("lump", me); o.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(math.radians(yw), 4, "Z") @ Matrix.Diagonal((a * F, b * F, c * F, 1)); r.append(o)
    return r
def unlump(L): [O.remove(o) for o in L]
q = lump([(14.0, .6, 4.0, .35, .7, .22, 15), (14.3, -.7, 3.95, .3, .5, .25, -30), (13.8, 1.9, 3.95, .5, .3, .2, 20)]); drape("blanket_low", 3.0, 4.4, (14.35, .55, 4.75), WOOL, LD, [m1, O["v14_bunk_lee"], *q], yaw=9, seed=4, frames=48); unlump(q)
q = lump([(14.0, 3.3, 6.25, .5, .3, .3, 10), (14.4, 2.6, 6.2, .3, .5, .28, 60), (13.7, 2.3, 6.2, .3, .2, .3, 0)]); drape("blanket_top", 2.6, 3.0, (14.4, 2.75, 6.95), PLAID, LD, [m2, O["v14_bunk_lee.001"], *q], yaw=-14, seed=7, frames=48); unlump(q)
drape("sheet", 2.2, 2.4, (14.0, 3.7, 4.5), LINEN, LD, [m1], yaw=12, seed=9, frames=40, thick=.005)
soft("pillow", (13.15, 4.15, 3.93), (14.75, 5.5, 4.40), .23, LINEN, LD, .12, 14, 1., 5.); soft("pillow2", (13.3, 4.35, 4.28), (14.6, 5.52, 4.68), .19, TICK, LD, .14, 14, 1., 6.)
# curtain on a wire, pushed to one end
v, uv = [], []; n = 90
for j in range(15):
    for i in range(n): t = i / (n - 1); z = 5.50 - j / 14 * 1.95; y = 3.55 + t * 1.95; x = bx1 + .13 + (.07 + .035 * j / 14) * math.sin(t * 52 + .5 * math.sin(j * .3)) + .02 * math.sin(t * 17 + j); v.append(P(x, y, z)); uv.append((t * 4.5, -j / 14 * 1.95))
c_ = newmesh("bunk_curtain", v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(14) for i in range(n - 1)], CURT, uv); C.objects.unlink(c_); LD.objects.link(c_); tube("curtain_wire", [P(bx1 + .13, by0, 5.53), P(bx1 + .13, 2, 5.50), P(bx1 + .13, by1, 5.53)], .012, CHROME, LD)
scan("vintage_suitcase", 14.0, 4.95, 6.16, 84, .9, coll=LD); dup("prop_life_life_jacket", 13.75, .9, 6.14, 6, .82, (0, 84), LD); soft("folded_blanket", (13.3, -1.7, 6.13), (14.9, -.8, 6.48), .12, CANVAS, LD, .06, 12, 1., 3.)
# the desk on the port side, under the shelf
dz_ = 4.86; soft("desk_top", (14.55, -5.82, dz_ - .13), (17.55, -4.15, dz_), .035, WORN, LD, seed=8); soft("desk_edge", (14.52, -4.20, dz_ - .20), (17.55, -4.10, dz_ + .10), .04, WD, LD, uv=4, seed=9); soft("desk_leg", (14.62, -4.42, FZ), (14.82, -4.22, dz_ - .1), .04, CREAM, LD); soft("desk_side", (16.2, -5.8, FZ), (17.5, -4.25, dz_ - .14), .04, TEAL, LD, uv=5); soft("desk_door", (16.3, -4.28, FZ + .15), (17.4, -4.20, dz_ - .32), .035, TEAL, LD, uv=5, seed=4); tube("desk_pull", [P(16.45, -4.2, 3.7), P(16.45, -4.12, 3.68), P(16.45, -4.12, 3.45), P(16.45, -4.2, 3.43)], .02, CHROME, LD)
RAD = scan("vintage_radio_transceiver", 16.75, -5.25, dz_, 0, .9, coll=LD); LAMP = scan("vintage_oil_lamp", 15.05, -5.35, dz_, 20, 1., coll=LD); CLK = scan("alarm_clock_01", 15.75, -4.75, dz_, 170, 1., coll=LD); scan("round_spectacles", 15.55, -4.45, dz_ + .02, 200, 1., coll=LD); scan("binder_notebook", 15.45, -5.0, dz_ + .01, 24, 1., coll=LD)
soft("shelf_port", (14.6, -5.85, 6.55), (17.5, -5.05, 6.65), .03, WORN, LD, seed=5); tube("shelf_rail", [P(14.62, -5.08, 6.65), P(14.62, -5.06, 6.85), P(17.48, -5.06, 6.85), P(17.48, -5.08, 6.65)], .022, CHROME, LD); scan("book_encyclopedia_set_01", 15.35, -5.45, 6.66, 180, .85, coll=LD); scan("wine_bottles_01", 16.55, -5.45, 6.66, 0, .8, coll=LD); dup("prop_life_can_rusted", 17.2, -5.4, 6.66, 0, .8, coll=LD)
dup("prop_life_metal_toolbox", 15.4, -5.0, FZ, 5, 1, coll=LD); dup("prop_life_plastic_crate_02_bow0", 15.35, -5.1, 3.55, 92, .85, coll=LD)
# starboard corner by the door: television on a shelf, boxes, bucket
TV = O["prop_crt_tv"]; a, b = bnd(TV); soft("tv_shelf", (16.35, 4.35, a[2] - .10), (17.6, 5.82, a[2]), .03, WORN, LD); soft("tv_bracket", (16.9, 5.55, a[2] - .8), (17.05, 5.8, a[2] - .08), .04, CREAM, LD); O["prop_meter_box"].location.y += -.62 * F * 0
for k, (x, y, z, yw, s) in enumerate(((16.75, 5.0, FZ, 8, .9), (16.7, 5.05, 3.62, -12, .75))): scan("cardboard_box_01", x, y, z, yw, s, coll=LD) if not k else dup("v14_cardboard_box_01", x, y, z, yw, s, coll=LD)
# wet gear on the bulkhead, forward face
HK = 17.5
for y in (-3.3, -2.35, -1.45, -.6): lathe("hook_plate", [(0, .09), (.03, .09), (.04, .02)], (HK + .1, y, 7.55), (-1, 0, 0), CHROME, LD, 16); tube("hook", [P(HK + .08, y, 7.55), P(HK - .12, y, 7.50), P(HK - .20, y, 7.58), P(HK - .20, y, 7.68)], .022, CHROME, LD)
wall_ = soft("simwall", (HK + .02, -6, 2.4), (HK + .10, 1.6, 8.6), .01, WORN, LD); hide(wall_)
for nm, m, y, w_, l_, sd in (("oilskin", OIL, -3.3, 2.0, 3.5, 1), ("workshirt", DENIM, -2.35, 1.7, 2.7, 2), ("oilskin2", OIL, -1.45, 1.8, 3.1, 3), ("towel", TOWEL, -.6, 1.5, 2.9, 5)):
    drape(nm, w_, l_, (HK - .17, y, 7.66), m, LD, [wall_], [(0, .12)], 60, .085, vertical=(-.25, .97), seed=sd, shrink=0., thick=.01 if m != OIL else .014)
dup("prop_life_rubber_boots", 16.75, -3.0, FZ, 80, 1, coll=LD); soft("rug", (15.6, -2.2, FZ - .01), (17.3, 1.3, FZ + .045), .02, PLAID, LD, .03, 14, 1.2, 9.); MB = scan("medical_box", 0, 0, 0, 0, .8, coll=LD); MB.rotation_mode = "QUATERNION"; MB.rotation_quaternion = (Matrix.Rotation(-math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "Z")).to_quaternion(); bpy.context.view_layer.update(); a, b = bnd(MB); MB.location += Vector((HK + .10 - b[0], .75 - (a[1] + b[1]) / 2, 5.75 - (a[2] + b[2]) / 2)) * F
def paper(name, img, y, z, w_, h_, x=HK + .06, rot=0, side=0):
    """chart or picture pinned to the bulkhead (side 0) or the port wall (side 1), corners lifting"""
    im = next((m for m in D.materials if m.use_nodes and any(n.type == "TEX_IMAGE" and n.image and n.image.name.startswith(img) for n in m.node_tree.nodes)), None); v, uv = [], []; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for j in range(9):
        for i in range(9): u, q = (i / 8 - .5) * w_, (j / 8 - .5) * h_; l = .02 + .10 * (abs(i / 4 - 1) * abs(j / 4 - 1)) ** 3 * (.4 + mnoise.noise(Vector((i * .3, j * .4, y)))); a_, b_ = u * c - q * s, u * s + q * c; v.append(P(x - l, y + a_, z + b_) if not side else P(x + a_, -5.80 + l, z + b_)); uv.append((i / 8 if not side else i / 8, j / 8))
    o = newmesh(name, v, [[j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i] for j in range(8) for i in range(8)], im or LINEN, uv); C.objects.unlink(o); LD.objects.link(o)
    if (o.data.polygons[0].normal.x > 0) if not side else (o.data.polygons[0].normal.y < 0): o.data.flip_normals()
    return o
paper("ld_chart", "chart_a", .55, 7.35, 1.9, 1.35, rot=2); paper("ld_tide", "tide_strip", -4.55, 6.6, .55, 1.6, rot=-3); paper("ld_chart2", "chart_c", 0, 5.75, 1.5, 1.05, x=16.1, rot=-2, side=1); paper("ld_poster", "poster", 0, 7.7, .8, 1.05, x=15.0, rot=3, side=1)
FL = scan("mounted_fluorescent_lights", 16.4, -1.2, 8.35, 0, .55, coll=LD); a, b = bnd(FL); FL.location.z += (8.78 - b[2]) * F
SC = scan("industrial_wall_sconce", 14.1, 5.45, 5.0, 180, .75, coll=LD); a, b = bnd(SC); SC.location.y += (5.74 - b[1]) * F
# the forepeak below: berth buried under gear
fpk = soft("fpk_mattress", (3.7, -3.2, 1.80), (8.5, 3.2, 2.20), .16, TICK, LD, .10, 26, 1., 11.); q = lump([(6.5, 1.0, 2.25, .7, .25, .35, 35), (7.4, -.8, 2.2, .25, .7, .3, 20), (6.2, -.3, 2.2, .3, .25, .4, 0), (7.6, .9, 2.2, .2, .4, .35, -30)]); drape("fpk_blanket", 3.4, 4.0, (7.2, .3, 3.2), CANVAS, LD, [fpk, *q], yaw=20, seed=12, frames=48, res=.11); unlump(q)
for n_, x, y, z, yw, k, tl in (("prop_life_life_jacket", 5.6, -1.9, 2.25, 40, 1, (0, 84)), ("prop_life_plastic_crate_02_bow0", 6.4, 2.2, 2.25, 20, 1, (0, 0)), ("prop_life_metal_jerrycan", 9.5, 3.2, -.05, 10, 1, (0, 0)), ("prop_life_lifebuoy", 4.6, .4, 2.25, 0, 1, (0, 82)), ("prop_bucket", 10.2, 2.6, -.05, 30, 1, (0, 0)), ("prop_life_propane_tank", 9.3, -3.2, -.05, 0, .9, (0, 0)), ("v14_cardboard_box_01", 10.9, 3.2, -.05, 15, 1, (0, 0))): dup(n_, x, y, z, yw, k, tl, LD)

# ---------------- 5. everything that can shine at night: the thing glows, and an area light sits on it ----------------
NL = D.collections.new("NIGHT_LIGHTS"); NS = {}
def area(name, at, d, size, c, w, spread=180, shape="RECTANGLE", par=None):
    l = D.lights.new("NL_" + name, "AREA"); l.shape = shape; l.size = size[0] * F; l.size_y = size[1] * F; l.color = c; l.energy = w; l.spread = math.radians(spread); o = O.new("NL_" + name, l); NL.objects.link(o); o.matrix_world = Matrix.Translation(P(*at)) @ Vector(d).to_track_quat("-Z", "Y").to_matrix().to_4x4(); o.visible_camera = False
    if par: bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = par; o.matrix_parent_inverse = par.matrix_world.inverted(); o.matrix_world = mw
    return o
def glow(root, spots):
    """lights up the screens and lamps already painted in a prop's texture: each spot is an empty that travels with the prop"""
    for o in tree(root):
        if o.type != "MESH": continue
        m = o.data.materials[0].copy(); o.data.materials[0] = m; nt = m.node_tree; N, K = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); cs = b.inputs["Base Color"].links[0].from_socket; tot = None
        for k, (c, h, st) in enumerate(spots):
            e = O.new("glow_%s_%d" % (root.name, k), None); e.empty_display_type = "CUBE"; e.empty_display_size = 1; root.users_collection[0].objects.link(e); e.matrix_world = Matrix.Translation(P(*c)) @ Matrix.Diagonal((h[0] * F, h[1] * F, h[2] * F, 1)); bpy.context.view_layer.update(); mw = e.matrix_world.copy(); e.parent = root; e.matrix_parent_inverse = root.matrix_world.inverted(); e.matrix_world = mw; e.hide_render = True
            tc = N.new("ShaderNodeTexCoord"); tc.object = e; ab = N.new("ShaderNodeVectorMath"); ab.operation = "ABSOLUTE"; K.new(tc.outputs["Object"], ab.inputs[0]); sx = N.new("ShaderNodeSeparateXYZ"); K.new(ab.outputs[0], sx.inputs[0]); q = None
            for i in range(3): lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 1; K.new(sx.outputs[i], lt.inputs[0]); q = lt.outputs[0] if q is None else (lambda mu: (setattr(mu, "operation", "MULTIPLY"), K.new(q, mu.inputs[0]), K.new(lt.outputs[0], mu.inputs[1]), mu.outputs[0])[-1])(N.new("ShaderNodeMath"))
            mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = st; K.new(q, mu.inputs[0]); q = mu.outputs[0]
            if tot: ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; K.new(tot, ad.inputs[0]); K.new(q, ad.inputs[1]); q = ad.outputs[0]
            tot = q
        K.new(cs, b.inputs["Emission Color"]); K.new(tot, b.inputs["Emission Strength"])
RED, AMB, GRN, WRM, WHT, CYN = (1, .05, .02), (1, .42, .05), (.08, 1, .25), (1, .62, .28), (1, .93, .82), (.45, .85, 1)
# wheelhouse: plotter, sounder, radios, gauge, bulb, dome
a, b = bnd(O["prop_chart_plotter"]); cy, cz = (a[1] + b[1]) / 2, (a[2] + b[2]) / 2; glow(O["prop_chart_plotter"], [((b[0] - .3, cy - .135, cz + .11), (.42, .285, .245), .75), ((b[0] - .3, cy + .378, cz - .097), (.42, .045, .032), 2)]); area("plotter_screen", (b[0] + .02, cy - .135, cz + .11), (1, 0, .05), (.55, .46), (.78, .92, .80), 1.6, par=O["prop_chart_plotter"]); area("plotter_power", (b[0] + .02, cy + .378, cz - .097), (1, 0, 0), (.09, .06), AMB, .03, par=O["prop_chart_plotter"])
def onobj(name, tag, n_, c, w, size=None, d=(1, 0, 0), off=.03):
    for o in [o for o in O if re.match(re.escape(n_) + r"(\.\d+)?$", o.name) and not o.hide_render]: a, b = bnd(o); p = [(a[i] + b[i]) / 2 for i in range(3)]; p[0] = b[0] + off if d[0] > 0 else p[0]; area(tag, p, d, size or (max(.03, b[1] - a[1]), max(.03, b[2] - a[2])), c, w)
onobj(0, "sounder_screen", "wh_snd_screen", (1, .36, .16), 1.8); onobj(0, "radio_dial", "wh_rad_dial", WRM, .10); onobj(0, "radio_led", "wh_rad_led", RED, .035); onobj(0, "vhf_led", "wh_vhf_led", GRN, .03); onobj(0, "gauge", "wh_gauge_face", AMB, .10)
for n_, e_ in (("wh_sounder", .75), ("wh_bulb", 3), ("wh_led_red", 2.5), ("wh_led_green", 1.6)):       # calm enough to keep their colour at night
    for m in D.materials:
        if re.match(n_ + r"(\.\d+)?$", m.name):
            for b in m.node_tree.nodes:
                if b.type == "BSDF_PRINCIPLED": b.inputs["Emission Strength"].default_value = e_
a, b = bnd(O["wh_bulb"]); area("wheelhouse_bulb", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - .02), (0, 0, -1), (.18, .18), WRM, 1.6, shape="DISK"); a, b = bnd(O["wh_dome"]); area("ceiling_dome", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - .03), (0, 0, -1), (.42, .42), WRM, 0.0, shape="DISK")       # dome is switched off (0 W): raise it to light the whole room
# the switch panel: a real board of lit buttons on the dash front, port of the wheel
PX_ = 17.60; PAN = worn("panel_grey", (.16, .17, .15), (.30, .22, .15), 9, (.35, .75), .62, .74); soft("panel", (PX_ - .05, -4.25, 10.75), (PX_ + .10, -2.12, 12.10), .04, PAN, C, uv=4)
LENS = {k: mat("lens_" + n, c, .25, 0, e) for k, n, c, e in ((RED, "red", (1, .03, .015), 1.6), (AMB, "amber", (1, .35, .02), 1.3), (GRN, "green", (.03, 1, .15), .9), (WHT, "white", (1, .92, .8), 5), (WRM, "warm", (1, .6, .25), 4))}; DEAD = mat("lens_dead", (.10, .012, .008), .3)
for y in (-4.17, -2.20):
    for z in (10.83, 12.02): lathe("pbolt", [(0, .04), (.02, .04), (.03, .001)], (PX_ + .10, y, z), (1, 0, 0), CHROME, C, 12)
k = 0
for j, (z, L) in enumerate(((11.78, (("B", RED), ("B", RED), ("R", AMB), ("R", AMB), ("R", GRN), ("R", GRN))), (11.42, (("R", RED), ("R", RED), ("R", None), ("R", GRN), ("R", RED), ("B", AMB))), (11.06, (("T", RED), ("T", GRN), ("T", None), ("T", GRN), ("T", RED), ("T", None))))):
    for i, (t, c) in enumerate(L):
        y = -4.0 + i * .33; m = LENS[c] if c else DEAD; k += 1
        if t == "B": soft("btn", (PX_ + .07, y - .10, z - .085), (PX_ + .15, y + .10, z + .085), .02, m, C); s_ = (.18, .15); x = PX_ + .17
        else:
            r_ = .048 if t == "R" else .026; zz = z if t == "R" else z + .14; lathe("btn_ring", [(0, r_ * 1.7), (.03, r_ * 1.6), (.035, r_)], (PX_ + .10, y, zz), (1, 0, 0), CHROME, C, 20); lathe("btn", [(0, r_), (.035, r_ * .95), (.055, r_ * .6), (.06, .001)], (PX_ + .11, y, zz), (1, 0, 0), m, C, 20); s_ = (r_ * 1.8,) * 2; x = PX_ + .19
            if t == "T": up_ = 1 if c else -1; lathe("sw_nut", [(0, .05), (.03, .05), (.035, .025)], (PX_ + .10, y, z - .02), (1, 0, 0), CHROME, C, 6); tube("sw_lever", [P(PX_ + .12, y, z - .02), P(PX_ + .24, y, z - .02 + up_ * .07)], .018, CHROME, C)
        if t != "B": soft("sw_tag", (PX_ + .095, y - .11, z - .165), (PX_ + .108, y + .11, z - .115), .004, LINEN, C)
        if c: area("button_%02d" % k, (x, y, z if t != "T" else z + .14), (1, 0, 0), s_, c, .11 if t == "B" else .035)
# running lights
for sg_, c, n in ((-1, (1, .04, .02), "nav_port_red"), (1, (.03, 1, .30), "nav_stbd_green")):
    p, q = M(sg_ * 6.62, 12.68, .26), M(sg_ * 6.62, 12.68, 1.3); area(n, ft(p), q - p, (.22, .34), c, 3.0)
    o = [o for o in O if o.name.startswith("wh_navlens13")][0 if sg_ > 0 else 1]; m = o.data.materials[0]; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 5
x, y = 24.6, 0; z = tz(x, y); tube("anchor_post", [P(x, y, z - .05), P(x, y, z + 1.5)], .05, ST, C); lathe("anchor_lens", [(0, .10), (.03, .125), (.26, .125), (.30, .10), (.33, .001)], (x, y, z + 1.5), (0, 0, 1), LENS[WHT], C)
for k, d in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): area("anchor_light_%d" % k, (x + d[0] * .16, y + d[1] * .16, z + 1.66), d, (.2, .24), WHT, 1.2)
h = None; st = bnd(O["transom"])[1] if "transom" in O else [47.9, 0, 4.2]; sx_ = st[0]; sz_ = st[2]; lathe("stern_lamp", [(0, .13), (.05, .14), (.07, .10), (.13, .09), (.17, .001)], (sx_ - .1, 2.6, sz_ + .02), (0, 0, 1), LENS[WHT], C); area("stern_white", (sx_ + .06, 2.6, sz_ + .12), (1, 0, -.1), (.18, .12), WHT, 1.6)
# deck lamps: the caged lamp over the cockpit, and a floodlight on the roof edge
def bulbof(n): o = O[n]; a, b = bnd(o); return a, b
a, b = bulbof("prop_life_caged_hanging_light_ck"); print("CAGE", a, b); area("cockpit_caged_lamp", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - .05), (.25, 0, -1), (.35, .35), WRM, 7, shape="DISK")
FLD = scan("security_light", 31.05, -4.6, 7.0, 0, .9, coll=C); a, b = bnd(FLD); print("FLOOD", a, b); area("cockpit_flood", (b[0] + .05, -4.6, (a[2] + b[2]) / 2), (1, .25, -.55), (.5, .25), WHT, 22, 130)
a, b = bnd(O["prop_searchlight"]); area("searchlight", (a[0] - .03, (a[1] + b[1]) / 2, a[2] + (b[2] - a[2]) * .68), (-1, 0, -.06), (.55, .55), WHT, 60, 14, "DISK", O["prop_searchlight"]); O["NL_searchlight"].hide_render = O["NL_searchlight"].hide_viewport = True       # off until the shot needs it
# lower deck
a, b = bnd(O["prop_receiver"]); cx, cz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2; glow(O["prop_receiver"], [((cx - .122, a[1] + .2, cz - .115), (.165, .3, .14), .8), ((cx + .18, a[1] + .2, cz + .008), (.055, .3, .032), 1.6)]); area("receiver_screen", (cx - .122, a[1] - .03, cz - .115), (0, -1, .1), (.31, .27), (.35, .95, .95), 1.0, par=O["prop_receiver"])
a, b = bnd(O["prop_radio_stack"]); cx, cz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2; sp = [(-.331, .134, .024, .028, RED, .05), (-.331, .037, .015, .015, RED, .02), (.272, .035, .015, .015, RED, .02), (-.333, -.093, .015, .015, AMB, .02), (.286, -.203, .036, .036, RED, .06), (.085, -.201, .105, .016, WRM, .08)]; glow(O["prop_radio_stack"], [((cx + dx, a[1] + .1, cz + dz), (w_, .25, h_), 6) for dx, dz, w_, h_, _, _ in sp]); [area("salon_radio_%d" % k, (cx + dx, a[1] - .03, cz + dz), (0, -1, 0), (w_ * 2, h_ * 2), c, e) for k, (dx, dz, w_, h_, c, e) in enumerate(sp)]
a, b = bnd(O["prop_meter_box"]); cy, cz = (a[1] + b[1]) / 2, (a[2] + b[2]) / 2; glow(O["prop_meter_box"], [((a[0] + .1, cy + .01, cz + .174), (.3, .088, .042), 7)]); area("meter_digits", (a[0] - .03, cy + .01, cz + .174), (-1, 0, 0), (.17, .08), RED, .12)
a, b = bnd(LAMP); FLM = lathe("oil_flame", [(0, .001), (.02, .022), (.06, .03), (.12, .016), (.17, .001)], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] + (b[2] - a[2]) * .50), (0, 0, 1), LENS[WRM], LD, 14); area("oil_lamp", ((a[0] + b[0]) / 2 + .1, (a[1] + b[1]) / 2 + .32, a[2] + (b[2] - a[2]) * .55), (.3, 1, -.1), (.16, .3), (1, .50, .18), 1.0)
a, b = bnd(RAD); print("RAD", a, b); area("desk_radio_dial", ((a[0] + b[0]) / 2, b[1] + .03, a[2] + (b[2] - a[2]) * .65), (0, 1, 0), ((b[0] - a[0]) * .4, .12), WRM, .12)
a, b = bnd(FL); area("lower_fluorescent", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - .03), (0, 0, -1), (b[0] - a[0], b[1] - a[1]), (.80, 1, .84), 1.7); a, b = bnd(SC); print("SCONCE", a, b); area("bunk_lamp", ((a[0] + b[0]) / 2, a[1] - .03, a[2] + .03), (0, -.5, -1), (.25, .25), WRM, 2.2, shape="DISK")
a, b = bnd(TV); print("TV", a, b); area("television", ((a[0] + b[0]) / 2, a[1] - .04, (a[2] + b[2]) / 2 - .05), (0, -1, -.15), (.42, .36), (.55, .75, 1), 1.1)
a, b = bnd(O["prop_ceiling_lamp"]); area("salon_ceiling_lamp", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - .03), (0, -.3, -1), (.45, .45), WRM, 5, shape="DISK"); area("dinette_lamp", (26.7, 2.6, 8.5), (0, 0, -1), (.35, .35), WRM, 2.5, shape="DISK"); area("forepeak_lamp", (8.8, 0, 5.75), (0, 0, -1), (.35, .35), WRM, 2.5, shape="DISK")
for n, (x, y, z) in (("dinette", (26.7, 2.6, 8.80)), ("forepeak", (8.8, 0, 6.02))): lathe(n + "_lamp_base", [(0, .20), (.05, .20), (.07, .17)], (x, y, z), (0, 0, -1), CHROME, LD); lathe(n + "_lamp_glass", [(.05, .165), (.13, .15), (.19, .10), (.21, .001)], (x, y, z), (0, 0, -1), LENS[WRM], LD)
a, b = bnd(O["prop_handheld_radio"]); area("handheld_led", (a[0] - .03, (a[1] + b[1]) / 2, a[2] + .5), (-1, 0, 0), (.04, .04), RED, .02); lathe("handheld_led", [(0, .013), (.012, .010), (.016, .001)], (a[0] + .01, (a[1] + b[1]) / 2, a[2] + .53), (-1, 0, 0), LENS[RED], LD, 10)
a, b = bnd(O["epirb"]); area("epirb_strobe", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2] + .04), (0, 0, 1), (.12, .12), WHT, 0., shape="DISK")                      # 0 W: key it for the strobe

# ---------------- 6. day only, night only, cameras ----------------
DAY = col("DAY_ONLY")
for o in list(O):
    if (o.name.startswith(("i_portlight", "whl_", "port_glow")) or (o.type == "LIGHT" and not o.name.startswith("NL_"))) and o.name in S.objects:
        for c in list(o.users_collection): c.objects.unlink(o)
        DAY.objects.link(o)
NG = mat("night_glass", (.004, .006, .010), .06)
for o in [o for o in DAY.objects if o.name.startswith("i_portlight")]:                         # at night the round windows are black glass
    c = o.copy(); c.data = o.data.copy(); c.data.materials.clear(); c.data.materials.append(NG); c.name = "night_" + o.name; c.hide_render = c.hide_viewport = False; NL.objects.link(c)
wl = O["wheelhouse_lamp"]; wl.location = P(16.4, -1.2, 8.2); wl.data.energy = 34; CAM = D.collections["CAMERAS"]
def aim(c, loc, look, lens): c.location = P(*loc); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y"); c.data.lens = lens; c.data.dof.use_dof = False; c.data.clip_start = .03; c.data.shift_x = c.data.shift_y = 0
def cam(name, ref, loc, look, lens, day, night, res=(1344, 563)):
    r = O[ref]; c = O.get("cam_" + name) or O.new("cam_" + name, r.data.copy())
    if c.name not in CAM.objects: CAM.objects.link(c)
    for h, s in ((c, r), (c.data, r.data)):
        for k in s.keys():
            if not k.startswith("_") and k != "cycles": h[k] = s[k]
    c["exposure"] = day; c["night"] = night; c["res"] = res; aim(c, loc, look, lens); return c
W_ = "cam_wheelhouse"; I_ = "cam_salon_reverse"
cam("frame14", W_, (21.3, 4.7, 13.95), (17.4, -3.6, 12.9), 23, .6, 3.0); cam("frame16", W_, (18.05, 3.3, 13.95), (20.3, -4.5, 13.25), 20, .6, 3.0)      # both frames happen in the wheelhouse, which is upstairs now
cam("bunks", I_, (16.45, -4.3, 6.35), (14.25, 2.2, 4.7), 17, 1.25, 3.0); cam("desk", I_, (16.25, 3.0, 7.2), (16.05, -5.0, 5.0), 19, 1.25, 3.0); cam("forepeak", I_, (12.3, -3.3, 4.6), (6.2, .8, 1.9), 18, 1.6, 3.4); cam("coaming", "cam_nose", (3.5, -8.5, 12.6), (16.2, -.5, 11.4), 45, .55, 3.0, (1344, 756)); cam("panel", W_, (20.6, -2.2, 12.6), (17.5, -2.6, 12.2), 30, .7, 2.6)
for n, e in (("wheelhouse", 3.0), ("flybridge_aft", 3.0), ("flybridge", 3.2), ("ext_bow", 4.2), ("ext_quarter", 4.2), ("ext_ref", 4.2), ("nose", 3.4), ("frame06", 2.6), ("frame17", 2.8), ("salon_reverse", 2.8), ("cockpit", 3.0), ("chart_table", 3.0), ("wheelhouse_stbd", 3.0)): O["cam_" + n]["night"] = e

nw = D.worlds.new("v14_night"); nw.use_nodes = True; nt = nw.node_tree; N, K = nt.nodes, nt.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sx.inputs[0]); r = N.new("ShaderNodeValToRGB"); K.new(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements       # after sunset: a last red line aft to port, as in frames 14 and 16
e[0].position = 0; e[0].color = (.012, .012, .016, 1); e[1].position = 1; e[1].color = (.006, .011, .026, 1); q = e.new(.10); q.color = (.017, .021, .034, 1); q = e.new(.35); q.color = (.011, .018, .037, 1)
r2 = N.new("ShaderNodeValToRGB"); K.new(sx.outputs[2], r2.inputs[0]); e = r2.color_ramp.elements; e[0].position = .0; e[0].color = (.16, .030, .010, 1); e[1].position = .20; e[1].color = (0, 0, 0, 1); q = e.new(.06); q.color = (.085, .024, .016, 1)
dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (.55, -.83, 0); K.new(tc.outputs["Generated"], dt.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .1; mr.inputs["From Max"].default_value = 1.; K.new(dt.outputs["Value"], mr.inputs["Value"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"; K.new(mr.outputs[0], mx.inputs[0]); K.new(r.outputs[0], mx.inputs[6]); K.new(r2.outputs[0], mx.inputs[7]); K.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .22
NT = S.copy(); NT.name = "NIGHT"; NT.world = nw
for c in (DAY, D.collections["LIGHTS"]):
    if c.name in NT.collection.children: NT.collection.children.unlink(c)
NT.collection.children.link(NL); NT.camera = O["cam_frame14"]; NT.view_settings.exposure = 3.0; S.camera = O["cam_wheelhouse"]
print("NIGHT", len(NL.objects), [c.name for c in NT.collection.children], [o.name for o in NT.objects if o.type == "LIGHT" and not o.name.startswith("NL_")])

# ---------------- 7. save under 95 MB ----------------
import hashlib
one, saved = {}, 0                                        # identical copies of a mesh become one shared mesh: nothing changes on screen
for me in list(D.meshes):
    if len(me.vertices) < 300 or me.shape_keys: continue
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); h = hashlib.md5(a.tobytes()); l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l); h.update(l.tobytes())
    for u in me.uv_layers: q = np.empty(len(me.loops) * 2, np.float32); u.data.foreach_get("uv", q); h.update(q.tobytes())
    k = (h.hexdigest(), tuple(re.sub(r"\.\d+$", "", m.name) if m else "" for m in me.materials))
    if k in one: me.user_remap(one[k]); saved += len(me.vertices); D.meshes.remove(me)
    else: one[k] = me
print("SHARED verts", saved)
tmp = os.path.join(ROOT, "_local", "v14_slim"); os.makedirs(tmp, exist_ok=True)
for i, im in enumerate(list(D.images)):
    lim = im.get("v14_scan") or (512 if im.name.startswith("ORM_") else 640 if im.name.startswith("NormalGL_") else 0)
    if lim and im.users and im.size[0] > lim: im.scale(lim, max(1, int(im.size[1] * lim / im.size[0]))); im.filepath_raw = os.path.join(tmp, "t%03d.jpg" % i); im.file_format = "JPEG"; im.save(quality=82); (im.packed_file and im.unpack(method="REMOVE")); im.filepath = im.filepath_raw; im.reload()
bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v14_work.blend"))
else:
    bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None; bpy.ops.file.pack_all(); os.makedirs(os.path.join(ROOT, "v14"), exist_ok=True); f = os.path.join(ROOT, "v14", "miss_alma_boat_v14.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v14")
