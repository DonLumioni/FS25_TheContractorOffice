"""Runs the television script over two days, on both televisions, and draws all their pictures."""
import xml.dom.minidom as md, io
from lupa import LuaRuntime
from PIL import Image
sheet = Image.new("RGB", (4 * 330, 4 * 190)); at = 0
for key in ("tvStand", "wallTv"):
    d = md.parse(f"office/xml/{key}.xml"); names = [p.getAttribute("filename") for p in d.getElementsByTagName("picture")]; L = LuaRuntime(unpack_returned_tuples=True); g = L.globals()
    L.execute('''Utils={getFilename=function(f,b) return b..f,true end} MessageType={HOUR_CHANGED=1} shown={} sub=0 g_messageCenter={subscribe=function(_,m,f,o) assert(m==1 and f and o) sub=sub+1 end,unsubscribeAll=function() sub=0 end}
getMaterial=function() return 5 end setMaterialDiffuseMapFromFile=function(m,f) assert(m==5) last=f return 6 end setMaterial=function(n,m) assert(n==9 and m==6) table.insert(shown,last) end g_currentMission={environment={currentMonotonicDay=3,currentHour=8}}''')
    L.execute(open("office/scripts/PlaceableOfficeTv.lua").read()); s = L.table(isClient=True, baseDirectory="office/"); s.xmlFile = L.table(getValue=lambda _, k, *a: 9 if k.endswith("#node") else names[int(k.split("(")[1].split(")")[0])], iterate=lambda _, k, f: [f(i, f"{k}({i})") for i in range(len(names))]); g.s = s
    L.execute("s.updateOfficeTv=PlaceableOfficeTv.updateOfficeTv PlaceableOfficeTv.onLoad(s) PlaceableOfficeTv.onFinalizePlacement(s) assert(#shown==1 and sub==1) for h=9,56 do g_currentMission.environment.currentMonotonicDay=3+math.floor(h/24) g_currentMission.environment.currentHour=h%24 s:updateOfficeTv() s:updateOfficeTv() end")
    v = list(g.shown.values()); assert len(v) == 49 and all(a != b for a, b in zip(v, v[1:])) and set(v) == {"office/" + n for n in names}; L.execute("PlaceableOfficeTv.onDelete(s) assert(sub==0)")
    for n in names: im = Image.open("office/" + n); assert im.width in (1024, 1000, 2048, 512), im.size; sheet.paste(im.convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).resize((324, 182)), (at % 4 * 330, at // 4 * 190)); at += 1
sheet.save("/tmp/tv.png"); print("tv ok", at)
