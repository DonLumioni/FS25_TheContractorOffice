"""Runs the three scripts against the real XML and i3d files with a stand-in for the game, then draws what they placed."""
import re, os, glob, math, xml.dom.minidom as m, numpy as np
from lupa import LuaRuntime
from PIL import Image, ImageDraw
S = "build/"; kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]
for f in glob.glob(S + "xml/*.xml") + [S + "modDesc.xml"]: m.parse(f)
md = m.parse(S + "modDesc.xml"); types = {t.getAttribute("name") for t in md.getElementsByTagName("type")} | {"simplePlaceable"}
for e in md.getElementsByTagName("storeItem"): assert m.parse(S + e.getAttribute("xmlFilename")).documentElement.getAttribute("type") in types
print("to convert:", sorted(os.path.basename(f) for f in glob.glob(S + "i3d/*.i3d") if not os.path.exists(f + ".shapes")))
for f in glob.glob(S + "i3d/*.i3d"):
    for x in re.findall(r'filename="(\.\./[^"]+)"', open(f, encoding="utf-8", errors="replace").read()): assert os.path.exists(S + "i3d/" + x), (f, x)
def load(key):
    d = m.parse(S + f"i3d/{key}.i3d"); sh = {}
    for s in d.getElementsByTagName("IndexedTriangleSet"):
        V = np.array([[float(x) for x in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]); T = np.array([[int(x) for x in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]); N = np.array([[float(x) for x in v.getAttribute("n").split()] for v in s.getElementsByTagName("v")])
        assert np.isfinite(V).all() and np.isfinite(N).all() and T.max() < len(V); 
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); dots = (fn * N[T].mean(1)).sum(1); bad = (dots < -1e-12).sum()
        if bad: print("   facing", key, s.getAttribute("name"), bad, "of", len(T))
        sh[s.getAttribute("shapeId")] = (V, T)
    top = kids(d.getElementsByTagName("Scene")[0])[0]; return [(c.getAttribute("name"), *sh[c.getAttribute("shapeId")]) for c in kids(top) if c.tagName == "Shape"], d
OV, _ = load("officeOverlay"); LE, _ = load("officeLetters"); _, D = load("tractorDisplay")
top = kids(D.getElementsByTagName("Scene")[0]); x = m.parse(S + "xml/tractorDisplay.xml")
for e in x.getElementsByTagName("i3dMapping"):
    a, _, b = e.getAttribute("node").partition(">"); n = top[int(a)]
    for q in filter(None, b.split("|")): n = kids(n)[int(q)]
    print("  ", e.getAttribute("id"), "->", n.getAttribute("name"))
MOCK = '''nodes={}; nid=0; function new(kind,src) nid=nid+1; nodes[nid]={kind=kind,src=src,vis=true,t={0,0,0},s={1,1,1}}; return nid end
g_i3DManager={loadSharedI3DFile=function(_,f) return new("root",string.find(f,"Letters") and "LE" or "OV"),7 end,releaseSharedI3DFile=function() end}
getChildAt=function(n,i) local k=nodes[n]; if k.kind=="root" then return new("top",k.src) end; assert(i>=0 and i<count(k.src),"child "..i); return new("shape",k.src..":"..i) end
clone=function(n) assert(not nodes[n].deleted); return new("shape",nodes[n].src) end; link=function(p,n) nodes[n].parent=p end; createTransformGroup=function(n) return new("group",n) end
delete=function(n) assert(not nodes[n].deleted); nodes[n].deleted=true end; setTranslation=function(n,x,y,z) assert(x and y and z); nodes[n].t={x,y,z} end; setRotation=function() end
setScale=function(n,x,y,z) assert(x and y and z); nodes[n].s={x,y,z} end; setVisibility=function(n,v) nodes[n].vis=v end
Logging={info=function() end,warning=function() error("warn") end}; Utils={getFilename=function(a,b) return (b or "")..a end}
PlaceablePropertyState={CONSTRUCTION_PREVIEW=1}; MessageType={HOUR_CHANGED=4,PLAYER_FARM_CHANGED=1,PLAYER_CREATED=2,FARMLAND_OWNER_CHANGED=3}
g_messageCenter={subscribe=function(_,m) assert(m) end,unsubscribeAll=function() end}
g_farmManager={getFarmById=function(_,i) return {name="My Farm"} end}
g_farmlandManager={getFarmlandIdAtWorldPosition=function(_,x,z) return (x>-600 and x<200 and z>-300 and z<500) and 1 or 2 end,getFarmlandOwner=function(_,i) return i end}
g_currentMission={getFarmId=function() return 1 end,terrainSize=2048,environment={currentYear=4,currentPeriod=2},TheContractor={Company={getCompanyName=function(self,id) return firm end}}}'''
def make(script, key, el):
    L = LuaRuntime(unpack_returned_tuples=True); L.globals().count = lambda s: len(LE if s == "LE" else OV); L.execute(MOCK); L.execute(open(S + f"scripts/{script}.lua", encoding="utf-8").read())
    e = m.parse(S + f"xml/{key}.xml").getElementsByTagName(el)[0]
    def get(_, k, default=None, *a):
        v = e.getAttribute(k.split("#")[1]); 
        if k.endswith("#root"): return L.eval('new("item","item")')
        return default if v == "" else True if v == "true" else float(v)
    self = L.table(isClient=True, baseDirectory="", i3dMappings=1, components=1); self.xmlFile = L.table(getValue=get); self.getOwnerFarmId = lambda s: 1
    C = L.globals()[script]
    for n in ("updateOfficeAward", "updateOfficeLand"):
        if C[n]: self[n] = C[n]
    return L, C, self
def paint(L, scale, x0, y1, size, bg, colours):
    im = Image.new("RGB", (size[0] * 2, size[1] * 2), bg); d = ImageDraw.Draw(im, "RGBA"); out = []
    for i in range(1, L.globals().nid + 1):
        n = L.globals().nodes[i]
        if n.kind == "shape" and n.parent and n.vis and not n.deleted: out.append((n.t[3], n))
    for z, n in sorted(out, key=lambda q: q[0]):
        src, i = n.src.split(":"); name, V, T = (LE if src == "LE" else OV)[int(i)]
        P = V[:, :2] * [n.s[1], n.s[2]] + [n.t[1], n.t[2]]; P = np.c_[(P[:, 0] - x0) * scale * 2, (y1 - P[:, 1]) * scale * 2]
        for t in T: d.polygon([tuple(P[k]) for k in t], fill=colours.get(name, (50, 36, 16)))
    return im.resize(size, Image.LANCZOS), len(out)
sheets = []
def plaque(firm, year, expect):
    L, C, s = make("PlaceableOfficeAward", "tractorDisplay", "officeAward"); L.globals().firm = firm; L.globals().g_currentMission.environment.currentYear = year
    C.onLoad(s); C.onFinalizePlacement(s); assert C.getTitle() == expect, C.getTitle(); im, n = paint(L, 1000, -.34, .53, (680, 200), (206, 170, 92), {}); sheets.append(im); return L, C, s
L, C, s = plaque("Green Valley Contracting", 4, "Best New Contracting Firm of Year 3")
L.globals().g_currentMission.environment.currentYear = 5; L.globals().firm = "New Name"; s.updateOfficeAward(s); print("after a year and rename:", s.officeAward.signature.replace("\n", " | ")); C.onDelete(s)
plaque("J & Ł Müller-Őry's Agri \"Söhne\" (2026) Ltd, Иванов", 1, "Best New Contracting Firm"); plaque("Bob", 2027, "Best New Contracting Firm of 2026"); plaque(None, 2, "Best New Contracting Firm of Year 1")
L, C, s = make("PlaceableOfficeLand", "wallMap", "officeLand"); C.onLoad(s); C.onFinalizePlacement(s)
im, n = paint(L, 480, -.7, .7, (672, 672), (134, 132, 108), {"landFill": (70, 190, 60, 105), "landEdge": (20, 80, 20), "keyPanel": (226, 221, 200), "keyText": (30, 50, 34)})
sh = Image.new("RGB", (1380, 820), "white")
for i, q in enumerate(sheets): sh.paste(q, (0, i * 205))
sh.paste(im, (700, 0)); sh.save("test.png")
