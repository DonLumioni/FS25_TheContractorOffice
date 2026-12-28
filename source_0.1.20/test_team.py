"""Runs PlaceableOfficeTeam.lua and PlaceableOfficeFire.lua in a stand-in game, with The Contractor's own Worker.lua. placed() also gives the letters for pictures.
Arguments: mod folder, The Contractor's folder."""
import sys, re, os, xml.dom.minidom as md; from lupa import LuaRuntime
HERE = os.path.dirname(os.path.abspath(__file__))
STUB = '''
nodes={} alive=0 deleted={} function N(kind,parent) local n={kind=kind,t={0,0,0},s={1,1,1},v=true,c={},parent=parent} if parent then table.insert(parent.c,n) end alive=alive+1 return n end
function createTransformGroup(k) return N(k) end function link(p,n) assert(p and n and not n.dead) if n.parent then for i,q in ipairs(n.parent.c) do if q==n then table.remove(n.parent.c,i) break end end end n.parent=p table.insert(p.c,n) end
function delete(n) assert(n and not n.dead,"deleted twice") n.dead=true alive=alive-1 if n.parent then for i,q in ipairs(n.parent.c) do if q==n then table.remove(n.parent.c,i) break end end end while #n.c>0 do delete(n.c[1]) end end
function setTranslation(n,x,y,z) assert(not n.dead and x and y and z) n.t={x,y,z} end function setScale(n,x,y,z) assert(x==x and x>0 and y>0) n.s={x,y,z} end function setVisibility(n,v) assert(type(v)=="boolean" and not n.dead) n.v=v end
function getChildAt(n,i) return n.c[i+1] or error("no child "..i) end function getNumOfChildren(n) return #n.c end function clone(n) local q=N(n.kind) q.mat=n.mat q.index=n.index return q end function getMaterial(n) return n.mat end function setMaterial(n,m) n.mat=m end
function getWorldTranslation(n) local x,y,z=0,0,0 while n do x,y,z=x*n.s[1]+n.t[1],y*n.s[2]+n.t[2],z*n.s[3]+n.t[3] n=n.parent end return x,y,z end
function getLightColor(n) return 1.6,.62,.18 end function setLightColor(n,r,g,b) n.colour={r,g,b} assert(r>0 and r<3) end
overlay=N("overlay") group=N("g",overlay) for i=0,900 do N("letter",group).index=i end
root=N("root") bar=N("bar") bar.mat="bar" star=N("star") star.mat="star" light=N("light") light.mat="light" dark=N("dark") dark.mat="dark" green=N("green") green.mat="green"
flames=N("flames",root) for i=1,16 do N("f",flames) end fireLight=N("l",root) blanks={}
camera=N("cam") g_cameraManager={getActiveCamera=function() return camera end} warnings={} Logging={warning=function(f,...) table.insert(warnings,string.format(f,...)) end}
Utils={getFilename=function(f,d) return d..f,true end} released=0 g_i3DManager={loadSharedI3DFile=function() return overlay,7 end,releaseSharedI3DFile=function() released=released+1 end}
XMLValueType=setmetatable({},{__index=function(_,k) return k end}) PlaceablePropertyState={CONSTRUCTION_PREVIEW=3,OWNED=1} math.pow=math.pow or function(a,b) return a^b end
TCWorkerAppearance={GENDER={MALE=1,FEMALE=2},roll=function() return {} end,getGender=function() return 1 end} function Class(c) return {__index=c} end source=function() end
loads=0 function setMaterialDiffuseMapFromFile(m,f,a,b,c) assert(m=="photo" and type(f)=="string" and a and b and c==false) loads=loads+1 return "photo:"..f end photos={}
SpecializationUtil={registerFunction=function(t,n,f) t[n]=f end,registerEventListener=function(t,n,c) t[n]=c[n] end}
roster={} admins={} FS25_TheContractor={TheContractor={modName="FS25_TheContractor"},g_i18n={getText=function(_,k) return TEXTS[k] or "Missing '"..k.."'" end},TCWorkerAppearance={getPlayerStyle=function(w) return w.appearance and {configs={face={getSelectedItem=function() return {iconFilename=w.appearance.icon or "$dataS/heads/m"..w.id..".png"} end}}} end}}
g_i18n=FS25_TheContractor.g_i18n g_currentMission={getFarmId=function() return 1 end,TheContractor={Staff={getPermanentRoster=function(_,f) assert(f==1) local r={} for i,w in ipairs(roster) do r[#roster+1-i]=w end return r end},Office={getMembers=function() return admins end}}}
'''
MORE = '''
Event={new=function(mt) return setmetatable({},mt) end} function InitEventClass(c,n) c.eventName=n end sent={} g_server={broadcastEvent=function(_,e,l,c,o) table.insert(sent,e) end} MathUtil={vector2Length=function(a,b) return math.sqrt(a*a+b*b) end}
SoundManager={registerSampleXMLPaths=function(s,k,n) assert(s and k and n) end} AudioGroup={ENVIRONMENT=2} sounds={} g_soundManager={loadSampleFromXML=function(_,x,k,n,d,c,l,g) local q={name=n,loops=l} table.insert(sounds,q) return q end,playSample=function(_,q) assert(not q.dead) q.on=true end,stopSample=function(_,q) q.on=false end,getIsSamplePlaying=function(_,q) return q.on==true end,deleteSample=function(_,q) q.dead=true q.on=false end}
objs={} ups={} g_currentMission.addUpdateable=function(_,u) ups[u]=u end g_currentMission.removeUpdateable=function(_,u) ups[u]=nil end g_currentMission.activatableObjectsSystem={addActivatable=function(_,o) objs[o]=o end,removeActivatable=function(_,o) objs[o]=nil end} g_currentMission.placeableSystem={placeables={}}
me=N("me") me.t={0,1,30} g_localPlayer={rootNode=me,getIsInVehicle=function() return car~=nil end} function prompt() for _,u in pairs(ups) do u:update(16) end local o=next(objs) return o and o.activateText,o end function press() local t,o=prompt() assert(o and o:getIsActivatable()) o:run() end
function getParent(n) return n.parent or n end function getTranslation(n) return n.t[1],n.t[2],n.t[3] end function worldToLocal(n,x,y,z) return x,y,z end math.atan2=math.atan2 or math.atan function setRotation(n,a,b,c) n.ry=b end function setWorldTranslation(n,x,y,z) n.t={x,y,z} end function localToWorld(n,x,y,z) return n.t[1]+x,n.t[2]+y,n.t[3]+z end function worldDirectionToLocal(n,x,y,z) return x,y,z end
'''
def game(mod, tc, script="Team"):
    L = LuaRuntime(unpack_returned_tuples=True); g = L.globals(); L.execute(STUB); lang = next(p for p in sorted(os.listdir(tc + "/languages")) if "en" in p); g.TEXTS = L.table_from(dict(re.findall(r'<text name="(tc_[^"]+)" text="([^"]*)"', open(f"{tc}/languages/{lang}", encoding="utf-8").read())))
    L.execute("env=setmetatable({},{__index=_G})"); src = open(tc + "/src/business/Worker.lua", encoding="utf-8").read(); L.execute("TheContractorWorker=TheContractorWorker or {}"); L.execute(src)
    x = md.parse(f"{mod}/xml/staffSideboard.xml"); cards = x.getElementsByTagName("card"); g.CARDS = L.table_from([L.table_from({"translation": c.getAttribute("translation"), "photoRight": c.getAttribute("photoRight") == "true"}) for c in cards])
    L.execute(MORE)
    for n in ("OfficeSwitch", "PlaceableOfficeAward", "PlaceableOfficeTeam", "PlaceableOfficeFire", "PlaceableOfficeBrew", "PlaceableOfficeCertificates"): L.execute(open(f"{mod}/scripts/{n}.lua", encoding="utf-8").read())
    L.execute('''function placeable(kind) local p={isClient=true,baseDirectory="mod/",raiseActive=function() end,getOwnerFarmId=function() return OWNER or 1 end,propertyState=1}
 p.xmlFile={hasProperty=function(_,k) return HAS and HAS[k] or false end,getValue=function(_,k,d) local i,a=k:match("card%((%d+)%)#(%a+)$") if i then if a=="blank" then blanks[i+1]=blanks[i+1] or N("blank",root) return blanks[i+1] end if a=="photo" then if not photos[i+1] then photos[i+1]=N("photo",root) photos[i+1].mat="photo" end return photos[i+1] end return CARDS[i+1][a] end return _G[k:match("#(%a+)$")=="light" and k:find("officeFire") and "fireLight" or k:match("#(%a+)$")] end,iterate=function(_,k,f) for i=1,#CARDS do f(i,k.."("..(i-1)..")") end end}
 kind.registerXMLPaths({register=function(_,t,k) assert(t and k) end},"placeable") if kind.registerFunctions then kind.registerFunctions(p) end kind.registerEventListeners(p) p:onLoad() return p end
function hire(id,name,age,skills,tiers,look) table.insert(roster,TheContractorWorker.new(id,1,name,5,tiers,1000,age,0,1,0,skills,5)) roster[#roster].appearance=look or {} end
function run(p,ms) for i=1,ms/50 do p:onUpdate(50) end end''')
    return L, g
CREW = '''hire(3,"Megan Price",29,{grassland=10,harvesting=8,baling=8},{small=7,medium=8,large=9}) hire(1,"Tom Hartley",46,{harvesting=9,tillage=8,baling=7},{small=8,medium=8,large=7}) hire(2,"Ellie Marsh",31,{cropCare=9,seeding=7,haulage=6},{small=9,medium=6,large=4})
hire(4,"Callum Reid",24,{tillage=7,seeding=7,planting=5},{small=6,medium=7,large=5}) hire(5,"Joe Adeyemi",38,{cropCare=9,seeding=8,tillage=6},{small=8,medium=8,large=8}) hire(6,"Sam Whitlock",18,{tillage=4,baling=3,seeding=3},{small=4,medium=3,large=1})
table.insert(admins,{id=9,role="administrator",name="Priya Shah",level=2,appearance={}})'''
def placed(mod, tc):
    """(letter number or 'bar' or 'star', ink, x, y, z, width, height) for every piece on the cards."""
    L, g = game(mod, tc); L.execute(CREW + " camera.t={0,1.6,2} p=placeable(PlaceableOfficeTeam) run(p,2000) out={} for _,c in ipairs(p.officeTeam.cards) do for _,n in ipairs(c.nodes) do local x,y,z=getWorldTranslation(n) table.insert(out,{n.index or n.kind,n.mat,x,y,z,n.s[1],n.s[2]}) end end")
    return [tuple(q[i] for i in range(1, 8)) for q in g.out.values()]
if __name__ == "__main__":
    mod, tc = sys.argv[1:3]; L, g = game(mod, tc); ev = L.eval; L.execute(CREW + " camera.t={0,1.6,2} before=alive p=placeable(PlaceableOfficeTeam) run(p,9000)")
    assert not len(g.warnings), list(g.warnings.values()); assert g.loads == 7, g.loads
    assert [ev(f"p.officeTeam.cards[{i}].person and p.officeTeam.cards[{i}].person.name") for i in range(1, 9)] == ["Tom Hartley", "Ellie Marsh", "Megan Price", "Callum Reid", "Joe Adeyemi", "Sam Whitlock", "Priya Shah", None]
    assert [ev(f"blanks[{i}].v") for i in range(1, 9)] == [False] * 7 + [True] and [ev(f"photos[{i}].v") for i in range(1, 9)] == [True] * 7 + [False] and ev("photos[1].mat") == "photo:dataS/heads/m1.png"; q = ev("p.officeTeam.cards[1].person"); assert [(r[1], r[2]) for r in q.rows.values()] == [("Harvesting", 9), ("Tillage", 8), ("Baling", 7)] and q.stars == 4 and q.note == "S 8   M 8   L 7", list(q.items())
    assert ev("p.officeTeam.cards[7].person.role") == "Office administrator"; L.execute("run(p,3000)"); assert g.loads == 7                    # stands still, loaded once
    for i in range(1, 9): assert all(abs(c.t[1]) < .245 and abs(c.t[2]) < .157 for c in ev(f"p.officeTeam.cards[{i}].nodes").values()), i        # nothing beside its card
    L.execute("roster[1].appearance={icon='$dataS/heads/new.png'} run(p,4000)"); assert g.loads == 8 and [ev(f"photos[{i}].mat") for i in range(1, 8)].count("photo:dataS/heads/new.png") == 1     # a new look
    L.execute("table.remove(roster,1) run(p,4000)"); assert ev("photos[7].v") is False and ev("blanks[7].v")
    L.execute('for i=10,16 do hire(i,"Worker "..i,30,{baling=5},nil) end run(p,4000) seen={} for k=1,3 do for _,c in ipairs(p.officeTeam.cards) do if c.person then seen[c.person.name]=true end end run(p,46000) end count=0 for _ in pairs(seen) do count=count+1 end'); assert g.count == 13, g.count
    L.execute("p:onDelete()"); assert g.released == 1 and not len(g.warnings)
    # a model that fails, a mod that changed, no Contractor, somebody else's farm
    L, g = game(mod, tc); L.execute(CREW + " for _,w in ipairs(roster) do w.appearance={icon=''} end camera.t={0,1.6,2} p=placeable(PlaceableOfficeTeam) run(p,9000)"); assert L.eval("blanks[1].v") and g.loads == 1 and not len(g.warnings)
    L, g = game(mod, tc); L.execute(CREW + " FS25_TheContractor.TCWorkerAppearance.getPlayerStyle=function() error('changed') end camera.t={0,1.6,2} p=placeable(PlaceableOfficeTeam) run(p,9000)"); assert L.eval("blanks[1].v") and len(g.warnings) == 1, list(g.warnings.values())
    L, g = game(mod, tc); L.execute(CREW + " TheContractorWorker.getSkillsByRating=nil camera.t={0,1.6,2} p=placeable(PlaceableOfficeTeam) run(p,9000)"); assert len(g.warnings) == 1 and g.loads == 0
    L, g = game(mod, tc); L.execute("FS25_TheContractor=nil g_currentMission.TheContractor=nil camera.t={0,1.6,2} p=placeable(PlaceableOfficeTeam) run(p,9000) k=#p.officeTeam.cards[1].nodes p:onDelete()"); assert g.k > 5 and not len(g.warnings)
    print("staff cards ok")
    FILM = "camera.t={0,1,3} p=placeable(PlaceableOfficeFire) seen={} bad=0 for i=1,90 do p:onUpdate(40) for _,q in ipairs(p.officeFire.films) do local n=0 for j,f in ipairs(q.group.c) do if f.v then n=n+1 seen[q.group.kind..j]=true end end if n~=1 then bad=bad+1 end end end k=0 for _ in pairs(seen) do k=k+1 end camera.t={0,1,50} p:onUpdate(1100) a=p.officeFire.films[1].frame for i=1,20 do p:onUpdate(40) end"
    TURN = "function getParent(n) return n.parent end function getTranslation(n) return n.t[1],n.t[2],n.t[3] end function worldToLocal(n,x,y,z) return x,y,z end math.atan2=math.atan2 or math.atan function setRotation(n,a,b,c) n.ry=b end "
    L, g = game(mod, tc); L.execute(FILM); assert g.bad == 0 and g.k == 16 and L.eval("p.officeFire.films[1].frame") == g.a and L.eval("fireLight.colour[1]") > 1        # the log burner: flames and light
    L, g = game(mod, tc); L.execute(TURN + 'isOpen=true smoke=N("smoke",root) for i=1,16 do N("f",smoke) end ' + FILM); assert g.bad == 0 and g.k == 32 and L.eval("smoke.ry") == 0; L.execute("camera.t={5,1,0} p:onUpdate(40)"); assert abs(L.eval("smoke.ry") - 1.5708) < .001 and abs(L.eval("flames.ry") - 1.5708) < .001      # the fire pit
    L, g = game(mod, tc); L.execute(TURN + 'isOpen=true smoke=flames flames=nil fireLight=nil ' + FILM); assert g.bad == 0 and g.k == 16; print("fire ok")                 # the barbecue: smoke only
