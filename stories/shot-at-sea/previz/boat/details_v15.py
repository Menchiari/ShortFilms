"""Miss Alma v15 (Leonard, 2026-12-27: "needs more smaller details, looks like a miniature. ropes, cables, pencils, cups, coffee,
papers, postits, nets"). The model-kit look comes from parts that are too thick, wear that is too big, a soft picture and no small
things. So: thinner window frames, finer paint, no blur in the final image, and hundreds of small objects at true size that share
their meshes. Everything small is dropped by a ray onto the surface that is really there. Opens v14, deletes nothing.
Run: blender -b v14/miss_alma_boat_v14.blend -P details_v15.py -- <boat_dir> [nosave]"""
import bpy, sys, os
A = sys.argv[sys.argv.index("--") + 1:]; bpy.context.window.scene = bpy.data.scenes["Scene"]
_s = open(os.path.join(A[0], "boat_v14.py")).read(); exec(_s[:_s.index("# ---------------- 1. the five fixes")])
import random, time
T0 = time.time(); TEX = os.path.join(ROOT, "textures", "wheelhouse_v15"); SM = col("SMALL_THINGS"); RG = col("ROPES_CABLES_NETS"); rnd = random.Random(15); NTS = D.scenes["NIGHT"]
for c in (SM, RG): NTS.collection.children.link(c)
S.view_layers[0].update(); DG = S.view_layers[0].depsgraph

# ---------------- 1. true thickness and true-scale wear ----------------
for o in C.objects:
    if re.match(r"wh_(frame_out|frame_in|gasket|fscrew)", o.name): hide(o)
exec(src[src.index("def ring(c, w, h, r, n=10):"):src.index("def framed(")]); exec(src[src.index("def ring120("):src.index("RUB = D.materials.new")])
ALU, RUB = O["wh_frame_out_0"].data.materials[0], D.materials["wh_gasket"]; SCR = D.meshes.new("v15_screw"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=.011 * F); bm.to_mesh(SCR); bm.free(); SCR.materials.append(O["rail"].data.materials[0])
for k, (c, w) in enumerate(WIN):
    for side, tag in ((1, "out"), (-1, "in")):
        prof = [(-.028, .02), (-.028, .088), (-.018, .098), (.01, .102), (.075, .096), (.085, .088), (.085, .02)]; v = []
        for off, d in prof: v += [M(s, z, side * d) for s, z in ring120(c, w + 2 * off, WH + 2 * off, RC + off)]
        f = [[j * 120 + i, j * 120 + (i + 1) % 120, (j + 1) * 120 + (i + 1) % 120, (j + 1) * 120 + i] for j in range(6) for i in range(120)]; newmesh("slim_%s_%d" % (tag, k), v, f if side > 0 else [q[::-1] for q in f], ALU)
        for i, (s, z) in enumerate(ring120(c, w + .10, WH + .10, RC + .05, 34)): o = O.new("wh_slimscrew", SCR); C.objects.link(o); o.location = M(s, z, side * .100)
    v = [M(s, z, d) for d, g_ in ((.03, -.055), (.03, -.02)) for s, z in ring120(c, w + 2 * g_, WH + 2 * g_, RC + g_)]; newmesh("slim_gasket_%d" % k, v, [[i, (i + 1) % 120, 120 + (i + 1) % 120, 120 + i] for i in range(120)], RUB)
for n in ("house", "coaming"):
    m = D.materials["v14_%s_old" % n]
    for q in m.node_tree.nodes:
        if q.type == "TEX_IMAGE": q.image = D.images.load(os.path.join(TEX, os.path.basename(bpy.path.abspath(q.image.filepath)) if False else n + ("_h.jpg" if q.image.name.split(".")[0].endswith("_h") else ".jpg"))); q.image.colorspace_settings.name = "Non-Color" if "_h" in q.image.name else "sRGB"
for o in list(O):                                         # bunk posts and bolts at half the thickness
    if re.match(r"v14_(bunk_post|bolt|pbolt)(\.\d+)?$", o.name):
        c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8; k = .62 if "post" in o.name else .5; o.matrix_world = Matrix.Translation(c) @ Matrix.Diagonal((k, k, 1 if "post" in o.name else k, 1)) @ Matrix.Translation(-c) @ o.matrix_world
for o in O:                                               # window borders: upright pieces stop at the level ones instead of running through them (the black corners)
    if re.match(r"v9_border_.*_2\d$", o.name): h_ = o.dimensions.z / F; o.data = o.data.copy(); [setattr(v.co, "z", v.co.z * (h_ - .49) / h_) for v in o.data.vertices]
pl = [O["wh_pile_%d" % k] for k in range(13)]; pc = np.mean([(np.array(bnd(o)[0]) + np.array(bnd(o)[1])) / 2 for o in pl], axis=0)
for o in pl:                                              # the charts on the bag bend over it
    o.data = o.data.copy(); iv = o.matrix_world.inverted()
    for v in o.data.vertices: w = o.matrix_world @ v.co; q = ft(w); w.z -= .55 * ((q[0] - pc[0]) ** 2 + (q[1] - pc[1]) ** 2) * F; v.co = iv @ w
for m in [m for m in D.materials if m.name.startswith("wh_dial")]:                          # radio dials with a real scale printed on them
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; g_ = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cb = nt.nodes.new("ShaderNodeCombineXYZ"); im = nt.nodes.new("ShaderNodeTexImage"); im.image = D.images.load(os.path.join(TEX, "dial.jpg"), check_existing=True); nt.links.new(g_.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Y"], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"]); nt.links.new(cb.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], b.inputs["Base Color"]); nt.links.new(im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .10
DUCT = mat("gaffer", (.035, .033, .031), .55)
for o in list(O):                                         # the seat was mended with gaffer tape, not painter's tape
    if o.name.startswith("wh_tape") and o.type == "MESH":
        q = ft(sum((o.matrix_world @ Vector(k) for k in o.bound_box), Vector()) / 8)
        if q[0] > 18.8 and abs(q[1]) < 1.7: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(DUCT); print("TAPE", o.name)
for sc in (S, NTS):                                       # the picture: no blur pass, less glow, almost no colour fringe
    N = sc.node_tree.nodes; N["Blur.001"].size_x = N["Blur.001"].size_y = 0; N["Lens Distortion"].inputs["Dispersion"].default_value = .002; N["Glare"].mix = -.93; N["Mix.003"].inputs[0].default_value = .16; sc.cycles.filter_width = 1.1

# ---------------- 2. the kit: true sizes in feet, origin at the base, one mesh per thing ----------------
pm = mat("papers", (1, 1, 1), .8); nt = pm.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(TEX, "papers.jpg")); nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); PAPER = pm
c_ = lambda n, c, r_=.45, m_=0.: mat(n, c, r_, m_)
YEL, BLU, BLA, REDP, WHP, WOODP, PINK, STEEL, BRASS, COPPER = c_("pencil_yellow", (.70, .40, .02)), c_("pen_blue", (.02, .05, .30), .3), c_("pen_black", (.012, .012, .014), .35), c_("pen_red", (.45, .02, .015), .35), c_("white_plastic", (.70, .68, .62), .4), c_("raw_wood", (.50, .32, .16), .8), c_("eraser", (.55, .20, .18), .9), c_("steel", (.45, .44, .42), .35, 1.), c_("brass", (.50, .33, .10), .35, 1.), c_("copper", (.48, .20, .09), .4, 1.)
ENAM, RIM, COFF, FOAM, ASH, FILT, CORKM, GLASSM, ORAF, TAN = c_("enamel", (.66, .64, .57), .22), c_("enamel_rim", (.03, .05, .16), .3), c_("coffee", (.018, .007, .003), .06), c_("styrofoam", (.74, .72, .66), .7), c_("ash", (.20, .19, .18), .95), c_("cig_filter", (.52, .30, .12), .8), c_("cork", (.35, .20, .10), .9), c_("dirty_glass", (.30, .36, .30), .08), c_("float_orange", (.62, .13, .02), .5), c_("kraft", (.40, .28, .16), .85)
GUANO, WEED, GREEN = c_("gull", (.72, .71, .64), .9), c_("seaweed", (.05, .07, .015), .5), c_("lighter_green", (.03, .30, .10), .2)
class Kit:
    def __init__(s): s.v, s.f, s.m, s.uv, s.mats = [], [], [], {}, []
    def _m(s, m): m in s.mats or s.mats.append(m); return s.mats.index(m)
    def turn(s, prof, m, at=(0, 0, 0), ax=(0, 0, 1), n=14):
        """profile of (height, radius); every point gets a ring, so ends close when the radius is tiny"""
        q = Vector(ax).normalized().to_track_quat("Z", "Y"); at = Vector(at); b = len(s.v); k = s._m(m); s.v += [at + q @ Vector((r * math.cos(6.28319 * i / n), r * math.sin(6.28319 * i / n), h)) for h, r in prof for i in range(n)]
        for j in range(len(prof) - 1):
            for i in range(n): s.f.append((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)); s.m.append(k)
        return s
    def rod(s, a, b, r, m, n=8): a, b = Vector(a), Vector(b); l = (b - a).length; return s.turn([(0, r * .05), (0, r * .8), (r * .2, r), (l - r * .2, r), (l, r * .8), (l, r * .05)], m, a, b - a, n)
    def wire(s, pts, r, m, n=6):
        pts = [Vector(p) for p in pts]; b = len(s.v); k = s._m(m)
        for i, p in enumerate(pts): d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); q = d.to_track_quat("Z", "Y"); s.v += [p + q @ Vector((r * math.cos(6.28319 * j / n), r * math.sin(6.28319 * j / n), 0)) for j in range(n)]
        for i in range(len(pts) - 1):
            for j in range(n): s.f.append((b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j)); s.m.append(k)
        return s
    def slab(s, w, l, h, m, z=0, r=.12):
        """thin rounded block"""
        o = [(w / 2 * math.copysign(abs(math.cos(a)) ** .35, math.cos(a)), l / 2 * math.copysign(abs(math.sin(a)) ** .35, math.sin(a))) for a in np.linspace(0, 6.28319, 25)[:-1]]; b = len(s.v); k = s._m(m); L = [(z, .02), (z, 1 - r), (z + h * .3, 1), (z + h * .7, 1), (z + h, 1 - r), (z + h, .02)]; s.v += [Vector((x * q, y * q, zz)) for zz, q in L for x, y in o]
        for j in range(5):
            for i in range(24): s.f.append((b + j * 24 + i, b + j * 24 + (i + 1) % 24, b + (j + 1) * 24 + (i + 1) % 24, b + (j + 1) * 24 + i)); s.m.append(k)
        return s
    def sheet(s, w, l, cell, curl, sd, m=None, fold=0., n=8, crop=(0, 1, 0, 1)):
        """a piece of paper: cell (row, column) of the sheet, corners lifting"""
        b = len(s.v); k = s._m(m or PAPER); r = random.Random(sd); cs = [r.random() ** 1.6 for _ in range(4)]; a0, a1 = r.uniform(-1, 1), r.uniform(0, 6)
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n, j / n; z = .004 + curl * (cs[0] * max(0, 1 - 1.6 * (u + v)) ** 2 + cs[1] * max(0, 1 - 1.6 * (1 - u + v)) ** 2 + cs[2] * max(0, 1 - 1.6 * (u + 1 - v)) ** 2 + cs[3] * max(0, 1 - 1.6 * (2 - u - v)) ** 2) + curl * .10 * (1 + math.sin(u * 3 * a0 + a1 + v * 2)) + fold * abs(u - .5) * w; s.uv[len(s.v)] = ((cell[1] + .02 + .96 * (crop[0] + u * (crop[1] - crop[0]))) / 8, 1 - (cell[0] + 1 - .02 - .96 * (crop[2] + v * (crop[3] - crop[2]))) / 8); s.v.append(Vector(((u - .5) * w, (v - .5) * l, z)))
        for j in range(n):
            for i in range(n): q = b + j * (n + 1) + i; s.f.append((q, q + 1, q + n + 2, q + n + 1)); s.m.append(k)
        return s
    def done(s, name):
        me = D.meshes.new("k_" + name); me.from_pydata([tuple(q * F) for q in s.v], [], s.f); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", [True] * len(s.f))
        if s.uv: l_ = me.uv_layers.new(); [setattr(l_.data[l.index], "uv", s.uv.get(l.vertex_index, (0, 0))) for l in me.loops]
        KIT.setdefault(re.sub(r"\d+$", "", name), []).append(me); return me
KIT = {}; RAD_ = {}
for k in range(16): Kit().sheet(.25, .25, (k // 8, k % 8), .075, k).done("postit%d" % k)
for k in range(8): Kit().sheet(.46, .70, (2, k), .09, 20 + k).done("note%d" % k); Kit().sheet(.71, .92, (3, k), .10, 30 + k, fold=.03 * (k % 2)).done("form%d" % k); Kit().sheet(.24, .52, (4, k), .11, 40 + k).done("receipt%d" % k); Kit().sheet(.29, .31, (5, k), .05, 50 + k).done("photo%d" % k)
for k in range(6): Kit().sheet(.29, .17, (6, k), .02, 60 + k, crop=(0, 1, .2, .8)).done("card%d" % k)
for k in range(8): Kit().sheet(.30, .075, (7, k), .012, 70 + k, crop=(0, 1, .38, .72), n=6).done("label%d" % k)
Kit().slab(.13, .16, .025, PAPER if False else REDP).sheet(.13, .16, (6, 6), .0, 1).done("matches")
for k, (m, l) in enumerate(((YEL, .58), (YEL, .36), (GREEN, .50))): r = .0125; Kit().turn([(0, .001), (0, r), (.045, r)], PINK, (0, 0, r), (1, 0, 0), 8).turn([(.045, r * 1.06), (.085, r * 1.06)], BRASS, (0, 0, r), (1, 0, 0), 10).turn([(.085, r), (l - .07, r)], m, (0, 0, r), (1, 0, 0), 6).turn([(l - .07, r), (l - .015, r * .3)], WOODP, (0, 0, r), (1, 0, 0), 8).turn([(l - .015, r * .3), (l, .0008)], BLA, (0, 0, r), (1, 0, 0), 6).done("pencil%d" % k)
for k, m in enumerate((BLU, BLA, REDP)): r = .013; Kit().turn([(0, .001), (0, r * .9), (.36, r * .9)], WHP, (0, 0, r), (1, 0, 0), 8).turn([(.29, r * 1.1), (.30, r * 1.25), (.47, r * 1.15), (.48, r * .5), (.48, .001)], m, (0, 0, r), (1, 0, 0), 10).rod((.31, 0, r * 2.3), (.44, 0, r * 2.4), .005, m, 5).done("pen%d" % k)
Kit().turn([(0, .001), (0, .028), (.27, .028), (.275, .02)], WHP, (0, 0, .03), (1, 0, 0)).turn([(.27, .03), (.40, .029), (.41, .02), (.41, .001)], BLA, (0, 0, .03), (1, 0, 0)).done("marker")
def cup(m, rim, fill, h=.29, r=.135, handle=True, lv=.62):
    k = Kit().turn([(0, .001), (0, r * .86), (.012, r * .92), (h * .5, r), (h - .01, r)], m, n=24).turn([(h - .01, r), (h, r * 1.03), (h + .006, r * .99), (h, r * .94)], rim, n=24).turn([(h, r * .94), (h * .1, r * .88), (h * .1, .001)], m, n=24)
    if fill: k.turn([(h * lv, r * .925), (h * lv, .001)], fill, n=24)
    if handle: k.wire([(r * .97 + .085 * math.sin(a), 0, h * .5 + .085 * math.cos(a)) for a in np.linspace(.15, 3.0, 12)], .013, m)
    return k
cup(ENAM, RIM, COFF).done("mug0"); cup(c_("mug_brown", (.16, .07, .03), .25), TAN, COFF, .31, .13, True, .25).done("mug1"); cup(ENAM, RIM, None).done("mug2"); cup(c_("mug_green", (.04, .13, .09), .25), ENAM, COFF, .30, .14, True, .8).done("mug3")
for k, lv in enumerate((.7, .2)): Kit().turn([(0, .001), (0, .085), (.33, .125), (.345, .135), (.35, .125), (.33, .115), (.02, .078)], FOAM, n=20).turn([(.33 * lv, .085 + .035 * lv), (.33 * lv, .001)], COFF, n=20).done("foamcup%d" % k)
k = cup(ENAM, RIM, None, .36, .13, False)                 # a mug full of pens and pencils
for i in range(8): a = i * .8; p = Vector((.05 * math.cos(a), .05 * math.sin(a), .03)); q = Vector((.15 * math.cos(a), .15 * math.sin(a), .52 + .1 * (i % 3))); k.rod(p, q, .0125, [YEL, BLU, BLA, YEL, REDP, WHP, YEL, BLA][i]); k.rod(q, q + (q - p).normalized() * .05, .013, [PINK, BLU, BLA, WOODP, REDP, BLU, PINK, BLA][i])
k.done("penmug")
Kit().turn([(0, .001), (0, .16), (.05, .20), (.075, .20), (.07, .17), (.02, .14), (.02, .001)], GLASSM, n=26).done("trayonly"); k = Kit().turn([(0, .001), (0, .16), (.05, .20), (.075, .20), (.07, .17), (.02, .14), (.02, .001)], GLASSM, n=26).turn([(.022, .13), (.04, .05), (.045, .001)], ASH, n=16)
for i in range(9): a = i * 2.4; r = .03 + .012 * i; p = Vector((r * math.cos(a), r * math.sin(a), .045 + .004 * i)); d = Vector((math.cos(a + 1), math.sin(a + 1), .15)) * .05; k.rod(p, p + d, .0125, FILT); k.rod(p + d, p + d * 1.8, .0125, FOAM); k.rod(p + d * 1.8, p + d * 2, .0115, ASH)
k.done("ashtray"); KIT.pop("trayonly")
for i in range(3): Kit().rod((0, 0, .0125), (.085, 0, .0125), .0125, FILT).rod((.085, 0, .0125), (.085 + .05 * (i + 1) * .6, .012 * i, .0125), .0122, FOAM).rod((.085 + .05 * (i + 1) * .6, .012 * i, .0125), (.10 + .05 * (i + 1) * .6, .016 * i, .012), .0115, ASH).done("butt%d" % i)
for i, m in enumerate((REDP, YEL, GREEN)): Kit().turn([(0, .02), (.005, .037), (.19, .037), (.20, .03)], m, (0, 0, .037), (1, 0, 0), 12).turn([(.20, .034), (.255, .034), (.26, .02)], STEEL, (0, 0, .037), (1, 0, 0), 12).done("lighter%d" % i)
Kit().wire([(x, y, .004) for x, y in ((.0, .0), (.09, .0), (.105, .012), (.09, .024), (.012, .024), (.0, .015), (.012, .006), (.075, .006))], .0025, STEEL, 5).done("clip"); [Kit().turn([(0, .001), (0, .037 + .006 * i), (.006, .037 + .006 * i), (.006, .001)], m, n=18).done("coin%d" % i) for i, m in enumerate((COPPER, STEEL, STEEL))]
for i, (l, m) in enumerate(((.10, STEEL), (.16, BRASS), (.07, COPPER))): Kit().turn([(0, .001), (0, .017), (.012, .017), (.013, .0075), (l, .0065), (l + .008, .001)], m, (0, 0, .016), (1, .05, -.08), 8).done("screw%d" % i)
[Kit().turn([(0, .012), (0, .027), (.02, .027), (.02, .012), (0, .012)], m, n=6 if i == 0 else 16).done("nut%d" % i) for i, m in enumerate((STEEL, BRASS))]; Kit().turn([(0, .001), (0, .010), (.03, .010)], STEEL, (0, 0, .012), (1, 0, 0), 10).turn([(.03, .0095), (.075, .0095)], GLASSM, (0, 0, .012), (1, 0, 0), 10).turn([(.075, .010), (.105, .010), (.105, .001)], STEEL, (0, 0, .012), (1, 0, 0), 10).done("fuse")
for i, (r, l, m) in enumerate(((.023, .165, BLA), (.056, .20, REDP))): Kit().turn([(0, .001), (0, r), (l * .7, r)], m, (0, 0, r), (1, 0, 0), 14).turn([(l * .7, r), (l, r), (l, r * .4), (l * 1.03, r * .35), (l * 1.03, .001)], COPPER, (0, 0, r), (1, 0, 0), 14).done("battery%d" % i)
[Kit().turn([(0, .042), (.012, .046), (.022, .040), (.022, .001)], m, n=21).done("cap%d" % i) for i, m in enumerate((REDP, STEEL, YEL))]
k = Kit().wire([(.045 * math.cos(a), .045 * math.sin(a), .006) for a in np.linspace(0, 6.3, 20)], .004, STEEL)
for a in (.3, 1.2, 2.0): d = Vector((math.cos(a), math.sin(a), 0)); e = Vector((-d.y, d.x, 0)); k.turn([(0, .001), (0, .035), (.007, .035), (.007, .001)], BRASS, d * .08 + Vector((0, 0, .004 * a)), n=12); k.wire([d * .1 + Vector((0, 0, .008)), d * .23 + Vector((0, 0, .006))], .009, BRASS, 4); k.wire([d * .17 + Vector((0, 0, .008)), d * .17 + e * .02 + Vector((0, 0, .008))], .006, BRASS, 4)
k.turn([(0, .001), (.01, .04), (.05, .05), (.12, .05), (.16, .04), (.17, .001)], CORKM, (-.06, -.02, .05), (-1, -.3, 0)).done("keys")
Kit().wire([(.07 * math.cos(a) * (1 + .2 * math.sin(3 * a)), .05 * math.sin(a), .004) for a in np.linspace(0, 6.3, 26)], .0035, TAN, 4).done("rubberband"); [Kit().turn([(0, .06 + .03 * i), (0, .13 + .03 * i), (h, .13 + .03 * i), (h, .06 + .03 * i), (0, .06 + .03 * i)], m, n=26).done("taperoll%d" % i) for i, (m, h) in enumerate(((BLA, .06), (TAN, .08), (WHP, .15)))]
for i in range(3):                                        # crumpled paper
    k = Kit(); n, r0 = 14, .075; b = [(-math.cos(3.14159 * j / 9), math.sin(3.14159 * j / 9)) for j in range(10)]
    for j, (h, r) in enumerate(b):
        for q in range(n): p = Vector((r * math.cos(6.28319 * q / n), r * math.sin(6.28319 * q / n), h)); g = r0 * (1 + .55 * mnoise.noise(p * 2.7 + Vector((i * 9, 0, 0)))); k.uv[len(k.v)] = (((2 + i) % 8 + q / n * .9 + .05) / 8, 1 - (3 + j / 9 * .9 + .05) / 8); k.v.append(p * g + Vector((0, 0, r0 * .85)))
    km = k._m(PAPER)
    for j in range(9):
        for q in range(n): k.f.append((j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q)); k.m.append(km)
    me = k.done("crumple%d" % i); me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
[Kit().turn([(0, .001), (0, .09), (.02, .108), (.36, .108), (.385, .088), (.385, .08), (.375, .001)], m, (0, 0, 0) if i < 2 else (0, 0, .108), (0, 0, 1) if i < 2 else (1, 0, 0), 22).turn([(.02 + .1, .1086), (.02 + .22, .1086)], WHP, (0, 0, 0) if i < 2 else (0, 0, .108), (0, 0, 1) if i < 2 else (1, 0, 0), 22).done("can%d" % i) for i, m in enumerate((STEEL, REDP, BLU))]
for i, m in enumerate((ORAF, WHP)): Kit().turn([(0, .001), (.01, .04), (.06, .10), (.14, .125), (.22, .10), (.27, .04), (.28, .001)], m, (0, 0, .125), (1, 0, 0), 18).turn([(.12, .128), (.16, .128)], REDP, (0, 0, .125), (1, 0, 0), 18).done("float%d" % i)
[Kit().turn([(0, .001), (.01, .02), (.05, .032), (.09, .02), (.10, .001)], STEEL, (0, 0, .03), (1, 0, 0), 10).done("sinker"), Kit().turn([(0, .001), (0, .08), (.02, .08), (.025, .05), (.09, .05), (.095, .08), (.115, .08), (.115, .001)], WHP, n=20).turn([(.026, .072), (.055, .076), (.088, .072)], LINE if "LINE" in globals() else GREEN, n=20).done("linespool")]
hk = lambda k, o, m: k.wire([Vector(o) + Vector(p) for p in ((0, 0, .006), (.09, 0, .006), (.115, .012, .006), (.12, .035, .006), (.10, .052, .006), (.08, .045, .012))], .0035, m, 5)
hk(Kit(), (0, 0, 0), STEEL).done("hook"); [hk(Kit().turn([(0, .001), (.03, .025), (.12, .032), (.24, .012), (.25, .001)], m, (0, 0, .03), (1, 0, 0), 12).turn([(.05, .010), (.055, .010), (.055, .001)], BLA, (.05, .024, .036), (0, 1, .3), 8), (.10, -.03, 0), STEEL).done("lure%d" % i) for i, m in enumerate((REDP, YEL, GREEN))]
Kit().slab(.035, .24, .05, WOODP).wire([(-.02, .02, .03), (0, .02, .055), (.02, .02, .03)], .004, STEEL).done("peg"); Kit().wire([(.05 * math.cos(a), .075 * math.sin(a), .012) for a in np.linspace(-.9, 4.05, 16)], .012, STEEL, 8).rod((.045, -.062, .012), (-.045, -.062, .012), .014, STEEL).done("shackle"); Kit().slab(.10, .12, .055, BRASS).wire([(-.032, .05, .03), (-.032, .11, .03), (-.015, .135, .03), (.015, .135, .03), (.032, .11, .03), (.032, .05, .03)], .009, STEEL).done("padlock")
Kit().turn([(0, .001), (0, .02), (.36, .012), (.38, .001)], STEEL, (0, 0, .015), (1, 0, 0), 8).turn([(-.05, .001), (-.04, .03), (.0, .035), (.05, .02), (.06, .001)], STEEL, (.42, 0, .012), (1, 0, 0), 12).done("spoon")
for i in range(5):                                        # gull droppings, dried salt: the oldest proof of size there is
    k = Kit(); n = 22; r = [.05 * (1 + .5 * mnoise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, i * 4.))) + (.9 * (rnd.random() ** 5))) for a in np.linspace(0, 6.28, n)]; k.v = [Vector((q * r[j] * math.cos(6.28319 * j / n), q * r[j] * math.sin(6.28319 * j / n), .001 + .005 * (1 - q))) for q in (.02, .6, 1.) for j in range(n)]; k.f = [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(2) for j in range(n)]; k.f = [q[::-1] for q in k.f]; k.m = [k._m(GUANO)] * len(k.f); k.done("gull%d" % i)
for i in range(3): k = Kit(); [k.wire([(.03 * j * math.cos(q + .3 * math.sin(j)), .03 * j * math.sin(q + .25 * math.cos(j * 1.3)), .006 + .004 * (j % 2)) for j in range(9)], .006, WEED, 4) for q in np.linspace(0, 5.5, 6 + i)]; k.done("weed%d" % i)
for i in range(4): p = [Vector((0, 0, .02))]; a = rnd.random() * 6; [(p.append(p[-1] + Vector((math.cos(a), math.sin(a), 0)) * .05), globals().__setitem__("a", a + rnd.uniform(-.7, .7))) for _ in range(12 + 5 * i)]; Kit().wire(p, .018 - .003 * i, D.materials["v9_rope"] if i % 2 == 0 else BLA, 6).done("offcut%d" % i)
print("KIT", len(KIT), sum(len(v) for v in KIT.values()), "%.0fs" % (time.time() - T0), flush=True)

# ---------------- 3. dropping things where they would really end up ----------------
COUNT = {}; BAD = re.compile(r"(sea|glass|lens|btn|sw_lever|wheel|rope|coil|cable|NL_|snd_screen|rad_dial|curtain|plexi)", re.I)
def put(kind, p, nn, spin, k=1., lift=0.):
    """one thing on a surface: p in world, nn its normal, spin about the normal in degrees"""
    o = O.new("s_" + kind, rnd.choice(KIT[kind])); SM.objects.link(o); q = nn.to_track_quat("Z", "Y") if abs(nn.z) < .9 else Vector((0, 0, 1)).rotation_difference(nn); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Matrix.Rotation(math.radians(spin), 3, "Z").to_quaternion(); o.location = p + nn * (.002 + lift) * F; o.scale = (k,) * 3; COUNT[kind] = COUNT.get(kind, 0) + 1; return o
def cast(a, d, far=60): h = S.ray_cast(DG, P(*a), Vector(d).normalized(), distance=far * F); return h if h[0] else None
SIZE = dict(mug=.17, foamcup=.15, penmug=.17, ashtray=.22, form=.45, note=.32, receipt=.2, photo=.18, postit=.14, can=.13, taperoll=.16, crumple=.1, keys=.2, float=.18)
def scatter(x0, x1, y0, y1, ztop, zmin, things, seed, tries=26):
    """things: 'pencil4 mug2 ...'. Rays fall from ztop; what they hit must be level and above zmin; nothing lands on something else"""
    r = random.Random(seed); done = []
    for w in things.split():
        kind, n = re.match(r"([a-z]+)(\d+)", w).groups(); big = SIZE.get(kind, .07); flat = kind in ("form", "note", "receipt", "photo", "postit", "gull", "card")
        for _ in range(int(n)):
            for _ in range(tries):
                x, y = r.uniform(x0, x1), r.uniform(y0, y1); h = cast((x, y, ztop), (0, 0, -1))
                if not h or h[2].z < .93 or ft(h[1])[2] < zmin or BAD.search(h[4].name): continue
                if not flat and any((x - a) ** 2 + (y - b) ** 2 < (big + c) ** 2 for a, b, c in done): continue
                if big > .1 and any((lambda q: not q or abs(q[1].z - h[1].z) > .05 * F)(cast((x + a, y + b, ztop), (0, 0, -1))) for a, b in ((big * .7, 0), (-big * .7, 0), (0, big * .7), (0, -big * .7))): continue
                put(kind, h[1], h[2], r.uniform(0, 360), 1, .002 * r.random() if flat else 0); (None if flat else done.append((x, y, big))); break
def stick(kind, a, d, tilt=None, k=1.):
    """stuck or pinned on whatever stands in that direction"""
    h = cast(a, d)
    if not h or BAD.search(h[4].name): return
    n = h[2] if h[2].dot(Vector(d)) < 0 else -h[2]; o = put(kind, h[1], n, 0, k, .003); up_ = Vector((0, 0, 1)) - n * n.z
    if up_.length > .2: y = up_.normalized(); x = y.cross(n); m = Matrix((x, y, n)).transposed(); o.rotation_quaternion = (Matrix.Rotation(math.radians(rnd.uniform(-9, 9) if tilt is None else tilt), 3, n) @ m).to_quaternion()
    return o
# wheelhouse
scatter(16.0, 17.5, -5.2, 5.2, 13.6, 12.44, "mug3 foamcup2 penmug1 ashtray2 form3 note6 receipt7 postit8 photo2 card4 pencil7 pen6 marker2 butt7 lighter2 matches2 clip9 coin8 screw16 nut9 fuse7 battery5 cap5 keys1 rubberband5 taperoll2 crumple4 hook6 lure2 sinker5 linespool2 spoon2 offcut3", 1)
scatter(17.9, 19.95, 4.3, 5.6, 13.2, 11.8, "mug1 foamcup1 note2 receipt3 pencil2 pen1 screw5 cap2 butt2 spoon1 can1 crumple1", 2); scatter(17.8, 23.4, -5.3, 5.3, 11, 9.1, "butt9 receipt4 crumple5 cap5 screw8 offcut4 can3 postit3 pencil1 note2 coin2 clip3 weed2", 3); scatter(23.6, 25.2, -4.9, 4.9, 12.5, 10.3, "can3 mug1 note1 receipt2 butt4 lighter1 cap2 peg2", 4)
for y, z in ((-2.15, 13.93), (-1.7, 13.98), (-.72, 13.75), (2.15, 13.45), (3.4, 13.3), (-3.1, 12.78), (-1.05, 12.62), (-2.75, 14.25), (-1.45, 14.6), (1.55, 14.3), (1.62, 13.5), (-4.4, 13.35), (4.35, 14.4), (1.75, 14.75), (-1.62, 13.35), (-4.62, 14.1), (1.45, 13.9)): stick("postit", (19.4, y, z), (-1, 0, 0))
for y, z in ((-1.5, 11.6), (.9, 11.75), (1.35, 11.35), (2.3, 11.8), (3.1, 11.5), (-1.4, 10.9), (3.6, 11.0), (-4.6, 11.7)): stick(rnd.choice(("postit", "note", "receipt", "card")), (17.85, y, z), (-1, 0, 0))
for y in np.linspace(-4.0, -2.3, 6): stick("label", (18.4, y, 11.92), (-1, 0, 0), 0, .8); stick("label", (18.4, y, 11.22), (-1, 0, 0), 0, .8)
for sg_ in (-1, 1):
    for x, z, kd in ((18.4, 11.7, "form"), (19.2, 11.95, "note"), (19.8, 11.5, "photo"), (18.9, 11.1, "receipt"), (19.9, 12.2, "postit"), (18.0, 12.5, "photo"), (19.5, 12.75, "card"), (18.6, 12.75, "postit"), (20.05, 12.8, "photo"), (17.9, 11.2, "photo")): stick(kd, (x, sg_ * 3.6, z), (0, sg_, 0))
# lower deck: salon, dinette, galley, front cabin
scatter(19.4, 21.4, -2.8, -1.6, 6.5, 4.0, "mug1 receipt2 note2 pencil2 butt3 screw5 cap2 lighter1 coin3 fuse3 spoon1", 5); scatter(25.6, 27.8, 2.0, 3.3, 6.5, 4.6, "mug2 foamcup1 ashtray1 note3 receipt3 pencil2 pen2 butt3 cap2 coin4 card2 spoon2 matches1 photo2", 6); scatter(21.2, 25, 4.0, 5.6, 6.3, 4.3, "mug3 spoon4 can3 cap3 receipt2 note1 screw3 foamcup1 lighter1 rubberband2", 7); scatter(22.5, 24.7, -6, -3.7, 6.5, 4.3, "spoon2 mug1 cap2 matches1", 8)
scatter(18, 28, -5.5, 4.5, 4.0, 2.2, "butt8 crumple6 receipt5 cap6 screw8 offcut5 can4 coin3 pencil2 note3 peg2", 9); scatter(14.6, 17.4, -5.7, -4.25, 6.4, 4.7, "mug2 foamcup1 ashtray1 note4 receipt3 pencil4 pen3 photo3 postit4 coin5 battery3 screw6 clip5 lighter1 keys1 cap2 butt3 card3", 10); scatter(15.4, 17.4, -4, 5.5, 4.3, 2.2, "butt4 receipt3 crumple3 cap3 can3 coin2 offcut2 note2", 11); scatter(13.1, 15.1, -1.9, 3.3, 5.5, 3.8, "note2 photo2 receipt1 pencil1 lighter1 battery1", 12)
for y, z in ((-4.6, 7.2), (-3.9, 6.4), (-2.9, 7.9), (-2.4, 5.2), (-1.0, 5.6), (-.4, 6.1), (.6, 7.7), (.4, 5.4), (1.1, 6.6), (-3.2, 5.6), (-1.7, 5.9), (.9, 4.9), (-4.9, 5.6)): stick(rnd.choice(("note", "form", "photo", "receipt", "card", "postit")), (19.6, y, z), (-1, 0, 0))
for x, z in ((15.0, 5.35), (15.6, 6.2), (16.4, 6.25), (17.1, 6.3), (14.9, 6.0), (16.0, 5.3), (15.3, 7.9), (16.6, 7.8), (17.2, 7.3)): stick(rnd.choice(("photo", "note", "receipt", "postit", "card")), (x, -4.6, z), (0, -1, 0))
for y, z in ((-4.7, 7.7), (-5.2, 6.9), (1.2, 6.5), (.2, 6.4), (-.1, 8.2), (1.2, 8.1)): stick(rnd.choice(("photo", "note", "postit")), (16.6, y, z), (1, 0, 0))
for y, z in ((3.0, 7.0), (4.2, 5.0), (1.4, 5.6), (2.2, 4.8), (3.6, 4.6), (5.0, 7.4)): stick(rnd.choice(("photo", "card", "postit")), (14.6, y, z), (-1, 0, 0))
for x, z in ((20.6, 7.6), (23.6, 6.4), (24.6, 7.2), (25.4, 6.4), (23.2, 7.9), (24.1, 7.8), (27.7, 6.2)): stick(rnd.choice(("photo", "note", "card", "receipt")), (x, 3.4, z), (0, 1, 0))
# cockpit, side decks, foredeck, roofs
scatter(29, 47, -6.2, 6.2, 4.0, 1.2, "butt14 cap14 can9 offcut16 hook10 sinker10 lure6 peg5 screw18 nut8 weed14 gull9 crumple4 receipt4 shackle4 taperoll2 linespool2 lighter1 mug1 battery2 padlock1", 13); scatter(29, 47.6, 6.5, 7.6, 6, 4.2, "hook6 gull5 cap3 butt3 peg3 lure2 sinker3 shackle2 mug1 can1 offcut2", 14); scatter(29, 47.6, -7.6, -6.5, 6, 4.2, "hook6 gull5 cap2 butt3 peg3 lure2 can2 offcut2", 15)
scatter(1.5, 12, -4.6, 4.6, 9, 6.1, "gull12 offcut5 shackle3 weed4 butt3 cap2 can1", 16); scatter(12, 16, -6.5, 6.5, 10.4, 8.7, "gull14 weed1 cap1", 17); scatter(16.5, 27, -5.2, 5.2, 19, 15.2, "gull20", 18); scatter(24.5, 31, -5.9, 5.9, 11.0, 9.1, "gull6 can3 butt6 cap4 offcut5 peg3 weed2 crumple2 screw6", 19)
print("SMALL", sum(COUNT.values()), COUNT, "%.0fs" % (time.time() - T0), flush=True)
O_VH = O.get("prop_life_seadogs_compass")

# ---------------- 4. cables: thin, clipped where someone had time, hanging where nobody did ----------------
CB = [c_("cable_black", (.012, .012, .013), .55), c_("cable_grey", (.17, .17, .165), .6), c_("cable_white", (.50, .48, .42), .6), c_("cable_red", (.30, .015, .012), .5), c_("cable_yellow", (.45, .30, .03), .55)]
def cable(pts, r=.013, m=None, sag=0., n=14, wob=.012, clips=0, sd=0):
    """through the given points in feet; sag drops the middle of every span"""
    R_ = random.Random(sd + len(pts)); q = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        for i in range(n): t = i / n; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t) * (.6 + .8 * R_.random() * .3); q.append(p + Vector([R_.uniform(-wob, wob) for _ in range(3)]) * (1 if 0 < i else 0))
    q.append(Vector(pts[-1])); cu = D.curves.new("cable", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 1; cu.resolution_u = 3; sp = cu.splines.new("NURBS"); sp.points.add(len(q) - 1); sp.order_u = 4; sp.use_endpoint_u = True
    for p, v in zip(sp.points, q): p.co = (*P(*v), 1)
    cu.materials.append(m or CB[0]); o = O.new("r_cable", cu); RG.objects.link(o)
    for i in range(clips): p = q[int((i + .5) / clips * (len(q) - 1))]; k = O.new("r_clip", CLIP); RG.objects.link(k); k.location = P(*p)
    return o
CLIP = Kit().turn([(-.018, .001), (-.018, .022), (.018, .022), (.018, .001)], WHP, (0, 0, 0), (1, 0, 0), 8).done("cclip"); CLIPY = Kit().turn([(-.012, .001), (-.012, .024), (.012, .024), (.012, .001)], BLA, (0, 0, 0), (0, 1, 0), 8).done("cclipy")
for k in range(5): cable([M(s, 13.02 - .035 * k, -.10) and ft(M(s, 13.02 - .035 * k, -.12)) for s in np.linspace(-7.6 + k, 7.2 - .7 * k, 26)], .011 + .003 * (k % 2), CB[k], .0, 3, .010, 9 if k < 2 else 0, k)      # along the sill inside
for k in range(6): cable([ft(M(s, 15.07 + .025 * k, -.14)) for s in np.linspace(-8.4 + .6 * k, 8.2 - .9 * k, 24)], .010 + .003 * (k % 3), CB[(k * 2) % 5], .02, 3, .012, 7 if k % 2 else 0, 10 + k)
for k, (y, y2, d) in enumerate(((-1.9, -2.6, .5), (-3.6, -3.2, .8), (-.9, -1.6, 1.1), (1.2, .7, .7), (2.6, 3.3, .9), (3.0, 2.2, .5), (4.4, 3.9, .6), (.4, 1.4, 1.3))): cable([(17.58, y, 12.33), (17.70, y + .05, 12.20), (17.72, (y + y2) / 2, 12.2 - d), (17.62, y2, 12.28)], .010 + .004 * (k % 2), CB[k % 5], .10, 9, .012, 0, 30 + k)      # loops under the dash
for k, (y0, z0, y1) in enumerate(((-1.35, 12.9, -2.6), (-2.7, 12.7, -4.0), (3.0, 12.9, 4.3), (1.1, 12.6, 2.4), (-.8, 13.5, .2))): cable([(16.75, y0, z0), (16.35, (y0 + y1) / 2, 12.52), (16.5, y1, 12.5), (16.2, y1 + .4, 12.55)], .012, CB[k % 5], .03, 8, .02, 0, 40 + k)
for k in range(4): cable([(17.1 + .1 * k, -4.9 + 2.9 * k, 15.22), (18.6, -4.5 + 2.8 * k, 15.22), (20.2, -4.7 + 3.0 * k, 15.18)], .012, CB[(k + 1) % 5], .05 + .05 * (k % 2), 8, .012, 4, 50 + k)
for sd, (x, y, z, L) in enumerate(((18.2, 5.6, 15.1, 1.6), (19.6, -5.6, 15.1, 2.2), (17.2, 4.9, 14.95, 1.2))): cable([(x, y, z), (x + .05, y - .03 * np.sign(y), z - L * .5), (x + .15, y - .12 * np.sign(y), z - L), (x + .02, y - .05 * np.sign(y), z - L * .8)], .012, CB[sd], 0, 7, .012, 0, 60 + sd)
for k in range(5): z = 8.72 - .02 * k; cable([(17.85, -5.0 + .10 * k, z), (22, -5.05 + .1 * k, z), (28.2, -4.95 + .1 * k, z)], .012 + .004 * (k % 2), CB[k], .05 * (k % 3), 12, .012, 9 if k < 3 else 0, 70 + k)       # salon ceiling
for k, (x, y, z) in enumerate(((20.0, -1.6, 5.2), (18.4, 5.3, 7.3), (25.9, 2.7, 5.0), (17.0, -5.3, 5.6))): cable([(x, y, z), (x + .15, y + .15, z - .4), (x + .3, y + .35, z - (1.0 if k != 1 else .9)), (x + .1, y + .3 * (1 if y < 3 else -1), (z - 2.6 if k != 1 else z - .6))], .014, CB[k % 3], .05, 8, .02, 0, 80 + k)
for k in range(4): cable([(13.6, -5.4 + 3.4 * k, 8.72), (15.6, -5.3 + 3.4 * k, 8.70), (17.5, -5.5 + 3.5 * k, 8.72)], .012, CB[k], .06, 8, .01, 4, 90 + k)
for k in range(3): cable([(28.80 + .02 * k, -.4 + .06 * k, 8.5), (28.79 + .02 * k, .5, 8.45 - .05 * k), (28.79, 5.5, 8.4 - .05 * k), (28.8, 5.55, 5.0 + .8 * k), (28.8, 5.5, 2.4)], .013 + .003 * k, CB[k], .03, 9, .01, 11 if k < 2 else 0, 100 + k)     # aft bulkhead outside
cable([(24.6, .06, 17.0), (24.62, .1, 16.0), (24.9, .5, 15.86), (26.3, 4.9, 15.55), (26.15, 5.75, 15.0), (26.2, 5.95, 12.2), (26.2, 6.0, 9.35)], .016, CB[2], .02, 9, .015, 8, 110); cable([(17.7, .3, 16.05), (18.6, 1.6, 15.93), (20.4, 5.2, 15.66), (20.55, 5.95, 15.1), (20.6, 6.0, 12.3), (20.5, 6.05, 9.5)], .018, CB[0], .0, 9, .012, 7, 111); cable([(26.8, -5.6, 16.0), (26.5, -5.75, 15.1), (26.15, -5.95, 12.6), (26.1, -6.0, 9.4)], .014, CB[0], 0, 9, .02, 5, 112)
for sg_ in (-1, 1): cable([ft(M(sg_ * 6.62, 12.44, .10)), ft(M(sg_ * 6.75, 12.2, .22)), ft(M(sg_ * 7.0, 12.02, .12)), (18.6, sg_ * 6.05, 11.4), (18.9, sg_ * 6.12, 9.4)], .014, CB[0], .0, 8, .010, 3, 113 + sg_)
cable([(18.1, -2.5, 16.15), (18.6, -3.6, 15.9), (18.2, -5.4, 15.7), (18.1, -5.95, 15.2), (18.2, -5.98, 12.4)], .012, CB[3], .0, 8, .012, 4, 118)

# ---------------- 5. rope: coils on every hook and corner, lashings, loose ends ----------------
RP = [D.materials["v9_rope"], worn("rope_blue", (.05, .12, .26), (.22, .25, .26), 9, (.8, 1), .4, .8, .6, None, 260), worn("rope_green", (.06, .19, .10), (.24, .26, .18), 9, (.8, 1), .4, .8, .6, None, 260), worn("rope_white", (.50, .47, .38), (.30, .25, .17), 7, (.8, 1), .4, .8, .6, None, 260), worn("rope_orange", (.52, .15, .03), (.40, .27, .16), 8, (.8, 1), .4, .8, .6, None, 260)]
def rope(pts, r, m, name="r_rope"):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 2; cu.resolution_u = 3; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.order_u = 4; sp.use_endpoint_u = True
    for p, v in zip(sp.points, pts): p.co = (*P(*v), 1)
    cu.materials.append(m); o = O.new(name, cu); RG.objects.link(o); return o
def heap(x, y, z, R0, turns, r, m, sd, mess=.25):
    """a line dropped on deck: loops that slide off each other, one end running away"""
    q = random.Random(sd); L = []; n = 15; cx = cy = 0
    for i in range(turns * n):
        a = 6.28319 * i / n
        if i % n == 0: cx, cy, rr, ph = q.uniform(-1, 1) * R0 * mess, q.uniform(-1, 1) * R0 * mess, R0 * q.uniform(.6, 1.12), q.uniform(-.3, .3)
        t = (i % n) / n; L.append(Vector((x + cx + rr * math.cos(a + ph * t), y + cy + rr * (1 - .25 * mess * math.sin(a * 2)) * math.sin(a), z + r + 1.5 * r * (i / n) * .8 + q.uniform(0, r * .5))))
    s = [Vector(L[max(0, i - 1)]) * .25 + Vector(L[i]) * .5 + Vector(L[min(len(L) - 1, i + 1)]) * .25 for i in range(len(L))]; a = q.uniform(0, 6); e = s[-1]
    for i in range(12): a += q.uniform(-.5, .5); e = e + Vector((math.cos(a) * .16, math.sin(a) * .16, 0)); e.z = max(z + r, e.z - 2 * r); s.append(e.copy())
    return rope(s, r, m)
def hank(x, y, z, L, w, turns, r, m, sd, d=(1, 0)):
    """a coil hung on a hook, wrapped round its neck; d is the way its flat side runs"""
    q = random.Random(sd); s = []
    for i in range(turns):
        ww, ll, off = w * q.uniform(.75, 1.15), L * q.uniform(.85, 1.08), q.uniform(-1.6, 1.6) * r * 1.4
        for a in np.linspace(0, 6.0, 13): u = ww * math.sin(a) * (.35 + .65 * (1 - math.cos(a)) / 2); s.append((x + d[0] * u - d[1] * off, y + d[1] * u + d[0] * off, z - ll * (1 - math.cos(a)) / 2))
    for a in np.linspace(0, 6.28 * 4, 30): s.append((x + d[0] * w * .30 * math.cos(a) - d[1] * r * 3.2 * math.sin(a), y + d[1] * w * .30 * math.cos(a) + d[0] * r * 3.2 * math.sin(a), z - L * .24 - r * 1.9 * a / 6.28))
    s += [(x + d[0] * .08, y + d[1] * .08, z - L * .5), (x + d[0] * .14, y + d[1] * .14, z - L * 1.15)]; return rope(s, r, m)
def lash(a, b, R0, turns, r, m):
    a, b = Vector(a), Vector(b); dv = (b - a).normalized(); q = dv.to_track_quat("Z", "Y"); n = turns * 10; return rope([a.lerp(b, i / n) + q @ Vector((math.cos(6.28319 * i / 10) * (R0 + r), math.sin(6.28319 * i / 10) * (R0 + r), 0)) for i in range(n + 1)] + [b + Vector((.05, .06, -.12)), b + Vector((.09, .05, -.34))], r, m)
for i, (x, y, z, R0, t, r, k) in enumerate(((43.0, -4.6, 1.36, .62, 7, .030, 1), (46.4, 4.6, 1.36, .5, 6, .024, 2), (32.6, -2.9, 1.36, .45, 6, .020, 3), (38.6, -5.4, 1.36, .5, 5, .034, 0), (40.8, 3.9, 1.42, .42, 6, .016, 4), (29.7, 5.6, 1.36, .4, 6, .018, 1), (29.6, -4.9, 9.32, .5, 6, .022, 2), (27.9, .3, 9.32, .42, 5, .018, 4), (10.9, 3.6, 6.93, .42, 6, .024, 3), (5.2, -1.9, 6.62, .5, 6, .030, 0), (21.5, .9, 9.32, .30, 5, .014, 3), (18.6, -4.9, 9.32, .32, 5, .016, 1), (36.6, -2.2, 1.46, .55, 7, .026, 2), (35.2, 1.0, 1.36, .62, 8, .026, 1), (33.0, .2, 1.36, .42, 6, .016, 4), (39.0, 5.0, 1.36, .5, 6, .022, 0), (37.8, 4.8, 1.36, .45, 7, .016, 4), (27.3, -2.6, 2.36, .4, 5, .020, 3), (16.4, 3.4, 2.38, .3, 5, .014, 4))): heap(x, y, z, R0, t, r, RP[k], 200 + i)
for i, (x, y, z, L, w, t, r, k, d) in enumerate(((31.02, 4.6, 11.85, 1.5, .30, 6, .020, 1, (0, 1)), (31.02, 2.7, 11.85, 1.2, .26, 7, .014, 3, (0, 1)), (31.02, -.2, 11.85, 1.7, .32, 6, .024, 0, (0, 1)), (25.6, -6.32, 11.75, 1.4, .28, 7, .017, 4, (1, 0)), (27.6, 6.35, 11.75, 1.5, .28, 6, .020, 2, (1, 0)), (23.0, 6.3, 11.2, 1.1, .22, 7, .012, 3, (1, 0)), (28.86, 5.2, 7.9, 1.6, .30, 7, .020, 2, (0, 1)), (28.86, -.9, 8.1, 1.3, .24, 7, .014, 4, (0, 1)), (30.6, 6.15, 7.6, 1.5, .26, 6, .020, 1, (1, 0)), (17.9, -5.5, 8.2, 1.3, .24, 7, .015, 3, (0, 1)), (20.55, 5.55, 14.6, 1.2, .20, 7, .011, 1, (1, 0)), (20.5, -5.5, 14.3, 1.5, .22, 7, .013, 4, (1, 0)), (17.45, 1.15, 8.3, 1.2, .22, 6, .014, 2, (0, 1)), (32.6, 6.28, 4.15, 1.6, .30, 7, .022, 0, (1, 0)), (34.4, 6.28, 4.15, 1.3, .26, 7, .015, 4, (1, 0)), (40.6, 6.28, 4.1, 1.7, .32, 6, .026, 1, (1, 0)), (43.0, 6.25, 4.1, 1.2, .24, 7, .014, 3, (1, 0)), (34.0, -6.28, 4.15, 1.6, .30, 7, .022, 3, (1, 0)), (37.4, -6.28, 4.1, 1.4, .28, 6, .018, 2, (1, 0)), (39.3, -6.28, 4.1, 1.7, .30, 7, .024, 0, (1, 0)), (28.86, -5.6, 8.2, 1.7, .26, 7, .020, 0, (0, 1)))): hank(x, y, z, L, w, t, r, RP[k], 300 + i, d)
for i, (a, b, R0, t, r, k) in enumerate((((26.7, -6.3, 11.2), (26.7, -6.3, 11.6), .07, 9, .012, 3), ((24.2, 6.3, 10.6), (24.2, 6.3, 11.1), .07, 11, .011, 1), ((30.8, 6.2, 5.8), (30.8, 6.2, 6.4), .10, 10, .016, 0), ((30.8, -6.2, 6.6), (30.8, -6.2, 7.0), .10, 8, .014, 4), ((20.5, 5.65, 13.0), (20.5, 5.65, 13.4), .13, 8, .012, 3), ((29.2, -6.3, 11.85), (29.75, -6.3, 11.85), .07, 12, .012, 2), ((30.9, .8, 11.0), (30.9, .8, 11.4), .07, 9, .012, 4), ((7.2, 5.65, 7.6), (7.2, 5.65, 7.95), .06, 8, .012, 0), ((4.5, 4.55, 7.9), (4.5, 4.55, 8.2), .06, 8, .012, 1))): lash(a, b, R0, t, r, RP[k])
print("ROPE", len(RG.objects), "%.0fs" % (time.time() - T0), flush=True)

# ---------------- 6. nets: real mesh, knotted lines that fell under their own weight ----------------
def net(name, w, l, at, m, cols, seed, cell=.17, r=.0065, floats=0, frames=42, yaw=0, pins=None, vertical=None):
    o = drape(name, w, l, at, m, RG, cols, pins, frames, cell, yaw, vertical, seed, -.12, .01); me = o.data; nx, ny = int(w / cell) + 1, int(l / cell) + 1; co = [v.co.copy() for v in me.vertices]; assert len(co) == nx * ny, (len(co), nx, ny); jit = random.Random(seed)
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 0
    for L in [[j * nx + i for i in range(nx)] for j in range(ny)] + [[j * nx + i for j in range(ny)] for i in range(nx)]:
        sp = cu.splines.new("POLY"); sp.points.add(len(L) - 1)
        for p, i in zip(sp.points, L): p.co = (*co[i], 1)
    cu.materials.append(m); q = O.new("r_" + name, cu); RG.objects.link(q); O.remove(o); edge = [co[i] for i in range(nx)]; rope([ft(p) for p in edge], .022, RP[3])
    for i in range(floats): p = edge[int((i + .5) / floats * (nx - 1))]; h = O.new("s_float", KIT["float"][i % 2 if i % 3 else 0]); SM.objects.link(h); h.scale = (.8,) * 3; h.location = p; h.rotation_euler = (jit.uniform(-.5, .5), jit.uniform(-.5, .5), jit.uniform(0, 6))
    return q
NG_ = [c_("net_green", (.035, .11, .07), .8), c_("net_tan", (.33, .24, .13), .9), c_("net_blue", (.04, .10, .20), .8)]
q = [soft("sd", (40, -7, 1.2), (47.5, 2, 1.34), .02, WORN, RG)] + lump([(44.6, -4.6, 1.5, .8, .5, .75, 20), (45.3, -3.9, 1.5, .4, .7, .5, 0), (44.0, -3.8, 1.4, .35, .3, .5, 40)]) if False else None
def lump(L):
    r = []
    for x, y, z, a, b, c, yw in L: me = D.meshes.new("lump"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); bm.to_mesh(me); bm.free(); o = O.new("lump", me); o.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(math.radians(yw), 4, "Z") @ Matrix.Diagonal((a * F, b * F, c * F, 1)); r.append(o)
    return r
q = [soft("sd", (40, -7, 1.2), (47.5, 2, 1.35), .02, WORN, RG), soft("sd", (44.5, -2.5, 1.2), (47.1, 2.5, 1.44), .02, WORN, RG), *lump([(45.2, -4.9, 1.4, .9, .6, .85, 20), (45.9, -4.0, 1.4, .45, .7, .55, 0), (44.3, -4.0, 1.4, .4, .35, .55, 40)])]; net("net_deck", 5.4, 5.8, (45.1, -4.4, 2.9), NG_[0], q, 1, floats=9, yaw=25); net("net_deck2", 3.8, 4.4, (45.5, -4.7, 3.2), NG_[1], q, 2, cell=.14, r=.0055, floats=0, yaw=-30); [O.remove(o) for o in q]
q = [soft("sd", (27.0, 6.16, 11.80), (31.2, 6.40, 11.95), .06, WORN, RG), soft("sd", (22, -6.8, 8.9), (31.2, 6.8, 9.30), .02, WORN, RG)]; net("net_rail", 3.4, 4.6, (28.9, 6.25, 12.35), NG_[2], q, 3, floats=6, yaw=4); [O.remove(o) for o in q]
q = [soft("sd", (32, -7, 1.2), (40, -2, 1.35), .02, WORN, RG), *lump([(36.0, -5.2, 1.4, .8, .55, .8, 60), (35.2, -4.6, 1.4, .4, .5, .5, 0)])]; net("net_port", 4.6, 5.0, (35.8, -5.0, 2.8), NG_[2], q, 6, floats=8, yaw=60); [O.remove(o) for o in q]
q = [soft("sd", (28.60, -6, 1.3), (28.76, 6, 8.9), .01, WORN, RG)]; h = net("net_bulkhead", 3.6, 3.4, (29.0, 4.3, 8.55), NG_[1], q, 4, cell=.15, r=.0055, floats=0, vertical=(0, 1), pins=[(-1.75, .1), (-.5, .1), (.7, .1), (1.75, .1)], frames=55); [O.remove(o) for o in q]
gather = (h, RG.objects[-1])
for sg_, x_, sd_ in ((1, 37.0, 7), (-1, 41.5, 8)):          # nets drying over both gunwales
    q = [soft("sd", (30, min(sg_ * 6.35, sg_ * 7.95), 4.1), (47.5, max(sg_ * 6.35, sg_ * 7.95), 4.52), .08, WORN, RG)]; net("net_gunwale%d" % sd_, 3.4, 4.6, (x_, sg_ * 7.05, 4.95), NG_[sd_ % 2], q, sd_, cell=.15, r=.0055, floats=6, yaw=4 * sg_, frames=38); [O.remove(o) for o in q]
h, top_ = gather #                                    # gathered on one hook beside the window, in folds
for c in (h.data, top_.data):
    for sp in c.splines:
        for p in sp.points: x, y, z = ft(Vector(p.co[:3])); t = min(1, max(0, (8.5 - z) / 3.4)); k = .10 + .34 * t; w = P(28.86 + abs(x - 28.86) * .4 + .10 * math.sin((y - 4.3) * 7) * (.4 + t), 5.45 + (y - 4.3) * k, z); p.co = (*w, 1)
print("NETS", "%.0fs" % (time.time() - T0), flush=True)

# ---------------- 7. cameras for the small things, then save under 95 MB ----------------
CAM = D.collections["CAMERAS"]
def cam(name, ref_, loc, look, lens, day, night, res=(1920, 804)):
    r = O[ref_]; c = O.get("cam_" + name) or O.new("cam_" + name, r.data.copy()); (c.name in CAM.objects) or CAM.objects.link(c)
    for h, s in ((c, r), (c.data, r.data)):
        for k in s.keys():
            if not k.startswith("_") and k != "cycles": h[k] = s[k]
    c["exposure"] = day; c["night"] = night; c["res"] = res; c.location = P(*loc); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y"); c.data.lens = lens; c.data.dof.use_dof = False; c.data.clip_start = .03; return c
cam("dash", "cam_wheelhouse", (18.45, -3.1, 13.55), (16.8, -4.0, 12.55), 26, .62, 3.0); cam("dash_stbd", "cam_wheelhouse", (18.5, 1.6, 13.8), (16.9, 4.3, 12.7), 27, .62, 3.0); cam("deck", "cam_cockpit", (41.6, -.9, 5.0), (45.5, -4.7, 1.6), 24, 1.5, 3.0); cam("dinette", "cam_salon_reverse", (24.2, .6, 6.6), (27.0, 3.0, 4.8), 26, 1.1, 2.8)
for o in CAM.objects:
    if "res" in o: k = 1920 / o["res"][0]; o["res"] = (1920, int(o["res"][1] * k) // 2 * 2)
import hashlib
tmp = os.path.join(ROOT, "_local", "v15_slim"); os.makedirs(tmp, exist_ok=True); n0 = n1 = 0                     # heavy scanned meshes of small objects: two thirds of the points, same silhouette
hv = [me for me in D.meshes if len(me.vertices) > 8500 and me.users and not me.name.startswith(("v14_", "v15_", "k_", "fbwall"))]; keep = re.compile(r"sea|deck|hull|house|cockpit|wh_|v8_|v9_|v10_")
for me in hv:
    us = [o for o in O if o.data == me]
    if not us or any(keep.search(o.name) for o in us) or me.shape_keys: continue
    t = O.new("dec", me); S.collection.objects.link(t); d = t.modifiers.new("d", "DECIMATE"); d.ratio = .62; bpy.context.view_layer.update(); e = t.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = D.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); n0 += len(me.vertices); n1 += len(nm.vertices); O.remove(t); nm.name = me.name; me.user_remap(nm)
    if not me.users: D.meshes.remove(me)
print("DECIMATED", len(hv), n0, n1, "%.0fs" % (time.time() - T0))
S.camera = O["cam_dash"]; bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v15_work.blend"))
else: bpy.ops.file.pack_all(); os.makedirs(os.path.join(ROOT, "v15"), exist_ok=True); f = os.path.join(ROOT, "v15", "miss_alma_boat_v15.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v15 %.0fs" % (time.time() - T0))
