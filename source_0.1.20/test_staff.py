"""Runs the planner and the clocking-in machine with The Contractor's own worker, hours, holiday, calendar and job scripts, checks what they show and draws it. Argument: mod folder."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.abspath(sys.argv[1]); sys.path.insert(0, HERE + "/../bd"); os.chdir(HERE + "/../bd")
import test_boards as tb; src = open(tb.__file__).read()
import builtins, xml.dom.minidom as md; _open = open; TC = tb.TC
tb.open = lambda p, *a, **k: _open(p.replace("office/", MOD + "/", 1) if str(p).startswith("office/") else p, *a, **k); _p = md.parse; tb.md.parse = lambda p: _p(p.replace("office/", MOD + "/", 1) if str(p).startswith("office/") else p)
def start(days=6, crew=8, tc=True):
    L = tb.game(tc=False); g = L.globals(); E = L.execute
    E('''g_currentMission.environment={currentMonotonicDay=40,currentPeriod=5,currentYear=2,currentDayInPeriod=3,daysPerPeriod=%d,plannedDaysPerPeriod=%d,dayTime=(7*60+42)*60000}
TCCalendar=nil Class=function(c,p) return {__index=c} end source=function() end InitEventClass=function() end g_time=0 TCWorkerAppearance={GENDER={MALE="male",FEMALE="female"},roll=function() return {} end} TCADSWorkshop={isWorking=function(w) return w.isFixing==true end} TheContractorAgency={isTemp=function(w) return w.temp==true end}''' % (days, days))
    E("Utils.appendedFunction=function(a,b) return b end Utils.prependedFunction=Utils.appendedFunction Utils.overwrittenFunction=Utils.appendedFunction")
    for f in ("util/TCCalendar", "business/Worker", "business/WorkingHours", "business/Holidays", "business/Staff"): E(_open(TC + f + ".lua", encoding="utf-8").read())
    E('''TheContractorObservers=nil TheContractor={modName="x"} local tc=g_currentMission.TheContractor tc.Settings={get=function(_,k) return ({workStartHour=7,workEndHour=18})[k] end}
staff=TheContractorStaff.new() staff.workersByFarm={[1]={}} tc.Staff=staff g_i18n.getText=function(_,k) return TEXT[k] or ({ui_month3="March",ui_month7="July",ui_month8="August",ui_month9="September",ui_month10="October"})[k] or (k:match("^ui_month") and "February") or "Missing '"..k.."'" end
function hire(id,name,status,t) local w=TheContractorWorker.new(id,1,name,5,{small=5,medium=5,large=5},1000,30,0,1,0,{},5) w.status=status or "idle" for k,v in pairs(t or {}) do w[k]=v end staff.workersByFarm[1][id]=w return w end''')
    names = [("Tom Hartley", '"assigned"', ""), ("Megan Price", '"holiday"', "holidayStartDay=38,holidayDays=5"), ("Joe Adeyemi", '"sick"', "holidayStartDay=48,holidayDays=9"), ("Priya Shah", '"training"', 'trainingCert="spraying",courseDaysLeft=2,trainingDay=40,assessmentDay=44'), ("Callum Reid", '"idle"', "isFixing=true"), ("Ellie Marsh", '"idle"', "holidayStartDay=43,holidayDays=1"), ("Sam Whitlock", '"idle"', "breakUntil=1e9"), ("Tomasz Wiśniewski-Featherstonehaugh", '"idle"', "temp=true")]
    for i in range(crew): n, s, t = names[i] if i < len(names) else (f"Worker {i}", '"idle"', ""); E(f'hire({i + 1},"{n}",{s},{{{t}}})')
    E('clearJobs() job("harvest",12,40,"in_progress",{fruitTypeName="Wheat",assignedWorkerId=1,completionPercentage=52}) job("plow",7,41,"accepted")')
    if tc: E("FS25_TheContractor=_G")
    return L
items = lambda L, f, *a: [i for i in L.globals().PlaceableOfficeBoard[f](1, *a).values()] if f == "getClockItems" else None
W = lambda L: list(L.globals().warnings.values())
def board(L, key): s = tb.place(L, key); tb.tick(L, s, 3000); return s
def shown(L, f, *a): r = L.globals().PlaceableOfficeBoard[f](1, *a); r = r[0] if isinstance(r, tuple) else r; return [i.text for i in r.values() if i.text], [i for i in r.values()]
from PIL import Image
art = lambda n, box=None: (lambda im: im.crop(box) if box else im)(Image.open(f"{MOD}/images/art/{n}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_TOP_BOTTOM))
art("staffPlanner").save("/tmp/pl_art.png"); Image.new("RGB", (700, 576), (14, 20, 18)).save("/tmp/ck_art.png"); Image.new("RGB", (1200, 780), (120, 80, 50)).save("/tmp/cd_art.png")
if __name__ == "__main__":
    L = start(); p = board(L, "staffPlanner"); t, it = shown(L, "getPlannerItems", 1.9, 1.108, 0); print(t, W(L)); assert not W(L); tb.draw(L, p, "/tmp/pl_art.png", (1900, 1108), "/tmp/t_plan.png")
    assert t[1] == "Today" and "August, Year 2" in t[0] or "Year" in t[0], t[:3]; assert "Field 12" in t and "Workshop" in t and t.count("Training") == 3 and t.count("Off sick") == 2 and t.count("Holiday") == 4, t
    bars = [(round(i.x * 1.9, 3), round(i.room * 1.9 / .1064, 1), i.colour) for i in it if i.bar]; cols = [(round((x + .57 - .005) / .1064), round(w + .1), c) for x, w, c in bars if x > -.57 and w > .5 and x + .57 > .004]; print(cols)
    assert (0, 3, "noteBlue") in cols and (0, 1, "red") in cols and (8, 6, "noteBlue") in cols and (3, 1, "noteBlue") in cols and (0, 2, "noteOrange") in cols and (4, 1, "noteOrange") in cols and (0, 1, "noteYellow") in cols and (0, 1, "noteGreen") in cols
    c = board(L, "clockingIn"); t, _ = shown(L, "getClockItems"); print(t, W(L)); assert t[0] == "07:42" and "Tom Hartley" in t or "Callum Reid" in t; tb.draw(L, c, "/tmp/ck_art.png", (700, 576), "/tmp/t_clock.png", 1); tb.draw(L, c, "/tmp/cd_art.png", (1200, 780), "/tmp/t_cards.png", 2)
    side = lambda L: {i.text: ("OUT" if i.x > 0 else "IN") for i in shown(L, "getCardItems", 1.2, .78)[1] if i.text}; s = side(L); print(s); assert {k for k, v in s.items() if v == "OUT"} == {"Megan", "Joe", "Priya"} and len(s) == 8
    L.execute("g_currentMission.environment.dayTime=20*3600000"); s = side(L); assert {k for k, v in s.items() if v == "IN"} == {"Tom"}, s; L.execute("g_time=6000"); assert "At home" in " ".join(shown(L, "getClockItems")[0]); n = len(c.officeBoards[1].nodes); tb.tick(L, c, 3100); tb.tick(L, c, 3100)
    L.globals().obj = c; L.execute("PlaceableOfficeBoard.onDelete(obj)"); assert not W(L)
    L = start(1, 23); t, _ = shown(L, "getPlannerItems", 1.9, 1.108, 0); assert "Page 1 of 3" in t and "September" in t; seen = set()
    for i in range(3): seen |= {q for q in shown(L, "getPlannerItems", 1.9, 1.108, i)[0] if q.startswith("Worker")}
    for i in range(6): L.execute(f"g_time={i * 6000}"); seen |= {q for q in shown(L, "getClockItems")[0] if q.startswith("Worker")}
    assert len(seen) == 15, len(seen); p = board(L, "staffPlanner"); c = board(L, "clockingIn"); tb.draw(L, p, "/tmp/pl_art.png", (1900, 1108), "/tmp/t_plan2.png"); tb.draw(L, c, "/tmp/cd_art.png", (1200, 780), "/tmp/t_cards2.png", 2); assert not W(L)
    L = start(crew=0); assert "Nobody hired yet" in shown(L, "getPlannerItems", 1.9, 1.108, 0)[0] and "No staff yet" in shown(L, "getClockItems")[0]; board(L, "clockingIn")
    L = start(tc=False); assert "Needs The Contractor mod" in shown(L, "getPlannerItems", 1.9, 1.108, 0)[0]; board(L, "staffPlanner"); board(L, "clockingIn"); assert not W(L)
    L = start(); L.execute("TheContractorWorkingHours.getDisplayStatus=nil"); board(L, "staffPlanner"); board(L, "clockingIn"); assert len(W(L)) == 1, W(L)
    print("planner and clock ok")
