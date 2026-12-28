"""Shapes and art of 0.1.20.0: the waxed jacket and tweed cap, the coat stand that holds them, the range cooker with a kettle on its hotplate, and the radio. Used by batch20.py and look20.py."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import PchipInterpolator
import decor as dc, garments as G, outdoor, fittings, rest
from cabinet import turned
from outdoor import new, out, cb, tube, dome, pic, grid
sm = G.sm; CZ, CELL = G.CZ, G.CELL; SEED = 1.7
art = lambda n, nm=None, shine=.15: dict(tex=f"../images/art/{n}.dds", nm=nm, shine=shine)
LOOKS = dict(fittings.LOOKS, wax=art("waxJacket", "waxJacketNormal", .34), collar=art("cordRib", "cordRibNormal", .05), tartan=art("tartan", None, .05), tweed=art("tweed", None, .04), gold=((196, 152, 72), 1, .28), tape=((38, 34, 24), 0, .9), pole=dict(tex="../images/colour/officeTimber_2.dds", wood=True, shine=.35),
             enamel=((226, 214, 184), 0, .16), plate=((44, 44, 46), .5, .55), tea=((96, 48, 18), 0, .2), wood=dict(tex="../images/art/panelWalnut.dds", shine=.35), dial=dict(tex="../images/art/s_dial.dds", shine=.3), cloth=((196, 178, 140), 0, .85))
# ---------- the jacket: x across, y down from its loop, z out from the wall, as in garments.py ----------
def cuv(x, y): return np.stack([np.asarray(x) / CELL + .5, 1 - (.04 - np.asarray(y)) / CELL], -1)
front = lambda x, y: G.front(x, y, SEED)
def patch(m, x0, x1, y0, y1, t, nx=8, ny=8, slant=0.0, round_=.007):
    """A piece sewn on the front, t thick, with soft edges; slant moves its lower end sideways."""
    e = min(round_, (x1 - x0) / 3); g = lambda a, b, n: np.concatenate([[a, a + e * .3], np.linspace(a + e, b - e, n), [b - e * .3, b]]); X, Y = np.meshgrid(g(x0, x1, nx), g(y0, y1, ny)); h = np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / e, 0, 1); X = X + slant * (y1 - Y) / (y1 - y0)
    G.surf(m, np.stack([X, Y, front(X, Y) - .002 + (t + .002) * np.sqrt(h * (2 - h))], -1), cuv(X, Y))
def both(m, P, U): grid(m, P, U); grid(m, np.asarray(P), U, True)
def jacket():
    M = new(); m = M["wax"]; T = M["tartan"]; a = np.linspace(-np.pi, np.pi, 65)
    ys = np.concatenate([np.linspace(-.055, -.16, 9), np.linspace(-.18, -.855, 30), [-.863]]); P = np.array([G.body(y, a, SEED) for y in ys]); P[-1, :, [0]] *= .985; G.surf(m, P, cuv(P[..., 0], P[..., 1]), True)
    Q = P[-1]; c = Q[:-1].mean(0) + (0, .03, 0); L = np.array([Q + (0, .002, 0), Q * .5 + c * .5, np.repeat(c[None], 65, 0)]); G.surf(T, L, np.stack([L[..., 0] * 5, L[..., 2] * 5], -1), True, True)
    for s in (-1, 1):                                          # sleeves: raglan-like fall, creased at the elbow, with a turned cuff
        n = 40; t = np.linspace(0, 1, n); f = lambda *v: PchipInterpolator((0, .10, .25, .55, .85, 1), v)(t); cx = f(.082, .158, .207, .230, .229, .221) * s; cy = f(-.128, -.158, -.265, -.455, -.62, -.705); cz = PchipInterpolator((0, .3, .6, 1), (CZ, CZ, CZ + .014, CZ + .050))(t); r = PchipInterpolator((0, .10, .25, .6, .90, .92, 1), (.026, .060, .066, .059, .051, .0535, .053))(t)
        b = np.linspace(-np.pi, np.pi, 33); C = np.stack([cx, cy, cz], 1); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); rows = []
        for i in range(n):
            u = np.cross(D[i], (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, D[i]); v *= np.sign(v[2]); u *= np.sign(u[0])
            q = r[i] + (t[i] < .89) * (.0052 * np.exp(-((t[i] - .52) / .15) ** 2) * np.sin(58 * t[i] + 1.6 * np.sin(b + SEED)) + .0036 * np.sin(34 * t[i] + 2.4 * np.sin(b * 2 + s)) * sm(.1, .3, t[i]) + .0034 * np.sin(4 * b + SEED + 3 * t[i])); rows.append(C[i] + np.outer(np.sin(b) * q, u) + np.outer(np.cos(b) * q * .84, v))
        P = np.array(rows); G.surf(m, P, cuv(P[..., 0], P[..., 1]), True); E = P[-1]; c = E[:-1].mean(0) - D[-1] * .035; I = np.array([E, E * .78 + c * .22 - D[-1] * .02, np.repeat(c[None], 33, 0)]); G.surf(T, I, np.stack([I[..., 0] * 5, I[..., 1] * 5], -1), True, True)
    # the corduroy collar: stands at the neck, folds over and falls to two points
    b = np.linspace(.20, 2 * np.pi - .20, 61); fr = sm(-.15, 1.0, np.cos(b)); pt = sm(.80, .985, np.cos(b)); base = -.064 - .020 * fr
    ring = lambda dr, h: np.stack([np.sin(b) * (.069 + dr), base + h, CZ + np.cos(b) * (.054 + dr * 1.05)], -1)
    drop = .050 + .026 * fr + .030 * pt; P = [ring(-.002, .0), ring(.001, .018), ring(.005, .036), ring(.011, .043), ring(.019, .040), ring(.030, .029), ring(.042 + .004 * fr, .028 - drop * .45), ring(.056 + .004 * fr, .028 - drop), ring(.053 + .004 * fr, .026 - drop), ring(.027, .020 - drop * .4), ring(.014, .030)]
    P = np.array(P); U = np.stack([np.repeat((b * .075 * 14)[None], len(P), 0), np.linspace(0, 1.6, len(P))[:, None] * np.ones((1, 61))], -1); both(M["collar"], P, U)
    N = np.array([ring(-.0025, .040), ring(-.004, .015), ring(-.012, -.02), np.repeat(np.array([[0, -.11, CZ]]), 61, 0)]); both(T, N, np.stack([np.repeat((b * .4)[None], 4, 0), np.linspace(0, .5, 4)[:, None] * np.ones((1, 61))], -1))
    # storm flap with studs, and the brass zip beside it
    z = lambda x, y, d=0.0: float(front(x, y)) + d; g = M["gold"]
    patch(m, .008, .066, -.845, -.100, .0060, 5, 34); [turned(g, (.044, y, z(.044, y, .0050)), 1, [(.0001, 0)], k=4) if False else dome(g, (.044, y, z(.044, y, .0052)), (0, 0, 1), .0072, .0036, n=4, k=18) for y in (-.135, -.265, -.395, -.525, -.655, -.785)]
    patch(M["tape"], -.017, .012, -.835, -.098, .0016, 3, 34)
    for i, y in enumerate(np.arange(-.828, -.108, .0062)): cb(g, (-.0035 + (.0013 if i % 2 else -.0013), y, z(-.0035, y, .0030)), (.0058, .0036, .0030), .0006)
    def slider(y): q = z(-.0035, y); cb(g, (-.0035, y, q + .0065), (.0120, .0165, .0060), .002); t = np.linspace(0, 2 * np.pi, 25); tube(g, [(-.0035 + .0105 * math.sin(v), y - .0195 - .0105 * math.cos(v), q + .0105 + .001 * math.cos(v)) for v in t], .0016, k=8)
    slider(-.112); slider(-.800)
    # bellows pockets with their flaps, and the slanted hand warmers above
    for s in (-1, 1):
        x0, x1 = sorted((s * .076, s * .182)); patch(m, x0, x1, -.762, -.585, .0170, round_=.011); patch(m, x0 - .006, x1 + .006, -.652, -.568, .0225, 8, 6, round_=.006); dome(g, (s * .129, -.632, z(s * .129, -.632, .0222)), (0, 0, 1), .0072, .0036, n=4, k=18)
        x0, x1 = sorted((s * .086, s * .110)); patch(m, x0, x1, -.440, -.285, .0062, 4, 14, slant=s * .034); x2, x3 = sorted((s * .108, s * .114)); patch(M["collar"], x2, x3, -.436, -.289, .0040, 2, 14, slant=s * .034, round_=.002)
    tube(M["tape"], [(-.020, -.050, CZ - .056), (-.016, -.018, CZ - .058), (0, -.002, CZ - .056), (.016, -.018, CZ - .058), (.020, -.050, CZ - .056)], .0032, k=8); return M
_J = []
def hang(M, x, y, z, turn=0.0):
    if not _J: _J.append(jacket())
    c, s = math.cos(turn), math.sin(turn); dc.place(M, _J[0], [[c, 0, s], [0, 1, 0], [-s, 0, c]], (x, y, z))
def cap(m, at, tilt):
    """A flat cap: the cloth swells over the band and runs forward onto the peak (+z)."""
    M = new(); q = M["t"]; a = np.linspace(-np.pi, np.pi, 49); F = np.cos(a); rows = []
    for y, rx, rz, dz in ((0, .083, .098, 0), (.010, .094, .110, .003), (.024, .103, .121, .008), (.036, .102, .120, .012), (.047, .090, .108, .012), (.054, .066, .080, .008), (.057, .036, .045, .002), (.058, .001, .001, 0)):
        yy = y * (1 - .45 * sm(.2, 1, F) * (y > .02)); rows.append(np.stack([np.sin(a) * rx, yy + .0016 * np.sin(5 * a + y * 90), dz + F * rz], -1))
    P = np.array(rows); G.surf(q, P, np.stack([P[..., 0] * 7, P[..., 2] * 7 + P[..., 1] * 7], -1), True)
    b = np.linspace(-.95, .95, 25); w = np.cos(b / .95 * np.pi / 2) ** .6; rim = lambda d, y: np.stack([np.sin(b) * (.085 + d * w * .5), y - .010 * w * (d > .01) + 0 * b, np.cos(b) * (.100 + d * w)], -1); R = np.array([rim(-.004, .012), rim(.028, .010), rim(.050, .004), rim(.054, .000), rim(.050, -.003), rim(.0, .001)]); both(q, R, np.stack([R[..., 0] * 7, R[..., 2] * 7], -1))
    c, s = math.cos(tilt), math.sin(tilt); dc.place(m, {"tweed": q}, [[c, -s, 0], [s, c, 0], [0, 0, 1]], at)
def coat_stand():
    O = dc.coatstand(); O = O[0] if isinstance(O, tuple) else O; M = new(); [dc.place(M, {n: O[o]}) for n, o in (("pole", "timber"),)]
    b = O["brass"]; keep = [t for t in b.T if not all(b.V[v][0][2] > .19 and b.V[v][0][1] < 1.52 for v in t)]; q = new()["q"]; q.V += b.V; q.T += keep; used = sorted({v for t in keep for v in t}); at = {v: i for i, v in enumerate(used)}; B = M["brass"]; k = len(B.V); B.V += [b.V[v] for v in used]; B.T += [tuple(at[v] + k for v in t) for t in keep]
    hang(M, 0, 1.655, .030); cap(M, (-.125, 1.70, -.02), .12); return out(M)
# ---------- the range cooker ----------
KET = (-.25, .927, .30); CUPS = [(.02, .915, .47, -.5), (.44, .915, .40, .6)]; TOP = -.30
SPOUT = (KET[0] + .118 * math.cos(.5), KET[1] + .166, KET[2] + .118 * math.sin(.5))
def cooker():
    M = new(); e, st, bk = M["enamel"], M["steel"], M["black"]; w = 1.0
    cb(bk, (0, .05, .29), (w - .04, .10, .54), .004); cb(e, (0, .49, .31), (w, .78, .62), .018); cb(bk, (0, .897, .31), (w + .01, .035, .63), .006); lid = [(0, 0), (.17, 0), (.175, .006), (.175, .018), (.168, .030), (.150, .043), (.09, .057), (.04, .062), (.001, .0625)]
    turned(st, (.20, .915, .30), 1, lid, k=64); tube(st, [(.12, .965, .30), (.13, 1.000, .30), (.145, 1.008, .30), (.255, 1.008, .30), (.27, 1.000, .30), (.28, .965, .30)], .009, k=12)
    U = new(); turned(U["steel"], (0, 0, 0), 1, lid, k=64); turned(U["steel"], (0, 0, 0), 1, [(.17, 0), (.15, -.002), (.001, -.002)][::-1], k=64); tube(U["steel"], [(-.08, .050, 0), (-.07, .085, 0), (-.055, .093, 0), (.055, .093, 0), (.07, .085, 0), (.08, .050, 0)], .009, k=12)
    t = math.radians(97); dc.place(M, U, [[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]], (-.25, 1.098, .062 + .062)) if False else dc.place(M, U, [[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]], (-.25, 1.100, .112))      # the left lid, up against the back
    [cb(st, (-.25 + x, .925, .105), (.030, .030, .040), .005) for x in (-.05, .05)]; turned(st, (-.25, .9145, .30), 1, [(.158, 0), (.158, .006), (.150, .008), (.146, .008)], k=64); turned(M["plate"], (-.25, .9145, .30), 1, [(.146, .008), (.144, .0110), (.001, .0110)], k=64, flat=True)
    for x, y, h in ((-.25, .66, .24), (.22, .66, .24), (-.25, .33, .32), (.22, .33, .32)):
        cb(e, (x, y, .632), (.43, h, .035), .014); tube(st, [(x - .14, y + h / 2 - .045, .650), (x - .137, y + h / 2 - .045, .682), (x - .125, y + h / 2 - .045, .690), (x + .125, y + h / 2 - .045, .690), (x + .137, y + h / 2 - .045, .682), (x + .14, y + h / 2 - .045, .650)], .0105, k=14); [cb(st, (x - s * .19, y + s * h * .25, .652), (.035, .045, .012), .004) for s in (-1, 1)]
    [dome(st, (x, .835, .622), (0, 0, 1), .026, .024, n=6, k=24) for x in (-.36, -.18, 0, .18, .36)]; tube(st, [(-.52, .86, .60), (-.518, .86, .655), (-.50, .86, .67), (.50, .86, .67), (.518, .86, .655), (.52, .86, .60)], .012, k=14); cb(e, (0, 1.06, .012), (w, .30, .024), .008)
    fittings.kettle(M, KET, -.5); [fittings.mug(M, *q) for q in CUPS]
    # a tea towel over the rail
    x = np.linspace(-.115, .115, 15); P = np.array([np.stack([x, np.full(15, y) + .003 * np.sin(x * 30), z + .004 * np.sin(x * 42 + 2 * y) * (1 if y < .84 else 0)], -1) for y, z in ((.62, .655), (.70, .656), (.80, .656), (.86, .655), (.8745, .664), (.8748, .674), (.86, .6855), (.78, .687), (.66, .689), (.55, .690))]); both(M["cloth"], P + (.215 - .0, 0, 0), np.zeros(P.shape[:2] + (2,)))
    O = new(); dc.place(O, M, t=(0, 0, TOP)); return out(O)
# ---------- the radio ----------
RY = .75
def radio():
    M = new(); w = M["wood"]; cb(w, (0, .12, 0), (.40, .22, .15), .016); w.V = [(p, n, ((p[0] * 2.2, (p[1] + p[2]) * 2.2) if abs(n[0]) < .8 else (p[2] * 2.2, p[1] * 2.2))) for p, n, _ in w.V]; cb(M["cream"], (0, .12, .077), (.365, .188, .006), .002)
    [tube(M["brass"], [(-.165, .052 + i * .0135, .082), (-.015, .052 + i * .0135, .082)], .0028, k=8) for i in range(11)]; pic(M["dial"], .085, .165, .15, .062, .0815, (0, 1, 1, 0))
    for x in (.045, .125): K = new(); turned(K["brass"], (0, 0, 0), 1, [(.024, 0), (.024, .010), (.022, .014), (.019, .016), (.018, .022), (.001, .023)], k=40); dc.place(M, K, fittings.UP2OUT, (x, .075, .080)); cb(M["black"], (x, .086, .1032), (.003, .010, .001), .0003)
    [cb(M["black"], (x, .006, 0), (.04, .014, .10), .004) for x in (-.15, .15)]; tube(M["bark"], [(-.14, .226, 0), (-.132, .250, 0), (-.112, .266, 0), (-.08, .270, 0), (.08, .270, 0), (.112, .266, 0), (.132, .250, 0), (.14, .226, 0)], .011, k=14); tube(M["steel"], [(.17, .225, -.05), (.29, .48, -.05)], .0028, k=8); outdoor.ball(M["steel"], (.29, .48, -.05), .007)
    O = new(); dc.place(O, M, t=(0, RY, 0)); return out(O)
ITEMS = {"coatStand": coat_stand, "rangeCooker": cooker, "radioBase": radio}
# ---------- art, upright ----------
def fbm(n, seed, ks=(4, 9, 21, 47, 100)): return sum(G.noise(n, k, seed + i) / 1.6 ** i for i, k in enumerate(ks))
_W = []
def wax(which):
    if not _W:
        n = 2048; px = n / CELL; X = lambda x: (x / CELL + .5) * n; Y = lambda y: (.04 - y) * px; seams = Image.new("L", (n, n)); h = ImageDraw.Draw(seams); st = Image.new("L", (n, n)); d = ImageDraw.Draw(st); ao = Image.new("L", (n, n)); o = ImageDraw.Draw(ao)
        def seam(P, two=False, off=.0045):
            h.line([(X(a), Y(b)) for a, b in P], fill=255, width=5)
            for (ax, ay), (bx, by) in zip(P, P[1:]):
                L = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / L, -(bx - ax) / L
                for sd in ((off, -off) if two else (off,)):
                    for k in range(int(L / .0052)): f, e = k * .0052 / L, (k * .0052 + .0034) / L; d.line((X(ax + (bx - ax) * f + nx * sd), Y(ay + (by - ay) * f + ny * sd), X(ax + (bx - ax) * e + nx * sd), Y(ay + (by - ay) * e + ny * sd)), fill=255, width=3)
        seam([(.062, -.105), (.062, -.840)]); seam([(-.022, -.10), (-.022, -.84)]); seam([(-.32, -.838), (.32, -.838)]); seam([(-.32, -.822), (.32, -.822)])
        for s in (-1, 1):
            seam([(s * .10, -.075), (s * .150, -.14), (s * .176, -.21), (s * .182, -.30)], True); seam([(s * .172, -.668), (s * .30, -.668)]); seam([(s * .172, -.655), (s * .30, -.655)]); a, b = s * .076, s * .182
            seam([(a, -.65), (a, -.757), (b, -.757), (b, -.65)]); seam([(a - s * .006, -.575), (a - s * .006, -.647), (b + s * .006, -.647), (b + s * .006, -.575)]); seam([(a - s * .006, -.575), (b + s * .006, -.575)]); seam([(s * .086, -.285), (s * .120, -.440)]); seam([(s * .110, -.285), (s * .144, -.440)]); seam([(s * .086, -.285), (s * .110, -.285)])
            o.rectangle((X(min(a, b) - .006), Y(-.650), X(max(a, b) + .006), Y(-.668)), fill=230); o.rectangle((X(min(a, b) - .004), Y(-.758), X(max(a, b) + .004), Y(-.770)), fill=190); o.line((X(s * .112), Y(-.285), X(s * .147), Y(-.440)), fill=220, width=16)
        o.rectangle((X(.063), Y(-.10), X(.070), Y(-.84)), fill=170); o.rectangle((X(-.02), Y(-.10), X(.010), Y(-.84)), fill=150)
        f = lambda im, r: np.asarray(im.filter(ImageFilter.GaussianBlur(r)), "float32") / 255; big = fbm(n, 3).astype("float32"); mid = fbm(n, 31, (14, 30, 64, 130)).astype("float32"); yy, xx = np.mgrid[0:n, 0:n].astype("float32"); wx = (xx + mid * 120) / n; wy = (yy + big * 160) / n
        def ridge(sd, k): q = np.asarray(Image.fromarray(fbm(n, sd, k).astype("float32")).transform((n, n), Image.AFFINE, (.45, .30, 0, -.30, 1.1, 340), Image.BILINEAR)); gy, gx = np.gradient(q); return f(Image.fromarray((np.clip(1 - np.abs(q) / (6 * np.hypot(gx, gy) + 1e-4), 0, 1) * np.clip(np.hypot(gx, gy) * 260 - .35, 0, 1) * 255).astype("uint8")), 2.2)
        cr = ridge(50, (7, 16, 33)) * np.clip(big * 1.6 + .55, 0, 1) + .6 * ridge(70, (15, 34, 70)) * np.clip(.4 - big * 1.8, 0, 1); cr = np.clip(cr, 0, 1); wear = f(seams, 7) * 2.2 * np.clip(mid * 1.6 + .7, 0, 1.3); grain = np.random.default_rng(4).normal(0, 1, (n, n)).astype("float32"); weave = np.sin(xx * 1.55) * np.sin(yy * 1.55)
        lum = 1 + .34 * big + .16 * mid + .13 * cr + .30 * np.clip(wear, 0, 1) - .55 * f(ao, 9) - .55 * f(seams, 1.2) + .018 * grain + .02 * weave; mud = np.clip((yy / px - .80) * 4, 0, 1) * np.clip(mid + .35, 0, 1) * .5; base = np.array((60, 59, 38), "float32"); worn = np.array((112, 104, 70), "float32"); k = np.clip(.16 * cr + .35 * wear, 0, .5)[..., None]
        c = (base * (1 - k) + worn * k) * lum[..., None]; c = c * (1 - mud[..., None]) + np.array((92, 78, 54)) * mud[..., None]; sk = f(st, .8)[..., None]; c = c * (1 - .75 * sk) + np.array((128, 116, 74)) * .75 * sk; _W.append(Image.fromarray(np.clip(c, 0, 255).astype("uint8")))
        hh = .5 + .20 * big + .10 * mid - .07 * cr - .22 * f(seams, 2.5) + .10 * f(st, 1) + .006 * weave; _W.append(G.bumps(Image.fromarray(np.clip(hh * 255, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)), 1.5))
    return _W[which]
def ribs(which, n=512, k=16):
    x = (np.arange(n) + .5) / n * k % 1; hgt = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); H = np.repeat(hgt[None], n, 0) + G.noise(n, 128, 8) * .16
    if which: gx = np.gradient(H, axis=1) * 5; gy = np.gradient(H, axis=0) * 5; N = np.dstack([-gx, gy, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True); return Image.fromarray(((N * .5 + .5) * 255).astype("uint8"))
    return Image.fromarray(np.clip(np.array((74, 50, 32)) * (.42 + .68 * H + G.noise(n, 24, 5) * .22)[..., None], 0, 255).astype("uint8"))
def tartan(n=512):
    """A plain check of our own in sand, green, brown and cream."""
    s = np.zeros((n, 3)); s[:] = (176, 156, 112)
    for a, b, c in ((.06, .30, (62, 74, 48)), (.36, .40, (232, 222, 192)), (.46, .70, (96, 66, 42)), (.55, .58, (168, 52, 36)), (.80, .83, (40, 40, 36)), (.88, .91, (40, 40, 36))): s[int(a * n):int(b * n)] = c
    y, x = np.mgrid[0:n, 0:n]; tw = (((x + y) // 2) % 2)[..., None]; im = np.where(tw, s[None], s[:, None]) * .55 + (s[None] + s[:, None]) * .225; return Image.fromarray(np.clip(im * .92, 0, 255).astype("uint8"))
def tweed(n=512):
    y, x = np.mgrid[0:n, 0:n]; c = x // 32; d = np.where(c % 2, x + y, x - y) // 4 % 2; r = np.random.default_rng(2).normal(0, 1, (n, n, 1)); im = np.where(d[..., None], (120, 104, 76), (78, 68, 50)) * (1 + .13 * r + .5 * G.noise(n, 40, 3)[..., None])
    im = np.where(((x % 128) < 3)[..., None] | ((y % 128) < 3)[..., None], im * .5 + np.array((120, 60, 34)) * .5, im); return Image.fromarray(np.clip(im, 0, 255).astype("uint8"))
ART = {"waxJacket": lambda: wax(0), "waxJacketNormal": lambda: wax(1), "cordRib": lambda: ribs(0), "cordRibNormal": lambda: ribs(1), "tartan": tartan, "tweed": tweed}
