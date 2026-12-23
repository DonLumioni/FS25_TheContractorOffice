"""0.0.11.0: office character set, framed photographs and company sign. Argument 1: converted 0.0.10.0 folder."""
import io, json, math, os, re, shutil, subprocess, sys, time, zipfile
import numpy as np
from PIL import Image
import decor as dc, gallery as ga
from playwright.sync_api import sync_playwright

S="kit"; shutil.rmtree(S,ignore_errors=True); shutil.copytree(sys.argv[1],S)
src=open("../co7/build.py").read()
exec(src[src.index("def save_dds_mips"):src.index("maps,normal,gloss=")])
exec(src[src.index("def block(boxes):"):src.index("scene=[]; counts={}")])
HIDE='nonRenderable="true" castsShadows="false" receiveShadows="false"'
os.makedirs(S+"/images/art",exist_ok=True)
atlas,bgloss=dc.spine_atlas(); shade,tn,tg=dc.timber_maps(); maps,ln,lg=dc.leather_maps()
ln.save("tex/ln.png"); tn.save("tex/tn.png")
TEX={"books":("art/books",atlas),"rug":("art/rug",dc.rug_image()),"leaf":("art/leaf",dc.leaf_image())}
for n in ga.SHOTS: TEX["ph_"+n]=("art/"+n,ga.photo(n))
TEX["ph_logo"]=("art/cornhill",ga.logo())
for k,(f,im) in TEX.items():
    im=im.convert("RGB").resize((max(im.size),)*2 if max(im.size)&(max(im.size)-1)==0 else (1024,1024),Image.LANCZOS)
    save_dds_mips(im,f"{S}/images/{f}.dds"); im.save(f"tex/{k}.png")
save_dds_mips(bgloss,S+"/images/art/booksGloss.dds")
dc.timber_colour(shade,dc.TIMBERS[1][1]).save("tex/timber.png")

def lin(c): return " ".join(f"{(v/255)**2.2:.4f}" for v in c)
SOLIDS=dict(dc.SOLID); SOLIDS["mount"]=((236,229,210),0,.9)
ITEMS={ # key: builder, name, price
 "bookcase":(dc.bookcase,"Library bookcase",650),"rug":(dc.rug,"Persian rug",400),"coatStand":(dc.coatstand,"Coat stand with wax jacket",120),
 "plant":(dc.plant,"Plant in a brass pot",90),"trophies":(dc.trophies,"Trophy cabinet",550),
 "wallPictures":(ga.set_one,"Farm photographs, row of three",120),"wallPicturesTwo":(ga.set_two,"Farm photographs, set of four",150),
 "wallPicturesYard":(ga.set_yard,"Cornhill yard photographs",150),
 "photoLarge":(ga.large,"Harvest photograph, large",180),"signCornhill":(ga.sign,"Cornhill company sign",200)}
def smap(k):
    if k=="timber": return ("timber","tn",((0,0,0),0,.4))
    if k in TEX: return (k,None,((0,0,0),0,{"books":.45,"leaf":.45,"rug":1}.get(k,.55)))
    return (None,"ln" if k=="wax" else None,SOLIDS[k])
scene=[]; report={}
for key,(fn,name,price) in ITEMS.items():
    meshes,boxes=fn(); used=[(k,m) for k,m in meshes.items() if m.T]
    for k,m in used:
        tex,nm,solid=smap(k)
        scene.append(dict(key=key,tex=tex,nm=nm,solid=solid,x=0,y=0,z=0,turn=0,p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],
                          u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    files=[]; mats=""; shapes=""; nodes=""
    def fid(f):
        if f not in files: files.append(f)
        return files.index(f)+1
    for i,(k,m) in enumerate(used,1):
        uv=True
        if k=="timber": body=f'><Texture fileId="{fid("../images/colour/officeTimber_2.dds")}"/><Normalmap fileId="{fid("../images/timberNormal.dds")}"/><Glossmap fileId="{fid("../images/timberGloss.dds")}"/></Material>'
        elif k=="books": body=f'><Texture fileId="{fid("../images/art/books.dds")}"/><Glossmap fileId="{fid("../images/art/booksGloss.dds")}"/></Material>'
        elif k in TEX: body=f' specularColor="{.55 if k=="leaf" else .12 if k=="rug" else .35} 1 0"><Texture fileId="{fid(f"../images/{TEX[k][0]}.dds")}"/></Material>'
        else:
            c,me,ro=SOLIDS[k]; extra=f'<Normalmap fileId="{fid("../images/leatherNormal.dds")}"/>' if k=="wax" else ""
            body=f' diffuseColor="{lin(c)} 1" specularColor="{1-ro:.2f} 1 {me}">{extra}</Material>'; uv=(k=="wax")
        mats+=f'<Material name="{k}Mat" materialId="{i}"{body}\n'
        shapes+=shape_xml(i,k,m.V,m.T,uv)
        nodes+=f'<Shape name="{k}" nodeId="{i+1}" shapeId="{i}" materialIds="{i}" castsShadows="true" receiveShadows="true"/>\n'
    n=len(used); hid=n+1
    mats+=f'<Material name="hiddenMat" materialId="{hid}" diffuseColor="0.03 0.03 0.03 1"/>\n'
    if key=="rug": boxes=[(0,0,0,3.0,.02,2.0)]
    V,T=block(boxes); shapes+=shape_xml(hid,"block",V,T,False)
    nodes+=f'<TransformGroup name="testAreaStart" nodeId="{n+2}" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="{n+3}" translation="0.2 0.5 0.2"/>\n</TransformGroup>\n'
    if key!="rug":
        nodes+=f'<Shape name="collision" nodeId="{n+4}" shapeId="{hid}" materialIds="{hid}" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n'
    nodes+=f'<Shape name="pickCollision" nodeId="{n+5}" shapeId="{hid}" materialIds="{hid}" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n'
    fx="".join(f'<File fileId="{i}" filename="{f}"/>\n' for i,f in enumerate(files,1))
    put(f"{S}/i3d/{key}.i3d",f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n{fx}</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapes}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n')
    if os.path.exists(f"{S}/i3d/{key}.i3d.shapes"): os.remove(f"{S}/i3d/{key}.i3d.shapes")
    wood="timber" in dict(used); cfg=""; maps_=[("testAreaStart",f"0>{n}"),("testAreaEnd",f"0>{n}|0")]
    if wood:
        rows="".join(f'\n        <officeTimberConfiguration name="{nm}" color="{lin(rgb)}" saveId="officeTimber{i}"'+(' isDefault="true"' if i==2 else '')+'/>' for i,(nm,rgb) in enumerate(dc.TIMBERS,1))
        cfg=f'\n    <officeTimberConfigurations title="Wood">{rows}\n    </officeTimberConfigurations>\n    <officeColour>\n        <face node="timber" kind="officeTimber"/>\n    </officeColour>'
        maps_.append(("timber",f"0>{[k for k,_ in used].index('timber')}"))
    ids="".join(f'\n        <i3dMapping id="{a}" node="{p}"/>' for a,p in maps_)
    put(f"{S}/xml/{key}.xml",f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="{"officeColour" if wood else "simplePlaceable"}">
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
    <i3dMappings>{ids}
    </i3dMappings>
</placeable>
''')
    report[key]=sum(len(m.T) for _,m in used)

t,e=read(S+"/modDesc.xml"); assert "<version>0.0.10.0</version>" in t
t=t.replace("<version>0.0.10.0</version>","<version>0.0.11.0</version>")
new="".join(f'\n        <storeItem xmlFilename="xml/{k}.xml"/>' for k in ("wallPicturesTwo","wallPicturesYard","photoLarge","signCornhill"))
a='<storeItem xmlFilename="xml/wallPictures.xml"/>'; assert a in t
put(S+"/modDesc.xml",t.replace(a,a+new),e)

json.dump(scene,open("scene_all.json","w"))
def place(where):
    return [dict(o,x=x,y=y,z=z,turn=r) for o in scene if o["key"] in where for x,y,z,r in [where[o["key"]]]]
json.dump(scene,open("scene.json","w"))
srv=subprocess.Popen(["python3","-m","http.server","8765","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as pw:
        br=pw.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        def shoot(url,w,h,**kw):
            pg=br.new_page(viewport={"width":w,"height":h}); pg.on("pageerror",lambda e: print(e)); pg.goto("http://127.0.0.1:8765/render.html?"+url); pg.wait_for_function("window.done",timeout=300000); png=pg.screenshot(**kw); pg.close(); return png
        for key in ITEMS:
            im=Image.open(io.BytesIO(shoot("icon="+key,768,768,omit_background=True))).convert("RGBA").resize((256,256),Image.LANCZOS)
            im.save(f"{S}/images/{key}.dds",pixel_format="DXT5"); im.save(f"icon_{key}.png")
        json.dump(place({"wallPicturesYard":(0,0,0,0)}),open("yard.json","w"))
        open("yard.png","wb").write(shoot("view=yard",1400,800))
        json.dump(place({"signCornhill":(-2.0,.1,0,0),"photoLarge":(-.35,.3,0,0),"wallPictures":(1.6,.45,0,0),"wallPicturesTwo":(1.6,-.42,0,0)}),open("wall.json","w"))
        open("wall.png","wb").write(shoot("view=wall",1400,800))
        json.dump(place({"bookcase":(-1.55,0,-.75,.2),"rug":(.05,0,.45,0),"coatStand":(-2.45,0,.25,.3),"plant":(.0,0,-.15,0),"trophies":(1.6,0,-.75,-.2),"wallPictures":(0,0,-1.0,0)}),open("scene.json","w"))
        open("room.png","wb").write(shoot("view=scene",1400,800))
finally: srv.terminate()
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q,os.path.relpath(q,S))
print(report)
