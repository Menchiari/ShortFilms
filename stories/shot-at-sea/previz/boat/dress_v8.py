"""Miss Alma v8: the v7 model made relightable.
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
OUT = os.path.join(ROOT, "v8"); os.makedirs(OUT, exist_ok=True)
TEX, PROPS = os.path.join(ROOT, "textures"), os.path.join(ROOT, "props")
F = 0.3048
D, S = bpy.data, bpy.context.scene


def P(x, y, z):
    return Vector(((x - 24.0) * F, y * F, z * F))


# ---------------- 1. materials ----------------
def tex_mat(name, file, size_ft, rough=0.8, tint=None, metal=0.0, bump=0.3):
    """box-projected tileable texture; size_ft = width of one tile in feet. Falls back to a flat colour if missing."""
    m = D.materials.new("v8_" + name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    path = os.path.join(TEX, file)
    if not os.path.exists(path):
        print("TEXTURE MISSING", file); b.inputs["Base Color"].default_value = (*(tint or (0.6, 0.6, 0.6)), 1); return m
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
    nt.links.new(col, b.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump
    bu.inputs["Distance"].default_value = 0.003
    nt.links.new(t.outputs["Color"], bw.inputs["Color"]); nt.links.new(bw.outputs["Val"], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m


M = {
    "hull": tex_mat("hull_paint", "tex_hull_paint.png", 10.0, 0.35, bump=0.08),
    "deck": tex_mat("deck", "tex_deck_planks.png", 5.0, 0.85),
    "wall": tex_mat("cabin_wall", "tex_cabin_wall.png", 5.0, 0.7),
    "ceiling": tex_mat("cabin_ceiling", "tex_cabin_ceiling.png", 5.0, 0.8),
    "floor": tex_mat("cabin_floor", "tex_cabin_floor.png", 4.0, 0.75),
    "wood": tex_mat("wood_panel", "tex_wood_panel.png", 4.0, 0.55),
    "vinyl": tex_mat("red_vinyl", "tex_red_vinyl.png", 2.0, 0.45),
    "teal": tex_mat("teal_metal", "tex_teal_metal.png", 3.0, 0.5),
    "whwall": tex_mat("wheelhouse_wall", "tex_wheelhouse_wall.png", 5.0, 0.7),
}
glass = D.materials.new("v8_glass"); glass.use_nodes = True
gn = glass.node_tree; gn.nodes.remove(gn.nodes["Principled BSDF"])
tr = gn.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.85, 0.9, 0.9, 1)
gn.links.new(tr.outputs[0], gn.nodes["Material Output"].inputs["Surface"])
metal = D.materials.new("v8_metal"); metal.use_nodes = True
metal.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
metal.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
metal.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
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
    target = 12000 if size_ft < 1.5 else 30000 if size_ft < 4 else 60000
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
sky.sun_elevation = math.radians(22); sky.sun_rotation = math.radians(130); sky.altitude = 2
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


point("salon_lamp", (21.6, 5.0, 8.1), 40, (1.0, 0.85, 0.6))
point("dinette_lamp", (26.7, 2.6, 8.4), 30, (1.0, 0.85, 0.6))
point("wheelhouse_lamp", (15.6, 0.0, 8.3), 30, (1.0, 0.88, 0.7))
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

# ---------------- 4. cameras and render ----------------
SHOTS = [  # name, location, look at, lens, exposure, resolution
    ("frame06", (21.6, -5.3, 5.2), (19.6, 6.0, 4.7), 17, 1.0, (1344, 563)),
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
    S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = os.path.join(OUT, "v8_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
S.camera = D.objects["cam_frame06"]
S.view_settings.exposure = 0.0
# save with every image as a file next to the .blend (keeps the .blend small, maps editable)
maps = os.path.join(OUT, "maps"); os.makedirs(maps, exist_ok=True)
blend = os.path.join(OUT, "miss_alma_boat_v8.blend")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=blend)
for im in D.images:
    if im.packed_file:
        im.filepath_raw = "//maps/" + bpy.path.clean_name(im.name) + ".jpg"; im.file_format = "JPEG"
        im.save(); im.unpack(method="REMOVE")
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
print("DONE")
