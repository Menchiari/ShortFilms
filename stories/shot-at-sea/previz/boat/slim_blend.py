"""Keeps the packed Miss Alma blend under GitHub's limit: relief, roughness and tiled maps are stored smaller; colour plates stay full size.
Run after dress_v10.py: blender -b v10/miss_alma_boat_v10.blend -P slim_blend.py"""
import bpy, os
D = bpy.data; path = D.filepath; tmp = os.path.join(os.path.dirname(os.path.dirname(path)), "_local", "v10_slim"); os.makedirs(tmp, exist_ok=True)
for im in list(D.images):
    if not im.packed_file or im.name.endswith(".hdr") or not im.size[0]: continue
    n = os.path.splitext(im.name)[0]; w, h = im.size
    k = 0.5 if n.endswith(("_h", "_r")) and w > 2000 else 1280 / w if "_s" in n[-4:] and w > 1280 else 0
    if not k: continue
    im.scale(int(w * k), int(h * k)); im.filepath_raw = os.path.join(tmp, bpy.path.clean_name(n) + ".jpg"); im.file_format = "JPEG"; im.save()
    im.unpack(method="REMOVE"); im.filepath = im.filepath_raw; im.reload(); im.pack()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(path) / 1e6))
