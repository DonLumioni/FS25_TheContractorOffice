import re, struct, xml.dom.minidom as md, os, numpy as np, pickle
M = "/tmp/sg/mod/"; bad = 0
def fail(*a):
    global bad; bad += 1; print("PROBLEM", *a)
keys = "oldBarriers beaconBox conesAndSigns".split(); mod = md.parse(M + "modDesc.xml"); types = {t.getAttribute("name"): [s.getAttribute("name") for s in t.getElementsByTagName("specialization")] for t in mod.getElementsByTagName("type")}
sold = [s.getAttribute("xmlFilename") for s in mod.getElementsByTagName("storeItem")]; len(set(sold)) == len(sold) or fail("sold twice")
seen = set()
for k in keys:
    x = md.parse(M + f"xml/{k}.xml"); s = md.parse(M + f"i3d/{k}.i3d"); root = [n for n in s.getElementsByTagName("Scene")[0].childNodes if n.nodeType == 1][0]; f"xml/{k}.xml" in sold or fail(k, "not sold")
    def at(path):
        n = root
        for i in [int(v) for v in path[2:].split("|") if v]: n = [c for c in n.childNodes if c.nodeType == 1][i]
        return n.getAttribute("name")
    want = {"itemRoot": k, "letters": "ink"}; ids = {m.getAttribute("id"): m.getAttribute("node") for m in x.getElementsByTagName("i3dMapping")}
    for a, b in ids.items(): at(b) == want.get(a, a) or fail(k, a, b, at(b))
    sp = types[x.documentElement.getAttribute("type")]
    for tag in ("officeLogo", "officeAward", "officeSign", "officeBeacon"):
        for e in x.getElementsByTagName(tag): tag in sp or fail(k, tag, "not in type")
    for e in x.getElementsByTagName("*"):
        for a in ("node", "flash", "spin", "materialNode", "root", "startNode", "endNode"):
            if e.tagName != "i3dMapping" and e.hasAttribute(a) and e.getAttribute(a) not in ids: fail(k, "no node", e.getAttribute(a))
    c = x.getElementsByTagName("officeWordingConfiguration"); len(c) == len(x.getElementsByTagName("plate")) or fail(k, "wordings")
    for q in c: q.getAttribute("saveId") not in seen or fail("saveId twice"); seen.add(q.getAttribute("saveId"))
    for f in s.getElementsByTagName("File"): os.path.exists(M + "i3d/" + f.getAttribute("filename")) or fail(k, "missing", f.getAttribute("filename"))
    os.path.exists(M + x.getElementsByTagName("image")[0].firstChild.data) or fail(k, "icon"); os.path.getsize(M + f"i3d/{k}.i3d.shapes") > 5000 or fail(k, "shapes")
    D = pickle.load(open(f"/tmp/sg/{k}.pkl", "rb")); low = min(v[1] for vs, _ in D["body"].values() for v in vs); -.02 < low < .01 or fail(k, "stands at", low)
    for m, (v, f) in D["body"].items():
        p = np.array(v); n = p[:, 3:6]; t = np.array(f); uv = p[:, 6:8]; (uv.min() >= 0 and uv.max() <= 1) or fail(k, m, "picture place"); g = np.cross(p[t[:, 1], :3] - p[t[:, 0], :3], p[t[:, 2], :3] - p[t[:, 0], :3]); w = (g * n[t].mean(1)).sum(1); (w > -1e-9).all() or fail(k, m, "faces inside out", (w <= -1e-9).sum()); abs(np.linalg.norm(n, axis=1) - 1).max() < 1e-3 or fail(k, m, "normals")
old = [q for q in ("workBoard", "beaconBar", "signStack") if os.path.exists(M + f"xml/{q}.xml") or q in open(M + "modDesc.xml").read()]; not old or fail("old pieces", old)
for f in os.listdir(M + "images/road"):
    b = open(M + "images/road/" + f, "rb").read(); w, h, n = *struct.unpack("<II", b[12:20])[::-1], struct.unpack("<I", b[28:32])[0]; size = sum(max((w >> i) + 3 >> 2, 1) * max((h >> i) + 3 >> 2, 1) * (16 if b[84:88] == b"DXT5" else 8) for i in range(n)); len(b) - 128 == size or fail(f, "size", len(b) - 128, size); print(f, w, h, "smaller copies", n)
from lupa import LuaRuntime
L = LuaRuntime(); L.execute(r"""
 vis, rot, ups, events, sent, active = {}, {}, {}, {}, 0, 0
 function Class() return {__index = {}} end; Event = {}; InitEventClass = function() end; math.atan2 = math.atan2 or math.atan
 SpecializationUtil = {registerFunction = function(t, n, f) t[n] = f end, registerEventListener = function(t, n, s) assert(s[n], n); events[n] = true end}
 XMLValueType = setmetatable({}, {__index = function(_, k) return k end}); MathUtil = {vector2Length = function(a, b) return math.sqrt(a * a + b * b) end}
 getNumOfChildren = function() return kids end; getChildAt = function(g, i) assert(i >= 0 and i < kids); return "k" .. i end; setVisibility = function(n, v) vis[n] = v end; setRotation = function(n, x, y) rot[n] = y end
 getWorldTranslation = function(n) if n == "cam" then return camx, 0, 0 end return 0, 0, 0 end; g_cameraManager = {getActiveCamera = function() return "cam" end}; camx = 5
 g_localPlayer = {rootNode = "pl", getIsInVehicle = function() return false end}; shown = nil
 g_currentMission = {addUpdateable = function(_, u) ups[u] = true end, removeUpdateable = function(_, u) ups[u] = nil end, activatableObjectsSystem = {addActivatable = function(_, a) shown = a end, removeActivatable = function(_, a) if shown == a then shown = nil end end}}
""")
src = open(M + "scripts/OfficeSwitch.lua").read().replace("local OfficeSwitch_mt = Class(OfficeSwitch)", "local OfficeSwitch_mt = {__index = OfficeSwitch}"); L.execute(src); L.execute("OfficeSwitchEvent.send = function(p, on, no) if not no then sent = sent + 1 end end"); L.execute(open(M + "scripts/PlaceableOfficeBeacon.lua").read())
L.execute(r"""
 local B = PlaceableOfficeBeacon; B.registerXMLPaths({register = function() end}, "p"); B.registerSavegameXMLPaths({register = function() end}, "p"); local ty = {}; B.registerFunctions(ty); B.registerEventListeners(ty)
 function new(n, spin, ms, client) kids = n; local v = {["placeable.officeBeacon#flash"] = "flash", ["placeable.officeBeacon#spin"] = spin, ["placeable.officeBeacon#frameMs"] = ms, ["placeable.officeBeacon#name"] = "beacon"}
  local p = {isClient = client, rootNode = "root", xmlFile = {getValue = function(_, k, d) if v[k] == nil then return d end return v[k] end}, raiseActive = function() active = active + 1 end, setOfficeSwitch = ty.setOfficeSwitch}; B.onLoad(p); B.onFinalizePlacement(p); return p end
 local function lit() local c, w = 0; for i = 0, kids - 1 do if vis["k" .. i] then c = c + 1; w = i end end; assert(c == 1, c); return w end
 for _, q in ipairs({{8, "spin", 80}, {2, nil, 550}}) do
  vis = {}; local p = new(q[1], q[2], q[3], true); local s = {}; for i = 1, 200 do B.onUpdate(p, 16); s[lit()] = true end; for i = 0, q[1] - 1 do assert(s[i], "never lit") end
  for u in pairs(ups) do u.update() end; assert(shown and shown.activateText == "Switch the beacon off"); shown:run(); assert(vis.flash == false and sent == 1); if q[2] then assert(vis.spin == false) end
  local a = active; B.onUpdate(p, 16); assert(active == a, "rests while off"); for u in pairs(ups) do u.update() end; assert(shown.activateText == "Switch the beacon on")
  local saved = {}; B.saveToXMLFile(p, {setValue = function(_, k, v) saved[k] = v end}, "s"); assert(saved["s#isOff"]); local n = new(q[1], q[2], q[3], true); B.loadFromXMLFile(n, {getValue = function(_, k, d) return saved[k] end}, "s"); assert(vis.flash == false)
  a = active; n:setOfficeSwitch(true, true); assert(vis.flash and sent == 1 and active > a, "wakes up"); sent = 0; B.onDelete(p); B.onDelete(n); assert(next(ups) == nil and shown == nil) end
 local p = new(8, "spin", 80, true); camx = 500; B.onUpdate(p, 2000); local f = lit(); for i = 1, 30 do B.onUpdate(p, 16) end; assert(lit() == f, "rests far away"); B.onDelete(p)
 local srv = new(8, "spin", 80, false); B.onUpdate(srv, 16); srv:setOfficeSwitch(false); assert(srv.officeBeaconIsOn == false); B.onDelete(srv)
""")
# the light must shine the way the lit piece points: child -z, turned by spin
import math
D = pickle.load(open("/tmp/sg/beaconBox.pkl", "rb"))["frames"]
for i in range(8):
    p = np.array(D[i]["glow"][0])[:, :3]; p = p[p[:, 1] > 1.6].mean(0) - (.56, 0, -.30); a = math.atan2(p[0], p[2]); t = (i + .5) / 8 * 2 * math.pi + math.pi; dirn = math.atan2(-math.sin(t), -math.cos(t)); d = (a - dirn + math.pi) % (2 * math.pi) - math.pi; abs(d) < .3 or fail("light and beacon differ", i, a, dirn)
print("problems", bad)
