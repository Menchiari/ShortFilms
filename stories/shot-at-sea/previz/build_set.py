"""Shot at Sea previz, part 1: the set. Run: blender -b -P build_set.py -- <out.blend>
MISS ALMA from the 3D model, reworked to the script (open flybridge, open cockpit), sea, sea floor, salon set,
props, and the three men as simple blocks. Units: metres. Waterline z=0, bow toward -x, starboard +y."""
import bpy, bmesh, math, random, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
GLB = "/home/user/ShortFilms/stories/shot-at-sea/lookbook/boat/miss-alma_3d_v1.glb"
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
COL = {}


def coll(name):
    c = bpy.data.collections.new(name); S.collection.children.link(c); COL[name] = c; return c


for n in ("BOAT", "SEA", "UNDERWATER", "SALON", "PROPS", "CAST", "FAR"):
    coll(n)


def mat(name, rgb):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1)
    return m


def box(name, c, lo, hi, rgb, col="BOAT", parent=None):
    lo, hi = Vector(lo), Vector(hi)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL[col].objects.link(o)
    o.location = (lo + hi) / 2; o.scale = hi - lo
    o.data.materials.append(mat(c, rgb)); o.parent = parent
    bpy.context.view_layer.update(); return o


def cyl(name, c, p0, p1, r, rgb, col="BOAT", verts=12):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL[col].objects.link(o)
    o.location = (p0 + p1) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(mat(c, rgb)); return o


def sphere(name, c, p, r, rgb, col="PROPS", scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL[col].objects.link(o); o.location = p; o.scale = scale
    o.data.materials.append(mat(c, rgb)); return o


# ---------- the boat ----------
bpy.ops.import_scene.gltf(filepath=GLB)
hull = bpy.data.objects["Mesh_0"]; hull.name = "MissAlma_model"
for c in hull.users_collection: c.objects.unlink(hull)
COL["BOAT"].objects.link(hull)
me = hull.data
bm = bmesh.new(); bm.from_mesh(me)
SC, WL = 8.0, -3.45  # model units to metres; model z of the waterline


def gone(v):
    x, y, z = v.co.x * SC, v.co.y * SC, v.co.z * SC
    if x > 6.3: return True                       # old swim platform, ladder, outrigger ends
    if x > 2.7 and z > -2.0: return True          # cockpit hardtop, its posts, outriggers
    if -5.6 < x < -4.4 and abs(y) < 0.5 and z > -1.55: return True  # bow light pole
    if x < -5.8 and z > -1.7: return True            # bow pulpit rail
    if -1.6 < x <= 2.7 and z > -0.75: return True # enclosed flybridge, roof, arch
    return False


bmesh.ops.delete(bm, geom=[v for v in bm.verts if gone(v)], context="VERTS")
for v in bm.verts:
    v.co = Vector((v.co.x * SC, v.co.y * SC, v.co.z * SC - WL))
bm.to_mesh(me); bm.free()
hull.scale = (1, 1, 1)

WHITE, TEAK, STEEL, DARK = (0.86, 0.85, 0.8), (0.55, 0.38, 0.22), (0.6, 0.62, 0.64), (0.08, 0.08, 0.09)
FB = 2.75; CK = 0.55  # flybridge floor, cockpit floor
# flybridge: floor patch, rails, console, windscreen, wheel, seat, antenna, open panel
box("fb_floor", "white", (-1.65, -2.3, FB - 0.4), (2.75, 2.3, FB), WHITE)
for x in (-1.6, -0.2, 1.2, 2.65):
    for y in (-2.0, 2.0):
        cyl(f"fb_post{x}{y}", "steel", (x, y, FB), (x, y, FB + 0.9), 0.025, STEEL)
cyl("fb_rail_s", "steel", (-1.6, 2.0, FB + 0.9), (2.65, 2.0, FB + 0.9), 0.025, STEEL)
cyl("fb_rail_p", "steel", (-1.6, -2.0, FB + 0.9), (2.65, -2.0, FB + 0.9), 0.025, STEEL)
cyl("fb_rail_a", "steel", (2.65, -2.0, FB + 0.9), (2.65, 1.0, FB + 0.9), 0.025, STEEL)  # gap at the ladder head
box("console", "white", (-1.45, -1.0, FB), (-0.75, 1.0, FB + 1.05), WHITE)
box("panel_door", "dark", (-0.76, -0.35, FB + 0.15), (-0.72, 0.35, FB + 0.6), DARK)
box("screen", "screen", (-0.95, 0.15, FB + 1.05), (-0.85, 0.55, FB + 1.3), (0.1, 0.35, 0.45))
cyl("ws_top", "steel", (-1.62, -1.0, FB + 1.42), (-1.62, 1.0, FB + 1.42), 0.025, STEEL)  # windscreen frame, open glass
for y in (-1.0, 0.0, 1.0):
    cyl(f"ws_post{y}", "steel", (-1.47, y, FB + 1.05), (-1.62, y, FB + 1.42), 0.02, STEEL)
cyl("wheel", "dark", (-0.72, -0.2, FB + 0.85), (-0.68, -0.2, FB + 0.85), 0.2, DARK, verts=16)
box("throttles", "steel", (-0.8, 0.45, FB + 0.95), (-0.65, 0.7, FB + 1.1), STEEL)
box("helm_seat", "white", (-0.1, -0.55, FB), (0.5, 0.15, FB + 0.55), WHITE)
box("helm_back", "white", (0.4, -0.55, FB + 0.55), (0.5, 0.15, FB + 1.1), WHITE)
box("radio", "dark", (-0.95, -0.95, FB + 0.95), (-0.8, -0.6, FB + 1.15), DARK)
cyl("antenna", "steel", (-1.35, 0.95, FB + 1.05), (-1.35, 0.95, FB + 4.2), 0.02, (0.9, 0.9, 0.9))
# ladder from cockpit to flybridge, eight rungs
for y in (1.15, 1.6):
    cyl(f"lad_rail{y}", "steel", (2.85, y, CK), (2.85, y, FB + 0.9), 0.025, STEEL)
for i in range(1, 9):
    z = CK + i * (FB - CK) / 8.6
    cyl(f"rung{i}", "steel", (2.85, 1.15, z), (2.85, 1.6, z), 0.02, STEEL)
# cockpit: fighting chair, transom door, rope coil
cyl("fchair_post", "steel", (4.6, 0, CK), (4.6, 0, CK + 0.45), 0.08, STEEL)
box("fchair_seat", "white", (4.3, -0.3, CK + 0.45), (4.9, 0.3, CK + 0.55), WHITE)
box("fchair_back", "white", (4.25, -0.3, CK + 0.55), (4.35, 0.3, CK + 1.15), WHITE)
box("transom_door", "teakdark", (6.15, -1.2, CK), (6.25, -0.5, CK + 0.75), (0.35, 0.25, 0.15))
sphere("rope_coil", "rope", (5.8, 1.75, CK + 0.06), 0.25, (0.85, 0.8, 0.6), "PROPS", (1, 1, 0.25))
# swim platform: teak slats with a crack, a hand-high gap above the water
for i, (y0, y1) in enumerate([(-2.0, 0.37), (0.42, 2.0)]):
    box(f"platform{i}", "teak", (6.25, y0, 0.15), (7.25, y1, 0.23), TEAK)
for y in (1.25, 1.6):
    cyl(f"dive_rail{y}", "steel", (7.3, y, 0.23), (7.35, y, -1.3), 0.02, STEEL)
for i in range(4):
    z = 0.0 - i * 0.4
    cyl(f"dive_rung{i}", "steel", (7.32, 1.25, z), (7.32, 1.6, z), 0.02, STEEL)
# below the waterline: bottom, keel, shafts, propellers, rudders
bot = sphere("hull_bottom", "antifoul", (-0.3, 0, -0.05), 1.0, (0.35, 0.12, 0.1), "BOAT", (6.6, 2.2, 0.75))
bm = bmesh.new(); bm.from_mesh(bot.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.0], context="VERTS"); bm.to_mesh(bot.data); bm.free()
box("keel", "antifoul", (-4.0, -0.08, -1.05), (2.5, 0.08, -0.5), (0.35, 0.12, 0.1))
for y in (-0.9, 0.9):
    cyl(f"shaft{y}", "steel", (1.5, y, -0.55), (4.6, y, -0.9), 0.04, STEEL)
    sphere(f"prop{y}", "bronze", (4.7, y, -0.92), 0.35, (0.7, 0.5, 0.2), "BOAT", (0.15, 1, 1))
    box(f"rudder{y}", "steel", (5.1, y - 0.03, -1.2), (5.6, y + 0.03, -0.5), STEEL)
# a parent so the whole boat can move or turn
root = bpy.data.objects.new("BOAT_ROOT", None); COL["BOAT"].objects.link(root)
for o in COL["BOAT"].objects:
    if o is not root and o.parent is None: o.parent = root

# ---------- sea and sky ----------
def drop_faces(o, test):  # keep the water surface one-sided: from below you look up through it
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f)], context="FACES"); bm.to_mesh(o.data); bm.free()


sea = box("sea", "sea", (-3000, -3000, -0.01), (3000, 3000, 0.0), (0.18, 0.55, 0.58), "SEA")
drop_faces(sea, lambda f: f.normal.z < -0.5)
under = box("under_volume", "deep", (-80, -80, -60), (80, 80, -0.02), (0.05, 0.26, 0.3), "UNDERWATER")
under.data.flip_normals()
drop_faces(under, lambda f: f.normal.z < -0.5)
box("seabed", "sand", (-400, -400, -12.3), (400, 400, -12.2), (0.55, 0.62, 0.55), "UNDERWATER")
for i in range(70):
    x, y = random.uniform(-25, 25), random.uniform(-25, 25)
    if abs(x) < 6 and abs(y - 3) < 4: continue
    sphere(f"coral{i}", "coral", (x, y, -12.2), random.uniform(0.5, 1.6), (0.36, 0.4, 0.34), "UNDERWATER",
           (1, random.uniform(0.6, 1.2), random.uniform(0.5, 1.1)))
S.world = bpy.data.worlds.new("sky"); S.world.color = (0.55, 0.72, 0.88)

# ---------- salon set (interior, seen with the boat hidden) ----------
SAL = ((-0.6, -2.0, CK), (2.65, 2.0, FB - 0.05))
lo, hi = SAL
rm = box("salon_room", "panel", lo, hi, (0.5, 0.36, 0.22), "SALON"); rm.data.flip_normals()
box("salon_table", "tabletop", (0.8, -1.5, CK + 0.7), (1.7, -0.7, CK + 0.75), (0.85, 0.83, 0.78), "SALON")
cyl("salon_table_leg", "steel", (1.25, -1.1, CK), (1.25, -1.1, CK + 0.7), 0.04, STEEL, "SALON")
box("salon_couch", "red", (0.4, -1.95, CK), (2.1, -1.5, CK + 0.45), (0.55, 0.1, 0.08), "SALON")
box("salon_couch_back", "red", (0.4, -1.98, CK + 0.45), (2.1, -1.85, CK + 0.95), (0.55, 0.1, 0.08), "SALON")
box("fridge", "white", (2.2, 1.3, CK), (2.6, 1.95, CK + 1.4), WHITE, "SALON")
box("galley", "white", (-0.55, 0.9, CK), (1.2, 1.95, CK + 0.9), WHITE, "SALON")
sphere("porthole", "porthole", (0.5, 1.98, CK + 1.45), 0.22, (1.0, 0.98, 0.9), "SALON", (1, 0.1, 1))
box("salon_door", "teakdark", (2.6, -1.3, CK), (2.66, -0.4, CK + 1.95), (0.35, 0.25, 0.15), "SALON")
box("side_door", "teakdark", (-0.5, 1.95, CK), (0.1, 2.0, CK + 1.9), (0.35, 0.25, 0.15), "SALON")
for i, x in enumerate((0.95, 1.2, 1.45)):
    box(f"sandwich{i}", "sandwich", (x - 0.08, -1.25, CK + 0.75), (x + 0.08, -1.1, CK + 0.82), (0.9, 0.85, 0.6), "SALON")
box("sat_phone", "dark", (1.5, -0.95, CK + 0.75), (1.56, -0.85, CK + 0.92), DARK, "SALON")
box("phone_dot", "reddot", (1.555, -0.91, CK + 0.86), (1.565, -0.89, CK + 0.875), (1, 0, 0), "SALON")
box("towel", "towel", (1.0, -0.85, CK + 0.75), (1.3, -0.72, CK + 0.77), (0.95, 0.95, 0.95), "SALON")

# ---------- props ----------
for i in range(3):
    box(f"bale{i}", "bale", (-0.45, -0.3, -0.25), (0.45, 0.3, 0.25), (0.05, 0.05, 0.06), "PROPS")
box("cinder_block", "concrete", (-0.2, -0.2, -12.2), (0.2, 0.2, -12.0), (0.5, 0.5, 0.5), "PROPS")
box("strobe", "strobe", (-0.05, -0.05, 0), (0.05, 0.05, 0.08), (1, 1, 1), "PROPS")
box("tracker", "concrete", (-0.06, -0.04, 0), (0.06, 0.04, 0.05), (0.45, 0.45, 0.47), "PROPS")
box("keys_float", "orange", (-0.06, -0.02, -0.03), (0.06, 0.02, 0.03), (1, 0.4, 0.05), "PROPS")
box("envelope", "paper", (-0.11, -0.05, -0.01), (0.11, 0.05, 0.01), (0.92, 0.9, 0.82), "PROPS")
box("pistol", "dark", (-0.1, -0.02, -0.06), (0.1, 0.02, 0.06), DARK, "PROPS")
box("knife", "steel", (-0.15, -0.01, -0.02), (0.15, 0.01, 0.02), (0.9, 0.9, 0.9), "PROPS")
box("store_tag", "paper", (-0.03, -0.005, -0.05), (0.03, 0.005, 0.05), (1, 1, 1), "PROPS")
box("hundred", "bill", (-0.08, -0.035, -0.002), (0.08, 0.035, 0.002), (0.6, 0.75, 0.55), "PROPS")
box("stain", "stain", (-0.9, -0.7, 0), (0.9, 0.7, 0.005), (0.4, 0.3, 0.15), "PROPS")
box("muzzle", "flash", (-0.15, -0.15, -0.15), (0.15, 0.15, 0.15), (1, 0.95, 0.6), "PROPS")
cyl("bullet_trail", "trail", (0, 0, 0), (0, 0, -2.0), 0.015, (1, 1, 1), "PROPS")
for i in range(12):
    box(f"bill{i}", "bill", (-0.08, -0.035, -0.002), (0.08, 0.035, 0.002), (0.6, 0.75, 0.55), "PROPS")
for i in range(8):
    sphere(f"bubble{i}", "foam", (0, 0, 0), 0.25, (0.95, 0.97, 1.0), "PROPS", (1, 1, 0.2))
for i in range(10):
    sphere(f"smoke{i}", "smoke", (0, 0, 0), 0.6, (0.12, 0.12, 0.12), "PROPS")
box("wake", "wake", (0, -1.2, 0.01), (40, 1.2, 0.02), (0.3, 1.0, 0.55), "PROPS")
box("nav_red", "navred", (-0.05, -0.05, -0.05), (0.05, 0.05, 0.05), (1, 0, 0), "PROPS")
box("nav_green", "navgreen", (-0.05, -0.05, -0.05), (0.05, 0.05, 0.05), (0, 1, 0), "PROPS")
for i in range(2):  # the two boats ahead
    box(f"far_hull{i}", "farhull", (-6, -2, 0), (6, 2, 2.5), (0.15, 0.15, 0.15), "FAR")
    sphere(f"far_light{i}", "farlight", (0, 0, 0), 1.2, (1, 1, 0.92), "FAR")

# ---------- cast: simple blocks, a head and a nose so facing reads ----------
CAST = {"RAY": ((0.5, 0.36, 1.1), 1.78, (0.16, 0.2, 0.32), "box"),
        "TEDDY": ((0.6, 0.5, 1.0), 1.72, (0.92, 0.9, 0.85), "round"),
        "BRANDT": ((0.38, 0.26, 1.2), 1.85, (0.04, 0.04, 0.05), "box")}
for n, (sz, h, rgb, shape) in CAST.items():
    root = bpy.data.objects.new(n, None); COL["CAST"].objects.link(root)  # root at the feet
    bodyh = h - 0.3
    if shape == "round":
        b = sphere(f"{n}_body", n.lower(), (0, 0, bodyh / 2), 0.5, rgb, "CAST", (sz[0], sz[1], bodyh))
    else:
        b = box(f"{n}_body", n.lower(), (-sz[1] / 2, -sz[0] / 2, 0), (sz[1] / 2, sz[0] / 2, bodyh), rgb, "CAST")
    hd = box(f"{n}_head", n.lower() + "_head", (-0.11, -0.1, bodyh + 0.02), (0.11, 0.1, h), (0.8, 0.62, 0.5), "CAST")
    nose = box(f"{n}_nose", n.lower() + "_head", (-0.16, -0.025, bodyh + 0.12), (-0.1, 0.025, bodyh + 0.18), (0.8, 0.62, 0.5), "CAST")
    arm = box(f"{n}_arm", n.lower(), (-0.6, -0.05, -0.05), (0.0, 0.05, 0.05), rgb, "CAST")
    arm.location.z = bodyh - 0.15
    for o in (b, hd, nose, arm): o.parent = root
    if n == "RAY":
        box("RAY_cap", "cap", (-0.2, -0.11, h - 0.03), (0.11, 0.11, h + 0.03), (0.3, 0.35, 0.2), "CAST").parent = root
# faces point toward -x: rotation_euler.z turns them

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
