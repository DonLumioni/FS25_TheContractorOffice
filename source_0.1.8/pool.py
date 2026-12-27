"""0.1.8.0: a realistic pool table with cloth colours, and a corner cue stand. Arguments: repository folder, converted 0.1.7.0 mod folder (changed in place)."""
import sys
SIGNS = open("signs.py").read(); exec(SIGNS[:SIGNS.index("def capsule(")])
for line in LIVE.split("\n"):
    if line.startswith(("j = ", "face = ")): exec(line)
import rest, office, mapbox_earcut as earcut
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from PIL import ImageFont

# ---------- solid shapes from flat outlines; an outline is in x and z, seen from above ----------
UVF = [lambda p, n: (p[0], p[2])]   # how the picture lies on what is being added
def put_mesh(m, P, N, T):
    """Adds triangles, turned to face the way their normals point."""
    P = np.array(P, float); N = np.array(N, float); T = [tuple(t) for t in T]; out = []
    for a, b, c in T: out.append((a, b, c) if np.dot(np.cross(P[b] - P[a], P[c] - P[a]), N[a] + N[b] + N[c]) >= 0 else (a, c, b))
    b = len(m.V); m.V += [(tuple(p), tuple(n), UVF[0](p, n)) for p, n in zip(P, N)]; m.T += [(b + i, b + j_, b + k) for i, j_, k in out]
def rings(poly): p = orient(poly, 1); return [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
def edges(r): d = np.roll(r, -1, 0) - r; return np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-12)[:, None]
def inset(r, b):
    n = edges(r); a = np.roll(n, 1, 0); return r - b * (a + n) / np.maximum(1 + (a * n).sum(1), .35)[:, None]
def flat(m, poly, y, up=1):
    for q in getattr(poly, "geoms", [poly]):
        R_ = rings(q); V = np.vstack(R_); T = earcut.triangulate_float64(V, np.cumsum([len(r) for r in R_]).astype(np.uint32)).reshape(-1, 3); put_mesh(m, [(x, y, z) for x, z in V], [(0, up, 0)] * len(V), T)
def solid(m, poly, y0, y1, b=.002, under=False, top=True):
    """Raises an outline from y0 to y1 with a small bevel round the top edge."""
    for q in getattr(poly, "geoms", [poly]):
        q = q.simplify(.00005); R_ = rings(q); I = [inset(r, b) for r in R_]
        if top: V = np.vstack(I); T = earcut.triangulate_float64(V, np.cumsum([len(r) for r in I]).astype(np.uint32)).reshape(-1, 3); put_mesh(m, [(x, y1, z) for x, z in V], [(0, 1, 0)] * len(V), T)
        if under: flat(m, q, y0, -1)
        for r, i in zip(R_, I):
            n = edges(r); k = len(r); prev = np.roll(n, 1, 0); nxt = np.roll(n, -1, 0)
            for e in range(k):
                f = (e + 1) % k; A = prev[e] + n[e] if prev[e] @ n[e] > .8 else n[e]; B = nxt[e] + n[e] if nxt[e] @ n[e] > .8 else n[e]; A = A / np.hypot(*A); B = B / np.hypot(*B)
                at = lambda p, y: (p[0], y, p[1]); s = .7071
                put_mesh(m, [at(r[e], y0), at(r[f], y0), at(r[f], y1 - b), at(r[e], y1 - b)], [(A[0], 0, A[1]), (B[0], 0, B[1]), (B[0], 0, B[1]), (A[0], 0, A[1])], [(0, 1, 2), (0, 2, 3)])
                put_mesh(m, [at(r[e], y1 - b), at(r[f], y1 - b), at(i[f], y1), at(i[e], y1)], [(v[0] * s, s, v[1] * s) for v in (A, B, B, A)], [(0, 1, 2), (0, 2, 3)])
def turn(m, x, z, prof, k=24, inward=False, uv=None):
    """Lathe about an upright axis from (radius, height) pairs, smooth except where the profile turns sharply."""
    prof = [np.array(p, float) for p in prof]; a = np.linspace(0, 2 * math.pi, k + 1)
    for i in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[i], prof[i + 1]; d = np.array([y1 - y0, r0 - r1]); d /= max(np.hypot(*d), 1e-12); ns = [d, d]
        for w_, j_ in ((0, i - 1), (1, i + 1)):
            if 0 <= j_ < len(prof) - 1: e = np.array([prof[j_ + 1][1] - prof[j_][1], prof[j_][0] - prof[j_ + 1][0]]); e /= max(np.hypot(*e), 1e-12); ns[w_] = (d + e) / np.hypot(*(d + e)) if d @ e > .7 else d
        s = -1 if inward else 1; P = []; N = []
        for (r, y), n in ((prof[i], ns[0]), (prof[i + 1], ns[1])): P += [(x + r * math.cos(t), y, z + r * math.sin(t)) for t in a]; N += [(s * n[0] * math.cos(t), s * n[1], s * n[0] * math.sin(t)) for t in a]
        T = [t for q in range(k) for t in ((q, q + 1, q + k + 2), (q, q + k + 2, q + k + 1)) if (r0 if t[1] == q + 1 else r1) > 1e-9]; b = len(m.V); put_mesh(m, P, N, T)
        if uv: m.V[b:] = [(p, n, uv(q % (k + 1) / k, p[1])) for q, (p, n, _) in enumerate(m.V[b:])]

# ---------- balls ----------
R_B = .0275; CREAM = (240, 232, 206); COLS = {1: (238, 176, 12), 2: (18, 62, 150), 3: (214, 30, 34), 4: (76, 40, 124), 5: (240, 96, 20), 6: (10, 98, 66), 7: (132, 26, 40), 8: (18, 18, 20)}
def ball_picture():
    """One square per ball: half the way round, pole to pole. The other half is the same again."""
    im = Image.new("RGB", (2048, 2048), CREAM); f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 168)
    for n in range(1, 16):
        q = Image.new("RGB", (1024, 1024), CREAM); d = ImageDraw.Draw(q); c = COLS[n if n < 9 else n - 8]; d.rectangle([0, 0, 1024, 1024] if n < 9 else [0, 512 - 190, 1024, 512 + 190], fill=c)
        d.ellipse([512 - 158, 512 - 158, 512 + 158, 512 + 158], fill=CREAM); d.text((512, 514), str(n), font=f, fill=(20, 20, 22), anchor="mm")
        if n in (6, 9): d.rectangle([512 - 46, 592, 512 + 46, 604], fill=(20, 20, 22))
        im.paste(q.resize((512, 512), Image.LANCZOS), (n % 4 * 512, n // 4 * 512))
    return im
def ball(m, x, y, z, n, face_, roll=0, k=28, rows=16):
    """face_: which way the number points; roll: the number's turn about that direction."""
    f = np.array(face_, float); f /= np.linalg.norm(f); u = np.array((0, 1, 0)) if abs(f[1]) < .95 else np.array((0, 0, -1)); r = np.cross(u, f); r /= np.linalg.norm(r); u = np.cross(f, r); c, s = math.cos(roll), math.sin(roll); r, u = c * r + s * u, c * u - s * r; at = np.array((x, y, z)); b = len(m.V)
    for i in range(rows + 1):
        t = math.pi * i / rows
        for half in (0, 1):
            for j_ in range(k // 2 + 1):
                v = j_ / (k // 2); a = (v - .5) * math.pi + half * math.pi; d = math.sin(t) * (math.sin(a) * r + math.cos(a) * f) + math.cos(t) * u; m.V.append((tuple(at + R_B * d), tuple(d), ((n % 4 + .006 + .988 * v) / 4, (n // 4 + .006 + .988 * i / rows) / 4)))
    w_ = k // 2 + 1; W = 2 * w_
    for i in range(rows):
        for half in (0, 1):
            for j_ in range(k // 2):
                a = b + i * W + half * w_ + j_; q = (a, a + 1, a + W + 1, a + W)
                for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    P = [np.array(m.V[v][0]) for v in t]; cr = np.cross(P[1] - P[0], P[2] - P[0])
                    if np.linalg.norm(cr) > 1e-12: m.T.append(t if cr @ (sum(P) / 3 - at) > 0 else (t[0], t[2], t[1]))

# ---------- the table ----------
LX, LZ, RAIL = 1.12, .64, .14; X1, Z1 = LX - RAIL, LZ - RAIL; NOSE = .047; X0, Z0 = X1 - NOSE, Z1 - NOSE; BED, TOP = .770, .820
CORNER = [(sx * (X0 + .026), sz * (Z0 + .026), .0615) for sx in (-1, 1) for sz in (-1, 1)]; MIDDLE = [(0, sz * (Z0 + .058), .0530) for sz in (-1, 1)]; POCKETS = CORNER + MIDDLE
def cloth_uv(p, n): return (p[0] / .16, p[2] / .16) if abs(n[1]) > .5 else ((p[0] if abs(n[2]) > abs(n[0]) else p[2]) / .16, p[1] / .16)
def cushion(m, x0, x1, side, j0, j1, axis):
    """A strip of cushion along x (axis 0) or z (axis 1) between nose ends x0 and x1; j0 and j1 are how far the jaws open towards the rail."""
    P = [(0, BED - .002), (.026, BED + .001), (NOSE - .001, .8015), (NOSE, .8050), (NOSE - .0012, .8085), (NOSE - .005, .8105), (.012, .8185), (0, .8190)]
    def at(d, y, s):
        o = 1 - d / NOSE; a = (x0 + .004 * (d > NOSE - .003)) - j0 * o if s == 0 else (x1 - .004 * (d > NOSE - .003)) + j1 * o
        return (a, y, side * (Z1 - d)) if axis == 0 else (side * (X1 - d), y, a)
    mid = np.array(at(NOSE * .45, .795, 0)) * .5 + np.array(at(NOSE * .45, .795, 1)) * .5; seg = []
    for a, b in zip(P, P[1:]): q = [np.array(at(*a, 0)), np.array(at(*a, 1)), np.array(at(*b, 1)), np.array(at(*b, 0))]; n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n); seg.append((q, n if n @ ((q[0] + q[1] + q[2] + q[3]) / 4 - mid) > 0 else -n))
    for i, (q, n) in enumerate(seg):
        lo = n + seg[i - 1][1] if i and n @ seg[i - 1][1] > .3 else n; hi = n + seg[i + 1][1] if i + 1 < len(seg) and n @ seg[i + 1][1] > .3 else n; lo = lo / np.linalg.norm(lo); hi = hi / np.linalg.norm(hi); put_mesh(m, q, [lo, lo, hi, hi], [(0, 1, 2), (0, 2, 3)])
    for s in (0, 1):
        q = [np.array(at(*p, s)) for p in P]; n = np.cross(q[4] - q[0], q[7] - q[0]); n /= np.linalg.norm(n); n = n if n @ (q[2] - mid) > 0 else -n; put_mesh(m, q, [n] * len(q), [(0, i, i + 1) for i in range(1, len(q) - 1)])
def tidy(M):
    """Drops points no triangle uses. GIANTS' converter crashes on them."""
    for m in M.values():
        used = sorted({i for t in m.T for i in t}); at = {i: k for k, i in enumerate(used)}; m.V = [m.V[i] for i in used]; m.T = [tuple(at[i] for i in t) for t in m.T]
    return M
def table():
    M = dc.new(); t = M["timber"]; hole = lambda g: unary_union([Point(x, z).buffer(r + g, 24) for x, z, r in POCKETS]); w = rest.wood
    # rails: four lengths, mitred at the corners, cut round the pockets
    frame = box(-LX, -LZ, LX, LZ).buffer(-.02).buffer(.02, 8).difference(box(-X1, -Z1, X1, Z1)); far = 3.0
    for poly, along in ((Polygon([(-LX, -LZ), (LX, -LZ), (X1, -Z1), (-X1, -Z1)]), 0), (Polygon([(-LX, LZ), (LX, LZ), (X1, Z1), (-X1, Z1)]), 0), (Polygon([(-LX, -LZ), (-LX, LZ), (-X1, Z1), (-X1, -Z1)]), 1), (Polygon([(LX, -LZ), (LX, LZ), (X1, Z1), (X1, -Z1)]), 1)):
        UVF[0] = (lambda p, n: (p[0], p[2] + p[1])) if along == 0 else (lambda p, n: (p[2], p[0] + p[1])); solid(t, frame.intersection(poly).difference(hole(.0125)), .748, TOP, .0035, under=True)
    UVF[0] = lambda p, n: (p[0], p[2])
    # leather round each pocket, standing a little proud of the rail
    solid(M["leather"], unary_union([Point(x, z).buffer(r + .0125, 24).difference(Point(x, z).buffer(r, 24)) for x, z, r in POCKETS]).intersection(box(-far, -far, far, far).difference(box(-X1, -Z1, X1, Z1))), BED - .012, TOP + .0045, .0030)
    for x, z, r in POCKETS: turn(M["pocket"], x, z, [(r - .0002, BED - .0004), (r - .001, BED - .03), (r - .010, .668), (.0001, .655)], 32)
    UVF[0] = cloth_uv; bed = box(-X1 - .004, -Z1 - .004, X1 + .004, Z1 + .004).difference(hole(0)); solid(M["cloth"], bed, BED - .010, BED, .0015)
    cm, mm = .078, .066
    for s in (-1, 1):
        cushion(M["cloth"], -X0 + cm, -mm, s, .036, .012, 0); cushion(M["cloth"], mm, X0 - cm, s, .012, .036, 0); cushion(M["cloth"], -Z0 + cm, Z0 - cm, s, .036, .036, 1)
    UVF[0] = lambda p, n: (p[0], p[2])
    # sights
    dia = lambda x, z, a, b: Polygon([(x - a, z), (x, z - b), (x + a, z), (x, z + b)])
    solid(M["pearl"], unary_union([dia(s * X0 * f, e * (Z1 + .075), .011, .0055) for s in (-1, 1) for e in (-1, 1) for f in (.25, .5, .75)] + [dia(e * (X1 + .075), Z0 * f, .0055, .011) for e in (-1, 1) for f in (-.5, 0, .5)]), TOP - .001, TOP + .0004, .0002)
    # body: aprons, a moulding, panels and legs
    ax, az = LX - .055, LZ - .050
    for s in (-1, 1):
        w(t, (0, .655, s * az), (2 * ax + .024, .190, .024), .003); w(t, (s * ax, .655, 0), (.024, .190, 2 * az - .02), .003)
        w(t, (0, .570, s * (az + .010)), (2 * ax + .060, .024, .030), .008); w(t, (s * (ax + .010), .570, 0), (.030, .024, 2 * az + .02), .008); w(t, (0, .738, s * (az + .010)), (2 * ax + .060, .022, .030), .008); w(t, (s * (ax + .010), .738, 0), (.030, .022, 2 * az + .02), .008)
        for x in (-.52, .52): dc.cbox(t, (x, .654, s * (az + .0135)), (.74, .110, .006), .0028)
        dc.cbox(t, (s * (ax + .0135), .654, 0), (.006, .110, .80), .0028)
    dc.cbox(M["pocket"], (0, .572, 0), (2 * ax, .010, 2 * az), .001)
    for x in (-LX + .16, LX - .16):
        for z in (-LZ + .16, LZ - .16):
            rest.turned_leg(M, x, z, .57, .080, 0); office.lathe(M["brass"], (x, .0, z), [(.030, 0), (.050, .004), (.054, .030), (.046, .036)], 28)
    # balls: 8 in the middle of the rack, a spot and a stripe in the back corners
    g = np.random.default_rng(8); fx = X0 / 2 - .02; y = BED + R_B + .0002; m = M["balls"]
    for row, line in enumerate(((1,), (11, 3), (14, 8, 6), (9, 4, 15, 13), (5, 10, 2, 12, 7))):
        for i, n in enumerate(line): a = g.uniform(-1.1, 1.1); ball(m, fx + row * R_B * 1.7325, y, (i - row / 2) * R_B * 2.004, n, (math.sin(a) * .7, 1.15, .9 * math.cos(a) * g.choice((-1, 1), p=(.3, .7))), g.uniform(-.7, .7))
    ball(M["cue"], -X0 / 2, y, .035, 0, (0, 1, 0)); M["cloth"].V; UVF[0] = lambda p, n: (p[0], p[2]); solid(M["ink"], Point(fx, 0).buffer(.0065, 8), BED - .001, BED + .0003, .0001); solid(M["ink"], Point(-X0 / 2, 0).buffer(.0055, 8), BED - .001, BED + .0003, .0001)
    at = (-.33, -Z1 - .075); dc.cbox(M["chalk"], (at[0], TOP + .0110, at[1]), (.022, .022, .022), .0015); dc.cbox(M["chalkTop"], (at[0], TOP + .0220, at[1]), (.0195, .0012, .0195), .0004); return M

# ---------- cues ----------
CUE = 1.45; SHAFT = [(210, 172, 116), (206, 138, 76), (196, 130, 76), (222, 186, 134), (214, 146, 84), (212, 150, 70)]
def cue_picture():
    """Six cues side by side, each all the way round, tip at the top."""
    N = 2048; im = Image.new("RGB", (N, N)); W = N / 6; Y = lambda metres: (CUE - metres) / CUE * N; g = np.random.default_rng(3); K = (18, 17, 18); GOLD = (206, 166, 82); IV = (236, 230, 208)
    for c in range(6):
        s = 4; w = int(W) + 1; q = Image.new("RGB", (w * 2, N), SHAFT[c]); a = np.asarray(q, float); n = np.asarray(Image.fromarray((g.random((24, 90)) * 255).astype(np.uint8)).resize((w * 2, N), Image.BICUBIC), float) / 255 - .5; q = Image.fromarray(np.clip(a * (1 + .22 * n)[:, :, None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(q); w2 = w * 2
        band = lambda a, b, col: d.rectangle([0, Y(b), w2, Y(a)], fill=col)
        def spikes(y0, y1, col, k, wide, off=0):
            for i in range(-1, k + 1): x = (i + .5 + off) * w2 / k; d.polygon([(x - wide * w2 / k, Y(y0)), (x, Y(y1)), (x + wide * w2 / k, Y(y0))], fill=col)
        def gems(y, h, col, k, edge=None):
            for i in range(k):
                x = (i + .5) * w2 / k; r = w2 / k * .32
                if edge: d.polygon([(x - r * 1.35, Y(y)), (x, Y(y + h * 1.3)), (x + r * 1.35, Y(y)), (x, Y(y - h * 1.3))], fill=edge)
                d.polygon([(x - r, Y(y)), (x, Y(y + h)), (x + r, Y(y)), (x, Y(y - h))], fill=col)
        band(CUE - .009, CUE, (58, 72, 86)); band(CUE - .036, CUE - .009, IV if c else (190, 150, 70))
        if c == 0:   # plain ash cue with an ebony butt
            spikes(.42, .74, K, 4, .5); band(0, .42, K); band(.055, .058, GOLD); band(.064, .067, GOLD)
        else:
            fore, trim, sleeve = [None, (20, 18, 20), IV, (240, 176, 20), (22, 20, 24), (20, 62, 42)][c], [None, GOLD, (24, 120, 140), (150, 30, 26), IV, (206, 92, 36)][c], [None, (20, 18, 20), IV, (240, 176, 20), (22, 20, 24), (20, 62, 42)][c]
            band(.735, .765, K); band(.741, .759, (196, 200, 204) if c in (1, 4, 5) else K); band(.735, .738, IV); band(.762, .765, IV); band(.45, .735, fore)
            if c in (1, 4): spikes(.46, .70, trim, 4, .30); spikes(.46, .67, (120, 34, 40) if c == 1 else GOLD, 4, .17); spikes(.46, .60, K, 4, .30, .5)
            elif c == 3: spikes(.46, .71, K, 4, .30); spikes(.46, .66, trim, 4, .16)
            elif c == 2: [gems(y, h, trim, 3, K) for y, h in ((.62, .040), (.555, .020), (.505, .030))]
            else: spikes(.46, .69, trim, 4, .24); spikes(.46, .64, fore, 4, .12); gems(.485, .012, IV, 6)
            band(.45, .456, trim); band(.459, .462, IV); band(.17, .45, (30, 30, 33))
            for y in np.arange(.17, .45, .0016): d.line([(0, Y(y)), (w2, Y(y) + 1)], fill=(44, 44, 48), width=1)
            band(.02, .17, sleeve); band(.163, .169, trim); band(.157, .160, IV if c != 2 else K); band(.026, .029, trim)
            if c in (2, 5): gems(.12, .022, trim, 3, K if c == 2 else IV); gems(.070, .022, trim, 3, K if c == 2 else IV)
            else: spikes(.04, .145, trim, 4, .28); spikes(.04, .125, K if c == 3 else (120, 34, 40), 4, .15); gems(.052, .012, IV, 4)
        band(0, .020, (14, 14, 15)); im.paste(q.resize((w, N), Image.LANCZOS), (int(c * W), 0))
    return im
def cue(M, c, x, z, y):
    v = lambda u, h: ((c + .01 + .98 * u) / 6, (CUE - (h - y)) / CUE); ends = [(.0001, 0), (.0118, .0005), (.0140, .006), (.0143, .02), (.0140, .17), (.0128, .45), (.0106, .75), (.0082, 1.10), (.0064, CUE - .036), (.0062, CUE - .009), (.0062, CUE - .004), (.0040, CUE - .0008), (.0001, CUE)]
    turn(M["cues"], x, z, [(r, y + h) for r, h in ends], 18, uv=v)

# ---------- the stand: its square corner goes into the corner of the room, at the back on the left ----------
def stand():
    M = dc.new(); S_ = .46; x0 = z0 = -.23; y0, y1, T1 = .036, .530, .018; b = M["board"]; UVF[0] = lambda p, n: (p[0], p[2] + p[1])
    arc = [(S_ * .30 * 0 + S_ * math.cos(a) ** .80, S_ * math.sin(a) ** .80) for a in np.linspace(0, math.pi / 2, 33)]; cut = .055
    pts = [(0, 0), (S_, 0), (S_, cut)] + [(p[0] * 1.0, p[1]) for p in arc if p[0] < S_ - .004 and p[1] < S_ - .004 and p[1] > cut and p[0] > cut] + [(cut, S_), (0, S_)]
    shape = Polygon([(x0 + a, z0 + c) for a, c in pts]).buffer(-.012).buffer(.012, 6)
    slots = [(x0 + .125 + i * .078, z0 + .042) for i in range(4)] + [(x0 + .042, z0 + .125 + i * .078) for i in range(4)]; posts = [(x0 + .036, z0 + .036), (x0 + S_ - .034, z0 + .040), (x0 + .040, z0 + S_ - .034)]
    dips = [(x0 + .165, z0 + .135, .037), (x0 + .285, z0 + .125, .037), (x0 + .125, z0 + .245, .037), (x0 + .120, z0 + .345, .037), (x0 + .270, z0 + .255, .054)]
    small = unary_union([Point(x, z).buffer(.0215, 12) for x, z in slots]); big = unary_union([Point(x, z).buffer(r, 20) for x, z, r in dips])
    solid(b, shape.difference(small), y1, y1 + T1 - .004, .0002, under=True); solid(b, shape.difference(small).difference(big), y1 + T1 - .005, y1 + T1, .0015)
    solid(b, shape, y0, y0 + T1, .0025, under=True)
    for x, z in slots: turn(M["black"], x, z, [(.0172, y1 - .001), (.0172, y1 + T1 + .0005)], 24, inward=True); turn(M["black"], x, z, [(.0172, y1 + T1 + .0012), (.0190, y1 + T1 + .0028), (.0245, y1 + T1 + .0022), (.0255, y1 + T1 - .0005)][::-1], 24); turn(M["black"], x, z, [(.0215, y1 - .004), (.0215, y1 + .001)], 24); turn(M["black"], x, z, [(.0190, y0 + T1), (.0186, y0 + T1 + .0012), (.0001, y0 + T1 + .0013)], 24)
    for x, z in posts:
        turn(M["chrome"], x, z, [(.0160, y0 + T1), (.0160, y1)], 28); turn(M["chrome"], x, z, [(.0120, y1 + T1), (.0120, y1 + T1 + .008), (.0105, y1 + T1 + .0095), (.0001, y1 + T1 + .0095)], 24)
        turn(M["black"], x, z, [(.0001, 0), (.0240, 0), (.0255, .006), (.0140, .018), (.0130, y0 + .001)], 24)
    fx = x0 + .30; turn(M["black"], fx, fx, [(.0001, 0), (.0240, 0), (.0255, .006), (.0140, .018), (.0130, y0 + .001)], 24)
    for c, i in enumerate((1, 3, 0, 4, 6, 7)): cue(M, c, *slots[i], y0 + T1 + .0014)
    y = y0 + T1 + R_B
    for n, x, z, f, r in ((5, .150, .165, (-.3, .5, 1), .5), (6, .205, .135, (.6, 1, .5), .2), (3, .190, .212, (-.2, .3, 1), -.4), (7, .228, .262, (.1, .5, 1), .5), (4, .262, .172, (-.3, .3, 1), .3), (1, .318, .195, (.2, .1, 1), -.1)): ball(M["balls"], x0 + x, y, z0 + z, n, f, r)
    return M, y0, y1, T1

if __name__ == "__main__":
    # pictures: cloth and stand colours to choose from, the balls and the cues
    g = np.random.default_rng(5); n = 512; yy, xx = np.mgrid[0:n, 0:n]; weave = .5 + .5 * np.sin((xx + yy) * 2 * math.pi / 8); fuzz = np.zeros((n, n))
    for s, a in ((512, .5), (128, .3), (32, .2)): q = g.random((s, s)); q = np.pad(q, 2, mode="wrap"); k = n // s; z = np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((n + 4 * k,) * 2, Image.BICUBIC), float)[2 * k:2 * k + n, 2 * k:2 * k + n] / 255 - .5; fuzz += a * z
    shade = 1 + .16 * (weave - .5) + .22 * fuzz
    CLOTHS = [("Green", (24, 116, 82)), ("Blue", (22, 88, 146)), ("Red", (164, 30, 34))]
    for i, (_, c) in enumerate(CLOTHS, 1): save_dds(office.timber_colour(shade, c), f"images/colour/officeCloth_{i}.dds")
    grain = np.asarray(Image.open(S + "images/art/panelWalnut.dds").convert("L"), float); grain = grain / grain.mean() - 1; STANDS = [("Natural oak", (198, 148, 92), .42), ("White", (232, 232, 229), .015), ("Dark walnut", (92, 60, 38), .8)]
    for i, (_, c, a) in enumerate(STANDS, 1): save_dds(office.timber_colour(1 + a * np.clip(grain, -.7, .7), c), f"images/colour/officeStand_{i}.dds")
    save_dds(ball_picture(), "images/art/poolBalls.dds"); save_dds(cue_picture(), "images/art/poolCues.dds")
    swap("scripts/PlaceableOfficeColour.lua", ('{ name = "officeWorktop", title = "Worktop" } }', '{ name = "officeWorktop", title = "Worktop" },\n    { name = "officeCloth", title = "Cloth colour" }, { name = "officeStand", title = "Stand colour" } }'))
    PAL.update(leather=((30, 24, 22), 0, .5), pocket=((10, 10, 11), 0, .9), pearl=((232, 228, 214), 0, .15), cue=((244, 240, 226), 0, .06), ink=((16, 18, 17), 0, .8), chalk=((40, 92, 150), 0, .6), chalkTop=((64, 128, 190), 0, .95), brass=((184, 146, 74), 1, .28), black=((18, 18, 20), 0, .5), chrome=((226, 228, 231), 1, .08))
    conf = lambda kind, title, rows, default=1: f'    <{kind}Configurations title="{title}">\n' + "".join(f'        <{kind}Configuration name="{a}" color="{lin(c)}" saveId="{kind}{i}"' + (' isDefault="true"' if i == default else "") + "/>\n" for i, (a, c, *_) in enumerate(rows, 1)) + f"    </{kind}Configurations>\n"
    faces = lambda *k: "    <officeColour>\n" + "".join(f'        <face node="{a}" kind="{b}"/>\n' for a, b in k) + "    </officeColour>\n"; t = get("xml/trophies.xml").replace("\r\n", "\n"); a, b_ = t.index("    <officeTimberConfigurations"), t.index("</officeTimberConfigurations>\n") + len("</officeTimberConfigurations>\n"); TIMBER = t[a:b_]
    raw = get("xml/poolTable.xml")
    M = tidy(table()); order = write_item("poolTable", M, {"timber": "../images/colour/officeTimber_2.dds", "cloth": "../images/colour/officeCloth_1.dds"}, [((0, .69, 0), (2 * LX, .27, 2 * LZ))] + [((x, .28, z), (.18, .56, .18)) for x in (-LX + .16, LX - .16) for z in (-LZ + .16, LZ - .16)], {"balls": "../images/art/poolBalls.dds"})
    item_xml("poolTable", "officeColour", conf("officeCloth", "Cloth colour", CLOTHS) + TIMBER + faces(("cloth", "officeCloth"), ("timber", "officeTimber")), AREA + [(k, f"0>0|{order.index(k)}") for k in ("cloth", "timber")]); print("table", {k: len(m.T) for k, m in M.items()}, sum(len(m.T) for m in M.values()))
    M, y0, y1, T1 = stand(); tidy(M); order = write_item("cueStand", M, {"board": "../images/colour/officeStand_1.dds"}, [((-.02, .29, -.02), (.42, .52, .42)), ((-.03, 1.0, -.185), (.36, .95, .06)), ((-.185, 1.0, -.03), (.06, .95, .36))], {"balls": "../images/art/poolBalls.dds", "cues": "../images/art/poolCues.dds"})
    for a, b_ in (("<name>Pool table</name>", "<name>Pool cue stand</name>"), ("images/poolTable.dds", "images/cueStand.dds"), ("i3d/poolTable.i3d", "i3d/cueStand.i3d"), ("<price>600</price>", "<price>120</price>")): assert raw.count(a) == 1; raw = raw.replace(a, b_)
    put("xml/cueStand.xml", raw); item_xml("cueStand", "officeColour", conf("officeStand", "Stand colour", STANDS) + faces(("board", "officeStand")), AREA + [("board", f"0>0|{order.index('board')}")]); print("stand", {k: len(m.T) for k, m in M.items()}, sum(len(m.T) for m in M.values()))
    put("scripts/PlaceableOfficeLand.lua", open("PlaceableOfficeLand.lua", encoding="utf-8").read())
    swap("modDesc.xml", ("<version>0.1.7.0</version>", "<version>0.1.8.1</version>"), ('        <storeItem xmlFilename="xml/poolTable.xml"/>\n', '        <storeItem xmlFilename="xml/poolTable.xml"/>\n        <storeItem xmlFilename="xml/cueStand.xml"/>\n'))
    for k in ("poolTable", "cueStand"):
        if os.path.exists(f"icon_{k}.png"): Image.open(f"icon_{k}.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/{k}.dds", pixel_format="DXT5")
