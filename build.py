"""Builds FS25_ContractorOfficeFurniture (test table) from scratch: python3 build.py"""
import os, zipfile, shutil
from PIL import Image, ImageDraw

OUT = "FS25_ContractorOfficeFurniture"
shutil.rmtree(OUT, ignore_errors=True)
for d in ("i3d", "xml", "images"):
    os.makedirs(f"{OUT}/{d}")

def write(path, text):
    open(f"{OUT}/{path}", "w", encoding="utf-8").write(text)

# Box faces: normal and four corners, counter-clockwise seen from outside
FACES = [
    ((1,0,0),  [(1,0,1),(1,0,0),(1,1,0),(1,1,1)]),
    ((-1,0,0), [(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),
    ((0,1,0),  [(0,1,1),(1,1,1),(1,1,0),(0,1,0)]),
    ((0,-1,0), [(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
    ((0,0,1),  [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),
    ((0,0,-1), [(1,0,0),(0,0,0),(0,1,0),(1,1,0)]),
]

def mesh(name, shape_id, boxes):
    """boxes: (cx, cy, cz, width, height, depth) in metres"""
    verts, tris = [], []
    for cx, cy, cz, w, h, d in boxes:
        for n, corners in FACES:
            base = len(verts)
            for x, y, z in corners:
                verts.append(((cx+(x-.5)*w, cy+(y-.5)*h, cz+(z-.5)*d), n))
            tris += [(base, base+1, base+2), (base, base+2, base+3)]
    radius = max(sum(c*c for c in p)**.5 for p, _ in verts)
    v = "".join(f'<v p="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" n="{n[0]} {n[1]} {n[2]}"/>' for p, n in verts)
    t = "".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in tris)
    return (f'<IndexedTriangleSet name="{name}" shapeId="{shape_id}" bvCenter="0 0 0" bvRadius="{radius:.3f}">\n'
            f'<Vertices count="{len(verts)}" normal="true">{v}</Vertices>\n'
            f'<Triangles count="{len(tris)}">{t}</Triangles>\n'
            f'<Subsets count="1"><Subset firstVertex="0" numVertices="{len(verts)}" firstIndex="0" numIndices="{len(tris)*3}"/></Subsets>\n'
            f'</IndexedTriangleSet>')

top = [(0, .73, 0, 3.6, .04, 1.2)]
# legs sit between the side seats so knees are clear
frame = [(x, .355, z, .08, .71, .08) for x in (-.6, .6) for z in (-.35, .35)]
frame += [(0, .68, z, 1.28, .06, .04) for z in (-.35, .35)]
frame += [(x, .68, 0, .04, .06, .66) for x in (-.6, .6)]
block = [(0, .375, 0, 3.6, .75, 1.2)]

def i3d(solid):
    shapes = mesh("top", 1, top) + "\n" + mesh("frame", 2, frame)
    # box the construction cursor can hit, so the table can be selected and sold
    shapes += "\n" + mesh("pickCollision", 4, block)
    col = ""
    if solid:
        shapes += "\n" + mesh("collision", 3, block)
        col = ('<Shape name="collision" shapeId="3" static="true" collisionFilterGroup="0x100000" '
               'collisionFilterMask="0x100000" nodeId="8" nonRenderable="true" castsShadows="false" materialIds="1"/>')
    return f'''<?xml version="1.0" encoding="utf-8"?>
<i3D name="table" version="1.6">
<Materials>
<Material name="oak" materialId="1" diffuseColor="0.45 0.27 0.12 1" specularColor="0.2 0.5 0"/>
<Material name="charcoal" materialId="2" diffuseColor="0.03 0.035 0.04 1" specularColor="0.3 0.6 0"/>
</Materials>
<Shapes>
{shapes}
</Shapes>
<Scene>
<TransformGroup name="table" nodeId="1">
<Shape name="top" shapeId="1" nodeId="2" materialIds="1" castsShadows="true" receiveShadows="true"/>
<Shape name="frame" shapeId="2" nodeId="3" materialIds="2" castsShadows="true" receiveShadows="true"/>
<TransformGroup name="testAreaStart" translation="-1.8 0 -0.6" nodeId="4">
<TransformGroup name="testAreaEnd" translation="3.6 0.75 1.2" nodeId="5"/>
</TransformGroup>
{col}
<Shape name="pickCollision" shapeId="4" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" nodeId="9" nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="1"/>
</TransformGroup>
</Scene>
</i3D>
'''

VARIANTS = [("tableSolid", True, "Test briefing table (solid)"),
            ("tableNoCollision", False, "Test briefing table (no collision)")]

def picture(path, size):
    im = Image.new("RGBA", (size, size), (45, 50, 46, 255))
    d = ImageDraw.Draw(im); s = size/256
    for x0, x1 in ((72, 84), (172, 184)):
        d.rectangle([x0*s, 130*s, x1*s, 196*s], fill=(40, 44, 48, 255))
    d.polygon([(20*s,112*s),(70*s,80*s),(236*s,80*s),(186*s,112*s)], fill=(176,135,88,255))
    d.rectangle([20*s,112*s,186*s,128*s], fill=(146,107,71,255))
    d.polygon([(186*s,112*s),(236*s,80*s),(236*s,96*s),(186*s,128*s)], fill=(112,80,52,255))
    im.save(path, pixel_format="DXT5")

for key, solid, title in VARIANTS:
    write(f"i3d/{key}.i3d", i3d(solid))
    picture(f"{OUT}/images/{key}.dds", 256)
    write(f"xml/{key}.xml", f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="simplePlaceable">
    <storeData>
        <name>{title}</name>
        <functions><function>Eight-seat contractor briefing table</function></functions>
        <image>images/{key}.dds</image>
        <price>350</price>
        <dailyUpkeep>0</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush>
            <type>placeable</type>
            <category>buildings</category>
            <tab>contractorOffice</tab>
        </brush>
    </storeData>
    <base>
        <filename>i3d/{key}.i3d</filename>
    </base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas>
            <testArea startNode="testAreaStart" endNode="testAreaEnd"/>
        </testAreas>
    </placement>
    <i3dMappings>
        <i3dMapping id="testAreaStart" node="0>2"/>
        <i3dMapping id="testAreaEnd" node="0>2|0"/>
    </i3dMappings>
</placeable>
''')

picture(f"{OUT}/icon.dds", 512)
items = "".join(f'\n        <storeItem xmlFilename="xml/{k}.xml"/>' for k, _, _ in VARIANTS)
write("modDesc.xml", f'''<?xml version="1.0" encoding="utf-8"?>
<modDesc descVersion="116">
    <author>DonLumioni</author>
    <version>0.0.3.0</version>
    <title><en>Contractor Office Furniture (test)</en></title>
    <description><en>Test build: briefing table for checking seat marker fit.</en></description>
    <iconFilename>icon.dds</iconFilename>
    <multiplayer supported="true"/>
    <storeItems>{items}
    </storeItems>
    <constructionCategories>
        <tab categoryName="buildings" name="contractorOffice" title="Contractor Office"/>
    </constructionCategories>
</modDesc>
''')

# Use the binary models made with GIANTS i3dConverter: FS25 gives text-only meshes no working collision.
# If the geometry above changes, convert again and replace the files in i3d_binary/.
for f in os.listdir("i3d_binary"):
    shutil.copy(f"i3d_binary/{f}", f"{OUT}/i3d/{f}")

with zipfile.ZipFile(OUT + ".zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in sorted(files):
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, OUT))
