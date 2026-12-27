"""Letter shapes as flat meshes, so any company name can be written on a plaque."""
import mapbox_earcut as earcut, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
CHARS = "".join(map(chr, [*range(33, 127), *range(0xA1, 0xAD), *range(0xAE, 0x180), *range(0x386, 0x3CF), *range(0x401, 0x460), 0x490, 0x491, 0x218, 0x219, 0x21A, 0x21B, 0x1E9E, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x201E, 0x2022, 0x2026, 0x20AC, 0x2122]))
class Font:
    def __init__(s, path):
        s.f = TTFont(path); s.cmap = s.f.getBestCmap(); s.set = s.f.getGlyphSet(); s.cap = s.f["glyf"]["H"].yMax; s.chars = [c for c in CHARS if ord(c) in s.cmap]
    def width(s, c): return s.set[s.cmap[ord(c)]].width / s.cap
    def mesh(s, c, steps=4):
        """Triangles for one letter: points in units of the capital height, from its left edge on the baseline."""
        pen = DecomposingRecordingPen(s.set); s.set[s.cmap[ord(c)]].draw(pen); loops = []; cur = []
        for op, a in pen.value:
            if op == "moveTo": cur = [a[0]]
            elif op == "lineTo": cur.append(a[0])
            elif op == "qCurveTo":
                a = list(a)
                if a[-1] is None: a = a[:-1]; cur = [tuple((np.array(a[-1]) + a[0]) / 2)]; a = a + [cur[0]]
                for i in range(len(a) - 1):
                    p0, p1 = np.array(cur[-1], float), np.array(a[i], float); p2 = np.array(a[-1], float) if i == len(a) - 2 else (p1 + a[i + 1]) / 2
                    cur += [tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2) for t in np.linspace(0, 1, steps + 1)[1:]]
            elif op in ("closePath", "endPath") and len(cur) > 2:
                if np.hypot(*(np.array(cur[0]) - cur[-1])) < 1e-6: cur.pop()
                if len(cur) > 2: loops.append(np.array(cur, float))
        area = lambda q: .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1))
        def inside(p, q):
            x, y = p; a, b = q, np.roll(q, -1, 0); k = (a[:, 1] > y) != (b[:, 1] > y); return np.sum(x < (b[k, 0] - a[k, 0]) * (y - a[k, 1]) / (b[k, 1] - a[k, 1]) + a[k, 0]) % 2 == 1
        outer = [q for q in loops if area(q) < 0]; holes = [q for q in loops if area(q) > 0]; V = []; T = []
        for o in outer:
            mine = [h for h in holes if inside(h[0], o) and o is min((q for q in outer if inside(h[0], q)), key=lambda q: abs(area(q)))]
            pts = np.vstack([o] + mine); t = earcut.triangulate_float64(pts, np.cumsum([len(q) for q in [o] + mine]).astype(np.uint32)).reshape(-1, 3); k = len(V); V += [tuple(p / s.cap) for p in pts]
            for a, b, c_ in t:
                u, v = pts[b] - pts[a], pts[c_] - pts[a]; T.append((k + a, k + b, k + c_) if u[0] * v[1] - u[1] * v[0] > 0 else (k + a, k + c_, k + b))
        return V, [tuple(map(int, t)) for t in T]
    def text(s, m, string, x, y, z, size, centre=True):
        W = sum(s.width(c) if c != " " else .38 for c in string) * size
        if centre: x -= W / 2
        for c in string:
            if c != " ":
                V, T = s.mesh(c); k = len(m.V); m.V += [((x + p[0] * size, y + p[1] * size, z), (0, 0, 1), (0, 0)) for p in V]; m.T += [tuple(k + i for i in t) for t in T]
            x += (s.width(c) if c != " " else .38) * size
        return W
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
