"""Checks a head office (stoneFarmhouse or headOffice) outside the game. Arguments: name, Yard folder (converted), Furniture folder, text model, furniture shapes (furn.pkl).
Settings name the right parts; pieces exist and touch neither walls nor each other; doors swing free; a player can walk to every room, piece and switch, and up the stairs; no way in with the doors shut; no flickering faces."""
import sys, re, math, os, pickle, numpy as np, xml.dom.minidom as md; from collections import deque
KEY, YARD, FURN, TXT, SHAPES = sys.argv[1:6]; MODERN = KEY == "headOffice"; bad = []
kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; root = lambda q: kids(q.getElementsByTagName("Scene")[0])[0]
tree = lambda n: (n.tagName, n.getAttribute("name"), n.getAttribute("translation") and tuple(round(float(v), 3) for v in n.getAttribute("translation").split()), [tree(k) for k in kids(n)])
text = open(f"{YARD}/xml/{KEY}.xml").read(); x = md.parseString(text); c = md.parse(f"{YARD}/i3d/{KEY}.i3d"); d = md.parse(TXT)
if tree(root(c)) != tree(root(d)): bad.append("converted parts differ")
if os.path.getsize(f"{YARD}/i3d/{KEY}.i3d.shapes") < 5e5: bad.append("no shapes file")
for f in re.findall(r'filename="\.\./([^"]+)"', open(f"{YARD}/i3d/{KEY}.i3d", encoding="latin-1").read()): bad += [] if os.path.exists(f"{YARD}/{f}") else [("no file", f)]
ids = {}
for e in x.getElementsByTagName("i3dMapping"):
    n = root(c)
    for q in filter(None, e.getAttribute("node")[2:].split("|")): n = kids(n)[int(q)]
    i = e.getAttribute("id"); ids[i] = n
    if i not in ("itemRoot", "signGold", "signWhite") and not i.endswith("Paint") and n.getAttribute("name") != i: bad.append(("wrong part", i, n.getAttribute("name")))
if ids["signWhite" if MODERN else "signGold"].getAttribute("name") != ("white" if MODERN else "gilt"): bad.append("sign colour")
used = set(re.findall(r'(?:[nN]ode|root)="(\w+)"', text)); bad += [("missing", q) for q in used - set(ids)] + [("unused", q) for q in set(ids) - used]
SH = {}
for s in d.getElementsByTagName("IndexedTriangleSet"): SH[s.getAttribute("name")] = (np.array([[float(q) for q in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]), np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]), np.array([[float(q) for q in v.getAttribute("n").split()] for v in s.getElementsByTagName("v")]))
for n, (V, T, N) in SH.items():                  # faces look the way their normals say; no point without a face
    if n == "beam": q = np.einsum("ij,ij->i", np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), N[T[:, 0]]); w = np.where(q < -1e-9)[0]; print(len(w), q[w][:4], V[T[w[:2]]].round(3).tolist() if len(w) else "")
    if (np.einsum("ij,ij->i", np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), N[T[:, 0]]) < -1e-9).any(): bad.append(("inside out", n))
    if len(np.unique(T)) != len(V): bad.append(("loose points", n))
M_VIS = {k.getAttribute("name") for k in kids(next(q for q in kids(root(d)) if q.getAttribute("name") == "visual"))}; V, T, _ = SH["collision"]; TRI = V[T]
# ---------- where the furniture stands ----------
S = pickle.load(open(SHAPES, "rb")); F = []; seats = 0
for e in x.getElementsByTagName("item"):
    k = os.path.basename(e.getAttribute("filename"))[:-4]; p = np.array([float(v) for v in e.getAttribute("translation").split()]); t = math.radians(float(e.getAttribute("turn"))); q = np.concatenate([np.array(o["p"]).reshape(-1, 3) for o in S[k]]); q = np.stack([q[:, 0] * math.cos(t) + q[:, 2] * math.sin(t), q[:, 1], -q[:, 0] * math.sin(t) + q[:, 2] * math.cos(t)], 1) + p; F.append((k, q.min(0), q.max(0)))
    if not os.path.exists(f"{FURN}/xml/{k}.xml") or f"xml/{k}.xml" not in open(f"{FURN}/modDesc.xml").read(): bad.append(("not in the Furniture mod", k))
    n = open(f"{FURN}/xml/{k}.xml").read().count("<seat "); seats += n
    if re.search("sofa|[cC]hair", k) and not n: bad.append(("no seat", k))
for p in re.findall(r'pictures="([^"]+)"', text):      # each choice has its pictures
    for q in p.split(): bad += [("no picture", q + s_) for s_ in ("", "_normal")[:1 if "Cladding" in q else 2] if not os.path.exists(f"{YARD}/images/colour/{q}{s_}.dds")]
# the solid parts as boxes of 24 points (the sloping ones, after them, are looked at by the walk)
cut = next(i for i in range(0, len(V), 24) if len(V[i:i + 24]) < 24 or len(np.unique(V[i:i + 24].round(4), axis=0)) != 8 or any(len(np.unique(V[i:i + 24][:, a].round(4))) != 2 for a in range(3))); B = V[:cut].reshape(-1, 24, 3); lo, hi = B.min(1), B.max(1)
over = lambda a, b, c_, d_, g: bool(((np.minimum(b, d_) - np.maximum(a, c_)) > g).all())
for i, (n, a, b) in enumerate(F):
    for l, h in zip(lo, hi):
        if over(a, b, l, h, .016) and not (n == "logBurner" and l[1] > 1.7): bad.append(("in the wall", n, np.round((a + b) / 2, 1).tolist()))   # its pipe goes up the chimney
    for m, a2, b2 in F[i + 1:]:
        if over(a, b, a2, b2, .02) and not ({n, m} & {"officeChair", "meetingChair", "diningChair"} and {n, m} & {"computerDesk", "financeDesk", "diningTable", "tableBoardroomSet"}): bad.append(("furniture overlaps", n, m))
# ---------- doors ----------
turn = {n: float(a) for n, a in re.findall(r'<part node="(\w+)">.*?rotation="0 (-?\d+) 0"/></part>', text)}; OPENED, SHUT, LEAVES = [], [], []
for n, a in turn.items():
    o = np.array([float(v) for v in ids[n].getAttribute("translation").split()]); q = SH[n + "Collision"][0]; l, h = q.min(0), q.max(0); SHUT.append((o + l, o + h)); g = np.array([(u, y, w) for u in np.linspace(l[0], h[0], 14) for y in (l[1] + .02, 1., h[1]) for w in np.linspace(l[2], h[2], 14)]); far = np.hypot(g[:, 0], g[:, 2]) > .2
    for f in np.linspace(.05, 1, 20):
        r = math.radians(a * f); p = np.stack([g[:, 0] * math.cos(r) + g[:, 2] * math.sin(r), g[:, 1], -g[:, 0] * math.sin(r) + g[:, 2] * math.cos(r)], 1) + o
        for who, sets in (("furniture", [(k, a_, b_) for k, a_, b_ in F]), ("wall", [(i, l_, h_) for i, (l_, h_) in enumerate(zip(lo, hi))])):
            for k, a_, b_ in sets:
                if (far[:, None] & (p > a_ + .012) & (p < b_ - .012)).all(1).any(): bad.append(("door hits " + who, n, k, round(float(f), 2)))
    for m, p2 in LEAVES:
        if (np.abs(p[:, None] - p2[None])[..., [0, 2]].max(2) < .03).any(): bad.append(("open doors meet", n, m))
    LEAVES.append((n, p)); OPENED += [(q - .03, q + .03) for q in p]
# ---------- which door or switch the game offers: of the triggers the player stands in, the one whose part is nearest ----------
place = lambda n: np.array([float(v) for v in (ids[n].getAttribute("translation") or "0 0 0").split()]); ZONE = {n: (SH[n][0].min(0) + place(n), SH[n][0].max(0) + place(n), place(n)) for n in re.findall(r'riggerNode="(\w+)"', text)}
for n, (l, h) in zip(turn, SHUT):
    own = ("front" if n.startswith("front") and MODERN else n) + "Trigger"; ax = 2 if h[0] - l[0] > h[2] - l[2] else 0; m = (l + h) / 2
    for d_ in (-1.05, -.8, -.6, -.4, .4, .6, .8, 1.05):
        for side in (-.25, 0, .25):
            p = m.copy(); p[1] = 1.; p[ax] += d_; p[2 - ax] += side; near = [(round(float(np.linalg.norm(p - o)), 3), k) for k, (a_, b_, o) in ZONE.items() if ((p > a_) & (p < b_)).all()]
            if (abs(d_) < 1 and near and min(near)[1] != own and min(near)[0] < min([q for q, k in near if k == own], default=9) - .05) or (not near and abs(d_) < 1.1): bad.append(("another prompt comes first at", n, d_, side, min(near, default=None)))
    a_, b_ = l + .09, h - .09; a_[ax], b_[ax] = l[ax] - .12, h[ax] + .12      # nothing across the doorway once the door is open
    for k, (V_, T_, _) in SH.items():
        if k in M_VIS:
            t_ = V_[T_]; hit = ((t_.max(1) > a_) & (t_.min(1) < b_)).all(1)
            if hit.any(): bad.append(("something across the doorway", n, k, t_[hit][0].round(2).tolist()))
for n, a, b in F:                                # knees need room between a sofa and the table before it
    for m, a2, b2 in F:
        if "sofa" in n and m == "coffeeTable" and abs(a[1] - a2[1]) < .5:
            gx, gz = (max(a2[i] - b[i], a[i] - b2[i]) for i in (0, 2)); wide = 0 if b[0] - a[0] > b[2] - a[2] else 2; front = gz if wide == 0 else gx
            if max(gx, gz) < 3: print("sofa to coffee table", round(float(front), 2), "beside it" if (gx if wide == 0 else gz) > 0 else "in front"); bad += [("table too close to the sofa", front)] if front < .45 and (gx if wide == 0 else gz) <= 0 else []
# ---------- what has its own prompt in the furniture (it goes by distance on the plan, and may be on another floor) ----------
SWITCH = []
for e in x.getElementsByTagName("item"):
    k = os.path.basename(e.getAttribute("filename"))[:-4]; s_ = open(f"{FURN}/xml/{k}.xml").read(); r = 2.4 if "<officeTv" in s_ else 1.7 if "<officeBrew" in s_ else 2.2 if "canSwitch" in s_ else 1.8 if re.search(r"type=.officeControl", s_) else 0
    if r: q = [float(v) for v in e.getAttribute("translation").split()]; SWITCH.append((k, q[0], q[2], r))
for e in x.getElementsByTagName("item"):           # staff on a seat: The Contractor's "Talk to" reaches 2.5 m on the plan; pieces upstairs keep to their floor since 0.3.4.0
    k = os.path.basename(e.getAttribute("filename"))[:-4]; q = [float(v) for v in e.getAttribute("translation").split()]; t = math.radians(float(e.getAttribute("turn")))
    if q[1] < 1.5:
        for a_, b_ in re.findall(r'<seat translation="(\S+) (\S+)"', open(f"{FURN}/xml/{k}.xml").read()): a_, b_ = float(a_), float(b_); SWITCH.append((k + " (staff)", q[0] + a_ * math.cos(t) + b_ * math.sin(t), q[2] - a_ * math.sin(t) + b_ * math.cos(t), 2.5))
for n, (l, h) in zip(turn, SHUT):
    ax = 2 if h[0] - l[0] > h[2] - l[2] else 0; m = (l + h) / 2
    for d_ in (-1, -.8, -.6, -.4, .4, .6, .8, 1):
        p = m.copy(); p[ax] += d_
        for k, x_, z_, r in SWITCH:
            f_ = math.hypot(p[0] - x_, p[2] - z_)
            if f_ < r and f_ < math.hypot(d_, 1): bad.append(("furniture prompt comes first at", n, d_, k, round(f_, 2)))
# ---------- a walk: columns of 8 cm, floors where rays from above meet solid faces, steps of 0.4 m at most, 1.8 m of headroom ----------
G = .08; X0, Z0 = (-14.5, -8.) if MODERN else (-11.5, -6.5); NX, NZ = (int(29 / G), int(18.5 / G)) if MODERN else (int(22.5 / G), int(13.5 / G)); xs, zs = X0 + G * np.arange(NX) + .013, Z0 + G * np.arange(NZ) + .017; COL = [[[] for _ in range(NZ)] for _ in range(NX)]
def column(tris, up=None):
    for t in tris:
        a, b = t.min(0), t.max(0); n = np.cross(t[1] - t[0], t[2] - t[0])
        if abs(n[1]) < 1e-9: continue
        I = np.where((xs >= a[0]) & (xs <= b[0]))[0]; K = np.where((zs >= a[2]) & (zs <= b[2]))[0]
        if not len(I) or not len(K): continue
        X, Z = np.meshgrid(xs[I], zs[K], indexing="ij"); ok = np.ones_like(X, bool)
        for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): s = (q[0] - p[0]) * (Z - p[2]) - (q[2] - p[2]) * (X - p[0]); ok &= (s <= 1e-9) if n[1] > 0 else (s >= -1e-9)
        Y = t[0][1] - (n[0] * (X - t[0][0]) + n[2] * (Z - t[0][2])) / n[1]
        for i, k in zip(*np.where(ok)): COL[I[i]][K[k]].append((round(float(Y[i, k]), 3), n[1] > 0))
def boxtris(a, b):
    P = lambda y: [np.array((a[0], y, a[2])), np.array((a[0], y, b[2])), np.array((b[0], y, b[2])), np.array((b[0], y, a[2]))]; u, l = P(b[1]), P(a[1]); return [np.array(q) for q in ((u[0], u[1], u[2]), (u[0], u[2], u[3]), (l[0], l[2], l[1]), (l[0], l[3], l[2]))]
def spans(extra):
    global COL; COL = [[[] for _ in range(NZ)] for _ in range(NX)]; column(TRI); [column(boxtris(a, b)) for a, b in extra]; out = {}
    for i in range(NX):
        for k in range(NZ):
            deep, full, start = 0, [], None
            for y, top in sorted(set((y, t) for y, t in COL[i][k]) and COL[i][k] or [], key=lambda q: (q[0], q[1])):
                if not top: start = y if deep == 0 else start; deep += 1
                else:
                    deep = max(0, deep - 1)
                    if deep == 0: full.append((start if start is not None else -9, y)); start = None
            m = []
            for a, b in sorted(full + [(-9, 0.)]): m = m[:-1] + [(m[-1][0], max(m[-1][1], b))] if m and a <= m[-1][1] + .001 else m + [(a, b)]
            out[i, k] = m
    return out
R = [(i, k) for i in range(-3, 4) for k in range(-3, 4) if math.hypot(i, k) * G <= .225]     # the player is 0.45 m wide here
def walk(extra):
    W = spans(extra); stand = {}
    for (i, k), m in W.items():
        stand[i, k] = [y for j, (_, y) in enumerate(m) if (m[j + 1][0] if j + 1 < len(m) else 99) - y >= 1.8]
    def free(i, k, y):
        for a, b in R:
            for l, h in W.get((i + a, k + b), [(-9, 99)]):
                if l < y + 1.75 and h > y + .42: return False
        return True
    q = deque([(NX // 2, NZ - 3, 0.)]); seen = set(q)
    while q:
        i, k, y = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y2 in stand.get((i + a, k + b), ()):
                if abs(y2 - y) <= .4 and (i + a, k + b, y2) not in seen and free(i + a, k + b, y2): seen.add((i + a, k + b, y2)); q.append((i + a, k + b, y2))
    return seen
if __name__ == "__main__":
    inn = (lambda s: [q for q in s if abs(xs[q[0]]) < 11.6 and abs(zs[q[1]]) < 5.6]) if MODERN else lambda s: [q for q in s if -9.1 < xs[q[0]] < -3.3 and abs(zs[q[1]]) < 3.6 or -2.9 < xs[q[0]] < 8.8 and abs(zs[q[1]]) < 3.1]
    from multiprocessing import Pool
    with Pool(2) as p: s, o = p.map(walk, [SHUT, OPENED + [(a, b) for k, a, b in F]])
    if inn(s): bad.append(("way in with the doors shut", len(inn(s)), min(inn(s))))
    o = np.array(sorted(o)); P = np.stack([xs[o[:, 0].astype(int)], o[:, 2], zs[o[:, 1].astype(int)]], 1); up = P[(P[:, 1] > 2.9) & (abs(P[:, 1] - 3) < .1)]
    ROOMS = {"main office": (-2.9, 4.2, -3.2, 3.2, 0), "manager": (4.4, 8.9, -3.2, 3.2, 0), "hall": (-6.9, -3.3, 1.8, 3.7, 0), "toilet": (-9.1, -7.1, 1.8, 3.7, 0), "kitchen": (-9.1, -5.8, -3.7, .6, 0), "boot room": (-5.6, -3.3, -3.7, .6, 0), "games room, back": (-9.1, -3.3, -3.7, .6, 3), "games room, front": (-9.1, -3.3, 1.8, 3.7, 3)}
    if MODERN: ROOMS = {"canteen": (-11.7, -6.1, .1, 5.7, 0), "boot room": (-11.7, -6.1, -5.7, -.1, 0), "reception": (-5.9, -.1, .1, 5.7, 0), "passage": (-5.9, -.1, -1.6, -.1, 0), "toilet 1": (-5.9, -3.1, -5.7, -1.8, 0), "toilet 2": (-2.9, -.1, -5.7, -1.8, 0), "operations": (.1, 5.9, -5.7, 5.7, 0), "boardroom": (6.1, 11.7, .1, 5.7, 0), "manager": (6.1, 11.7, -5.7, -.1, 0)}
    for n, (a, b, e, f, y) in ROOMS.items():
        m = ((P[:, 0] > a) & (P[:, 0] < b) & (P[:, 2] > e) & (P[:, 2] < f) & (abs(P[:, 1] - y) < .1)).sum() * G * G; print(f"{n}: {m:.1f} m2 to walk on"); bad += [] if m > .3 else [("cannot reach", n)]
    for k, a, b in F:
        q = P[(abs(P[:, 1] - (3 if a[1] > 2.9 else 0)) < .1)]; dist = np.hypot(np.maximum(np.maximum(a[0] - q[:, 0], q[:, 0] - b[0]), 0), np.maximum(np.maximum(a[2] - q[:, 2], q[:, 2] - b[2]), 0)).min()
        if dist > .6 and k not in ("plant",): bad.append(("cannot reach", k, np.round((a + b) / 2, 1).tolist(), round(float(dist), 2)))
    for e in re.findall(r'riggerNode="(\w+)"', text):
        o_ = np.array([float(v) for v in (ids[e].getAttribute("translation") or "0 0 0").split()]); a, b = SH[e][0].min(0) + o_, SH[e][0].max(0) + o_
        if not ((P[:, 0] > a[0]) & (P[:, 0] < b[0]) & (P[:, 1] + .5 > a[1]) & (P[:, 1] + .5 < b[1]) & (P[:, 2] > a[2]) & (P[:, 2] < b[2])).any(): bad.append(("cannot reach", e))
    # ---------- faces of two materials in the same place would flicker ----------
    Q = []
    for n, (V, T, _) in SH.items():
        if n in ("collision", "pickCollision", "tipCollision") or n.endswith(("Collision", "Trigger", "Lights")) or n.startswith("glow") or n + "Collision" in SH or "Door_" in n: continue
        for t in range(0, len(T) - 1, 2):
            q = V[sorted(set(T[t]) | set(T[t + 1]))]; s = np.ptp(q, 0); ax = [a for a in range(3) if s[a] < 1e-6]
            if len(q) == 4 and len(ax) == 1: a = ax[0]; N = np.cross(V[T[t][1]] - V[T[t][0]], V[T[t][2]] - V[T[t][0]]); Q.append((a, np.sign(N[a]), q[0][a], *np.delete(q.min(0), a), *np.delete(q.max(0), a), n))
    Q.sort(key=lambda q: q[:3]); fl = {}; inside = lambda p: ((lo + .003 < p) & (p < hi - .003)).all(1).any()
    for i, p in enumerate(Q):
        for q in Q[i + 1:]:
            if q[:2] != p[:2] or q[2] - p[2] > .0005: break
            u, v = min(p[5], q[5]) - max(p[3], q[3]), min(p[6], q[6]) - max(p[4], q[4])
            if u > .01 and v > .01 and p[7] != q[7]:
                w = np.insert(np.array([max(p[3], q[3]) + u / 2, max(p[4], q[4]) + v / 2]), p[0], p[2] + p[1] * .006)
                if w[1] > .004 and not inside(w): fl.setdefault((p[7], q[7], "xyz"[p[0]], int(p[1])), []).append((np.round(w, 3).tolist(), round(float(u), 3), round(float(v), 3)))
    for k, v in fl.items(): print("same place:", k, len(v), v[:2])
    print(len(F), "pieces,", seats, "seats,", len(turn), "doors,", len(bad), "problems"); [print("  ", b) for b in bad[:40]]
