"""0.0.6.0: oak A on everything oak, field outlines and a brighter map, glowing light panel.
Argument 1: the converted 0.0.5.0 mod folder. Only rebuilt models need converting again."""
import io, os, re, shutil, sys, zipfile
import numpy as np
from PIL import Image
src = open("proto.py").read()
head = src[:src.index("# ---- 1. toilet room")].replace('shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(sys.argv[1], OUT+"/source"); S = OUT+"/source"',
                                                     'shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(sys.argv[1], OUT); S = OUT')
exec(head)
exec(open("wood.py").read().split("def top(")[0])

def save_dds_mips(img, path):
    levels=[]; n=img.width
    while n>=1:
        t=img.resize((max(n,4),)*2, Image.LANCZOS); f=io.BytesIO(); t.save(f,"DDS",pixel_format="DXT1"); levels.append(f.getvalue()); n//=2
    h=bytearray(levels[0][:128])
    put=lambda o,v: h.__setitem__(slice(o,o+4), v.to_bytes(4,"little"))
    get=lambda o: int.from_bytes(h[o:o+4],"little")
    put(8,get(8)|0x20000); put(28,len(levels)); put(108,get(108)|0x400008)
    open(path,"wb").write(bytes(h)+b"".join(l[128:] for l in levels))

name, base, seed, planks, contrast = OPTIONS[0]
save_dds_mips(oak(base,seed,planks,contrast), S+"/images/oak.dds")
TEXTURES["oakTex"]=("../images/oak.dds","$data/shared/default_normal.dds","$data/shared/default_specular.dds")
b.C["oak"]=(.57,.40,.20)

done=[]
for key,_,_,parts in b.ITEMS:
    if key in ("wallClock","wallMap") or not any(p[0]=="oak" for p in parts): continue
    m=Model()
    kids=m.visuals(parts, textures={"oak":"oakTex"})+[m.test_area()]+m.solid(parts)   # same node order as before
    m.save(key,kids); icon(key,parts); done.append(key)

m=Model()
m.save("tableRoundWood",[m.node("TransformGroup","visual","",m.visuals(b.round_table, textures={"oak":"oakTex"}))]+m.solid(b.round_table)+[m.test_area()])
p=S+"/xml/tableRoundWood.xml"; t=open(p).read().replace("<showInStore>true</showInStore>","<showInStore>false</showInStore>"); write(p,t)   # sample: hidden, placed ones stay
done.append("tableRoundWood")

# ---- ceiling light: a glowing sheet that shows only while the light is on ----
lamp_parts=[B("charcoal",0,2.78,0,1.3,.07,.36,.015), B("white",0,2.765,0,1.22,.015,.28,0), B("steel",-.45,2.85,0,.015,.35,.015), B("steel",.45,2.85,0,.015,.35,.015)]
m=Model()
glow=[B("white",0,.158,0,1.2,.004,.26,0)]   # relative to the light, which hangs at 2.6
sheet=m.shape("glow",m.mesh("glow",glow),"glow",'castsShadows="false" receiveShadows="false"')
kids=[m.node("TransformGroup","visual","",m.visuals(lamp_parts))]+m.solid(lamp_parts)
kids+=[m.node("TransformGroup","lightTriggerPos",'translation="0 1 0"',[m.hidden("lightTrigger",[B("charcoal",0,-1,0,2.5,2,2.5,0)],TRIGGER)]),
       m.node("Light","lamp",'translation="0 2.6 0" '+LIGHT.format(9),[sheet]), m.test_area()]
C["glow"]=(1,.95,.82)
m.save("ceilingLight",kids)
p=S+"/i3d/ceilingLight.i3d"; t=open(p).read().replace('<Material name="glow"','<Material emissiveColor="1 0.93 0.75 1" name="glow"'); write(p,t)
del C["glow"]; done.append("ceilingLight")

# ---- wall map: add a line piece the script copies along each field edge ----
m=Model()
frame=[B("walnut",0,.78,0,1.66,1.66,.035)]
pts=[(-.76,.85,.021),(.76,.85,.021),(.76,2.37,.021),(-.76,2.37,.021)]; uv=[(.25,.25),(.75,.25),(.75,.75),(.25,.75)]
kids=[m.node("TransformGroup","visual","",m.visuals(frame))]+m.solid(frame)
kids+=[m.shape("mapFace",m.add("mapFace",[(p_,(0,0,1),t_) for p_,t_ in zip(pts,uv)],[(0,1,2),(0,2,3)],True),"mapTex",'castsShadows="false" receiveShadows="true"'), m.test_area()]
kids+=[m.shape("mapLine",m.mesh("mapLine",[B("cream",0,-.0025,0,1,.005,.002,0)]),"cream",'castsShadows="false" receiveShadows="true"')]
maps=m.save("wallMap",kids); done.append("wallMap")
p=S+"/xml/wallMap.xml"; t=open(p).read()
t=t.replace('<officeMap node="mapFace"/>','<officeMap node="mapFace" lineNode="mapLine"/>').replace('\n    </i3dMappings>',f'\n        <i3dMapping id="mapLine" node="{maps["mapLine"]}"/>\n    </i3dMappings>'); write(p,t)

p=S+"/scripts/PlaceableOfficeMap.lua"; t=open(p).read()
t=t.replace('"Face that shows the map")','''"Face that shows the map")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeMap#lineNode", "Line piece copied along field edges")''')
t=t.replace('''    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeMap)''','''    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeMap)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableOfficeMap)''')
# loading the picture as non-sRGB shows it lighter
t=t.replace('filename, true, true, false)','filename, true, false, false)')
t=t.replace('function PlaceableOfficeMap:onLoad(savegame)\n','''function PlaceableOfficeMap:onLoad(savegame)
    self.officeMapLine = self.xmlFile:getValue("placeable.officeMap#lineNode", nil, self.components, self.i3dMappings)
    if self.officeMapLine ~= nil then
        setVisibility(self.officeMapLine, false)
    end
''')
t+='''
-- Draws the outline of every field. The board is 1.52 m square, centred 1.61 m up.
function PlaceableOfficeMap:onFinalizePlacement()
    local template = self.officeMapLine
    local size = g_currentMission.terrainSize
    if not self.isClient or template == nil or size == nil or g_fieldManager == nil then
        return
    end
    local board, centre = 1.52, 1.61
    local parent = getParent(template)
    local count = 0
    for _, field in pairs(g_fieldManager.fields) do
        local points = field.getPolygonPoints ~= nil and field:getPolygonPoints() or field.polygonPoints
        for i = 1, points ~= nil and #points or 0 do
            local ax, _, az = getWorldTranslation(points[i])
            local bx, _, bz = getWorldTranslation(points[i % #points + 1])
            local x1, y1 = ax / size * board, centre - az / size * board
            local x2, y2 = bx / size * board, centre - bz / size * board
            local length = math.sqrt((x2 - x1) ^ 2 + (y2 - y1) ^ 2)
            if length > 0.001 and count < 3000 then
                local line = clone(template, false, false, false)
                link(parent, line)
                setTranslation(line, (x1 + x2) / 2, (y1 + y2) / 2, 0.0225)
                setRotation(line, 0, 0, math.atan2(y2 - y1, x2 - x1))
                setScale(line, length, 1, 1)
                setVisibility(line, true)
                count = count + 1
            end
        end
    end
    Logging.info("TheContractorOffice: drew %d field edges on the wall map", count)
end
'''
write(p,t)

p=S+"/modDesc.xml"; t=open(p).read().replace("<version>0.0.5.0</version>","<version>0.0.6.0</version>"); write(p,t)
for k in done:
    f=f"{S}/i3d/{k}.i3d.shapes"
    if os.path.exists(f): os.remove(f)
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q, os.path.relpath(q,S))
print(len(done), done)
