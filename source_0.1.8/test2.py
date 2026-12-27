"""Runs the weather, plaque and logo scripts against the built files with a stand-in for the game, then renders what they placed."""
import shot, json, math, sys, os, numpy as np
src = open("test.py").read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(src[:src.index("OV, _ = load")].replace('S = "build/"', 'S = "new2/"').replace('d = m.parse(S + f"i3d/{key}.i3d")', 'f = S + f"i3d/{key}.i3d"; d = m.parse(f if not os.path.exists(f + ".shapes") else f"full/i3d/{key}.i3d")'))
exec(cut("MOCK = '", "def make("))
OV, _ = load("officeOverlay"); LE, _ = load("officeLetters")
for key in ("trophies", "coffeeStation", "weatherScreen", "wallTv", "tractorDisplay", "coffeeTable"):
    top = kids(m.parse(S + f"i3d/{key}.i3d").getElementsByTagName("Scene")[0]); x = m.parse(S + f"xml/{key}.xml"); r = []
    for e in x.getElementsByTagName("i3dMapping"):
        p, _, b = e.getAttribute("node").partition(">"); n = top[int(p)]
        for q in filter(None, b.split("|")): n = kids(n)[int(q)]
        r.append((e.getAttribute("id"), n.getAttribute("name")))
    print("  ", key, r)
import tractor as tr, replica as rp, cabinet as cb
WX, _ = load("officeWeather"); LIBS = {"LE": LE, "OV": OV, "WX": WX}
MOCK2 = MOCK.replace('string.find(f,"Letters") and "LE" or "OV"', 'string.find(f,"Letters") and "LE" or string.find(f,"Weather") and "WX" or "OV"').replace("setRotation=function() end", "setRotation=function(n,x,y,z) assert(x and y and z); nodes[n].r={x,y,z} end getMaterial=function(n) return type(n)==[[string]] and n or nodes[n].src end setMaterial=function(n,m,i) assert(i==0); nodes[n].mat=m end setShaderParameter=function() end").replace("MessageType={", "MessageType={MINUTE_CHANGED=8,WEATHER_CHANGED=9,").replace("TheContractor={", "TheContractor={").replace("vis=true", "vis=true,r={0,0,0}") + '''
XMLValueType=setmetatable({},{__index=function() return 1 end}); g_i18n={getTemperature=function(_,c) return c end}
WeatherType={SUN=1,PARTIALLY_CLOUDY=2,CLOUDY=3,RAIN=4,SNOW=5,HAIL=6,TWISTER=7}
function item(d,h,len,o) return {startDay=d,startDayTime=h*3600000,duration=len*3600000,season=1,objectIndex=o} end
function setWeather(items,day,time) local e=g_currentMission.environment; e.currentMonotonicDay=day; e.dayTime=time*3600000; e.daysPerPeriod=e.daysPerPeriod or 1; e.currentDayInPeriod=e.currentDayInPeriod or 1
 e.weather={forecastItems=items,getWeatherObjectByIndex=function(_,s,o) return {weatherType=o} end,temperatureUpdater={getTemperatureAtTime=function(_,t) return 9.6-5*math.cos((t/3600000-3)/12*math.pi) end},
 forecast={getDailyForecast=function(_,d) if d>5 then return {highTemperature=-math.huge,lowTemperature=math.huge} end if d==0 then return {highTemperature=14,lowTemperature=math.huge} end return {highTemperature=14-d,lowTemperature=6-d*1.6} end}} end'''
def make2(script, key, el):
    L = LuaRuntime(unpack_returned_tuples=True); L.globals().count = lambda s: len(LIBS[s]); L.execute(MOCK2); L.execute(open(S + f"scripts/{script}.lua", encoding="utf-8").read())
    root = m.parse(S + f"xml/{key}.xml").getElementsByTagName(el)[0]; tag = "placeable." + el
    def node(k):
        import re as r
        rest = k.split("#")[0][len(tag):]; n = root
        for name, i in r.findall(r"\.(\w+)\((\d+)\)", rest): n = n.getElementsByTagName(name)[int(i)]
        return n
    def get(_, k, default=None, *a):
        v = node(k).getAttribute(k.split("#")[1])
        if k.endswith("#root"): return L.eval('new("item","item")')
        if v == "": return default
        if k.endswith("Node"): return "NODE:" + v
        try: return float(v)
        except ValueError: return v
    def iterate(_, k, f):
        name = k[len(tag) + 1:]
        for i in range(len(root.getElementsByTagName(name))): f(i + 1, f"{k}({i})")
    self = L.table(isClient=True, baseDirectory="", i3dMappings=1, components=1); self.xmlFile = L.table(getValue=get, iterate=iterate); self.getOwnerFarmId = lambda s: 1
    C = L.globals()[script]
    for n in ("updateOfficeAward", "updateOfficeWeather", "onOfficeWeatherMinute"):
        if C[n]: self[n] = C[n]
    return L, C, self
def rot(r):
    x, y, z = r; cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
WXM = [c.getAttribute("materialIds") for c in kids(kids(_.getElementsByTagName("Scene")[0])[0]) if c.tagName == "Shape"]
COL = {"1": (240, 242, 244), "2": (250, 200, 50), "3": (160, 172, 186), "4": (80, 165, 245)}
def placed(L):
    """-> objects for the page, one per colour"""
    g = {}
    for i in range(1, L.globals().nid + 1):
        n = L.globals().nodes[i]
        if n.kind != "shape" or not n.parent or not n.vis or n.deleted: continue
        lib, k = n.src.split(":"); name, V, T = LIBS[lib][int(k)]; P = V * [n.s[1], n.s[2], n.s[3]] @ rot([n.r[1], n.r[2], n.r[3]]).T + [n.t[1], n.t[2], n.t[3]]
        q = L.globals().nodes[n.parent]
        while q.kind == "group": P = P @ rot([q.r[1], q.r[2], q.r[3]]).T + [q.t[1], q.t[2], q.t[3]]; q = L.globals().nodes[q.parent]
        c = (45, 38, 30)
        if lib == "WX": c = COL["2" if n.mat and str(n.mat) == "WX:0" else WXM[int(k)]]
        elif n.mat: c = (214, 170, 80)
        e = g.setdefault(c, [[], []]); e[1] += (T + len(e[0])).tolist(); e[0] += P.tolist()
    return [dict(key="overlay", tex=None, nm=None, solid=(c, 0, .5), x=0, y=0, z=0, turn=0, p=[x for v in P for x in v], n=[0, 0, 1] * len(P), u=[0, 0] * len(P), i=[int(x) for t in T for x in t]) for c, (P, T) in g.items()]
def built(key, tex={}):
    f = S + f"i3d/{key}.i3d"; d = m.parse(f if not os.path.exists(f + ".shapes") else f"full/i3d/{key}.i3d"); out = []; pal = dict(tr.PAL); pal.update(rp.PAL); pal.update(cb.PAL); pal.update(red=((168, 20, 16), 0, .22), cabinet=((120, 140, 104), 0, .5))
    vis = kids(kids(d.getElementsByTagName("Scene")[0])[0])[0]; sets = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}
    for c in kids(vis):
        s = sets[c.getAttribute("shapeId")]; n = c.getAttribute("name"); g = lambda a: [float(q) for v in s.getElementsByTagName("v") for q in (v.getAttribute(a) or "0 0").split()]
        o = dict(key=key, tex=None, nm=None, solid=((60, 80, 90), 0, .05), x=0, y=0, z=0, turn=0)
        if n == "timber": o.update(tex="panelWalnut", nm="tn", solid=((0, 0, 0), 0, .5))
        elif n in tex: o.update(tex=tex[n], solid=((0, 0, 0), 0, .6))
        elif n in ("glass", "lens"): o["alpha"] = .28
        else: o["solid"] = pal[n]
        out.append(dict(o, p=g("p"), n=g("n"), u=g("t0"), i=[int(q) for t in s.getElementsByTagName("t") for q in t.getAttribute("vi").split()]))
    return out
def quad(x, y, w, h, z, tex): 
    return dict(key="q", tex=tex, nm=None, solid=((0, 0, 0), 0, .6), x=0, y=0, z=0, turn=0, p=[x - w / 2, y - h / 2, z, x + w / 2, y - h / 2, z, x + w / 2, y + h / 2, z, x - w / 2, y + h / 2, z], n=[0, 0, 1] * 4, u=[0, 1, 1, 1, 1, 0, 0, 0], i=[0, 1, 2, 0, 2, 3])
def go(objs, views): json.dump(objs, open("scene.json", "w")); shot.shoot(views)
def award(key, firm, year):
    L, C, s = make2("PlaceableOfficeAward", key, "officeAward"); L.globals().firm = firm; L.globals().g_currentMission.environment.currentYear = year; C.onLoad(s); C.onFinalizePlacement(s); return L, C, s
def weather(key, items, day=100, time=8, setup=""):
    L, C, s = make2("PlaceableOfficeWeather", key, "officeWeather"); C.onLoad(s); C.onFinalizePlacement(s)   # nothing ready yet
    L.execute(setup); L.execute(f"setWeather({{{items}}},{day},{time})"); s.updateOfficeWeather(s); return L, C, s
MIX = "item(99,20,16,1),item(100,12,4,2),item(100,16,3,4),item(100,19,16,3),item(101,11,13,4),item(102,0,24,2),item(103,0,24,5),item(104,0,24,1),item(105,0,24,6),item(106,0,24,3)"
if __name__ == "__main__":
    import os
    L, C, s = weather("weatherScreen", MIX); f = C.getForecast(1, True); show = lambda f: print("now", f.now, f.temperature, "|", f.outlook, "|", f.date, "|", [(d.label, d.name, d.high, d.low) for d in f.days.values()], [(p.label, p.name, p.temperature) for p in f.parts.values()]); show(f)
    n0 = L.globals().nid; s.updateOfficeWeather(s); assert L.globals().nid == n0, "redrew for nothing"
    for items, t in ((MIX, 17), ("item(100,19,30,3)", 20), ("item(100,19,30,4)", 20), ("item(100,19,2,3),item(100,21,20,4)", 19)): L.execute(f"setWeather({{{items}}},100,{t})"); show(C.getForecast(1, True))
    s.updateOfficeWeather(s); print("kept earlier parts:", list(s.officeWeather.partNames.values())); L.execute("setWeather({item(101,0,30,1)},101,1)"); s.updateOfficeWeather(s); print("next day:", list(s.officeWeather.partNames.values()))
    L2, C2, s2 = weather("wallTv", MIX); show(C2.getForecast(4))
    L2.execute("g_currentMission.environment.daysPerPeriod=3; g_currentMission.environment.currentDayInPeriod=2; g_currentMission.environment.currentPeriod=10"); show(C2.getForecast(4))
    Image.open("board.png").save("tex/board.png")
    L, C, s = weather("weatherScreen", MIX, 100, 9); o = built("weatherScreen", {"screenPic": "board"}) + placed(L); go(o, [("cam=0,1.56,1.0,0,1.56,0", "w1.png")])
    for q in o: q["key"] = "weatherScreen"
    go(o, [("icon=weatherScreen", "icon_weatherScreen.png")])
