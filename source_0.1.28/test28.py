"""Runs the wall screen with the real scripts of both mods outside the game, and draws what it shows.
python3 test28.py <unpacked Furniture> <Control Centre repo> <text model of the letters> <picture folder>"""
import sys,re,os,numpy as np,xml.dom.minidom as md
from PIL import Image,ImageDraw
FM,CC,LET,OUT=sys.argv[1:5];FM+='/'
sys.argv=['x','/tmp/out'];src=open(CC+'/tools/test.py').read().split("\nL = boot(); scan(L)\n")[0].replace("os.path.dirname(os.path.abspath(__file__))",repr(CC+'/tools'));exec(src)
farm=open('/tmp/s/farm.py').read().split("farm=r'''")[1].split("'''")[0]
checks=0
def ck(c,m):
    global checks;checks+=1
    if not c: sys.exit('FAILED '+m)
# file checks
mod=md.parse(FM+'modDesc.xml');sold=[s.getAttribute('xmlFilename') for s in mod.getElementsByTagName('storeItem')];types={t.getAttribute('name'):[s.getAttribute('name') for s in t.getElementsByTagName('specialization')] for t in mod.getElementsByTagName('type')};specs={s.getAttribute('name'):s.getAttribute('filename') for s in mod.getElementsByTagName('specialization') if s.getAttribute('filename')}
ck(len(sold)==len(set(sold)),'sold twice')
for s in sold: ck(os.path.exists(FM+s),s)
for t in types.values():
    for s in t: ck(s in ('placement',) or s in specs and os.path.exists(FM+specs[s]) or not s.startswith('office'),s)
conf={}
for k in ('controlScreen','controlScreenLarge','controlScreenHarvest','controlScreenCare','controlDesk','controlWallPanel','controlCarpet'):
    x=md.parse(FM+f'xml/{k}.xml');ck(f'xml/{k}.xml' in sold and x.documentElement.getAttribute('type') in types,k)
    for tag in ('image','filename'): ck(os.path.exists(FM+x.getElementsByTagName(tag)[0].firstChild.data),k+' '+tag)
    I=x.getElementsByTagName('filename')[0].firstChild.data;ck(os.path.getsize(FM+I+'.shapes')>1000,'shapes')
    for b in ([] if k in ('controlWallPanel','controlCarpet') else x.getElementsByTagName('screen') or x.getElementsByTagName('officeBoard')): conf[k if b.tagName=='officeBoard' else b.getAttribute('layout')]={a:b.getAttribute(a) for a in ('layout','translation','width','height')}
    s=md.parse(FM+I);root=[n for n in s.getElementsByTagName('Scene')[0].childNodes if n.nodeType==1][0]
    for m in x.getElementsByTagName('i3dMapping'):
        n=root
        for i in [int(v) for v in m.getAttribute('node')[2:].split('|') if v]: n=[c for c in n.childNodes if c.nodeType==1][i]
        ck(m.getAttribute('id') in ('itemRoot',n.getAttribute('name')),'mapping')
col=[e.getAttribute('name') for e in md.parse(FM+'i3d/officeControlColours.i3d').getElementsByTagName('Shape')]
mats={e.getAttribute('materialId'):[float(v) for v in e.getAttribute('diffuseColor').split()][:3] for e in md.parse(FM+'i3d/officeControlColours.i3d').getElementsByTagName('Material')}
cshape=[mats[e.getAttribute('materialIds')] for e in md.parse(FM+'i3d/officeControlColours.i3d').getElementsByTagName('Shape')]
T=md.parse(LET);tm={e.getAttribute('materialId'):[float(v) for v in e.getAttribute('diffuseColor').split()][:3] for e in T.getElementsByTagName('Material')}
geo={e.getAttribute('shapeId'):(np.array([[float(q) for q in v.getAttribute('p').split()[:2]] for v in e.getElementsByTagName('v')]),[[int(q) for q in t.getAttribute('vi').split()] for t in e.getElementsByTagName('t')]) for e in T.getElementsByTagName('IndexedTriangleSet')}
lshape=[(geo[e.getAttribute('shapeId')],tm[e.getAttribute('materialIds')]) for e in T.getElementsByTagName('Scene')[0].getElementsByTagName('Shape')]
conv=[e.getAttribute('name') for e in md.parse(FM+'i3d/officeScreenText.i3d').getElementsByTagName('Scene')[0].getElementsByTagName('Shape')]
ck(conv==[e.getAttribute('name') for e in T.getElementsByTagName('Scene')[0].getElementsByTagName('Shape')],'letters in the same order')
ENG=r'''
function Class() return {__index={}} end;Event={};InitEventClass=function() end
SpecializationUtil={registerFunction=function(t,n,f) t[n]=f end,registerEventListener=function(t,n,s) assert(s[n],n) end}
XMLValueType=setmetatable({},{__index=function(_,k) return k end});MathUtil={vector2Length=function(a,b) return math.sqrt(a*a+b*b) end}
Utils={getFilename=function(f) return f,true end};Logging={warning=function(...) WARN=string.format(...) end};PlaceablePropertyState={CONSTRUCTION_PREVIEW=9}
LIVE={};SHARED=0;local id=1000
local function new(t) id=id+1;t.id=id;LIVE[id]=t;return id end
N={};local function file(name) return new({file=name,kids={}}) end
g_i3DManager={loadSharedI3DFile=function(_,f,...) assert(select("#",...)==2);SHARED=SHARED+1;return file(f),SHARED end,releaseSharedI3DFile=function(_,r) assert(r);SHARED=SHARED-1 end}
function getChildAt(n,i) local t=assert(LIVE[n],"dead node")
 if t.isGroup then t.cache=t.cache or {};t.cache[i]=t.cache[i] or new({file=t.file,index=i,mat=t.file..":"..i});return t.cache[i] end
 assert(t.file and i==0);t.group=t.group or new({file=t.file,isGroup=true});return t.group end
function clone(n) local t=assert(LIVE[n]);assert(t.index,"clones a shape");return new({file=t.file,index=t.index,mat=t.mat,clone=true}) end
function createTransformGroup() return new({}) end;function link(p,n) LIVE[n].parent=p end;function delete(n) assert(LIVE[n],"deleted twice");LIVE[n]=nil end
function setTranslation(n,x,y,z) LIVE[n].t={x,y,z} end;function setRotation() end;function setScale(n,x,y,z) LIVE[n].s={x,y,z} end;function getMaterial(n) return LIVE[n].mat end;function setMaterial(n,m) LIVE[n].mat=m end;function setVisibility() end
local gwt=getWorldTranslation;function getWorldTranslation(n) if n=="cam" then return CAMX,1.7,0 elseif n=="pl" then return PX,0,PZ elseif n=="rootNode" or LIVE[n] then return 0,0,0 end;return gwt(n) end
CAMX=3;PX=9;PZ=0;g_cameraManager={getActiveCamera=function() return "cam" end};g_localPlayer={rootNode="pl",getIsInVehicle=function() return false end}
ups={};g_currentMission.addUpdateable=function(_,u) ups[u]=true end;g_currentMission.removeUpdateable=function(_,u) ups[u]=nil end
g_currentMission.activatableObjectsSystem={addActivatable=function(_,a) shown=a end,removeActivatable=function(_,a) if shown==a then shown=nil end end}
'''
def world(k,extra='',cc=True):
    L=boot(farm+extra);L.execute(ENG)
    if cc: L.execute('FS25_TheContractorsControlCentre={ContractorsControlCentre=C}')
    L.execute(open(FM+'scripts/OfficeSwitch.lua').read().replace('Class(OfficeSwitch)','{__index=OfficeSwitch}'));L.execute('PlaceableOfficeLogo={}')
    for f in ('PlaceableOfficeBoard','PlaceableOfficeControl'): L.execute(open(FM+f'scripts/{f}.lua',encoding='utf-8').read())
    c=conf[k];L.execute('V={["placeable.officeBoard#root"]="rootNode",["placeable.officeBoard#layout"]="%(layout)s",["placeable.officeBoard#translation"]="%(translation)s",["placeable.officeBoard#width"]=%(width)s,["placeable.officeBoard#height"]=%(height)s}'%c)
    L.execute(r'''LIVE.rootNode={};BASE=0;P={isClient=true,rootNode="rootNode",baseDirectory="",raiseActive=function() end,getOwnerFarmId=function() return 1 end,xmlFile={getValue=function(_,k,d) local v=V[k];if v==nil then return d end;return v end,iterate=function() end}}
     local reg={register=function() end};PlaceableOfficeBoard.registerXMLPaths(reg,"p");PlaceableOfficeBoard.registerFunctions(P);PlaceableOfficeBoard.registerEventListeners({});PlaceableOfficeControl.registerEventListeners({})
     PlaceableOfficeBoard.onLoad(P);PlaceableOfficeControl.onFinalizePlacement(P)
     function run(ms) local t=0;while t<ms do C:update(16);PlaceableOfficeBoard.onUpdate(P,16);for u in pairs(ups) do u.update() end;t=t+16 end end
     function screenNodes() local r={};for _,n in ipairs(P.officeBoards[1].nodes) do r[#r+1]=LIVE[n] end;return r end
     function close() PlaceableOfficeControl.onDelete(P);PlaceableOfficeBoard.onDelete(P);assert(next(ups)==nil and shown==nil and SHARED==0) end''')
    return L
enc=lambda v:int(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055)+.5)
def matcol(m): f,i=m.rsplit(':',1);return cshape[int(i)] if 'Colours' in f else lshape[int(i)][1]
def picture(L,k,name,px=1920):
    w,h=float(conf[k]['width']),float(conf[k]['height']);s=px*2/w;im=Image.new('RGB',(px*2,round(h*s)),(4,4,4));g=ImageDraw.Draw(im);ns=[dict(f=n.file,i=n.index,m=n.mat,t=list(n.t.values()),s=list(n.s.values())) for n in L.eval("screenNodes()").values()]
    for n in sorted(ns,key=lambda n:n['t'][2]):
        (x,y,z),(sx,sy,_)=n['t'],n['s'];pts,tri=(np.array([[0,0],[1,0],[1,1],[0,1]]),[[0,1,2],[0,2,3]]) if 'Colours' in n['f'] else lshape[n['i']][0]
        q=np.stack([(x+pts[:,0]*sx+w/2)*s,(h/2-y-pts[:,1]*sy)*s],1);ck(q.min()>=-1 and q[:,0].max()<=px*2+1 and q[:,1].max()<=h*s+1,'on the glass %s'%n);c=tuple(enc(v) for v in matcol(n['m']))
        if 'Colours' in n['f']: g.rectangle([q[0,0],q[2,1],q[2,0],q[0,1]],fill=c)
        else: [g.polygon([tuple(q[a]) for a in t],fill=c) for t in tri]
    im.resize((px,round(h*s/2)),Image.LANCZOS).save(f'{OUT}/{name}.png');return len(ns)
WALL=('controlScreen','controlScreenLarge');SMALL=[k for k in conf if k not in WALL];ck(len(SMALL)==5,'five small screens')
for k in WALL:
    L=world(k);L.execute('run(2600)');early=L.eval('#screenNodes()');L.execute('run(14000)');n=picture(L,k,'real_'+k);ck(n>300 and L.eval('WARN')is None,'drawn %s %s'%(n,L.eval('WARN')));print(k,'pieces',n)
    L.execute('S=P.officeBoards[1].nodes');L.execute('run(30000)');ck(L.eval('S==P.officeBoards[1].nodes'),'left alone while nothing changes')
    # the prompt
    ck(L.eval('shown')is None,'no prompt far away');L.execute('PX=1;run(50)');ck(L.eval('shown and shown.activateText')=='Open the Control Centre','prompt');ck(L.eval('shown:getIsActivatable()'),'can press')
    L.execute('shown:run()');ck(L.eval('C.open and C.tab==4'),'opens');L.execute('run(50)');ck(L.eval('shown')is None,'prompt gone while open');L.execute('run(3000)');draw(L,'real_overlay.png');L.execute('C:close();run(50)');ck(L.eval('shown')is not None,'prompt back')
    L.execute('PX=9;run(50)');ck(L.eval('shown')is None,'gone again')
    L.execute('for _,f in ipairs(fields) do f.paint=function(s) s.fruitTypeIndex=1;s.growthState=2 end end;run(80000)');picture(L,k,'quiet');ck(L.eval('WARN')is None,'quiet farm %s'%L.eval('WARN'))
    L.execute('CAMX=500;run(60000);reads=0;run(100000)');ck(L.eval('reads')==0,'nobody near, nothing read')
    L.execute('close()')
L=world('controlScreen','fields={}');L.execute('run(9000)');picture(L,'controlScreen','nofields');L.execute('close()')
L=world('controlScreen','for i=1,150 do addField(100+i,100+i,{{(i%15)*500,math.floor(i/15)*400},{(i%15)*500+400,math.floor(i/15)*400},{(i%15)*500+400,math.floor(i/15)*400+300},{(i%15)*500,math.floor(i/15)*400+300}},function(s) s.fruitTypeIndex=1;s.growthState=1+i%8 end) end');L.execute('run(60000)');print('160 fields, pieces',picture(L,'controlScreen','big'));L.execute('close()')
for m,cc,ex in (('no Control Centre',False,''),('multiplayer',True,'g_currentMission.missionDynamicInfo.isMultiplayer=true')):
    L=world('controlScreen',ex,cc);L.execute('PX=1;run(12000)');picture(L,'controlScreen','fallback');ck(L.eval('#screenNodes()')>10 and L.eval('shown')is None,m);L.execute('close()')
BIG='for i=1,150 do addField(100+i,100+i,{{(i%15)*500,math.floor(i/15)*400},{(i%15)*500+400,math.floor(i/15)*400},{(i%15)*500+400,math.floor(i/15)*400+300},{(i%15)*500,math.floor(i/15)*400+300}},function(s) s.fruitTypeIndex=1;s.growthState=1+i%8 end) end'
for k in SMALL:
    L=world(k);L.execute('run(700)');L.execute('run(16000)');n=picture(L,k,'s_'+k,1000);ck(n>60 and L.eval('WARN')is None,'%s drawn %s %s'%(k,n,L.eval('WARN')));L.execute('S=P.officeBoards[1].nodes;run(30000)');ck(L.eval('S==P.officeBoards[1].nodes'),'left alone');print(k,'pieces',n)
    L.execute('for _,f in ipairs(fields) do f.paint=function(s) s.fruitTypeIndex=1;s.growthState=2 end end;run(80000)');picture(L,k,'q_'+k,700);ck(L.eval('WARN')is None and L.eval('S~=P.officeBoards[1].nodes'),'changes with the farm');L.execute('close()')
    for nm,cc,ex in (('nofields',True,'fields={}'),('nocentre',False,''),('nogrowth',True,'g_currentMission.missionInfo.growthMode=GrowthMode and GrowthMode.DAILY or 2'),('nocalendar',True,'g_currentMission.environment=nil'),('mp',True,'g_currentMission.missionDynamicInfo.isMultiplayer=true')):
        L=world(k,ex,cc);L.execute('run(16000)');n=picture(L,k,nm+'_'+k,700);ck(n>5 and L.eval('WARN')is None,'%s %s %s'%(k,nm,L.eval('WARN')));L.execute('close()')
    L=world(k,'local g=CCCGlance.build;CCCGlance.build=function(s) local o=g(s);o.list=nil;o.ahead=nil;o.care=nil;return o end');L.execute('run(16000)');ck(L.eval('#screenNodes()')>5 and L.eval('WARN')is None,'older Control Centre');L.execute('close()')
L=world('controlMap',BIG);L.execute('run(60000)');print('map, 160 fields, pieces',picture(L,'controlMap','bigmap',1000));L.execute('close()')
print('all good:',checks)
