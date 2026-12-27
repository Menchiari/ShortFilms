"""Miss Alma v9: v8 pushed toward photoreal (render, compare with the frame 06 plate, fix, repeat).
Opens v7/miss_alma_boat_v7.blend (geometry from build_boat_v7.py) and:
1. swaps the flat colours for textured PBR materials (tileable textures in textures/, box-projected in world space,
   so no UVs are needed and every surface keeps the same texture scale);
2. replaces the v7 block props with the generated meshes in props/*.glb, fitted into the same boxes, front turned
   into the room (the generated meshes face +X after import);
3. lights it for Cycles: sky and sun outside, daylight through the ports and windows, the cabin lamps inside;
4. renders the storyboard cameras and saves v8/miss_alma_boat_v8.blend with its images unpacked to v8/maps/.
Units: feet. x from the bow, y+ starboard, z up from the waterline.
Run: blender -b v7/miss_alma_boat_v7.blend -P dress_v8.py -- <boat_dir> [samples] [only_camera]
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
ROOT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 64
ONLY = argv[2] if len(argv) > 2 else None
OUT = os.path.join(ROOT, "v9"); os.makedirs(OUT, exist_ok=True)
TEX, PROPS = os.path.join(ROOT, "textures"), os.path.join(ROOT, "props")
F = 0.3048
D, S = bpy.data, bpy.context.scene


def P(x, y, z):
    return Vector(((x - 24.0) * F, y * F, z * F))


# ---------------- 1. materials ----------------
def tex_chain(nt, file, size_ft, rough=0.8, tint=None, metal=0.0, bump=0.3, grime=0.5):
    """box-projected tileable texture into node tree nt; returns the BSDF output socket.
    grime darkens corners and contact edges (ambient occlusion), the way dirt collects in a real cabin."""
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Metallic"].default_value = metal
    path = os.path.join(TEX, file)
    if not os.path.exists(path):
        print("TEXTURE MISSING", file); b.inputs["Base Color"].default_value = (*(tint or (0.6, 0.6, 0.6)), 1)
        return b.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (size_ft * F),) * 3
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True)
    t.projection = "BOX"; t.projection_blend = 0.25
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    col = t.outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0; mix.inputs["B"].default_value = (*tint, 1)
        nt.links.new(col, mix.inputs["A"]); col = mix.outputs["Result"]
    if grime > 0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.35
        g = nt.nodes.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"
        g.inputs["Factor"].default_value = grime
        nt.links.new(col, g.inputs["A"]); nt.links.new(ao.outputs["AO"], g.inputs["B"]); col = g.outputs["Result"]
    nt.links.new(col, b.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(t.outputs["Color"], bw.inputs["Color"])
    # roughness varies with the texture: dark stains and rust are duller than clean paint
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = min(1, rough + 0.2)
    rr.inputs["To Max"].default_value = max(0.05, rough - 0.2)
    nt.links.new(bw.outputs["Val"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump
    bu.inputs["Distance"].default_value = 0.003
    nt.links.new(bw.outputs["Val"], bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    return b.outputs[0]


PH = os.path.join(TEX, "polyhaven")


def streaks(nt, col, amount, rgb=(0.30, 0.15, 0.05), width_per_m=35.0, length_m=0.9):
    """vertical rust and water streaks (long in z, thin across): what 20 years of drips leave under every fitting"""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (width_per_m, width_per_m, 1.0 / length_m)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    big = nt.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 1.2      # streaks gather in patches
    nt.links.new(geo.outputs["Position"], big.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeMapRange"); r1.inputs["From Min"].default_value = 0.56; r1.inputs["From Max"].default_value = 0.72
    nt.links.new(nz.outputs["Fac"], r1.inputs["Value"])
    r2 = nt.nodes.new("ShaderNodeMapRange"); r2.inputs["From Min"].default_value = 0.42; r2.inputs["From Max"].default_value = 0.62
    nt.links.new(big.outputs["Fac"], r2.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(r1.outputs["Result"], mm.inputs[0]); nt.links.new(r2.outputs["Result"], mm.inputs[1])
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY"; ma.inputs[1].default_value = amount
    nt.links.new(mm.outputs[0], ma.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["B"].default_value = (*[c * 2.2 for c in rgb], 1)
    nt.links.new(ma.outputs[0], mx.inputs["Factor"]); nt.links.new(col, mx.inputs["A"])
    return mx.outputs["Result"]


def waterline(nt, col):
    """dark scum band at the waterline and growth below it, fading up into the paint"""
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.12
    ad.inputs[2].default_value = -0.06
    nt.links.new(nz.outputs["Fac"], ad.inputs[0])
    zz = nt.nodes.new("ShaderNodeMath"); zz.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], zz.inputs[0]); nt.links.new(ad.outputs[0], zz.inputs[1])
    band = nt.nodes.new("ShaderNodeMapRange"); band.inputs["From Min"].default_value = 0.30; band.inputs["From Max"].default_value = 0.0
    nt.links.new(zz.outputs[0], band.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
    mx.inputs["B"].default_value = (0.05, 0.05, 0.025, 1)
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.85
    nt.links.new(band.outputs["Result"], fm.inputs[0]); nt.links.new(fm.outputs[0], mx.inputs["Factor"])
    nt.links.new(col, mx.inputs["A"]); return mx.outputs["Result"]


def ph_chain(nt, asset, size_ft, tint=None, grime=0.5, bump=1.0, rough_mul=1.0, rust=0.0, wl=False):
    """scanned Poly Haven PBR set (colour, roughness, normal), box-projected in world space; returns the BSDF output"""
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (size_ft * F),) * 3
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    def img(tag, colour):
        path = os.path.join(PH, asset, "%s_%s_s.jpg" % (asset, tag))   # packed copies: colour 2k, others 1k
        if not os.path.exists(path):
            return None
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True)
        if not colour:
            t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("diff", True); r = img("rough", False); n = img("nor", False)
    col = d.outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0; mix.inputs["B"].default_value = (*tint, 1)
        nt.links.new(col, mix.inputs["A"]); col = mix.outputs["Result"]
    if grime > 0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.35
        g = nt.nodes.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"
        g.inputs["Factor"].default_value = grime
        nt.links.new(col, g.inputs["A"]); nt.links.new(ao.outputs["AO"], g.inputs["B"]); col = g.outputs["Result"]
    if rust > 0:
        col = streaks(nt, col, rust)
    if wl:
        col = waterline(nt, col)
    nt.links.new(col, b.inputs["Base Color"])
    if r:
        rm = nt.nodes.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough_mul
        rm.use_clamp = True
        nt.links.new(r.outputs["Color"], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return b.outputs[0]


def ph_mat(name, asset, size_ft, **kw):
    m = D.materials.new("v9_" + name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    nt.links.new(ph_chain(nt, asset, size_ft, **kw), nt.nodes["Material Output"].inputs["Surface"])
    return m


def tex_mat(name, file, size_ft, rough=0.8, tint=None, metal=0.0, bump=0.3, grime=0.5):
    m = D.materials.new("v9_" + name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    nt.links.new(tex_chain(nt, file, size_ft, rough, tint, metal, bump, grime), nt.nodes["Material Output"].inputs["Surface"])
    return m


M = {   # scanned CC0 sets from Poly Haven (textures/polyhaven), tinted toward the frame 06 palette
    "deck": ph_mat("deck", "weathered_planks", 6.0, grime=0.4),
    "wall": ph_mat("cabin_wall", "distressed_painted_planks", 5.0, tint=(1.05, 1.0, 0.78), grime=0.7, rust=0.9),
    "ceiling": ph_mat("cabin_ceiling", "white_plaster_rough_01", 5.0, tint=(0.85, 0.82, 0.7), grime=0.7),
    "floor": ph_mat("cabin_floor", "old_wood_floor", 5.0, grime=0.6),
    "wood": ph_mat("wood_panel", "dark_wooden_planks", 5.0, grime=0.5),
    "vinyl": ph_mat("red_vinyl", "leather_red_02", 2.5, grime=0.5),
    "teal": ph_mat("teal_metal", "green_metal_rust", 4.0, tint=(0.75, 1.0, 1.0), grime=0.5),
    "whwall": ph_mat("wheelhouse_wall", "distressed_painted_planks", 5.0, tint=(1.25, 1.25, 1.2), grime=0.6, rust=0.6),
}
def hull_with_inside():
    m = D.materials.new("v9_hull_and_cabin"); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    outside = ph_chain(nt, "painted_plaster_wall", 8.0, tint=(1.35, 1.33, 1.28), grime=0.3, bump=0.4, rough_mul=0.7,
                       rust=0.55, wl=True)
    inside = ph_chain(nt, "distressed_painted_planks", 5.0, tint=(1.05, 1.0, 0.78), grime=0.7, rust=0.9)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (P(20.6, 0, 0).x, 0.0, 1.8 * F * 3.3)
    nt.links.new(geo.outputs["Position"], sub.inputs[0])
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    nt.links.new(sub.outputs[0], dot.inputs[0]); nt.links.new(geo.outputs["Normal"], dot.inputs[1])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs["Value"], lt.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    def rng(sock, lo, hi):
        a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "GREATER_THAN"; a1.inputs[1].default_value = lo
        a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "LESS_THAN"; a2.inputs[1].default_value = hi
        nt.links.new(sock, a1.inputs[0]); nt.links.new(sock, a2.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(a1.outputs[0], mm.inputs[0]); nt.links.new(a2.outputs[0], mm.inputs[1]); return mm.outputs[0]
    fac = lt.outputs[0]
    for sock, lo, hi in ((sep.outputs["X"], P(12.5, 0, 0).x, P(28.7, 0, 0).x), (sep.outputs["Z"], 2.2 * F, 9.2 * F)):
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(fac, mm.inputs[0]); nt.links.new(rng(sock, lo, hi), mm.inputs[1]); fac = mm.outputs[0]
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fac, mx.inputs[0])
    nt.links.new(outside, mx.inputs[1]); nt.links.new(inside, mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


M["hull"] = hull_with_inside()
glass = D.materials.new("v8_glass"); glass.use_nodes = True
gn = glass.node_tree; gn.nodes.remove(gn.nodes["Principled BSDF"])
tr = gn.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.85, 0.9, 0.9, 1)
gn.links.new(tr.outputs[0], gn.nodes["Material Output"].inputs["Surface"])
metal = D.materials.new("v8_metal"); metal.use_nodes = True
mb = metal.node_tree.nodes["Principled BSDF"]
mb.inputs["Metallic"].default_value = 1.0; mb.inputs["Base Color"].default_value = (0.22, 0.22, 0.21, 1)
mn = metal.node_tree.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 40.0
mr = metal.node_tree.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.25; mr.inputs["To Max"].default_value = 0.6
metal.node_tree.links.new(mn.outputs["Fac"], mr.inputs["Value"]); metal.node_tree.links.new(mr.outputs["Result"], mb.inputs["Roughness"])
day = D.materials.new("v8_daylight"); day.use_nodes = True
dn = day.node_tree; dn.nodes.remove(dn.nodes["Principled BSDF"])
em = dn.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.97, 0.9, 1); em.inputs["Strength"].default_value = 6.0
dn.links.new(em.outputs[0], dn.nodes["Material Output"].inputs["Surface"])

BY_COLOUR = {   # v7 colour tuple (as written in the material name) -> v8 material
    "(0.86, 0.84, 0.78)": "hull", "(0.9, 0.89, 0.85)": "hull", "(0.72, 0.62, 0.46)": "deck",
    "(0.78, 0.74, 0.6)": "wall", "(0.72, 0.68, 0.52)": "wall", "(0.5, 0.36, 0.22)": "wood",
    "(0.42, 0.28, 0.16)": "wood", "(0.35, 0.22, 0.12)": "wood", "(0.45, 0.3, 0.16)": "floor",
    "(0.55, 0.08, 0.07)": "vinyl", "(0.2, 0.32, 0.3)": "teal",
    "(0.85, 0.83, 0.75)": "whwall", "(0.85, 0.85, 0.82)": "whwall", "(0.85, 0.85, 0.8)": "whwall",
    "(0.35, 0.3, 0.25)": "vinyl", "(0.82, 0.8, 0.72)": "whwall", "(0.6, 0.55, 0.45)": "deck",
}
for o in D.objects:
    if o.type != "MESH" or not o.data.materials:
        continue
    for i, ms in enumerate(o.data.materials):
        if ms is None:
            continue
        n = ms.name
        if "(0.06, 0.09, 0.12)" in n or n.startswith(("glass", "portglass")):
            o.data.materials[i] = glass; continue
        if n.startswith("i_portlight") or "(1.0, 0.98, 0.9)" in n:
            o.data.materials[i] = day; continue
        if "(0.7, 0.72, 0.74)" in n:
            o.data.materials[i] = metal; continue
        key = next((k for k in BY_COLOUR if k in n), None)
        if key:
            mk = BY_COLOUR[key]
            if o.name.startswith("i_") and mk == "deck":
                mk = "floor"
            if o.name.startswith("i_") and o.location.x / F + 24 < 17.6 and mk == "wall":
                mk = "whwall"                       # wheelhouse forward of the bulkhead: dirty white paint (frame 16)
            o.data.materials[i] = M[mk]
# the inside of the deckhouse roof reads as cabin ceiling: give the roof's underside the ceiling texture is not
# possible per face without UVs, so a thin ceiling liner is added under the roof inside the salon and wheelhouse
bpy.ops.mesh.primitive_cube_add(size=1)
c = bpy.context.object; c.name = "v8_ceiling"
c.location = P((12.9 + 28.4) / 2, 0, 8.86); c.scale = Vector((15.4, 11.6, 0.02)) * F
c.data.materials.append(M["ceiling"])
c2 = c.copy(); c2.data = c.data.copy(); S.collection.objects.link(c2); c2.location = P(8.8, 0, 6.05)
c2.scale = Vector((7.4, 11.0, 0.02)) * F                          # forward cabin below
c2.name = "v8_ceiling_fwd"


ring = D.materials.new("v9_port_ring"); ring.use_nodes = True
rb = ring.node_tree.nodes["Principled BSDF"]; rb.inputs["Base Color"].default_value = (0.16, 0.11, 0.06, 1)
rb.inputs["Metallic"].default_value = 1.0; rb.inputs["Roughness"].default_value = 0.4
for o in D.objects:
    if o.name.startswith("i_portring"):
        o.data.materials.clear(); o.data.materials.append(ring)

def gbox(name, lo, hi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    lo, hi = P(*lo), P(*hi); o.location = (lo + hi) / 2; o.scale = hi - lo
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); return o


def gcyl(name, p0, p1, r_ft, mat, verts=16):
    a, b = P(*p0), P(*p1); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r_ft * F, depth=d.length)
    o = bpy.context.object; o.name = name; o.location = (a + b) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(mat); return o


paint_dark = ph_mat("trim_paint", "distressed_painted_planks", 3.0, tint=(0.62, 0.58, 0.42), grime=0.8, rust=0.5)
for rg in [o for o in D.objects if o.name.startswith("i_portring")]:
    c = rg.matrix_world.translation; r = max(rg.dimensions.x, rg.dimensions.z) / 2 / F
    side = 1 if c.y > 0 else -1; cx, cy, cz = c.x / F + 24, c.y / F, c.z / F
    gbox(rg.name.replace("ring", "plate"), (cx - r - 0.35, cy - side * 0.02, cz - r - 0.3),
         (cx + r + 0.35, cy + side * 0.04, cz + r + 0.3), paint_dark)
    for k, ang in enumerate((40, 140, 220, 320)):      # brass dogs that clamp the glass
        a = math.radians(ang); dx, dz = math.cos(a) * (r + 0.12), math.sin(a) * (r + 0.12)
        gcyl("%s_dog%d" % (rg.name, k), (cx + dx, cy, cz + dz), (cx + dx, cy - side * 0.22, cz + dz), 0.05, ring, 10)
# conduits and cable runs along the salon ceiling, one dropping to the electrical box
for y, r in ((5.45, 0.07), (5.25, 0.045), (-5.4, 0.06)):
    gcyl("v9_conduit_%s" % y, (17.8, y, 8.62), (28.4, y, 8.62), r, metal)
gcyl("v9_conduit_drop", (18.3, 5.45, 8.62), (18.3, 5.45, 6.8), 0.05, metal)
gcyl("v9_cable_drop", (21.15, 5.7, 8.6), (21.15, 5.7, 6.3), 0.03, metal)
# baseboards where wall meets floor (dirt and wear collect here)
for name, lo, hi in (("v9_base_S", (17.8, 5.72, 2.3), (28.45, 5.86, 2.72)), ("v9_base_P", (17.8, -5.86, 2.3), (28.45, -5.72, 2.72)),
                     ("v9_base_A", (28.3, -5.8, 2.3), (28.45, 5.8, 2.72))):
    gbox(name, lo, hi, paint_dark)

# no sharp edges anywhere (Leonard): every boat mesh gets a small rounded bevel with hardened normals,
# so edges catch a highlight like real paint over a rounded corner
for o in D.objects:
    if o.type != "MESH" or o.name.startswith(("v8_sea", "prop_")) or (o.parent and o.parent.name.startswith("prop_")):
        continue
    if not o.data.polygons:
        continue
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("round_edges", "BEVEL"); bv.width = 0.012; bv.segments = 3
    bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(30); bv.harden_normals = True; bv.use_clamp_overlap = True

o = D.objects.get("i_dcab")
if o:
    o.scale.x *= 1.0 / 1.4; o.location.x = P(27.85, 0, 0).x     # was x 25.4-26.8, covering the port at x 26.6
o = D.objects.get("i_papers")
if o:
    o.data.materials[0] = M["ceiling"]                          # stained paper instead of flat white

# ---------------- 2. props ----------------
def bbox(names):
    pts = []
    for n in names:
        o = D.objects.get(n)
        if o:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    if not pts:
        return None
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def place(glb, box, facing, anchor="floor", hide=(), fill=1.0, fit="all"):
    """fit the mesh uniformly inside box (lo, hi in metres), front (+X) toward facing, then hide the v7 blocks.
    fit="z": match the box height (furniture with a known height); the footprint may then exceed the box by 25%."""
    path = os.path.join(PROPS, glb)
    if not os.path.exists(path):
        print("PROP MISSING", glb); return None
    for n in hide:
        o = D.objects.get(n)
        if o:
            o.hide_render = True; o.hide_viewport = True
    before = set(D.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in D.objects if o not in before]
    root = D.objects.new("prop_" + glb[5:-4], None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    yaw = math.atan2(facing.y, facing.x)
    root.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mlo = Vector([min(p[i] for p in pts) for i in range(3)]); mhi = Vector([max(p[i] for p in pts) for i in range(3)])
    lo, hi = box
    ks = [(hi[i] - lo[i]) / max(mhi[i] - mlo[i], 1e-6) for i in range(3)]
    kz = None
    if fit == "z":            # known height, footprint may exceed the box by 25%
        k = min(ks[2], 1.25 * ks[0], 1.25 * ks[1])
    elif fit == "stretch":    # footprint fits the box, height stretched to the box (tables: longer legs)
        k = min(ks[0], ks[1]); kz = ks[2]
    else:                     # axes to fit, e.g. "yz" for a thin wheel whose depth the v7 block gets wrong
        k = min(ks["xyz".index(c)] for c in ("xyz" if fit == "all" else fit))
    k *= fill
    root.scale = (k, k, kz or k)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mlo = Vector([min(p[i] for p in pts) for i in range(3)]); mhi = Vector([max(p[i] for p in pts) for i in range(3)])
    tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    cur = Vector(((mlo.x + mhi.x) / 2, (mlo.y + mhi.y) / 2, 0))
    if anchor == "floor":
        tgt.z, cur.z = lo.z, mlo.z
    elif anchor == "top":
        tgt.z, cur.z = hi.z, mhi.z
    else:
        tgt.z, cur.z = (lo.z + hi.z) / 2, (mlo.z + mhi.z) / 2
    root.location += tgt - cur
    # lighter mesh for small props (keeps the .blend small): faces by final size
    size_ft = max(mhi[i] - mlo[i] for i in range(3)) / F
    target = 6000 if size_ft < 1.5 else 15000 if size_ft < 4 else 30000
    for o in meshes:
        n = len(o.data.polygons)
        if n > target * 1.1:
            md = o.modifiers.new("dec", "DECIMATE"); md.ratio = target / n
            bpy.context.view_layer.objects.active = o
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier="dec")
    print("PROP", glb, "scale %.3f" % k, "size %.1f ft" % size_ft)
    return root


def box_ft(lo, hi):
    return P(*lo), P(*hi)


IN_Y, OUT_Y, AFT, FWD = Vector((0, -1, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0))
# salon (frame 06 and 17)
place("prop_locker.glb", bbox(["i_locker"]), IN_Y, fit="z", hide=["i_locker"])
place("prop_galley_counter.glb", bbox(["i_cabS", "i_counterS", "i_sink", "i_faucet"]), IN_Y,
      hide=["i_cabS", "i_counterS", "i_sink", "i_faucet"])
place("prop_counter_items.glb", box_ft((21.3, 4.6, 5.3), (22.4, 5.7, 6.2)), IN_Y)
place("prop_shelf.glb", bbox(["i_shelves", "i_shelves2"]), IN_Y, anchor="center", hide=["i_shelves", "i_shelves2"])
place("prop_ceiling_lamp.glb", bbox(["i_lamp"]), IN_Y, anchor="top", hide=["i_lamp"])
place("prop_trash_bin.glb", bbox(["i_bin"]), IN_Y, fit="z", hide=["i_bin"])
place("prop_table.glb", bbox(["i_table", "i_tpost"]), IN_Y, fit="stretch", hide=["i_table", "i_tpost"])
tz = bbox(["i_table"])[1].z / F - 0.05
place("prop_receiver.glb", box_ft((19.6, -2.0, tz), (20.5, -1.2, tz + 1.1)), IN_Y, hide=["i_receiver"])
place("prop_sandwich_plate.glb", box_ft((20.5, -2.9, tz), (21.3, -2.0, tz + 0.5)), IN_Y, hide=["i_plate"])
place("prop_stove.glb", bbox(["i_stove", "i_stovetop"]), OUT_Y, fit="z", hide=["i_stove", "i_stovetop"])
place("prop_dinette_bench.glb", bbox(["i_bench", "i_benchback"]), IN_Y, fit="z", hide=["i_bench", "i_benchback"])
place("prop_dinette_table.glb", bbox(["i_dtable", "i_dpost"]), IN_Y, fit="stretch", hide=["i_dtable", "i_dpost"])
dz = bbox(["i_dtable"])[1].z / F - 0.05
place("prop_handheld_radio.glb", box_ft((26.0, 2.6, dz), (26.4, 3.0, dz + 1.0)), IN_Y)
place("prop_radio_stack.glb", bbox(["i_radio"]), IN_Y, anchor="center", fit="xz", hide=["i_radio"])
# wheelhouse (frames 11, 14, 16)
place("prop_helm_chair.glb", bbox(["i_chair", "i_chairback", "i_chairpost"]), FWD, fit="z",
      hide=["i_chair", "i_chairback", "i_chairpost"])
place("prop_steering_wheel.glb", bbox(["i_wheel"]), AFT, anchor="center", hide=["i_wheel"], fit="yz")
place("prop_chart_plotter.glb", box_ft((14.2, 3.5, 5.9), (15.0, 4.9, 6.9)), AFT, hide=["i_plotterW", "i_plotscreen"])
place("prop_wiring_panel.glb", box_ft((14.6, 1.9, 3.5), (15.1, 3.3, 5.0)), AFT, anchor="center", hide=["i_wiring"])
place("prop_crt_tv.glb", bbox(["i_tv"]), IN_Y, anchor="center", hide=["i_tv"])
place("prop_meter_box.glb", box_ft((17.0, 3.6, 6.4), (17.55, 5.4, 7.9)), FWD, anchor="center", hide=["i_elecW"])
place("prop_fire_extinguisher.glb", box_ft((17.1, -3.4, 4.2), (17.55, -2.6, 6.4)), FWD, anchor="center")
# cockpit and deck (frames 07, 09, 12, aft deck plate)
place("prop_cooler.glb", bbox(["cooler"]), FWD, hide=["cooler"])
place("prop_cooler.glb", bbox(["cooler2"]), FWD, hide=["cooler2"])
for n in ("bucket", "bucket.001", "bucket.002"):
    place("prop_bucket.glb", bbox([n]), FWD, hide=[n])
for i, (x, y, r) in enumerate(((34.6, -2.2, 20), (36.9, -2.0, -10), (35.6, 1.8, 35), (38.4, 1.2, 0), (35.8, -0.1, 80),
                                (37.9, -3.4, 50))):
    place("prop_cargo_bale.glb", box_ft((x - 1.3, y - 1.3, 1.35), (x + 1.3, y + 1.3, 2.9)),
          Vector((math.cos(math.radians(r)), math.sin(math.radians(r)), 0)))
place("prop_rope_coil.glb", box_ft((40.5, 2.6, 1.35), (42.5, 4.6, 1.9)), FWD)
place("prop_fishing_net.glb", box_ft((30.3, -5.6, 4.0), (31.5, -5.0, 8.5)), OUT_Y, anchor="top")
place("prop_cardboard_boxes.glb", box_ft((20.0, 2.0, 9.3), (22.2, 4.4, 11.3)), FWD)
place("prop_searchlight.glb", box_ft((16.0, 1.6, 15.9), (17.0, 2.6, 16.9)), FWD)

# ---------------- 3. light ----------------
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES
S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
w = D.worlds.new("v8_sky"); S.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sky.sun_disc = False; sky.sun_elevation = math.radians(22); sky.sun_rotation = math.radians(130); sky.altitude = 2
w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs["Color"])
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
sun_d = D.lights.new("sun", "SUN"); sun_d.energy = 3.5; sun_d.angle = math.radians(1.5); sun_d.color = (1.0, 0.9, 0.78)
sun = D.objects.new("sun", sun_d); S.collection.objects.link(sun)
sun.rotation_euler = (math.radians(90 - 22), 0, math.radians(130 + 90))


def area(name, loc_ft, aim_ft, size_ft, watts, rgb):
    ld = D.lights.new(name, "AREA"); ld.size = size_ft * F; ld.energy = watts; ld.color = rgb
    o = D.objects.new(name, ld); S.collection.objects.link(o); o.location = P(*loc_ft)
    o.rotation_euler = (P(*aim_ft) - P(*loc_ft)).to_track_quat("-Z", "Y").to_euler(); return o


def point(name, loc_ft, watts, rgb, r_ft=0.3):
    ld = D.lights.new(name, "POINT"); ld.energy = watts; ld.color = rgb; ld.shadow_soft_size = r_ft * F
    o = D.objects.new(name, ld); S.collection.objects.link(o); o.location = P(*loc_ft); return o


point("salon_lamp", (21.6, 5.0, 8.1), 12, (1.0, 0.85, 0.6))
point("dinette_lamp", (26.7, 2.6, 8.4), 8, (1.0, 0.85, 0.6))
point("wheelhouse_lamp", (15.6, 0.0, 8.3), 10, (1.0, 0.88, 0.7))
point("forward_lamp", (8.8, 0.0, 5.6), 20, (1.0, 0.85, 0.6))
# daylight spilling through the salon ports (the emissive discs add the visible glow, these add the cast light)
for x in (21.9, 26.6):
    for side in (1, -1):
        area("port_day_%s_%d" % (x, side), (x, side * 5.7, 7.3), (x, -side * 2.0, 4.0), 1.0, 25, (1.0, 0.95, 0.85))

# sea: ocean modifier (real waves), deep water material; the v7 flat sea box is hidden
for o in D.objects:
    if o.name.lower().startswith("sea"):
        o.hide_render = True; o.hide_viewport = True
bpy.ops.mesh.primitive_plane_add(size=1)
sea = bpy.context.object; sea.name = "v8_sea"; sea.location = (0, 0, 0)
oc = sea.modifiers.new("ocean", "OCEAN"); oc.geometry_mode = "GENERATE"; oc.size = 1.0
oc.spatial_size = 60; oc.resolution = 14; oc.repeat_x = 6; oc.repeat_y = 6
oc.wave_scale = 0.35; oc.wind_velocity = 7; oc.choppiness = 1.0; oc.random_seed = 3
sea.location = (-180, -180, 0)               # 6 x 60 m tiles centred on the boat
wm = D.materials.new("v8_water"); wm.use_nodes = True
wb = wm.node_tree.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.006, 0.03, 0.035, 1); wb.inputs["Roughness"].default_value = 0.04
wb.inputs["IOR"].default_value = 1.33
sea.data.materials.append(wm)
for p in sea.data.polygons:
    p.use_smooth = True

# collections so lights, props and cameras can be found and switched in the outliner
def coll(name):
    c = D.collections.new(name); S.collection.children.link(c); return c
CL, CP, CC = coll("LIGHTS"), coll("PROPS"), coll("CAMERAS")
for o in list(S.collection.objects):
    tgt = CL if o.type == "LIGHT" else CP if (o.name.startswith("prop_") or (o.parent and o.parent.name.startswith("prop_"))) else None
    if tgt:
        S.collection.objects.unlink(o); tgt.objects.link(o)
for o in D.objects:            # children of prop roots that were linked elsewhere
    if o.parent and o.parent.name.startswith("prop_") and CP not in o.users_collection:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        CP.objects.link(o)

# ---------------- camera look: what a real lens and film add (glow round bright sources, vignette, grain) ----
S.use_nodes = True
ct = S.node_tree
for n in list(ct.nodes):
    ct.nodes.remove(n)
rl = ct.nodes.new("CompositorNodeRLayers")
gl = ct.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 0.9; gl.size = 8
gl.mix = -0.75
ld = ct.nodes.new("CompositorNodeLensdist"); ld.inputs["Distortion"].default_value = -0.015; ld.inputs["Dispersion"].default_value = 0.012
ld.use_fit = True
el = ct.nodes.new("CompositorNodeEllipseMask"); el.width = 1.15; el.height = 1.05
bl = ct.nodes.new("CompositorNodeBlur"); bl.filter_type = "GAUSS"; bl.use_relative = True; bl.factor_x = 25; bl.factor_y = 25
vm = ct.nodes.new("CompositorNodeMixRGB"); vm.blend_type = "MULTIPLY"
vr = ct.nodes.new("CompositorNodeMapRange"); vr.inputs["To Min"].default_value = 0.55; vr.inputs["To Max"].default_value = 1.0
gt = D.textures.new("film_grain", "NOISE")
tx = ct.nodes.new("CompositorNodeTexture"); tx.texture = gt
gm = ct.nodes.new("CompositorNodeMixRGB"); gm.blend_type = "OVERLAY"; gm.inputs["Fac"].default_value = 0.06
co = ct.nodes.new("CompositorNodeComposite")
L = ct.links.new
L(rl.outputs["Image"], gl.inputs["Image"]); L(gl.outputs["Image"], ld.inputs["Image"])
L(el.outputs["Mask"], bl.inputs["Image"]); L(bl.outputs["Image"], vr.inputs["Value"])
L(ld.outputs["Image"], vm.inputs[1]); L(vr.outputs["Value"], vm.inputs[2])
cb = ct.nodes.new("CompositorNodeColorBalance"); cb.correction_method = "LIFT_GAMMA_GAIN"
L(vm.outputs["Image"], cb.inputs["Image"]); L(cb.outputs["Image"], gm.inputs[1])
L(tx.outputs["Color"], gm.inputs[2]); L(gm.outputs["Image"], co.inputs["Image"])
GRADE = {"interior": (1.0, 0.97, 0.78), "exterior": (1.0, 0.99, 0.95)}   # gain per look: old cabin light is yellow-green

# ---------------- 4. cameras and render ----------------
SHOTS = [  # name, location, look at, lens, exposure, resolution
    ("frame06", (21.6, -5.3, 5.2), (19.6, 6.0, 4.7), 17, 0.4, (1344, 563)),
    ("frame17", (26.0, -1.0, 5.9), (26.6, 6.0, 5.3), 18, 1.0, (1344, 563)),
    ("frame16", (16.6, 4.4, 5.9), (15.3, -6.0, 5.5), 18, 0.6, (1344, 563)),
    ("frame14", (17.3, -0.6, 7.3), (12.6, 3.2, 6.5), 20, 0.6, (1344, 563)),
    ("salon_reverse", (20.0, 4.0, 7.3), (28.6, -2.0, 5.3), 18, 1.0, (1344, 563)),
    ("cockpit", (44.0, -4.5, 7.0), (30.0, 1.0, 4.0), 22, 0.0, (1344, 563)),
    ("ext_quarter", (70, -62, 14), (25, 0, 7), 40, 0.0, (1344, 756)),
    ("ext_bow", (-22, -48, 16), (22, 0, 7), 35, 0.0, (1344, 756)),
]
for name, loc, look, lens, expo, res in SHOTS:
    cd = D.cameras.new("cam_" + name); cam = D.objects.new("cam_" + name, cd); CC.objects.link(cam)
    cam.location = P(*loc); cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y")
    cd.lens = lens; cd.clip_start = 0.03; cd.clip_end = 800
    cam["exposure"] = expo                     # the exposure each shot was rendered with
    if ONLY and name not in ONLY.split(","):
        continue
    S.camera = cam; S.view_settings.exposure = expo
    cb.gain = GRADE["exterior" if name.startswith(("ext", "cockpit")) else "interior"]
    S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = os.path.join(OUT, "v9_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
S.camera = D.objects["cam_frame06"]
S.view_settings.exposure = 0.0
# save self-contained: every image packed into the .blend, so it opens anywhere without missing textures
blend = os.path.join(OUT, "miss_alma_boat_v9.blend")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=blend)
tmp = os.path.join(ROOT, "_local", "v9_maps"); os.makedirs(tmp, exist_ok=True)
for im in D.images:
    if im.name.startswith(("Color", "ORM", "NormalGL")) and im.size[0] > 1024:
        im.scale(1024, 1024)
        im.filepath_raw = os.path.join(tmp, bpy.path.clean_name(im.name) + ".jpg"); im.file_format = "JPEG"
        im.save()
        if im.packed_file:
            im.unpack(method="REMOVE")
        im.filepath = im.filepath_raw; im.reload()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
print("BLEND_MB %.1f" % (os.path.getsize(blend) / 1e6))
print("DONE")
