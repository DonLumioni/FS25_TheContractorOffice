# Runs the mods' real colour scripts and shop tab against stand-ins for the game's own code.
import lupa.lua51 as L, glob, os, xml.etree.ElementTree as E, re, sys
def run(root, script, cls, tag, unlimited):
    lua=L.LuaRuntime(); g=lua.globals(); used=[]; problems=[]; n=0
    lua.execute('''
      function Class(c,p) c.__index=c; setmetatable(c,{__index=p}); c.superClass=function() return p end; return {__index=c} end
      PlaceableConfigurationItem={postLoad=function() end}
      PlaceableConfigurationItemColor={}; setmetatable(PlaceableConfigurationItemColor,{__index=PlaceableConfigurationItem})
      -- the game's own rule, from the public Lua docs
      PlaceableConfigurationItemColor.postLoad=function(x,k,b,c,m,items) if UNL and #items>0 then for i=1,40 do table.insert(items,{index=#items+1,saveId="BRAND"..i}) end; table.insert(items,{saveId="CUSTOM_COLOR",isSelectable=false}) end
        for _,i in ipairs(items) do if i.isDefault then return end end; if items[1] then items[1].isDefault=true end end
      types={}; g_placeableConfigurationManager={addConfigurationType=function(s,n,t,u,c) types[n]=c end}
      Utils={getFilename=function(f,d) return d..f end}
      string.split=function(s,sep) local r={} for w in s:gmatch("%S+") do r[#r+1]=w end return r end
      function getMaterial() return 1 end function setMaterial() end
    ''')
    g.UNL=unlimited
    g.setMaterialDiffuseMapFromFile=lambda m,f,*a:(used.append(f),1)[1]
    g.setMaterialNormalMapFromFile=lambda m,f,*a:(used.append(f),1)[1]
    lua.execute(open(root+'/scripts/'+script).read()); g[cls].initSpecialization()
    for x in sorted(glob.glob(root+'/xml/*.xml')):
        r=E.parse(x).getroot()
        if r.find(tag) is None: continue
        def el(key):
            node=r
            for part in key.split('#')[0].split('.')[1:]:
                m=re.match(r'(\w+)(?:\((\d+)\))?$',part); c=node.findall(m[1]); i=int(m[2] or 0)
                if i>=len(c): return None
                node=c[i]
            return node
        def val(s,key,d=None,*a):
            e=el(key); v=None if e is None else e.get(key.split('#')[1])
            return d if v is None else (v=='true' if v in('true','false') else v)
        def it(s,key,fn):
            for i in range(len(r.findall(key.split('.',1)[1].replace('.','/')))): fn(i,f'{key}({i})')
        xf=lua.table(hasProperty=lambda s,k: el(k) is not None,getValue=val,iterate=it)
        for kind in {f.get('kind') for f in r.find(tag)}:
            ch=r.findall(f'{kind}Configurations/{kind}Configuration')
            items=lua.table(*[lua.table(index=i+1,saveId=c.get('saveId'),isDefault=c.get('isDefault')=='true' or None) for i,c in enumerate(ch)])
            g.types[kind].postLoad(None,None,None,None,None,items); n+=1
            if len(items)!=len(ch): problems.append((x,kind,'choices',len(items),len(ch)))
            if sum(1 for i in items.values() if i.isDefault)!=1: problems.append((x,kind,'default'))
            default=next((i+1 for i,c in enumerate(ch) if c.get('isDefault')=='true'),1)
            seen={}
            for c in [None,0]+list(range(1,len(ch)+1))+[13,34,99]:
                used.clear(); place=lua.table(isClient=True,xmlFile=xf,baseDirectory=root+'/',configurations=lua.table_from({kind:c}) if c is not None else lua.table())
                g[cls].onLoad(place); n+=1; seen[c]=list(used)
                for f in used:
                    if not os.path.exists(f): problems.append((os.path.basename(x),kind,c,os.path.basename(f)))
            for c in (None,0,13,34,99):
                if seen[c]!=seen[default]: problems.append((os.path.basename(x),kind,c,'not the default'))
            if len({tuple(seen[c]) for c in range(1,len(ch)+1)})!=len(ch): problems.append((os.path.basename(x),kind,'choices look the same'))
    return n,problems
def tab(root,adsdir):
    lua=L.LuaRuntime(); g=lua.globals(); got=[]
    g.fileExists=lambda f: os.path.exists(f)
    lua.execute('''function noop() return X end X=setmetatable({},{__index=function() return noop end,__call=noop})
      g_currentModDirectory=ROOT''' if False else 'function noop() end')
    g.g_currentModDirectory=root+'/'; g.g_currentModName='FS25_TheContractorsFurniture'
    g.ADSDIR=adsdir; g.got=lambda i:got.append(i)
    lua.execute('''Class=function(c,p) c.__index=c return {__index=c} end TabbedMenuFrameElement={new=function() return setmetatable({}, {__index=function() return noop end}) end}
      addModEventListener=noop; GuiUtils={getUVs=noop}; g_gui={loadGui=function(s,f) assert(fileExists(f),f) end}
      if ADSDIR then FS25_AdvancedDamageSystem={ADS_InGameMenuFrame={MOD_DIR=ADSDIR}} end
      shop=setmetatable({controlIDs={},pagingElement=setmetatable({}, {__index=function() return noop end}),addPageTab=function(s,p,i) got(i) end},{__index=function() return noop end})''')
    lua.execute(open(root+'/scripts/OfficeWorkshopTab.lua').read()+'\nOfficeWorkshopTab.new=function() return setmetatable({}, {__index=function() return noop end}) end\nOfficeWorkshopTab.install(shop)')
    return got[0]
y,f,old,new=sys.argv[1:5]
for u in (False,True):
    print('unlimited colours' if u else 'normal', 'Yard',*run(y,'PlaceableYardColour.lua','PlaceableYardColour','yardColour',u),'Furniture',*run(f,'PlaceableOfficeColour.lua','PlaceableOfficeColour','officeColour',u))
for n,d in (('no Damage System',None),('older',old+'/'),('newest',new+'/')):
    i=tab(f,d); print(n,i,os.path.exists(i))
