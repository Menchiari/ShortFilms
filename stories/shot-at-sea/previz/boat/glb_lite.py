"""Shrink a generated GLB for git: decimate to about 60k faces, textures to 2048 px JPEG.
Run: blender -b -P glb_lite.py -- <in.glb> <out.glb>
"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
nf = sum(len(o.data.polygons) for o in ms)
print("FACES", nf, [(i.name, tuple(i.size)) for i in bpy.data.images])
for o in ms:
    if nf > 60000:
        m = o.modifiers.new("dec", "DECIMATE"); m.ratio = 60000 / nf
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
for i in bpy.data.images:
    if max(i.size) > 2048:
        k = 2048 / max(i.size); i.scale(int(i.size[0] * k), int(i.size[1] * k))
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", export_image_format="JPEG", export_jpeg_quality=88)
print("FACES_OUT", sum(len(o.data.polygons) for o in ms))
