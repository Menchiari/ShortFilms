"""Miss Alma v10: exterior remodelled as a real 1960s-70s sport-fisher (hull lines in boat_layout.py): flared bow, swept
sheer, spray rail, raked windshield, crowned roof with a brow, moulded flybridge side, laced canvas hardtop, bent pipework,
flush scuppers, teak covering boards, slatted platform. Interiors are the v9 ones, unchanged.
Run: blender -b -P build_boat_v10.py -- <out_dir>

Older notes. v7: v6 with every box pulled 4 to 10 mm in on each side and every cylinder 4 mm shorter at each end, so no two faces share a plane (depth-fighting),
checked with zfight_check.py.
v6: wheelhouse forward behind a door (frames 10, 14, 15, 16), salon aft (frames 06, 17), exit aft;
fighting chair removed; coplanar faces separated.
v5: salon cut to 16 ft at Leonard's mark (v4 render), cockpit 4.4 ft longer, hull still 48 ft.
v4 notes: 48 ft 1960s-70s sport-fisher. The salon (main deck, under the flybridge, door to the cockpit) holds the
screenplay's SALON: frame 16 helm forward, frame 06 galley table and porthole, frame 17 red dinette, couch. Forward
cabin below: sleeping only. Round portholes in the salon (frames 06, 17) [ASSUMPTION]. Twin diesels and props, no tower.
Shape from Leonard's Midjourney boat (lookbook/boat/ref_sportfisher_mj.webp); proportions from ref_evamarie.webp, ref_bandit.webp.
Run: blender -b -P build_boat_v7.py -- <out_dir> [humans]
Units: feet, x from the bow, y + = starboard, z up from the waterline (converted to meters).
"""
import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boat_layout import *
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


EPS = 0.004   # metres: wider than the viewport depth step at 20 m
NBOX = 0


def box(name, lo, hi, rgb, col="BOAT"):
    a, b = P(*lo), P(*hi)
    lo_, hi_ = Vector((min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))), Vector((max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); coll(col).objects.link(o)
    global NBOX
    NBOX += 1
    e = EPS * (1.0 + 0.75 * (NBOX % 3))   # 4, 7 or 10 mm: boxes that share a face line still end in different planes
    size = hi_ - lo_
    size = Vector([s - 2 * e if s > 6 * e else s * 0.8 for s in size])   # no shared planes between touching boxes
    o.location = (lo_ + hi_) / 2; o.scale = size; o.data.materials.append(mat(name.split("_")[0] + str(rgb), rgb))
    return o


def cyl(name, p0, p1, r, rgb, col="BOAT", verts=12):
    a, b = P(*p0), P(*p1); d = b - a
    if not name.startswith("rubrail") and d.length > 6 * EPS:   # end caps never sit on another face
        a, b = a + d.normalized() * EPS, b - d.normalized() * EPS; d = b - a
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



def loft(name, rings, rgb, col="BOAT", closed=True, caps=True, smooth=True):
    """skin a list of rings (each a list of Vectors, same count)"""
    n = len(rings[0]); v = [p for r in rings for p in r]; f = []
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        for j in range(n if closed else n - 1):
            f.append([a + j, a + (j + 1) % n, b + (j + 1) % n, b + j])
    if caps and closed:
        f.append(list(range(n))[::-1]); f.append(list(range(len(v) - n, len(v))))
    o = mesh_obj(name, v, f, rgb, col, smooth=smooth)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def catmull(pts, k=6):
    q = [Vector(p) for p in pts]; q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for j in range(k):
            t = j / k
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-2]]


def tube(name, pts, r, rgb=METAL, col="BOAT", k=6, seg=10, taper=1.0):
    """bent pipe through the points: rounded corners, no kinks"""
    c = [P(*p) for p in (catmull(pts, k) if len(pts) > 2 else pts)]
    rings = []; up = None
    for i, p in enumerate(c):
        d = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized()
        if up is None:
            up = d.orthogonal().normalized()
        up = (up - d * up.dot(d)).normalized(); w = d.cross(up)
        rr = r * F * (1 + (taper - 1) * i / (len(c) - 1))
        rings.append([p + (up * math.cos(a) + w * math.sin(a)) * rr for a in [2 * math.pi * j / seg for j in range(seg)]])
    return loft(name, rings, rgb, col)


def along(name, xs, side, prof, rgb, base):
    """sweep a profile [(outboard, up)] along the hull: base(x) -> (half width, z)"""
    return loft(name, [[P(x, side * (base(x)[0] + a), base(x)[1] + b) for a, b in prof] for x in xs], rgb)


def halfround(w, h, n=8):
    return [(w * math.sin(math.pi * i / n), -h / 2 * math.cos(math.pi * i / n)) for i in range(n + 1)] + [(-0.06, h / 2), (-0.06, -h / 2)]


# ---------------- hull ----------------
stations = [0, .1, .25, .45, .7, 1, 1.4, 1.8, 2.3, 2.8, 3.4, 4, 4.7, 5.4, 6.2] + [7 + 0.3 * i for i in range(137)] + [48]
stations = sorted(set(x for x in stations if x <= 48))
rows, verts = [], []
for x in stations:
    sec = section(x); pts = [(y, z) for y, z in sec[::-1]] + [(-y, z) for y, z in sec[1:]]
    rows.append(len(verts))
    for y, z in pts:                                      # twenty years of docks: dents and planks no longer fair
        sd = 1 if y > 0 else -1
        dd = sum(dp * math.exp(-((x - dx) ** 2 + (z - dz) ** 2) / (0.5 * r_ * r_)) for q, dx, dz, r_, dp in DENTS if q == sd and abs(x - dx) < 3)
        dd += 0.016 * math.sin(x * 1.7 + 3 * sd) * math.sin(z * 2.3 + x * .6) + 0.012 * math.sin(x * 3.9 + sd) * math.sin(z * 4.1 - x)
        verts.append(P(x, y - sd * dd * min(1, abs(y)) * (1 if 0 < z < zs(x) - .2 else 0), z))
m = len(section(5)) * 2 - 1
faces = [[a + j, a + j + 1, b + j + 1, b + j] for a, b in zip(rows, rows[1:]) for j in range(m - 1)]
hull = mesh_obj("hull", verts, faces, HULL, smooth=True)
hull.data.materials.append(mat("bottom", BOTTOM))
for poly in hull.data.polygons:
    if max(hull.data.vertices[i].co.z for i in poly.vertices) < 0.02 * F:
        poly.material_index = 1
# transom: its own panel, crowned aft 0.35 ft at the centre like every boat of the type
rg = []
for k in range(9):
    t = k / 8; sec = section(48.0); rr = []
    for j in range(17):
        y_ = -1 + 2 * j / 16
        z = kz(48) + 0.02 + (zs(48) - kz(48) - 0.02) * t
        yy = y_ * max(hw(48.0, z, 0.0), 0.05); rr.append(P(48.0 + 0.35 * (1 - y_ * y_), yy, z))
    rg.append(rr)
loft("transom", rg, HULL, closed=False)
prism_x("keel", [(7, kz(7) + 0.2), (15, -3.4), (33, -3.6), (35, kz(35) + 0.2)], -0.3, 0.3, BOTTOM)
for sy in (-2.9, 2.9):  # twin shafts, struts, props, rudders (screenplay: two diesels, two propellers)
    cyl("shaft", (27, sy, -1.7), (42.4, sy, -2.75), 0.13, METAL)
    cyl("strut", (41.6, sy, -2.7), (41.6, sy * 0.95, kz(41.6) + 0.3), 0.08, METAL)
    cyl("prop", (42.4, sy, -2.75), (42.75, sy, -2.75), 1.15, METAL, verts=3)
    prism_x("rudder", [(43.4, -1.6), (45.2, -1.6), (45.2, -3.6), (43.7, -3.6)], sy - 0.1, sy + 0.1, BOTTOM)
fine = [0.35 + 47.65 * i / 130 for i in range(131)]
for side in (1, -1):
    along("rubrail", fine, side, halfround(0.17, 0.34), WOOD, lambda x: (hy(x, zs(x) - 0.2), zs(x) - 0.2))
    along("strake", [x for x in fine if 2.6 < x < 46.5], side, [(-0.05, 0.10), (0.05, 0.08), (0.15, -0.02), (0.15, -0.07), (-0.05, -0.10)],
          HULL, lambda x: (hy(x, knuckle_z(x)), knuckle_z(x)))
    along("toerail", [x for x in fine if x < 29.2], side, [(-0.34, -0.05), (-0.31, 0.24), (-0.25, 0.30), (-0.12, 0.30), (-0.06, 0.24), (-0.02, -0.05)],
          WOOD, lambda x: (hb(x), zs(x)))
for sy in (-5.9, 5.9):                                    # exhausts through the transom
    tube("exhaust", [(47.6, sy, 0.75), (48.55, sy, 0.68)], 0.3, DARK, seg=20)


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


TF, TA, TW, TRUNK_TOP = 6.2, 12.8, 5.0, 6.9   # trunk over the forward cabin
HF, HA, HW = 12.6, 28.6, 6.1                   # deckhouse (salon), 16 ft
SOLE = -0.15                                   # lower cabin sole: 6'8" to the trunk ceiling
FLOOR = 2.3                                    # salon floor
ROOF = FLOOR + 6.7                             # salon headroom 6'6"
CK = 1.3                                       # cockpit sole: coaming about 35 in
fd_z = lambda x: zs(x) - 0.02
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
    along("gunwale", [HA + (LOA - HA) * i / 40 for i in range(41)], side, [(-0.72, 0.0), (-0.74, 0.09), (-0.68, 0.15), (0.06, 0.15), (0.13, 0.09), (0.12, 0.0)],
          WOOD, lambda x: (hb(x), zs(x)))
    for k in range(10):                                   # frames standing proud of the bulwark planks (aft deck plate)
        x = HA + 1.1 + 1.95 * k
        prism_x("lining_rib", [(x, CK), (x + 0.22, CK), (x + 0.22, zs(x)), (x, zs(x))], side * (hb(x) - 0.56), side * (hb(x) - 0.76), WHITE)
    v, f = [], []
    for x in xs:
        v += [P(x, side * (hb(x) - 0.55), CK), P(x, side * (hb(x) - 0.55), zs(x))]
    for i in range(20):
        a = 2 * i; f.append([a, a + 2, a + 3, a + 1] if side == 1 else [a, a + 1, a + 3, a + 2])
    mesh_obj("lining", v, f, WHITE)
loft("gunwale_T", [[P(47.4 + a + 0.42 * (1 - (y / 7.1) ** 2), y, zs(48) + b) for a, b in ((0, 0), (0, .12), (.06, .16), (.72, .16), (.78, .1), (.76, 0))]
                    for y in [-7.1 + 14.2 * i / 20 for i in range(21)]], WOOD)
box("liningT", (47.4, -6.9, CK), (47.6, 6.9, 4.15), WHITE)
box("doorgap", (48.1, 1.5, CK + 0.0), (48.33, 4.0, 4.2), DARK)
box("transomdoor", (48.16, 1.58, CK + 0.08), (48.40, 3.92, 4.12), WHITE)
box("transomdoor_panel", (48.38, 1.9, CK + 0.4), (48.44, 3.6, 3.8), WHITE)
for z in (1.9, 3.5):
    box("hinge", (48.38, 1.3, z), (48.46, 1.95, z + 0.16), METAL)
tube("latch", [(48.42, 3.55, 2.6), (48.56, 3.6, 2.6), (48.56, 3.6, 2.9), (48.42, 3.55, 2.9)], 0.04)

# ---------------- trunk over the lower cabin ----------------
trunk = prism_x("trunk", [(TF - 0.2, 6.0), (TF + 0.9, TRUNK_TOP - 0.15), (TF + 1.8, TRUNK_TOP), (TA, TRUNK_TOP), (TA, 5.0)], -TW, TW, WHITE)
boolean(trunk, prism_x("tin", [(TF + 0.25, 3.0), (TF + 0.7, TRUNK_TOP - 0.2), (TA + 0.3, TRUNK_TOP - 0.2), (TA + 0.3, 3.0)], -TW + 0.2, TW - 0.2, WHITE))
box("hatch", (8.0, -1.2, TRUNK_TOP), (10.0, 1.2, TRUNK_TOP + 0.2), WHITE)
# cabin ceiling outboard of the trunk = underside of the side decks (closed by the deck strips)

# ---------------- deckhouse: salon with the lower helm ----------------
house = prism_x("house", [(HF - 1.6, 5.2), (HF - 1.6, 5.6), (HF + 0.95, ROOF), (HA, ROOF), (HA, 2.0), (16.5, 2.0), (16.2, 3.6), (HF, 3.6), (HF, 5.2)], -HW, HW, WHITE)
bm = bmesh.new(); bm.from_mesh(house.data)               # big soft corners: moulded plywood and glass, not a crate
ed = [e for e in bm.edges if abs(abs(e.verts[0].co.y) - HW * F) < 1e-4 and abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-4 and min(v_.co.z for v_ in e.verts) < (ROOF - 0.1) * F and max(v_.co.z for v_ in e.verts) > 5.3 * F]
bmesh.ops.bevel(bm, geom=ed, offset=0.36 * F, segments=6, affect="EDGES", profile=0.5); bm.to_mesh(house.data); bm.free()
hin = prism_x("hin", [(HF + 0.25, FLOOR), (HF + 0.25, 6.6), (HF + 1.2, ROOF - 0.22), (HA - 0.22, ROOF - 0.22), (HA - 0.22, FLOOR)], -HW + 0.22, HW - 0.22, WHITE)
boolean(house, hin)
cutters = []
# wheelhouse side windows (round ports in the salon, below). v9: the port window stops forward of the side door;
# in v7 both cut the same wall and left a cross-shaped hole (frame 16)
WIN = (((13.4, 17.2), 1), ((13.4, 14.3), -1))     # (x range, side)
for (x0, x1), sd in WIN:
    cutters.append(box("w", (x0, 0 if sd > 0 else -HW - 1, FLOOR + 3.4), (x1, HW + 1 if sd > 0 else 0, FLOOR + 5.6), DARK))
for y0, y1 in ((-5.2, -2.0), (-1.6, 1.6), (2.0, 5.2)):
    cutters.append(box("w", (HF - 1.6, y0, 7.0), (HF + 1.6, y1, 8.55), DARK))
cutters.append(box("door", (HA - 1, -2.8, FLOOR), (HA + 1, -0.6, FLOOR + 6.4), DARK))
cutters.append(box("aw", (HA - 1, 0.8, FLOOR + 3.0), (HA + 1, 4.8, FLOOR + 5.6), DARK))
cutters.append(box("comp", (11.0, -4.6, SOLE), (14.2, -2.3, FLOOR + 0.05), DARK))  # stair opening down to the forward cabin
SPORTS = [(21.9, FLOOR + 5.0, 0.55), (26.6, FLOOR + 5.0, 0.55)]
cutters.append(box("sdoor", (14.5, -HW - 1, FLOOR + 1.85), (16.3, -HW + 1, FLOOR + 6.4), DARK))   # wheelhouse side door, port (frame 16)   # round salon ports, head height (frames 06, 17)
for x, z, r in SPORTS:
    cutters.append(cyl("pc", (x, -HW - 1, z), (x, HW + 1, z), r, DARK, verts=24))
for c in cutters:
    boolean(house, c)
glass = mat("glass", GLASS, 0.55)
for (x0, x1), sd in WIN:
    for y in ((HW - 0.1,) if sd > 0 else (-HW + 0.1,)):
        g = box("glass_s", (x0 + 0.05, y - 0.03, FLOOR + 3.45), (x1 - 0.05, y + 0.03, FLOOR + 5.55), GLASS); g.data.materials[0] = glass
g = box("glass_aft", (HA - 0.12, 0.8, FLOOR + 3.0), (HA - 0.08, 4.8, FLOOR + 5.6), GLASS); g.data.materials[0] = glass
box("door_leaf", (HA + 0.02, -5.0, FLOOR + 0.1), (HA + 0.12, -2.85, FLOOR + 6.3), WOOD)
for x, z, r in SPORTS:
    for side in (1, -1):
        cyl("port_ring", (x, side * (HW - 0.02), z), (x, side * (HW + 0.1), z), r + 0.12, (0.55, 0.42, 0.2), verts=24)
        g = cyl("glass_port", (x, side * (HW - 0.05), z), (x, side * (HW - 0.12), z), r, GLASS, verts=24); g.data.materials[0] = glass
# raked windshield: three panes in the plane of the front wall, each in its own frame
xw = lambda z: HF - 1.6 + (z - 5.6) / (ROOF - 5.6) * 2.55
for y0, y1 in ((-5.2, -2.0), (-1.6, 1.6), (2.0, 5.2)):
    g = prism_x("glasswind", [(xw(7.0) + 0.10, 7.0), (xw(8.55) + 0.10, 8.55), (xw(8.55) + 0.14, 8.55), (xw(7.0) + 0.14, 7.0)], y0, y1, GLASS); g.data.materials[0] = glass
    fr = [(y0, 7.0), (y1, 7.0), (y1, 8.55), (y0, 8.55)]
    for (ya, za), (yb, zb) in zip(fr, fr[1:] + fr[:1]):
        cyl("wframe", (xw(za) - 0.02, ya, za), (xw(zb) - 0.02, yb, zb), 0.1, DARK, verts=10)
    tube("wiper", [(xw(6.9) - 0.1, y0 + 0.5, 6.9), (xw(7.9) - 0.12, y0 + 1.3, 7.9)], 0.025, DARK)
# crowned roof with a visor brow that bows forward, rolled edge, carlins under the aft overhang
def roof_slab(name, x0, x1, bow, half, z, crown, th, rgb, sag=None, nx=28, ny=20):
    top, bot = [], []
    for i in range(nx + 1):
        a, b = [], []
        for j in range(ny + 1):
            u, v_ = i / nx, -1 + 2 * j / ny
            xa = x0 + bow * v_ * v_; x = xa + (x1 - xa) * u
            hh = half * (1 - 0.10 * (1 - min(1, u * 5)) ** 2); y = v_ * hh
            zz = z - crown * v_ * v_ - (sag(u, v_) if sag else 0)
            a.append(P(x, y, zz)); b.append(P(x, y, zz - th))
        top.append(a); bot.append(b)
    n = ny + 1; v = [p for r in top for p in r] + [p for r in bot for p in r]; B = len(v) // 2; f = []
    for i in range(nx):
        for j in range(ny):
            k = i * n + j; f.append([k, k + n, k + n + 1, k + 1]); f.append([B + k, B + k + 1, B + k + n + 1, B + k + n])
    ring = [j for j in range(n)] + [i * n + ny for i in range(1, nx + 1)] + [nx * n + j for j in range(ny - 1, -1, -1)] + [i * n for i in range(nx - 1, 0, -1)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        f.append([p, q, B + q, B + p])
    o = mesh_obj(name, v, f, rgb)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
roof_slab("roof", HF - 0.75, HA + 2.6, 1.0, 6.85, ROOF + 0.25, 0.12, 0.27, WHITE)
for y in (-4.6, -1.5, 1.5, 4.6):
    prism_x("roofbeam", [(HA, ROOF - 0.32), (HA + 2.35, ROOF - 0.12), (HA + 2.35, ROOF), (HA, ROOF)], y - 0.09, y + 0.09, WHITE)
for side in (1, -1):
    zg = ROOF - 0.55                                      # grab rail along the house side
    tube("grab", [(15.6, side * HW, zg), (15.6, side * (HW + 0.24), zg), (16.2, side * (HW + 0.26), zg), (27.2, side * (HW + 0.26), zg), (27.8, side * (HW + 0.24), zg), (27.8, side * HW, zg)], 0.05)
    for x in (19.5, 23.5):
        cyl("grabpost", (x, side * HW, zg), (x, side * (HW + 0.26), zg), 0.04, METAL)
    box("louver_frame", (23.1, side * HW - 0.03, 5.0), (25.3, side * HW + 0.06, 6.15), WHITE)   # engine room air intake
    for k in range(6):
        prism_x("louver", [(23.25, 5.1 + 0.16 * k), (25.15, 5.1 + 0.16 * k), (25.15, 5.2 + 0.16 * k), (23.25, 5.2 + 0.16 * k)], side * (HW + 0.05), side * (HW + 0.13), DARK if k % 2 else WHITE)
    along("housemould", [HF - 1.0 + (HA - HF + 0.9) * i / 8 for i in range(9)], side, [(-0.03, 0.1), (0.05, 0.1), (0.09, 0.03), (0.09, -0.08), (-0.03, -0.1)], WOOD, lambda x: (HW, zs(x) + 0.08))
FB = ROOF + 0.25
for y in (-6.2, 6.2):
    cyl("roofpost", (HA + 2.2, y, CK), (HA + 2.2, y, ROOF), 0.12, METAL)

# ---------------- flybridge ----------------
def fb_wall():
    """moulded side coaming: high round the front, sweeping down in one S curve to a low lip aft"""
    pts = [(25.6, 6.05), (23.5, 6.1), (21.4, 6.1), (19.3, 6.08), (17.4, 5.95), (16.0, 5.55), (15.05, 4.6), (14.6, 3.0), (14.45, 1.4)]
    pts = pts + [(14.42, 0.0)] + [(x, -y) for x, y in pts[::-1]]
    path = [(p.x, p.y) for p in catmull([(x, y, 0) for x, y in pts], 6)]; rings, top = [], []
    for i, (x, y) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(tx, ty); nx, ny = -ty / L_, tx / L_      # outward
        if nx * (x - 21) + ny * y < 0: nx, ny = -nx, -ny
        t = min(1, max(0, (x - 17.6) / 5.4)); s_ = t * t * (3 - 2 * t); h = 2.75 - 2.15 * s_
        lean = 0.30 * h                                 # leans inboard and aft as it rises
        ox, oy = (0.42 * h if x < 16 else 0.42 * h * max(0, (18 - x) / 2)), -0.07 * h * (1 if y > 0 else -1) * min(1, abs(y) / 3)
        o_, i_ = (x, y), (x - nx * 0.2, y - ny * 0.2)
        rings.append([P(o_[0], o_[1], FB - 0.2), P(o_[0] + ox * .5, o_[1] + oy * .4, FB + h * .5), P(o_[0] + ox, o_[1] + oy, FB + h),
                      P(i_[0] + ox, i_[1] + oy, FB + h), P(i_[0] + ox * .5, i_[1] + oy * .4, FB + h * .5), P(i_[0], i_[1], FB - 0.2)])
        top.append((x + ox - nx * 0.1, y + oy - ny * 0.1, FB + h + 0.03))
    loft("fbwall", rings, WHITE)
    tube("fbtrim", top[::4] + [top[-1]], 0.12, WOOD, k=4)
    fr = [p for p in top if p[0] < 17.4]                  # low plexiglass windscreen, yellowed, in a bent pipe frame
    v = [P(*p) for p in fr] + [P(p[0] + 0.45, p[1] * 0.97, p[2] + 0.95) for p in fr]; n = len(fr)
    g = mesh_obj("glassplexi", v, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], GLASS); g.data.materials[0] = glass
    tube("plexiframe", [tuple(fr[0])] + [(p[0] + 0.45, p[1] * 0.97, p[2] + 0.95) for p in fr[1:-1:3]] + [tuple(fr[-1])], 0.045)
    for p in fr[3:-3:7]:
        cyl("plexipost", p, (p[0] + 0.45, p[1] * 0.97, p[2] + 0.95), 0.035, METAL)


fb_wall()
prism_x("console", [(16.0, FB), (16.0, FB + 2.5), (16.7, FB + 2.62), (17.6, FB + 2.15), (18.0, FB + 1.5), (17.8, FB)], -3.3, 3.3, WHITE)
prism_x("panel", [(16.86, FB + 2.60), (17.56, FB + 2.22), (17.62, FB + 2.24), (16.92, FB + 2.64)], -2.7, 2.7, DARK)
for k, (y, r) in enumerate(((-2.2, .2), (-1.6, .2), (-1.05, .15), (-0.6, .15), (0.3, .2), (0.85, .2), (2.1, .15), (2.45, .15))):
    a = Vector((17.2, 0, FB + 2.44)); n_ = Vector((0.48, 0, 0.88))
    cyl("gauge", (a.x, y, a.z), (a.x + n_.x * .07, y, a.z + n_.z * .07), r, METAL, verts=20)
    cyl("gaugeface", (a.x, y, a.z), (a.x + n_.x * .075, y, a.z + n_.z * .075), r * .82, WHITE, verts=20)
WC = Vector((18.25, 1.3, FB + 1.95))                      # wheel: rim, five spokes, hub, tilted
tl = math.radians(28); e1, e2 = Vector((0, 1, 0)), Vector((math.sin(tl), 0, math.cos(tl)))
tube("fbwheel_rim", [tuple(WC + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.72) for a in [2 * math.pi * i / 14 for i in range(15)]], 0.055, DARK, k=3)
for i in range(5):
    a = 2 * math.pi * i / 5 + 0.3
    cyl("fbwheel_spoke", tuple(WC), tuple(WC + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.72), 0.035, METAL)
cyl("fbwheel_hub", (17.8, 1.3, FB + 1.75), tuple(WC), 0.1, METAL)
for y in (-0.15, 0.1, 2.75, 3.0):                         # throttles and shifts
    tube("lever", [(17.55, y, FB + 2.1), (17.7, y, FB + 2.75)], 0.03); cyl("leverknob", (17.7, y, FB + 2.72), (17.73, y, FB + 2.86), 0.07, RED)
for y in (-1.7, 1.5):
    cyl("chairpost", (19.9, y, FB), (19.9, y, FB + 2.2), 0.12, METAL)
    box("chairseat", (19.1, y - 0.85, FB + 0.1), (20.9, y + 0.85, FB + 4.2), WHITE)     # stand-in: dress swaps the scanned chair
box("bench", (23.6, -5.0, FB), (25.2, 5.0, FB + 1.25), WHITE)
for y0, y1 in ((-4.9, -1.75), (-1.65, 1.5), (1.6, 4.9)):
    box("cushion", (23.55, y0, FB + 1.25), (25.25, y1, FB + 1.65), RED)
RAIL = FB + 2.6
XR = HA + 2.3   # aft rail of the flybridge
tube("rail", [(21.9, 6.0, FB + 1.2), (22.8, 6.15, FB + 2.1), (24.0, 6.3, RAIL), (27.6, 6.35, RAIL), (XR - .5, 6.3, RAIL), (XR, 5.8, RAIL), (XR, 2.0, RAIL), (XR, -3.4, RAIL), (XR, -4.0, RAIL - .25), (XR, -4.05, RAIL - 1.0), (XR, -4.05, FB - .1)], 0.085)
tube("rail", [(22.6, 6.1, FB + 0.9), (24.0, 6.3, RAIL - 1.25), (27.6, 6.35, RAIL - 1.25), (XR - .5, 6.3, RAIL - 1.25), (XR, 5.8, RAIL - 1.25), (XR, 2.0, RAIL - 1.25), (XR, -4.05, RAIL - 1.25)], 0.055)
tube("rail", [(21.9, -6.0, FB + 1.2), (22.8, -6.15, FB + 2.1), (24.0, -6.3, RAIL), (27.6, -6.35, RAIL), (XR - .4, -6.35, RAIL), (XR, -6.35, RAIL - .4), (XR, -6.35, RAIL - 1.2), (XR, -6.35, FB - .1)], 0.085)
tube("rail", [(22.6, -6.1, FB + 0.9), (24.0, -6.3, RAIL - 1.25), (27.6, -6.35, RAIL - 1.25), (XR, -6.35, RAIL - 1.25)], 0.055)
for x, y in ((24.2, -6.3), (24.2, 6.3), (26.7, -6.35), (26.7, 6.35), (29.0, -6.35), (29.0, 6.35), (XR, 3.4), (XR, 0.8), (XR, -1.8)):
    cyl("rpost", (x, y, FB - .12), (x, y, RAIL), 0.06, METAL); cyl("rflange", (x, y, FB - .12), (x, y, FB + 0.05), 0.17, METAL, verts=16)
# hardtop: canvas laced over bent pipe hoops, sagging between them, braced both ways
HT = FB + 6.4
legs = ((16.4, 5.1), (19.8, 5.6), (24.6, 5.7))
for side in (1, -1):
    tube("htpost", [(16.2, side * 5.0, FB + 2.3), (16.0, side * 5.2, HT - .5)], 0.09); tube("htpost", [(20.6, side * 5.9, FB), (20.4, side * 5.4, HT - .5)], 0.09)
    tube("htpost", [(26.2, side * 6.1, FB), (26.0, side * 5.4, HT - .5)], 0.09)
    tube("htbrace", [(20.6, side * 5.88, FB + 2.6), (16.3, side * 5.25, HT - .7)], 0.055); tube("htbrace", [(26.1, side * 5.9, FB + 3.2), (21.0, side * 5.45, HT - .6)], 0.055)
    tube("htside", [(14.9, side * 5.2, HT - .42), (20.0, side * 5.55, HT - .34), (27.2, side * 5.4, HT - .42)], 0.075)
for x in (15.0, 19.0, 23.0, 27.1):
    tube("hthoop", [(x, -5.4, HT - .38), (x, -3.0, HT - .12), (x, 0, HT - .04), (x, 3.0, HT - .12), (x, 5.4, HT - .38)], 0.06)
roof_slab("hardtop", 14.7, 27.4, 0.25, 5.75, HT + 0.12, 0.34, 0.07, CANVAS, sag=lambda u, v_: 0.20 * abs(math.sin(3 * math.pi * u)) * (1 - 0.6 * v_ * v_), nx=42, ny=22)
cyl("radar", (17.0, 0, HT - .1), (17.0, 0, HT + 0.4), 0.35, METAL, verts=16)
loft("radome", [[P(17.0 + r * math.cos(a), r * math.sin(a), HT + z) for a in [2 * math.pi * i / 28 for i in range(28)]] for r, z in ((.7, .38), (.98, .42), (1.05, .55), (1.05, .82), (.98, 1.0), (.75, 1.14), (.3, 1.2))], WHITE)
box("epirb", (26.0, 5.5, HT - 1.6), (26.3, 5.85, HT - 0.7), (0.95, 0.4, 0.05))
tube("whip", [(25.8, -5.5, HT - .8), (26.3, -5.7, HT + 4), (27.6, -6.1, HT + 9.5)], 0.05, WHITE, taper=0.25)
tube("whip", [(16.0, 5.4, HT - .8), (16.2, 5.5, HT + 3), (16.9, 5.8, HT + 7.0)], 0.045, WHITE, taper=0.25)
for side in (1, -1):                                      # outriggers, stowed up and aft (look_frame_v1)
    a = (24.25, side * 6.35, 7.0)
    tube("outrigger", [a, (26.6, side * 7.0, 14.5), (29.9, side * 8.1, 23.5)], 0.075, METAL, taper=0.3)
    box("rigbase", (23.95, side * 6.05, 6.6), (24.55, side * 6.5, 7.3), METAL)
    cyl("rigstrut", (25.3, side * 6.62, 10.4), (24.8, side * 6.2, FB), 0.05, METAL)
# ladder cockpit -> flybridge, port side, as in the Midjourney boat (screenplay says vertical: decision D3)
LY = -5.2
for dy in (-0.78, 0.78):
    tube("ladder", [(HA + 5.2, LY + dy, CK), (HA + 3.6, LY + dy, CK + 5.2), (HA + 2.5, LY + dy, FB + 0.6), (HA + 2.1, LY + dy, FB + 2.3), (HA + 1.5, LY + dy, FB + 2.7), (HA + 1.0, LY + dy, FB + 2.3), (HA + 1.0, LY + dy, FB)], 0.085)
for i in range(1, 9):
    z = CK + (FB - CK) * i / 9; k_ = (z - CK) / (FB + .6 - CK); x = HA + 5.2 - 2.7 * k_
    box("step", (x - 0.24, LY - 0.78, z - 0.06), (x + 0.24, LY + 0.78, z + 0.06), METAL)

# ---------------- cockpit ----------------
GOLD = (0.83, 0.6, 0.2)
for x, sd, lean in ((36.6, 1, .5), (36.9, -1, .7), (41.0, 1, .9), (41.3, -1, .3), (44.6, 1, .4), (45.0, -1, .8)):   # rods in the covering boards
    b_ = Vector((x, sd * (hb(x) - 0.33), zs(x) + 0.1)); t_ = Vector((x + 1.7 + lean, sd * (hb(x) + 0.5), zs(x) + 6.6)); d_ = (t_ - b_).normalized()
    cyl("rodholder", tuple(b_), tuple(b_ + d_ * 0.12), 0.13, METAL); tube("rod", [tuple(b_), tuple(b_ + d_ * 3.4), tuple(t_)], 0.055, DARK, taper=0.2)
    c_ = b_ + d_ * 1.35 + Vector((0.16, 0, 0)); cyl("reel", (c_.x, c_.y - .17, c_.z), (c_.x, c_.y + .17, c_.z), 0.17, GOLD, verts=20)
    for q in (-1, 1): cyl("reel", (c_.x, c_.y + q * .17, c_.z), (c_.x, c_.y + q * .21, c_.z), 0.23, GOLD, verts=20)
    tube("reelcrank", [(c_.x, c_.y + .21, c_.z), (c_.x, c_.y + .27, c_.z), (c_.x + .22, c_.y + .27, c_.z + .1)], 0.02)
# no fighting chair: Leonard had it removed (v6)
box("cooler", (HA + 0.6, 1.8, CK), (HA + 3.0, 3.6, CK + 1.5), WHITE)
box("cooler2", (HA + 0.6, 3.8, CK), (HA + 2.2, 5.4, CK + 1.2), RED)
for x, y in ((HA + 1.0, -1.4), (HA + 2.0, -1.7), (HA + 1.4, -0.3)):
    cyl("bucket", (x, y, CK), (x, y, CK + 1.1), 0.45, WHITE, verts=14)
box("fishbox", (44.6, -2.4, CK), (47.0, 2.4, CK + 0.12), WHITE)
box("enginehatch", (36.0, -3.6, CK), (39.4, 3.6, CK + 0.06), (0.6, 0.55, 0.45))

# ---------------- bow ----------------
for y in (-0.42, 0.0, 0.42):                              # three-board pulpit on two bearers, anchor in its roller
    box("pulpit", (-3.1, y - 0.2, 7.14), (3.0, y + 0.2, 7.32), WOOD)
for x in (-2.6, 0.2):
    box("pulpit_bearer", (x, -0.62, 7.02), (x + 0.25, 0.62, 7.16), WOOD)
for side in (1, -1):
    r_ = lambda x: (x, side * (hb(x) - 0.42), zs(x) + 2.15)
    tube("bowrail", [(-2.9, side * .55, 7.25), (-2.95, side * .55, 8.8), (-2.2, side * .56, 9.15), (0.6, side * .9, 9.1), r_(3.0), r_(6.0), r_(9.0), r_(12.0), (13.6, side * (hb(13.6) - .42), zs(13.6) + 1.7), (14.2, side * (hb(14.2) - .42), zs(14.2))], 0.065)
    for x in (1.9, 4.5, 7.2, 9.9, 12.4):
        cyl("bowpost", (x, side * (hb(x) - 0.42), zs(x) - .05), (x, side * (hb(x) - 0.42), zs(x) + 2.12), 0.055, METAL); cyl("rflange", (x, side * (hb(x) - 0.42), zs(x)), (x, side * (hb(x) - 0.42), zs(x) + 0.08), 0.15, METAL, verts=16)
cyl("samson", (4.4, 0, 6.2), (4.4, 0, 7.75), 0.24, WOOD, verts=16); cyl("samsonpin", (4.4, -.55, 7.35), (4.4, .55, 7.35), 0.05, METAL)
box("windlass", (2.9, -0.4, 6.6), (3.7, 0.4, 7.15), METAL); cyl("windlass_drum", (3.3, -0.85, 7.0), (3.3, 0.85, 7.0), 0.24, METAL, verts=20)
cyl("roller", (-3.0, -.2, 7.4), (-3.0, .2, 7.4), 0.14, DARK, verts=16)
def chain(name, a, b, sag, n):
    """real links, every other one turned a quarter"""
    v, f = [], []; a, b = P(*a), P(*b)
    pt = lambda t: a.lerp(b, t) - Vector((0, 0, sag * F * 4 * t * (1 - t)))
    for i in range(n):
        p, q = pt(i / n), pt((i + 1) / n); d = (q - p); L_ = d.length * 0.68; d.normalize(); u = d.orthogonal().normalized(); w = d.cross(u)
        if i % 2: u, w = w, u
        base = len(v); M_, m_ = 14, 6
        for j in range(M_):
            t = 2 * math.pi * j / M_; c = (p + q) / 2 + d * math.cos(t) * L_ + u * math.sin(t) * L_ * .55; o_ = (d * math.cos(t) + u * math.sin(t)).normalized()
            for k in range(m_):
                s_ = 2 * math.pi * k / m_; v.append(c + (o_ * math.cos(s_) + w * math.sin(s_)) * L_ * .2)
        for j in range(M_):
            for k in range(m_):
                f.append([base + j * m_ + k, base + j * m_ + (k + 1) % m_, base + ((j + 1) % M_) * m_ + (k + 1) % m_, base + ((j + 1) % M_) * m_ + k])
    return mesh_obj(name, v, f, DARK, smooth=True)
chain("anchorchain", (-3.1, 0, 7.45), (-12.5, 0.4, -1.0), 0.9, 62); chain("anchorchain", (3.0, 0, 7.22), (-3.0, 0, 7.52), 0.0, 32)

# ---------------- swim platform, dive ladder ----------------
for k in range(9):
    box("swimplat", (48.42 + .3 * k, -5.0 + (0.02 if k % 2 else 0), 0.58), (48.68 + .3 * k, 5.0 - (0.05 if k % 3 else 0), 0.75), WOOD)
for y in (-4.6, -2.3, 0, 2.3, 4.6):
    box("swimbearer", (48.1, y - .1, 0.42), (51.0, y + .1, 0.59), WOOD)   #   # a hand's height over calm water
for y in (-4.0, 0.0, 4.0):
    box("bracket", (48.05, y - 0.15, -0.1), (49.6, y + 0.15, 0.5), METAL)
for y in (3.0, 4.0):
    tube("swimlad", [(51.15, y, -2.2), (51.15, y, 0.8), (51.1, y, 2.5), (50.7, y, 2.95), (50.3, y, 2.5), (50.3, y, 0.75)], 0.07)
for z in (-0.1, -0.9, -1.7):
    box("swimrung", (51.0, 3.0, z - 0.04), (51.3, 4.0, z + 0.04), METAL)

# ---------------- hull ports (round, bronze) and rub rail ----------------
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

# ---------------- wheelhouse (frames 10, 14, 15, 16) forward, salon (frames 06, 17) aft ----------------
YW = HW - 0.22   # inside face of the deckhouse walls
F0 = FLOOR + 0.03   # floor boards sit 0.03 over the house floor (no coplanar faces)
XB = 17.6           # bulkhead between the wheelhouse and the salon
CREAMD = (0.72, 0.68, 0.52)
box("i_salonfloor", (HF + 0.25, -YW, FLOOR), (HA - 0.22, YW, F0), WOOD, "INTERIOR")
# wheelhouse: helm starboard forward, wheel, chair, electronics, wiring panel (frame 14), stair down to the forward cabin port
box("i_helm", (HF + 0.3, 1.2, F0), (HF + 2.0, 5.6, F0 + 3.4), WOOD, "INTERIOR")
box("i_helmtop", (HF + 0.3, 1.2, F0 + 3.4), (HF + 2.3, 5.6, F0 + 3.55), CREAMD, "INTERIOR")
box("i_plotterW", (HF + 1.4, 3.6, F0 + 3.55), (HF + 2.0, 4.8, F0 + 4.5), (0.25, 0.25, 0.25), "INTERIOR")
box("i_plotscreen", (HF + 2.01, 3.75, F0 + 3.7), (HF + 2.03, 4.65, F0 + 4.35), (0.3, 0.55, 0.75), "INTERIOR")
box("i_wiring", (HF + 2.01, 2.0, F0 + 1.2), (HF + 2.03, 3.2, F0 + 2.6), (0.35, 0.22, 0.12), "INTERIOR")
cyl("i_wheel", (HF + 2.4, 2.4, F0 + 3.7), (HF + 2.5, 2.4, F0 + 3.7), 0.8, (0.4, 0.26, 0.14), "INTERIOR", verts=16)
cyl("i_chairpost", (16.2, 2.4, F0), (16.2, 2.4, F0 + 2.4), 0.12, METAL, "INTERIOR")
box("i_chair", (15.5, 1.6, F0 + 2.4), (16.9, 3.2, F0 + 2.8), (0.25, 0.12, 0.08), "INTERIOR")
box("i_chairback", (16.7, 1.6, F0 + 2.8), (17.0, 3.2, F0 + 4.8), (0.25, 0.12, 0.08), "INTERIOR")
box("i_elecW", (XB - 0.12, 3.6, F0 + 4.0), (XB - 0.04, 5.4, F0 + 5.6), (0.2, 0.2, 0.2), "INTERIOR")
box("i_tv", (XB - 0.9, 4.2, F0 + 5.1), (XB - 0.12, 5.6, F0 + 6.0), (0.3, 0.3, 0.28), "INTERIOR")
box("i_stairwell", (11.0, -4.75, FLOOR - 0.2), (14.3, -4.6, F0 + 3.0), CREAMD, "INTERIOR")   # rail panel by the stair
# side door, port, to the side deck (frame 16), two steps up inside
box("i_step1", (14.4, -YW, F0), (16.4, -YW + 0.9, F0 + 0.9), WOOD, "INTERIOR")
box("i_step2", (14.4, -YW, F0), (16.4, -YW + 0.45, F0 + 1.8), WOOD, "INTERIOR")
# bulkhead with the door to the wheelhouse at its starboard end (frame 06 left wall), papers pinned port of it
box("i_bulkhead", (XB, -YW, F0), (XB + 0.15, 1.6, ROOF - 0.22), CREAM, "INTERIOR")
box("i_bulkheadS", (XB, 4.0, F0), (XB + 0.15, YW, ROOF - 0.22), CREAM, "INTERIOR")
box("i_bulkheadT", (XB, 1.6, F0 + 6.2), (XB + 0.15, 4.0, ROOF - 0.22), CREAM, "INTERIOR")
box("i_wdoor", (XB + 0.15, 1.65, F0 + 0.05), (XB + 0.22, 3.95, F0 + 6.15), CREAMD, "INTERIOR")
box("i_papers", (XB + 0.15, -1.6, F0 + 3.8), (XB + 0.18, 0.4, F0 + 5.8), (0.92, 0.9, 0.82), "INTERIOR")
# starboard wall of the salon (frame 06 back wall): radio panel, shelves, teal locker, porthole, galley counter and sink
box("i_radio", (XB + 0.4, YW - 0.45, F0 + 4.5), (XB + 1.3, YW - 0.01, F0 + 5.8), (0.12, 0.3, 0.18), "INTERIOR")
box("i_shelves", (XB + 1.4, YW - 0.9, F0 + 4.1), (XB + 3.2, YW - 0.01, F0 + 4.2), PANEL, "INTERIOR")
box("i_shelves2", (XB + 1.4, YW - 0.9, F0 + 5.1), (XB + 3.2, YW - 0.01, F0 + 5.2), PANEL, "INTERIOR")
box("i_locker", (XB + 1.4, YW - 1.6, F0), (XB + 3.4, YW - 0.01, F0 + 4.0), TEAL, "INTERIOR")
box("i_cabS", (XB + 3.5, YW - 1.8, F0), (XB + 7.5, YW - 0.01, F0 + 2.9), TEAL, "INTERIOR")
box("i_counterS", (XB + 3.5, YW - 2.0, F0 + 2.9), (XB + 7.5, YW - 0.01, F0 + 3.02), METAL, "INTERIOR")
box("i_sink", (XB + 5.6, YW - 1.5, F0 + 2.75), (XB + 6.8, YW - 0.4, F0 + 3.03), (0.5, 0.5, 0.5), "INTERIOR")
cyl("i_faucet", (XB + 6.2, YW - 0.25, F0 + 3.02), (XB + 6.2, YW - 0.25, F0 + 3.9), 0.05, METAL, "INTERIOR", verts=8)
cyl("i_lamp", (XB + 4.0, YW - 0.6, ROOF - 0.25), (XB + 4.0, YW - 0.6, ROOF - 0.7), 0.5, (0.85, 0.85, 0.8), "INTERIOR", verts=16)
box("i_bin", (XB + 3.5, YW - 2.9, F0), (XB + 4.5, YW - 2.0, F0 + 1.7), (0.4, 0.4, 0.38), "INTERIOR")
# low table near the port side with the receiver and sandwiches (frame 06)
box("i_table", (XB + 1.8, -3.2, F0 + 1.95), (XB + 3.8, -1.2, F0 + 2.08), PANEL, "INTERIOR")
cyl("i_tpost", (XB + 2.8, -2.2, F0), (XB + 2.8, -2.2, F0 + 1.95), 0.12, METAL, "INTERIOR")
box("i_receiver", (XB + 2.0, -2.0, F0 + 2.08), (XB + 2.8, -1.3, F0 + 3.1), (0.75, 0.72, 0.62), "INTERIOR")
cyl("i_plate", (XB + 3.3, -2.3, F0 + 2.08), (XB + 3.3, -2.3, F0 + 2.16), 0.45, (0.9, 0.9, 0.88), "INTERIOR", verts=16)
box("i_stool", (XB + 1.0, -4.2, F0), (XB + 2.0, -3.2, F0 + 1.6), WOOD, "INTERIOR")
# port galley: stove and counter (frame 06 right foreground)
box("i_stove", (XB + 4.6, -YW, F0), (XB + 7.4, -YW + 2.0, F0 + 2.9), CREAMD, "INTERIOR")
box("i_stovetop", (XB + 4.6, -YW, F0 + 2.9), (XB + 7.4, -YW + 2.1, F0 + 3.02), METAL, "INTERIOR")
box("i_fridge", (XB + 7.5, -YW, F0), (XB + 8.9, -YW + 2.0, F0 + 5.2), (0.85, 0.83, 0.75), "INTERIOR")
# red dinette, starboard aft, wood panelled, under its porthole (frame 17); phone on the wall
box("i_panelS", (XB + 7.6, YW - 0.07, F0), (HA - 0.22, YW - 0.03, ROOF - 0.22), (0.42, 0.28, 0.16), "INTERIOR")
box("i_bench", (XB + 7.7, YW - 1.9, F0), (HA - 0.3, YW - 0.06, F0 + 1.6), RED, "INTERIOR")
box("i_benchback", (XB + 7.7, YW - 0.5, F0 + 1.6), (HA - 0.3, YW - 0.06, F0 + 3.4), RED, "INTERIOR")
box("i_dtable", (XB + 8.0, 1.4, F0 + 2.45), (HA - 0.8, YW - 2.0, F0 + 2.58), (0.85, 0.85, 0.82), "INTERIOR")
cyl("i_dpost", ((XB + 8.0 + HA - 0.8) / 2, 2.6, F0), ((XB + 8.0 + HA - 0.8) / 2, 2.6, F0 + 2.45), 0.12, METAL, "INTERIOR")
box("i_dcab", (XB + 7.8, YW - 1.0, F0 + 4.6), (XB + 9.2, YW - 0.06, F0 + 6.2), (0.35, 0.22, 0.12), "INTERIOR")
# couch, port aft (screenplay: Ray screams into the couch cushion); exit door aft (frame 06 right)
box("i_couch", (XB + 9.0, -YW, F0), (HA - 0.25, -YW + 1.8, F0 + 1.6), (0.35, 0.3, 0.25), "INTERIOR")
box("i_couchback", (XB + 9.0, -YW, F0 + 1.6), (HA - 0.25, -YW + 0.6, F0 + 3.2), (0.35, 0.3, 0.25), "INTERIOR")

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
        cyl("i_portring", (x, y, z), (x, y - side * 0.14, z), r + 0.12, (0.55, 0.42, 0.2), "INTERIOR", verts=24)   # stands proud of the wood panel
        cyl("i_portlight", (x, y - side * 0.14, z), (x, y - side * 0.16, z), r, (1.0, 0.98, 0.9), "INTERIOR", verts=24)
# porthole rings and daylight discs on the inside of the liner (after the clip, so they sit on the wall)
for x, z, r in PORTS:
    for side in (1, -1):
        y = side * (hw(x, z) - 0.03)
        cyl("i_portring", (x, y, z), (x, y - side * 0.12, z), r + 0.12, (0.55, 0.42, 0.2), "INTERIOR", verts=24)
        cyl("i_portlight", (x, y - side * 0.12, z), (x, y - side * 0.14, z), r, (1.0, 0.98, 0.9), "INTERIOR", verts=24)

# ---------------- humans for scale ----------------
HUM = "humans" in sys.argv[sys.argv.index("--") + 1:]
TAG = "v10h" if HUM else "v10base"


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
    human("BRANDT_salon", 19.0, -3.7, FLOOR + 0.03, 6.1, (0.08, 0.28, 0.95), yaw=200)      # at the galley table (frame 06)
    human("TEDDY_salon", 21.9, 3.3, FLOOR + 0.03, 5.67, (0.98, 0.82, 0.08), yaw=-150)     # at the porthole (frame 06)
    human("RAY_flybridge", 19.4, 1.5, FB, 5.83, (0.78, 0.07, 0.05))           # overhead: his footsteps on the roof
    human("EXTRA_cockpit", 40.0, 2.0, CK, 5.83, (0.55, 0.55, 0.55), yaw=180)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_alma_boat_%s.blend" % TAG))

# ---------------- renders ----------------
S.render.engine = "BLENDER_WORKBENCH"
sh = S.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
sh.show_shadows = True; sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.1, 0.1)
S.display.shadow_shift = 1.0   # no shadow acne stripes on interior walls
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
    sh.show_shadows = not name.startswith("frame")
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
shot("frame06_cam", (21.6, -YW + 0.6, FLOOR + 2.9), (19.6, 6.0, FLOOR + 2.4), lens=17, sea_on=False, res=(1680, 704))
shot("frame06_plate", (21.6, -YW + 0.6, FLOOR + 2.9), (19.6, 6.0, FLOOR + 2.4), lens=17, sea_on=False, res=(1680, 704), people=False)
shot("frame17_cam", (26.0, -1.0, FLOOR + 3.6), (26.6, 6.0, FLOOR + 3.0), lens=18, sea_on=False, res=(1680, 704), people=False)
shot("frame16_cam", (HF + 2.8, 4.6, FLOOR + 4.0), (16.0, -6.0, FLOOR + 3.4), lens=18, sea_on=False, res=(1680, 704), people=False)
shot("frame14_cam", (17.3, -0.6, FLOOR + 5.0), (HF, 3.2, FLOOR + 4.2), lens=20, sea_on=False, res=(1680, 704), people=False)
shot("frame06_reverse", (20.0, 4.0, FLOOR + 5.0), (HA, -2.0, FLOOR + 3.0), lens=18, sea_on=False, res=(1680, 704), people=False)
print("DONE")
