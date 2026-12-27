"""Toy farm machines for the trophy cabinet, our own designs without maker names: forage harvester, square baler, combine and direct seeder.
Metres at full size, y up, driving towards +x; the cabinet places them small."""
import math, numpy as np
import decor as dc, tractor as tr, replica as rp
pi = math.pi; cb = dc.cbox
def flat(m, pts, out):
    """A flat face, turned towards out."""
    P = [np.array(p, float) for p in pts]; n = sum((np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)), np.zeros(3)); L = np.linalg.norm(n)
    if L < 1e-9: return
    n /= L
    if np.dot(n, out) < 0: P = P[::-1]; n = -n
    k = len(m.V); m.V += [(tuple(p), tuple(n), (0, 0)) for p in P]; m.T += [(k, k + i, k + i + 1) for i in range(1, len(P) - 1)]
def ears(P):
    """Triangles of a simple outline that runs anticlockwise."""
    I = list(range(len(P))); T = []; x = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 2:
        for q in range(len(I)):
            a, b, c = I[q - 1], I[q], I[(q + 1) % len(I)]
            if x(P[a], P[b], P[c]) > 1e-12 and not any(min(x(P[a], P[b], P[o]), x(P[b], P[c], P[o]), x(P[c], P[a], P[o])) >= 0 for o in I if o not in (a, b, c)): T.append((a, b, c)); I.pop(q); break
        else: raise ValueError("outline crosses itself")
    return T
def slab(m, prof, z0, z1, r=.03):
    """A side outline (x, y) as thick as z0 to z1, with its rims bevelled."""
    P = [np.array(p, float) for p in prof]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    n = len(P); N = [np.array((d[1], -d[0])) / np.hypot(*d) for d in (P[(i + 1) % n] - P[i] for i in range(n))]; I = []
    for i in range(n): b = N[i - 1] + N[i]; I.append(P[i] - b / max(np.dot(b, N[i]), .35) * r)
    for i in range(n):
        j = (i + 1) % n; o = (*N[i], 0); q = lambda p, z: (p[0], p[1], z); flat(m, [q(P[i], z0 + r), q(P[j], z0 + r), q(P[j], z1 - r), q(P[i], z1 - r)], o)
        for z, s in ((z0, -1), (z1, 1)): flat(m, [q(P[i], z - s * r), q(P[j], z - s * r), q(I[j], z), q(I[i], z)], (N[i][0], N[i][1], s))
    for z, s in ((z0, -1), (z1, 1)):
        for t in ears(I): flat(m, [(I[a][0], I[a][1], z) for a in t], (0, 0, s))
def both(f):
    for s in (1, -1): f(s)
def disc(m, c, r, w, k=16): tr.revolve(m, c, [(.001, -w / 2), (r * .8, -w / 2), (r, 0), (r * .8, w / 2), (.001, w / 2)], k)
def roller(m, x, y, z0, z1, r, k=12): tr.revolve(m, (x, y, 0), [(.001, z0), (r, z0), (r, z1), (.001, z1)], k)
def small_wheel(M, x, z, R, w, rim="rim", k=20):
    tr.smooth_revolve(M["tyre"], (x, R, z), [(R * .55, -w * .42), (R * .85, -w / 2), (R * .97, -w * .36), (R, 0), (R * .97, w * .36), (R * .85, w / 2), (R * .55, w * .42)], k)
    both(lambda s: tr.revolve(M[rim], (x, R, z), [(R * .56, s * w * .40), (R * .42, s * w * .22), (.001, s * w * .30)][::s], max(k // 2, 10)))
def cab(M, x0, x1, y0, y1, h, lean=.16):
    """A big glass cab with pillars, a roof, a seat, lamps, a beacon and mirrors."""
    yt = y1 - .20; slab(M["glass"], [(x0, y0), (x1 - lean, y0), (x1, y0 + .55), (x1 - .10, yt), (x0, yt)], -h, h, .05)
    slab(M["roof"], [(x0 - .10, yt), (x1 + .06, yt), (x1 + .14, yt + .09), (x1 - .05, y1), (x0, y1)], -h - .06, h + .06, .05)
    for s in (1, -1):
        for a, b in (((x0 + .02, y0), (x0 + .02, yt)), ((x1 - .12, yt), (x1 - .02, y0 + .55)), ((x1 - .02, y0 + .55), (x1 - lean - .02, y0)), (((x0 + x1) / 2 - .12, y0), ((x0 + x1) / 2 - .12, yt))): dc.tube(M["black"], [(*a, s * (h - .01)), (*b, s * (h - .01))], .035, k=6)
        cb(M["tLamp"], (x1 + .10, yt + .07, s * h * .62), (.05, .09, .26), .01); dc.tube(M["black"], [(x1 - .1, yt - .05, s * h), (x1 + .22, yt - .05, s * (h + .30)), (x1 + .22, yt - .25, s * (h + .30))], .018, k=5); cb(M["black"], (x1 + .22, yt - .42, s * (h + .30)), (.05, .40, .20), .015)
    cb(M["seat"], (x0 + .42, y0 + .42, 0), (.44, .14, .50), .04); cb(M["seat"], (x0 + .20, y0 + .78, 0), (.12, .66, .48), .04); cb(M["black"], (x0 + .5, y0 + .2, 0), (.3, .4, .3), .03); dc.tube(M["black"], [(x1 - .42, y0, 0), (x1 - .62, y0 + .72, 0)], .035, k=6)
    dc.tube(M["black"], [(x1 - .62 + .06 * math.cos(a), y0 + .74 + .06 * math.cos(a), .19 * math.sin(a)) for a in np.linspace(0, 2 * pi, 13)], .018, k=5); dc.lathe(M["amber"], (x0 + .08, y1, h * .7), [(.05, 0), (.05, .10), (.03, .14), (.001, .15)], k=8)
def ladder(M, x, y0, y1, z, w=.42):
    for d in (0, w): dc.tube(M["black"], [(x + d, y0, z + .12), (x + d, y1, z)], .022, k=5)
    for i in range(5): k = i / 4.4 + .05; cb(M["black"], (x + w / 2, y0 + (y1 - y0) * k, z + .12 * (1 - k)), (w, .03, .10), .008)
def rail(M, x0, x1, y, z, h=.55, posts=3):
    for d in (.5, 1): dc.tube(M["black"], [(x0, y + h * d, z), (x1, y + h * d, z)], .016, k=5)
    for i in range(posts): x = x0 + (x1 - x0) * i / (posts - 1); dc.tube(M["black"], [(x, y, z), (x, y + h, z)], .016, k=5)
def grille(M, x, y, z, w, h, s, n=6):
    cb(M["black"], (x, y, z), (w, h, .03), .01)
    for i in range(n): cb(M["frame"], (x, y - h / 2 + h * (i + .5) / n, z + s * .02), (w * .94, h * .05, .02), .004)

def forager():
    M = dc.new(); b, fr = M["body"], M["frame"]
    both(lambda s: tr.wheel(M, 0, s * 1.18, .95, .72, .50, 16)); both(lambda s: tr.wheel(M, -3.0, s * 1.12, .66, .50, .34, 14))
    slab(b, [(.05, 1.15), (.05, 2.02), (-.75, 2.12), (-1.0, 2.46), (-3.3, 2.40), (-4.15, 2.10), (-4.35, 1.70), (-4.30, 1.10), (-3.75, 1.05), (-3.55, 1.42), (-2.45, 1.42), (-2.2, 1.0), (-.9, 1.0), (-.8, 1.15)], -1.12, 1.12, .07)
    cb(fr, (-1.6, .82, 0), (4.6, .36, .90), .04); roller(fr, 0, .95, -1.1, 1.1, .16); roller(fr, -3.0, .66, -1.0, 1.0, .12); cb(fr, (.2, 1.2, 0), (1.5, .5, 1.5), .04)
    for s in (1, -1):
        tr.fender(b, 0, .95, 1.06, s * .80, s * 1.50, 25, 165, n=12); grille(M, -3.45, 1.92, s * 1.125, .95, .55, s); grille(M, -1.75, 2.0, s * 1.125, 1.1, .34, s, 4); cb(M["trim2"], (-1.75, 1.62, s * 1.125), (2.0, .10, .012), .004)
        for x in (-1.0, -2.5): cb(M["black"], (x, 1.85, s * 1.121), (.018, .82, .006), .002)
        cb(M["red"], (-4.36, 1.62, s * .85), (.03, .14, .30), .01); rail(M, -2.3, -1.1, 2.44, s * .95, .42)

    cb(M["black"], (-4.33, 1.45, 0), (.05, .50, 1.3), .02); [cb(fr, (-4.36, 1.28 + i * .085, 0), (.03, .022, 1.24), .005) for i in range(5)]
    cab(M, -.55, 1.15, 1.70, 3.35, .88); cb(M["black"], (.30, 1.62, 0), (1.8, .16, 1.86), .03); ladder(M, .92, .62, 1.72, .98); dc.tube(M["steel"], [(-2.9, 2.35, .55), (-2.9, 2.95, .55), (-3.0, 3.05, .55)], .07, k=8)
    # the spout: turret, a long arch over the back, and its flap
    dc.lathe(M["black"], (-.98, 2.3, 0), [(.36, 0), (.36, .22), (.28, .28), (.001, .28)], k=16); C = rp.bez([(-.98, 2.5), (-1.0, 3.15), (-1.25, 3.72), (-1.9, 4.08), (-3.0, 4.22), (-4.0, 4.08), (-4.6, 3.72)], 5); n = len(C); rows = []
    for i, p in enumerate(C):
        d = np.subtract(C[min(i + 1, n - 1)], C[max(i - 1, 0)]); d = d / np.hypot(*d); q = np.array((-d[1], d[0])); h = .20 - .06 * i / (n - 1); w = .24 - .05 * i / (n - 1); rows.append([(p[0] + q[0] * u * h, p[1] + q[1] * u * h, v * w) for u, v in ((1, .7), (.7, 1), (-.7, 1), (-1, .7), (-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7))])
    tr.loft(b, rows); a = np.array(C[-1]); slab(M["black"], [(a[0] + .10, a[1] + .20), (a[0] - .34, a[1] - .12), (a[0] - .50, a[1] - .48), (a[0] - .42, a[1] - .50), (a[0] - .20, a[1] - .20), (a[0] + .06, a[1] - .06)], -.20, .20, .02); dc.tube(M["steel"], [(-1.12, 2.62, 0), (-2.3, 3.9, 0)], .045, k=6)
    # a maize header with toothed drums and snouts
    H = M["head"]; slab(fr, [(.95, .55), (.95, 1.25), (1.75, 1.05), (1.75, .40)], -.50, .50, .03); slab(H, [(1.70, .30), (1.70, 1.18), (1.86, 1.22), (2.02, .60), (2.02, .30)], -2.45, 2.45, .03); dc.tube(H, [(1.95, 1.55, -2.35), (1.95, 1.55, 2.35)], .05, k=8)
    for z in (-2.3, -1.15, 0, 1.15, 2.3): dc.tube(H, [(1.80, 1.15, z), (1.95, 1.55, z)], .035, k=6)
    for z in (-1.72, -.58, .58, 1.72):
        dc.lathe(M["black"], (2.42, .28, z), [(.44, 0), (.44, .06), (.24, .10), (.24, .62), (.17, .70), (.001, .72)], k=18)
        for y in (.33, .55, .78):
            for i in range(14): a = i * 2 * pi / 14; r = .53 if y < .4 else .33; cb(M["steel"], (2.42 + r * math.cos(a), y, z + r * math.sin(a)), (.07, .025, .07), .006)
    for z in (-2.36, -1.15, 0, 1.15, 2.36): L = lambda x, y, w, h: [(x, y + h * math.sin(t), z + w * math.cos(t)) for t in np.linspace(0, pi, 7)] + [(x, y, z + w)]; tr.loft(H, [L(2.0, .24, .17, .62), L(2.6, .22, .16, .42), L(3.15, .18, .09, .20), L(3.45, .15, .02, .05)])
    return M

def baler():
    M = dc.new(); b, fr = M["body"], M["frame"]
    for s in (1, -1):
        for x in (-.75, -1.85): tr.wheel(M, x, s * 1.12, .56, .46, .30, 14)
        # side doors: a big rounded panel, a dark one and the twine box
        slab(b, [(1.55, 1.10), (1.72, 1.55), (1.45, 2.25), (.75, 2.66), (-1.95, 2.66), (-2.75, 2.30), (-2.75, 1.32), (.70, 1.20)], *sorted((s * .82, s * 1.02)), .05); slab(M["trim2"], [(1.35, 1.52), (1.38, 1.62), (-2.55, 1.78), (-2.55, 1.66)], *sorted((s * 1.018, s * 1.032)), .004)
        for x in (.55, -.75, -1.95): cb(M["black"], (x, 2.02, s * 1.021), (.022, 1.05, .008), .002)
        slab(M["black"], [(1.18, 1.72), (.72, 1.75), (.72, 2.48), (1.0, 2.36), (1.22, 2.05)], *sorted((s * 1.015, s * 1.035)), .006); cb(M["amber"], (-2.70, 1.98, s * 1.03), (.10, .10, .02), .004); cb(M["red"], (-2.90, 1.52, s * .86), (.05, .14, .22), .01); cb(M["black"], (-1.3, 1.10, s * 1.05), (2.0, .07, .50), .02)
        small_wheel(M, 1.62, s * 1.32, .27, .16, k=16); dc.tube(fr, [(1.62, .30, s * 1.28), (1.15, .75, s * 1.05)], .04, k=6)
    cb(fr, (-.6, 1.30, 0), (4.2, .70, 1.62), .05); cb(b, (-.55, 2.58, 0), (3.2, .22, 1.66), .06); cb(M["black"], (-1.55, 2.74, 0), (1.25, .16, 1.3), .05); roller(fr, -.75, .56, -1, 1, .10); roller(fr, -1.85, .56, -1, 1, .10); cb(fr, (-1.3, .78, 0), (1.7, .22, .9), .03)
    for i in range(6): cb(fr, (-1.95 + i * .16, 2.84, 0), (.05, .06, 1.1), .01)     # the knotter's fans
    rail(M, -2.7, -2.05, 2.60, .80, .45, 2); rail(M, -2.7, -2.05, 2.60, -.80, .45, 2); ladder(M, -2.62, .75, 2.60, 1.02, .36)
    # flywheel, drive shaft and drawbar
    slab(b, [(1.30, 1.15), (1.30, 2.40), (1.75, 2.15), (1.98, 1.60), (1.98, 1.15)], -.78, .78, .06)
    P = dc.new(); tr.revolve(P["black"], (0, 0, 0), [(.001, -.10), (.44, -.10), (.46, 0), (.44, .10), (.001, .10)], 24); [cb(P["trim2"], (.30 * math.cos(a), .30 * math.sin(a), .105), (.10, .10, .015), .004) for a in np.arange(5) * 2 * pi / 5]; dc.place(M, P, [[0, 0, 1], [0, 1, 0], [-1, 0, 0]], (2.12, 1.42, 0))
    dc.tube(M["trim2"], [(2.2, 1.42, 0), (3.2, 1.10, 0), (4.0, .98, 0)], .085, k=10); dc.tube(M["black"], [(3.05, 1.15, 0), (3.2, 1.10, 0)], .12, k=10)
    both(lambda s: dc.tube(fr, [(1.2, 1.0, s * .62), (2.4, .82, s * .50), (3.6, .62, s * .10)], .085, k=8)); cb(fr, (3.75, .60, 0), (.65, .16, .26), .03); roller(M["steel"], 4.12, .60, -.07, .07, .13, 14); dc.tube(M["black"], [(3.3, .60, .22), (3.3, .10, .22)], .05, k=8); cb(M["black"], (3.3, .04, .22), (.26, .05, .26), .01)
    for i, z in enumerate((-.08, 0, .08)): dc.tube(M["black" if i % 2 else "red"], rp.bez([(1.9, 1.95, z), (2.6, 1.75, z), (3.3, 1.35, z), (3.9, 1.15, z)], 4), .02, k=5)
    # the pickup: drum, tines, bands and a crop roller
    roller(M["black"], 1.62, .52, -1.10, 1.10, .20); roller(M["steel"], 2.02, .82, -1.05, 1.05, .09); slab(M["head"], [(1.05, .42), (1.05, 1.05), (1.55, 1.05), (1.85, .80), (1.62, .28)], 1.10, 1.17, .02); slab(M["head"], [(1.05, .42), (1.05, 1.05), (1.55, 1.05), (1.85, .80), (1.62, .28)], -1.17, -1.10, .02)
    for i, z in enumerate(np.linspace(-1.02, 1.02, 18)):
        for a in (0, 1.6, 3.2, 4.8): a += i % 2 * .8; dc.tube(M["steel"], [(1.62 + .18 * math.cos(a), .52 + .18 * math.sin(a), z), (1.62 + .36 * math.cos(a - .25), .52 + .36 * math.sin(a - .25), z)], .012, k=3)
    # the chute with a bale leaving it
    both(lambda s: dc.tube(fr, [(-2.7, 1.05, s * .62), (-4.6, .88, s * .62)], .045, k=6)); [roller(M["steel"], x, .98 - (-2.9 - x) * .09, -.60, .60, .055, 10) for x in (-3.0, -3.4, -3.8, -4.2, -4.55)]; slab(M["black"], [(-2.76, .95), (-2.76, 2.25), (-2.86, 2.25), (-2.86, .95)], -.80, .80, .02)
    S = dc.new(); cb(S["straw"], (0, 0, 0), (1.75, .86, 1.16), .05)
    for z in np.linspace(-.46, .46, 6): dc.tube(S["trim2"], [(-.885, -.43, z), (-.885, .43, z), (-.87, .438, z), (.87, .438, z)], .012, k=4)
    q = -.088; dc.place(M, S, [[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]], (-3.78, 1.44, 0)); return M

def combine():
    M = dc.new(); b, fr = M["body"], M["frame"]
    both(lambda s: tr.wheel(M, 0, s * 1.42, 1.0, .74, .52, 16)); both(lambda s: tr.wheel(M, -3.9, s * 1.25, .64, .46, .33, 14)); roller(fr, 0, 1.0, -1.3, 1.3, .20); roller(fr, -3.9, .64, -1.2, 1.2, .13)
    slab(b, [(.80, 1.42), (.80, 2.18), (.30, 2.30), (.18, 3.30), (-3.6, 3.30), (-4.75, 2.92), (-5.10, 2.30), (-5.10, 1.62), (-4.62, 1.36), (-3.10, 1.42), (-2.70, 1.18), (-1.15, 1.18), (-1.0, 1.42)], -1.38, 1.38, .08); cb(fr, (-2.0, 1.15, 0), (4.4, .60, 1.5), .05)
    for s in (1, -1):
        tr.fender(M["black"], 0, 1.0, 1.10, s * 1.05, s * 1.72, 30, 150, n=10); cb(M["trim2"], (-1.9, 2.02, s * 1.385), (5.3, .09, .012), .004); cb(M["black"], (-1.9, 1.94, s * 1.385), (5.3, .05, .012), .004)
        for x in (-.95, -2.45, -3.75): cb(M["black"], (x, 2.32, s * 1.381), (.024, 1.72, .008), .002)
        grille(M, -4.25, 2.62, s * 1.385, .72, .50, s); grille(M, -3.1, 2.72, s * 1.385, .95, .62, s, 7); cb(M["red"], (-5.12, 2.0, s * 1.15), (.03, .22, .18), .01); rail(M, -3.5, -2.55, 3.30, s * 1.15, .45)
        dc.tube(M["black"], [(-1.6, 1.7, s * 1.40), (-1.2, 1.7, s * 1.40)], .02, k=5)
    # the grain tank, opened out and heaped
    T0, T1 = (-.05, -2.45, 1.20, 3.28), (.15, -2.65, 1.42, 3.82); ring = lambda a, d=0: [(a[0] - d, a[3], a[2] - d), (a[1] + d, a[3], a[2] - d), (a[1] + d, a[3], -a[2] + d), (a[0] - d, a[3], -a[2] + d)]; A, B = ring(T0), ring(T1); A2, B2 = ring(T0, .05), ring(T1, .05); mid = np.array((-1.25, 3.5, 0))
    for i in range(4): j = (i + 1) % 4; o = (np.array(A[i]) + A[j]) / 2 - mid; o[1] = 0; flat(M["black"], [A[i], A[j], B[j], B[i]], o); flat(M["black"], [A2[i], A2[j], B2[j], B2[i]], -o); flat(M["black"], [B[i], B[j], B2[j], B2[i]], (0, 1, 0))
    rp.patch(M["straw"], lambda u, v: (-1.25 + (u * 2 - 1) * 1.28, 3.66 + .34 * (1 - abs(u * 2 - 1) ** 2) * (1 - abs(v * 2 - 1) ** 2) + .012 * math.sin(40 * u) * math.sin(37 * v), (v * 2 - 1) * 1.30), 16, 16, lambda p: (0, 1, 0))
    cab(M, .62, 2.25, 1.95, 3.72, .92, .22); cb(M["black"], (1.32, 1.86, 0), (1.75, .16, 1.95), .03); rail(M, .75, 1.75, 1.94, 1.22, .6, 3); cb(M["black"], (1.25, 1.88, 1.12), (1.1, .06, .34), .01); ladder(M, .95, .55, 1.90, 1.42)
    # the unloading auger, folded back, and the chopper
    dc.tube(b, rp.bez([(-.35, 2.95, 1.42), (-.38, 3.32, 1.55), (-.75, 3.42, 1.58), (-2.5, 3.36, 1.58), (-5.3, 3.22, 1.58)], 4), .17, k=12); dc.tube(M["black"], [(-5.28, 3.22, 1.58), (-5.55, 3.16, 1.58), (-5.72, 2.92, 1.58)], .19, k=12); cb(M["black"], (-4.3, 3.05, 1.45), (.08, .16, .3), .02)
    slab(M["black"], [(-4.55, 1.50), (-5.02, 1.72), (-5.42, 1.28), (-5.25, .92), (-4.65, 1.05)], -1.05, 1.05, .05); [slab(fr, [(-5.20, 1.10), (-5.48, .86), (-5.48, .80), (-5.20, .92)], z - .02, z + .02, .005) for z in np.linspace(-.9, .9, 9)]; dc.tube(M["steel"], [(-3.7, 3.28, -.6), (-3.7, 3.72, -.6), (-3.82, 3.80, -.6)], .07, k=8)
    # feeder house and header
    H = M["head"]; W = 3.25; slab(b, [(.75, 1.05), (.75, 1.78), (1.15, 1.80), (2.72, 1.05), (2.72, .42), (2.45, .42)], -.72, .72, .05); both(lambda s: dc.tube(M["steel"], [(.6, .95, s * .55), (2.1, .62, s * .55)], .05, k=6))
    slab(H, [(2.66, .22), (2.66, 1.28), (2.80, 1.28), (2.86, .46), (3.20, .26), (4.02, .20), (4.02, .13), (2.9, .13)], -W, W, .02); cb(H, (2.72, 1.32, 0), (.16, .10, 2 * W), .02)
    for s in (1, -1): slab(H, [(2.62, .12), (2.62, 1.34), (3.05, 1.30), (3.80, .92), (4.75, .16), (4.75, .10)], *sorted((s * W, s * (W + .12))), .03); dc.tube(H, [(2.75, 1.40, s * (W - .02)), (3.62, 1.22, s * (W - .02))], .05, k=6)
    roller(M["steel"], 3.12, .62, -W + .02, W - .02, .15, 14)
    for s in (1, -1):
        a = np.linspace(0, 12 * pi, 121); dc.tube(M["steel"], [(3.12 + .24 * math.cos(q), .62 + .24 * math.sin(q), s * (W - .05 - (W - .75) * q / a[-1])) for q in a], .035, k=4)
    for i in range(12): a = i * 2.4; dc.tube(M["steel"], [(3.12, .62, -.6 + i * .11), (3.12 + .28 * math.cos(a), .62 + .28 * math.sin(a), -.6 + i * .11)], .02, k=4)
    cb(M["steel"], (4.05, .165, 0), (.08, .02, 2 * W), .004); [slab(M["steel"], [(4.03, .13), (4.03, .20), (4.22, .165)], z - .035, z + .035, .008) for z in np.linspace(-W + .1, W - .1, 34)]
    c = (3.62, 1.16); dc.tube(M["black"], [(*c, -W + .05), (*c, W - .05)], .05, k=8); R = .52
    for i in range(6):
        a = i * pi / 3 + .3; p = (c[0] + R * math.cos(a), c[1] + R * math.sin(a)); dc.tube(M["trim2"], [(*p, -W + .06), (*p, W - .06)], .030, k=6)
        for z in np.linspace(-W + .1, W - .1, 5): dc.tube(M["trim2"], [(*c, z), (*p, z)], .022, k=4)
        for z in np.linspace(-W + .16, W - .16, 26): dc.tube(M["steel"], [(*p, z), (p[0] - .05, p[1] - .22, z)], .010, k=3)
    return M

def seeder():
    M = dc.new(); b, fr = M["body"], M["frame"]; W = 2.95
    for s in (1, -1): cb(fr, (.4, 1.02, s * .45), (4.6, .20, .16), .03); dc.tube(fr, [(2.3, 1.02, s * .45), (3.9, .66, s * .06)], .09, k=8)
    cb(fr, (4.05, .64, 0), (.55, .15, .24), .03); roller(M["steel"], 4.36, .64, -.07, .07, .13, 14); dc.tube(M["black"], [(3.4, .75, .25), (3.4, .10, .25)], .05, k=8); cb(M["black"], (3.4, .04, .25), (.26, .05, .26), .01)
    for i, z in enumerate((-.12, -.04, .04, .12)): dc.tube(M["black" if i % 2 else "body"], rp.bez([(1.8, 1.45, z), (2.6, 1.35, z), (3.4, 1.15, z), (4.0, 1.05, z)], 4), .02, k=5)
    # hopper: straight top, funnel, cover on hoops, steps and a rail
    box = lambda x0, x1, z, y: [(x0, y, z), (x1, y, z), (x1, y, -z), (x0, y, -z)]; rings = [box(-.25, .55, .55, 1.30), box(-1.25, 1.55, 1.42, 2.25), box(-1.25, 1.55, 1.42, 2.95)]
    for A, B in zip(rings, rings[1:]):
        for i in range(4): j = (i + 1) % 4; o = (np.array(A[i]) + A[j]) / 2 - (.15, 0, 0); o[1] = 0; flat(b, [A[i], A[j], B[j], B[i]], o)
    for y in (2.25, 2.92): cb(b, (.15, y, 0), (2.88, .08, 2.92), .02)
    for s in (1, -1): cb(M["trim2"], (.15, 2.60, s * 1.424), (2.3, .16, .012), .004); [cb(b, (x, 2.58, s * 1.43), (.06, .60, .05), .01) for x in (-1.15, 1.45)]
    rp.patch(M["black"], lambda u, v: (.15 + (u * 2 - 1) * 1.38, 2.94 + .26 * math.sin(pi * v) ** .8 + .012 * abs(math.sin(6 * pi * u)), (v * 2 - 1) * 1.40), 24, 10, lambda p: (0, 1, 0)); both(lambda s: flat(M["black"], [(.15 + s * 1.38, 2.94 + .26 * math.sin(pi * v) ** .8, (v * 2 - 1) * 1.40) for v in np.linspace(0, 1, 11)], (s, 0, 0)))
    ladder(M, 1.62, 1.05, 2.30, .70, .40); cb(M["black"], (1.85, 2.28, 0), (.55, .05, 1.6), .01); dc.tube(M["black"], [(1.62, 2.3, .80), (2.10, 2.3, .80), (2.10, 2.9, .80), (2.10, 2.9, -.80), (2.10, 2.3, -.80), (1.62, 2.3, -.80)], .02, k=5); cb(b, (.15, 1.22, 0), (1.1, .24, 1.0), .03); roller(M["black"], .95, 1.40, -.35, .35, .26, 16)
    # two rows of cutting discs, the tyre packer, the drills and the harrow
    for x, off in ((2.35, 0), (1.65, .20)):
        cb(b, (x + .1, .98, 0), (.16, .16, 2 * W), .02)
        for i in range(14):
            z = -W + .12 + off + i * .405; P = dc.new(); disc(P["steel"], (0, 0, 0), .30, .035, 16); disc(P["black"], (0, 0, .03), .08, .06, 8); q = .28 if off else -.28; dc.place(M, P, [[math.cos(q), 0, math.sin(q)], [0, 1, 0], [-math.sin(q), 0, math.cos(q)]], (x - .22, .30, z)); dc.tube(fr, [(x + .1, .95, z), (x + .02, .62, z), (x - .20, .32, z + .02)], .03, k=5)
    for i in range(10): small_wheel(M, .55, -W + .30 + i * (2 * W - .6) / 9, .43, .50, k=18)
    roller(fr, .55, .43, -W, W, .07, 8); cb(b, (.05, .98, 0), (.14, .16, 2 * W), .02); both(lambda s: dc.tube(fr, [(.05, .95, s * W), (.55, .43, s * W)], .05, k=6)); [cb(b, (.75, .98, s * 1.7), (3.6, .14, .14), .02) for s in (1, -1)]
    cb(b, (-1.35, 1.02, 0), (.18, .18, 2 * W), .02); cb(fr, (-1.95, .84, 0), (.10, .10, 2 * W), .02); D = (-1.62, 2.55); dc.tube(M["steel"], [(-.3, 1.3, 0), (-1.0, 1.25, 0), (-1.55, 1.40, 0), (D[0], 1.75, 0), (D[0], D[1], 0)], .10, k=10); dc.lathe(M["black"], (D[0], D[1], 0), [(.10, 0), (.34, .05), (.36, .16), (.22, .24), (.001, .26)], k=20)
    for i in range(20):
        z = -W + .12 + i * (2 * W - .24) / 19; x = -1.72 - .16 * (i % 2); [disc(M["steel"], (x, .24, z + s * .035), .24, .02, 14) for s in (1, -1)]; dc.tube(b, [(-1.35, .95, z), (x + .05, .55, z), (x, .26, z)], .035, k=5); small_wheel(M, x - .46, z, .17, .10, "trim2", 12); dc.tube(fr, [(x, .40, z), (x - .46, .17, z)], .025, k=4)
        a = pi / 2 + (i - 9.5) / 19 * 1.9 * pi; h = (D[0] - .34 * math.sin(a), D[1] + .10, -.34 * math.cos(a)); dc.tube(M["hose"], rp.bez([h, (D[0] - .55 * math.sin(a), D[1] - .15, z * .35), (-1.75, 1.6, z * .85), (x + .02, .95, z), (x - .02, .42, z)], 3), .028, k=5)
    cb(b, (-2.75, .80, 0), (.09, .09, 2 * W), .02); both(lambda s: dc.tube(b, [(-1.35, 1.02, s * 2.0), (-2.75, .80, s * 2.0)], .045, k=6)); both(lambda s: cb(M["red"], (-2.82, .98, s * 2.7), (.03, .22, .36), .01)); both(lambda s: cb(M["trim2"], (-2.80, .98, s * 2.35), (.03, .22, .26), .01))
    for z in np.linspace(-W + .06, W - .06, 30): dc.tube(M["steel"], [(-2.75, .80, z), (-2.82, .35, z), (-3.05, .04, z)], .013, k=4)
    return M
PAL = {"tLime": ((150, 186, 26), 0, .18), "tRed": ((178, 22, 20), 0, .18), "tStraw": ((214, 176, 92), 0, .8), "tHose": ((52, 56, 60), 0, .45)}
COMMON = {"rim": "tCream", "trim2": "tCream", "roof": "tCream", "straw": "tStraw", "hose": "tHose", "lamp": "tLamp", "silver": "tLamp"}
TOYS = {"forager": (forager, dict(COMMON, body="tLime", head="tRed", rim="tRed")), "baler": (baler, dict(COMMON, body="tBlue", head="tRed", rim="tCream")),
        "combine": (combine, dict(COMMON, body="tYellow", head="tRed", trim2="tCream", rim="tRed")), "seeder": (seeder, dict(COMMON, body="tRed", rim="tCream"))}
