"""Projection test v4: v3 with all ten frame 06 props as generated meshes (table, stove, trash bin, ceiling lamp,
sandwich plate, shelf, counter items added). Small props are dropped onto the surface under them by ray cast.
v3: v2 with real light on the props. Two passes per shot: the walls from the plate (flat,
as in v2), then the props in Cycles lit by the porthole and the ceiling lamp, with the walls, floor and ceiling as
shadow catchers so the props cast shadows on the plate. Composited here with PIL.
v2: walls only from the empty-room plate (lookbook/refs/frame06_empty_walls_sunburst_A.png),
objects as generated meshes (previz/boat/props/*.glb). Units: feet. Camera at the origin, level, looking +y.
Camera match from the empty plate at 1344 x 576: two vanishing points (left wall x 1873, back wall x -1060),
horizon y 348, corner x 700 (floor 472, ceiling 120). Focal 630 px (16.9 mm on 36 mm) [ASSUMPTION: chosen so the
room is about 12 ft deep with 6.7 ft headroom; the plate alone solves to 38 mm and a 27 ft deep room, which is not a
boat cabin]. With 630 px the two walls meet at about 130 degrees, read as the hull side angling in.
Run: blender -b -P projection_test_frame06_v4.py -- <empty_plate.png> <props_dir> <out_dir> [samples]
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
PLATE, PROPS, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
os.makedirs(OUT, exist_ok=True)
F = 0.3048
W, H = 1344, 576
FPX = 630.0
HY = 348.0
EYE = 2.36
CEIL = 6.7 - EYE
Z0, Z1 = -EYE, CEIL

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
cam_d = bpy.data.cameras.new("cam"); cam_d.sensor_width = 36; cam_d.sensor_fit = "HORIZONTAL"
cam_d.lens = FPX / W * 36; cam_d.shift_y = (HY - H / 2) / W   # horizon below the frame centre: frame shifted up; cam_d.clip_start = 0.05
proj = bpy.data.objects.new("PLATE_CAM", cam_d); S.collection.objects.link(proj)
proj.rotation_euler = (math.radians(90), 0, 0)
S.camera = proj
S.render.resolution_x, S.render.resolution_y = W, H
bpy.context.view_layer.update()

img = bpy.data.images.load(PLATE)
m = bpy.data.materials.new("plate"); m.use_nodes = True
nt = m.node_tree; tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "EXTEND"
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes.active = tex


def quad(name, a, b, c, dd, n=48):
    me = bpy.data.meshes.new(name); verts, faces = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            s, t = i / n, j / n
            verts.append(a.lerp(b, s).lerp(dd.lerp(c, s), t) * F)
    for i in range(n):
        for j in range(n):
            k = i * (n + 1) + j
            faces.append([k, k + n + 1, k + n + 2, k + 1])
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vco = world_to_camera_view(S, proj, me.vertices[me.loops[li].vertex_index].co)
            uv.data[li].uv = (vco.x, vco.y)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    return o


def V(x, y, z):
    return Vector((x, y, z))


C = V((700 - W / 2) * 12.0 / FPX, 12.0, 0)            # room corner, 12 ft away
d1 = V(-(1873 - W / 2) / FPX, -1, 0).normalized()     # along the left wall, from the corner toward the camera
d2 = V(-(-1060 - W / 2) / FPX, -1, 0).normalized()    # along the back wall, from the corner toward the camera
L = C + d1 * 14.0; R = C + d2 * 12.0
quad("leftwall", V(L.x, L.y, Z0), V(C.x, C.y, Z0), V(C.x, C.y, Z1), V(L.x, L.y, Z1))
quad("backwall", V(C.x, C.y, Z0), V(R.x, R.y, Z0), V(R.x, R.y, Z1), V(C.x, C.y, Z1))
quad("floor", V(-14, 0.2, Z0), V(14, 0.2, Z0), V(14, 12.5, Z0), V(-14, 12.5, Z0))
quad("ceiling", V(-14, 0.2, Z1), V(14, 0.2, Z1), V(14, 12.5, Z1), V(-14, 12.5, Z1))

n2 = V(-d2.y, d2.x, 0)              # back wall normal, into the room
if n2.y > 0:
    n2 = -n2


def load_prop(fname, width_ft, base, facing, height_ft=None):
    """import a GLB, size it to width_ft (or height_ft), stand it on base, front toward facing"""
    if not os.path.exists(os.path.join(PROPS, fname)):
        print("missing", fname); return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PROPS, fname))
    objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in objs if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    size = hi - lo
    k = (height_ft * F / size.z) if height_ft else (width_ft * F / max(size.x, size.y))
    root = bpy.data.objects.new(fname, None); S.collection.objects.link(root)
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in objs:
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse = Matrix.Translation(-centre)
    # the generated meshes face +X after import (checked from four sides); turn +X to the requested facing
    yaw = math.atan2(facing.y, facing.x)
    root.scale = (k, k, k)
    root.rotation_euler = (0, 0, yaw)
    root.location = base * F
    for o in meshes:
        for ms in o.data.materials:
            if ms and ms.use_nodes:
                for nd in ms.node_tree.nodes:
                    if nd.type == "TEX_IMAGE":
                        ms.node_tree.nodes.active = nd
                        break
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    print("PLACED", fname, "z %.2f..%.2f ft" % (min(p.z for p in pts) / F, max(p.z for p in pts) / F))
    return root


# objects stand against the back wall: locker by the corner, galley counter under the porthole
loc_base = C + d2 * 1.6 + n2 * 0.85; loc_base.z = Z0
load_prop("prop_locker.glb", 0, loc_base, n2, height_ft=5.0)
gal_base = C + d2 * 4.9 + n2 * 1.05; gal_base.z = Z0
load_prop("prop_galley_counter.glb", 4.0, gal_base, n2)


def drop(x, y):
    """z (ft) of the first surface under (x, y), cast down from just below the ceiling"""
    bpy.context.view_layer.update()
    hit, loc, *_ = S.ray_cast(bpy.context.view_layer.depsgraph, V(x, y, Z1 - 0.05) * F, V(0, 0, -1))
    return loc.z / F if hit else Z0


# low table near the camera (frame 06: top at y 520 at 4.2 ft), receiver and sandwiches on it
TZ = (HY - 520) * 4.0 / FPX
toward_cam = V(0.15, -1, 0).normalized()
load_prop("prop_table.glb", 0, V(-0.3, 4.2, Z0), toward_cam, height_ft=TZ - Z0)   # long side to the camera, as in the frame
load_prop("prop_receiver.glb", 1.05, V(-0.15, 4.4, drop(-0.15, 4.4)), toward_cam)
load_prop("prop_sandwich_plate.glb", 0.95, V(-1.05, 3.85, drop(-1.05, 3.85)), toward_cam)
# trash bin on the floor in front of the counter's left end, stove in the right foreground facing left
bin_base = C + d2 * 2.9 + n2 * 1.6; bin_base.z = Z0
load_prop("prop_trash_bin.glb", 0, bin_base, n2, height_ft=1.7)
load_prop("prop_stove.glb", 0, V(3.9, 4.5, Z0), V(-1, -0.25, 0).normalized(), height_ft=2.5)
# shelf on the back wall above the locker, counter items on the worktop left of the sink
sh_base = C + d2 * 2.2 + n2 * 0.45; sh_base.z = Z0 + 5.15
load_prop("prop_shelf.glb", 1.9, sh_base, n2)
ci = C + d2 * 3.4 + n2 * 0.9
load_prop("prop_counter_items.glb", 1.05, V(ci.x, ci.y, drop(ci.x, ci.y)), n2)


WALLS = [S.objects[n] for n in ("leftwall", "backwall", "floor", "ceiling")]


def wall_point(px, py, back_off=0.0):
    """where the plate pixel (px, py) lands on the back wall (moved back_off ft into the room)"""
    dv = V((px - W / 2) / FPX, 1, (HY - py) / FPX)
    p0 = C + n2 * back_off
    # solve p0 + d2 * s = dv * t in x, y
    a, b, c_, d_ = d2.x, -dv.x, d2.y, -dv.y
    det = a * d_ - b * c_
    s_ = ((-p0.x) * d_ - b * (-p0.y)) / det
    t_ = (a * (-p0.y) - c_ * (-p0.x)) / det
    return dv * t_


# porthole: centre of the daylight disc in the empty plate (963, 166). Daylight comes in through it.
PH = wall_point(963, 166, 0.25)
sun = bpy.data.lights.new("porthole", "AREA"); sun.shape = "DISK"; sun.size = 1.0 * F
sun.energy = 120.0; sun.color = (1.0, 0.95, 0.85)
so = bpy.data.objects.new("porthole_light", sun); S.collection.objects.link(so)
so.location = PH * F
so.rotation_euler = n2.to_track_quat("-Z", "Y").to_euler()
# ceiling lamp of the frame (plate A, x 927 y 80), hanging about 1.3 ft in front of the back wall [ASSUMPTION: lit]
LP = wall_point(927, 80, 1.3); LP.z = min(LP.z, Z1 - 0.5)
lamp = bpy.data.lights.new("lamp", "POINT"); lamp.shadow_soft_size = 0.6 * F
lamp.energy = 60.0; lamp.color = (1.0, 0.92, 0.75)
lo_ = bpy.data.objects.new("ceiling_lamp", lamp); S.collection.objects.link(lo_); lo_.location = LP * F
LAMP_H = 0.55
load_prop("prop_ceiling_lamp.glb", 0, V(LP.x, LP.y, Z1 - LAMP_H), n2, height_ft=LAMP_H)
LP.z = Z1 - LAMP_H - 0.12; lo_.location = LP * F   # bulb just under the shade
S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.28, 0.34, 0.30, 1)   # bounce off the cream-green walls, colour measured against plate A
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2
print("LIGHTS porthole", tuple(round(v, 2) for v in PH), "lamp", tuple(round(v, 2) for v in LP))

PROPS_OBJ = [o for o in S.objects if o.type == "MESH" and o not in WALLS]
S.view_settings.view_transform = "Standard"
cam2_d = cam_d.copy(); cam2 = bpy.data.objects.new("CAM", cam2_d); S.collection.objects.link(cam2); S.camera = cam2
EXPOSURE = float(os.environ.get("EXPO", "1.2"))   # stops, matched to plate A props (locker, counter, receiver means)


def pass_walls(path):
    S.render.engine = "BLENDER_WORKBENCH"
    S.display.shading.light = "FLAT"; S.display.shading.color_type = "TEXTURE"
    S.render.film_transparent = False
    for o in PROPS_OBJ: o.hide_render = True
    for o in WALLS: o.is_shadow_catcher = False
    S.render.filepath = path; bpy.ops.render.render(write_still=True)


def pass_props(path):
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES
    S.cycles.use_denoising = True; S.cycles.max_bounces = 4
    S.render.film_transparent = True; S.view_settings.exposure = EXPOSURE
    S.render.image_settings.color_mode = "RGBA"
    for o in PROPS_OBJ: o.hide_render = False
    for o in WALLS: o.is_shadow_catcher = True
    S.render.filepath = path; bpy.ops.render.render(write_still=True)
    S.view_settings.exposure = 0.0


def shot(name, loc, look=None):
    cam2.location = Vector(loc) * F
    if look is None:
        cam2.rotation_euler = (math.radians(90), 0, 0); cam2_d.shift_y = cam_d.shift_y
    else:
        cam2.rotation_euler = (Vector(look) * F - cam2.location).to_track_quat("-Z", "Y").to_euler(); cam2_d.shift_y = 0
    pass_walls(os.path.join(OUT, "_walls_" + name + ".png"))
    pass_props(os.path.join(OUT, "_props_" + name + ".png"))


porthole = PH
shot("00_plate_camera", (0, 0, 0))
if os.environ.get("ONLY00") != "1":
    shot("01_push_in_2ft", (0, 2, 0))
    shot("03_right_1ft", (1, 0, 0))
    shot("04_right_2ft_aim", (2, 0, 0), porthole)
    shot("05_left_3ft_aim", (-3, 1, 0.5), porthole)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "projection_test_v4.blend"))
print("DONE")
