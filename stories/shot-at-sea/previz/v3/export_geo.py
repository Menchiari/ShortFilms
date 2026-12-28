"""Animatic v7, step 1: the whole boat as plain triangles, once per Blender scene (no rendering).
blender -b ../boat/v24/miss_alma_boat_v24.blend -P export_geo.py -- Scene ../_local/geo_v24   then   -- UNDERWATER ../_local/geo_v24/uw"""
import bpy, numpy as np, sys, json, os
OUT=sys.argv[-1]; D=bpy.data
print({s.name:len(s.objects) for s in D.scenes})
S=D.scenes[sys.argv[-2]]; bpy.context.window.scene=S; S.frame_set(1); dg=bpy.context.evaluated_depsgraph_get()
V=[];T=[];R=[];nv=0;nt=0;cache={}
for inst in dg.object_instances:
    o=inst.object
    if o.type not in ("MESH","CURVE","FONT","SURFACE","META"): continue
    try: me=o.to_mesh()
    except Exception: continue
    if not me or not len(me.vertices): continue
    me.calc_loop_triangles(); n=len(me.loop_triangles)
    if n==0: o.to_mesh_clear(); continue
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)
    t=np.empty(n*3,np.int32); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); o.to_mesh_clear()
    M=np.array(inst.matrix_world); v=(v@M[:3,:3].T+M[:3,3]).astype(np.float32)
    par=(inst.parent.name if inst.is_instance and inst.parent else o.name); src=D.objects.get(par)
    R.append([par,o.name,bool(src.hide_render) if src else None,nt,nt+n,*[float(x) for x in v.min(0)],*[float(x) for x in v.max(0)]])
    V.append(v);T.append(t+nv);nv+=len(v);nt+=n
np.save(OUT+"/v.npy",np.concatenate(V));np.save(OUT+"/t.npy",np.concatenate(T));json.dump(R,open(OUT+"/r.json","w"))
print("EXPORTED",len(R),nv,nt)
