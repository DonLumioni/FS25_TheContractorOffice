"""Runs PlaceableOfficeSeat.lua with The Contractor's own scripts (its folder is the second argument), and without them."""
import sys, re, xml.dom.minidom as md; from lupa import LuaRuntime
MOD, TC = sys.argv[1:3]
STUB = '''function Class(c,p) return {__index=c} end function source() end TCLog={info=function() end,warning=function(f,...) error(string.format(f,...)) end}
MathUtil={getYRotationFromDirection=function(x,z) return math.atan(x,z) end,vector2Length=function(a,b) return math.sqrt(a*a+b*b) end} if math.atan(1,-1)<2 then MathUtil.getYRotationFromDirection=math.atan2 end
warnings={} Logging={warning=function(f,...) table.insert(warnings,string.format(f,...)) end} Utils={getFilename=function(f,d) return f,false end}
SpecializationUtil={registerEventListener=function(t,n,c) assert(c[n],n) t[n]=c[n] end} XMLValueType={FLOAT=1,STRING=2}
nodes={} function createTransformGroup(n) local q={name=n,x=0,y=0,z=0,r=0} table.insert(nodes,q) return q end function link(p,q) q.parent=p end function setTranslation(q,x,y,z) q.x,q.y,q.z=x,y,z end function setRotation(q,a,b,c) q.r=b end function entityExists(q) return q.gone~=true end
function getWorldTranslation(q) if q.parent==nil then return q.x,q.y,q.z end local px,py,pz=getWorldTranslation(q.parent) local r=worldTurn(q.parent) return px+math.cos(r)*q.x+math.sin(r)*q.z,py+q.y,pz-math.sin(r)*q.x+math.cos(r)*q.z end
function worldTurn(q) return q.r+(q.parent and worldTurn(q.parent) or 0) end function localDirectionToWorld(q,x,y,z) local r=worldTurn(q) return math.sin(r),0,math.cos(r) end
stream={} function streamWriteUInt16(s,v) table.insert(stream,v) end streamWriteInt32=streamWriteUInt16 function streamReadUInt16() return table.remove(stream,1) end streamReadInt32=streamReadUInt16'''
def xmlfile(L, key):
    d = md.parse(f"{MOD}/xml/{key}.xml"); q = d.getElementsByTagName("officeSeats")[0]; V = {"placeable.officeSeats#height": float(q.getAttribute("height")), "placeable.officeSeats#feet": float(q.getAttribute("feet"))}; s = q.getElementsByTagName("seat")
    for i, e in enumerate(s): V[f"placeable.officeSeats.seat({i})#translation"] = e.getAttribute("translation"); V[f"placeable.officeSeats.seat({i})#turn"] = float(e.getAttribute("turn"))
    return L.eval("function(v,n) return {getValue=function(_,k) return v[k] end,iterate=function(_,k,f) for i=0,n-1 do f(i+1,k..'('..i..')') end end} end")(L.table_from(V), len(s)), len(s)
def game(contractor=True):
    L = LuaRuntime(unpack_returned_tuples=True); L.execute(STUB)
    if contractor:
        for f in ("util/TCSeatTypes", "placeables/PlaceableTCParkingSlot", "placeables/PlaceableTCStandingSpot", "placeables/PlaceableTCSeatSpot", "util/TCIdleStaff", "util/TCStandingSpotActivatable"):
            t = open(f"{TC}/src/{f}.lua").read(); L.execute(t.replace("local TCStandingSpotActivatable_mt", "TCStandingSpotActivatable_mt"))
        L.execute('''FS25_TheContractor={PlaceableTCStandingSpot=PlaceableTCStandingSpot,PlaceableTCSeatSpot=PlaceableTCSeatSpot,TCIdleStaff=TCIdleStaff}
TCFarmerYardSpots={isYardSpot=function(p) return p:getFarmlandId()==9 end} TCShelter={isUsable=function() return true end} TheContractorWorker={STATUS={IDLE=1}} TheContractorWorkingHours={STATE={ON_BREAK=2},getNow=function() return 1 end,isOnSite=function() return true end,getState=function() return 1 end,isOfficeOpen=function() return false end}''')
    L.execute(open(f"{MOD}/scripts/PlaceableOfficeSeat.lua").read())
    L.execute('''placeables={} staff={} g_currentMission={getFarmId=function() return 1 end,placeableSystem={placeables=placeables,mark=1},environment={currentMonotonicDay=3},TheContractor={Staff={workersByFarm={[1]=staff},getRoster=function() return staff end}}}
T={} PlaceableOfficeSeat.registerEventListeners(T)
function place(xml,x,z,r,farm) local p={rootNode={x=x,y=5,z=z,r=r},xmlFile=xml,getOwnerFarmId=function(s) assert(s.rootNode) return farm end,getFarmlandId=function() return 1 end} T.onLoad(p) return p end
function finish(p) T.onFinalizePlacement(p) table.insert(placeables,p) end
function hire(n) for k in pairs(staff) do staff[k]=nil end for i=1,n do staff[i]={id=i,name="W"..i,status=1} end end''')
    return L
KEYS = ("officeChair", "meetingChair", "diningChair", "armchair", "sofaTwo", "sofaThree", "sofaL", "hayBaleSeat", "picnicBench")
L = game(); g = L.globals(); total = 0; made = {}
for i, k in enumerate(KEYS):
    x, n = xmlfile(L, k); p = g.place(x, 100 + 10 * i, 200, .3 * i, 1); assert L.eval("function(p) return p.tcStandingSpotData end")(p) is None; g.finish(p); total += n; made[k] = p
g.hire(40); w = g.TCIdleStaff.getWanted(); seats = [(v.spot.x, v.spot.z, v.spot.yaw, v.spot.y) for v in w.values()]; assert len(seats) == total == 18 and len({(round(a, 1), round(b, 1)) for a, b, *_ in seats}) == 18, len(seats)
assert all(v.spot.seat is not None and v.spot.seat.type.targets.leftFoot and v.spot.y == 5 for v in w.values()) and g.g_currentMission.placeableSystem.mark == 1 and len(g.placeables) == 9
for v in w.values(): s = v.spot; assert s.placeable.getOwnerFarmId(s.placeable) == 1 and g.PlaceableTCStandingSpot.getArea(s.placeable) is None; g.TCIdleStaff.putOnSpot(1, v.worker, s); g.TCIdleStaff.takeOffSpot(1)
g.PlaceableTCStandingSpot.setFilter(made["sofaThree"], g.PlaceableTCStandingSpot.newFilter(L.table_from([2, 5])))       # as The Contractor's own event does
sat = {k: v for k, v in g.TCIdleStaff.getWanted().items() if 140 < v.spot.x < 155 and v.spot.keptFor is not None}; assert set(sat) == {2, 5}, set(sat)
L.execute("saved={} X={setInt=function(_,k,v) saved[k]=v end,getInt=function(_,k) return saved[k] end}"); g.PlaceableOfficeSeat.saveToXMLFile(made["sofaThree"], g.X, "a"); x, _ = xmlfile(L, "sofaThree"); q = g.place(x, 0, 0, 0, 1); g.PlaceableOfficeSeat.loadFromXMLFile(q, g.X, "a"); g.finish(q); assert list(g.PlaceableOfficeSeat.getStaffIds(q).values()) == [2, 5]
g.T.onWriteStream(q, 0); q2 = g.place(x, 50, 0, 0, 1); g.T.onReadStream(q2, 0); g.finish(q2); assert list(g.PlaceableTCStandingSpot.getFilter(q2).staffIds.values()) == [2, 5]
near = g.TCStandingSpotActivatable.getOwnSpotNear(150, 200); assert near is not None
L.execute("placeables[1].isDeleted=true"); assert len(list(g.TCIdleStaff.getWanted())) == 14 + 2      # open places, and the two people the other sofas are kept for
t = g.PlaceableOfficeSeat.getSeatType(.47, .39).targets.leftFoot.pos; assert abs(t[2] + .5) < .003 and abs(t[3] - .341) < .003, list(t.values())    # The Contractor's own wooden chair
L.execute("TCIdleStaff.officeSeatsGetWanted=nil TCIdleStaff.getWanted=function() if #g_currentMission.placeableSystem.placeables>#placeables then error('x') end return 'old' end PlaceableOfficeSeat.install(TCIdleStaff)"); assert g.TCIdleStaff.getWanted() == "old" and len(g.warnings) == 1 and g.g_currentMission.placeableSystem.mark == 1
L = game(False); g = L.globals(); x, _ = xmlfile(L, "sofaTwo"); p = g.place(x, 0, 0, 0, 1); g.finish(p); g.T.onWriteStream(p, 0); g.T.onReadStream(p, 0); g.PlaceableOfficeSeat.saveToXMLFile(p, None, "a"); g.T.onDelete(p)
print("seats ok:", total, "places on", len(KEYS), "pieces")
