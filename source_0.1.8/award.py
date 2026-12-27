"""0.1.5.0: logos the right way up, a key on the maps, and the award tractor (replica.py) with a written plaque.
Arguments: repository folder, unpacked converted 0.1.3.0 mod folder (changed in place), unconverted 0.1.3.0 officeOverlay.i3d."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + "/"
sys.path[:0] = [HERE, R + "/models_0.0.12", R]
import numpy as np
import decor as dc, tractor as tr, letters as lt
def put(p, t): open(S + p, "w", encoding="utf-8", newline="").write(t)
def get(p): return open(S + p, encoding="utf-8", newline="").read()
def swap(p, *pairs):
    t = get(p)
    for a, b in pairs:
        if "\r\n" in t: a, b = a.replace("\n", "\r\n"), b.replace("\n", "\r\n")
        assert t.count(a) == 1, (p, a, t.count(a)); t = t.replace(a, b)
    put(p, t)
def shape_xml(i, name, V, T, uv):
    j = lambda t: " ".join(f"{x:.5f}" for x in t); r = max(sum(c * c for c in v[0]) ** .5 for v in V)
    v = "".join(f'<v p="{j(p)}" n="{j(n)}"' + (f' t0="{j(u)}"' if uv else "") + "/>" for p, n, u in V); t = "".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in T)
    return (f'<IndexedTriangleSet name="{name}" shapeId="{i}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(V)}" normal="true"{" uv0=" + chr(34) + "true" + chr(34) if uv else ""}>{v}</Vertices><Triangles count="{len(T)}">{t}</Triangles>'
            f'<Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{3 * len(T)}"/></Subsets></IndexedTriangleSet>\n')
lin = lambda c: " ".join(f"{(v / 255) ** 2.2:.4f}" for v in c)
def unshape(key):
    if os.path.exists(S + f"i3d/{key}.i3d.shapes"): os.remove(S + f"i3d/{key}.i3d.shapes")

# ---------- letters ----------
serif = lt.Font(lt.SERIF); shapes = []; nodes = []; table = []
for c in serif.chars:
    V, T = serif.mesh(c)
    if not T: continue
    i = len(table) + 1; name = f"u{ord(c):04X}"
    shapes.append(shape_xml(i, name, [((*p, 0.), (0, 0, 1), (0, 0)) for p in V], T, False))
    nodes.append(f'<Shape name="{name}" nodeId="{i + 1}" shapeId="{i}" materialIds="1" castsShadows="false" receiveShadows="true"/>\n')
    table.append((c, serif.width(c)))
def scene(name, files, mats, shapes, nodes):
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{name}" version="1.6">\n<Files>\n{files}</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapes}</Shapes>\n<Scene>\n<TransformGroup name="{name}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n')
put("i3d/officeLetters.i3d", scene("officeLetters", "", f'<Material name="letterMat" materialId="1" diffuseColor="{lin(tr.PAL["line"][0])} 1" specularColor="0.3 1 0"/>\n', "".join(shapes), "".join(nodes)))
esc = lambda c: "\\" + c if c in '"\\' else c
rows = [f'{{ "{esc(c)}", {w:.3f} }}' for c, w in table]
put("scripts/PlaceableOfficeAward.lua", open(HERE + "/PlaceableOfficeAward.lua", encoding="utf-8").read().replace("--LETTERS--", "\n".join("    " + ", ".join(rows[i:i + 8]) + "," for i in range(0, len(rows), 8))))

# ---------- the award ----------
CLEAR = ("glass", "lens"); M = tr.award(); PAL = dict(tr.PAL); order = [n for n, m in M.items() if m.T and n not in CLEAR] + list(CLEAR)
files = '<File fileId="1" filename="../images/art/panelWalnut.dds"/>\n<File fileId="2" filename="../images/timberNormal.dds"/>\n<File fileId="3" filename="../images/timberGloss.dds"/>\n<File fileId="4" filename="../images/art/cabGlass.dds"/>\n'
mats = '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n'; shapes = ""; vis = ""; nid = 2
for i, n in enumerate(order, 2):
    if n == "timber": mats += f'<Material name="timberMat" materialId="{i}" specularColor="0.4 1 0"><Texture fileId="1"/><Normalmap fileId="2"/><Glossmap fileId="3"/></Material>\n'
    elif n in CLEAR: mats += f'<Material name="{n}Mat" materialId="{i}" alphaBlending="true" specularColor="0.9 1 0"><Texture fileId="4"/></Material>\n'
    else: c, me, ro = PAL[n]; mats += f'<Material name="{n}Mat" materialId="{i}" diffuseColor="{lin(c)} 1" specularColor="{1 - ro:.2f} 1 {me}"/>\n'
    shapes += shape_xml(i - 1, n, M[n].V, M[n].T, n in ("timber", *CLEAR)); nid += 1
    vis += f'<Shape name="{n}" nodeId="{nid}" shapeId="{i - 1}" materialIds="{i}" castsShadows="{"false" if n in CLEAR else "true"}" receiveShadows="true"/>\n'
B = dc.new(); dc.cbox(B["b"], (0, .40, 0), (tr.W, .80, tr.D), .001); dc.cbox(B["b"], (0, 1.02, 0), (.80, .44, .38), .001); k = len(order) + 1
shapes += shape_xml(k, "collision", B["b"].V, B["b"].T, False); hide = 'nonRenderable="true" castsShadows="false" receiveShadows="false"'
top = (f'<TransformGroup name="visual" nodeId="2" clipDistance="150">\n{vis}</TransformGroup>\n'
       f'<Shape name="collision" nodeId="{nid + 1}" shapeId="{k}" materialIds="1" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {hide}/>\n'
       f'<Shape name="pickCollision" nodeId="{nid + 2}" shapeId="{k}" materialIds="1" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {hide}/>\n'
       f'<TransformGroup name="testAreaStart" nodeId="{nid + 3}" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="{nid + 4}" translation="0.2 0.5 0.2">\n</TransformGroup>\n</TransformGroup>\n')
put("i3d/tractorDisplay.i3d", scene("tractorDisplay", files, mats, shapes, top)); unshape("tractorDisplay")
from PIL import Image
Image.new("RGBA", (16, 16), (70, 92, 100, 80)).save(S + "images/art/cabGlass.dds", pixel_format="DXT5")
swap("xml/tractorDisplay.xml", ('<placeable type="simplePlaceable">', '<placeable type="officeAward">'), ("<name>Model tractor display</name>", "<name>Contracting award with model tractor</name>"),
     ('node="0>7"/>', 'node="0>3"/>'), ('node="0>7|0"/>', 'node="0>3|0"/>'),
     ("    <i3dMappings>", f'    <officeAward root="itemRoot" depth="{tr.PLAQUE_Z:.4f}" width="0.60" titleHeight="0.472" titleSize="0.024" nameHeight="0.402" nameSize="0.036"/>\n    <i3dMappings>\n        <i3dMapping id="itemRoot" node="0>"/>'))

# ---------- map key, in units of the board's width ----------
KW, KH = .30, .062; panel = dc.new(); a, b = KW / 2, KH / 2
dc.quad(panel["k"], [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [(0, 0)] * 4, (0, 0, 1)); sans = lt.Font(lt.SANS); text = dc.new()
W = sans.text(text["t"], "Our farmland", -a + .070, -.0105, 0, .0215, centre=False); assert .070 + W < KW - .01, W
t = open(sys.argv[3], encoding="utf-8").read()
def add(t, before, new): assert t.count(before) == 1, before; return t.replace(before, new + before)
t = add(t, "</Materials>", '<Material name="keyMat" materialId="5" diffuseColor="0.78 0.74 0.6 1" specularColor="0.1 1 0"/>\n<Material name="keyTextMat" materialId="6" diffuseColor="0.012 0.03 0.015 1" specularColor="0.1 1 0"/>\n')
t = add(t, "</Shapes>", shape_xml(11, "keyPanel", panel["k"].V, panel["k"].T, False) + shape_xml(12, "keyText", text["t"].V, text["t"].T, False))
t = add(t, "</TransformGroup>", "".join(f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="{m}" castsShadows="false" receiveShadows="true"/>\n' for i, n, m in ((11, "keyPanel", 5), (12, "keyText", 6))))
put("i3d/officeOverlay.i3d", t); unshape("officeOverlay")
for f in ("Logo", "Land"): put(f"scripts/PlaceableOffice{f}.lua", open(f"{HERE}/PlaceableOffice{f}.lua").read())
swap("modDesc.xml", ("<version>0.1.3.0</version>", "<version>0.1.5.0</version>"),
     ("    </placeableSpecializations>", '        <specialization name="officeAward" className="PlaceableOfficeAward" filename="scripts/PlaceableOfficeAward.lua"/>\n    </placeableSpecializations>'),
     ("    </placeableTypes>", '        <type name="officeAward" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeAward"/></type>\n    </placeableTypes>'))
if os.path.exists(HERE + "/icon.png"): Image.open(HERE + "/icon.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(S + "images/tractorDisplay.dds", pixel_format="DXT5")
print(len(table), "letters;", {f: os.path.getsize(S + "i3d/" + f) // 1024 for f in ("officeLetters.i3d", "tractorDisplay.i3d", "officeOverlay.i3d")}, "KB")
