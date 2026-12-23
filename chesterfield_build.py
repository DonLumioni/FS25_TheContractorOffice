"""0.0.9.0: worn leather Chesterfields. Argument 1: the converted 0.0.8.0 mod folder."""
import io, json, os, re, shutil, subprocess, sys, time, zipfile
import numpy as np
from PIL import Image
import chesterfield as c
from playwright.sync_api import sync_playwright

S="kit"; shutil.rmtree(S,ignore_errors=True); shutil.copytree(sys.argv[1],S)
def save_dds_mips(img, path):
    levels=[]; n=img.width
    while n>=1:
        t=img.resize((max(n,4),)*2, Image.LANCZOS); f=io.BytesIO(); t.save(f,"DDS",pixel_format="DXT1"); levels.append(f.getvalue()); n//=2
    h=bytearray(levels[0][:128])
    put=lambda o,v: h.__setitem__(slice(o,o+4), v.to_bytes(4,"little"))
    get=lambda o: int.from_bytes(h[o:o+4],"little")
    put(8,get(8)|0x20000); put(28,len(levels)); put(108,get(108)|0x400008)
    open(path,"wb").write(bytes(h)+b"".join(l[128:] for l in levels))
def read(p):
    raw=open(p,"rb").read(); e="iso-8859-1" if b"iso-8859-1" in raw[:60] else "utf-8"; return raw.decode(e),e
def put(p,t,e="utf-8"): open(p,"wb").write(t.encode(e))

maps,normal,gloss=c.leather_maps()
save_dds_mips(normal,S+"/images/leatherNormal.dds"); save_dds_mips(gloss,S+"/images/leatherGloss.dds")
for i,(n,rgb) in enumerate(c.LEATHERS,1): save_dds_mips(c.leather_colour(maps,rgb),f"{S}/images/colour/officeLeather_{i}.dds")

ITEMS={"armchair":(1,"Chesterfield armchair",450),"sofaTwo":(2,"Chesterfield sofa, 2 seat",700),"sofaThree":(3,"Chesterfield sofa, 3 seat",950)}
SOLID={"brass":'diffuseColor="0.48 0.29 0.07 1" specularColor="0.72 1 1"',"wood":'diffuseColor="0.028 0.011 0.005 1" specularColor="0.65 1 0"',
       "hidden":'diffuseColor="0.03 0.03 0.03 1"'}
HIDE='nonRenderable="true" castsShadows="false" receiveShadows="false"'

def block(boxes):
    V=[];T=[]
    for x,y,z,w,h,d in boxes:
        lo=np.array((x-w/2,y,z-d/2)); size=np.array((w,h,d))
        for axis in range(3):
            u,v=(axis+1)%3,(axis+2)%3
            for side in (0,1):
                q=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    p=np.zeros(3); p[axis]=side; p[u]=a; p[v]=b; q.append(lo+p*size)
                if not side: q=q[::-1]
                n=np.zeros(3); n[axis]=1 if side else -1; k=len(V)
                V+=[(tuple(p),tuple(n),(0,0)) for p in q]; T+=[(k,k+1,k+2),(k,k+2,k+3)]
    return V,T

def shape_xml(sid,name,V,T,uv):
    r=max(np.linalg.norm(p) for p,_,_ in V)
    v="".join(f'<v p="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" n="{n[0]:.4f} {n[1]:.4f} {n[2]:.4f}"'+(f' t0="{t[0]:.4f} {t[1]:.4f}"' if uv else '')+'/>' for p,n,t in V)
    tr="".join(f'<t vi="{a} {b} {d}"/>' for a,b,d in T)
    return (f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(V)}" normal="true"'+(' uv0="true"' if uv else '')+
            f'>{v}</Vertices><Triangles count="{len(T)}">{tr}</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{len(T)*3}"/></Subsets></IndexedTriangleSet>\n')

scene=[]; counts={}
for key,(seats,name,price) in ITEMS.items():
    meshes,boxes=c.chesterfield(seats)
    for k,m in meshes.items():
        scene.append(dict(seats=seats,mat=k,col=0,x=0,z=0,turn=0,p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],
                          u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    counts[key]=sum(len(m.T) for m in meshes.values())
    mats=('<Material name="leatherMat" materialId="1"><Texture fileId="1"/><Normalmap fileId="2"/><Glossmap fileId="3"/></Material>\n'
          +"".join(f'<Material name="{n}Mat" materialId="{i}" {a}/>\n' for i,(n,a) in enumerate(SOLID.items(),2)))
    files="".join(f'<File fileId="{i}" filename="../images/{f}"/>\n' for i,f in enumerate(("colour/officeLeather_1.dds","leatherNormal.dds","leatherGloss.dds"),1))
    shapes=""; nodes=""; vis='castsShadows="true" receiveShadows="true"'
    for sid,(k,mid) in enumerate((("leather",1),("brass",2),("wood",3)),1):
        shapes+=shape_xml(sid,k,meshes[k].V,meshes[k].T,k=="leather")
        nodes+=f'<Shape name="{k}" nodeId="{sid+1}" shapeId="{sid}" materialIds="{mid}" {vis}/>\n'
    V,T=block(boxes); shapes+=shape_xml(4,"block",V,T,False)
    nodes+=('<TransformGroup name="testAreaStart" nodeId="5" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="6" translation="0.2 0.5 0.2"/>\n</TransformGroup>\n'
            f'<Shape name="collision" nodeId="7" shapeId="4" materialIds="4" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n'
            f'<Shape name="pickCollision" nodeId="8" shapeId="4" materialIds="4" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n')
    put(f"{S}/i3d/{key}.i3d",f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n{files}</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapes}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n')
    if os.path.exists(f"{S}/i3d/{key}.i3d.shapes"): os.remove(f"{S}/i3d/{key}.i3d.shapes")

    t,e=read(f"{S}/xml/{key}.xml")
    t=re.sub(r"<name>[^<]*</name>",f"<name>{name}</name>",t,count=1); t=re.sub(r"<price>\d+</price>",f"<price>{price}</price>",t)
    rows="".join(f'\n        <officeLeatherConfiguration name="{n}" color="{" ".join(f"{(v/255)**2.2:.4f}" for v in rgb)}" saveId="officeLeather{i}"'+(' isDefault="true"' if i==1 else '')+'/>' for i,(n,rgb) in enumerate(c.LEATHERS,1))
    t=re.sub(r"\s*<officeFabricConfigurations.*?</officeFabricConfigurations>",f'\n    <officeLeatherConfigurations title="Leather colour">{rows}\n    </officeLeatherConfigurations>',t,flags=re.S)
    t=re.sub(r"<officeColour>.*?</officeColour>",'<officeColour>\n        <face node="leather" kind="officeLeather"/>\n    </officeColour>',t,flags=re.S)
    t=re.sub(r"<i3dMappings>.*?</i3dMappings>",'<i3dMappings>\n        <i3dMapping id="testAreaStart" node="0>3"/>\n        <i3dMapping id="testAreaEnd" node="0>3|0"/>\n        <i3dMapping id="leather" node="0>0"/>\n    </i3dMappings>',t,flags=re.S)
    put(f"{S}/xml/{key}.xml",t,e)

p=S+"/scripts/PlaceableOfficeColour.lua"; t,e=read(p)
assert 'name = "officeFabric"' in t
put(p,t.replace('PlaceableOfficeColour.KINDS = { ','PlaceableOfficeColour.KINDS = { { name = "officeLeather", title = "Leather colour" }, '),e)
t,e=read(S+"/modDesc.xml"); assert "<version>0.0.8.0</version>" in t
put(S+"/modDesc.xml",t.replace("<version>0.0.8.0</version>","<version>0.0.9.0</version>"),e)

# menu pictures, rendered smooth
json.dump(scene,open("render/scene.json","w"))
srv=subprocess.Popen(["python3","-m","http.server","8765","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as pw:
        br=pw.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        for key,(seats,_,_) in ITEMS.items():
            pg=br.new_page(viewport={"width":768,"height":768}); pg.goto(f"http://127.0.0.1:8765/render/icon.html?s={seats}"); pg.wait_for_function("window.done",timeout=240000)
            png=pg.screenshot(omit_background=True); pg.close()
            im=Image.open(io.BytesIO(png)).convert("RGBA").resize((256,256),Image.LANCZOS)
            im.save(f"{S}/images/{key}.dds",pixel_format="DXT5"); im.save(f"icon_{key}.png")
finally: srv.terminate()
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q,os.path.relpath(q,S))
print(counts)
