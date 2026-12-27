"""Runs the boards against a stand-in game with The Contractor's own job list, job and stock scripts, checks what they show, and draws it."""
import sys, re, math, xml.dom.minidom as md, numpy as np
from lupa import LuaRuntime
from PIL import Image, ImageDraw
TC = "/home/user/ozz/tc/src/"; kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]
def library(key):
    d = md.parse(f"text/{key}.i3d"); sh = {}
    for s in d.getElementsByTagName("IndexedTriangleSet"): sh[s.getAttribute("shapeId")] = (np.array([[float(a) for a in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]), [tuple(map(int, t.getAttribute("vi").split())) for t in s.getElementsByTagName("t")])
    mats = {m.getAttribute("materialId"): tuple(int(255 * float(c) ** (1 / 2.2)) for c in m.getAttribute("diffuseColor").split()[:3]) for m in d.getElementsByTagName("Material")}
    return [(n.getAttribute("name"), *sh[n.getAttribute("shapeId")], mats[n.getAttribute("materialIds")]) for n in kids(kids(d.getElementsByTagName("Scene")[0])[0])]
LIB = {k: library(k) for k in ("officeScreenText", "officeHandText")}
BOOKS = '''FinanceStats={statNames={},statNameToIndex={}} MoneyType={LAST_ID=1,register=function() return 1 end} Environment={PERIODS_IN_YEAR=12} g_server=nil
g_i18n.formatMoney=function(_,a,d,c,p) assert(d==0 and c and p) return (a<0 and "-" or "").."£"..g_i18n:formatNumber(math.abs(a)+0.5) end
g_currentMission.environment.currentYear=2 g_currentMission.environment.daysPerPeriod=1 g_currentMission.getIsServer=function() return true end
TCCalendar.getPeriodIndex=function() return 17 end TCCalendar.getDisplayYear=function(y) return y end TCCalendar.getDayInfo=function(d) return d-40+17 end TCCalendar.formatMonth=function(p) return ({"July","August","September","October","November"})[p-16] or "June" end'''
ACCOUNTS = '''local tc=g_currentMission.TheContractor tc.Settings={scaleCost=function(_,c) return c*2 end} tc.Staff.getHeadcount=function() return 3 end tc.Staff.getWageBill=function() return 8420 end tc.Jobs.getJob=function(_,f,i) return nil end
balance=184250 g_farmManager={getFarmById=function() return {getBalance=function() return balance end} end}
tc.Finances=TheContractorFinances.new() tc.Overheads=TheContractorOverheads.new() local F,O=tc.Finances,tc.Overheads local id=0
F.getInvoiceTitle=function(_,i) return i.title end
function invoice(title,amount,due,status) id=id+1 F.invoicesById[id]={id=id,farmId=1,jobId=id,title=title,amount=amount,dueDay=due,status=status or "outstanding"} end
for _,k in ipairs({"publicLiability","tradeAssociation","legalExpenses","healthSafety","machineryInsurance"}) do O:registerOverhead({key=k,l10nKey="tc_overhead_"..k,mandatory=false,annualCost=function() return 500 end}) end'''
def game(ads=True, tc=True):
    L = LuaRuntime(unpack_returned_tuples=True); g = L.globals(); g.shapeColour = lambda k, i: LIB[k][i][3]
    L.execute('''unpack=unpack or table.unpack; math.clamp=function(v,a,b) return math.max(a,math.min(b,v)) end; math.atan2=math.atan2 or math.atan
Class=function(c) return {__index=c} end; warnings={} Logging={warning=function(f,...) table.insert(warnings,string.format(f,...)) end}; TCLog=Logging
nodes={} nid=0 function new(t) nid=nid+1 nodes[nid]=t t.alive=true return nid end; deletes=0
createTransformGroup=function(n) return new{kind="group"} end link=function(p,c) nodes[c].parent=p end setTranslation=function(n,x,y,z) assert(x and y and z) nodes[n].t={x,y,z} end setRotation=function(n,x,y,z) assert(z==0 or (x==0 and y==0)) nodes[n].r=z nodes[n].ry=y nodes[n].rx=x end setScale=function(n,x,y,z) nodes[n].s={x,y,z} end
delete=function(n) assert(nodes[n].alive) nodes[n].alive=false deletes=deletes+1 end getChildAt=function(n,i) local k=nodes[n] if k.kind=="lib" then return new{kind="shapes",lib=k.lib} end return new{kind="template",lib=k.lib,i=i} end
clone=function(n) local k=nodes[n] assert(k.kind=="template") return new{kind="shape",lib=k.lib,i=k.i,mat=nil} end getMaterial=function(n) return {lib=nodes[n].lib,i=nodes[n].i} end setMaterial=function(n,m) nodes[n].mat=m end
g_i3DManager={loadSharedI3DFile=function(_,f) return new{kind="lib",lib=f:match("([%w]+)%.i3d")},1 end,releaseSharedI3DFile=function() end}; Utils={getFilename=function(f,b) return f,true end}; SpecializationUtil={registerFunction=function() end,registerEventListener=function() end}
camera=new{} cam={0,1.6,3} getWorldTranslation=function(n) if n==camera then return unpack(cam) end return 0,1.6,0 end g_cameraManager={getActiveCamera=function() return camera end}
PlaceablePropertyState={CONSTRUCTION_PREVIEW=9}; FillType={UNKNOWN=0}
types={DIESEL={1,"Diesel"},SEEDS={2,"Seeds"},FERTILIZER={3,"Solid fertilizer"},LIME={4,"Lime"},HERBICIDE={5,"Herbicide"},BALENET={6,"Bale net","pcs"},STRAW={7,"Straw"},OIL={8,"Engine oil 10W-40"},GREASE={9,"Grease"},LIQUIDFERTILIZER={10,"Liquid fertilizer"},WHEAT={11,"Wheat"},SILAGE={12,"Silage"}}
byIndex={} for n,t in pairs(types) do byIndex[t[1]]={name=n,title=t[2],unitShort=t[3]} end
g_fillTypeManager={getFillTypeByIndex=function(_,i) return byIndex[i] end,getFillTypeNameByIndex=function(_,i) return byIndex[i] and byIndex[i].name end,getFillTypeTitleByIndex=function(_,i) return byIndex[i] and byIndex[i].title end,getFillTypeIndexByName=function(_,n) return types[n] and types[n][1] end}
local function comma(n) local s=string.format("%d",n) local k repeat s,k=s:gsub("^(%-?%d+)(%d%d%d)","%1,%2") until k==0 return s end
g_i18n={formatNumber=function(_,n) return comma(math.floor(n)) end,formatVolume=function(_,n) return comma(math.floor(n)).." l" end,getText=function(_,k) return TEXT[k] or k end,hasText=function(_,k) return TEXT[k]~=nil end}
g_fieldManager={getFieldById=function(_,i) return {getName=function() return tostring(i) end} end}
g_currentMission={environment={currentMonotonicDay=40,currentPeriod=5},getFarmId=function() return 1 end,vehicleSystem={vehicles={}},storageSystem={getStorages=function() return storages end}}
TCRealisticSeeder={getCropSeedFillTypes=function() return {} end} TCEquipmentClass={getSeedTankFillType=function() return 2 end}
TheContractorYardBales={getHoldings=function(f) return holdings end}
TCCalendar={formatDayShort=function(d) return "Aug "..(d-39) end}; storages={}; holdings={}''')
    import html
    T = L.table(); [T.__setitem__(m[1], html.unescape(m[2])) for m in re.finditer(r'<text name="([^"]+)" text="([^"]*)"', open(TC + "../languages/l10n_en.xml", encoding="utf-8").read())]; g.TEXT = T
    L.execute(open(TC + "business/Job.lua").read()); L.execute(open(TC + "util/TCJobList.lua").read()); sup = open(TC + "util/TCSupplyStock.lua").read(); L.execute(sup); L.execute(open(TC + "util/TCADSStock.lua").read())
    L.execute('''TheContractorJobGeneration={JOB_TYPES={harvest={},plow={},silage={},roadsideVerge={locationKey="tc_verge_location"},adsRepair={},sow={},fertilize={products={3,10}},lime={products={4}}},getTypeLabel=function(t) return t end,getFruitTypeIndexByName=function(n) return n end,getOperationSkill=function() end}
g_fruitTypeManager={getFillTypeByFruitTypeIndex=function(_,n) return {title=n} end}
TCJobSupplies={STATUS={NO_STOCK="noStock"},getDieselFillTypes=function() return {1} end,getProductFillTypes=function(d) return d.products end,isModProduct=function() return false end,getPalletSources=function(f,i) return pallets[i] or {} end,getStoredPalletSources=function() return {} end}; pallets={}
TCJobSupplies.formatQuantity=function(i,a) local t=byIndex[i] if t.unitShort then return g_i18n:formatNumber(a).." "..t.unitShort end return g_i18n:formatVolume(a) end
TheContractorStaff={getListName=function(w) return w.name end}; TheContractorDrivers={getModEnv=function() return ADS end}''')
    if ads:
        L.execute('''ADS={ADS_PlayerWorkshop={STOCK_KINDS={PACK="pack"},collectStockSources=function(o,l) for _,s in ipairs(o.stock or {}) do table.insert(l,s) end end},ADS_SparePartsBox={isBox=function(o) return o.box~=nil end,getState=function(o) return o.box end,isReserved=function(o) return o.box.reserved==true end,isUsed=function(o) return o.box.used==true end},ADS_ConsumablePack={isPack=function(o) return o.pack~=nil end,isGrippable=function() return true end,getPartState=function(o) return o.pack end}}
local function thing(n,t) t.getName=function() return n end t.getOwnerFarmId=function() return 1 end t.getFillUnitCapacity=function(_,i) return t.capacity end table.insert(g_currentMission.vehicleSystem.vehicles,t) end
thing("Oil drum pallet",{capacity=800,stock={{kind="fluid",key="oil",tier="ORIGINAL",amount=640,fillTypeIndex=8,fillUnitIndex=1}}}) thing("Grease box",{capacity=100,stock={{kind="grease",key="g",tier="LIZARD",amount=12,fillTypeIndex=9,fillUnitIndex=1}}})
thing("Battery",{pack={},stock={{kind="pack",key="bat",grade="12V 180Ah",tier="PREMIUM",amount=4}}}) thing("Air filter",{pack={clogging=.6},stock={{kind="pack",key="air",tier="ORIGINAL",amount=1}}})
for i=1,3 do thing("Alternator",{box={componentId="alt",tier="OEM",vehicleName="Main tractor",reserved=i==1}}) end thing("Alternator",{box={componentId="alt",tier="OEM",vehicleName="Yard tractor"}}) thing("Hydraulic pump",{box={componentId="hyd",tier="AFTERMARKET",vehicleName="Combine",used=true}}) thing("Free sample",{box={componentId="x",tier="OEM",isPreview=true}})''')
    L.execute("TCADSStock.detect()")
    L.execute('''roster={[1]={name="Dave Mitchell"},[2]={name="Sarah Jenkins"},[3]={name="Tomasz Wiśniewski"}}
local list={} local id=0 function job(t,field,due,state,f) id=id+1 local j=TheContractorJob.new(id,1,t,field,1,1,1,100) j.deadlineDay=due j.state=state for k,v in pairs(f or {}) do j[k]=v end list[id]=j return j end
Farmers={getPerson=function() return {name="Tom"} end}
g_currentMission.TheContractor={Farmers=Farmers,Staff={getWorker=function(_,f,i) return roster[i] end},Jobs={getAllJobs=function(_,f) local r={} for _,j in pairs(list) do table.insert(r,j) end return r end}}
function clearJobs() list={} end''')
    L.execute("PlaceableOfficeLogo={OVERLAY='i3d/officeOverlay.i3d',SHAPES={screen=9}} setVisibility=function(n,v) assert(type(v)=='boolean') nodes[n].hidden=not v end setMaterialDiffuseMapFromFile=function(m,f,a,b,c) assert(m and a and b and c==false) return {picture=f} end")
    L.execute(open("office/scripts/PlaceableOfficeBoard.lua", encoding="utf-8").read())
    L.execute("PlaceableOfficeWeather={TEXTS={SHOWERS='Showers'},getForecast=function(n) return {days={{name='SHOWERS'},{name='SHOWERS'}}} end}")
    L.execute(BOOKS); L.execute(open(TC + "business/Finances.lua").read()); L.execute(open(TC + "business/Overheads.lua").read()); L.execute(ACCOUNTS)
    if tc: L.execute("FS25_TheContractor=_G")
    return L
def place(L, key):
    e = md.parse(f"office/xml/{key}.xml").getElementsByTagName("officeBoard")[0]; screens = e.getElementsByTagName("screen"); g = L.globals()
    def at(_, k, d=None, *a):
        if k.endswith("#root"): return L.eval("new{kind='item'}")
        n = re.search(r"screen\((\d+)\)", k); q = k.split("#")[1]; v = (screens[int(n[1])] if n else e).getAttribute(q); return d if v == "" else float(v) if q in ("width", "height", "turn", "tilt", "minutes") else v
    def each(_, k, f):
        for n in range(len(screens)): f(n, f"{k}({n})")
    s = L.table(isClient=True, baseDirectory="", components=1, i3dMappings=1, raised=0); s.xmlFile = L.table(getValue=at, iterate=each); s.getOwnerFarmId = lambda _: 1; g.obj = s
    L.execute("obj.raiseActive=function(s) s.raised=s.raised+1 end obj.updateOfficeBoard=PlaceableOfficeBoard.updateOfficeBoard PlaceableOfficeBoard.onLoad(obj)"); assert len(s.officeBoards) == max(len(screens), 1); return s
def tick(L, s, ms): L.globals().obj = s; L.execute(f"PlaceableOfficeBoard.onUpdate(obj,{ms})")
def texts(L, s, page=0, n=1):
    f = L.globals().PlaceableOfficeBoard; b = s.officeBoards[n]
    it = {"notes": lambda: f.getNoteItems(1, b.width, b.height), "jobs": lambda: f.getJobItems(1), "jobList": lambda: f.getJobListItems(1, page)[0], "finances": lambda: f.getFinanceItems(1), "overheads": lambda: f.getOverheadItems(1, page)[0]}.get(b.layout, lambda: f.getStockItems(b.layout, 1, page)[0])()
    return [i.text for i in it.values() if i.text]
def draw(L, s, art, size, out, n=1):
    W, H = size; im = Image.open(art).convert("RGB").resize((W * 2, H * 2)); d = ImageDraw.Draw(im); b = s.officeBoards[n]; k = 2 * W / b.width; wide = 0
    for n in b.nodes.values():
        n = L.globals().nodes[n]; name, V, T, c = LIB[n.lib][n.i]
        if n.mat: c = LIB[n.mat.lib][n.mat.i][3]
        P = V[:, :2] * [n.s[1], n.s[2]]; a = n.r or 0; P = P @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))) + [n.t[1], n.t[2]]; assert abs(P[:, 0]).max() < b.width / 2 and abs(P[:, 1]).max() < b.height / 2, name
        q = np.c_[W + P[:, 0] * k, H - P[:, 1] * k]
        for t in T: d.polygon([tuple(q[i]) for i in t], fill=c)
    im = im.resize((W, H), Image.LANCZOS); im.save(out); print(out, "pieces", len(b.nodes)); return im
def cork():
    """The empty board, as its model has it."""
    s = 1000; im = Image.new("RGB", (1400, 1020), (62, 38, 22)); at = lambda x, y: (int((x + .70) * s), int((.51 - y) * s)); A = "office/images/art/"
    for n, y, w, h in (("cork", 0, 1.30, .92), ("jobhead", .385, .80, .10), ("days", .285, 1.26, .06)): im.paste(Image.open(A + n + ".dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).resize((int(w * s), int(h * s)), Image.LANCZOS), at(-w / 2, y + h / 2))
    im.save("/tmp/cork.png"); return "/tmp/cork.png"
JOBS = '''job("harvest",12,40,"in_progress",{fruitTypeName="Wheat",assignedWorkerId=1,haulerWorkerId=2,includesHaulage=true,completionPercentage=52}) job("plow",7,41,"allocated",{assignedWorkerId=3}) job("sow",31,42,"accepted",{fruitTypeName="Oilseed Radish"}) job("fertilize",9,41,"allocated",{assignedWorkerId=2,supplyStatus="noStock",supplyFillTypeName="FERTILIZER"})
job("adsRepair",0,43,"accepted",{workshop={vehicleName="Green tractor"}}) job("harvest",18,60,"accepted",{fruitTypeName="Maize",readyDay=55}) job("roadsideVerge",4,44,"allocated",{allocatedPlayerName="Alex"}) job("plow",3,40,"completed") job("lime",5,40,"offered")'''
STOCK = '''local function store(n,t) local s={getOwnerFarmId=function() return 1 end,getIsFillTypeSupported=function(_,i) return t[i]~=nil end,getFillLevel=function(_,i) return t[i][1] end,getFreeCapacity=function(_,i) return t[i][2]-t[i][1] end,unloadingStations={[{stationName=n}]=true}} table.insert(storages,s) end
store("Farm diesel tank",{[1]={3200,20000}}) store("Seed shed",{[2]={48000,60000}}) store("Input store",{[3]={0,50000},[4]={61000,100000}}) pallets[10]={{pallet={getName=function() return "IBC tank" end},level=12000}} pallets[2]={{pallet={getName=function() return "Big bag" end},level=2000}} holdings={[7]={[120]=30,[150]=6},[12]={[125]=9}}'''
def desks(L):
    """The five monitors, empty and then with figures, drawn on their own pictures."""
    w = lambda: list(L.globals().warnings.values()); f = place(L, "financeDesk"); t = texts(L, f, n=1); assert "No unpaid invoices" in t and "£184,250" in t, t; t = texts(L, f, n=2); assert "Not needed" not in t[:3] and t.count("Not taken") == 5 and "Agricultural Contractors' Association" in t, t
    L.execute('''invoice("Harvest & Haul (Wheat) - Field 12",18450,39,"overdue") invoice("Ploughing - Field 7",4200,36,"pursuing") invoice("Baling - Field 21",3150,40) invoice("Lime spreading - Field 5",2890,41) invoice("Silage - Field 9",12600,42) invoice("Verge cutting",950,42)
    local tc=g_currentMission.TheContractor tc.Finances.yearStatsByFarm[1]={year=2,invoiced=96400,received=71250,writtenOff=1200,wages=33680,overheads=2450,claims=0,legal=350,training=900,fines=0,insurancePayouts=600,goodNews=0,disposal=120}
    local O=tc.Overheads local function on(k,b,x) local d=O:getDefinition(k) local s={enabled=true,billing=b,renewalPeriod=20,paidUntil=b=="annual" and 20 or 18,termCost=O:getAnnualCost(1,d)} for a,v in pairs(x or {}) do s[a]=v end O:applyState(1,k,s) end
    on("employersLiability","monthly") on("publicLiability","annual") on("legalExpenses","monthly",{cancelled=true})''')
    tick(L, f, 3000); t = texts(L, f, n=1); print(t, w())
    for q in ("Balance £184,250", "£42,240", "1 day overdue", "Being chased", "Due today", "Due Aug 2", "and 2 more", "This year (Year 2)", "£96,400", "£22,650", "£8,420", "July (rest)", "August"): assert q in t, q
    draw(L, f, "s_finances.png", (1440, 900), "/tmp/m4.png", 1); t = texts(L, f, n=2); print(t, w())
    for q in ("Employer's liability insurance", "Mandatory", "Monthly", "Annual", "Cancelled", "Active", "£1,400", "£117, August"): assert q in t, q
    draw(L, f, "s_overheads.png", (1440, 900), "/tmp/m5.png", 2); c = place(L, "computerDesk"); tick(L, c, 3000); t = texts(L, c, n=2); print(t, w())
    for q in ("CONTRACTOR JOBS", "Dave + Sarah", "Not assigned", "Today 52%"): assert q in t, q
    assert "SUPPLIES IN STOCK" in texts(L, c, n=1) and "WORKSHOP STORES" in texts(L, c, n=3); [draw(L, c, a, (1440, 900), f"/tmp/m{i}.png", i) for i, a in ((1, "suppliesScreen.png"), (2, "s_jobs.png"), (3, "storesScreen.png"))]
    turns = [round(math.degrees(L.globals().nodes[c.officeBoards[i].root].ry)) for i in (1, 2, 3)]; assert turns == [21, 0, -21]; assert not w(), w()
def rotating():
    """The three desk computers for an hour, with and without the damage mod and The Contractor."""
    five = {"s_jobs", "s_supplies", "s_stores", "s_finances", "s_overheads", "home"}
    for ads, tc, want in ((True, True, five), (False, True, five - {"s_stores"}), (True, False, {"home"})):
        L = game(ads=ads, tc=tc); L.execute(JOBS); L.execute(STOCK); g = L.globals(); first = []
        for key in ("officeDeskComputer", "computer", "laptop"):
            s = place(L, key); b = s.officeBoards[1]; root, pic = g.nodes[b.root], g.nodes[b.picture]; assert root.hidden and b.style.file.endswith("officeScreenText.i3d"); seen = []
            assert (round(math.degrees(root.ry)), round(math.degrees(root.rx))) == {"officeDeskComputer": (180, 0), "computer": (0, 0), "laptop": (0, -16)}[key]
            for t in range(3600 * 2 + 10):
                tick(L, s, 500); now = "home" if root.hidden else re.search(r"art/(\w+)\.dds", pic.mat.picture)[1]
                if not seen or seen[-1][0] != now: seen.append((now, t / 2))
                if not root.hidden: assert len(b.nodes) > 5
            first.append(seen[1][0] if len(seen) > 1 else "home"); assert {q for q, _ in seen} == want, (key, seen); gaps = [b_[1] - a_[1] for a_, b_ in zip(seen[1:], seen[2:])]; assert all(abs(q - 300) <= 1 for q in gaps), gaps
        L.globals().obj = s; L.execute("PlaceableOfficeBoard.onDelete(obj)"); assert not list(g.warnings.values()), list(g.warnings.values())
        print("take turns", ads, tc, first, [q for q, _ in seen][1:8]); assert not (ads and tc) or len(set(first)) == 3
if __name__ == "__main__":
    L = game(); L.execute(JOBS); L.execute(STOCK); w = lambda: list(L.globals().warnings.values())
    b = place(L, "whiteboard"); assert not len(b.officeBoards[1].nodes); tick(L, b, 3000); t = texts(L, b); print(t, w()); a1 = draw(L, b, "white.png", (1500, 1000), "/tmp/b1.png")
    for q in ("Today 52%", "Harvest & Haul (Wheat) - Field 12", "Dave + Sarah", "Not assigned", "Workshop", "Alex", "- 1 job needs staff", "- Low on Diesel", "From Aug 16", "Showers tomorrow"): assert q in t, q
    assert not any("Field 3 " in q or q.endswith("Field 3") or q.endswith("Field 5") for q in t) and any("Waiting for" in q or "fertilizer" in q for q in t)
    c = place(L, "jobBoard"); tick(L, c, 3000); t = texts(L, c); print(t, w()); a4 = draw(L, c, cork(), (1400, 1020), "/tmp/b4.png")
    for q in ("Today", "Aug 2", "Later", "JOB 6 - From Aug 16", "Harvest & Haul", "JOB 1 - 52% done", "JOB 3", "Not assigned", "Dave + Sarah", "Not ready yet"): assert q in t, q
    assert t.index("Today") < t.index("Aug 2") < t.index("Aug 3") < t.index("Later") and "JOB 8" not in t and "JOB 9" not in t
    n = L.globals().deletes; tick(L, c, 10001); assert L.globals().deletes == n; L.globals().obj = c; L.execute("PlaceableOfficeBoard.onDelete(obj)")
    n = L.globals().deletes; tick(L, b, 10001); assert L.globals().deletes == n, "unchanged board drawn again"; L.execute("roster[3].name='Tom'"); tick(L, b, 10001); assert L.globals().deletes > n and b.raised == 3
    L.execute("cam={100,0,0} roster[3].name='Tim'"); n = L.globals().deletes; tick(L, b, 10001); assert L.globals().deletes == n; L.execute("cam={0,1.6,3}"); tick(L, b, 1001); assert L.globals().deletes > n; print("only redrawn when something changes and somebody is near")
    L.execute("for i=1,6 do job('plow',50+i,42,'accepted') end"); assert "- 5 more jobs booked" in texts(L, b)
    c = place(L, "jobBoard"); t = texts(L, c); shown = [q for q in t if q.startswith("JOB ")]; rest = [int(q.split()[1]) for q in t if q.startswith("+ ")]; assert t.count("Aug 3") == 2 and len(shown) + sum(rest) == 13, (t, shown, rest); tick(L, c, 3000); draw(L, c, cork(), (1400, 1020), "/tmp/b5.png")
    L.execute("clearJobs()"); t = texts(L, b); assert "Nothing booked in" in t and "No jobs booked" in texts(L, c); L.execute("for i=1,40 do job('plow',i,41,'accepted') end"); t = texts(L, c); assert "+ 26 more" in t and "Later" not in t and len([q for q in t if q.startswith("JOB ")]) == 14 and t.count("Aug 2") == 5; L.execute("clearJobs()"); print("busy days run on, the rest is counted")
    s = place(L, "suppliesScreen"); L.execute(JOBS); tick(L, s, 3000); t = texts(L, s); print(t, w()); a2 = draw(L, s, "suppliesScreen.png", (1440, 900), "/tmp/b2.png")
    for q in ("3,200 l", "50,000 l", "Seed shed +1", "1 job waiting", "Straw bales", "36", "None", "Running low: Diesel, Solid fertilizer"): assert q in t, q
    s = place(L, "storesScreen"); tick(L, s, 3000); t = texts(L, s); print(t, w()); a3 = draw(L, s, "storesScreen.png", (1440, 900), "/tmp/b3.png")
    assert "1 reserved" in t and "Used" in t and "Main tractor +1" in t and "640 l" in t and "Free sample" not in " ".join(t) and "Running low: Grease" in t
    L.execute("for i=1,14 do table.insert(g_currentMission.vehicleSystem.vehicles,{getName=function() return 'Part '..i end,getOwnerFarmId=function() return 1 end,box={componentId='p'..i,tier='OEM',vehicleName='T'}}) end")
    seen = set()
    for _ in range(3): tick(L, s, 10001); seen.add(s.officeBoards[1].signature.split("\n")[1].split("|")[0])
    assert seen == {"Page 1 of 3", "Page 2 of 3"} or len(seen) >= 2, seen; print("pages", seen)
    old = s; L.globals().warnings = L.table(); desks(L); s = old; L.globals().obj = s
    L.execute("PlaceableOfficeBoard.onDelete(obj)"); assert s.officeBoards is None and not w(), w()
    L = game(ads=False); s = place(L, "storesScreen"); tick(L, s, 3000); assert any("Advanced Damage System" in q for q in texts(L, s))
    L = game(tc=False)
    for k in ("whiteboard", "suppliesScreen", "storesScreen", "jobBoard", "computerDesk", "financeDesk"):
        s = place(L, k); tick(L, s, 3000)
        for n in range(1, len(s.officeBoards) + 1): assert "The Contractor mod" in " ".join(texts(L, s, n=n)), (k, n)
    L = game(); L.execute("TCSupplyStock.getSupplies=function() error('changed') end TCJobList.build=function() error('gone') end")
    for k in ("whiteboard", "suppliesScreen", "jobBoard"): s = place(L, k); [tick(L, s, 10001) for _ in range(3)]
    assert len(L.globals().warnings) == 2, list(L.globals().warnings.values()); print("copes without The Contractor, without the damage mod, and with a changed one")
    for im, k, tr, base in ((a1, "whiteboard", (150, 156, 162), None), (a2, "suppliesScreen", (18, 18, 20), None), (a3, "storesScreen", (236, 158, 12), None)):
        o = Image.new("RGBA", (1024, 1024)); d = ImageDraw.Draw(o); h = int(940 * im.height / im.width); y = (1024 - h) // 2 - (90 if k == "whiteboard" else 0)
        if k == "whiteboard": [d.rectangle([x, y, x + 26, 960], fill=(120, 126, 132)) or d.rectangle([x - 30, 946, x + 56, 968], fill=(90, 95, 100)) for x in (80, 918)]
        d.rounded_rectangle([24, y - 18, 1000, y + h + 18], 14, fill=(18, 18, 20) if k == "storesScreen" else tr)
        if k == "storesScreen": [d.rounded_rectangle([x, z, x + 70, z + 70], 14, fill=tr) for x in (16, 938) for z in (y - 26, y + h - 44)]
        o.paste(im.resize((940, h), Image.LANCZOS), (42, y)); o.save(f"icon_{k}.png")
    o = Image.new("RGBA", (1024, 1024)); h = int(980 * a4.height / a4.width); o.paste(a4.resize((980, h), Image.LANCZOS), (22, (1024 - h) // 2)); o.save("icon_jobBoard.png")
    rotating(); print("ok")
