"""Renders Miss Alma v14, day or night, with the settings stored on each camera.
Run: blender -b v14/miss_alma_boat_v14.blend -P render_v14.py -- <out_dir> <samples> <cam1,cam2> <day|night> [scale percent]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; D = bpy.data; night = a[3] == "night"; S = D.scenes["NIGHT" if night else "Scene"]; bpy.context.window.scene = S
S.cycles.samples = int(a[1]); S.render.resolution_percentage = int(a[4]) if len(a) > 4 else 100; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
for n in a[2].split(","):
    cam = D.objects["cam_" + n]; ext = bool(cam["exterior"]); S.camera = cam; S.view_settings.exposure = cam["night" if night else "exposure"]; g = S.node_tree.nodes["GRADE"]; g.lift = tuple(cam["lift"]); g.gain = tuple(cam["gain"])
    if not night:
        S.world = D.worlds["v9_hdri_sea" if ext else "v8_sky"]; D.objects["sun"].hide_render = ext; D.objects["sun_sea"].hide_render = not ext
        for o in D.objects:
            if o.name.startswith(("port_glow", "i_portlight")): o.hide_render = ext
    S.render.resolution_x, S.render.resolution_y = int(cam["res"][0]), int(cam["res"][1]); S.render.filepath = "%s/v14_%s_%s.png" % (a[0], n, a[3]); bpy.ops.render.render(write_still=True, scene=S.name); print("RENDERED", n, a[3], flush=True)
