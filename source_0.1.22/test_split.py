"""Checks the Furniture and Yard folders, apart and together. Arguments: finished 0.1.21.0 folder, Furniture folder, Yard folder."""
import os, re, sys, filecmp, xml.dom.minidom as md
from lupa import LuaRuntime
OLD, FUR, YARD = sys.argv[1:4]; rd = lambda m, p: open(f"{m}/{p}", encoding="utf-8").read(); kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]
ten = "officeBuilding officeMedium officeSmall shedOfficeSmall shedOfficeLarge openOfficeMedium openOfficeLarge chillOut openChill shedBootRoom".split()
listed = lambda m: re.findall(r'<storeItem xmlFilename="([^"]+)"', rd(m, "modDesc.xml")); shown = lambda m: [p for p in listed(m) if "<showInStore>true<" in rd(m, p)]
# every file that is named exists, in the exact spelling, and every node that is named is in the model
for m in (FUR, YARD):
    n = 0; have = {os.path.relpath(os.path.join(r, f), m) for r, _, fs in os.walk(m) for f in fs}; assert not [f for f in have if f.endswith((".exe", ".bat", ".py"))]
    used = set()
    for p in sorted(have):
        if not p.endswith((".xml", ".i3d")) or p.startswith("gui"): continue
        t = open(f"{m}/{p}", encoding="latin-1").read(); md.parse(f"{m}/{p}")
        t = re.sub(r"<(office|yard)Furniture>.*?</\1Furniture>", "", t, flags=re.S)
        for q in re.findall(r'(?:xmlFilename|filename|file)="([^"$]+)"', t) + re.findall(r"<(?:image|filename|iconFilename)>([^<$]+)<", t):
            q = os.path.normpath(os.path.join(os.path.dirname(p), q) if p.endswith(".i3d") else q); used.add(q); n += 1; assert q in have, (m, p, q)
    types = {t.getAttribute("name"): [s.getAttribute("name") for s in t.getElementsByTagName("specialization")] for t in md.parse(f"{m}/modDesc.xml").getElementsByTagName("type")}; nodes = 0
    specs = {s.getAttribute("name") for s in kids(md.parse(f"{m}/modDesc.xml").getElementsByTagName("placeableSpecializations")[0])}
    for p in listed(m):
        d = md.parse(f"{m}/{p}"); assert d.documentElement.getAttribute("type") in [*types, "simplePlaceable"], p
        top = kids(md.parse(f"{m}/{re.search('<base>.*?<filename>(.*?)<', rd(m, p), re.S)[1]}").getElementsByTagName("Scene")[0]); ids = set()
        for e in d.getElementsByTagName("i3dMapping"):
            a, _, b = e.getAttribute("node").partition(">"); x = top[int(a)]
            for q in filter(None, b.split("|")): x = kids(x)[int(q)]
            ids.add(e.getAttribute("id")); nodes += 1
        for q in re.findall(r'(?:node|root|triggerNode|startNode|endNode|widthNode|heightNode|materialNode|genericNode)="([A-Za-z]\w*)"', rd(m, p)): assert q in ids, (p, q)
        if m == YARD:   # each setting in the XML has a script behind it
            for tag in re.findall(r"<(yard(?:Colour|Logo|Award|Furniture))[ >]", rd(m, p)): assert tag.replace("Furniture", "Furnished") in types[d.documentElement.getAttribute("type")], (p, tag)
            assert not re.search(r"<office(Colour|Logo|Award|Furniture|Walls)", rd(m, p))
    print(os.path.basename(m), "items", len(listed(m)), "in the shop", len(shown(m)), "| files named", n, "| nodes", nodes)
# the Furniture mod: the same items as before, only the ten taken out of the shop, and nothing else changed
assert listed(OLD) == listed(FUR) and set(shown(OLD)) - set(shown(FUR)) == {f"xml/{k}.xml" for k in ten} and set(shown(FUR)) < set(shown(OLD))
a = {os.path.relpath(os.path.join(r, f), OLD) for r, _, fs in os.walk(OLD) for f in fs}; b = {os.path.relpath(os.path.join(r, f), FUR) for r, _, fs in os.walk(FUR) for f in fs}; assert a == b
assert {p for p in a if not filecmp.cmp(f"{OLD}/{p}", f"{FUR}/{p}", False)} == {f"xml/{k}.xml" for k in ten} | {"modDesc.xml", "scripts/PlaceableOfficeFire.lua"}
# the Yard: the same buildings, the same price when furnished, and every piece is an item of the Furniture mod
assert set(shown(YARD)) == {f"xml/{k}.xml" for k in ten}
for k in ten:
    o, y = rd(OLD, f"xml/{k}.xml"), rd(YARD, f"xml/{k}.xml"); pr = lambda t: int(re.search(r"<price>(\d+)", t)[1]); extra = re.search(r'name="Furnished" price="(\d+)"', y)
    assert pr(o) == pr(y) + (int(extra[1]) if extra else 0); it = lambda t: re.findall(r'<item filename="[^>]+>', t); assert it(o) == it(y)
    for q in re.findall(r'<item filename="([^"]+)"', y): assert q in shown(FUR), (k, q)
    assert filecmp.cmp(f"{OLD}/i3d/{k}.i3d.shapes", f"{YARD}/i3d/{k}.i3d.shapes", False)
# together: neither mod adds a name the other one has. The game keeps one list of customise choices and XML paths for all mods.
L = LuaRuntime(); L.execute('''types={} paths={} who="" XMLValueType=setmetatable({},{__index=function(_,k) return k end}) MessageType={}
Class=function(a,b) if b then setmetatable(a,{__index=b}) end return {__index=a} end PlaceableConfigurationItem={postLoad=function() end} PlaceableConfigurationItemColor={}
SoundManager={registerSampleXMLPaths=function() end} SpecializationUtil={registerFunction=function(t,n,f) assert(f,n) end,registerEventListener=function(t,e,c) assert(type(c[e])=="function",e) end,registerOverwrittenFunction=function() end}
g_placeableConfigurationManager={addConfigurationType=function(_,n,t,x,c) assert(types[n]==nil,"already in use: "..n) assert(c) types[n]=c end}
schema={register=function(_,t,p) assert(paths[p]==nil or paths[p]==who,p) paths[p]=who end} g_modIsLoaded={} g_modNameToDirectory={}''')
for m in (FUR, YARD):
    for s in md.parse(f"{m}/modDesc.xml").getElementsByTagName("placeableSpecializations")[0].getElementsByTagName("specialization"):
        c = s.getAttribute("className"); L.globals().who = m
        try: L.execute(rd(m, s.getAttribute("filename")))
        except Exception as e: assert m == FUR, (c, e); continue   # some of the Furniture scripts need more of the game than there is here
        L.execute(f'if {c}.initSpecialization then {c}.initSpecialization() end if {c}.registerXMLPaths then {c}.registerXMLPaths(schema,"placeable") end if {c}.registerEventListeners then {c}.registerEventListeners({{}}) end')
print("customise choices:", *sorted(L.globals().types))
for tag in set(re.findall(r"<(\w+)Configurations", "".join(rd(YARD, p) for p in listed(YARD)))): assert L.globals().types[tag] is not None, tag
# "Furnished" can only be picked with the Furniture mod
L.execute('''c=types.yardFurniture a={{},{}} c.postLoad(1,"","","",true,a,{},"") assert(a[1].isSelectable==false and a[2].isSelectable==nil)
g_modIsLoaded.FS25_TheContractorOffice=true g_modNameToDirectory.FS25_TheContractorOffice="f/" a={{},{}} c.postLoad(1,"","","",true,a,{},"") assert(a[1].isSelectable==nil)''')
# the log burner finds the pipe in both chill-out buildings
fire = rd(FUR, "scripts/PlaceableOfficeFire.lua"); L.execute(re.search(r"PlaceableOfficeFire = \{\}", fire)[0] + "\n" + re.search(r"PlaceableOfficeFire\.FLUES = .*", fire)[0] + "\n" + re.search(r"local function findFlue.*?\nend\n", fire, re.S)[0].replace("local ", "", 1))
L.execute('''getWorldTranslation=function(n) return n[1],n[2],n[3] end localToWorld=function(n,x,y,z) return n[1]+x,n[2]+y,n[3]+z end
function try(file) g_currentMission={placeableSystem={placeables={{configFileName=file,rootNode={10,0,20}}}}} return findFlue({rootNode={11.28,0,16.64},baseDirectory="C:/mods/FS25_TheContractorOffice/"}) end
assert(try("C:/mods/FS25_TheContractorOffice/xml/chillOut.xml")) assert(try("C:/mods/FS25_TheContractorsYard/xml/chillOut.xml")) assert(not try("C:/mods/FS25_Other/xml/chillOut.xml"))''')
print("split ok")
