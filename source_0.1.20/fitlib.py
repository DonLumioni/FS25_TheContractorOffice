"""The mod's furniture as stand-ins for pictures and for checking that a layout fits. Import after look_building's setup."""
import math
FIT = {}
def reg(rooms, look):
    g = rooms; dc, Rm, sf, mt, cf, of, w = g["dc"], g["Rm"], g["sf"], g["mt"], g["cf"], g["of"], g["w"]; obj, moved, built, at = g["obj"], g["moved"], g["built"], g["at"]
    import kitchen as kt, keyrack as kr
    def lift(M, y=0, z=0): M = M[0] if isinstance(M, tuple) else M; out = dc.new(); dc.place(out, M, t=(0, y, z)); return out
    b = lambda k: (lambda: look.objs(k)); o = lambda k, f, *a: (lambda: obj(lift(f(), *a), k)); r3 = lambda k: (lambda: g["built3"](k))
    FIT.update({k: b(k) for k in ("computerDesk", "financeDesk", "jobBoard", "suppliesScreen", "storesScreen", "tractorDisplay", "trophies")}); FIT.update({k: r3(k) for k in ("tableBoardroomSet",)})
    def white():
        M = lift(mt.whiteboard(), 1.38)
        for x in (-.72, .72): dc.tube(M["alu"], [(x, .04, -.02), (x, 1.90, -.02)], .020, k=12); dc.cbox(M["alu"], (x, .025, -.02), (.05, .035, .60), .012)
        return obj(M, "whiteboard")
    def printer():
        M = dc.new(); t = M["timber"]; w.wood(t, (0, .595, 0), (.66, .035, .54), .008); w.wood(t, (0, .20, 0), (.56, .025, .44), .006); [Rm.turned_leg(M, x, z, .58, .030) for x in (-.28, .28) for z in (-.22, .22)]; dc.place(M, Rm.printer(), t=(0, .612, -.03)); return obj(M, "printer")
    import cabinet as cb
    FIT["coffeeStation"] = lambda: obj(cb.coffee_station(), "coffeeStation")
    FIT.update(officeChair=lambda: g["chairs"](), meetingChair=o("meetingChair", Rm.chair), diningChair=o("diningChair", Rm.chair), whiteboard=white, printer=printer, wallTv=o("wallTv", Rm.walltv, 1.72, -.01), lockers=o("lockers", sf.lockers, 0, -.25), waterCooler=o("waterCooler", Rm.cooler), wasteBin=o("wasteBin", Rm.wastebin),
        diningTable=o("diningTable", Rm.dining_table), coffeeTable=o("coffeeTable", Rm.coffee_table), sofaTwo=o("sofaTwo", lambda: cf.chesterfield(2)), sofaThree=o("sofaThree", lambda: cf.chesterfield(3)), armchair=o("armchair", lambda: cf.chesterfield(1)), plant=o("plant", dc.plant), toiletPan=o("toiletPan", Rm.toilet), washbasin=o("washbasin", Rm.washbasin),
        firstAid=o("firstAid", Rm.firstaid, 1.47), extinguisher=o("extinguisher", Rm.extinguisher), keyCabinet=o("keyCabinet", kr.keyrack, 0, .02), bookcase=o("bookcase", dc.bookcase), wallClock=o("wallClock", lambda: Rm.clock(hands=False), 2.0), noticeboard=o("noticeboard", mt.noticeboard, 1.48),
        kitchenDresser=o("kitchenDresser", kt.dresser, 0, -.30), kitchenDrawers=o("kitchenDrawers", kt.drawers, 0, -.30), butlerSink=o("butlerSink", kt.sink, 0, -.30), rangeCooker=o("rangeCooker", kt.range_cooker, 0, -.30), fridgeCream=o("fridgeCream", kt.fridge, 0, -.30), coatStand=o("coatStand", dc.coatstand), rug=o("rug", dc.rug))
    # the pieces of the chill-out building; the staff cards as the mod's own script writes them
    import pieces, os; from PIL import Image; FIT.update(poolTable=r3("poolTable"), cueStand=r3("cueStand"), tvStand=lambda: obj(Rm.tvstand(), "tvStand"))
    MOD_ = os.environ.get("OFFICE", "/home/user/w/be/new/office"); solid = lambda c, me, ro: dict(tex=None, nm=None, solid=(c, me, ro))
    def picture(n): Image.open(f"{MOD_}/images/art/{n}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{n}.png"); return dict(tex=n, nm=None, solid=((0, 0, 0), 0, .7))
    LOOK = {"iron": solid((34, 35, 37), .45, .5), "hearth": solid((58, 62, 68), 0, .62), "chrome": solid((196, 198, 200), 1, .25), "rail": solid((26, 27, 28), .3, .6), "bark": solid((84, 60, 42), 0, .95), "brass": solid((206, 164, 84), 1, .28), "paper": solid((243, 237, 222), 0, .8), "photoBack": solid((214, 221, 226), 0, .9), "bar": solid((190, 140, 44), 0, .5), "star": solid((224, 160, 40), 0, .4), "light": solid((240, 222, 158), 0, .6), "dark": solid((40, 36, 30), 0, .7), "green": solid((24, 62, 42), 0, .6), "timber": dict(tex="panelWalnut", nm="tn", solid=((0, 0, 0), 0, .45))}
    def part(m, look, q=(0, 0, 0, 1, 1)): x, y, z, a, b_ = q; return dict(look, key="r", x=0, y=0, z=0, turn=0, p=[float(v) for p, _, _ in m.V for v in (p[0] * a + x, p[1] * b_ + y, p[2] + z)], n=[float(v) for _, n, _ in m.V for v in n], u=[float(v) for _, _, u in m.V for v in u], i=[int(v) for t in m.T for v in t])
    def burner(): M, fire = pieces.burner(); return [part(m, picture(n) if n == "logEnd" else LOOK[n]) for n, m in M.items() if m.T] + [part(fire[3]["fire"], picture("officeFire"))]
    def sideboard(people=False):
        import test_team, xml.dom.minidom as md, collections; card = picture("teamCard"); out = [part(m, card if n == "card" else LOOK[n]) for n, m in pieces.sideboard().items() if m.T]; d = md.parse("/home/user/w/bd/text/officeLetters.i3d"); sh = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}
        order = [n for n in d.getElementsByTagName("Shape")]; P = collections.namedtuple("P", "V T"); made = {"bar": pieces.square(), "star": pieces.star()}; many = collections.defaultdict(lambda: P([], []))
        for n, ink, x, y, z, a, b_ in test_team.placed(MOD_, "/home/user/ozz/tc"):
            if n not in made: s = sh[order[int(n)].getAttribute("shapeId")]; made[n] = P([(tuple(float(q) for q in v.getAttribute("p").split()), (0, 0, 1), (0, 0)) for v in s.getElementsByTagName("v")], [tuple(int(q) for q in t.getAttribute("vi").split()) for t in s.getElementsByTagName("t")])
            m, q = many[ink], made[n]; k = len(m.V); m.V.extend(((p[0] * a + x, p[1] * b_ + y, p[2] + z), n_, u) for p, n_, u in q.V); m.T.extend((i + k, j + k, l + k) for i, j, l in q.T)
        out += [part(m, LOOK[ink]) for ink, m in many.items()]
        if not people: return out + [part(pieces.blank(c), card) for c in pieces.CARDS]
        for i, (x, y, r) in enumerate(pieces.CARDS[:7]):             # a plain dummy of a person's size, to see what the window shows
            M = dc.new(); k = .39; e = lambda n, c, s: dc.lathe(M[n], c, [(s[0] * math.sin(a * math.pi / 12), s[1] * (1 - math.cos(a * math.pi / 12))) for a in range(13)], 20)
            e("skin", (0, 1.55, .03), (.085, .125)); e("skin", (0, 1.42, 0), (.055, .09)); dc.cbox(M["shirt"], (0, 1.18, 0), (.40, .56, .22), .08); [dc.cbox(M["shirt"], (s * .25, 1.10, 0), (.10, .62, .12), .04) for s in (-1, 1)]; [dc.cbox(M["legs"], (s * .10, .46, 0), (.15, .92, .16), .04) for s in (-1, 1)]; [dc.cbox(M["legs"], (s * .10, .05, .06), (.10, .10, .28), .03) for s in (-1, 1)]
            px = x + (301 if r else -301) * .000488; py = y - 17 * .000488 - 1.565 * k
            for n, c in (("skin", (222, 172, 140)), ("shirt", (40, 66, 50 + 20 * i)), ("legs", (60, 70, 100))): m = M[n]; o = part(m, solid(c, 0, .8)); q = o["p"]; o["p"] = [v * k + (px, py, pieces.ZC - .092)[j % 3] for j, v in enumerate(q)]; out.append(o)
        return out
    FIT.update(logBurner=burner, staffSideboard=sideboard); FIT_PEOPLE["staffSideboard"] = lambda: sideboard(True)
    # the planner, the clocking-in machine, the boot room and the outside area
    import outdoor
    def made(key, frame=3):
        order, films = outdoor.ITEMS[key](); res = []
        def look_(n):
            q = outdoor.LOOKS[n]
            if not isinstance(q, dict): return solid(*q)
            p = os.path.basename(q["tex"])[:-4]
            if n == "walnut": return LOOK["timber"]
            im = Image.open(f"{MOD_}/{q['tex'][3:]}"); im = im.convert("RGBA" if q.get("alpha") else "RGB"); im.transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{p}.png"); nm = q.get("nm")
            if nm: Image.open(f"{MOD_}/images/art/{nm}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{nm}.png")
            return dict(tex="y_" + p, nm=nm and "y_" + nm, solid=((0, 0, 0), 0, .8), **(dict(alpha=.99) if q.get("alpha") else {}))
        for n, m in order: res.append(part(m, look_(n)))
        for g_ in films.values(): res.append(part(g_[frame][1], look_(g_[frame][2])))
        return res
    FIT.update({k: (lambda k=k: made(k)) for k in outdoor.ITEMS})
FIT_PEOPLE = {}
def box_of(objs):
    import numpy as np; P = np.concatenate([np.array(o["p"]).reshape(-1, 3) for o in objs]); return P.min(0), P.max(0)
