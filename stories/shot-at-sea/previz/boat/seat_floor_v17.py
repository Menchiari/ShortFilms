"""Miss Alma v17 (Leonard, 2026-12-27: "chair especially bottom not good yet. plus needs more details on floor near edges").
1. The seat's lower half rebuilt as a working pedestal: bolted plate with gussets and weld, chipped painted pipe, greased steel
column in a clamp, swivel, crossed arms, plywood under the cushion, brackets that really run under it, a foot ring worn by boots.
2. Where floors meet walls (wheelhouse, salon, front cabin, cockpit): grime, old sealant, sweepings, and what rolls into corners.
3. Cameras for both. Opens v16; replaced parts are hidden, not deleted.
Run: blender -b v16/miss_alma_boat_v16.blend -P seat_floor_v17.py -- <boat_dir> [nosave]"""
import bpy, sys, os, random
A = sys.argv[sys.argv.index("--") + 1:]; bpy.context.window.scene = bpy.data.scenes["Scene"]
_s = open(os.path.join(A[0], "boat_v14.py")).read(); exec(_s[:_s.index("# ---------------- 1. the five fixes")])
NTS = D.scenes["NIGHT"]; SM, RG = D.collections["SMALL_THINGS"], D.collections["ROPES_CABLES_NETS"]; rnd = random.Random(17); T0 = time.time()
def newcol(n): c = D.collections.new(n); S.collection.children.link(c); NTS.collection.children.link(c); return c
C, ED = newcol("HELM_SEAT_BASE"), newcol("FLOOR_EDGES")
c5 = open(os.path.join(ROOT, "chair_v16.py")).read(); d5 = open(os.path.join(ROOT, "details_v15.py")).read(); import mathutils; mn = mathutils.noise
exec(c5[c5.index("def cushion("):c5.index("rake = ")].replace("out = crown *", "out = (0 if c.z < 0 and FLAT else 1) * crown *").replace("* .030; w = abs", "* .030; wr *= CALM; w = abs")); exec(c5[c5.index("def curve("):c5.index("pipes = []")].replace("def tree(", "def bvh(")); exec(c5[c5.index("def box("):c5.index("def cyl(")]); exec(c5[c5.index("def bolt("):c5.index("for y in (-.56, .56):")])
exec(d5[d5.index("class Kit:"):d5.index("KIT = {}")]); KIT = {}
for me in D.meshes:
    if me.name.startswith("k_") and me.users: KIT.setdefault(re.sub(r"[\d.]+$", "", me.name[2:]), []).append(me)
S.view_layers[0].update(); DG = S.view_layers[0].depsgraph; exec(d5[d5.index("COUNT = {}"):d5.index("# wheelhouse\nscatter(")].replace("h[2].z < .93", "abs(h[2].z) < .93").replace("put(kind, h[1], h[2], r", "put(kind, h[1], h[2] if h[2].z > 0 else -h[2], r"))   # the cockpit deck faces down: its underside counts too
MB = O["seat_back"]                                       # the upholstered back stays as it is

# ---------------- 1. the pedestal ----------------
for o in list(D.collections["HELM_SEAT"].objects):
    if re.match(r"seat_(post|sleeve|collar|plate|lever|knob|footring|spoke|bracket|bracket_foot|pan|cushion|piping_cushion|bolt)(\.\d+)?$", o.name): hide(o)
def metal(name, c, chip=.60, rustc=(.17, .065, .025), low=0., base_metal=0., rough=.45):
    """paint over steel: it goes first on the edges, then in patches, and rust climbs from the floor"""
    m = mat(name, c, rough, base_metal); nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry")
    def noi(sc, det=8): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = .65; K.new(g.outputs["Position"], n.inputs["Vector"]); return n.outputs["Fac"]
    def ma(op, a, b_, cl=False):
        q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = cl
        for i, v in enumerate((a, b_)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: K.new(v, q.inputs[i])
        return q.outputs[0]
    bv = N.new("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = .007; dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; K.new(bv.outputs[0], dt.inputs[0]); K.new(g.outputs["Normal"], dt.inputs[1]); edge = ma("MULTIPLY", ma("SUBTRACT", 1., dt.outputs["Value"]), 1.6, True)
    sp = N.new("ShaderNodeSeparateXYZ"); K.new(g.outputs["Position"], sp.inputs[0]); lo = ma("MULTIPLY", ma("SUBTRACT", 9.75 * F, sp.outputs["Z"]), low / (.5 * F), True); n1, n2 = noi(26), noi(140, 5); v = ma("ADD", ma("ADD", ma("MULTIPLY", n1, .72), ma("MULTIPLY", n2, .28)), ma("ADD", ma("MULTIPLY", edge, .35), ma("MULTIPLY", lo, .16)))
    ch = ma("MULTIPLY", ma("SUBTRACT", v, chip), 45., True); hl = ma("MULTIPLY", ma("SUBTRACT", v, chip - .035), 30., True)
    def mx(f, a, b_):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(f, q.inputs[0])
        for i, v_ in ((6, a), (7, b_)):
            if isinstance(v_, tuple): q.inputs[i].default_value = (*v_, 1)
            else: K.new(v_, q.inputs[i])
        return q.outputs[2]
    gr = ma("MULTIPLY", ma("SUBTRACT", noi(9), .45), 2.4, True); base = mx(gr, c, tuple(q * .52 for q in c)); base = mx(hl, base, tuple(q * .6 + r_ * .5 for q, r_ in zip(c, rustc))); ru = mx(n2, rustc, tuple(q * .28 for q in rustc)); K.new(mx(ch, base, ru), b.inputs["Base Color"]); K.new(ma("ADD", ma("MULTIPLY", ch, .4), ma("ADD", rough - .1, ma("MULTIPLY", n2, .25))), b.inputs["Roughness"])
    if base_metal: K.new(ma("SUBTRACT", base_metal, ch, True), b.inputs["Metallic"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .0012; K.new(ma("ADD", ma("MULTIPLY", ch, -1.), ma("MULTIPLY", n2, .9)), bp.inputs["Height"]); K.new(bp.outputs[0], b.inputs["Normal"]); return m
GREY = metal("ped_paint", (.17, .19, .175), .585, low=1.); BARE = metal("ped_steel", (.36, .35, .33), .66, (.13, .06, .03), 0., 1., .32); RUSTY = metal("ped_rust", (.15, .075, .04), .50, (.20, .08, .03), 0., 0., .75); GREASE = mat("grease", (.018, .013, .008), .22); BLK = metal("ped_black", (.018, .018, .018), .70, (.25, .24, .22), 0, 0, .5); PLY = worn("plywood", (.30, .20, .10), (.09, .06, .035), 14, (.7, .95), .42, .70, .5, None, 220)
X0, FZ = 18.80, 9.232; rm = lambda t, *a, **k: Matrix.Translation(P(*t)) @ Matrix.Scale(F, 4)
def turned(name, prof, m, x=X0, y=0, n=72):
    o = lathe(name, prof, (x, y, 0), (0, 0, 1), m, C, n); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def ring(name, r0, z, r, m, lump=0., n=90, sd=0): return curve(name, [P(X0 + (r0 + lump * mn.noise(Vector((a * 7, sd, 1)))) * math.cos(a), (r0 + lump * mn.noise(Vector((a * 7, sd, 1)))) * math.sin(a), z + lump * mn.noise(Vector((a * 9, sd, 5)))) for a in np.linspace(0, 6.28319, n + 1)[:-1]], r, m, True, 4)
def rod(name, pts, r, m): o = curve(name, [P(*q) for q in pts], r, m, False, 5); o.data.use_fill_caps = True; return o
def strip(name, path, w, t, m, wy):
    """flat bar bent along a path in the x z plane, corners rounded"""
    q = []
    for i, p in enumerate(path):
        if 0 < i < len(path) - 1:
            a, b = Vector(path[i - 1]), Vector(path[i + 1]); p = Vector(p); u, v = (a - p).normalized() * .10, (b - p).normalized() * .10; q += [(p + u) * (1 - s) ** 2 + p * 2 * s * (1 - s) + (p + v) * s * s for s in np.linspace(0, 1, 9)]
        else: q.append(Vector(p))
    bm = bmesh.new(); R_ = []
    for i, p in enumerate(q):
        d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x)); R_.append([bm.verts.new(P(p.x + n.x * a, wy + b, p.y + n.y * a)) for a, b in ((-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2))])
    for a, b in zip(R_, R_[1:]): [bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for i in range(4)]
    bm.faces.new(R_[0]); bm.faces.new(R_[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = O.new("seat_" + name, me); C.objects.link(o); b = o.modifiers.new("b", "BEVEL"); b.width = .0016; b.segments = 2; b.limit_method = "ANGLE"; return o
RUST = RUSTY; bolt_ = bolt
turned("ped_plate", [(FZ - .01, .001), (FZ - .01, .53), (FZ + .030, .53), (FZ + .042, .518), (FZ + .045, .50), (FZ + .045, .001)], GREY); ring("weld_floor", .150, FZ + .055, .020, RUSTY, .012, 110, 1)
for i in range(4):                                        # gussets, welded
    a = math.radians(45 + 90 * i); u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); bm = bmesh.new(); L = [[bm.verts.new(P(X0, 0, FZ + .045) + (u * r_ + Vector((0, 0, h_)) + v * s_) * F) for r_, h_ in ((.13, 0), (.43, 0), (.43, .035), (.175, .40), (.13, .40))] for s_ in (-.016, .016)]; bm.faces.new(L[0]); bm.faces.new(L[1][::-1]); [bm.faces.new((L[0][j], L[0][(j + 1) % 5], L[1][(j + 1) % 5], L[1][j])) for j in range(5)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new("gus"); bm.to_mesh(me); bm.free(); me.materials.append(GREY); o = O.new("seat_gusset", me); C.objects.link(o); b = o.modifiers.new("b", "BEVEL"); b.width = .0018; b.segments = 2
    for s_ in (-1, 1): rod("weld", [Vector((X0, 0, FZ + .052)) + u * r_ + v * s_ * .021 + Vector((0, 0, .004 * mn.noise(Vector((r_ * 60, i, s_)))) ) for r_ in np.linspace(.16, .42, 16)], .010, RUSTY)
for i in range(8):                                        # eight holes, six bolts and one bigger coach screw: one was never put back
    a = math.radians(22.5 + 45 * i); x, y = X0 + .44 * math.cos(a), .44 * math.sin(a)
    if i == 6: turned("hole", [(FZ + .0455, .001), (FZ + .0462, .030)], BK, x, y, 20); continue
    turned("washer", [(FZ + .044, .001), (FZ + .044, .058), (FZ + .053, .056), (FZ + .054, .001)], RUSTY if i % 3 else BARE, x, y, 28); bolt_(Matrix.Translation(P(x, y, FZ + .068)) @ Matrix.Rotation(rnd.random() * 6, 4, "Z") @ Matrix.Scale(F * (1.25 if i == 3 else .95), 4), .032)
turned("ped_pipe", [(FZ + .04, .001), (FZ + .04, .140), (10.255, .140), (10.268, .134), (10.268, .10)], GREY); turned("ped_column", [(10.1, .098), (10.80, .098)], BARE); turned("grease_lip", [(10.262, .098), (10.282, .122), (10.296, .112), (10.33, .099)], GREASE); ring("grease", .100, 10.36, .007, GREASE, .012, 60, 3); ring("grease", .100, 10.52, .004, GREASE, .02, 60, 8)
turned("clamp", [(10.11, .139), (10.11, .172), (10.118, .180), (10.238, .180), (10.246, .172), (10.246, .139)], GREY)
for s_ in (-1, 1): box("clamp_ear", rm((X0 + s_ * .036, .225, 10.178)), (.030, .13, .118), GREY, .008)
box("clamp_gap", rm((X0, .175, 10.178)), (.030, .03, .139), BK, .002); rod("clamp_bolt", [(X0 - .10, .245, 10.178), (X0 - .02, .245, 10.178), (X0 + .06, .245, 10.178), (X0 + .13, .245, 10.178)], .020, BARE); rod("clamp_bar", [(X0 + .118, .20, 10.10), (X0 + .118, .25, 10.18), (X0 + .118, .33, 10.31), (X0 + .118, .40, 10.42)], .016, BARE); me = lathe("clamp_ball", [(-.045, .001), (-.040, .02), (-.02, .040), (0, .045), (.02, .040), (.040, .02), (.045, .001)], (X0 + .118, .41, 10.435), (0, 0, 1), BLK, C, 28)
turned("swivel", [(10.70, .098), (10.70, .19), (10.71, .20), (10.765, .20), (10.775, .185), (10.775, .001)], GREY); turned("swivel_race", [(10.772, .19), (10.790, .19)], GREASE); turned("swivel_top", [(10.788, .001), (10.788, .225), (10.796, .232), (10.825, .232), (10.832, .001)], BARE)
for a in (45, 135): box("arm", Matrix.Translation(P(18.88, 0, 10.850)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(F, 4), (1.95, .15, .036), GREY, .006); box("arm_rib", Matrix.Translation(P(18.88, 0, 10.815)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Scale(F, 4), (1.70, .024, .060), GREY, .005)
for s_ in (-1, 1): box("rail", rm((18.88, s_ * .60, 10.893)), (1.44, .085, .052), BARE, .008); [bolt_(Matrix.Translation(P(18.88 + x, s_ * .60, 10.858)) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Scale(F, 4), .022) for x in (-.55, .55)]
rod("swivel_lever", [(X0 + .10, .15, 10.80), (X0 + .16, .45, 10.79), (X0 + .20, .70, 10.76), (X0 + .22, .86, 10.70)], .017, BARE); lathe("lever_grip", [(-.10, .001), (-.095, .026), (0, .034), (.09, .028), (.10, .001)], (X0 + .235, .93, 10.665), (.1, .85, -.45), BLK, C, 24)
box("ply", rm((18.88, 0, 10.950)), (1.55, 1.63, .062), PLY, .008); FLAT, CALM, UV0, UV1 = True, .45, 1.1, 0
Q = frame((18.88, 0, 11.185), Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))); HS = (.84, .80, .205); cu = cushion("cushion_b", HS, .07, .07, D.materials["v16_vinyl_seat"], (.35, -.35), 8., Q); t_ = bvh(cu, Q)
for sg in (1, -1): q = [(lambda h: Q @ (h[0] + Vector((0, 0, sg * .004))) if h[0] else Q @ Vector((x, y, sg * (HS[2] - .03))))(t_.ray_cast(Vector((x, y, sg)), Vector((0, 0, -sg)))) for x, y in loop(HS[0] - .03, HS[1] - .03, .07)]; curve("piping_b", q, .0125, D.materials["v16_piping"], True)
stp = Kit().wire([(-.022, 0, 0), (-.022, 0, .007), (.022, 0, .007), (.022, 0, 0)], .0022, BARE, 4).done("staple")
for i in range(46):                                       # staples along the plywood edge, most of them
    if rnd.random() < .12: continue
    y = -.78 + 1.56 * i / 45; o = O.new("seat_staple", stp); C.objects.link(o); o.matrix_world = Matrix.Translation(P(18.88 + .776, y, 10.955 + rnd.uniform(-.008, .008))) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(90 + rnd.uniform(-14, 14)), 4, "Z")
rk = math.radians(9); up = Vector((-math.sin(rk), math.cos(rk)))                         # one bent bar each side: up the back, round the corner, under the plywood
sg_ = 1 if (O["seat_back"].matrix_world.inverted() and True) else 1
bb = [ft(O["seat_back"].matrix_world @ v.co) for v in O["seat_back"].data.vertices]; hi_, lo_ = max(q[2] for q in bb), min(q[2] for q in bb)
def back_x(y, z): h = hit(["seat_back"], (21.5, y, z), (-1, 0, 0)); return ft(h[0])[0] if h else None
for y in (-.56, .56):
    z1, z2 = lo_ + .10, lo_ + .72; xa, xb = max(back_x(y, z) for z in (z1, z1 + .1)), max(back_x(y, z) for z in (z2, z2 - .1)); xc = max(xa + .02, 19.73)
    strip("bar", [(xb + .018, z2 + .02), (xa + .022, z1), (xc + .01, 10.99), (xc - .06, 10.900), (18.35, 10.900)], .125, .024, GREY, y)
    for z in (z2 - .08, z2 - .30): xx = max(back_x(y, z), xa + (xb - xa) * (z - z1) / (z2 - z1)); bolt_(Matrix.Translation(P(xx + .046, y, z)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(rnd.random() * 6, 4, "Z") @ Matrix.Scale(F, 4), .026)
RR, RZ = .50, 9.86; ring("foot_ring", RR, RZ, .034, metal("ring", (.40, .39, .37), .60, (.12, .05, .025), 0, 1., .28), 0, 120); turned("foot_hub", [(RZ - .07, .139), (RZ - .07, .168), (RZ + .07, .168), (RZ + .07, .139)], GREY); ring("weld_hub", .150, RZ + .073, .012, RUSTY, .010, 80, 6)
for a in (60, 180, 300): u = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); rod("foot_spoke", [Vector((X0, 0, RZ)) + u * r_ for r_ in (.15, .27, .38, .49)], .021, GREY); [rod("weld", [Vector((X0, 0, RZ)) + u * r0 + Vector((-u.y * .03 * math.cos(b), u.x * .03 * math.cos(b), .03 * math.sin(b))) for b in np.linspace(0, 6.28, 9)], .008, RUSTY) for r0 in (.17, .468)]
def onring(a, b, rr): u = Vector((math.cos(a), math.sin(a), 0)); return Vector((X0, 0, RZ)) + u * (RR + rr * math.cos(b)) + Vector((0, 0, rr * math.sin(b)))
rod("ring_cord", [onring(.25 + 1.15 * i / 420, 6.28319 * i / 12, .034 + .0085) for i in range(421)] + [onring(1.42, 1, .06), onring(1.46, 4.2, .10), onring(1.50, 4.6, .22)], .0095, D.materials["v14_rope_white"]); rod("ring_tape", [onring(2.5 + 1.3 * i / 160, 6.28319 * i / 9, .0365) for i in range(161)], .008, D.materials["v14_gaffer"])
cols = [soft("sd", (X0 - .6, -.6, FZ - .1), (X0 + .6, .6, FZ + .02), .02, WORN, C)]; bm = bmesh.new(); n = 60          # a rag thrown over the ring
for i in range(n):
    for j in range(10): bm.verts.new(P(*onring(-1.9 + 1.7 * i / (n - 1), 6.28319 * j / 10, .042)))
bm.verts.ensure_lookup_table(); [bm.faces.new((bm.verts[i * 10 + j], bm.verts[i * 10 + (j + 1) % 10], bm.verts[i * 10 + 10 + (j + 1) % 10], bm.verts[i * 10 + 10 + j])) for i in range(n - 1) for j in range(10)]; me = D.meshes.new("tor"); bm.to_mesh(me); bm.free(); to = O.new("tor", me); C.objects.link(to); cols.append(to)
RAG = worn("rag", (.30, .27, .22), (.07, .055, .04), 9, (.85, 1), .42, .62, .4, (16., (.24, .06, .05), "X"), 500, True); q = onring(-1.05, 1.57, .10); drape("rag_ring", .55, .95, (q.x + .02, q.y - .03, q.z + .02), RAG, C, cols, None, 40, .04, 62, seed=4); [O.remove(o) for o in cols]
print("SEAT %.0fs" % (time.time() - T0), flush=True)

# ---------------- 2. where the floor ends ----------------
def grime(name, c, dens, rust=0.):
    m = mat(name, c, .92); nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(uv.outputs[0], sp.inputs[0]); g = N.new("ShaderNodeNewGeometry"); L = []
    for sc in (5, 23, 120): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 6; K.new(g.outputs["Position"], n.inputs["Vector"]); L.append(n.outputs["Fac"])
    e = N.new("ShaderNodeMath"); e.operation = "MULTIPLY_ADD"; K.new(L[0], e.inputs[0]); e.inputs[1].default_value = .9; e2 = N.new("ShaderNodeMath"); e2.operation = "MULTIPLY_ADD"; K.new(L[1], e2.inputs[0]); e2.inputs[1].default_value = .6; e2.inputs[2].default_value = -.75; K.new(e2.outputs[0], e.inputs[2]); q = N.new("ShaderNodeMath"); q.operation = "SUBTRACT"; K.new(e.outputs[0], q.inputs[0]); K.new(sp.outputs["Y"], q.inputs[1]); r = N.new("ShaderNodeMapRange"); K.new(q.outputs[0], r.inputs["Value"]); r.inputs["From Min"].default_value = -.62; r.inputs["From Max"].default_value = .12; r.interpolation_type = "SMOOTHSTEP"
    f = N.new("ShaderNodeMapRange"); K.new(L[2], f.inputs["Value"]); f.inputs["From Min"].default_value = .3; f.inputs["From Max"].default_value = .62; f.inputs["To Min"].default_value = .55; a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; K.new(r.outputs[0], a.inputs[0]); K.new(f.outputs[0], a.inputs[1]); a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; K.new(a.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = dens; K.new(a2.outputs[0], b.inputs["Alpha"])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*c, 1); x.inputs[7].default_value = (*[v * 2.3 for v in c], 1); K.new(L[1], x.inputs[0]); K.new(x.outputs[2], b.inputs["Base Color"]); return m
GF, GW, GR = grime("grime_floor", (.030, .022, .014), .90), grime("grime_wall", (.040, .028, .018), .75), grime("grime_rust", (.13, .045, .015), .85)
SEAL = worn("sealant", (.42, .39, .31), (.10, .08, .06), 16, (.5, .9), .42, .62, .4)
def ribbon(name, rows, m, rev=False):
    """rows: pairs of world points, near the wall and away from it"""
    n = 6; v, f, uv = [], [], []
    for i, (a, b) in enumerate(rows):
        for j in range(n + 1): t = j / n; p = a.lerp(b, t); v.append(p); uv.append((i * .1, t))
    for i in range(len(rows) - 1):
        for j in range(n): q = (i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j); f.append(q[::-1] if rev else q)
    me = D.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); l_ = me.uv_layers.new(name="UVMap"); [setattr(l_.data[l.index], "uv", uv[l.vertex_index]) for l in me.loops]; me.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]; o = O.new("e_" + name, me); ED.objects.link(o); o.visible_shadow = False; return o
def runs(walls, floor, pts, d, reach):
    """follows a wall: rays from inside the room; where the wall steps, a new run starts. Gives (edge point on the floor, inward direction)"""
    R_, cur = [], []; d = Vector(d)
    for p in pts:
        h = hit(walls, p, d); w = ft(h[0]) if h and h[2] < reach * F else None; g = w and hit([floor], (w[0] - d.x * .06, w[1] - d.y * .06, w[2] + .3), (0, 0, -1)); e = (w[0], w[1], ft(g[0])[2]) if g else None
        if e is None or (cur and (Vector(e) - Vector(cur[-1])).length > .55):
            if len(cur) > 3: R_.append(cur)
            cur = []
        if e: cur.append(e)
    if len(cur) > 3: R_.append(cur)
    return [([Vector(q) for q in r], -d) for r in R_]
GRIT = []                                                 # sweepings: one drift of sand, rust, paint flakes and hair, eight times over
SAND, DARK, RFL, PFL = c_("sand", (.36, .27, .16), .95) if "c_" in globals() else mat("sand", (.36, .27, .16), .95), mat("crumb", (.05, .035, .022), .95), mat("rustflake", (.20, .07, .025), .9), mat("paintflake", (.56, .53, .44), .7)
for k in range(8):
    r = random.Random(100 + k); v, f, mi = [], [], []
    for i in range(330):
        x, y = r.gauss(0, .16), min(.55, abs(r.gauss(0, .10)) * (1 + r.random() * 1.2)); kind = r.random(); s = r.uniform(.0025, .0075) * (1.9 if r.random() < .06 else 1); b = len(v)
        if kind < .80: a0 = r.random() * 6; v += [(x + s * math.cos(a0 + q_ * 2.09) * r.uniform(.6, 1.2), y + s * math.sin(a0 + q_ * 2.09) * r.uniform(.6, 1.2), .001) for q_ in range(3)] + [(x, y, s * r.uniform(.7, 1.5))]; f += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]; mi += [0 if kind < .42 else 1] * 3
        else: s *= 2.6; a0 = r.random() * 6; h = r.uniform(.001, .008); v += [(x + s * r.uniform(.4, 1.1) * math.cos(a0 + q_ * 1.2566), y + s * r.uniform(.4, 1.1) * math.sin(a0 + q_ * 1.2566), .0015 + h * (q_ % 2)) for q_ in range(5)]; f.append((b, b + 1, b + 2, b + 3, b + 4)); mi.append(2 if kind < .90 else 3)
    me = D.meshes.new("k_grit%d" % k); me.from_pydata([tuple(c * F for c in p) for p in v], [], f); [me.materials.append(m) for m in (SAND, DARK, RFL, PFL)]; me.polygons.foreach_set("material_index", mi); GRIT.append(me)
def tangle(sd, n, L, r_, m, name):
    k = Kit(); r = random.Random(sd)
    for i in range(n):
        p, a, pts = Vector((r.gauss(0, .03), r.gauss(0, .03), .006)), r.random() * 6, []; w = r.uniform(-.5, .5)
        for j in range(L): pts.append(p.copy()); a += w + r.uniform(-.5, .5); p = p + Vector((math.cos(a), math.sin(a), 0)) * .022; p.z = .004 + abs(mn.noise(p * 14 + Vector((i, 0, 0)))) * .05
        k.wire(pts, r_ * r.uniform(.6, 1.2), m, 4)
    return k.done(name)
MONO, WEEDM = mat("monofilament", (.50, .55, .48), .15), mat("dry_weed", (.075, .065, .03), .8); OLD = {}
for i in range(3): tangle(40 + i, 9 + 3 * i, 12, .004, WEEDM, "dryweed%d" % i); tangle(50 + i, 5, 26, .0014, MONO, "linetangle%d" % i); tangle(60 + i, 7, 8, .0012, DARK, "hairball%d" % i)
for o in SM.objects:                                      # last version's star-shaped weed and toy-like cans
    if o.data.name.startswith("k_weed"): o.data = KIT["dryweed"][int(o.data.name[6]) % 3]
ALU = metal("can_alu", (.55, .55, .54), .74, (.20, .12, .07), 0, 1., .28)
def tin(name, body, dent, flat, sd):
    k = Kit(); n, h = 40, .40; prof = [(0, .070), (.006, .078), (.022, .104), (.045, .1085), (.335, .1085), (.350, .106), (.378, .088), (.386, .092), (.394, .092), (.394, .086), (.384, .082), (.384, .001)]; full = [prof[0]] + [prof[1], prof[2], prof[3]] + [(.045 + .29 * j / 14, .1085) for j in range(1, 14)] + prof[4:]; b = 0; al, bo = k._m(ALU), k._m(body)
    for z, r_ in full:
        for i in range(n):
            a = 6.28319 * i / n; x, y = r_ * math.cos(a), r_ * math.sin(a); q = dent * math.exp(-((z - .20) / .07) ** 2) * max(0, math.cos(a - 1)) ** 3; q += dent * .35 * mn.noise(Vector((x * 22, y * 22, z * 18 + sd))) * math.exp(-((z - .2) / .12) ** 2); k.v.append(Vector((x * (1 - q), y * (1 - q), z - .10 * dent * math.exp(-((z - .30) / .1) ** 2) * math.cos(a - 1))))
    for j in range(len(full) - 1):
        for i in range(n): k.f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); k.m.append(bo if 3 <= j < 17 else al)
    if flat: k.v = [Vector((p.z - .2, p.y, p.x + .104)) for p in k.v]; k.f = [q[::-1] for q in k.f]
    return k.done(name)
CANS = [tin("tinred0", metal("can_red", (.30, .022, .016), .66, (.42, .41, .39), 0, .3, .35), .25, False, 1), tin("tinalu0", metal("can_white", (.50, .47, .38), .65, (.35, .34, .32), 0, .2, .4), .10, False, 2), tin("tinblue0", metal("can_blue", (.03, .07, .20), .66, (.42, .41, .39), 0, .3, .35), .75, True, 3)]
for o in SM.objects:
    if re.match(r"k_can\d", o.data.name): o.data = CANS[int(o.data.name[5])]
FO, FW_, FR = worn("float_orange", (.34, .085, .025), (.25, .17, .10), 24, (.55, .9), .44, .62), worn("float_white", (.40, .37, .28), (.14, .12, .07), 24, (.55, .9), .42, .64), worn("float_band", (.20, .035, .025), (.25, .17, .12), 30, (.6, .9), .46, .64)
for me in KIT["float"]:                                   # net floats that have been at sea
    for i, m in enumerate(me.materials): me.materials[i] = FR if m.name.startswith("v14_pen_red") else FW_ if "white" in m.name else FO
KIT["can"] = CANS; LAB = worn("label_old", (.27, .20, .11), (.09, .06, .035), 20, (.7, .95), .45, .68); GL1, GL2 = mat("bottle_brown", (.16, .055, .012), .06), mat("bottle_green", (.03, .13, .05), .06)
for i, g_ in enumerate((GL1, GL2)): g_.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .75; Kit().turn([(0, .001), (0, .092), (.01, .10), (.44, .10), (.52, .075), (.58, .046), (.72, .040), (.725, .046), (.745, .046), (.75, .036), (.70, .030)], g_, (0, 0, .101) if i else (0, 0, 0), (1, 0, 0) if i else (0, 0, 1), 26).turn([(.12, .1012), (.34, .1012)], PAPER_ if "PAPER_" in globals() else LAB, (0, 0, .101) if i else (0, 0, 0), (1, 0, 0) if i else (0, 0, 1), 26).done("bottle%d" % i)
Kit().rod((0, 0, .03), (2.4, 0, .03), .030, WD).turn([(2.36, .05), (2.62, .075), (2.95, .13), (2.98, .12), (2.98, .001)], mat("bristle", (.33, .23, .10), .95), (0, 0, .03), (1, 0, 0), 20).done("broom")
PAPM = D.materials["v14_papers"]; CH_ = next(D.materials[n] for n in ("wh_chart_a", "wh_chart_b", "wh_chart_c") if n in D.materials); Kit().turn([(0, .040), (0, .052), (1.9, .056), (1.9, .044), (1.86, .043)], worn("chart_paper", (.56, .50, .36), (.30, .22, .12), 8, (.7, .95), .45, .72), n=22).turn([(.9, .058), (.93, .058)], mat("rubber_band", (.30, .10, .06), .7), n=22).done("chartroll")
Kit().slab(.10, .24, .055, mat("sponge", (.42, .30, .06), .95)).done("sponge"); Kit().turn([(0, .001), (0, .055), (.05, .06), (.12, .055), (.13, .02)], BLK, (0, 0, .06), (1, 0, 0), 18).rod((.0, .02, .07), (-.07, .02, .07), .008, BARE).rod((0, -.02, .07), (-.07, -.02, .07), .008, BARE).done("plug")
SIZE.update(bottle=.2, plug=.1, sponge=.15)
def near(run, things, seed, far=.42):
    """what rolls, blows or gets kicked against the wall: close to it, seldom away from it"""
    r = random.Random(seed); pts, nr = run; done = []; L = (pts[-1] - pts[0]).length
    for w in things.split():
        kind, n = re.match(r"([a-z]+)([\d.]+)", w).groups(); n = float(n) * L / 4; n = int(n) + (r.random() < n % 1); big = SIZE.get(kind, .06)
        for _ in range(n):
            for _ in range(12):
                i = r.randrange(len(pts) - 1); q = pts[i].lerp(pts[i + 1], r.random()) + nr * (big * .55 + .02 + far * r.random() ** 2.4); h = cast((q.x, q.y, q.z + .45), (0, 0, -1))
                if not h or abs(h[2].z) < .93 or abs(ft(h[1])[2] - q.z) > .06 or any((q - d).length < (big + b) * .6 for d, b in done): continue
                if big > .15 and any((lambda t: not t or abs(t[1].z - h[1].z) > .06 * F)(cast((q.x + a, q.y + b, q.z + .45), (0, 0, -1))) for a, b in ((big * .5, 0), (-big * .5, 0), (0, big * .5), (0, -big * .5))): continue
                put(kind, h[1], Vector((0, 0, 1)), r.uniform(0, 360), 1, 0); done.append((q, big)); break
def dress(name, R_, floor, grit=1., wall=.42, wide=.62, bead=True, seed=0):
    for a, (pts, nr) in enumerate(R_):
        z = lambda p: (lambda g: g[0] if g else P(*p))(hit([floor], (p.x, p.y, p.z + .3), (0, 0, -1))); up_ = Vector((0, 0, .0022)); tan = (pts[-1] - pts[0]).normalized(); rev = nr.cross(tan).z < 0
        ribbon("floor_" + name, [(z(p - nr * -.02) + up_, z(p + nr * wide) + up_) for p in pts], GF, not rev)
        W_ = [(P(*(p + nr * .012 + Vector((0, 0, -.01)))), P(*(p + nr * .012 + Vector((0, 0, wall))))) for p in pts]; ribbon("wall_" + name, W_, GW, rev)
        if bead:                                          # sealant: smeared by thumb, gone in places
            seg = []
            for i, p in enumerate(pts + [None]):
                if p is None or mn.noise(Vector((i * .23, a, seed + 3.3))) < -.22:
                    if len(seg) > 5: rod_ = curve("bead", seg, .017, SEAL, False, 2); C.objects.unlink(rod_); ED.objects.link(rod_); rod_.name = "e_sealant"; [setattr(q, "radius", max(.35, 1 + 1.3 * mn.noise(Vector((j * .7, seed, a))))) for j, q in enumerate(rod_.data.splines[0].points)]
                    seg = []
                else: seg.append(P(p.x + nr.x * .012, p.y + nr.y * .012, p.z + .014 + .006 * mn.noise(Vector((i * .8, a, 1)))))
        L = (pts[-1] - pts[0]).length; r = random.Random(seed + a)
        for i in range(int(L / .20 * grit)): p = pts[0].lerp(pts[-1], r.random()); j = min(range(len(pts)), key=lambda j: (pts[j] - p).length); p = pts[j] + tan * r.uniform(-.05, .05) + nr * .02; g = z(p + nr * .1); o = O.new("e_grit", r.choice(GRIT)); ED.objects.link(o); ny = nr; nx = Vector((ny.y, -ny.x, 0)) * (1); o.matrix_world = Matrix.Translation(Vector((P(p.x, p.y, 0).x, P(p.x, p.y, 0).y, g.z + .0006))) @ Matrix((nx, ny, Vector((0, 0, 1)))).transposed().to_4x4() @ Matrix.Scale(r.uniform(.7, 1.35), 4)
ln = lambda a, b, n=None: [Vector(a).lerp(Vector(b), i / ((n or max(6, int((Vector(b) - Vector(a)).length / .12))) - 1)) for i in range(n or max(6, int((Vector(b) - Vector(a)).length / .12)))]
WHW = ["wh_dash_front", "wh_house_in", "wh_side_body", "fbwall"]; WH = runs(["wh_dash_front"], "roof", ln((18.2, -5.4, 9.4), (18.2, 4.3, 9.4)), (-1, 0, 0), 1.2) + runs(["wh_house_in", "fbwall"], "roof", ln((17.62, -4, 9.4), (27.6, -4, 9.4)), (0, -1, 0), 2.6) + runs(["wh_side_body", "wh_house_in", "fbwall"], "roof", ln((17.62, 3, 9.4), (27.6, 3, 9.4)), (0, 1, 0), 3.4)
SA = runs(["v9_base_P"], "i_salonfloor", ln((17.9, -4.5, 2.5), (28.2, -4.5, 2.5)), (0, -1, 0), 2) + runs(["v9_base_S"], "i_salonfloor", ln((17.9, 4.8, 2.5), (28.2, 4.8, 2.5)), (0, 1, 0), 2) + runs(["i_bulkhead"], "i_salonfloor", ln((18.2, -5.6, 2.5), (18.2, 5.6, 2.5)), (-1, 0, 0), 1) + runs(["v9_base_A"], "i_salonfloor", ln((27.6, -5.6, 2.5), (27.6, 5.6, 2.5)), (1, 0, 0), 1.2)
FW = runs(["i_bulkhead"], "i_salonfloor", ln((17.1, -4.0, 2.5), (17.1, 5.6, 2.5)), (1, 0, 0), 1)
CK = runs(["lining"], "cockpit", ln((28.9, 5, 1.6), (47.2, 5, 1.6)), (0, 1, 0), 3.2) + runs(["lining.001"], "cockpit", ln((28.9, -5, 1.6), (47.2, -5, 1.6)), (0, -1, 0), 3.2) + runs(["liningT"], "cockpit", ln((46.6, -6.4, 1.6), (46.6, 6.4, 1.6)), (1, 0, 0), 1.6) + runs(["house_riser"], "cockpit", ln((29.2, -5.8, 1.6), (29.2, 5.8, 1.6)), (-1, 0, 0), 1.2)
print("RUNS", {k: [(tuple(round(c, 1) for c in r[0][0]), tuple(round(c, 1) for c in r[0][-1])) for r in v] for k, v in dict(WH=WH, SA=SA, FW=FW, CK=CK).items()})
# bigger things first, so the small ones lie around them
def lean(kind, base, d, deg, spin=0): o = O.new("s_" + kind, KIT[kind][0]); SM.objects.link(o); q = Vector((d[0] * math.sin(math.radians(deg)), d[1] * math.sin(math.radians(deg)), math.cos(math.radians(deg)))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q.to_track_quat("Z", "Y"); o.location = P(*base); o.scale = (1, 1, .62 + .38 * rnd.random()); return o
for i, (x, y, dx, dy, dg_) in enumerate(((18.02, -5.28, -.3, -1, 7), (18.16, -5.22, .2, -1, 9), (17.90, -5.15, -1, -.4, 8), (18.26, -5.34, .4, -1, 6), (18.05, -5.10, -.5, -1, 12))): lean("chartroll", (x, y, 9.24), (dx, dy), dg_)
b = O.new("s_broom", KIT["broom"][0]); SM.objects.link(b); b.rotation_mode = "QUATERNION"; b.rotation_quaternion = Vector((-.10, -.17, -1)).to_track_quat("X", "Y"); b.location = P(20.36, -5.62, 12.18)
E_ = dict(coll=ED)
for n, x, y, z, yaw, k in (("prop_life_bleach_bottle", 18.65, -5.42, 9.235, 30, .9), ("prop_life_lubricant_spray_ck32", 18.95, -5.50, 9.235, 10, 1), ("prop_life_oil_tin_sd7", 19.22, -5.40, 9.235, 70, .9), ("prop_life_can_rusted", 17.86, 1.25, 9.235, 20, .8), ("prop_life_lubricant_spray_ck12", 17.80, 1.75, 9.235, 95, 1), ("prop_life_garden_gloves_01_deck", 17.95, 3.55, 9.235, 60, 1), ("prop_life_pipe_wrench_ck31", 17.75, -1.45, 9.235, 5, .8), ("prop_life_adjustable_wrench", 18.05, 2.65, 9.235, 120, 1), ("prop_life_can_rusted_deck", 20.75, -5.45, 9.235, 40, .8), ("prop_life_multi_cleaner_5_litre", 21.35, -5.45, 9.235, 100, .85),
                             ("prop_life_can_rusted_deck", 32.2, -6.75, 1.31, 0, 1), ("prop_life_lubricant_spray_ck12", 36.3, 6.7, 1.31, 200, 1), ("prop_life_oil_tin_sd7", 41.6, 6.5, 1.31, 30, 1), ("prop_life_garden_gloves_01_deck", 43.4, -6.2, 1.31, 160, 1), ("prop_life_can_rusted", 45.0, 6.4, 1.31, 60, 1), ("prop_life_bleach_bottle", 40.0, -6.6, 1.31, 15, 1), ("prop_life_oil_tin_sd7", 21.9, -5.45, 2.335, 100, .9), ("prop_life_can_rusted", 27.6, -3.6, 2.335, 0, .8)):
    if n in O: dup(n, x, y, z, yaw, k, tilt=(90, 0) if "wrench" in n else (0, 0), **E_)
    else: print("NO PROP", n)
exec(d5[d5.index("CB = ["):d5.index("CLIP = Kit()")]) if "c_" in globals() else None
def lead(pts, r_, m): o = rod("lead", pts, r_, m); C.objects.unlink(o); RG.objects.link(o); o.name = "r_lead"; return o
CABLE = [next(D.materials[n] for n in D.materials.keys() if n.startswith("v14_cable_" + c)) for c in ("black", "yellow", "white", "grey")]; wv = lambda i, s, a: a * mn.noise(Vector((i * .31, s, 2)))
lead([(17.72 + wv(i, 1, .10), 4.2 - i * .16, 9.255) for i in range(57)] + [(17.75, -5.05, 9.3), (17.62, -5.12, 9.7), (17.60, -5.14, 10.4)], .016, CABLE[1]); lead([(17.66 + wv(i, 4, .05), 3.9 - i * .2, 9.25) for i in range(40)], .011, CABLE[0]); lead([(17.9 + i * .2, -5.55 + wv(i, 7, .09), 9.25) for i in range(34)], .013, CABLE[2]); lead([(29.2 + i * .3, 6.85 + wv(i, 9, .22), 1.325) for i in range(38)], .022, D.materials["v14_rope_orange"]); lead([(31 + i * .3, -6.8 + wv(i, 12, .25), 1.33) for i in range(44)], .026, D.materials["v14_rope_white"]); lead([(18.2 + i * .25, -5.55 + wv(i, 14, .08), 2.35) for i in range(26)], .012, CABLE[3])
S.view_layers[0].update(); DG = S.view_layers[0].depsgraph
dress("wh", WH, "roof", 1.5, .42, .75, seed=1); dress("sal", SA, "i_salonfloor", .9, .30, .5, seed=20); dress("fwd", FW, "i_salonfloor", .8, .3, .5, seed=30); dress("ck", CK, "cockpit", .8, .55, .8, seed=40)
base = [Vector((X0 + .535 * math.cos(a), .535 * math.sin(a), 0)) for a in np.linspace(0, 6.28319, 61)]; ribbon("seat_rust", [(lambda u: ((lambda g: g[0] + Vector((0, 0, .002)))(hit(["roof"], (q.x, q.y, 9.6), (0, 0, -1))), (lambda g: g[0] + Vector((0, 0, .002)))(hit(["roof"], (q.x + u.x * .32, q.y + u.y * .32, 9.6), (0, 0, -1)))))((q - Vector((X0, 0, 0))).normalized()) for q in base], GR, True)
for i in range(9): a = i * .7; g = O.new("e_grit", GRIT[i % 8]); ED.objects.link(g); u = Vector((math.cos(a), math.sin(a), 0)); g.matrix_world = Matrix.Translation(P(X0 + .54 * u.x, .54 * u.y, 9.234)) @ Matrix((Vector((u.y, -u.x, 0)), u, Vector((0, 0, 1)))).transposed().to_4x4() @ Matrix.Scale(.7, 4)
for i, r_ in enumerate(WH): near(r_, "bottle1.2 can1 butt9 cap4 screw7 nut2 crumple3 receipt2.5 note1 offcut3 pencil1.5 pen1 coin1.5 fuse1.5 battery1.5 hairball7 linetangle2 matches.6 lighter.7 peg1 clip2 sinker1 taperoll.7 sponge.5 plug.4 foamcup.8 rubberband1.5 card.8 postit1", 200 + i)
for i, r_ in enumerate(SA + FW): near(r_, "bottle.8 can.8 butt4 cap3 screw4 crumple2 receipt1.5 offcut1.5 pencil.8 coin1 battery.8 hairball6 peg.6 matches.4 spoon.4", 230 + i)
for i, r_ in enumerate(CK): near(r_, "bottle.6 can.7 butt4 cap3 screw3 nut1.5 offcut4 dryweed5 linetangle3 hook1.5 sinker2 lure.6 shackle.6 crumple1 peg.6 float.35 hairball2 gull1", 250 + i, .55)
scatter(29.2, 47, -6.2, 6.2, 3.6, 1.2, "butt16 cap12 can4 offcut14 hook8 sinker8 lure4 peg5 screw16 nut6 dryweed8 linetangle6 gull10 crumple3 receipt3 shackle3", 270)
print("EDGES", len(ED.objects), COUNT, "%.0fs" % (time.time() - T0), flush=True)

# ---------------- 3. cameras, save ----------------
CAM = D.collections["CAMERAS"]
def cam17(name, ref, loc, look, lens, day=None, night=None):
    r = O[ref]; c = O.new("cam_" + name, r.data.copy()); CAM.objects.link(c)
    for h, s in ((c, r), (c.data, r.data)):
        for k in s.keys():
            if not k.startswith("_") and k != "cycles": h[k] = s[k]
    c["res"] = (1920, 804); c["exposure"] = r["exposure"] if day is None else day; c["night"] = r["night"] if night is None else night; c.location = P(*loc); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y"); c.data.lens = lens; c.data.dof.use_dof = False; c.data.clip_start = .03; return c
cam17("seat", "cam_flybridge_aft", (23.0, -2.1, 11.2), (18.85, 0, 10.25), 25, None, 3.2); cam17("seat_base", "cam_flybridge_aft", (20.9, 1.15, 10.0), (18.7, -.1, 9.75), 30, None, 3.2); cam17("floor_port", "cam_flybridge_aft", (21.0, -2.2, 10.9), (18.3, -5.0, 9.35), 26, None, 3.2); cam17("floor_stbd", "cam_flybridge_aft", (20.6, .6, 10.7), (17.7, 2.9, 9.35), 26, None, 3.2); cam17("cockpit_edge", "cam_cockpit", (37.4, 4.2, 3.4), (41.6, 6.8, 1.5), 28, .5, 3.0)
S.camera = O["cam_seat"]; bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v17_work.blend"))
else: bpy.ops.file.pack_all(); f = os.path.join(ROOT, "v17", "miss_alma_boat_v17.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v17 %.0fs" % (time.time() - T0))
