"""Shapes and pictures of the workshop corner, certificate wall, dartboard, jukebox and the coffee cabinet with its kettle. batch18.py turns them into items of the mod; fitlib shows them in pictures.
ITEMS: name -> function giving (parts in order, groups {name: [(name, part, look)]}). LOOKS: as in outdoor.py."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import mapbox_earcut as earcut
import decor as dc, pieces, outdoor, cabinet, walls
from outdoor import cb, tube, dome, pic, new, out, f, frame, cyl, ball, grid, soft, GREEN, GOLD, CREAM, INK
from cabinet import turned, tapered, mug
sin, cos, pi = math.sin, math.cos, math.pi; O3 = (0, 0, 1); art = outdoor.art
LOOKS = {k: outdoor.LOOKS[k] for k in ("walnut", "steel", "dsteel", "black", "iron", "white", "cream", "rubber", "brass", "smoke", "bark", "logEnd")}
LOOKS.update({"red": art("shopRed", shine=.55), "green": art("shopGreen", shine=.45), "blue": art("shopBlue", shine=.45), "bench": art("benchTop", shine=.18), "panel": art("toolPanel", shine=.30), "labels": art("shopLabels", shine=.2), "drums": art("drumWrap", shine=.45), "chrome": ((206, 208, 210), 1, .16), "ash": ((226, 190, 132), 0, .5), "yellow": ((226, 172, 28), 0, .5), "orange": ((214, 92, 22), 0, .5), "gripRed": ((168, 24, 22), 0, .4), "gripBlue": ((26, 64, 140), 0, .4), "gripGreen": ((24, 96, 54), 0, .4),
    "oil": ((18, 16, 14), .1, .3), "screen": dict(tex="../images/art/s_stores.dds", shine=.3), "games": art("gamesArt", shine=.10), "glow": art("jukeGlow", glow=True, shine=.4), "dim": art("jukeGlow", shine=.6), "paper": art("certificate", shine=.10), "vinyl": ((14, 14, 15), .1, .25), "wire": ((176, 178, 180), 1, .3),
    "cabinet": dict(tex="../images/colour/officeCabinet_3.dds", shine=.35), "timber": dict(tex="../images/art/panelWalnut.dds", shine=.35), "ceramic": ((240, 238, 232), 0, .25), "navy": ((40, 58, 96), 0, .3), "inside": ((112, 26, 30), 0, .5), "alu": ((192, 194, 196), 1, .28), "machine": ((150, 26, 26), .1, .25), "coffee": ((52, 30, 16), 0, .25), "lamp": ((90, 255, 110), 0, .3), "straw": ((214, 62, 40), 0, .5)})
UP2OUT = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]      # turned along y -> standing out from the wall
def at_(M, src, t, R=np.eye(3)): dc.place(M, src, M=R, t=t)
def spin(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def yaw(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def uv(n, x0, y0, x1, y1): return x0 / n, 1 - y1 / n, x1 / n, 1 - y0 / n
def extrude(m, loops, z0, z1, bevel=0.0):
    """A flat shape cut from plate: the first loop is its edge, the others are holes."""
    area = lambda q: .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)); L = [np.asarray(q, float) for q in loops]; L = [q if (area(q) > 0) == (i == 0) else q[::-1] for i, q in enumerate(L)]
    P = np.vstack(L); t = earcut.triangulate_float64(P, np.cumsum([len(q) for q in L]).astype(np.uint32)).reshape(-1, 3); k = len(m.V); m.V += [((float(x), float(y), z1), O3, (float(x), float(y))) for x, y in P]
    for a, b, c in t.tolist(): u, v = P[b] - P[a], P[c] - P[a]; m.T.append((k + a, k + b, k + c) if u[0] * v[1] - u[1] * v[0] > 0 else (k + a, k + c, k + b))
    for q in L:
        for p, r in zip(q, np.roll(q, -1, 0)): d = r - p; n = np.array((d[1], -d[0], 0)); n = n / (np.linalg.norm(n) + 1e-12); dc.quad(m, [(p[0], p[1], z0), (r[0], r[1], z0), (r[0], r[1], z1), (p[0], p[1], z1)], [(0, 0)] * 4, tuple(n))
ring = lambda x, y, r, k=24, a0=0: [(x + r * cos(a0 + 2 * pi * i / k), y + r * sin(a0 + 2 * pi * i / k)) for i in range(k)]
# ---------- tools ----------
def spanner_loops(L):
    R, J = .118 * L + .004, .140 * L + .005; yr, yj = L / 2 - R, -L / 2 + J * .8; s = J * .50; a = [math.asin(s / J) + t for t in np.linspace(0, 2 * pi - 2 * math.asin(s / J), 26)]
    jaw = [(J * sin(q), yj - J * cos(q)) for q in a]; jaw += [(-s, yj + J * .10), (-s * .55, yj + J * .38), (s * .55, yj + J * .38), (s, yj + J * .10)]; c, d = cos(.26), sin(.26); jaw = [(x * c - (y - yj) * d, yj + x * d + (y - yj) * c) for x, y in jaw]
    return (ring(0, yr, R, 28), ring(0, yr, R * .62, 12)), jaw, (yr - R * .8, yj + J * .7)
def spanner(M, x, y, L, z=.020):
    T = new(); m = T["chrome"]; r, jaw, (a, b) = spanner_loops(L); t = .006 + L * .012; extrude(m, r, z, z + t); extrude(m, [jaw], z, z + t); w = .070 * L + .004; cb(m, (0, (a + b) / 2, z + t / 2), (w, a - b, t * .80), .0025); cb(T["dsteel"], (0, (a + b) / 2, z + t * .90), (w * .42, (a - b) * .72, .0008), .0003); at_(M, T, (x, y, 0))
def screwdriver(M, x, y, L, grip, z=.034):
    """Hangs with its handle at the top."""
    r = .0135; flute = lambda a, v: -.0016 * (.5 + .5 * cos(a * 6)) * min(1, max(0, (v - .12) * 6)) * min(1, max(0, (.86 - v) * 6)); turned(M[grip], (x, y - .10, z), 1, [(.006, 0), (.0105, .004), (.0095, .014), (r, .030), (r, .080), (.011, .097), (.001, .101)], flute, k=36, n=4); turned(M["black"], (x, y - .10, z), 1, [(.0101, .009), (.0106, .011), (.0106, .015), (.0101, .017)], flat=True, k=24)
    cyl(M["chrome"], x, y - .10 - L, y - .098, z, .0034, 14); cb(M["chrome"], (x, y - .10 - L - .004, z), (.0078, .014, .0014), .0005)
def hammer(M, x, y, L, s, z=.040):
    """Hangs from its head, the shaft down."""
    turned(M["ash"], (x, y - L, z), 1, [(.001, 0), (.0135, .003), (.0150, .02), (.0150, .09), (.0115, .16), (.0095, L - .03), (.0100, L + .012)], k=20, n=2); T = new(); m = T["dsteel"]; c = T["chrome"]
    turned(m, (0, -.062 * s, 0), 1, [(.0125 * s, .012), (.0145 * s, .020), (.0145 * s, .030), (.0105 * s, .042), (.0135 * s, .052), (.0135 * s, .074), (.0105 * s, .084), (.0125 * s, .096)], k=24, n=2); dome(m, (0, .034 * s, 0), (0, 1, 0), .0128 * s, .0135 * s, n=6, k=24); turned(c, (0, -.064 * s, 0), 1, [(.001, 0), (.0132 * s, 0), (.0145 * s, .0015), (.0145 * s, .013)], flat=True, k=24)
    R = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]; at_(M, T, (x, y, z), R); cb(M["ash"], (x, y + .0145 * s, z), (.012, .004, .010), .001)
def pliers(M, x, y, grip, z=.030):
    for s in (-1, 1):
        tapered(M[grip], [(x + s * .008, y - .055, z), (x + s * .030, y - .095, z), (x + s * .030, y - .150, z), (x + s * .019, y - .190, z)], [.0070, .0088, .0085, .0070], 12); dome(M[grip], (x + s * .019, y - .190, z), (0, -1, 0), .0070, .006, n=4, k=12)
        extrude(M["dsteel"], [[(x + s * a, y + b) for a, b in ((.001, .004), (.0135, -.006), (.016, -.030), (.010, -.060), (-.004, -.050), (.001, -.020))]], z - .005, z + .005)
        extrude(M["dsteel"], [[(x + s * a, y + b) for a, b in ((.0006, .062), (.0060, .060), (.0125, .020), (.0135, -.006), (.0006, -.004))]], z - .005, z + .005)
    dome(M["chrome"], (x, y - .018, z + .005), O3, .0075, .003, n=4, k=18)
def hacksaw(M, x, y, z=.030):
    tube(M["chrome"], [(x - .135, y - .075, z), (x - .135, y, z), (x - .125, y + .012, z), (x + .150, y + .012, z), (x + .160, y, z), (x + .160, y - .030, z)], .0055, k=10); cb(M["dsteel"], (x, y - .070, z), (.285, .013, .0012), .0004); tapered(M["gripRed"], [(x + .160, y + .010, z), (x + .178, y - .040, z), (x + .186, y - .085, z), (x + .172, y - .115, z)], [.0100, .0135, .0135, .0115], 14); dome(M["gripRed"], (x + .172, y - .115, z), (-.2, -1, 0), .0115, .007, n=4, k=14); [ball(M["chrome"], (x + a, y - .070, z), .008) for a in (-.137, .143)]
def bin_(M, x, y, w, col, k):
    """An open-fronted parts bin with something in it."""
    h, d = .105, .155; m = M[col]; z = .016; cb(m, (x, y, z + d / 2), (w, .005, d), .002); cb(m, (x, y + h / 2, z + .003), (w, h, .006), .002); cb(m, (x, y + .026, z + d - .003), (w, .052, .006), .002)
    for s in (-1, 1): X = x + s * (w / 2 - .0025); e = .0025; q = [(z, y), (z + d, y), (z + d, y + .050), (z + d * .55, y + h), (z, y + h)]; T = new(); extrude(T["m"], [[(-a, b) for a, b in q]], -e, e); extrude(T["m"], [[(a, b) for a, b in q]], -e, e); S = new(); S[col] = T["m"]; dc.place(M, {col: _first(T["m"], q, e)}, M=[[0, 0, 1], [0, 1, 0], [-1, 0, 0]], t=(X, 0, 0))
    pic(M["labels"], x, y + .025, w * .66, .032, z + d + .0008, uv(2048, 20 + (k % 3) * 340, 1500 + (k // 3) * 170, 340 + (k % 3) * 340, 1655 + (k // 3) * 170)); r = random.Random(k)
    for _ in range(16):
        a, c = x + r.uniform(-.38, .38) * w, z + r.uniform(.03, d - .03); b = y + .010 + r.uniform(0, .034); t = r.uniform(0, 3)
        if k % 2: tube(M["chrome"], [(a - .012 * cos(t), b, c - .012 * sin(t)), (a + .012 * cos(t), b + .003, c + .012 * sin(t))], .0032, k=6); dome(M["chrome"], (a + .012 * cos(t), b + .003, c + .012 * sin(t)), (cos(t), .2, sin(t)), .0065, .004, n=3, k=6)
        else: T = new(); extrude(T["dsteel"], [ring(0, 0, .0095, 6), ring(0, 0, .005, 10)], -.003, .003); at_(M, T, (a, b, c), [[1, 0, 0], [0, cos(1.2 + t * .3), -sin(1.2 + t * .3)], [0, sin(1.2 + t * .3), cos(1.2 + t * .3)]])
def _first(_, q, e):
    """A side of a bin, seen from both faces."""
    m = new()["a"]; extrude(m, [[(-a, b) for a, b in q]], -e, e); P = np.array([(-a, b) for a, b in q]); k = len(m.V); m.V += [((float(a), float(b), -e), (0, 0, -1), (0, 0)) for a, b in P]; o = 1 if sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) > 0 else -1; m.T += [(k, k + i + 1, k + i) if o > 0 else (k, k + i, k + i + 1) for i in range(1, len(P) - 1)]; return m
def flat_top(m, x0, x1, z0, z1, y0, y1, k=1.0):
    """A worktop: the picture lies on top, metre by metre, with its boards running along x."""
    b = len(m.V); cb(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), .006, uvs=1.0); m.V[b:] = [(p, n, (p[0] * k, (p[2] if abs(n[1]) > .5 else p[1] + .3) * k)) for p, n, u in m.V[b:]]
# ---------- workshop corner ----------
def chest():
    """A roller cabinet with a top box; one drawer stands open with the sockets in it."""
    M = new(); r = M["red"]; W = .96
    def unit(y0, h, dep, w, hs, open_=None):
        cb(r, (0, y0 + h / 2, .006), (w, h, .012), .003); [cb(r, (s * (w / 2 - .012), y0 + h / 2, dep / 2), (.024, h, dep), .006) for s in (-1, 1)]; cb(r, (0, y0 + .010, dep / 2), (w, .020, dep), .004); cb(r, (0, y0 + h - .012, dep / 2), (w, .024, dep), .005); cb(M["black"], (0, y0 + h / 2, dep - .030), (w - .05, h - .045, .010), .001); y = y0 + h - .030
        for i, e in enumerate(hs):
            Y = y - e / 2; o = .17 if i == open_ else 0; z = dep + .004 + o; cb(r, (0, Y, z), (w - .060, e - .007, .020), .004); L = w - .085; g = new()
            sec = [(0, 0), (.013, .001), (.0175, -.004), (.0175, -.011), (.0145, -.013), (.0135, -.006), (0, -.005)]; extrude(g["chrome"], [sec], -L / 2, L / 2); at_(M, g, (0, Y + e / 2 - .012, z + .010), [[0, 0, 1], [0, 1, 0], [1, 0, 0]] @ np.diag([1, 1, 1]))
            [cb(M["black"], (s * L / 2, Y + e / 2 - .017, z + .018), (.010, .018, .020), .003) for s in (-1, 1)]; pic(M["labels"], -L / 2 + .085, Y + e / 2 - .034, .11, .017, z + .0106, uv(2048, 1060 + (i % 3) * 325, 1700, 1370 + (i % 3) * 325, 1750)) if e > .07 else None
            if o:
                [cb(M["dsteel"], (s * (w / 2 - .038), Y - .004, dep + o / 2 - .010), (.004, e - .022, o + .02), .001) for s in (-1, 1)]; cb(M["black"], (0, Y - .006, dep + o / 2 - .010), (w - .08, .012, o + .02), .001); yy = Y + .002
                for row, (n, rad) in enumerate(((13, .0155), (11, .0195), (9, .0240))):
                    for q in range(n): X = -.37 + q * (.74 / (n - 1)) * (1 if row else 1); zz = dep + .024 + row * .050; turned(M["chrome"], (X, yy, zz), 1, [(rad * .92, 0), (rad, .003), (rad, .024), (rad * .9, .027), (rad * .66, .027), (rad * .60, .010), (.001, .010)], flat=True, k=12)
            y -= e
    unit(.155, .70, .47, W, (.070, .070, .100, .130, .140, .140)); unit(.875, .42, .41, W - .05, (.060, .060, .080, .080, .090), 1)
    cb(M["black"], (0, .860, .235), (W - .01, .012, .455), .003); cb(M["dsteel"], (0, .146, .235), (W - .02, .022, .45), .004)
    for x in (-.40, .40):                        # castors
        for z in (.075, .395): cb(M["dsteel"], (x, .130, z), (.085, .012, .085), .002); [cb(M["dsteel"], (x + s * .022, .088, z + .010), (.005, .086, .050), .002) for s in (-1, 1)]; T = new(); turned(T["rubber"], (0, -.016, 0), 1, [(.030, 0), (.052, 0), (.060, .006), (.060, .026), (.052, .032), (.030, .032)], k=30); turned(T["chrome"], (0, -.0165, 0), 1, [(.001, 0), (.031, 0), (.031, .033), (.001, .033)], flat=True, k=20); at_(M, T, (x, .060, z + .014), [[0, 1, 0], [-1, 0, 0], [0, 0, 1]])
    x = W / 2; tube(M["chrome"], [(x, .74, .10), (x + .040, .74, .10), (x + .048, .74, .112), (x + .048, .74, .360), (x + .040, .74, .372), (x, .74, .372)], .010, k=12); [dome(M["black"], (x, .74, z), (1, 0, 0), .020, .008, n=4, k=16) for z in (.10, .372)]
    for y, z in ((.826, .4805), (1.272, .4205)): dome(M["chrome"], (.400, y, z - .010), O3, .0095, .006, n=4, k=18); cb(M["black"], (.400, y, z - .0036), (.0016, .009, .001), .0003)
    pic(M["labels"], -.02, 1.283, .20, .019, .4108, uv(2048, 1060, 1840, 2020, 1930)); y = 1.297      # on the lid: a tray, a torch and a roll of tape
    cb(M["black"], (-.20, y + .008, .20), (.40, .016, .24), .006); T = new(); turned(T["dsteel"], (0, 0, 0), 1, [(.001, 0), (.0150, .001), (.0160, .006), (.0160, .115), (.0230, .140), (.0235, .165), (.0200, .167), (.0190, .158), (.001, .150)], lambda a, v: -.0007 * (.5 + .5 * cos(a * 14)) * (.15 < v < .5), k=40); at_(M, T, (-.32, y + .040, .22), np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])); turned(M["yellow"], (.24, y, .19), 1, [(.034, 0), (.052, 0), (.052, .024), (.034, .024), (.034, 0)], flat=True, k=30); spanner(T2 := new(), 0, 0, .19); at_(M, T2, (-.15, y - .004, .26), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float))
    return out(M)
def vice(M, x, z, y):
    """A bench vice, its jaws to the front."""
    T = new(); b = T["blue"]; c = T["chrome"]; d = T["dsteel"]; turned(b, (0, 0, 0), 1, [(.086, 0), (.088, .001), (.088, .010), (.078, .014), (.056, .026), (.040, .034), (.001, .035)], k=36, n=2); [turned(c, (s * .068, .010, q * .035), 1, [(.0095, 0), (.0095, .008), (.001, .010)], flat=True, k=6) for s in (-1, 1) for q in (-1, 1)]
    loops = lambda s: [[(a, b_) for a, b_ in ((-.055, .030), (.030, .030), (.036, .075), (.036, .148), (-.004, .148), (-.012, .118), (-.050, .100), (-.066, .070))]]
    B = new(); extrude(B["blue"], loops(1), -.045, .045); extrude(B["blue"], [[(-a, b_) for a, b_ in loops(1)[0]]], -.045, .045); S = new(); body = new()["q"]; extrude(body, loops(1), -.045, .045); k = len(body.V); extrude(body, [[(-a, b_) for a, b_ in loops(1)[0]]], -.045, .045); body.V[k:] = [((-p[0], p[1], -p[2]), (-n[0], n[1], -n[2]), u) for p, n, u in body.V[k:]]
    dc.place(T, {"blue": body}, M=[[0, 0, 1], [0, 1, 0], [1, 0, 0]] @ np.diag([1, 1, -1]) if False else [[0, 0, -1], [0, 1, 0], [1, 0, 0]], t=(0, 0, 0)); cb(b, (0, .085, -.040), (.070, .060, .060), .014); turned(d, (0, .118, -.052), 1, [(.032, 0), (.032, .024), (.030, .028), (.001, .028)], k=26, flat=True)
    cb(b, (0, .066, .100), (.052, .040, .170), .006); cb(b, (0, .098, .096), (.090, .092, .040), .010); cb(b, (0, .128, .080), (.120, .038, .030), .006); [cb(d, (0, .1385, q), (.122, .022, .009), .0015) for q in (.0405, .0605)]
    Z = new(); turned(Z["chrome"], (0, 0, 0), 1, [(.010, 0), (.010, .030), (.019, .032), (.020, .040), (.020, .060), (.017, .066), (.001, .067)], k=22, flat=True); at_(T, Z, (0, .066, .183), UP2OUT); tube(c, [(-.095, .035, .234), (.075, .104, .234)], .0065, k=12); [ball(c, p, .0115) for p in ((-.095, .035, .234), (.075, .104, .234))]
    at_(M, T, (x, y, z), yaw(-.18))
def workbench():
    M = new(); g = M["green"]; W, D = 2.10, .68; flat_top(M["bench"], -W / 2, W / 2, 0, D, .835, .905); y = .905
    for x in (-.97, .97):
        for z in (.065, D - .075): cb(g, (x, .42, z), (.075, .83, .075), .005); cb(M["black"], (x, .006, z), (.100, .012, .100), .002); [dome(M["dsteel"], (x + a, .765 + b, D - .0375 + .0002), O3, .009, .006, n=4, k=6) for a in (-.018, .018) for b in (-.03, .03)] if z > .3 else None
        cb(g, (x, .775, D / 2), (.050, .100, D - .20), .004); cb(g, (x, .210, D / 2), (.050, .060, D - .20), .004)
    for z in (.065, D - .075): cb(g, (0, .775, z), (1.87, .105, .045), .004); cb(g, (0, .210, z), (1.87, .060, .045), .004)
    flat_top(M["bench"], -.95, .95, .05, D - .06, .240, .262); cb(M["dsteel"], (0, y + .050, .010), (W, .10, .020), .003)
    x = .55; cb(g, (x, .685, D - .235), (.58, .125, .40), .004); cb(M["red"], (x, .690, D - .030), (.55, .115, .018), .004); tube(M["chrome"], [(x - .10, .700, D - .022), (x - .10, .700, D + .012), (x + .10, .700, D + .012), (x + .10, .700, D - .022)], .0065, k=12)
    vice(M, -.72, D - .17, y - .001)
    # a tool box, an oil can, a mug, a rag and a half-stripped bearing
    T = new(); b = T["red"]; cb(b, (0, .060, 0), (.44, .120, .20), .010); extrude(T["e"], [[(-.10, 0), (.10, 0), (.10, .018), (.045, .062), (-.045, .062), (-.10, .018)]], -.215, .215); lid = T.pop("e"); dc.place(T, {"red": lid}, M=[[0, 0, 1], [0, 1, 0], [-1, 0, 0]], t=(0, .124, 0))
    [cb(b, (s * .2165, .150, 0), (.006, .060, .10), .002) for s in (-1, 1)]; cb(T["black"], (0, .1225, .001), (.442, .004, .2015), .001); [(cb(T["chrome"], (s * .13, .118, .1025), (.034, .044, .006), .002), cb(T["chrome"], (s * .13, .132, .108), (.026, .014, .006), .002)) for s in (-1, 1)]; tube(T["chrome"], [(-.085, .186, 0), (-.085, .214, 0), (-.070, .222, 0), (.070, .222, 0), (.085, .214, 0), (.085, .186, 0)], .0055, k=10); tapered(T["black"], [(-.055, .222, 0), (0, .224, 0), (.055, .222, 0)], [.0105, .0125, .0105], 14)
    at_(M, T, (.42, y, .30), yaw(.10)); turned(M["dsteel"], (.82, y, .36), 1, [(.001, 0), (.040, 0), (.043, .004), (.043, .055), (.036, .070), (.014, .092), (.010, .100)], k=28, n=2); tapered(M["dsteel"], [(.82, y + .098, .36), (.82, y + .150, .37), (.86, y + .215, .42)], [.008, .005, .0024], 10); tube(M["dsteel"], [(.782, y + .062, .345), (.748, y + .070, .335), (.744, y + .035, .333), (.779, y + .018, .344)], .0045, k=8)
    mug(M, -.36, y, .20, 2.2); q = new(); extrude(q["chrome"], [ring(0, 0, .052, 40), ring(0, 0, .042, 40)], 0, .024); extrude(q["chrome"], [ring(0, 0, .031, 36), ring(0, 0, .022, 36)], 0, .024); [ball(q["dsteel"], (.0365 * cos(t), .0365 * sin(t), .013), .0062) for t in np.linspace(0, 2 * pi, 12)[:-1]]; at_(M, q, (-.12, y, .42), [[1, 0, 0], [0, 0, 1], [0, -1, 0]]); spanner(S := new(), 0, 0, .24); at_(M, S, (.08, y - .018, .47), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float) @ np.eye(3))
    # under it: a crate and two cans
    cb(M["black"], (-.45, .345, .30), (.52, .165, .36), .010); cb(M["dsteel"], (-.45, .400, .4815), (.22, .036, .003), .001); cb(M["black"], (-.45, .400, .4825), (.16, .020, .003), .001)
    for a, c in ((.18, "yellow"), (.40, "gripBlue"), (.60, "gripRed")): turned(M[c], (a, .262, .32), 1, [(.001, 0), (.082, 0), (.085, .004), (.085, .150), (.082, .154)], flat=True, k=32); turned(M["chrome"], (a, .262, .32), 1, [(.0865, .148), (.0875, .154), (.0865, .160), (.078, .160), (.076, .154), (.001, .154)], flat=True, k=32); pic(M["labels"], a, .262 + .078, .085, .070, .4058, uv(2048, 20 + (0 if c == "yellow" else 340), 1130, 340 + (0 if c == "yellow" else 340), 1390))
    return out(M)
PW, PH, PY = 2.10, 1.00, 1.62; DARK = []         # the tool wall; DARK: the outlines painted behind the tools, for the picture
TOOLS = dict(spanners=[(-.945 + i * .112, .22, .33 - .026 * i) for i in range(8)], drivers=[(.02 + i * .062, .38, .17 - .014 * i) for i in range(6)], hammers=[(.52, .36, .31, 1.15), (.68, .36, .28, 1.0), (.83, .36, .25, .85)], pliers=[(.53, -.09), (.64, -.09), (.75, -.09)], saw=(.18, .06))
def toolwall():
    M = new(); cb(M["dsteel"], (0, PY, .006), (PW, PH, .012), .003); pic(M["panel"], 0, PY, PW - .020, PH - .020, .0126); t = .022
    for cx, cy, sx, sy in ((0, PH / 2, PW + t, t), (0, -PH / 2, PW + t, t), (-PW / 2, 0, t, PH - t), (PW / 2, 0, t, PH - t)): cb(M["green"], (cx, PY + cy, .014), (sx, sy, .028), .004)
    peg = lambda x, y, z=.045: (tube(M["chrome"], [(x, y, .012), (x, y, z), (x, y + .012, z + .006)], .0026, k=8))
    for x, y, L in TOOLS["spanners"]: spanner(M, x, PY + y, L); peg(x, PY + y + L / 2 - .118 * L - .004 + .045 * L, .040)
    for i, (x, y, L) in enumerate(TOOLS["drivers"]): screwdriver(M, x, PY + y, L, ("gripRed", "yellow", "gripBlue")[i % 3])
    cb(M["dsteel"], (.175, PY + .272, .020), (.40, .030, .016), .002); [tube(M["dsteel"], [(x + a, PY + .268, .020), (x + a, PY + .268, .054), (x + a * .3, PY + .268, .056)], .0028, k=6) for x, y, L in TOOLS["drivers"] for a in (-.016, .016)]
    for x, y, L, s in TOOLS["hammers"]: hammer(M, x, PY + y, L, s); [peg(x + a * .022, PY + y - .016 * s, .056) for a in (-1, 1)]
    for (x, y), c in zip(TOOLS["pliers"], ("gripRed", "gripBlue", "black")): pliers(M, x, PY + y, c); peg(x, PY + y - .050, .044)
    x, y = TOOLS["saw"]; hacksaw(M, x, PY + y); [peg(x + a, PY + y + .005, .042) for a in (-.08, .09)]
    cb(M["dsteel"], (-.30, PY - .245, .020), (1.42, .026, .010), .002); [bin_(M, -.925 + i * .178, PY - .345, .164, ("gripBlue", "gripRed", "yellow")[i % 3], i) for i in range(8)]
    r = random.Random(2); X, Y = .80, PY - .315; P = [(X + (.105 + .010 * sin(i * .37) + .006 * (i // 40)) * cos(i * 2 * pi / 40), Y + (.105 + .010 * sin(i * .37) + .006 * (i // 40)) * sin(i * 2 * pi / 40), .034 + .012 * (i // 40) + .004 * sin(i * .2)) for i in range(201)]; P += [(X + .150, Y - .055, .10), (X + .148, Y - .125, .085), (X + .143, Y - .175, .070)]; tube(M["orange"], P, .0062, k=10); cb(M["black"], (X, Y + .096, .050), (.055, .024, .082), .006); e = P[-1]; turned(M["brass"], (e[0], e[1] - .050, e[2]), 1, [(.0040, 0), (.0070, .003), (.0070, .018), (.0105, .021), (.0105, .038), (.0080, .042), (.0080, .054)], flat=True, k=16)
    return out(M)
def drum(M, x, z, y0, row):
    r, h = .286, .880; prof = [(r - .020, .004), (r + .004, .002), (r + .008, .010), (r + .003, .018), (r, .030)] + [q for c in (.300, .585) for q in ((r, c - .028), (r + .004, c - .018), (r + .011, c - .006), (r + .011, c + .006), (r + .004, c + .018), (r, c + .028))] + [(r, h - .030), (r + .003, h - .018), (r + .008, h - .010), (r + .004, h - .001), (r - .008, h)]; a = np.linspace(0, 2 * pi, 73)
    P = [[(x + q * sin(t), y0 + y, z + q * cos(t)) for t in a] for q, y in prof]; U = [[((t / (2 * pi) + .5) % 1.0001 if False else t / (2 * pi) + .5, 1 - (row * .5 + .5 * (1 - y / h) * .996 + .001)) for t in a] for q, y in prof]
    grid(M["drums"], P[::-1], U[::-1]); m = M["blue" if row == 0 else "green"]; yt = y0 + h - .018; b = len(m.V); m.V += [((x, yt, z), (0, 1, 0), (0, 0))] + [((x + (r - .010) * sin(t), yt, z + (r - .010) * cos(t)), (0, 1, 0), (.5 * sin(t), .5 * cos(t))) for t in a]; m.T += [(b, b + 1 + i, b + 2 + i) for i in range(72)]
    b = len(m.V); m.V += [((x + (r - .009) * sin(t), y, z + (r - .009) * cos(t)), (-sin(t), 0, -cos(t)), (0, 0)) for y in (yt, y0 + h) for t in a]; m.T += [w for i in range(72) for w in ((b + i, b + i + 74, b + i + 1), (b + i, b + i + 73, b + i + 74))]
    turned(M["dsteel"], (x + .15, yt, z - .12), 1, [(.034, 0), (.034, .010), (.024, .012), (.022, .008), (.001, .008)], flat=True, k=24); return yt
def pump(M, x, y, z):
    """A rotary hand pump on the drum's bung, with a hose that hangs in a can."""
    d, s = M["iron"], M["chrome"]; turned(M["black"], (x, y, z), 1, [(.040, 0), (.040, .022), (.026, .028)], flat=True, k=26); cyl(s, x, y, y + .20, z, .018, 20); T = new(); turned(T["iron"], (0, -.036, 0), 1, [(.001, 0), (.058, 0), (.068, .006), (.068, .060), (.058, .068), (.026, .070), (.022, .084), (.001, .084)], k=36, n=2); at_(M, T, (x, y + .235, z), UP2OUT); [turned(s, (0, 0, 0), 1, [(.001, 0)] * 3, flat=True, k=6) for _ in ()]
    cb(s, (x + .045, y + .275, z + .056), (.022, .012, .010), .002); tube(s, [(x, y + .235, z + .052), (x + .070, y + .305, z + .054), (x + .095, y + .330, z + .056)], .0075, k=12); T = new(); turned(T["black"], (0, 0, 0), 1, [(.001, 0), (.013, .002), (.016, .030), (.014, .080), (.009, .092), (.001, .094)], k=20, n=2); at_(M, T, (x + .093, y + .328, z + .058), UP2OUT)
    tube(s, [(x - .060, y + .235, z), (x - .100, y + .235, z), (x - .112, y + .228, z + .004)], .014, k=14); tapered(M["rubber"], [(x - .108, y + .230, z), (x - .165, y + .215, z + .05), (x - .185, y + .02, z + .22), (x - .165, y - .20, z + .262), (x - .150, y - .34, z + .268)], [.0125] * 5, 14); tube(s, [(x - .150, y - .335, z + .268), (x - .147, y - .420, z + .270), (x - .140, y - .465, z + .285)], .0095, k=12)
def oilstore():
    """Two drums on a spill pallet, with pumps."""
    M = new(); y = M["yellow"]; W, D = 1.36, .80; t = .035
    for cx, cz, sx, sz in ((0, t / 2 + .02, W, t), (0, D - t / 2 + .02, W, t), (-W / 2 + t / 2, D / 2 + .02, t, D), (W / 2 - t / 2, D / 2 + .02, t, D)): cb(y, (cx, .100, cz), (sx, .145, sz), .010)
    cb(M["black"], (0, .034, D / 2 + .02), (W - .02, .014, D - .02), .002); [cb(y, (x, .022, D / 2 + .02), (.10, .044, D - .06), .004) for x in (-.55, 0, .55)]; Z0, Z1 = .055, D - .015
    for x in np.linspace(-.62, .62, 32): cb(M["dsteel"], (float(x), .158, (Z0 + Z1) / 2), (.006, .024, Z1 - Z0), .001)
    for z in np.linspace(.09, D - .05, 6): cb(M["dsteel"], (0, .156, float(z)), (W - .08, .012, .006), .001)
    for i, x in enumerate((-.325, .325)): yt = drum(M, x, .40, .171, i); pump(M, x - .05, yt, .47)
    turned(M["dsteel"], (.0, .171, .735), 1, [(.001, 0), (.055, 0), (.060, .004), (.074, .110), (.077, .112), (.075, .114), (.071, .110), (.058, .010), (.001, .010)], flat=True, k=30); tube(M["dsteel"], [(-.075, .283, .735), (-.055, .345, .735), (0, .368, .735), (.055, .345, .735), (.075, .283, .735)], .0028, k=8); pic(M["labels"], .10, .100, .46, .060, D + .0202, uv(2048, 1060, 1500, 2020, 1625)); return out(M)
def carton(M, x, y, z, w, h, d, k, a=0):
    T = new(); m = T["labels"]; kr = uv(2048, 1100, 700, 1500, 1100)
    b = len(m.V); cb(m, (0, h / 2, 0), (w, h, d), .002, uvs=1.0); m.V[b:] = [(p, n, (kr[0] + (kr[2] - kr[0]) * (.5 + .9 * (p[0] / w if abs(n[0]) < .7 else p[2] / d)), kr[1] + (kr[3] - kr[1]) * (.5 + .9 * (p[1] / h - .5 if abs(n[1]) < .7 else p[2] / d)))) for p, n, u in m.V[b:]]
    pic(m, 0, h / 2, w * .86, h * .72, d / 2 + .0008, uv(2048, *((20, 700, 540, 1080), (560, 700, 1080, 1080))[k])); T2 = new(); at_(M, T, (x, y, z), yaw(a))
def counter():
    """The parts counter: a panelled front, a walnut top, a screen with the live stores, a bell and some boxes."""
    M = new(); g = M["green"]; W, D = 1.90, .66; cb(M["black"], (0, .045, D / 2 - .02), (W - .08, .09, D - .10), .003); cb(g, (0, .53, D / 2), (W - .04, .88, D - .06), .006); walls.wood(M["walnut"], (0, .995, D / 2), (W + .06, .050, D + .06), .012); cb(M["walnut"], (0, .955, D - .024), (W, .030, .022), .006); cb(M["walnut"], (0, .115, D - .024), (W - .02, .060, .022), .006); F = D - .030
    for i in range(4): x = (i - 1.5) * .455; [cb(g, (x + s * .202, .535, F + .008), (.050, .76, .018), .004) for s in (-1, 1)]; [cb(g, (x, .535 + s * .355, F + .008), (.356, .050, .018), .004) for s in (-1, 1)]; tube(g, [(x - .176, .207, F + .004), (x + .176, .207, F + .004), (x + .176, .863, F + .004), (x - .176, .863, F + .004), (x - .176, .207, F + .004)], .008, k=8)
    cb(M["walnut"], (0, .60, F + .030), (1.06, .205, .022), .006); pic(M["labels"], 0, .60, 1.02, .17, F + .0418, uv(2048, 20, 20, 2028, 355)); y = 1.020
    cb(M["black"], (.18, y + .285, .30), (.700, .440, .030), .008); cb(M["black"], (.18, y + .285, .282), (.40, .26, .030), .012); pic(M["screen"], .18, y + .290, .656, .410, .3158); cb(M["dsteel"], (.18, y + .060, .275), (.070, .110, .018), .004); cb(M["dsteel"], (.18, y + .006, .285), (.26, .012, .18), .005)
    carton(M, -.66, y, .24, .30, .20, .24, 0, .06); carton(M, -.64, y + .20, .23, .24, .15, .19, 1, -.10); carton(M, -.38, y, .22, .19, .13, .16, 1, .12)
    turned(M["black"], (.76, y, .46), 1, [(.001, 0), (.044, 0), (.044, .010), (.040, .013), (.001, .013)], flat=True, k=30); turned(M["brass"], (.76, y + .015, .46), 1, [(.040, 0), (.041, .003), (.038, .017), (.027, .030), (.010, .035), (.001, .0355)], k=40, n=2); turned(M["brass"], (.76, y + .050, .46), 1, [(.0035, 0), (.0035, .006), (.0085, .008), (.0085, .012), (.001, .014)], flat=True, k=18)
    cb(M["gripBlue"], (.70, y + .012, .20), (.23, .024, .30), .003); cb(M["white"], (.703, y + .012, .20), (.222, .018, .294), .001); T = new(); pic(T["labels"], 0, 0, .19, .25, 0, uv(2048, 1540, 700, 1960, 1250)); at_(M, T, (.70, y + .0248, .20), [[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    T = new(); pic(T["labels"], 0, 0, .17, .22, 0, uv(2048, 700, 1130, 1040, 1480)); at_(M, T, (-.22, y + .003, .47), yaw(.2) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])); cb(M["dsteel"], (-.22, y + .0012, .47), (.02, .002, .02), .0005); tube(M["gripBlue"], [(-.115, y + .006, .42), (-.075, y + .006, .53)], .0042, k=10)
    return out(M)
# ---------- certificates ----------
CERTW, CERTH = .430, .304; CERTS = [((i % 3 - 1) * .560, 1.86 - (i // 3) * .430) for i in range(6)]; CZ = .0150
def certificates():
    M = new(); papers = []
    for i, (x, y) in enumerate(CERTS):
        M2 = new(); frame(M2, "walnut", x, y, CERTW, CERTH, t=.034, z=.014, d=.028); frame(M2, "brass", x, y, CERTW - .008, CERTH - .008, t=.005, z=.0145, d=.008); at_(M, M2, (0, 0, 0)); cb(M["black"], (x, y, .004), (CERTW + .02, CERTH + .02, .008), .001); pic(M["paper"], x, y, CERTW, CERTH, .0100, uv(2048, 0, 1450, 846, 2048)); m = new()["p"]; pic(m, x, y, CERTW - .008, CERTH - .008, .0120, uv(2048, 0, 0, 2048, 1448)); papers.append((f"paper{i + 1}", m, "paper"))
    parts, _ = out(M); return parts, {"papers": papers}
# ---------- darts ----------
DX, DY = 0, 1.73
def darts():
    M = new(); w = M["walnut"]; g = M["games"]
    cb(w, (0, DY, .010), (.64, .92, .020), .004); [cb(w, (s * .322, DY, .045), (.024, .94, .090), .005) for s in (-1, 1)]; [cb(w, (0, DY + s * .462, .045), (.668, .024, .090), .005) for s in (-1, 1)]
    turned(T := new()["r"], (0, .020, 0), 1, [(.2256, 0), (.2256, .036), (.2235, .040), (.215, .0405)], flat=True, k=72); dc.place(M, {"black": T}, M=UP2OUT, t=(0, DY, 0)); zf = .0602; a = np.linspace(0, 2 * pi, 73); b = len(g.V); c = 700; g.V += [((0, DY, zf), O3, (c / 2048, 1 - c / 2048))] + [((.2250 * cos(t), DY + .2250 * sin(t), zf), O3, ((c + 690 * cos(t)) / 2048, 1 - (c - 690 * sin(t)) / 2048)) for t in a]; g.T += [(b, b + 1 + i, b + 2 + i) for i in range(72)]
    k = .2250 / 690; W_ = M["wire"]
    for r in (525, 497, 330, 302, 50, 22): tube(W_, [(r * k * cos(t), DY + r * k * sin(t), zf + .001) for t in a], .0009, k=5)
    for i in range(20): t = math.radians(i * 18 + 9); tube(W_, [(50 * k * cos(t), DY + 50 * k * sin(t), zf + .0012), (540 * k * cos(t), DY + 540 * k * sin(t), zf + .0012)], .0009, k=5)
    for s in (-1, 1):
        x = s * .560; cb(w, (x, DY, .016), (.440, .940, .032), .006); q = new(); frame(q, "walnut", x, DY, .368, .816, t=.020, z=.034, d=.012); at_(M, q, (0, 0, 0)); pic(g, x, DY, .368, .816, .0328, uv(2048, *((1424, 0, 1884, 1020) if s < 0 else (1424, 1024, 1884, 2044)))); [T.V.clear() for T in ()]
        for yy in (-.30, .30): cyl(M["brass"], s * .338, DY + yy - .035, DY + yy + .035, .062, .006, 14)
        cb(w, (x, DY - .432, .050), (.30, .012, .040), .003); [tube(M["white"], [(x - .06 + i * .07, DY - .421, .052), (x - .02 + i * .07, DY - .421, .056)], .0045, k=10) for i in range(2)]; cb(M["black"], (x + .095, DY - .417, .054), (.070, .020, .028), .003)
    def dart(x, y, col, tx=0, ty=0):
        T = new(); turned(T["chrome"], (0, 0, 0), 1, [(.0003, -.004), (.0011, .010), (.0011, .026)], flat=True, k=8); turned(T["brass"], (0, .024, 0), 1, [(.0012, 0), (.0034, .003), (.0036, .046), (.0024, .050)], lambda a, v: .0004 * (sin(v * 120) > 0), k=14, n=8); turned(T["black"], (0, .072, 0), 1, [(.0022, 0), (.0018, .030), (.0014, .042)], flat=True, k=10); e = T[col]
        for q in range(4): c_, s_ = cos(q * pi / 2 + .5), sin(q * pi / 2 + .5); P = [(0, .100), (.017, .114), (.017, .140), (0, .148)]; n = (-s_, 0, c_); pts = [(r * c_, h, r * s_) for r, h in P]; dc.quad(e, pts, [(0, 0)] * 4, n); dc.quad(e, pts, [(0, 0)] * 4, tuple(-v for v in n))
        Rx = np.array([[1, 0, 0], [0, cos(tx), -sin(tx)], [0, sin(tx), cos(tx)]]) @ yaw(ty); at_(M, T, (x, DY + y, zf + .001), Rx @ np.array(UP2OUT))
    dart(.004, .1035, "gripRed", -.10, .04); dart(-.012, .1010, "gripRed", -.06, -.05); dart(.052, -.020, "gripBlue", -.12, .06); return out(M)
# ---------- jukebox ----------
JW, JD, YC = .43, .50, 1.13                      # half its width, depth and where the round top starts
def arch_path(r, y0, k=40): return [(-r, y0), (-r, (y0 + YC) / 2), (-r, YC)] + [(-r * cos(t), YC + r * sin(t)) for t in np.linspace(0, pi, k + 1)[1:-1]] + [(r, YC), (r, (y0 + YC) / 2), (r, y0)]
def sweep(m, r, y0, z, w, h, uvx=None, k=9):
    """A half-round moulding, w wide and h proud, up one side, over the top and down the other."""
    P = np.array(arch_path(r, y0)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); N *= np.sign((N * (P - (0, YC - .4))).sum(1))[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L /= L[-1]; a = np.linspace(0, pi, k)
    rows = [[(p[0] - n[0] * cos(t) * w / 2, p[1] - n[1] * cos(t) * w / 2, z + h * sin(t)) for t in a] for p, n in zip(P, N)]; u0, u1 = uvx or (0, 0); U = [[(u0 + (u1 - u0) * t / pi, l) for t in a] for l in L]; b = len(m.V); grid(m, rows, U)
    if sum(n[2] for _, n, _ in m.V[b:]) < 0: raise ValueError("inside out")
def jukebox():
    M = new(); w = M["walnut"]; g = M["chrome"]; cb(w, (0, .055, JD / 2 + .01), (2 * JW + .08, .11, JD + .06), .014); cb(w, (0, .135, JD / 2 + .005), (2 * JW + .04, .050, JD + .03), .012); y0 = .16
    P = arch_path(JW, y0); L = 0                 # the case: sides and top, back and front
    for (a, b), (c, d) in zip(P, P[1:]):
        n0, n1 = [np.array(((x / JW) if y > YC - 1e-6 else np.sign(x), max(0, y - YC) / JW, 0)) for x, y in ((a, b), (c, d))]; k = len(w.V); e = math.hypot(c - a, d - b)
        w.V += [((a, b, 0), tuple(n0), (0, L)), ((a, b, JD), tuple(n0), (JD * 2, L)), ((c, d, JD), tuple(n1), (JD * 2, L + e * 2)), ((c, d, 0), tuple(n1), (0, L + e * 2))]; L += e * 2; q = np.cross((0, 0, 1), (c - a, d - b, 0)); w.T += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if q @ n0 > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    T = new(); extrude(T["q"], [arch_path(JW, y0)], -.001, 0); m = T["q"]; m.V = [(p, n, (p[1] * 2, p[0] * 2)) for p, n, u in m.V]; dc.place(M, {"walnut": m}, M=[[-1, 0, 0], [0, 1, 0], [0, 0, -1]])
    r2 = .245; fr = new()["q"]; hole = [(-r2, .930), (r2, .930)] + [(r2 * cos(t), YC + .02 + r2 * sin(t)) for t in np.linspace(0, pi, 33)]; low = [(-.255, .255), (.255, .255), (.255, .735), (-.255, .735)]; extrude(fr, [arch_path(JW, y0), hole, low], JD - .02, JD); fr.V = [(p, n, (p[1] * 2, p[0] * 2)) for p, n, u in fr.V]; dc.place(M, {"walnut": fr})
    lit, dim = [[] for _ in range(4)], []        # glowing tubes, four pictures that take turns; dim ones for when it is off
    bands = [(.385, .062, .034, 0), (.320, .046, .030, 1), (.275, .030, .024, 2)]
    for q in range(4):
        m = new()["g"]
        for r, wd, h, c in bands: sweep(m, r, .215 if c == 0 else .905, JD, wd, h, ((q * 256 + c * 85 + 4) / 1024, (q * 256 + c * 85 + 81) / 1024))
        lit[q] = (f"tubes{q + 1}", m, "glow")
    m = new()["g"]; [sweep(m, r, .215 if c == 0 else .905, JD, wd, h, ((c * 85 + 4) / 1024, (c * 85 + 81) / 1024)) for r, wd, h, c in bands]; dim = [("tubesOff", m, "dim")]
    for r in (.4200, .3505, .2945, .2560): sweep(g, r, .200 if r > .33 else .900, JD, .007, .040 if r > .33 else .030, k=7)
    # behind the window: the records, the turntable and the arm
    z0 = .16; cb(M["inside"], (0, 1.15, z0 - .01), (.56, .56, .010), .001); cb(M["black"], (0, .925, .32), (.56, .010, .34), .001); [cb(M["black"], (s * .262, 1.10, .32), (.006, .40, .34), .001) for s in (-1, 1)]
    for i in range(19):
        x = -.205 + i * .0125; T = new(); turned(T["vinyl"], (0, 0, 0), 1, [(.001, 0), (.088, 0), (.0885, .0008), (.088, .0016), (.001, .0016)], flat=True, k=32); dc.place(M, T, M=[[0, 1, 0], [-1, 0, 0], [0, 0, 1]], t=(x, 1.215, .27)); q = new()["l"]; b = len(q.V); q.V += [((0, 0, 0), (0, 1, 0), (1212 / 2048, 1 - 1788 / 2048))] + [((.032 * cos(t), 0, .032 * sin(t)), (0, 1, 0), ((1212 + 184 * cos(t)) / 2048, 1 - (1788 + 184 * sin(t)) / 2048)) for t in np.linspace(0, 2 * pi, 21)]; q.T += [(b, b + 2 + j, b + 1 + j) for j in range(20)]; dc.place(M, {"games": q}, M=[[0, 1, 0], [-1, 0, 0], [0, 0, 1]], t=(x + .0018, 1.215, .27))
    cb(g, (-.09, 1.128, .27), (.26, .010, .05), .003); T = new(); turned(T["vinyl"], (0, 0, 0), 1, [(.001, 0), (.100, 0), (.1005, .001), (.100, .002), (.001, .002)], lambda a, v: 0, flat=True, k=48); turned(T["dsteel"], (0, -.022, 0), 1, [(.001, 0), (.085, 0), (.090, .006), (.090, .018), (.001, .018)], flat=True, k=40); q = T["games"]; q.V += [((0, .0026, 0), (0, 1, 0), (1212 / 2048, 1 - 1788 / 2048))] + [((.036 * cos(t), .0026, .036 * sin(t)), (0, 1, 0), ((1212 + 184 * cos(t)) / 2048, 1 - (1788 + 184 * sin(t)) / 2048)) for t in np.linspace(0, 2 * pi, 29)]; q.T += [(0, 2 + j, 1 + j) for j in range(28)]; c, s = cos(.55), sin(.55); at_(M, T, (.125, 1.075, .335), [[1, 0, 0], [0, c, -s], [0, s, c]])
    tube(g, [(.215, 1.04, .26), (.215, 1.135, .27), (.200, 1.142, .30), (.160, 1.086, .370)], .0050, k=10); cb(M["cream"], (.158, 1.083, .374), (.016, .012, .030), .003); turned(g, (.215, .935, .26), 1, [(.024, 0), (.024, .09), (.014, .105)], flat=True, k=20)
    pic(M["games"], 0, .990, .470, .118, JD - .045, uv(2048, 0, 1424, 1000, 1676)); cb(g, (0, .927, JD - .040), (.49, .008, .012), .002); cb(g, (0, 1.052, JD - .040), (.49, .006, .010), .002)
    # the keys, the coin slot, the grille
    cb(g, (0, .862, JD + .030), (.560, .050, .070), .012); T = new()
    for i in range(12): x = -.231 + i * .042; cb(M["gripRed" if i % 2 else "cream"], (x, .888, JD + .034), (.034, .014, .040), .004)
    cb(g, (.0, .800, JD + .004), (.200, .046, .010), .004); cb(M["black"], (0, .802, JD + .0095), (.030, .0035, .002), .0005); dome(g, (.060, .800, JD + .009), O3, .0095, .008, n=4, k=18); dome(M["gripRed"], (-.060, .800, JD + .009), O3, .0095, .006, n=4, k=18)
    cb(M["cloth"] if False else M["black"], (0, .495, JD - .030), (.52, .49, .010), .001); [tube(M["dsteel"], [(-.25, y, JD - .023), (.25, y, JD - .023)], .0016, k=4) for y in np.linspace(.262, .728, 44)]
    for i in range(5): x = (i - 2) * .098; tapered(g, [(x * 1.02, .240, JD + .006), (x * 1.02, .40, JD + .022), (x * .80, .60, JD + .024), (x * .30, .752, JD + .008)], [.0085, .0105, .0095, .0065], 12)
    q = new(); frame(q, "chrome", 0, .495, .508, .478, t=.016, z=JD + .004, d=.018); at_(M, q, (0, 0, 0)); T = new(); turned(T["chrome"], (0, 0, 0), 1, [(.052, 0), (.050, .010), (.040, .016), (.001, .018)], k=40, n=2); at_(M, T, (0, .56, JD + .020), UP2OUT); T = new(); turned(T["gripRed"], (0, 0, 0), 1, [(.034, 0), (.030, .005), (.001, .007)], k=32, n=2); at_(M, T, (0, .56, JD + .035), UP2OUT)
    parts, _ = out(M); return parts, {"lit": lit, "unlit": dim}
# ---------- coffee cabinet with a kettle ----------
KET = (.315, .923, -.075); MUGS = [(-.01, .923, .125, .9), (.115, .923, .165, .4), (.255, .923, .185, .9)]; CUP = (-.215, .948, .156)
SPOUT = (KET[0] - .118 * cos(.5), KET[1] + .166, KET[2] + .118 * sin(.5) + .0)
def kettle(M, at, turn):
    T = new(); s = T["alu"]; k = T["black"]; turned(k, (0, 0, 0), 1, [(.001, 0), (.078, 0), (.084, .004), (.084, .016), (.079, .020)], flat=True, k=48); turned(s, (0, 0, 0), 1, [(.079, .020), (.084, .026), (.085, .050), (.080, .100), (.068, .142), (.054, .162), (.050, .166)], k=56, n=4); turned(k, (0, 0, 0), 1, [(.050, .164), (.051, .168), (.046, .171)], flat=True, k=48); turned(s, (0, 0, 0), 1, [(.047, .169), (.040, .177), (.020, .183), (.001, .184)], k=48, n=2); turned(k, (0, .182, 0), 1, [(.006, 0), (.006, .008), (.015, .014), (.017, .022), (.011, .030), (.001, .032)], k=28, n=2)
    tapered(s, [(.068, .068, 0), (.092, .092, 0), (.104, .130, 0), (.120, .166, 0)], [.020, .015, .0105, .0085], 18); tube(k, [(.117, .160, 0), (.1215, .1690, 0)], .0092, k=16)
    tapered(k, [(-.052, .158, 0), (-.095, .176, 0), (-.136, .150, 0), (-.138, .090, 0), (-.118, .052, 0), (-.080, .044, 0)], [.0095, .0115, .0120, .0120, .0110, .0090], 16); cb(k, (-.128, .056, 0), (.018, .012, .016), .003); turned(k, (0, .098, 0), 1, [(.0803, 0), (.0806, .002), (.0795, .006), (.0789, .007)], flat=True, k=48)
    at_(M, T, at, yaw(turn))
def station():
    M = new(); cab = M["cabinet"]; cb(cab, (0, .49, 0), (.90, .78, .56), .004); cb(M["black"], (0, .05, -.02), (.86, .10, .50), .002); walls.wood(M["timber"], (0, .90, .02), (.94, .045, .62), .006)
    for x, s in ((-.22, 1), (.22, -1)):
        cb(cab, (x, .49, .286), (.43, .74, .012), .002); [cb(cab, (x, yy, .294), (.434, .055, .020), .004) for yy in (.148, .832)]; [cb(cab, (xx, .49, .294), (.055, .63, .020), .004) for xx in (x - .19, x + .19)]; dome(M["brass"], (x + s * .16, .66, .304), O3, .016, .024, n=6, k=16)
    X = CUP[0]; r = M["machine"]; a = M["alu"]; k = M["black"]; cb(r, (X, 1.130, -.060), (.290, .400, .240), .022); cb(r, (X, 1.265, .060), (.290, .130, .200), .020); cb(r, (X, .950, .080), (.290, .052, .250), .012); cb(k, (X, 1.085, .064), (.240, .215, .010), .003); cb(a, (X, 1.268, .1605), (.250, .078, .006), .003)      # the machine: body, head, foot, panel
    for i in range(3): turned(q := new()["k"], (0, 0, 0), 1, [(.0125, 0), (.0125, .004), (.0105, .006), (.001, .006)], flat=True, k=24); dc.place(M, {"black" if i else "ceramic": q}, M=UP2OUT, t=(X - .085 + i * .034, 1.268, .1632))
    T = new(); turned(T["ceramic"], (0, 0, 0), 1, [(.026, 0), (.026, .003), (.001, .0032)], flat=True, k=36); turned(T["alu"], (0, 0, 0), 1, [(.0255, 0), (.0285, 0), (.0285, .005), (.0255, .005)], flat=True, k=36); at_(M, T, (X + .070, 1.268, .1632), UP2OUT); cb(M["straw"], (X + .076, 1.275, .1672), (.020, .0022, .0008), .0002)
    turned(a, (X, 1.150, .152), 1, [(.020, 0), (.033, .003), (.036, .010), (.036, .036), (.030, .052)], k=36, flat=True); tapered(k, [(X, 1.165, .180), (X, 1.163, .215), (X, 1.158, .262)], [.009, .0125, .0110], 16); dome(k, (X, 1.158, .262), O3, .0110, .006, n=4, k=16)
    for dx in (-.011, .011): tube(a, [(X, 1.150, .152), (X + dx * .7, 1.136, .154), (X + dx, 1.120, .156)], .0062, k=12)
    tube(a, [(X + .118, 1.205, .130), (X + .122, 1.150, .165), (X + .120, 1.040, .178)], .0045, k=12); tube(k, [(X + .1212, 1.120, .1695), (X + .1204, 1.080, .1735)], .0072, k=12); cb(a, (X, .944, .190), (.235, .010, .100), .003) if False else None
    cb(a, (X, .9765 - .0315, .150), (.225, .006, .120), .002); cup_y = CUP[1]; [cb(k, (X - .096 + i * .024, .9484, .150), (.012, .0006, .104), .0002) for i in range(9)]
    for i in range(5): cb(a, (X, 1.334, -.115 + i * .028), (.24, .008, .006), .002)
    for q, (cx, cz) in enumerate(((X - .070, -.070), (X + .010, -.085), (X + .085, -.065))): turned(M["ceramic"], (cx, 1.338, cz), 1, [(.020, 0), (.030, .020), (.033, .046), (.034, .048), (.032, .048), (.028, .020), (.001, .010)], k=30)
    for x, c in ((.015, "ceramic"), (.140, "navy")):
        turned(M[c], (x, .923, -.170), 1, [(.001, .002), (.050, 0), (.054, .006), (.055, .06), (.054, .118), (.046, .134), (.044, .142)], k=40); turned(M["timber"], (x, 1.064, -.170), 1, [(.047, 0), (.048, .003), (.048, .018), (.045, .022), (.001, .023)], flat=True, k=40); dome(M["timber"], (x, 1.086, -.170), (0, 1, 0), .012, .014, n=5, k=14)
    kettle(M, KET, pi + .5); [mug(M, *q) for q in MUGS]; mug(M, *CUP, -.6)
    order, _ = out(M); order.sort(key=lambda q: q[0] != "cabinet"); p = new()["c"]; [cyl(p, X + dx, cup_y + .075, 1.121, .156, .0021, 10) for dx in (-.011, .011)]; l = new()["l"]; dome(l, (X + .028, 1.268, .1632), O3, .0062, .004, n=4, k=18); return order, {"pour": [("coffeeRun", p, "coffee"), ("runLamp", l, "lamp")]}
def bench():
    """The bench with its tool wall, as one item."""
    a, b = workbench(), toolwall(); M = new(); [dc.place(M, {n: m}) for n, m in a[0] + b[0]]; return out(M)
ITEMS = {"toolChest": chest, "workBench": bench, "oilStore": oilstore, "partsCounter": counter, "certificateWall": certificates, "dartBoard": darts, "jukebox": jukebox, "coffeeStation": station}
# ---------- pictures ----------
def paint(rgb, seed, n=1024):
    """Shop enamel after some years: faint clouds, dust and hair-thin scratches. Repeats at its edges."""
    r = np.random.default_rng(seed); a = np.array(rgb, float)[None, None] * (1 + soft(n, 4, r) * .10 + soft(n, 24, r) * .07 + soft(n, 300, r) * .05)[:, :, None]; q = random.Random(seed); s = Image.new("L", (n, n)); d = ImageDraw.Draw(s)
    for _ in range(34): x, y, t, L = q.uniform(40, n - 40), q.uniform(40, n - 40), q.gauss(0, .5), q.uniform(8, 60); L = min(L, n - 20 - x, x - 20); d.line((x, y, x + L * cos(t), min(n - 5, max(5, y + L * sin(t)))), fill=q.randint(30, 90), width=1)
    k = np.asarray(s, float)[:, :, None] / 255; return Image.fromarray((a * (1 - k) + np.array((186, 184, 180)) * k).clip(0, 255).astype("uint8"))
def bench_art(n=2048):
    """Beech boards along x, one metre square, oiled, dented and stained."""
    r = np.random.default_rng(11); q = random.Random(11); a = np.zeros((n, n, 3)); y = 0; hs = [230, 256, 242, 268, 250, 262, 270, 270]
    for i, h in enumerate(hs):
        g = soft(n, 90, r, 5)[:h] * .30 + soft(n, 260, r, 9)[:h] * .24 + soft(n, 14, r, 3)[:h] * .22; c = np.array((176, 128, 78)) * q.uniform(.86, 1.08); a[y:y + h] = c * (1 + g)[:, :, None]; a[y:y + 4] *= .35; y += h
    a *= (1 + soft(n, 5, r) * .30)[:, :, None]; s = Image.new("L", (n, n)); d = ImageDraw.Draw(s)
    for _ in range(11): x, z, w = q.uniform(150, n - 150), q.uniform(150, n - 150), q.uniform(14, 80); d.ellipse((x - w, z - w * q.uniform(.6, 1), x + w, z + w * q.uniform(.6, 1)), fill=q.randint(30, 90))
    for _ in range(3): x, z = q.uniform(200, n - 200), q.uniform(200, n - 200); d.ellipse((x - 78, z - 78, x + 78, z + 78), outline=110, width=9)
    s = s.filter(ImageFilter.GaussianBlur(9)); k = np.asarray(s, float)[:, :, None] / 255 * (.75 + soft(n, 30, r)[:, :, None]); a = a * (1 - k) + np.array((44, 32, 22)) * k; s = Image.new("L", (n, n)); d = ImageDraw.Draw(s)
    for _ in range(170): x, z, t, L = q.uniform(60, n - 60), q.uniform(60, n - 60), q.uniform(0, pi), q.uniform(10, 50); d.line((x, z, x + L * cos(t), z + L * sin(t)), fill=q.randint(60, 170), width=q.choice((1, 2, 3)))
    k = np.asarray(s, float)[:, :, None] / 255; return Image.fromarray((a * (1 - k) + np.array((72, 48, 28)) * k).clip(0, 255).astype("uint8"))
def panel_art(n=2048):
    """The tool wall: punched steel with the outline of each tool painted on, so that a missing one shows."""
    w, h = PW - .02, PH - .02; r = np.random.default_rng(3); a = np.array((116, 124, 130), float) * (1 + soft(n, 5, r) * .14 + soft(n, 200, r) * .05)[:, :, None]; im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im); X = lambda x: (x + w / 2) / w * n; Y = lambda y: (h / 2 - y) / h * n; S = (232, 196, 60)
    for i in range(1, 82):
        for k in range(1, 39): x, y = X(-w / 2 + i * w / 82), Y(-h / 2 + k * h / 39); a, b = .0050 / w * n, .0050 / h * n; d.ellipse((x - a, y - b, x + a, y + b), fill=(34, 37, 40)); d.arc((x - a - 1, y - b - 1, x + a + 1, y + b + 1), 20, 160, fill=(164, 170, 174), width=1)
    def shape(pts, grow): c = np.mean(pts, 0); p = [(X(x), Y(y)) for x, y in pts]; d.line(p + [p[0]], fill=S, width=grow, joint="curve")
    for x, y, L in TOOLS["spanners"]:
        rr, jaw, (t, b) = spanner_loops(L * 1.05); e = .040 * L + .004; c = [(x + p[0] * 1.10, y + p[1]) for p in rr[0]]; shape(c, 6); shape([(x + p[0] * 1.10, y + p[1]) for p in jaw], 6); [d.line((X(x + s * e), Y(y + t), X(x + s * e), Y(y + b)), fill=S, width=5) for s in (-1, 1)]
    for x, y, L, s in TOOLS["hammers"]: shape([(x + a, y + b) for a, b in ((-.080 * s, .022 * s), (.065 * s, .022 * s), (.065 * s, -.022 * s), (.020, -.022 * s), (.020, -L - .006), (-.020, -L - .006), (-.020, -.022 * s), (-.080 * s, -.022 * s))], 5)
    for x, y in TOOLS["pliers"]: shape([(x + a, y + b) for a, b in ((-.010, .070), (.010, .070), (.022, 0), (.020, -.045), (.045, -.100), (.044, -.160), (.028, -.202), (-.028, -.202), (-.044, -.160), (-.045, -.100), (-.020, -.045), (-.022, 0))], 5)
    return im
def label_art(n=2048):
    im = Image.new("RGB", (n, n), (240, 236, 224)); d = ImageDraw.Draw(im); q = random.Random(4); g = Image.fromarray((np.array((14, 52, 33)) * (1 + soft(n, 30, np.random.default_rng(5)) * .1)[:336, :, None]).clip(0, 255).astype("uint8")); im.paste(g, (20, 20)); d.rectangle((2028, 0, 2048, 400), fill=GREEN); d.rectangle((44, 40, 2004, 336), outline=GOLD, width=7); d.text((1024, 188), "PARTS COUNTER", font=f(176, serif=True), fill=GOLD, anchor="mm")
    for x, t, no, c in ((20, "OIL FILTER", "OF 2146", (24, 72, 130)), (560, "AIR FILTER", "AF 0873", (176, 38, 30))):       # cartons
        d.rectangle((x, 700, x + 520, 1080), fill=(248, 247, 242)); d.rectangle((x, 700, x + 520, 830), fill=c); d.text((x + 260, 765), t, font=f(72), fill=(255, 255, 255), anchor="mm"); d.text((x + 30, 890), no, font=f(56), fill=INK, anchor="lm"); d.text((x + 30, 960), "Qty 1   Heavy duty", font=f(32, False), fill=INK, anchor="lm"); u = x + 30
        while u < x + 330: w = q.choice((3, 4, 7, 10)); d.rectangle((u, 990, u + w, 1060), fill=(20, 20, 20)); u += w + q.choice((4, 6, 9))
        d.rounded_rectangle((x + 380, 860, x + 490, 1050), 16, outline=c, width=8); [d.line((x + 398 + i * 15, 880, x + 398 + i * 15, 1030), fill=c, width=5) for i in range(6)]
    r = np.random.default_rng(8); k = np.array((188, 146, 98), float) * (1 + soft(n, 400, r)[:440, :440] * .10 + soft(n, 60, r)[:440, :440] * .08)[:, :, None]; im.paste(Image.fromarray(k.clip(0, 255).astype("uint8")), (1080, 680)); d.rectangle((1080 + 196, 680, 1080 + 244, 1120), fill=(204, 176, 132))
    d.rectangle((1540, 700, 1960, 1250), fill=(236, 234, 226)); d.rectangle((1540, 700, 1960, 900), fill=(26, 64, 140)); [d.text((1750, y), t, font=f(s), fill=c, anchor="mm") for t, y, s, c in (("PARTS", 765, 76, (255, 255, 255)), ("CATALOGUE", 845, 54, (255, 214, 90)))]; [d.ellipse((1750 - a, 1070 - a, 1750 + a, 1070 + a), fill=c) for a, c in ((130, (60, 64, 70)), (92, (236, 234, 226)), (52, (60, 64, 70)))]; [d.pieslice((1750 - 152, 1070 - 152, 1750 + 152, 1070 + 152), i * 30 - 6, i * 30 + 6, fill=(60, 64, 70)) for i in range(12)]; d.ellipse((1750 - 92, 1070 - 92, 1750 + 92, 1070 + 92), fill=(236, 234, 226)); d.ellipse((1750 - 40, 1070 - 40, 1750 + 40, 1070 + 40), fill=(60, 64, 70))
    for x, t, s, c in ((20, "GREASE", "EP 2  Lithium", (150, 110, 10)), (360, "PAINT", "Machinery enamel", (60, 60, 64))): d.rectangle((x, 1130, x + 320, 1390), fill=(246, 244, 236), outline=c, width=12); d.text((x + 160, 1215), t, font=f(62), fill=c, anchor="mm"); d.text((x + 160, 1310), s, font=f(30, False), fill=INK, anchor="mm")
    d.rectangle((700, 1130, 1040, 1480), fill=(253, 252, 246), outline=(200, 198, 190), width=3); d.text((725, 1160), "Order pad", font=f(30), fill=(26, 64, 140), anchor="lm"); [d.line((725, 1210 + i * 36, 1015, 1210 + i * 36), fill=(170, 186, 206), width=2) for i in range(8)]
    for i, t in enumerate(("M8 x 30", "M10 NUTS", "M12 x 50", "M12 NUTS", "HOSE CLIPS", "WASHERS", "SPLIT PINS", "FUSES")): x, y = 20 + i % 3 * 340, 1500 + i // 3 * 170 - (0); d.rectangle((x, y, x + 320, y + 155), fill=(250, 249, 243), outline=(60, 60, 60), width=6); d.text((x + 160, y + 78), t, font=f(44), fill=INK, anchor="mm")
    d.rectangle((1060, 1500, 2020, 1625), fill=(226, 172, 28)); d.text((1540, 1562), "OIL STORE   NO NAKED FLAMES", font=f(50), fill=(20, 20, 20), anchor="mm")
    d.rectangle((1060, 1840, 2020, 1930), fill=(28, 28, 30)); d.text((1540, 1886), "WORKSHOP", font=f(66), fill=(220, 220, 222), anchor="mm")
    [(d.rectangle((1060 + i * 325, 1700, 1370 + i * 325, 1750), fill=(250, 249, 243), outline=(70, 70, 70), width=3), d.text((1215 + i * 325, 1725), t, font=f(33), fill=INK, anchor="mm")) for i, t in enumerate(("SPANNERS", "SOCKETS", "AIR TOOLS"))]; return im
def drum_art(n=2048):
    im = Image.new("RGB", (n, n)); r = np.random.default_rng(12)
    for i, (rgb, t, g, s) in enumerate((((26, 66, 142), "ENGINE OIL", "15W-40", "Heavy duty diesel engine oil"), ((24, 88, 52), "HYDRAULIC OIL", "ISO VG 46", "Tractor and implement hydraulics"))):
        h = n // 2; a = np.array(rgb, float) * (1 + soft(n, 5, r)[:h] * .14 + soft(n, 40, r)[:h] * .08)[:, :, None]; y = np.arange(h)[:, None] / h; wear = np.clip(soft(n, 60, r)[:h] * 1.5 + soft(n, 220, r)[:h] * .8 - .98 + .55 * np.exp(-y / .02) + .60 * np.exp(-(1 - y) / .035) + .30 * np.exp(-((y - .345) / .010) ** 2) + .30 * np.exp(-((y - .665) / .010) ** 2), 0, 1)[:, :, None] ** .7; rust = np.array((112, 62, 32)) * (1 + soft(n, 150, r)[:h, :, None] * .5); a = a * (1 - wear) + rust * wear; q = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(q)
        for cx in (1024, 0, 2048):               # a label in front and one behind
            d.rounded_rectangle((cx - 300, 372, cx + 300, 646), 14, fill=(244, 242, 234)); d.rectangle((cx - 300, 392, cx + 300, 476), fill=rgb); d.text((cx, 435), t, font=f(58), fill=(255, 255, 255), anchor="mm"); d.text((cx - 270, 528), g, font=f(62), fill=INK, anchor="lm"); d.text((cx - 270, 584), s, font=f(23, False), fill=INK, anchor="lm"); d.text((cx - 270, 618), "205 litres", font=f(26), fill=INK, anchor="lm"); X, Y = cx + 232, 560; d.polygon([(X, Y - 52), (X + 52, Y), (X, Y + 52), (X - 52, Y)], fill=(255, 255, 255), outline=(200, 30, 30), width=7); d.text((X, Y), "!", font=f(54), fill=(20, 20, 20), anchor="mm")
        m = np.asarray(q, float); dirt = np.clip(soft(n, 30, r)[:h] * .9 - .10, 0, .3)[:, :, None] + .25 * np.exp(-(1 - y) / .10)[:, :, None]; m = m * (1 - dirt * .6) + np.array((60, 48, 36)) * dirt * .6; im.paste(Image.fromarray(m.clip(0, 255).astype("uint8")), (0, i * h))
    return im
def games_art(n=2048):
    im = Image.new("RGB", (n, n), (24, 24, 26)); d = ImageDraw.Draw(im); c = 700; R = lambda r: (c - r, c - r, c + r, c + r); cr, bk, rd, gn = (222, 204, 160), (26, 25, 25), (172, 34, 30), (24, 104, 60); N = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
    for r, (p, q) in ((525, (rd, gn)), (497, (bk, cr)), (330, (rd, gn)), (302, (bk, cr))): [d.pieslice(R(r), i * 18 - 99, i * 18 - 81, fill=(p, q)[i % 2]) for i in range(20)]
    d.ellipse(R(50), fill=gn); d.ellipse(R(22), fill=rd); a = np.asarray(im, float); g = np.random.default_rng(6); q = random.Random(6); fib = g.normal(0, 1, (n, n)); a[:1400, :1400] *= (1 + .055 * fib + soft(n, 16, g) * .16)[:1400, :1400, None]; im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)      # sisal
    for _ in range(420): t, r = q.uniform(0, 2 * pi), abs(q.gauss(0, 260)) if q.random() < .5 else q.gauss(316, 40); x, y = c + r * cos(t), c + r * sin(t); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(34, 28, 24)) if r < 520 else None
    for i in range(20): t = math.radians(i * 18 - 90); d.text((c + 604 * cos(t), c + 604 * sin(t)), str(N[i]), font=f(88), fill=(226, 226, 226), anchor="mm")
    from PIL import ImageFont as F_; chalk = lambda s: f(s, False)
    for y0, t, col in ((0, "HOME", ("501", "441", "356", "256", "160", "40")), (1024, "AWAY", ("501", "456", "371", "311", "211", "96"))):
        b = np.array((38, 44, 42), float) * (1 + soft(n, 6, g)[:1020, :460] * .3)[:, :, None] + 34 * np.clip(soft(n, 9, g, 30)[:1020, :460] + .1, 0, 1)[:, :, None]; p = Image.fromarray(b.clip(0, 255).astype("uint8")); L = Image.new("L", p.size); e = ImageDraw.Draw(L); e.text((230, 78), t, font=f(80), fill=235, anchor="mm"); e.line((60, 132, 400, 128), fill=210, width=6)
        for i, v in enumerate(col): w = Image.new("L", (260, 110)); ImageDraw.Draw(w).text((130, 55), v, font=chalk(82), fill=225, anchor="mm"); w = w.rotate(q.uniform(-4, 4), Image.BICUBIC); L.paste(w, (100 + q.randint(-10, 10), 155 + i * 132), w); e.line((130, 262 + i * 132 - 52, 330, 252 + i * 132 - 48), fill=170, width=5) if i < 5 else None
        k = np.asarray(L.filter(ImageFilter.GaussianBlur(1.1)), float) / 255 * np.clip(.80 + .30 * g.normal(0, 1, (1020, 460)), .25, 1); p = np.asarray(p, float); im.paste(Image.fromarray((p * (1 - k[:, :, None]) + 236 * k[:, :, None]).clip(0, 255).astype("uint8")), (1424, y0))
    s = Image.new("RGB", (1000, 252), (250, 236, 200)); e = ImageDraw.Draw(s); e.rectangle((0, 0, 1000, 46), fill=(150, 26, 34)); e.text((500, 24), "SELECT A STATION", font=f(32), fill=(255, 240, 200), anchor="mm"); T = ("Country Roads", "Yard Rock", "Harvest Hits", "Sunday Classics", "Barn Dance", "Tea Break Jazz", "Sixties Gold", "Night Shift")
    for i, t in enumerate(T): x, y = 14 + i % 4 * 246, 56 + i // 4 * 98; e.rounded_rectangle((x, y, x + 236, y + 88), 8, fill=(255, 252, 240), outline=(150, 26, 34), width=4); e.text((x + 34, y + 44), "AB"[i // 4] + str(i % 4 + 1), font=f(30), fill=(150, 26, 34), anchor="mm"); e.text((x + 143, y + 44), t, font=f(18, serif=True), fill=INK, anchor="mm")
    im.paste(s, (0, 1424)); d = ImageDraw.Draw(im); d.ellipse((1212 - 190, 1788 - 190, 1212 + 190, 1788 + 190), fill=(170, 34, 38)); d.ellipse((1212 - 120, 1788 - 120, 1212 + 120, 1788 + 120), outline=(240, 214, 150), width=8); d.text((1212, 1730), "FARM", font=f(44), fill=(240, 214, 150), anchor="mm"); d.ellipse((1212 - 16, 1788 - 16, 1212 + 16, 1788 + 16), fill=(10, 10, 10)); return im
def glow_art(n=1024):
    """Four moments of the tubes: three colours side by side with bubbles that rise; the last runs into the first."""
    im = np.zeros((n, n, 3)); y = np.arange(n)[:, None] / n; q = random.Random(9); C = (((255, 122, 18), (255, 196, 40)), ((255, 214, 64), (120, 230, 90)), ((255, 54, 120), (170, 70, 255)))
    for p in range(4):
        for c, (a, b) in enumerate(C):
            w = 85; x = (np.arange(w)[None] + .5) / w; mid = 1 - abs(2 * x - 1); k = .5 + .5 * np.sin(2 * pi * (y * 3 + p / 4 + c / 3)); col = np.array(a)[None, None] * (1 - k)[:, :, None] + np.array(b)[None, None] * k[:, :, None]; col = np.repeat(col, w, 1) * (.62 + .38 * mid ** .7)[:, :, None]; im[:, p * 256 + c * 85:p * 256 + c * 85 + w] = col
    o = Image.fromarray(im.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(o)
    for c in range(3):
        for _ in range(46):
            x, y0, r = c * 85 + q.uniform(16, 69), q.uniform(0, n), q.uniform(1.6, 4.4)
            for p in range(4):                   # up one side is down the other in the picture's length: they simply travel
                Y = (y0 - p * n / 4 / 4) % n; [d.ellipse((p * 256 + x - r, Y + k - r * .7, p * 256 + x + r, Y + k + r * .7), fill=(255, 250, 222)) for k in (0,)]
    return o
def certificate_art(n=2048):
    im = Image.new("RGB", (n, n), (18, 44, 30)); H = 1448; g = np.random.default_rng(4); p = np.array((250, 245, 230), float) * (1 + soft(n, 5, g)[:H] * .035 + soft(n, 500, g)[:H] * .02)[:, :, None]; im.paste(Image.fromarray(p.clip(0, 255).astype("uint8")), (0, 0)); d = ImageDraw.Draw(im); W = n; gr, go = (26, 78, 50), (176, 134, 48)
    d.rectangle((46, 46, W - 46, H - 46), outline=gr, width=16); d.rectangle((150, 150, W - 150, H - 150), outline=go, width=6); d.rectangle((166, 166, W - 166, H - 166), outline=gr, width=3)      # a guilloche between the two lines
    def wave(ax, a, b, mid):
        t = np.linspace(a, b, 1500)
        for k in range(6):
            v = mid + 36 * np.sin((t - a) / (b - a) * 2 * pi * round((b - a) / 74) + k * pi / 3); d.line([(x, y) if ax == 0 else (y, x) for x, y in zip(t.tolist(), v.tolist())], fill=(74, 124, 92) if k % 2 else go, width=2)
    wave(0, 110, W - 110, 106); wave(0, 110, W - 110, H - 106); wave(1, 110, H - 110, 106); wave(1, 110, H - 110, W - 106)
    for x in (106, W - 106):
        for y in (106, H - 106): d.ellipse((x - 48, y - 48, x + 48, y + 48), fill=(250, 245, 230), outline=gr, width=6); [d.ellipse((x + 22 * cos(t) - 13, y + 22 * sin(t) - 13, x + 22 * cos(t) + 13, y + 22 * sin(t) + 13), outline=go, width=4) for t in np.linspace(0, 2 * pi, 9)[:-1]]
    it = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", 58); d.text((W / 2, 300), "Certificate of Competence", font=ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", 134), fill=gr, anchor="mm"); d.line((W / 2 - 330, 396, W / 2 - 40, 396), fill=go, width=5); d.line((W / 2 + 40, 396, W / 2 + 330, 396), fill=go, width=5); d.polygon([(W / 2, 380), (W / 2 + 22, 396), (W / 2, 412), (W / 2 - 22, 396)], fill=go)
    d.text((W / 2, 490), "This is to certify that", font=it, fill=(84, 80, 70), anchor="mm"); d.line((420, 716, W - 420, 716), fill=(190, 180, 150), width=3); d.text((W / 2, 790), "has completed the training and assessment in", font=it, fill=(84, 80, 70), anchor="mm")
    P = [(330 + i * 4.6, 1150 - 34 * sin(i * .33) * (1.25 - i / 90) - 12 * sin(i * .11)) for i in range(78)]; d.line(P, fill=(24, 34, 92), width=6, joint="curve"); d.line((300, 1200, 740, 1200), fill=(110, 104, 90), width=3); d.text((520, 1240), "Training manager", font=it.font_variant(size=44), fill=(84, 80, 70), anchor="mm")
    X, Y = 1560, 1110
    for s in (-1, 1): d.polygon([(X + s * 20, Y + 60), (X + s * 96, Y + 40), (X + s * 120, Y + 205), (X + s * 74, Y + 176), (X + s * 40, Y + 215)], fill=(156, 30, 32))
    d.polygon([(X + (122 if i % 2 else 106) * cos(i * pi / 28), Y + (122 if i % 2 else 106) * sin(i * pi / 28)) for i in range(56)], fill=(206, 160, 56)); [d.ellipse((X - r, Y - r, X + r, Y + r), outline=c, width=w) for r, c, w in ((92, (146, 104, 26), 5), (82, (240, 206, 116), 3))]; d.text((X, Y), "PASS", font=f(48, serif=True), fill=(112, 76, 14), anchor="mm")
    # the empty mount: dark green card with the mod's badge
    b = np.array((22, 54, 37), float) * (1 + soft(n, 500, g)[:598, :846] * .16 + soft(n, 6, g)[:598, :846] * .1)[:, :, None]; q = Image.fromarray(b.clip(0, 255).astype("uint8")); ImageDraw.Draw(q).rectangle((34, 34, 811, 563), outline=(150, 118, 52), width=4)
    if outdoor.BADGE is not None: l = outdoor.BADGE.convert("RGBA").resize((300, 300), Image.LANCZOS); l = Image.blend(Image.new("RGBA", l.size, (22, 54, 37, 0)), l, .8); q.paste(l.convert("RGB"), (273, 149), l.getchannel("A"))
    im.paste(q, (0, 1450)); return im
def steam_art(size=2048):
    """Thin white wisps, sixteen moments that run round."""
    W = size // 4; r = np.random.default_rng(21); y, x = np.mgrid[0:W, 0:W] / W; v = 1 - y; big = outdoor.rollers(W, r, ((5, 3, 1, 1.0), (10, 6, 1, .8), (22, 12, 2, .35))); s1 = outdoor.rollers(W, r, ((3, 3, 1, 1),)); s2 = outdoor.rollers(W, r, ((4, 2, 1, 1),)); o = Image.new("RGBA", (size, size))
    for i in range(16):
        t = i / 16; a = 0
        for s, w0, q in ((s1, .05, 1), (s2, .035, .8)): X = (x - .5 + s(t) * .42 * v ** .8) / (w0 + .22 * v); a = a + q * np.exp(-X ** 2 * 1.8) * np.clip(.42 + big(t) * 1.5, 0, 1)
        a = np.clip(a, 0, 1) * np.clip(v / .06, 0, 1) * np.clip((1 - v) / .70, 0, 1) ** 1.2 * np.clip((.5 - abs(x - .5)) / .08, 0, 1); g = np.full((W, W), 246.); o.paste(Image.fromarray(np.dstack([g, g, g + 4, 150 * a]).clip(0, 255).astype("uint8"), "RGBA"), (i % 4 * W, i // 4 * W))
    return o
ART = {"shopRed": lambda: paint((172, 26, 24), 1), "shopGreen": lambda: paint((26, 78, 50), 2), "shopBlue": lambda: paint((28, 68, 140), 3), "benchTop": bench_art, "toolPanel": panel_art, "shopLabels": label_art, "drumWrap": drum_art, "gamesArt": games_art, "jukeGlow": glow_art, "certificate": certificate_art}; ALPHA = {"steam": steam_art}
