"""Walks up to the machine key board with the game's own VehicleSellingPoint code."""
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True); G = L.globals()
L.execute('''function Class(t) return {__index=t} end FarmManager={SPECTATOR_FARM_ID=0} shown=nil list=nil acts={} warned={} Logging={warning=function(f,...) table.insert(warned,string.format(f,...)) end}
g_i18n={getText=function(_,k) return k end} InfoDialog={show=function(t) shown=t end} g_guidedTourManager={getIsTourRunning=function() return tour end}
g_localPlayer={rootNode=7,getIsInVehicle=function() return false end} g_gui={showGui=function(_,n) shown=n end}
g_workshopScreen={setSellingPoint=function(_,p,dealer,own,mobile) args={p,dealer,own,mobile} end,setVehicles=function(_,v) list=v end}
local function v(n,farm,show) return {rootNode=n,getOwnerFarmId=function() return farm end,getShowInVehiclesOverview=function() return show end} end
g_currentMission={getFarmId=function() return 2 end,vehicleSystem={vehicles={v(9,2,true),v(4,2,true),v(5,1,true),v(6,2,false)}},placeableSystem={placeables={{},{spec_workshop={sellingPoint="P"}}}},activatableObjectsSystem={addActivatable=function(_,a) acts[a]=true end,removeActivatable=function(_,a) acts[a]=nil end}}
addTrigger=function(n,f,o) trig={n,f,o} end removeTrigger=function() trig=nil end VehicleSellingPoint={}''')
src = open("/home/user/mygamesteamofficial/fs25-lua-api/objects/VehicleSellingPoint.lua").read(); cut = lambda name: src[src.index("function VehicleSellingPoint" + name):].split("\nend\n")[0] + "\nend\n"
L.execute("local VehicleSellingPoint_mt = Class(VehicleSellingPoint)\n" + cut(".new(") + cut(":openMenu("))
L.execute(open("office/scripts/PlaceableOfficeWorkshop.lua").read())
L.execute('''P=setmetatable({isClient=true,xmlFile={getValue=function() return 33 end},getOwnerFarmId=function() return owner end},{__index=PlaceableOfficeWorkshop}) owner=2 P:onLoad() A=P.officeWorkshopActivatable
P:officeWorkshopTriggerCallback(33,8,true,false) assert(next(acts)==nil) P:officeWorkshopTriggerCallback(33,7,true,false) assert(acts[A] and A:getIsActivatable()) A:run()
assert(shown=="WorkshopScreen" and #list==2 and list[1].rootNode==4 and args[2]==false and args[3]==true)
owner=1 assert(not A:getIsActivatable()) owner=2
FS25_AdvancedDamageSystem={ADS_OwnWorkshop={canManageSite=function(b,p,f) return p=="P" and f==2 end},ADS_WorkshopDialog={showManagement=function(b,p,f) shown="ADS" end}} A:run() assert(shown=="ADS")
FS25_AdvancedDamageSystem.ADS_OwnWorkshop.canManageSite=function() return false end A:run() assert(shown=="WorkshopScreen")
FS25_AdvancedDamageSystem.ADS_OwnWorkshop.canManageSite=function() error("x") end shown=nil A:run() assert(shown=="WorkshopScreen" and #warned==1) tour=true A:run() assert(shown=="guidedTour_feature_deactivated")
P:officeWorkshopTriggerCallback(33,7,false,true) assert(next(acts)==nil) P:onDelete() assert(trig==nil)''')
print("ok")
