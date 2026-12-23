"""0.0.8.0: colour choices for sofas and kitchen units, fabric weave, one construction tab.
Argument 1: the converted 0.0.7.0 mod folder. Only the rebuilt models need converting."""
import io, os, re, shutil, sys, zipfile, glob
import numpy as np
from PIL import Image
src=open("proto.py").read()
exec(src[:src.index("# ---- 1. toilet room")].replace('shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(sys.argv[1], OUT+"/source"); S = OUT+"/source"',
                                                      'shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(sys.argv[1], OUT); S = OUT'))
exec(open("wood.py").read().split("def top(")[0])
u=open("upd.py").read(); exec(u[u.index("def save_dds_mips"):u.index("name, base, seed")])

OAKS={"oak":(202,170,126,3,6,.16),"walnut":(112,78,52,9,4,.20)}
def surface(rgb, kind, seed=1):
    rng=np.random.default_rng(seed); y,x=np.mgrid[0:512,0:512]
    fine=lambda s: np.asarray(Image.fromarray((rng.random((512//s,512//s))*255).astype(np.uint8)).resize((512,512),Image.BICUBIC),float)/255-.5
    if kind=="weave": g=1+.09*np.sin(x*np.pi/3)*np.sin(y*np.pi/3)+.16*fine(2)+.07*fine(16)
    elif kind=="stone": g=1+.22*fine(2)+.10*fine(8)+.06*fine(64)
    else: g=1+.025*fine(4)
    return Image.fromarray(np.clip(np.array(rgb)[None,None,:]*g[:,:,None],0,255).astype(np.uint8))
def wood(name):
    r,g,b_,seed,planks,con=OAKS[name]; return oak((r,g,b_),seed,planks,con).resize((512,512),Image.LANCZOS)

PALETTE={ # first entry is the default
 "officeFabric":("Fabric colour",[("Forest green",(52,92,68),"weave"),("Charcoal",(62,66,70),"weave"),("Grey",(128,132,134),"weave"),
                                  ("Navy",(46,62,100),"weave"),("Burgundy",(110,40,48),"weave"),("Tan leather",(150,100,62),"stone")]),
 "officeCabinet":("Cupboard colour",[("Cream",(210,200,170),"paint"),("White",(232,232,228),"paint"),("Sage green",(130,150,122),"paint"),
                                  ("Navy",(44,60,92),"paint"),("Graphite",(70,74,78),"paint"),("Oak",(202,170,126),"oak")]),
 "officeWorktop":("Worktop",[("Walnut",(112,78,52),"walnut"),("Oak",(202,170,126),"oak"),("Slate",(72,76,80),"stone"),("White stone",(214,212,206),"stone")])}
os.makedirs(S+"/images/colour",exist_ok=True)
for kind,(_,opts) in PALETTE.items():
    for i,(n,rgb,look) in enumerate(opts,1):
        im=wood(look) if look in OAKS else surface(rgb,look,i)
        save_dds_mips(im, f"{S}/images/colour/{kind}_{i}.dds")
    TEXTURES[kind+"Tex"]=(f"../images/colour/{kind}_1.dds",)

SOFAS={"sofaL":None,"sofaTwo":None,"sofaThree":None,"armchair":None}
KITCHEN=["kitchenRun","sinkUnit","baseUnit","worktop","kettleUnit","microwaveUnit","coffeeStation"]
PARTS={k:p for k,_,_,p in b.ITEMS}
FACES={k:{"green":"officeFabric"} for k in SOFAS}
for k in KITCHEN:
    FACES[k]={"grey":"officeCabinet"} if k=="coffeeStation" else {"cream":"officeCabinet","walnut":"officeWorktop"}
def xml_read(p):
    raw=open(p,"rb").read(); e="iso-8859-1" if b"iso-8859-1" in raw[:60] else "utf-8"; return raw.decode(e),e
for key,faces in FACES.items():
    parts=PARTS[key]; faces={c:k for c,k in faces.items() if any(p[0]==c for p in parts)}
    tex={c:k+"Tex" for c,k in faces.items()}
    if any(p[0]=="oak" for p in parts):
        TEXTURES["oakTex"]=("../images/oak.dds","$data/shared/default_normal.dds","$data/shared/default_specular.dds"); tex["oak"]="oakTex"
    m=Model()
    maps=m.save(key, m.visuals(parts,textures=tex)+[m.test_area()]+m.solid(parts))
    t,e=xml_read(f"{S}/xml/{key}.xml")
    t=t.replace('<placeable type="simplePlaceable">','<placeable type="officeColour">')
    blocks=""
    for kind in faces.values():
        title,opts=PALETTE[kind]
        rows="".join(f'\n        <{kind}Configuration name="{n}" color="{" ".join(f"{(c/255)**2.2:.4f}" for c in rgb)}" saveId="{kind}{i}"'+(' isDefault="true"' if i==1 else '')+'/>' for i,(n,rgb,_) in enumerate(opts,1))
        blocks+=f'\n    <{kind}Configurations title="{title}">{rows}\n    </{kind}Configurations>'
    lines="".join(f'\n        <face node="{c}" kind="{k}"/>' for c,k in faces.items())
    ids="".join(f'\n        <i3dMapping id="{c}" node="{maps[c]}"/>' for c in faces)
    t=t.replace("\n    <i3dMappings>",f"{blocks}\n    <officeColour>{lines}\n    </officeColour>\n    <i3dMappings>").replace("\n    </i3dMappings>",ids+"\n    </i3dMappings>")
    open(f"{S}/xml/{key}.xml","wb").write(t.encode(e))

kinds=list(PALETTE)
write(S+"/scripts/PlaceableOfficeColour.lua", f'''-- Colour choices: swaps the picture on the chosen surfaces.
PlaceableOfficeColour = {{}}
PlaceableOfficeColour.KINDS = {{ {", ".join(f'{{ name = "{k}", title = "{PALETTE[k][0]}" }}' for k in kinds)} }}

function PlaceableOfficeColour.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeColour.initSpecialization()
    for _, kind in ipairs(PlaceableOfficeColour.KINDS) do
        g_placeableConfigurationManager:addConfigurationType(kind.name, kind.title, nil, PlaceableConfigurationItemColor)
    end
end

function PlaceableOfficeColour.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeColour.face(?)#node", "Coloured surface")
    schema:register(XMLValueType.STRING, basePath .. ".officeColour.face(?)#kind", "Which colour choice it follows")
end

function PlaceableOfficeColour.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeColour)
end

function PlaceableOfficeColour:onLoad(savegame)
    if not self.isClient then
        return
    end
    self.xmlFile:iterate("placeable.officeColour.face", function(_, key)
        local node = self.xmlFile:getValue(key .. "#node", nil, self.components, self.i3dMappings)
        local kind = self.xmlFile:getValue(key .. "#kind")
        if node ~= nil and kind ~= nil then
            local index = self.configurations ~= nil and self.configurations[kind] or 1
            local filename = Utils.getFilename("images/colour/" .. kind .. "_" .. index .. ".dds", self.baseDirectory)
            local material = setMaterialDiffuseMapFromFile(getMaterial(node, 0), filename, true, true, false)
            setMaterial(node, material, 0)
        end
    end)
end
''')

# ---- one construction tab, items kept together by room ----
ORDER=" ".join(keys for _,_,keys in b.TABS).split()
md,e=xml_read(S+"/modDesc.xml")
have=re.findall(r'<storeItem xmlFilename="xml/(\w+)\.xml"/>',md)
have.sort(key=lambda k: ORDER.index(k) if k in ORDER else {"toiletRoom":ORDER.index("toiletCubicle"),"tableRoundWood":999}.get(k,999))
md=re.sub(r"<storeItems>.*?</storeItems>","<storeItems>"+"".join(f'\n        <storeItem xmlFilename="xml/{k}.xml"/>' for k in have)+"\n    </storeItems>",md,flags=re.S)
md=re.sub(r"<constructionCategories>.*?</constructionCategories>",'<constructionCategories>\n        <tab categoryName="buildings" name="contractorOffice" title="The Contractor Office"/>\n    </constructionCategories>',md,flags=re.S)
md=md.replace("</placeableSpecializations>",'    <specialization name="officeColour" className="PlaceableOfficeColour" filename="scripts/PlaceableOfficeColour.lua"/>\n    </placeableSpecializations>')
md=md.replace("</placeableTypes>",'    <type name="officeColour" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeColour"/></type>\n    </placeableTypes>')
md=md.replace("<version>0.0.7.0</version>","<version>0.0.8.0</version>")
open(S+"/modDesc.xml","wb").write(md.encode(e))
for x in glob.glob(S+"/xml/*.xml"):
    t,e=xml_read(x); open(x,"wb").write(re.sub(r"<tab>\w+</tab>","<tab>contractorOffice</tab>",t).encode(e))
for k in FACES:
    f=f"{S}/i3d/{k}.i3d.shapes"
    if os.path.exists(f): os.remove(f)
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(S):
        for f in sorted(files):
            q=os.path.join(root,f); z.write(q, os.path.relpath(q,S))
print(len(FACES),"rebuilt;",len(have),"items")

sheet=Image.new("RGB",(6*130,3*150),(60,64,62))
from PIL import ImageDraw, ImageFont
d=ImageDraw.Draw(sheet)
for r,(kind,(title,opts)) in enumerate(PALETTE.items()):
    for i,(n,_,_) in enumerate(opts):
        sheet.paste(Image.open(f"{S}/images/colour/{kind}_{i+1}.dds").convert("RGB").crop((0,0,256,256)).resize((114,114)),(i*130+8,r*150+8))
        d.text((i*130+65,r*150+134),n,fill="white",anchor="mm",font=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",13))
sheet.save("colours.png")
