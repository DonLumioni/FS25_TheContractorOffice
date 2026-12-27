"""Smallest gap between each printed page and the surfaces facing up near it (under 1 cm), in mm. Under about 1 mm flickers in the game."""
import sys, re, numpy as np, xml.dom.minidom as m
PR = "newspaper magHarvest magTractor magOpen todo report map".split()
for f in sys.argv[1:]:
    d = m.parse(f); S = {}
    for s in d.getElementsByTagName("IndexedTriangleSet"):
        V = np.array([[float(q) for q in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]); T = np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]); S[s.getAttribute("name")] = V[T]
    U = []
    for n, t in S.items():
        if n in ("collision",): continue
        c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = c[:, 1] > .3 * np.linalg.norm(c, axis=1); U += [(n, q) for q in t[k]]
    N = np.array([n for n, _ in U]); Q = np.array([q for _, q in U])
    for p in PR:
        t = S[p]; w = np.random.default_rng(1).dirichlet((1, 1, 1), (len(t), max(1, 3000 // len(t)))); P = np.einsum("tkc,tcx->tkx", w, t).reshape(-1, 3); best = {}
        A, B, C = Q[:, 0], Q[:, 1], Q[:, 2]; den = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); den[abs(den) < 1e-14] = np.inf
        for x, y, z in P:
            a = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / den; b = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / den
            k = np.isfinite(den) & (a >= 0) & (b >= 0) & (a + b <= 1) & (N != p); g = (y - (a * A[:, 1] + b * B[:, 1] + (1 - a - b) * C[:, 1])[k]) * 1000
            for n, v in zip(N[k], g):
                if abs(v) < abs(best.get(n, 99)): best[n] = v
        print(p, {str(n): round(float(v), 1) for n, v in best.items() if abs(v) < 10})
