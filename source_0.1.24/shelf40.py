"""The shelves for ADS supplies, for the Furniture mod. Argument: the mod's folder (changed in place)."""
import sys, os, re, shutil; import numpy as np
MOD = os.path.abspath(sys.argv[1]) + "/"; HERE = os.path.dirname(os.path.abspath(__file__)); VERSION = "0.1.24.0"; src = open(HERE + "/build40.py").read(); cutout = lambda a, b: src[src.index(a):src.index(b)]
W_, D_ = 2.48, .92; BOARDS = [(.14, 1.20), (1.40, .66), (2.12, .60)]; plan = r'''
def rack(wood):
    P, D = ("oak", "wood") if wood else ("rackb", "steelg"); w, d = 1.24, .46; t = .07 if wood else .05
    for x in (-w - t / 2 - .01, w + t / 2 + .01):
        for z in (-d + t / 2, d - t / 2): b.box(P, (x - t / 2, 0, z - t / 2), (x + t / 2, 2.34, z + t / 2))
        for y in (.08, 1.34, 2.06): b.box(P, (x - t * .35, y - .05, -d + t), (x + t * .35, y + .03, d - t))
        if not wood: [b.beam(P, (x, y0, -d + .03), (x, y1, d - .03), .025) for y0, y1 in ((.2, .75), (1.3, .75), (1.45, 1.95))]
    for y in (.14, 1.40, 2.12):
        for z in (-d, d - .03): b.box(P if wood else "racko", (-w - .02, y - .09, z), (w + .02, y - .005, z + .03))
        if wood: [b.box(D, (-w - .02, y - .03, -d + .035 + i * .171), (w + .02, y - .001, -d + .035 + i * .171 + .163)) for i in range(5)]
        else: b.box(D, (-w - .02, y - .03, -d + .035), (w + .02, y - .001, d - .035)); [b.box(D, (-w, y - .06, z - .015), (w, y - .03, z + .015)) for z in (-.2, .2)]
    if wood: b.box("oak", (-w - .1, 2.34, -d), (w + .1, 2.38, -d + .06))
    [b.beam(P, (-g * w, .2, -d + .012), (g * w, 2.05, -d + .012), .02) for g in (-1, 1)]
    SOLID.extend([((-w - .1, y - .09, -d), (w + .1, y, d)) for y in (.14, 1.40, 2.12)] + [((g * (w + .05) - .045, 0, -d), (g * (w + .05) + .045, 2.36, d)) for g in (-1, 1)] + [((-w, 0, -d - .005), (w, 2.2, -d + .02))])
rack(WOOD)
'''
for KEY, NAME, PRICE, WOOD in (("adsShelf", "Steel shelving for ADS supplies", 480, False), ("adsShelfOak", "Oak shelving for ADS supplies", 520, True)):
    sys.argv = ["build40.py", KEY, MOD, MOD]; g_ = {"__name__": "shelf", "__file__": HERE + "/build40.py"}; exec(cutout('import io, math', 'ns = {}'), g_)
    g_.update(MODERN=not WOOD, L=2.6, W=1, F=.5, g=g_["draw40"].load(KEY, not WOOD, plan.replace("WOOD)", f"{WOOD})", 1) if 0 else f"WOOD = {WOOD}\n" + plan)); g_["b"] = g_["g"]["b"]; g_["get"] = lambda k, d=None, q=g_["g"]: q.get(k, d)
    exec(cutout("j = lambda v", "# ---------- lamps"), g_); g_["TEX"].update(oak=("images/shelfOak", None, .25, 1.4)); g_["TEX"]["wood"] = ("images/shelfOak", None, .25, 1.4); g_["GRAIN"].add("wood"); [g_["put_face"]({}, "oak", [(0, 0, 0), (1, 0, 0), (1, 1, 0)], [(0, 0)] * 3, False)]
    # drawn again now that both woods run along the board
    g_["M"].clear(); [g_["put_face"](g_["M"], m, [g_["real"](q.v[i]) for i in f], [q.uv[i] for i in f], d) for m, q in g_["b"].M.items() for f, d in zip(q.f, q.d)]
    exec(cutout("files, mat, nid", 'body = add("visual"'), g_); G = type("G", (), g_); h, add, group, solids = G.hidden, G.add, G.group, G.solids
    body = add("visual", group("visual", g_["seen"](g_["M"]), more=' clipDistance="120"')); body += add("collision", h("collision", solids(g_["SOLID"]), 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"')); body += add("pickCollision", h("pickCollision", solids([((-1.33, 0, -.46), (1.33, 2.3, .46))]), 'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"'))
    body += add("testAreaStart", group("testAreaStart", group("testAreaEnd", t=(2.62, 2.3, .88)), (-1.31, 0, -.44))); body += add("shelfTrigger", h("shelfTrigger", solids([((-1.3, -1, -.3), (1.3, 1.2, 1.3))]), 'static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"', (0, 1, .5))); body += add("shelfTriggerIcon", group("shelfTriggerIcon", t=(0, 0, 1.2)))
    files, top = g_["files"], g_["top"]; txt = f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{KEY}" version="1.6">\n<Files>\n' + "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)) + f'</Files>\n<Materials>\n{g_["mats"]}</Materials>\n<Shapes>\n{"".join(g_["shapesxml"])}</Shapes>\n<Scene>\n<TransformGroup name="{KEY}" nodeId="1">\n{body}</TransformGroup>\n</Scene>\n</i3D>\n'
    for p in (MOD + f"i3d/{KEY}.i3d", f"/tmp/fh/{KEY}_text.i3d"): open(p, "w", encoding="utf-8", newline="").write(txt)
    if os.path.exists(MOD + f"i3d/{KEY}.i3d.shapes"): os.remove(MOD + f"i3d/{KEY}.i3d.shapes")
    icon = f"{HERE}/icon_{KEY}.png"; I = g_["Image"]; (I.open(icon).convert("RGBA") if os.path.exists(icon) else I.new("RGBA", (512, 512))).save(MOD + f"images/{KEY}.dds", pixel_format="DXT5")
    ids = [("testAreaStart", f'0>{top.index("testAreaStart")}'), ("testAreaEnd", f'0>{top.index("testAreaStart")}|0'), ("shelfTrigger", f'0>{top.index("shelfTrigger")}'), ("shelfTriggerIcon", f'0>{top.index("shelfTriggerIcon")}')]
    open(MOD + f"xml/{KEY}.xml", "w", encoding="utf-8", newline="\n").write(f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="officeShelf">
    <storeData>
        <name>{NAME}</name>
        <functions><function>Shelving for the supplies of Advanced Damage System. At a button it takes in your loose boxes, filters, cans, batteries and small drum pallets from up to 12 m around.</function></functions>
        <image>images/{KEY}.dds</image>
        <price>{PRICE}</price>
        <dailyUpkeep>0</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>contractorOffice</tab></brush>
    </storeData>
    <base><filename>i3d/{KEY}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>
    <officeShelf triggerNode="shelfTrigger" width="{W_}" depth="{D_}">
''' + "".join(f'        <board y="{y}" height="{q}"/>\n' for y, q in BOARDS) + f'''    </officeShelf>
    <triggerMarkers>
        <triggerMarker node="shelfTriggerIcon" filename="$data/shared/assets/marker/markerIconWrench.i3d"/>
    </triggerMarkers>
    <i3dMappings>
{"".join(f'        <i3dMapping id="{a}" node="{c}"/>' + chr(10) for a, c in ids)}    </i3dMappings>
</placeable>
''')
    print(KEY, "triangles", sum(len(q.T) for q in g_["M"].values()))
shutil.copy(HERE + "/PlaceableOfficeShelf.lua", MOD + "scripts/"); m = open(MOD + "modDesc.xml", encoding="utf-8").read(); m = re.sub(r"<version>.*?</version>", f"<version>{VERSION}</version>", m, count=1)
if "officeShelf" not in m:
    for a, q in (('        <storeItem xmlFilename="xml/workBench.xml"/>\n', '        <storeItem xmlFilename="xml/adsShelf.xml"/>\n        <storeItem xmlFilename="xml/adsShelfOak.xml"/>\n'), ('        <specialization name="officeWorkshop" className="PlaceableOfficeWorkshop" filename="scripts/PlaceableOfficeWorkshop.lua"/>\n', '        <specialization name="officeShelf" className="PlaceableOfficeShelf" filename="scripts/PlaceableOfficeShelf.lua"/>\n'), ('        <type name="officeWorkshop" parent="placeable"', None)):
        assert m.count(a) == 1, a; m = m.replace(a, a + q) if q else m.replace(a, '        <type name="officeShelf" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeShelf"/><specialization name="triggerMarkers"/></type>\n' + a)
open(MOD + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
