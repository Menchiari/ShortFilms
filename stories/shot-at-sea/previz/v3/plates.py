"""Animatic v6, step 1: one empty, photoreal plate of Miss Alma per setup, plus its depth, so the block actors can stand inside it.
Run: blender -b ../boat/v24/miss_alma_boat_v24.blend -P plates.py -- <out_dir> <samples> <all|name,name> [percent]
Every setup is a locked camera. Leonard's Midjourney frames lead (previz/v2/mj_shots.jpg); the added ones are marked NEW."""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); D = bpy.data; O = D.objects; F = .3048; P = lambda p: Vector(((p[0] - 24) * F, p[1] * F, p[2] * F))
os.makedirs(OUT, exist_ok=True); W, H = 1280, 536
# name: (camera to start from, scene or None, exposure or None, position, aim, lens, roll, hide objects starting with)
PL = {
    "010a": ("sh010a", None, None, None, None, None, 0, ()), "010b": ("sh010b", None, None, None, None, None, 0, ()), "010c": ("sh010c", None, None, None, None, None, 0, ("BALES",)),
    "015": ("sh015", None, None, (38, 118, 2.6), (30, 0, 9.0), 52, 0, ()), "020": ("sh020", None, None, (23.6, 3.0, 15.05), (43, -1.2, 8.5), 20, 0, ()), "030": ("sh030", None, None, None, None, None, 0, ()),
    "035": ("cockpit_front", "Scene", None, (19.9, 1.5, 14.0), (17.2, -.35, 12.85), 38, 0, ()),                 # NEW insert, the keys
    "040": ("sh040", None, None, None, None, None, 0, ()), "050a": ("sh050", None, None, None, None, None, 0, ("bubble",)),
    "050b": ("sh060", "Scene", .15, (63.5, -4.2, 1.7), (49.5, .4, 2.5), 28, 0, ()),                           # NEW, waterline: the gap under the platform and the deck above it
    "060": ("sh060", None, None, None, None, None, 0, ()), "065": ("sh060", "SUNSET", 1.0, None, None, None, 0, ()), "070a": ("sh070", None, None, (41.6, -2.6, 5.7), (30.0, 1.5, 2.3), 25, 0, ()),
    "070b": ("sh070", "SUNSET", 1.3, (41.6, -2.6, 5.7), (30.0, 1.5, 2.3), 25, 0, ()), "080": ("sh080", "DUSK", 2.3, None, None, None, 0, ()), "090a": ("sh090", "NIGHT", 3.6, (45.0, -1.0, 4.0), (31.0, -4.3, 6.1), 18, 0, ()),
    "090b": ("sh090", "NIGHT", 4.0, (24.4, -1.6, 11.3), (31.6, -5.6, 10.0), 24, 0, ()),                         # NEW, the top of the ladder
    "100a": ("sh100a", None, None, None, None, None, 0, ()), "100b": ("sh100b", None, None, None, None, None, 0, ()), "100c": ("sh100c", None, None, None, None, None, 0, ()),
    "110a": ("sh100a", "Scene", .75, (23.2, 3.3, 10.6), (19.9, -1.3, 9.9), 26, 0, ()),                          # NEW, the flybridge floor, morning after
    "110b": ("sh015", "Scene", .15, (68, 34, 31), (26, 2, 19), 21, 0, ()),                                      # NEW, the crane up and out
}
sun0 = O["sun_sea"].matrix_world.to_quaternion().copy(); sel = list(PL) if a[2] == "all" else a[2].split(","); info = {}
zz = lambda o: [(o.matrix_world @ Vector(q)).z / F for q in o.bound_box]
def rising():                                                               # the bales already on their way up, with straps and tape: they are actors here
    bpy.context.view_layer.update(); return [o for o in O if o.type in ("MESH", "CURVE") and o.name in bpy.context.scene.objects and ("bale" in o.name.lower() or (max(zz(o)) < -4 and min(zz(o)) > -36.5))]
for n in sel:
    base, sc, ev, pos, aim, lens, roll, hide = PL[n]; src = O["cam_" + base]; S = D.scenes[sc or src.get("scene", "Scene")]; bpy.context.window.scene = S
    c = D.cameras.new("pl_" + n); d0 = src.data; c.lens = lens or d0.lens; c.sensor_width = d0.sensor_width; c.clip_start = .012 if pos and base in ("sh100a", "cockpit_front") else d0.clip_start; c.clip_end = d0.clip_end; cam = O.new("pl_" + n, c); S.collection.objects.link(cam); cam.matrix_world = src.matrix_world.copy()
    if pos: cam.matrix_world = Matrix.Translation(P(pos)) @ (P(aim) - P(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
    c.dof.use_dof = bool(d0.dof.use_dof); c.dof.focus_distance = (P(aim) - P(pos)).length if pos else d0.dof.focus_distance; c.dof.aperture_fstop = max(d0.dof.aperture_fstop, 2.0); c.dof.aperture_blades = 8
    S.camera = cam; day = S.name == "Scene"; ext = bool(src["exterior"]) or bool(pos); S.view_settings.exposure = ev if ev is not None else src["night" if S.name in ("NIGHT", "DUSK") else "exposure"]
    g = S.node_tree.nodes["GRADE"]; g.lift = tuple(src["lift"]); g.gain = tuple(src["gain"])
    if day:
        S.world = D.worlds["v9_hdri_sea" if ext else "v8_sky"]; O["sun"].hide_render = ext; q = O["sun_sea"]; q.hide_render = not ext; q.rotation_mode = "QUATERNION"; q.rotation_quaternion = Vector(src["sun"]).to_track_quat("-Z", "Y") if "sun" in src else sun0
        for o in O:
            if o.name.startswith(("port_glow", "i_portlight")): o.hide_render = ext
    off = []; under = rising() if "BALES" in hide else []
    for o in O:
        if not o.hide_render and (("BALES" in hide and o in under) or (hide and o.name.lower().startswith(tuple(h for h in hide if h != "BALES") or ("~",)))): o.hide_render = True; off.append(o)
    S.cycles.samples = int(a[1]); S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = int(a[3]) if len(a) > 3 else 100
    S.view_layers[0].use_pass_z = True; nt = S.node_tree; fo = nt.nodes.new("CompositorNodeOutputFile"); fo.base_path = OUT; fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"; fo.file_slots[0].path = "z_%s_" % n; nt.links.new(nt.nodes["Render Layers"].outputs["Depth"], fo.inputs[0])
    nt.nodes["Lens Distortion"].inputs["Distortion"].default_value = 0.      # plate and actors must line up
    S.frame_set(1); S.render.filepath = os.path.join(OUT, "p_%s.png" % n); bpy.ops.render.render(write_still=True, scene=S.name); nt.nodes.remove(fo)
    ex = os.path.join(OUT, "z_%s_0001.exr" % n); im = D.images.load(ex); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); np.savez_compressed(os.path.join(OUT, "z_%s.npz" % n), z=np.minimum(px.reshape(h, w, 4)[::-1, :, 0], 6e4).astype(np.float16)); D.images.remove(im)
    for o in off: o.hide_render = False
    m = cam.matrix_world; info[n] = dict(m=[list(r) for r in m], lens=c.lens, sensor=c.sensor_width, scene=S.name); print("PLATE", n, len(off), flush=True)
    json.dump(info, open(os.path.join(OUT, "cams_%s.json" % n), "w"))      # one file per run is enough: the plate reader takes the entry it needs
print("PLATES_END")
