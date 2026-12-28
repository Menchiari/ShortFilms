"""Renders Miss Alma v18 with the scene, light and exposure stored on each camera.
Run: blender -b v18/miss_alma_boat_v18.blend -P render_v18.py -- <out_dir> <samples> <cam1,cam2> [scale percent] [shots]
The last word "shots" re-reads the setups from shots_v18.py first, to try new framings without rebuilding the file."""
import bpy, sys, os, math
from mathutils import Vector, Quaternion
a = sys.argv[sys.argv.index("--") + 1:]; D = bpy.data; F = .3048; O = D.objects; CAM = D.collections["CAMERAS"]; HERE = os.path.dirname(os.path.abspath(__file__))
if "shots" in a:
    P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); zf = O["bale_top"].location.z / F - 1.80; s = open(os.path.join(HERE, "refit_v18.py")).read()
    for o in [o for o in CAM.objects if o.name.startswith("cam_sh")]: o.name = "was_" + o.name
    bpy.context.view_layer.update(); exec(s[s.index("def shot("):s.index("exec(open(os.path.join(ROOT, \"shots_v18.py\"")]); exec(open(os.path.join(HERE, "shots_v18.py")).read())
sun0 = O["sun_sea"].matrix_world.to_quaternion()
for n in a[2].split(","):
    cam = O["cam_" + n]; S = D.scenes[cam.get("scene", "Scene")]; bpy.context.window.scene = S; day = S.name == "Scene"; ext = bool(cam["exterior"])
    S.cycles.samples = int(a[1]); S.render.resolution_percentage = int(a[3]) if len(a) > 3 else 100; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
    S.camera = cam; S.view_settings.exposure = cam["night" if S.name in ("NIGHT", "DUSK") else "exposure"]; g = S.node_tree.nodes["GRADE"]; g.lift = tuple(cam["lift"]); g.gain = tuple(cam["gain"])
    if day:
        S.world = D.worlds["v9_hdri_sea" if ext else "v8_sky"]; O["sun"].hide_render = ext; q = O["sun_sea"]; q.hide_render = not ext; q.rotation_mode = "QUATERNION"; q.rotation_quaternion = Vector(cam["sun"]).to_track_quat("-Z", "Y") if "sun" in cam else sun0
        for o in O:
            if o.name.startswith(("port_glow", "i_portlight")): o.hide_render = ext
    if S.node_tree.nodes.get("FILM DUST"): S.frame_set(1 + sum(map(ord, n)) % 200)      # its own piece of film dirt for each shot
    S.render.resolution_x, S.render.resolution_y = int(cam["res"][0]), int(cam["res"][1]); S.render.filepath = "%s/v18_%s.png" % (a[0], n); bpy.ops.render.render(write_still=True, scene=S.name); print("RENDERED", n, flush=True)
