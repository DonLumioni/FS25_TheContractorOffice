unpack=unpack or table.unpack
Event={new=function(mt) return setmetatable({},mt) end} function InitEventClass() end
SpecializationUtil.registerFunction=function(t,n,f) assert(f) t[n]=f end
streamWriteBool=function(s,v) assert(type(v)=="boolean") table.insert(stream,v) end streamWriteUInt8=streamWriteUInt16 streamReadBool=streamReadUInt16 streamReadUInt8=streamReadUInt16
NetworkUtil={readNodeObject=function() return table.remove(stream,1) end,writeNodeObject=function(_,o) table.insert(stream,o) end}
Utils.appendedFunction=function(a,b) return function(...) if a then a(...) end b(...) end end
listeners={} function addModEventListener(l) table.insert(listeners,l) end
OfficeRename={getSavedKey=function(_,k) return k end}
GS_PRIO_VERY_HIGH=1 InputAction={OFFICE_SEAT_CHOOSE="J"} PlayerInputComponent={INPUT_CONTEXT_NAME="P",registerGlobalPlayerActionEvents=function() end}
key={} g_inputBinding={registrationContext={name="P"},registerActionEvent=function(_,a,t,cb) key.cb=function() cb(t) end return true,7 end,setActionEventTextPriority=function() end,setActionEventText=function(_,i,t) key.text=t end,setActionEventTextVisibility=function(_,i,v) key.visible=v end}
-- a settings page in the shape The Contractor's own code uses
local function el(name,kids) local e={name=name,elements=kids or {}} for _,k in ipairs(e.elements) do k.parent=e end
 function e:clone(p) local c={} for k,v in pairs(self) do c[k]=v end c.elements={} for i,k in ipairs(self.elements) do c.elements[i]=k.clone(k,{elements={}}) c.elements[i].parent=c end c.parent=p table.insert(p.elements,c) return c end
 function e:setText(t) self.text=t end function e:setTexts(t) self.texts=t end function e:setState(s) self.state=s end function e:setDisabled(d) self.disabled=d end function e:setCallback(n,f) self.cb=f end
 function e:removeElement(x) for i,k in ipairs(self.elements) do if k==x then table.remove(self.elements,i) end end end function e:delete() self.deleted=true end function e:invalidateLayout() end return e end
page={name="settings"} page.multiVolumeVoiceBox=el("v",{el("opt",{el("tip")}),el("title")}) page.gameSettingsLayout=el("layout",{el("sectionHeader"),el("x")})
InGameMenu={} InGameMenuSettingsFrame={onFrameOpen=function() end} g_gui={screenControllers={[InGameMenu]={pageSettings=page}},getIsGuiVisible=function() return false end}
ids=0 FocusManager={currentFocusData={idToElementMapping={}},serveAutoFocusId=function() ids=ids+1 return ids end,setGui=function() end,loadElementFromCustomValues=function(s,c) s.currentFocusData.idToElementMapping[c.focusId]=c return true end}
sent={} isServer=true isAdmin=true
g_server={broadcastEvent=function(_,e) table.insert(sent,e) end}
g_client={getServerConnection=function() return {sendEvent=function(_,e) table.insert(sent,e) end} end}
function conn(toServer,isLocal,admin) return {admin=admin,getIsServer=function() return toServer end,getIsLocal=function() return isLocal end,sendEvent=function(_,e) back=e end} end
