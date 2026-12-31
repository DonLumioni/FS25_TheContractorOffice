"""Draws the building from the finished game files (text model, pictures, settings), seeing only the sides of each face the game shows.
key=value: out cam (x,y,z,tx,ty,tz,degrees) open=1 furn=1 lit=1 icon=1 solid=1 cut=<height> size spp"""
import os; KIT = os.path.dirname(os.path.abspath(__file__))
import bpy, sys, math, re, pickle, numpy as np, xml.dom.minidom as md; from mathutils import Vector
A = dict(a.split("=", 1) for a in sys.argv[2:]); Y = sys.argv[1] + "/"; G = lambda k, d: type(d)(A.get(k, d)); KEY = A.get("key", "stoneFarmhouse"); CUT = G("cut", 99.)
if A.get("machine"): sys.path.insert(0, "/tmp/y40"); import draw40; argv = sys.argv; g_ = draw40.load("m", True, A["machine"]); sys.argv = argv
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.threads_mode = "FIXED"; S.render.threads = int(A.get("th", 4)); d = md.parse(f"{KIT}/text-models/{KEY}_text.i3d"); xml = open(Y + f"xml/{KEY}.xml").read(); exec(open("/tmp/s/room28.py").read())
F = {e.getAttribute("fileId"): Y + e.getAttribute("filename")[3:] for e in d.getElementsByTagName("File")}
def shader(name, col, rough, metal, tex=None, nrm=None, glass=False, emit=0, cull=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links.new; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; o = N["Material Output"]
    if tex: t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True); K(t.outputs[0], b.inputs["Base Color"])
    if nrm: t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(nrm, check_existing=True); t.image.colorspace_settings.name = "Non-Color"; n = N.new("ShaderNodeNormalMap"); K(t.outputs[0], n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = (1, .93, .8, 1); b.inputs["Emission Strength"].default_value = emit
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    if glass: mx.inputs[0].default_value = .10; K(tr.outputs[0], mx.inputs[1]); K(b.outputs[0], mx.inputs[2])
    elif cull: g = N.new("ShaderNodeNewGeometry"); K(g.outputs["Backfacing"], mx.inputs[0]); K(b.outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2])
    else: return m
    K(mx.outputs[0], o.inputs[0]); return m
MAT = {}
for e in d.getElementsByTagName("Material"):
    n = e.getAttribute("name"); c = [float(v) for v in (e.getAttribute("diffuseColor") or "1 1 1 1").split()][:3]; s = [float(v) for v in e.getAttribute("specularColor").split()]; q = lambda t: next((F[k.getAttribute("fileId")] for k in e.getElementsByTagName(t)), None)
    MAT[e.getAttribute("materialId")] = shader(n, c, 1 - s[0], s[2], q("Texture"), q("Normalmap"), n == "glassMat", 6 if n in ("glowMat", "fireMat") else 0)
MAT["solid"] = shader("solid", (.8, .35, .2), .8, 0)
pick = {k: int(A[k]) for k in ("yardCladding", "yardBase", "yardTimber") if k in A}      # another colour choice
for n, k, p in re.findall(r'<face node="(\w+)" kind="(\w+)"[^>]*pictures="([^"]+)"', xml):
    if k in pick and n + "Mat" in bpy.data.materials:
        for q in bpy.data.materials[n + "Mat"].node_tree.nodes:
            if q.type == "TEX_IMAGE": q.image = bpy.data.images.load(Y + "images/colour/" + p.split()[pick[k] - 1] + ("_normal" if "_normal" in q.image.filepath else "") + ".dds"); q.image.colorspace_settings.name = "Non-Color" if "_normal" in q.image.filepath else "sRGB"
SH = {}
for e in d.getElementsByTagName("IndexedTriangleSet"): V = e.getElementsByTagName("v"); SH[e.getAttribute("shapeId")] = (np.array([[float(x) for x in v.getAttribute("p").split()] for v in V]), np.array([[float(x) for x in (v.getAttribute("t0") or "0 0").split()] for v in V]), np.array([[int(x) for x in t.getAttribute("vi").split()] for t in e.getElementsByTagName("t")]))
turn = {n: float(a) for n, a in re.findall(r'<part node="(\w+)"><keyFrame [^>]*/><keyFrame [^>]*rotation="0 (-?\d+) 0"/></part>', xml)}
lift = {n: [float(q) for q in v.split()] for n, v in re.findall(r'<part node="(\w+)"><keyFrame [^>]*/><keyFrame [^>]*translation="([^"]+)"/></part>', xml)}; roll = {n for n in re.findall(r'<part node="(\w+)"><keyFrame [^>]*/><keyFrame [^>]*scale=', xml)}
def mesh(name, V, U, T, m, a=0, o=(0, 0, 0)):
    c, s = math.cos(a), math.sin(a); W = np.stack([V[:, 0] * c + V[:, 2] * s + o[0], V[:, 1] + o[1], -V[:, 0] * s + V[:, 2] * c + o[2]], 1)
    if CUT < 90: T = T[(W[T][:, :, 1].min(1) < CUT)]; W[:, 1] = np.minimum(W[:, 1], CUT)
    if not len(T): return
    me = bpy.data.meshes.new(name); me.from_pydata([(p[0], -p[2], p[1]) for p in W], [], T.tolist()); u = me.uv_layers.new(); u.data.foreach_set("uv", U[T.ravel()].astype("f").ravel()); me.materials.append(m); S.collection.objects.link(bpy.data.objects.new(name, me))
import json
POSE = json.loads(A.get("pose", "{}"))      # part: [dx, dy, dz, turn about x in degrees, stretch x, y, z]
ADD = {}
def posed(n):
    """Moves the parts of the lift and the crane."""
    for k in list(n.childNodes):
        if k.nodeType != 1: continue
        q = POSE.get(k.getAttribute("name"))
        if q:
            t = [float(v) for v in (k.getAttribute("translation") or "0 0 0").split()]; k.setAttribute("translation", " ".join(str(u + v) for u, v in zip(t, q)))
            if len(q) > 3:
                r = math.radians(q[3]); R3 = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]]); K3 = np.diag(q[4:7] if len(q) > 6 else [1, 1, 1])
                for e in k.getElementsByTagName("Shape"): V, U, T = SH[e.getAttribute("shapeId")]; SH[e.getAttribute("shapeId")] = (V @ K3 @ R3.T, U, T)
        posed(k)
posed(d.getElementsByTagName("Scene")[0])
def walk(n, a, o):
    name = n.getAttribute("name"); t = [float(v) for v in (n.getAttribute("translation") or "0 0 0").split()]; t = lift[name] if name in lift and G("open", 0) else t; o = (o[0] + t[0], o[1] + t[1], o[2] + t[2]);
    if name in roll and G("open", 0): return
    if re.fullmatch(r"up[A-Z]\w*Space", name) and not G("space", 0): return
    if (re.fullmatch(r"up[A-Z][A-Za-z]*", name) and not name.endswith("Space") or name in ("liftDeck", "craneBridge")) and G("space", 0): return
    if name.endswith("Coming") != bool(G("coming", 0)) and name.startswith("up") or (name.startswith("up") and name[2:3].isupper() and not G("ups", 1) and not name.endswith("Coming")): return
    a = math.radians(turn[name]) if name in turn and G("open", 0) else a
    if n.tagName == "Shape":
        hid = n.getAttribute("nonRenderable"); sol = G("solid", 0) and name == "collision"
        if (not hid and not G("solid", 0) and not (name.startswith("glow") and (not G("lit", 0) or "Low" in name))) or sol: mesh(name, *SH[n.getAttribute("shapeId")], MAT["solid" if sol else n.getAttribute("materialIds")], a, o)
    if n.tagName == "Light" and G("lit", 0) and (name.startswith("light") or "Light" in name) and CUT > 90: l = bpy.data.lights.new(name, "SPOT"); l.energy = G("power", 45.); l.color = (1, .9, .76); l.spot_size = math.radians(140); l.spot_blend = 1; l.shadow_soft_size = .15; q = bpy.data.objects.new(name, l); q.location = (o[0], -o[2], o[1]); S.collection.objects.link(q)
    for k in n.childNodes:
        if k.nodeType == 1: walk(k, a, o)
walk([c for c in d.getElementsByTagName("Scene")[0].childNodes if c.nodeType == 1][0], 0, (0, 0, 0))
if G("furn", 0):
    FU = pickle.load(open("/tmp/furn28v.pkl", "rb")); ML = {}; swap(FU)
    def fm(o):
        s = o["solid"]; k = (o["tex"], tuple(s[0]), s[1], s[2], o.get("alpha"))
        if k not in ML: ML[k] = shader("f", [(v / 255) ** 2.2 for v in s[0]], s[2], s[1], f"{KIT}/tex/{o['tex']}.png" if o["tex"] else None, glass=bool(o.get("alpha")), cull=False)
        if "done" not in ML[k]:
            ML[k]["done"] = 1
            glowing(ML[k]) if str(o["tex"]).startswith("s_") and o["tex"] != "s_badge" else finer(ML[k], bool(o.get("alpha")))
        return ML[k]
    for k, p, t in re.findall(r'<item filename="xml/(\w+)\.xml" translation="([^"]+)" turn="([^"]+)"', xml):
        if k == "jobBoard": continue
        for o in FU[k]: U = np.array(o["u"], "f").reshape(-1, 2); mesh(k, np.array(o["p"]).reshape(-1, 3), (U * [1, -1] + [0, 1]) if str(o["tex"]).startswith("s_") else U, np.array(o["i"]).reshape(-1, 3), fm(o), math.radians(float(t)), [float(v) for v in p.split()])
if A.get("machine"):          # a stand-in machine of the mock-ups, only for the picture
    import re as re_
    SRC_ = open("/tmp/yd/kit.py").read() + open("/tmp/yd/detail.py").read(); PAL_ = {k: ((int(r), int(gg), int(bb)), float(me or 0), float(ro)) for k, r, gg, bb, ro, me in re_.findall(r'(\w+)=mat\("\w+", \((\d+), (\d+), (\d+)\), ([\d.]+)(?:, ([\d.]+))?', SRC_)}
    for m_, q in g_["b"].M.items():
        V_ = np.array([(v[0], v[2], -v[1]) for v in q.v]); c_, me_, ro_ = PAL_.get(m_, ((60, 60, 62), 0, .6)); T_ = np.array([(f_[0], f_[i], f_[i + 1]) for f_ in q.f for i in range(1, len(f_) - 1)])
        mesh("machine", V_, np.zeros((len(V_), 2)), T_, shader("mm" + m_, [(v / 255) ** 2.2 for v in c_], ro_, me_, cull=False))
PIT = 'startNode="pitFillStart"' in xml; BX = [(-90, -90, 90, -5), (-90, 5, 90, 90), (-90, -5, -18, 5), (18, -5, 90, 5)] if PIT else [(-90, -90, 90, 90)]
GR = (np.array([v for a_, b_, c_, d_ in BX for v in ((a_, 0, d_), (c_, 0, d_), (c_, 0, b_), (a_, 0, b_))], float), np.zeros((4 * len(BX), 2)), np.array([t_ for i in range(len(BX)) for t_ in ((4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3))]))
if not G("icon", 0): mesh("ground", *GR, shader("ground", (.30, .30, .27) if G("solid", 0) else (.12, .16, .06), 1, 0, cull=False))
for t_, s_ in re.findall(r'shape="generic" show="generic" translation="([^"]+)" rotation="0 0 0" scale="([\d.]+)', xml):      # the badge
    x_, y_, z_ = map(float, t_.split()); h_ = float(s_) / 2; m_ = bpy.data.materials.new("badge"); m_.use_nodes = True; N_ = m_.node_tree.nodes; K_ = m_.node_tree.links.new; i_ = N_.new("ShaderNodeTexImage"); i_.image = bpy.data.images.load(KIT + "/badge.png"); K_(i_.outputs[0], N_["Principled BSDF"].inputs["Base Color"]); K_(i_.outputs[1], N_["Principled BSDF"].inputs["Alpha"])
    mesh("badge", np.array([(x_ - h_, y_ - h_, z_), (x_ + h_, y_ - h_, z_), (x_ + h_, y_ + h_, z_), (x_ - h_, y_ + h_, z_)]), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float), np.array([(0, 1, 2), (0, 2, 3)]), m_)

if False:
    if KEY == "headOffice": X0, sg, zc, yc, sw = .06, 1, -4.25, 1.74, 2.4
    else: X0, sg, zc, yc, sw = 4.24, -1, -.12, 1.66, 2.0
    sh = sw * 9 / 16
    def box(x0, x1, hw, hh, m):
        V = np.array([(X0 + sg * x, yc + y, zc + z) for x in (x0, x1) for y in (-hh, hh) for z in (-hw, hw)]); T = np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]); mesh("scr", V, np.zeros((8, 2)), T, m)
    box(0, .05, sw / 2 + .025, sh / 2 + .025, shader("bezel", (.012, .012, .013), .35, .2, cull=False))
    m_ = bpy.data.materials.new("scr"); m_.use_nodes = True; N_ = m_.node_tree.nodes; i_ = N_.new("ShaderNodeTexImage"); i_.image = bpy.data.images.load(A["screen"]); b_ = N_["Principled BSDF"]; b_.inputs["Base Color"].default_value = (0, 0, 0, 1); b_.inputs["Roughness"].default_value = .5; m_.node_tree.links.new(i_.outputs[0], b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value = G("glow", 1.)
    q_ = [(X0 + sg * .053, yc + y * sh / 2, zc - sg * z * sw / 2) for z, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh("scr", np.array(q_), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float), np.array([(0, 1, 2), (0, 2, 3)]), m_)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = G("sky", 1.)
l = bpy.data.lights.new("sun", "SUN"); l.energy = G("sun", 3.5); l.angle = .02; q = bpy.data.objects.new("sun", l); q.rotation_euler = (math.radians(48), 0, math.radians(G("sunaz", -38.))); S.collection.objects.link(q)
c = [float(v) for v in A["cam"].split(",")]; cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); S.collection.objects.link(co); S.camera = co; p, t = Vector((c[0], -c[2], c[1])), Vector((c[3], -c[5], c[4])); co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); cd.angle = math.radians(c[6]); cd.clip_start = .05
extras(); R = S.render; R.engine = "CYCLES"; S.cycles.samples = G("spp", 12); S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 24; R.resolution_x, R.resolution_y = map(int, G("size", "960x600").split("x")); R.film_transparent = bool(G("icon", 0)); S.view_settings.view_transform = "Standard" if G("icon", 0) else "AgX"; S.view_settings.exposure = G("exp", 0.); R.filepath = A["out"]; R.image_settings.file_format = "PNG"; S.view_settings.look = "AgX - Medium High Contrast"; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.max_bounces = 7; S.cycles.sample_clamp_indirect = 4; S.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cd.dof.use_dof = G("dof", 1) == 1; cd.dof.aperture_fstop = G("fstop", 5.6); cd.dof.focus_distance = G("focus", 6.); R.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
