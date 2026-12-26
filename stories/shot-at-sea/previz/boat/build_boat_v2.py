"""Miss Alma v2 (v1 with scale fixes found with human figures: hardtop headroom, cockpit coaming height, cabin inside the hull): a worn 1960s-70s sport-fisher (flybridge, deckhouse, cabin below, big cockpit), no tuna tower.
Shape from Leonard's Midjourney boat (lookbook/boat/ref_sportfisher_mj.webp) without the tower; reference
photos for proportions: Eva Marie and Bandit (lookbook/boat/ref_evamarie.webp, ref_bandit.webp). Interior from frames 06, 16, 17.
Run: blender -b -P build_boat_v2.py -- <out_dir> [humans]   (humans: adds 5 scale figures, files tagged v1h)
Units: written in feet (x from the bow, y + = starboard, z up from the waterline), converted to meters.
Blender axes: +X toward the stern, -Y is the port side, Z up, waterline at Z = 0.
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
    return Vector(((x - 20.0) * F, y * F, z * F))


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
KEEL = [(0, 5.8), (0.3, 4.5), (0.9, 2.5), (1.8, 0.6), (3.2, -0.9), (6, -1.8), (12, -2.2), (24, -2.0), (34, -1.6), (40, -1.2)]
CHINE = [(0, 5.8), (1, 3.8), (3, 1.6), (7, 0.4), (14, 0.0), (40, -0.2)]
BEAM = [(0, 0), (0.5, 0.9), (2, 2.8), (5, 4.7), (10, 6.25), (16, 6.75), (26, 6.75), (34, 6.55), (40, 6.25)]
SHEER = [(0, 5.8), (4, 5.35), (8, 4.9), (12, 4.45), (16, 4.1), (20, 3.8), (24.4, 3.55), (32, 3.4), (40, 3.5)]
LOA = 40.0
zs = lambda x: interp(SHEER, x)
hb = lambda x: interp(BEAM, x)


def section(x):
    zk, z_s, b = interp(KEEL, x), zs(x), hb(x)
    bc = 0.88 * b
    zc = min(max(interp(CHINE, x), zk + 0.05), z_s - 0.3) if b > 0.05 else zk
    return [(0, zk), (0.5 * bc, zk + 0.5 * (zc - zk)), (bc, zc), (0.965 * b, zc + 0.45 * (z_s - zc)), (b, z_s)]


stations = [0, 0.15, 0.4, 0.8, 1.3, 2, 3, 4, 5.5, 7, 9, 11, 13, 16, 20, 24, 28, 32, 36, 40]
rows = []
verts = []
for x in stations:
    sec = section(x)
    pts = [(y, z) for y, z in sec[::-1]] + [(-y, z) for y, z in sec[1:]]  # starboard sheer -> keel -> port sheer
    rows.append(len(verts))
    verts += [P(x, y, z) for y, z in pts]
m = len(section(0)) * 2 - 1
faces = []
for i in range(len(stations) - 1):
    a, b = rows[i], rows[i + 1]
    for j in range(m - 1):
        faces.append([a + j, a + j + 1, b + j + 1, b + j])
faces.append(list(range(rows[-1], rows[-1] + m)))  # transom
hull = mesh_obj("hull", verts, faces, HULL, smooth=True)
# bottom paint: faces below the boot top get a second material
hull.data.materials.append(mat("bottom", BOTTOM))
for poly in hull.data.polygons:
    if sum(hull.data.vertices[i].co.z for i in poly.vertices) / len(poly.vertices) < 0.2 * F:
        poly.material_index = 1
# keel and rudder
kz = lambda x: interp(KEEL, x)
prism_x("keel", [(6, kz(6) + 0.2), (13, -3.3), (29, -3.6), (30.6, kz(30.6) + 0.2)], -0.28, 0.28, BOTTOM)
prism_x("rudder", [(35.6, -1.4), (37.6, -1.3), (37.6, -3.4), (35.9, -3.4)], -0.12, 0.12, BOTTOM)
cyl("shaft", (22, 0, -1.9), (35.2, 0, -2.6), 0.12, METAL)
cyl("prop", (35.0, 0, -2.6), (35.3, 0, -2.6), 1.0, METAL, verts=3)

# ---------------- decks ----------------
def deck_strip(name, x0, x1, inner, z_of, rgb, n=24, inset=0.12):
    """Deck from the inner line (half-width) out to the sheer, both sides. inner(x) -> half-width or None."""
    v, f = [], []
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for side in (1, -1):
        base = len(v)
        for x in xs:
            w_in = inner(x)
            v += [P(x, side * w_in, z_of(x)), P(x, side * (hb(x) - inset), z_of(x))]
        for i in range(n):
            a = base + 2 * i
            f.append([a, a + 1, a + 3, a + 2] if side == 1 else [a, a + 2, a + 3, a + 1])
    return mesh_obj(name, v, f, rgb)


fd_z = lambda x: zs(x) - 0.08
deck_strip("foredeck", 0.35, 6.2, lambda x: 0.0, fd_z, DECK)
deck_strip("sidedeck", 6.2, 24.4, lambda x: 4.0 if x < 10.2 else 5.45, fd_z, DECK)
CK = 1.0  # cockpit sole above the waterline
deck_strip("cockpit", 24.4, 40, lambda x: 0.0, lambda x: CK, DECK, inset=0.35)
for side in (1, -1):  # covering board on the cockpit gunwale
    v, f = [], []
    xs = [24.4 + 15.6 * i / 20 for i in range(21)]
    for x in xs:
        v += [P(x, side * (hb(x) - 0.55), zs(x) + 0.02), P(x, side * (hb(x) + 0.02), zs(x) + 0.02)]
    for i in range(20):
        a = 2 * i; f.append([a, a + 1, a + 3, a + 2] if side == 1 else [a, a + 2, a + 3, a + 1])
    mesh_obj("gunwale" + ("S" if side == 1 else "P"), v, f, WHITE)
box("transomcap", (39.6, -6.2, 3.3), (40.05, 6.2, 3.55), WHITE)
# inner cockpit lining so the hull does not read hollow from above
for side in (1, -1):
    v, f = [], []
    xs = [24.4 + 15.6 * i / 20 for i in range(21)]
    for x in xs:
        v += [P(x, side * (hb(x) - 0.5), CK), P(x, side * (hb(x) - 0.5), zs(x))]
    for i in range(20):
        a = 2 * i; f.append([a, a + 2, a + 3, a + 1] if side == 1 else [a, a + 1, a + 3, a + 2])
    mesh_obj("lining" + ("S" if side == 1 else "P"), v, f, WHITE)
box("liningT", (39.4, -6.0, CK), (39.6, 6.0, 3.35), WHITE)
# transom door (starboard) and its frame line
box("transomdoor", (40.0, 1.4, CK + 0.05), (40.06, 3.6, 3.3), DARK)

# ---------------- trunk (over the cabin below) ----------------
TRUNK_TOP = 6.3
trunk = prism_x("trunk", [(6.2, 4.6), (6.6, TRUNK_TOP), (10.4, TRUNK_TOP), (10.4, 4.0)], -4.0, 4.0, WHITE)
inner = prism_x("tin", [(6.45, 3.5), (6.8, TRUNK_TOP - 0.2), (10.6, TRUNK_TOP - 0.2), (10.6, 3.5)], -3.8, 3.8, WHITE)
boolean(trunk, inner)
# hatch on the trunk top
box("hatch", (7.6, -1.1, TRUNK_TOP), (9.4, 1.1, TRUNK_TOP + 0.2), WHITE)

# ---------------- deckhouse: salon with the lower helm ----------------
HF, HA, HW, ROOF = 10.2, 24.4, 5.4, 8.2
FLOOR = 1.6
house = prism_x("house", [(HF, 1.4), (HF, 6.0), (11.1, ROOF), (HA, ROOF), (HA, 1.4)], -HW, HW, WHITE)
hin = prism_x("hin", [(HF + 0.25, FLOOR), (HF + 0.25, 6.0), (11.3, ROOF - 0.22), (HA - 0.22, ROOF - 0.22), (HA - 0.22, FLOOR)], -HW + 0.22, HW - 0.22, WHITE)
boolean(house, hin)
cutters = []
for x0, x1 in ((11.8, 14.6), (15.2, 18.6), (19.2, 22.9)):  # side windows
    cutters.append(box("w", (x0, -HW - 1, 5.4), (x1, HW + 1, 7.6), DARK))
for y0, y1 in ((-4.6, -1.8), (-1.5, 1.5), (1.8, 4.6)):  # windshield panes
    cutters.append(box("w", (9.5, y0, 6.3), (11.6, y1, 8.0), DARK))
cutters.append(box("door", (HA - 1, -2.4, FLOOR), (HA + 1, -0.2, 7.9), DARK))  # aft door, port of center
cutters.append(box("aw", (HA - 1, 0.6, 5.6), (HA + 1, 4.4, 7.6), DARK))  # aft window
cutters.append(box("comp", (9.0, -2.6, -1.0), (11.5, -0.4, 5.9), DARK))  # companionway down to the cabin
for c in cutters:
    boolean(house, c)
glass = mat("glass", GLASS, 0.55)
for x0, x1 in ((11.8, 14.6), (15.2, 18.6), (19.2, 22.9)):
    for y in (-HW + 0.1, HW - 0.1):
        g = box("glass_s", (x0, y - 0.03, 5.4), (x1, y + 0.03, 7.6), GLASS); g.data.materials[0] = glass
g = box("glass_aft", (HA - 0.12, 0.6, 5.6), (HA - 0.08, 4.4, 7.6), GLASS); g.data.materials[0] = glass
ws = prism_x("glass_ws", [(10.35, 6.3), (10.42, 6.3), (11.17, 8.0), (11.1, 8.0)], -4.6, 4.6, GLASS); ws.data.materials[0] = glass
# open aft door, swung against the aft wall
box("door_leaf", (HA + 0.02, -4.6, FLOOR + 0.1), (HA + 0.12, -2.45, 7.8), WOOD)
# roof = flybridge deck, overhanging aft over the cockpit
box("roof", (10.9, -5.9, ROOF), (26.7, 5.9, ROOF + 0.25), WHITE)
FB = ROOF + 0.25
cyl("roofpostP", (26.3, -5.5, CK), (26.3, -5.5, ROOF), 0.12, METAL)
cyl("roofpostS", (26.3, 5.5, CK), (26.3, 5.5, ROOF), 0.12, METAL)

# ---------------- flybridge: upper helm, rail, hard top (no tower) ----------------
prism_x("console", [(11.3, FB), (11.3, FB + 1.6), (12.4, FB + 2.2), (13.8, FB + 2.2), (13.8, FB)], -3.2, 3.2, WHITE)
box("panel", (13.78, -2.6, FB + 1.0), (13.84, 2.6, FB + 2.0), DARK)
cyl("fbwheel", (13.95, 1.2, FB + 1.6), (14.05, 1.2, FB + 1.6), 0.75, DARK, verts=16)
for y in (-1.6, 1.4):
    cyl("chairpost", (15.4, y, FB), (15.4, y, FB + 2.2), 0.12, METAL)
    box("chairseat", (14.8, y - 0.8, FB + 2.2), (16.2, y + 0.8, FB + 2.55), WHITE)
    box("chairback", (16.0, y - 0.8, FB + 2.55), (16.3, y + 0.8, FB + 4.2), WHITE)
box("bench", (19.2, -4.8, FB), (20.6, 4.8, FB + 1.5), WHITE)
box("benchback", (20.5, -4.8, FB + 1.5), (20.8, 4.8, FB + 2.8), WHITE)
RAIL = FB + 2.4
rail_pts = [(14.0, -5.7), (26.4, -5.7), (26.4, 5.7), (14.0, 5.7)]
for (xa, ya), (xb, yb) in zip(rail_pts, rail_pts[1:]):
    if xa == xb == 26.4:  # aft rail with a gap for the ladder on the port side
        cyl("rail", (26.4, -3.6, RAIL), (26.4, yb, RAIL), 0.08, METAL)
        cyl("rail", (26.4, -3.6, RAIL - 1.2), (26.4, yb, RAIL - 1.2), 0.06, METAL)
        continue
    cyl("rail", (xa, ya, RAIL), (xb, yb, RAIL), 0.08, METAL)
    cyl("rail", (xa, ya, RAIL - 1.2), (xb, yb, RAIL - 1.2), 0.06, METAL)
for x in (14.0, 17.5, 21.0, 24.0, 26.4):
    for y in (-5.7, 5.7):
        cyl("rpost", (x, y, FB), (x, y, RAIL), 0.07, METAL)
for y in (-3.6, 0.0, 3.0, 5.7):
    cyl("rpost", (26.4, y, FB), (26.4, y, RAIL), 0.07, METAL)
HT = FB + 6.4  # hard top, 6'5" over the flybridge deck
for x, y in ((11.6, -4.7), (11.6, 4.7), (21.4, -4.7), (21.4, 4.7)):
    cyl("htpost", (x, y, FB), (x, y, HT), 0.1, METAL)
box("hardtop", (11.0, -5.2, HT), (22.2, 5.2, HT + 0.22), WHITE)
cyl("radar", (13.6, 0, HT + 0.22), (13.6, 0, HT + 0.9), 0.85, WHITE, verts=20)
for y in (-4.9, 4.9):
    cyl("whip", (21.9, y, HT + 0.2), (22.8, y * 1.1, HT + 5.0), 0.04, METAL, verts=6)

# ladder from the cockpit to the flybridge (port side, as in the Midjourney frame)
LY = -4.6
for dy in (-0.75, 0.75):
    cyl("ladder", (29.2, LY + dy, CK), (26.5, LY + dy, FB + 2.6), 0.07, METAL)
for i in range(1, 9):
    t = i / 9; x = 29.2 + (26.5 - 29.2) * t; z = CK + (FB - CK) * t
    box("step", (x - 0.25, LY - 0.75, z - 0.05), (x + 0.25, LY + 0.75, z + 0.05), METAL)

# ---------------- cockpit: fighting chair, rods, gear ----------------
cyl("fcpost", (33.5, 0, CK), (33.5, 0, CK + 1.5), 0.3, METAL)
box("fcseat", (32.7, -1.0, CK + 1.5), (34.3, 1.0, CK + 1.95), DARK)
box("fcback", (34.1, -1.0, CK + 1.95), (34.4, 1.0, CK + 3.9), DARK)
cyl("fcfoot", (31.6, -0.9, CK + 0.9), (31.6, 0.9, CK + 0.9), 0.06, METAL)
for x in (30.0, 36.5):
    for y in (-1, 1):
        cyl("rod", (x, y * (hb(x) - 0.3), zs(x) - 0.6), (x + 1.2, y * (hb(x) + 1.4), zs(x) + 6.5), 0.04, DARK, verts=6)
box("cooler", (25.0, 1.6, CK), (27.4, 3.4, CK + 1.5), WHITE)
box("cooler2", (25.0, 3.6, CK), (26.6, 5.2, CK + 1.2), RED)
for x, y in ((25.4, -1.0), (26.2, -1.2), (25.8, 0.0)):
    cyl("bucket", (x, y, CK), (x, y, CK + 1.1), 0.45, WHITE, verts=14)
box("fishbox", (37.0, -2.2, CK), (39.3, 2.2, CK + 0.12), WHITE)

# ---------------- bow: pulpit and rail ----------------
box("pulpit", (-2.6, -0.6, 5.65), (1.2, 0.6, 5.85), WOOD)
for side in (1, -1):
    pts = [(1.2, 0.5), (4.0, hb(4.0) - 0.3), (8.0, hb(8.0) - 0.3), (10.2, hb(10.2) - 0.3)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        cyl("bowrail", (xa, side * ya, zs(xa) + 2.0), (xb, side * yb, zs(xb) + 2.0), 0.06, METAL)
    for x, y in pts:
        cyl("bowpost", (x, side * y, zs(x)), (x, side * y, zs(x) + 2.0), 0.06, METAL)
cyl("bowrailF", (-2.4, 0.5, 7.7), (-2.4, -0.5, 7.7), 0.06, METAL)
for y in (-0.5, 0.5):
    cyl("pulprail", (-2.4, y, 5.85), (-2.4, y, 7.7), 0.06, METAL)
    cyl("pulprail", (-2.4, y, 7.7), (1.2, y * 1.0, zs(1.2) + 2.0), 0.06, METAL)

# ---------------- swim platform and ladder (PROPOSED for the screenplay) ----------------
box("swimplat", (40.05, -4.6, 0.9), (42.6, 4.6, 1.15), WOOD)
for y in (-3.6, 0, 3.6):
    box("bracket", (40.05, y - 0.15, 0.3), (41.6, y + 0.15, 0.9), METAL)
for y in (2.9, 3.9):
    cyl("swimlad", (42.4, y, 3.0), (42.4, y, -1.8), 0.06, METAL)
    cyl("swimlad", (42.4, y, 3.0), (41.9, y, 3.4), 0.06, METAL)
for z in (0.3, -0.5, -1.3):
    cyl("swimrung", (42.4, 2.9, z), (42.4, 3.9, z), 0.05, METAL)

# ---------------- hull ports (round, into the cabin below), rub rail ----------------
for x in (6.8, 9.2):
    for side in (1, -1):
        y = side * (hb(x) * 0.985 + 0.02)
        o = cyl("port", (x, y, 4.25), (x, y + side * 0.06, 4.25), 0.42, METAL, verts=20)
        o2 = cyl("portglass", (x, y + side * 0.06, 4.25), (x, y + side * 0.08, 4.25), 0.32, GLASS, verts=20)
for side in (1, -1):
    v = [P(x, side * (hb(x) + 0.08), zs(x) - 0.45) for x in [0.6 + 39.4 * i / 40 for i in range(41)]]
    for a, b in zip(v, v[1:]):
        o = cyl("rubrail", (0, 0, 0), (0, 0, 1), 0.12, WOOD)
        d = b - a; o.location = (a + b) / 2; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, d.length / (1 * F))

# ---------------- interior: cabin below (frames 06 and 17) and salon (frame 16) ----------------
SOLE = -0.3
box("i_sole", (5.5, -2.2, SOLE - 0.1), (12.8, 2.2, SOLE), WOOD, "INTERIOR")
box("i_bulkhead", (5.3, -2.6, SOLE), (5.5, 2.6, TRUNK_TOP - 0.2), WOOD, "INTERIOR")
box("i_benchL", (5.6, -2.4, SOLE), (8.8, -1.7, SOLE + 1.5), RED, "INTERIOR")
box("i_benchF", (5.6, -2.4, SOLE), (6.4, 0.2, SOLE + 1.5), RED, "INTERIOR")
box("i_table", (6.7, -1.6, SOLE + 2.3), (8.4, -0.2, SOLE + 2.45), WOOD, "INTERIOR")
cyl("i_tpost", (7.5, -0.9, SOLE), (7.5, -0.9, SOLE + 2.3), 0.12, METAL, "INTERIOR")
box("i_galley", (8.8, 2.0, SOLE), (11.0, 3.6, SOLE + 3.0), WOOD, "INTERIOR")
box("i_sink", (9.2, 2.4, SOLE + 2.9), (10.0, 3.2, SOLE + 3.02), METAL, "INTERIOR")
box("i_panel", (5.52, 0.6, SOLE + 4.0), (5.65, 2.2, SOLE + 5.2), (0.1, 0.25, 0.15), "INTERIOR")
for i in range(4):  # steps up to the salon, port side
    z = SOLE + (FLOOR - SOLE) * (i + 1) / 4
    box("i_step", (12.8 - 0.55 * (i + 1), -2.6, z - 0.12), (12.8 - 0.55 * i, -0.4, z), WOOD, "INTERIOR")
box("i_salonfloor", (12.8, -5.15, FLOOR - 0.1), (24.2, 5.15, FLOOR), WOOD, "INTERIOR")
box("i_salonfloorF", (10.45, 0.0, FLOOR - 0.1), (12.8, 5.15, FLOOR), WOOD, "INTERIOR")
box("i_helm", (10.6, 1.0, FLOOR), (12.0, 4.6, FLOOR + 3.4), WOOD, "INTERIOR")
box("i_screen", (11.95, 2.0, FLOOR + 2.6), (12.02, 3.6, FLOOR + 3.3), (0.2, 0.35, 0.3), "INTERIOR")
cyl("i_chairpost", (13.6, 2.8, FLOOR), (13.6, 2.8, FLOOR + 2.4), 0.12, METAL, "INTERIOR")
box("i_chair", (13.0, 2.1, FLOOR + 2.4), (14.4, 3.5, FLOOR + 2.8), DARK, "INTERIOR")
box("i_chairback", (14.2, 2.1, FLOOR + 2.8), (14.5, 3.5, FLOOR + 4.6), DARK, "INTERIOR")
box("i_settee", (17.0, -5.1, FLOOR), (22.5, -3.8, FLOOR + 1.6), RED, "INTERIOR")
box("i_enginehatch", (15.5, -1.5, FLOOR), (19.5, 1.5, FLOOR + 0.03), DARK, "INTERIOR")

# ---------------- humans for scale (run with "humans" after the out dir) ----------------
HUM = "humans" in sys.argv[sys.argv.index("--") + 1:]
TAG = "v2h" if HUM else "v2"


def human(name, x, y, z, h_ft, rgb, yaw=0.0):
    """Standing figure, feet at (x, y, z) in feet, height h_ft, facing the bow when yaw = 0 (degrees, + turns to starboard)."""
    parts = []
    k = h_ft / 5.83
    def part(nm, lo, hi, c):
        o = box(name + nm, lo, hi, c, "HUMANS"); parts.append(o)
    part("_legL", (-0.3 * k, -0.55 * k, 0), (0.3 * k, -0.08 * k, 2.75 * k), DARK)
    part("_legR", (-0.3 * k, 0.08 * k, 0), (0.3 * k, 0.55 * k, 2.75 * k), DARK)
    part("_torso", (-0.4 * k, -0.62 * k, 2.75 * k), (0.4 * k, 0.62 * k, 4.85 * k), rgb)
    part("_armL", (-0.25 * k, -0.85 * k, 2.5 * k), (0.25 * k, -0.62 * k, 4.75 * k), rgb)
    part("_armR", (-0.25 * k, 0.62 * k, 2.5 * k), (0.25 * k, 0.85 * k, 4.75 * k), rgb)
    part("_head", (-0.38 * k, -0.3 * k, 4.9 * k), (0.38 * k, 0.3 * k, 5.83 * k), (0.92, 0.72, 0.6))
    part("_nose", (-0.5 * k, -0.08 * k, 5.25 * k), (-0.36 * k, 0.08 * k, 5.45 * k), (0.92, 0.72, 0.6))
    root = D.objects.new(name, None); coll("HUMANS").objects.link(root)
    for o in parts:
        o.parent = root
        o.location = o.location - P(0, 0, 0)
    root.location = P(x, y, z); root.rotation_euler = (0, 0, math.radians(-yaw))


if HUM:
    human("RAY_salon_helm", 13.0, 2.8, FLOOR, 5.83, (0.78, 0.07, 0.05))
    human("TEDDY_cabin", 7.0, 1.2, SOLE, 5.67, (0.98, 0.82, 0.08), yaw=60)
    human("BRANDT_cockpit", 31.5, -1.5, CK, 6.1, (0.08, 0.28, 0.95), yaw=180)
    human("EXTRA_flybridge", 15.0, -1.6, FB, 5.83, (0.55, 0.55, 0.55))
    human("EXTRA_foredeck", 3.5, 0.0, zs(3.5) - 0.08, 5.83, (0.55, 0.55, 0.55), yaw=180)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_alma_boat_%s.blend" % TAG))

# ---------------- renders: model sheet ----------------
S.render.engine = "BLENDER_WORKBENCH"
sh = S.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
sh.show_shadows = True; sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.1, 0.1)
S.world = S.world or D.worlds.new("w"); S.world.color = (0.62, 0.72, 0.82)
S.render.resolution_x, S.render.resolution_y = 1600, 900
S.render.image_settings.file_format = "PNG"
sea = box("sea", (-60, -80, -0.02), (100, 80, 0.0), (0.16, 0.34, 0.42), "SEA")
cam_d = D.cameras.new("cam"); cam = D.objects.new("cam", cam_d); S.collection.objects.link(cam); S.camera = cam


def shot(name, loc, look, lens=None, ortho=None, sea_on=True, hide_house=False):
    cam.location = P(*loc); d = P(*look) - cam.location
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
    if ortho:
        cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho * F
    else:
        cam_d.type = "PERSP"; cam_d.lens = lens or 35
    sea.hide_render = not sea_on
    for o in D.objects:
        if o.name.startswith(("house", "glass", "roof", "trunk", "door_leaf", "hatch", "console", "panel", "fbwheel", "chair", "bench",
                              "rail", "rpost", "htpost", "hardtop", "radar", "whip")):
            o.hide_render = hide_house
    S.render.filepath = os.path.join(OUT, name.replace("v1_", TAG + "_", 1) + ".png")
    bpy.ops.render.render(write_still=True)


shot("v1_side_port", (20, -120, 6), (20, 0, 5), ortho=52, sea_on=False)
shot("v1_mj_angle", (58, -52, 12), (21, 0, 6), lens=40)
shot("v1_bow_quarter", (-18, -40, 14), (18, 0, 6), lens=35)
shot("v1_stern", (110, 0, 7), (20, 0, 6.5), ortho=30, sea_on=False)
shot("v1_top", (20, 0, 140), (20.001, 0, 0), ortho=48, sea_on=False)
shot("v1_cutaway_top", (20, 0, 140), (20.001, 0, 0), ortho=48, sea_on=False, hide_house=True)
shot("v1_interior_frame06", (10.2, -1.5, SOLE + 4.2), (5.5, 0.3, SOLE + 2.6), lens=16, sea_on=False)
shot("v1_interior_frame16", (11.2, 1.0, FLOOR + 5.0), (24.4, -1.0, FLOOR + 3.6), lens=18, sea_on=False)
print("DONE")
