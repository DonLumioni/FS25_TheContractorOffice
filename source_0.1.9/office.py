"""0.1.9.0: changing room triggers on the clothes furniture.
Arguments: repository folder, converted 0.1.8.1 mod folder (changed in place)."""
import os, sys, re, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); R, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + "/"
A = open("/home/user/w/award/award.py" if os.path.isdir("/home/user/w/award") else HERE + "/award.py").read()
sys.path[:0] = [R + "/models_0.0.12", R]
exec(A[A.index("def put("):A.index("# ---------- letters")])

class Mesh:
    def __init__(self): self.V = []; self.T = []
    def grid(self, P, N, U, flip=False):
        """A sheet of points, rows by columns, facing its normals."""
        h, w = len(P), len(P[0]); b = len(self.V)
        for r in range(h):
            for c in range(w): self.V.append((tuple(P[r][c]), tuple(np.array(N[r][c], float) / np.linalg.norm(N[r][c])), tuple(U[r][c])))
        for r in range(h - 1):
            for c in range(w - 1):
                q = b + r * w + c
                for t in ((q, q + 1, q + w + 1), (q, q + w + 1, q + w)):
                    p = [np.array(self.V[v][0]) for v in t]; n = np.cross(p[1] - p[0], p[2] - p[0])
                    if np.linalg.norm(n) < 1e-10: continue
                    self.T.append(t if n @ sum(np.array(self.V[v][1]) for v in t) > 0 else (t[0], t[2], t[1]))
    def tidy(self):
        """Points no triangle uses crash the converter."""
        used = sorted({v for t in self.T for v in t}); k = {v: i for i, v in enumerate(used)}
        self.V = [self.V[v] for v in used]; self.T = [tuple(k[v] for v in t) for t in self.T]; return self

# ---------- patches: x to the wearer's left, y up, z out of the cloth ----------
def rounded(u, v, k=.22): return u * math.sqrt(1 - k * v * v), v * math.sqrt(1 - k * u * u)
def bent(x, y, z, rad): a = x / rad; return (rad + z) * math.sin(a), y, (rad + z) * math.cos(a) - rad
def sheet(size, rad, z, logo, k=.22, n=12):
    m = Mesh(); g = np.linspace(-1, 1, n + 1); P = []; N = []; U = []
    for v in g:
        P.append([]); N.append([]); U.append([])
        for u in g:
            a, b = rounded(u, v, k); x, y = a * size / 2, b * size / 2; P[-1].append(bent(x, y, z, rad)); N[-1].append((math.sin(x / rad), 0, math.cos(x / rad)))
            U[-1].append(((a + 1) / 2, (b + 1) / 2 if logo else (1 - b) / 2))
    m.grid(P, N, U); return m
def cloth(size, rad, deep):
    """The patch the logo is on, with sides that go into the clothes."""
    m = sheet(size, rad, 0, False); n = 12; g = np.linspace(-1, 1, n + 1)
    loop = [(u, -1) for u in g[:-1]] + [(1, v) for v in g[:-1]] + [(u, 1) for u in g[:0:-1]] + [(-1, v) for v in g[:0:-1]] + [(-1, -1)]
    e = [tuple(c * size / 2 for c in rounded(u, v)) for u, v in loop]; rows = [[bent(x, y, z, rad) for x, y in e] for z in (0, -deep)]
    nn = [(x, y, 0) for x, y in e]; m.grid(rows, [nn, nn], [[(0, 0)] * len(e)] * 2); return m
CHEST, BACK = (.080, .16), (.235, .34)
patches = [("chestGeneric", sheet(.072, CHEST[1], .0016, False, 0), "logo"), ("chestLogo", sheet(.066, CHEST[1], .0016, True, 0), "logo"), ("chestCloth", cloth(*CHEST, .030), "cloth"),
           ("backGeneric", sheet(.215, BACK[1], .0018, False, 0), "logo"), ("backLogo", sheet(.200, BACK[1], .0018, True, 0), "logo"), ("backCloth", cloth(*BACK, .032), "cloth")]

# ---------- the cap: origin in the middle of its band, the peak towards +z ----------
AX, AZ, H = .094, .108, .116
def dome(t, p, off=0.0):
    """t round from the front, p from the band (0) to the button (pi/2); fuller than a plain dome."""
    c, s = math.cos(p) ** .70, math.sin(p) ** .92 if p > 0 else 0; P = np.array((AX * c * math.sin(t), H * s, AZ * c * math.cos(t)))
    n = np.array((P[0] / AX ** 2, P[1] / H ** 2 * (.45 + .55 * math.sin(p)), P[2] / AZ ** 2)); n = n / np.linalg.norm(n) if p < 1.5 else np.array((0, 1, 0)); return P + n * off, n
def cap():
    crown, trim = Mesh(), Mesh(); ts = np.linspace(-math.pi, math.pi, 61); ps = np.linspace(0, math.pi / 2, 19)
    G = [[dome(t, p) for t in ts] for p in ps]; crown.grid([[g[0] for g in r] for r in G], [[g[1] for g in r] for r in G], [[(0, 0)] * 61] * 19)
    # the turned-in edge
    low = [dome(t, 0)[0] for t in ts]; ins = [p * (.955, 1, .955) + (0, .012, 0) for p in low]; crown.grid([low, ins], [[(-p[0], -.02, -p[2]) for p in low]] * 2, [[(0, 0)] * 61] * 2)
    # six seams and the button
    for k in range(6):
        t = math.pi / 6 + k * math.pi / 3; L = []; N = []
        for p in ps[:-1]:
            q, n = dome(t, p, .0009); side = np.cross((0, 1, 0), n); side = side / np.linalg.norm(side); L.append([dome(t, p)[0] - side * .0018, q, dome(t, p)[0] + side * .0018]); N.append([n - side, n, n + side])
        trim.grid(L, N, [[(0, 0)] * 3] * len(L))
    a = np.linspace(0, 2 * math.pi, 17); b = np.linspace(0, math.pi / 2, 5)
    trim.grid([[(.0075 * math.cos(q) * math.sin(t), H - .001 + .005 * math.sin(q), .0075 * math.cos(q) * math.cos(t)) for t in a] for q in b], [[(math.cos(q) * math.sin(t), math.sin(q) + .01, math.cos(q) * math.cos(t)) for t in a] for q in b], [[(0, 0)] * 17] * 5)
    # the peak: dips towards its sides
    A = np.radians(np.linspace(-64, 64, 33)); K = np.linspace(0, 1, 9); T = .0028
    def peak(t, k, y):
        e = dome(t, 0)[0]; w = math.cos(t / math.radians(64) * math.pi / 2) ** .55 if abs(t) < math.radians(63.9) else 0; z = e[2] * .975 + .072 * w * k; x = e[0] * (.975 + .03 * k * w)
        return np.array((x, .004 - (2.6 * x * x + .008) * k * w ** .5 + y, z))
    top = [[peak(t, k, T / 2) for t in A] for k in K]; bot = [[peak(t, k, -T / 2) for t in A] for k in K]
    def nrm(P, s):
        P = np.array(P); d = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); d[..., :] = np.where(np.linalg.norm(d, axis=-1, keepdims=True) < 1e-9, (0, 1, 0), d); d = d * np.sign(d[..., 1:2] + 1e-12) * s; return d / np.linalg.norm(d, axis=-1, keepdims=True)
    crown.grid(top, nrm(top, 1), [[(0, 0)] * 33] * 9); crown.grid(bot, nrm(bot, -1), [[(0, 0)] * 33] * 9)
    o = [(math.sin(t), 0, math.cos(t)) for t in A]; crown.grid([top[-1], bot[-1]], [o, o], [[(0, 0)] * 33] * 2)
    def front(size, logo, n=12):
        m = Mesh(); P = []; N = []; U = []; g = np.linspace(-1, 1, n + 1); ys = np.linspace(0, math.pi / 2, 400); arc = np.r_[0, np.cumsum([np.linalg.norm(dome(0, b)[0] - dome(0, a)[0]) for a, b in zip(ys, ys[1:])])]
        for v in g:
            p = float(np.interp(.046 + v * size / 2, arc, ys)); P.append([]); N.append([]); U.append([])
            for u in g:
                t = u * size / 2 / (AX * AX / AZ * math.cos(p) ** .70); q, k = dome(t, p, .0017); P[-1].append(q); N[-1].append(k); U[-1].append(((u + 1) / 2, (v + 1) / 2 if logo else (1 - v) / 2))
        m.grid(P, N, U); return m
    return [("capCrown", crown, "cap"), ("capTrim", trim, "trim"), ("capGeneric", front(.062, False), "logo"), ("capLogo", front(.056, True), "logo")]

MATS = {"logo": ('specularColor="0.12 1 0" alphaBlending="true"><Texture fileId="1"/></Material>'), "cloth": 'diffuseColor="0.012 0.013 0.015 1" specularColor="0.12 1 0"/>', "cap": 'diffuseColor="0.010 0.011 0.013 1" specularColor="0.14 1 0"/>', "trim": 'diffuseColor="0.020 0.022 0.026 1" specularColor="0.18 1 0"/>'}
def write(key, parts, inner=None):
    names = sorted({p[2] for p in parts}); mats = "".join(f'<Material name="{n}Mat" materialId="{i}" {MATS[n]}\n' for i, n in enumerate(names, 1))
    shapes = "".join(shape_xml(i, n, *(lambda q: (q.V, q.T))(m.tidy()), k == "logo") for i, (n, m, k) in enumerate(parts, 1))
    nodes = "".join(f'<Shape name="{n}" nodeId="{i + 2}" shapeId="{i}" materialIds="{names.index(k) + 1}" clipDistance="60" castsShadows="{"true" if k in ("cap",) else "false"}" receiveShadows="true"/>\n' for i, (n, m, k) in enumerate(parts, 1))
    if inner: nodes = f'<TransformGroup name="{inner}" nodeId="2">\n{nodes}</TransformGroup>\n'
    put(f"i3d/{key}.i3d", f'<?xml version="1.0" encoding="iso-8859-1"?>\n<i3D name="{key}" version="1.6" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://i3d.giants.ch/schema/i3d-1.6.xsd">\n<Files>\n<File fileId="1" filename="../images/art/companyBadgeRound.dds"/>\n</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapes}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n')
    unshape(key)
CAP = cap()
if __name__ == "__main__":
    pass

# ---------- changing room triggers ----------
    def trigger(key, w, z0, z1, kind, name="wardrobeTrigger", tag='<wardrobe triggerNode="wardrobeTrigger"/>', says="Change clothes here.", icon="Wardrobe", at=.95):
        """Adds an unseen box the player steps into, after the item's own parts so their order stays."""
        p = f"i3d/{key}.i3d"; t = get(p); m = Mesh(); h = 2.2; assert name not in t
        for ax in range(3):
            for s in (-1, 1):
                n = np.zeros(3); n[ax] = s; a, b = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]; half = np.array((w / 2, h / 2, (z1 - z0) / 2)); mid = np.array((0, h / 2, (z0 + z1) / 2))
                m.grid([[mid + (n + a * u + b * v) * half for u in (-1, 1)] for v in (-1, 1)], [[n] * 2] * 2, [[(0, 0)] * 2] * 2)
        sid, nid = (max(int(v) for v in re.findall(q, t)) + 1 for q in (r'shapeId="(\d+)"', r'nodeId="(\d+)"')); mat = re.search(r'<Shape name="collision"[^>]*materialIds="(\d+)"', t)[1]
        nl = "\r\n" if "\r\n" in t else "\n"; assert t.count("</Shapes>") == 1
        t = t.replace("</Shapes>", shape_xml(sid, name, m.V, m.T, True) + "</Shapes>"); i = t.rindex("</TransformGroup>")
        t = t[:i] + f'<Shape name="{name}" shapeId="{sid}" nodeId="{nid}" static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000" nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="{mat}"/>\n<TransformGroup name="{name}Icon" translation="0 0.03 {at}" nodeId="{nid + 1}"/>\n' + t[i:]; put(p, t)
        import xml.dom.minidom as md
        kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; top = kids(kids(md.parseString(t.encode("latin-1")).getElementsByTagName("Scene")[0])[0]); place = [c.getAttribute("name") for c in top].index(name)
        x = get(f"xml/{key}.xml"); x, n = re.subn(r'<placeable type="(\w+)">', f'<placeable type="{kind}">', x); assert n == 1
        for a, b in (("<i3dMappings>", tag + f'\n    <triggerMarkers>\n        <triggerMarker node="{name}Icon" filename="$data/shared/assets/marker/markerIcon{icon}.i3d"/>\n    </triggerMarkers>\n    <i3dMappings>'), ("</i3dMappings>", f'    <i3dMapping id="{name}" node="0>{place}"/>\n        <i3dMapping id="{name}Icon" node="0>{place + 1}"/>\n    </i3dMappings>'), ("<function>Contractor office furniture</function>", f"<function>Contractor office furniture. {says}</function>")): assert x.count(a) == 1, (key, a); x = x.replace(a, b)
        put(f"xml/{key}.xml", x)
    # wide and deep enough that the prompt shows as you walk up, not only when you touch the item
    trigger("workwearRack", 2.4, -.25, 2.1, "officeWardrobe"); trigger("ppeStation", 2.6, -.25, 2.1, "officeLogoWardrobe"); trigger("lockers", 2.4, -.25, 2.1, "officeAwardWardrobe")
    trigger("coatStand", 2.6, -1.3, 1.3, "officeColourWardrobe"); trigger("cupboard", 2.0, -.25, 2.1, "officeWardrobe")
    trigger("keyCabinet", 1.8, -.25, 2.0, "officeWorkshop", "workshopTrigger", '<officeWorkshop triggerNode="workshopTrigger"/>', "Opens the workshop.", "Wrench")
    trigger("tractorDisplay", 2.4, -1.2, 1.7, "officeTractorAward", "tractorSoundTrigger", '<officeTractorSound triggerNode="tractorSoundTrigger"/>', "Start the tractor to hear its engine.", "ExclamationMark")
    put("scripts/PlaceableOfficeTractorSound.lua", open(HERE + "/PlaceableOfficeTractorSound.lua").read())
    put("scripts/PlaceableOfficeWorkshop.lua", open(HERE + "/PlaceableOfficeWorkshop.lua").read())
    ty = lambda name, *sp: f'        <type name="{name}" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">' + "".join(f'<specialization name="{s}"/>' for s in ("placement",) + sp + ("wardrobe", "triggerMarkers")) + "</type>\n"
    swap("modDesc.xml", ("<version>0.1.8.1</version>", "<version>0.1.9.4</version>"), ("    </placeableTypes>", ty("officeWardrobe") + ty("officeLogoWardrobe", "officeColour", "officeLogo") + ty("officeColourWardrobe", "officeColour") + ty("officeAwardWardrobe", "officeColour", "officeLogo", "officeAward") + ty("officeWorkshop").replace('"wardrobe"', '"officeWorkshop"') + ty("officeTractorAward", "officeAward").replace('"wardrobe"', '"officeTractorSound"') + "    </placeableTypes>"),
         ("    </placeableSpecializations>", '        <specialization name="officeWorkshop" className="PlaceableOfficeWorkshop" filename="scripts/PlaceableOfficeWorkshop.lua"/>\n        <specialization name="officeTractorSound" className="PlaceableOfficeTractorSound" filename="scripts/PlaceableOfficeTractorSound.lua"/>\n    </placeableSpecializations>'))
