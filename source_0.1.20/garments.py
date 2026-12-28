"""Coats on a hook, laced work boots and wellies for the boot room, with their painted cloth and leather. Used by outdoor.py.
A coat's picture is laid on from the front; a boot's follows its shape (round the ring, and from the toe to the top)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import decor as dc
from scipy.interpolate import PchipInterpolator
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def surf(m, P, U, closed=False, flip=False):
    """A smooth surface through rows of points; closed: the last column is the first again. The normals point away from the middle of each row, or to it with flip."""
    P = np.asarray(P, float); U = np.asarray(U, float); R, K = P.shape[:2]; dv = np.gradient(P, axis=0)
    if closed: Q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); du = (Q[:, 2:] - Q[:, :-2]) / 2
    else: du = np.gradient(P, axis=1)
    n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    if closed: s = ((P - P[:, :-1].mean(1, keepdims=True)) * n).sum()
    else: s = n[:, :, 2].sum()
    if closed and np.ptp(P[..., 2]) < .009 and P[..., 2].min() > .15: s = n[:, :, 2].sum()
    if (s < 0) != flip: n = -n
    b = len(m.V); m.V += [(tuple(p), tuple(q), tuple(u)) for p, q, u in zip(P.reshape(-1, 3).tolist(), n.reshape(-1, 3).tolist(), U.reshape(-1, 2).tolist())]
    i, j = np.mgrid[0:R - 1, 0:K - 1]; a = (i * K + j).ravel(); T = np.concatenate([np.stack([a, a + 1, a + K + 1], 1), np.stack([a, a + K + 1, a + K], 1)]); F, N = P.reshape(-1, 3), n.reshape(-1, 3)
    c = np.cross(F[T[:, 1]] - F[T[:, 0]], F[T[:, 2]] - F[T[:, 0]]); keep = np.linalg.norm(c, axis=1) > 1e-11; back = (c * N[T].sum(1)).sum(1) < 0; T[back] = T[back][:, [0, 2, 1]]; m.T += [tuple(t) for t in (T[keep] + b).tolist()]
# ---------- coats: x across, y down from the hook, z out from the wall ----------
CELL = .96; KINDS = ("olive", "orange", "navy", "yellow")            # each coat has a quarter of the picture, .96 m square
def cuv(kind, x, y):
    i = KINDS.index(kind); return np.stack([(i % 2 + .5 + np.asarray(x) / CELL) / 2, 1 - (i // 2 + (.04 - np.asarray(y)) / CELL) / 2], -1)
YS = (-.055, -.075, -.105, -.15, -.22, -.34, -.50, -.68, -.86); HW = PchipInterpolator([-y for y in YS], (.070, .092, .128, .166, .190, .196, .200, .212, .222)); HD = PchipInterpolator([-y for y in YS], (.052, .058, .066, .076, .086, .092, .096, .102, .106)); CZ = .105
def body(y, a, seed):
    """Point of the coat's body at height y, all round (a = 0 is the middle of the front)."""
    y = np.asarray(y, float); a = np.asarray(a, float); t = sm(.18, .86, -y); c, s = np.cos(a), np.sin(a); e = 2 / 2.5
    fold = t * (.0085 * np.sin(5 * a + seed + 1.2 * y) + .0065 * np.sin(9 * a + 2.1 * seed - 2.5 * y) + .003 * np.sin(17 * a + seed * 3 + 5 * y)) + .0035 * np.sin(38 * y + 4 * np.sin(2 * a + seed)) * sm(.1, .3, -y) * sm(1.0, .4, np.abs(a) / 2)
    w, d = HW(-y) + fold * .8, HD(-y) + fold; x = np.sign(s) * np.abs(s) ** e * w; z = np.sign(c) * np.abs(c) ** e * d
    return np.stack([x, y + .010 * t * np.sin(3 * a + seed) * (y < -.8), CZ + z], -1)
def front(x, y, seed):
    """The front of the body at x, y."""
    x = np.asarray(x, float); w = HW(-np.asarray(y, float)); a = np.arcsin(np.sign(x) * np.clip(np.abs(x) / w, 0, .985) ** 1.25)
    for _ in range(4): a = a + np.clip((x - body(y, a, seed)[..., 0]) / (w * np.maximum(np.cos(a), .25)), -.2, .2)
    return body(y, a, seed)[..., 2]
def patch(m, kind, seed, x0, x1, y0, y1, t, nx=6, ny=6):
    """A piece sewn on the front: thickness t, its edges rounded down to the cloth."""
    e = min(.006, (x1 - x0) / 4); g = lambda a, b, n: np.concatenate([[a, a + e * .3], np.linspace(a + e, b - e, n), [b - e * .3, b]]); X, Y = np.meshgrid(g(x0, x1, nx), g(y0, y1, ny)); h = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / e
    surf(m, np.stack([X, Y, front(X, Y, seed) - .002 + (t + .002) * np.sqrt(np.clip(h * (2 - np.clip(h, 0, 1)), 0, 1))], -1), cuv(kind, X, Y))
def coat_mesh(kind, seed):
    M = dc.new(); m = M["coats"]; a = np.linspace(-np.pi, np.pi, 49); ys = np.concatenate([np.linspace(-.055, -.16, 7), np.linspace(-.19, -.858, 21), [-.864]]); P = np.array([body(y, a, seed) for y in ys]); P[-1, :, [0]] *= .985; surf(m, P, cuv(kind, P[..., 0], P[..., 1]), True)
    Q = P[-1]; L = M["lining"]; c = Q[:-1].mean(0) + (0, .03, 0); surf(L, np.array([Q + (0, .002, 0), Q * .5 + c * .5, np.repeat(c[None], 49, 0)]), np.zeros((3, 49, 2)), True, True)
    # sleeves, hanging from the shoulder with a bend at the elbow
    for s in (-1, 1):
        t = np.linspace(0, 1, 30); cx = PchipInterpolator((0, .10, .25, .55, .85, 1), (.118, .166, .206, .226, .226, .220))(t) * s; cy = PchipInterpolator((0, .10, .25, .55, .85, 1), (-.118, -.158, -.265, -.455, -.62, -.70))(t); cz = PchipInterpolator((0, .3, .6, 1), (CZ, CZ, CZ + .010, CZ + .040))(t); r = PchipInterpolator((0, .10, .25, .6, .92, 1), (.034, .062, .064, .056, .047, .046))(t)
        b = np.linspace(-np.pi, np.pi, 25); C = np.stack([cx, cy, cz], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rows = []
        for i in range(30):
            u = np.cross(T[i], (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, T[i]); v *= np.sign(v[2]); u *= np.sign(u[0])
            crease = .0042 * np.exp(-((t[i] - .52) / .14) ** 2) * np.sin(62 * t[i] + 1.4 * np.sin(b + seed)) + .0030 * np.sin(36 * t[i] + 2.2 * np.sin(b * 2 + seed * s)) * sm(.1, .3, t[i]) + .003 * np.sin(4 * b + seed + 3 * t[i]); q = r[i] + crease * (t[i] < .9)
            rows.append(C[i] + np.outer(np.sin(b) * q, u) + np.outer(np.cos(b) * q * .86, v))
        P = np.array(rows); surf(m, P, cuv(kind, P[..., 0], P[..., 1]), True); E = P[-1]; c = E[:-1].mean(0) - T[-1] * .035; surf(L, np.array([E, E * .75 + c * .25 - T[-1] * .02, np.repeat(c[None], 25, 0)]), np.zeros((3, 25, 2)), True, True)
        k = P[27] * 1.0; mid = k[:-1].mean(0); tab = np.array([mid + (k[6:19] - mid) * f + T[-1] * d for d, f in ((-.014, 1.0), (-.012, 1.07), (.012, 1.07), (.014, 1.0))]); surf(m, tab, cuv(kind, tab[..., 0], tab[..., 1]))            # the tab at the cuff
    # collar: stands at the back, lies open at the front, dark inside
    b = np.linspace(-np.pi, np.pi, 45); fr = sm(1.4, .0, np.abs(b)); rows, inn = [], []
    for h, g in ((0, 0), (.012, .004), (.030, .012), (.046, .016), (.052, .012), (.050, .004)): rows.append(np.stack([np.sin(b) * (.071 + g + .012 * fr * h / .05), -.060 + h * (1 - .42 * fr) + .018 * fr * -h / .05, CZ + np.cos(b) * (.053 + g) + .014 * fr * h / .05], -1))
    P = np.array(rows); surf(M["cord" if kind == "olive" else "coats"], P, cuv(kind, P[..., 0], P[..., 1] * 1.0) if kind != "olive" else np.stack([np.repeat(b[None] * .5, 6, 0), np.linspace(0, .3, 6)[:, None] * np.ones((1, 45))], -1), True)
    top = P[-1]; c = np.array((0, -.10, CZ)); surf(L, np.array([top, top * (.92, 1, .92) + (0, -.022, CZ * .08), top * (.80, 1, .80) + (0, -.05, CZ * .2), np.repeat(c[None], 45, 0)]), np.zeros((4, 45, 2)), True, True)
    zf = lambda x, y, d=0: float(front(x, y, seed)) + d
    patch(m, kind, seed, -.030, .030, -.850, -.088, .0055, 3, 26)                                                      # the flap over the zip
    st = M["zip"]
    if kind in ("olive", "navy"): [dc.dome(st, (.012, y, zf(.012, y, .0052)), (0, 0, 1), .0075, .004, n=3, k=10) for y in np.linspace(-.13, -.79, 7)]
    else: dc.tube(st, [(.0, y, zf(0, y, .0058)) for y in np.linspace(-.095, -.84, 22)], .0022, k=5); dc.cbox(st, (0, -.118, zf(0, -.118, .009)), (.008, .026, .004), .001)
    for s in (-1, 1):
        x0, x1 = sorted((s * .052, s * .168)); patch(m, kind, seed, x0, x1, -.735, -.575, .0045); patch(m, kind, seed, x0 - .004, x1 + .004, -.618, -.560, .0095, 6, 3); dc.dome(st, (s * .110, -.606, zf(s * .110, -.606, .0092)), (0, 0, 1), .0065, .0035, n=3, k=10)
        if kind != "olive": x0, x1 = sorted((s * .062, s * .098)); patch(m, kind, seed, x0, x1, -.435, -.275, .0040, 3, 5)
    dc.tube(M["lining"], [(-.020, -.062, CZ - .048), (-.016, -.020, CZ - .052), (0, -.002, CZ - .050), (.016, -.020, CZ - .052), (.020, -.062, CZ - .048)], .0032, k=6)                                # the loop it hangs by
    return M
def noise(n, k, seed): q = np.random.default_rng(seed); return np.asarray(Image.fromarray((q.random((k, k)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255 - .5
COLOURS = dict(olive=((70, 78, 46), (58, 64, 38)), orange=((232, 92, 22), (32, 42, 74)), navy=((34, 44, 72), (24, 30, 50)), yellow=((206, 220, 36), (30, 36, 56)))
def coat_art(badge=None):
    """The cloth of the four coats, and the heights of its seams and weave for the bump picture."""
    n = 2048; col, hgt = Image.new("RGB", (2 * n, 2 * n)), Image.new("L", (2 * n, 2 * n))
    X = lambda x: (x / CELL + .5) * n; Y = lambda y: (.04 - y) / CELL * n; px = n / CELL
    for i, kind in enumerate(KINDS):
        base, second = COLOURS[kind]; im = Image.new("RGB", (n, n), base); d = ImageDraw.Draw(im); bump = Image.new("L", (n, n), 128); b = ImageDraw.Draw(bump); box = lambda x0, x1, y0, y1, c: d.rectangle((X(x0), Y(y1), X(x1), Y(y0)), fill=c)
        dark = tuple(int(v * .62) for v in base); shade = Image.new("L", (n, n), 0); h = ImageDraw.Draw(shade)
        def seam(P, two=True, c=None):
            q = [(X(x), Y(y)) for x, y in P]; h.line(q, fill=150, width=7); b.line(q, fill=70, width=6)
            for o in ((-.005, .005) if two else (.005,)):
                r = [(X(x + (o if abs(P[0][0] - P[-1][0]) < abs(P[0][1] - P[-1][1]) else 0)), Y(y + (0 if abs(P[0][0] - P[-1][0]) < abs(P[0][1] - P[-1][1]) else o))) for x, y in P]
                for (ax, ay), (bx, by) in zip(r, r[1:]):
                    L = math.hypot(bx - ax, by - ay)
                    for k in range(int(L / 11)): f, g = k * 11 / L, (k * 11 + 7) / L; w = (ax + (bx - ax) * f, ay + (by - ay) * f, ax + (bx - ax) * g, ay + (by - ay) * g); d.line(w, fill=c or tuple(min(255, int(v * 1.35 + 22)) for v in base), width=3); b.line(w, fill=175, width=3)
        if kind == "orange": box(-.48, .48, -.20, .04, second); box(-.48, .48, -.96, -.735, second); [box(min(s * .172, s * .34), max(s * .172, s * .34), -.96 if kind == 'yellow' and 0 else -.735, -.655, second) for s in (-1, 1)]
        if kind == "yellow": box(-.48, .48, -.96, -.80, second); [box(min(s * .172, s * .34), max(s * .172, s * .34), -.96 if kind == 'yellow' and 0 else -.735, -.655, second) for s in (-1, 1)]; box(-.48, .48, -.135, .04, second)
        if kind == "navy": box(-.48, .48, -.185, .04, second)
        if kind in ("orange", "yellow"):
            tape = Image.new("RGB", (n, 128), (206, 208, 204)); e = ImageDraw.Draw(tape)
            for q in range(-128, n, 20): e.line((q, 0, q + 128, 128), fill=(188, 191, 188), width=2); e.line((q + 128, 0, q, 128), fill=(222, 224, 220), width=2)
            hh = int(.05 * px); tape = tape.crop((0, 0, n, hh)); rows = [(-.46, 0), (-.565, 0)] if kind == "yellow" else [(-.49, 0), (-.79, 0)]
            for y, _ in rows: im.paste(tape, (0, int(Y(y + .025)))); seam([(-.48, y + .025), (.48, y + .025)], False, (240, 240, 236)); seam([(-.48, y - .025), (.48, y - .025)], False, (240, 240, 236)); h.rectangle((0, Y(y - .027), n, Y(y - .031)), fill=110)
            for s in (-1, 1): x0, x1 = sorted((s * .138, s * .168)); t2 = tape.resize((n, int((x1 - x0) * px))).rotate(90, expand=True).crop((0, 0, int((x1 - x0) * px), int(.40 * px))); im.paste(t2, (int(X(x0)), int(Y(-.10)))); [seam([(x, -.10), (x, -.46)], False, (240, 240, 236)) for x in (x0, x1)]
        for s in (-1, 1):
            seam([(s * .030, -.09), (s * .030, -.85)]); x0, x1 = s * .052, s * .168; q = [(x0, -.575), (x0, -.730), (x1, -.730), (x1, -.575)]; seam(q[:2]); seam(q[1:3]); seam(q[2:]); seam([(x0 - s * .004, -.612), (x1 + s * .004, -.612)]); h.rectangle((X(min(x0, x1) - .006), Y(-.618), X(max(x0, x1) + .006), Y(-.630)), fill=190)
            seam([(s * .172, -.13), (s * .186, -.22), (s * .180, -.30)]); seam([(s * .18, -.655), (s * .28, -.655)]) if kind != "olive" else None
            if kind != "olive": x0, x1 = s * .062, s * .098; seam([(x0, -.275), (x0, -.435)], False); seam([(x1, -.275), (x1, -.435)], False); h.rectangle((X(min(x0, x1)), Y(-.272), X(max(x0, x1)), Y(-.282)), fill=170); d.line((X((x0 + x1) / 2), Y(-.285), X((x0 + x1) / 2), Y(-.425)), fill=(30, 30, 32), width=8)
        seam([(-.21, -.185 if kind == "navy" else -.20 if kind == "orange" else -.165), (.21, -.185 if kind == "navy" else -.20 if kind == "orange" else -.165)]); seam([(-.3, -.838), (.3, -.838)])
        if badge is not None and kind != "olive": k = int(.076 * px); q = badge.convert("RGBA").resize((k, k), Image.LANCZOS); im.paste(q, (int(X(.094) - k / 2), int(Y(-.235) - k / 2)), q); h.ellipse((X(.094) - k / 2 - 3, Y(-.235) - k / 2 - 3, X(.094) + k / 2 + 5, Y(-.235) + k / 2 + 6), outline=120, width=5)
        yy, xx = np.mgrid[0:n, 0:n]; x_, y_ = xx / n * CELL - CELL / 2, .04 - yy / n * CELL; A = np.asarray(im, float)
        occl = np.asarray(shade.filter(ImageFilter.GaussianBlur(5)), float) / 255 * .55; under = .42 * np.exp(-((np.abs(x_) - .176) / .018) ** 2) * sm(.20, .32, -y_) * sm(.76, .66, -y_)
        fold = .10 * np.sin(x_ * 58 + 3 * noise(n, 7, i) + i) * sm(.2, .8, -y_) + .16 * noise(n, 9, 11 + i) + .10 * noise(n, 26, 21 + i) + .10 * noise(n, 90, 31 + i); weave = ((np.sin(xx * 2 * np.pi / 6) * np.sin(yy * 2 * np.pi / 6)) if kind != "olive" else np.sin((xx + yy) * 2 * np.pi / 7)); grain = np.random.default_rng(i).normal(0, 1, (n, n))
        k = (1 + fold + .035 * weave + .025 * grain) * (1 - occl) * (1 - under) * (1 - .22 * sm(.80, .90, -y_)); A = A * k[:, :, None]
        dirt = np.clip(noise(n, 40, 41 + i) + noise(n, 12, 51 + i) + noise(n, 160, 56 + i) * .8 + sm(.62, .95, -y_) * .75 - .60, 0, 1) [:, :, None] * .38; A = A * (1 - dirt) + np.array((96, 80, 58)) * dirt
        if kind == "olive": wax = np.clip(noise(n, 60, 61) * .10 + noise(n, 14, 62) * .16, 0, .10)[:, :, None]; A = A + wax * np.array((120, 116, 84))
        col.paste(Image.fromarray(A.clip(0, 255).astype("uint8")), (i % 2 * n, i // 2 * n)); H = np.asarray(bump.filter(ImageFilter.GaussianBlur(1.6)), float) + 9 * weave + 26 * noise(n, 120, 71 + i) + 40 * noise(n, 34, 72 + i); hgt.paste(Image.fromarray(H.clip(0, 255).astype("uint8")), (i % 2 * n, i // 2 * n))
    return col.resize((2048, 2048), Image.LANCZOS), bumps(hgt, 1.5)
def bumps(h, k):
    """The bump picture of a picture of heights, for textures whose v goes up."""
    h = h.resize((2048, 2048), Image.LANCZOS); H = np.asarray(h, float) / 255 * 6 * k; gy, gx = np.gradient(H); N = np.dstack([-gx, gy, np.ones_like(H)]); N /= np.linalg.norm(N, axis=2, keepdims=True); return Image.fromarray(((N * .5 + .5) * 255).clip(0, 255).astype("uint8"))
# ---------- boots: toe towards +z ----------
BOOTS = ("tan", "rubber", "brown", "green")                              # a quarter of the picture each: wheat, black and brown laced boots, green wellies
LACE = dict(T=((.176, .050), (.170, .072), (.152, .088), (.122, .095), (.088, .102), (.058, .116), (.036, .134), (.022, .153), (.014, .171), (.010, .184), (.007, .197), (.005, .210), (.003, .222), (.002, .234)),
            B=((.178, .034), (.172, .030), (.155, .030), (.125, .030), (.085, .030), (.040, .030), (-.005, .030), (-.056, .030), (-.096, .036), (-.110, .058), (-.110, .092), (-.105, .128), (-.105, .163), (-.108, .200)), W=(.020, .035, .046, .0515, .051, .0475, .043, .041, .0405, .0405, .0415, .044, .0465, .049))
WELLY = dict(T=((.176, .052), (.170, .074), (.150, .090), (.120, .098), (.088, .106), (.062, .121), (.044, .142), (.034, .166), (.030, .192), (.030, .222), (.034, .252), (.039, .282), (.043, .312), (.046, .340)),
             B=((.178, .034), (.172, .028), (.155, .028), (.125, .028), (.085, .028), (.040, .028), (-.005, .028), (-.056, .028), (-.096, .034), (-.108, .060), (-.103, .105), (-.102, .165), (-.106, .240), (-.110, .320)), W=(.020, .036, .047, .052, .051, .048, .046, .046, .0465, .048, .052, .056, .060, .063))
def boot_shape(kind):
    q = WELLY if kind == "green" else LACE; k = np.arange(14.); f = [PchipInterpolator(k, np.array(q["T"])[:, i]) for i in (0, 1)] + [PchipInterpolator(k, np.array(q["B"])[:, i]) for i in (0, 1)] + [PchipInterpolator(k, q["W"])]
    def at(r, a, lift=0.0):
        """The point at ring r (0 toe, 13 top), angle a (0 = top or front); lift: away from the surface."""
        r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float)); T, B = np.stack([f[0](r), f[1](r)], -1), np.stack([f[2](r), f[3](r)], -1); W = f[4](r); C, H = (T + B) / 2, (T - B) / 2; e = 2 / 2.35; c, s = np.cos(a), np.sin(a); A = np.abs(a); g = np.zeros_like(r)
        if kind != "green":
            g = g + .0030 * sm(.40, .50, A) * sm(1.02, .92, A) * sm(4.2, 4.6, r) - .0020 * sm(.44, .36, A) * sm(4.4, 5.0, r) + .0024 * sm(3.35, 3.15, r) * sm(2.7, 2.4, A) + .0020 * sm(1.75, 1.9, A) * sm(6.6, 6.9, r) * sm(10.4, 10.0, r) + .0055 * np.sin(np.clip((r - 11.5) / 1.5, 0, 1) * np.pi) * sm(.5, .8, A) + .0012 * np.sin(r * 9) * sm(3.6, 4.2, r) * sm(6.6, 5.6, r) * sm(1.3, .7, A)
        else: g = g + .0030 * sm(12.35, 12.45, r) + .0018 * sm(3.3, 3.15, r) * sm(2.7, 2.4, A) + .0022 * sm(1.8, 1.9, A) * sm(6.4, 6.6, r) * sm(10.2, 10.0, r) + .0022 * np.sin(r * 6.5 + .4 * np.cos(a)) * sm(5.5, 7.0, r) * sm(10.6, 9.0, r)
        g = g + lift; n = np.linalg.norm(H, axis=-1); ce, se = np.sign(c) * np.abs(c) ** e, np.sign(s) * np.abs(s) ** e; zy = C + H * (ce * (1 + g / n))[..., None]; return np.stack([se * (W + g), np.where(r < 8, np.maximum(zy[..., 1], .028), zy[..., 1]), zy[..., 0]], -1)
    return at
def buv(kind, r, a): i = BOOTS.index(kind); r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float)); return np.stack([(i % 2 + .01 + .98 * (a / (2 * np.pi) + .5)) / 2, 1 - (i // 2 + .01 + .98 * (1 - r / 13)) / 2], -1)
def boot_mesh(kind):
    M = dc.new(); m = M["boots"]; at = boot_shape(kind); w = kind == "green"; a = np.linspace(-np.pi, np.pi, 33); r = np.unique(np.concatenate([np.linspace(0, 13, 26), (3.15, 3.35) if not w else (12.34, 12.46)])); R, A = np.meshgrid(r, a, indexing="ij"); P = at(R, A); surf(m, P, buv(kind, R, A), True)
    c = P[0, :-1].mean(0); cap = [(1, 0, 1.0), (.82, .0034, .8), (.55, .0062, .55), (.25, .0076, .25), (.02, .0080, .02)]; surf(m, np.array([c + (P[0] - c) * f + (0, 0, dz) for f, dz, _ in cap]), np.stack([buv(kind, .55 + .45 * g * np.cos(a), .4 * g * np.sin(a)) for *_, g in cap]), True)
    top = P[-1]; mid = top[:-1].mean(0); L = M["lining"]; surf(L, np.array([top, mid + (top - mid) * .90 + (0, -.004, 0), mid + (top - mid) * .84 + (0, -.05, 0), np.repeat(mid[None] - (0, .10, 0), 33, 0)]), np.zeros((4, 33, 2)), True, True)
    # the sole, with its lugs and heel
    s = M["sole" if kind in ("tan", "brown") else "tread"]; t = np.linspace(0, 2 * np.pi, 73); k = lambda q: PchipInterpolator((-.118, -.100, -.06, -.01, .05, .10, .14, .165, .182), (.012, .032, .040, .039, .046, .053, .050, .038, .012))(np.clip(q, -.118, .182)); z = .032 + .150 * np.cos(t); half = k(z) * np.minimum(np.abs(np.sin(t)) * 2.6, 1) * np.sign(np.sin(t)); O = np.stack([half, np.zeros(73), z], 1); mid = np.array((0, 0, .032))
    arch = np.where((z > -.030) & (z < .028), .012, 0); lug = np.where((np.arange(73) // 2) % 2 == 0, 1.0, .980); lug[-1] = lug[0]; ring = lambda f, y: mid + (O - mid) * np.asarray(f).reshape(-1, 1) + np.stack([np.zeros(73), y * np.ones(73), np.zeros(73)], 1)
    for lo, hi in (((lug * .985, arch), (lug * 1.0, .010 + arch * .3)), ((np.ones(73), .0125), (np.ones(73) * 1.01, .022))): surf(s, np.array([ring(*lo), ring(*hi)]), np.zeros((2, 73, 2)), True)
    surf(s, np.array([ring(np.ones(73) * 1.01, .022), ring(np.ones(73) * 1.015, .027), ring(np.ones(73) * .99, .033), ring(np.ones(73) * .80, .034)]), np.zeros((4, 73, 2)), True); b = len(s.V); Q = ring(lug * .985, arch); s.V += [((0, .006, .03), (0, -1, 0), (0, 0))] + [(tuple(map(float, p)), (0, -1, 0), (0, 0)) for p in Q]
    for i in range(72): p, q = Q[i] - mid, Q[i + 1] - mid; s.T.append((b, b + 1 + i, b + 2 + i) if p[2] * q[0] - p[0] * q[2] < 0 else (b, b + 2 + i, b + 1 + i))
    for zz in np.arange(-.100, .175, .021):                    # the tread
        if -.034 < zz < .032: continue
        hw = float(k(zz)); [dc.cbox(s, (sd * hw * .52, -.0005, zz), (hw * .74, .007, .012), .002) for sd in (-1, 1)]
    if not w:
        q = M["stitch"]; dc.tube(q, [tuple(ring(np.ones(73) * 1.0, .0345)[i]) for i in range(0, 73, 2)], .0016, k=5); rr = np.linspace(4.9, 12.4, 8); e = .60; lc = M["lace"]; bead = M["zip"]
        E = {sd: [at(x, sd * e, .0005) for x in rr] for sd in (-1, 1)}; mids = [at(x + .25, 0, .0045) for x in rr]
        for i, x in enumerate(rr):
            for sd in (-1, 1):
                p = E[sd][i]; nrm = at(x, sd * e, .003) - at(x, sd * e, 0); dc.dome(bead, tuple(p), tuple(nrm / np.linalg.norm(nrm)), .0045, .0022, n=2, k=8)
                if i < 7: dc.tube(lc, [tuple(at(x, sd * e, .003)), tuple(at(x + .35, sd * .30, .0058)), tuple(at(x + .55, 0, .0060 + .001 * sd)), tuple(at(rr[i + 1] - .3, -sd * .30, .0058)), tuple(at(rr[i + 1], -sd * e, .003))], .0024, k=5)
        p = at(rr[-1], 0, .007); dc.tube(lc, [tuple(at(rr[-1], -e, .003)), tuple(p), tuple(at(rr[-1], e, .003))], .0024, k=5)
        for sd in (-1, 1): dc.tube(lc, [tuple(p + v) for v in ((0, 0, 0), (sd * .016, .010, .006), (sd * .032, .004, .010), (sd * .030, -.014, .013), (sd * .012, -.008, .008), (0, 0, .003))], .0022, k=5); dc.tube(lc, [tuple(p + v) for v in ((0, 0, .002), (sd * .012, -.018, .012), (sd * .020, -.045, .020), (sd * .018, -.062, .026))], .0022, k=5)
        g = np.array([[at(12.2 + v, u, .008 - .006 * abs(u) / .42 + .010 * v / 1.6) for u in np.linspace(-.42, .42, 9)] for v in np.linspace(-.6, 1.5, 6)]); g[..., 1] += np.linspace(0, .014, 6)[:, None]; surf(m, g, np.stack([buv(kind, 9.0 + v, np.linspace(-.3, .3, 9)) for v in np.linspace(-.6, 1.5, 6)]))             # the tongue
        h = at(12.4, np.pi, .001); dc.tube(M["stitch"], [tuple(h + v) for v in ((-.006, -.012, 0), (-.006, .020, -.010), (.006, .020, -.010), (.006, -.012, 0))], .0030, k=6)
    else:
        u = np.linspace(.9, 2.3, 12); g = np.array([[at(11.0 + v, q, l) for q in u] for v, l in ((-.28, 0), (-.26, .004), (.26, .004), (.28, 0))]); surf(M["strap"], g, np.zeros((4, 12, 2))); B = at(11.0, 1.55, .006); dc.tube(M["zip"], [tuple(B + v) for v in ((0, -.013, -.010), (0, .013, -.010), (0, .013, .010), (0, -.013, .010), (0, -.013, -.010))], .0022, k=6)
        q = np.array([[at(x, .0 + y, .0) for y in a] for x in (12.95, 13.0)]); dc.tube(m, [tuple(p) for p in at(13.0, a, .001)], .0030, k=6)
    return M
def boot_art():
    n = 2048; col, hgt = Image.new("RGB", (2 * n, 2 * n)), Image.new("L", (2 * n, 2 * n)); X = lambda a: (.01 + .98 * (a / (2 * np.pi) + .5)) * n; Y = lambda r: (.01 + .98 * (1 - r / 13)) * n; base = dict(tan=(186, 124, 58), rubber=(40, 37, 35), brown=(98, 62, 38), green=(38, 74, 48))
    for i, kind in enumerate(BOOTS):
        c = base[kind]; yy, xx = np.mgrid[0:n, 0:n]; r = (1 - (yy / n - .01) / .98) * 13; a = ((xx / n - .01) / .98 - .5) * 2 * np.pi; im = Image.new("RGB", (n, n), c); d = ImageDraw.Draw(im); bump = Image.new("L", (n, n), 128); b = ImageDraw.Draw(bump); shade = Image.new("L", (n, n), 0); h = ImageDraw.Draw(shade); st = tuple(min(255, int(v * 1.25 + 46)) for v in c)
        def seam(P, rows=2):
            q = [(X(u), Y(v)) for u, v in P]; h.line(q, fill=210, width=9); b.line(q, fill=50, width=9)
            for o in range(1, rows + 1):
                for (ax, ay), (bx, by) in zip(q, q[1:]):
                    L = math.hypot(bx - ax, by - ay); ox, oy = -(by - ay) / L * 15 * o, (bx - ax) / L * 15 * o
                    for k in range(int(L / 17)): f, g = k * 17 / L, (k * 17 + 11) / L; w = (ax + ox + (bx - ax) * f, ay + oy + (by - ay) * f, ax + ox + (bx - ax) * g, ay + oy + (by - ay) * g); d.line(w, fill=st, width=5); b.line(w, fill=205, width=5)
        if kind != "green":
            seam([(-2.5, 3.25), (2.5, 3.25)]); d.rectangle((X(-.42), Y(13), X(.42), Y(4.6)), fill=tuple(int(v * .80) for v in c))
            for s in (-1, 1): seam([(s * .46, 13), (s * .46, 4.5)][::s]); seam([(s * .97, 4.4), (s * .97, 11.4)][::s]); seam([(s * 1.82, 6.75), (s * 1.82, 10.2)][::s]); d.rectangle((X(min(s * 1.0, s * np.pi)), Y(13), X(max(s * 1.0, s * np.pi)), Y(11.45)), fill=tuple(int(v * .62) for v in c)); seam([(-np.pi, 10.25), (-1.82, 10.25)] if s < 0 else [(1.82, 10.25), (np.pi, 10.25)]); seam([(-np.pi, 11.45), (-.97, 11.45)] if s < 0 else [(.97, 11.45), (np.pi, 11.45)])
        A = np.asarray(im, float); lace = kind != "green"; wear = np.clip(noise(n, 14, 5 + i) + noise(n, 50, 6 + i) * .7 + .55 * sm(3.4, .5, r) + .3 * sm(2.0, 3.0, np.abs(a)) * sm(9.5, 7, r) - .28, 0, .5)[:, :, None]; mud = np.clip(noise(n, 30, 15 + i) + noise(n, 110, 16 + i) * .6 + .9 * sm(2.0, 2.9, np.abs(a)) * sm(8.6, 7.4, r) - .55, 0, .55)[:, :, None]
        crease = np.exp(-((r - 4.6 - .5 * np.cos(a * 2)) / .8) ** 2) * (.10 * np.sin(r * 26 + 3 * noise(n, 9, 25 + i))) * sm(1.6, .9, np.abs(a)); k = (1 + .22 * noise(n, 8, 35 + i) + .14 * noise(n, 40, 36 + i) + .10 * noise(n, 220, 37 + i) + crease) * (1 - .6 * np.asarray(shade.filter(ImageFilter.GaussianBlur(6)), float) / 255) * (1 - .25 * sm(2.2, 3.0, np.abs(a)) * sm(8, 7, r))
        A = A * k[:, :, None]; A = A * (1 - wear * .5) + np.array((214, 170, 112) if kind == "tan" else (96, 88, 80) if kind == "rubber" else (150, 108, 74) if kind == "brown" else (74, 104, 78)) * wear * .5; A = A * (1 - mud) + np.array((112, 90, 62)) * mud
        col.paste(Image.fromarray(A.clip(0, 255).astype("uint8")), (i % 2 * n, i // 2 * n)); H = np.asarray(bump.filter(ImageFilter.GaussianBlur(2)), float) + (60 * noise(n, 260, 45 + i) + 40 * noise(n, 90, 46 + i) if lace else 10 * noise(n, 60, 47 + i)) + crease * 300; hgt.paste(Image.fromarray(H.clip(0, 255).astype("uint8")), (i % 2 * n, i // 2 * n))
    return col.resize((2048, 2048), Image.LANCZOS), bumps(hgt, 1.6)
_made = {}
def coat(M, x, y, z, kind, seed=1.0, turn=0.0):
    """A coat whose loop hangs at x, y, z (z: the wall)."""
    k = (kind, seed); _made.setdefault(k, None); _made[k] = _made[k] or coat_mesh(kind, seed); c, s = math.cos(turn), math.sin(turn); dc.place(M, _made[k], [[c, 0, s], [0, 1, 0], [-s, 0, c]], (x, y, z))
def boot(M, x, y, z, kind, turn=0.0, R=None):
    _made[kind] = _made.get(kind) or boot_mesh(kind); c, s = math.cos(turn), math.sin(turn); dc.place(M, _made[kind], R or [[c, 0, s], [0, 1, 0], [-s, 0, c]], (x, y, z))
