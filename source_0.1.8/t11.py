"""Runs the farmland script with a made-up map and draws the result."""
import test2
from test2 import *
from PIL import Image, ImageDraw
def run(key, extra=""):
    L, C, s = make2("PlaceableOfficeLand", key, "officeLand"); L.execute(open(S + "scripts/PlaceableOfficeWeather.lua", encoding="utf-8").read())
    L.execute('''unpack=unpack or table.unpack; deleted=0; pts={} ; getWorldTranslation=function(p) return p[1],0,p[2] end
    local function f(n,x,z,w,h,own) return {getName=function() return n end,farmland={id=own and 1 or 2},getCenterOfFieldWorldPosition=function() return x,z end,getPolygonPoints=function() return {{x-w/2,z-h/2},{x+w/2,z-h/2},{x+w/2,z+h/2},{x-w/2,z+h/2}} end} end
    g_fieldManager={fields={}}; for r=0,6 do for c=0,1 do table.insert(g_fieldManager.fields,f(tostring(#g_fieldManager.fields+1),-420+c*210,-220+r*90,170,70,r==2)) end end
    table.insert(g_fieldManager.fields,f("21",100,200,40,30,true)); table.insert(g_fieldManager.fields,f("108",600,-300,300,400,false)); table.insert(g_fieldManager.fields,f("9",-900,980,60,60,false)); table.insert(g_fieldManager.fields,{getName=function() return "bad" end})
    ''' + extra); s.updateOfficeLand = C.updateOfficeLand; C.onLoad(s); C.onFinalizePlacement(s); return L, C, s
L, C, s = run("wallMap"); fs = C.getFields(); print("fields:", len(fs), "pieces:", len(list(s.officeLand.pieces.values())))
im = Image.new("RGB", (1400, 1400), (134, 132, 108)); d = ImageDraw.Draw(im, "RGBA"); q = []
for f in fs.values(): d.rectangle([700 + 1000 * 1.4 * (f.x - f.width / 2), 700 - 1400 * (f.y + f.height / 2), 700 + 1400 * (f.x + f.width / 2), 700 - 1400 * (f.y - f.height / 2)], outline=(205, 185, 140), width=5)
col = {"landFill": (70, 190, 60, 105), "landEdge": (20, 80, 20, 255), "keyPanel": (226, 221, 200, 255), "keyText": (22, 30, 24, 255)}
for i in range(1, L.globals().nid + 1):
    n = L.globals().nodes[i]
    if n.kind == "shape" and n.parent and n.vis and not n.deleted: q.append((n.t[3], i, n))
for z, _, n in sorted(q, key=lambda a: a[:2]):
    lib, k = n.src.split(":"); name, V, T = LIBS[lib][int(k)]; P = V[:, :2] * [n.s[1], n.s[2]] + [n.t[1], n.t[2]]; c = col.get(name, (245, 245, 245, 255) if not n.mat else (22, 30, 24, 255)); P = np.c_[700 + P[:, 0] * 1000, 700 - P[:, 1] * 1000]
    for t in T: d.polygon([tuple(P[v]) for v in t], fill=c)
im.save("land.png")
b = len([1 for i in range(1, L.globals().nid + 1) if L.globals().nodes[i].deleted]); s.updateOfficeLand(s); L.execute("g_farmlandManager.getFarmlandOwner=function(_,i) return 1 end"); s.updateOfficeLand(s); print("after buying land, old pieces removed:", len([1 for i in range(1, L.globals().nid + 1) if L.globals().nodes[i].deleted]) - b); C.onDelete(s)
for k in ("tableBoardroomSet", "tableEightMap", "tableRoundMap"): L, C, s = run(k); print(k, len(list(s.officeLand.pieces.values())))
L, C, s = run("wallMap", "g_fieldManager=nil"); print("no fields:", len(list(s.officeLand.pieces.values())))
