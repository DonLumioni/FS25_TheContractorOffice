"""0.0.12.0: every approved model. Argument 1: converted 0.0.11.0 folder."""
import io, json, math, os, re, shutil, subprocess, sys, time, zipfile
import numpy as np
from PIL import Image, ImageEnhance
import decor as dc, walls as w, kitchen as kt, plates, rest as R, meeting as mt, staff as sf, keyrack as kr
from playwright.sync_api import sync_playwright

S="kit"; shutil.rmtree(S,ignore_errors=True); shutil.copytree(sys.argv[1],S)
src=open("../co7/build.py").read()
exec(src[src.index("def save_dds_mips"):src.index("maps,normal,gloss=")])
exec(src[src.index("def block(boxes):"):src.index("scene=[]; counts={}")])
HIDE='nonRenderable="true" castsShadows="false" receiveShadows="false"'
TRIGGER='static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"'
SOLID='collisionFilterGroup="0x100000" collisionFilterMask="0x100000"'
def lin(c): return " ".join(f"{(v/255)**2.2:.4f}" for v in c)
def soft(im,k=1.0):
    a=np.asarray(im.convert("RGB"),float); m=a.mean((0,1)); return Image.fromarray(np.clip((m+(a-m)*.55)*k,0,255).astype(np.uint8))
def palette(f,name="S"):
    t=open(f).read(); a=t.index(f"\n{name}={{")+len(name)+2; return eval(t[a:t.index("\ndef ",a)])

# ---------- textures ----------
shade,tn,tg=dc.timber_maps(); b,bn=w.brick_maps(); b=ImageEnhance.Brightness(ImageEnhance.Color(b).enhance(.78)).enhance(.86)
TEX={"panelWalnut":soft(dc.timber_colour(shade,dc.TIMBERS[1][1])),"trimOak":soft(dc.timber_colour(shade,dc.TIMBERS[2][1]),.82),"brick":b,"plate":plates.scenic_image(),
     "staffLabels":sf.atlas(),"cornhillLogo":Image.open("../co10/photos/logo.png"),"jdPatch":Image.open("brand/jd.png"),"mfPatch":Image.open("brand/mf.png"),"keyTags":kr.atlas()}
TEX.update(R.textures())
here=os.getcwd(); T=mt.textures()
for k,im in T.items():
    if k!="map": TEX[k]=im
os.chdir("../co10"); import gallery as ga
for n in ("harvest","forager","sprayer"): TEX["ph_"+n]=ga.photo(n)
os.chdir(here)
os.makedirs("tex",exist_ok=True); tn.save("tex/tn.png"); bn.save("tex/bn.png"); dc.leather_maps()[1].save("tex/ln.png")
for k,im in TEX.items():
    im=im.convert("RGB"); n=1024 if max(im.size)>600 else 512
    im.save(f"tex/{k}.png"); save_dds_mips(im.resize((n,n),Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM) if k not in ("panelWalnut","trimOak","brick") else im.resize((n,n),Image.LANCZOS),f"{S}/images/art/{k}.dds")
T["map"].convert("RGB").crop((341,0,1707,1365)).save("tex/mapIcon.png")
save_dds_mips(bn.convert("RGB"),S+"/images/brickNormal.dds")

# ---------- colour options, copied from existing items ----------
def options(source,kind,default=None):
    blk=re.search(rf"<{kind}Configurations.*?</{kind}Configurations>",open(f"{S}/xml/{source}.xml").read(),re.S).group(0)
    if default is None:
        found=re.search(rf'saveId="{kind}(\d)"[^>]*isDefault="true"',blk) or re.search(rf'isDefault="true"[^>]*saveId="{kind}(\d)"',blk)
        default=int(found.group(1)) if found else 1
    blk=blk.replace(' isDefault="true"','').replace(f'saveId="{kind}{default}"',f'saveId="{kind}{default}" isDefault="true"')
    Image.open(f"{S}/images/colour/{kind}_{default}.dds").convert("RGB").save(f"tex/{kind}.png")
    return (kind,default,blk)
CABINET=options("baseUnit","officeCabinet",3); WORKTOP=options("baseUnit","officeWorktop",2); LEATHER=options("armchair","officeLeather")

# ---------- materials: ("tex",texture,normal,spec) ("solid",rgb,metal,rough) ("cfg",options) ("map",) ----------
def solid(p): return {k:("solid",*v) for k,v in p.items()}
def tex(t,nm=None,spec=.08): return ("tex",t,nm,spec)
walnut=tex("panelWalnut","tn",.4); oak=tex("trimOak","tn",.4)
RS=solid(palette("allpreview.py")); RS["timber"]=walnut; RS["cabinet"]=("cfg",CABINET); RS["leather"]=("cfg",LEATHER)
for k in "s_plan s_mail s_lcd s_dial s_tv s_match s_mag s_aid s_ext s_clock".split(): RS[k]=tex(k,None,.15)
MS=solid(palette("mpreview.py")); MS["timber"]=walnut; MS["map"]=("map",)
for k in T:
    if k!="map": MS[k]=tex(k)
for n in ("harvest","forager","sprayer"): MS["ph_"+n]=tex("ph_"+n)
SS=solid(palette("spreview.py")); SS.update({"timber":oak,"labels":tex("staffLabels"),"logo":tex("cornhillLogo"),"jd":tex("jdPatch"),"mf":tex("mfPatch")})
KR=solid(palette("rpreview.py")); KR.update({"timber":walnut,"tags":tex("keyTags",None,.2)})
KT=solid({"brass":((184,147,74),1,.3),"enamel":((226,214,184),0,.16),"ceramic":((238,236,228),0,.12),"blue":((62,86,128),0,.2),"steel":((196,198,200),1,.25),"black":((26,26,28),0,.4)})
KT.update({"timber":walnut,"plate":tex("plate",None,.9),"cabinet":("cfg",CABINET),"worktop":("cfg",WORKTOP)})
BR=dict(KT); BR.update({"timber":oak,"brick":("tex","brick","bn",.08)})
PAINT=dict(KT); PAINT["timber"]=("solid",(226,220,204),0,.6)

# ---------- geometry helpers ----------
def move(M,t=(0,0,0)):
    out=dc.new(); dc.place(out,M,t=t); return out
def add(*parts):
    out=dc.new()
    for M,t in parts: dc.place(out,M,t=t)
    return out
def pts(M): return np.array([v[0] for m in M.values() for v in m.V])
def bounds_box(M):
    a=pts(M); lo,hi=a.min(0),a.max(0); return [((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2,hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])]
def model(x): return x[0] if isinstance(x,tuple) else x
def mapface(side,y=None,cy=None,z=None):
    """Square face showing the playable area of the map overview, north at the top / far edge."""
    h=side/2; M=dc.new(); uv=[(.25,.25),(.75,.25),(.75,.75),(.25,.75)]
    if y is None: dc.quad(M["map"],[(-h,cy-h,z),(h,cy-h,z),(h,cy+h,z),(-h,cy+h,z)],uv,(0,0,1))
    else: dc.quad(M["map"],[(-h,y,h),(h,y,h),(h,y,-h),(-h,y,-h)],uv,(0,1,0))
    return M
def wallmap():
    M=dc.new(); W=1.55; mt.frame(M,"timber",W,W,.075,.045)
    for c,x,y in (("red",-.28,.18),("red",.20,-.08),("blue",.08,.30),("yellow",.42,-.34),("green",-.45,.40)):
        dc.dome(M[c],(x,y,.034),(0,0,1),.016,.016); dc.tube(M["alu"],[(x,y,.018),(x,y,.035)],.002,k=6)
    dc.cbox(M["brass"],(0,W/2+.045,.012),(.46,.06,.016),.006); mt.sheet(M,"maphead",0,W/2+.045,.022,.44,.048)
    return move(M,(0,1.61,0))
def whiteboard():
    M=move(mt.whiteboard()[0],(0,1.38,0))
    for x in (-.72,.72):
        dc.tube(M["alu"],[(x,.04,-.02),(x,1.90,-.02)],.020,k=12)
        dc.cbox(M["alu"],(x,.025,-.02),(.05,.035,.60),.012)
        for z in (-.30,.26): dc.dome(M["black"],(x,.012,z),(0,-1,0),.024,.012)
    return M
def printer_stand():
    M=dc.new(); t=M["timber"]
    w.wood(t,(0,.595,0),(.66,.035,.54),.008); w.wood(t,(0,.20,0),(.56,.025,.44),.006)
    for x in (-.28,.28):
        for z in (-.22,.22): R.turned_leg(M,x,z,.58,.030)
    dc.place(M,R.printer(),t=(0,.612,-.03)); return M
def cf(fn,t=(0,0,0)): return lambda: move(model(fn()),t)
def table_map(table,side): return lambda: add((table(),(0,0,0)),(mapface(side,y=.7765),(0,0,0)))
def leaf():
    L=dc.new(); w.door_leaf(L); M=dc.new(); dc.place(M,L,t=(.53,0,0)); return M
def frame_only(fn):
    def f():
        keep=w.hung; w.hung=lambda M,o: None
        try: return fn()
        finally: w.hung=keep
    return f
def side(x0,x1,h=2.4): return ((x0+x1)/2,0,0,x1-x0,h,.12)
DOOR=[side(-1,-.53),side(.53,1),(0,2.12,0,1.06,.28,.12)]
def clock_body(): return move(R.clock(hands=False),(0,2.0,0))
def hand(L,width,brass=False):
    M=dc.new(); dc.cbox(M["black"],(0,L*.42,0),(width,L,.004),.0015)
    if brass: dc.dome(M["brass"],(0,0,.002),(0,0,1),.014,.012)
    return M

# ---------- what gets built: key -> (builder, palette, extra) ----------
ITEMS={}
def item(key,fn,pal,**kw): ITEMS[key]=dict(fn=fn,pal=pal,**kw)
def new_item(key,fn,pal,name,price,**kw): item(key,fn,pal,name=name,price=price,**kw)
# walls
for key,fn,name,price,boxes in (("wallPanel",w.panel_wall,"Panelled wall, 2 m",260,[side(-1,1)]),("wallPanelShort",lambda:w.panel_wall(1.0),"Panelled wall, 1 m",150,[side(-.5,.5)]),
    ("wallPanelWindow",w.panel_window,"Panelled wall with window",320,[side(-1,1)])): new_item(key,fn,KT,name,price,boxes=boxes)
new_item("wallPanelDoor",frame_only(w.panel_door),KT,"Panelled wall with door",420,boxes=DOOR,door=True)
for key,fn,name,price,boxes in (("wallBrick",w.brick_wall,"Brick wall, 2 m",220,[side(-1,1)]),("wallBrickShort",lambda:w.brick_wall(1.0),"Brick wall, 1 m",130,[side(-.5,.5)]),
    ("wallBrickWindow",w.brick_window,"Brick wall with window",290,[side(-1,1)])): new_item(key,fn,BR,name,price,boxes=boxes)
new_item("wallBrickDoor",frame_only(w.brick_door),BR,"Brick wall with door",390,boxes=DOOR,door=True)
item("wallSolid",lambda:w.panel_wall(2.0),PAINT,boxes=[side(-1,1)])
item("wallShort",lambda:w.panel_wall(1.0),PAINT,boxes=[side(-.5,.5)])
item("wallWindow",w.panel_window,PAINT,boxes=[side(-1,1)])
item("wallDoor",frame_only(w.panel_door),PAINT,boxes=DOOR,door=True)
# kitchen
def centred(fn): return cf(fn,(0,0,-.30))
for key,fn,name,price,boxes in (("kitchenDresser",kt.dresser,"Country dresser",620,[(0,0,-.03,1.34,.93,.56),(0,.93,-.17,1.34,1.38,.25)]),
    ("kitchenDrawers",kt.drawers,"Country drawer unit",240,[(0,0,.01,.90,.93,.64)]),("rangeCooker",kt.range_cooker,"Range cooker",1400,[(0,0,.03,1.04,1.21,.68)]),
    ("butlerSink",kt.sink,"Butler sink unit",380,[(0,0,.03,.90,.93,.66)]),("fridgeCream",kt.fridge,"Cream fridge freezer",450,[(0,0,.02,.70,1.80,.66)])):
    new_item(key,centred(fn),KT,name,price,boxes=boxes)
# desk kit
for key,fn in (("computer",R.computer),("laptop",R.laptop),("radioBase",R.radio)): item(key,cf(fn,(0,.75,0)),RS)
item("printer",printer_stand,RS); item("wasteBin",R.wastebin,RS)
# meeting room
item("tableRound",R.table_round,RS); item("tableSix",lambda:R.table_long(1.8,.95),RS); item("tableSolid",lambda:R.table_long(2.4,1.1),RS)
item("tableRoundMap",table_map(R.table_round,.78),dict(RS,map=("map",)),map={})
item("tableEightMap",table_map(lambda:R.table_long(2.4,1.1),.96),dict(RS,map=("map",)),map={})
item("meetingChair",R.chair,RS); item("diningChair",R.chair,RS)
item("wallTv",cf(R.walltv,(0,1.72,-.01)),RS)
item("jobBoard",cf(mt.jobboard,(0,1.55,0)),MS); item("whiteboard",whiteboard,MS); item("noticeboard",cf(mt.noticeboard,(0,1.48,0)),MS)
item("wallMap",lambda:add((wallmap(),(0,0,0)),(mapface(1.40,cy=1.61,z=.018),(0,0,0))),MS,map={"board":1.40,"centre":1.61,"lineZ":.0215})
# staff room
for key,fn in (("coffeeTable",R.coffee_table),("poolTable",R.pooltable),("tvStand",R.tvstand),("waterCooler",R.cooler),("coffeeStation",R.coffee_station),("diningTable",R.dining_table)): item(key,fn,RS)
item("keyCabinet",cf(kr.keyrack,(0,0,.02)),KR)
item("lockers",cf(sf.lockers,(0,0,-.25)),SS,boxes=[(0,0,0,1.30,2.16,.52)])
item("ppeStation",cf(sf.ppe,(0,0,-.25)),SS)
new_item("workwearRack",cf(sf.rack,(0,0,-.24)),SS,"Work trousers and boot rack",90)
# washroom and safety
item("washbasin",R.washbasin,RS); item("firstAid",cf(R.firstaid,(0,1.47,0)),RS); item("extinguisher",R.extinguisher,RS)
new_item("toiletPan",R.toilet,RS,"Toilet",150)
item("wallClock",clock_body,RS,clock=True)
NEW=[k for k,v in ITEMS.items() if "name" in v]

# ---------- write i3d and xml ----------
def entries(key,M,pal,dx=0,dy=0,dz=0):
    for n,m in M.items():
        if not m.T: continue
        kind=pal[n]; o=dict(key=key,tex=None,nm=None,solid=((0,0,0),0,.5),x=0,y=0,z=0,turn=0)
        if kind[0]=="solid": o["solid"]=kind[1:]
        elif kind[0]=="tex": o.update(tex=kind[1],nm=kind[2],solid=((0,0,0),0,.5))
        elif kind[0]=="cfg": o.update(tex=kind[1][0],nm="ln" if n=="leather" else "tn" if n=="worktop" else None,solid=((0,0,0),0,.45))
        else: o.update(tex="mapIcon")
        shift=(dx,dy,dz)
        yield dict(o,p=[round(float(v)+shift[j],4) for a in m.V for j,v in enumerate(a[0])],
            n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t])
scene=[]; report={}
for key,it in ITEMS.items():
    pal=it["pal"]; M=model(it["fn"]()); door=it.get("door",False); clock=it.get("clock",False); mp=it.get("map")
    boxes=it.get("boxes") or bounds_box(M)
    scene+=list(entries(key,M,pal))
    if door: scene+=list(entries(key,leaf(),pal,-.53))
    hands=[("hourHand",hand(.11,.016),.060),("minuteHand",hand(.17,.010,True),.066)] if clock else []
    for n,h,z in hands: scene+=list(entries(key,h,pal,0,2.0,z))
    files=[]; mats=[]; shapes=[]
    def fid(f):
        if f not in files: files.append(f)
        return files.index(f)+1
    def material(n):
        for i,(k,_) in enumerate(mats,1):
            if k==n: return i
        i=len(mats)+1; kind=("solid",(8,8,8),0,.9) if n=="hidden" else pal[n]; head=f'<Material name="{n}Mat" materialId="{i}"'
        if kind[0]=="solid":
            c,me,ro=kind[1:]; body=f' diffuseColor="{lin(c)} 1" specularColor="{1-ro:.2f} 1 {me}"/>'
        elif kind[0]=="tex":
            t,nm,spec=kind[1:]; body=f' specularColor="{spec} 1 0"><Texture fileId="{fid(f"../images/art/{t}.dds")}"/>'
            if nm=="tn": body+=f'<Normalmap fileId="{fid("../images/timberNormal.dds")}"/><Glossmap fileId="{fid("../images/timberGloss.dds")}"/>'
            if nm=="bn": body+=f'<Normalmap fileId="{fid("../images/brickNormal.dds")}"/>'
            body+='</Material>'
        elif kind[0]=="cfg":
            k,d,_=kind[1]; body=f' specularColor="0.35 1 0"><Texture fileId="{fid(f"../images/colour/{k}_{d}.dds")}"/>'
            if k=="officeLeather": body+=f'<Normalmap fileId="{fid("../images/leatherNormal.dds")}"/><Glossmap fileId="{fid("../images/leatherGloss.dds")}"/>'
            body+='</Material>'
        else: body=f' specularColor="0.05 1 0"><Texture fileId="{fid("../images/mapPlaceholder.dds")}"/></Material>'
        mats.append((n,head+body+"\n")); return i
    nid=[1]
    def new_id(): nid[0]+=1; return nid[0]
    def shape(name,V,Tr,uv,mat,extra):
        sid=len(shapes)+1; shapes.append(shape_xml(sid,name,V,Tr,uv))
        return f'<Shape name="{name}" nodeId="{new_id()}" shapeId="{sid}" materialIds="{material(mat)}" {extra}/>\n'
    def visuals(M,prefix="",skip=()):
        return "".join(shape(prefix+n,m.V,m.T,pal[n][0]!="solid",n,f'castsShadows="{"false" if n=="map" else "true"}" receiveShadows="true"') for n,m in M.items() if m.T and n not in skip)
    def group(n,inner,attr=""): return f'<TransformGroup name="{n}" nodeId="{new_id()}" {attr}>\n{inner}</TransformGroup>\n'
    skip=("map",) if mp is not None else ()
    top=[("visual",group("visual",visuals(M,skip=skip)))]
    V,Tr=block(boxes)
    top.append(("collision",shape("collision",V,Tr,False,"hidden",f'static="true" {SOLID} {HIDE}')))
    top.append(("pickCollision",shape("pickCollision",V,Tr,False,"hidden",f'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}')))
    if door:
        V,Tr=block([(.53,.02,0,1.04,2.07,.05)])
        inner=visuals(leaf(),"door_")+shape("doorCollision",V,Tr,False,"hidden",f'kinematic="true" {SOLID} {HIDE}')
        top.append(("door",group("door",inner,'translation="-0.53 0 0"')))
        V,Tr=block([(0,-1,0,1.6,2,2.2)])
        top.append(("doorTriggerPos",group("doorTriggerPos",shape("doorTrigger",V,Tr,False,"hidden",f'{TRIGGER} {HIDE}'),'translation="0 1 0"')))
    for n,h,z in hands: top.append((n,group(n,visuals(h,n[0]+"_"),f'translation="0 2 {z}"')))
    if mp is not None:
        m=M["map"]; top.append(("mapFace",shape("mapFace",m.V,m.T,True,"map",'castsShadows="false" receiveShadows="true"')))
        if mp:
            L=dc.new(); dc.quad(L["cream"],[(-.5,-.0025,0),(.5,-.0025,0),(.5,.0025,0),(-.5,.0025,0)],[(0,0)]*4,(0,0,1))
            pal.setdefault("cream",("solid",(208,198,168),0,.8))
            top.append(("mapLine",shape("mapLine",L["cream"].V,L["cream"].T,False,"cream",'castsShadows="false" receiveShadows="true"')))
    end=group("testAreaEnd","",'translation="0.2 0.5 0.2"'); top.append(("testAreaStart",group("testAreaStart",end,'translation="-0.1 0 -0.1"')))
    fx="".join(f'<File fileId="{i}" filename="{f}"/>\n' for i,f in enumerate(files,1))
    put(f"{S}/i3d/{key}.i3d",f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n{fx}</Files>\n<Materials>\n{"".join(m for _,m in mats)}</Materials>\n<Shapes>\n{"".join(shapes)}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{"".join(t for _,t in top)}</TransformGroup>\n</Scene>\n</i3D>\n')
    if os.path.exists(f"{S}/i3d/{key}.i3d.shapes"): os.remove(f"{S}/i3d/{key}.i3d.shapes")

    idx={n:i for i,(n,_) in enumerate(top)}; used=[n for n,m in M.items() if m.T and n not in skip]
    maps=[("testAreaStart",f"0>{idx['testAreaStart']}"),("testAreaEnd",f"0>{idx['testAreaStart']}|0")]
    cfg=""; kind="simplePlaceable"
    coloured=[n for n in used if pal[n][0]=="cfg"]
    if coloured:
        kind="officeColour"
        cfg="".join("\n    "+pal[n][1][2] for n in coloured)+"\n    <officeColour>"+"".join(f'\n        <face node="{n}" kind="{pal[n][1][0]}"/>' for n in coloured)+"\n    </officeColour>"
        maps+=[(n,f"0>0|{used.index(n)}") for n in coloured]
    if door:
        kind="officeRoom"; maps+=[("door",f"0>{idx['door']}"),("doorTrigger",f"0>{idx['doorTriggerPos']}|0")]
        cfg=f'''
    <animatedObjects>
        <animatedObject saveId="{key}Door">
            <animation duration="1.2"><part node="door"><keyFrame time="0" rotation="0 0 0"/><keyFrame time="1.2" rotation="0 -100 0"/></part></animation>
            <controls triggerNode="doorTrigger" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>
        </animatedObject>
    </animatedObjects>'''
    if clock:
        kind="officeClock"; maps+=[(n,f"0>{idx[n]}") for n,_,_ in hands]; cfg='\n    <officeClock hourNode="hourHand" minuteNode="minuteHand"/>'
    if mp is not None:
        kind="officeMap"; maps.append(("mapFace",f"0>{idx['mapFace']}"))
        attrs=""
        if mp:
            maps.append(("mapLine",f"0>{idx['mapLine']}")); attrs=f' lineNode="mapLine" board="{mp["board"]}" centre="{mp["centre"]}" lineZ="{mp["lineZ"]}"'
        cfg=f'\n    <officeMap node="mapFace"{attrs}/>'
    if "name" in it: name,price=it["name"],it["price"]
    else:
        old=open(f"{S}/xml/{key}.xml",encoding="utf-8").read(); name=re.search(r"<name>(.*?)</name>",old).group(1); price=re.search(r"<price>(.*?)</price>",old).group(1)
    ids="".join(f'\n        <i3dMapping id="{a}" node="{p}"/>' for a,p in maps)
    put(f"{S}/xml/{key}.xml",f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="{kind}">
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
    report[key]=sum(len(s) for s in shapes)//1000

# ---------- map script: board size now comes from the XML ----------
p=S+"/scripts/PlaceableOfficeMap.lua"; t,e=read(p); t=t.replace("\r\n","\n")
def swap(a,b):
    global t; assert a in t,a; t=t.replace(a,b)
swap('"Line piece copied along field edges")','''"Line piece copied along field edges")
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#board", "Width of the map face", 1.4)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#centre", "Height of the map centre", 1.61)
    schema:register(XMLValueType.FLOAT, basePath .. ".officeMap#lineZ", "Depth of the field lines", 0.0215)''')
swap("    if not self.isClient then\n        return\n    end\n","""    self.officeMapBoard = self.xmlFile:getValue("placeable.officeMap#board", 1.4)
    self.officeMapCentre = self.xmlFile:getValue("placeable.officeMap#centre", 1.61)
    self.officeMapLineZ = self.xmlFile:getValue("placeable.officeMap#lineZ", 0.0215)
    if not self.isClient then
        return
    end
""")
swap("local board, centre = 1.52, 1.61","local board, centre = self.officeMapBoard, self.officeMapCentre")
swap("0.0225)","self.officeMapLineZ)")
t=re.sub(r"-- Draws the outline of every field\..*\n","-- Draws the outline of every field on upright maps.\n",t)
put(p,t,e)

t,e=read(S+"/modDesc.xml"); assert "<version>0.0.11.0</version>" in t
t=t.replace("<version>0.0.11.0</version>","<version>0.0.12.0</version>")
put(S+"/modDesc.xml",t.replace("</storeItems>","".join(f'    <storeItem xmlFilename="xml/{k}.xml"/>\n    ' for k in NEW)+"</storeItems>"),e)

# ---------- icons and zip ----------
json.dump(scene,open("scene.json","w"))
srv=subprocess.Popen(["python3","-m","http.server","8765","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as pw:
        br=pw.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        for key in ITEMS:
            pg=br.new_page(viewport={"width":768,"height":768}); pg.on("pageerror",lambda e: print(e)); pg.goto("http://127.0.0.1:8765/render.html?icon="+key); pg.wait_for_function("window.done",timeout=300000)
            im=Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA").resize((256,256),Image.LANCZOS); pg.close()
            im.save(f"{S}/images/{key}.dds",pixel_format="DXT5"); im.save(f"icon_{key}.png")
finally: srv.terminate()
cols=8; sheet=Image.new("RGB",(256*cols,256*((len(ITEMS)+cols-1)//cols)),(185,180,172))
for i,key in enumerate(ITEMS): im=Image.open(f"icon_{key}.png"); sheet.paste(im,(256*(i%cols),256*(i//cols)),im)
sheet.save("icons.png")
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q,os.path.relpath(q,S))
print(len(ITEMS),"models;",len(NEW),"new items")
