"""Miss Alma v10 dressing: opens v10base (build_boat_v10.py), puts the painted plates (make_plates_v10.py) on the hull,
house, transom and decks, sets fittings, repairs and twenty years of gear, lights and renders.
Built on dress_v9.py; the interiors are dressed exactly as in v9.
Run: blender -b v10base/miss_alma_boat_v10base.blend -P dress_v10.py -- <boat_dir> [samples] all [nosave]   (nosave: unpacked _local/v10_work.blend only)
Then render: render_v10.py
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
ROOT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 64
ONLY = argv[2] if len(argv) > 2 and argv[2] != "all" else None
NOSAVE = "nosave" in argv
sys.path.insert(0, ROOT)
from boat_layout import *
OUT = os.path.join(ROOT, "v10"); os.makedirs(OUT, exist_ok=True)
TEX, PROPS = os.path.join(ROOT, "textures"), os.path.join(ROOT, "props")
F = 0.3048
D, S = bpy.data, bpy.context.scene


def P(x, y, z):
    return Vector(((x - 24.0) * F, y * F, z * F))


# ---------------- 1. materials ----------------
def tex_chain(nt, file, size_ft, rough=0.8, tint=None, metal=0.0, bump=0.3, grime=0.5):
    """box-projected tileable texture into node tree nt; returns the BSDF output socket.
    grime darkens corners and contact edges (ambient occlusion), the way dirt collects in a real cabin."""
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Metallic"].default_value = metal
    path = os.path.join(TEX, file)
    if not os.path.exists(path):
        print("TEXTURE MISSING", file); b.inputs["Base Color"].default_value = (*(tint or (0.6, 0.6, 0.6)), 1)
        return b.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (size_ft * F),) * 3
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True)
    t.projection = "BOX"; t.projection_blend = 0.25
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    col = t.outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0; mix.inputs["B"].default_value = (*tint, 1)
        nt.links.new(col, mix.inputs["A"]); col = mix.outputs["Result"]
    if grime > 0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.35
        g = nt.nodes.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"
        g.inputs["Factor"].default_value = grime
        nt.links.new(col, g.inputs["A"]); nt.links.new(ao.outputs["AO"], g.inputs["B"]); col = g.outputs["Result"]
    nt.links.new(col, b.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(t.outputs["Color"], bw.inputs["Color"])
    # roughness varies with the texture: dark stains and rust are duller than clean paint
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = min(1, rough + 0.2)
    rr.inputs["To Max"].default_value = max(0.05, rough - 0.2)
    nt.links.new(bw.outputs["Val"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump
    bu.inputs["Distance"].default_value = 0.003
    nt.links.new(bw.outputs["Val"], bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    return b.outputs[0]


PH = os.path.join(TEX, "polyhaven")


def streaks(nt, col, amount, rgb=(0.34, 0.16, 0.05), width_per_m=35.0, length_m=1.4):
    """vertical rust and water streaks (long in z, thin across): what 20 years of drips leave under every fitting"""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (width_per_m, width_per_m, 1.0 / length_m)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    big = nt.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 2.5      # streaks gather under fittings
    nt.links.new(geo.outputs["Position"], big.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeMapRange"); r1.inputs["From Min"].default_value = 0.50; r1.inputs["From Max"].default_value = 0.64
    nt.links.new(nz.outputs["Fac"], r1.inputs["Value"])
    r2 = nt.nodes.new("ShaderNodeMapRange"); r2.inputs["From Min"].default_value = 0.52; r2.inputs["From Max"].default_value = 0.66
    nt.links.new(big.outputs["Fac"], r2.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(r1.outputs["Result"], mm.inputs[0]); nt.links.new(r2.outputs["Result"], mm.inputs[1])
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY"; ma.inputs[1].default_value = amount
    nt.links.new(mm.outputs[0], ma.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["B"].default_value = (*[c * 1.4 for c in rgb], 1)
    nt.links.new(ma.outputs[0], mx.inputs["Factor"]); nt.links.new(col, mx.inputs["A"])
    return mx.outputs["Result"]


def waterline(nt, col):
    """dark scum band at the waterline and growth below it, fading up into the paint"""
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.12
    ad.inputs[2].default_value = -0.06
    nt.links.new(nz.outputs["Fac"], ad.inputs[0])
    zz = nt.nodes.new("ShaderNodeMath"); zz.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], zz.inputs[0]); nt.links.new(ad.outputs[0], zz.inputs[1])
    band = nt.nodes.new("ShaderNodeMapRange"); band.inputs["From Min"].default_value = 0.30; band.inputs["From Max"].default_value = 0.0
    nt.links.new(zz.outputs[0], band.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
    mx.inputs["B"].default_value = (0.06, 0.055, 0.03, 1)
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.85
    nt.links.new(band.outputs["Result"], fm.inputs[0]); nt.links.new(fm.outputs[0], mx.inputs["Factor"])
    nt.links.new(col, mx.inputs["A"])
    # painted boot-top stripe (dark green-black), crisp, a hand's width above the water
    bt = nt.nodes.new("ShaderNodeMapRange"); bt.interpolation_type = "STEPPED"; bt.inputs["Steps"].default_value = 1
    bt.inputs["From Min"].default_value = 0.36; bt.inputs["From Max"].default_value = 0.359
    nt.links.new(sep.outputs["Z"], bt.inputs["Value"])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs["B"].default_value = (0.02, 0.035, 0.03, 1)
    nt.links.new(bt.outputs["Result"], m2.inputs["Factor"]); nt.links.new(mx.outputs["Result"], m2.inputs["A"])
    return m2.outputs["Result"]


def ph_chain(nt, asset, size_ft, tint=None, grime=0.5, bump=1.0, rough_mul=1.0, rust=0.0, wl=False):
    """scanned Poly Haven PBR set (colour, roughness, normal), box-projected in world space; returns the BSDF output"""
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (size_ft * F),) * 3
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    # second copy only shifted: rotating or rescaling would turn planks diagonal or change their width
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1 / (size_ft * F),) * 3
    mp2.inputs["Location"].default_value = (0.37, 0.61, 0.19)
    nt.links.new(geo.outputs["Position"], mp2.inputs["Vector"])
    mk = nt.nodes.new("ShaderNodeTexNoise"); mk.inputs["Scale"].default_value = 0.35; mk.inputs["Detail"].default_value = 3
    nt.links.new(geo.outputs["Position"], mk.inputs["Vector"])
    mkr = nt.nodes.new("ShaderNodeMapRange"); mkr.inputs["From Min"].default_value = 0.45; mkr.inputs["From Max"].default_value = 0.55
    nt.links.new(mk.outputs["Fac"], mkr.inputs["Value"])

    class _T:                                     # stands in for one texture node: .outputs["Color"]
        def __init__(self, sock): self.outputs = {"Color": sock}

    def img(tag, colour):
        path = os.path.join(PH, asset, "%s_%s_s.jpg" % (asset, tag))   # packed copies: colour 2k, others 1k
        if not os.path.exists(path):
            return None
        outs = []
        for m_ in (mp, mp2):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True)
            if not colour:
                t.image.colorspace_settings.name = "Non-Color"
            t.projection = "BOX"; t.projection_blend = 0.2
            nt.links.new(m_.outputs["Vector"], t.inputs["Vector"]); outs.append(t.outputs["Color"])
        mx_ = nt.nodes.new("ShaderNodeMix"); mx_.data_type = "RGBA"
        nt.links.new(mkr.outputs["Result"], mx_.inputs["Factor"]); nt.links.new(outs[0], mx_.inputs["A"])
        nt.links.new(outs[1], mx_.inputs["B"]); return _T(mx_.outputs["Result"])
    d = img("diff", True); r = img("rough", False); n = img("nor", False)
    col = d.outputs["Color"]
    mv = nt.nodes.new("ShaderNodeTexNoise"); mv.inputs["Scale"].default_value = 0.8; mv.inputs["Detail"].default_value = 4
    nt.links.new(geo.outputs["Position"], mv.inputs["Vector"])
    mvr = nt.nodes.new("ShaderNodeMapRange"); mvr.inputs["To Min"].default_value = 0.8; mvr.inputs["To Max"].default_value = 1.12
    nt.links.new(mv.outputs["Fac"], mvr.inputs["Value"])
    mvm = nt.nodes.new("ShaderNodeMix"); mvm.data_type = "RGBA"; mvm.blend_type = "MULTIPLY"; mvm.inputs["Factor"].default_value = 1.0
    nt.links.new(col, mvm.inputs["A"]); nt.links.new(mvr.outputs["Result"], mvm.inputs["B"]); col = mvm.outputs["Result"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0; mix.inputs["B"].default_value = (*tint, 1)
        nt.links.new(col, mix.inputs["A"]); col = mix.outputs["Result"]
    if grime > 0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.35
        g = nt.nodes.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"
        g.inputs["Factor"].default_value = grime
        nt.links.new(col, g.inputs["A"]); nt.links.new(ao.outputs["AO"], g.inputs["B"]); col = g.outputs["Result"]
    if rust > 0:
        col = streaks(nt, col, rust)
    if wl:
        col = waterline(nt, col)
    nt.links.new(col, b.inputs["Base Color"])
    if r:
        rm = nt.nodes.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough_mul
        rm.use_clamp = True
        nt.links.new(r.outputs["Color"], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return b.outputs[0]


def ph_mat(name, asset, size_ft, **kw):
    m = D.materials.new("v9_" + name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    nt.links.new(ph_chain(nt, asset, size_ft, **kw), nt.nodes["Material Output"].inputs["Surface"])
    return m


def tex_mat(name, file, size_ft, rough=0.8, tint=None, metal=0.0, bump=0.3, grime=0.5):
    m = D.materials.new("v9_" + name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    nt.links.new(tex_chain(nt, file, size_ft, rough, tint, metal, bump, grime), nt.nodes["Material Output"].inputs["Surface"])
    return m


M = {   # scanned CC0 sets from Poly Haven (textures/polyhaven), tinted toward the frame 06 palette
    "deck": ph_mat("deck", "weathered_planks", 6.0, grime=0.4),
    "wall": ph_mat("cabin_wall", "distressed_painted_planks", 5.0, tint=(1.05, 1.0, 0.78), grime=0.7, rust=0.9),
    "ceiling": ph_mat("cabin_ceiling", "white_plaster_rough_01", 5.0, tint=(0.85, 0.82, 0.7), grime=0.7),
    "floor": ph_mat("cabin_floor", "old_wood_floor", 5.0, grime=0.6),
    "wood": ph_mat("wood_panel", "dark_wooden_planks", 5.0, grime=0.5),
    "vinyl": ph_mat("red_vinyl", "leather_red_02", 2.5, grime=0.5),
    "teal": ph_mat("teal_metal", "green_metal_rust", 4.0, tint=(0.75, 1.0, 1.0), grime=0.5),
    "whwall": ph_mat("wheelhouse_wall", "distressed_painted_planks", 5.0, tint=(1.25, 1.25, 1.2), grime=0.6, rust=0.6),
}
def hull_side_plate(nt, base_bsdf_out):
    """returns a shader: the reference hull strip, side-projected (u along the length, v from waterline to sheer),
    on the hull's port and starboard faces; elsewhere the tiled scan"""
    g = nt.nodes.new("ShaderNodeNewGeometry"); sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], sx.inputs[0])
    def math(op, a, b=None, clamp=False):
        n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
        for i_, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n_.inputs[i_].default_value = v
            else: nt.links.new(v, n_.inputs[i_])
        return n_.outputs[0]
    xft = math("ADD", math("DIVIDE", sx.outputs["X"], F), 24.0)          # feet from the bow
    zft = math("DIVIDE", sx.outputs["Z"], F)
    u = math("DIVIDE", math("SUBTRACT", xft, 0.0), 48.0, clamp=True)     # the strip runs from forward of the house to the transom
    sheer = math("MAXIMUM", math("SUBTRACT", 6.6, math("MULTIPLY", xft, 0.0786)), 4.4)
    v = math("DIVIDE", zft, sheer, clamp=True)
    cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u, cm.inputs[0]); nt.links.new(v, cm.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage"); t.extension = "EXTEND"
    t.image = D.images.load(os.path.join(ROOT, "textures", "decals", "hull_side_from_ref.jpg"), check_existing=True)
    nt.links.new(cm.outputs[0], t.inputs["Vector"])
    # transom: its own plate, u across the beam, v up to the sheer
    sn0 = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], sn0.inputs[0])
    ut = math("DIVIDE", math("ADD", math("DIVIDE", sx.outputs["Y"], F), 7.4), 14.8, clamp=True)
    vt = math("DIVIDE", zft, 4.4, clamp=True)
    cmt = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ut, cmt.inputs[0]); nt.links.new(vt, cmt.inputs[1])
    tt = nt.nodes.new("ShaderNodeTexImage"); tt.extension = "EXTEND"
    tt.image = D.images.load(os.path.join(ROOT, "textures", "decals", "transom_from_ref.jpg"), check_existing=True)
    nt.links.new(cmt.outputs[0], tt.inputs["Vector"])
    is_tr = math("MULTIPLY", math("GREATER_THAN", sn0.outputs["X"], 0.6), math("GREATER_THAN", xft, 47.0))
    cpick = nt.nodes.new("ShaderNodeMix"); cpick.data_type = "RGBA"; nt.links.new(is_tr, cpick.inputs["Factor"])
    nt.links.new(t.outputs["Color"], cpick.inputs["A"]); nt.links.new(tt.outputs["Color"], cpick.inputs["B"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = 1.0
    nt.links.new(cpick.outputs["Result"], hsv.inputs["Color"])
    b_ = nt.nodes.new("ShaderNodeBsdfPrincipled"); b_.inputs["Roughness"].default_value = 0.55
    nt.links.new(hsv.outputs["Color"], b_.inputs["Base Color"])
    nn = nt.nodes.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 60; nn.inputs["Detail"].default_value = 10
    bp_ = nt.nodes.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.15
    nt.links.new(nn.outputs["Fac"], bp_.inputs["Height"]); nt.links.new(bp_.outputs["Normal"], b_.inputs["Normal"])
    # side faces only, above the boot-top
    sn_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], sn_.inputs[0])
    side = math("GREATER_THAN", math("ABSOLUTE", sn_.outputs["Y"]), 0.3)
    above = math("GREATER_THAN", zft, 0.45)
    fac = math("MAXIMUM", math("MULTIPLY", math("MULTIPLY", side, above), math("LESS_THAN", xft, 47.9)), is_tr)
    fac = math("MULTIPLY", fac, math("LESS_THAN", zft, math("ADD", sheer, 0.05)))     # hull only, not the deckhouse
    mx_ = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fac, mx_.inputs[0])
    nt.links.new(base_bsdf_out, mx_.inputs[1]); nt.links.new(b_.outputs[0], mx_.inputs[2])
    return mx_.outputs[0]


PT = os.path.join(TEX, "painted_v10")


def painted(name, tex, vec, bump=0.5, dist=0.006, rough=None, tint=None, coat=0.0):
    """painted plate: colour, roughness and relief; vec(nt) returns the texture coordinate socket"""
    m = D.materials.new("v10_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; v = vec(nt)
    def im(tag, colour):
        f = os.path.join(PT, tex + tag + ".jpg")
        if not os.path.exists(f): return None
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(f, check_existing=True); t.extension = "EXTEND" if v[1] == "uv" else "REPEAT"
        if v[1] == "box": t.projection = "BOX"; t.projection_blend = 0.15
        if not colour: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(v[0], t.inputs["Vector"]); return t.outputs["Color"]
    c = im("", True); ro = im("_r", False); h = im("_h", False)
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (*tint, 1)
        nt.links.new(c, mx.inputs["A"]); c = mx.outputs["Result"]
    if v[1] == "box" and not tex.startswith("nonskid"):
        gg = nt.nodes.new("ShaderNodeNewGeometry")
        for sc_, lo_, hi_, col_ in (((5.5, 5.5, .35), .56, .80, (.42, .36, .27, 1)), ((9, 9, .5), .63, .72, (.36, .15, .05, 1))):
            mp_ = nt.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = sc_; nt.links.new(gg.outputs["Position"], mp_.inputs["Vector"])
            n_ = nt.nodes.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = 1; n_.inputs["Detail"].default_value = 9; n_.inputs["Roughness"].default_value = .68; nt.links.new(mp_.outputs["Vector"], n_.inputs["Vector"])
            mr_ = nt.nodes.new("ShaderNodeMapRange"); mr_.inputs["From Min"].default_value = lo_; mr_.inputs["From Max"].default_value = hi_; mr_.inputs["To Max"].default_value = .85; nt.links.new(n_.outputs["Fac"], mr_.inputs[0])
            sm = nt.nodes.new("ShaderNodeMix"); sm.data_type = "RGBA"; sm.blend_type = "MULTIPLY"; sm.inputs["B"].default_value = col_
            nt.links.new(mr_.outputs[0], sm.inputs["Factor"]); nt.links.new(c, sm.inputs["A"]); c = sm.outputs["Result"]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 6; ao.inputs["Distance"].default_value = 0.22      # dirt in every corner
    g = nt.nodes.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs["Factor"].default_value = 0.65
    nt.links.new(c, g.inputs["A"]); nt.links.new(ao.outputs["AO"], g.inputs["B"]); nt.links.new(g.outputs["Result"], b.inputs["Base Color"])
    if ro: nt.links.new(ro, b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough or 0.6
    if h:
        bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = dist
        nt.links.new(h, bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m


def by_uv(nt):
    n = nt.nodes.new("ShaderNodeUVMap"); n.uv_map = "plate"; return n.outputs["UV"], "uv"


def by_box(w_ft, h_ft, off=(0, 0, 0)):
    def f(nt):
        g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / (w_ft * F), 1 / (w_ft * F), 1 / (h_ft * F)); mp.inputs["Location"].default_value = off
        nt.links.new(g.outputs["Position"], mp.inputs["Vector"]); return mp.outputs["Vector"], "box"
    return f


def plate_uv(o, fn):
    """UV map 'plate' from fn(x, y, z in feet) -> (u, v)"""
    me = o.data; uv = me.uv_layers.new(name="plate"); mw = o.matrix_world
    for lp in me.loops:
        p = mw @ me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = fn(p.x / F + 24, p.y / F, p.z / F)


PM = {n: painted(n, n, by_uv) for n in ("hull_port", "hull_stbd", "house_port", "house_stbd", "house_aft", "transom")}
for n in ("lining_a", "lining_b"): PM[n] = painted(n, n, by_uv, tint=(.88, .86, .72), bump=.8)
PM["sole"] = painted("cockpit_sole", "sole_1", by_uv, bump=0.8, dist=0.008, rough=0.72)
PM["nonskid"] = painted("nonskid", "nonskid_1", by_box(16, 16), bump=0.7, rough=0.85)
PM["roof"] = painted("roof_paint", "nonskid_2", by_box(17, 17, (.13, .4, 0)), bump=0.7, rough=0.85)
PM["paint"] = painted("paint", "house_2", by_box(15, 6.6, (.21, .37, .12)), rough=0.5)
PM["paint2"] = painted("paint_b", "house_3", by_box(13, 5.8, (.57, .11, .41)), rough=0.5)


def hull_with_inside():
    m = D.materials.new("v9_hull_and_cabin"); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    outside = ph_chain(nt, "painted_plaster_wall", 8.0, tint=(1.3, 1.27, 1.15), grime=0.35, bump=0.4, rough_mul=0.7,
                       rust=2.4, wl=True)
    outside = hull_side_plate(nt, outside)
    inside = ph_chain(nt, "distressed_painted_planks", 5.0, tint=(1.05, 1.0, 0.78), grime=0.7, rust=0.9)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (P(20.6, 0, 0).x, 0.0, 1.8 * F * 3.3)
    nt.links.new(geo.outputs["Position"], sub.inputs[0])
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    nt.links.new(sub.outputs[0], dot.inputs[0]); nt.links.new(geo.outputs["Normal"], dot.inputs[1])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs["Value"], lt.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    def rng(sock, lo, hi):
        a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "GREATER_THAN"; a1.inputs[1].default_value = lo
        a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "LESS_THAN"; a2.inputs[1].default_value = hi
        nt.links.new(sock, a1.inputs[0]); nt.links.new(sock, a2.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(a1.outputs[0], mm.inputs[0]); nt.links.new(a2.outputs[0], mm.inputs[1]); return mm.outputs[0]
    fac = lt.outputs[0]
    for sock, lo, hi in ((sep.outputs["X"], P(12.5, 0, 0).x, P(28.7, 0, 0).x), (sep.outputs["Z"], 2.2 * F, 9.2 * F)):
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(fac, mm.inputs[0]); nt.links.new(rng(sock, lo, hi), mm.inputs[1]); fac = mm.outputs[0]
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fac, mx.inputs[0])
    nt.links.new(outside, mx.inputs[1]); nt.links.new(inside, mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


M["hull"] = hull_with_inside()
glass = D.materials.new("v8_glass"); glass.use_nodes = True
gn = glass.node_tree; gn.nodes.remove(gn.nodes["Principled BSDF"])
tr = gn.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.8, 0.85, 0.83, 1)
gl_ = gn.nodes.new("ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = 0.08
fr_ = gn.nodes.new("ShaderNodeLayerWeight"); fr_.inputs["Blend"].default_value = 0.35       # more mirror at grazing angles
sn = gn.nodes.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 45; sn.inputs["Detail"].default_value = 8
salt = gn.nodes.new("ShaderNodeMapRange"); salt.inputs["From Min"].default_value = 0.45; salt.inputs["From Max"].default_value = 0.75
salt.inputs["To Max"].default_value = 0.04
gn.links.new(sn.outputs["Fac"], salt.inputs["Value"])
haze = gn.nodes.new("ShaderNodeBsdfDiffuse"); haze.inputs["Color"].default_value = (0.7, 0.7, 0.66, 1)
m1 = gn.nodes.new("ShaderNodeMixShader"); gn.links.new(fr_.outputs["Fresnel"], m1.inputs[0])
gn.links.new(tr.outputs[0], m1.inputs[1]); gn.links.new(gl_.outputs[0], m1.inputs[2])
m2 = gn.nodes.new("ShaderNodeMixShader"); gn.links.new(salt.outputs["Result"], m2.inputs[0])
gn.links.new(m1.outputs[0], m2.inputs[1]); gn.links.new(haze.outputs[0], m2.inputs[2])
gn.links.new(m2.outputs[0], gn.nodes["Material Output"].inputs["Surface"])
metal = D.materials.new("v8_metal"); metal.use_nodes = True
mb = metal.node_tree.nodes["Principled BSDF"]
mb.inputs["Metallic"].default_value = 1.0; mb.inputs["Base Color"].default_value = (0.22, 0.22, 0.21, 1)
mn = metal.node_tree.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 40.0
mr = metal.node_tree.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.25; mr.inputs["To Max"].default_value = 0.6
metal.node_tree.links.new(mn.outputs["Fac"], mr.inputs["Value"]); metal.node_tree.links.new(mr.outputs["Result"], mb.inputs["Roughness"])
day = D.materials.new("v8_daylight"); day.use_nodes = True
dn = day.node_tree; dn.nodes.remove(dn.nodes["Principled BSDF"])
em = dn.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.97, 0.9, 1); em.inputs["Strength"].default_value = 6.0
dn.links.new(em.outputs[0], dn.nodes["Material Output"].inputs["Surface"])

BY_COLOUR = {   # v7 colour tuple (as written in the material name) -> v8 material
    "(0.86, 0.84, 0.78)": "hull", "(0.9, 0.89, 0.85)": "hull", "(0.72, 0.62, 0.46)": "deck",
    "(0.78, 0.74, 0.6)": "wall", "(0.72, 0.68, 0.52)": "wall", "(0.5, 0.36, 0.22)": "wood",
    "(0.42, 0.28, 0.16)": "wood", "(0.35, 0.22, 0.12)": "wood", "(0.45, 0.3, 0.16)": "floor",
    "(0.55, 0.08, 0.07)": "vinyl", "(0.2, 0.32, 0.3)": "teal",
    "(0.85, 0.83, 0.75)": "whwall", "(0.85, 0.85, 0.82)": "whwall", "(0.85, 0.85, 0.8)": "whwall",
    "(0.35, 0.3, 0.25)": "vinyl", "(0.82, 0.8, 0.72)": "whwall", "(0.6, 0.55, 0.45)": "deck",
}
for o in D.objects:
    if o.type != "MESH" or not o.data.materials:
        continue
    for i, ms in enumerate(o.data.materials):
        if ms is None:
            continue
        n = ms.name
        if "(0.06, 0.09, 0.12)" in n or n.startswith(("glass", "portglass")):
            o.data.materials[i] = glass; continue
        if n.startswith("i_portlight") or "(1.0, 0.98, 0.9)" in n:
            o.data.materials[i] = day; continue
        if "(0.7, 0.72, 0.74)" in n:
            o.data.materials[i] = metal; continue
        key = next((k for k in BY_COLOUR if k in n), None)
        if key:
            mk = BY_COLOUR[key]
            if o.name.startswith("i_") and mk == "deck":
                mk = "floor"
            if o.name.startswith("i_") and o.location.x / F + 24 < 17.6 and mk == "wall":
                mk = "whwall"                       # wheelhouse forward of the bulkhead: dirty white paint (frame 16)
            o.data.materials[i] = M[mk]
# the inside of the deckhouse roof reads as cabin ceiling: give the roof's underside the ceiling texture is not
# possible per face without UVs, so a thin ceiling liner is added under the roof inside the salon and wheelhouse
bpy.ops.mesh.primitive_cube_add(size=1)
c = bpy.context.object; c.name = "v8_ceiling"
c.location = P((12.9 + 28.4) / 2, 0, 8.86); c.scale = Vector((15.4, 11.6, 0.02)) * F
c.data.materials.append(M["ceiling"])
c2 = c.copy(); c2.data = c.data.copy(); S.collection.objects.link(c2); c2.location = P(8.8, 0, 6.05)
c2.scale = Vector((7.4, 11.0, 0.02)) * F                          # forward cabin below
c2.name = "v8_ceiling_fwd"


ring = D.materials.new("v9_port_ring"); ring.use_nodes = True
rb = ring.node_tree.nodes["Principled BSDF"]; rb.inputs["Base Color"].default_value = (0.16, 0.11, 0.06, 1)
rb.inputs["Metallic"].default_value = 1.0; rb.inputs["Roughness"].default_value = 0.4
for o in D.objects:
    if o.name.startswith("i_portring"):
        o.data.materials.clear(); o.data.materials.append(ring)

def gbox(name, lo, hi, mat):
    lo, hi = P(*lo), P(*hi); c = (lo + hi) / 2; h = (hi - lo) / 2; me = D.meshes.new(name)
    me.from_pydata([(a * h.x, b * h.y, d * h.z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.update()
    o = D.objects.new(name, me); S.collection.objects.link(o); o.location = c; me.materials.append(mat); return o


def gcyl(name, p0, p1, r_ft, mat, verts=16):
    a, b = P(*p0), P(*p1); d = b - a; n = verts; r = r_ft * F; h = d.length / 2; me = D.meshes.new(name)
    v_ = [(math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, z_) for z_ in (-h, h) for k in range(n)]
    me.from_pydata(v_, [], [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))]); me.update()
    o = D.objects.new(name, me); S.collection.objects.link(o); o.location = (a + b) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); me.materials.append(mat); return o


# exterior porthole surrounds: cast bronze ring standing proud of the wall, a flat outer flange and its bolts
def ring_torus(name, x, y, z, R_ft, r_ft, flat=1.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_ft * F, minor_radius=r_ft * F, major_segments=48, minor_segments=12)
    o = bpy.context.object; o.name = name; o.location = P(x, y, z); o.rotation_euler = (math.radians(90), 0, 0)
    o.scale = (1, 1, flat); bpy.ops.object.shade_smooth(); o.data.materials.append(ring); return o


for (x, z, r, yw) in ((21.9, 7.3, 0.55, 6.12), (26.6, 7.3, 0.55, 6.12)):
    for sd in (1, -1):
        ring_torus("v9_port_lip", x, sd * (yw + 0.05), z, r + 0.07, 0.085)
        ring_torus("v9_port_flange", x, sd * (yw + 0.015), z, r + 0.24, 0.12, flat=0.3)
        for k in range(8):
            a_ = k * math.pi / 4 + math.pi / 8
            gcyl("v9_port_bolt", (x + (r + 0.27) * math.cos(a_), sd * yw, z + (r + 0.27) * math.sin(a_)),
                 (x + (r + 0.27) * math.cos(a_), sd * (yw + 0.07), z + (r + 0.27) * math.sin(a_)), 0.035, ring, 8)

def surf(x, z, side):
    """point and outward normal on the hull at station x, height z (metres)"""
    e = 0.05; p = P(x, side * hy(x, z), z); a = P(x + e, side * hy(x + e, z), z) - p; b = P(x, side * hy(x, z + e), z + e) - p
    n = a.cross(b).normalized(); return p, (n if n.y * side > 0 else -n)


def on_hull(o, x, z, side, lift=0.0):
    """stand an object modelled in its local XY plane (Z out) on the hull skin, its Y axis up"""
    p, n = surf(x, z, side); up = (Vector((0, 0, 1)) - n * n.z).normalized(); rt = up.cross(n)
    o.matrix_world = Matrix.Translation(p + n * lift * F) @ Matrix((rt, up, n)).transposed().to_4x4(); return o


def raw_torus(name, R, r_, m, sx=1.0, sy=1.0, sz=1.0, seg=40):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * F, minor_radius=r_ * F, major_segments=seg, minor_segments=10); o = bpy.context.object; o.name = name
    for v in o.data.vertices: v.co = (v.co.x * sx, v.co.y * sy, v.co.z * sz)
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o


def raw_disc(name, r_, h_, m, sx=1.0, sy=1.0, seg=32):
    me = D.meshes.new(name); n = seg; rr, hh = r_ * F, h_ * F / 2
    v_ = [(math.cos(2 * math.pi * k / n) * rr * sx, math.sin(2 * math.pi * k / n) * rr * sy, z_) for z_ in (-hh, hh) for k in range(n)]
    me.from_pydata(v_, [], [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])
    o = D.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m); return o


def flat_mat(name, rgb, rough=0.6, metal_=0.0, rust=0.0):
    m = D.materials.new("v10_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal_; g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = 0.7; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position, e[1].position = 0.56 - rust * .22, 0.62 - rust * .12
    e[0].color = (*rgb, 1); e[1].color = (0.13, 0.05, 0.02, 1) if rust else (*[c * .6 for c in rgb], 1)
    nt.links.new(n.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    mr_ = nt.nodes.new("ShaderNodeMapRange"); mr_.inputs["To Min"].default_value = max(.05, rough - .2); mr_.inputs["To Max"].default_value = min(1, rough + .25)
    nt.links.new(n.outputs["Fac"], mr_.inputs[0]); nt.links.new(mr_.outputs[0], b.inputs["Roughness"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .25; bu.inputs["Distance"].default_value = .004
    nt.links.new(n.outputs["Fac"], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"]); return m


hole = flat_mat("hole", (0.008, 0.007, 0.006), 0.9); steel_rust = flat_mat("rusty_steel", (0.20, 0.19, 0.17), 0.6, 0.6, rust=1.0)
galv = flat_mat("pipe_worn", (0.30, 0.30, 0.28), 0.42, 0.85, rust=0.35); gold_m = flat_mat("reel_gold", (0.40, 0.25, 0.07), 0.34, 1.0, rust=.2)
rubber = flat_mat("rubber", (0.02, 0.02, 0.02), 0.7); lead_m = flat_mat("lead_patch", (0.33, 0.33, 0.34), 0.55, 0.5)
canvas_m = ph_mat("canvas", "white_plaster_rough_01", 6.0, tint=(0.62, 0.60, 0.50), grime=0.4, rust=0.5)
ply_m = ph_mat("ply_patch", "distressed_painted_planks", 6.0, tint=(1.2, 1.15, 1.0), grime=0.5, rust=0.8)
for o in D.objects:
    if o.name.startswith("port_ring"): o.hide_render = o.hide_viewport = True      # solid placeholder disc in front of the glass
for side in (1, -1):
    for x in (21.9, 26.6):                                # dark cabin behind the salon ports (the liner is not cut there)
        gcyl("v10_port_night", (x, side * 5.93, 7.3), (x, side * 5.90, 7.3), .56, hole, 32)
    for k, (x, z, r) in enumerate(PORTS):                 # bronze ports in the flared topsides
        on_hull(raw_disc("v10_port_glass", r, .04, glass), x, z, side, .05); on_hull(raw_disc("v10_port_dark", r, .03, hole), x, z, side, .01)
        on_hull(raw_torus("v10_port_flange", r + .13, .13, ring, sz=.35), x, z, side, .02); on_hull(raw_torus("v10_port_lip", r + .03, .06, ring), x, z, side, .05)
        for q in range(8):
            a_ = q * math.pi / 4; b_ = raw_disc("v10_port_bolt", .035, .06, ring, seg=8); on_hull(b_, x, z, side, .07); b_.matrix_world = b_.matrix_world @ Matrix.Translation((math.cos(a_) * (r + .17) * F, math.sin(a_) * (r + .17) * F, 0))
    for k, x in enumerate(SCUPPERS):                      # flush oval scuppers, each with a bent bronze or rusted steel lip
        on_hull(raw_disc("v10_scupper_hole", .12, .03, hole, sx=2.3), x, SCUPPER_Z, side, .005); on_hull(raw_torus("v10_scupper_lip", .13, .035, steel_rust if k % 2 else ring, sx=2.25, sy=1.05), x, SCUPPER_Z, side, .01)
    for x, z in DISCHARGES[side]:
        on_hull(raw_disc("v10_thruhull_hole", .10, .1, hole), x, z, side, .02); on_hull(raw_torus("v10_thruhull", .12, .045, ring), x, z, side, .04)
    for x in CHOCKS:                                      # chocks where the lines leave the deck
        o = raw_torus("v10_chock", .16, .055, galv, sx=1.7); o.rotation_euler = (math.radians(90), 0, 0); o.location = P(x, side * (hb(x) - .18), zs(x) + .38)
for sd, xa, xb, za, zb, kind in REPAIRS:                  # bolted and screwed patches that follow the hull
    m_ = {"steel": steel_rust, "ply": ply_m, "lead": lead_m}[kind]; nx_, nz_ = 14, 8; v_, f_ = [], []; th = .05 if kind == "ply" else .03
    for lay in (0, th):
        for i in range(nx_ + 1):
            for j in range(nz_ + 1):
                x, z = xa + (xb - xa) * i / nx_, za + (zb - za) * j / nz_; cx_ = .06 * math.sin(i * 1.9) * (j in (0, nz_)); q, n = surf(x, z + cx_ * .4, sd)
                dd = sum(dp * math.exp(-((x - dx) ** 2 + (z - dz) ** 2) / (.5 * r_ * r_)) for s_, dx, dz, r_, dp in DENTS if s_ == sd); v_.append(q + n * (lay + .012 + random.Random(i * 31 + j).uniform(0, .01) - dd * .8) * F)
    n1 = (nx_ + 1) * (nz_ + 1); idx = lambda i, j: i * (nz_ + 1) + j
    for i in range(nx_):
        for j in range(nz_): f_.append([n1 + idx(i, j), n1 + idx(i + 1, j), n1 + idx(i + 1, j + 1), n1 + idx(i, j + 1)])
    rim = [idx(i, 0) for i in range(nx_)] + [idx(nx_, j) for j in range(nz_)] + [idx(i, nz_) for i in range(nx_, 0, -1)] + [idx(0, j) for j in range(nz_, 0, -1)]
    for a_, b_ in zip(rim, rim[1:] + rim[:1]): f_.append([a_, b_, n1 + b_, n1 + a_])
    me = D.meshes.new("v10_patch_" + kind); me.from_pydata([tuple(q) for q in v_], [], f_); me.validate(); o = D.objects.new(me.name, me); S.collection.objects.link(o); me.materials.append(m_)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for q in range(18):
        t = q / 18 * 4; x, z = ((xa + (xb - xa) * (t % 1), za + .07) if t < 1 else (xb - .07, za + (zb - za) * (t % 1)) if t < 2 else (xb - (xb - xa) * (t % 1), zb - .07) if t < 3 else (xa + .07, zb - (zb - za) * (t % 1)))
        on_hull(raw_disc("v10_patch_bolt", .035, .05, steel_rust, seg=8), x, z, sd, th + .03)

paint_dark = ph_mat("trim_paint", "distressed_painted_planks", 3.0, tint=(0.62, 0.58, 0.42), grime=0.8, rust=0.5)
for rg in [o for o in D.objects if o.name.startswith("i_portring")]:
    c = rg.matrix_world.translation; r = max(rg.dimensions.x, rg.dimensions.z) / 2 / F
    side = 1 if c.y > 0 else -1; cx, cy, cz = c.x / F + 24, c.y / F, c.z / F
    gbox(rg.name.replace("ring", "plate"), (cx - r - 0.35, cy - side * 0.02, cz - r - 0.3),
         (cx + r + 0.35, cy + side * 0.04, cz + r + 0.3), paint_dark)
    for k, ang in enumerate((40, 140, 220, 320)):      # brass dogs that clamp the glass
        a = math.radians(ang); dx, dz = math.cos(a) * (r + 0.12), math.sin(a) * (r + 0.12)
        gcyl("%s_dog%d" % (rg.name, k), (cx + dx, cy, cz + dz), (cx + dx, cy - side * 0.22, cz + dz), 0.05, ring, 10)
# conduits and cable runs along the salon ceiling, one dropping to the electrical box
for y, r in ((5.45, 0.07), (5.25, 0.045), (-5.4, 0.06)):
    gcyl("v9_conduit_%s" % y, (17.8, y, 8.62), (28.4, y, 8.62), r, metal)
gcyl("v9_conduit_drop", (18.3, 5.45, 8.62), (18.3, 5.45, 6.8), 0.05, metal)
gcyl("v9_cable_drop", (21.15, 5.7, 8.6), (21.15, 5.7, 6.3), 0.03, metal)
# baseboards where wall meets floor (dirt and wear collect here)
for name, lo, hi in (("v9_base_S", (17.8, 5.72, 2.3), (28.45, 5.86, 2.72)), ("v9_base_P", (17.8, -5.86, 2.3), (28.45, -5.72, 2.72)),
                     ("v9_base_A", (28.3, -5.8, 2.3), (28.45, 5.8, 2.72))):
    gbox(name, lo, hi, paint_dark)

# ---------------- plates on the exterior ----------------
gbox("v9_door_jamb", (17.75, 1.38, 1.8), (17.86, 1.74, 8.6), paint_dark)                         # covers the crack beside the wheelhouse door
gbox("house_riser", (28.0, -6.0, 1.25), (28.66, 6.0, 2.15), PM["paint2"])                       # the house stands on the sole, not above it
gbox("v10_doorstep", (28.66, -3.1, 1.28), (29.35, -.4, 1.78), ph_mat("step_wood", "weathered_planks", 5.0, tint=(.9, .85, .75), grime=.6))
teak_grey = ph_mat("teak_grey", "weathered_planks", 5.0, tint=(1.0, .93, .84), grime=0.6)
teak_oil = ph_mat("teak_worn", "dark_wooden_planks", 3.0, tint=(1.7, 1.45, 1.15), grime=0.6)
def setm(o, m): o.data.materials.clear(); o.data.materials.append(m)
h_ = D.objects["hull"]; bot = ph_mat("bottom_paint", "rusty_metal_02", 5.0, tint=(.55, .35, .3), grime=0.4)
plate_uv(h_, lambda x, y, z: (x / 48, max(0.002, min(.998, z / zs(x))))); h_.data.materials.clear()
for m_ in (PM["hull_port"], bot, PM["hull_stbd"]): h_.data.materials.append(m_)
for p in h_.data.polygons:
    if p.material_index != 1: p.material_index = 0 if p.center.y < 0 else 2
for o in [o for o in D.objects if o.type == "MESH"]:
    n = o.name
    if n.startswith("strake"): plate_uv(o, lambda x, y, z: (x / 48, max(.002, min(.998, z / zs(x))))); setm(o, PM["hull_port" if (o.data.vertices[0].co.y < 0) else "hull_stbd"])
    elif n == "transom": plate_uv(o, lambda x, y, z: ((y + 7.3) / 14.6, max(.002, min(.998, z / 4.4)))); setm(o, PM["transom"])
    elif n.startswith(("transomdoor",)): plate_uv(o, lambda x, y, z: ((y + 7.3) / 14.6, max(.002, min(.998, z / 4.4)))); setm(o, PM["transom"])
    elif n.startswith("cockpit"): plate_uv(o, lambda x, y, z: ((x - 28.6) / 19.4, (y + 7.2) / 14.4)); setm(o, PM["sole"])
    elif n.startswith(("foredeck", "sidedeck")): setm(o, PM["nonskid"])
    elif n == "roof": setm(o, PM["roof"])
    elif n.startswith(("trunk", "console", "bench", "radome", "louver", "roofbeam", "whip")): setm(o, PM["paint"])
    elif n.startswith(("fbwall", "hatch", "fishbox")): setm(o, PM["paint2"])
    elif n == "hardtop": setm(o, canvas_m)
    elif n.startswith(("gunwale", "rubrail", "toerail", "fbtrim", "housemould", "pulpit", "samson")) and not n.startswith("samsonpin"): setm(o, teak_oil if n.startswith(("fbtrim", "gunwale")) else teak_grey)
    elif n.startswith(("swimplat", "swimbearer")): setm(o, teak_grey)
    elif n.startswith(("rail", "rpost", "rflange", "bowrail", "bowpost", "ladder", "step", "ht", "grab", "roofpost", "outrigger", "rigbase", "rigstrut", "swimlad", "swimrung", "plexiframe", "plexipost")): setm(o, galv)
    elif n.startswith(("windlass", "anchorchain", "hinge", "latch", "samsonpin", "bracket")): setm(o, steel_rust)
    elif n.startswith("reel"): setm(o, gold_m)
    elif n.startswith(("wframe", "wiper", "rod", "exhaust", "roller", "doorgap", "fbwheel_rim", "panel")): setm(o, rubber)
o = D.objects["house"]; XW = lambda z: 11.0 + (z - 5.6) / 3.4 * 2.55; me = o.data; uv = me.uv_layers.new(name="plate"); me.materials.clear()
for m_ in (PM["house_port"], PM["house_stbd"], PM["house_aft"], PM["paint"], M["wall"], M["whwall"]): me.materials.append(m_)
for p in me.polygons:
    c_ = o.matrix_world @ p.center; x, y, z = c_.x / F + 24, c_.y / F, c_.z / F; nr = p.normal
    inside = abs(y) < 5.95 and x > XW(z) + .12 and x < 28.45 and 2.2 < z < 8.85
    k = (4 if x > 17.6 else 5) if inside else 2 if nr.x > .6 else (0 if y < 0 else 1) if abs(nr.y) > .3 else 3
    p.material_index = k
    for li in p.loop_indices:
        q = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co; X, Y, Z = q.x / F + 24, q.y / F, q.z / F
        uv.data[li].uv = ((Y + 6.2) / 12.4, (Z - 1.3) / 7.8) if k == 2 else ((X - 10.8) / 18, max(.002, (Z - 4.2) / 5.0))

# no sharp edges anywhere (Leonard): every boat mesh gets a small rounded bevel with hardened normals,
# so edges catch a highlight like real paint over a rounded corner
for o in D.objects:
    if o.type != "MESH" or o.name.startswith(("v8_sea", "prop_", "anchorchain", "v10_", "hull", "transom.", "htpost", "rail", "ladder", "reel", "rod", "whip", "outrigger")) or (o.parent and o.parent.name.startswith("prop_")):
        continue
    if not o.data.polygons:
        continue
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("round_edges", "BEVEL"); bv.width = 0.012; bv.segments = 3
    bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40); bv.harden_normals = True; bv.use_clamp_overlap = True

# cockpit: weathered teak cap rail, painted plank bulwarks with rust (aft deck plate, frames 07 and 08)
teak = ph_mat("teak_cap", "dark_wooden_planks", 3.0, tint=(1.15, 1.05, 0.9), grime=0.6)
bulw = ph_mat("bulwark", "distressed_painted_planks", 4.0, tint=(1.25, 1.22, 1.12), grime=0.7, rust=1.4)
for o in D.objects:
    if False:
        o.data.materials.clear(); o.data.materials.append(teak)
    if o.type == "MESH" and o.name.startswith(("lining",)):
        sd = 1 if sum((o.matrix_world @ Vector(c)).y for c in o.bound_box) > 0 else -1
        plate_uv(o, lambda x, y, z: (max(.002, min(.998, (x - 28.4) / 19.8 if x < 47.5 else .97 - (y + 7) / 60)), max(.002, min(.998, (z - 1.2) / 3.4))))
        o.data.materials.clear(); o.data.materials.append(PM["lining_a"])      # one mesh covers both sides
        if o.name == "lining":
            o.data.materials.append(PM["lining_b"])
            for q in o.data.polygons: q.material_index = 1 if (o.matrix_world @ q.center).y > 0 else 0
        elif sd > 0: o.data.materials[0] = PM["lining_b"]
# cleats on the cap rail and the boat's name on the transom (vinyl letters, worn)
for i, x in enumerate(CLEATS):
    for sd in (1, -1):
        y, z = sd * (hb(x) - .3), zs(x) + .15
        gbox("v9_cleat_base%d" % i, (x - 0.16, min(y - .09, y + .09), z), (x + 0.16, max(y - .09, y + .09), z + .05), galv)
        for q in (-.1, .1): gcyl("v9_cleat_leg", (x + q, y, z), (x + q, y, z + .17), .05, galv, 12)
        h0 = gcyl("v9_cleat_horn%d" % i, (x - .48, y, z + .19), (x + .48, y, z + .19), .055, galv, 14); h0.modifiers.new("rd", "BEVEL").width = .012
name_m = D.materials.new("v9_name_paint"); name_m.use_nodes = True
nb = name_m.node_tree.nodes["Principled BSDF"]; nb.inputs["Base Color"].default_value = (0.02, 0.025, 0.03, 1)
nb.inputs["Roughness"].default_value = 0.5
# ropes and lines: curves with a round profile, twisted-strand material (they drape and cross like real rope)
rope_m = D.materials.new("v9_rope"); rope_m.use_nodes = True; rn = rope_m.node_tree; rb2 = rn.nodes["Principled BSDF"]
rb2.inputs["Roughness"].default_value = 0.9
tc = rn.nodes.new("ShaderNodeTexCoord"); wv = rn.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"
wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = 60; wv.inputs["Distortion"].default_value = 2
rn.links.new(tc.outputs["UV"], wv.inputs["Vector"])
cr = rn.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.16, 0.13, 0.08, 1)
cr.color_ramp.elements[1].color = (0.42, 0.36, 0.25, 1)
rn.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); rn.links.new(cr.outputs["Color"], rb2.inputs["Base Color"])
bp = rn.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8
rn.links.new(wv.outputs["Fac"], bp.inputs["Height"]); rn.links.new(bp.outputs["Normal"], rb2.inputs["Normal"])


def rope(name, pts_ft, r_ft=0.04):
    cu = D.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r_ft * F; cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts_ft) - 1); sp.use_endpoint_u = True; sp.order_u = 3
    for p, q in zip(sp.points, pts_ft):
        v = P(*q); p.co = (v.x, v.y, v.z, 1)
    o = D.objects.new(name, cu); S.collection.objects.link(o); cu.materials.append(rope_m); return o


def coil(name, cx, cy, z, r0=0.45, r1=0.95, turns=7, r_ft=0.045, seed=0):
    import random
    rnd = random.Random(seed); pts = []
    n = turns * 14
    for i in range(n + 1):
        t = i / n; a = t * turns * 2 * math.pi; rr = r0 + (r1 - r0) * t + rnd.uniform(-0.03, 0.03)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z + r_ft + rnd.uniform(0, 0.02)))
    pts.append((cx + r1 + 0.6, cy + 0.9, z + r_ft)); pts.append((cx + r1 + 1.6, cy + 1.5, z + r_ft))   # loose tail
    return rope(name, pts, r_ft)


# window frames: dark anodised aluminium round every pane (v7 windows were bare holes)
alu = D.materials.new("v9_window_frame"); alu.use_nodes = True
ab = alu.node_tree.nodes["Principled BSDF"]; ab.inputs["Base Color"].default_value = (0.12, 0.12, 0.11, 1)
ab.inputs["Metallic"].default_value = 0.8; ab.inputs["Roughness"].default_value = 0.45
for g in [o for o in D.objects if o.type == "MESH" and o.name.startswith(("glass_s", "glass_aft", "glass_f", "glass_w"))]:
    bb = [g.matrix_world @ Vector(c) for c in g.bound_box]
    lo = Vector([min(p[i] for p in bb) for i in range(3)]) / F; hi = Vector([max(p[i] for p in bb) for i in range(3)]) / F
    lo.x += 24; hi.x += 24
    thin = min(range(3), key=lambda i: hi[i] - lo[i]); w = 0.12; d = 0.36
    a1, a2 = [i for i in range(3) if i != thin]
    for side in (0, 1):
        for along, across in ((a1, a2), (a2, a1)):
            l = lo.copy(); h = hi.copy()
            l[thin] -= d / 2; h[thin] += d / 2
            if side == 0:
                h[across] = lo[across] + w
            else:
                l[across] = hi[across] - w
            gbox("v9_frame_%s_%d%d" % (g.name, along, side), tuple(l), tuple(h), alu)
            # painted border outside the frame: a raised trim strip, darker cream, collects grime
            l2 = lo.copy(); h2 = hi.copy(); l2[thin] -= 0.28 / 2; h2[thin] += 0.28 / 2
            l2[along] -= 0.25; h2[along] += 0.25
            if side == 0:
                h2[across] = lo[across]; l2[across] = lo[across] - 0.25
            else:
                l2[across] = hi[across]; h2[across] = hi[across] + 0.25
            gbox("v9_border_%s_%d%d" % (g.name, along, side), tuple(l2), tuple(h2), paint_dark)
# fenders hung over the side on short lines (every working boat carries them)
fender_m = D.materials.new("v9_fender"); fender_m.use_nodes = True
fb = fender_m.node_tree.nodes["Principled BSDF"]; fb.inputs["Base Color"].default_value = (0.30, 0.29, 0.25, 1)
fb.inputs["Roughness"].default_value = 0.6
for i, x in enumerate((33.0, 40.0)):
    for side in (1, -1):
        f = gcyl("v9_fender_%d_%d" % (i, side), (x, side * (hy(x, 2.6) + .5), 1.9), (x + .05, side * (hy(x, 2.6) + .47), 3.4), 0.33, fender_m, 20)
        f.modifiers.new("round", "BEVEL").width = 0.09; f.modifiers["round"].segments = 5
        rope("v9_fender_line_%d_%d" % (i, side), [(x, side * (hy(x, 2.6) + .47), 3.4), (x, side * (hb(x) + .3), 4.1), (x + .05, side * (hb(x) + .1), zs(x) + .2), (x + 0.2, side * (hb(x) - .5), zs(x) + .18), (x + .2, side * (hb(x) - .8), zs(x) - .6)], 0.02)

decal_m = D.materials.new("v9_rust_decal"); decal_m.use_nodes = True; dn_ = decal_m.node_tree
db_ = dn_.nodes["Principled BSDF"]; db_.inputs["Base Color"].default_value = (0.26, 0.11, 0.03, 1); db_.inputs["Roughness"].default_value = 0.85
tc_ = dn_.nodes.new("ShaderNodeTexCoord"); sx_ = dn_.nodes.new("ShaderNodeSeparateXYZ"); dn_.links.new(tc_.outputs["UV"], sx_.inputs[0])
fade = dn_.nodes.new("ShaderNodeMapRange"); fade.inputs["From Min"].default_value = 0.0; fade.inputs["From Max"].default_value = 1.0
fade.inputs["To Min"].default_value = 0.0; fade.inputs["To Max"].default_value = 1.0
dn_.links.new(sx_.outputs["Y"], fade.inputs["Value"])                     # strongest at the top (the fitting), fading down
cen = dn_.nodes.new("ShaderNodeMath"); cen.operation = "PINGPONG"; cen.inputs[1].default_value = 0.5
dn_.links.new(sx_.outputs["X"], cen.inputs[0])                            # 0 at edges, 0.5 at centre
cw = dn_.nodes.new("ShaderNodeMapRange"); cw.inputs["From Min"].default_value = 0.05; cw.inputs["From Max"].default_value = 0.45
dn_.links.new(cen.outputs[0], cw.inputs["Value"])
nz_ = dn_.nodes.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 6; nz_.inputs["Detail"].default_value = 10
mp_ = dn_.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (8, 0.6, 1)
dn_.links.new(tc_.outputs["UV"], mp_.inputs["Vector"]); dn_.links.new(mp_.outputs["Vector"], nz_.inputs["Vector"])
nr = dn_.nodes.new("ShaderNodeMapRange"); nr.inputs["From Min"].default_value = 0.4; nr.inputs["From Max"].default_value = 0.65
dn_.links.new(nz_.outputs["Fac"], nr.inputs["Value"])
a1_ = dn_.nodes.new("ShaderNodeMath"); a1_.operation = "MULTIPLY"; dn_.links.new(fade.outputs["Result"], a1_.inputs[0])
dn_.links.new(cw.outputs["Result"], a1_.inputs[1])
a2_ = dn_.nodes.new("ShaderNodeMath"); a2_.operation = "MULTIPLY"; dn_.links.new(a1_.outputs[0], a2_.inputs[0])
dn_.links.new(nr.outputs["Result"], a2_.inputs[1])
dn_.links.new(a2_.outputs[0], db_.inputs["Alpha"])


DECALS = []
for f_ in ("rust_run_0", "rust_run_1", "rust_run_2", "rust_run_3", "grime_run_0", "grime_run_1"):
    dm_ = D.materials.new("v9_decal_" + f_); dm_.use_nodes = True; dn2 = dm_.node_tree
    db2 = dn2.nodes["Principled BSDF"]; db2.inputs["Roughness"].default_value = 0.8
    ti = dn2.nodes.new("ShaderNodeTexImage"); ti.extension = "CLIP"
    ti.image = D.images.load(os.path.join(ROOT, "textures", "decals", f_ + ".png"), check_existing=True)
    dn2.links.new(ti.outputs["Color"], db2.inputs["Base Color"])
    am_ = dn2.nodes.new("ShaderNodeMath"); am_.operation = "MULTIPLY"; am_.inputs[1].default_value = 0.5 if "grime" in f_ else 1.0
    dn2.links.new(ti.outputs["Alpha"], am_.inputs[0]); dn2.links.new(am_.outputs[0], db2.inputs["Alpha"])
    dm_.blend_method = "HASHED" if hasattr(dm_, "blend_method") else None
    DECALS.append(dm_)


def rust_decal(x, z, side, w=0.35, h=2.2, objs=("hull", "house"), kind=None):
    """a rust run below a fitting: a small plane on the actual surface found by ray cast from outside"""
    best = None
    for n in objs:
        ob = D.objects.get(n)
        if not ob:
            continue
        mi = ob.matrix_world.inverted()
        o_ = mi @ P(x, side * 14, z); d_ = (mi.to_3x3() @ Vector((0, -side, 0))).normalized()
        hit, loc, nor, _ = ob.ray_cast(o_, d_)
        if hit:
            wl_, wn = ob.matrix_world @ loc, (ob.matrix_world.to_3x3() @ nor).normalized()
            dist = (wl_ - P(x, side * 14, z)).length
            if best is None or dist < best[0]:
                best = (dist, wl_, wn)
    if not best:
        return
    _, loc, nor = best
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = "v9_rust_run"
    pl.scale = (w * F, h * F, 1); pl.rotation_euler = nor.to_track_quat("Z", "Y").to_euler()
    pl.location = loc + nor * 0.004 - Vector((0, 0, h * F / 2))
    pl.data.materials.append(kind if kind is not None else DECALS[_rr.randrange(4)])


o = D.objects.get("i_dcab")
if o:
    o.scale.x *= 1.0 / 1.4; o.location.x = P(27.85, 0, 0).x     # was x 25.4-26.8, covering the port at x 26.6
o = D.objects.get("i_papers")
if o:
    o.data.materials[0] = M["ceiling"]                          # stained paper instead of flat white

# ---------------- 2. props ----------------
def bbox(names):
    pts = []
    for n in names:
        o = D.objects.get(n)
        if o:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    if not pts:
        return None
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


PLACE_CACHE = {}


def place(glb, box, facing, anchor="floor", hide=(), fill=1.0, fit="all", front="+X"):
    """fit the mesh uniformly inside box (lo, hi in metres), front (+X) toward facing, then hide the v7 blocks.
    fit="z": match the box height (furniture with a known height); the footprint may then exceed the box by 25%."""
    path = os.path.join(PROPS, glb)
    if not os.path.exists(path):
        print("PROP MISSING", glb); return None
    for n in hide:
        o = D.objects.get(n)
        if o:
            o.hide_render = True; o.hide_viewport = True
    if glb in PLACE_CACHE:
        cp = {o: o.copy() for o, _ in PLACE_CACHE[glb]}
        for o in cp.values():
            if o.data: o.data = o.data.copy()             # own mesh: it is thinned to its own size below
        for o, mb in PLACE_CACHE[glb]:
            S.collection.objects.link(cp[o]); cp[o].parent = cp.get(o.parent); cp[o].matrix_basis = mb.copy()
        new = list(cp.values())
    else:
        before = set(D.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in D.objects if o not in before]
        PLACE_CACHE[glb] = [(o, o.matrix_basis.copy()) for o in new]
    root = D.objects.new("prop_" + os.path.splitext(os.path.basename(glb))[0].replace("prop_", ""), None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    yaw = math.atan2(facing.y, facing.x) + (math.pi / 2 if front == "-Y" else 0.0)   # Poly Haven models face -Y
    root.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mlo = Vector([min(p[i] for p in pts) for i in range(3)]); mhi = Vector([max(p[i] for p in pts) for i in range(3)])
    lo, hi = box
    ks = [(hi[i] - lo[i]) / max(mhi[i] - mlo[i], 1e-6) for i in range(3)]
    kz = None
    if fit == "z":            # known height, footprint may exceed the box by 25%
        k = min(ks[2], 1.25 * ks[0], 1.25 * ks[1])
    elif fit == "stretch":    # footprint fits the box, height stretched to the box (tables: longer legs)
        k = min(ks[0], ks[1]); kz = ks[2]
    else:                     # axes to fit, e.g. "yz" for a thin wheel whose depth the v7 block gets wrong
        k = min(ks["xyz".index(c)] for c in ("xyz" if fit == "all" else fit))
    k *= fill
    root.scale = (k, k, kz or k)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mlo = Vector([min(p[i] for p in pts) for i in range(3)]); mhi = Vector([max(p[i] for p in pts) for i in range(3)])
    tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    cur = Vector(((mlo.x + mhi.x) / 2, (mlo.y + mhi.y) / 2, 0))
    if anchor == "floor":
        tgt.z, cur.z = lo.z, mlo.z
    elif anchor == "top":
        tgt.z, cur.z = hi.z, mhi.z
    else:
        tgt.z, cur.z = (lo.z + hi.z) / 2, (mlo.z + mhi.z) / 2
    root.location += tgt - cur
    # lighter mesh for small props (keeps the .blend small): faces by final size
    size_ft = max(mhi[i] - mlo[i] for i in range(3)) / F
    target = 6000 if size_ft < 1.5 else 15000 if size_ft < 4 else 30000
    for o in meshes:
        n = len(o.data.polygons)
        if n > target * 1.1:
            md = o.modifiers.new("dec", "DECIMATE"); md.ratio = target / n
            bpy.context.view_layer.objects.active = o
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier="dec")
    print("PROP", glb, "scale %.3f" % k, "size %.1f ft" % size_ft)
    return root


def box_ft(lo, hi):
    return P(*lo), P(*hi)


IN_Y, OUT_Y, AFT, FWD = Vector((0, -1, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0))
# salon (frame 06 and 17)
place("prop_locker.glb", bbox(["i_locker"]), IN_Y, fit="z", hide=["i_locker"])
place("prop_galley_counter.glb", bbox(["i_cabS", "i_counterS", "i_sink", "i_faucet"]), IN_Y,
      hide=["i_cabS", "i_counterS", "i_sink", "i_faucet"])
place("prop_counter_items.glb", box_ft((21.3, 4.6, 5.3), (22.4, 5.7, 6.2)), IN_Y)
place("prop_shelf.glb", bbox(["i_shelves", "i_shelves2"]), IN_Y, anchor="center", hide=["i_shelves", "i_shelves2"])
place("prop_ceiling_lamp.glb", bbox(["i_lamp"]), IN_Y, anchor="top", hide=["i_lamp"])
place("prop_trash_bin.glb", bbox(["i_bin"]), IN_Y, fit="z", hide=["i_bin"])
place("prop_table.glb", bbox(["i_table", "i_tpost"]), IN_Y, fit="stretch", hide=["i_table", "i_tpost"])
tz = bbox(["i_table"])[1].z / F - 0.05
place("prop_receiver.glb", box_ft((19.6, -2.0, tz), (20.5, -1.2, tz + 1.1)), IN_Y, hide=["i_receiver"])
place("prop_sandwich_plate.glb", box_ft((20.5, -2.9, tz), (21.3, -2.0, tz + 0.5)), IN_Y, hide=["i_plate"])
place("prop_stove.glb", bbox(["i_stove", "i_stovetop"]), OUT_Y, fit="z", hide=["i_stove", "i_stovetop"])
place("prop_dinette_bench.glb", bbox(["i_bench", "i_benchback"]), IN_Y, fit="z", hide=["i_bench", "i_benchback"])
place("prop_dinette_table.glb", bbox(["i_dtable", "i_dpost"]), IN_Y, fit="stretch", hide=["i_dtable", "i_dpost"])
dz = bbox(["i_dtable"])[1].z / F - 0.05
place("prop_handheld_radio.glb", box_ft((26.0, 2.6, dz), (26.4, 3.0, dz + 1.0)), IN_Y)
place("prop_radio_stack.glb", bbox(["i_radio"]), IN_Y, anchor="center", fit="xz", hide=["i_radio"])
# wheelhouse (frames 11, 14, 16)
place("prop_helm_chair.glb", bbox(["i_chair", "i_chairback", "i_chairpost"]), FWD, fit="z",
      hide=["i_chair", "i_chairback", "i_chairpost"])
place("prop_steering_wheel.glb", bbox(["i_wheel"]), AFT, anchor="center", hide=["i_wheel"], fit="yz")
place("prop_chart_plotter.glb", box_ft((14.2, 3.5, 5.9), (15.0, 4.9, 6.9)), AFT, hide=["i_plotterW", "i_plotscreen"])
place("prop_wiring_panel.glb", box_ft((14.6, 1.9, 3.5), (15.1, 3.3, 5.0)), AFT, anchor="center", hide=["i_wiring"])
place("prop_crt_tv.glb", bbox(["i_tv"]), IN_Y, anchor="center", hide=["i_tv"])
place("prop_meter_box.glb", box_ft((17.0, 3.6, 6.4), (17.55, 5.4, 7.9)), FWD, anchor="center", hide=["i_elecW"])
place("prop_fire_extinguisher.glb", box_ft((17.1, -3.4, 4.2), (17.55, -2.6, 6.4)), FWD, anchor="center")
# cockpit and deck (frames 07, 09, 12, aft deck plate)
place("prop_cooler.glb", bbox(["cooler"]), FWD, hide=["cooler"])
place("prop_cooler.glb", bbox(["cooler2"]), FWD, hide=["cooler2"])
for n in ("bucket", "bucket.001", "bucket.002"):
    place("prop_bucket.glb", bbox([n]), FWD, hide=[n])
for i, (x, y, r) in enumerate(((34.6, -2.2, 20), (36.9, -2.0, -10), (35.6, 1.8, 35), (38.4, 1.2, 0), (35.8, -0.1, 80),
                                (37.9, -3.4, 50))):
    place("prop_cargo_bale.glb", box_ft((x - 1.3, y - 1.3, 1.35), (x + 1.3, y + 1.3, 2.9)),
          Vector((math.cos(math.radians(r)), math.sin(math.radians(r)), 0)))
place("prop_rope_coil.glb", box_ft((40.5, 2.6, 1.35), (42.5, 4.6, 1.9)), FWD)
place("prop_fishing_net.glb", box_ft((30.3, -5.6, 4.0), (31.5, -5.0, 8.5)), OUT_Y, anchor="top")
place("prop_cardboard_boxes.glb", box_ft((20.0, 2.0, 9.3), (22.2, 4.4, 11.3)), FWD)
place("prop_searchlight.glb", box_ft((16.0, 1.6, 15.9), (17.0, 2.6, 16.9)), FWD)

# ---------------- 2b. twenty years of one man's life (CC0 models from Poly Haven, real-world scale) ----------------
PHM = os.path.join(PROPS, "polyhaven"); FB_Z = 9.25


LIFE_CACHE = {}
TREES = {}


def drop(p, top, skip):
    """first surface under p: one cached ray tree per mesh (a scene ray cast rebuilds everything after each new prop)"""
    from mathutils.bvhtree import BVHTree
    best = None
    for o in S.objects:
        if o.type != "MESH" or o.hide_viewport or o in skip or not o.data.polygons or "sea" in o.name: continue
        mw = o.matrix_world; bb = [mw @ Vector(c) for c in o.bound_box]
        if not (min(b.x for b in bb) <= p.x <= max(b.x for b in bb) and min(b.y for b in bb) <= p.y <= max(b.y for b in bb) and min(b.z for b in bb) < top): continue
        k = o.data.name
        if k not in TREES: TREES[k] = BVHTree.FromPolygons([v.co for v in o.data.vertices], [q.vertices for q in o.data.polygons])
        iv = mw.inverted(); a = iv @ Vector((p.x, p.y, top)); d_ = (iv.to_3x3() @ Vector((0, 0, -1))).normalized()
        h = TREES[k].ray_cast(a, d_)[0]
        if h is not None:
            h = mw @ h
            if best is None or h.z > best.z: best = h
    return best is not None, best


def life(asset, x, y, z=None, yaw=0.0, tilt=(0.0, 0.0), scale=1.0, tag="", drop_from=8.4):
    """place a scanned object at (x, y) feet; with z None it is dropped onto whatever is below (floor, table, counter).
    Poly Haven models face -Y: yaw 0 faces port side into the room from the starboard wall, 90 faces aft-to-fwd."""
    path = os.path.join(PHM, asset, asset + ".gltf")
    if not os.path.exists(path):
        print("LIFE MISSING", asset); return None
    if asset in LIFE_CACHE:                               # same model again: share its mesh, a new object only
        src = LIFE_CACHE[asset]; cp = {o: o.copy() for o, _ in src}
        for o, mb in src:
            S.collection.objects.link(cp[o]); cp[o].parent = cp.get(o.parent) if o.parent in cp else None
            cp[o].matrix_basis = mb.copy()
        new = list(cp.values())
    else:
        before = set(D.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in D.objects if o not in before]
        LIFE_CACHE[asset] = [(o, o.matrix_basis.copy()) for o in new]
    root = D.objects.new("prop_life_%s%s" % (asset, tag), None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); root.scale = (scale,) * 3
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    tgt = P(x, y, z if z is not None else 0)
    if z is None:     # drop: cast down from just under the ceiling, ignoring this object
        hit, loc = drop(tgt, P(0, 0, drop_from).z, meshes)
        tgt.z = loc.z if hit else P(0, 0, 2.3).z
        root.location += Vector((tgt.x - (lo.x + hi.x) / 2, tgt.y - (lo.y + hi.y) / 2, tgt.z - lo.z + 0.002))
    else:
        root.location += tgt - (lo + hi) / 2
    return root


# the v7 fridge block becomes a painted pantry cabinet (no fridge model; a tall cupboard fits a 1970s galley)
place("polyhaven/painted_wooden_cabinet_02/painted_wooden_cabinet_02.gltf", bbox(["i_fridge"]), OUT_Y, fit="z",
      hide=["i_fridge"], front="-Y")
# floor: what he steps around every day
life("rubber_boots", 18.4, 3.6, yaw=200)
life("metal_jerrycan", 27.9, -4.9, yaw=80)
life("metal_toolbox", 22.9, 3.35, yaw=8)
life("trashbag", 18.5, -4.7)
life("plastic_bottle_gallon", 25.15, 3.75, yaw=30)
life("propane_tank", 28.0, 0.4, yaw=0)
life("can_rusted", 22.2, 2.6, yaw=40)
# the table where he eats and works the radio
life("cigarette_pack", 21.3, -1.55, yaw=25)
life("vintage_lighter", 21.05, -1.5, yaw=-60)
life("pliers", 20.2, -1.75, yaw=110, tilt=(0, 90))
life("garden_gloves_01", 18.9, 3.2, yaw=-20, tag="_floor")
# galley counter: coffee, food tins, tools that never got put away
life("modified_thermos", 22.0, 4.55, yaw=10)
life("pot_enamel_01", 23.05, 4.5, yaw=0)
life("russian_food_cans_01", 24.6, 5.15, yaw=15)
life("vintage_flashlight", 21.7, 5.25, yaw=70)
life("adjustable_wrench", 24.75, 4.35, yaw=-30)
life("small_oil_can_01", 24.2, 4.25, yaw=0)
# dinette: paperwork, his hat
life("fishermans_hat", 26.3, 3.05, yaw=30)
life("office_notepads", 26.9, 3.05, yaw=12, scale=0.5)
# walls: clock, photos, life ring, electrical box
life("wall_clock", 17.75, -4.0, z=7.9, yaw=90, scale=0.8)
life("hanging_picture_frame_01", 17.75, -3.4, z=6.9, yaw=90, scale=0.4, tag="_a")
life("postcard_set_01", 17.75, -0.6, z=7.15, yaw=90)
life("lifebuoy", 28.75, -4.6, z=6.2, yaw=90)
life("power_box_01", 18.6, 5.72, z=7.2, yaw=0)
life("life_jacket", 17.75, -4.9, z=6.3, yaw=90)
# wheelhouse: binoculars and compass by the wheel
life("binoculars", 13.9, 2.0, yaw=20)
life("seadogs_compass", 13.9, 3.0, yaw=0)

for args, kw in [
    (("Barrel_02", 30.0, 5.7), dict(yaw=15)), (("plastic_crate_02", 33.6, -5.9), dict(yaw=3)),
    (("plastic_crate_03", 33.7, -5.85), dict(yaw=-8, tag="_top")), (("plastic_jerrycan", 34.9, -6.1), dict(yaw=95)),
    (("metal_jerrycan_green", 35.7, -6.15), dict(yaw=80)), (("plastic_monobloc_chair_01", 40.6, 1.2), dict(yaw=200)),
    (("plastic_container", 44.6, 5.6), dict(yaw=88)), (("bleach_bottle", 33.9, 5.9), dict(yaw=40)),
    (("multi_cleaner_5_litre", 34.5, 6.05), dict(yaw=-20)), (("wooden_crate_02", 46.4, -5.2), dict(yaw=7)),
    (("wooden_bucket_01", 37.2, -6.0), dict()), (("fish_knife", 45.6, 0.6), dict(yaw=70)),
    (("wicker_basket_01", 43.6, -6.0), dict(yaw=30)),
    (("spray_paint_bottles", 34.3, 5.4), dict(yaw=12)), (("plastic_thermos", 30.3, 2.6), dict(yaw=50)),
    (("portable_cassette_player", 30.0, 4.5), dict(yaw=-15)),
    (("rubber_boots", 45.0, 3.9), dict(yaw=140, tag="_deck")), (("cardboard_box_01", 36.2, 5.9), dict(yaw=-6, tag="_deck")),
    (("plastic_bottle_gallon", 42.1, -6.1), dict(yaw=60, tag="_deck")), (("can_rusted", 39.7, 5.5), dict(tag="_deck")),
    (("can_rusted", 39.9, 5.8), dict(tilt=(90, 0), yaw=30, tag="_deck2")), (("garden_gloves_01", 31.3, 2.7), dict(tag="_deck")),
    (("trashbag", 46.5, -2.6), dict(yaw=10, tag="_deck")), (("life_jacket", 32.6, 4.9), dict(yaw=170, tilt=(-84, 0), tag="_deck")),
]:
    life(*args, **kw)

for y in (-1.7, 1.5):                                     # the scanned helm chair on each flybridge pedestal
    place("prop_helm_chair.glb", box_ft((19.0, y - .95, FB_Z + .15), (20.9, y + .95, FB_Z + 4.3)), FWD, fit="z")
for o in D.objects:
    if o.name.startswith(("chairseat", "chairpost")): o.hide_render = o.hide_viewport = True
for a, x, y, kw in (("modified_thermos", 13.75, 3.45, dict(yaw=40)), ("office_notepads", 13.75, 1.95, dict(yaw=-12, scale=.32)), ("cigarette_pack", 13.9, 2.5, dict(yaw=65)),      # wheelhouse dash
                    ("vintage_flashlight", 12.8, 1.2, dict(yaw=15, tilt=(0, 90))), ("can_rusted", 13.45, 2.9, dict()), ("measuring_tape_01", 13.95, 3.1, dict(yaw=10)), ("screwdriver", 13.5, 2.4, dict(yaw=80, tilt=(0, 90)))):
    life(a, x, y, tag="_dash", drop_from=7.0, **kw)
gt_ = D.materials["v8_glass"].node_tree                   # the reflection weight turns to a full mirror on back faces: slanted panes went black
for l in [l for l in gt_.links if l.from_node.type == "LAYER_WEIGHT"]:
    a_, b_ = l.from_socket, l.to_socket; bf = gt_.nodes.new("ShaderNodeNewGeometry"); mt = gt_.nodes.new("ShaderNodeMix")
    gt_.links.new(bf.outputs["Backfacing"], mt.inputs["Factor"]); gt_.links.new(a_, mt.inputs["A"]); mt.inputs["B"].default_value = 0.0; gt_.links.new(mt.outputs["Result"], b_)
SD = lambda x, sd: sd * (hb(x) + 6.1) / 2                 # middle of the side deck
for i, (a, x, sd, yaw, sc) in enumerate((                 # side decks: buckets, coolers, cans shoved between house and rail (his reference)
        ("plastic_jerrycan", 17.6, -1, 85, .95), ("wooden_bucket_01", 18.9, -1, 10, .9), ("plastic_container", 20.3, -1, 92, .8), ("metal_jerrycan", 21.6, -1, 80, 1), ("can_rusted", 22.3, -1, 0, 1.2),
        ("plastic_crate_01", 23.6, -1, 4, .85), ("bleach_bottle", 24.7, -1, 20, 1), ("oil_tin", 25.2, -1, 40, 1), ("plastic_bottle_gallon", 25.9, -1, -30, 1), ("plastic_crate_02", 27.4, -1, 8, .75), ("garden_gloves_01", 19.6, -1, 40, 1),
        ("metal_jerrycan_green", 16.4, 1, 95, 1), ("plastic_crate_03", 18.2, 1, 0, .85), ("wicker_basket_01", 20.4, 1, 0, .8), ("propane_tank", 22.2, 1, 0, 1), ("wooden_crate_02", 24.0, 1, 0, 1), ("multi_cleaner_5_litre", 25.6, 1, 60, 1), ("wooden_bucket_01", 27.0, 1, 0, .9))):
    life(a, x, SD(x, sd), yaw=yaw, scale=sc, tag="_sd%d" % i, drop_from=7.4 if a not in ("metal_trash_can",) else 8.3)
for i, (x, sd) in enumerate(((18.0, -1), (24.2, -1), (26.6, -1), (21.3, 1), (28.0, 1))):
    place("prop_bucket.glb", box_ft((x - .42, SD(x, sd) - .42, zs(x)), (x + .42, SD(x, sd) + .42, zs(x) + 1.05)), FWD)
place("prop_cooler.glb", box_ft((14.9 + 7.6, SD(23, 1) - .6, zs(23)), (24.8, SD(23, 1) + .6, zs(23) + 1.2)), OUT_Y)
# foredeck: nets, floats, rope, a spare anchor's worth of junk (leonard_boat_IMG_1107)
place("prop_fishing_net.glb", box_ft((4.9, -2.6, zs(5) - .1), (8.8, .4, zs(5) + 1.0)), FWD)
place("prop_rope_coil.glb", box_ft((6.0, 1.2, zs(6)), (7.6, 2.8, zs(6) + .55)), FWD)
for i, (a, x, y, yaw, sc) in enumerate((("plastic_crate_02", 9.4, -5.3, 25, .8), ("ocean_buoy", 8.6, 4.9, 0, .28), ("wooden_bucket_01", 10.6, 5.6, 0, .85), ("metal_jerrycan", 11.4, -5.7, 60, 1), ("lifebuoy", 9.0, 0.2, 0, 1))):
    life(a, x, y, yaw=yaw, scale=sc, tag="_bow%d" % i, tilt=(90, 0) if a == "lifebuoy" else (0, 0), drop_from=9.5)
# cockpit floor: the small stuff that makes it a life, not a set
rk = random.Random(20); small = ["can_rusted", "fish_knife", "pliers", "adjustable_wrench", "screwdriver", "flathead_screwdriver", "cigarette_pack", "combination_wrench", "measuring_tape_01", "garden_gloves_01", "small_oil_can_01", "pipe_wrench", "lubricant_spray", "vintage_flashlight", "ratchet_wrench", "plastic_thermos", "spray_paint_bottles", "crowbar_01", "russian_food_cans_01", "clipboard"]
for i in range(34):
    a = small[i % len(small)]; flat_ = a in ("pliers", "screwdriver", "flathead_screwdriver", "vintage_flashlight")
    e_ = rk.random() < .65; x = rk.uniform(29.6, 47.0); y = rk.choice((-1, 1)) * rk.uniform(4.6, 6.3) if e_ else rk.uniform(-4, 4)
    life(a, x, y, yaw=rk.uniform(0, 360), tilt=(0, 90) if flat_ else (90, 0) if a in ("can_rusted", "lubricant_spray", "plastic_thermos") and rk.random() < .6 else (0, 0), tag="_ck%d" % i, drop_from=3.9)
for args, kw in [(("metal_toolbox", 33.4, 2.9), dict(yaw=24, tag="_ck")), (("portable_searchlight", 32.2, -5.6), dict(yaw=120, tag="_ck")), (("binoculars", 17.0, -1.9), dict(yaw=20, tag="_fbk", drop_from=13.5)),
                 (("modified_thermos", 16.6, 0.0), dict(tag="_fbk", drop_from=13.5)), (("cigarette_pack", 16.7, -0.9), dict(yaw=33, tag="_fbk", drop_from=13.5)), (("office_notepads", 16.5, 2.2), dict(yaw=80, scale=.6, tag="_fbk", drop_from=13.5)),
                 (("fishermans_hat", 24.4, -2.9), dict(yaw=60, tag="_fbk", drop_from=13.5)), (("life_jacket", 24.4, 3.4), dict(yaw=95, tilt=(-86, 0), tag="_fbk", drop_from=13.5)), (("lifebuoy", 29.6, 6.55), dict(z=11.1, yaw=0, tag="_fbk")),
                 (("caged_hanging_light", 30.0, 1.0), dict(z=8.35, tag="_ck"))]:
    life(*args, **kw)
for args, kw in [(("plastic_crate_01", 22.5, 4.2), dict(yaw=12, tag="_fb")), (("metal_jerrycan", 23.4, -4.6), dict(yaw=5, tag="_fb")),
                 (("plastic_container", 26.3, 3.0), dict(yaw=-80, tag="_fb")), (("trashbag", 21.5, -2.8), dict(tag="_fb")),
                 (("plastic_bottle_gallon", 22.6, 5.0), dict(tag="_fb")), (("can_rusted", 18.6, -2.0), dict(tag="_fb")),
                 (("cardboard_box_01", 26.4, -4.2), dict(yaw=20, tag="_fb"))]:
    life(*args, drop_from=14.0, **kw)

def droop(a, b, sag, n=9):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in [i / (n - 1) for i in range(n)]]
for sd in (1, -1):                                        # outrigger halyards, a dock line on the bow rail, a lashing on the hardtop
    rope("v10_halyard", droop((29.0, sd * 7.85, 21.5), (24.4, sd * 6.5, 7.6), .7), .018); rope("v10_halyard", droop((27.2, sd * 7.25, 16.4), (24.8, sd * 6.5, 7.4), .4), .018)
    rope("v10_bowline", droop((4.5, sd * (hb(4.5) - .42), zs(4.5) + 2.1), (7.2, sd * (hb(7.2) - .42), zs(7.2) + 2.1), .9) + droop((7.2, sd * (hb(7.2) - .42), zs(7.2) + 2.1), (9.9, sd * (hb(9.9) - .42), zs(9.9) + 2.1), .6), .035)
    pts = []
    for i in range(41):                                   # canvas laced to the frame
        x = 15 + 12 * i / 40; pts.append((x, sd * (5.62 if i % 2 else 5.35), 15.33 if i % 2 else 15.2))
    rope("v10_lacing", pts, .02)
rope("v10_hose_side", [(29.4, -6.6, 3.4), (28.7, -6.95, 4.75), (26.5, -6.6, 4.62), (24.0, -7.2, 4.72), (21.0, -6.7, 4.9), (18.6, -7.15, 5.05)], .055)
rope("v10_vhf_cable", [(26.0, -5.5, 14.8), (26.2, -5.95, 12.6), (26.2, -6.05, 9.5), (27.6, -6.25, 9.0), (28.4, -6.18, 8.3)], .022)
coil("v10_coil_rail", 26.4, -5.2, 9.35, r0=.3, r1=.7, turns=6, r_ft=.035, seed=11); coil("v10_coil_ck", 45.4, 1.6, 1.38, r0=.3, r1=.85, turns=7, r_ft=.045, seed=12); coil("v10_coil_side", 19.4, -6.9, 4.95, r0=.2, r1=.5, turns=5, r_ft=.035, seed=13)
for k, (x, y, ln) in enumerate(((29.4, -6.35, 3.4), (30.3, -6.35, 2.2), (30.75, 1.9, 1.9), (30.85, -1.0, 2.6))):       # lines and rags hung on the aft rail
    rope("v10_hang%d" % k, [(x, y, 11.85), (x + .1, y - .12, 11.2), (x + .05, y - .1, 11.85 - ln * .5), (x + .15, y + .05, 11.85 - ln), (x, y + .12, 11.6 - ln * .3), (x, y + .02, 11.86)], .03)
coil("v9_rope_coil_deck", 42.2, -2.6, 1.38, seed=1)
coil("v9_rope_coil_deck2", 36.8, 3.0, 1.38, r0=0.35, r1=0.8, turns=6, r_ft=0.04, seed=5)
coil("v9_rope_coil_deck3", 31.6, -2.0, 1.38, r0=0.25, r1=0.55, turns=4, r_ft=0.03, seed=9)
coil("v9_rope_coil_bow", 5.2, 1.9, 6.4, r0=0.3, r1=0.7, turns=5, r_ft=0.035, seed=2)
rope("v9_rope_ladder", [(31.2, -4.9, 9.0), (31.3, -4.7, 6.5), (31.5, -4.4, 3.5), (31.9, -4.0, 1.5), (32.6, -3.6, 1.38),
                        (33.4, -3.9, 1.38)], 0.03)
rope("v9_line_stern", [(46.6, 4.6, 3.2), (45.8, 4.0, 1.4), (44.5, 3.4, 1.38), (43.0, 3.8, 1.38), (41.8, 4.6, 1.38),
                       (40.5, 4.2, 1.38)], 0.04)
rope("v9_hose_deck", [(33.0, 5.2, 1.38), (34.5, 4.4, 1.38), (36.0, 4.9, 1.38), (37.2, 4.1, 1.38), (38.8, 4.6, 1.38)], 0.06)

# ---------------- 3. light ----------------
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES
S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
w = D.worlds.new("v8_sky"); S.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
SUN_EL, SUN_AZ = 48, 300
sky.air_density = 1.0; sky.dust_density = 0.15; sky.sun_disc = False; sky.sun_elevation = math.radians(SUN_EL); sky.sun_rotation = math.radians(SUN_AZ); sky.altitude = 2
w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs["Color"])
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
sun_d = D.lights.new("sun", "SUN"); sun_d.energy = 5.0; sun_d.angle = math.radians(0.8); sun_d.color = (1.0, 0.95, 0.88)
sun = D.objects.new("sun", sun_d); S.collection.objects.link(sun)
sun.rotation_euler = (math.radians(90 - SUN_EL), 0, math.radians(SUN_AZ + 90))


def area(name, loc_ft, aim_ft, size_ft, watts, rgb):
    ld = D.lights.new(name, "AREA"); ld.size = size_ft * F; ld.energy = watts; ld.color = rgb
    o = D.objects.new(name, ld); S.collection.objects.link(o); o.location = P(*loc_ft)
    o.rotation_euler = (P(*aim_ft) - P(*loc_ft)).to_track_quat("-Z", "Y").to_euler(); return o


def point(name, loc_ft, watts, rgb, r_ft=0.3):
    ld = D.lights.new(name, "POINT"); ld.energy = watts; ld.color = rgb; ld.shadow_soft_size = r_ft * F
    o = D.objects.new(name, ld); S.collection.objects.link(o); o.location = P(*loc_ft); return o


point("salon_lamp", (21.6, 5.0, 8.1), 12, (1.0, 0.85, 0.6))
point("dinette_lamp", (26.7, 2.6, 8.4), 8, (1.0, 0.85, 0.6))
point("wheelhouse_lamp", (15.6, 0.0, 8.3), 10, (1.0, 0.88, 0.7))
point("forward_lamp", (8.8, 0.0, 5.6), 20, (1.0, 0.85, 0.6))
# daylight spilling through the salon ports (the emissive discs add the visible glow, these add the cast light)
for x in (21.9, 26.6):
    for side in (1, -1):
        area("port_day_%s_%d" % (x, side), (x, side * 5.7, 7.3), (x, -side * 2.0, 4.0), 1.0, 25, (1.0, 0.95, 0.85))
        # the glow a porthole throws on its own wall: a wide soft spot just inside the glass, aimed back at the wall
        ld = D.lights.new("port_glow_%s_%d" % (x, side), "SPOT"); ld.energy = 18; ld.spot_size = math.radians(150)
        ld.spot_blend = 1.0; ld.shadow_soft_size = 0.25 * F; ld.color = (1.0, 0.93, 0.78)
        o = D.objects.new(ld.name, ld); S.collection.objects.link(o); o.location = P(x, side * 4.9, 7.3)
        o.rotation_euler = (P(x, side * 6.5, 7.0) - P(x, side * 4.9, 7.3)).to_track_quat("-Z", "Y").to_euler()

# sea: ocean modifier (real waves), deep water material; the v7 flat sea box is hidden
for o in D.objects:
    if o.name.lower().startswith("sea"):
        o.hide_render = True; o.hide_viewport = True
bpy.ops.mesh.primitive_plane_add(size=1)
sea = bpy.context.object; sea.name = "v8_sea"; sea.location = (0, 0, 0)
oc = sea.modifiers.new("ocean", "OCEAN"); oc.geometry_mode = "GENERATE"; oc.size = 1.0
oc.spatial_size = 60; oc.resolution = 14; oc.repeat_x = 10; oc.repeat_y = 10
oc.wave_scale = 0.8; oc.wind_velocity = 9; oc.choppiness = 1.6; oc.random_seed = 3; oc.wave_scale_min = 0.01
oc.use_foam = False; oc.foam_layer_name = "foam"; oc.foam_coverage = 0.0; oc.resolution = 18; oc.spatial_size = 40
sea.location = (-200, -200, -0.17)               # 10 x 40 m tiles centred on the boat (location = -repeat * size / 2)
wm = D.materials.new("v8_water"); wm.use_nodes = True
wb = wm.node_tree.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.004, 0.052, 0.046, 1); wb.inputs["Roughness"].default_value = 0.03
wb.inputs["IOR"].default_value = 1.33
wt = wm.node_tree; N_ = wt.nodes.new; L_ = wt.links.new
gp = N_("ShaderNodeNewGeometry")
def chop(scale, stretch, detail, strength, dist, after=None, rot=0.5):
    """one band of wind ripples, stretched across the wind"""
    mp_ = N_("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (1, stretch, 1); mp_.inputs["Rotation"].default_value = (0, 0, rot)
    n_ = N_("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = scale; n_.inputs["Detail"].default_value = detail; n_.inputs["Roughness"].default_value = 0.62
    n_.inputs["Distortion"].default_value = 0.6
    b_ = N_("ShaderNodeBump"); b_.inputs["Strength"].default_value = strength; b_.inputs["Distance"].default_value = dist
    L_(gp.outputs["Position"], mp_.inputs["Vector"]); L_(mp_.outputs["Vector"], n_.inputs["Vector"]); L_(n_.outputs["Fac"], b_.inputs["Height"])
    if after: L_(after.outputs["Normal"], b_.inputs["Normal"])
    return b_, n_
b1, n1_ = chop(0.55, 1.5, 6, 0.9, 0.40); b2, n2_ = chop(2.2, 1.3, 10, 0.9, 0.11, b1, 0.8); b3, n3_ = chop(8.0, 1.2, 6, 0.6, 0.02, b2, 0.2)
L_(b3.outputs["Normal"], wb.inputs["Normal"])
# foam: a broken collar where the hull meets the water, streaks drifting aft and to leeward, and flecks on the crests
sx_ = N_("ShaderNodeSeparateXYZ"); L_(gp.outputs["Position"], sx_.inputs[0])
def math_(op, a, b=None, clamp=False):
    m_ = N_("ShaderNodeMath"); m_.operation = op; m_.use_clamp = clamp
    for k, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m_.inputs[k].default_value = v
        else: L_(v, m_.inputs[k])
    return m_.outputs[0]
u_ = math_("DIVIDE", math_("ADD", sx_.outputs["X"], 24 * F), 48 * F, True)      # 0 bow, 1 stern
fc = N_("ShaderNodeFloatCurve"); cu = fc.mapping.curves[0]
WL = [(k / 14, hw(max(k / 14 * 48, 0.2), 0.0) if k else 0.0) for k in range(15)]
cu.points[0].location = (0, 0); cu.points[1].location = (1, WL[-1][1] / 10)
for u, h in WL[1:-1]: cu.points.new(u, max(0, h) / 10)
fc.mapping.update(); L_(u_, fc.inputs["Value"])
gap = math_("SUBTRACT", math_("ABSOLUTE", sx_.outputs["Y"]), math_("MULTIPLY", fc.outputs[0], 10 * F))       # metres off the hull
ends = math_("ADD", math_("MAXIMUM", math_("SUBTRACT", sx_.outputs["X"], 24 * F), 0.0), math_("MAXIMUM", math_("SUBTRACT", -21 * F, sx_.outputs["X"]), 0.0))
off_ = math_("ADD", math_("MAXIMUM", gap, 0.0), ends)
fz = N_("ShaderNodeTexNoise"); fz.inputs["Scale"].default_value = 5; fz.inputs["Detail"].default_value = 12; fz.inputs["Roughness"].default_value = 0.75; L_(gp.outputs["Position"], fz.inputs["Vector"])
collar = math_("SUBTRACT", 1.0, math_("DIVIDE", off_, 1.1), True)
f1 = math_("MULTIPLY", math_("SUBTRACT", math_("ADD", math_("MULTIPLY", collar, 0.42), fz.outputs["Fac"]), 0.78), 7.0, True)
mpS = N_("ShaderNodeMapping"); mpS.inputs["Scale"].default_value = (0.5, 5.0, 1); mpS.inputs["Rotation"].default_value = (0, 0, 0.12); L_(gp.outputs["Position"], mpS.inputs["Vector"])
st = N_("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.1; st.inputs["Detail"].default_value = 14; st.inputs["Roughness"].default_value = 0.7; L_(mpS.outputs["Vector"], st.inputs["Vector"])
f2 = math_("MULTIPLY", math_("SUBTRACT", st.outputs["Fac"], math_("ADD", 0.66, math_("MULTIPLY", math_("DIVIDE", off_, 14.0, True), 0.07))), 6.0, True)
crest = math_("MULTIPLY", math_("SUBTRACT", sx_.outputs["Z"], 0.16), 4.0, True)
f3 = math_("MULTIPLY", crest, math_("MULTIPLY", math_("SUBTRACT", fz.outputs["Fac"], 0.56), 8.0, True), True)
foam = math_("MULTIPLY", math_("MAXIMUM", math_("MAXIMUM", f1, f2), f3), 0.85)
fm2 = N_("ShaderNodeMix"); fm2.data_type = "RGBA"; fm2.inputs["B"].default_value = (0.75, 0.80, 0.78, 1)
bodyc = N_("ShaderNodeMix"); bodyc.data_type = "RGBA"; bodyc.inputs["A"].default_value = (0.004, 0.026, 0.024, 1); bodyc.inputs["B"].default_value = (0.008, 0.062, 0.047, 1)   # crests let the light through
L_(math_("MULTIPLY", math_("ADD", sx_.outputs["Z"], 0.15), 1.6, True), bodyc.inputs["Factor"]); L_(bodyc.outputs["Result"], fm2.inputs["A"])
L_(foam, fm2.inputs["Factor"]); L_(fm2.outputs["Result"], wb.inputs["Base Color"])
frr = N_("ShaderNodeMapRange"); frr.inputs["To Min"].default_value = 0.05; frr.inputs["To Max"].default_value = 0.7; L_(foam, frr.inputs["Value"]); L_(frr.outputs["Result"], wb.inputs["Roughness"])
sea.data.materials.append(wm)
# the swell tile is ~1 km; past it a flat sheet of the same water carries the sea to the horizon
bpy.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, -0.6)); far = bpy.context.object; far.name = "v9_sea_far"
fm_ = D.materials.new("v10_sea_far"); fm_.use_nodes = True; fbs = fm_.node_tree.nodes["Principled BSDF"]      # far water: the mean colour of rough sea, hazier with distance
fbs.inputs["Roughness"].default_value = 0.75; fbs.inputs["Specular IOR Level"].default_value = 0.15
cd_ = fm_.node_tree.nodes.new("ShaderNodeCameraData"); hm = fm_.node_tree.nodes.new("ShaderNodeMapRange"); hm.inputs["From Min"].default_value = 150; hm.inputs["From Max"].default_value = 6000
hx = fm_.node_tree.nodes.new("ShaderNodeMix"); hx.data_type = "RGBA"; hx.inputs["A"].default_value = (0.040, 0.066, 0.085, 1); hx.inputs["B"].default_value = (0.13, 0.165, 0.195, 1)
fm_.node_tree.links.new(cd_.outputs["View Distance"], hm.inputs[0]); fm_.node_tree.links.new(hm.outputs[0], hx.inputs["Factor"]); fm_.node_tree.links.new(hx.outputs["Result"], fbs.inputs["Base Color"])
far.data.materials.append(fm_)
for p in sea.data.polygons:
    p.use_smooth = True

# collections so lights, props and cameras can be found and switched in the outliner
def coll(name):
    c = D.collections.new(name); S.collection.children.link(c); return c
CL, CP, CC = coll("LIGHTS"), coll("PROPS"), coll("CAMERAS")
for o in list(S.collection.objects):
    tgt = CL if o.type == "LIGHT" else CP if (o.name.startswith("prop_") or (o.parent and o.parent.name.startswith("prop_"))) else None
    if tgt:
        S.collection.objects.unlink(o); tgt.objects.link(o)
for o in D.objects:            # children of prop roots that were linked elsewhere
    if o.parent and o.parent.name.startswith("prop_") and CP not in o.users_collection:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        CP.objects.link(o)

HDR = os.path.join(ROOT, "textures", "hdri", "qwantani_afternoon_puresky_2k.hdr")
wx = D.worlds.new("v9_hdri_sea"); wx.use_nodes = True; wn = wx.node_tree
env = wn.nodes.new("ShaderNodeTexEnvironment"); env.image = D.images.load(HDR)
import numpy as _np
_w, _h = env.image.size; _px = _np.empty(_w * _h * 4, dtype=_np.float32); env.image.pixels.foreach_get(_px)
_lum = _px.reshape(_h, _w, 4)[..., :3].sum(-1); _iy, _ix = _np.unravel_index(int(_lum.argmax()), _lum.shape)
_u, _v = (_ix + 0.5) / _w, (_iy + 0.5) / _h
SUN_AZ_IMG = (0.5 - _u) * 2 * math.pi; SUN_EL_IMG = (_v - 0.5) * math.pi
SUN_AZ_WANT = math.radians(-22)                        # light the port side, the side both exterior cameras see
tcw = wn.nodes.new("ShaderNodeTexCoord"); mpw = wn.nodes.new("ShaderNodeMapping")
mpw.inputs["Rotation"].default_value = (0, 0, SUN_AZ_IMG - SUN_AZ_WANT)
ES_d = D.lights.new("sun_sea", "SUN"); ES_d.energy = 4.6; ES_d.angle = math.radians(0.55); ES_d.color = (1.0, 0.90, 0.76); ES = D.objects.new("sun_sea", ES_d); S.collection.objects.link(ES)
ES.rotation_euler = (-Vector((math.cos(SUN_AZ_WANT) * .89, math.sin(SUN_AZ_WANT) * .89, .45))).to_track_quat("-Z", "Y").to_euler()   # 35 degrees up, hard afternoon sun
wn.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"]); wn.links.new(mpw.outputs["Vector"], env.inputs["Vector"])
# below the horizon the photo shows land: replace it with open water colour (we are miles out)
sxw = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tcw.outputs["Generated"], sxw.inputs[0])
hz = wn.nodes.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = -0.02; hz.inputs["From Max"].default_value = -0.04   # pure sky photo: clean horizon, only below it is replaced
wn.links.new(sxw.outputs["Z"], hz.inputs["Value"])
mxw = wn.nodes.new("ShaderNodeMix"); mxw.data_type = "RGBA"; mxw.inputs["B"].default_value = (0.35, 0.42, 0.5, 1)   # horizon haze
wn.links.new(hz.outputs["Result"], mxw.inputs["Factor"]); wn.links.new(env.outputs["Color"], mxw.inputs["A"])
wn.links.new(mxw.outputs["Result"], wn.nodes["Background"].inputs["Color"])
wn.nodes["Background"].inputs["Strength"].default_value = 2.0
print("HDRI sun: az %.0f el %.0f (image)" % (math.degrees(SUN_AZ_IMG), math.degrees(SUN_EL_IMG)))

# hull and house are not machine-perfect: plates and planks sag between frames ("hungry horse"), filler waves
dtex = D.textures.new("v9_hull_unfair", "CLOUDS"); dtex.noise_scale = 1.1; dtex.noise_depth = 2
for n in ():
    ob = D.objects.get(n)
    if not ob:
        continue
    sd = ob.modifiers.new("v9_dense", "SUBSURF"); sd.subdivision_type = "SIMPLE"; sd.levels = 2; sd.render_levels = 3
    dm = ob.modifiers.new("v9_unfair", "DISPLACE"); dm.texture = dtex; dm.texture_coords = "GLOBAL"
    dm.strength = 0.018 if n == "hull" else 0.008; dm.mid_level = 0.5

# ---------------- camera look: what a real lens and film add (glow round bright sources, vignette, grain) ----
S.use_nodes = True
ct = S.node_tree
for n in list(ct.nodes):
    ct.nodes.remove(n)
rl = ct.nodes.new("CompositorNodeRLayers")
gl = ct.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 0.9; gl.size = 8
gl.mix = -0.75
ld = ct.nodes.new("CompositorNodeLensdist"); ld.inputs["Distortion"].default_value = -0.015; ld.inputs["Dispersion"].default_value = 0.012
ld.use_fit = True
el = ct.nodes.new("CompositorNodeEllipseMask"); el.width = 1.15; el.height = 1.05
bl = ct.nodes.new("CompositorNodeBlur"); bl.filter_type = "GAUSS"; bl.use_relative = True; bl.factor_x = 25; bl.factor_y = 25
vm = ct.nodes.new("CompositorNodeMixRGB"); vm.blend_type = "MULTIPLY"
vr = ct.nodes.new("CompositorNodeMapRange"); vr.inputs["To Min"].default_value = 0.55; vr.inputs["To Max"].default_value = 1.0
gt = D.textures.new("film_grain", "NOISE")
tx = ct.nodes.new("CompositorNodeTexture"); tx.texture = gt
gm = ct.nodes.new("CompositorNodeMixRGB"); gm.blend_type = "OVERLAY"; gm.inputs["Fac"].default_value = 0.05
co = ct.nodes.new("CompositorNodeComposite")
L = ct.links.new
L(rl.outputs["Image"], gl.inputs["Image"]); L(gl.outputs["Image"], ld.inputs["Image"])
L(el.outputs["Mask"], bl.inputs["Image"]); L(bl.outputs["Image"], vr.inputs["Value"])
L(ld.outputs["Image"], vm.inputs[1]); L(vr.outputs["Value"], vm.inputs[2])
cb = ct.nodes.new("CompositorNodeColorBalance"); cb.correction_method = "LIFT_GAMMA_GAIN"
L(vm.outputs["Image"], cb.inputs["Image"]); L(cb.outputs["Image"], gm.inputs[1])
L(tx.outputs["Color"], gm.inputs[2])
hg = ct.nodes.new("CompositorNodeGlare"); hg.glare_type = "FOG_GLOW"; hg.quality = "HIGH"; hg.threshold = 1.2; hg.size = 7
hg.mix = 1.0
L(rl.outputs["Image"], hg.inputs["Image"])                                     # mix 1.0: the glow alone
ht = ct.nodes.new("CompositorNodeMixRGB"); ht.blend_type = "MULTIPLY"; ht.inputs["Fac"].default_value = 1.0
ht.inputs[2].default_value = (1.0, 0.3, 0.12, 1); L(hg.outputs["Image"], ht.inputs[1])
ha = ct.nodes.new("CompositorNodeMixRGB"); ha.blend_type = "ADD"; ha.inputs["Fac"].default_value = 0.35
L(gm.outputs["Image"], ha.inputs[1]); L(ht.outputs["Image"], ha.inputs[2])
soft = ct.nodes.new("CompositorNodeBlur"); soft.filter_type = "GAUSS"; soft.size_x = 1; soft.size_y = 1
L(ha.outputs["Image"], soft.inputs["Image"]); L(soft.outputs["Image"], co.inputs["Image"])
GRADE = {"interior": ((1.02, 1.02, 1.0), (1.0, 0.97, 0.78)), "exterior": ((1.0, 1.003, 1.005), (1.02, 1.0, 0.95))}  # lift, gain

# ---------------- 4. cameras and render ----------------
SHOTS = [  # name, location, look at, lens, exposure, resolution
    ("frame06", (21.6, -5.3, 5.2), (19.6, 6.0, 4.7), 17, 0.4, (1344, 563)),
    ("frame17", (26.0, -1.0, 5.9), (26.6, 6.0, 5.3), 18, 1.0, (1344, 563)),
    ("frame16", (16.6, 4.4, 5.9), (15.3, -6.0, 5.5), 18, 1.4, (1344, 563)),
    ("frame14", (17.3, -0.6, 7.3), (12.6, 3.2, 6.5), 20, 1.3, (1344, 563)),
    ("salon_reverse", (20.0, 4.0, 7.3), (28.6, -2.0, 5.3), 18, 1.0, (1344, 563)),
    ("cockpit", (44.0, -4.5, 7.0), (30.0, 1.0, 4.0), 22, 0.0, (1344, 563)),
    ("ext_quarter", (70, -62, 14), (25, 0, 7), 40, 0.12, (1344, 756)),
    ("ext_ref", (62, -120, 4.6), (25.5, 0, 9.0), 70, 0.15, (1344, 572)),       # the angle of ref_sportfisher_mj
    ("ext_bow", (-22, -48, 16), (22, 0, 7), 35, 0.15, (1344, 756)),
]
WORK = os.path.join(ROOT, "_local", "v10_work.blend")
for name, loc, look, lens, expo, res in SHOTS:
    cd = D.cameras.new("cam_" + name); cam = D.objects.new("cam_" + name, cd); CC.objects.link(cam)
    cam.location = P(*loc); cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (P(*look) - P(*loc)).to_track_quat("-Z", "Y")
    cd.lens = lens; cd.clip_start = 0.03; cd.clip_end = 800
    cam["exposure"] = expo                     # the exposure each shot was rendered with
    ext = name.startswith(("ext", "cockpit"))
    cd.dof.use_dof = True; cd.dof.focus_distance = (P(*look) - P(*loc)).length
    cd.dof.aperture_fstop = 2.8 if not name.startswith("ext") else 5.6
    cam["exterior"] = ext; cam["res"] = res; cam["lift"], cam["gain"] = GRADE["exterior" if ext else "interior"]
cb.name = "GRADE"; wx.use_fake_user = w.use_fake_user = True      # render_v10.py reads the shot settings stored on each camera
S.camera = D.objects["cam_frame06"]
S.view_settings.exposure = 0.0
# save self-contained: every image packed into the .blend, so it opens anywhere without missing textures
blend = os.path.join(OUT, "miss_alma_boat_v10.blend")
if NOSAVE:                                                # quick look: unpacked working copy, no texture shrinking
    bpy.ops.wm.save_as_mainfile(filepath=WORK); print("DONE work"); sys.exit(0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=blend)
tmp = os.path.join(ROOT, "_local", "v10_maps"); os.makedirs(tmp, exist_ok=True)
for im in D.images:
    small = "props/polyhaven" in bpy.path.abspath(im.filepath).replace("\\", "/")
    if (im.name.startswith(("Color", "ORM", "NormalGL")) and im.size[0] > 1024) or (small and im.size[0] > 512):
        n = 512 if small else 1024
        im.scale(n, n)
        im.filepath_raw = os.path.join(tmp, bpy.path.clean_name(im.name) + ".jpg"); im.file_format = "JPEG"
        im.save()
        if im.packed_file:
            im.unpack(method="REMOVE")
        im.filepath = im.filepath_raw; im.reload()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
print("BLEND_MB %.1f" % (os.path.getsize(blend) / 1e6))
print("DONE")
