"""Furniture 0.1.27.0: the Control Centre wall screen, in two widths. python3 screen27.py <unpacked 0.1.26.0>; then convert the three i3d files."""
import sys,os,shutil
M=os.path.join(sys.argv[1],'');H=os.path.dirname(os.path.abspath(__file__))
def edit(p,*rs):
    s=open(M+p,encoding='utf-8',newline='').read();nl='\r\n' if '\r\n' in s else '\n'
    for a,b in rs:
        a,b=a.replace('\n',nl),b.replace('\n',nl);assert s.count(a)==1,(p,s.count(a),a);s=s.replace(a,b)
    open(M+p,'w',encoding='utf-8',newline='').write(s)
shutil.copy(H+'/PlaceableOfficeControl.lua',M+'scripts/')
lin=lambda c:[((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c]
f=lambda q:' '.join('%.5f'%v for v in q)
def shape(n,i,v,t): return f'<IndexedTriangleSet name="{n}" shapeId="{i}" bvCenter="0 0 0" bvRadius="{max(sum(c*c for c in p[0])**.5 for p in v):.3f}"><Vertices count="{len(v)}" normal="true">'+''.join(f'<v p="{f(p)}" n="{f(nn)}"/>' for p,nn in v)+f'</Vertices><Triangles count="{len(t)}">'+''.join('<t vi="%d %d %d"/>'%q for q in t)+f'</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(v)}" firstIndex="0" numIndices="{3*len(t)}"/></Subsets></IndexedTriangleSet>'
def box(a,b,V=None):
    v,t=V if V else ([],[]); (x0,y0,z0),(x1,y1,z1)=a,b
    for n,q in (((-1,0,0),((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0))),((1,0,0),((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1))),((0,-1,0),((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1))),((0,1,0),((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0))),((0,0,1),((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))),((0,0,-1),((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)))):
        k=len(v);v+=[(p,n) for p in q];t+=[(k,k+1,k+2),(k,k+2,k+3)]
    return v,t
def write(name,mats,shapes,scene): open(M+f'i3d/{name}.i3d','w',newline='').write(f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{name}" version="1.6">\n<Files>\n</Files>\n<Materials>\n'+'\n'.join(mats)+'\n</Materials>\n<Shapes>\n'+'\n'.join(shapes)+'\n</Shapes>\n<Scene>\n'+scene+'\n</Scene>\n</i3D>\n')
# the colours, one metre squares from their lower left corner, like those in officeScreenText.i3d
COL=[('black',(0,0,0)),('panel',(24,24,24)),('row',(38,40,38)),('line',(70,72,70)),('white',(240,240,240)),('grey',(170,175,168)),('green',(155,200,60)),('gold',(245,190,90)),('red',(255,105,92)),('field',(62,92,52))]
write('officeControlColours',[f'<Material name="{n}Mat" materialId="{i}" diffuseColor="{f(lin(c))} 1" specularColor="0.1 1 0"/>' for i,(n,c) in enumerate(COL,1)],
 [shape('square',1,[((0,0,0),(0,0,1)),((1,0,0),(0,0,1)),((1,1,0),(0,0,1)),((0,1,0),(0,0,1))],[(0,1,2),(0,2,3)])],
 '<TransformGroup name="officeControlColours" nodeId="1">\n'+'\n'.join(f'<Shape name="{n}" nodeId="{i+1}" shapeId="1" materialIds="{i}" castsShadows="false" receiveShadows="true"/>' for i,(n,c) in enumerate(COL,1))+'\n</TransformGroup>')
ITEMS=[('controlScreenLarge','Control Centre wall screen, large',2.4,1.74,750),('controlScreen','Control Centre wall screen',2.0,1.66,600)]
for key,name,w,y,price in ITEMS:
    h=w*9/16;b=.025;front=.050
    v=box((-w/2-b,y-h/2-b,.001),(w/2+b,y+h/2+b,front-.004));v=box((-w/2,y-h/2,front-.004),(w/2,y+h/2,front),v)   # the edge lies a little behind the glass
    col=box((-w/2-b,y-h/2-b,-.008),(w/2+b,y+h/2+b,front))
    write(key,['<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>','<Material name="blackMat" materialId="2" diffuseColor="0.0012 0.0012 0.0013 1" specularColor="0.25 1 0"/>'],[shape('black',1,*v),shape('collision',2,*col)],
f'''<TransformGroup name="{key}" nodeId="1">
<TransformGroup name="visual" nodeId="2" clipDistance="80">
<Shape name="black" nodeId="3" shapeId="1" materialIds="2" castsShadows="true" receiveShadows="true"/>
</TransformGroup>
<Shape name="collision" nodeId="4" shapeId="2" materialIds="1" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" nonRenderable="true" castsShadows="false" receiveShadows="false"/>
<Shape name="pickCollision" nodeId="5" shapeId="2" materialIds="1" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" nonRenderable="true" castsShadows="false" receiveShadows="false"/>
<TransformGroup name="testAreaStart" nodeId="6" translation="-0.1 0 -0.1">
<TransformGroup name="testAreaEnd" nodeId="7" translation="0.2 0.5 0.2">
</TransformGroup>
</TransformGroup>
</TransformGroup>''')
    x=open(M+'xml/suppliesScreen.xml',encoding='utf-8').read()
    for a,c in (('type="officeBoard"','type="officeControl"'),('Supplies dashboard',name),('Contractor office furniture. Shows the supplies and bales you have in stock in The Contractor.',f'A {w:g} m wide screen for the office wall. With The Contractors Control Centre it shows the most urgent jobs on your fields and a map, and opens the full view when you stand in front of it. Without that mod it shows the job list of The Contractor.'),('images/suppliesScreen.dds',f'images/{key}.dds'),('<price>350<',f'<price>{price}<'),('i3d/suppliesScreen.i3d',f'i3d/{key}.i3d'),('layout="supplies" translation="0 1.6 0.0392" width="1.28" height="0.8"',f'layout="control" translation="0 {y} {front:.4f}" width="{w}" height="{h:.4f}"')):
        assert x.count(a)==1,a;x=x.replace(a,c)
    open(M+f'xml/{key}.xml','w',encoding='utf-8',newline='').write(x)
    if os.path.exists(f'{H}/icon_{key}.png'):
        from PIL import Image;Image.open(f'{H}/icon_{key}.png').convert('RGBA').save(M+f'images/{key}.dds',pixel_format='DXT5')
edit('modDesc.xml',('<version>0.1.26.0<','<version>0.1.27.0<'),('        <storeItem xmlFilename="xml/suppliesScreen.xml"/>\n','        <storeItem xmlFilename="xml/controlScreenLarge.xml"/>\n        <storeItem xmlFilename="xml/controlScreen.xml"/>\n        <storeItem xmlFilename="xml/suppliesScreen.xml"/>\n'),
 ('        <specialization name="officeBeacon" ','        <specialization name="officeControl" className="PlaceableOfficeControl" filename="scripts/PlaceableOfficeControl.lua"/>\n        <specialization name="officeBeacon" '),
 ('        <type name="officeScreenDesk" ','        <type name="officeControl" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeBoard"/><specialization name="officeControl"/></type>\n        <type name="officeScreenDesk" '))
edit('scripts/PlaceableOfficeBoard.lua',
 ('--   cards     the time cards beside it, in the IN and the OUT rack\n','--   cards     the time cards beside it, in the IN and the OUT rack\n--   control   the short version of The Contractors Control Centre, a mod of its\n--             own, see PlaceableOfficeControl.lua; without it the jobList\n'),
 ('planner, clock or cards")','planner, clock, cards or control")'),
 ('    table.insert(self.officeBoards, board)\n    local layouts =','''    table.insert(self.officeBoards, board)
    if layout == "control" then   -- its page has colours of its own
        board.colours, board.coloursRequestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeControl.COLOUR_FILE, self.baseDirectory), false, false)
        if board.colours == nil or board.colours == 0 then
            Logging.warning("TheContractorOffice: could not load the colours for a screen")
            board.colours, board.layout = nil, "jobList"
        end
    end
    local layouts ='''),
 ('        if board.pictureRequestId ~= nil then\n','''        if board.colours ~= nil then
            delete(board.colours)
            g_i3DManager:releaseSharedI3DFile(board.coloursRequestId)
        end
        if board.pictureRequestId ~= nil then
'''),
 ('-- Shrinks a long text a little, then cuts it.\n','''-- How wide a text is, in capital heights.
function PlaceableOfficeBoard.getTextWidth(style, text)
    local _, width = measure(PlaceableOfficeBoard.STYLES[style], text)
    return width
end

-- Shrinks a long text a little, then cuts it.
'''),
 ('    local items, pages\n    if board.layout == "jobs" then\n','''    local items, pages
    local centre = board.layout == "control" and PlaceableOfficeControl.getCentre() or nil
    if centre ~= nil then
        local glance = read(centre.getGlance, centre)
        items, pages = read(PlaceableOfficeControl.getItems, glance), 1
        if glance == nil then
            board.wait = PlaceableOfficeControl.READING_MS
        end
    end
    if items ~= nil then
        board.page = 0
    elseif board.layout == "control" then
        items, pages = PlaceableOfficeBoard.getJobListItems(farmId, board.page)
    elseif board.layout == "jobs" then
'''),
 ('    local function add(item, index, x, y, z, width, height)\n','''    local function getSquare(colour)
        if style.colours[colour] ~= nil then
            return getChildAt(shapes, style.colours[colour])
        end
        return getChildAt(getChildAt(board.colours, 0), PlaceableOfficeControl.COLOURS[colour])
    end
    local function add(item, shape, x, y, z, width, height)
'''),
 ('clone(getChildAt(shapes, index), false','clone(shape, false'),
 ('            add(item, style.colours[item.colour], x, y - size / 2,','            add(item, getSquare(item.colour), x, y - size / 2,'),
 ('            add(item, style.colours[item.colour], x, y, 0, 1, 1)','            add(item, getSquare(item.colour), x, y, 0, 1, 1)'),
 ('getMaterial(getChildAt(shapes, style.colours[item.colour]), 0)','getMaterial(getSquare(item.colour), 0)'),
 ('add(item, numColours + letter[1] - 1, x,','add(item, getChildAt(shapes, numColours + letter[1] - 1), x,'))
