"""0.0.10.0: office set in polished timber and leather, plus the oval boardroom table. Argument 1: converted 0.0.9.0 folder."""
import io, json, math, os, re, shutil, subprocess, sys, time, zipfile, glob
import numpy as np
from PIL import Image
import office as o
from playwright.sync_api import sync_playwright

S="kit"; shutil.rmtree(S,ignore_errors=True); shutil.copytree(sys.argv[1],S)
exec(open("../co7/build.py").read().split('def save_dds_mips')[1].join(['def save_dds_mips','']) if False else "")
src=open("../co7/build.py").read()
exec(src[src.index("def save_dds_mips"):src.index("maps,normal,gloss=")])            # dds, read, put
exec(src[src.index("def block(boxes):"):src.index("scene=[]; counts={}")])           # collision boxes, mesh xml
HIDE='nonRenderable="true" castsShadows="false" receiveShadows="false"'
old=open("../co6/build.py").read()
env={}; exec(old[:old.index("# ---------- office and meeting")],env)
exec(old[old.index("computer = ["):old.index("cabinet = [")],env)

def computer_meshes():
    out={}
    for colour,faces in env["computer"]:
        m=out.setdefault("pc_"+colour,o.Mesh())
        for f in faces:
            n=env["normal"](f); k=len(m.V)
            m.V+=[(tuple(p),n,(0,0)) for p in f]; m.T+=[(k,k+i,k+i+1) for i in range(1,len(f)-1)]
    return out

maps,ln,lg=o.leather_maps(); shade,tn,tg=o.timber_maps()
save_dds_mips(tn,S+"/images/timberNormal.dds"); save_dds_mips(tg,S+"/images/timberGloss.dds")
for i,(n,rgb) in enumerate(o.TIMBERS,1): save_dds_mips(o.timber_colour(shade,rgb),f"{S}/images/colour/officeTimber_{i}.dds")

SOLID={"brass":'diffuseColor="0.48 0.29 0.07 1" specularColor="0.72 1 1"',"card":'diffuseColor="0.72 0.66 0.5 1" specularColor="0.2 1 0"',
       "black":'diffuseColor="0.008 0.007 0.006 1" specularColor="0.55 1 0"'}
for c in ("charcoal","screen","red","white"):
    r,g,b=env["C"][c]; SOLID["pc_"+c]=f'diffuseColor="{r} {g} {b} 1" specularColor="0.3 1 0"'

KINDS={"officeLeather":("Leather colour",o.LEATHERS),"officeTimber":("Wood",o.TIMBERS)}
FACE={"leather":("officeLeather","../images/leatherNormal.dds","../images/leatherGloss.dds"),"timber":("officeTimber","../images/timberNormal.dds","../images/timberGloss.dds")}
# key: name, price, default leather, default wood (1 based)
ITEMS={"sofaL":("Chesterfield sofa, L-shaped",1500,1,2),"officeDesk":("Partner's desk",900,4,2),"officeDeskComputer":("Partner's desk with computer",1100,4,2),
       "officeChair":("Captain's chair",350,1,2),"filingCabinet":("Filing cabinet",300,1,2),"tableBoardroom":("Oval boardroom table",2400,1,2)}
def geometry(key):
    if key=="officeDeskComputer":
        M,boxes=o.desk(); M.update(computer_meshes()); return M,boxes
    return o.ITEMS[key]()

scene=[]; report={}
for key,(name,price,dl,dt) in ITEMS.items():
    meshes,boxes=geometry(key)
    used=[(k,m) for k,m in meshes.items() if m.T]
    default={"officeLeather":dl,"officeTimber":dt}
    for k,m in used:
        rgb=None
        if k.startswith("pc_"): rgb=list(env["C"][k[3:]])
        scene.append(dict(key=key,mat=k,rgb=rgb,col=dl-1,tc=dt-1,x=0,z=0,turn=0,p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],
                          u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    files=[]; mats=""; shapes=""; nodes=""; paths={}; faces={}
    def fid(f):
        if f not in files: files.append(f)
        return files.index(f)+1
    vis='castsShadows="true" receiveShadows="true"'
    for i,(k,m) in enumerate(used,1):
        if k in FACE:
            kind,nm,gl=FACE[k]; faces[k]=kind
            mats+=(f'<Material name="{k}Mat" materialId="{i}"><Texture fileId="{fid(f"../images/colour/{kind}_{default[kind]}.dds")}"/>'
                   f'<Normalmap fileId="{fid(nm)}"/><Glossmap fileId="{fid(gl)}"/></Material>\n')
        else:
            mats+=f'<Material name="{k}Mat" materialId="{i}" {SOLID[k]}/>\n'
        shapes+=shape_xml(i,k,m.V,m.T,k in FACE)
        nodes+=f'<Shape name="{k}" nodeId="{i+1}" shapeId="{i}" materialIds="{i}" {vis}/>\n'; paths[k]=f"0>{i-1}"
    n=len(used); hid=n+1
    mats+=f'<Material name="hiddenMat" materialId="{hid}" diffuseColor="0.03 0.03 0.03 1"/>\n'
    V,T=block(boxes); shapes+=shape_xml(hid,"block",V,T,False)
    nodes+=(f'<TransformGroup name="testAreaStart" nodeId="{n+2}" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="{n+3}" translation="0.2 0.5 0.2"/>\n</TransformGroup>\n'
            f'<Shape name="collision" nodeId="{n+4}" shapeId="{hid}" materialIds="{hid}" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n'
            f'<Shape name="pickCollision" nodeId="{n+5}" shapeId="{hid}" materialIds="{hid}" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n')
    fx="".join(f'<File fileId="{i}" filename="{f}"/>\n' for i,f in enumerate(files,1))
    put(f"{S}/i3d/{key}.i3d",f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n{fx}</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapes}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n')
    if os.path.exists(f"{S}/i3d/{key}.i3d.shapes"): os.remove(f"{S}/i3d/{key}.i3d.shapes")

    cfg=""
    for kind in dict.fromkeys(faces.values()):
        title,opts=KINDS[kind]
        rows="".join(f'\n        <{kind}Configuration name="{nm}" color="{" ".join(f"{(v/255)**2.2:.4f}" for v in rgb)}" saveId="{kind}{i}"'+(' isDefault="true"' if i==default[kind] else '')+'/>' for i,(nm,rgb) in enumerate(opts,1))
        cfg+=f'\n    <{kind}Configurations title="{title}">{rows}\n    </{kind}Configurations>'
    lines="".join(f'\n        <face node="{k}" kind="{v}"/>' for k,v in faces.items())
    ids="".join(f'\n        <i3dMapping id="{a}" node="{p}"/>' for a,p in [("testAreaStart",f"0>{n}"),("testAreaEnd",f"0>{n}|0")]+[(k,paths[k]) for k in faces])
    put(f"{S}/xml/{key}.xml",f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="officeColour">
    <storeData>
        <name>{name}</name>
        <functions><function>Contractor office furniture</function></functions>
        <image>images/{key}.dds</image>
        <price>{price}</price>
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
    <base><filename>i3d/{key}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>{cfg}
    <officeColour>{lines}
    </officeColour>
    <i3dMappings>{ids}
    </i3dMappings>
</placeable>
''')
    report[key]=sum(len(m.T) for _,m in used)

p=S+"/scripts/PlaceableOfficeColour.lua"; t,e=read(p)
fab='{ name = "officeFabric", title = "Fabric colour" }, '
assert fab in t
assert not any('officeFabric' in read(x)[0] for x in glob.glob(S+"/xml/*.xml"))
put(p,t.replace(fab,'{ name = "officeTimber", title = "Wood" }, '),e)
for f in glob.glob(S+"/images/colour/officeFabric_*.dds"): os.remove(f)
t,e=read(S+"/modDesc.xml"); assert "<version>0.0.9.0</version>" in t
t=t.replace("<version>0.0.9.0</version>","<version>0.0.10.0</version>")
t=t.replace('<storeItem xmlFilename="xml/tableSolid.xml"/>','<storeItem xmlFilename="xml/tableSolid.xml"/>\n        <storeItem xmlFilename="xml/tableBoardroom.xml"/>')
assert "xml/tableBoardroom.xml" in t
put(S+"/modDesc.xml",t,e)

json.dump(scene,open("scene.json","w"))
srv=subprocess.Popen(["python3","-m","http.server","8765","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as pw:
        br=pw.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        for key in ITEMS:
            pg=br.new_page(viewport={"width":768,"height":768}); pg.on("pageerror",lambda e: print(e))
            pg.goto(f"http://127.0.0.1:8765/icon.html?s={key}"); pg.wait_for_function("window.done",timeout=240000)
            png=pg.screenshot(omit_background=True); pg.close()
            im=Image.open(io.BytesIO(png)).convert("RGBA").resize((256,256),Image.LANCZOS)
            im.save(f"{S}/images/{key}.dds",pixel_format="DXT5"); im.save(f"icon_{key}.png")
        # table preview with chairs round it
        look={"tableBoardroom":[(0,0,0)],"officeChair":[(x,-1.02,0) for x in (-1.25,0,1.25)]+[(x,1.02,math.pi) for x in (-1.25,0,1.25)]+[(-2.55,0,math.pi/2),(2.55,0,-math.pi/2)]}
        json.dump([dict(s,x=x,z=z,turn=a) for s in scene if s["key"] in look for x,z,a in look[s["key"]]],open("scene.json","w"))
        pg=br.new_page(viewport={"width":1400,"height":800}); pg.goto("http://127.0.0.1:8765/table.html"); pg.wait_for_function("window.done",timeout=300000); pg.screenshot(path="boardroom.png")
finally: srv.terminate()
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q,os.path.relpath(q,S))
print(report)
