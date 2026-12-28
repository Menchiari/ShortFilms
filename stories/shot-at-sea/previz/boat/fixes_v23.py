"""Miss Alma v23 (Leonard, 2026-12-28: "fix all of those, then render the cockpit again", "what's that black line in the horizon?").
Opens v22. Run: blender -b v22/miss_alma_boat_v22.blend -P fixes_v23.py -- <boat_dir> [nosave]"""
import bpy, sys, os, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; D = bpy.data; O = D.objects; F = .3048; P = lambda x, y, z: Vector(((x - 24) * F, y * F, z * F)); C = D.collections["COCKPIT_V22"]
class NT:
    """short node writing: a number, a color or a socket can go into any input"""
    def __init__(s, nt): s.nt = nt; s.N, s.K = nt.nodes, nt.links
    def put(s, i, v): s.K.new(v, i) if hasattr(v, "is_linked") else setattr(i, "default_value", (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == "RGBA" else v)
    def n(s, t, ins=(), **kw):
        q = s.N.new("ShaderNode" + t); [setattr(q, a, b) for a, b in kw.items()]; [s.put(q.inputs[k], v) for k, v in dict(ins).items()]; return q
    def ma(s, op, *v, clamp=False): return s.n("Math", enumerate(v), operation=op, use_clamp=clamp).outputs[0]
    def vm(s, op, *v): return s.n("VectorMath", enumerate(v), operation=op)
    def mr(s, v, a, b, lo=0., hi=1.): return s.n("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": lo, "To Max": hi}, interpolation_type="SMOOTHSTEP").outputs[0]
    def mix(s, f, a, b, mode="MIX"): return s.n("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=mode).outputs[2]
    def nz(s, v, sc, d=5., r=.6, out="Fac"): return s.n("TexNoise", {"Vector": v, "Scale": sc, "Detail": d, "Roughness": r}).outputs[out]
    def scale(s, v, x, y, z): return s.vm("MULTIPLY", v, (x, y, z)).outputs[0]
    def pos(s): return s.n("NewGeometry").outputs["Position"]
def new(name): m = D.materials.new("v23_" + name); m.use_nodes = True; q = NT(m.node_tree); return m, q, q.N["Principled BSDF"]
def one(o, m): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)

# ---------------- 0. the sea to the horizon ----------------
# The far sheet was matte, so it did not reflect the sky and drew a dark band. Far water seen at a low angle is mostly mirror: we see the
# faces of the waves that lean toward us, so the reflection comes from the sky some degrees above the horizon, broken up by the swell.
m, q, b = new("sea_far"); g = q.n("NewGeometry"); p, inc = g.outputs["Position"], g.outputs["Incoming"]; dist = q.n("CameraData").outputs["View Distance"]
def rip(sx, sy, amp): return q.vm("SCALE", q.vm("SUBTRACT", q.nz(q.scale(p, sx, sy, 0.), 1., 3., .6, "Color"), (.5, .5, .5)).outputs[0]).outputs[0], amp
acc = q.vm("ADD", (0., 0., 1.), q.scale(inc, .11, .11, 0.)).outputs[0]
for sx, sy, amp in ((.32, .22, .34), (.07, .05, .22), (.012, .008, .10)): v = q.vm("SUBTRACT", q.nz(q.scale(p, sx, sy, 0.), 1., 3., .6, "Color"), (.5, .5, .5)).outputs[0]; acc = q.vm("ADD", acc, q.scale(v, amp, amp, 0.)).outputs[0]
q.put(b.inputs["Normal"], q.vm("NORMALIZE", acc).outputs[0]); q.put(b.inputs["Base Color"], q.mix(q.nz(q.scale(p, .004, .0025, 0.), 1., 4.), (.008, .026, .034), (.014, .040, .050))); b.inputs["Roughness"].default_value = .16; b.inputs["IOR"].default_value = 1.33
tr = q.n("BsdfTransparent"); mx = q.n("MixShader", {0: q.mr(dist, 1200., 9000., 0., .88)}); q.K.new(b.outputs[0], mx.inputs[1]); q.K.new(tr.outputs[0], mx.inputs[2]); q.K.new(mx.outputs[0], q.N["Material Output"].inputs["Surface"])      # haze: the last kilometers dissolve into the sky
one(O["v9_sea_far"], m)

# ---------------- 1. the gauge drum: old white enamel, rust from the straps and the foot ----------------
m, q, b = new("drum_enamel"); p = q.pos(); z = q.n("SeparateXYZ", {0: p}).outputs[2]; n1, n2, st = q.nz(p, 9., 7.), q.nz(p, 70., 5., .7), q.nz(q.scale(p, 60., 60., 3.2), 1., 5.)
col = q.mix(q.mr(n1, .35, .68), (.43, .405, .325), (.27, .235, .165)); chip = 0.
def band(z0, up, down): return q.ma("MULTIPLY", q.mr(z, (z0 - down) * F, z0 * F), q.mr(z, (z0 + up) * F, z0 * F))
run = q.ma("MAXIMUM", q.ma("MAXIMUM", band(12.96, .05, .30), band(12.57, .05, .12)), band(13.19, .02, .20)); foot = q.mr(z, 12.62 * F, 12.47 * F)
drip = q.ma("MULTIPLY", run, q.mr(st, .47, .66)); col = q.mix(q.ma("MULTIPLY", drip, .85), col, (.20, .085, .030)); edge = q.ma("ADD", q.ma("MULTIPLY", run, .10), q.ma("MULTIPLY", foot, .20)); chip = q.mr(q.ma("ADD", q.ma("ADD", q.ma("MULTIPLY", n1, .75), q.ma("MULTIPLY", n2, .25)), edge), .585, .605)
halo = q.mr(q.ma("ADD", q.ma("ADD", q.ma("MULTIPLY", n1, .75), q.ma("MULTIPLY", n2, .25)), edge), .53, .59); col = q.mix(q.ma("MULTIPLY", halo, .6), col, (.30, .165, .070)); col = q.mix(chip, col, q.mix(n2, (.050, .022, .012), (.15, .058, .020)))
q.put(b.inputs["Base Color"], col); q.put(b.inputs["Roughness"], q.ma("ADD", .34, q.ma("MULTIPLY", q.ma("MAXIMUM", chip, drip), .5))); bp = q.n("Bump", {"Strength": .5, "Distance": .0012, "Height": q.ma("ADD", q.ma("MULTIPLY", chip, -.6), q.ma("MULTIPLY", n2, .25))}); q.put(b.inputs["Normal"], bp.outputs[0]); one(O["wh_column"], m)

# ---------------- 2. the CRT: a picture tube, not a colored plate. SCREENS on each scene turns all screens up or down ----------------
for s in D.scenes: s["SCREENS"] = {"NIGHT": .42, "DUSK": .9}.get(s.name, 1.)
def screens(q): return q.n("Attribute", attribute_type="VIEW_LAYER", attribute_name="SCREENS").outputs["Fac"]
m, q, b = new("crt_tube"); uv = q.n("UVMap", uv_map="UVMap").outputs[0]; sp = q.n("SeparateXYZ", {0: uv}); u, v = sp.outputs[0], sp.outputs[1]; cu, cv = q.ma("SUBTRACT", u, .5), q.ma("SUBTRACT", v, .5); r2 = q.ma("SQRT", q.ma("ADD", q.ma("MULTIPLY", cu, cu), q.ma("MULTIPLY", cv, cv)))
hot = q.mr(r2, .72, .05, .10, 1.); scan = q.ma("ADD", .74, q.ma("MULTIPLY", q.ma("SINE", q.ma("MULTIPLY", v, 6.28318 * 96)), .26))
sw = q.ma("ARCTAN2", cv, cu); rng = q.ma("ABSOLUTE", q.ma("SUBTRACT", q.ma("FRACT", q.ma("MULTIPLY", r2, 7.5)), .5)); rings = q.ma("MULTIPLY", q.mr(rng, .055, .01), q.mr(r2, .47, .45)); cross = q.ma("MAXIMUM", q.mr(q.ma("ABSOLUTE", cu), .006, .001), q.mr(q.ma("ABSOLUTE", cv), .008, .002))
sweep = q.ma("MULTIPLY", q.mr(q.ma("FRACT", q.ma("ADD", q.ma("DIVIDE", sw, 6.28318), .62)), .72, 1.), q.mr(r2, .47, .45)); land = q.ma("MULTIPLY", q.mr(q.nz(uv, 4.2, 8., .66), .565, .60), q.mr(r2, .46, .43)); echo = q.ma("MULTIPLY", q.mr(q.nz(uv, 34., 3.), .66, .70), q.mr(r2, .46, .43)); burn = q.mr(q.nz(uv, 2.1, 4.), .35, .7, .55, 1.)
lum = q.ma("ADD", q.ma("ADD", q.ma("MULTIPLY", rings, .30), q.ma("MULTIPLY", cross, .22)), q.ma("ADD", q.ma("MULTIPLY", land, .75), q.ma("ADD", q.ma("MULTIPLY", sweep, .32), q.ma("MULTIPLY", echo, .8)))); lum = q.ma("MULTIPLY", q.ma("MULTIPLY", q.ma("ADD", .13, lum), q.ma("MULTIPLY", hot, burn)), scan)
q.put(b.inputs["Base Color"], q.mix(q.mr(q.nz(uv, 3., 6.), .4, .75), (.008, .013, .011), (.026, .032, .025))); q.put(b.inputs["Roughness"], q.mr(q.nz(uv, 6., 7.), .3, .75, .05, .30)); q.put(b.inputs["Emission Color"], q.mix(lum, (.10, .42, .20), (.46, 1., .56))); q.put(b.inputs["Emission Strength"], q.ma("MULTIPLY", q.ma("MULTIPLY", lum, .55), screens(q))); one(O["v22_crt_glass"], m)
s_ = D.materials["wh_sounder"]; q = NT(s_.node_tree); b = q.N["Principled BSDF"]; q.put(b.inputs["Emission Strength"], q.ma("MULTIPLY", .42, screens(q)))

# ---------------- 3. chair tape: old, dark, half see-through ----------------
for name, c1, c2, op in (("blue", (.010, .036, .082), (.040, .074, .105), .74), ("tan", (.135, .082, .030), (.075, .043, .017), .86)):
    m, q, b = new("chair_tape_" + name); co = q.n("TexCoord").outputs["Object"]; n1, n2 = q.nz(co, 16., 7.), q.nz(co, 90., 5.); q.put(b.inputs["Base Color"], q.mix(q.mr(n1, .36, .66), c1, c2)); q.put(b.inputs["Roughness"], q.mr(n1, .3, .7, .16, .5)); bp = q.n("Bump", {"Strength": .7, "Distance": .0015, "Height": n1}); q.put(b.inputs["Normal"], bp.outputs[0])
    q.put(b.inputs["Alpha"], q.ma("SUBTRACT", op, q.ma("MULTIPLY", q.mr(n2, .52, .70), .38)))
    for o in C.objects:
        if o.name.startswith("v22_chair_tape") and o.data.materials and o.data.materials[0].name == "v22_chair_tape_" + name: o.data.materials[0] = m; [setattr(k, "show_render", False) for k in o.modifiers if k.type == "SOLIDIFY"]

# ---------------- 4. the sun patch on the dash stays on the dash, off the window ----------------
def aim(n, a, t, size, roll): o = O[n]; o.location = P(*a); qn = (P(*t) - P(*a)).to_track_quat("-Z", "Y"); o.rotation_euler = (qn.to_matrix().to_4x4() @ __import__("mathutils").Matrix.Rotation(math.radians(roll), 4, "Z")).to_euler(); o.data.spot_size = math.radians(size); o.data.spot_blend = .16
aim("cockpit_sun_dash", (20.9, -5.0, 14.7), (17.0, 1.25, 12.52), 7.5, 17); O["cockpit_sun_pillar"].data.energy = 1000; O["cockpit_sun_dash"].data.energy = 850
# The straight edge in the center window: the fill light whl_window_sky sits against that pane and lit only what was below its own face.
# It no longer touches the windows (light linking); they are lit by the real sky and the rest of the room.
LK = D.collections.new("NOT_LIT_BY_WINDOW_SKY"); O["whl_window_sky"].light_linking.receiver_collection = LK
for o in list(O):
    if o.type == "MESH" and o.name.startswith(("wh_glass_", "v22_window_", "v22_frame_bolt", "v22_panel_screw")): LK.objects.link(o)
for k in LK.collection_objects: k.light_linking.link_state = "EXCLUDE"
q = NT(D.materials["v22_dirty_glass"].node_tree); dl = q.N["DIRT"]; to = [l.to_socket for l in dl.outputs[0].links]; pr = q.ma("MULTIPLY", dl.outputs[0], q.n("Attribute", attribute_type="VIEW_LAYER", attribute_name="WINDOW_DIRT").outputs["Fac"]); [q.K.new(pr, t) for t in to]
for s in D.scenes: s["WINDOW_DIRT"] = 2.9 if s.name == "Scene" else 1.      # against a bright sky the same grime needs more to be seen
for n in ("dusk_flash", "dusk_flash_aft"): O[n].visible_glossy = False

# ---------------- 5. the dash front: one coat of old paint, worn by knees and boots ----------------
m, q, b = new("dash_front"); p = q.pos(); sp = q.n("SeparateXYZ", {0: p}); y, z = sp.outputs[1], sp.outputs[2]; n1, n2, n3 = q.nz(p, 3.2, 8., .64), q.nz(p, 24., 6., .68), q.nz(p, 150., 3.); st = q.nz(q.scale(p, 1., 26., 1.5), 1., 6., .62); hs = q.nz(q.scale(p, 1., 5., 120.), 1., 4.)
col = q.mix(q.mr(n1, .32, .68), (.046, .058, .052), (.026, .033, .031)); col = q.mix(q.ma("MULTIPLY", q.mr(st, .50, .72), .55), col, (.072, .066, .046)); col = q.mix(q.ma("MULTIPLY", q.mr(q.nz(q.scale(p, 1., 40., 1.), 1., 4.), .60, .74), q.mr(z, 11.2 * F, 12.35 * F, .1, .8)), col, (.105, .050, .022))
kick = q.mr(z, 10.9 * F, 9.3 * F); knee = q.ma("MULTIPLY", q.mr(z, 10.7 * F, 11.3 * F), q.mr(z, 12.2 * F, 11.6 * F)); scuff = q.ma("MULTIPLY", q.mr(q.ma("ADD", q.ma("MULTIPLY", n2, .6), q.ma("MULTIPLY", hs, .4)), .50, .66), q.ma("ADD", .16, q.ma("ADD", q.ma("MULTIPLY", kick, .60), q.ma("MULTIPLY", knee, .34)))); col = q.mix(scuff, col, (.120, .122, .100))
bare = q.mr(q.ma("ADD", q.ma("ADD", q.ma("MULTIPLY", n2, .62), q.ma("MULTIPLY", n3, .22)), q.ma("ADD", q.ma("MULTIPLY", n1, .16), q.ma("MULTIPLY", kick, .085))), .640, .690); col = q.mix(q.ma("MULTIPLY", bare, .8), col, q.mix(n3, (.085, .060, .038), (.040, .026, .017)))
ao = q.n("AmbientOcclusion", {"Distance": .10}, samples=4).outputs["AO"]; col = q.mix(q.mr(ao, .9, .3, 0., .6), col, (.012, .010, .007)); q.put(b.inputs["Base Color"], col); q.put(b.inputs["Roughness"], q.ma("ADD", q.mr(n1, .3, .7, .40, .62), q.ma("MULTIPLY", bare, .25))); bp = q.n("Bump", {"Strength": .45, "Distance": .0015, "Height": q.ma("SUBTRACT", q.ma("MULTIPLY", n3, .3), q.ma("MULTIPLY", bare, .5))}); q.put(b.inputs["Normal"], bp.outputs[0]); one(O["wh_dash_front"], m)

# ---------------- 6. film damage, one dial: node FILM DUST in each compositor (0 = clean) ----------------
im = D.images.load(os.path.join(ROOT, "textures", "film_v23", "dust.png")); im.colorspace_settings.name = "Non-Color"; im.pack(); g = D.node_groups.new("FILM_DUST", "CompositorNodeTree"); I = g.interface; I.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor"); I.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); s = I.new_socket("Dust", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = .62; s.min_value, s.max_value = 0, 1
N, L = g.nodes, g.links; gi, go, ii, sc, tl, tn, ad = [N.new(t) for t in ("NodeGroupInput", "NodeGroupOutput", "CompositorNodeImage", "CompositorNodeScale", "CompositorNodeTranslate", "CompositorNodeMixRGB", "CompositorNodeMixRGB")]; ii.image = im; sc.space = "RENDER_SIZE"; sc.frame_method = "CROP"; tl.use_relative = True; tl.wrap_axis = "BOTH"; tn.blend_type = "MULTIPLY"; tn.inputs[0].default_value = 1; tn.inputs[2].default_value = (1.05, 1.10, 1.0, 1); ad.blend_type = "ADD"
for k, e in ((1, "(frame * .377) % 1"), (2, "(frame * .613) % 1")): f = tl.inputs[k].driver_add("default_value").driver; f.expression = e      # another piece of dirt on every frame
L.new(ii.outputs[0], sc.inputs[0]); L.new(sc.outputs[0], tl.inputs[0]); L.new(tl.outputs[0], tn.inputs[1]); L.new(gi.outputs["Dust"], ad.inputs[0]); L.new(gi.outputs["Image"], ad.inputs[1]); L.new(tn.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], go.inputs[0])
for s in D.scenes:
    if s.name == "UNDERWATER" or not s.node_tree: continue
    q = s.node_tree.nodes.new("CompositorNodeGroup"); q.node_tree = g; q.name = q.label = "FILM DUST"; q.width = 200; q.inputs["Dust"].default_value = {"NIGHT": .022, "DUSK": .26, "SUNSET": .17}.get(s.name, .34); o = s.node_tree.nodes["Composite"]; src = o.inputs[0].links[0].from_socket; s.node_tree.links.new(src, q.inputs[0]); s.node_tree.links.new(q.outputs[0], o.inputs[0])

for _ in range(3): D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; f = os.path.join(ROOT, "_local", "v23_work.blend") if "nosave" in A else os.path.join(ROOT, "v23", "miss_alma_boat_v23.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress="nosave" not in A); print("BLEND_MB %.2f" % (os.path.getsize(f) / 1e6)); print("ACTIONS", len(D.actions)); print("DONE v23")
