"""Checks 0.1.20.0: the backs, the lamps, the markers and the television's channels. Arguments: mod folder, The Contractor's folder."""
import sys, re, math, numpy as np, test_team as T, test_radio_game as R, xml.dom.minidom as mini; mod, tc = sys.argv[1:3]; rd = lambda p: open(f"{mod}/{p}", encoding="utf-8").read()
kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]
def node(key, name):
    x = mini.parseString(rd(f"xml/{key}.xml")); m = [e.getAttribute("node") for e in x.getElementsByTagName("i3dMapping") if e.getAttribute("id") == name][0]; n = kids(mini.parseString(rd(f"i3d/{key}.i3d").encode()).getElementsByTagName("Scene")[0])[0]
    for q in filter(None, m.split(">")[1].split("|")): n = kids(n)[int(q)]
    return n
for k in ("wallTv", "tvStand", "radioBase", "rangeCooker"): assert node(k, "marker").getAttribute("name") == "marker", k
for k in ("steamKettle", "steamCup"): assert node("rangeCooker", k).getAttribute("name") == k and len(kids(node("rangeCooker", k))) == 16
assert node("wallTv", "tvPicture").getAttribute("name") == "s_tv" and node("tvStand", "tvPicture").getAttribute("name") == "s_match" and node("coatStand", "timber").getAttribute("name") == "pole" and node("coatStand", "wardrobeTrigger").getAttribute("trigger") == "true"
for k in "officeBuilding officeMedium officeSmall shedOfficeSmall shedOfficeLarge openOfficeMedium openOfficeLarge chillOut openChill shedBootRoom".split():
    t = rd(f"xml/{k}.xml"); low, high = (re.search(rf"<{a}>.*?</{a}>", t, re.S)[0] for a in ("low", "high")); assert "glowLow" in low and "glowHigh" in high and "glowHigh" not in low and ("glowPorch\"" in high) == ("porchLight" in high), k
    for n in re.findall(r'<light node="(\w+)"', t): assert node(k, n).getAttribute("name") == n, (k, n)
print("lamps and markers ok")
L, g = T.game(mod, tc); ev = L.eval
chan = [(a, 'hasForecast' in b, re.findall(r'filename="([^"]+)"', c)) for a, b, c in re.findall(r'<channel name="([^"]+)"([^>]*)>(.*?)</channel>', rd("xml/wallTv.xml"), re.S)]; g.chan = L.table_from([L.table(name=a, fc=b, pics=L.table_from(c)) for a, b, c in chan])
L.execute(rd("scripts/OfficeSwitch.lua")) if ev("OfficeSwitch==nil") else None; L.execute(rd("scripts/PlaceableOfficeTv.lua"))
L.execute('''g_time=0 shown={} vis={} function setVisibility(n,v) vis[n]=v end function getMaterial() return 1 end function setMaterialDiffuseMapFromFile(m,f,...) return f end function setMaterial(n,f) shown[#shown+1]=f end Utils=Utils or {} Utils.getFilename=function(f,b) return b..f,true end
sent=0 OfficeSwitchEvent.send=function(_,_,no) if not no then sent=sent+1 end end near=2
OfficeSwitch.new=function(p,reach,text,press) return {getPlayerDistance=function() return near end,text=text,press=press,delete=function() gone=true end} end
xf={iterate=function(_,k,f) local c=k:match("channel%((%d+)%)") local l=c and chan[tonumber(c)].pics or chan for i=1,#l do f(i,k.."("..i..")") end end,
getValue=function(_,k,d) local c,p=k:match("channel%((%d+)%)"),k:match("picture%((%d+)%)") if k:find("#node") then return "screen" elseif p then return chan[tonumber(c)].pics[tonumber(p)] elseif k:find("#name") then return chan[tonumber(c)].name elseif k:find("#hasForecast") then return chan[tonumber(c)].fc end return d end}
function make() local p={isClient=true,baseDirectory="mod/",xmlFile=xf,officeWeather={root="rain"}} for k,v in pairs(PlaceableOfficeTv) do if type(v)=="function" then p[k]=v end end p:onLoad() return p end p=make() p:onFinalizePlacement() sw=p.officeTv.switch''')
assert ev("#shown==1 and vis.screen and not vis.rain") and ev("sw.text()") == "Change channel: News and weather"
L.execute("for i=1,1200 do g_time=g_time+100 sw.onWatch() end"); v = list(g.shown.values()); assert len(v) == 13 and set(v) == {"mod/" + q for q in chan[0][2]}, len(v)
L.execute("near=99 n=#shown g_time=g_time+30000 sw.onWatch()"); assert ev("#shown==n"); L.execute("near=2 sw.press()"); assert ev("vis.rain and sent==1 and p.officeTv.shown") == "mod/" + chan[1][2][0]
L.execute("sw.press()"); assert ev("not vis.rain and vis.screen") and ev("sw.text()") == "Turn the TV off"; L.execute("sw.press()"); assert ev("not vis.screen") and ev("sw.text()") == "Turn the TV on: Farm photos"; L.execute("g_time=g_time+50000 sw.onWatch() sw.press()"); assert ev("vis.screen and p.officeTv.channel==1")
L.execute('p:setOfficeSwitch(true,true) assert(sent==4) saved={} f={setValue=function(_,k,v) saved[k]=v end,getValue=function(_,k,d) return saved[k] or d end} p:saveToXMLFile(f,"x") q=make() q:loadFromXMLFile(f,"x") q:onFinalizePlacement() assert(q.officeTv.channel==2 and vis.rain) function streamWriteUInt8(_,v) w=v end function streamReadUInt8() return w end p:onWriteStream(1) r=make() r:onReadStream(1) assert(r.officeTv.channel==2) p:onDelete() assert(gone and p.officeTv==nil) s=make() s.isClient=false')
print("television ok", [len(c[2]) for c in chan])
