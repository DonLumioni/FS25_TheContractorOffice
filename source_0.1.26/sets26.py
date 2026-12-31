"""Three worn sets for the yard: barriers, a box of lights, cones and signs. Arguments: the mod's folder (changed in place), the set.
Every surface gets its own place in one picture per set, painted from where it is: mud low down, rust on edges, streaks."""
import sys, os, re, math, io, struct, pickle, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.abspath(sys.argv[1]) + "/"; VERSION = "0.1.26.0"; ONLY = sys.argv[2:]
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
YELLOW, RED, WHITE, BLACK = (247, 190, 8), (190, 14, 18), (240, 240, 236), (14, 14, 14)

# ---------- pictures ----------
def dds(img, path, kind="DXT1"):
    img = img.convert("RGB" if kind == "DXT1" else "RGBA"); data = b""; n = 0; w, h = img.size
    while True:
        f = io.BytesIO(); img.resize((max(w >> n, 4), max(h >> n, 4)), Image.LANCZOS).save(f, "DDS", pixel_format=kind)
        head = f.getvalue()[:128] if n == 0 else head; body = f.getvalue()[128:]; data += body; n += 1
        if (w >> n) == 0 and (h >> n) == 0: break
    head = bytearray(head); head[8:12] = struct.pack("<I", struct.unpack("<I", head[8:12])[0] | 0x20000); head[28:32] = struct.pack("<I", n); head[108:112] = struct.pack("<I", 0x401008)
    open(path, "wb").write(bytes(head) + data)

def words(d, box, lines, fill):
    x0, y0, x1, y1 = box; s = 400
    while True:
        f = ImageFont.truetype(FONT, s); wide = max(d.textlength(l, font=f) for l in lines)
        if wide <= x1 - x0 and s * .73 * len(lines) + s * .27 * (len(lines) - 1) <= y1 - y0: break
        s -= 4
    step = s; top = (y0 + y1) / 2 - step * (len(lines) - 1) / 2
    for i, l in enumerate(lines): d.text(((x0 + x1) / 2, top + i * step), l, font=f, fill=fill, anchor="mm")

WORDS = [("Contractors at work", ["CONTRACTORS", "AT WORK"]), ("Heavy plant crossing", ["HEAVY PLANT", "CROSSING"]), ("Mud on road", ["MUD ON", "ROAD"]),
         ("Slow, vehicles turning", ["SLOW", "VEHICLES TURNING"]), ("Site traffic only", ["SITE TRAFFIC", "ONLY"]), ("Workshop open", ["WORKSHOP", "OPEN"])]
PICTURES = ["People at work", "Tractors turning", "Danger"]
CELL = (1024, 600); A1 = Image.new("RGB", (2048, 2048), YELLOW); d = ImageDraw.Draw(A1); UV = {}
def region(name, x, y, w, h): UV[name] = (x / 2048, 1 - (y + h) / 2048, (x + w) / 2048, 1 - y / 2048)     # u0 v0 u1 v1, v=0 at the bottom of the picture
for i, (n, l) in enumerate(WORDS):
    x, y = i % 2 * 1024, i // 2 * 600; words(d, (x + 50, y + 60, x + 974, y + 540), l, BLACK); region(f"words{i}", x + 4, y + 4, 1016, 592)
A2 = Image.new("RGB", (2048, 2048), WHITE); d = ImageDraw.Draw(A2)
TW, TH = 680, 589
for i in range(3):
    x, y = i * 682, 0; tri = lambda m: [(x + TW / 2, y + m * 2), (x + m * 1.732, y + TH - m), (x + TW - m * 1.732, y + TH - m)]
    d.rectangle((x, y, x + 681, y + 600), fill=RED); d.polygon(tri(52), fill=WHITE); c = x + TW / 2
    P = lambda *q: [(c + a, y + b) for a, b in q]
    if i == 0:      # someone with a shovel and a heap
        d.ellipse((c - 38, y + 205, c + 12, y + 255), fill=BLACK); d.line(P((-16, 272), (-62, 385)), fill=BLACK, width=52); d.line(P((-60, 380), (-28, 440), (-46, 505)), fill=BLACK, width=30, joint="curve"); d.line(P((-66, 385), (-104, 440), (-128, 505)), fill=BLACK, width=30, joint="curve")
        d.line(P((-10, 285), (28, 350), (62, 372)), fill=BLACK, width=22, joint="curve"); d.line(P((-24, 330), (110, 432)), fill=BLACK, width=12); d.polygon(P((96, 410), (142, 446), (124, 470), (84, 440)), fill=BLACK); d.pieslice((c + 70, y + 430, c + 216, y + 590), 180, 360, fill=BLACK)
    elif i == 1:    # a tractor from the side
        for r, ax, ay in ((78, -72, 430), (46, 104, 462)): d.ellipse((c + ax - r, y + ay - r, c + ax + r, y + ay + r), fill=BLACK); r = r * .42; d.ellipse((c + ax - r, y + ay - r, c + ax + r, y + ay + r), fill=WHITE)
        d.polygon(P((-10, 350), (128, 362), (134, 420), (10, 440), (-20, 400)), fill=BLACK); d.line(P((-98, 345), (-84, 248), (-4, 248), (12, 360)), fill=BLACK, width=16, joint="curve"); d.polygon(P((-108, 336), (14, 336), (14, 372), (-108, 372)), fill=BLACK); d.line(P((72, 360), (72, 292)), fill=BLACK, width=14)
    else:
        d.polygon(P((-34, 210), (34, 210), (20, 405), (-20, 405)), fill=BLACK); d.ellipse((c - 32, y + 432, c + 32, y + 496), fill=BLACK)
    region(f"tri{i}", x + 1, y + 1, 678, 587)
d.rectangle((0, 640, 2048, 1040), fill=YELLOW); words(d, (90, 690, 1958, 990), ["WIDE LOAD"], BLACK); d.rectangle((16, 656, 2031, 1023), outline=BLACK, width=14); region("wide", 2, 642, 2044, 396)
for i in range(-1, 10):     # red and white stripes at 45 degrees
    for s, x in ((1, 0), (-1, 700)):
        q = Image.new("L", (640, 640), 0); a = i * 256; ImageDraw.Draw(q).polygon([(a, 0), (a + 128, 0), (a + 128 - 640, 640), (a - 640, 640)] if s > 0 else [(a - 640, 0), (a - 512, 0), (a + 128, 640), (a, 640)], fill=255); A2.paste(RED, (x, 1100), q)
region("stripeA", 4, 1104, 632, 632); region("stripeB", 704, 1104, 632, 632)
A1.save("/tmp/sg/words.png"); A2.save("/tmp/sg/roads.png")
os.makedirs(MOD + "images/road", exist_ok=True)

# ---------- shapes ----------
RUSTY = {"steel": .56, "yellow": .36, "red": .30, "white": .30, "black": .34, "pic": .27}      # how much of it has rusted
MATS = {"yellow": (226, 168, 22), "white": (214, 212, 200), "red": (170, 26, 24), "black": (38, 38, 38), "orange": (214, 82, 28), "steel": (138, 138, 134), "rubber": (40, 39, 38), "amber": (206, 112, 20), "sack": (138, 122, 92), "wood": (126, 98, 66), "cable": (200, 92, 24), "sleeve": (206, 204, 194)}
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def R(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]; m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
class Bag:
    """Shapes by material, and the flat pieces ("charts") their picture is painted on: size in metres, and the corners of each part of it."""
    def __init__(s, charts=None): s.m = {}; s.t = np.eye(4); s.charts = [] if charts is None else charts
    def at(s, m): q = Bag(s.charts); q.m = s.m; q.t = s.t @ m; return q
    def out(s, p): return (s.t[:3, :3] @ np.array(p, float).T).T + s.t[:3, 3]
    def add(s, mat, w, n, uvs=None):
        v, f = s.m.setdefault(mat, ([], [])); k = len(v); v += [[*a, *b, *c] for a, b, c in zip(w, n, uvs or [(0, 0)] * len(w))]; f += [(k, k + i, k + i + 1) for i in range(1, len(w) - 1)]; return v, k
    def face(s, mat, pts, uvs=None):
        """A flat convex face, seen from the side its points run anticlockwise on."""
        w = s.out(pts); n = np.cross(w[1] - w[0], w[2] - w[0]); n /= np.linalg.norm(n); n = np.tile(n, (len(w), 1))
        if mat in ("ink", "grime", "hidden"): s.add(mat, w, n, uvs); return
        v, k = s.add("worn", w, n); e = w[1] - w[0]; e /= np.linalg.norm(e); q = np.cross(n[0], e); c = np.stack([(w - w[0]) @ e, (w - w[0]) @ q], 1); lo, hi = c.min(0), c.max(0); a, b = hi - lo; P = lambda x, y: w[0] + (lo[0] + x) * e + (lo[1] + y) * q
        pic = None
        if uvs is not None: A = np.linalg.lstsq(np.c_[c - lo, np.ones(len(c))], np.array(uvs, float), rcond=None)[0]; pic = (mat, A)
        s.charts.append(dict(mat="pic" if pic else mat, pic=pic, size=(a, b), parts=[(0, a, P(0, 0), P(a, 0), P(0, b), P(a, b))], ny=n[0][1], at=[(v, k + i, *(c[i] - lo)) for i in range(len(w))], sides=len(w) == 4))
    def box(s, mat, a, b, skip=""):
        (x0, y0, z0), (x1, y1, z1) = a, b
        for d, q in zip("fbrltd", ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])):
            if d not in skip: s.face(mat, q)
    def lathe(s, mat, prof, n=20, sx=1, sz=1, seg=None):
        """prof: (radius, height) from the bottom up."""
        seg = list(range(n) if seg is None else seg)
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            l = math.hypot(r1 - r0, y1 - y0); nr, ny = (y1 - y0) / l, (r0 - r1) / l; step = 2 * math.pi * max(r0, r1) / n * max(sx, sz); ch = dict(mat=mat, pic=None, size=(step * len(seg), l), parts=[], ny=(s.t[:3, :3] @ (0, ny, 0))[1] if abs(ny) > .9 else 0, at=[], sides=False)
            for j, i in enumerate(seg):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [(r0, y0, a, 0, 0), (r0, y0, b, 1, 0), (r1, y1, b, 1, 1), (r1, y1, a, 0, 1)]; loc = lambda r, y, t, *_: (r * math.sin(t) * sx, y, r * math.cos(t) * sz); p = s.out([loc(*t) for t in q]); ch["parts"].append((j * step, (j + 1) * step, p[0], p[1], p[3], p[2]))
                q = [t for t in q if t[0] > 0 or t[2] == a]; w = s.out([loc(*t) for t in q]); no = (s.t[:3, :3] @ np.array([(nr * math.sin(t[2]), ny, nr * math.cos(t[2])) for t in q]).T).T
                v, k = s.add("glow" if mat == "glow" else "worn", w, no); ch["at"] += [(v, k + o, (j + t[3]) * step, t[4] * l) for o, t in enumerate(q)]
            if mat != "glow": s.charts.append(ch)
    def tube(s, mat, a, b, r=.013, n=10):
        a, b = np.array(a, float), np.array(b, float); y = (b - a); l = np.linalg.norm(y); y /= l; x = np.cross(y, (0, 0, 1) if abs(y[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), a
        s.at(m).lathe(mat, [(0, 0), (r, 0), (r, l), (0, l)], n)
    def pic(s, mat, name, x0, y0, x1, y1, z):
        u0, v0, u1, v1 = UV[name]; s.face(mat, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def grime(s, x0, y0, x1, y1, z, turn=0):
        q = [(0, 0), (1, 0), (1, 1), (0, 1)]; s.face("grime", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], q[turn:] + q[:turn])

# ---------- the worn picture ----------
RNG = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)
def noise(p):
    """Smooth noise from 0 to 1 at points (n, 3)."""
    i = np.floor(p).astype(np.int32); f = (p - i).astype(np.float32); f = f * f * (3 - 2 * f); i &= 63; j = (i + 1) & 63; x, y, z = f.T; g = lambda a, b, c: RNG[a[:, 0], b[:, 1], c[:, 2]]
    return ((g(i, i, i) * (1 - x) + g(j, i, i) * x) * (1 - y) + (g(i, j, i) * (1 - x) + g(j, j, i) * x) * y) * (1 - z) + ((g(i, i, j) * (1 - x) + g(j, i, j) * x) * (1 - y) + (g(i, j, j) * (1 - x) + g(j, j, j) * x) * y) * z
fbm = lambda p, o=4: sum(noise(p * 2 ** k + 17.3 * k) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))
ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def paint(ch, u, v, seed):
    """Colours at (u, v) in metres on a chart."""
    a, b = ch["size"]; ps = ch["parts"]; k = np.clip((u / a * len(ps)).astype(int), 0, len(ps) - 1); C = np.array([[*q[2:]] for q in ps]); w0 = np.array([q[0] for q in ps])[k]; fu = ((u - w0) / (a / len(ps)))[:, None]; fv = (v / b)[:, None]
    p = (C[k, 0] * (1 - fu) + C[k, 1] * fu) * (1 - fv) + (C[k, 2] * (1 - fu) + C[k, 3] * fu) * fv; y = p[:, 1]; m = ch["mat"]
    if ch["pic"]:
        img = {"words": A1_, "roads": A2_}[ch["pic"][0]]; t = np.c_[u, v, np.ones(len(u))] @ ch["pic"][1]; c = img[np.clip(((1 - t[:, 1]) * 2048).astype(int), 0, 2047), np.clip((t[:, 0] * 2048).astype(int), 0, 2047)].astype(float); c = c * .90 + 12
    else: c = np.tile(np.array(MATS[m], float), (len(u), 1))
    q = p + seed; mix = lambda c, d, t: c + (np.array(d, float) - c) * np.clip(t, 0, 1)[:, None]
    big, mid, fine = fbm(q * 5, 4), fbm(q * 19 + 5, 4), noise(q * 260)
    if m == "wood": c = c * (.72 + .5 * fbm(q * (9, 60, 60) if a > b else q * 40, 3))[:, None]
    c = mix(c, (168, 160, 144), .10 + .30 * ramp(big, .40, .72))                                    # faded by the sun
    c *= (.86 + .22 * mid + .10 * (fine - .5))[:, None]
    d = np.minimum(np.minimum(v, b - v), np.minimum(u, a - u)) if ch["sides"] else np.minimum(v, b - v) if m not in ("orange", "sleeve", "amber", "sack") else np.full(len(u), 1.)
    if m in RUSTY:
        r = fbm(q * 13 + 40, 5); edge = np.exp(-d / .009) * .20 + np.exp(-d / .035) * .06; low = .10 * ramp(y, .45, 0); r = r + edge + low - (1 - RUSTY[m]) * .93; stain, core = ramp(r, -.075, .02), ramp(r, -.012, .03); tone = fbm(q * 47, 3)
        c = mix(c, (150, 98, 56), stain * .50); c = mix(c, np.stack([96 + 74 * tone, 48 + 44 * tone, 26 + 22 * tone], 1), core * .95)
    elif m in ("orange", "sleeve", "amber", "rubber", "cable"):                                   # plastic: scuffs and black marks
        c = mix(c, (58, 52, 46), ramp(fbm(q * (30, 9, 30) + 9, 4), .56, .74) * .75); c = mix(c, (196, 180, 160), ramp(noise(q * (150, 22, 60)), .84, .97) * .35)
    if abs(ch["ny"]) < .6: c = mix(c, (70, 58, 44), ramp(fbm(q * (52, 3.2, 52) + 3, 3), .50, .80) * .60)     # runs down the side
    c = mix(c, (112, 98, 76), (.24 + .34 * ramp(mid, .35, .7)) * (1.35 if ch["ny"] > .6 else .85))              # dust, most on top
    h = .02 + .34 * fbm(q * 7 + 80, 4); c = mix(c, np.stack([88 + 26 * mid, 70 + 20 * mid, 48 + 14 * mid], 1), ramp(h - y, -.10, .14) * (.42 + .45 * ramp(mid, .30, .62)) * (.45 if ch["ny"] > .6 or ch["pic"] or m == "amber" else 1))      # mud
    c = mix(c, (74, 58, 40), ramp(.5 * noise(q * 120) + .5 * noise(q * 261 + 3) + .16 * ramp(y, .8, 0), .86, .95) * .6)            # splashes
    return np.clip(c, 0, 255)
def bake(charts, W, H):
    """Packs the charts, paints them, and gives every corner its place in the picture."""
    PAD = 3; order = sorted(range(len(charts)), key=lambda i: -min(charts[i]["size"])); lo, hi = 60., 2200.
    def pack(d):
        x = y = row = 0; out = {}
        for i in order:
            a, b = charts[i]["size"]; turn = b > a; w, h = (b, a) if turn else (a, b); w, h = max(2, math.ceil(w * d)) + 2 * PAD, max(2, math.ceil(h * d)) + 2 * PAD
            if w > W: return None
            if x + w > W: x, y, row = 0, y + row, 0
            if y + h > H: return None
            out[i] = (x, y, w, h, turn); x += w; row = max(row, h)
        return out
    for _ in range(18): m = (lo + hi) / 2; lo, hi = (m, hi) if pack(m) else (lo, m)
    img = np.zeros((H, W, 3), np.uint8); img[:] = 90; jobs = pack(lo)
    for i, (x, y, w, h, turn) in jobs.items():
        ch = charts[i]; a, b = ch["size"]; gx, gy = np.meshgrid((np.arange(w) + .5 - PAD) / (w - 2 * PAD), (np.arange(h) + .5 - PAD) / (h - 2 * PAD)); gx, gy = gx.ravel(), gy.ravel(); u, v = (gy * a, gx * b) if turn else (gx * a, gy * b); img[y:y + h, x:x + w] = paint(ch, u, v, 0).reshape(h, w, 3)
        for vs, k, cu, cv in ch["at"]: fu, fv = (cv / b, cu / a) if turn else (cu / a, cv / b); vs[k][6:8] = (x + PAD + fu * (w - 2 * PAD)) / W, 1 - (y + PAD + fv * (h - 2 * PAD)) / H
    print("  pieces", len(charts), "dots per metre", round(lo)); return Image.fromarray(img)
A1_, A2_ = np.array(A1), np.array(A2)

SIDES = (("Front", np.eye(4)), ("Back", R("y", 180)))
class Item:
    def __init__(s): s.body = Bag(); s.plates = []; s.frames = []; s.faces = []; s.lines = []; s.solid = []; s.light = None; s.choices = None
    def ink(s, b): b.face("ink", [(-.01, .001, 0), (.01, .001, 0), (0, .001, -.01)])       # out of sight; the letters take its colour
    def place(s, m, x, y, z):      # where something lies on a turned board: position, then turns about x and y as the scripts want them
        p = m @ (x, y, z, 1); n = m[:3, 2]; ry = math.degrees(math.atan2(n[0], n[2])); rx = -math.degrees(math.asin(n[1])); return " ".join(f"{v:.4f}" for v in p[:3]), f"{rx:.2f} {ry:.2f} 0"
    def logo(s, b, x, y, z, size):
        t, r = s.place(b.t, x, y, z); s.faces += [(k, w, t, r, size) for k, w in (("generic", "generic"), ("logo", "player"))]; h = size * .52; b.grime(x - h, y - h, x + h, y + h, z + .003, len(s.faces) // 2 % 4)
    def firm(s, b, x, y, z, size, width): s.lines.append((*s.place(b.t, x, y, z), size, width)); b.grime(x - width * .55, y - size * 1.1, x + width * .55, y + size * 1.1, z + .002, len(s.lines) % 2 * 2)

def beacon(b, on=None, mirror=1):
    b.lathe("rubber", [(0, 0), (.075, 0), (.078, .012), (.07, .035), (.0, .035)], 24); b.lathe("amber", [(.062, .035), (.060, .135), (.048, .158), (.022, .168), (0, .169)], 24)
    for i in range(8 if on else 0): q = on[i].at(b.t); k = i if mirror > 0 else (12 - i) % 8; q.lathe("glow", [(.0650, .050), (.0628, .136), (.050, .1605), (.024, .171)], 24, seg=range(k * 3, k * 3 + 3))
def lamp(b, on=None):      # a round road lamp, stands on y=0
    b.box("black", (-.05, 0, -.04), (.05, .10, .04)); b.at(T(0, .175, 0) @ R("x", 90)).lathe("black", [(0, -.032), (.092, -.032), (.092, .032), (0, .032)], 24)
    for m in (np.eye(4), R("y", 180)):
        w = b.at(T(0, .175, 0) @ m @ R("x", 90)); w.lathe("amber", [(.08, .032), (.065, .044), (.03, .051), (0, .052)], 24)
        if on: on.at(w.t).lathe("glow", [(.082, .0335), (.066, .0460), (.03, .0532), (0, .0542)], 24)
def cone(b):
    b.box("rubber", (-.21, 0, -.21), (.21, .028, .21)); r = lambda y: .145 - (y - .028) * .16
    b.lathe("orange", [(.165, .028), (.145, .05), (r(.28), .28)], 24); b.lathe("sleeve", [(r(.28) + .002, .28), (r(.52) + .002, .52)], 24); b.lathe("orange", [(r(.52), .52), (r(.72), .72), (r(.72) - .012, .73), (r(.72) - .014, .70), (0, .69)], 24)
def sack(b): b.lathe("sack", [(0, 0), (.10, .004), (.135, .035), (.13, .07), (.09, .098), (0, .108)], 16, 1.55, .85)
def panel(b, w, h, mat="yellow", back="steel"):      # stands on y=0, seen from the front
    b.box(back, (-w / 2, 0, -.008), (w / 2, h, 0)); b.box(mat, (-w / 2 + .004, .004, 0), (w / 2 - .004, h - .004, .003))
def triangle(b, i, w=.76):
    h = w * TH / TW; u0, v0, u1, v1 = UV[f"tri{i}"]; q = [(-w / 2, 0), (w / 2, 0), (0, h)]
    b.face("roads", [(x, y, .004) for x, y in q], [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1)]); return h
def triback(b, w=.76):
    h = w * TH / TW; q = [(-w / 2, 0), (w / 2, 0), (0, h)]; b.face("steel", [(x, y, -.004) for x, y in reversed(q)])
    for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]): b.face("steel", [(x0, y0, -.004), (x1, y1, -.004), (x1, y1, .004), (x0, y0, .004)])
def workpanel(it, b, m, word, plates=None):          # the yellow board, 0.74 x 1.0, stands on y=0
    panel(b, .74, 1.0); b.box("black", (-.335, .575, .003), (.335, .965, .0045), "bd"); b.box("white", (-.325, .585, .003), (.325, .955, .006), "bd"); it.logo(b, 0, .77, .0085, .345); it.firm(b, 0, .095, .0052, .05, .64)
    b.box("black", (-.335, .165, .003), (.335, .172, .0045))
    for i in ([word] if plates is None else range(len(WORDS))): (b if plates is None else plates[i].at(m)).pic("words", f"words{i}", -.335, .178, .335, .568, .0045)

def barrier(it, b, seed=0, stand=False, lamps=None):      # stands on y=0; its feet turn, so that it can stand flat against another
    for y0, y1 in ((.86, 1.06), (.26, .41)):
        for i in range(8): b.box("red" if (i + seed) % 2 == 0 else "white", (-1 + i * .25, y0, -.022), (-.75 + i * .25, y1, .022), ("l" if i else "") + ("r" if i < 7 else ""))
    for x in (-.86, .86):
        b.box("black", (x - .03, .06, -.018), (x + .03, .86, .018)); b.box("rubber", *(((x - .06, 0, -.30), (x + .06, .07, .30)) if stand else ((x - .13, 0, -.03), (x + .13, .07, .03))))
        if stand: [b.tube("steel", (x, .42, 0), (x, .07, z), .016) for z in (-.24, .24)]
    b.box("black", (-.56, .45, -.016), (.56, .82, .016))
    for side in (SIDES if stand else SIDES[:1]): f = b.at(side[1]); f.box("white", (-.545, .465, .016), (.545, .805, .020), "bd"); it.logo(f, -.37, .635, .0225, .30); it.firm(f, .16, .635, .0218, .075, .70)
    for k, x in enumerate((-.86, .86) if lamps else ()): lamp(b.at(T(x, 1.06, 0)), lamps[k])
def oldBarriers():
    it = Item(); b = it.body; it.frames = [Bag(b.charts), Bag(b.charts)]; barrier(it, b, 0, True, it.frames)
    for i, (x, roll, a, sd) in enumerate(((-.16, .8, 19.5, 1), (.24, -1.2, 20.3, 0), (-.27, 1.0, 21.0, 0), (.10, -1.8, 21.8, 1))): z = .385 + i * .088; m = T(x, abs(math.sin(math.radians(roll))) * 1.0, z) @ R("y", (.5, -.6, .4, -.3)[i]) @ R("x", -a) @ R("z", roll); barrier(it, b.at(m), sd)
    m = T(-.16, .012, -.40) @ R("y", 180.6) @ R("x", -20) @ R("z", -.7); barrier(it, b.at(m), 0)
    sack(b.at(T(1.40, 0, .10) @ R("y", 70))); lamp(b.at(T(1.42, .092, .62) @ R("y", 35) @ R("z", 90) @ T(0, -.10, 0))); it.ink(b)
    it.solid = [((-1.15, 0, -.42), (1.15, .5, .72)), ((-1.15, .5, -.22), (1.15, 1.3, .45))]; return it
def beaconBox():
    it = Item(); b = it.body; it.frames = [Bag(b.charts) for _ in range(8)]
    # an old crate, planks outside, half full
    X, Z, HT = .48, .29, .40; c = b.at(T(-.32, 0, -.12) @ R("y", 6))
    for y in (.02, .155, .29):
        for z0, z1 in ((-Z, -Z + .02), (Z - .02, Z)): c.box("wood", (-X, y, z0), (X, y + .115, z1))
        for x0, x1 in ((-X, -X + .02), (X - .02, X)): c.box("wood", (x0, y, -Z + .021), (x1, y + .115, Z - .021))
    for x in (-X + .02, X - .065):
        for z0, z1 in ((-Z - .018, -Z - .001), (Z + .001, Z + .018)): c.box("wood", (x, 0, z0), (x + .045, HT + .015, z1))
    c.box("wood", (-X + .021, .12, -Z + .021), (X - .021, .14, Z - .021)); c.box("steel", (-.12, .19, Z + .002), (.12, .33, Z + .005)); f = c.at(T(0, 0, Z + .003)); f.box("white", (-.40, .165, 0), (.40, .285, .004), "bd") if 0 else None
    for x, y, z, ry, rx in ((-.30, .27, -.06, 20, 52), (-.12, .25, .08, -40, -38), (.03, .23, -.12, 10, 24), (.32, .26, .04, 75, 60)): beacon(c.at(T(x, y, z) @ R("y", ry) @ R("x", rx)))
    lamp(c.at(T(.16, .24, .06) @ R("y", -25) @ R("x", -30)))
    coil = lambda b, r0, n: [b.at(T(0, .014 + k * .021, 0) @ R("y", 40 * k) @ T((k % 3 - 1) * .008, 0, (k % 2) * .008)).lathe("cable", [(r0 + .011 * math.cos(t), .011 * math.sin(t)) for t in np.linspace(-math.pi, math.pi, 7)], 20) for k in range(n)]
    coil(b.at(T(-.62, 0, .52)), .15, 4); coil(c.at(T(-.38, .30, .20) @ R("x", 74)), .10, 3) if 0 else None
    # the bar off a wide load
    q = b.at(T(.33, 0, .50) @ R("y", -9)); q.box("black", (-.62, .035, -.11), (.62, .07, .11)); [q.box("rubber", (x - .05, 0, -.09), (x + .05, .035, .09)) for x in (-.48, .48)]; q.box("black", (-.41, .07, -.075), (.41, .285, .075))
    for _, m in SIDES: f = q.at(m); f.box("white", (-.40, .08, .075), (.40, .275, .078), "bd"); it.logo(f, -.30, .1775, .0805, .17); it.firm(f, .09, .1775, .0798, .055, .56)
    for x, k in ((-.52, 1), (.52, -1)): beacon(q.at(T(x, .07, 0)), it.frames, k)
    # the tripod behind it
    P = T(.56, 0, -.30) @ R("y", 14); t = b.at(P)
    for a in (30, 150, 270): l = t.at(R("y", a)); l.tube("yellow", (0, 1.12, .02), (0, .012, .46), .016); l.tube("steel", (0, .45, 0), (0, .45, .285), .008); l.at(T(0, 0, .463)).lathe("rubber", [(0, 0), (.028, 0), (.024, .035), (0, .036)], 12)
    t.tube("steel", (0, .42, 0), (0, 1.62, 0), .018); t.tube("black", (0, 1.06, 0), (0, 1.17, 0), .036, 16); t.tube("black", (0, 1.605, 0), (0, 1.63, 0), .055, 20); t.box("black", (-.19, 1.20, -.024), (.19, 1.58, .024))
    for _, m in SIDES: f = t.at(m); f.box("white", (-.18, 1.21, .024), (.18, 1.57, .027), "bd"); it.logo(f, 0, 1.415, .0295, .27); it.firm(f, 0, 1.243, .0288, .032, .33)
    beacon(t.at(T(0, 1.63, 0)), it.frames); lamp(b.at(T(-.95, 0, .16) @ R("y", 28))); lamp(b.at(T(-1.0, .092, -.22) @ R("y", 100) @ R("z", 90) @ T(0, -.10, 0)))
    it.ink(b); it.light = (.56, 1.74, -.30); it.solid = [((-.84, 0, -.45), (.20, .45, .22)), ((-.32, 0, .36), (.97, .29, .66)), ((.46, 0, -.4), (.66, 1.8, -.2))]; return it
def conesAndSigns():
    it = Item(); b = it.body; it.plates = [Bag(b.charts) for _ in WORDS]; it.choices = [w[0] for w in WORDS]; H = 1.24; W = T(-.62, 0, -.18) @ R("y", 14)
    for _, side in SIDES:
        q = b.at(W @ side @ T(0, H, 0) @ R("x", -11) @ T(0, -1.09, .016)); workpanel(it, q, q.t, 0, it.plates); foot = -(H / math.cos(math.radians(11)) - 1.09)
        for x in (-.385, .385): q.tube("steel", (x, foot, -.004), (x, 1.09, -.004), .015)
        for y in (-.016, 1.016): q.tube("steel", (-.385, y, -.004), (.385, y, -.004), .012)
    w = b.at(W); w.tube("steel", (-.4, H, 0), (.4, H, 0), .017); [w.tube("steel", (x, .32, -.18), (x, .32, .18), .007) for x in (-.385, .385)]; sack(w)
    S = T(.52, 0, -.22) @ R("y", -4); [cone(b.at(S @ T((i % 2) * .008, i * .075, 0) @ R("y", (0, 3, -2, 5)[i]))) for i in range(4)]
    q = b.at(S @ T(.03, 0, .345) @ R("x", -22) @ R("z", 4) @ T(0, .027, 0)); triback(q); triangle(q, 0)
    cone(b.at(T(-1.32, 0, .22) @ R("y", 25))); cone(b.at(T(1.18, 0, .12) @ R("y", -12)))
    m = R("y", 24) @ R("z", -(90 + 14)); z = Bag(); cone(z.at(m)); y = min(v[1] for v in z.m["worn"][0]); cone(b.at(T(-.52, -y, .68) @ m))
    q = b.at(T(.62, .010, .86) @ R("y", 7) @ R("x", -90) @ T(0, -.14, 0)); panel(q, 1.45, .285); q.pic("roads", "wide", -.72, .003, .72, .282, .0045); sack(b.at(T(1.12, .013, .82) @ R("y", 60)))
    q = b.at(T(1.18, 0, -.62) @ R("y", -14) @ R("x", -90) @ T(0, -.25, .010)); panel(q, .5, .5, "white"); q.pic("roads", "stripeA", -.245, .005, .245, .495, .0045); q = b.at(T(1.10, .017, -.52) @ R("y", 19) @ R("x", -90) @ T(0, -.25, .010)); panel(q, .5, .5, "white"); q.pic("roads", "stripeB", -.245, .005, .245, .495, .0045)
    lamp(b.at(T(.02, 0, .30) @ R("y", 30))); beacon(b.at(T(1.05, .038, -.48) @ R("y", 30))); it.ink(b)
    it.solid = [((-1.02, 0, -.5), (-.22, 1.2, .15)), ((.3, 0, -.44), (.75, .95, .12))] + [((x - .14, 0, z - .14), (x + .14, .7, z + .14)) for x, z in ((-1.32, .22), (1.18, .12))]; return it

ITEMS = [("oldBarriers", oldBarriers, "Old barriers, stacked", 260, "Six worn road barriers stood against each other, with your logo and firm name. The two amber lamps flash and can be switched on and off."),
 ("beaconBox", beaconBox, "Box of beacons and lights", 340, "An old crate of beacons and road lamps, a beacon bar and a beacon on a tripod, with your logo. The beacons can be switched on and off."),
 ("conesAndSigns", conesAndSigns, "Cones and old signs", 220, "Worn cones, a folding work sign with your logo, a red triangle, a wide load board and sandbags. Choose the wording of the work sign.")]
SIZE = {"oldBarriers": (4096, 4096), "beaconBox": (4096, 2048), "conesAndSigns": (4096, 4096)}

# ---------- files ----------
def small():      # the glow, and see-through dirt for over the logos and names
    dds(Image.new("RGB", (64, 64), (255, 122, 8)), MOD + "images/road/beaconGlow.dds"); n = 512; x, y = [q.ravel() / n for q in np.meshgrid(np.arange(n), np.arange(n))]; p = np.stack([x, y, x * 0 + .37], 1); a, b, c = fbm(p * 5, 5), fbm(p * (26, 2.5, 1) + 9, 3), noise(p * 60)
    al = .16 + .55 * ramp(a, .45, .75) + .40 * ramp(b, .52, .8) + .55 * ramp(c, .86, .95); edge = ramp(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)), 0, .10); al = np.clip(al * .62, 0, .6) * edge; t = fbm(p * 11 + 30, 4)[:, None]
    dds(Image.fromarray(np.c_[np.array([78, 60, 40]) + 50 * t * (1, .85, .65), al * 255].astype(np.uint8).reshape(n, n, 4)), MOD + "images/road/grime.dds", "DXT5")
f3 = lambda q: " ".join(f"{v:.5f}" for v in q)
def write(key, make, name, price, text):
    it = make(); np.random.seed(1); ATLAS = bake(it.body.charts, *(v // int(os.environ.get("DRAFT", 1)) for v in SIZE[key])); ATLAS.save(f"/tmp/sg/{key}.png"); dds(ATLAS, MOD + f"images/road/{key}.dds"); shapes, mats, used, ids = [], [], {}, [0]; nid = lambda: ids.__setitem__(0, ids[0] + 1) or ids[0]
    def mat(m):
        if m in used: return used[m]
        used[m] = len(used) + 1; k = used[m]
        mats.append({"hidden": f'<Material name="hiddenMat" materialId="{k}" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>', "ink": f'<Material name="inkMat" materialId="{k}" diffuseColor="0.03 0.028 0.025 1" specularColor="0.08 1 0"/>',
            "worn": f'<Material name="wornMat" materialId="{k}" specularColor="0.10 1 0"><Texture fileId="1"/></Material>', "grime": f'<Material name="grimeMat" materialId="{k}" specularColor="0.05 1 0" alphaBlending="true"><Texture fileId="2"/></Material>',
            "glow": f'<Material name="glowMat" materialId="{k}" emissiveColor="1 1 1 1" specularColor="0.05 1 0"><Texture fileId="3"/><Emissivemap fileId="3"/></Material>'}[m]); return k
    def shape(m, vf, more='castsShadows="true" receiveShadows="true"', nm=None):
        v, f = vf; i = len(shapes) + 1; uv = m in ("worn", "grime", "glow"); r = max(np.linalg.norm(q[:3]) for q in v)
        shapes.append(f'<IndexedTriangleSet name="{nm or m}" shapeId="{i}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(v)}" normal="true"{" uv0=" + chr(34) + "true" + chr(34) if uv else ""}>' + "".join(f'<v p="{f3(q[:3])}" n="{f3(q[3:6])}"' + (f' t0="{q[6]:.5f} {q[7]:.5f}"' if uv else "") + "/>" for q in v)
                      + f'</Vertices><Triangles count="{len(f)}">' + "".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in f) + f'</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(v)}" firstIndex="0" numIndices="{3 * len(f)}"/></Subsets></IndexedTriangleSet>')
        return f'<Shape name="{nm or m}" nodeId="{nid()}" shapeId="{i}" {more} materialIds="{mat(m)}"/>\n'
    mat("hidden"); group = lambda n, inner, more="": f'<TransformGroup name="{n}" nodeId="{nid()}"{more}>\n{inner}</TransformGroup>\n'
    order = list(it.body.m); kids = [shape(m, it.body.m[m], 'castsShadows="false" receiveShadows="true"' if m == "grime" else 'castsShadows="true" receiveShadows="true"') for m in order]; maps = [("itemRoot", "0>")]; black = order.index("ink")
    if it.lines: maps.append(("letters", f"0>0|{black}"))
    for i, p in enumerate(it.plates): maps.append((f"plate{i + 1}", f"0>0|{len(kids)}")); kids.append(group(f"plate{i + 1}", "".join(shape(m, vf) for m, vf in p.m.items())))
    if it.frames: maps.append(("flash", f"0>0|{len(kids)}")); kids.append(group("flash", "".join(shape("glow", q.m["glow"], 'castsShadows="false" receiveShadows="false"', f"flash{i + 1}") for i, q in enumerate(it.frames))))
    if it.light: maps.append(("spin", f"0>0|{len(kids)}")); kids.append(group("spin", f'<Light name="beaconLight" nodeId="{nid()}" rotation="-10 0 0" clipDistance="70" type="spot" color="3.2 1.25 0.12" emitDiffuse="true" emitSpecular="false" range="14" coneAngle="75" dropOff="3"/>\n', f' translation="{f3(it.light)}"'))
    solid = Bag(); [solid.box("hidden", a, b) for a, b in it.solid]; pick = Bag(); allv = np.array([v[:3] for vs, _ in it.body.m.values() for v in vs]); lo, hi = allv.min(0), allv.max(0); pick.box("hidden", lo, hi); hid = 'nonRenderable="true" castsShadows="false" receiveShadows="false"'
    body = group("visual", "".join(kids), ' clipDistance="150"') + shape("hidden", solid.m["hidden"], 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff" ' + hid, "collision") + shape("hidden", pick.m["hidden"], 'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" ' + hid, "pickCollision")
    size = hi - lo; body += group("testAreaStart", group("testAreaEnd", "", f' translation="{f3(size)}"'), f' translation="{f3(lo)}"'); maps += [("testAreaStart", "0>3"), ("testAreaEnd", "0>3|0")]
    i3d = f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Files>\n' + "".join(f'<File fileId="{i}" filename="../images/road/{p}.dds"/>\n' for i, p in enumerate((key, "grime", "beaconGlow"), 1)) + "</Files>\n<Materials>\n" + "\n".join(mats) + "\n</Materials>\n<Shapes>\n" + "\n".join(shapes) + f'\n</Shapes>\n<Scene>\n<TransformGroup name="{key}" nodeId="{nid()}">\n{body}</TransformGroup>\n</Scene>\n</i3D>\n'
    open(MOD + f"i3d/{key}.i3d", "w", newline="").write(i3d); os.path.exists(MOD + f"i3d/{key}.i3d.shapes") and os.remove(MOD + f"i3d/{key}.i3d.shapes")
    typ = "officeWorkSign" if it.plates else "officeBeacon" if it.frames else "officeYardSign" if it.faces else "officePlain"; x = ""
    if it.faces: x += '    <officeLogo root="itemRoot">\n' + "".join(f'        <face shape="{k}" show="{w}" translation="{t}" rotation="{r}" scale="{s} {s} 1"/>\n' for k, w, t, r, s in it.faces) + "    </officeLogo>\n"
    if it.lines: x += '    <officeAward root="itemRoot" translation="0 0 0" rotation="0 0 0">\n' + "".join(f'        <line text="{{firm}}" translation="{t}" rotation="{r}" size="{s}" width="{w}" materialNode="letters"/>\n' for t, r, s, w in it.lines) + "    </officeAward>\n"
    if it.choices: x += '    <officeWordingConfigurations title="Wording">\n' + "".join(f'        <officeWordingConfiguration name="{c}" saveId="{key}{i + 1}"' + (' isDefault="true"' if i == 0 else "") + "/>\n" for i, c in enumerate(it.choices)) + "    </officeWordingConfigurations>\n    <officeSign>\n" + "".join(f'        <plate node="plate{i + 1}"/>\n' for i in range(len(it.plates))) + "    </officeSign>\n"
    if it.frames: x += f'    <officeBeacon flash="flash"{" spin=" + chr(34) + "spin" + chr(34) if it.light else ""} frameMs="{80 if it.light else 550}" name="{"beacon" if it.light else "lamps"}"/>\n'
    icon = f"{HERE}/icon_{key}.png"; (Image.open(icon).convert("RGBA") if os.path.exists(icon) else Image.new("RGBA", (512, 512))).save(MOD + f"images/{key}.dds", pixel_format="DXT5")
    open(MOD + f"xml/{key}.xml", "w", encoding="utf-8", newline="\n").write(f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="{typ}">
    <storeData>
        <name>{name}</name>
        <functions><function>{text}</function></functions>
        <image>images/{key}.dds</image>
        <price>{price}</price>
        <dailyUpkeep>0</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>contractorOffice</tab></brush>
    </storeData>
    <base><filename>i3d/{key}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>
{x}    <i3dMappings>
''' + "".join(f'        <i3dMapping id="{a}" node="{b}"/>\n' for a, b in maps) + "    </i3dMappings>\n</placeable>\n")
    print(key, "size", np.round(size, 2), "triangles", sum(len(f) for _, f in it.body.m.values())); return it
small() if not ONLY else None
for k, *r in ITEMS:
    if ONLY and k not in ONLY: continue
    q = write(k, *r); pickle.dump(dict(body=q.body.m, plates=[p.m for p in q.plates], frames=[p.m for p in q.frames], faces=q.faces, lines=q.lines), open(f"/tmp/sg/{k}.pkl", "wb"))
if ONLY: sys.exit()
shutil.copy(HERE + "/PlaceableOfficeBeacon.lua", MOD + "scripts/"); m = open(MOD + "modDesc.xml", encoding="utf-8").read(); m = re.sub(r"<version>.*?</version>", f"<version>{VERSION}</version>", m, count=1)
if "officeBeacon" not in m:
    L = "$dataS/scripts/placeables/Placeable.lua"; sp = lambda *n: "".join(f'<specialization name="{q}"/>' for q in n)
    for a, q in (('        <storeItem xmlFilename="xml/yardSign.xml"/>\n', "".join(f'        <storeItem xmlFilename="xml/{k}.xml"/>\n' for k, *_ in ITEMS)), ('filename="scripts/PlaceableOfficeSign.lua"/>\n', '        <specialization name="officeBeacon" className="PlaceableOfficeBeacon" filename="scripts/PlaceableOfficeBeacon.lua"/>\n'),
                 ("    <placeableTypes>\n", f'        <type name="officeWorkSign" parent="placeable" className="Placeable" filename="{L}">{sp("placement", "officeSign", "officeLogo", "officeAward")}</type>\n        <type name="officeBeacon" parent="placeable" className="Placeable" filename="{L}">{sp("placement", "officeLogo", "officeAward", "officeBeacon")}</type>\n')):
        assert m.count(a) == 1, a; m = m.replace(a, a + q)
open(MOD + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
