"""Miss Alma v21 (Leonard, 2026-12-28: "too thick, make the wheel thinner and less precise, less perfect", "also more desaturated, looks like a toy right now").
The wheel_v21.py wheel, about a third slimmer and hand made: rim out of round and warped, uneven spokes and handles, dents, a crooked joint.
Opens v19 again, so the file stays under the size limit; the v21 wheel stays in v21. The v19 wheel is hidden, not deleted.
Run: blender -b v19/miss_alma_boat_v19.blend -P wheel_v21.py -- <boat_dir> [nosave]"""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, noise as mn
A = sys.argv[sys.argv.index("--") + 1:]; ROOT = A[0]; D = bpy.data; O = D.objects; F = .3048; rn = random.Random(20)
CTR = (18.12, 0., 12.80); old = O["helm_wheel_v19"]; old.hide_render = old.hide_viewport = True
src = open(os.path.join(ROOT, "wheel_v19.py")).read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut("def nodes(", "def wood(")); V, FA, MI, GR, HA = [], [], [], [], []; exec(cut("def turn(", "RI, RO, TH"))

# ---------------- materials ----------------
def paint():
    m, N, K, b, noise, rng, mix, ma, bump = nodes("v21_brown_paint"); g = attr(N, "grain", "Vector"); hand = attr(N, "hand", "Fac"); obj = N.new("ShaderNodeTexCoord").outputs["Object"]
    big, mid, fine, pore = noise(obj, 7, 4, .55), noise(obj, 38, 6, .62), noise(obj, 170, 5, .65), noise(g, 190, 3, .6)
    col = mix(rng(big, .35, .68), (.032, .0205, .0165), (.056, .0385, .0315)); col = mix(ma("MULTIPLY", rng(mid, .48, .70), .6), col, (.094, .074, .062))      # brown paint, sun faded in patches
    wood_ = mix(rng(pore, .38, .64), (.190, .160, .125), (.085, .068, .052))                                                                               # dry wood under it
    nick = noise(obj, 95, 3, .5); streak = noise(g, 75, 4, .6); h = ma("ADD", ma("MULTIPLY", hand, .30), ma("ADD", ma("MULTIPLY", mid, .34), ma("MULTIPLY", nick, .50))); chip = rng(h, .640, .652); rub = rng(h, .545, .645)
    col = mix(ma("MULTIPLY", rng(streak, .52, .70), .35), col, (.019, .013, .011))                                                                        # brush marks and old drips, along the piece
    col = mix(ma("MULTIPLY", rub, .55), col, (.026, .018, .015)); col = mix(chip, col, wood_)                                                              # darker rubbed paint around every chip
    line = noise(g, 120, 5, .62); crack = ma("MULTIPLY", ma("MULTIPLY", rng(line, .470, .497), rng(line, .530, .503)), rng(big, .40, .58)); col = mix(ma("MULTIPLY", crack, .75), col, (.012, .009, .007))      # the grain opening through the paint
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 4; ao.inputs["Distance"].default_value = .014; col = mix(ma("MULTIPLY", rng(ao.outputs["AO"], .90, .40), .8), col, (.012, .010, .008))
    K.new(col, b.inputs["Base Color"]); K.new(ma("ADD", ma("MULTIPLY", chip, .32), ma("ADD", ma("MULTIPLY", mid, .42), ma("ADD", ma("MULTIPLY", crack, .20), .37))), b.inputs["Roughness"])
    nr = bump(chip, .7, -.0005); nr = bump(crack, .8, -.0006, nr); nr = bump(pore, .45, -.0005, nr); nr = bump(streak, .30, .0007, nr); nr = bump(mid, .30, .0014, nr); K.new(bump(fine, .10, .0005, nr), b.inputs["Normal"]); return m
def metal(name, c, c2, rust, lo, hi):
    m, N, K, b, noise, rng, mix, ma, bump = nodes(name); obj = N.new("ShaderNodeTexCoord").outputs["Object"]; n1, n2 = noise(obj, 45, 8, .68), noise(obj, 260, 4, .6)
    f = rng(n1, lo, hi); col = mix(f, mix(rng(n2, .35, .65), c, c2), rust); K.new(col, b.inputs["Base Color"]); K.new(rng(f, 0., 1., .9, .15), b.inputs["Metallic"]); K.new(ma("ADD", ma("MULTIPLY", f, .35), ma("ADD", ma("MULTIPLY", n2, .30), .22)), b.inputs["Roughness"]); K.new(bump(n1, .45, .0012, bump(n2, .25, .0005)), b.inputs["Normal"]); return m
MATS = [paint(), metal("v21_iron_plate", (.045, .050, .049), (.016, .018, .018), (.210, .190, .145), .53, .60), metal("v21_bolts", (.42, .41, .39), (.25, .24, .23), (.12, .078, .050), .56, .70), metal("v21_shaft", (.05, .05, .05), (.022, .022, .022), (.055, .034, .022), .50, .70)]

# ---------------- geometry (feet): x = toward the helmsman, y z = the wheel's plane ----------------
RI, RO, TH, NS = .508, .620, .050, 26; CR, HW = (RI + RO) / 2, (RO - RI) / 2
for k in range(1):                                         # the rim, with its one open joint
    a0, a1 = math.radians(243) + .0014, math.radians(603) - .0014; b = len(V); T = [0, .0014] + [i / 110 for i in range(1, 110)] + [.9986, 1]; off = rn.uniform(0, 9)
    for j, t in enumerate(T):
        a = a0 + (a1 - a0) * t; sh = .955 if j in (0, len(T) - 1) else 1; c0 = Vector((0, math.cos(a), math.sin(a))); w = mn.noise(c0 * 1.7) * .012; w2 = mn.noise(c0 * 3.1 + Vector((5, 0, 0))) * .011
        for i in range(NS):
            q = 6.28319 * i / NS; c, s = math.cos(q), math.sin(q); e = .40; r = CR + w + (HW + w2) * sh * math.copysign(abs(c) ** e, c); x = TH * sh * math.copysign(abs(s) ** e, s)
            x += mn.noise(Vector((x * 9, r * math.cos(a) * 9, r * math.sin(a) * 9))) * .0030; V.append(Vector((x, r * math.cos(a), r * math.sin(a)))); GR.append((r * F + off, x * F, a * CR * F * .055))
            HA.append(min(1, .22 + .62 * max(0, 1 - abs(abs(c) - abs(s)) * 2.6) * (1 if c > 0 else .75) + (.25 if j in (0, 1, len(T) - 2, len(T) - 1) else 0) + .55 * math.exp(-((a - math.radians(377)) / .20) ** 2)))      # worn on the shoulders, clean on the flat faces
    for j in range(len(T) - 1):
        for i in range(NS): FA.append((b + j * NS + i, b + j * NS + (i + 1) % NS, b + (j + 1) * NS + (i + 1) % NS, b + (j + 1) * NS + i)); MI.append(0)
    e = b + (len(T) - 1) * NS; FA += [tuple(b + i for i in range(NS))[::-1], tuple(e + i for i in range(NS))]; MI += [0, 0]
IN = [(.10, .050), (.15, .049), (.22, .043), (.30, .040), (.41, .043), (.450, .050), (.466, .058), (.473, .063), (.525, .064)]
HD = [(.600, .062), (.634, .060), (.641, .049), (.665, .040), (.710, .039), (.765, .044), (.815, .050), (.850, .050), (.875, .043), (.890, .029), (.896, .013), (.897, .0004)]
for k in range(6):
    a = math.radians(110 + 60 * k + rn.uniform(-2.6, 2.6)); s1, s2, sl = .70 * rn.uniform(.90, 1.12), .76 * rn.uniform(.88, 1.12), rn.uniform(-.030, .012); d = Vector((rn.uniform(-.022, .022), math.cos(a), math.sin(a)))
    turn([(h, r * s1) for h, r in curve(IN, 6)], (0, 0, 0), d, 0, 20, rn.uniform(0, 9), lambda h: .30 + .5 * math.exp(-((h - .470) / .008) ** 2), .055)
    if k != 3: turn([(h + sl * max(0, h - .64) / .25, r * s2) for h, r in curve(HD, 6)], (0, 0, 0), d, 0, 20, rn.uniform(0, 9), lambda h: .30 + .5 * math.exp(-((h - .637) / .007) ** 2) + .50 * max(0, min(1, (h - .74) / .10)), .060)      # the handle that is gone in his photo
b_hub = len(V)
X = (1, 0, 0)
turn(curve([(-.085, .0004), (-.085, .150), (-.085, .150), (-.074, .164), (.050, .166), (.060, .164), (.066, .158), (.066, .158), (.066, .10)], 4), (0, 0, 0), X, 0, 56, 3.3, lambda h: .95 if h > .056 else .2)   # painted wooden hub
turn([(.060, .151), (.074, .151), (.078, .148), (.080, .142), (.080, .060), (.076, .056), (.076, .040), (.081, .037), (.081, .0004)], (0, 0, 0), X, 1, 56)                                                       # iron plate
turn([(.078, .030), (.092, .030), (.096, .026), (.096, .014), (.086, .012), (.086, .0004)], (0, 0, 0), X, 1, 24)                                                                                            # shaft end with its center hole
for q_ in (79, 211, 318):                                  # three bolts: washer, hex head
    a = math.radians(q_); p = (0, .102 * math.cos(a), .102 * math.sin(a)); turn([(.079, .0270), (.0835, .0270), (.0845, .0255), (.0845, .001)], p, X, 2, 24); turn([(.084, .0185), (.098, .0185), (.101, .0155), (.101, .0004)], p, X, 2, 6)
for i in range(b_hub, len(V)): V[i] = Vector((V[i].x * .80 - .004, V[i].y * .84, V[i].z * .84))      # the hub smaller with the rest
a = math.radians(17); turn([(TH - .014, .027), (TH + .000, .027), (TH + .003, .024), (TH + .003, .018), (TH + .008, .017), (TH + .011, .013), (TH + .012, .0004)], (0, CR * math.cos(a), CR * math.sin(a)), X, 2, 24)                    # the bolt head in the rim
turn([(0, .070), (.05, .070), (.055, .046), (.70, .046)], (-.080, 0, 0), (-1, 0, 0), 3, 24); turn([(0, .10), (.03, .10), (.04, .08), (.05, .046)], (17.51 - CTR[0], 0, 0), X, 3, 24)
for i, v in enumerate(V):                                  # made and repaired by hand: warped, dented, nothing quite straight or round
    k = max(0, min(1, (math.hypot(v.y, v.z) - .10) / .25)); p = v.copy(); V[i] = v + (mn.noise_vector(p * 1.6 + Vector((3, 1, 7))) * .020 + mn.noise_vector(p * 5 + Vector((9, 4, 2))) * .0045) * k + mn.noise_vector(p * 17) * .0022
    c = mn.noise(p * 7.5 + Vector((1, 8, 3))); V[i] -= Vector((max(0, c - .32) * .045 * k, 0, 0))                                                    # flat worn dents on the face
me = D.meshes.new("helm_wheel_v21"); me.from_pydata([tuple(round(c * F, 5) for c in v) for v in V], [], FA); [me.materials.append(m) for m in MATS]; me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", [True] * len(FA)); me.validate()
g = me.attributes.new("grain", "FLOAT_VECTOR", "POINT"); g.data.foreach_set("vector", [round(c, 4) for v in GR for c in v]); h = me.attributes.new("hand", "FLOAT", "POINT"); h.data.foreach_set("value", [round(x, 2) for x in HA])
w = O.new("helm_wheel_v21", me); old.users_collection[0].objects.link(w); w.location = old.location
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for e in bm.edges: e.smooth = len(e.link_faces) != 2 or e.calc_face_angle(0) < .75
bm.to_mesh(me); bm.free(); print("WHEEL verts", len(me.vertices), flush=True)
t = os.path.join(ROOT, "_local", "v21_slim"); os.makedirs(t, exist_ok=True)      # two nonskid relief maps a little smaller, to stay under the size limit
for n in ("nonskid_1_h.jpg", "nonskid_2_h.jpg"): i = D.images[n]; i.scale(int(i.size[0] * .8), int(i.size[1] * .8)); i.filepath_raw = os.path.join(t, n); i.file_format = "JPEG"; i.save(); i.unpack(method="REMOVE"); i.filepath = i.filepath_raw; i.reload(); i.pack()
bpy.context.preferences.filepaths.save_version = 0
if "nosave" in A: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "_local", "v21_work.blend"))
else: f = os.path.join(ROOT, "v21", "miss_alma_boat_v21.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("BLEND_MB %.2f" % (os.path.getsize(f) / 1e6))
print("DONE v21")
