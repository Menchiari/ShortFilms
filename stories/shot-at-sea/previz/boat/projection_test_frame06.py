"""Projection test: frame 06 clean plate A (lookbook/refs/frame06_clean_sunburst_A.png) projected from a matched
camera onto simple geometry fitted to the plate, then rendered from the plate camera and from moved cameras.
Units: feet. Camera at the origin, level, looking +y; z up; eye 2.72 ft over the floor (read from the plate).
Camera match (from the plate at 1344 x 576): horizon y 365, back wall fronto-parallel, left wall angled,
lens 18 mm on a 36 mm sensor [ASSUMPTION: the plate has no second vanishing point to solve the focal length].
Run: blender -b -P projection_test_frame06.py -- <plate.png> <out_dir>
"""
import bpy, sys, os, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
PLATE, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
F = 0.3048
W, H = 1344, 576
FPX = 672.0            # focal length in pixels at 1344 wide (18 mm on 36 mm)
HY = 365.0             # horizon row
EYE = 2.72
CEIL = 6.7 - EYE

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 18; cam_d.sensor_width = 36; cam_d.sensor_fit = "HORIZONTAL"
cam_d.shift_y = -(HY - H / 2) / W; cam_d.clip_start = 0.05
proj = bpy.data.objects.new("PLATE_CAM", cam_d); S.collection.objects.link(proj)
proj.location = (0, 0, 0); proj.rotation_euler = (math.radians(90), 0, 0)
S.camera = proj
S.render.resolution_x, S.render.resolution_y = W, H
bpy.context.view_layer.update()

img = bpy.data.images.load(PLATE)
m = bpy.data.materials.new("plate"); m.use_nodes = True
nt = m.node_tree; tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "EXTEND"
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes.active = tex


def px(u, v, d):
    """world point (feet) seen at plate pixel (u, v) at depth d"""
    return Vector(((u - W / 2) * d / FPX, d, (HY - v) * d / FPX))


def quad(name, a, b, c, dd, n=40):
    """grid between corners a-b-c-d (feet), UVs projected from the plate camera"""
    me = bpy.data.meshes.new(name); verts, faces = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            s, t = i / n, j / n
            p = a.lerp(b, s).lerp(dd.lerp(c, s), t)
            verts.append(p * F)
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


D = 9.5                                   # back wall depth
Z0, Z1 = -EYE, CEIL
cx = px(605, 0, D).x                      # corner of the left wall and the back wall
# back wall, left wall (angled, as read from its ceiling and floor lines), floor, ceiling
quad("backwall", V(cx, D, Z0), V(14, D, Z0), V(14, D, Z1), V(cx, D, Z1))
A = V(-5.56, 7.75, 0); C = V(cx, D, 0); E = C + (A - C) * 1.6
quad("leftwall", V(E.x, E.y, Z0), V(cx, D, Z0), V(cx, D, Z1), V(E.x, E.y, Z1))
quad("floor", V(-10, 0.3, Z0), V(14, 0.3, Z0), V(14, D, Z0), V(-10, D, Z0))
quad("ceiling", V(-10, 0.3, Z1), V(14, 0.3, Z1), V(14, D, Z1), V(-10, D, Z1))


def box_from_px(name, u0, u1, vtop, d_front, d_back, zbot=Z0):
    a = px(u0, vtop, d_front); b = px(u1, vtop, d_front)
    x0, x1, zt = a.x, b.x, a.z
    quad(name + "_front", V(x0, d_front, zbot), V(x1, d_front, zbot), V(x1, d_front, zt), V(x0, d_front, zt))
    quad(name + "_top", V(x0, d_front, zt), V(x1, d_front, zt), V(x1, d_back, zt), V(x0, d_back, zt))
    quad(name + "_left", V(x0, d_back, zbot), V(x0, d_front, zbot), V(x0, d_front, zt), V(x0, d_back, zt))
    quad(name + "_right", V(x1, d_front, zbot), V(x1, d_back, zbot), V(x1, d_back, zt), V(x1, d_front, zt))


box_from_px("locker", 665, 900, 270, 8.4, D)
box_from_px("counter", 890, 1290, 348, 7.9, D)
# low table with the receiver and the sandwiches (close to the camera), right foreground stove, left foreground post
TZ = px(0, 520, 4.0).z
tl, tr = px(330, 520, 4.0).x, px(770, 520, 4.0).x
quad("table_top", V(tl, 3.3, TZ), V(tr, 3.3, TZ), V(tr, 4.7, TZ), V(tl, 4.7, TZ))
quad("table_front", V(tl, 3.3, Z0), V(tr, 3.3, Z0), V(tr, 3.3, TZ), V(tl, 3.3, TZ))
r0, r1 = px(555, 0, 4.3).x, px(745, 0, 4.3).x; rt = px(0, 335, 4.3).z
quad("receiver", V(r0, 4.3, TZ), V(r1, 4.3, TZ), V(r1, 4.3, rt), V(r0, 4.3, rt))
b0, b1 = px(455, 0, 3.8).x, px(670, 0, 3.8).x; bt = px(0, 450, 3.8).z
quad("bag", V(b0, 3.8, TZ), V(b1, 3.8, TZ), V(b1, 3.8, bt), V(b0, 3.8, bt))
box_from_px("stove", 1040, 1400, 378, 3.0, 4.6)
p0, p1 = px(-40, 0, 1.5).x, px(210, 0, 1.5).x
quad("post", V(p0, 1.5, Z0), V(p1, 1.5, Z0), V(p1, 1.5, Z1), V(p0, 1.5, Z1))

S.render.engine = "BLENDER_WORKBENCH"
S.display.shading.light = "FLAT"; S.display.shading.color_type = "TEXTURE"
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format = "PNG"
cam2_d = cam_d.copy(); cam2 = bpy.data.objects.new("CAM", cam2_d); S.collection.objects.link(cam2); S.camera = cam2


def shot(name, loc, look=None, lens=18):
    cam2.location = Vector(loc) * F
    cam2_d.lens = lens
    if look is None:
        cam2.rotation_euler = (math.radians(90), 0, 0)
    else:
        cam2.rotation_euler = (Vector(look) * F - cam2.location).to_track_quat("-Z", "Y").to_euler()
        cam2_d.shift_y = 0
    S.render.filepath = os.path.join(OUT, "proj_" + name + ".png")
    bpy.ops.render.render(write_still=True)
    cam2_d.shift_y = cam_d.shift_y


porthole = px(968, 165, D)
shot("00_plate_camera", (0, 0, 0))
shot("01_push_in_2ft", (0, 2, 0))
shot("02_left_1ft", (-1, 0, 0))
shot("03_right_1ft", (1, 0, 0))
shot("04_right_2ft_aim", (2, 0, 0), porthole)
shot("05_left_3ft_aim", (-3, 1, 0.5), porthole)
shot("06_up_1ft", (0, 0, 1))
print("DONE")
