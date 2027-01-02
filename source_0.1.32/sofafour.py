"""The four-seat Chesterfield: the three-seater cut at its two cushion seams, with the middle cushion twice. Arguments: furn.pkl, Furniture folder (changed in place)."""
import pickle, sys, re, numpy as np
P, F = sys.argv[1:3]; S = pickle.load(open(P, "rb")); C = .31
def clip(T, c, side):
    "Triangles (n,3,8) on one side of the plane x = c, cut exactly."
    d = (T[:, :, 0] - c) * side; keep = T[(d >= 0).all(1)]; out = [keep]; new = []
    for t, e in zip(T[(d > 0).any(1) & (d < 0).any(1)], d[(d > 0).any(1) & (d < 0).any(1)]):
        q = []
        for i in range(3):
            j = (i + 1) % 3
            if e[i] >= 0: q.append(t[i])
            if e[i] * e[j] < 0: w = e[i] / (e[i] - e[j]); v = t[i] + w * (t[j] - t[i]); v[0] = c; q.append(v)
        new += [[q[0], q[k], q[k + 1]] for k in range(1, len(q) - 1)]
    return np.concatenate(out + ([np.array(new)] if new else []))
four = []
for o in S["sofaThree"]:
    V = np.concatenate([np.array(o["p"], float).reshape(-1, 3), np.array(o["n"], float).reshape(-1, 3), np.array(o["u"], float).reshape(-1, 2)], 1); T = V[np.array(o["i"]).reshape(-1, 3)]
    a, b = clip(T, C, -1), clip(T, -C, 1); a[:, :, 0] -= C; b[:, :, 0] += C; T = np.concatenate([a, b]); flat = T.reshape(-1, 8).round(6)
    ar = np.linalg.norm(np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]), axis=1) > 1e-10; flat = T[ar].reshape(-1, 8).round(6)
    U, I = np.unique(flat, axis=0, return_inverse=True); I = I.reshape(-1); U[:, 3:6] /= np.linalg.norm(U[:, 3:6], axis=1)[:, None]
    n = dict(o); n.update(p=U[:, :3].ravel().tolist(), n=U[:, 3:6].ravel().tolist(), u=U[:, 6:].ravel().tolist(), i=I.tolist()); four.append(n); print(len(U), len(I) // 3, U[:, 0].min(), U[:, 0].max())
S["sofaFour"] = four; pickle.dump(S, open(P, "wb"))
J = lambda v: " ".join(f"{x:.5f}" for x in v); shp = ""
def shape(name, sid, V, N, U, I):
    global shp
    shp += f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="1.8"><Vertices count="{len(V)}" normal="true" uv0="true">' + "".join(f'<v p="{J(p)}" n="{J(n)}" t0="{J(u)}"/>' for p, n, u in zip(V, N, U)) + f'</Vertices><Triangles count="{len(I)}">' + "".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in I) + f'</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{3 * len(I)}"/></Subsets></IndexedTriangleSet>\n'
for i, (n, o) in enumerate(zip(("leather", "brass", "wood"), four), 1): shape(n, i, *(np.array(o[k]).reshape(-1, d) for k, d in (("p", 3), ("n", 3), ("u", 2), ("i", 3))))
V, N, I = [], [], []
def cub(lo, hi):
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for s in (0, 1):
            k = len(V)
            for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = (lo, hi)[s][ax]; c[u] = (lo, hi)[p][u]; c[v] = (lo, hi)[q][v]; V.append(c); n = [0, 0, 0]; n[ax] = 2 * s - 1; N.append(n)
            I.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if s else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
w = max(four[0]["p"][0::3]); cub((-w, 0, -.44), (w, .45, .49)); cub((-w, .45, -.44), (w, .78, -.16)); cub((-w, .45, -.16), (-w + .2, .72, .45)); cub((w - .2, .45, -.16), (w, .72, .45))
shape("collision", 4, V, N, [(0, 0)] * len(V), I)
t = open(F + "/i3d/sofaThree.i3d").read().replace("sofaThree", "sofaFour"); t = re.sub(r'<Shapes externalShapesFile[^>]*>\s*', lambda _: "<Shapes>\n" + shp, t); open(F + "/i3d/sofaFour.i3d", "w").write(t)
x = open(F + "/xml/sofaThree.xml", encoding="utf-8").read().replace("sofaThree", "sofaFour").replace("3 seat<", "4 seat<").replace("<price>950<", "<price>1200<")
x = re.sub(r'(        <seat [^\n]*\n)+', "".join(f'        <seat translation="{q} 0.11" turn="0"/>\n' for q in (.31, -.31, .93, -.93)), x); open(F + "/xml/sofaFour.xml", "w", encoding="utf-8", newline="\n").write(x)
m = open(F + "/modDesc.xml", encoding="utf-8", newline="").read(); l = '        <storeItem xmlFilename="xml/sofaThree.xml"/>'
if "sofaFour" not in m: assert m.count(l) == 1; m = m.replace(l, l + "\n" + l.replace("Three", "Four")); m = m.replace("<version>0.1.31.0<", "<version>0.1.32.0<"); open(F + "/modDesc.xml", "w", encoding="utf-8", newline="").write(m)
