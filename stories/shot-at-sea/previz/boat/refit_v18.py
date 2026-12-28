"""Miss Alma v18 (Leonard, 2026-12-28: "now fix the nets and the life jacket, then render a frame for each of the camera angles in the animatic").
1. Nets: diamond mesh in pleated, gathered cloth, with knots, holes, a cork line; the flat square ones are hidden.
2. Life jackets: real size (they were 1.5 times too big, like pool floats), sun-bleached, stained, mildewed.
3. The animatic's 16 setups as cameras cam_sh010a to cam_sh110, and the light they need as scenes: Scene (day), SUNSET, DUSK, NIGHT, UNDERWATER.
Opens v17; replaced parts are hidden, not deleted. Run: blender -b v17/miss_alma_boat_v17.blend -P refit_v18.py -- <boat_dir> [nosave]"""
import bpy, sys, os, random
A = sys.argv[sys.argv.index("--") + 1:]; bpy.context.window.scene = bpy.data.scenes["Scene"]
_s = open(os.path.join(A[0], "boat_v14.py")).read(); exec(_s[:_s.index("# ---------------- 1. the five fixes")])
import mathutils, mathutils.bvhtree; from mathutils import Quaternion; mn = mathutils.noise; T0 = time.time(); NTS = D.scenes["NIGHT"]; RG, SM, CAM = D.collections["ROPES_CABLES_NETS"], D.collections["SMALL_THINGS"], D.collections["CAMERAS"]
d5 = open(os.path.join(ROOT, "details_v15.py")).read(); exec(d5[d5.index("class Kit:"):d5.index("KIT = {}")]); KIT = {}; exec(d5[d5.index("def rope("):d5.index("def heap(")]); exec(d5[d5.index("def lump("):d5.index("q = [soft(\"sd\", (40, -7, 1.2), (47.5, 2, 1.35)")])
def find(p): return next(D.materials[n] for n in D.materials.keys() if n.startswith(p))
WHITE, ORNG = find("v14_rope_white"), find("v14_rope_orange"); WORN_ = D.materials.new("stand_in")

# ---------------- 1. nets ----------------
old = [o for o in RG.objects if o.name.startswith("r_net_") and "bulkhead" not in o.name]; B0 = [bnd(o) for o in old]
for o in list(RG.objects):
    if o.name.startswith("r_rope") and o.type == "CURVE" and abs(o.data.bevel_depth / F - .022) < .001:
        a, b = bnd(o)
        if any(all(a[i] > p[i] - .15 and b[i] < q[i] + .15 for i in range(3)) for p, q in B0): old.append(o)
old += [o for o in SM.objects if o.name.startswith("s_float") and abs(o.scale.x - .8) < .01]; [hide(o) for o in old]
def twine(name, c): m = worn("twine_" + name, c, tuple(v * .45 + .03 for v in c), 14, (.75, .95), .40, .66, .2); return m
TW = [twine("green", (.055, .105, .070)), twine("tan", (.25, .19, .115)), twine("blue", (.05, .085, .125))]
CORK = worn("cork_float", (.30, .19, .09), (.10, .065, .035), 40, (.8, .95), .40, .64, .8); OLDF = worn("old_float", (.33, .10, .035), (.24, .17, .11), 26, (.6, .9), .42, .64)
FL = [Kit().turn([(-.13, .022), (-.12, .055), (-.05, .085), (.05, .085), (.12, .055), (.13, .022)], m, (0, 0, 0), (1, 0, 0), 18).done("corkfloat%d" % i) for i, m in enumerate((CORK, OLDF))]
def net18(name, w, l, at, yaw, m, cols, seed, pack=.42, packv=1., floats=0, frames=46, C=.17, r=.0048, drop=0.):
    """w along the gather, l across it. The sheet starts pleated (pack = how far it is pushed together), falls, and the diamond mesh is laid on it"""
    T = D.scenes.new("sim"); d = .115; nx, ny = int(w / d), int(l / d); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); v = []; rn = random.Random(seed)
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, q = (i / nx - .5) * w, (j / ny - .5) * l; ph = 6.28 * mn.noise(Vector((q * .35, seed, 0))) + 2.2 * mn.noise(Vector((u * .7, q * .5, seed + 5))); amp = math.sqrt(1 / pack ** 2 - 1) * .135 * (1 + .5 * mn.noise(Vector((u, q * .3, seed))))
            x, y = u * pack + .10 * mn.noise(Vector((u, q, seed + 9))), q * packv; z = amp * math.sin(u * 10.5 + ph) + (math.sqrt(1 / packv ** 2 - 1) * .16 * math.sin(q * 8 + ph * .6) if packv < 1 else 0) + drop * abs(q); v.append(P(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z))
    f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)]; me = D.meshes.new("cl"); me.from_pydata([tuple(q) for q in v], [], f); o = O.new("cl", me); T.collection.objects.link(o)
    cm = o.modifiers.new("Cloth", "CLOTH"); cs = cm.settings; cs.quality = 6; cs.mass = .30; cs.tension_stiffness = cs.compression_stiffness = 10; cs.shear_stiffness = 1; cs.bending_stiffness = .02; cs.air_damping = 1.5; cm.collision_settings.distance_min = .008; cm.collision_settings.use_self_collision = True; cm.collision_settings.self_distance_min = .010; cm.point_cache.frame_end = frames
    for k in cols: k2 = O.new("col", k.data); k2.matrix_world = k.matrix_world.copy(); T.collection.objects.link(k2); k2.modifiers.new("c", "COLLISION"); k2.collision.thickness_outer = .008; k2.collision.cloth_friction = 40
    vl = T.view_layers[0]
    with bpy.context.temp_override(scene=T, view_layer=vl):
        for k in range(1, frames + 1): T.frame_set(k)
        dg = vl.depsgraph; dg.update(); ev = o.evaluated_get(dg); X = np.array([tuple(ev.matrix_world @ q.co) for q in ev.data.vertices]).reshape(ny + 1, nx + 1, 3)
    for k in list(T.collection.objects): O.remove(k)      # the temporary stand-ins of the simulation
    D.scenes.remove(T)
    def at_(u, q):                                        # u, q in feet on the net
        a, b = min(max(u / w * nx, 0), nx - 1e-4), min(max(q / l * ny, 0), ny - 1e-4); i, j = int(a), int(b); a -= i; b -= j; return X[j, i] * (1 - a) * (1 - b) + X[j, i + 1] * a * (1 - b) + X[j + 1, i] * (1 - a) * b + X[j + 1, i + 1] * a * b
    H = [(rn.uniform(.1, .9) * w, rn.uniform(.1, .9) * l, rn.uniform(.10, .32)) for _ in range(5)]; cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * F; cu.bevel_resolution = 0; CY = C * .62
    jit = lambda a, b: np.array(mn.noise_vector(Vector((a * 9.1, b * 8.3, seed)))) * .022 * F
    for sg in (1, -1):
        for k in range(int((w / C + l / CY)) + 1):
            run = []
            for j in range(int(l / CY) + 1):
                u = (k - (l / CY if sg > 0 else 0)) * C + sg * j * C; q = j * CY
                if 0 <= u <= w and not any((u - a) ** 2 + (q - b) ** 2 < e * e for a, b, e in H): run.append((u, q))
                else:
                    if len(run) > 2: _strand(cu, run, at_, jit)
                    run = []
            if len(run) > 2: _strand(cu, run, at_, jit)
    cu.materials.append(m); g = O.new("r18_" + name, cu); RG.objects.link(g); edge = [at_(w * i / 60, 0) for i in range(61)]
    rope([ft(Vector(p)) for p in edge], .020, WHITE if seed % 2 else ORNG); rope([ft(Vector(at_(w * i / 60, l))) for i in range(61)], .014, WHITE)
    for i in range(floats):
        t = (i + rn.uniform(.35, .65)) / floats * 59; k = int(t); a, b = Vector(edge[k]), Vector(edge[k + 1]); h = O.new("s18_cork", FL[1 if i % 4 == 1 else 0]); SM.objects.link(h); h.location = a.lerp(b, t - k); h.rotation_mode = "QUATERNION"; h.rotation_quaternion = (b - a).to_track_quat("X", "Z")
    print("NET", name, len(cu.splines), sum(len(q.points) for q in cu.splines), [[round(float(v), 1) for v in q(X.reshape(-1, 3), 0) / F + np.array([24, 0, 0])] for q in (np.min, np.max)], "%.0fs" % (time.time() - T0), flush=True); return g
def _strand(cu, run, at_, jit):
    """one zigzag twine: knots at the crossings, a little slack between them"""
    pts = []
    for i, (u, q) in enumerate(run):
        p = at_(u, q) + jit(u, q); pts.append((p, 1.9))
        if i < len(run) - 1: a, b = run[i + 1]; e = at_(a, b) + jit(a, b); m_ = (p + e) / 2; m_[2] -= .010 * F; pts.append((m_, .95))
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, (c, rr) in zip(sp.points, pts): p.co = (*c, 1); p.radius = rr
def shell():                                              # what the boat is made of, for the nets to land on
    q = [soft("sd", (28.7, -7.3, 1.0), (47.6, 7.3, 1.32), .02, WORN_, RG)]
    for sg in (1, -1):
        for x0, x1, y in ((28.7, 36, 7.12), (36, 42, 6.98), (42, 47.6, 6.72)): q.append(soft("sd", (x0, min(sg * y, sg * (y + .75)), 1.0), (x1, max(sg * y, sg * (y + .75)), 4.50), .06, WORN_, RG))
    return q
q = shell(); net18("gunwale_s", 7.6, 5.4, (37.0, 7.2, 5.15), 4, TW[1], q, 21, .40, 1., 9, 50); net18("gunwale_p", 7.0, 5.0, (41.3, -7.05, 5.15), -3, TW[0], q, 22, .42, 1., 8, 50)
L_ = lump([(45.0, -4.7, 1.4, .8, .55, .8, 20), (45.8, -4.0, 1.4, .45, .6, .5, 0)]); net18("deck", 6.5, 5.5, (45.1, -4.5, 3.2), 25, TW[0], q + L_, 24, .40, .55, 8, 52); [O.remove(o) for o in L_]
L_ = lump([(35.8, -5.5, 1.4, .75, .5, .75, 60)]); net18("port", 6.0, 5.0, (35.6, -5.4, 3.0), 70, TW[2], q + L_, 25, .42, .6, 7, 52); [O.remove(o) for o in L_ + q]
q = [soft("sd", (26.0, 6.10, 11.75), (31.2, 6.46, 11.98), .06, WORN_, RG), soft("sd", (22, -6.8, 8.9), (31.2, 6.8, 9.30), .02, WORN_, RG)]; net18("rail", 6.6, 5.0, (28.7, 6.28, 12.75), 3, TW[2], q, 23, .40, 1., 8, 50); [O.remove(o) for o in q]

# ---------------- 2. life jackets ----------------
m = D.materials["life_jacket"].copy(); m.name = "v18_life_jacket"; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; tex = N["Image Texture"]; tc = N.new("ShaderNodeTexCoord")
def noi(sc, det=8, d=.62): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = d; K.new(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs["Fac"]
def ramp(v, lo, hi): r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; K.new(v, r.inputs["Value"]); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; return r.outputs[0]
def mix(f, a, c, mode="MIX"):
    q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = mode
    if isinstance(f, float): q.inputs[0].default_value = f
    else: K.new(f, q.inputs[0])
    for i, v in ((6, a), (7, c)):
        if isinstance(v, tuple): q.inputs[i].default_value = (*v, 1)
        else: K.new(v, q.inputs[i])
    return q.outputs[2]
hs = N.new("ShaderNodeHueSaturation"); K.new(tex.outputs["Color"], hs.inputs["Color"]); hs.inputs["Hue"].default_value = .525; hs.inputs["Saturation"].default_value = .92; hs.inputs["Value"].default_value = .55
sc_ = N.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; K.new(ramp(noi(3.5), .42, .66), sc_.inputs[0]); sc_.inputs[1].default_value = .45; c1 = mix(sc_.outputs[0], hs.outputs[0], (.40, .23, .12))                              # sun-bleached patches
c2 = mix(ramp(noi(9), .50, .70), c1, (.42, .33, .24), "MULTIPLY"); c3 = mix(ramp(noi(75, 4), .63, .70), c2, (.035, .032, .024)); ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .035; K.new(mix(ramp(ao.outputs["AO"], .15, .75), (.05, .04, .028), c3), b.inputs["Base Color"])
[K.remove(l) for l in list(b.inputs["Roughness"].links)]; b.inputs["Roughness"].default_value = .88; b.inputs["Specular IOR Level"].default_value = .25
for me in {o.data for o in O if o.name.startswith("life_jacket")}: me.materials[0] = m
S.view_layers[0].update()
for n, k, dy in (("prop_life_life_jacket", .66, .55), ("prop_life_life_jacket_deck", .66, -.13), ("prop_life_life_jacket_fbk", .66, 0), ("v14_prop_life_life_jacket", .80, 0), ("v14_prop_life_life_jacket.001", .66, 0)):
    o = O[n]; a, b_ = bnd(o); o.scale = o.scale * k; S.view_layers[0].update(); c, e = bnd(o); o.location.z += (b_[2] - e[2] if n == "prop_life_life_jacket" else a[2] - c[2]) * F; S.view_layers[0].update(); print("JACKET", n, [round(v, 1) for v in bnd(o)[0] + bnd(o)[1]])

# ---------------- 2b. final polish ----------------
# Leonard, 2026-12-28: "can you have the cockpit less colorful? postits faded old yellow and papers all stained and old, salt crust somewhat all over like in real boats"
def group(name, outs, ins):
    g = D.node_groups.new(name, "ShaderNodeTree"); [g.interface.new_socket(n, in_out="INPUT", socket_type=t) for n, t in ins]; [g.interface.new_socket(n, in_out="OUTPUT", socket_type=t) for n, t in outs]; return g, g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
def tools(N, K):
    def ma(op, a, b_=0., cl=False):
        q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = cl
        for i, v in enumerate((a, b_)): q.inputs[i].default_value = v if isinstance(v, (int, float)) else 0; None if isinstance(v, (int, float)) else K.new(v, q.inputs[i])
        return q.outputs[0]
    def no(v, sc, det=6, r=.6): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = r; K.new(v, n.inputs["Vector"]); return n.outputs["Fac"]
    def ra(v, lo, hi): r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; K.new(v, r.inputs["Value"]); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; return r.outputs[0]
    def mx(f, a, b_, mode="MIX"):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = mode; q.inputs[0].default_value = f if isinstance(f, float) else 1; None if isinstance(f, float) else K.new(f, q.inputs[0])
        for i, v in ((6, a), (7, b_)):
            if isinstance(v, tuple): q.inputs[i].default_value = (*v, 1)
            else: K.new(v, q.inputs[i])
        return q.outputs[2]
    return ma, no, ra, mx
FC, FV = ("Color", "NodeSocketColor"), lambda n: (n, "NodeSocketFloat")
AGE, gi, go = group("AGE_salt_and_fade", (FC, FV("Roughness"), FV("Salt")), (FC, FV("Roughness"), FV("Fade"), FV("Salt amount"))); N, K = AGE.nodes, AGE.links; ma, no, ra, mx = tools(N, K)
kn1, kn2 = N.new("ShaderNodeValue"), N.new("ShaderNodeValue"); kn1.label = kn1.name = "FADE, whole boat"; kn2.label = kn2.name = "SALT, whole boat"; kn1.outputs[0].default_value = 1; kn2.outputs[0].default_value = .62     # the two controls
hv = N.new("ShaderNodeSeparateColor"); hv.mode = "HSV"; K.new(gi.outputs["Color"], hv.inputs[0]); s_ = hv.outputs[1]; fd = ma("MULTIPLY", gi.outputs["Fade"], kn1.outputs[0]); s2 = ma("MULTIPLY", s_, ma("SUBTRACT", 1., ma("MULTIPLY", ma("MULTIPLY", s_, .62), fd), True), True); v2 = ma("MULTIPLY", hv.outputs[2], ma("SUBTRACT", 1., ma("MULTIPLY", ma("MULTIPLY", s_, .42), fd))); cc = N.new("ShaderNodeCombineColor"); cc.mode = "HSV"; warm = ma("SUBTRACT", 1., ma("MULTIPLY", ma("ABSOLUTE", ma("SUBTRACT", ma("FRACT", ma("ADD", hv.outputs[0], .5)), .5)), 14.), True); K.new(ma("FRACT", ma("ADD", hv.outputs[0], ma("MULTIPLY", ma("MULTIPLY", warm, fd), .035))), cc.inputs[0]); K.new(s2, cc.inputs[1]); K.new(v2, cc.inputs[2])
ge = N.new("ShaderNodeNewGeometry"); po = ge.outputs["Position"]; se = N.new("ShaderNodeSeparateXYZ"); K.new(ge.outputs["True Normal"], se.inputs[0]); up = ma("ADD", ma("MULTIPLY", ma("ABSOLUTE", se.outputs["Z"]), .16), .0); vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; K.new(po, vm.inputs[0]); vm.inputs[1].default_value = (1, 1, .16)
big, mid, fine, run_ = no(po, 2.6, 5), no(po, 17, 8, .7), no(po, 210, 3, .7), no(vm.outputs[0], 24, 6); ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 3; ao.inputs["Distance"].default_value = .025; nook = ma("MULTIPLY", ma("SUBTRACT", 1., ao.outputs["AO"]), .22)
v = ma("ADD", ma("ADD", ma("MULTIPLY", big, .34), ma("MULTIPLY", mid, .34)), ma("ADD", ma("MULTIPLY", run_, .20), ma("ADD", ma("MULTIPLY", fine, .20), ma("ADD", up, nook)))); film, crust = ra(v, .55, .80), ra(v, .665, .72); grain_ = ra(fine, .40, .62)
sa = ma("MULTIPLY", ma("MULTIPLY", ma("ADD", ma("MULTIPLY", film, .30), ma("MULTIPLY", ma("MULTIPLY", crust, grain_), .62), True), gi.outputs["Salt amount"]), kn2.outputs[0], True)
K.new(mx(sa, cc.outputs[0], (.60, .59, .55)), go.inputs[0]); K.new(ma("ADD", gi.outputs["Roughness"], ma("MULTIPLY", sa, .6), True), go.inputs[1]); K.new(sa, go.inputs[2])
PAP, gi, go = group("AGE_paper", (FC,), (FC,)); N, K = PAP.nodes, PAP.links; ma, no, ra, mx = tools(N, K); hv = N.new("ShaderNodeSeparateColor"); hv.mode = "HSV"; K.new(gi.outputs[0], hv.inputs[0]); ge = N.new("ShaderNodeNewGeometry"); po = ge.outputs["Position"]
cc = N.new("ShaderNodeCombineColor"); cc.mode = "HSV"; cc.inputs[0].default_value = .118; cc.inputs[1].default_value = .50; K.new(ma("MULTIPLY", hv.outputs[2], .60), cc.inputs[2]); note = mx(ra(hv.outputs[1], .32, .50), gi.outputs[0], cc.outputs[0])        # pink, green and lemon notes all end up the same old yellow
aged = mx(.90, note, (.80, .65, .43), "MULTIPLY"); aged = mx(ra(no(po, 13, 7), .47, .66), aged, mx(1., aged, (.58, .43, .26), "MULTIPLY")); aged = mx(ma("MULTIPLY", ra(no(po, 5, 3, .5), .53, .57), .55), aged, mx(1., aged, (.60, .44, .28), "MULTIPLY"))
rg = ma("ABSOLUTE", ma("SUBTRACT", no(po, 5, 3, .5), .53)); aged = mx(ma("MULTIPLY", ma("SUBTRACT", 1., ra(rg, .002, .010)), .55), aged, (.16, .095, .045)); aged = mx(ma("MULTIPLY", ra(no(po, 230, 2), .70, .76), .6), aged, (.13, .08, .04)); K.new(aged, go.inputs[0])      # damp, tide lines of dried coffee, foxing
S.view_layers[0].update(); use = {}
for o in S.objects:
    if o.type in ("MESH", "CURVE") and not o.hide_render:
        c = ft(o.matrix_world @ (sum((Vector(q) for q in o.bound_box), Vector()) / 8)); r = "H" if c[2] > 9.1 and 14 < c[0] < 32 else "K" if 28.6 < c[0] < 52 and c[2] < 9 and c[2] > .3 else None
        if r: [use.setdefault(m.name, set()).add(r) for m in o.data.materials if m]
use.setdefault("wh_glass", set()); PAPER_M = re.compile(r"papers|wh_page|wh_chart|wh_poster|wh_tide|chart_paper|clipboard|v14_linen|white_label"); NOFADE = re.compile(r"rust|wood|teak|grime|sand|crumb|bottle_|dial|sounder|snd|grease|brist|weed|lead|kraft|coffee|deck|ply|sole|lens|led_|nav|bulb"); NOSALT = re.compile(r"lens|led_|nav|dial|sounder|snd|bulb|coffee|grease|e_|ash|filter|sand|crumb|flake|glass"); cnt = [0, 0, 0]
def wire(nt, src, d, sock): nt.links.new(src, sock) if src else setattr(sock, "default_value", d)
for n in sorted(use):
    m = D.materials.get(n)
    if not m or not m.use_nodes: continue
    nt = m.node_tree; b = next((q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"), None)
    if n == "v8_glass":                                   # salt on the window glass, thicker toward the corners
        ou = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL" and q.is_active_output); sh = ou.inputs["Surface"].links[0].from_socket; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = AGE; g.inputs["Salt amount"].default_value = .55; df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.60, .59, .55, 1); ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Salt"], ms.inputs[0]); nt.links.new(sh, ms.inputs[1]); nt.links.new(df.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], ou.inputs["Surface"]); cnt[2] += 1; continue
    if not b or b.inputs["Emission Strength"].is_linked or b.inputs["Emission Strength"].default_value > 0: continue
    bc = b.inputs["Base Color"]; src = bc.links[0].from_socket if bc.links else None; col_ = tuple(bc.default_value)
    if PAPER_M.search(n): g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = PAP; wire(nt, src, col_, g.inputs[0]); nt.links.new(g.outputs[0], bc); cnt[0] += 1; continue
    fade, salt = 0. if NOFADE.search(n) else 1., 0. if NOSALT.search(n) else .08 if "trashbag" in n else .35 if "plastic" in n else .5 if "sole" in n or "deck" in n else .85 if use[n] == {"H"} else 1.
    if not fade and not salt: continue
    ro = b.inputs["Roughness"]; rs = ro.links[0].from_socket if ro.links else None; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = AGE; g.inputs["Fade"].default_value = fade; g.inputs["Salt amount"].default_value = salt; wire(nt, src, col_, g.inputs[0]); wire(nt, rs, ro.default_value, g.inputs[1]); nt.links.new(g.outputs[0], bc); nt.links.new(g.outputs[1], ro); cnt[1] += 1
    me = b.inputs["Metallic"]
    if me.is_linked or me.default_value > 0: q = nt.nodes.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.use_clamp = True; wire(nt, me.links[0].from_socket if me.links else None, me.default_value, q.inputs[0]); nt.links.new(g.outputs[2], q.inputs[1]); nt.links.new(q.outputs[0], me)
print("AGED papers, surfaces, glass", cnt, flush=True)

# ---------------- 3. scenes ----------------
SEA = D.collections.new("SEA"); root = S.collection
for s in (S, NTS): s.collection.children.link(SEA)
for n in ("v8_sea", "v9_sea_far"):
    o = O[n]; [c.objects.unlink(o) for c in list(o.users_collection)]; SEA.objects.link(o)
def sky(name, stops, strength, glow=None):
    w = D.worlds.new(name); w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); K.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.05; mr.inputs["From Max"].default_value = 1; K.new(sp.outputs["Z"], mr.inputs["Value"]); K.new(mr.outputs[0], r.inputs[0])
    for i, (p, c) in enumerate(stops): e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(p); e.position = p; e.color = (*c, 1)
    out = r.outputs[0]
    if glow:                                              # brighter toward the sun
        d, c, pw = glow; vm = N.new("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; K.new(tc.outputs["Generated"], vm.inputs[0]); vm.inputs[1].default_value = Vector(d).normalized(); mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0; K.new(vm.outputs["Value"], mx.inputs[0]); pp = N.new("ShaderNodeMath"); pp.operation = "POWER"; pp.inputs[1].default_value = pw; K.new(mx.outputs[0], pp.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "ADD"; K.new(pp.outputs[0], q.inputs[0]); K.new(out, q.inputs[6]); q.inputs[7].default_value = (*c, 1); out = q.outputs[2]
    K.new(out, bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength; return w
def lamp(name, coll, d, e, c, ang=.02, at=None):
    l = D.lights.new(name, "SUN"); l.energy = e; l.color = c; l.angle = ang; o = O.new(name, l); coll.objects.link(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y"); return o
def scene(src, name, world, drop=()):
    s = src.copy(); s.name = name; s.world = world
    for c in list(s.collection.children):
        if c.name in drop: s.collection.children.unlink(c)
    c = D.collections.new(name + "_ONLY"); s.collection.children.link(c); return s, c
SD = Vector((-.80, .58, .10)).normalized()                 # the low sun: off the port quarter, on the ladder and the back of the house
SS, SC = scene(S, "SUNSET", sky("v18_sunset", ((0, (.30, .16, .11)), (.06, (.95, .40, .17)), (.18, (.62, .33, .25)), (.45, (.24, .22, .27)), (1, (.10, .13, .21))), .55, ((-SD.x, -SD.y, .08), (1.6, .62, .18), 14)), ("DAY_ONLY",)); lamp("sunset_sun", SC, (SD.x, SD.y, -.20), 4.2, (1., .47, .20), .03)
DS, DC = scene(NTS, "DUSK", sky("v18_dusk", ((0, (.03, .03, .04)), (.050, (.40, .13, .06)), (.085, (.17, .12, .15)), (.17, (.050, .085, .18)), (1, (.012, .034, .11))), .55, ((.45, -1, .02), (.55, .15, .04), 22)))
def area(name, coll, at, look, size, e, c): l = D.lights.new(name, "AREA"); l.size = size; l.energy = e; l.color = c; o = O.new(name, l); coll.objects.link(o); o.location = P(*at); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (P(*look) - P(*at)).to_track_quat("-Z", "Y"); o.visible_camera = False; return o
area("dusk_flash", DC, (22.6, 5.0, 14.9), (18.6, -1.5, 12.6), .35, 34, (1., .93, .82)); area("dusk_flash_aft", DC, (17.9, 2.6, 14.6), (21.0, -3.0, 13.0), .35, 20, (1., .93, .82))
for l in ("dusk_flash", "dusk_flash_aft"): O[l]["note"] = "the on-camera flash look of frames 14 to 16"

# underwater
US, UC = scene(S, "UNDERWATER", None, ("DAY_ONLY", "LIGHTS", "INTERIOR", "PROPS", "WHEELHOUSE", "RODS", "LOWER_DECK", "SMALL_THINGS", "FLOOR_EDGES", "HELM_SEAT", "HELM_SEAT_BASE", "SEA", "ROPES_CABLES_NETS")); SB = D.collections.new("SEA_FLOOR"); US.collection.children.link(SB)
US.world = sky("v18_water", ((0, (.004, .022, .024)), (.05, (.010, .060, .062)), (.35, (.035, .17, .17)), (1, (.16, .52, .50))), .75); lamp("water_sun", UC, (-.22, .30, -1), 9., (.80, 1., .90), .006)
g = D.materials.new("v18_caustics"); g.use_nodes = True; N, K = g.node_tree.nodes, g.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); tr = N.new("ShaderNodeBsdfTransparent"); K.new(tr.outputs[0], ou.inputs[0]); ge = N.new("ShaderNodeNewGeometry"); w1 = N.new("ShaderNodeTexNoise"); w1.inputs["Scale"].default_value = .55; w1.inputs["Detail"].default_value = 2; K.new(ge.outputs["Position"], w1.inputs["Vector"]); ad = N.new("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; K.new(w1.outputs["Color"], ad.inputs[0]); ad.inputs[1].default_value = (1.4,) * 3; K.new(ge.outputs["Position"], ad.inputs[2])
vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = .75; K.new(ad.outputs[0], vo.inputs["Vector"]); cr = N.new("ShaderNodeValToRGB"); K.new(vo.outputs["Distance"], cr.inputs[0]); cr.color_ramp.interpolation = "EASE"; cr.color_ramp.elements[0].color = (1, 1, 1, 1); cr.color_ramp.elements[1].position = .20; cr.color_ramp.elements[1].color = (.20, .20, .20, 1); K.new(cr.outputs[0], tr.inputs[0])
def plane(name, x0, x1, y0, y1, z, m, n=1, hgt=None):
    v = [P(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, z + (hgt(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) if hgt else 0)) for j in range(n + 1) for i in range(n + 1)]; me = D.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = O.new(name, me); SB.objects.link(o); return o
q = plane("caustics", -160, 260, -200, 200, 1.6, g); q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
sf = D.materials.new("v18_surface_below"); sf.use_nodes = True; N, K = sf.node_tree.nodes, sf.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); K.new(em.outputs[0], ou.inputs[0]); ge = N.new("ShaderNodeNewGeometry"); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.1; n1.inputs["Detail"].default_value = 5; K.new(ge.outputs["Position"], n1.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .30; K.new(n1.outputs["Fac"], bp.inputs["Height"]); dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; K.new(ge.outputs["Incoming"], dt.inputs[0]); K.new(bp.outputs[0], dt.inputs[1]); ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; K.new(dt.outputs["Value"], ab.inputs[0]); cr = N.new("ShaderNodeValToRGB"); K.new(ab.outputs[0], cr.inputs[0]); E = cr.color_ramp.elements; E[0].position = .42; E[0].color = (.012, .085, .085, 1); E[1].position = .95; E[1].color = (1.0, 1.35, 1.2, 1); e = E.new(.64); e.color = (.10, .36, .34, 1); e = E.new(.74); e.color = (.42, .85, .78, 1); K.new(cr.outputs[0], em.inputs[0])      # Snell's window: sky overhead, a dark mirror further out
hg = lambda x, y: .22 * mn.noise(Vector((x * .22, y * .30, 0))) + .10 * mn.noise(Vector((x * .8, y * .9, 3))); q = plane("surface_from_below", -140, 240, -190, 190, .12, sf, 120, hg); q.visible_shadow = q.visible_diffuse = False
SND = worn("seabed", (.46, .43, .33), (.30, .29, .22), 2.2, (.9, 1), .40, .70, .5); FZ = -40.
rip = lambda x, y: 1.6 * mn.noise(Vector((x * .035, y * .045, 7))) + .10 * math.sin(x * 2.6 + 3 * mn.noise(Vector((x * .15, y * .22, 1)))) + .10 * mn.noise(Vector((x * .6, y * .6, 2)))
plane("sea_floor", 18, 100, -34, 48, FZ, SND, 150, rip); plane("sea_floor_far", -160, 260, -190, 190, FZ - .6, SND, 40, rip)
def rock(sd, r, m, kind):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts:
        p = v.co.normalized(); k = 1 + .42 * mn.noise(p * 1.3 + Vector((sd, 0, 0))) + .22 * mn.noise(p * 3.1 + Vector((0, sd, 0))); c = mn.voronoi(p * (5 if kind else 2.6) + Vector((sd, 1, 2)))[0]; k += (.16 if kind else .24) * (c[1] - c[0]) + .05 * mn.noise(p * 13) + .03 * mn.noise(p * 30); v.co = Vector((p.x * k * 1.2, p.y * k, max(-.35, p.z * k * (.62 if kind else .9)))) * r * F
    me = D.meshes.new("coral%d" % sd); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me
CM = [worn("coral_brown", (.13, .095, .055), (.05, .065, .04), 9, (.85, 1), .38, .64, 1.), worn("coral_ochre", (.24, .17, .075), (.08, .07, .045), 14, (.85, 1), .42, .66, 1.), worn("coral_grey", (.17, .17, .14), (.07, .05, .055), 6, (.85, 1), .4, .66, 1.)]
CO = [rock(k, 1., CM[k % 3], k % 2) for k in range(5)]; FAN = []
def fan(sd, m):
    k = Kit(); r = random.Random(sd)
    def grow(p, a, L, t, dep):
        q = [p]
        for i in range(4): a += r.uniform(-.16, .16); p = p + Vector((math.cos(a) * L / 4, r.uniform(-.02, .02), math.sin(a) * L / 4)); q.append(p)
        k.wire(q, t, m, 4)
        if dep: [grow(p, a + s * r.uniform(.22, .55), L * r.uniform(.66, .88), t * .74, dep - 1) for s in (-1, 1)]; grow(q[2], a + r.choice((-1, 1)) * .75, L * .6, t * .6, dep - 1) if dep > 1 else None
    [grow(Vector((r.uniform(-.1, .1), 0, 0)), 1.57 + s, .66, .035, 4) for s in (-.5, 0, .5)]; return k.done("seafan%d" % sd)
FAN = [fan(1, mat("fan_purple", (.10, .035, .085), .9)), fan(2, mat("fan_ochre", (.20, .12, .03), .9))]; rn = random.Random(4); FRE = lambda x, y: (x - 60) ** 2 / 36 + (y - 8) ** 2 / 20
for i in range(120):
    x, y = rn.uniform(22, 96), rn.uniform(-30, 44); 
    if FRE(x, y) < 1.5 or abs(mn.noise(Vector((x * .06, y * .06, 5)))) < .10: continue
    s_ = rn.choice((.5, .7, 1, 1.4, 2.4, 3.4)); s_ = min(s_, 1.0) if FRE(x, y) < 6 else s_; o = O.new("coral", rn.choice(CO)); SB.objects.link(o); u_ = o.modifiers.new("s", "SUBSURF"); u_.levels = 0; u_.render_levels = 1; o.location = P(x, y, FZ + rip(x, y) - .1); o.scale = (s_ * rn.uniform(.8, 1.3), s_, s_ * rn.uniform(.7, 1.5)); o.rotation_euler = (0, 0, rn.random() * 6)
    if rn.random() < .75: f_ = O.new("seafan", rn.choice(FAN)); SB.objects.link(f_); f_.location = P(x + rn.uniform(-1, 1) * s_, y + rn.uniform(-1, 1) * s_, FZ + rip(x, y) + .25 * s_); f_.scale = (rn.uniform(.7, 1.5),) * 3; f_.rotation_euler = (rn.uniform(-.2, .2), rn.uniform(-.2, .2), rn.random() * 6)
PLA = worn("bale_plastic", (.014, .015, .015), (.045, .045, .04), 7, (.22, .5), .45, .7, .9); TAPE_, GREYC = worn("bale_tape", (.23, .20, .13), (.09, .08, .05), 9, (.4, .7), .45, .7), worn("cinder", (.26, .26, .24), (.13, .14, .11), 9, (.9, 1), .4, .66, 1.); BLK_, STEEL = mat("tx_black", (.012, .012, .013), .42), mat("tx_steel", (.42, .42, .40), .32, 1.)
def bale(name, at, rot, tx=False):
    """a wrapped bale, about 2.4 by 1.6 by 1.3 feet; the origin is its centre"""
    e = O.new(name, None); SB.objects.link(e); o = soft("bale", (-1.2, -.8, -.65), (1.2, .8, .65), .22, PLA, SB, .05, 14, 2., hash(name) % 7); o.data = o.data.copy(); o.location = (0, 0, 0)
    c0 = sum((Vector(v.co) for v in o.data.vertices), Vector()) / len(o.data.vertices)
    for v in o.data.vertices: p = (v.co - c0) / F; w = mn.noise(Vector((p.x * 7, p.y * 1.3, p.z * 7 + len(name)))) * .035 + mn.noise(p * 3.1 + Vector((len(name), 0, 0))) * .07 + abs(mn.noise(p * 5)) * -.05; v.co = (p + p.normalized() * w) * F
    o.parent = e; pr = [o]; t_ = mathutils.bvhtree.BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    def lay(q, lift):
        d = Vector((0, q.y, q.z)).normalized(); h = t_.ray_cast((Vector((q.x, 0, 0)) + d * 3) * F, -d); return h[0] / F + d * lift if h[0] else q
    for x in (-.62, .60): pr.append(band(x, lay, .10, TAPE_))
    for x in (-.25, .28): pr.append(loop_(x, .018, WHITE, lay))
    if tx:                                                # the radio transmitter: a black cylinder the size of a flashlight, a whip antenna, taped on. No light.
        k = Kit(); k.turn([(-.40, .001), (-.40, .075), (-.37, .085), (.28, .085), (.30, .098), (.38, .098), (.40, .085), (.40, .001)], BLK_, (.05, .10, .80), (1, 0, 0), 28).turn([(.40, .03), (.46, .028), (.47, .001)], STEEL, (.05, .10, .80), (1, 0, 0), 16); k.wire([Vector((.50, .10, .80)), Vector((.62, .10, .84)), Vector((.70, .10, 1.0)), Vector((.72, .11, 1.4)), Vector((.70, .14, 2.0))], .008, STEEL, 6); q = O.new("transmitter", k.done("transmitter")); SB.objects.link(q); pr.append(q)
        for x in (-.18, .20):
            k = Kit(); k.wire([Vector((x, .10 + .093 * math.cos(a), .80 + .093 * math.sin(a))) for a in np.linspace(-.5, 3.64, 14)], .012, TAPE_, 6)
            for i in range(9): k.wire([Vector((x - .06 + i * .015, .10 + .5 * math.cos(a), .665 + .01 * i % 3 * .003 + (.235 * math.exp(-((math.cos(a) * .5) / .11) ** 2)))) for a in np.linspace(0, 3.1416, 26)], .009, TAPE_, 5)
            q = O.new("tape", k.done("txtape")); SB.objects.link(q); pr.append(q)
    for q in pr: q.parent = e
    e.location = P(*at); e.rotation_euler = [math.radians(a) for a in rot]; return e
def sec(x, k=1.): return [Vector((x, .8 * k * math.copysign(abs(math.cos(a)) ** .42, math.cos(a)), .65 * k * math.copysign(abs(math.sin(a)) ** .42, math.sin(a)))) for a in np.linspace(0, 6.28319, 41)]
def loop_(x, r, m, lay): k = Kit(); k.wire([lay(q, .012) for q in sec(x)], r, m, 7); o = O.new("lash", k.done("lash")); SB.objects.link(o); return o
def band(x, lay, w, m):
    p = sec(x); me = D.meshes.new("band"); v = [tuple(lay(q + Vector((s_, 0, 0)), .012) * F) for q in p for s_ in (-w, w)]; me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)]); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * 40); o = O.new("band", me); SB.objects.link(o); return o
zf = FZ + rip(60, 8); bale("bale_1", (59.2, 7.2, zf + .55), (3, -4, 14)); bale("bale_2", (61.4, 9.3, zf + .60), (-4, 3, -28)); bale("bale_top", (60.2, 8.0, zf + 1.80), (4, -5, -6), True)
for i, (x, y, z, r_) in enumerate(((61.6, 4.8, -24.8, (25, 35, 20)), (60.9, 3.3, -18.7, (-30, 20, 70)), (60.0, 3.0, -10.8, (50, -15, 130)))): bale("bale_up%d" % i, (x, y, z), r_, i == 2)
def ring_(x0, y0, z0): return None
bm = bmesh.new(); k = Kit()                               # cinder block: two holes, tied under the load
cb = [soft("cb", (-.66, y, -.33), (.66, y + .11, .33), .02, GREYC, SB) for y in (-.33, .22)] + [soft("cb", (x, -.33, -.33), (x + .12, .33, .33), .02, GREYC, SB) for x in (-.66, -.06, .54)]; ce = O.new("cinder_block", None); SB.objects.link(ce)
for o in cb: o.data.transform(Matrix.Translation(P(24, 0, 0) - P(0, 0, 0))); o.parent = ce
ce.location = P(60.5, 6.1, zf + .32); ce.rotation_euler = (math.radians(90 - 6), 0, math.radians(12)); bm.free()
def line(pts, r, m): k = Kit(); k.wire([(Vector(p) - Vector(pts[0])) for p in pts], r, m, 8); o = O.new("line", k.done("line")); SB.objects.link(o); o.location = P(*pts[0]); return o
for s_ in (0, .045): line([(60.35 + s_, 6.25, zf + .35), (60.3 + s_, 6.55, zf + .85), (60.25 + s_, 6.9, zf + 1.45), (60.2 + s_, 7.12, zf + 2.0), (60.2 + s_, 7.4, zf + 2.44)], .024, WHITE)
for a in range(7): c_ = Vector((60.3, 6.62, zf + .97)); d_ = Vector((rn.uniform(-.13, .13), rn.uniform(-.10, .06), rn.uniform(-.12, .10))); line([c_, c_ + d_ * .6, c_ + d_ + Vector((0, 0, .03))], .006, WHITE)         # the lashing, half sawn
kn = Kit(); kn.slab(.46, .085, .012, STEEL).rod((-.24, 0, .0), (-.62, 0, .0), .038, BLK_, n=14); q = O.new("dive_knife", kn.done("diveknife")); SB.objects.link(q); q.location = P(60.52, 6.55, zf + .98); q.rotation_euler = (math.radians(70), math.radians(-14), math.radians(158))
BU = mat("bubble", (1, 1, 1), .02); BU.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; BU.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = .78; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); bme = D.meshes.new("bubble"); bm.to_mesh(bme); bm.free(); bme.materials.append(BU); bme.polygons.foreach_set("use_smooth", [True] * len(bme.polygons))
for cx, cy, z0, z1, n, sp in ((61.6, 4.8, -24, -3, 90, .7), (60.9, 3.3, -18, -2, 80, .7), (60, 3, -10, -1, 70, .6), (51.2, 3.0, -4, -.3, 260, .8), (58.6, 10.5, zf + 1, zf + 9, 40, .4)):
    for _ in range(n): t = rn.random(); o = O.new("bubble", bme); SB.objects.link(o); s_ = rn.uniform(.008, .034) * (1 + t) * F * (1 if rn.random() < .93 else 2); o.scale = (s_ * 1.25, s_ * 1.2, s_ * .8); o.location = P(cx + rn.gauss(0, sp) * (.3 + t), cy + rn.gauss(0, sp) * (.3 + t), z0 + (z1 - z0) * t)
BRZ = worn("prop_bronze", (.30, .19, .08), (.10, .14, .10), 14, (.35, .75), .42, .66, .6)      # three-bladed propellers with twisted blades, where there were flat triangles
for n in ("prop", "prop.001"):
    a, b = bnd(O[n]); hide(O[n]); c = [(a[i] + b[i]) / 2 for i in range(3)]; v, f = [], []; nr, nc = 14, 10
    for k_ in range(3):
        for side in (1, -1):
            o_ = len(v)
            for i in range(nr + 1):
                t = i / nr; rr = .14 + .82 * t; w = (.16 + .62 * math.sin(math.pi * min(1, t * .92 + .10)) ** .8) * (1 if t < .97 else .55); pt = math.radians(66 - 42 * t)
                for j in range(nc + 1): u = j / nc - .5; th = .028 * (1 - t * .8) * (1 - (2 * u) ** 2) * side; a_ = k_ * 2.0944 + u * w / max(rr, .3) * math.cos(pt) + .25 * t; x = u * w * math.sin(pt) + th; v.append(tuple(Vector((x, rr * math.cos(a_), rr * math.sin(a_))) * F))
            f += [(o_ + i * (nc + 1) + j, o_ + i * (nc + 1) + j + 1, o_ + (i + 1) * (nc + 1) + j + 1, o_ + (i + 1) * (nc + 1) + j)[::side] for i in range(nr) for j in range(nc)]
    me = D.meshes.new("propeller"); me.from_pydata(v, [], f); me.materials.append(BRZ); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = O.new("propeller", me); D.collections["BOAT"].objects.link(o); o.location = P(*c); h = O.new("prop_hub", Kit().turn([(-.22, .10), (-.18, .15), (.14, .13), (.30, .06), (.34, .001)], BRZ, (0, 0, 0), (1, 0, 0), 24).done("prophub")); D.collections["BOAT"].objects.link(h); h.location = P(*c)
# distance in water: the mist pass, tinted
US.view_layers[0].use_pass_mist = True; US.world.mist_settings.start = 0; US.world.mist_settings.depth = 75 * F; US.world.mist_settings.falloff = "LINEAR"; nt = US.node_tree; N, K = nt.nodes, nt.links; rl = N["Render Layers"]; rl.scene = US; f0 = [l.to_socket for l in list(rl.outputs["Image"].links)]
cv = N.new("CompositorNodeMath"); cv.operation = "POWER"; cv.inputs[1].default_value = .72; K.new(rl.outputs["Mist"], cv.inputs[0]); mu = N.new("CompositorNodeMixRGB"); mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[2].default_value = (.62, 1., .93, 1); K.new(rl.outputs["Image"], mu.inputs[1]); mm = N.new("CompositorNodeMixRGB"); mm.name = "WATER"; K.new(cv.outputs[0], mm.inputs[0]); K.new(mu.outputs[0], mm.inputs[1]); mm.inputs[2].default_value = (.022, .125, .125, 1); [K.new(mm.outputs[0], t) for t in f0]
for s in (SS, DS):
    for n in s.node_tree.nodes:
        if n.type == "R_LAYERS": n.scene = s
print("SCENES", [(s.name, [c.name for c in s.collection.children][-3:]) for s in D.scenes], "%.0fs" % (time.time() - T0), flush=True)

# ---------------- 4. the animatic's cameras ----------------
def shot(name, ref, sc, loc, look, lens, ev, roll=0, sun=None, title=""):
    r = O[ref]; c = O.new("cam_" + name, r.data.copy()); CAM.objects.link(c)
    for h, s in ((c, r), (c.data, r.data)):
        for k in s.keys():
            if not k.startswith("_") and k != "cycles": h[k] = s[k]
    c["res"] = (1920, 804); c["scene"] = sc; c["exposure"] = c["night"] = ev; c["shot"] = title; c.rotation_mode = "QUATERNION"
    if sun: c["sun"] = sun
    if loc: c.location = P(*loc); c.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll)); c.data.lens = lens
    else: c.location = r.location; c.rotation_quaternion = r.matrix_world.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll)); c.data.lens = lens or r.data.lens
    c.data.dof.use_dof = False; c.data.clip_start = .03; c.data.clip_end = 20000; return c
exec(open(os.path.join(ROOT, "shots_v18.py")).read())
for s, n in ((US, "cam_sh010c"), (SS, "cam_sh090"), (DS, "cam_sh100a"), (NTS, "cam_sh110"), (S, "cam_sh040")): s.camera = O[n]
hd = D.images["qwantani_afternoon_puresky_2k.hdr"]        # the same sky in a lighter file format, to stay under the size limit
p = os.path.join(ROOT, "textures", "sky_v18"); os.makedirs(p, exist_ok=True); fe = os.path.join(p, "qwantani_afternoon_puresky_2k.exr")
if not os.path.exists(fe): t = D.scenes.new("t"); s_ = t.render.image_settings; s_.file_format = "OPEN_EXR"; s_.color_depth = "16"; s_.exr_codec = "DWAA"; s_.color_mode = "RGB"; hd.save_render(fe, scene=t); D.scenes.remove(t)
nw = D.images.load(fe); nw.colorspace_settings.name = hd.colorspace_settings.name; hd.user_remap(nw); D.images.remove(hd) if hd.users == 0 else None
bpy.context.window.scene = S; bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v18_work.blend"))
else: bpy.ops.file.pack_all(); f = os.path.join(ROOT, "v18", "miss_alma_boat_v18.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.1f" % (os.path.getsize(f) / 1e6))
print("DONE v18 %.0fs" % (time.time() - T0))
