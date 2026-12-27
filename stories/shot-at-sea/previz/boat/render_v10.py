"""Renders the cameras of the dressed Miss Alma with the settings stored on each camera.
Run: blender -b <file.blend> -P render_v10.py -- <out_dir> <samples> <cam1,cam2 or all> [scale percent]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; S = bpy.context.scene; D = bpy.data
S.cycles.samples = int(a[1]); S.render.resolution_percentage = int(a[3]) if len(a) > 3 else 100
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.03
for cam in [o for o in D.objects if o.type == "CAMERA" and o.name.startswith("cam_")]:
    n = cam.name[4:]
    if a[2] != "all" and n not in a[2].split(","): continue
    ext = bool(cam["exterior"]); S.camera = cam; S.view_settings.exposure = cam["exposure"]
    S.world = D.worlds["v9_hdri_sea" if ext else "v8_sky"]; D.objects["sun"].hide_render = ext; D.objects["sun_sea"].hide_render = not ext
    for o in D.objects:
        if o.name.startswith(("port_glow", "i_portlight")): o.hide_render = ext
    g = S.node_tree.nodes["GRADE"]; g.lift = tuple(cam["lift"]); g.gain = tuple(cam["gain"])
    S.render.resolution_x, S.render.resolution_y = int(cam["res"][0]), int(cam["res"][1])
    S.render.filepath = "%s/v10_%s.png" % (a[0], n); bpy.ops.render.render(write_still=True); print("RENDERED", n, flush=True)
