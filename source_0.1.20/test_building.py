"""Checks the offices: settings name the right parts, walls are closed, every room and every piece can be reached, nothing overlaps, no surfaces share a plane.
Arguments: mod folder, folder of text models, file with the sizes of the furniture."""
import sys, re, json, math, numpy as np, xml.dom.minidom as md, os
from collections import deque
MOD, TXT, SIZES = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); exec(open(os.path.dirname(os.path.abspath(__file__)) + "/designs.py").read())
kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; root = lambda q: kids(q.getElementsByTagName("Scene")[0])[0]; TOTAL = 0
tree = lambda n: (n.tagName, n.getAttribute("name"), n.getAttribute("translation") and tuple(round(float(v), 3) for v in n.getAttribute("translation").split()), [tree(k) for k in kids(n)])
def check(key):
    bad = []; x = md.parse(f"{MOD}/xml/{key}.xml"); c = md.parse(f"{MOD}/i3d/{key}.i3d"); d = md.parse(f"{TXT}/{key}.i3d"); text = open(f"{MOD}/xml/{key}.xml").read(); D = DESIGNS[key]
    if [tree(k) for k in kids(root(c))] != [tree(k) for k in kids(root(d))]: bad.append("converted parts differ")
    ids = {}
    for e in x.getElementsByTagName("i3dMapping"):
        n = root(c)
        for q in filter(None, e.getAttribute("node")[2:].split("|")): n = kids(n)[int(q)]
        ids[e.getAttribute("id")] = n
        if e.getAttribute("id") not in ("itemRoot", "signGold", "walls") and n.getAttribute("name") != e.getAttribute("id"): bad.append(("wrong part", e.getAttribute("id"), n.getAttribute("name")))
    if ids["signGold"].getAttribute("name") != "gilt": bad.append("sign colour")
    if "walls" in ids and ids["walls"].getAttribute("name") != "brick": bad.append("wall finish on the wrong part")
    used = set(re.findall(r'(?:[nN]ode|root)="(\w+)"', text)); bad += [("missing", q) for q in used - set(ids)] + [("unused", q) for q in set(ids) - used]
    for n in ids:
        if re.match(r"(light\d|lowLight|porchLight)", n) and (ids[n].tagName != "Light" or not ids[n].getAttribute("range")): bad.append(("no light", n))
    sh = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}; byname = {n.getAttribute("name"): n for n in d.getElementsByTagName("Shape")}
    def tris(n): s = sh[n.getAttribute("shapeId")]; V = np.array([[float(q) for q in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]); return V, np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")])
    boxes = lambda n: (lambda B: (B.min(1), B.max(1)))(tris(byname[n])[0].reshape(-1, 24, 3)); lo, hi = boxes("collision"); wall = (hi[:, 1] > .3) & (lo[:, 1] < 1.7)
    F = []                                           # the furniture as boxes
    for e in x.getElementsByTagName("item"):
        n = os.path.basename(e.getAttribute("filename"))[:-4]; a, b = map(np.array, SIZES[n]); p = np.array([float(v) for v in e.getAttribute("translation").split()]); t = math.radians(float(e.getAttribute("turn"))); q = np.array([[px * math.cos(t) + pz * math.sin(t), py, -px * math.sin(t) + pz * math.cos(t)] for px in (a[0], b[0]) for py in (a[1], b[1]) for pz in (a[2], b[2])]) + p; F.append((n, q.min(0), q.max(0)))
    over = lambda a, b, c_, d_, g=.004: bool(((np.minimum(b, d_) - np.maximum(a, c_)) > g).all())
    fine = lambda a, b: "rug" in (a, b) or {a, b} & {"tableBoardroomSet", "diningTable"} and {a, b} & {"meetingChair", "diningChair"}
    for i, (n, a, b) in enumerate(F):
        for m, a2, b2 in F[i + 1:]:
            if over(a, b, a2, b2) and not fine(n, m): bad.append(("furniture overlaps", n, m, np.round(np.minimum(b, b2) - np.maximum(a, a2), 2).tolist()))
        for l, h in zip(lo, hi):
            if h[1] > .05 and over(a, b, l, h, .012): bad.append(("in the wall", n, np.round(np.minimum(b, h) - np.maximum(a, l), 2).tolist()))
        flat = lambda q: q[[0, 2]]                   # on the floor plan, whatever the height: a rug under a wall counts too
        if n == "rug" and any(l[1] < .5 and h[1] > .3 and (np.minimum(flat(b), flat(h)) - np.maximum(flat(a), flat(l)) > .0).all() for l, h in zip(lo, hi)): bad.append(("under a wall", n))
        if a[0] < -D["x"] or b[0] > D["x"] or a[2] < -D["z"] or b[2] > D["z"]: bad.append(("outside", n))
    open_, shut = [], []                             # doors
    for e in re.findall(r'<part node="(\w+)">.*?rotation="0 (-?\d+) 0"/></part>', text):
        o = np.array([float(v) for v in ids[e[0]].getAttribute("translation").split()]); (l,), (h,) = boxes(e[0] + "Collision"); shut.append((o + l, o + h))
        for f in np.linspace(0, 1, 13):
            t = math.radians(float(e[1]) * f); q = np.array([[px * math.cos(t) + pz * math.sin(t), py, -px * math.sin(t) + pz * math.cos(t)] for px in np.linspace(l[0], h[0], 12) for pz in np.linspace(l[2], h[2], 12) for py in (l[1], 1.0, h[1])]) + o
            for n, a, b in F:
                far = np.hypot(q[:, 0] - o[0], q[:, 2] - o[2]) > .08
                if n != "rug" and (far[:, None] & (q > a + .005) & (q < b - .005)).all(1).any(): bad.append(("door hits", e[0], n, round(f, 2)))
            if f == 1: open_ += [(p - .03, p + .03) for p in q]
            if .1 < f:
                for a, b in zip(lo[wall], hi[wall]):
                    if ((np.hypot(q[:, 0] - o[0], q[:, 2] - o[2]) > .08)[:, None] & (q > a + .02) & (q < b - .02)).all(1).any(): bad.append(("door hits a wall", e[0], round(f, 2)))
    ways = [(l, h, h - l) for l, h in shut]          # every doorway, all of its width, clear for a metre on both sides
    if "open" in D: ways.append((np.array((D["open"][0], 0, D["z"] - .05)), np.array((D["open"][1], 2, D["z"] + .05)), np.array((2, 2, .1))))
    for l, h, s in ways:
        ax = 0 if s[0] < s[2] else 2; l2, h2 = l.copy(), h.copy(); l2[ax] -= .85; h2[ax] += .85; l2[2 - ax] += .03; h2[2 - ax] -= .03
        for n, a, b in F:
            if n != "rug" and a[1] < 2 and over(a, b, l2, h2): bad.append(("stands in a doorway", n, np.round((l + h) / 2, 2).tolist()))
    G = .05; NX, NZ = int((2 * D["x"] + 6) / G), int((2 * D["z"] + 6) / G); at = lambda i, k: (i * G - D["x"] - 3, k * G - D["z"] - 3)
    def reach(extra, r=.24):
        M = np.zeros((NX, NZ), bool); xs, zs = np.arange(NX) * G - D["x"] - 3, np.arange(NZ) * G - D["z"] - 3
        for a, b in list(zip(lo[wall], hi[wall])) + extra: M |= np.outer((xs > a[0] - r) & (xs < b[0] + r), (zs > a[2] - r) & (zs < b[2] + r))
        S = np.zeros_like(M); q = deque([(NX // 2, NZ - 2)]); S[q[0]] = True
        while q:
            i, k = q.popleft()
            for a, b in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
                if 0 <= a < NX and 0 <= b < NZ and not M[a, b] and not S[a, b]: S[a, b] = True; q.append((a, b))
        return S, xs, zs
    S, xs, zs = reach(shut, .02); n = int(S[np.ix_(abs(xs) < D["x"] - .4, abs(zs) < D["z"] - .4)].sum())
    if n and "open" not in D: bad.append(("way in with the doors shut", n))
    S, xs, zs = reach(open_ + [(a, b) for q, a, b in F if a[1] < 1.6 and q != "rug"])
    for q, a, b in F:                                # within half a metre of each piece
        near = np.outer((xs > a[0] - .5) & (xs < b[0] + .5), (zs > a[2] - .5) & (zs < b[2] + .5))
        if not (S & near).any() and not re.match("meetingChair|dining|tableBoard|wall|plant", q): bad.append(("cannot reach", q, np.round((a + b) / 2, 1).tolist()))
    for e in re.findall(r'riggerNode="(\w+)"', text):
        (l,), (h,) = boxes(e)
        if not (S & np.outer((xs > l[0]) & (xs < h[0]), (zs > l[2]) & (zs < h[2]))).any(): bad.append(("cannot reach", e))
    Q = []                                           # flat faces in the same place would flicker
    for n in kids(kids(root(d))[0]):
        V, T = tris(n)
        for t in range(0, len(T) - 1, 2):
            q = V[sorted(set(T[t]) | set(T[t + 1]))]; s = q.max(0) - q.min(0); ax = [a for a in range(3) if s[a] < 1e-6]
            if len(q) == 4 and len(ax) == 1: a = ax[0]; N = np.cross(V[T[t][1]] - V[T[t][0]], V[T[t][2]] - V[T[t][0]]); Q.append((a, np.sign(N[a]), q[0][a], *np.delete(q.min(0), a), *np.delete(q.max(0), a), n.getAttribute("name")))
    Q.sort(key=lambda q: (q[0], q[1], q[2])); seen = {}; mid = np.array([[lo[:, a], hi[:, a]] for a in range(3)])
    solid = lambda p: ((lo + .001 < p) & (p < hi - .001)).all(1).any()
    for i, p in enumerate(Q):
        for q in Q[i + 1:]:
            if q[:2] != p[:2] or q[2] - p[2] > .0014: break
            u, v = min(p[5], q[5]) - max(p[3], q[3]), min(p[6], q[6]) - max(p[4], q[4])
            if u > .004 and v > .004 and p[7] != q[7]:
                w = np.insert(np.array([max(p[3], q[3]) + u / 2, max(p[4], q[4]) + v / 2]), p[0], p[2] + p[1] * .004)
                if w[1] < .005 or solid(w): continue  # inside a wall, or under the floor
                seen.setdefault((p[7], q[7], "xyz"[p[0]], int(p[1])), []).append(np.round(w, 3).tolist() + [round(float(u), 3), round(float(v), 3)])
    for k, v in seen.items(): print("  same plane", k, len(v), v[:2])
    print(key, len(F), "pieces, problems", bad); return len(bad)
sys.exit(sum(check(k) for k in DESIGNS) and 1)
