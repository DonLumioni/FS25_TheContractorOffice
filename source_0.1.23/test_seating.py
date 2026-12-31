"""The staff seating option of Furniture 0.1.23.0 with The Contractor's own scripts: test_seating.py <mod> <The Contractor> <test_seats.py>"""
import sys, re
MOD, TC, BASE = sys.argv[1:4]
src = open(BASE).read().split("KEYS = (")[0]
src = src.replace('''    L.execute(open(f"{MOD}/scripts/PlaceableOfficeSeat.lua").read())''', '''    L.execute(open(GAME).read())
    for f in ("OfficeSwitch", "PlaceableOfficeSeat", "OfficeSeats"): L.execute(open(f"{MOD}/scripts/{f}.lua").read())''')
import os; GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game.lua")
exec(src)
MORE = '''PlaceableOfficeSeat.registerFunctions(T)
function mission() placeables={} g_currentMission={getFarmId=function() return 1 end,getIsServer=function() return isServer end,isMasterUser=isAdmin,userManager={getIsConnectionMasterUser=function(_,c) return c.admin end},placeableSystem={placeables=placeables},environment={currentMonotonicDay=3},TheContractor={Staff={workersByFarm={[1]=staff}}}} end mission()
function add(p) p.setOfficeSwitch=T.setOfficeSwitch finish(p) end
function wanted() local n=0 local at={} for _,w in pairs(TCIdleStaff.getWanted()) do n=n+1 at[math.floor(w.spot.x/10+.5)*10]=true end return n,at end
function tick(ms) for _,l in ipairs(listeners) do if l.update then l:update(ms or 250) end end end
function stand(x,y,z) g_localPlayer={rootNode={x=x,y=y,z=z,r=0},getIsInVehicle=function() return false end} end
saved={} X={setInt=function(_,k,v) saved[k]=v end,getInt=function(_,k) return saved[k] end}
function option() return OfficeSeats.option end
function click(s) page.gameSettingsLayout.elements[#page.gameSettingsLayout.elements].elements[1].target[option().cb](nil,s) end'''
def new(contractor=True):
    L = game(contractor); L.execute(MORE); return L, L.globals(), L.eval
L, g, E = new()
xs = {k: xmlfile(L, k)[0] for k in ("officeChair", "sofaTwo", "sofaThree")}
for i, k in enumerate(xs):
    p = g.place(xs[k], 100 + 10 * i, 200, 0, 1); g.add(p); g[k] = p
other = g.place(xs["officeChair"], 160, 200, 0, 2); g.add(other)
g.hire(20); own = L.eval("(function() local n=0 for _,w in pairs(TCIdleStaff.getWanted()) do n=n+1 end return n end)()"); assert own == 6, own
# The Contractor's own seat stays, whatever the option says
L.execute('own={rootNode={x=500,y=5,z=200,r=0},getOwnerFarmId=function() return 1 end,getFarmlandId=function() return 1 end} own[PlaceableTCStandingSpot.KEY]={standNode=own.rootNode,isBlockerActive=false} table.insert(placeables,own)')
n = lambda: g.wanted()[0]; assert n() == 7
# the option on the page
g.tick(); els = L.eval("#page.gameSettingsLayout.elements"); assert els == 4, els
o = g.option(); assert o.state == 1 and list(o.texts.values()) == ["All seats", "Only the ones I choose", "None"] and not o.disabled and g.page.multiVolumeVoiceBox.elements[1].text is None and g.page.multiVolumeVoiceBox.elements[1].texts is None
g.FocusManager.setGui(g.FocusManager, "ingameMenuSettings"); assert E("(function() local n=0 for _ in pairs(FocusManager.currentFocusData.idToElementMapping) do n=n+1 end return n end)()") == 2
E("PlayerInputComponent.registerGlobalPlayerActionEvents")(L.table_from({"player": L.table_from({"isOwner": True})}))
g.stand(110, 5, 200); g.tick(); assert g.key.visible is False                               # no prompt with All
g.click(3); assert n() == 1 and o.state == 3 and g.sent[1].mode == 3; g.tick(); assert g.key.visible is False
assert g.TCStandingSpotActivatable.getOwnSpotNear(110, 200) is None                         # nor The Contractor's "who sits here"
g.click(2); assert n() == 1; g.tick(); assert g.key.visible and g.key.text == "Let staff sit here"
g.key.cb(); assert n() == 3 and g.key.text == "Stop staff sitting here" and g.TCStandingSpotActivatable.getOwnSpotNear(110, 200) is not None and g.sofaTwo.officeSeats.isChosen
g.stand(110, 8, 200); g.tick(); assert g.key.visible is False                               # one floor up
g.stand(160, 5, 200); g.tick(); assert g.key.visible is False                               # another farm's
g.stand(130, 5, 200); g.tick(); assert g.key.visible is False
# who may sit there survives off and on
g.PlaceableTCStandingSpot.setFilter(g.sofaTwo, g.PlaceableTCStandingSpot.newFilter(L.table_from([2, 5])))
g.click(3); assert n() == 1 and list(g.PlaceableOfficeSeat.getStaffIds(g.sofaTwo).values()) == [2, 5]
g.click(2); at = {k: v.spot.x for k, v in g.TCIdleStaff.getWanted().items()}; assert set(k for k, x in at.items() if x < 400) == {2, 5}, at
# a figure sitting on a seat that goes off
v = next(v for k, v in g.TCIdleStaff.getWanted().items() if v.spot.x < 400); g.TCIdleStaff.putOnSpot(2, v.worker, v.spot); g.click(3); g.TCIdleStaff.takeOffSpot(2); g.click(2)
# save and load
for k in xs: g.PlaceableOfficeSeat.saveToXMLFile(g[k], g.X, k)
assert dict(g.saved.items()) == {"sofaTwo.staff(0)#id": 2, "sofaTwo.staff(1)#id": 5, "sofaTwo.seating#chosen": 1, **{k + ".seating#mode": 2 for k in xs}}, dict(g.saved.items())
g.OfficeSeats.listener.deleteMap(g.OfficeSeats.listener); g.mission(); assert g.OfficeSeats.getMode() == 1
for i, k in enumerate(xs): p = g.place(xs[k], 100 + 10 * i, 200, 0, 1); g.PlaceableOfficeSeat.loadFromXMLFile(p, g.X, k); g.add(p); g[k] = p
assert g.OfficeSeats.getMode() == 2 and n() == 2; g.tick(); assert L.eval("#page.gameSettingsLayout.elements") == 4 and g.option().state == 2   # not added twice
# an old save without it: all seats, as before
g.mission(); L.execute("saved={}"); p = g.place(xs["sofaThree"], 0, 0, 0, 1); g.PlaceableOfficeSeat.loadFromXMLFile(p, g.X, "old"); g.add(p); assert n() == 3 and g.OfficeSeats.getMode() == 1
# in the default the save looks as it did
L.execute("saved={}"); g.PlaceableOfficeSeat.saveToXMLFile(p, g.X, "a"); assert len(g.saved) == 0
# a joining player, both orders of stream and placing
g.OfficeSeats.setMode(2); p.setOfficeSwitch(p, True); 
for after in (False, True):
    L.execute("stream={}"); g.T.onWriteStream(p, 0); g.mission(); q = g.place(xs["sofaThree"], 0, 0, 0, 1)
    if after: g.add(q)
    g.T.onReadStream(q, 0)
    if not after: g.add(q)
    assert len(g.stream) == 0 and g.OfficeSeats.getMode() == 2 and q.officeSeats.isChosen and n() == 3; p = q
# messages: an admin's is taken over, anyone else gets the server's choice back
def msg(ev, c): L.execute("stream={}"); ev.writeStream(ev, 0); r = L.eval(f"setmetatable({{}},getmetatable({'OfficeSeatsEvent' if ev.mode else 'OfficeSwitchEvent'}.emptyNew()))"); r.readStream(r, 0, c); assert len(g.stream) == 0
L.execute("sent={}"); msg(g.OfficeSeatsEvent.new(3), g.conn(False, False, False)); assert g.OfficeSeats.getMode() == 2 and g.back.mode == 2 and len(g.sent) == 0
msg(g.OfficeSeatsEvent.new(3), g.conn(False, False, True)); assert g.OfficeSeats.getMode() == 3 and len(g.sent) == 1 and n() == 0
msg(g.OfficeSeatsEvent.new(2), g.conn(True, False, False)); assert g.OfficeSeats.getMode() == 2 and n() == 3
msg(g.OfficeSwitchEvent.new(p, False), g.conn(False, False, False)); assert not p.officeSeats.isChosen and n() == 0
# a player without rights can't change it from the menu
L.execute("g_server=nil isServer=false isAdmin=false g_currentMission.isMasterUser=false sent={}"); g.OfficeSeats.refreshOption(); assert g.option().disabled; g.click(3); assert g.OfficeSeats.getMode() == 2 and len(g.sent) == 0
# without The Contractor: no option, no prompt, no trouble
L, g, E = new(False); x, _ = xmlfile(L, "sofaTwo"); p = g.place(x, 0, 0, 0, 1); g.add(p); g.tick(); assert L.eval("#page.gameSettingsLayout.elements") == 2 and g.option() is None
g.OfficeSeats.applyMode(2); g.stand(0, 5, 0); g.tick(); assert not g.key.visible; g.T.onWriteStream(p, 0); g.T.onReadStream(p, 0); L.execute("saved={}"); g.PlaceableOfficeSeat.saveToXMLFile(p, g.X, "a"); g.PlaceableOfficeSeat.loadFromXMLFile(p, g.X, "a"); g.T.onDelete(p); assert len(g.warnings) == 0
# a settings page of another shape: a warning, nothing half added
L, g, E = new(); L.execute("page.multiVolumeVoiceBox=nil"); g.tick(); assert L.eval("#page.gameSettingsLayout.elements") == 2 and len(g.warnings) == 1
print("seating ok")
