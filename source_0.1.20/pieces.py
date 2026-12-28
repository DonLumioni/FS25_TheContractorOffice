"""The log burner and the staff sideboard: shapes and pictures. chill.py turns them into items of the mod."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import decor as dc
FD = "/usr/share/fonts/truetype/dejavu/"; O3 = (0, 0, 1)
FRAMES = 4                                       # 4 x 4 pictures of the fire
def pic(m, x, y, w, h, z, uv=(0, 0, 1, 1)): u0, v0, u1, v1 = uv; dc.quad(m, [(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], O3)
def pipe(m, x, z, y0, y1, r, k=36):
    a = np.linspace(0, 2 * math.pi, k + 1); b = len(m.V)
    for y in (y0, y1): m.V += [((x + r * math.sin(t), y, z + r * math.cos(t)), (math.sin(t), 0, math.cos(t)), (0, 0)) for t in a]
    for i in range(k): m.T += [(b + i, b + i + 1, b + k + 2 + i), (b + i, b + k + 2 + i, b + k + 1 + i)]
    for y, s in ((y0, -1), (y1, 1)): c = len(m.V); m.V += [((x, y, z), (0, s, 0), (0, 0))] + [((x + r * math.sin(t), y, z + r * math.cos(t)), (0, s, 0), (0, 0)) for t in a]; m.T += [(c, c + 1 + i, c + 2 + i) if s > 0 else (c, c + 2 + i, c + 1 + i) for i in range(k)]
# ---------- log burner ----------
def log(M, x, y, z, r, L, rnd):
    """A split-dry round lying front to back, a little uneven."""
    k = 18; a = np.linspace(0, 2 * math.pi, k + 1); w = np.array([rnd.uniform(.94, 1.0) for _ in range(k)]); w = np.r_[w, w[0]]; m = M["bark"]; b = len(m.V)
    for zz in (z - L / 2, z + L / 2): m.V += [((x + r * q * math.cos(t), y + r * q * math.sin(t), zz), (math.cos(t), math.sin(t), 0), (t / 6.283, zz)) for t, q in zip(a, w)]
    for i in range(k): m.T += [(b + i, b + i + 1, b + k + 2 + i), (b + i, b + k + 2 + i, b + k + 1 + i)]
    m = M["logEnd"]; c = len(m.V); o = rnd.uniform(0, 6.28); m.V += [((x, y, z + L / 2), O3, (.5, .5))] + [((x + r * q * math.cos(t), y + r * q * math.sin(t), z + L / 2), O3, (.5 + .47 * math.cos(t + o), .5 + .47 * math.sin(t + o))) for t, q in zip(a, w)]; m.T += [(c, c + 1 + i, c + 2 + i) for i in range(k)]
def burner(top=2.965):
    """Gives the parts and, apart, the 16 pictures of the fire that take turns."""
    M = dc.new(); I = M["iron"]; S = M["chrome"]; cb = dc.cbox; cb(M["hearth"], (0, .025, .10), (1.70, .05, 1.10), .008)
    for x in (-.25, .25):
        for z in (-.14, .14): cb(I, (x, .13, z), (.05, .17, .05), .012)
    # the body, open at the front so that the fire sits inside it
    cb(I, (0, .50, -.195), (.64, .60, .03), .010); cb(I, (0, .225, 0), (.64, .05, .42), .014); cb(I, (0, .785, 0), (.64, .05, .42), .014)
    for x in (-.305, .305): cb(I, (x, .50, 0), (.03, .60, .42), .010)
    cb(I, (0, .822, 0), (.72, .035, .48), .010); cb(I, (0, .215, .235), (.60, .03, .07), .006)
    for x in (-.255, .255): cb(I, (x, .52, .205), (.078, .56, .032), .008)
    for y in (.272, .768): cb(I, (0, y, .205), (.56, .064, .032), .008)
    for x in (-.2905, .2905): [cb(I, (x, y, .226), (.022, .06, .018), .005) for y in (.36, .68)] if x < 0 else None        # hinges
    fire = [dc.new() for _ in range(FRAMES ** 2)]
    for i, F in enumerate(fire): c, r = i % FRAMES, i // FRAMES; e = .004; pic(F["fire"], 0, .52, .452, .44, .150, ((c + e) / FRAMES, 1 - (r + 1 - e) / FRAMES, (c + 1 - e) / FRAMES, 1 - (r + e) / FRAMES))
    for x in (-.232, .232): cb(I, (x, .52, .12), (.012, .45, .14), .002)
    cb(I, (0, .302, .12), (.47, .012, .14), .002); cb(I, (0, .738, .12), (.47, .012, .14), .002)
    for x in np.linspace(-.17, .17, 6): cb(I, (x, .335, .178), (.010, .055, .010), .002)                                    # the log guard
    cb(I, (0, .366, .178), (.40, .010, .012), .002)
    dc.tube(S, [(.262, .47, .218), (.262, .47, .270), (.262, .60, .270)], .011, k=12); dc.dome(S, (.262, .60, .270), (0, 1, 0), .013, .012, n=4, k=14); dc.dome(S, (0, .768, .221), O3, .026, .010, n=5, k=20)
    pipe(I, 0, -.05, .835, top, .076); [pipe(I, 0, -.05, y, y + .035, .088) for y in (.84, 1.45, 2.10)]; pipe(S, 0, -.05, top - .030, top - .001, .17)
    r = random.Random(4); T = M["rail"]
    for s in (-1, 1): cb(T, (.62 + s * .215, .39, -.12), (.018, .68, .36), .003)
    cb(T, (.62, .062, -.12), (.412, .018, .36), .003); cb(T, (.62, .39, -.293), (.412, .68, .008), .001); y = .137
    for row in range(5):
        n = 3 if row % 2 == 0 else 2
        for i in range(n): log(M, .62 + (i - (n - 1) / 2) * .136, y, -.11 + r.uniform(-.015, .015), .066, .34, r)
        y += .1185
    return M, fire
BURNER_BOXES = [((0, .025, .10), (1.70, .05, 1.10)), ((0, .44, 0), (.72, .80, .48)), ((.62, .39, -.12), (.45, .68, .36)), ((0, 1.9, -.05), (.17, 2.1, .17))]
def flames(size=2048):
    """Sixteen moments of one fire; the last runs into the first."""
    n = FRAMES; W = size // n; r = np.random.default_rng(5); y, x = np.mgrid[0:W, 0:W] / W; v = 1 - y; out = Image.new("RGB", (size, size))
    def rolling(kx, ky):
        a = r.random((ky, kx)); big = np.asarray(Image.fromarray((np.pad(a, 3, mode="wrap") * 255).astype("uint8")).resize((W, W), Image.BICUBIC, box=(3, 3, 3 + kx, 3 + ky)), float) / 255; return lambda s: np.roll(big, -int(round(s * W)) % W, 0)
    N = [(rolling(5, 4), 1, .55), (rolling(9, 6), 1, .30), (rolling(17, 11), 2, .20), (rolling(34, 20), 2, .10)]; side = rolling(3, 4); tongue = rolling(8, 2); tongues = lambda t: np.clip(tongue(t) * 2 - .35, 0, 1) * np.clip((v - .12) * 3, 0, 1)
    logs = Image.new("L", (W, W), 0); d = ImageDraw.Draw(logs); k = W / 512
    for x0, y0, x1, y1, w in ((40, 456, 470, 440, 54), (90, 414, 440, 448, 46), (120, 404, 350, 380, 40)): d.line([q * k for q in (x0, y0, x1, y1)], fill=255, width=int(w * k)); [d.ellipse([(a - w / 2) * k, (b - w / 2) * k, (a + w / 2) * k, (b + w / 2) * k], fill=255) for a, b in ((x0, y0), (x1, y1))]
    L = np.asarray(logs.filter(ImageFilter.GaussianBlur(1.2 * k)), float) / 255; rim = np.asarray(logs.filter(ImageFilter.GaussianBlur(9 * k)), float) / 255; crack = r.random((40, 40)); crack = np.asarray(Image.fromarray((crack * 255).astype("uint8")).resize((W, W), Image.BICUBIC), float) / 255
    for i in range(n * n):
        t = i / (n * n); q = sum(f(t * m) * a for f, m, a in N) / 1.15; bend = (side(t) - .5) * .16 * np.clip(v - .1, 0, 1); X = np.clip(((x + bend) - .5) / .47, -1, 1); base = (1 - X ** 2) ** .5; h = np.clip((v - .10) / (.80 * base + .02), 0, 2)
        f = np.clip(((q - .5) * 2.6 + .80 - h * 1.05 - .30 * tongues(t)) * 1.55, 0, 1.12) * np.clip((v - .06) / .08, 0, 1); f *= np.clip(base * 3, 0, 1)
        a = np.dstack([255 * np.clip(f * 2.5, 0, 1), 215 * np.clip(f * 1.35 - .30, 0, 1), 130 * np.clip(f * 1.8 - 1.30, 0, 1)]) + np.array((15, 6, 3))
        glow = np.clip((crack - .55) * 5, 0, 1) * (.7 + .3 * math.sin(2 * math.pi * t)); wood = np.array((26, 13, 9))[None, None] + np.dstack([230 * glow, 74 * glow, 14 * glow]) * .75 + np.dstack([190 * (1 - rim), 70 * (1 - rim), 12 * (1 - rim)]) * 1.3
        front = L * (.80 + .20 * (1 - np.clip(f, 0, 1))); a = a * (1 - front[:, :, None]) + wood * front[:, :, None]
        bed = np.clip((.10 - v) / .03, 0, 1)[:, :, None]; a = a * (1 - bed) + np.dstack([200 * crack ** 2 + 40, 60 * crack ** 2 + 8, 14 * crack]) * bed
        out.paste(Image.fromarray(a.clip(0, 255).astype("uint8")), (i % n * W, i // n * W))
    return out
def logend(n=512):
    r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n - .5; a = np.arctan2(y, x); d = np.hypot(x, y); w = np.asarray(Image.fromarray((r.random((9, 9)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255 - .5
    ring = .5 + .5 * np.sin((d + w * .035) * 2 * np.pi * 26); fine = np.asarray(Image.fromarray((r.random((200, 200)) * 255).astype("uint8")).resize((n, n)), float) / 255 - .5; c = np.array((206, 164, 110))[None, None] * (1 - .20 * ring - .10 * (d < .2) + .14 * fine + .15 * w)[:, :, None]
    for t in (.5, 2.2, 4.3): k = np.exp(-(((a - t + np.pi) % (2 * np.pi) - np.pi + w * .3) * d / .004) ** 2) * (d < .38); c *= (1 - .6 * k)[:, :, None]
    c = np.where((d > .455)[:, :, None], np.array((80, 56, 38)), c); return Image.fromarray(c.clip(0, 255).astype("uint8"))
# ---------- staff sideboard: in card units a card is 1000 x 640 ----------
CW, CH = .488, .312; U = CW / 1000; WIN = (38, 130, 360, 544); W, D = 2.20, .42; FACE = -.020                              # FACE: the front of the upper part
PITCH, ROWS = .515, (1.655, 1.225); ZC = FACE + .012
CARDS = [((i % 4 - 1.5) * PITCH, ROWS[i // 4], i >= 4) for i in range(8)]
def window(c):
    x, y, turned = c; a, b = (WIN[0], WIN[2]) if not turned else (1000 - WIN[2], 1000 - WIN[0]); return x - CW / 2 + a * U, x - CW / 2 + b * U, y + CH / 2 - WIN[3] * U, y + CH / 2 - WIN[1] * U
CARD_PX = 1310
def card_uv(x, y): return x / 1000, 1 - y / 640 * CARD_PX / 2048
def sideboard():
    M = dc.new(); t = M["timber"]; br = M["brass"]; cb = dc.cbox; f = D / 2
    cb(t, (0, .045, 0), (W + .04, .09, D + .04), .012); cb(t, (0, .43, 0), (W, .68, D), .006); cb(t, (0, .795, 0), (W + .06, .05, D + .05), .012)
    for i in range(4):
        x = (i - 1.5) * .54; cb(t, (x, .695, f + .006), (.515, .13, .018), .005); cb(t, (x, .36, f + .006), (.515, .50, .018), .005); cb(t, (x, .36, f + .018), (.35, .34, .01), .004); a, b = .20, .205
        dc.tube(t, [(x - a, .36 - b, f + .017), (x + a, .36 - b, f + .017), (x + a, .36 + b, f + .017), (x - a, .36 + b, f + .017), (x - a, .36 - b, f + .017)], .009); dc.dome(br, (x, .695, f + .016), O3, .016, .022, n=6, k=18); dc.dome(br, (x + (.225 if i % 2 == 0 else -.225), .40, f + .016), O3, .013, .018, n=6, k=18)
    # upper part: a shallow case, its front open behind each card
    y0, y1, z0, w2 = .82, 2.00, -f, W - .04; h = CW / 2 - .004; e = CH / 2 - .004; bar = lambda xa, xb, ya, yb: cb(t, ((xa + xb) / 2, (ya + yb) / 2, FACE - .009), (xb - xa, yb - ya, .018), .001)
    cb(t, (0, (y0 + y1) / 2, z0 + .006), (w2, y1 - y0, .012), .002); [cb(t, (s * (w2 / 2 - .006), (y0 + y1) / 2, (z0 + FACE) / 2), (.012, y1 - y0, FACE - z0), .002) for s in (-1, 1)]
    for ya, yb in ((y0, ROWS[1] - e), (ROWS[1] + e, ROWS[0] - e), (ROWS[0] + e, y1)): bar(-w2 / 2, w2 / 2, ya, yb)
    xs = [-w2 / 2] + [q for i in range(4) for q in ((i - 1.5) * PITCH - h, (i - 1.5) * PITCH + h)] + [w2 / 2]
    for y in ROWS: [bar(xs[2 * i], xs[2 * i + 1], y - e, y + e) for i in range(5)]
    for x in (-w2 / 2 + .017, w2 / 2 - .017): cb(t, (x, 1.41, FACE + .010), (.045, y1 - y0, .036), .008)
    for y, o in ((2.00, 0), (2.045, .06)): cb(t, (0, y, (z0 + FACE) / 2 + .016), (W + o, .05, FACE - z0 + .05 + o * .7), .010)
    ch, bd = M["card"], M["photoBack"]
    for i, c in enumerate(CARDS):
        x, y, turned = c; q0, q1, v0, v1 = window(c); X0, X1, Y0, Y1 = x - CW / 2, x + CW / 2, y - CH / 2, y + CH / 2
        def face(xa, xb, ya, yb): uv = lambda px, py: card_uv(*(((px - X0) / U, (Y1 - py) / U) if not turned else (1000 - (px - X0) / U, (Y1 - py) / U))); dc.quad(ch, [(xa, ya, ZC), (xb, ya, ZC), (xb, yb, ZC), (xa, yb, ZC)], [uv(xa, ya), uv(xb, ya), uv(xb, yb), uv(xa, yb)], O3)
        face(X0, X1, Y0, v0); face(X0, X1, v1, Y1); face(X0, q0, v0, v1); face(q1, X1, v0, v1)
        for (cx, cy, sx, sy) in ((x, Y0 - .010, CW + .040, .020), (x, Y1 + .010, CW + .040, .020), (X0 - .0065, y, .013, CH), (X1 + .0065, y, .013, CH)): cb(t, (cx, cy, FACE + .008), (sx, sy, .028), .004)
        for (cx, cy, sx, sy) in ((x, Y0 + .0015, CW, .005), (x, Y1 - .0015, CW, .005), (X0 + .0015, y, .005, CH), (X1 - .0015, y, .005, CH)): cb(br, (cx, cy, ZC + .001), (sx, sy, .008), .0012)
        pic(bd, (q0 + q1) / 2, (v0 + v1) / 2, q1 - q0 + .004, v1 - v0 + .004, ZC - .0050)          # a pale backdrop behind each photo
        tx = 400 if not turned else 50
        for k in range(3):                       # the gaps between the ten steps of each rating
            for n in range(1, 10): a, b = X0 + (tx + n * 56 - 10) * U, X0 + (tx + n * 56) * U; yy = Y1 - (222 + k * 98 + 37) * U; pic(M["paper"], (a + b) / 2, yy, b - a, 24 * U, ZC + .0030)
    pw, ph = .72, .104; pic(M["card"], 0, 1.90, pw, ph, FACE + .0065, (0, 1 - (CARD_PX + 10 + 202) / 2048, 1400 / 2048, 1 - (CARD_PX + 10) / 2048)); cb(br, (0, 1.90, FACE + .001), (pw + .014, ph + .014, .010), .003)
    return M
def blank(c): m = dc.new()["card"]; q0, q1, v0, v1 = window(c); pic(m, (q0 + q1) / 2, (v0 + v1) / 2, q1 - q0 + .004, v1 - v0 + .004, ZC - .003, (1410 / 2048, 1 - (CARD_PX + 10 + 720) / 2048, (1410 + 560) / 2048, 1 - (CARD_PX + 10) / 2048)); return m
def photo(c): m = dc.new()["card"]; q0, q1, v0, v1 = window(c); g = (1 - (q1 - q0) / (v1 - v0)) / 2; pic(m, (q0 + q1) / 2, (v0 + v1) / 2, q1 - q0 + .001, v1 - v0 + .001, ZC - .0015, (g, 0, 1 - g, 1)); return m      # the middle of a square picture of the game: seen in game, those want v = 0 at the bottom, like every upright file
def star(r=27 * U):
    m = dc.new()["s"]; m.V += [((0, 0, 0), O3, (0, 0))] + [(((r if k % 2 == 0 else r * .41) * math.sin(-k * math.pi / 5), (r if k % 2 == 0 else r * .41) * math.cos(k * math.pi / 5), 0), O3, (0, 0)) for k in range(10)]; m.T += [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)]; return m
def square(): m = dc.new()["s"]; dc.quad(m, [(0, -.5, 0), (1, -.5, 0), (1, .5, 0), (0, .5, 0)], [(0, 0)] * 4, O3); return m      # one metre, from its left edge
SIDEBOARD_BOXES = [((0, .41, 0), (W + .06, .82, D + .05)), ((0, 1.445, (-D / 2 + FACE) / 2), (W + .02, 1.25, D / 2 + FACE + .02))]
def team_art():
    k = 2.048; im = Image.new("RGB", (2048, 2048), (243, 237, 222)); d = ImageDraw.Draw(im); g, gold, off = (24, 62, 42), (178, 134, 52), (214, 204, 182); R = lambda *q: [v * k for v in q]
    d.rectangle(R(0, 0, 1000, 92), fill=g); d.rectangle(R(0, 606, 1000, 642), fill=g); d.rectangle(R(30, 122, 368, 552), fill=(255, 255, 255), outline=(190, 180, 160), width=5); d.rectangle(R(400, 176, 960, 180), fill=gold)
    for j in range(3): [d.rounded_rectangle(R(400 + q * 56, 222 + j * 98 + 26, 446 + q * 56, 222 + j * 98 + 48), 14, fill=off) for q in range(10)]
    for q in range(5): cx, cy = 424 + q * 62, 556; d.polygon([v * k for z in range(10) for v in (cx + (27 if z % 2 == 0 else 11) * math.sin(z * math.pi / 5), cy - (27 if z % 2 == 0 else 11) * math.cos(z * math.pi / 5))], fill=off)
    Y = CARD_PX + 10; p = Image.new("RGB", (1400, 202)); a = np.linspace(0, 1, 202)[:, None, None]; p = Image.fromarray((np.array((206, 168, 92)) * (1.08 - .22 * a) * np.ones((1, 1400, 1))).clip(0, 255).astype("uint8")); q = ImageDraw.Draw(p); q.rectangle((16, 16, 1383, 185), outline=(92, 66, 24), width=6); q.text((700, 99), "OUR CONTRACT TEAM", font=ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", 94), fill=(52, 36, 14), anchor="mm"); im.paste(p, (0, Y))
    s = Image.new("RGB", (560, 720), (206, 214, 220)); q = ImageDraw.Draw(s); c = (150, 162, 172); q.ellipse((165, 130, 395, 430), fill=c); q.rectangle((232, 380, 328, 520), fill=c); q.rounded_rectangle((60, 490, 500, 900), 150, fill=c); im.paste(s, (1410, Y)); return im
