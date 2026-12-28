"""Runs the workshop tab against a stand-in shop menu, with and without Advanced Damage System."""
from lupa import LuaRuntime
def game(ads, sites=1, own_page=True, farm=1):
    L = LuaRuntime(unpack_returned_tuples=True); g = L.globals(); g.SITES, g.FARM = sites, farm
    L.execute('''log={} opened={} warnings={} Logging={warning=function(f,...) table.insert(warnings,string.format(f,...)) end}
Class=function(c,p) c.superClass=function() return p end c.class=function() return c end setmetatable(c,{__index=p}) return {__index=c} end
TabbedMenuFrameElement={new=function(t,mt) return setmetatable({},mt) end,onFrameOpen=function() end,onFrameClose=function() end,update=function() end,initialize=function(s) s.ready=true end,setMenuButtonInfo=function(s,b) s.buttons=b end,setMenuButtonInfoDirty=function() end}
g_currentModDirectory="mod/" InputAction=setmetatable({},{__index=function(_,k) return k end}) FarmManager={SPECTATOR_FARM_ID=0} GuiUtils={getUVs=function(u) return u end} g_i18n={getText=function(_,k) return k end}
g_gui={loadGui=function(_,f,n,page) layout=f page.siteLabel={setText=function(_,t) label=t end} end}
listeners={} addModEventListener=function(l) table.insert(listeners,l) end
VehicleSellingPoint={new=function() return {openMenu=function(s) table.insert(opened,"game:"..#s.determineCurrentVehicles()) end} end}
SpecializationUtil={registerFunction=function() end,registerEventListener=function() end}
local function m(f,r,show) return {rootNode=r,getOwnerFarmId=function() return f end,getShowInVehiclesOverview=function() return show end} end
local P={{getName=function() return "Desk" end}} for i=1,SITES do table.insert(P,{spec_workshop={sellingPoint={i}},getName=function() return "Shed "..(SITES+1-i) end}) end
g_currentMission={getFarmId=function() return FARM end,vehicleSystem={vehicles={m(1,3,true),m(1,1,true),m(2,2,true),m(1,4,false)}},placeableSystem={placeables=P}}
function shopMenu() return {controlIDs={},pagingElement={addElement=function() end,updateAbsolutePosition=function() end,updatePageMapping=function() end},exposeControlsAsFields=function() end,registerPage=function(s,p) s.pages=(s.pages or 0)+1 end,addPageTab=function(_,p,i) icon=i end,rebuildTabList=function() end,onPagePrevious=function() end,onPageNext=function() end} end
g_shopMenu=nil''')
    if ads: L.execute('''FS25_AdvancedDamageSystem={ADS_InGameMenuFrame={MOD_DIR="ads/"},ADS_OwnWorkshop={canManageSite=function(b,p,f) return f==1 and b.sold~=true end},ADS_WorkshopDialog={showManagement=function(b) table.insert(opened,"ads:"..b:getName()) end}}''')
    for f in ("PlaceableOfficeWorkshop", "OfficeWorkshopTab"): L.execute(open(f"office/scripts/{f}.lua").read())
    tick = lambda dt=16: L.eval("function(dt) for _,l in ipairs(listeners) do l:update(dt) end end")(dt)
    tick(); L.execute("g_shopMenu=shopMenu()"); g.page = own_page
    if ads and own_page: L.execute("g_shopMenu.pageADSFleet={}")
    return L, g, tick
opened = lambda L: list(L.globals().opened.values()); press = lambda L, k: L.eval(f"function() for _,b in ipairs(P_.buttons) do if b.inputAction=='{k}' then b.callback() return true end end return false end")()
def open_tab(L): L.execute("P_=g_shopMenu.pageADSWorkshopShortcut assert(P_.ready) P_:onFrameOpen() g_gui.currentGui={target=g_shopMenu} P_:update(16) P_:update(16)")
L, g, t = game(False); t(); open_tab(L); assert g.layout == "mod/gui/workshopTab.xml" and g.icon == "mod/gui/workshopTab.dds" and opened(L) == []; assert press(L, "MENU_ACCEPT") and opened(L) == ["game:2"], opened(L); t(); assert g.g_shopMenu.pages == 1
L, g, t = game(True); t(); open_tab(L); assert opened(L) == ["ads:Shed 1"] and g.icon.startswith("ads/") and g.layout.endswith("DamageSystem.xml")
L, g, t = game(True, 2); t(); open_tab(L); assert opened(L) == [] and g.label == "Shed 1  (1/2)"; press(L, "MENU_ACTIVATE"); press(L, "MENU_ACCEPT"); assert opened(L) == ["ads:Shed 2"]; press(L, "MENU_ACTIVATE"); assert g.label.startswith("Shed 1")
L.execute("for _,b in ipairs(g_currentMission.placeableSystem.placeables) do b.sold=true end"); press(L, "MENU_ACCEPT"); assert len(opened(L)) == 1 and g.label == "All the farm's machines"
L, g, t = game(True, 0); t(); open_tab(L); assert opened(L) == [] and press(L, "MENU_ACCEPT") and opened(L) == ["game:2"]
L, g, t = game(True, own_page=False); t(); assert g.g_shopMenu.pages is None; t(11000); t(); assert g.g_shopMenu.pages == 1       # its page never comes
L, g, t = game(True); L.execute("g_shopMenu.pageADSWorkshopShortcut={}"); t(); assert g.g_shopMenu.pages is None                    # the separate mod is installed too
L, g, t = game(False, farm=0); t(); open_tab(L); assert not press(L, "MENU_ACCEPT")
L, g, t = game(False); t(); L.execute("listeners[1]:deleteMap() g_shopMenu=shopMenu()"); t(); assert g.g_shopMenu.pages == 1; assert len(list(g.warnings)) == 0
print("workshop tab ok")
