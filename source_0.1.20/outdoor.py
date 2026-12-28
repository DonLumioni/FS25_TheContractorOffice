"""Shapes and pictures of the staff planner, clocking-in machine, boot room and outside area. batch16.py turns them into items of the mod; fitlib shows them in pictures.
ITEMS: name -> function giving (parts in order, films {name: [parts]}). LOOKS: part -> colour, metal, roughness or a dict with a picture."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import decor as dc, pieces, garments
sin, cos, pi = math.sin, math.cos, math.pi; O3 = (0, 0, 1); FD = pieces.FD; new, cb, tube, dome, pic = dc.new, dc.cbox, dc.tube, dc.dome, pieces.pic
GREEN, GOLD, CREAM, INK = (24, 62, 42), (222, 176, 84), (240, 222, 158), (44, 42, 38)
f = lambda s, b=True, serif=False: ImageFont.truetype(FD + ("DejaVuSerif" if serif else "DejaVuSans") + ("-Bold" if b else "") + ".ttf", s)
art = lambda n, **k: dict(tex=f"../images/art/{n}.dds", **k)
LOOKS = {"walnut": dict(tex="../images/colour/officeTimber_2.dds", wood=True, shine=.35), "larch": dict(tex="../images/colour/officeWalls_3.dds", shine=.12), "steel": ((190, 193, 196), 1, .3), "dsteel": ((96, 100, 104), .9, .4), "black": ((28, 29, 31), 0, .5), "iron": ((40, 42, 44), .5, .5), "white": ((238, 236, 230), 0, .5), "cream": ((232, 224, 204), 0, .6), "green": ((24, 72, 46), 0, .45), "signGreen": (GREEN, 0, .5), "gilt": (GOLD, 1, .25),
         "rubber": ((22, 22, 23), 0, .85), "olive": ((74, 84, 52), 0, .85), "navy": ((30, 40, 66), 0, .85), "orange": ((222, 104, 24), 0, .5), "tan": ((168, 116, 62), 0, .8), "sole": ((58, 44, 34), 0, .9), "bark": ((84, 60, 42), 0, .95), "char": ((30, 26, 24), 0, 1), "ash": ((66, 62, 58), 0, 1), "twine": ((40, 92, 150), 0, .7), "meat": ((112, 58, 36), 0, .7), "mug": ((238, 236, 230), 0, .4),
         "coats": art("coats", nm="coatsNormal", shine=.12), "boots": art("boots", nm="bootsNormal", shine=.22), "lining": ((26, 27, 30), 0, .9), "cord": ((92, 66, 42), 0, .95), "zip": ((168, 160, 140), 1, .35), "lace": ((150, 116, 70), 0, .9), "stitch": ((196, 160, 100), 0, .9), "tread": ((26, 25, 24), 0, .85), "strap": ((22, 40, 28), 0, .6), "brass": ((190, 150, 78), 1, .32),
         "straw": art("straw", shine=.05), "fleece": art("fleece", shine=.05), "stone": art("fieldStone", shine=.08), "embers": art("embers", glow=True, shine=.02), "logEnd": art("logEnd"), "planner": art("staffPlanner", shine=.4), "labels": art("clockLabels", shine=.4), "campFire": art("campFire", glow=True, alpha=True, shine=.02), "smoke": art("campSmoke", alpha=True, shine=.02)}
def cyl(m, x, y0, y1, z, r, k=28): pieces.pipe(m, x, z, y0, y1, r, k)
def ball(m, c, r): dome(m, c, (0, 1, 0), r, r, n=6, k=14); dome(m, c, (0, -1, 0), r, r, n=6, k=14)
def frame(M, mat, x, y, w, h, t=.05, z=.015, d=.04):
    for cx, cy, sx, sy in ((x, y + h / 2 + t / 2, w + 2 * t, t), (x, y - h / 2 - t / 2, w + 2 * t, t), (x - w / 2 - t / 2, y, t, h), (x + w / 2 + t / 2, y, t, h)): cb(M[mat], (cx, cy, z), (sx, sy, d), .008)
def grid(m, P, U, inward=False):
    """A smooth surface through rows of points; the triangles follow the normals."""
    P = np.asarray(P, float); dv, du = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(dv, du) * (-1 if inward else 1); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; b = len(m.V); R, K = P.shape[:2]; m.V += [(tuple(map(float, p)), tuple(map(float, q)), tuple(map(float, u))) for p, q, u in zip(P.reshape(-1, 3), n.reshape(-1, 3), np.asarray(U, float).reshape(-1, 2))]
    for i in range(R - 1):
        for j in range(K - 1):
            a, e, g, h = b + i * K + j, b + i * K + j + 1, b + (i + 1) * K + j + 1, b + (i + 1) * K + j
            for t in ((a, e, g), (a, g, h)):
                p0, p1, p2 = (np.array(m.V[q][0]) for q in t); c = np.cross(p1 - p0, p2 - p0)
                if np.linalg.norm(c) > 1e-10: m.T.append(t if c @ np.array(m.V[t[0]][1]) + c @ np.array(m.V[t[1]][1]) + c @ np.array(m.V[t[2]][1]) > 0 else (t[0], t[2], t[1]))
def out(M, **films): return [(n, m) for n, m in M.items() if m.T], films
# ---------- staff planner ----------
PW, PH, PY = 1.90, 1.108, 1.65; PLAN = dict(days=14, rows=10, left=-.570, column=.1064, top=.355, row=.078)   # as in board_staff.lua
def planner():
    M = new(); frame(M, "walnut", 0, PY, PW, PH); cb(M["white"], (0, PY, .003), (PW, PH, .012), .002); pic(M["planner"], 0, PY, PW, PH, .0108); return out(M)
def planner_art():
    W, H = 4096, 2388; k = W / PW; im = Image.new("RGB", (W, H), (250, 248, 242)); d = ImageDraw.Draw(im); X = lambda x: (x + PW / 2) * k; Y = lambda y: (PH / 2 - y) * k; p = PLAN; x1 = p["left"] + p["days"] * p["column"]; y1 = p["top"] - p["rows"] * p["row"]
    d.rectangle((0, 0, W, Y(.433)), fill=GREEN); d.text((X(-.925), Y(.493)), "STAFF PLANNER", font=f(142, serif=True), fill=CREAM, anchor="lm"); d.rectangle((X(p["left"]), Y(.425), X(p["left"] + p["column"]), Y(y1)), fill=(255, 240, 196))
    for r in range(0, p["rows"], 2): d.rectangle((X(-.94), Y(p["top"] - r * p["row"]), X(p["left"]), Y(p["top"] - (r + 1) * p["row"])), fill=(242, 239, 230)); d.rectangle((X(p["left"] + p["column"]), Y(p["top"] - r * p["row"]), X(x1), Y(p["top"] - (r + 1) * p["row"])), fill=(242, 239, 230))
    for r in range(p["rows"] + 1): d.line((X(-.94), Y(p["top"] - r * p["row"]), X(x1), Y(p["top"] - r * p["row"])), fill=(196, 190, 174), width=5)
    for c in range(p["days"] + 1): d.line((X(p["left"] + c * p["column"]), Y(.425), X(p["left"] + c * p["column"]), Y(y1)), fill=(196, 190, 174), width=5)
    return im.resize((2048, 2048), Image.LANCZOS)
# ---------- clocking-in machine ----------
CY, SCREEN = 1.52, (0, 1.60, .35, .288, .1512); RACK = dict(x=.44, step=.14, top=.252, down=.165, z=.056)
def clocking():
    M = new(); cb(M["dsteel"], (0, CY, .07), (.44, .58, .14), .03); cb(M["black"], (0, 1.60, .143), (.37, .31, .012), .004); cb(M["black"], (0, 1.325, .146), (.24, .018, .012), .003); cb(M["cream"], (.02, 1.36, .152), (.10, .085, .002), .0005); pic(M["labels"], 0, 1.272, .30, .054, .1412, (0, .5, 1, .68)); cb(M["steel"], (0, 1.272, .139), (.312, .066, .004), .001)
    for s in (-1, 1):
        x = s * RACK["x"]; cb(M["walnut"], (x, CY, .02), (.32, .78, .04), .006); pic(M["labels"], x, 1.872, .24, .050, .0418, (0, .84, 1, 1) if s < 0 else (0, .68, 1, .84))
        for r in range(4):
            for c in (-.5, .5): cx, cy = x + c * RACK["step"], CY + RACK["top"] - r * RACK["down"]; cb(M["dsteel"], (cx, cy - .040, .068), (.126, .050, .004), .001); [cb(M["dsteel"], (cx + q * .061, cy - .040, .054), (.004, .050, .028), .001) for q in (-1, 1)]; cb(M["dsteel"], (cx, cy - .0665, .054), (.126, .003, .030), .001)
    return out(M)
def label_art():
    n = 1024; im = Image.new("RGB", (n, n), GREEN); d = ImageDraw.Draw(im)
    for t, a, b, s in (("IN", 1, .84, 130), ("OUT", .84, .68, 130), ("CLOCK IN HERE", .68, .5, 104)): y0, y1 = (1 - a) * n, (1 - b) * n; d.rectangle((10, y0 + 8, n - 10, y1 - 8), outline=GOLD, width=6); d.text((n / 2, (y0 + y1) / 2), t, font=f(s, serif=True), fill=CREAM, anchor="mm")
    return im
# ---------- boot room ----------
def pegs():
    M = new(); W = 2.5; w = M["walnut"]
    for y in (1.92, 1.80): cb(w, (0, y, .02), (W, .09, .03), .006)
    for i, (k, s) in enumerate((("olive", 1.0), ("orange", 2.3), ("navy", 3.9), ("yellow", 5.2))):
        x = -.93 + i * .62; cb(M["brass"], (x, 1.86, .037), (.030, .085, .006), .002); tube(M["brass"], [(x, 1.835, .038), (x, 1.828, .062), (x, 1.845, .082), (x, 1.870, .086)], .0052, k=10); dome(M["brass"], (x, 1.870, .086), (0, 1, 0), .009, .009, n=5, k=14); tube(M["brass"], [(x, 1.885, .038), (x, 1.905, .075), (x, 1.935, .100)], .0052, k=10); dome(M["brass"], (x, 1.935, .100), (0, .8, .6), .010, .009, n=5, k=14)
        garments.coat(M, x, 1.838, .012, k, s)
    cb(w, (0, .475, .22), (W, .045, .42), .01); [cb(M["iron"], (x, .2275, z), (.045, .455, .045), .004) for x in (-1.20, 0, 1.20) for z in (.05, .38)]
    for z in (.08, .15, .22, .29, .36): cb(w, (0, .062, z), (W - .06, .018, .045), .004)
    for i, k in enumerate(("tan", "rubber", "green", "brown", "tan", "green")): r = random.Random(i + 4); x = -.99 + i * .396; [garments.boot(M, x + s * (.062 if k != "green" else .070), .071, .195 + r.uniform(-.015, .02), k, s * .05 + r.uniform(-.07, .07)) for s in (-1, 1)]
    return out(M)
def drier():
    """Boots upside down on heated tubes, the top of each boot towards the panel."""
    M = new(); cb(M["cream"], (0, 1.95, .10), (.66, .24, .20), .02); [cb(M["black"], (0, 1.90 + i * .03, .202), (.52, .010, .006), .001) for i in range(4)]; cb(M["dsteel"], (0, .97, .015), (.66, 1.72, .03), .005); dome(M["zip"], (.27, 1.99, .200), O3, .014, .008, n=5, k=16)
    for r, kind in enumerate(("green", "rubber", "tan")):
        t = math.radians(42); d, toe = np.array((0, -cos(t), -sin(t))), np.array((0, -sin(t), cos(t))); up_ = -d; top = .34 if kind == "green" else .225; root = np.array((0, (.42, .86, 1.24)[r], .030))
        for s in (-1, 1): q = s * .155; e = root + (q, 0, 0) + up_ * (.27 if kind == 'green' else .17); tube(M["steel"], [tuple(root + (q, 0, 0)), tuple(root + (q, 0, 0) + up_ * .10), tuple(e)], .016, k=14); sole = root + (q, 0, 0) + up_ * (top + .055) + toe * .050; R = np.stack([np.cross(d, toe), d, toe], 1); garments.boot(M, *sole, kind, R=R.tolist()); dome(M["dsteel"], tuple(root + (q, 0, 0)), O3, .032, .012, n=5, k=18)
    cb(M["dsteel"], (0, .115, .22), (.66, .03, .40), .006); [cb(M["black"], (-.24 + i * .08, .132, .22), (.03, .006, .34), .001) for i in range(7)]; [cb(M["dsteel"], (x, .05, z), (.03, .10, .03), .002) for x in (-.30, .30) for z in (.05, .39)]; return out(M)
# ---------- outside ----------
def bale():
    M = new(); L, H, D = 1.05, .40, .50; cb(M["straw"], (0, H / 2, 0), (L, H, D), .045, uvs=1.0); r = random.Random(3)
    for x in (-.40, .40): tube(M["twine"], [(x, .012, D / 2 + .003), (x, H - .02, D / 2 + .003), (x, H + .004, D / 2 - .03), (x, H + .004, -D / 2 + .03), (x, H - .02, -D / 2 - .003), (x, .012, -D / 2 - .003)], .005, k=8)
    for _ in range(90): s = r.choice((-1, 1)); x, y = r.uniform(-.48, .48), r.uniform(.05, H - .05); a = r.uniform(0, 6.3); tube(M["straw"], [(x, y, s * D / 2), (x + .05 * cos(a), y + .04 * sin(a), s * (D / 2 + r.uniform(.01, .04)))], .0018, k=4)
    n = 40; q = np.random.default_rng(1); soft = lambda k: np.asarray(Image.fromarray((q.random((k, k)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255 - .5; n1, n2 = soft(22), soft(9); rows, uv = [], []; e = D / 2 - .03      # the sheepskin: over the top, then down the front
    for i in range(n):
        v = i / (n - 1); row = []; w = .34 * (.80 + .20 * cos((v - .5) * 2 * pi + pi) + .10 * cos(v * 4 * pi)) * min(1, sin(pi * min(max(v, .02), .98)) * 3.2) ** .5
        for j in range(n):
            u = j / (n - 1) * 2 - 1; edge = max(0, 1 - max(abs(u), abs(2 * v - 1)) ** 6); th = .004 + (.030 + .034 * n1[i, j] + .02 * n2[i, j]) * edge ** .5; x = u * w * (1 + .05 * n2[i, j]); s = -.23 + v * .74
            if s < e: p = (x, H + th, s)
            elif s < e + .05: a = (s - e) / .05 * pi / 2; p = (x, H - .03 + (.03 + th) * cos(a), e + (.03 + th) * sin(a))
            else: p = (x, H - .03 - (s - e - .05), D / 2 + th)
            row.append(p)
        rows.append(row); uv.append([((j / (n - 1)) * .5, v * .6) for j in range(n)])
    grid(M["fleece"], rows, uv); return out(M)
def tyre(big):
    """A tractor tyre on its side; a round top of boards sits in the upper hole."""
    M = new(); R, ri, W = (.80, .44, .50) if big else (.62, .33, .40); m = M["rubber"]; y0 = W / 2 + .012; prof = [(ri, -.36), (ri + .02, -.47), (ri + .10, -.50), (R - .16, -.50), (R - .07, -.46), (R - .03, -.36), (R - .02, 0), (R - .03, .36), (R - .07, .46), (R - .16, .50), (ri + .10, .50), (ri + .02, .47), (ri, .36), (ri + .05, .2), (ri + .05, -.2), (ri, -.36)]; a = np.linspace(0, 2 * pi, 65)
    P = [[(r * cos(q), y0 + h * W, r * sin(q)) for q in a] for r, h in prof]; grid(m, P, np.zeros((len(prof), 65, 2))); k = 22; mid = (R + ri) / 2
    if sum((np.hypot(v[0][0], v[0][2]) - mid) * (v[1][0] * v[0][0] + v[1][2] * v[0][2]) for v in m.V) < 0: m.V = [(p, tuple(-c for c in n_), u) for p, n_, u in m.V]; m.T = [(x, z, y) for x, y, z in m.T]
    for i in range(k):                           # the lugs, in two rows that slant towards the middle
        for s in (-1, 1):
            q0 = 2 * pi * (i + (.5 if s > 0 else 0)) / k; Q = [(q0 + t * .23, s * (.04 + .44 * (1 - t)) * W) for t in np.linspace(0, 1, 5)]; pt = lambda r, q, h: (r * cos(q), y0 + h, r * sin(q)); ri_, ro = R - .045, R + .025
            def face(p, inside): n_ = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); n_ = n_ / np.linalg.norm(n_); c = np.mean(p, 0) - inside; flip = n_ @ c < 0; dc.quad(m, p[::-1] if flip else p, [(0, 0)] * 4, tuple(-n_ if flip else n_))
            for (qa, ha), (qb, hb) in zip(Q, Q[1:]):
                w, v = .045, .034; c = np.mean([pt(R - .01, qa, ha), pt(R - .01, qb, hb)], 0)
                face([pt(ro, qa - v, ha), pt(ro, qa + v, ha), pt(ro, qb + v, hb), pt(ro, qb - v, hb)], c); face([pt(ri_, qa - w, ha), pt(ro, qa - v, ha), pt(ro, qb - v, hb), pt(ri_, qb - w, hb)], c); face([pt(ri_, qa + w, ha), pt(ro, qa + v, ha), pt(ro, qb + v, hb), pt(ri_, qb + w, hb)], c)
            for (q, h), (q2, h2) in ((Q[0], Q[1]), (Q[-1], Q[-2])): face([pt(ri_, q - .045, h), pt(ri_, q + .045, h), pt(ro, q + .034, h), pt(ro, q - .034, h)], np.array(pt(R, q2, h2)))
    for r in (ri + .13, ri + .22): tube(m, [(r * cos(q), y0 + W / 2 + .001, r * sin(q)) for q in a], .008, k=6)
    t = M["larch"]; rt = ri + .025; n = 7; w = 2 * rt / n; yt = y0 + W / 2 + .010; low = yt - .05
    for i in range(n):                           # boards, cut round
        xa, xb = -rt + i * w + .003, -rt + (i + 1) * w - .003; xs = np.linspace(xa, xb, 5); top = [(x, max(math.sqrt(max(rt * rt - x * x, 0)), .004)) for x in xs]
        for (x1, z1), (x2, z2) in zip(top, top[1:]):
            dc.quad(t, [(x1, yt, z1), (x2, yt, z2), (x2, yt, -z2), (x1, yt, -z1)], [(z1, x1), (z2, x2), (-z2, x2), (-z1, x1)], (0, 1, 0))
            for s in (-1, 1): n_ = np.array((s * (z1 - z2), 0, s * (x2 - x1))) if False else np.array(((x1 + x2) / 2, 0, s * (z1 + z2) / 2)); n_ = n_ / np.linalg.norm(n_); q = [(x1, low, s * z1), (x2, low, s * z2), (x2, yt, s * z2), (x1, yt, s * z1)]; dc.quad(t, q if s > 0 else q[::-1], [(x1, 0), (x2, 0), (x2, .05), (x1, .05)][::1 if s > 0 else -1], tuple(n_))
        for x, z, s in ((xa, top[0][1], -1), (xb, top[-1][1], 1)): q = [(x, low, z), (x, low, -z), (x, yt, -z), (x, yt, z)]; dc.quad(t, q if s > 0 else q[::-1], [(z, 0), (-z, 0), (-z, .05), (z, .05)][::1 if s > 0 else -1], (s, 0, 0))
    a2 = np.linspace(0, 2 * pi, 49); m = M["black"]; b = len(m.V); m.V += [((0, low - .004, 0), (0, 1, 0), (0, 0))] + [((ri * .99 * cos(q), low - .004, ri * .99 * sin(q)), (0, 1, 0), (0, 0)) for q in a2]; m.T += [(b, b + 2 + i, b + 1 + i) for i in range(48)]
    for x, z, c in ((.12, .10, "green"), (-.16, -.06, "mug"), (-.02, .20, "mug")): dc.lathe(M[c], (x, yt, z), [(0, .002), (.036, 0), (.040, .01), (.041, .095), (.037, .095), (.036, .085), (0, .084)], 24); tube(M[c], [(x + .038, yt + .075, z), (x + .066, yt + .068, z), (x + .066, yt + .032, z), (x + .038, yt + .022, z)], .006, k=8)
    return out(M)
def film(name, w, h, y, z=0):
    """Sixteen pictures that take turns, as wide as w, from y upwards."""
    res = []
    for i in range(16): m = new()["f"]; c, r = i % 4, i // 4; e = .003; pic(m, 0, y + h / 2, w, h, z, ((c + e) / 4, 1 - (r + 1 - e) / 4, (c + 1 - e) / 4, 1 - (r + e) / 4)); res.append((f"{name}{i + 1}", m, name))
    return res
def firepit():
    M = new(); r = random.Random(8); R = .62
    for ring in range(2):
        for i in range(13):
            q = 2 * pi * (i + ring * .5) / 13 + r.uniform(-.03, .03); m = new()["s"]; low = .10 if ring == 0 else 0; cb(m, (0, -low / 2, 0), (.285 + r.uniform(-.03, .02), .17 + low, .23 + r.uniform(-.03, .03)), .045, uvs=1.5); c, s = cos(q), sin(q); g = lambda p: (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c); b = len(M["stone"].V); M["stone"].V += [((g(p)[0] + R * s, p[1] + .085 + ring * .172, g(p)[2] + R * c), g(n), (u[0] + i * .37, u[1] + i * .21)) for p, n, u in m.V]; M["stone"].T += [(b + x, b + y, b + z) for x, y, z in m.T]
    pieces.pipe(M["ash"], 0, 0, .01, .16, .54, 32); m = M["embers"]; b = len(m.V); a = np.linspace(0, 2 * pi, 41); m.V += [((0, .185, 0), (0, 1, 0), (.5, .5))] + [((.44 * cos(q), .163, .44 * sin(q)), (0, 1, 0), (.5 + .48 * cos(q), .5 + .48 * sin(q))) for q in a]; m.T += [(b, b + 2 + i, b + 1 + i) for i in range(40)]
    for i in range(7): q = i * .9; tube(M["char"], [(.36 * cos(q), .19, .36 * sin(q)), (.05 * cos(q), .46 + r.uniform(-.03, .03), .05 * sin(q))], .042, k=12)
    return out(M, flames=film("campFire", 1.05, 1.20, .17), smoke=film("smoke", 1.0, 2.4, .60, -.02))
def barbecue():
    M = new(); b = M["black"]; a = np.linspace(pi, 2 * pi, 25)
    for r_, s in ((.30, 1), (.292, -1)): k = len(b.V); b.V += [((x, .92 + r_ * sin(q), r_ * cos(q)), (0, s * sin(q), s * cos(q)), (0, 0)) for x in (-.48, .48) for q in a]; b.T += [t if s > 0 else (t[0], t[2], t[1]) for i in range(24) for t in ((k + i, k + 26 + i, k + i + 1), (k + i, k + 25 + i, k + 26 + i))]
    for s in (-1, 1):                            # the ends
        k = len(b.V); b.V += [((s * .48, .92, 0), (s, 0, 0), (0, 0))] + [((s * .48, .92 + .30 * sin(q), .30 * cos(q)), (s, 0, 0), (0, 0)) for q in a]; k2 = len(b.V); b.V += [((s * .478, .92, 0), (-s, 0, 0), (0, 0))] + [((s * .478, .92 + .30 * sin(q), .30 * cos(q)), (-s, 0, 0), (0, 0)) for q in a]; b.T += [z for i in range(24) for z in (((k, k + 1 + i, k + 2 + i), (k2, k2 + 2 + i, k2 + 1 + i)) if s < 0 else ((k, k + 2 + i, k + 1 + i), (k2, k2 + 1 + i, k2 + 2 + i)))]
    [tube(M["iron"], [(s * .40, .75, q * .18), (s * .46, 0, q * .30)], .018, k=8) for s in (-1, 1) for q in (-1, 1)]; m = M["embers"]; dc.quad(m, [(-.475, .86, .28), (.475, .86, .28), (.475, .86, -.28), (-.475, .86, -.28)], [(0, .2), (1, .2), (1, .8), (0, .8)], (0, 1, 0))
    [tube(M["steel"], [(-.48, .935, q), (.48, .935, q)], .005, k=6) for q in np.linspace(-.27, .27, 14)]; [cyl(M["meat"], x, .942, .966, z, .055, 18) for x, z in ((-.28, -.10), (-.12, .08), (.02, -.12))]; [tube(M["tan"], [(.16 + i * .07, .957, -.09), (.17 + i * .07, .957, .09)], .016, k=10) for i in range(4)]; cb(M["larch"], (0, .90, .39), (.96, .03, .14), .005); [cb(M["iron"], (x, .895, .31), (.03, .02, .06), .002) for x in (-.40, .40)]
    return out(M, smoke=film("smoke", .8, 1.6, .90))
def bench():
    M = new(); t = M["larch"]
    for i in range(5): cb(t, (0, .74, (i - 2) * .145), (1.8, .035, .13), .006)
    for s in (-1, 1): [cb(t, (0, .44, s * (.62 + i * .135)), (1.8, .035, .12), .006) for i in range(2)]
    for x in (-.62, .62):
        cb(t, (x, .678, 0), (.05, .09, .70), .004); cb(t, (x, .378, 0), (.05, .09, 1.50), .004)
        for s in (-1, 1): tube(t, [(x + .05, .72, s * .22), (x + .05, -.05, s * .66)], .032, k=8)
    return out(M)
SIGN = dict(y=1.62, w=2.90, h=1.086, z=.0372)
def yardsign():
    M = new(); t = M["larch"]; [cb(t, (s * 1.55, .90, 0), (.16, 2.8, .16), .012) for s in (-1, 1)]; [cb(M["black"], (s * 1.55, 2.32, 0), (.20, .04, .20), .01) for s in (-1, 1)]; cb(M["signGreen"], (0, SIGN["y"], 0), (2.94, 1.12, .07), .010); g = M["gilt"]; w, h, e = 2.82, 1.0, .012
    for cx, cy, sx, sy in ((0, h / 2, w, e), (0, -h / 2, w, e), (-w / 2, 0, e, h - e), (w / 2, 0, e, h - e)): cb(g, (cx, SIGN["y"] + cy, .036), (sx, sy, .006), .001)
    return out(M)
ITEMS = {"staffPlanner": planner, "clockingIn": clocking, "coatPegs": pegs, "bootDrier": drier, "firePit": firepit, "barbecue": barbecue, "tyreTableLarge": lambda: tyre(True), "tyreTableSmall": lambda: tyre(False), "hayBaleSeat": bale, "picnicBench": bench, "yardSign": yardsign}
# ---------- pictures ----------
def soft(n, k, r, kx=None): return np.asarray(Image.fromarray((np.pad(r.random((k, kx or k)), 2, mode="wrap") * 255).astype("uint8")).resize((n, n), Image.BICUBIC, box=(2, 2, 2 + (kx or k), 2 + k)), float) / 255 - .5
def straw_art(n=2048):
    r = random.Random(2); im = Image.new("RGB", (n, n), (150, 116, 56)); d = ImageDraw.Draw(im); L_ = ((214, 178, 98), (196, 156, 78), (228, 198, 122), (172, 136, 66), (186, 160, 84))
    for i in range(16000):                       # a stalk that leaves on one side comes in on the other
        x, y, a, L = r.uniform(0, n), r.uniform(0, n), r.gauss(0, .38), r.uniform(80, 300); k = r.uniform(.62, 1.15); c = tuple(int(min(255, q * k)) for q in r.choice(L_)); w = r.choice((4, 5, 7)); x2, y2 = x + L * cos(a), y + L * sin(a)
        for ox in (0, -n) if x2 > n - 9 else (0,):
            for oy in (0, -n) if max(y, y2) > n - 9 else (0, n) if min(y, y2) < 9 else (0,): d.line((x + ox, y + oy, x2 + ox, y2 + oy), fill=c, width=w)
    return im
def fleece_art(n=2048): r = np.random.default_rng(4); a = sum(abs(soft(n, k, r)) * w for k, w in ((40, .5), (90, .8), (180, .7), (400, .4))); a = a / a.max(); return Image.fromarray((np.array((246, 238, 220)) * (.72 + .42 * (1 - a) ** 2)[:, :, None]).clip(0, 255).astype("uint8"))
def stone_art(n=2048): r = np.random.default_rng(6); a = 1 + soft(n, 380, r) * .30 + soft(n, 120, r) * .22 + soft(n, 14, r) * .4; c = np.array((150, 144, 134)) + soft(n, 7, r)[:, :, None] * np.array((34, 24, 8)); return Image.fromarray((c * a[:, :, None]).clip(0, 255).astype("uint8"))
def ember_art(n=1024): r = np.random.default_rng(7); c = np.clip(abs(soft(n, 16, r)) * 5, 0, 1); c = np.clip(1 - c, 0, 1) ** 1.5; q = np.clip(soft(n, 6, r) + .75, 0, 1); a = c * q; return Image.fromarray((np.dstack([40 + 215 * a, 22 + 105 * a ** 1.6, 18 + 24 * a ** 3])).clip(0, 255).astype("uint8"))
def rollers(W, r, spec):
    fields = [(soft(W, ky, r, kx), m, w) for kx, ky, m, w in spec]; return lambda t: sum(np.roll(q, -int(round(t * m * W)) % W, 0) * w for q, m, w in fields)          # m whole turns, so the last picture runs into the first
def fire_art(size=2048):
    W = size // 4; r = np.random.default_rng(5); y, x = np.mgrid[0:W, 0:W] / W; v = 1 - y; big = rollers(W, r, ((5, 4, 1, 1.1), (9, 6, 1, .6), (17, 11, 2, .4), (34, 20, 2, .2))); side = rollers(W, r, ((3, 3, 1, 1),)); tong = rollers(W, r, ((7, 2, 1, 1),)); o = Image.new("RGBA", (size, size))
    for i in range(16):
        t = i / 16; X = (x - .5 + side(t) * .30 * np.clip(v - .1, 0, 1)) / (.40 * (1 - .55 * v)); base = np.clip(1 - X ** 2, 0, 1) ** .6; h = v / (.86 * base + .02); q = np.clip((big(t) * 1.0 + 1.02 - h * .95 + tong(t) * .9 * np.clip(v * 2, 0, 1)) * 1.5, 0, 1.15) * np.clip(base * 3, 0, 1) * np.clip(v / .05, 0, 1) * np.clip((1 - v) / .10, 0, 1) * np.clip((.5 - abs(x - .5)) / .05, 0, 1)
        rgb = np.dstack([np.full((W, W), 255.), 58 + 165 * np.clip(q * 1.15 - .34, 0, 1), 8 + 130 * np.clip(q * 1.8 - 1.40, 0, 1)]); a = 235 * np.clip(q * 1.7 - .10, 0, 1); o.paste(Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype("uint8"), "RGBA"), (i % 4 * W, i // 4 * W))
    return o
def smoke_art(size=2048):
    W = size // 4; r = np.random.default_rng(9); y, x = np.mgrid[0:W, 0:W] / W; v = 1 - y; big = rollers(W, r, ((4, 4, 1, 1.0), (8, 8, 1, .7), (18, 16, 2, .3))); side = rollers(W, r, ((2, 3, 1, 1),)); o = Image.new("RGBA", (size, size))
    for i in range(16):
        t = i / 16; X = (x - .5 + side(t) * .34 * v) / (.07 + .30 * v); body = np.exp(-(X * 1.25) ** 2 * 1.6); a = body * np.clip(.55 + big(t) * 1.25, 0, 1) * np.clip(v / .30, 0, 1) ** 1.5 * np.clip((1 - v) / .55, 0, 1) * np.clip((.5 - abs(x - .5)) / .08, 0, 1); g = 214 + 26 * np.clip(big(t), -.5, .5)
        o.paste(Image.fromarray(np.dstack([g, g, g + 3, 120 * a]).clip(0, 255).astype("uint8"), "RGBA"), (i % 4 * W, i // 4 * W))
    return o
COATS, BOOTS_ = {}, {}
def clothes(which, i):
    c = COATS if which == "coats" else BOOTS_
    if not c: c[0], c[1] = garments.coat_art(BADGE) if which == "coats" else garments.boot_art()
    return c[i]
BADGE = None      # the round badge of the mod, set by batch16.py
ART = {"coats": lambda: clothes("coats", 0), "coatsNormal": lambda: clothes("coats", 1), "boots": lambda: clothes("boots", 0), "bootsNormal": lambda: clothes("boots", 1), "staffPlanner": planner_art, "clockLabels": label_art, "straw": straw_art, "fleece": fleece_art, "fieldStone": stone_art, "embers": ember_art}; ALPHA = {"campFire": fire_art, "campSmoke": smoke_art}
