"""A detailed scale tractor modelled from photographs of a toy: green and yellow row-crop tractor, front linkage, big glass cab.
Life size in metres, rear axle at x = 0, standing on y = 0, pointing to +x, right-hand side +z."""
import math, numpy as np
import mapbox_earcut as earcut
import decor as dc
from tractor import solid8, revolve, smooth_revolve, loft

pi = math.pi; FINE = True                        # False draws the small shelf version
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def patch(m, f, nu, nv, out, u=(0, 1), v=(0, 1)):
    """Skin over f(u, v); out is a direction (or a function of the point) the front must face."""
    U, V_ = np.linspace(*u, nu + 1), np.linspace(*v, nv + 1); e = 1e-3
    P = np.array([[f(a, b) for b in V_] for a in U], float); N = np.zeros_like(P)
    for i, a in enumerate(U):
        for j, b in enumerate(V_):
            n = np.cross(np.subtract(f(min(a + e, u[1]), b), f(max(a - e, u[0]), b)), np.subtract(f(a, min(b + e, v[1])), f(a, max(b - e, v[0])))); L = np.linalg.norm(n); N[i, j] = n / L if L > 1e-12 else 0
    c = P[nu // 2, nv // 2]; o = np.array(out(c) if callable(out) else out, float); flip = np.dot(N[nu // 2, nv // 2], o) < 0
    if flip: N = -N
    bad = np.linalg.norm(N, axis=2) < .5; N[bad] = o / np.linalg.norm(o)
    k = len(m.V); w = nv + 1; m.V += [(tuple(P[i, j]), tuple(N[i, j]), (0, 0)) for i in range(nu + 1) for j in range(w)]
    for i in range(nu):
        for j in range(nv):
            a, b, c_, d = k + i * w + j, k + i * w + j + 1, k + (i + 1) * w + j + 1, k + (i + 1) * w + j
            m.T += [(a, b, c_), (a, c_, d)] if flip else [(a, c_, b), (a, d, c_)]
            # grid order u x v: (d-a) x (b-a) is the natural normal
def plate(m, pts, place, thick=None, smooth=False):
    """A flat outline (x, y); place(x, y, side) puts it in space. With thick, both faces and the rim."""
    pts = np.array(pts, float); area = np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - pts[:, 1] * np.roll(pts[:, 0], -1))
    if area < 0: pts = pts[::-1]
    T = earcut.triangulate_float64(pts, np.array([len(pts)], np.uint32)).reshape(-1, 3); sides = [1] if thick is None else [1, -1]
    P = {s: np.array([place(x, y, s) for x, y in pts], float) for s in sides}
    for s in sides:
        q = P[s]; tri = q[T]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n = n * np.sign(np.sum(n * n.sum(0), 1))[:, None]; n = n.sum(0); n /= np.linalg.norm(n)
        want = n if thick is None else P[1].mean(0) - P[-1].mean(0) if s > 0 else P[-1].mean(0) - P[1].mean(0)
        if np.dot(n, want) < 0: n = -n
        k = len(m.V); m.V += [(tuple(p), tuple(n), (0, 0)) for p in q]
        for a, b, c in T: m.T.append((k + a, k + b, k + c) if np.dot(np.cross(q[b] - q[a], q[c] - q[a]), n) > 0 else (k + a, k + c, k + b))
    if thick is not None:
        A, B = P[1], P[-1]; mid = (A + B) / 2
        for i in range(len(pts)):
            j = (i + 1) % len(pts); q = [A[i], A[j], B[j], B[i]]; n = np.cross(q[1] - q[0], q[3] - q[0]); L = np.linalg.norm(n)
            if L < 1e-10: continue
            n /= L; e = pts[j] - pts[i]; o2 = np.array([e[1], -e[0]]); probe = np.array(place(*(pts[i] + o2 * .01), 1)) - A[i]
            if np.dot(n, probe) < 0: n = -n
            k = len(m.V); m.V += [(tuple(p), tuple(n), (0, 0)) for p in q]
            for t in ((0, 1, 2), (0, 2, 3)): m.T.append(tuple(k + x for x in t) if np.dot(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]), n) > 0 else (k + t[0], k + t[2], k + t[1]))
def bez(p, n=12):
    """Smooth curve through control points (Catmull-Rom)."""
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]
def oval(M, c, n, up, a, b, glass="lamp", ring="gloss"):
    """An oval work light in a dark surround."""
    n = np.array(n, float); n /= np.linalg.norm(n); up = np.array(up, float); r = np.cross(up, n); r /= np.linalg.norm(r); up = np.cross(n, r); c = np.array(c, float)
    f = lambda A, B, h: (lambda u, v: c + n * h * math.cos(v * pi / 2) + r * A * math.cos(u * 2 * pi) * math.sin(v * pi / 2) + up * B * math.sin(u * 2 * pi) * math.sin(v * pi / 2))
    patch(M[ring], f(a * 1.22, b * 1.3, .018), 20, 3, n, v=(.02, 1)); patch(M[glass], f(a, b, .034), 20, 4, n, v=(.02, 1))

# ---------- wheels ----------
def wheel(M, x, z, R, W, rim, lugs, rear):
    s = 1 if z > 0 else -1; h = W / 2; c = np.array((x, R, z)); ty = M["tyre"]
    H = R - rim; crown = .955
    prof = bez([(rim, -h * .74), (rim + .10 * H, -h * .90), (rim + .32 * H, -h * 1.02), (rim + .55 * H, -h * 1.04), (rim + .74 * H, -h * .99), (R * .925, -h * .86), (R * .945, -h * .5), (R * crown, 0), (R * .945, h * .5), (R * .925, h * .86), (rim + .74 * H, h * .99), (rim + .55 * H, h * 1.04), (rim + .32 * H, h * 1.02), (rim + .10 * H, h * .90), (rim, h * .74)], 3 if FINE else 1)
    smooth_revolve(ty, c, prof, 72)
    for side in (-1, 1):
        for q in (.16, .40) if FINE else (): smooth_revolve(ty, c, [(rim + (q + d) * H, side * h * (np.interp(q, (.10, .32, .55), (.90, 1.02, 1.04))) + side * e) for d, e in ((-.045, -.012), (-.02, .009), (.02, .009), (.045, -.012))], 60)
    pitch = 2 * pi / lugs; K = 7 if FINE else 3
    for i in range(lugs):
        for side in (-1, 1):
            a0 = (i + (.5 if side > 0 else 0)) * pitch; rows = []
            for t in np.linspace(0, 1, K + 1):                       # from the middle of the tread out and over the shoulder
                zz = side * h * np.interp(t, (0, .75, .9, 1), (-.05, .80, .97, 1.045)); ang = a0 + pitch * (1.18 * t ** .8)
                top = R * np.interp(t, (0, .7, .85, 1), (1.0, .994, .972, .905)); low = R * np.interp(t, (0, .7, .85, 1), (.945, .935, .90, .86)); wt = pitch * np.interp(t, (0, .15, 1), (.10, .125, .175)); wb = wt * 1.5
                P = lambda r, d, dz=0: c + np.array((r * math.cos(ang + d), r * math.sin(ang + d), zz + dz))
                out = side * W * .012 * sm((t - .8) / .2); rows.append([P(low, -wb), P(top, -wt, out), P(top, wt, out), P(low, wb)])
            Q = np.array(rows); mid = Q.mean((0, 1))
            for j in range(3):
                G = Q[:, j:j + 2]; n = dc.normals_grid(G)[K // 2, 0]; ref = G[K // 2].mean(0) - Q[K // 2].mean(0); ty.grid(G, np.zeros(G.shape[:2] + (2,)), flip=np.dot(n, ref) < 0)
            for e, inn in ((0, 1), (K, K - 1)):
                q = Q[e]; n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n); ref = Q[e].mean(0) - Q[inn].mean(0)
                if np.dot(n, ref) < 0: n = -n
                k = len(ty.V); ty.V += [(tuple(p), tuple(n), (0, 0)) for p in q]
                for t in ((0, 1, 2), (0, 2, 3)): ty.T.append(tuple(k + a for a in t) if np.dot(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]), n) > 0 else (k + t[0], k + t[2], k + t[1]))
    y = M["yellow"]; O = (0, 0, s)
    lip = [(rim * 1.045, h * .80), (rim * 1.05, h * .90), (rim * 1.02, h * .93), (rim * .985, h * .90), (rim * .96, h * .70)]
    f = lambda pr: (lambda u, v: (lambda r, d: c + np.array((r * math.cos(u * 2 * pi), r * math.sin(u * 2 * pi), s * d)))(*[np.interp(v * (len(pr) - 1), range(len(pr)), [q[i] for q in pr]) for i in (0, 1)]))
    sect = lambda pr, nv=None: patch(y, f(pr), 48, nv or len(pr) - 1, O)
    sect(bez(lip, 3))
    if rear:                                                         # bolted disc with deep scallops
        sect(bez([(rim * .96, h * .70), (rim * .93, h * .45), (rim * .90, h * .28)], 3))
        def disc(u, v):
            r = rim * lerp(.90, .34, v); lobe = sm((math.cos(8 * u * 2 * pi) + .35) / .8); w = sm(v / .22) * (1 - sm((v - .72) / .25)); d = h * (.28 + .22 * sm(v / .25) - .20 * lobe * w * (1 - .4 * v)); return c + np.array((r * math.cos(u * 2 * pi), r * math.sin(u * 2 * pi), s * d))
        patch(y, disc, 96, 11, O); hub = [(rim * .34, h * .50), (rim * .335, h * .66), (rim * .31, h * .70), (rim * .20, h * .71), (rim * .18, h * .78), (rim * .15, h * .80), (.002, h * .81)]; bolts, br = 10, .27
    else:                                                            # deep cone to a flat bolted ring
        sect(bez([(rim * .96, h * .70), (rim * .92, h * .48), (rim * .84, h * .33), (rim * .70, h * .20), (rim * .58, h * .15)], 4)); hub = [(rim * .58, h * .15), (rim * .57, h * .22), (rim * .42, h * .23), (rim * .40, h * .40), (rim * .37, h * .46), (rim * .20, h * .48), (rim * .17, h * .54), (.002, h * .55)]; bolts, br = 12, .49
        for i in range(20): a = i * pi / 10; dc.dome(y, tuple(c + np.array((rim * .76 * math.cos(a), rim * .76 * math.sin(a), s * h * .25))), O, .012, .012)
    for a, b in zip(hub, hub[1:]): sect([a, b])
    bz = h * (.70 if rear else .225)
    for i in range(bolts): a = i * 2 * pi / bolts; dc.dome(M["steel"], tuple(c + np.array((rim * br * math.cos(a), rim * br * math.sin(a), s * bz))), O, .017, .026)
    back = [(rim * 1.03, -h * .78), (rim * .92, -h * .5), (.12, -h * .35)]
    patch(y, f(back), 40, 2, (0, 0, -s))

# ---------- bonnet ----------
X0, XN, XF = 1.62, 3.70, 3.94                  # back edge, where the nose starts to curve, tip
def half(x): return np.interp(x, (X0, 2.5, 3.3, XN, XF), (.47, .455, .43, .405, .40))
def crown(x): return float(np.interp(x, np.linspace(X0, XF, 40), CR))
CR = np.interp(np.linspace(X0, XF, 40), (X0, 2.1, 2.7, 3.15, 3.5, 3.75, XF), (2.24, 2.195, 2.115, 2.025, 1.93, 1.85, 1.77)); CR = np.convolve(np.r_[[CR[0]] * 3, CR, [CR[-1]] * 3], np.ones(7) / 7, "valid"); CR[0] = 2.24
def shoulder(x): return crown(x) - np.interp(x, (X0, 3.1, XF), (.18, .16, .09))
def skirt(x): return np.interp(x, (X0, 2.0, 2.5, 3.0, 3.4, XN), (1.42, 1.42, 1.50, 1.48, 1.28, 1.02))
def nose(q): return XF - .24 * abs(q) ** 2.3    # front edge in plan, q = z / half width
def side(x, t, d=0):
    """Side skin, t from the skirt (0) to the shoulder (1), standing d proud."""
    w = half(x) * (1 - .05 * (1 - t) ** 2); return (x, lerp(skirt(x), shoulder(x), t), w + d)
def lid(x, a, d=0):
    """Top skin, a from the shoulder (0) to the centre line (1)."""
    th = a * pi / 2; ys, yc, w = shoulder(x), crown(x), half(x); raise_ = .022 * sm((a - .52) / .10) * (1 - sm((x - 3.3) / .4))
    return (x, ys + (yc - ys) * math.sin(th) ** .80 + raise_ + d * math.sin(th), (w + d * math.cos(th)) * math.cos(th) ** .62 if th < pi / 2 else 0.)
def mir(f, s): return lambda u, v: (lambda p: (p[0], p[1], p[2] * s))(f(u, v))
def split(t): return 3.46 - .44 * t            # slanted joint between the green side and the black nose
def face(q, t, d=0):
    """Front of the nose, q across (-1 to 1), t up; meets the side skin at q = 1."""
    x = nose(q); a = abs(q); sh = shoulder(x); th = math.acos(min(a, 1) ** (1 / .62)); y = lerp(.98, sh + (crown(x) - sh) * math.sin(th) ** .80, t); return (x + d - .035 * (1 - t), y, q * .405 * (1 - .05 * (1 - t) ** 2))
def bonnet(M):
    g, y, b, bl = M["green"], M["yellow"], M["gloss"], M["black"]
    for s in (1, -1):
        O = (0, .15, s)
        patch(g, mir(lambda u, v: side(lerp(X0, split(v), u), v), s), 26, 10, O)
        patch(b, mir(lambda u, v: side(lerp(split(v), XN, u), v), s), 12, 10, O)
        patch(g, mir(lambda u, v: lid(lerp(X0, nose(math.cos(v * pi / 2) ** .62), u), v), s), 36, 18, (0, 1, .6 * s))
        # stripe with its dark underline, tapering to the front
        ta = lambda u: lerp(1, .12, sm((u - .25) / .75))
        patch(bl, mir(lambda u, v: side(lerp(X0 + .01, 3.44, u), .985 - .15 * ta(u) * (1 - v) - .02, .0025), s), 30, 1, O)
        patch(y, mir(lambda u, v: side(lerp(X0 + .01, 3.48, u), .995 - .105 * ta(u) * (1 - v), .005), s), 30, 1, O)
        # pairs of air slots, panel joints
        for i in range(2):
            for lo, hi in ((.18, .44), (.50, .76)): patch(bl, mir(lambda u, v, i=i, lo=lo, hi=hi: side(2.68 + i * .15 + .095 * u - .13 * lerp(lo, hi, v) , lerp(lo, hi, v), .004), s), 2, 3, O); patch(g, mir(lambda u, v, i=i, lo=lo, hi=hi: side(2.68 + i * .15 + .022 * u - .13 * lerp(lo, hi, v), lerp(lo, hi, v), .016 * (1 - u) + .004), s), 1, 3, O)
        patch(bl, mir(lambda u, v: side(split(v) - .007 + .010 * u, v, .003), s), 1, 10, O)
        patch(bl, mir(lambda u, v: side(lerp(X0, 2.52, u), .40 + .008 * v, .002), s), 16, 1, O)
        patch(bl, mir(lambda u, v: lid(lerp(X0 + .02, 3.55, u), .075 + .010 * v, .002), s), 30, 1, (0, 1, s))
        # headlamp: a clear lens running from the nose round to the side
        def lens(u, v, d=0):
            top, bot = .985, lerp(.66, .955, sm((u - .45) / .55))
            t = lerp(bot, top, v)
            if u < .5: return face(lerp(.12, 1, u * 2), t, .008 + d)
            return side(lerp(XN, 3.24, u * 2 - 1), t, .008 + d)
        patch(M["silver"], mir(lambda u, v: lens(u, v, -.004), s), 30, 6, (.6, 0, s)); patch(M["lens"], mir(lambda u, v: lens(u, v, .010), s), 30, 6, (.6, 0, s))
        for u, r in ((.16, .058), (.355, .054), (.60, .036)):
            p = np.array(lens(u, .5, .003)); n = np.cross(np.subtract(lens(u, .8), lens(u, .2)), np.subtract(lens(u + .03, .5), lens(u - .03, .5))); n *= np.sign(n[0] + n[2]) / np.linalg.norm(n); p[2] *= s; n[2] *= s; dc.dome(bl, tuple(p), n, r * 1.10, .004, n=3, k=20); dc.dome(M["silver"], tuple(p), n, r, .008, n=3, k=20); dc.dome(bl, tuple(p), n, r * .62, .011, n=3, k=18); dc.dome(M["lamp"], tuple(p), n, r * .52, .018, n=4, k=16)
        for u in (.26, .47): dc.tube(bl, [tuple(np.array(lens(u, v, .003)) * (1, 1, s)) for v in np.linspace(0, 1, 5)], .005, k=5)
        for v in (0, 1): dc.tube(bl, [tuple(np.array(lens(u, v, .004)) * (1, 1, s)) for u in np.linspace(0, 1, 24)], .006, k=5)
        oval(M, np.array(face(.62 * s, .30, .012)), (1, 0, .3 * s), (0, 1, 0), .040, .028)
    patch(b, lambda u, v: face(lerp(-1, 1, u), v), 28, 8, (1, 0, 0))
    for i in range(-7, 8):                                           # grille ribs
        q = i * .115
        dc.tube(bl, [face(q * lerp(.80, 1, t), t * .62 + .01, .006) for t in np.linspace(0, 1, 7)], .011, k=5)
    dc.tube(b, [face(q, .64, .012) for q in np.linspace(-.98, .98, 22)], .012, k=6)
    plate(g, [(-.045, -.05), (.045, -.05), (.05, -.04), (.05, .04), (.045, .05), (-.045, .05), (-.05, .04), (-.05, -.04)], lambda x, y_, s: (XF + (.018 if s > 0 else -.02), 1.52 + y_, x), .02)
    oval(M, (XF - .016, 1.30, 0), (1, 0, 0), (0, 1, 0), .034, .024)
    dc.cbox(bl, (X0 + .05, 1.72, 0), (.10, .84, .84), .03)

# ---------- cab ----------
FLOOR, HEAD = 1.50, 3.02
def zc(y): return lerp(.70, .80, (y - FLOOR) / (HEAD - FLOOR))
def xf(y): return 1.52 - .10 * max((y - FLOOR) / (HEAD - FLOOR), 0) ** 1.5
def xr(y): return -.22 + .05 * math.sin(pi * np.clip((y - 1.9) / 1.1, 0, 1))
DOOR = [(xf(1.40), 1.40), (1.18, 1.36), (1.02, 1.42)] + [(1.24 * math.cos(math.radians(a)) + .02, 1.03 + 1.24 * math.sin(math.radians(a))) for a in range(34, 98, 7)] + [(-.19, 2.29)] + [(xr(y), y) for y in np.linspace(2.36, HEAD, 6)] + [(xf(y), y) for y in np.linspace(HEAD, 1.52, 9)]
def cab(M):
    b, bl, gl, g = M["black"], M["gloss"], M["glass"], M["green"]
    for s in (1, -1):
        plate(gl, DOOR, lambda x, y, _: (x, y, s * zc(y)))
        T = gl.T[-(len(DOOR) - 2):]; k = min(min(t) for t in T)                    # outward normals
        for i in range(k, len(gl.V)): p, n, u = gl.V[i]; gl.V[i] = (p, (0, -.06, s), u)
        gl.T[-len(T):] = [t if np.dot(np.cross(np.subtract(gl.V[t[1]][0], gl.V[t[0]][0]), np.subtract(gl.V[t[2]][0], gl.V[t[0]][0])), (0, 0, s)) > 0 else (t[0], t[2], t[1]) for t in T]
        ring = [np.array((x, y, s * zc(y))) for x, y in DOOR + DOOR[:1]]; dc.tube(b, ring, .040, k=8)
        cx = np.mean([p for p in ring], 0); dc.tube(bl, [p + (cx - p) * .035 + (0, 0, s * .022) for p in ring], .016, k=6)
        dc.tube(b, [(xf(y) - .005, y, s * (zc(y) + .004)) for y in np.linspace(1.40, HEAD, 9)], .062, k=10)
        dc.tube(b, [(xr(y), y, s * zc(y)) for y in np.linspace(2.0, HEAD, 9)], .055, k=10)
        dc.cbox(b, (1.36, 2.02, s * (zc(2.02) + .035)), (.15, .035, .03), .01); dc.dome(M["steel"], (1.40, 1.95, s * (zc(1.95) + .02)), (0, 0, s), .022, .018)
        dc.tube(b, bez([(1.10, 1.52, s * .86), (1.12, 1.9, s * .87), (1.10, 2.2, s * .80)], 6), .014, k=6)
    zt = lambda y: zc(y) - .02
    scr = lambda y0, y1, d=0: (lambda u, v: (lambda y, q: (xf(y) + .10 * (1 - q * q) + d, y, q * zt(y)))(lerp(y0, y1, v), lerp(-1, 1, u)))
    patch(gl, scr(1.62, HEAD), 14, 8, (1, 0, 0)); patch(gl, lambda u, v: (lambda y, q: (xr(y) - .06 * (1 - q * q), y, q * zt(y)))(lerp(2.05, HEAD, v), lerp(-1, 1, u)), 10, 6, (-1, 0, 0))
    patch(b, scr(1.36, 1.66, .02), 14, 2, (1, 0, 0)); patch(b, scr(HEAD - .07, HEAD, .012), 14, 1, (1, 0, 0))
    for y in (2.05, HEAD): dc.tube(b, [(xr(y) - .06 * (1 - q * q), y, q * zt(y)) for q in np.linspace(-1, 1, 9)], .035, k=8)
    w = scr(1.62, HEAD, .025); dc.tube(b, [w(.30, .98), w(.34, .7), w(.60, .22)], .010, k=6); dc.tube(b, [w(.42, .62), w(.66, .10)], .013, k=5); dc.cbox(b, w(.30, .97), (.05, .06, .10), .015)
    # floor, seat, wheel, console
    dc.cbox(M["frame"], (.62, 1.44, 0), (1.60, .10, 1.30), .03); dc.cbox(b, (-.12, 1.76, 0), (.16, .62, 1.30), .05)
    M_seat = M["seat"]; dc.cbox(b, (.30, 1.62, 0), (.40, .26, .38), .05); dc.cbox(M_seat, (.36, 1.80, 0), (.54, .14, .54), .06); dc.cbox(M_seat, (.08, 2.14, 0), (.15, .66, .52), .07, tilt=.12); dc.cbox(M_seat, (.02, 2.56, 0), (.11, .20, .30), .05)
    for s in (1, -1): dc.cbox(M_seat, (.36, 2.02, s * .34), (.44, .07, .10), .03)
    dc.cbox(b, (.66, 2.00, .44), (.40, .10, .20), .04); dc.dome(M["amber"], (.80, 2.05, .44), (0, 1, 0), .026, .05); dc.tube(b, [(.68, 2.04, .40), (.70, 2.18, .40)], .02, k=8); dc.cbox(M["screen"], (1.00, 2.30, .50), (.035, .20, .28), .012); dc.tube(b, [(.86, 2.02, .48), (.98, 2.24, .50)], .015, k=6)
    dc.cbox(b, (1.34, 1.74, 0), (.22, .60, .30), .07); dc.tube(b, [(1.30, 1.92, 0), (1.06, 2.20, 0)], .045, k=10)
    c = np.array((1.02, 2.24, 0)); e = np.array((.80, .60, 0)); zz = np.array((0, 0, 1)); dc.tube(b, [c + .20 * (math.cos(a) * e + math.sin(a) * zz) for a in np.linspace(0, 2 * pi, 33)], .018, k=8)
    for a in (.5, 2.64, 4.71): dc.tube(b, [c - (.03 * .6, -.03 * .8, 0), c + .20 * (math.cos(a) * e + math.sin(a) * zz)], .014, k=6)
    dc.dome(b, tuple(c), (-.6, .8, 0), .05, .03)
    # roof
    def slab(y, dx0, dx1, hz, r):
        o = []; x0, x1 = -.42 + dx0, 1.80 - dx1
        for cx, cz, a in ((1, 1, 0), (0, 1, 90), (0, -1, 180), (1, -1, 270)):
            for t in np.linspace(0, 90, 9): o.append(((x1 - r if cx else x0 + r) + r * math.cos(math.radians(a + t)), y, cz * (hz - r) + r * math.sin(math.radians(a + t))))
        o = [(x + (.10 * (1 - (z / hz) ** 2) if x > 1.2 else 0), y_, z) for x, y_, z in o]; return o + [o[0]]
    loft(b, [slab(3.00, .20, .28, .72, .14), slab(3.02, .08, .12, .84, .18), slab(3.06, .02, .03, .91, .22), slab(3.13, 0, .01, .93, .24), slab(3.17, .01, .02, .925, .24)])
    loft(g, [slab(3.165, -.02, 0, .95, .25), slab(3.20, -.03, -.01, .96, .26), slab(3.24, .0, .03, .93, .26), slab(3.285, .10, .16, .84, .26), slab(3.315, .30, .42, .64, .26), slab(3.325, .55, .75, .36, .2)])
    dc.cbox(g, (.55, 3.318, 0), (1.0, .02, .7), .009)
    for z in (-.72, -.50, .50, .72): oval(M, (1.83 + .10 * (1 - (z / .93) ** 2) - .05 * (abs(z) > .6) - .015, 3.095, z), (1, -.12, .25 * np.sign(z) * (abs(z) > .6)), (0, 1, 0), .082, .042)
    for s in (1, -1):
        for x in (1.42, -.22): oval(M, (x, 3.10, s * .925), (0, -.1, s), (0, 1, 0), .075, .040)
        for z in (.42, .68): oval(M, (-.415, 3.10, s * z), (-1, -.1, 0), (0, 1, 0), .075, .040)
        dc.tube(b, bez([(1.50, 3.05, s * .90), (1.56, 3.06, s * 1.02), (1.57, 3.20, s * 1.05), (1.57, 3.40, s * 1.05)], 6), .020, k=8)     # beacons
        dc.lathe(b, (1.57, 3.39, s * 1.05), [(.050, 0), (.052, .02), (.040, .03)], k=16); dc.lathe(M["amber"], (1.57, 3.415, s * 1.05), [(.046, 0), (.056, .03), (.055, .10), (.040, .145), (.002, .16)], k=18)
        # mirrors
        dc.tube(b, bez([(1.44, 2.93, s * .80), (1.60, 2.97, s * .98), (1.64, 2.94, s * 1.16), (1.62, 2.80, s * 1.22)], 6), .022, k=8); dc.tube(b, [(1.46, 2.52, s * .78), (1.60, 2.55, s * 1.12)], .013, k=6)
        dc.cbox(b, (1.61, 2.60, s * 1.22), (.10, .50, .25), .045); dc.cbox(M["silver"], (1.556, 2.68, s * 1.22), (.006, .28, .20), .002); dc.cbox(M["silver"], (1.556, 2.43, s * 1.22), (.006, .12, .20), .002)
        dc.cbox(b, (1.56, 2.16, s * .80), (.10, .05, .16), .015); dc.dome(M["silver"], (1.60, 2.17, s * .90), (1, 0, .2 * s), .052, .05); dc.dome(M["amber"], (1.60, 2.07, s * .89), (1, 0, .4 * s), .036, .045)
    dc.dome(M["yellow"], (1.52, 3.285, 0), (0, 1, 0), .15, .085, n=7, k=24); dc.lathe(g, (1.52, 3.22, 0), [(.19, 0), (.19, .05), (.165, .075), (.12, .08)], k=24)

# ---------- everything else ----------
def arch(M, mat, x, y, R, z0, z1, a0, a1, n, t=.03, lip=.03, sweep=0):
    """Mudguard with a rolled outer edge. z0 is the inner edge."""
    s = 1 if z1 > z0 else -1; rows = []
    for k_, a in enumerate(np.linspace(a0, a1, n)):
        a_ = math.radians(a); r = R + sweep * (k_ / (n - 1)) ** 2; w = abs(z1 - z0)
        prof = [(0, 0), (t, 0), (t * 1.1, w * .5), (t, w - lip * 1.6), (t * .6, w - lip * .5), (-lip * .3, w), (-lip * 1.3, w), (-lip * 1.2, w - .014), (-lip * .2, w - lip * .8), (0, w - lip * 1.8), (0, 0)]
        rows.append([(x + (r + d) * math.cos(a_), y + (r + d) * math.sin(a_), z0 + s * z) for d, z in prof])
    P = np.array(rows); mm = M[mat]
    for j in range(len(rows[0]) - 1):
        G = P[:, j:j + 2]; nn = dc.normals_grid(G)[n // 2, 0]; ref = G[n // 2].mean(0) - P[n // 2, :-1].mean(0); mm.grid(G, np.zeros(G.shape[:2] + (2,)), flip=np.dot(nn, ref) < 0)
    for e, a in ((0, a0), (-1, a1)):
        a_ = math.radians(a); r = R + sweep * (e != 0); plate(mm, prof[:-1], lambda d, z, _: (x + (r + d) * math.cos(a_), y + (r + d) * math.sin(a_), z0 + s * z))
def cyl(m, x, z, prof, k=28): dc.lathe(m, (x, 0, z), prof, k=k)
def rest(M):
    b, bl, g, k, st = M["black"], M["gloss"], M["green"], M["frame"], M["steel"]; RR, FR, FX = 1.03, .82, 2.92
    for s in (1, -1):
        arch(M, "green", 0, RR, RR + .11, s * .56, s * .86, 22, 150, 28, .05, .02); arch(M, "black", 0, RR, RR + .10, s * .84, s * 1.30, 24, 168, 34, .045, .05)
        wall = [(1.02, 1.42)] + [(math.cos(a) * (RR + .11), RR + math.sin(a) * (RR + .11)) for a in np.radians(np.linspace(22, 150, 24))] + [(-.90, 1.42)]
        plate(g, wall, lambda x, y, q: (x, y, s * (.585 + .02 * q)), .04)
        arch(M, "black", FX, FR, FR + .10, s * .66, s * 1.20, 38, 168, 26, .028, .035, .05)
        dc.tube(b, bez([(FX - .1, FR + .15, s * .52), (FX - .12, FR + .70, s * .56), (FX - .05, FR + .93, s * .80)], 6), .035, k=8)
        dc.cbox(M["red"], (-1.05, 1.62, s * 1.12), (.05, .13, .24), .02); dc.cbox(M["amber"], (-1.04, 1.62, s * .95), (.05, .12, .09), .02); dc.dome(M["red"], (-.70, 1.93, s * 1.305), (0, 0, s), .035, .02)
        dc.tube(k, [(0, RR, s * .2), (0, RR, s * .75)], .17, k=16); dc.tube(k, [(FX, FR, s * .1), (FX, FR, s * .72)], .11, k=14); dc.dome(k, (FX, FR, s * .58), (0, 0, s), .23, .16)
        dc.tube(st, [(FX - .24, FR + .03, s * .14), (FX - .24, FR + .03, s * .62)], .025, k=10); dc.tube(k, [(FX - .24, FR + .03, s * .55), (FX, FR, s * .60)], .04, k=8)
        # front casting that sweeps down behind the wheel to the linkage
        cast = [(2.30, 1.52), (2.30, 1.30)] + [(FX + .10 - .62 * math.cos(a), .80 + .60 * math.sin(a)) for a in np.linspace(.75, 2.75, 12)] + [(3.62, .70), (4.00, .66), (4.06, .74), (4.06, .98), (3.90, 1.04), (3.74, 1.10), (3.56, 1.36), (3.20, 1.56), (2.80, 1.60)]
        plate(g, cast, lambda x, y, q: (x, y, s * (.375 + .035 * q)), .07)
        # lower link arms with hooks
        hook = bez([(3.96, .70), (4.12, .66), (4.30, .74), (4.46, .92), (4.56, 1.10), (4.66, 1.15), (4.74, 1.08), (4.73, .98)], 6)[:-1] + [np.array((4.73, .98))] + [np.array(p) for p in ((4.69, .985), (4.68, 1.04), (4.64, 1.06), (4.62, 1.00), (4.60, .93))] + bez([(4.55, .85), (4.42, .68), (4.28, .56), (4.10, .52), (3.96, .56)], 6)
        plate(g, [tuple(p) for p in hook], lambda x, y, q: (x, y, s * (.36 + .10 * (x - 3.96)) + .028 * q), .05)
        dc.dome(st, (4.10, .61, s * .41), (0, 0, s), .040, .03); dc.dome(st, (4.62, 1.10, s * .455), (0, 0, s), .028, .02)
        dc.tube(st, [(3.98, .92, s * .27), (4.30, .66, s * .37)], .030, k=10); dc.tube(k, [(3.94, .95, s * .27), (4.14, .79, s * .32)], .048, k=12)
        dc.tube(st, [(-.45, .74, s * .26), (-1.20, .70, s * .42)], .038, k=10); dc.dome(st, (-1.22, .70, s * .42), (0, 0, s), .065, .045); dc.dome(st, (-1.22, .70, s * .42), (0, 0, -s), .065, .045)
        dc.tube(st, [(-.45, 1.45, s * .28), (-.92, 1.38, s * .33), (-.98, .74, s * .37)], .028, k=10)
    for x, y, l, h, w in ((.75, 1.02, 2.0, .56, .52), (2.35, 1.02, 1.6, .50, .50), (-.32, 1.10, .46, .62, .56)): dc.cbox(k, (x, y, 0), (l, h, w), .06)
    dc.dome(k, (FX, FR, 0), (1, 0, 0), .24, .24); dc.dome(k, (FX, FR, 0), (-1, 0, 0), .24, .24)
    dc.cbox(g, (3.98, .82, 0), (.20, .40, .70), .03); dc.cbox(g, (4.09, .72, 0), (.05, .16, .46), .02); dc.cbox(k, (4.10, .93, 0), (.05, .10, .24), .015)
    top = bez([(4.00, 1.00), (4.12, 1.12), (4.26, 1.34), (4.38, 1.44), (4.47, 1.40), (4.46, 1.30)], 5) + [np.array(p) for p in ((4.42, 1.31), (4.41, 1.36), (4.37, 1.36))] + bez([(4.32, 1.26), (4.20, 1.04), (4.10, .96)], 5)
    for z in (-.05, .05): plate(g, [tuple(p) for p in top], lambda x, y, q: (x, y, z + .016 * q), .03)
    dc.tube(st, [(4.03, 1.0, -.09), (4.03, 1.0, .09)], .026, k=10)
    # exhaust, right-hand side
    X, Z = 1.80, .66
    cyl(b, X, Z, [(.10, 1.02), (.16, 1.06), (.165, 1.10), (.165, 1.12), (.178, 1.13), (.178, 1.17), (.168, 1.18), (.168, 1.80), (.175, 1.81), (.175, 1.85), (.16, 1.89), (.115, 1.99), (.095, 2.06)], 32)
    cyl(b, X, Z, [(.060, 2.03), (.060, 2.95)], 20); cyl(b, X, Z, [(.094, 2.05), (.102, 2.07), (.102, 2.74), (.094, 2.77), (.062, 2.78)], 24)
    for i in range(9): dc.cbox(bl, (X + .100, 2.14 + i * .066, Z), (.010, .028, .09), .003)
    dc.tube(b, bez([(X, 2.90, Z), (X, 3.00, Z), (X - .03, 3.08, Z + .02), (X - .12, 3.13, Z + .05)], 6), .062, k=16); dc.tube(k, bez([(X, 1.10, Z - .02), (X + .02, 1.00, Z - .10), (X + .1, .98, .30)], 6), .085, k=14)
    # air intake, left-hand side
    dc.cbox(b, (1.82, 2.36, -.66), (.12, .62, .26), .035)
    for i in range(8): dc.cbox(bl, (1.885, 2.12 + i * .068, -.66), (.012, .036, .21), .004)
    dc.cbox(b, (1.80, 1.86, -.62), (.16, .44, .20), .05)
    # tool and battery box with its pads, right; steps and tank, left
    dc.cbox(b, (1.28, 1.03, .74), (.52, .80, .40), .05); dc.cbox(b, (1.28, 1.44, .72), (.62, .05, .46), .02)
    for i, (x, y) in enumerate(((1.20, 1.28), (1.34, 1.04), (1.20, .80))): dc.cbox(bl, (x, y, .945), (.20, .13, .03), .012); dc.cbox(b, (x, y, .965), (.11, .06, .03), .010)
    dc.cbox(b, (1.28, .60, .80), (.40, .05, .26), .02); dc.cbox(b, (.72, .92, .50), (.70, .56, .36), .08)
    dc.cbox(b, (.92, .98, -.56), (1.10, .62, .44), .10)
    for i in range(4): dc.cbox(k, (1.62, .56 + i * .27, -(.90 - i * .05)), (.40, .035, .24), .012)
    for x in (1.43, 1.81): dc.tube(b, [(x, .54, -.84), (x, 1.40, -.68)], .020, k=6)
    dc.tube(b, bez([(1.86, 1.35, -.86), (1.88, 1.8, -.90), (1.86, 2.1, -.84), (1.70, 2.14, -.80)], 6), .017, k=8)
    dc.tube(st, [(-.52, 1.28, 0), (-1.14, 1.20, 0)], .036, k=10); dc.tube(st, [(-.5, .92, 0), (-.72, .92, 0)], .04, k=12); dc.cbox(k, (-.72, .58, 0), (.40, .07, .16), .02); dc.cbox(b, (-.52, 1.45, 0), (.08, .22, .46), .03)
    for z in (-.14, 0, .14): dc.dome(M["red"], (-.565, 1.46, z), (-1, 0, 0), .022, .03)

def tractor():
    M = dc.new(); bonnet(M)
    for s in (1, -1): wheel(M, 0, s * .97, 1.03, .66, .52, 20, True); wheel(M, 2.92, s * .93, .82, .60, .42, 18, False)
    cab(M); rest(M); return M
PAL = {"green": ((30, 112, 34), 0, .16), "yellow": ((248, 184, 0), 0, .25), "tyre": ((23, 23, 24), 0, .8), "black": ((17, 17, 18), 0, .55), "gloss": ((9, 9, 10), 0, .14), "frame": ((40, 42, 43), 0, .55), "steel": ((186, 188, 190), 1, .28), "silver": ((236, 239, 242), .25, .14),
       "lamp": ((244, 246, 240), 0, .06), "amber": ((240, 104, 10), 0, .12), "seat": ((52, 54, 56), 0, .8), "screen": ((30, 60, 74), 0, .1), "red": ((176, 14, 12), 0, .18)}
