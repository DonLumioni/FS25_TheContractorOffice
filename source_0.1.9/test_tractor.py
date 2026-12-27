"""Starts the tractor award with the game's own SoundManager code."""
from lupa import LuaRuntime
A = "/home/user/mygamesteamofficial/fs25-lua-api/"
L = LuaRuntime(unpack_returned_tuples=True); G = L.globals()
FILES = {"data/vehicles/johnDeere/series8R/series8R.xml": {"vehicle.base.sounds#filename": "$data/sounds/jd.xml", "vehicle.motorized.sounds": 1},
         "$data/sounds/jd.xml": {"sounds.motorized.sounds.motorStart(0)": 1, "sounds.motorized.sounds.motorStart": 1, "sounds.motorized.sounds.motorStart#file": "$data/start.wav", "sounds.motorized.sounds.motorStart#linkNode": "motorNode", "sounds.motorized.sounds.motorStop": 1, "sounds.motorized.sounds.motorStop#file": "$data/stop.wav",
                                 **{k: v for i, f in ((0, "idle.gls"), (1, "run.wav")) for k, v in {f"sounds.motorized.sounds.motor({i})": 1, f"sounds.motorized.sounds.motor({i})#file": "$data/" + f}.items()},
                                 "sounds.motorized.sounds.motor(1).volume.modifier(0)": 1, "sounds.motorized.sounds.motor(1).volume.modifier(0)#type": "MOTOR_RPM_REAL", "sounds.motorized.sounds.motor(1).volume.modifier(0)#value": 850, "sounds.motorized.sounds.motor(1).volume.modifier(0)#modifiedValue": 0.0,
                                 "sounds.motorized.sounds.motor(1).volume.modifier(1)": 1, "sounds.motorized.sounds.motor(1).volume.modifier(1)#type": "MOTOR_RPM_REAL", "sounds.motorized.sounds.motor(1).volume.modifier(1)#value": 2100, "sounds.motorized.sounds.motor(1).volume.modifier(1)#modifiedValue": 1.0}}
G.xget = lambda f, k: FILES[f].get(k); G.xhas = lambda f: f in FILES
L.execute('''AnimCurve={} AnimCurve.new=function() local k={} return {addKeyframe=function(_,f) table.insert(k,f) end,get=function(_,t) if t<=k[1].time then return k[1][1] end for i=2,#k do if t<k[i].time then return k[i-1][1]+(k[i][1]-k[i-1][1])*(t-k[i-1].time)/(k[i].time-k[i-1].time) end end return k[#k][1] end} end SoundManager={} log={} noop=function() end
setmetatable(_G,{__index=function(t,k) if type(k)=="string" and (k:match("^set") or k:match("^add") or k:match("^remove") or k:match("^print")) then return noop end end})
function Class(t,p) if p then setmetatable(t,{__index=p}) end return {__index=t} end unpack=unpack or table.unpack
AbstractManager={new=function(mt) local s=setmetatable({},mt) if s.initDataStructures then s:initDataStructures() end return s end} function AbstractManager:initDataStructures() end
XMLValueType={NODE_INDEX=1} Utils={getNoNil=function(a,b) if a==nil then return b end return a end,getFilename=function(f) return f end} string.isNilOrWhitespace=function(s) return s==nil or s=="" end string.getVector=noop table.clone=function(t) local r={} for k,v in pairs(t) do r[k]=v end return r end
table.addElement=function(t,e) table.insert(t,e) end table.removeElement=function(t,e) for i,v in ipairs(t) do if v==e then table.remove(t,i) return end end end table.clear=function(t) for k in pairs(t) do t[k]=nil end end math.clamp=function(a,b,c) return math.max(b,math.min(c,a)) end
AudioGroup={VEHICLE=1,getIsValidAudioGroup=function() return true end} g_xmlManager={getFileByHandle=noop} Logging={warning=function(f,...) table.insert(log,string.format(f,...)) end,xmlWarning=noop,error=print}
getXMLString=function(h,k) return xget(h,k) end getXMLFloat=getXMLString getXMLInt=noop getXMLBool=noop hasXMLProperty=function(h,k) return xget(h,k)~=nil end
local X={} X.__index=X function X:getValue(k,d) local v=xget(self.handle,k) if v==nil then return d end return v end function X:delete() open=open-1 end open=0 XMLFile={loadIfExists=function(_,f) if not xhas(f) then return nil end open=open+1 return setmetatable({handle=f},X) end}
Vehicle={xmlSchema={},xmlSchemaSounds={replaceRootName=function(_,k) return (k:gsub("^vehicle","sounds")) end}} I3DUtil={indexToObject=function(c,i,m) if i==nil then return nil end return m[i].nodeId end}
n=100 kids={} par={} dead={} createTransformGroup=function() n=n+1 return n end link=function(p,c) par[c]=p end getParent=function(c) return par[c] end delete=function(c) dead[c]=true end entityExists=function(c) return not dead[c] end
name={} playing={} vol={} createAudioSource=function(_,f) n=n+1 name[n]=f return n end getAudioSourceSample=function(s) return s end getSampleDuration=function() return 1800 end getAudioSourceRange=function() return 1 end getAudioSourceInnerRange=function() return 1 end getSampleLoopSynthesisStopDuration=function() return 0 end
playSample=function(s) playing[s]=true end stopSample=function(s) playing[s]=nil end isSamplePlaying=function(s) return playing[s]==true end setSampleVolume=function(s,v) vol[s]=v end
FarmManager={} InfoDialog={show=function(t) said=t end} g_localPlayer={rootNode=7,getIsInVehicle=function() return false end} g_storeManager={getItems=function() return items end}
acts={} ups={} g_currentMission={activatableObjectsSystem={addActivatable=function(_,a) acts[a]=true end,removeActivatable=function(_,a) acts[a]=nil end},addUpdateable=function(_,u) ups[u]=true end,removeUpdateable=function(_,u) ups[u]=nil end} addTrigger=noop''')
import re
fix = lambda t: re.sub(r"^\s*--#.*$", "", t, flags=re.M)
for f in ("sounds/SoundManager.lua",): L.execute(fix(open(A + f).read()))
L.execute('''Reverb={} SoundManager.SAMPLE_MODIFIER_ATTRIBUTES={'volume','pitch','lowpassGain','loopSynthesisRpm','loopSynthesisLoad'} SoundManager.SAMPLE_RANDOMIZATIONS={'randomizationsIn','randomizationsOut'} SoundManager.MAX_SAMPLES_PER_FRAME=5 SoundManager.loadSoundTemplates=noop SoundModifierType=SoundModifierType or {} g_soundManager=g_soundManager or SoundManager.new() g_soundManager.isIndoor=false for _,k in ipairs({"MOTOR_RPM","MOTOR_RPM_REAL","MOTOR_LOAD"}) do g_soundManager:registerModifierType(k,function(o) error("asked the missing engine") end) end''')
L.execute(open("office/scripts/PlaceableOfficeTractorSound.lua").read())
L.execute('''items={{xmlFilename="data/vehicles/johnDeere/T560/T560.xml"},{xmlFilename="data/vehicles/johnDeere/series8R/series8R.xml",baseDir=""}}
P=setmetatable({isClient=true,rootNode=1,xmlFile={getValue=function() return 33 end}},{__index=PlaceableOfficeTractorSound}) P:onLoad() A=P.officeTractorSound P:officeTractorSoundTriggerCallback(33,7,true,false) assert(acts[A] and A:getIsActivatable())
function now() local r={} for s in pairs(playing) do table.insert(r,name[s]) end table.sort(r) return table.concat(r," ") end
A:run() assert(open==0,table.concat(log," | ")..tostring(said)) assert(now()=="$data/start.wav",now()) seen={} low,high=9,0
for i=1,900 do for u in pairs(ups) do u:update(16) end g_soundManager:update(16) local s=now() if s~=last then table.insert(seen,string.format("%.1f s: %s",i*.016,s)) last=s end for k,f in pairs(name) do if f=="$data/run.wav" and playing[k] then low=math.min(low,vol[k]) high=math.max(high,vol[k]) end end end
assert(next(ups)==nil and A.activateText=="Start the tractor") A:run() A:run() assert(next(ups)==nil) A:run() P:onDelete() assert(next(ups)==nil and next(acts)==nil)
B=setmetatable({isClient=true,rootNode=1,xmlFile={getValue=function() return 33 end}},{__index=PlaceableOfficeTractorSound}) items={} B:onLoad() B.officeTractorSound:run() assert(said and next(ups)==nil)''')
print(*G.seen.values(), sep="\n"); print("revving loudness from %.2f to %.2f" % (G.low, G.high), list(G.log.values())); assert G.low < .1 < .5 < G.high; print("ok")
