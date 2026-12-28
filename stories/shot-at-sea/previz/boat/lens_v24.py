"""Miss Alma v24: the Canon FD look (Leonard, 2026-12-28: not the sparkles, the lens).
Opens v23. Run: blender -b v23/miss_alma_boat_v23.blend -P lens_v24.py -- <boat_dir> [nosave]
In front of the camera (real, ray traced): fast stop, eight blades, and the lens barrel, which cuts the beam toward the edges: darker corners, cat-eye blur.
After the camera: node CANON FD LENS. Deep blacks, cream mids, cool highlights, soft corners, a thin glow only on real highlights. No film dirt (dial at 0)."""
import bpy, sys, os
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; D = bpy.data; O = D.objects; F = .3048

# ---------------- in front of the camera ----------------
STOP = {"cam_cockpit_front": (1.2, None), "cam_sh100a": (1.4, 5.6), "cam_sh100b": (1.4, 5.2), "cam_sh100c": (1.4, 5.0), "cam_sh110": (1.4, 6.6)}
for n, (f, d) in STOP.items():
    c = O[n].data; c.dof.use_dof = True; c.dof.focus_object = None; c.dof.aperture_fstop = f; c.dof.aperture_blades = 8; c.dof.aperture_rotation = .2; c.clip_start = min(c.clip_start, .012)
    if d: c.dof.focus_distance = d * F
m = D.materials.new("v24_barrel_black"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Roughness"].default_value = 1
import math
# One barrel for the whole file: it jumps to the active camera by itself (geometry nodes, no scripts). It sits 25 mm in front of the lens, so only
# cameras whose Clip Start is under 25 mm wear it: set Clip Start to 12 mm to put any camera on this glass, 30 mm to take it off.
n_, r0, r1 = 72, .0238, .075; me = D.meshes.new("fd_barrel"); me.from_pydata([(r * math.cos(i * 6.28318 / n_), r * math.sin(i * 6.28318 / n_), -.025) for r in (r0, r1) for i in range(n_)], [], [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)]); me.materials.append(m)
o = O.new("fd_barrel", me); D.collections["CAMERAS"].objects.link(o); [setattr(o, "visible_" + k, False) for k in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow")]; o.hide_viewport = False; o.hide_select = True; o.display_type = "WIRE"
g = D.node_groups.new("fd_barrel_on_active_camera", "GeometryNodeTree"); g.is_modifier = True; g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi, go, ac, oi, tr = [g.nodes.new(t) for t in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInputActiveCamera", "GeometryNodeObjectInfo", "GeometryNodeTransform")]; oi.transform_space = "RELATIVE"
g.links.new(ac.outputs[0], oi.inputs["Object"]); g.links.new(gi.outputs[0], tr.inputs["Geometry"]); g.links.new(oi.outputs["Location"], tr.inputs["Translation"]); g.links.new(oi.outputs["Rotation"], tr.inputs["Rotation"]); g.links.new(tr.outputs[0], go.inputs[0]); o.modifiers.new("fd_barrel", "NODES").node_group = g

# the blue tape on the chair: sun-bleached, greyer and darker, so it does not shout through this color
for q in D.materials["v23_chair_tape_blue"].node_tree.nodes:
    if q.type == "MIX" and q.data_type == "RGBA": q.inputs[6].default_value, q.inputs[7].default_value = (.020, .034, .054, 1), (.050, .062, .072, 1)

# ---------------- after the camera ----------------
def fd_group():
    g = D.node_groups.new("FD_LENS_V24", "CompositorNodeTree"); I = g.interface; I.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor"); I.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    for n, v, lo, hi in (("Exposure", 0, -10, 10), ("Glow", .10, 0, 1), ("Bloom", .05, 0, 1), ("Fringe", .10, 0, 1), ("Color", 1., 0, 1), ("Corner", .55, 0, 1), ("Soft edges", 1., 0, 1)): s = I.new_socket(n, in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = v; s.min_value, s.max_value = lo, hi
    N, L = g.nodes, g.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); G = gi.outputs
    def n(t, **k): q = N.new("CompositorNode" + t); [setattr(q, a, b) for a, b in k.items()]; return q
    def put(i, v): L.new(v, i) if hasattr(v, "links") else setattr(i, "default_value", v)
    def mx(mode, fac, a, b): q = n("MixRGB", blend_type=mode); [put(q.inputs[i], v) for i, v in enumerate((fac, a, b))]; return q.outputs[0]
    def ma(op, a, b=0.): q = n("Math", operation=op); put(q.inputs[0], a); put(q.inputs[1], b); return q.outputs[0]
    def blur(i, f, t="GAUSS"): q = n("Blur", filter_type=t, use_relative=True, factor_x=f, factor_y=f, aspect_correction="Y"); L.new(i, q.inputs[0]); return q.outputs[0]
    def ex(i, e): q = n("Exposure"); L.new(i, q.inputs[0]); L.new(e, q.inputs[1]); return q.outputs[0]
    im = ex(G["Image"], G["Exposure"])                                                       # work at the exposure of the shot, so every dial means the same at noon and at night
    e = n("EllipseMask", mask_width=.80, mask_height=.40); eb = n("Blur", filter_type="FAST_GAUSS", use_relative=True, factor_x=22, factor_y=22, aspect_correction="NONE"); L.new(e.outputs[0], eb.inputs[0]); edge = ma("SUBTRACT", 1., eb.outputs[0]); edge = ma("POWER", ma("MAXIMUM", edge, 0.), 1.6)
    vb = n("Blur", filter_type="GAUSS", size_x=9, size_y=9, use_variable_size=True); L.new(im, vb.inputs[0]); L.new(ma("MULTIPLY", edge, G["Soft edges"]), vb.inputs[1]); a = vb.outputs[0]     # curved field: the plane of focus leaves the edges
    hi = mx("SUBTRACT", 1., im, (.9, .9, .9, 1)); hi = mx("LIGHTEN", 1., hi, (0, 0, 0, 1)); hi = mx("DARKEN", 1., hi, (6, 6, 6, 1))
    a = mx("MIX", G["Glow"], a, mx("LIGHTEN", 1., a, blur(a, .28)))                                # wide open: sharp core, thin soft skirt
    a = mx("ADD", G["Fringe"], a, mx("MULTIPLY", 1., blur(hi, .22), (.20, .16, 1., 1)))            # longitudinal color: a violet line around burnt edges
    a = mx("ADD", G["Bloom"], a, mx("MULTIPLY", 1., blur(hi, 2.2, "FAST_GAUSS"), (1., .80, .58, 1)))
    cc = n("ColorCorrection"); cc.midtones_start, cc.midtones_end = .10, .62
    for k, v in CC.items(): setattr(cc, k, v)
    hc = n("HueCorrect"); cu = hc.mapping.curves[1]                               # old coatings keep blue and rust apart, and let yellow go quiet
    for i, (h, v) in enumerate(HUE): p_ = cu.points[i] if i < len(cu.points) else cu.points.new(h, v); p_.location = (h, v)
    while len(cu.points) > len(HUE): cu.points.remove(cu.points[len(cu.points) - 2])
    hc.mapping.update(); L.new(a, hc.inputs["Image"]); L.new(hc.outputs[0], cc.inputs[0]); cb = n("ColorBalance", correction_method="OFFSET_POWER_SLOPE"); cb.offset, cb.power, cb.slope = OPS; L.new(cc.outputs[0], cb.inputs[1]); a = mx("MIX", G["Color"], a, cb.outputs[0])
    a = mx("MULTIPLY", G["Corner"], a, ma("SUBTRACT", 1., ma("MULTIPLY", edge, .62)))
    a = ex(a, ma("MULTIPLY", G["Exposure"], -1.)); L.new(a, go.inputs[0]); return g
CC = dict(master_saturation=1.10, highlights_saturation=1.6, highlights_gain=.94, midtones_saturation=1.05, shadows_saturation=.75)
HUE = ((0., .5), (.07, .46), (.13, .28), (.19, .26), (.33, .42), (.50, .68), (.60, .64), (.70, .52), (.85, .45), (1., .5))
OPS = ((-.003, -.0024, -.0022), (1.17, 1.10, 1.09), (1.12, 1.15, 1.10))
if os.path.exists(os.path.join(ROOT, "_local", "fd_try.py")) and "try" in A: exec(open(os.path.join(ROOT, "_local", "fd_try.py")).read())
FD = fd_group()
for s in D.scenes:
    if s.name == "UNDERWATER" or not s.node_tree: continue
    N_, L_ = s.node_tree.nodes, s.node_tree.links; q = N_["CANON FD LENS"]; q.node_tree = FD; q.width = 220
    for i in q.inputs:
        if not i.is_linked and i.name != "Image": i.default_value = next(x.default_value for x in FD.interface.items_tree if x.name == i.name and x.in_out == "INPUT")
    k = q.inputs["Exposure"].driver_add("default_value").driver; w = k.variables.new(); w.name = "e"; w.type = "SINGLE_PROP"; w.targets[0].id_type = "SCENE"; w.targets[0].id = s; w.targets[0].data_path = "view_settings.exposure"; k.expression = "e"
    ld = N_["Lens Distortion"]; ld.inputs["Distortion"].default_value = .012; ld.inputs["Dispersion"].default_value = .006; ld.use_fit = True; L_.new(N_["Render Layers"].outputs["Image"], ld.inputs["Image"])      # the old glare is out of the chain
    L_.new(N_["Mix.001"].outputs[0], N_["Blur.001"].inputs["Image"])                         # and the old red halo
    N_["Mix.001"].inputs[0].default_value = .09; N_["FILM DUST"].inputs["Dust"].default_value = 0.
for n in STOP: O[n]["lift"] = (1., 1., 1.); O[n]["gain"] = (1., 1., 1.)
O["cam_sh110"]["night"] = 3.6

for _ in range(3): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; f = os.path.join(ROOT, "_local", "v24_work.blend") if "nosave" in A else os.path.join(ROOT, "v24", "miss_alma_boat_v24.blend")
if "keep" not in A: bpy.ops.wm.save_as_mainfile(filepath=f, compress="nosave" not in A); print("BLEND_MB %.2f" % (os.path.getsize(f) / 1e6))
print("DONE v24")
