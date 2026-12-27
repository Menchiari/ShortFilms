"""Miss Alma v16 (Leonard, 2026-12-27: "that captain's chair is a bit ruining everything. Figure out why"). The old seat was one
smooth generated lump, a cloudy noise for leather, no seams, no edges, tape as flat rectangles, and it stood taller than the wheel hub.
The new one follows lookbook/refs/wheelhouse_forward_v1.webp: a low, squared vinyl back with piping, a sewn top roll, split corners
with foam, steel brackets, blue and tan tape that wrinkles over the edge. Opens v15; the old seat is hidden, not deleted.
Run: blender -b v15/miss_alma_boat_v15.blend -P chair_v16.py -- <boat_dir> [nosave]"""
import bpy, bmesh, sys, os, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise as mn
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; T0 = time.time(); D = bpy.data; O = D.objects; F = .3048; P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); TEX = os.path.join(ROOT, "textures", "chair_v16")
S = D.scenes["Scene"]; bpy.context.window.scene = S; C = D.collections.new("HELM_SEAT"); S.collection.children.link(C); D.scenes["NIGHT"].collection.children.link(C); STEEL, RUST = D.materials["wh_grey_metal"], O["rail"].data.materials[0]
for o in list(O):                                         # the old seat and its tape
    if "helm_chair" in o.name:
        for q in [o] + list(o.children_recursive): q.hide_render = q.hide_viewport = True
    if o.name.startswith(("wh_tape_blue", "wh_tape_tan", "wh_chair")): o.hide_render = o.hide_viewport = True
def simple(n, c, r, m=0., bump=0., sc=300):
    M = D.materials.new("v16_" + n); M.use_nodes = True; t = M.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    if bump: g = t.nodes.new("ShaderNodeNewGeometry"); q = t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc; q.inputs["Detail"].default_value = 6; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .002; t.links.new(g.outputs["Position"], q.inputs["Vector"]); t.links.new(q.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
    return M
def vinyl(n):
    M = simple("vinyl_" + n, (1, 1, 1), .4); t = M.node_tree; b = t.nodes["Principled BSDF"]
    def im(s, cs): i = t.nodes.new("ShaderNodeTexImage"); i.image = D.images.load(os.path.join(TEX, n + s + ".jpg")); i.image.colorspace_settings.name = cs; return i
    t.links.new(im("", "sRGB").outputs[0], b.inputs["Base Color"]); t.links.new(im("_r", "Non-Color").outputs[0], b.inputs["Roughness"]); u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .8; u.inputs["Distance"].default_value = .0035; t.links.new(im("_h", "Non-Color").outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .55; return M
VB, VS = vinyl("back"), vinyl("seat"); PIPE = simple("piping", (.055, .022, .015), .38, 0, .4, 900); FOAM = simple("foam", (.25, .165, .065), .95, 0, 1., 1500)
TB, TT = simple("tape_blue", (.085, .165, .26), .48, 0, .25, 500), simple("tape_tan", (.33, .23, .105), .6, 0, .35, 700)
def cushion(name, half, r, crown, m, seams, seed, to, n=70):
    """box pillow in its own frame: x across, y up the picture, z out of it. seams: heights where the thread pulls it in"""
    h = Vector(half); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True); uv = bm.loops.layers.uv.new()
    for v in bm.verts:
        c = v.co.copy(); q = Vector([c[i] * h[i] for i in range(3)]); i_ = Vector([max(-h[i] + r, min(h[i] - r, q[i])) for i in range(3)]); d = q - i_; nr = d.normalized() if d.length > 1e-6 else Vector((0, 0, math.copysign(1, c.z))); p = i_ + nr * r
        out = crown * (1 - abs(c.x) ** 2.6) * (1 - abs(c.y) ** 2.6); k = min((abs(p.y - s) for s in seams), default=9); pull = math.exp(-(k / .045) ** 2); out -= .045 * pull; edge = math.exp(-((1 - max(abs(c.x), abs(c.y))) * min(h.x, h.y) / .16) ** 2)
        wr = mn.noise(Vector((p.x * 9 + seed, p.y * 1.6, p.z))) * math.exp(-(k / .16) ** 2) * .018 + mn.noise(Vector((p.x * 5, p.y * 5 + seed, p.z * 4))) * .016 * edge + mn.noise(Vector((p.x * 1.7, p.y * 1.9, seed))) * .030; w = abs(nr.z) ** 1.5; p += nr * (out * w + wr); v.co = p
    bm.normal_update()
    for f in bm.faces:
        nz = f.normal.normalized(); f.smooth = True
        for l in f.loops:
            p = l.vert.co; u, w = p.x, p.y                # unrolled from the front face over the edges, so the grain never stretches
            if abs(nz.x) > .75: u = math.copysign(h.x + (h.z - p.z), p.x)
            elif abs(nz.y) > .75: w = math.copysign(h.y + (h.z - p.z), p.y)
            l[uv].uv = ((u + 1.1) / 2.2, (w + UV0) / 2.2)
    me = D.meshes.new(name); bm.to_mesh(me); me.transform(to); me.materials.append(m); o = O.new("seat_" + name, me); C.objects.link(o); return o
def frame(at, ax, ay, az): return Matrix.Translation(P(*at)) @ Matrix((ax, ay, az)).transposed().to_4x4() @ Matrix.Scale(F, 4)
rake = math.radians(9); BX, BZ = 19.72, 12.02; HB = (.86, .625, .19); ay = Vector((math.sin(rake), 0, math.cos(rake))); az = Vector((math.cos(rake), 0, -math.sin(rake))); UV0 = .925
MB = frame((BX, 0, BZ), Vector((0, 1, 0)), ay, az); back = cushion("back", HB, .075, .05, VB, (1.22 - UV0,), 3., MB); UV0 = 1.1
MS = frame((18.88, 0, 11.22), Vector((0, 1, 0)), Vector((1, 0, 0)).copy() * -1, Vector((0, 0, 1))); seat = cushion("cushion", (.84, .80, .20), .08, .07, VS, (.35, -.35), 8., MS)
def curve(name, pts, r, m, cyc=False, res=3):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = res; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.order_u = 4; sp.use_cyclic_u = cyc; sp.use_endpoint_u = not cyc
    for p, v in zip(sp.points, pts): p.co = (*v, 1)
    cu.materials.append(m); o = O.new("seat_" + name, cu); C.objects.link(o); return o
def loop(hx, hy, r, n=14):
    """a true rounded rectangle, so the cord turns the corners with the cushion"""
    q = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (r - hx, hy - r, 90), (r - hx, r - hy, 180), (hx - r, r - hy, 270)): q += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    o = []
    for a, b in zip(q, q[1:] + q[:1]): m = max(1, int(math.dist(a, b) / .05)); o += [(a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m) for t in range(m)]
    return o
def tree(ob, M_): bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(M_.inverted()); t = BVHTree.FromBMesh(bm); bm.free(); return t
pipes = []
for M_, (hx, hy, hz), nm, ob in ((MB, HB, "back", back), (MS, (.84, .80, .20), "cushion", seat)):       # piping: a cord sewn round both faces, lying on the vinyl
    t_ = tree(ob, M_)
    for sg in (1, -1):
        q = []
        for x, y in loop(hx - .035, hy - .035, .075): h = t_.ray_cast(Vector((x, y, sg)), Vector((0, 0, -sg))); q.append(M_ @ (h[0] + Vector((0, 0, sg * .004))) if h[0] else M_ @ Vector((x, y, sg * (hz - .03))))
        o = curve("piping_" + nm, q, .0125, PIPE, True); (nm == "back") and pipes.append(o)
def box(name, M_, size, m, b=.012):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", Vector([v.co[i] * size[i] for i in range(3)])) for v in bm.verts]; bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=3, affect="EDGES"); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.transform(M_); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; o = O.new("seat_" + name, me); C.objects.link(o); return o
def cyl(name, a, b, r, m, n=32): o = curve(name, [P(*a), P(*Vector(a).lerp(Vector(b), .33)), P(*Vector(a).lerp(Vector(b), .66)), P(*b)], r, m, res=6); o.data.use_fill_caps = True; return o
def bolt(M_, r=.030): bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * .92, depth=.028); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r * 1.6, radius2=r * 1.6, depth=.008, matrix=Matrix.Translation((0, 0, -.014))); me = D.meshes.new("b"); bm.to_mesh(me); bm.free(); me.transform(M_); me.materials.append(RUST); o = O.new("seat_bolt", me); C.objects.link(o)
for y in (-.56, .56):                                     # flat steel uprights bolted to the back, bent under the seat
    box("bracket", MB @ Matrix.Translation((y, -.36, HB[2] + .055)), (.13, .74, .022), STEEL); box("bracket_foot", frame((19.38, y, 10.965), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, -1))), (.13, 1.0, .024), STEEL)
    for v in (-.10, -.24): bolt(MB @ Matrix.Translation((y, v, HB[2] + .078)))
box("pan", frame((18.88, 0, 11.0), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, -1))), (1.50, 1.44, .05), STEEL, .02)
cyl("post", (18.80, 0, 9.30), (18.80, 0, 10.72), .115, STEEL); cyl("sleeve", (18.80, 0, 10.2), (18.80, 0, 10.98), .155, STEEL); cyl("collar", (18.80, 0, 10.18), (18.80, 0, 10.30), .20, RUST); cyl("plate", (18.80, 0, 9.285), (18.80, 0, 9.325), .52, STEEL); cyl("lever", (18.80, .14, 10.25), (18.86, .52, 10.32), .022, RUST); cyl("knob", (18.86, .50, 10.32), (18.87, .60, 10.335), .045, PIPE)
curve("footring", [P(18.80 + .50 * math.cos(a), .50 * math.sin(a), 10.0) for a in np.linspace(0, 6.2832, 41)[:-1]], .030, RUST, True, 5); [cyl("spoke", (18.80, 0, 10.0), (18.80 + .5 * math.cos(a), .5 * math.sin(a), 10.0), .02, STEEL) for a in (.5, 2.6, 4.7)]
for i in range(5): a = i * 1.2566; bolt(Matrix.Translation(P(18.80 + .42 * math.cos(a), .42 * math.sin(a), 9.342)) @ Matrix.Scale(F, 4), .034)
r = random.Random(5); K = [Vector((.78 + r.uniform(-.09, .05), 1.45 - .925 + r.uniform(-.06, .05), HB[2] - .035 + r.uniform(-.015, .01))) for _ in range(9)]      # foam that has worked its way out of the split corner
for i, p in enumerate(K):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r.uniform(.035, .06))
    for v in bm.verts: v.co *= 1 + .45 * mn.noise(v.co * 16 + Vector((i * 3, 0, 0))) + .12 * mn.noise(v.co * 120); v.co.z *= .7
    me = D.meshes.new("foam"); bm.to_mesh(me); bm.free(); me.transform(MB @ Matrix.Translation(p)); me.materials.append(FOAM); [setattr(f, "use_smooth", True) for f in me.polygons]; o = O.new("seat_foam", me); C.objects.link(o)
bm = bmesh.new(); bm.from_mesh(back.data); bm.transform(MB.inverted()); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for o in pipes: t = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); t.transform(MB.inverted()); bm.from_mesh(t); D.meshes.remove(t)
BV = BVHTree.FromBMesh(bm)
def tape(name, x, w, l0, l1, m, seed, ang=0.):
    """a strip pressed over the top edge: l0 down the back, l1 down the front; torn ends, wrinkles, lifted edges. Everything in the frame of the seat back"""
    R = random.Random(seed); nx, ny = 22, 90; v, piv = [], Vector((0, HB[1] - .14, 0)); L = l0 + l1 + .55
    for j in range(ny + 1):
        for i in range(nx + 1):
            t = j / ny; t0 = .035 * mn.noise(Vector((i * .55, seed, 0))) / L; t = t0 + t * (1 - 2 * abs(t0)); d = t * L; xx = x + (i / nx - .5) * w + ang * (d - L / 2) + .004 * mn.noise(Vector((d * 14, seed, i > nx / 2)))
            if d < l0: o_, dr = Vector((xx, piv.y - (l0 - d), 1.)), Vector((0, 0, -1))
            elif d > L - l1: o_, dr = Vector((xx, piv.y - (d - L + l1), -1.)), Vector((0, 0, 1))
            else: a = (d - l0) / .55 * math.pi; dr = -Vector((0, math.sin(a), math.cos(a))); o_ = Vector((xx, piv.y, 0)) - dr
            h = BV.ray_cast(o_, dr); p = h[0] if h[0] else o_ + dr * .8; e = abs(i / nx - .5) * 2; rid = abs(mn.noise(Vector((xx * 9 + d * 7, d * 16 - xx * 22, seed * 3.1)))); wr = max(0, .16 - rid) * .055 + .006 * max(0, mn.noise(Vector((d * 9, xx * 5, seed)))) + .022 * max(0, e - .80) * max(0, mn.noise(Vector((d * 6, seed + (i > nx / 2) * 7, 2)))) * 5; v.append(p - dr * (.0035 + wr))
    me = D.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); me.transform(MB); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; o = O.new("seat_" + name, me); C.objects.link(o); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0008 * F; s.offset = 1
tape("tape_blue", -.36, .165, .36, .20, TB, 1, .03); tape("tape_blue", -.29, .165, .27, .24, TB, 2, -.07); tape("tape_tan", -.07, .165, .17, .12, TT, 3, .02); tape("tape_tan", .06, .165, .20, .15, TT, 4, -.03); tape("tape_blue", -.735, .12, .30, .1, TB, 5, .10)
S.camera = O["cam_wheelhouse"]; bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v16_work.blend"))
else: bpy.ops.file.pack_all(); f = os.path.join(ROOT, "v16", "miss_alma_boat_v16.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v16 %.0fs" % (time.time() - T0))
