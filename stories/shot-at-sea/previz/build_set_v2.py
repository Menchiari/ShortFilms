"""Shot at Sea previz v2: the set. Run: blender -b set.blend -P build_set_v2.py -- <out.blend>
Starts from the v1 set (built by build_set.py) and changes it to match the Midjourney frames: an enclosed
wheelhouse at the top of the ladder, segmented mannequins in three clear colors, real light (EEVEE sun and
shadows), underwater fog, and a swell empty that rocks the water against the boat."""
import bpy, bmesh, math, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
S = bpy.context.scene
D = bpy.data
FB = 2.75

# ---------- remove the v1 open helm and the v1 cast ----------
drop = [o for o in D.objects if o.name.startswith(("fb_post", "fb_rail", "ws_")) or o.name in
        ("console", "panel_door", "screen", "wheel", "throttles", "helm_seat", "helm_back", "radio", "antenna")]
drop += list(D.collections["CAST"].objects)
for o in drop:
    D.objects.remove(o, do_unlink=True)


def mat(name, rgb):
    m = D.materials.get(name) or D.materials.new(name); m.diffuse_color = (*rgb, 1); return m


def box(name, c, lo, hi, rgb, col="BOAT", parent=None):
    lo, hi = Vector(lo), Vector(hi)
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); D.collections[col].objects.link(o)
    o.location = (lo + hi) / 2; o.scale = hi - lo; o.data.materials.append(mat(c, rgb)); o.parent = parent
    return o


def cyl(name, c, p0, p1, r, rgb, col="BOAT", verts=12):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); D.collections[col].objects.link(o)
    o.location = (p0 + p1) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(mat(c, rgb)); return o


W, STEEL, DARK = (0.82, 0.8, 0.72), (0.6, 0.62, 0.64), (0.06, 0.06, 0.07)
# ---------- wheelhouse: x -1.65..1.35, y -1.5..1.5, floor FB, roof FB+2.0; windows FB+1.0..FB+1.75 ----------
x0, x1, y0, y1, zl, zh, zt = -1.65, 1.35, -1.5, 1.5, FB + 1.0, FB + 1.75, FB + 2.0
t = 0.08
box("wh_front_low", "wh", (x0, y0, FB), (x0 + t, y1, zl), W); box("wh_front_high", "wh", (x0, y0, zh), (x0 + t, y1, zt), W)
for y in (-1.5, -0.55, 0.5, 1.44):
    box(f"wh_mullion{y}", "wh", (x0, y, zl), (x0 + t, y + 0.06, zh), W)
for s, y in (("p", y0), ("s", y1 - t)):
    box(f"wh_{s}_low", "wh", (x0, y, FB), (x1, y + t, zl), W); box(f"wh_{s}_high", "wh", (x0, y, zh), (x1, y + t, zt), W)
    box(f"wh_{s}_fpost", "wh", (x0, y, zl), (-1.4, y + t, zh), W); box(f"wh_{s}_apost", "wh", (0.7, y, zl), (x1, y + t, zh), W)
    box(f"wh_{s}_mull", "wh", (-0.4, y, zl), (-0.34, y + t, zh), W)
xa = x1 - t
box("wh_aft_a", "wh", (xa, -1.5, FB), (x1, -1.2, zt), W)
box("wh_aft_wlow", "wh", (xa, -1.2, FB), (x1, 0.3, zl), W); box("wh_aft_whigh", "wh", (xa, -1.2, zh), (x1, 0.3, zt), W)
box("wh_aft_b", "wh", (xa, 0.3, FB), (x1, 0.75, zt), W)
box("wh_aft_head", "wh", (xa, 0.75, FB + 1.9), (x1, 1.4, zt), W)
box("wh_aft_c", "wh", (xa, 1.4, FB), (x1, 1.5, zt), W)
box("wh_roof", "whroof", (x0 - 0.15, y0 - 0.12, zt), (x1 + 0.15, y1 + 0.12, zt + 0.1), (0.7, 0.68, 0.62))
# inside
box("console", "console", (-1.57, -1.2, FB), (-1.1, 0.7, FB + 1.0), (0.55, 0.52, 0.46))
box("panel_door", "dark", (-1.12, -0.6, FB + 0.1), (-1.06, -0.1, FB + 0.5), DARK)
cyl("wheel", "dark", (-1.08, -0.35, FB + 1.05), (-1.03, -0.35, FB + 1.05), 0.22, DARK, verts=18)
box("screen", "screen", (-1.5, 0.05, FB + 1.0), (-1.4, 0.45, FB + 1.28), (0.25, 0.75, 0.8))
box("radio", "dark", (-1.55, -1.2, FB + 1.0), (-1.3, -0.85, FB + 1.18), DARK)
box("distress", "reddot", (-1.31, -1.1, FB + 1.05), (-1.29, -1.0, FB + 1.12), (1, 0.05, 0.05))
box("throttles", "steel", (-1.2, 0.45, FB + 1.0), (-1.05, 0.65, FB + 1.15), STEEL)
cyl("helm_post", "steel", (-0.25, -0.35, FB), (-0.25, -0.35, FB + 0.5), 0.05, STEEL)
box("helm_seat", "seat", (-0.5, -0.62, FB + 0.5), (0.0, -0.08, FB + 0.6), (0.18, 0.16, 0.14))
box("helm_back", "seat", (-0.02, -0.62, FB + 0.6), (0.06, -0.08, FB + 1.15), (0.18, 0.16, 0.14))
box("bench", "seat", (-0.3, 0.6, FB), (1.2, 1.4, FB + 0.45), (0.18, 0.16, 0.14))
cyl("antenna", "steel", (0.8, 1.2, zt + 0.1), (0.8, 1.2, zt + 3.4), 0.02, (0.9, 0.9, 0.9))
box("searchlight", "steel", (-1.2, -0.2, zt + 0.1), (-0.9, 0.2, zt + 0.35), STEEL)
box("roof_nav_red", "navred", (-0.6, y0 - 0.14, zt - 0.1), (-0.45, y0 - 0.08, zt + 0.05), (1, 0, 0))
box("roof_nav_green", "navgreen", (-0.6, y1 + 0.08, zt - 0.1), (-0.45, y1 + 0.14, zt + 0.05), (0, 1, 0))
# aft deck of the upper level, rails, the ladder head
for x in (1.35, 2.0, 2.7):
    for y in (-2.0, 2.0):
        cyl(f"rail_post{x}{y}", "steel", (x, y, FB), (x, y, FB + 0.9), 0.025, STEEL)
for y in (-2.0, 2.0):
    cyl(f"rail_side{y}", "steel", (1.35, y, FB + 0.9), (2.7, y, FB + 0.9), 0.025, STEEL)
cyl("rail_aft", "steel", (2.7, -2.0, FB + 0.9), (2.7, 1.0, FB + 0.9), 0.025, STEEL)
cyl("rail_fwd_s", "steel", (-1.65, 1.6, FB + 0.9), (1.35, 1.6, FB + 0.9), 0.02, STEEL)
root = D.objects["BOAT_ROOT"]
for o in D.collections["BOAT"].objects:
    if o is not root and o.parent is None: o.parent = root

# ---------- mannequins: root at the feet, joints as empties, boxes for parts; face points to -x ----------
CAST = {"RAY": dict(h=1.78, w=0.44, body=(0.78, 0.07, 0.05), head=(0.95, 0.62, 0.55), cap=(0.35, 0.03, 0.02)),
        "TEDDY": dict(h=1.72, w=0.54, body=(0.98, 0.82, 0.08), head=(1.0, 0.9, 0.62), cap=None),
        "BRANDT": dict(h=1.86, w=0.4, body=(0.08, 0.28, 0.95), head=(0.62, 0.74, 1.0), cap=None)}


def empty(name, parent, loc):
    e = D.objects.new(name, None); D.collections["CAST"].objects.link(e); e.parent = parent; e.location = loc
    e.empty_display_size = 0.05; return e


def part(name, c, rgb, parent, lo, hi):
    o = box(name, c, lo, hi, rgb, "CAST"); o.parent = parent; return o


for n, k in CAST.items():
    h, w = k["h"], k["w"]; leg = h * 0.52; torso = h * 0.32; hd = h * 0.14
    r = empty(n, None, (0, 0, 0))
    hip = empty(f"{n}_hip", r, (0, 0, leg))
    spine = empty(f"{n}_spine", hip, (0, 0, 0))
    part(f"{n}_torso", n.lower(), k["body"], spine, (-0.13, -w / 2, 0), (0.13, w / 2, torso))
    neck = empty(f"{n}_neck", spine, (0, 0, torso))
    part(f"{n}_head", n.lower() + "_head", k["head"], neck, (-0.11, -0.1, 0.03), (0.11, 0.1, hd + 0.03))
    part(f"{n}_nose", "nose", (0.1, 0.06, 0.05), neck, (-0.16, -0.025, hd * 0.45), (-0.1, 0.025, hd * 0.65))
    if k["cap"]:
        part(f"{n}_cap", "cap", k["cap"], neck, (-0.2, -0.12, hd + 0.01), (0.12, 0.12, hd + 0.08))
    for side, sy in (("L", 1), ("R", -1)):
        sh = empty(f"{n}_arm{side}", spine, (0, sy * (w / 2 + 0.06), torso - 0.04))
        part(f"{n}_armbox{side}", n.lower(), k["body"], sh, (-0.05, -0.05, -h * 0.4), (0.05, 0.05, 0.02))
        lg = empty(f"{n}_leg{side}", hip, (0, sy * w * 0.24, 0))
        part(f"{n}_legbox{side}", n.lower() + "_leg", tuple(0.55 * c for c in k["body"]), lg, (-0.07, -0.08, -leg), (0.07, 0.08, 0))

# ---------- the swell: the water, the sea floor and the far boats rock against the boat ----------
sw = D.objects.new("SWELL", None); S.collection.objects.link(sw)
for c in ("SEA", "UNDERWATER", "FAR"):
    for o in D.collections[c].objects:
        if o.parent is None: o.parent = sw

# ---------- light ----------
sun = D.objects.new("SUN", D.lights.new("SUN", "SUN")); S.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.angle = math.radians(1.5); sun.rotation_euler = (math.radians(35), 0, math.radians(-30))
lamp = D.objects.new("HELM_LAMP", D.lights.new("HELM_LAMP", "POINT")); S.collection.objects.link(lamp)
lamp.location = (-1.0, 0.25, FB + 1.6); lamp.data.energy = 0; lamp.data.color = (0.5, 0.9, 1.0); lamp.data.shadow_soft_size = 0.2
salon = D.objects.new("SALON_LAMP", D.lights.new("SALON_LAMP", "POINT")); D.collections["SALON"].objects.link(salon)
salon.location = (1.0, 0.0, 2.4); salon.data.energy = 120; salon.data.color = (1.0, 0.85, 0.65)
port = D.objects.new("PORT_LIGHT", D.lights.new("PORT_LIGHT", "SPOT")); D.collections["SALON"].objects.link(port)
port.location = (0.5, 2.4, 2.0); port.rotation_euler = (math.radians(-70), 0, math.radians(180)); port.data.energy = 300
port.data.spot_size = math.radians(40); port.data.color = (1.0, 0.95, 0.85)

# ---------- materials: node shaders, glow, the sea, and fog that takes over when the camera is under water ----------
g = D.node_groups.new("UWFOG", "ShaderNodeTree")
g.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
N, L = g.nodes, g.links
go = N.new("NodeGroupOutput"); cd = N.new("ShaderNodeCameraData")
under = N.new("ShaderNodeValue"); under.name = "under"; under.outputs[0].default_value = 0
vis = N.new("ShaderNodeValue"); vis.name = "vis"; vis.outputs[0].default_value = 9.0
rgb = N.new("ShaderNodeRGB"); rgb.name = "fogcolor"; rgb.outputs[0].default_value = (0.03, 0.2, 0.22, 1)
dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; L.new(cd.outputs["View Distance"], dv.inputs[0]); L.new(vis.outputs[0], dv.inputs[1])
ng = N.new("ShaderNodeMath"); ng.operation = "MULTIPLY"; L.new(dv.outputs[0], ng.inputs[0]); ng.inputs[1].default_value = -1
ex = N.new("ShaderNodeMath"); ex.operation = "POWER"; ex.inputs[0].default_value = math.e; L.new(ng.outputs[0], ex.inputs[1])
om = N.new("ShaderNodeMath"); om.operation = "SUBTRACT"; om.inputs[0].default_value = 1; L.new(ex.outputs[0], om.inputs[1])
mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(om.outputs[0], mu.inputs[0]); L.new(under.outputs[0], mu.inputs[1])
L.new(mu.outputs[0], go.inputs["Fac"]); L.new(rgb.outputs[0], go.inputs["Color"])

GLOW = {"farlight": 30, "navred": 6, "navgreen": 6, "screen": 3, "wake": 1.2, "strobe": 25, "flash": 40, "reddot": 4,
        "porthole": 6, "trail": 8}
for m in list(D.materials):
    m.use_nodes = True; nt = m.node_tree; nodes, links = nt.nodes, nt.links
    out = next(n for n in nodes if n.bl_idname == "ShaderNodeOutputMaterial")
    col = tuple(m.diffuse_color)
    if m.name == "sea":
        for n in list(nodes):
            if n.name != out.name: nodes.remove(n)
        top = nodes.new("ShaderNodeBsdfPrincipled"); top.inputs["Base Color"].default_value = (0.03, 0.17, 0.2, 1)
        top.inputs["Roughness"].default_value = 0.18
        nz = nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
        bp = nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; links.new(nz.outputs[0], bp.inputs["Height"])
        links.new(bp.outputs[0], top.inputs["Normal"])
        bot = nodes.new("ShaderNodeEmission"); bot.inputs[0].default_value = (0.45, 0.78, 0.82, 1); bot.inputs[1].default_value = 1.6
        lp = nodes.new("ShaderNodeNewGeometry"); mx = nodes.new("ShaderNodeMixShader")
        links.new(lp.outputs["Backfacing"], mx.inputs[0]); links.new(top.outputs[0], mx.inputs[1]); links.new(bot.outputs[0], mx.inputs[2])
        shader = mx.outputs[0]
    elif m.name in GLOW:
        for n in list(nodes):
            if n.name != out.name: nodes.remove(n)
        em = nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = col; em.inputs[1].default_value = GLOW[m.name]
        shader = em.outputs[0]
    else:
        bs = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bs is None:
            bs = nodes.new("ShaderNodeBsdfPrincipled")
        if not any(n.type == "TEX_IMAGE" for n in nodes):
            bs.inputs["Base Color"].default_value = col
        bs.inputs["Roughness"].default_value = 0.75
        shader = bs.outputs[0]
    fg = nodes.new("ShaderNodeGroup"); fg.node_tree = g
    fe = nodes.new("ShaderNodeEmission"); links.new(fg.outputs["Color"], fe.inputs[0])
    mx2 = nodes.new("ShaderNodeMixShader"); links.new(fg.outputs["Fac"], mx2.inputs[0])
    links.new(shader, mx2.inputs[1]); links.new(fe.outputs[0], mx2.inputs[2]); links.new(mx2.outputs[0], out.inputs[0])

w = S.world; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.62, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5

S.render.engine = "BLENDER_EEVEE_NEXT"
e = S.eevee; e.taa_render_samples = 1; e.use_raytracing = False
S.render.film_transparent = False
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = -0.3
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
