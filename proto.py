"""Version 0.0.5.0 test pieces: toilet room, ceiling light, working clock, game-map board, oak-textured table.
Starts from the converted 0.0.4.0 mod (argument 1) and writes a kit that only needs the new models converted."""
import math, os, re, shutil, sys, zipfile
import build as b
from PIL import Image
B, CYL, C = b.B, b.CYL, b.C
OUT = "kit"
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(sys.argv[1], OUT+"/source"); S = OUT+"/source"
os.makedirs(S+"/scripts", exist_ok=True)
def write(p, t, nl=None): open(p,"w",encoding="utf-8",newline=nl).write(t)

GAME_TEX = "$data/shared/detailLibrary/nonMetallic/wood/"
TEXTURES = {"oakTex": (GAME_TEX+"wood2Oak_diffuse.dds", GAME_TEX+"wood2_normal.dds", GAME_TEX+"wood2_specular.dds"),
            "mapTex": ("../images/mapPlaceholder.dds",)}

class Model:
    def __init__(s): s.shapes=[]; s.mats=[]; s.files=[]; s.nid=1
    def fid(s, path):
        if path not in s.files: s.files.append(path)
        return s.files.index(path)+1
    def mat(s, name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)+1
    def mesh(s, name, parts, textured=False):
        V,T=[],[]
        for _,faces in parts:
            for f in faces:
                n=b.normal(f); k=len(V)
                ax=max(range(3), key=lambda i: abs(n[i])); u,v=[i for i in range(3) if i!=ax]
                V += [(p,n,(p[u]*.8,p[v]*.8)) for p in f]; T += [(k,k+i,k+i+1) for i in range(1,len(f)-1)]
        return s.add(name,V,T,textured)
    def add(s, name, V, T, textured):
        sid=len(s.shapes)+1; r=max(sum(c*c for c in p)**.5 for p,_,_ in V)
        v="".join(f'<v p="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" n="{n[0]:.4f} {n[1]:.4f} {n[2]:.4f}"'+(f' t0="{t[0]:.4f} {t[1]:.4f}"' if textured else '')+'/>' for p,n,t in V)
        tr="".join(f'<t vi="{a} {c} {d}"/>' for a,c,d in T)
        s.shapes.append(f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(V)}" normal="true"'+(' uv0="true"' if textured else '')+f'>{v}</Vertices><Triangles count="{len(T)}">{tr}</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{len(T)*3}"/></Subsets></IndexedTriangleSet>\n')
        return sid
    # scene nodes are (tag, name, attributes, children)
    def node(s, tag, name, attrs="", kids=()): return (tag,name,attrs,list(kids))
    def shape(s, name, sid, mat, extra='castsShadows="true" receiveShadows="true"'):
        return s.node("Shape",name,f'shapeId="{sid}" materialIds="{s.mat(mat)}" {extra}')
    def visuals(s, parts, prefix="", textures={}):
        out=[]
        for m in [m for m in C if any(p[0]==m for p in parts)]:
            tex=textures.get(m)
            sid=s.mesh(prefix+m,[p for p in parts if p[0]==m], bool(tex))
            out.append(s.shape(prefix+m, sid, tex or m))
        return out
    def hidden(s, name, parts, attrs):
        return s.shape(name, s.mesh(name,parts), "charcoal", attrs+' nonRenderable="true" castsShadows="false" receiveShadows="false"')
    def solid(s, parts):
        sid=s.mesh("block",parts); hide='nonRenderable="true" castsShadows="false" receiveShadows="false"'
        return [s.shape("collision",sid,"charcoal",'static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" '+hide),
                s.shape("pickCollision",sid,"charcoal",'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" '+hide)]
    def test_area(s):
        return s.node("TransformGroup","testAreaStart",'translation="-0.1 0 -0.1"',[s.node("TransformGroup","testAreaEnd",'translation="0.2 0.5 0.2"')])
    def save(s, key, root_kids):
        maps={}; counter=[1]
        def emit(node, path):
            tag,name,attrs,kids=node; counter[0]+=1; maps[name]=path
            open_=f'<{tag} name="{name}" nodeId="{counter[0]}" {attrs}'
            if not kids: return open_+"/>\n"
            return open_+">\n"+"".join(emit(c, f"{path}|{i}") for i,c in enumerate(kids))+f"</{tag}>\n"
        scene="".join(emit(c, f"0>{i}") for i,c in enumerate(root_kids))
        mats=""
        for i,m in enumerate(s.mats,1):
            if m in TEXTURES:
                t=TEXTURES[m]; body=f'<Texture fileId="{s.fid(t[0])}"/>'
                if len(t)>1: body+=f'<Normalmap fileId="{s.fid(t[1])}"/><Glossmap fileId="{s.fid(t[2])}"/>'
                mats+=f'<Material name="{m}" materialId="{i}">{body}</Material>\n'
            else:
                c=C[m]; mats+=f'<Material name="{m}" materialId="{i}" diffuseColor="{c[0]} {c[1]} {c[2]} 1" specularColor="0.25 0.5 0"/>\n'
        files="".join(f'<File fileId="{i}" filename="{f}"/>\n' for i,f in enumerate(s.files,1))
        write(f"{S}/i3d/{key}.i3d", f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n{files}</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{"".join(s.shapes)}</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{scene}</TransformGroup>\n</Scene>\n</i3D>\n')
        for x in (S+f"/i3d/{key}.i3d.shapes",):
            if os.path.exists(x): os.remove(x)
        return maps

def placeable(key, kind, name, price, maps, extra=""):
    ids="".join(f'\n        <i3dMapping id="{n}" node="{p}"/>' for n,p in maps.items())
    write(f"{S}/xml/{key}.xml", f'''<?xml version="1.0" encoding="utf-8"?>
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
        <brush><type>placeable</type><category>buildings</category><tab>{TAB[key]}</tab></brush>
    </storeData>
    <base><filename>i3d/{key}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>{extra}
    <i3dMappings>{ids}
    </i3dMappings>
</placeable>
''')
def icon(key, parts): b.picture(parts,256).save(f"{S}/images/{key}.dds", pixel_format="DXT5")
TAB={"toiletRoom":"contractorWalls","ceilingLight":"contractorDecor","wallClock":"contractorDecor","wallMap":"contractorMeeting","tableRoundWood":"contractorMeeting"}

LIGHT='type="point" color="1.6 1.45 1.2" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="{}" clipDistance="80"'
TRIGGER='static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"'
def lights_xml(): return '''
    <lights>
        <group triggerNode="lightTrigger"/>
        <realLights>
            <low><light node="lamp" groupIndex="1"/></low>
            <high><light node="lamp" groupIndex="1"/></high>
        </realLights>
    </lights>'''

# ---- 1. toilet room: 1.8 x 2.0 m, roofed, door opens outwards ----
W,D,H = 1.8, 2.0, 2.4
walls = [B("white",-W/2+.04,0,0,.08,H,D), B("white",W/2-.04,0,0,.08,H,D), B("white",0,0,-D/2+.04,W-.16,H,.08),
         B("white",-.66,0,D/2-.04,.32,H,.08), B("white",.66,0,D/2-.04,.32,H,.08), B("white",0,2.1,D/2-.04,1.0,.3,.08,0),
         B("charcoal",0,H,0,W+.04,.06,D+.04), B("oak",-.475,0,D/2-.04,.05,2.1,.11), B("oak",.475,0,D/2-.04,.05,2.1,.11)]
fittings = b.move(b.toilet,.35,0,-.19) + b.move(b.washbasin,-.48,0,-.66)
fittings += b.move(b.sign("TOILET",2.16,.016),0,0,D/2+.02)
door = [B("walnut",.45,.02,0,.89,2.06,.045), B("steel",.78,1.02,.04,.12,.025,.03), B("steel",.78,1.02,-.04,.12,.025,.03)]
m=Model()
roomsolid = walls + b.move(b.toilet,.35,0,-.19) + b.move(b.washbasin,-.48,0,-.66)
kids = [m.node("TransformGroup","visual","",m.visuals(walls+fittings))] + m.solid(roomsolid)
kids += [m.node("TransformGroup","door",f'translation="-0.45 0 {D/2-.04}"',
              m.visuals(door,"door_") + [m.hidden("doorCollision",[B("walnut",.45,.02,0,.89,2.06,.05,0)],'kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000"')])]
kids += [m.node("TransformGroup","doorTriggerPos",f'translation="0 1 {D/2}"',[m.hidden("doorTrigger",[B("charcoal",0,-1,0,1.4,2,2.0,0)],TRIGGER)]),
         m.node("TransformGroup","lightTriggerPos",'translation="0 1 0"',[m.hidden("lightTrigger",[B("charcoal",0,-1,0,1.5,2,1.6,0)],TRIGGER)]),
         m.node("Light","lamp",'translation="0 2.25 0" '+LIGHT.format(4)), m.test_area()]
maps=m.save("toiletRoom",kids); icon("toiletRoom", walls+fittings+b.move(door,-.45,0,D/2-.04))
placeable("toiletRoom","officeRoom","Toilet room with door",900,maps,'''
    <animatedObjects>
        <animatedObject saveId="toiletDoor">
            <animation duration="1.2">
                <part node="door">
                    <keyFrame time="0" rotation="0 0 0"/>
                    <keyFrame time="1.2" rotation="0 -100 0"/>
                </part>
            </animation>
            <controls triggerNode="doorTrigger" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>
        </animatedObject>
    </animatedObjects>'''+lights_xml())

# ---- 2. ceiling light, switched from underneath ----
lamp_parts=[B("charcoal",0,2.78,0,1.3,.07,.36,.015), B("white",0,2.765,0,1.22,.015,.28,0), B("steel",-.45,2.85,0,.015,.35,.015), B("steel",.45,2.85,0,.015,.35,.015)]
m=Model()
kids=[m.node("TransformGroup","visual","",m.visuals(lamp_parts))]+m.solid(lamp_parts)
kids+=[m.node("TransformGroup","lightTriggerPos",'translation="0 1 0"',[m.hidden("lightTrigger",[B("charcoal",0,-1,0,2.5,2,2.5,0)],TRIGGER)]),
       m.node("Light","lamp",'translation="0 2.6 0" '+LIGHT.format(9)), m.test_area()]
maps=m.save("ceilingLight",kids); icon("ceilingLight",lamp_parts)
placeable("ceilingLight","officeLight","Ceiling light",60,maps,lights_xml())

# ---- 3. clock that follows the game time ----
face=b.stand([CYL("charcoal",0,0,0,.24,.04,48), CYL("white",0,.04,0,.21,.004,48)]
             +[B("charcoal",.18*math.sin(i*math.pi/6),.044,-.18*math.cos(i*math.pi/6),.018,.003,.018,0) for i in range(12)], 2.0)
hour=[B("charcoal",0,-.02,0,.02,.14,.004,0)]; minute=[B("charcoal",0,-.03,0,.012,.205,.004,0)]
m=Model()
kids=[m.node("TransformGroup","visual","",m.visuals(face))]+m.solid(face)
kids+=[m.node("TransformGroup","hourHand",'translation="0 2 0.048"',m.visuals(hour,"h_")),
       m.node("TransformGroup","minuteHand",'translation="0 2 0.054"',m.visuals(minute,"m_")), m.test_area()]
maps=m.save("wallClock",kids); icon("wallClock",face+b.move(hour,0,2,.05)+b.move(minute,0,2,.056))
placeable("wallClock","officeClock","Wall clock (game time)",15,maps,'''
    <officeClock hourNode="hourHand" minuteNode="minuteHand"/>''')

# ---- 4. wall board showing the current map ----
holder=Image.new("RGB",(512,512),(196,186,150)); b.picture(b.farm_map(1.6,1.6),512); holder.paste(b.picture(b.farm_map(1.6,1.6),512).convert("RGB"),(0,0))
holder.save(f"{S}/images/mapPlaceholder.dds", pixel_format="DXT1")
frame=[B("walnut",0,.78,0,1.66,1.66,.035)]
m=Model()
def quad(z):
    pts=[(-.76,.85,z),(.76,.85,z),(.76,2.37,z),(-.76,2.37,z)]
    uv=[(.25,.25),(.75,.25),(.75,.75),(.25,.75)]   # the overview picture has a border a quarter wide
    return [(p,(0,0,1),t) for p,t in zip(pts,uv)], [(0,1,2),(0,2,3)]
kids=[m.node("TransformGroup","visual","",m.visuals(frame))]+m.solid(frame)
V,T=quad(.021); kids+=[m.shape("mapFace",m.add("mapFace",V,T,True),"mapTex",'castsShadows="false" receiveShadows="true"'), m.test_area()]
maps=m.save("wallMap",kids); icon("wallMap",b.wall_map)
placeable("wallMap","officeMap","Wall map of this farm area",50,maps,'''
    <officeMap node="mapFace"/>''')

# ---- 5. realism sample: round table with the game's own oak ----
m=Model()
kids=[m.node("TransformGroup","visual","",m.visuals(b.round_table, textures={"oak":"oakTex"}))]+m.solid(b.round_table)+[m.test_area()]
maps=m.save("tableRoundWood",kids); icon("tableRoundWood",b.round_table)
placeable("tableRoundWood","simplePlaceable","Round table, real oak (sample)",950,maps)

write(S+"/scripts/PlaceableOfficeClock.lua", '''-- Turns the clock hands to match the in-game time.
PlaceableOfficeClock = {}

function PlaceableOfficeClock.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeClock.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeClock#hourNode", "Hour hand")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeClock#minuteNode", "Minute hand")
end

function PlaceableOfficeClock.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "officeUpdateClock", PlaceableOfficeClock.officeUpdateClock)
end

function PlaceableOfficeClock.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeClock)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeClock)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeClock)
end

function PlaceableOfficeClock:onLoad(savegame)
    self.officeHourNode = self.xmlFile:getValue("placeable.officeClock#hourNode", nil, self.components, self.i3dMappings)
    self.officeMinuteNode = self.xmlFile:getValue("placeable.officeClock#minuteNode", nil, self.components, self.i3dMappings)
    self:officeUpdateClock()
end

function PlaceableOfficeClock:onFinalizePlacement()
    g_messageCenter:subscribe(MessageType.MINUTE_CHANGED, self.officeUpdateClock, self)
    self:officeUpdateClock()
end

function PlaceableOfficeClock:onDelete()
    g_messageCenter:unsubscribeAll(self)
end

function PlaceableOfficeClock:officeUpdateClock()
    local environment = g_currentMission ~= nil and g_currentMission.environment or nil
    if environment == nil or self.officeHourNode == nil or self.officeMinuteNode == nil then
        return
    end
    local hour, minute = environment.currentHour, environment.currentMinute
    setRotation(self.officeHourNode, 0, 0, -math.rad(((hour % 12) + minute / 60) * 30))
    setRotation(self.officeMinuteNode, 0, 0, -math.rad(minute * 6))
end
''')
write(S+"/scripts/PlaceableOfficeMap.lua", '''-- Puts the current map's overview picture on the board.
PlaceableOfficeMap = {}

function PlaceableOfficeMap.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeMap.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeMap#node", "Face that shows the map")
end

function PlaceableOfficeMap.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeMap)
end

function PlaceableOfficeMap:onLoad(savegame)
    if not self.isClient then
        return
    end
    local node = self.xmlFile:getValue("placeable.officeMap#node", nil, self.components, self.i3dMappings)
    local filename = g_currentMission.mapImageFilename
    if node == nil or filename == nil then
        Logging.info("TheContractorOffice: no map picture found (node %s, file %s)", tostring(node), tostring(filename))
        return
    end
    local material = setMaterialDiffuseMapFromFile(getMaterial(node, 0), filename, true, true, false)
    setMaterial(node, material, 0)
end
''')

# ---- modDesc ----
md=open(S+"/modDesc.xml",encoding="utf-8").read()
md=md.replace("<version>0.0.4.0</version>","<version>0.0.5.0</version>")
for k in ("toiletRoom","ceilingLight","tableRoundWood"):
    md=md.replace("    </storeItems>",f'    <storeItem xmlFilename="xml/{k}.xml"/>\n    </storeItems>')
base='className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"'
types="".join(f'\n        <type name="{n}" parent="placeable" {base}>'+"".join(f'<specialization name="{s}"/>' for s in ("placement",)+sp)+'</type>'
              for n,sp in (("officeRoom",("animatedObjects","lights")),("officeLight",("lights",)),("officeClock",("officeClock",)),("officeMap",("officeMap",))))
md=md.replace("</modDesc>",f'''    <placeableSpecializations>
        <specialization name="officeClock" className="PlaceableOfficeClock" filename="scripts/PlaceableOfficeClock.lua"/>
        <specialization name="officeMap" className="PlaceableOfficeMap" filename="scripts/PlaceableOfficeMap.lua"/>
    </placeableSpecializations>
    <placeableTypes>{types}
    </placeableTypes>
</modDesc>''')
write(S+"/modDesc.xml",md)

write(OUT+"/convert_and_pack.bat", r'''@echo off
setlocal
set "GAME=C:\Program Files (x86)\Steam\steamapps\common\Farming Simulator 25/"
cd /d "%~dp0"
if not exist "i3dConverter.exe" goto noconverter
if not exist "%GAME%data" goto nogame
for %%F in (i3d\*.i3d) do if not exist "i3d\%%~nxF.shapes" i3dConverter.exe -in "%~dp0i3d\%%~nxF" -out "%~dp0i3d\%%~nxF" -gamePath "%GAME%"
set FAILED=
for %%F in (i3d\*.i3d) do if not exist "i3d\%%~nxF.shapes" set FAILED=1
if defined FAILED goto failed
if not exist "READY" mkdir "READY"
tar -a -cf "READY\FS25_TheContractorOffice.zip" modDesc.xml icon.dds xml images i3d scripts
if errorlevel 1 goto failed
echo.
echo SUCCESS. The mod is in the READY folder.
goto end
:noconverter
echo Copy i3dConverter.exe into the same folder as this file, then run it again.
goto end
:nogame
echo Farming Simulator 25 was not found at the path set near the top of this file.
goto end
:failed
echo FAILED. Send a screenshot of this window.
:end
echo.
pause
''', nl="\r\n")
# the zip is laid out as an FS25 mod (modDesc.xml at the top); the converter script is a separate file
os.replace(OUT+"/convert_and_pack.bat", "convert_and_pack.bat")
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            p=os.path.join(root,f); z.write(p, os.path.relpath(p,S))
