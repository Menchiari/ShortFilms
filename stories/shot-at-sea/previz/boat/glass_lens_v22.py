"""Dirty windows and the vintage Canon FD look for Miss Alma v22 (Leonard, 2026-12-28: "And the dirty windows...", "And the vintage
Canon FD lens effects"). Run by cockpit_v22.py before it saves; needs its helpers (O, D, C, P, ft, F, rn, mn, obj, mat, lathe).
Glass: every pane has its distance to the frame (edge) and its own flat coordinates (gu, gv in feet). One dial: node "DIRT" in v22_dirty_glass.
Lens: node group FD_LENS in every scene's compositor, one dial each: Glow, Veil, Fringe, Warmth, Corner. Real part: f-stop and iris on the camera."""
import numpy as np
# ---------------- the glass ----------------
G = D.materials.new("v22_dirty_glass"); G.use_nodes = True; nt = G.node_tree; N, K = nt.nodes, nt.links; N.clear()
def nd(t, **kw):
    n = N.new(t); [setattr(n, k, v) for k, v in kw.items()]; return n
def ma(op, a, b=None, c=None):
    n = nd("ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b, c)):
        if v is not None: (K.new(v, n.inputs[i]) if hasattr(v, "links") else setattr(n.inputs[i], "default_value", v))
    return n.outputs[0]
def at(n): return nd("ShaderNodeAttribute", attribute_name=n).outputs["Fac"]
def mr(v, a, b, lo=0., hi=1., t="SMOOTHSTEP"):
    n = nd("ShaderNodeMapRange", interpolation_type=t); K.new(v, n.inputs["Value"])
    for k, x in (("From Min", a), ("From Max", b), ("To Min", lo), ("To Max", hi)): n.inputs[k].default_value = x
    return n.outputs[0]
def co(sx, sy): n = nd("ShaderNodeCombineXYZ"); K.new(ma("MULTIPLY", gu, sx), n.inputs[0]); K.new(ma("MULTIPLY", gv, sy), n.inputs[1]); K.new(at("pane"), n.inputs[2]); return n.outputs[0]
def nz(v, s, d=6, r=.6, dist=0.): n = nd("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Roughness"].default_value = r; n.inputs["Distortion"].default_value = dist; K.new(v, n.inputs["Vector"]); return n.outputs["Fac"]
gu, gv, ed = at("gu"), at("gv"), at("edge"); flat = co(1, 1)
blot = nz(flat, 2.2, 7, .66, .4); fine = nz(flat, 34, 5, .7); runs = nz(co(16, .55), 1.7, 6, .62, .15)
rim = ma("MULTIPLY", mr(ma("ADD", ed, ma("MULTIPLY", ma("SUBTRACT", blot, .5), .55)), .62, 1.02), mr(fine, .30, .62, .45, 1.))                  # grime grown in from the frame
sill = ma("MULTIPLY", mr(ma("ADD", gv, ma("MULTIPLY", blot, .5)), -.35, -.80), mr(fine, .30, .66, .3, 1.))                                        # splash line along the bottom
streak = ma("MULTIPLY", mr(runs, .53, .70), mr(blot, .36, .62, .25, 1.)); film = mr(blot, .30, .78, .01, .11)
ax, ay = ma("SUBTRACT", gu, at("wipe")), ma("ADD", gv, 1.02); rad = ma("SQRT", ma("ADD", ma("MULTIPLY", ax, ax), ma("MULTIPLY", ay, ay)))       # where the wiper goes the film is thinner, and it leaves a ridge
arc = ma("MULTIPLY", mr(rad, .30, .36), mr(rad, 1.42, 1.36)); ridge = ma("MULTIPLY", ma("MULTIPLY", mr(rad, 1.33, 1.40), mr(rad, 1.50, 1.42)), mr(fine, .35, .6, .2, 1.)); rn_ = nd("ShaderNodeCombineXYZ"); K.new(ma("MULTIPLY", rad, 30.), rn_.inputs[0]); K.new(ma("MULTIPLY", gu, .7), rn_.inputs[1]); scr = mr(nz(rn_.outputs[0], 1.3, 3), .62, .72)
clean = ma("SUBTRACT", 1., ma("MULTIPLY", arc, .62)); body = ma("ADD", ma("MULTIPLY", ma("ADD", film, ma("MULTIPLY", streak, .24)), clean), ma("ADD", ma("MULTIPLY", ridge, .22), ma("MULTIPLY", ma("MULTIPLY", scr, arc), .07)))
vo = nd("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 17.; K.new(flat, vo.inputs["Vector"]); sp = nd("ShaderNodeSeparateColor"); K.new(vo.outputs["Color"], sp.inputs[0]); sz = ma("MULTIPLY", mr(sp.outputs[0], .45, 1., 0., .30, "LINEAR"), 1.); rg = ma("ABSOLUTE", ma("SUBTRACT", vo.outputs["Distance"], sz)); spots = ma("MULTIPLY", ma("MULTIPLY", mr(rg, .055, .012), mr(sp.outputs[0], .52, .56)), mr(blot, .38, .58, .25, 1.))          # dried spray: rings of salt
dial = nd("ShaderNodeValue", name="DIRT", label="DIRT, all windows"); dial.outputs[0].default_value = 1.
cov = ma("MINIMUM", ma("MULTIPLY", ma("ADD", ma("ADD", body, ma("MULTIPLY", rim, .74)), ma("ADD", ma("MULTIPLY", sill, .42), ma("MULTIPLY", spots, .34))), dial.outputs[0]), .93)
mixc = nd("ShaderNodeMix", data_type="RGBA"); K.new(ma("MAXIMUM", rim, sill), mixc.inputs[0]); mixc.inputs[6].default_value = (.60, .57, .48, 1); mixc.inputs[7].default_value = (.20, .165, .095, 1)
dif, tra, tr, gl, mdt, m2, m1, out = nd("ShaderNodeBsdfDiffuse"), nd("ShaderNodeBsdfTranslucent"), nd("ShaderNodeBsdfTransparent"), nd("ShaderNodeBsdfGlossy"), nd("ShaderNodeMixShader"), nd("ShaderNodeMixShader"), nd("ShaderNodeMixShader"), nd("ShaderNodeOutputMaterial")
K.new(mixc.outputs[2], dif.inputs[0]); K.new(mixc.outputs[2], tra.inputs[0]); mdt.inputs[0].default_value = .62; K.new(dif.outputs[0], mdt.inputs[1]); K.new(tra.outputs[0], mdt.inputs[2]); tr.inputs[0].default_value = (.90, .93, .88, 1); K.new(ma("ADD", .05, ma("MULTIPLY", blot, .10)), gl.inputs["Roughness"])
lw = nd("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; ge = nd("ShaderNodeNewGeometry"); fr = ma("MULTIPLY", lw.outputs["Fresnel"], ma("SUBTRACT", 1., ge.outputs["Backfacing"])); K.new(fr, m2.inputs[0]); K.new(tr.outputs[0], m2.inputs[1]); K.new(gl.outputs[0], m2.inputs[2]); K.new(cov, m1.inputs[0]); K.new(m2.outputs[0], m1.inputs[1]); K.new(mdt.outputs[0], m1.inputs[2]); K.new(m1.outputs[0], out.inputs["Surface"])
WET = D.materials.new("v22_water_drop"); WET.use_nodes = True; w = WET.node_tree; b = w.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.; b.inputs["Roughness"].default_value = .02; b.inputs["IOR"].default_value = 1.33; b.inputs["Base Color"].default_value = (.93, .95, .92, 1)
DV, DF = [], []
for k in range(7):
    o = O["wh_glass_%d" % k]; o.data = o.data.copy(); me = o.data; me.materials.clear(); me.materials.append(G); X = [o.matrix_world @ v.co for v in me.vertices]; c = sum(X, Vector()) / len(X)
    ek = {}; [ek.__setitem__(e, ek.get(e, 0) + 1) for p in me.polygons for e in p.edge_keys]; bd = sorted({i for e, n in ek.items() if n == 1 for i in e}); segs = [(X[a], X[b]) for (a, b), n in ek.items() if n == 1]
    nn = sum((p.normal * p.area for p in me.polygons), Vector()).normalized(); s = Vector((0, 0, 1)).cross(nn).normalized(); u = nn.cross(s); tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); hw = max(abs((x - c).dot(s)) for x in X) / F; hh = max(abs((x - c).dot(u)) for x in X) / F
    if k in SMALL: sm = [P(*q) for q in SMALL[k]]; segs = [(sm[i], sm[(i + 1) % 120]) for i in range(120)]; c = sum(sm, Vector()) / 120; hw = max(abs((x - c).dot(s)) for x in sm) / F; hh = max(abs((x - c).dot(u)) for x in sm) / F
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); bm.to_mesh(me); bm.free()
    def dist(q): return min(((q - a) - (b - a) * max(0, min(1, (q - a).dot(b - a) / max(1e-9, (b - a).length_squared)))).length for a, b in segs) / F
    for nme, fn in (("gu", lambda q: (q - c).dot(s) / F), ("gv", lambda q: (q - c).dot(u) / F * .9 / hh), ("edge", lambda q: 1 - min(1, dist(q) / .62)), ("pane", lambda q: k * 7.3), ("wipe", lambda q: (-.55, .5, -.45, .2, .3, 9, 9)[k])):
        me.attributes.new(nme, "FLOAT", "POINT").data.foreach_set("value", [fn(o.matrix_world @ v.co) for v in me.vertices])
    for _ in range(230 if k < 3 else 70):                  # real drops, clinging outside, fewer where the wiper runs
        a, b_ = rn.uniform(-hw, hw), rn.uniform(-hh, hh); q = c + (s * a + u * b_) * F
        if mn.noise(Vector((a * 1.4 + k * 9, b_ * 1.4, 2))) < rn.uniform(-.5, .45): continue
        h = tree.ray_cast(q + nn * .4, -nn)
        if not h[0] or dist(h[0]) < .02: continue
        r = min(.030, .0055 + rn.expovariate(1 / .0055)); ln = rn.choice((1, 1.1, 1.3, 1.7)) if r > .010 else 1; b0 = len(DV); p0 = h[0] - nn * .0012
        for lat, hgt in ((1., 0.), (.80, .38), (.42, .60)): DV += [tuple(p0 - nn * (r * F * hgt) + (s * math.cos(TAU * j / 8) + u * math.sin(TAU * j / 8) * (ln if math.sin(TAU * j / 8) > 0 else 1.)) * r * F * lat * (1 + .10 * mn.noise(Vector((j, b0, 0))))) for j in range(8)]
        DV.append(tuple(p0 - nn * (r * F * .66))); DF += [(b0 + l * 8 + j, b0 + l * 8 + (j + 1) % 8, b0 + (l + 1) * 8 + (j + 1) % 8, b0 + (l + 1) * 8 + j) for l in range(2) for j in range(8)] + [(b0 + 16 + j, b0 + 16 + (j + 1) % 8, b0 + 24) for j in range(8)] + [tuple(b0 + 7 - j for j in range(8))]
me = D.meshes.new("v22_window_drops"); me.from_pydata([tuple(round(x, 5) for x in v) for v in DV], [], DF); me.materials.append(WET); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = O.new("v22_window_drops", me); C.objects.link(o); o.visible_shadow = False; print("DROPS", len(DV) // 25)

# ---------------- the lens ----------------
def fd_group():
    g = D.node_groups.new("FD_LENS", "CompositorNodeTree"); I = g.interface; I.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor"); I.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    for n, v in (("Glow", .20), ("Veil", .006), ("Halation", .07), ("Warmth", .30), ("Corner", .80)): s = I.new_socket(n, in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = v; s.min_value, s.max_value = 0, 1
    N, L = g.nodes, g.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    def n(t, **k): q = N.new("CompositorNode" + t); [setattr(q, a, b) for a, b in k.items()]; return q
    def mx(mode, fac, a, b):
        q = n("MixRGB", blend_type=mode)
        for i, v in enumerate((fac, a, b)): L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v)
        return q.outputs[0]
    im = gi.outputs["Image"]; soft = n("Blur", filter_type="GAUSS", use_relative=True, factor_x=.75, factor_y=.75, aspect_correction="Y"); L.new(im, soft.inputs[0]); wide = n("Blur", filter_type="FAST_GAUSS", use_relative=True, factor_x=9, factor_y=9, aspect_correction="Y"); L.new(im, wide.inputs[0])
    a = mx("MIX", gi.outputs["Glow"], im, mx("LIGHTEN", 1., im, soft.outputs[0]))                                    # under-corrected spherical aberration wide open: a sharp core with a soft skirt of light
    a = mx("ADD", gi.outputs["Veil"], a, mx("MULTIPLY", 1., wide.outputs[0], (1., .93, .80, 1)))                       # old coatings: bright windows lift the blacks
    th = n("Glare", glare_type="FOG_GLOW", quality="MEDIUM", mix=1., threshold=1.0, size=7); L.new(im, th.inputs[0]); a = mx("ADD", gi.outputs["Halation"], a, mx("MULTIPLY", 1., th.outputs[0], (1., .42, .20, 1)))
    a = mx("MULTIPLY", gi.outputs["Warmth"], a, (1.05, .995, .90, 1)); e = n("EllipseMask", mask_width=.86, mask_height=.86 * .5); eb = n("Blur", filter_type="FAST_GAUSS", use_relative=True, factor_x=24, factor_y=24, aspect_correction="NONE"); L.new(e.outputs[0], eb.inputs[0]); r = n("MapRange"); [setattr(r.inputs[i], "default_value", v) for i, v in ((1, 0), (2, 1), (3, .50), (4, 1.))]; L.new(eb.outputs[0], r.inputs[0])
    inv = n("Invert"); L.new(eb.outputs[0], inv.inputs[1]); cs = n("Blur", filter_type="GAUSS", use_relative=True, factor_x=.45, factor_y=.45, aspect_correction="Y"); L.new(a, cs.inputs[0]); a = mx("MIX", inv.outputs[0], a, cs.outputs[0]); a = mx("MULTIPLY", gi.outputs["Corner"], a, r.outputs[0]); L.new(a, go.inputs[0]); return g      # corners go soft and darker
FD = fd_group()
for s in D.scenes:
    if s.name == "UNDERWATER" or not s.node_tree: continue
    N_, L_ = s.node_tree.nodes, s.node_tree.links; q = N_.new("CompositorNodeGroup"); q.node_tree = FD; q.name = q.label = "CANON FD LENS"; q.width = 220; g = N_["GRADE"]; src = N_["Lens Distortion"].outputs[0]; L_.new(src, q.inputs[0]); L_.new(q.outputs[0], g.inputs["Image"]); N_["Lens Distortion"].inputs["Distortion"].default_value = .013; N_["Lens Distortion"].inputs["Dispersion"].default_value = .0075; N_["Mix.001"].inputs[0].default_value = .11
cd.dof.aperture_blades = 8; cd.dof.aperture_rotation = .2      # Canon FD: eight straight blades
