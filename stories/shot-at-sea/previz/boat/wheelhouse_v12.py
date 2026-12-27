"""Miss Alma v12: the wheelhouse goes up on the flybridge, where the captain drives (Leonard, 2026-12-27; top deck for driving,
lower deck for dining and sleeping). Opens the v11 blend, lifts the whole room as one piece, closes it with an outside skin,
glass and frames under the existing hardtop, open aft. The old open console is hidden, never deleted.
Run: blender -b v11/miss_alma_boat_v11.blend -P wheelhouse_v12.py -- <boat_dir> [nosave]"""
import bpy, bmesh, sys, os, re
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; F = .3048; D, S = bpy.data, bpy.context.scene
DX, DZ = 2.85, 6.55                                       # feet: from the deckhouse to the flybridge
P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); C = D.collections["WHEELHOUSE"]; T = Vector((DX * F, 0, DZ * F)); O = D.objects
def hide(o): o.hide_render = o.hide_viewport = True
def tree(r): return [r] + list(r.children_recursive)
def box_of(objs):
    q = [o.matrix_world @ Vector(c) for o in objs if o.type in ("MESH", "CURVE") for c in o.bound_box]
    return (Vector([min(v[i] for v in q) for i in range(3)]), Vector([max(v[i] for v in q) for i in range(3)])) if q else None
ft = lambda v: (v.x / F + 24, v.y / F, v.z / F)
bpy.context.view_layer.update()

# ---------------- 1. what goes up: the wheelhouse collection, its props, lights and cameras ----------------
up = {o for o in C.objects if not o.parent}
for r in [o for o in O if o.type == "EMPTY" and not o.parent]:
    b = box_of(tree(r))                                   # what hung on the bulkhead, and the can on the side deck, stay down
    if not b or any(k in r.name for k in ("wall_clock", "postcard", "picture_frame", "crt_tv", "meter_box", "jerrycan")): continue
    lo, hi = ft(b[0]), ft(b[1])
    if lo[0] > 12.2 and hi[0] < 17.9 and lo[2] > 2 and hi[2] < 8.95: up.add(r)
up |= {o for o in O if o.name.startswith("whl_") or o.name in ("cam_wheelhouse", "cam_chart_table", "cam_wheelhouse_stbd")}
print("UP", sorted(o.name for o in up if not o.name.startswith("wh_")))

# ---------------- 2. what it replaces: the open console, its low windscreen and what stood on it ----------------
old = re.compile(r"^(console|panel|gauge|gaugeface|fbwheel_\w+|lever|leverknob|glassplexi|plexiframe|plexipost|chairpost)(\.\d+)?$"); gone = []
for o in list(O):
    if old.match(o.name) or o.name in ("htpost", "htpost.003", "htbrace", "htbrace.002"): hide(o); gone.append(o.name)
for r in [o for o in O if o.type == "EMPTY" and not o.parent and o not in up]:
    b = box_of(tree(r))
    if not b: continue
    lo, hi = ft(b[0]), ft(b[1]); chair = "helm_chair" in r.name and lo[2] > 9
    if chair or (lo[2] > 11.5 and hi[2] < 13.5 and 15.4 < lo[0] and hi[0] < 18.3): [hide(o) for o in tree(r)]; gone.append(r.name)
print("HIDDEN", gone)
for o in up: o.matrix_world = Matrix.Translation(T) @ o.matrix_world
for n in ("i_helm", "i_helmtop"):                         # downstairs the old helm block stays as a plain counter
    if n in O: O[n].hide_render = O[n].hide_viewport = False

# ---------------- 3. close the room: trim to the raked front, outside skin, glass ----------------
bpy.context.view_layer.update()
xf = lambda z: 13.27 + (z - DZ - 7.0) * .44 + DX          # raked front, inside face
n_ = Vector((1, 0, -.44)).normalized()                    # into the room
def trim(o, off=0.):
    me = o.data = o.data.copy(); inv = o.matrix_world.inverted(); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ (P(xf(14), 0, 14) + n_ * off * F), plane_no=(inv.to_3x3() @ n_).normalized(), clear_inner=True); bm.to_mesh(me); bm.free()
WHITE = O["fbwall"].data.materials[0]; GL = O["glassplexi"].data.materials[0]
def copy(o, name, d, m=None):
    c = o.copy(); c.data = o.data.copy(); c.name = "wh_" + name; C.objects.link(c); c.matrix_world = Matrix.Translation(d * F) @ o.matrix_world
    if m: c.data.materials.clear(); c.data.materials.append(m)
    return c
def mirror(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = "wh_" + name; C.objects.link(c); c.matrix_world = Matrix.Scale(-1, 4, (0, 1, 0)) @ o.matrix_world; return c
side, sframe = O["wh_side_s"], O["wh_side_frame_s"]; hide(O["wh_side_p"]); hide(O["wh_side_frame_p"])
for o in (side, O["wh_ceiling"]): trim(o)
port, pframe = mirror(side, "side_port"), mirror(sframe, "side_frame_port")
out = -n_ * .13
copy(O["wh_front"], "skin_front", out, WHITE)
for s, w, f, k in ((1, side, sframe, "s"), (-1, port, pframe, "p")): copy(w, "skin_" + k, Vector((0, s * .12, 0)), WHITE); copy(f, "outframe_" + k, Vector((0, s * .16, 0)))
for k in range(3): copy(O["wh_fwd_frame_%d" % k], "outframe_f%d" % k, -n_ * .27)
def mesh(name, v, f, m):
    me = D.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(m); o = O.new("wh_" + name, me); C.objects.link(o); return o
def slab(name, p, d, m, bev=.03):
    """a sheet through p with thickness d, edges rounded"""
    n = len(p); o = mesh(name, p + [q + d for q in p], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], m)
    b = o.modifiers.new("b", "BEVEL"); b.width = bev * F; b.segments = 3; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    uv = o.data.uv_layers.new()
    for l in o.data.loops: q = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (q.y / F / 12 + .5, q.z / F / 12)
    return o
zt, zb = 12.46, 9.2                                       # skirt under the windows, over the round nose of the old coaming
slab("skirt", [P(xf(zt) - .16, -5.95, zt), P(xf(zt) - .16, 5.95, zt), P(xf(zb) - .16, 5.95, zb), P(xf(zb) - .16, -5.95, zb)], n_ * .1 * F, WHITE)
slab("sill", [P(xf(zt) - .30, -6.0, zt - .06), P(xf(zt) - .30, 6.0, zt - .06), P(xf(zt) + .02, 6.0, zt - .06), P(xf(zt) + .02, -6.0, zt - .06)], Vector((0, 0, .12 * F)), O["fbtrim"].data.materials[0], .05)
for s in (1, -1):
    y = s * 5.88; slab("corner", [P(xf(zb) - .2, y, zb), P(xf(15.38) - .2, y, 15.38), P(xf(15.38) + .16, y, 15.38), P(xf(zb) + .16, y, zb)], Vector((0, s * .16 * F, 0)), WHITE, .05)
    slab("aftpost", [P(20.28, s * 5.72, 9.2), P(20.28, s * 5.72, 15.38), P(20.52, s * 5.72, 15.38), P(20.52, s * 5.72, 9.2)], Vector((0, s * .26 * F, 0)), WHITE, .05)
g = lambda x0, z, y: P(xf(z) - .07, y, z)
mesh("glassF", [P(xf(12.6) - .07, -5.6, 12.6), P(xf(12.6) - .07, 5.6, 12.6), P(xf(15.2) - .07, 5.6, 15.2), P(xf(15.2) - .07, -5.6, 15.2)], [[0, 1, 2, 3]], GL)
for s in (1, -1): mesh("glassS", [P(16.35, s * 5.86, 12.3), P(20.0, s * 5.86, 12.3), P(20.0, s * 5.86, 14.4), P(16.35, s * 5.86, 14.4)], [[0, 1, 2, 3]], GL)
p0 = O["wh_dash_plank_0"]; b = box_of([p0]); hide(p0); q = O["wh_dash_plank_1"]   # the first plank ran through the front
c = copy(q, "dash_plank_front", Vector((-.55, 0, 0))); trim(c, .03)

# outside paint: one sheet per wall, laid out in feet so each drip hangs from its fitting
def paint(name):
    m = D.materials.new("wh_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(ROOT, "textures", "wheelhouse_v12", name + ".jpg"), check_existing=True); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 8; ge = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(ge.outputs["Position"], n.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .38; mr.inputs["To Max"].default_value = .8; nt.links.new(n.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .006; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m
def uvw(o, m, fn):
    o.data.materials.clear(); o.data.materials.append(m); uv = o.data.uv_layers.active or o.data.uv_layers.new()
    for p in o.data.polygons: p.material_index = 0
    for l in o.data.loops: uv.data[l.index].uv = fn(ft(o.matrix_world @ o.data.vertices[l.vertex_index].co))
bpy.context.view_layer.update(); m = paint("skin_front")
for n in ("wh_skirt", "wh_skin_front"): uvw(O[n], m, lambda q: ((q[1] + 6) / 12, (q[2] - 9.15) / 6.25))
uvw(O["wh_skin_s"], paint("skin_s"), lambda q: ((q[0] - 15.3) / 5.1, (q[2] - 8.9) / 6.5)); uvw(O["wh_skin_p"], paint("skin_p"), lambda q: ((20.4 - q[0]) / 5.1, (q[2] - 8.9) / 6.5))
# fittings: grab rail, belt, wipers, running lights, engine-room louvre
def rod(name, pts, r_, m):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r_ * F; cu.bevel_resolution = 4; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*P(*q), 1)
    cu.materials.append(m); o = O.new("wh_" + name, cu); C.objects.link(o); return o
ST, WD, BK = O["rail"].data.materials[0], O["fbtrim"].data.materials[0], D.materials["wh_black"] if "wh_black" in D.materials else next(m for m in D.materials if m.name.startswith("wh_") and "black" in m.name.lower())
fx = lambda z, d: xf(z) - .18 - d
rod("grabrail", [(fx(11.7, .02), -4.6, 11.55), (fx(11.75, .22), -4.5, 11.75)] + [(fx(11.75, .22), y, 11.75) for y in (-1.5, 1.5)] + [(fx(11.75, .22), 4.5, 11.75), (fx(11.7, .02), 4.6, 11.55)], .055, ST)
for y in (-1.5, 1.5): rod("grabpost", [(fx(11.55, 0), y, 11.55), (fx(11.75, .22), y, 11.75)], .045, ST)
slab("belt", [P(fx(10.1, .09), -6.0, 10.02), P(fx(10.1, .09), 6.0, 10.02), P(fx(10.1, .09), 6.0, 10.22), P(fx(10.1, .09), -6.0, 10.22)], n_ * .1 * F, WD, .03)
for k, y in enumerate((-3.62, 0, 3.62)):
    a = (-38, 24, 41)[k]; import math; e = (y + 1.15 * math.sin(math.radians(a)), 13.05 + 1.15 * math.cos(math.radians(a)) - .3); rod("wiper", [(fx(12.62, .12), y, 12.66), (fx(e[1], .14), e[0], e[1])], .02, BK); d = .42; rod("wiperblade", [(fx(e[1] - d, .12), e[0] - .1, e[1] - d), (fx(e[1] + d * .7, .12), e[0] + .1, e[1] + d * .7)], .028, BK)
for i in range(7): slab("louvre", [P(fx(10.5 + i * .11, .05), -4.6, 10.5 + i * .11), P(fx(10.5 + i * .11, .05), -3.2, 10.5 + i * .11), P(fx(10.56 + i * .11, 0), -3.2, 10.58 + i * .11), P(fx(10.56 + i * .11, 0), -4.6, 10.58 + i * .11)], n_ * .03 * F, ST, .008)
for s, rgb in ((1, (.02, .30, .08)), (-1, (.45, .015, .01))):       # green to starboard, red to port
    m = D.materials.new("wh_navlight"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = .15
    slab("navbox", [P(17.0, s * 5.95, 14.75), P(17.9, s * 5.95, 14.75), P(17.9, s * 5.95, 15.1), P(17.0, s * 5.95, 15.1)], Vector((0, s * .1 * F, 0)), BK, .02); slab("navlens", [P(17.08, s * 6.05, 14.8), P(17.4, s * 6.05, 14.8), P(17.4, s * 6.05, 15.05), P(17.08, s * 6.05, 15.05)], Vector((0, s * .13 * F, 0)), m, .06)

# ---------------- 4. cameras ----------------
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
cam("flybridge", (33.5, -13.5, 17.0), (20.3, .6, 11.9), 30, .62, (1344, 756)); cam("flybridge_aft", (30.3, -2.6, 14.2), (16, .8, 12.4), 24, .62, (1344, 563))
S.camera = O["cam_wheelhouse"]
bpy.context.preferences.filepaths.save_version = 0
if "nosave" not in A:                                     # keep the file under 95 MB: the big deck maps at jpeg 80
    tmp = os.path.join(ROOT, "_local", "v12_slim"); os.makedirs(tmp, exist_ok=True); S.render.image_settings.quality = 80
    for n in ("sole_1.jpg", "nonskid_1.jpg", "nonskid_2.jpg"):
        im = D.images.get(n)
        if im and im.packed_file: im.scale(int(im.size[0] * .8), int(im.size[1] * .8)); im.filepath_raw = os.path.join(tmp, n); im.file_format = "JPEG"; im.save(quality=80); im.unpack(method="REMOVE"); im.filepath = im.filepath_raw; im.reload()
    bpy.ops.file.pack_all()
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v12_work.blend"))
else:
    os.makedirs(os.path.join(ROOT, "v12"), exist_ok=True); f = os.path.join(ROOT, "v12", "miss_alma_boat_v12.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v12")
