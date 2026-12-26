"""Find depth-fighting: pairs of faces in the same plane that overlap, from different objects.
Run: blender -b <file.blend> -P zfight_check.py -- <report.txt>
"""
import bpy, sys, bmesh
from collections import defaultdict
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
TOL_D = 0.0015   # metres: planes closer than this fight
buckets = defaultdict(list)
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.hide_render or o.name.startswith(("sea", "SEA")):
        continue
    me = o.evaluated_get(dg).to_mesh()
    mw = o.matrix_world
    for p in me.polygons:
        n = (mw.to_3x3() @ p.normal)
        if n.length < 1e-9:
            continue
        n.normalize()
        # canonical normal direction (opposite normals fight too)
        ax = max(range(3), key=lambda i: abs(n[i]))
        if n[ax] < 0:
            n = -n
        if abs(n[ax]) < 0.999:      # only axis-aligned planes (boxes, walls, floors); curved hull is skipped
            continue
        vs = [mw @ me.vertices[i].co for i in p.vertices]
        d = vs[0][ax]
        oth = [i for i in range(3) if i != ax]
        lo = (min(v[oth[0]] for v in vs), min(v[oth[1]] for v in vs))
        hi = (max(v[oth[0]] for v in vs), max(v[oth[1]] for v in vs))
        if (hi[0] - lo[0]) * (hi[1] - lo[1]) < 1e-5:
            continue
        buckets[(ax, round(d / TOL_D))].append((o.name, d, lo, hi))
    o.evaluated_get(dg).to_mesh_clear()

hits = defaultdict(float)
for key, faces in buckets.items():
    faces.sort(key=lambda f: f[2][0])
    for i in range(len(faces)):
        a = faces[i]
        for j in range(i + 1, len(faces)):
            b = faces[j]
            if b[2][0] >= a[3][0]:
                break
            if a[0] == b[0] or abs(a[1] - b[1]) > TOL_D:
                continue
            ox = min(a[3][0], b[3][0]) - max(a[2][0], b[2][0])
            oy = min(a[3][1], b[3][1]) - max(a[2][1], b[2][1])
            if ox > 0.002 and oy > 0.002:
                k = tuple(sorted((a[0], b[0]))) + ("xyz"[key[0]],)
                hits[k] += ox * oy
with open(out, "w") as f:
    for k, area in sorted(hits.items(), key=lambda kv: -kv[1]):
        f.write("%-28s %-28s plane %s  overlap %.3f m2\n" % (k[0], k[1], k[2], area))
print("PAIRS", len(hits))
