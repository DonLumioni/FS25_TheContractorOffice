"""Trophy cabinet: show cups, an engraved plaque and three toy tractors. Also the coffee station with round-handled mugs."""
import math, numpy as np
import decor as dc, replica as rp, tractor as tr, letters as lt, rest as R, walls as w
from replica import patch, bez, sm, lerp
pi = math.pi; O3 = (0, 0, 1)
def outward(cx, cz): return lambda p: (p[0] - cx, 0, p[2] - cz)
def turned(m, c, s, prof, relief=None, k=36, n=2, flat=False):
    """Turned metal: prof is (radius, height), smoothed; relief(angle, height 0-1) stands proud of it."""
    P = np.array(prof if flat else bez(prof, n)); T = np.linspace(0, 1, len(P))
    def f(u, v):
        r, y = np.interp(v, T, P[:, 0]), np.interp(v, T, P[:, 1]); a = u * 2 * pi; r += relief(a, v) if relief else 0; return (c[0] + s * r * math.sin(a), c[1] + s * y, c[2] + s * r * math.cos(a))
    def out(p):
        v = T[len(P) // 2]; i = len(P) // 2; dr, dy = P[i] - P[i - 1]; a = math.atan2(p[0] - c[0], p[2] - c[2]); return (dy * math.sin(a), -dr, dy * math.cos(a))
    patch(m, f, k, len(P) - 1, out)
def blob(m, c, r, k=12):
    patch(m, lambda u, v: (c[0] + r[0] * math.cos(u * 2 * pi) * math.sin(v * pi), c[1] - r[1] * math.cos(v * pi), c[2] + r[2] * math.sin(u * 2 * pi) * math.sin(v * pi)), k, k // 2, lambda p: np.subtract(p, c), v=(.01, .99))
def tapered(m, path, radii, k=8):
    path = np.array(bez(path, 6)); rr = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(radii)), radii); rows = []
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, O3); a /= np.linalg.norm(a); b = np.cross(t, a); rows.append([p + rr[i] * (math.cos(q) * a + math.sin(q) * b) for q in np.linspace(0, 2 * pi, k + 1)])
    P = np.array(rows); i = len(P) // 2; m.grid(P, np.zeros(P.shape[:2] + (2,)), flip=np.dot(dc.normals_grid(P)[i, 0], P[i, 0] - path[i]) < 0)
def cow(m, c, s):
    p = lambda x, y, z=0: (c[0] + s * x, c[1] + s * y, c[2] + s * z)
    blob(m, p(0, .60), (.42 * s, .20 * s, .17 * s), 14); blob(m, p(.40, .72), (.17 * s, .16 * s, .11 * s)); blob(m, p(.60, .80), (.16 * s, .095 * s, .085 * s)); blob(m, p(.72, .76), (.07 * s, .06 * s, .06 * s))
    for z in (-.09, .09):
        for x in (-.30, .28): dc.tube(m, [p(x, .52, z), p(x + .02, .25, z), p(x, .0, z)], .058 * s, k=6)
        dc.tube(m, [p(.52, .87, z * .7), p(.54, .95, z * 1.5), p(.58, 1.0, z * 1.4)], .016 * s, k=5); blob(m, p(.48, .84, z * 1.5), (.03 * s, .03 * s, .06 * s), 8)
    dc.tube(m, [p(-.40, .72), p(-.47, .55), p(-.46, .25)], .020 * s, k=5); blob(m, p(-.12, .42), (.10 * s, .06 * s, .08 * s), 8)
def curved(font, m, text, c, radius, y, size, limit):
    """Engraving that follows a round surface; radius(y) in metres."""
    W = sum(font.width(t) if t != " " else .38 for t in text) * size; size *= min(1, limit / W); x = -min(W, limit) / 2
    for t in text:
        wd = (font.width(t) if t != " " else .38) * size
        if t != " ":
            V, T = font.mesh(t, 2); k = len(m.V)
            for p in V:
                yy = y + p[1] * size; r = radius(yy) + .0010; a = (x + p[0] * size) / r; m.V.append(((c[0] + r * math.sin(a), yy, c[2] + r * math.cos(a)), (math.sin(a), 0, math.cos(a)), (0, 0)))
            m.T += [tuple(k + i for i in q) for q in T]
        x += wd
def plinth(M, font, x, y, z, r, h, text):
    turned(M["ebony"], (x, y, z), 1, [(r, 0), (r, h * .16), (r * .94, h * .20), (r * .94, h * .84), (r * .97, h * .90), (r * .92, h), (.001, h)], flat=True, k=40)
    patch(M["plaque"], lambda u, v: (x + (r * .94 + .0012) * math.sin((u - .5) * 1.9), y + h * lerp(.28, .78, v), z + (r * .94 + .0012) * math.cos((u - .5) * 1.9)), 14, 1, O3)
    curved(font, M["engrave"], text, (x, 0, z), lambda _: r * .94 + .0015, y + h * .41, h * .23, r * 1.55); return y + h
BODY = [(.115, .315), (.175, .345), (.222, .42), (.232, .50), (.212, .60), (.203, .67), (.215, .72), (.232, .745)]
def show_cup(M, m, x, y, z, s):
    """Lidded show cup: fluted foot, chased body with a plain cartouche, scroll handles and a cow on the lid."""
    c = (x, y, z)
    turned(m, c, s, [(.185, 0), (.190, .012), (.182, .025), (.150, .045), (.095, .075), (.060, .115), (.047, .165)], lambda a, v: .008 * abs(math.sin(14 * a)) * (1 - sm(v / .75)) * sm(v / .15), 60)
    turned(m, c, s, [(.047, .165), (.055, .175), (.066, .190), (.055, .205), (.050, .215), (.062, .27), (.085, .305), (.115, .315)])
    def chase(a, v):
        a = (a + pi) % (2 * pi) - pi; d = math.hypot(a / .62, (v - .52) / .34); d2 = math.hypot((abs(a) - pi) / .62, (v - .52) / .34); d = min(d, d2); edge = sm((v - .03) / .08) * sm((.97 - v) / .06)
        if d < 1: return .010 * math.exp(-((d - .90) / .07) ** 2)
        return edge * (.0095 * max(0, math.sin(9 * a + 5 * math.sin(v * 11)) * math.sin(v * 24 + 2 * math.sin(5 * a))) + .005 * abs(math.sin(16 * a + 8 * v)) + .006 * math.exp(-((d - 1.12) / .06) ** 2))
    turned(m, c, s, BODY, chase, 84 if s > .3 else 64, 5 if s > .3 else 4)
    turned(m, c, s, [(.232, .745), (.246, .750), (.248, .762), (.236, .770)], lambda a, v: .003 * abs(math.sin(24 * a)), 48)
    turned(m, c, s, [(.236, .770), (.205, .795), (.185, .820), (.178, .845), (.135, .880), (.080, .898), (.066, .905), (.070, .915), (.064, .922), (.001, .923)], lambda a, v: .007 * abs(math.sin(16 * a)) * sm(v / .1) * (1 - sm((v - .45) / .15)), 64)
    cow(m, (x - .01 * s, y + .921 * s, z), .125 * s)
    for q in (-1, 1):
        P = lambda *pts: [(x + q * a * s, y + b * s, z) for a, b in pts]
        tapered(m, P((.205, .70), (.27, .735), (.335, .70), (.352, .62), (.335, .53), (.285, .455), (.215, .425)), [.010 * s, .018 * s, .017 * s, .013 * s, .015 * s, .012 * s]); tapered(m, P((.27, .735), (.30, .79), (.335, .80), (.345, .77), (.325, .755)), [.014 * s, .010 * s, .006 * s]); tapered(m, P((.285, .455), (.27, .40), (.235, .385), (.225, .405)), [.012 * s, .008 * s, .005 * s])
        blob(m, (x + q * .345 * s, y + .60 * s, z), (.018 * s, .026 * s, .022 * s), 8); blob(m, (x + q * .322 * s, y + .765 * s, z), (.014 * s, .014 * s, .016 * s), 8)
BOWL = [(.040, .415), (.095, .435), (.150, .49), (.187, .58), (.207, .70), (.217, .85), (.222, 1.0)]
def goblet(M, m, font, x, y, z, s, lines):
    """Plain polished goblet with engraving on the bowl."""
    c = (x, y, z)
    turned(m, c, s, [(.200, 0), (.204, .008), (.198, .016), (.165, .030), (.105, .060), (.062, .105), (.042, .165), (.036, .215)], k=40); turned(m, c, s, [(.036, .215), (.050, .222), (.057, .234), (.050, .246), (.036, .253)], k=40)
    turned(m, c, s, [(.036, .253), (.032, .31), (.034, .375), (.045, .392), (.040, .405), (.040, .415)], k=40); turned(m, c, s, BOWL, k=44, n=3)
    turned(m, c, s, [(.222, 1.0), (.226, 1.004), (.222, 1.009), (.216, 1.004)], k=40); turned(m, c, s, [(.216, 1.004), (.211, .85), (.201, .70), (.181, .58), (.144, .50), (.09, .447), (.001, .435)], k=40)
    P = np.array(bez(BOWL, 5)); rad = lambda yy: s * float(np.interp((yy - y) / s, P[:, 1], P[:, 0]))
    for i, t in enumerate(lines): curved(font, M["engrave"], t, c, rad, y + s * (.86 - i * .085), s * .042, s * .36)

def lite(build, q):
    """The same model drawn with fewer facets, for toys on a shelf."""
    keep = (rp.patch, dc.tube, dc.dome, dc.lathe, rp.smooth_revolve, tr.smooth_revolve, tr.revolve, rp.bez); r = lambda n, lo: max(lo, int(round(n * q)))
    base_p, base_t, base_d, base_l, base_s, base_r, base_b = keep[0], keep[1], keep[2], keep[3], keep[4], keep[6], keep[7]
    rp.patch = lambda m, f, nu, nv, out, u=(0, 1), v=(0, 1): base_p(m, f, r(nu, min(nu, 2)), r(nv, min(nv, 1)), out, u, v)
    dc.tube = lambda m, path, rad, k=6, uvs=2.0: base_t(m, path if len(path) < 6 else list(path)[::2] + ([path[-1]] if len(path) % 2 == 0 else []), rad, max(4, r(k, 4)), uvs)
    dc.dome = lambda m, c, a, rad, h, n=None, k=None: base_d(m, c, a, rad, h, n=3 if rad < .1 else 4, k=6 if rad < .1 else 10)
    dc.lathe = lambda m, c, prof, k=16: base_l(m, c, prof, k=r(k, 8)); sv = lambda m, c, prof, k=40: base_s(m, c, prof, r(k, 20)); rp.smooth_revolve = tr.smooth_revolve = sv; tr.revolve = lambda m, c, prof, k=40: base_r(m, c, prof, r(k, 18))
    rp.FINE = False
    try: return build()
    finally: rp.FINE = True; rp.patch, dc.tube, dc.dome, dc.lathe, rp.smooth_revolve, tr.smooth_revolve, tr.revolve, rp.bez = keep
def vintage():
    """1960s four-equal-wheel tractor without a cab."""
    M = dc.new(); bl, fr, st = M["blue"], M["frame"], M["steel"]
    for s in (1, -1):
        for x in (0, 2.25): tr.wheel(M, x, s * .86, .74, .40, .40, 16)
        tr.fender(M["blue"], 0, .74, .82, s * .60, s * 1.10, 15, 150); dc.tube(fr, [(0, .74, 0), (0, .74, s * .75)], .13, k=10); dc.tube(fr, [(2.25, .74, 0), (2.25, .74, s * .75)], .11, k=10)
        dc.cbox(M["lamp"], (2.93, 1.18, s * .22), (.02, .12, .12), .02); dc.cbox(fr, (.72, .62, s * .52), (.5, .04, .26), .01); dc.dome(M["red"], (-.60, 1.35, s * .98), (-1, 0, 0), .05, .03)
        dc.cbox(M["white"], (1.75, 1.36, s * .305), (1.5, .06, .012), .003)
    dc.cbox(fr, (.7, .86, 0), (1.9, .46, .42), .06); dc.cbox(fr, (2.1, .80, 0), (1.3, .34, .40), .05)
    tr.loft(bl, [tr.hood(x, h, .98, t, .14) for x, h, t in ((.80, .30, 1.56), (1.4, .305, 1.56), (2.2, .305, 1.55), (2.75, .295, 1.53), (2.88, .275, 1.49), (2.92, .24, 1.44))])
    dc.cbox(M["black"], (2.925, 1.20, 0), (.02, .40, .34), .01)
    for i in range(7): dc.cbox(M["silver"], (2.94, 1.04 + i * .055, 0), (.012, .014, .33), .003)
    dc.tube(M["black"], [(1.95, 1.5, .16), (1.95, 2.25, .16)], .035, k=10); dc.tube(M["black"], [(1.95, 1.72, .16), (1.95, 2.02, .16)], .062, k=12); dc.lathe(M["black"], (1.45, 1.55, -.14), [(.03, 0), (.03, .18), (.08, .19), (.08, .27), (.001, .30)], k=12)
    dc.cbox(M["seat"], (.02, 1.30, 0), (.42, .10, .48), .04); dc.cbox(M["seat"], (-.18, 1.50, 0), (.09, .34, .46), .04, tilt=.15); dc.cbox(fr, (.02, 1.15, 0), (.24, .22, .24), .03)
    dc.tube(fr, [(.80, 1.42, 0), (.55, 1.68, 0)], .025, k=8); c = np.array((.53, 1.70, 0)); e = np.array((.68, .73, 0)); dc.tube(M["black"], [c + .20 * (math.cos(a) * e + math.sin(a) * np.array(O3)) for a in np.linspace(0, 2 * pi, 25)], .017, k=6)
    for a in (0, 2.1, 4.2): dc.tube(M["black"], [c, c + .20 * (math.cos(a) * e + math.sin(a) * np.array(O3))], .012, k=5)
    for s in (-1, 1): dc.tube(st, [(-.35, .56, s * .22), (-.98, .52, s * .36)], .03, k=8)
    return M
def toy(dst, M, names, x, y, z, scale, turn, centre):
    ca, sa = math.cos(turn), math.sin(turn); Rm = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) * scale; off = Rm @ np.array((centre, 0, 0)); N = {}
    for n, m in M.items():
        if m.T: q = N.setdefault(names.get(n, n), dc.Mesh()); k = len(q.V); q.V += m.V; q.T += [tuple(k + i for i in t) for t in m.T]
    tmp = dc.new(); tmp.update(N); dc.place(dst, tmp, Rm, (x - off[0], y, z - off[2]))

SH1, SH2, SH3 = .820, 1.263, 1.613          # tops of the three shelves
PLAQUE = (0, SH2 + .150, .055, -.16)        # centre and lean of the plaque
def trophies():
    M = dc.new(); t = M["timber"]; br = M["brass"]; W, D = 1.20, .40; font = lt.Font(lt.SERIF); cb = dc.cbox
    cb(t, (0, .045, 0), (W + .04, .09, D + .04), .012); cb(t, (0, .43, 0), (W, .68, D), .006); cb(t, (0, .795, 0), (W + .05, .05, D + .04), .012)
    for x in (-.29, .29):
        cb(t, (x, .43, D / 2 + .006), (.545, .60, .018), .005); cb(t, (x, .43, D / 2 + .018), (.38, .43, .01), .004)
        dc.tube(t, [(x - .21, .19, D / 2 + .017), (x + .21, .19, D / 2 + .017), (x + .21, .67, D / 2 + .017), (x - .21, .67, D / 2 + .017), (x - .21, .19, D / 2 + .017)], .009)
    for x in (-.05, .05): dc.dome(br, (x, .47, D / 2 + .016), O3, .016, .02, n=5, k=14); dc.keyhole(M, x, .39, D / 2 + .017, 1)
    for x in (-W / 2 + .02, W / 2 - .02): cb(t, (x, 1.36, -.15), (.04, 1.08, .07), .008); cb(t, (x, 1.36, .13), (.04, 1.08, .04), .008)
    cb(M["baize"], (0, 1.36, -.185), (W - .07, 1.08, .012))
    for y in (1.25, 1.60): cb(t, (0, y, -.02), (W - .06, .026, D - .09), .004)
    for y, o in ((1.92, 0), (1.96, .05)): cb(t, (0, y, -.02), (W + o, .045, D - .04 + o * .6), .01)
    # bottom shelf: the lidded cup between two goblets
    show_cup(M, M["silver"], 0, plinth(M, font, 0, SH1, .0, .080, .050, "Contractor of the Year"), 0, .345)
    goblet(M, M["silver"], font, -.36, plinth(M, font, -.36, SH1, .0, .060, .042, "Silage Cup"), 0, .27, ("CHAMPION", "SILAGE", "CLAMP")); goblet(M, M["gilt"], font, .36, plinth(M, font, .36, SH1, .0, .060, .042, "Harvest Cup"), 0, .27, ("HARVEST", "HOME", "CUP"))
    # middle shelf: the plaque between two smaller cups
    goblet(M, M["gilt"], font, -.40, plinth(M, font, -.40, SH2, .0, .050, .036, "Ploughing Match"), 0, .215, ("PLOUGHING", "MATCH", "WINNER")); show_cup(M, M["silver"], .40, plinth(M, font, .40, SH2, .0, .052, .036, "Best Kept Yard"), 0, .235)
    lean = PLAQUE[3]; Rl = np.array([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]]); P = dc.new()
    cb(P["ebony"], (0, 0, 0), (.400, .286, .016), .006); cb(P["timber"], (0, 0, .004), (.376, .262, .014), .004)
    for s in (-1, 1): cb(P["brass"], (0, s * .121, .0112), (.352, .0016, .0008), .0002); cb(P["brass"], (s * .176, 0, .0112), (.0016, .2436, .0008), .0002); cb(P["brass"], (s * .062, -.040, .0112), (.080, .0012, .0008), .0002)
    dc.dome(P["brass"], (0, -.040, .0110), O3, .0035, .002); dc.place(M, P, Rl, PLAQUE[:3]); cb(M["ebony"], (0, SH2 + .012, .085), (.30, .024, .030), .005); dc.tube(M["ebony"], [(0, SH2 + .22, .030), (0, SH2 + .008, -.055)], .007, k=6)
    # top shelf: three toys
    toy(M, lite(rp.tractor, .42), {"green": "tGreen", "yellow": "tYellow", "gloss": "black", "lens": "glass", "screen": "black", "silver": "tLamp", "lamp": "tLamp"}, 0, SH3, -.005, .0505, .30, 1.72)
    common = {"silver": "tLamp", "lamp": "tLamp"}; toy(M, lite(tr.tractor, .5), dict(common, green="tOrange", rim="black"), -.365, SH3, -.005, .058, .30, 1.22); toy(M, lite(vintage, .5), dict(common, blue="tBlue", green="tBlue", rim="tCream", white="tCream"), .365, SH3, -.005, .072, .30, .98)
    return M

# ---------- mugs ----------
def mug(M, x, y, z, turn=0):
    """Straight-sided mug with a round handle at the angle turn (0 is +x). Matches the logo wrap in officeOverlay.i3d."""
    c = M["ceramic"]; at = (x, y, z)
    turned(c, at, 1, [(.001, .003), (.031, .003), (.034, 0), (.0365, .002)], flat=True); turned(c, at, 1, [(.0365, .002), (.0365, .092)], flat=True); turned(c, at, 1, [(.0365, .092), (.0368, .0945), (.0355, .0960), (.0338, .0945)], k=48, n=2)
    turned(c, at, 1, [(.0338, .0945), (.0335, .078)], flat=True); turned(M["coffee"], at, 1, [(.0336, .080), (.001, .0795)], flat=True)
    ca, sa = math.cos(turn), math.sin(turn); path = bez([(.0345, .080), (.052, .081), (.0635, .066), (.0635, .046), (.054, .029), (.0345, .024)], 5); dc.tube(c, [(x + r * ca, y + h, z - r * sa) for r, h in path], .0052, k=10)
MUGS = [(-.02, .923, .16, .9), (.13, .923, .14, .5), (.28, .923, .17, .9)]; CUP = (-.20, .948, .156)
def coffee_station():
    M = dc.new(); cab = M["cabinet"]; cb = dc.cbox; cb(M["black"], (0, .05, -.02), (.86, .10, .50), .002); cb(cab, (0, .49, 0), (.90, .78, .56), .004); w.wood(M["timber"], (0, .90, .02), (.94, .045, .62), .006)
    for x, s in ((-.22, 1), (.22, -1)):
        cb(cab, (x, .49, .286), (.43, .74, .012), .002)
        for yy in (.148, .832): cb(cab, (x, yy, .294), (.434, .055, .020), .004)
        for xx in (x - .19, x + .19): cb(cab, (xx, .49, .294), (.055, .63, .020), .004)
        dc.dome(M["brass"], (x + s * .16, .66, .304), O3, .016, .024, n=6, k=16)
    cb(M["red"], (-.20, 1.09, -.04), (.30, .335, .30), .020); cb(M["black"], (-.20, 1.05, .108), (.22, .20, .02), .006); cb(M["alu"], (-.20, 1.165, .14), (.12, .05, .09), .012); cb(M["black"], (-.20, 1.222, .112), (.24, .040, .006), .003)
    for dx in (-.03, .03): dc.tube(M["alu"], [(-.20 + dx, 1.145, .152), (-.20 + dx, 1.095, .152)], .007, k=10)
    cb(M["alu"], (-.20, .935, .135), (.24, .025, .16), .006)
    for i in range(7): cb(M["black"], (-.29 + i * .03, .9480, .135), (.012, .001, .13), .0003)
    for dx in (-.09, .09): turned_knob(M, -.20 + dx, 1.222, .114)
    for x, c in ((.10, "ceramic"), (.24, "blue"), (.36, "ceramic")):
        turned(M[c], (x, .923, -.12), 1, [(.001, .002), (.050, 0), (.054, .006), (.055, .06), (.054, .118), (.046, .134), (.044, .142)], k=40); turned(M["timber"], (x, 1.064, -.12), 1, [(.047, 0), (.048, .003), (.048, .018), (.045, .022), (.001, .023)], flat=True, k=40); dc.dome(M["timber"], (x, 1.086, -.12), (0, 1, 0), .012, .014, n=5, k=14)
    for x, y, z, a in MUGS: mug(M, x, y, z, a)
    mug(M, *CUP, -.6); return M
def turned_knob(M, x, y, z): dc.dome(M["alu"], (x, y, z), O3, .016, .018, n=6, k=18)
def wrap(turned_, flare=False):
    """Logo patch for the front of a mug: x and z from the mug's middle, y from its foot."""
    m = dc.new()["q"]; wide = .056; rad = lambda y: .0368 + .0432 * y if flare else .0373
    P = np.array([[(rad(y) * math.sin(a), y, rad(y) * math.cos(a)) for a in np.linspace(-wide / .0373 / 2, wide / .0373 / 2, 17)] for y in (.018, .032, .046, .060, .074)]); uv = [[(u, v if turned_ else 1 - v) for u in np.linspace(0, 1, 17)] for v in np.linspace(0, 1, 5)]
    m.grid(P, uv, flip=dc.normals_grid(P)[2, 8][2] < 0); return m
PAL = {"silver": ((226, 228, 231), 1, .16), "gilt": ((222, 176, 84), 1, .20), "ebony": ((20, 14, 11), 0, .25), "engrave": ((46, 42, 38), 0, .6), "tGreen": rp.PAL["green"], "tYellow": rp.PAL["yellow"], "tOrange": ((196, 74, 14), .2, .18), "tBlue": ((22, 74, 160), 0, .18), "tCream": ((232, 226, 206), 0, .3),
       "tLamp": ((240, 242, 240), .1, .1), "ceramic": ((238, 236, 230), 0, .12), "coffee": ((46, 26, 14), 0, .2), "blue": ((30, 70, 160), 0, .3), "alu": ((196, 199, 203), .9, .35)}
