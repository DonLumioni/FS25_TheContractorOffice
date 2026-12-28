"""0.1.12.0: the brick office building, 14 x 10 m, sold empty.
Arguments: repository folder, mod folder of 0.1.11.0 (changed in place)."""
import io, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); W_ = "/home/user/w/award" if os.path.isdir("/home/user/w/award") else HERE
R, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + "/"; sys.path[:0] = [W_, R + "/models_0.0.12", R]
import decor as dc, letters as lt
A = open(W_ + "/award.py").read(); exec(A[A.index("def put(p, t)"):A.index("# ---------- letters")]); exec(A[A.index("def scene(name"):A.index('put("i3d/officeLetters.i3d"')])
L = open(W_ + "/live.py").read(); exec(L[L.index("FLIP = "):L.index("SQ = ")])
KEY = "officeBuilding"; j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") for x in v)

# ---------- sizes, in metres: x along the front, z to the front, the floor FLOOR above the levelled ground ----------
X, Z, TH = 7.0, 5.0, .30                       # middle of the walls, and how thick they are
XI, ZI, XO, ZO = X - TH / 2, Z - TH / 2, X + TH / 2, Z + TH / 2
FLOOR, H, DEEP = .010, 3.0, -.40               # floor, ceiling, bottom of the walls
RISE, OVER = 1.9, .45                          # roof: height of the ridge over the wall tops, and the overhang
BX, BZ, SX, SZ = 1.60, -.55, -3.0, -1.60       # glazed boardroom's corner (back right) and staff room's corner (back left)
GH = 2.60                                      # height of the glazed walls

PAL = {"plaster": ((228, 224, 214), 0, .92), "frame": ((38, 42, 44), .3, .45), "stone": ((186, 178, 162), 0, .85), "white": ((236, 235, 230), 0, .5), "steel": ((190, 192, 194), 1, .3),
       "sign": ((24, 62, 42), 0, .5), "gilt": ((222, 176, 84), 1, .25), "paving": ((142, 139, 132), 0, .92), "lamp": ((250, 248, 240), 0, .4), "roofEdge": ((58, 61, 65), 0, .7)}
TEX = {"brick": ("../images/art/brick.dds", "../images/brickNormal.dds", .08), "floor": ("../images/art/officePlanks.dds", None, .45), "slate": ("../images/art/officeSlate.dds", None, .25), "glass": ("../images/art/cabGlass.dds", None, .9)}

# ---------- shapes ----------
def box(m, lo, hi, k=1.0, skip=()):
    """A sharp box between two corners. Pictures keep upright and run on from box to box."""
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    if min(hi - lo) < .002: return
    for ax in range(3):
        u, v = ((2, 1), (0, 2), (0, 1))[ax]
        for s in (-1, 1):
            if (ax, s) in skip: continue
            pts = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]; p[ax] = (hi if s > 0 else lo)[ax]; p[u] = (lo, hi)[a][u]; p[v] = (lo, hi)[b][v]; pts.append(tuple(float(q) for q in p))
            n = [0, 0, 0]; n[ax] = s; dc.quad(m, pts, [(p[u] * k, p[v] * k) for p in pts], n)
class Wall:
    """Works along a wall: a runs along it, y up, d outwards from its middle."""
    def __init__(self, along, middle, out): self.x, self.c, self.o = along == "x", middle, out
    def at(self, a, y, d): d = self.c + self.o * d; return (a, y, d) if self.x else (d, y, a)
    def box(self, m, a0, a1, y0, y1, d0, d1, k=1.0): box(m, self.at(a0, y0, d0), self.at(a1, y1, d1), k)
SOLID = []                                       # what the player walks into, as pairs of corners
def solid(w, a0, a1, y0, y1, d0, d1): SOLID.append((w.at(a0, y0, d0), w.at(a1, y1, d1)))
def wall(M, w, a, b, holes, room):
    """Brick outside, plaster inside between -room and room. holes: (start, end, sill, head, kind)."""
    lim = lambda v: max(-room, min(room, v))
    def piece(a0, a1, y0, y1):
        if a1 - a0 < .01 or y1 - y0 < .01: return
        w.box(M["brick"], a0, a1, y0, y1, -TH / 2 + .02, TH / 2); w.box(M["plaster"], lim(a0), lim(a1), max(y0, 0), y1, -TH / 2, -TH / 2 + .02); solid(w, a0, a1, y0, y1, -TH / 2, TH / 2)
    x = a
    for s, e, sill, head, kind in sorted(holes) + [(b, b, 0, 0, None)]:
        piece(x, s, DEEP, H)
        w.box(M["white"], lim(x), lim(s), 0, .12, -TH / 2 - .014, -TH / 2)                                        # skirting
        if kind:
            piece(s, e, DEEP, sill if kind == "win" else -.005); piece(s, e, head, H); f = M["frame"]
            w.box(M["stone"], s - .12, e + .12, head, head + .18, TH / 2, TH / 2 + .018)                        # lintel
            if kind == "win":
                w.box(M["white"], s, e, 0, .12, -TH / 2 - .014, -TH / 2); w.box(M["stone"], s - .06, e + .06, sill - .07, sill + .012, TH / 2 - .085, TH / 2 + .05); w.box(M["white"], s - .04, e + .04, sill - .03, sill + .012, -TH / 2 - .05, -.012)
                p = M["plaster"]; q = -.012, -TH / 2 - .002; w.box(p, s, s + .012, sill + .012, head, *q); w.box(p, e - .012, e, sill + .012, head, *q); w.box(p, s + .012, e - .012, head - .012, head, *q)   # plastered reveals
                n = max(1, round((e - s) / 1.15)); st = (e - s) / n; d0, d1 = -.01, .06
                for i in range(n + 1): c = min(max(s + i * st, s + .03), e - .03); w.box(f, c - .03, c + .03, sill, head, d0, d1)
                for y0, y1 in ((sill, sill + .06), (head - .06, head), (head - .48, head - .44)):
                    for i in range(n): w.box(f, s + i * st + (.06 if i == 0 else .03), s + (i + 1) * st - (.06 if i == n - 1 else .03), y0, y1, d0 + .004, d1 - .004)
                w.box(M["glass"], s + .05, e - .05, sill + .05, head - .05, .02, .032); solid(w, s, e, sill, head, -.03, .07)
            else:
                for c in (s + .03, e - .03): w.box(f, c - .03, c + .03, 0, head, -.05, .07); solid(w, c - .03, c + .03, 0, head, -.05, .07)
                w.box(f, s + .06, e - .06, head - .06, head, -.05, .07)
        x = e
def shell(M):
    WIN = (.85, 2.30, "win")
    wall(M, Wall("x", Z, 1), -XO, XO, [(-6.0, -2.4, *WIN), (-1.1, 1.1, 0, 2.4, "door"), (2.4, 6.0, *WIN)], XI)
    wall(M, Wall("x", -Z, -1), -XO, XO, [(-6.0, -3.8, *WIN), (2.4, 6.0, *WIN)], XI)
    wall(M, Wall("z", -X, -1), -ZI - .02, ZI + .02, [(-4.1, -2.3, *WIN), (.8, 3.2, *WIN)], ZI)
    wall(M, Wall("z", X, 1), -ZI - .02, ZI + .02, [(-3.8, -1.6, *WIN), (1.0, 3.4, *WIN)], ZI)
    box(M["floor"], (-XI, DEEP, -ZI), (XI, FLOOR, ZI), .8, [(0, -1), (0, 1), (1, -1), (2, -1), (2, 1)]); box(M["floor"], (-1.1, DEEP, ZI), (1.1, FLOOR, Z + .02), .8, [(0, -1), (0, 1), (1, -1), (2, -1), (2, 1)])
    SOLID.append(((-XI, DEEP, -ZI), (XI, FLOOR, ZI))); SOLID.append(((-1.1, DEEP, ZI), (1.1, FLOOR, ZO)))
    box(M["plaster"], (-XI, H - .02, -ZI), (XI, H, ZI), 1, [(0, -1), (0, 1), (1, 1), (2, -1), (2, 1)]); SOLID.append(((-XO, H, -ZO), (XO, H + .12, ZO)))
def leafs(M, w, a, b, h, thick=.045, glazed=True, rail=.0):
    """A door leaf from a to b along the wall."""
    f = M["frame"]; st = .07
    for x0, x1 in ((a, a + st), (b - st, b)): w.box(f, x0, x1, FLOOR + .008, h, -thick / 2, thick / 2)
    for y0, y1 in ((FLOOR + .008, .20), (h - st, h)): w.box(f, a + st, b - st, y0, y1, -thick / 2 + .003, thick / 2 - .003)
    if glazed: w.box(M["glass"], a + st - .01, b - st + .01, .19, h - st + .01, -.006, .006)
    else: w.box(M["white"], a + st - .01, b - st + .01, .19, h - st + .01, -.012, .012); w.box(M["white"], a + .16, b - .16, .32, .95, -.018, .018); w.box(M["white"], a + .16, b - .16, 1.10, h - .20, -.018, .018)
def pull(M, w, a, tall):
    for s in (-1, 1):
        if tall: w.box(M["steel"], a - .014, a + .014, .80, 1.45, s * .060, s * .082); [w.box(M["steel"], a - .010, a + .010, y, y + .02, s * .020, s * .062) for y in (.88, 1.35)]
        else: w.box(M["steel"], a - .022, a + .022, .96, 1.12, s * .0225, s * .029); w.box(M["steel"], a - .010, a + .010, 1.055, 1.075, s * .029, s * .062); w.box(M["steel"], a - .105, a + .010, 1.055, 1.075, s * .062, s * .078)
DOORS = {}                                       # name: (hinge, mesh, solid corners, angle)
def door(name, w, hinge, free, h, glazed, tall, angle):
    M = dc.new(); a, b = sorted((hinge, free)); leafs(M, w, a, b, h, glazed=glazed); pull(M, w, free + (.115 if free < hinge else -.115) if tall else free + (.040 if free < hinge else -.040), tall)
    if not tall and free < hinge:                # the handle points to the hinges
        for n in ("steel",): c = free + .040; M[n].V = [((*((2 * c - p[0], p[1], p[2])),), (-q[0], q[1], q[2]), u) if w.x else ((p[0], p[1], 2 * c - p[2]), (q[0], q[1], -q[2]), u) for p, q, u in M[n].V]; M[n].T = [(x, z, y) for x, y, z in M[n].T]
    o = w.at(hinge, 0, 0)
    for m in M.values(): m.V = [(tuple(p[i] - o[i] for i in range(3)), q, u) for p, q, u in m.V]
    lo, hi = w.at(a, FLOOR + .02, -.03), w.at(b, h, .03); DOORS[name] = (o, M, (tuple(lo[i] - o[i] for i in range(3)), tuple(hi[i] - o[i] for i in range(3))), angle)
def inside(M):
    f = M["frame"]
    def glazed(w, a, b, gap=None):
        spans = [(a, b)] if gap is None else [q for q in ((a, gap[0]), (gap[1], b)) if q[1] - q[0] > .08]
        for s, e in spans:
            n = max(1, round((e - s) / 1.1)); st = (e - s) / n
            for i in range(n + 1): c = min(max(s + i * st, s + .025), e - .025); w.box(f, c - .025, c + .025, 0, GH, -.04, .04)
            for i in range(n):
                p, q = s + i * st + (.05 if i == 0 else .025), s + (i + 1) * st - (.05 if i == n - 1 else .025)
                w.box(f, p, q, 0, .09, -.037, .037); w.box(M["glass"], p - .01, q + .01, .08, GH - .05, -.006, .006)
            solid(w, s, e, 0, GH, -.04, .04)
        w.box(M["plaster"], a, b, GH, H, -.06, .06); solid(w, a, b, GH, H, -.06, .06)
        w.box(f, a, b, GH - .06, GH, -.041, .041)
        if gap: w.box(f, gap[0], gap[1], 2.12, 2.18, -.04, .04); w.box(M["glass"], gap[0], gap[1], 2.17, GH - .05, -.006, .006); solid(w, gap[0], gap[1], 2.12, GH, -.04, .04)
    w1, w2 = Wall("x", BZ, 1), Wall("z", BX, -1)
    glazed(w1, BX - .04, XI, (BX + .06, BX + 1.06)); glazed(w2, -ZI, BZ - .041)
    w1.box(f, BX - .04, BX + .06, 0, GH - .06, -.041, .041); solid(w1, BX - .04, BX + .06, 0, GH, -.04, .04)
    door("boardroomDoor", w1, BX + .063, BX + 1.057, 2.115, True, True, 95)
    p = M["plaster"]; w3, w4 = Wall("x", SZ, 1), Wall("z", SX, 1); g0, g1 = -4.50, -3.44; t = .06
    def plain(w, a, b, y0=0, y1=H):
        w.box(p, a, b, y0, y1, -t, t); solid(w, a, b, y0, y1, -t, t)
        if y0 == 0: [w.box(M["white"], a, b, 0, .12, s * t, s * (t + .014)) for s in (-1, 1)]
    plain(w3, -XI, g0); plain(w3, g1, SX + t); plain(w3, g0, g1, 2.16); plain(w4, -ZI, SZ - t)
    for a0, a1, y0, y1 in ((g0 - .06, g0 + .03, 0, 2.13), (g1 - .03, g1 + .06, 0, 2.13), (g0 - .06, g1 + .06, 2.13, 2.22)): w3.box(M["white"], a0, a1, y0, y1, -t - .018, t + .018)
    door("staffDoor", w3, g0 + .033, g1 - .033, 2.125, False, False, 95)
    for x, z in LAMPS: box(M["lamp"], (x - .30, H - .045, z - .30), (x + .30, H - .021, z + .30)); [box(f, (x + a, H - .05, z + c), (x + b, H - .021, z + d)) for a, b, c, d in ((-.32, .32, -.32, -.30), (-.32, .32, .30, .32), (-.32, -.30, -.30, .30), (.30, .32, -.30, .30))]
    F = Wall("x", Z, 1); F.box(M["white"], 1.66, 1.75, 1.13, 1.27, -TH / 2 - .010, -TH / 2); F.box(M["plaster"], 1.685, 1.725, 1.17, 1.23, -TH / 2 - .016, -TH / 2 - .010)   # light switch
LAMPS = [(-4.6, 2.2), (0, 2.6), (4.4, 2.2), (-4.9, -3.3), (4.2, -2.7), (-.7, -2.0)]
ROWS = 22
def roof(M):
    slope = RISE / ZO; over = ZO + OVER; end = XO + OVER; an = math.atan(slope); c, s_ = math.cos(an), math.sin(an); long = over / c; e = long / ROWS; b = M["slate"]; top = H + RISE + .10
    for side in (-1, 1):
        def P(x, along, up): z = along * c + up * s_; y = top - along * s_ + up * c; return (x, y, side * z)          # along the slope from the ridge, and out of it
        def sheet(m, pts, uv):
            n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0])); n = n / np.linalg.norm(n); mid = np.mean(pts, 0) - np.array((0, H + .6, 0)); n = n if n @ mid > 0 else -n; dc.quad(m, pts, uv, tuple(n))
        for i in range(ROWS):
            a0, a1 = i * e, (i + 1) * e + (.015 if i == ROWS - 1 else 0); u0, u1 = -end / 2.4, end / 2.4; v0, v1 = i / 8, (i + 1) / 8
            sheet(b, [P(-end, a0, .012), P(end, a0, .012), P(end, a1, .034), P(-end, a1, .034)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            q = [P(-end, a1, .034), P(end, a1, .034), P(end, a1, .008), P(-end, a1, .008)]; dc.quad(b, q, [(u0, v1 - .01), (u1, v1 - .01), (u1, v1), (u0, v1)], (0, -s_ * .2, side))
        under = [P(-end, 0, -.09), P(end, 0, -.09), P(end, long, -.09), P(-end, long, -.09)]; dc.quad(M["roofEdge"], under, [(0, 0)] * 4, (0, -c, -side * s_))
        for x in (-end, end):                                                                                        # barge boards
            for x0, x1 in ((x - .025, x + .025),):
                r = M["frame"]; y0, y1 = -.15, .045; o, i_ = (x1, x0) if x > 0 else (x0, x1); sg = 1 if x > 0 else -1
                dc.quad(r, [P(o, 0, y0), P(o, long, y0), P(o, long, y1), P(o, 0, y1)], [(0, 0)] * 4, (sg, 0, 0)); dc.quad(r, [P(i_, 0, y0), P(i_, long, y0), P(i_, long, y1), P(i_, 0, y1)], [(0, 0)] * 4, (-sg, 0, 0))
                dc.quad(r, [P(o, 0, y1), P(o, long, y1), P(i_, long, y1), P(i_, 0, y1)], [(0, 0)] * 4, (0, c, side * s_)); dc.quad(r, [P(o, 0, y0), P(o, long, y0), P(i_, long, y0), P(i_, 0, y0)], [(0, 0)] * 4, (0, -c, -side * s_)); dc.quad(r, [P(o, long, y0), P(o, long, y1), P(i_, long, y1), P(i_, long, y0)], [(0, 0)] * 4, (0, -s_, side * c))
        y = P(0, long, 0)[1]; z = over; f = M["frame"]
        box(f, (-end + .026, y - .12, side * (z - .03)), (end - .026, y + .0, side * z)); box(f, (-end, y - .085, side * (z + .001)), (end, y - .015, side * (z + .10)))                              # fascia and gutter
        for x in (-XO + .25, XO - .25): box(f, (x - .035, 0, side * (ZO + .012)), (x + .035, y - .19, side * (ZO + .082))); box(f, (x - .035, y - .19, side * (ZO + .012)), (x + .035, y - .121, side * (z + .06)))   # downpipes
    m = M["roofEdge"]; box(m, (-end - .01, top - .02, -.13), (end + .01, top + .065, .13))                                                   # ridge
    for s in (-1, 1):                                                                                                # gables, up into the roof
        x = s * XO; g = lambda z: H + RISE * (1 - abs(z) / ZO) + .06; pts = [(x, H, -ZO), (x, H, ZO), (x, g(ZO), ZO), (x, g(0), 0), (x, g(ZO), -ZO)]; k = len(M["brick"].V); M["brick"].V += [(tuple(map(float, p)), (s, 0, 0), (p[2], p[1])) for p in pts]; T = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]
        M["brick"].T += [tuple(k + v for v in (t if s < 0 else (t[0], t[2], t[1]))) for t in T]
    for s in (-1, 1): box(M["brick"], (-XO, H, s * ZO), (XO, H + .06, s * (ZO - .1)))
def porch(M):
    f = M["frame"]; z0, z1 = ZO, ZO + 1.55
    for x in (-1.62, 1.62): box(f, (x - .07, DEEP, z1 - .30), (x + .07, 2.60, z1 - .16)); SOLID.append(((x - .07, 0, z1 - .30), (x + .07, 2.60, z1 - .16))); box(M["stone"], (x - .13, 0, z1 - .36), (x + .13, .10, z1 - .10))
    box(f, (-1.85, 2.60, z0), (1.85, 2.74, z1)); box(M["white"], (-1.78, 2.592, z0 + .02), (1.78, 2.60, z1 - .07)); SOLID.append(((-1.85, 2.60, z0), (1.85, 2.74, z1)))
    box(M["paving"], (-2.2, DEEP, ZO), (2.2, FLOOR, z1 + .55), 1, [(1, -1)]); box(M["paving"], (-1.1, DEEP, Z + .02), (1.1, FLOOR, ZO), 1, [(1, -1), (2, 1), (2, -1), (0, 1), (0, -1)]); SOLID.append(((-2.2, DEEP, ZO), (2.2, FLOOR, z1 + .55)))
    y = SIGN[1]; w, h = SIGNSIZE; z = SIGN[2]; box(M["sign"], (-w / 2, y - h / 2, z - .06), (w / 2, y + h / 2, z)); g = M["gilt"]
    for a, b, c, d in ((-w / 2 + .03, w / 2 - .03, h / 2 - .045, h / 2 - .03), (-w / 2 + .03, w / 2 - .03, -h / 2 + .03, -h / 2 + .045), (-w / 2 + .03, -w / 2 + .045, -h / 2 + .045, h / 2 - .045), (w / 2 - .045, w / 2 - .03, -h / 2 + .045, h / 2 - .045)): box(g, (a, y + c, z), (b, y + d, z + .006))
    for x in (-1.2, 1.2): box(f, (x - .03, 2.74, z - .16), (x + .03, y + .1, z - .06))
    box(M["lamp"], (-.18, 2.56, z0 + .62), (.18, 2.592, z0 + .82))
SIGNSIZE = (3.40, .64); SIGN = (0, 2.74 + .02 + .32, ZO + 1.47)
M = dc.new(); shell(M); inside(M); roof(M); porch(M)
a, b = 1.1 - .063, .004
door("frontLeft", Wall("x", Z, 1), -a, -b, 2.335, True, True, 95); door("frontRight", Wall("x", Z, 1), a, b, 2.335, True, True, -95)

# ---------- pictures ----------
def planks():
    im = Image.open(S + "images/oak.dds").convert("RGB").resize((512, 512)); r = np.random.default_rng(3); o = np.zeros((1024, 1024, 3)); a = np.asarray(im, float)
    for i in range(8):
        y = i * 128; q = np.tile(np.roll(a, int(r.integers(512)), 1)[int(r.integers(380)):][:128], (1, 2, 1)); cut = int(r.integers(200, 824)); k = np.where(np.arange(1024) < cut, r.uniform(.42, .56), r.uniform(.42, .56))[None, :, None]
        o[y:y + 128] = q * k * [1.0, .86, .70]; o[y:y + 3] *= .35; o[y:y + 128, cut:cut + 3] *= .4
    return Image.fromarray(o.clip(0, 255).astype("uint8"))
def slates():
    """Eight courses of eight slates; each course of the roof shows one."""
    r = np.random.default_rng(8); n = 1024; o = np.zeros((n, n, 3)); noise = lambda k, a: np.asarray(Image.fromarray((r.random((k, k)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255 * a - a / 2
    for i in range(8):
        for c in range(9): x0 = int((c - (i % 2) / 2) * 128); q = r.uniform(.84, 1.16) if c < 8 else first; first = q if c == 0 else first; o[i * 128:(i + 1) * 128, max(x0, 0):max(x0 + 128, 0)] = np.array((82, 87, 95)) * q; o[i * 128:(i + 1) * 128, max(x0, 0):max(x0 + 4, 0)] = (26, 28, 31)
    o[:, :, :] *= (1 + noise(128, .20) + noise(16, .16))[:, :, None]; return Image.fromarray(o.clip(0, 255).astype("uint8"))
save_dds(planks(), "images/art/officePlanks.dds"); save_dds(slates(), "images/art/officeSlate.dds")

# ---------- the model file ----------
files = []; mat = {}; mats = ""
def f(p):
    if p not in files: files.append(p)
    return files.index(p) + 1
used = [n for n in dict.fromkeys(list(M) + [n for d in DOORS.values() for n in d[1]]) if n != "glass"] + ["glass"]
mats = '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n'
for i, n in enumerate(used, 2):
    mat[n] = i; h = f'<Material name="{n}Mat" materialId="{i}"'
    if n in TEX: t, nm, sp = TEX[n]; mats += h + (' alphaBlending="true"' if n == "glass" else "") + f' specularColor="{sp} 1 0"><Texture fileId="{f(t)}"/>' + (f'<Normalmap fileId="{f(nm)}"/>' if nm else "") + "</Material>\n"
    else: c, me, ro = PAL[n]; mats += h + f' diffuseColor="{lin(c)} 1" specularColor="{1 - ro:.2f} 1 {me}"/>\n'
sid = nid = 0; shapes = ""
def shape(name, V, T, tex=False):
    global shapes, sid
    sid += 1; shapes += shape_xml(sid, name, V, T, tex); return sid
def node(): global nid; nid += 1; return nid
nid = 1; HIDE = 'nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="1"'
def seen(parts, pre=""):
    return "".join(f'<Shape name="{pre}{n}" nodeId="{node()}" shapeId="{shape(pre + n, parts[n].V, parts[n].T, n in TEX)}" materialIds="{mat[n]}" castsShadows="{"false" if n == "glass" else "true"}" receiveShadows="true"/>\n' for n in used if n in parts and parts[n].T)
def boxes(name, pairs):
    m = dc.new()["b"]
    for lo, hi in pairs: box(m, lo, hi)
    return shape(name, m.V, m.T)
top = []                                         # the item's parts in order, so that the settings can name them
def add(name, text): top.append(name); return text
def spot(name, x, y, z, colour="1 0.95 0.86", reach=8, cone=140): return f'<Light name="{name}" nodeId="{node()}" translation="{j((x, y, z))}" rotation="-90 0 0" clipDistance="60" type="spot" color="{colour}" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="{reach}" coneAngle="{cone}" dropOff="3"/>\n'
def group(name, inner, t=None): return f'<TransformGroup name="{name}" nodeId="{node()}"' + (f' translation="{j(t)}"' if t else "") + f">\n{inner}</TransformGroup>\n"
body = add("visual", f'<TransformGroup name="visual" nodeId="{node()}" clipDistance="350">\n{seen(M)}</TransformGroup>\n')
body += add("collision", f'<Shape name="collision" nodeId="{node()}" shapeId="{boxes("collision", SOLID)}" static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff" {HIDE}/>\n')
low = [q for q in SOLID if min(q[0][1], q[1][1]) < 2.0]   # no roof here, so that things inside can still be picked from above
body += add("pickCollision", f'<Shape name="pickCollision" nodeId="{node()}" shapeId="{boxes("pickCollision", low)}" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n')
body += add("tipCollision", f'<Shape name="tipCollision" nodeId="{node()}" shapeId="{boxes("tipCollision", [((-XO, 0, -ZO), (XO, 1.6, ZO))])}" static="true" collisionFilterGroup="0x8" collisionFilterMask="0x1" {HIDE}/>\n')
for name, (o, D, (lo, hi), angle) in DOORS.items():
    body += add(name, group(name, seen(D, name + "_") + f'<Shape name="{name}Collision" nodeId="{node()}" shapeId="{boxes(name + "Collision", [(lo, hi)])}" kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n', o))
TRIG = {"frontTrigger": ((-1.3, 0, ZI - 1.3), (1.3, 2.2, ZO + 1.3)), "boardroomTrigger": ((BX - .1, 0, BZ - 1.3), (BX + 1.3, 2.2, BZ + 1.3)), "staffTrigger": ((-4.75, 0, SZ - 1.3), (-3.2, 2.2, SZ + 1.3)), "lightTrigger": ((1.0, 0, ZI - 1.3), (2.5, 2.2, ZI))}
for name, q in TRIG.items(): body += add(name, f'<Shape name="{name}" nodeId="{node()}" shapeId="{boxes(name, [q])}" static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000" {HIDE}/>\n')
empty = lambda name, t, inner="": group(name, inner, t)
g = .8   # level ground around the walls
AREAS = {"level": (-XO - g, -ZO - g, XO + g, ZO + 2.4), "clear": (-XO - g, -ZO - g, XO + g, ZO + 2.4), "indoor": (-XI, -ZI, XI, ZI)}
for n, (x0, z0, x1, z1) in AREAS.items(): body += add(n + "Start", empty(n + "Start", (x0, 0, z0), empty(n + "Width", (x1 - x0, 0, 0)) + empty(n + "Height", (0, 0, z1 - z0))))
body += add("testAreaStart", empty("testAreaStart", (-XO - .1, 0, -ZO - .1), empty("testAreaEnd", (2 * XO + .2, 4.5, 2 * ZO + 1.7)))); body += add("updateStart", empty("updateStart", (-XO - 1, 0, -ZO - 1), empty("updateEnd", (2 * XO + 2, 0, 2 * ZO + 3.5))))
HIGH = [f"light{i}" for i in range(1, len(LAMPS) + 1)]; LOW = ["lowLight1", "lowLight2", "lowLight3"]
body += add("lights", group("lights", "".join(spot(n, x, H - .07, z) for n, (x, z) in zip(HIGH, LAMPS)) + "".join(spot(n, x, H - .07, z, reach=10, cone=150) for n, (x, z) in zip(LOW, ((0, 2.2), (4.2, -2.7), (-4.9, -3.3)))) + spot("porchLight", 0, 2.54, ZO + .72, reach=6, cone=130)))
put(f"i3d/{KEY}.i3d", scene(KEY, "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)), mats, shapes, body)); unshape(KEY)

# ---------- the settings ----------
at = lambda n: f"0>{top.index(n)}"; ids = [("itemRoot", "0>")] + [(n, at(n)) for n in top if n not in ("visual", "collision", "pickCollision", "tipCollision", "lights")]
for n in AREAS: ids += [(n + "Width", at(n + "Start") + "|0"), (n + "Height", at(n + "Start") + "|1")]
ids += [("testAreaEnd", at("testAreaStart") + "|0"), ("updateEnd", at("updateStart") + "|0"), ("signGold", at("visual") + f"|{[n for n in used if M[n].T].index('gilt')}")] + [(n, at("lights") + f"|{i}") for i, n in enumerate(HIGH + LOW + ["porchLight"])]
part = lambda n: f'<part node="{n}"><keyFrame time="0" rotation="0 0 0"/><keyFrame time="1.2" rotation="0 {DOORS[n][3]} 0"/></part>'
moves = lambda key, trig, *d: f'        <animatedObject saveId="{key}">\n            <animation duration="1.2">{"".join(part(n) for n in d)}</animation>\n            <controls triggerNode="{trig}" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>\n        </animatedObject>\n'
area = lambda n: f'startNode="{n}Start" widthNode="{n}Width" heightNode="{n}Height"'; lx = -1.36; sz = SIGN[2] + .003
faces = "".join(f'        <face shape="{a}" show="{b}" translation="{j((lx, SIGN[1], sz))}" rotation="0 0 0" scale="0.5 0.5 1"/>\n' for a, b in (("generic", "generic"), ("logo", "player")))
put(f"xml/{KEY}.xml", f"""<?xml version="1.0" encoding="utf-8"?>
<placeable type="{KEY}">
    <storeData>
        <name>Brick office building</name>
        <functions><function>An empty office, 14 x 10 m, with a boardroom, a staff room and your company name over the door. Furnish it with The Contractor Office.</function></functions>
        <image>images/{KEY}.dds</image>
        <price>85000</price>
        <dailyUpkeep>15</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>contractorOffice</tab></brush>
    </storeData>
    <base>
        <filename>i3d/{KEY}.i3d</filename>
        <canBeDeleted>true</canBeDeleted>
    </base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>
    <clearAreas><clearArea {area("clear")}/></clearAreas>
    <leveling requireLeveling="true" maxSmoothDistance="5" maxSlope="75" maxEdgeAngle="30">
        <levelAreas><levelArea {area("level")} groundType="concrete"/></levelAreas>
    </leveling>
    <indoorAreas><indoorArea {area("indoor")}/></indoorAreas>
    <tipOcclusionUpdateAreas><tipOcclusionUpdateArea startNode="updateStart" endNode="updateEnd"/></tipOcclusionUpdateAreas>
    <ai><updateAreas><updateArea startNode="updateStart" endNode="updateEnd"/></updateAreas></ai>
    <lights>
        <group triggerNode="lightTrigger"/>
        <group activateTime="18:00" deactivateTime="07:00"/>
        <realLights>
            <low>
{"".join(f'                <light node="{n}" groupIndex="1"/>' + chr(10) for n in LOW)}            </low>
            <high>
{"".join(f'                <light node="{n}" groupIndex="1"/>' + chr(10) for n in HIGH)}                <light node="porchLight" groupIndex="2"/>
            </high>
        </realLights>
    </lights>
    <animatedObjects>
{moves("officeFrontDoors", "frontTrigger", "frontLeft", "frontRight")}{moves("officeBoardroomDoor", "boardroomTrigger", "boardroomDoor")}{moves("officeStaffDoor", "staffTrigger", "staffDoor")}    </animatedObjects>
    <officeLogo root="itemRoot">
{faces}    </officeLogo>
    <officeAward root="itemRoot" translation="{j((.27, SIGN[1], sz))}" rotation="0 0 0">
        <line text="{{firm}}" height="0.02" size="0.2600" width="2.4" materialNode="signGold"/>
    </officeAward>
    <i3dMappings>
{"".join(f'        <i3dMapping id="{a}" node="{b}"/>' + chr(10) for a, b in ids)}    </i3dMappings>
</placeable>
""")
p = f"{HERE}/icon_{KEY}.png"; (Image.open(p).convert("RGBA").resize((256, 256), Image.LANCZOS) if os.path.exists(p) else Image.new("RGBA", (256, 256))).save(f"{S}images/{KEY}.dds", pixel_format="DXT5")
sp = lambda *n: "".join(f'<specialization name="{x}"/>' for x in n); t = get("modDesc.xml")
if KEY not in t: swap("modDesc.xml", ("<version>0.1.11.0</version>", "<version>0.1.12.0</version>"), ("    <storeItems>\n", f'    <storeItems>\n        <storeItem xmlFilename="xml/{KEY}.xml"/>\n'),
     ("    </placeableTypes>", f'        <type name="{KEY}" parent="simplePlaceable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">{sp("officeLogo", "officeAward")}</type>\n    </placeableTypes>'))
print("triangles", sum(len(m.T) for m in M.values()), "+ doors", sum(len(m.T) for d in DOORS.values() for m in d[1].values()), "| solid boxes", len(SOLID), "| parts", [n for n in used if M[n].T])
