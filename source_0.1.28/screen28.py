"""Furniture 0.1.28.0: the control centre section. python3 screen28.py <unpacked 0.1.27.0>; then convert controlScreenHarvest, controlScreenCare, controlWallPanel, controlCarpet."""
import sys,os,shutil
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/screen27.py').read()
exec(src.split('# the colours, one metre squares')[0].replace("os.path.dirname(os.path.abspath(__file__))",repr(H)))
HID='<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>'
mat=lambda n,i,c,s='0.25 1 0',e='':f'<Material name="{n}Mat" materialId="{i}" diffuseColor="{f(lin(c))} 1" specularColor="{s}"{e}/>'
def item(key,mats,shapes,parts,col,solid=True):
    """parts: names of the shapes to see, in order; col: box for the hand and, if solid, for the player"""
    n=len(parts);sh=[shape(p,i,*shapes[p]) for i,p in enumerate(parts,1)]+[shape('collision',n+1,*box(*col))]
    s='\n'.join(f'<Shape name="{p}" nodeId="{i+2}" shapeId="{i}" materialIds="{i+1}" castsShadows="{"false" if p=="strip" else "true"}" receiveShadows="true"/>' for i,p in enumerate(parts,1))
    c=f'<Shape name="collision" nodeId="20" shapeId="{n+1}" materialIds="1" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" nonRenderable="true" castsShadows="false" receiveShadows="false"/>\n' if solid else ''
    write(key,[HID]+mats,sh,f'<TransformGroup name="{key}" nodeId="1">\n<TransformGroup name="visual" nodeId="2" clipDistance="80">\n{s}\n</TransformGroup>\n{c}<Shape name="pickCollision" nodeId="21" shapeId="{n+1}" materialIds="1" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" nonRenderable="true" castsShadows="false" receiveShadows="false"/>\n<TransformGroup name="testAreaStart" nodeId="22" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="23" translation="0.2 0.5 0.2">\n</TransformGroup>\n</TransformGroup>\n</TransformGroup>')
def icon(key):
    if os.path.exists(f'{H}/icon_{key}.png'):
        from PIL import Image;Image.open(f'{H}/icon_{key}.png').convert('RGBA').save(M+f'images/{key}.dds',pixel_format='DXT5')
def settings(base,key,*rs):
    x=open(M+f'xml/{base}.xml',encoding='utf-8').read()
    for a,c in rs: assert x.count(a)==1,(key,a);x=x.replace(a,c)
    open(M+f'xml/{key}.xml','w',encoding='utf-8',newline='').write(x);icon(key)
# the upright side screens, as high as the 2.4 m wall screen
w,h,y,b,front=.74,1.35,1.74,.025,.050
for key,layout,name,text in (('controlScreenHarvest','controlHarvest','Control Centre side screen, harvest ahead','the harvest of the next twelve months and the crops that are ripe first'),('controlScreenCare','controlCare','Control Centre side screen, field care','how many fields still need weeding, fertiliser, lime, ploughing, stone picking or rolling')):
    v=box((-w/2-b,y-h/2-b,.001),(w/2+b,y+h/2+b,front-.004));v=box((-w/2,y-h/2,front-.004),(w/2,y+h/2,front),v)
    item(key,[mat('black',2,(4,4,4))],{'black':v},['black'],((-w/2-b,y-h/2-b,-.008),(w/2+b,y+h/2+b,front)))
    settings('suppliesScreen',key,('Supplies dashboard',name),('Contractor office furniture. Shows the supplies and bales you have in stock in The Contractor.',f'An upright screen for beside the large wall screen. With The Contractors Control Centre it shows {text}.'),('images/suppliesScreen.dds',f'images/{key}.dds'),('<price>350<','<price>300<'),('i3d/suppliesScreen.i3d',f'i3d/{key}.i3d'),('layout="supplies" translation="0 1.6 0.0392" width="1.28" height="0.8"',f'layout="{layout}" translation="0 {y} {front:.4f}" width="{w}" height="{h}"'))
# the charcoal panel behind them, with a line of light round its top and sides
W2=2.09;y0,y1=.10,2.62;s=.02
strip=box((-W2,y1,.002),(W2,y1+s,.034));strip=box((-W2-s,y0,.002),(-W2,y1+s,.034),strip);strip=box((W2,y0,.002),(W2+s,y1+s,.034),strip)
item('controlWallPanel',[mat('panel',2,(43,46,48),'0.18 1 0'),mat('strip',3,(155,200,60),'0.3 1 0',f' emissiveColor="{f(lin((155,200,60)))} 1"')],{'panel':box((-W2,y0,.002),(W2,y1,.030)),'strip':strip},['panel','strip'],((-W2-s,y0,-.008),(W2+s,y1+s,.030)))
PLAIN='rug'
settings(PLAIN,'controlWallPanel',('Persian rug','Control Centre wall panel'),('Contractor office furniture<','A charcoal wall panel, 4.2 m wide, with a green line of light. The Control Centre screens hang on it: the large one in the middle and a side screen on either side.<'),('images/rug.dds','images/controlWallPanel.dds'),('<price>400<','<price>350<'),('i3d/rug.i3d','i3d/controlWallPanel.i3d'))
# the carpet, thin enough to walk on without a step
item('controlCarpet',[mat('carpet',2,(46,49,51),'0.02 1 0')],{'carpet':box((-2.09,.001,-2.125),(2.09,.010,2.125))},['carpet'],((-2.09,.001,-2.125),(2.09,.010,2.125)),solid=False)
settings(PLAIN,'controlCarpet',('Persian rug','Control Centre carpet'),('Contractor office furniture<','A dark carpet, 4.2 x 4.25 m, that marks the control centre in an open office.<'),('images/rug.dds','images/controlCarpet.dds'),('<price>400<','<price>250<'),('i3d/rug.i3d','i3d/controlCarpet.i3d'))
for key in ('controlWallPanel','controlCarpet'):     # where the test area is in the part list
    k=1 if key=='controlCarpet' else 2;k+=1;p=M+f'xml/{key}.xml';x=open(p,encoding='utf-8').read();assert x.count('0>2')==2;open(p,'w',encoding='utf-8',newline='').write(x.replace('0>2',f'0>{k}'))
# the control desk is the three-monitor desk with other pages
settings('computerDesk','controlDesk',('type="officeScreenDesk"','type="officeControlDesk"'),('Large computer desk, three monitors','Control desk, three monitors'),('Contractor office furniture. Live monitors with the supplies, the jobs and the workshop stores from The Contractor.','With The Contractors Control Centre its monitors show your field map, the next jobs and the harvest ahead, and you can open the full view at the desk. Without that mod they show the lists of The Contractor.'),('images/computerDesk.dds','images/controlDesk.dds'),('<price>1450<','<price>1600<'),('layout="supplies"','layout="controlMap"'),('layout="jobList"','layout="controlJobs"'),('layout="parts"','layout="controlAhead"'))
item_=lambda k:f'        <storeItem xmlFilename="xml/{k}.xml"/>\n'
DESK=' <type'
edit('modDesc.xml',('<version>0.1.27.0<','<version>0.1.28.0<'),(item_('controlScreen'),item_('controlScreen')+''.join(item_(k) for k in ('controlScreenHarvest','controlScreenCare','controlWallPanel','controlDesk','controlCarpet'))),
 ('        <type name="officeScreenDesk" ','        <type name="officeControlDesk" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeColour"/><specialization name="officeLogo"/><specialization name="officeBoard"/><specialization name="officeControl"/></type>\n        <type name="officeScreenDesk" '))
edit('scripts/PlaceableOfficeBoard.lua',
 ('--             own, see PlaceableOfficeControl.lua; without it the jobList\n','--             own, see PlaceableOfficeControl.lua; without it the jobList.\n--             controlMap, controlJobs, controlAhead, controlHarvest and\n--             controlCare show one part of it each\n'),
 ('clock, cards or control")','clock, cards, control, controlMap, controlJobs, controlAhead, controlHarvest or controlCare")'),
 ('    if layout == "control" then   -- its page has','    if PlaceableOfficeControl.PAGES[layout] ~= nil then   -- its page has'),
 ('board.colours, board.layout = nil, "jobList"','board.colours, board.layout = nil, PlaceableOfficeControl.PAGES[layout].instead'),
 ('    local centre = board.layout == "control" and PlaceableOfficeControl.getCentre() or nil\n','    local layout, control = board.layout, PlaceableOfficeControl.PAGES[board.layout]\n    local centre = control ~= nil and PlaceableOfficeControl.getCentre() or nil\n'),
 ('read(PlaceableOfficeControl.getItems, glance), 1','read(PlaceableOfficeControl.getItems, glance, layout), 1'),
 ('''    if items ~= nil then
        board.page = 0
    elseif board.layout == "control" then
        items, pages = PlaceableOfficeBoard.getJobListItems(farmId, board.page)
    elseif board.layout == "jobs" then''','''    if items == nil and control ~= nil then
        layout = control.instead
    end
    if items ~= nil then
        board.page = 0
    elseif layout == "controlNone" then
        items, pages = PlaceableOfficeControl.getNoItems(), 1
    elseif layout == "jobs" then'''),
 *((f'    elseif board.layout == "{k}" then\n        items',f'    elseif layout == "{k}" then\n        items') for k in ('notes','jobList','planner','clock','cards','finances','overheads')),
 ('getStockItems(board.layout, farmId','getStockItems(layout, farmId'),
 ('string.format("%s|%.2f|%.3f|%.3f|%s", item.text or "", item.bar or 0, item.x, item.y, item.colour)','string.format("%s|%.2f|%.3f|%.3f|%s|%.3f|%.3f", item.text or "", item.bar or 0, item.x, item.y, item.colour, item.size or 0, item.room or 0)'))
