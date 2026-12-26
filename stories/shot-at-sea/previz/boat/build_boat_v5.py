"""Miss Alma v5: salon cut to 16 ft at Leonard's mark (v4 render), cockpit 4.4 ft longer, hull still 48 ft.
v4 notes: 48 ft 1960s-70s sport-fisher. The salon (main deck, under the flybridge, door to the cockpit) holds the
screenplay's SALON: frame 16 helm forward, frame 06 galley table and porthole, frame 17 red dinette, couch. Forward
cabin below: sleeping only. Round portholes in the salon (frames 06, 17) [ASSUMPTION]. Twin diesels and props, no tower.
Shape from Leonard's Midjourney boat (lookbook/boat/ref_sportfisher_mj.webp); proportions from ref_evamarie.webp, ref_bandit.webp.
Run: blender -b -P build_boat_v5.py -- <out_dir> [humans]
Units: feet, x from the bow, y + = starboard, z up from the waterline (converted to meters).
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
F = 0.3048
D = bpy.data
for o in list(D.objects):
    D.objects.remove(o, do_unlink=True)
S = bpy.context.scene


def P(x, y, z):
    return Vector(((x - 24.0) * F, y * F, z * F))


def interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


COL = {}


def coll(name):
    if name not in COL:
        c = D.collections.new(name); S.collection.children.link(c); COL[name] = c
    return COL[name]


def mat(name, rgb, alpha=1.0):
    m = D.materials.get(name)
    if not m:
        m = D.materials.new(name); m.diffuse_color = (*rgb, alpha)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.8
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
    return m


HULL = (0.86, 0.84, 0.78); DECK = (0.72, 0.62, 0.46); WHITE = (0.9, 0.89, 0.85); GLASS = (0.06, 0.09, 0.12)
METAL = (0.7, 0.72, 0.74); DARK = (0.12, 0.12, 0.12); RED = (0.55, 0.08, 0.07); WOOD = (0.45, 0.3, 0.16)
BOTTOM = (0.35, 0.18, 0.12); CANVAS = (0.82, 0.8, 0.72)


def mesh_obj(name, verts, faces, rgb, col="BOAT", smooth=False):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = D.objects.new(name, me); coll(col).objects.link(o); o.data.materials.append(mat(name.split("_")[0] + str(rgb), rgb))
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return o


def box(name, lo, hi, rgb, col="BOAT"):
    a, b = P(*lo), P(*hi)
    lo_, hi_ = Vector((min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))), Vector((max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); coll(col).objects.link(o)
    o.location = (lo_ + hi_) / 2; o.scale = hi_ - lo_; o.data.materials.append(mat(name.split("_")[0] + str(rgb), rgb))
    return o


def cyl(name, p0, p1, r, rgb, col="BOAT", verts=12):
    a, b = P(*p0), P(*p1); d = b - a
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r * F, radius2=r * F, depth=d.length); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); coll(col).objects.link(o)
    o.location = (a + b) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(mat(name.split("_")[0] + str(rgb), rgb)); return o


def prism_x(name, prof, y0, y1, rgb, col="BOAT"):
    """Side profile polygon [(x, z)] extruded across y0..y1."""
    n = len(prof)
    v = [P(x, y0, z) for x, z in prof] + [P(x, y1, z) for x, z in prof]
    f = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return mesh_obj(name, v, f, rgb, col)


def boolean(target, cutter, op="DIFFERENCE"):
    m = target.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    D.objects.remove(cutter, do_unlink=True)


# ---------------- hull ----------------
KEEL = [(0, 6.6), (0.4, 5.1), (1.1, 2.8), (2.2, 0.6), (3.8, -1.1), (7, -2.1), (14, -2.6), (29, -2.4), (41, -1.9), (48, -1.4)]
CHINE = [(0, 6.6), (1.2, 4.3), (3.6, 1.8), (8.4, 0.5), (17, 0.0), (48, -0.2)]
BEAM = [(0, 0), (0.6, 1.0), (2.4, 3.3), (6, 5.5), (12, 7.25), (19, 7.75), (31, 7.75), (41, 7.5), (48, 7.2)]
SHEER = [(0, 6.6), (5, 6.15), (10, 5.7), (14, 5.3), (19, 4.9), (24, 4.6), (31, 4.3), (40, 4.15), (48, 4.25)]
LOA = 48.0
zs = lambda x: interp(SHEER, x)
hb = lambda x: interp(BEAM, x)


def section(x):
    zk, z_s, b = interp(KEEL, x), zs(x), hb(x)
    bc = 0.88 * b
    zc = min(max(interp(CHINE, x), zk + 0.05), z_s - 0.3) if b > 0.05 else zk
    return [(0, zk), (0.5 * bc, zk + 0.5 * (zc - zk)), (bc, zc), (0.965 * b, zc + 0.45 * (z_s - zc)), (b, z_s)]


def hw(x, z, skin=0.25):
    """Inside half-width of the hull at station x and height z."""
    sec = section(x)
    for (y0, z0), (y1, z1) in zip(sec, sec[1:]):
        if z0 <= z <= z1:
            return max(0.0, y0 + (y1 - y0) * (z - z0) / max(z1 - z0, 1e-6) - skin)
    return 0.0 if z < sec[0][1] else sec[-1][0] - skin


stations = [0, 0.15, 0.4, 0.8, 1.3, 2, 3, 4, 5.5, 7, 9, 11, 13, 16, 20, 24, 28, 32, 36, 40, 44, 48]
rows, verts = [], []
for x in stations:
    sec = section(x)
    pts = [(y, z) for y, z in sec[::-1]] + [(-y, z) for y, z in sec[1:]]
    rows.append(len(verts)); verts += [P(x, y, z) for y, z in pts]
m = len(section(0)) * 2 - 1
faces = []
for i in range(len(stations) - 1):
    a, b = rows[i], rows[i + 1]
    for j in range(m - 1):
        faces.append([a + j, a + j + 1, b + j + 1, b + j])
faces.append(list(range(rows[-1], rows[-1] + m)))
hull = mesh_obj("hull", verts, faces, HULL, smooth=True)
hull.data.materials.append(mat("bottom", BOTTOM))
for poly in hull.data.polygons:
    if sum(hull.data.vertices[i].co.z for i in poly.vertices) / len(poly.vertices) < 0.2 * F:
        poly.material_index = 1
kz = lambda x: interp(KEEL, x)
prism_x("keel", [(7, kz(7) + 0.2), (15, -3.4), (33, -3.6), (35, kz(35) + 0.2)], -0.3, 0.3, BOTTOM)
for sy in (-2.9, 2.9):  # twin shafts, struts, props, rudders (screenplay: two diesels, two propellers)
    cyl("shaft", (27, sy, -1.7), (42.4, sy, -2.75), 0.13, METAL)
    cyl("strut", (41.6, sy, -2.7), (41.6, sy * 0.95, kz(41.6) + 0.3), 0.08, METAL)
    cyl("prop", (42.4, sy, -2.75), (42.75, sy, -2.75), 1.15, METAL, verts=3)
    prism_x("rudder", [(43.4, -1.6), (45.2, -1.6), (45.2, -3.6), (43.7, -3.6)], sy - 0.1, sy + 0.1, BOTTOM)


# ---------------- decks ----------------
def deck_strip(name, x0, x1, inner, z_of, rgb, n=24, inset=0.12):
    v, f = [], []
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for side in (1, -1):
        base = len(v)
        for x in xs:
            v += [P(x, side * inner(x), z_of(x)), P(x, side * (hb(x) - inset), z_of(x))]
        for i in range(n):
            a = base + 2 * i
            f.append([a, a + 1, a + 3, a + 2] if side == 1 else [a, a + 2, a + 3, a + 1])
    return mesh_obj(name, v, f, rgb)


TF, TA, TW, TRUNK_TOP = 6.2, 12.8, 5.0, 6.75   # trunk over the forward cabin
HF, HA, HW = 12.6, 28.6, 6.1                   # deckhouse (salon), 16 ft
SOLE = -0.15                                   # lower cabin sole: 6'8" to the trunk ceiling
FLOOR = 2.3                                    # salon floor
ROOF = FLOOR + 6.7                             # salon headroom 6'6"
CK = 1.3                                       # cockpit sole: coaming about 35 in
fd_z = lambda x: zs(x) - 0.08
deck_strip("foredeck", 0.4, TF, lambda x: 0.0, fd_z, DECK)
deck_strip("sidedeck", TF, HA, lambda x: TW if x < HF + 0.1 else HW - 0.05, fd_z, DECK)
deck_strip("cockpit", HA, LOA, lambda x: 0.0, lambda x: CK, DECK, inset=0.4)
for side in (1, -1):
    xs = [HA + (LOA - HA) * i / 20 for i in range(21)]
    v, f = [], []
    for x in xs:
        v += [P(x, side * (hb(x) - 0.6), zs(x) + 0.02), P(x, side * (hb(x) + 0.02), zs(x) + 0.02)]
    for i in range(20):
        a = 2 * i; f.append([a, a + 1, a + 3, a + 2] if side == 1 else [a, a + 2, a + 3, a + 1])
    mesh_obj("gunwale", v, f, WHITE)
    v, f = [], []
    for x in xs:
        v += [P(x, side * (hb(x) - 0.55), CK), P(x, side * (hb(x) - 0.55), zs(x))]
    for i in range(20):
        a = 2 * i; f.append([a, a + 2, a + 3, a + 1] if side == 1 else [a, a + 1, a + 3, a + 2])
    mesh_obj("lining", v, f, WHITE)
box("transomcap", (47.6, -7.1, 4.1), (48.05, 7.1, 4.35), WHITE)
box("liningT", (47.4, -6.9, CK), (47.6, 6.9, 4.15), WHITE)
box("transomdoor", (48.0, 1.6, CK + 0.05), (48.06, 3.9, 4.1), DARK)

# ---------------- trunk over the lower cabin ----------------
trunk = prism_x("trunk", [(TF, 5.6), (TF + 0.5, TRUNK_TOP), (TA, TRUNK_TOP), (TA, 5.0)], -TW, TW, WHITE)
boolean(trunk, prism_x("tin", [(TF + 0.25, 3.0), (TF + 0.7, TRUNK_TOP - 0.2), (TA + 0.3, TRUNK_TOP - 0.2), (TA + 0.3, 3.0)], -TW + 0.2, TW - 0.2, WHITE))
box("hatch", (8.0, -1.2, TRUNK_TOP), (10.0, 1.2, TRUNK_TOP + 0.2), WHITE)
# cabin ceiling outboard of the trunk = underside of the side decks (closed by the deck strips)

# ---------------- deckhouse: salon with the lower helm ----------------
house = prism_x("house", [(HF, 2.0), (HF, 6.6), (HF + 1.0, ROOF), (HA, ROOF), (HA, 2.0)], -HW, HW, WHITE)
hin = prism_x("hin", [(HF + 0.25, FLOOR), (HF + 0.25, 6.6), (HF + 1.2, ROOF - 0.22), (HA - 0.22, ROOF - 0.22), (HA - 0.22, FLOOR)], -HW + 0.22, HW - 0.22, WHITE)
boolean(house, hin)
cutters = []
WIN = ((13.8, 18.2),)   # one window by the helm; round ports aft (below)
for x0, x1 in WIN:
    cutters.append(box("w", (x0, -HW - 1, FLOOR + 3.4), (x1, HW + 1, FLOOR + 5.6), DARK))
for y0, y1 in ((-5.2, -2.0), (-1.6, 1.6), (2.0, 5.2)):
    cutters.append(box("w", (HF - 0.7, y0, 7.0), (HF + 1.6, y1, 8.7), DARK))
cutters.append(box("door", (HA - 1, -2.8, FLOOR), (HA + 1, -0.6, FLOOR + 6.4), DARK))
cutters.append(box("aw", (HA - 1, 0.8, FLOOR + 3.0), (HA + 1, 4.8, FLOOR + 5.6), DARK))
cutters.append(box("comp", (11.0, -4.6, SOLE), (14.2, -2.3, FLOOR + 0.05), DARK))  # stair opening down to the forward cabin
SPORTS = [(21.3, FLOOR + 5.0, 0.55), (26.1, FLOOR + 5.0, 0.55)]   # round salon ports, head height (frames 06, 17)
for x, z, r in SPORTS:
    cutters.append(cyl("pc", (x, -HW - 1, z), (x, HW + 1, z), r, DARK, verts=24))
for c in cutters:
    boolean(house, c)
glass = mat("glass", GLASS, 0.55)
for x0, x1 in WIN:
    for y in (-HW + 0.1, HW - 0.1):
        g = box("glass_s", (x0, y - 0.03, FLOOR + 3.4), (x1, y + 0.03, FLOOR + 5.6), GLASS); g.data.materials[0] = glass
g = box("glass_aft", (HA - 0.12, 0.8, FLOOR + 3.0), (HA - 0.08, 4.8, FLOOR + 5.6), GLASS); g.data.materials[0] = glass
box("door_leaf", (HA + 0.02, -5.0, FLOOR + 0.1), (HA + 0.12, -2.85, FLOOR + 6.3), WOOD)
for x, z, r in SPORTS:
    for side in (1, -1):
        cyl("port_ring", (x, side * HW, z), (x, side * (HW + 0.1), z), r + 0.12, (0.55, 0.42, 0.2), verts=24)
        g = cyl("glass_port", (x, side * (HW - 0.05), z), (x, side * (HW - 0.12), z), r, GLASS, verts=24); g.data.materials[0] = glass
box("roof", (HF + 0.7, -6.6, ROOF), (HA + 2.6, 6.6, ROOF + 0.25), WHITE)
FB = ROOF + 0.25
for y in (-6.2, 6.2):
    cyl("roofpost", (HA + 2.2, y, CK), (HA + 2.2, y, ROOF), 0.12, METAL)

# ---------------- flybridge ----------------
prism_x("console", [(15.4, FB), (15.4, FB + 1.6), (16.6, FB + 2.2), (18.0, FB + 2.2), (18.0, FB)], -3.4, 3.4, WHITE)
box("panel", (17.98, -2.8, FB + 1.0), (18.04, 2.8, FB + 2.0), DARK)
cyl("fbwheel", (18.15, 1.3, FB + 1.6), (18.25, 1.3, FB + 1.6), 0.8, DARK, verts=16)
for y in (-1.7, 1.5):
    cyl("chairpost", (19.6, y, FB), (19.6, y, FB + 2.2), 0.12, METAL)
    box("chairseat", (19.0, y - 0.85, FB + 2.2), (20.4, y + 0.85, FB + 2.55), WHITE)
    box("chairback", (20.2, y - 0.85, FB + 2.55), (20.5, y + 0.85, FB + 4.2), WHITE)
box("bench", (24.0, -5.4, FB), (25.4, 5.4, FB + 1.5), WHITE)
box("benchback", (25.3, -5.4, FB + 1.5), (25.6, 5.4, FB + 2.8), WHITE)
RAIL = FB + 2.4
XR = HA + 2.3   # aft rail of the flybridge
for xa, ya, xb, yb in ((18.0, -6.4, XR, -6.4), (18.0, 6.4, XR, 6.4), (XR, -4.0, XR, 6.4)):
    cyl("rail", (xa, ya, RAIL), (xb, yb, RAIL), 0.08, METAL)
    cyl("rail", (xa, ya, RAIL - 1.2), (xb, yb, RAIL - 1.2), 0.06, METAL)
for x in (18.0, 21.2, 24.4, 27.6, XR):
    for y in (-6.4, 6.4):
        cyl("rpost", (x, y, FB), (x, y, RAIL), 0.07, METAL)
for y in (-4.0, 0.0, 3.2):
    cyl("rpost", (XR, y, FB), (XR, y, RAIL), 0.07, METAL)
HT = FB + 6.4
for x, y in ((15.6, -5.2), (15.6, 5.2), (26.4, -5.2), (26.4, 5.2)):
    cyl("htpost", (x, y, FB), (x, y, HT), 0.1, METAL)
box("hardtop", (15.0, -5.8, HT), (27.2, 5.8, HT + 0.22), WHITE)
cyl("radar", (17.8, 0, HT + 0.22), (17.8, 0, HT + 0.95), 0.9, WHITE, verts=20)
box("epirb", (26.6, 4.4, HT - 1.2), (26.9, 4.8, HT - 0.2), (0.95, 0.4, 0.05))
for y in (-5.5, 5.5):
    cyl("whip", (26.9, y, HT + 0.2), (27.8, y * 1.1, HT + 5.5), 0.04, METAL, verts=6)
# ladder cockpit -> flybridge, port side, as in the Midjourney boat (screenplay says vertical: decision D3)
LY = -5.0
for dy in (-0.75, 0.75):
    cyl("ladder", (HA + 5.2, LY + dy, CK), (HA + 2.4, LY + dy, FB + 2.6), 0.07, METAL)
for i in range(1, 9):
    t = i / 9; x = HA + 5.2 - 2.8 * t; z = CK + (FB - CK) * t
    box("step", (x - 0.25, LY - 0.75, z - 0.05), (x + 0.25, LY + 0.75, z + 0.05), METAL)

# ---------------- cockpit ----------------
cyl("fcpost", (40.5, 0, CK), (40.5, 0, CK + 1.5), 0.3, METAL)
box("fcseat", (39.7, -1.0, CK + 1.5), (41.3, 1.0, CK + 1.95), DARK)
box("fcback", (41.1, -1.0, CK + 1.95), (41.4, 1.0, CK + 3.9), DARK)
for x in (37.0, 44.0):
    for y in (-1, 1):
        cyl("rod", (x, y * (hb(x) - 0.3), zs(x) - 0.6), (x + 1.2, y * (hb(x) + 1.4), zs(x) + 6.5), 0.04, DARK, verts=6)
box("cooler", (HA + 0.6, 1.8, CK), (HA + 3.0, 3.6, CK + 1.5), WHITE)
box("cooler2", (HA + 0.6, 3.8, CK), (HA + 2.2, 5.4, CK + 1.2), RED)
for x, y in ((HA + 1.0, -1.4), (HA + 1.8, -1.6), (HA + 1.4, -0.4)):
    cyl("bucket", (x, y, CK), (x, y, CK + 1.1), 0.45, WHITE, verts=14)
box("fishbox", (44.6, -2.4, CK), (47.0, 2.4, CK + 0.12), WHITE)
box("enginehatch", (36.0, -3.6, CK), (39.4, 3.6, CK + 0.06), (0.6, 0.55, 0.45))

# ---------------- bow ----------------
box("pulpit", (-3.0, -0.65, 6.45), (1.3, 0.65, 6.65), WOOD)
for side in (1, -1):
    pts = [(1.3, 0.55), (5.0, hb(5.0) - 0.3), (10.0, hb(10.0) - 0.3), (14.2, hb(14.2) - 0.3)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        cyl("bowrail", (xa, side * ya, zs(xa) + 2.0), (xb, side * yb, zs(xb) + 2.0), 0.06, METAL)
    for x, y in pts:
        cyl("bowpost", (x, side * y, zs(x)), (x, side * y, zs(x) + 2.0), 0.06, METAL)
for y in (-0.55, 0.55):
    cyl("pulprail", (-2.8, y, 6.65), (-2.8, y, 8.5), 0.06, METAL)
    cyl("pulprail", (-2.8, y, 8.5), (1.3, y, zs(1.3) + 2.0), 0.06, METAL)
cyl("anchorchain", (1.0, 0, 6.3), (-14.0, 0, -12.0), 0.06, DARK, verts=6)

# ---------------- swim platform, dive ladder ----------------
box("swimplat", (48.05, -5.0, 0.5), (50.8, 5.0, 0.75), WOOD)   # a hand's height over calm water
for y in (-4.0, 0.0, 4.0):
    box("bracket", (48.05, y - 0.15, -0.1), (49.6, y + 0.15, 0.5), METAL)
for y in (3.0, 4.0):
    cyl("swimlad", (50.6, y, 2.6), (50.6, y, -2.2), 0.06, METAL)
    cyl("swimlad", (50.6, y, 2.6), (50.1, y, 3.0), 0.06, METAL)
for z in (-0.1, -0.9, -1.7):
    box("swimrung", (50.45, 3.0, z - 0.04), (50.75, 4.0, z + 0.04), METAL)

# ---------------- hull ports (round, bronze) and rub rail ----------------
PORTS = [(9.4, 4.8, 0.4)]   # forward cabin
for x, z, r in PORTS:
    for side in (1, -1):
        y = side * (hb(x) * 0.985)
        cyl("port", (x, y, z), (x, y + side * 0.08, z), r + 0.1, (0.55, 0.42, 0.2), verts=24)
        g = cyl("portglass", (x, y + side * 0.08, z), (x, y + side * 0.1, z), r, GLASS, verts=24)
        g.data.materials[0] = glass
for side in (1, -1):
    v = [P(x, side * (hb(x) + 0.08), zs(x) - 0.45) for x in [0.7 + 47.3 * i / 48 for i in range(49)]]
    for a, b in zip(v, v[1:]):
        o = cyl("rubrail", (0, 0, 0), (0, 0, 1), 0.12, WOOD)
        d = b - a; o.location = (a + b) / 2; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, d.length / F)

# ---------------- forward cabin below: sleeping only (V-berth, lockers) ----------------
CREAM = (0.78, 0.74, 0.6); PANEL = (0.5, 0.36, 0.22); TEAL = (0.2, 0.32, 0.3)
X0, X1 = 5.0, 12.6
xs = [X0 + (X1 - X0) * i / 10 for i in range(11)]
for side in (1, -1):
    v, f = [], []
    for x in xs:
        v += [P(x, side * hw(x, SOLE), SOLE), P(x, side * hw(x, 1.5), 1.5), P(x, side * hw(x, zs(x) - 0.3), zs(x) - 0.3)]
    for i in range(10):
        a = 3 * i
        for k in range(2):
            f.append([a + k, a + k + 3, a + k + 4, a + k + 1] if side == 1 else [a + k, a + k + 1, a + k + 4, a + k + 3])
    mesh_obj("i_liner", v, f, CREAM, "INTERIOR")
v, f = [], []
for x in xs:
    v += [P(x, -hw(x, SOLE), SOLE), P(x, hw(x, SOLE), SOLE)]
for i in range(10):
    a = 2 * i; f.append([a, a + 1, a + 3, a + 2])
mesh_obj("i_sole", v, f, WOOD, "INTERIOR")
box("i_vberth", (3.4, -6, 1.2), (8.6, 6, 1.8), RED, "INTERIOR")
box("i_lockerP", (8.8, -6, SOLE), (10.2, -3.2, TRUNK_TOP - 0.3), PANEL, "INTERIOR")
box("i_lockerS", (8.8, 3.2, SOLE), (10.2, 6, TRUNK_TOP - 0.3), PANEL, "INTERIOR")
for i in range(4):  # stairs: forward-port corner of the salon down to the cabin
    z = SOLE + (FLOOR - SOLE) * (i + 1) / 4
    box("i_step", (11.2 + 0.7 * i, -4.4, z - 0.12), (11.9 + 0.7 * i, -2.5, z), WOOD, "INTERIOR")

# ---------------- salon: frame 16 helm forward, frame 06 galley table and porthole, frame 17 red dinette, couch ----------------
YW = HW - 0.22   # inside face of the deckhouse walls
F0 = FLOOR
box("i_salonfloor", (14.2, -YW, F0 - 0.1), (HA - 0.22, YW, F0), WOOD, "INTERIOR")
box("i_salonfloorF", (HF + 0.25, -2.5, F0 - 0.1), (14.2, YW, F0), WOOD, "INTERIOR")
# lower helm, starboard forward (frame 16)
box("i_helm", (HF + 0.3, 1.4, F0), (HF + 1.8, 5.4, F0 + 3.4), WOOD, "INTERIOR")
box("i_screen", (HF + 1.78, 2.4, F0 + 2.6), (HF + 1.84, 4.0, F0 + 3.3), (0.2, 0.35, 0.3), "INTERIOR")
cyl("i_chairpost", (16.0, 3.2, F0), (16.0, 3.2, F0 + 2.4), 0.12, METAL, "INTERIOR")
box("i_chair", (15.4, 2.5, F0 + 2.4), (16.8, 3.9, F0 + 2.8), (0.45, 0.2, 0.12), "INTERIOR")
box("i_chairback", (16.6, 2.5, F0 + 2.8), (16.9, 3.9, F0 + 4.6), (0.45, 0.2, 0.12), "INTERIOR")
# head (toilet) compartment, port: its aft wall carries the door and the pinned papers (left wall in frame 06)
box("i_headaft", (17.6, -YW, F0), (17.8, -2.0, ROOF - 0.22), CREAM, "INTERIOR")
box("i_headin", (15.4, -2.2, F0), (17.8, -2.0, ROOF - 0.22), CREAM, "INTERIOR")
box("i_headdoor", (17.81, -4.4, F0 + 0.1), (17.86, -2.4, F0 + 6.2), PANEL, "INTERIOR")
box("i_papers", (17.81, -5.6, F0 + 3.6), (17.84, -4.6, F0 + 5.6), (0.92, 0.9, 0.82), "INTERIOR")
# starboard wall (the far wall in frame 06): teal locker, electrical panel, shelf, porthole, counter, lamp
box("i_locker", (18.3, YW - 1.7, F0), (19.9, YW, F0 + 5.2), TEAL, "INTERIOR")
box("i_elec", (17.5, YW - 0.25, F0 + 4.4), (18.2, YW - 0.02, F0 + 5.6), (0.12, 0.3, 0.18), "INTERIOR")
box("i_shelf", (19.9, YW - 0.9, F0 + 5.9), (23.3, YW, F0 + 6.0), PANEL, "INTERIOR")
box("i_counterS", (20.1, YW - 1.8, F0 + 2.9), (23.7, YW, F0 + 3.05), PANEL, "INTERIOR")
box("i_cabS", (20.1, YW - 1.6, F0), (23.7, YW, F0 + 2.9), CREAM, "INTERIOR")
cyl("i_lamp", (21.3, YW - 1.1, ROOF - 0.25), (21.3, YW - 1.1, ROOF - 0.8), 0.45, (0.85, 0.85, 0.8), "INTERIOR", verts=16)
# galley, port aft (foreground right in frame 06): counter, sink, fridge
box("i_galley", (22.7, -YW, F0), (25.3, -3.6, F0 + 3.0), CREAM, "INTERIOR")
box("i_galleytop", (22.7, -YW, F0 + 3.0), (25.3, -3.6, F0 + 3.12), PANEL, "INTERIOR")
box("i_sink", (23.3, -5.3, F0 + 3.0), (24.3, -4.1, F0 + 3.14), METAL, "INTERIOR")
box("i_fridge", (24.4, -3.62, F0 + 0.2), (25.2, -3.56, F0 + 2.7), (0.85, 0.83, 0.75), "INTERIOR")   # under-counter fridge
# the galley table in the middle (frame 06: plotter, receiver, sandwiches)
box("i_table", (19.9, -1.8, F0 + 2.45), (21.9, 0.2, F0 + 2.6), PANEL, "INTERIOR")
cyl("i_tpost", (20.9, -0.8, F0), (20.9, -0.8, F0 + 2.45), 0.12, METAL, "INTERIOR")
box("i_plotter", (20.9, -0.5, F0 + 2.6), (21.7, 0.1, F0 + 3.5), (0.75, 0.72, 0.62), "INTERIOR")
cyl("i_plate", (20.5, -1.1, F0 + 2.6), (20.5, -1.1, F0 + 2.68), 0.45, (0.9, 0.9, 0.88), "INTERIOR", verts=16)
# red vinyl dinette, starboard aft, under its own porthole (frame 17)
box("i_bench", (23.9, YW - 1.9, F0), (28.4, YW, F0 + 1.6), RED, "INTERIOR")
box("i_benchback", (23.9, YW - 0.5, F0 + 1.6), (28.4, YW, F0 + 3.4), RED, "INTERIOR")
box("i_dtable", (24.5, 1.4, F0 + 2.45), (27.7, YW - 2.0, F0 + 2.6), (0.85, 0.85, 0.82), "INTERIOR")
cyl("i_dpost", (26.1, 2.6, F0), (26.1, 2.6, F0 + 2.45), 0.12, METAL, "INTERIOR")
# couch, port aft (screenplay: Ray screams into the couch cushion)
box("i_couch", (25.5, -YW, F0), (HA - 0.25, -4.3, F0 + 1.6), (0.35, 0.3, 0.25), "INTERIOR")
box("i_couchback", (25.5, -YW, F0 + 1.6), (HA - 0.25, -5.3, F0 + 3.2), (0.35, 0.3, 0.25), "INTERIOR")
# twin diesels under the salon floor
for sy in (-2.9, 2.9):
    box("engine", (18.0, sy - 1.3, kz(24) + 0.7), (26.0, sy + 1.3, F0 - 0.6), (0.3, 0.32, 0.34), "INTERIOR")

# ---------------- clip every interior piece to the inside of the hull ----------------
def inner_volume():
    lv = [0.0, 0.15, 0.35, 0.6, 1.0]  # fractions between the keel and the sheer
    rows, v, f = [], [], []
    xs_ = [3.2 + i * 0.5 for i in range(int((46.5 - 3.2) / 0.5) + 1)]
    for x in xs_:
        zb, zt = kz(x) + 0.35, zs(x) - 0.1
        ring = []
        for t in lv:
            z = zb + (zt - zb) * t
            ring.append((max(hw(x, z), 0.05), z))
        ring.append((max(hw(x, zt), 0.05), 30.0))
        pts = ring + [(-y, z) for y, z in ring[::-1]]
        rows.append(len(v)); v += [P(x, y, z) for y, z in pts]
    n = len(lv) * 2 + 2
    for i in range(len(xs_) - 1):
        a0, b0 = rows[i], rows[i + 1]
        for j in range(n):
            f.append([a0 + j, a0 + (j + 1) % n, b0 + (j + 1) % n, b0 + j])
    f.append(list(range(rows[0], rows[0] + n))[::-1]); f.append(list(range(rows[-1], rows[-1] + n)))
    o = mesh_obj("innervol", v, f, WHITE, "INTERIOR")
    bpy.context.view_layer.objects.active = o
    return o


IV = inner_volume()
for o in list(coll("INTERIOR").objects):
    if o is IV or o.type != "MESH":
        continue
    mo = o.modifiers.new("clip", "BOOLEAN"); mo.object = IV; mo.operation = "INTERSECT"; mo.solver = "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mo.name)
D.objects.remove(IV, do_unlink=True)
for x, z, r in SPORTS:  # salon ports from inside: brass ring and daylight
    for side in (1, -1):
        y = side * (HW - 0.22)
        cyl("i_portring", (x, y, z), (x, y - side * 0.1, z), r + 0.12, (0.55, 0.42, 0.2), "INTERIOR", verts=24)
        cyl("i_portlight", (x, y - side * 0.1, z), (x, y - side * 0.12, z), r, (1.0, 0.98, 0.9), "INTERIOR", verts=24)
# porthole rings and daylight discs on the inside of the liner (after the clip, so they sit on the wall)
for x, z, r in PORTS:
    for side in (1, -1):
        y = side * (hw(x, z) - 0.03)
        cyl("i_portring", (x, y, z), (x, y - side * 0.12, z), r + 0.12, (0.55, 0.42, 0.2), "INTERIOR", verts=24)
        cyl("i_portlight", (x, y - side * 0.12, z), (x, y - side * 0.14, z), r, (1.0, 0.98, 0.9), "INTERIOR", verts=24)

# ---------------- humans for scale ----------------
HUM = "humans" in sys.argv[sys.argv.index("--") + 1:]
TAG = "v5h" if HUM else "v5"


def human(name, x, y, z, h_ft, rgb, yaw=0.0):
    k = h_ft / 5.83; parts = []
    def part(nm, lo, hi, c):
        parts.append(box(name + nm, lo, hi, c, "HUMANS"))
    part("_legL", (-0.3 * k, -0.55 * k, 0), (0.3 * k, -0.08 * k, 2.75 * k), DARK)
    part("_legR", (-0.3 * k, 0.08 * k, 0), (0.3 * k, 0.55 * k, 2.75 * k), DARK)
    part("_torso", (-0.4 * k, -0.62 * k, 2.75 * k), (0.4 * k, 0.62 * k, 4.85 * k), rgb)
    part("_armL", (-0.25 * k, -0.85 * k, 2.5 * k), (0.25 * k, -0.62 * k, 4.75 * k), rgb)
    part("_armR", (-0.25 * k, 0.62 * k, 2.5 * k), (0.25 * k, 0.85 * k, 4.75 * k), rgb)
    part("_head", (-0.38 * k, -0.3 * k, 4.9 * k), (0.38 * k, 0.3 * k, 5.83 * k), (0.92, 0.72, 0.6))
    part("_nose", (-0.5 * k, -0.08 * k, 5.25 * k), (-0.36 * k, 0.08 * k, 5.45 * k), (0.92, 0.72, 0.6))
    root = D.objects.new(name, None); coll("HUMANS").objects.link(root)
    for o in parts:
        o.parent = root; o.location = o.location - P(0, 0, 0)
    root.location = P(x, y, z); root.rotation_euler = (0, 0, math.radians(-yaw))


if HUM:
    human("BRANDT_salon", 19.3, -0.9, FLOOR, 6.1, (0.08, 0.28, 0.95), yaw=200)      # at the galley table (frame 06)
    human("TEDDY_salon", 22.1, 3.4, FLOOR, 5.67, (0.98, 0.82, 0.08), yaw=-150)     # at the porthole (frame 06)
    human("RAY_flybridge", 19.4, 1.5, FB, 5.83, (0.78, 0.07, 0.05))           # overhead: his footsteps on the roof
    human("EXTRA_cockpit", 40.0, 2.0, CK, 5.83, (0.55, 0.55, 0.55), yaw=180)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_alma_boat_%s.blend" % TAG))

# ---------------- renders ----------------
S.render.engine = "BLENDER_WORKBENCH"
sh = S.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
sh.show_shadows = True; sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.1, 0.1)
S.world = S.world or D.worlds.new("w"); S.world.color = (0.62, 0.72, 0.82)
S.render.image_settings.file_format = "PNG"
sea = box("sea", (-60, -80, -0.02), (110, 80, 0.0), (0.16, 0.34, 0.42), "SEA")
cam_d = D.cameras.new("cam"); cam = D.objects.new("cam", cam_d); S.collection.objects.link(cam); S.camera = cam
HIDE = ("house", "glass", "roof", "trunk", "door_leaf", "hatch", "console", "panel", "fbwheel", "chair", "bench",
        "rail", "rpost", "htpost", "hardtop", "radar", "whip", "epirb", "foredeck", "sidedeck")


def shot(name, loc, look, lens=None, ortho=None, sea_on=True, cut=False, res=(1600, 900), clip=0.1, people=True):
    for o in coll("HUMANS").objects:
        o.hide_render = not people
    S.render.resolution_x, S.render.resolution_y = res
    cam_d.clip_start = clip * F; cam_d.clip_end = 2000 * F
    cam.location = P(*loc); d = P(*look) - cam.location
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
    if ortho:
        cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho * F
    else:
        cam_d.type = "PERSP"; cam_d.lens = lens or 35
    sea.hide_render = not sea_on
    for o in D.objects:
        if o.name.startswith(HIDE) and not o.name.startswith(("i_", "chairpost")):
            o.hide_render = cut
    S.render.filepath = os.path.join(OUT, "%s_%s.png" % (TAG, name))
    bpy.ops.render.render(write_still=True)


shot("side_port", (24, -140, 7), (24, 0, 6), ortho=62, sea_on=False)
shot("mj_angle", (70, -62, 14), (25, 0, 7), lens=40)
shot("bow_quarter", (-22, -48, 16), (22, 0, 7), lens=35)
shot("stern", (130, 0, 8), (24, 0, 7.5), ortho=34, sea_on=False)
shot("cutaway_top", (24, 0, 160), (24.001, 0, 0), ortho=58, sea_on=False, cut=True)
shot("section_centerline", (24, -60, 6), (24, 0, 6), ortho=62, sea_on=False, clip=60.3)
shot("section_salon", (-50, 0, 6.0), (0, 0.001, 6.0), ortho=26, sea_on=False, clip=70.0)
# frame 06 camera: port side of the lower cabin, looking to starboard at the porthole, 2.39:1 like the frame
shot("frame06_cam", (20.6, -YW + 0.5, FLOOR + 4.4), (20.3, 6.0, FLOOR + 3.4), lens=17, sea_on=False, res=(1680, 704))
shot("frame06_plate", (20.6, -YW + 0.5, FLOOR + 4.4), (20.3, 6.0, FLOOR + 3.4), lens=17, sea_on=False, res=(1680, 704), people=False)
shot("frame17_cam", (25.9, -2.6, FLOOR + 3.6), (26.3, 6.0, FLOOR + 3.0), lens=18, sea_on=False, res=(1680, 704), people=False)
shot("frame16_cam", (HF + 0.6, 0.4, FLOOR + 5.0), (HA, 0.8, FLOOR + 3.2), lens=18, sea_on=False, res=(1680, 704), people=False)
print("DONE")
