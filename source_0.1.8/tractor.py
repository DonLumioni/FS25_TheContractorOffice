"""The award: a detailed model tractor on a panelled walnut pedestal. Metres, y up, front +z; the tractor points to +x."""
import math, numpy as np
import decor as dc, walls as w

def solid8(m, P):
    """Box from eight corners: P[i][j][k] for low/high of three directions."""
    P = np.array(P, float); mid = P.reshape(-1, 3).mean(0)
    for ax in range(3):
        for side in (0, 1):
            q = np.take(P, side, axis=ax); q = [q[0, 0], q[1, 0], q[1, 1], q[0, 1]]
            n = np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[3] - q[0]); n /= max(np.linalg.norm(n), 1e-9)
            if np.dot(n, sum(q) / 4 - mid) < 0: q = q[::-1]; n = -n
            k = len(m.V); m.V += [(tuple(p), tuple(n), (0, 0)) for p in q]; m.T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
def revolve(m, c, prof, k=40):
    """Turned about the axle (z). prof is (radius, z); each stretch keeps its own crease."""
    a = np.linspace(0, 2 * math.pi, k + 1)
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        P = np.array([[(c[0] + r * math.cos(t), c[1] + r * math.sin(t), c[2] + z) for t in a] for r, z in ((r0, z0), (r1, z1))])
        n = np.array([z1 - z0, -(r1 - r0)]); n = n / np.hypot(*n); want = np.array([n[0], 0, n[1]])   # left of travel is outside
        m.grid(P, np.zeros(P.shape[:2] + (2,)), flip=np.dot(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]), want) < 0)
def smooth_revolve(m, c, prof, k=40):
    a = np.linspace(0, 2 * math.pi, k + 1); P = np.array([[(c[0] + r * math.cos(t), c[1] + r * math.sin(t), c[2] + z) for t in a] for r, z in prof])
    mid = len(prof) // 2; n = dc.normals_grid(P)[mid, 0]; m.grid(P, np.zeros(P.shape[:2] + (2,)), flip=n[0] < 0)
def loft(m, rows, ends=True):
    """Skin over a run of matching outlines (each a list of points)."""
    P = np.array(rows, float); mid = P.reshape(-1, 3).mean(0); r, c = P.shape[0] // 2, P.shape[1] // 2
    n = dc.normals_grid(P)[r, c]; m.grid(P, np.zeros(P.shape[:2] + (2,)), flip=np.dot(n, P[r, c] - mid) < 0)
    if ends:
        for row in (P[0], P[-1]):
            o = row.mean(0); n = np.cross(row - o, np.roll(row, -1, 0) - o).sum(0); n /= np.linalg.norm(n); s = np.dot(n, o - mid) < 0
            if s: n = -n
            k = len(m.V); m.V += [(tuple(p), tuple(n), (0, 0)) for p in row]
            for i in range(1, len(row) - 1):
                t = (k, k + i, k + i + 1); a, b, d = row[0], row[i], row[i + 1]
                m.T.append(t if np.dot(np.cross(b - a, d - a), n) > 0 else (t[0], t[2], t[1]))
def hood(x, half, y0, y1, r, n=8):
    """Open outline of a bonnet slice, up one side, over the top with round shoulders and down the other."""
    pts = [(x, y0, half)] + [(x, y1 - r + r * math.sin(t), half - r + r * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)]
    crown = [(x, y1 + .02 * math.sin(math.pi * s), (half - r) * (1 - 2 * s)) for s in (.25, .5, .75)]
    return pts + crown + [(x, y, -z) for x, y, z in pts[::-1]]

def wheel(M, x, z, R, width, rim, lugs):
    s = 1 if z > 0 else -1; h = width / 2; c = (x, R, z)
    prof = [(rim, -h * .82), (rim + .10 * R, -h * .97), (R * .80, -h), (R * .90, -h * .93), (R * .945, -h * .72), (R * .955, 0), (R * .945, h * .72), (R * .90, h * .93), (R * .80, h), (rim + .10 * R, h * .97), (rim, h * .82)]
    smooth_revolve(M["tyre"], c, prof, 56)
    for side in (-1, 1):                       # raised ribs on the sidewall
        smooth_revolve(M["tyre"], c, [(rim + .16 * R + d, side * (h + e)) for d, e in ((-.012, -.01), (-.006, .008), (.006, .008), (.012, -.01))], 48)
    pitch = 2 * math.pi / lugs
    for i in range(lugs):                      # angled tread bars, alternating sides
        for side in (-1, 1):
            a0 = (i + (.5 if side > 0 else 0)) * pitch
            for j in range(3):
                u0, u1 = (-.06, .34, .72)[j], (.34, .72, 1.0)[j]; bar = []
                for u in (u0, u1):
                    a = a0 + u * pitch * 1.05; zz = side * u * h * 1.0; low = R * (.93 if u < .9 else .84); top = R * (1.0 if u < .9 else .945); t = pitch * .17
                    bar.append([[(x + rr * math.cos(a + d), R + rr * math.sin(a + d), z + zz) for rr in (low, top)] for d in (-t, t)])
                solid8(M["tyre"], bar)
    f = lambda d: s * d
    dish = [(rim * 1.03, f(h * .80)), (rim * 1.03, f(h * .90)), (rim * .95, f(h * .90)), (rim * .90, f(h * .55)), (rim * .80, f(h * .42)), (rim * .46, f(h * .30)), (rim * .40, f(h * .50)), (rim * .30, f(h * .52)), (.001, f(h * .52))]
    revolve(M["rim"], c, dish if s > 0 else dish[::-1], 44)
    back = [(rim * 1.02, -f(h * .80)), (rim * .9, -f(h * .6)), (.05, -f(h * .5))]; revolve(M["rim"], c, back[::-1] if s > 0 else back, 32)
    for i in range(8):
        a = i * math.pi / 4; dc.dome(M["steel"], (x + rim * .62 * math.cos(a), R + rim * .62 * math.sin(a), z + f(h * .34)), (0, 0, s), .022, .03)
    for i in range(10):
        a = i * math.pi / 5; dc.dome(M["steel"], (x + rim * .35 * math.cos(a), R + rim * .35 * math.sin(a), z + f(h * .51)), (0, 0, s), .012, .02)
    dc.dome(M["black"], (x, R, z + f(h * .52)), (0, 0, s), rim * .19, .07)

def fender(M, x, y, R, z0, z1, a0, a1, t=.035, n=18):
    A = [math.radians(a) for a in np.linspace(a0, a1, n)]; z0, z1 = min(z0, z1), max(z0, z1)
    loft(M, [[(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in ((R, z0), (R + t * .8, z0), (R + t, z0 + .03), (R + t, z1 - .03), (R + t * .8, z1), (R, z1), (R, z0))] for a in A])

def tractor():
    """Life size, wheelbase 2.75 m, standing on y = 0 with the rear axle at x = 0."""
    M = dc.new(); g, b, k, st = M["green"], M["black"], M["frame"], M["steel"]
    RR, FR, X = .93, .68, 2.72
    for s in (-1, 1): wheel(M, 0, s * .92, RR, .56, .50, 20); wheel(M, X, s * .88, FR, .44, .36, 18)
    # drive line and axles
    dc.cbox(k, (.55, .92, 0), (1.9, .52, .50), .06); dc.cbox(k, (1.95, .86, 0), (1.5, .40, .44), .05); dc.cbox(k, (-.32, .95, 0), (.40, .50, .52), .05)
    for s in (-1, 1):
        dc.tube(k, [(0, RR, s * .2), (0, RR, s * .78)], .15, k=14); dc.tube(k, [(X, FR, s * .1), (X, FR + .01, s * .68)], .095, k=12)
        dc.dome(k, (X, FR, s * .60), (0, 0, s), .19, .14); dc.tube(st, [(X - .22, FR + .02, s * .12), (X - .22, FR + .02, s * .62)], .022, k=8)
    dc.dome(k, (X, FR, 0), (1, 0, 0), .2, .2); dc.dome(k, (X, FR, 0), (-1, 0, 0), .2, .2)
    dc.cbox(k, (3.12, .83, 0), (.62, .34, .46), .05)
    for i in range(6): dc.cbox(k, (3.50, .82, -.30 + i * .12), (.24, .40, .10), .02)       # front weights
    # bonnet: swept nose, sloping up to the cab
    xs = [1.02, 1.4, 1.9, 2.4, 2.8, 3.1, 3.28, 3.38, 3.43]; top = [1.80, 1.775, 1.735, 1.685, 1.63, 1.57, 1.51, 1.44, 1.36]; half = [.40, .40, .395, .385, .37, .35, .325, .295, .26]
    loft(g, [hood(x, h, 1.12 if x < 3.3 else 1.14, t, .13) for x, h, t in zip(xs, half, top)])
    for s in (-1, 1):
        z = s * .405
        dc.cbox(b, (1.75, 1.32, s * .392), (1.10, .26, .03), .01)
        for i in range(9): dc.cbox(k, (1.28 + i * .117, 1.32, s * .410), (.05, .22, .012), .004)       # side louvres
        dc.cbox(M["silver"], (1.75, 1.50, s * .400), (1.30, .030, .012), .004)
        loft(M["lamp"], [[(x, 1.30 + dy * f, s * zz) for dy in (0, .05, .10, .12)] + [(x - .05, 1.42, s * (zz - .10)), (x - .05, 1.30, s * (zz - .10))] + [(x, 1.30, s * zz)] for x, zz, f in ((3.24, .345, 1), (3.36, .318, .95), (3.44, .272, .85))])
    dc.cbox(b, (3.435, 1.25, 0), (.03, .25, .36), .012)
    for i in range(5): dc.cbox(M["silver"], (3.455, 1.16 + i * .045, 0), (.014, .012, .34), .004)
    dc.cbox(k, (2.55, 1.10, 0), (1.70, .06, .62), .02)
    # exhaust and air intake at the cab corners
    dc.tube(st, [(1.08, 1.45, .50), (1.08, 2.30, .50)], .070, k=16); dc.tube(st, [(1.08, 2.28, .50), (1.08, 2.72, .50), (1.04, 2.84, .50), (.95, 2.90, .50)], .040, k=14)
    dc.cbox(b, (1.08, 1.42, .47), (.14, .10, .14), .02)
    # cab
    F, Bk, base, up, zb, zt = .98, -.42, 1.12, 2.62, .60, .68
    dc.cbox(g, (.30, 1.10, 0), (1.32, .12, 1.12), .03); dc.cbox(b, (.30, 1.17, 0), (1.28, .03, 1.08), .01)
    P = lambda x, y, s: (x, y, s * (zb + (zt - zb) * (y - base) / (up - base)))
    fx = lambda y: F - .16 * ((y - base) / (up - base)) ** 1.4; rx = lambda y: Bk - .06 * math.sin(math.pi * (y - base) / (up - base))
    Y = np.linspace(base, up, 7)
    for s in (-1, 1):
        for f in (fx, rx): dc.tube(b, [P(f(y), y, s) for y in Y], .034, k=8)
        dc.tube(b, [P(.18 + .02 * i, y, s) for i, y in enumerate(np.linspace(1.75, up, 3))], .026, k=8)
        dc.tube(b, [P(x, base, s) for x in (fx(base), Bk)], .034, k=8)
        rows = [[P(x, y, s) for x in np.linspace(rx(y), fx(y), 5)] for y in Y]; A = np.array(rows); M["glass"].grid(A, np.zeros(A.shape[:2] + (2,)), flip=dc.normals_grid(A)[3, 2][2] * s < 0)
        dc.tube(st, [P(.26, 1.62, s * 1.04), P(.40, 1.62, s * 1.04)], .014, k=6)
    for f, s in ((fx, 1), (rx, -1)):
        A = np.array([[(f(y), y, z * P(0, y, 1)[2]) for z in (-1, -.5, 0, .5, 1)] for y in Y]); M["glass"].grid(A, np.zeros(A.shape[:2] + (2,)), flip=dc.normals_grid(A)[3, 2][0] * s < 0)
        for y in (base, up): dc.tube(b, [(f(y), y, -P(0, y, 1)[2]), (f(y), y, P(0, y, 1)[2])], .034, k=8)
    dc.tube(b, [(1.0, 1.50, .02), (.95, 2.05, .20)], .010, k=6)                                          # wiper
    # roof: rounded slab with an overhang
    def slab(y, grow):
        hx, hz, r = .80 + grow, .74 + grow, .16; o = []
        for cx, cz, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)): o += [(.24 + cx * (hx - r) + r * math.cos(math.radians(a + t)), y, cz * (hz - r) + r * math.sin(math.radians(a + t))) for t in (0, 22.5, 45, 67.5, 90)]
        return o + [o[0]]
    loft(g, [slab(y, d) for y, d in ((2.62, -.06), (2.65, 0), (2.74, .015), (2.81, -.02), (2.85, -.10), (2.865, -.22))])
    dc.cbox(b, (.24, 2.625, 0), (1.40, .03, 1.30), .01)
    for x, s in ((1.055, 1), (-.575, -1)):
        for z in (-.50, -.28, .28, .50): dc.cbox(b, (x, 2.70, z), (.05, .10, .17), .015); dc.cbox(M["lamp"], (x + s * .028, 2.70, z), (.012, .075, .14), .004)
    dc.lathe(M["amber"], (-.35, 2.84, -.55), [(.055, 0), (.055, .09), (.045, .13), (.001, .15)], k=14)
    # inside: seat, wheel, console
    dc.cbox(b, (-.02, 1.42, 0), (.50, .14, .50), .05); dc.cbox(b, (-.27, 1.78, 0), (.13, .66, .48), .05, tilt=.12); dc.cbox(k, (-.02, 1.25, 0), (.34, .22, .34), .03)
    for s in (-1, 1): dc.cbox(b, (.0, 1.62, s * .30), (.40, .06, .09), .02)
    dc.cbox(k, (.76, 1.40, 0), (.16, .48, .30), .04); dc.tube(k, [(.74, 1.55, 0), (.60, 1.80, 0)], .025, k=8)
    c = np.array((.58, 1.83, 0)); ax = np.array((-.49, .87, 0)); e = np.array((.87, .49, 0))
    dc.tube(b, [c + .19 * (math.cos(a) * e + math.sin(a) * np.array((0, 0, 1))) for a in np.linspace(0, 2 * math.pi, 25)], .017, k=6)
    for a in (0, 2.1, 4.2): dc.tube(b, [c, c + .19 * (math.cos(a) * e + math.sin(a) * np.array((0, 0, 1)))], .012, k=5)
    # mudguards, steps, tank, mirrors, linkage
    for s in (-1, 1):
        fender(g, 0, RR, RR + .07, s * .62, s * 1.18, 12, 150); fender(b, X, FR, FR + .06, s * .70, s * 1.06, 35, 140, .025, 12)
        dc.tube(b, [(X, FR + .1, s * .60), (X, FR * 2 + .05, s * .74)], .022, k=6)
        A = [(0, RR)] + [(math.cos(t) * (RR + .08), RR + math.sin(t) * (RR + .08)) for t in np.radians(np.linspace(35, 145, 14))]
        for i in range(1, len(A) - 1): solid8(g, [[[(q[0], max(q[1], 1.0), s * z) for z in (.60, .63)] for q in (A[0], A[0])], [[(q[0], q[1], s * z) for z in (.60, .63)] for q in (A[i], A[i + 1])]])
        dc.cbox(M["red"], (-.86, 1.52, s * 1.0), (.04, .10, .22), .012); dc.cbox(M["amber"], (-.86, 1.52, s * .84), (.04, .10, .08), .01)
        for i in range(3): dc.cbox(k, (1.16, .52 + i * .24, s * (.80 - i * .06)), (.42, .035, .24), .01)
        for x in (.97, 1.35): dc.tube(k, [(x, .50, s * .74), (x, 1.10, s * .60)], .018, k=6)
        dc.tube(b, [(.86, 2.50, s * .68), (1.04, 2.46, s * 1.00), (1.04, 2.36, s * 1.04)], .014, k=6)
        dc.cbox(b, (1.05, 2.16, s * 1.05), (.06, .42, .22), .025); dc.cbox(M["silver"], (1.016, 2.16, s * 1.05), (.006, .36, .17), .002)
        dc.tube(st, [(-.45, .66, s * .24), (-1.12, .62, s * .40)], .035, k=8); dc.dome(st, (-1.14, .62, s * .40), (0, 0, s), .06, .04); dc.dome(st, (-1.14, .62, s * .40), (0, 0, -s), .06, .04)
        dc.tube(st, [(-.42, 1.32, s * .26), (-.86, 1.26, s * .30), (-.90, .66, s * .35)], .026, k=8)
    dc.cbox(k, (.98, .74, -.44), (.92, .44, .32), .08); dc.cbox(k, (.62, .76, .42), (.44, .36, .26), .05)
    dc.tube(st, [(-.50, 1.16, 0), (-1.06, 1.10, 0)], .032, k=8); dc.tube(st, [(-.5, .84, 0), (-.68, .84, 0)], .035, k=10); dc.cbox(k, (-.66, .52, 0), (.36, .06, .14), .015)
    return M

W, D, TOP = .94, .50, .80
def pedestal():
    M = dc.new(); t, br = M["timber"], M["brass"]
    w.wood(t, (0, .035, 0), (W, .07, D), .006); w.wood(t, (0, .085, 0), (W - .03, .03, D - .03), .010)
    w.wood(t, (0, .425, 0), (W - .10, .66, D - .10), .004)
    for s in (-1, 1):                                                   # framed panels on every side
        z = s * (D / 2 - .05); x = s * (W / 2 - .05)
        for px in (-1, 1): w.wood(t, (px * (W / 2 - .085), .425, z), (.07, .65, .024), .005); w.wood(t, (x, .425, px * (D / 2 - .085)), (.024, .65, .07), .005)
        for y, h in ((.135, .07), (.715, .07)): w.wood(t, (0, y, z), (W - .24, h, .022), .005); w.wood(t, (x, y, 0), (.022, h, D - .24), .005)
    w.wood(t, (0, .762, 0), (W - .05, .02, D - .05), .008); w.wood(t, (0, .786, 0), (W + .02, .028, D + .02), .011)
    dc.cbox(M["baize"], (0, .802, 0), (W - .10, .006, D - .10), .002)
    for s in (-1, 1): dc.cbox(br, (0, .803, s * (D / 2 - .047)), (W - .086, .010, .008), .002); dc.cbox(br, (s * (W / 2 - .047), .803, 0), (.008, .010, D - .086), .002)
    z = D / 2 - .05
    dc.cbox(M["plaque"], (0, .43, z + .008), (.68, .20, .012), .004)
    for s in (-1, 1): dc.cbox(M["line"], (0, .43 + s * .085, z + .0143), (.645, .0022, .001), .0002); dc.cbox(M["line"], (s * .3225, .43, z + .0143), (.0022, .172, .001), .0002)
    for sx in (-1, 1):
        for sy in (-1, 1): dc.dome(br, (sx * .331, .43 + sy * .092, z + .014), (0, 0, 1), .005, .003)
    return M
PLAQUE_Z = D / 2 - .05 + .0152
def award(scale=.133):
    import replica
    PAL.update(replica.PAL); M = pedestal(); dc.place(M, replica.tractor(), np.eye(3) * scale, (-1.72 * scale, .8052, 0))
    for n, m in M.items(): m.V = [(p, tuple(np.array(q) / max(np.linalg.norm(q), 1e-9)), u) for p, q, u in m.V]
    return M
G = ((16, 78, 34), 0, .22)
PAL = {"green": G, "rim": ((150, 22, 20), 0, .3), "tyre": ((24, 24, 25), 0, .85), "black": ((14, 14, 15), 0, .4), "frame": ((44, 46, 48), 0, .55), "steel": ((176, 178, 180), 1, .3), "silver": ((205, 207, 208), 1, .22),
       "lamp": ((238, 240, 232), 0, .1), "amber": ((226, 120, 14), 0, .2), "red": ((168, 14, 12), 0, .2), "baize": ((20, 66, 42), 0, .95), "brass": ((184, 147, 74), 1, .3), "plaque": ((206, 170, 92), 0, .35), "line": ((52, 36, 14), 0, .6)}
