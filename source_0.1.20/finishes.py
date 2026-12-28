"""The outside wall finishes: 1 m squares that repeat, each with its own bumps. all_() gives (picture, bumps) for each, in the order of WALLS in buildings.py."""
import sys; import numpy as np; from PIL import Image, ImageEnhance
sys.path[:0] = ["/home/user/donlumioni/fs25_thecontractoroffice/models_0.0.12", "/home/user/donlumioni/fs25_thecontractoroffice"]; N = 2048; Q = N / 1024   # Q: sizes below are for a picture of 1024
def noise(r, w, h=None):
    """Soft spots, w by h of them, that run on across the edges."""
    h = h or w; a = r.random((h, w)); a = np.pad(a, 2, mode="wrap"); u = Image.fromarray((a * 255).astype("uint8")); sx, sy = N / w, N / h
    return np.asarray(u.resize((N, N), Image.BICUBIC, box=(2, 2, w + 2, h + 2)), float) / 255 - .5
def bumps(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; gx, gy = gx * Q, gy * Q; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype("uint8"))
im = lambda a: Image.fromarray(a.clip(0, 255).astype("uint8"))
def boards(colours, strength, seed):
    """Seven boards to the metre, each lapped over the one below: out at its bottom edge, with a shadow under it."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N].astype(float); rows = 7; e = N / rows; row = np.floor(y / e).astype(int); f = (y % e) / e; out = np.zeros((N, N, 3)); H = np.zeros((N, N))
    grain = noise(r, 5, 512) * .55 + noise(r, 11, 256) * .30 + noise(r, 3, 128) * .30 + noise(r, 14, 1024) * .28
    for i in range(rows):
        m = row == i; g = np.roll(grain, int(r.integers(N)), 1); wave = np.sin((f * 5 + np.roll(noise(r, 4, 7), int(r.integers(N)), 1) * 2.2) * 2 * np.pi) * .10; t = g + wave; c = np.array(colours[i % len(colours)], float) * r.uniform(.92, 1.08); q = c * (1 + strength * t)[:, :, None]
        for _ in range(2):                       # knots
            cx, cy = r.uniform(.1, .9) * N, (i + r.uniform(.3, .7)) * e; d = np.hypot((x - cx) / 1.5, y - cy); q *= (1 - .55 * np.exp(-(d / 7 / Q) ** 2) - .16 * np.exp(-((d - 13 * Q) / 5 / Q) ** 2))[:, :, None]
        out[m] = q[m]; H[m] = (f * 5 + t * .9)[m]
    gap = np.exp(-((f - .012) / .022) ** 2); out *= (1 - .78 * gap - .10 * np.exp(-f / .10))[:, :, None]; H -= gap * 4; return im(out), bumps(H, .45)
def render(c, seed):
    r = np.random.default_rng(seed); fine = noise(r, 420) * .6 + noise(r, 200) * .5 + noise(r, 90) * .25 + noise(r, 900) * .35; return im(np.array(c, float) * (1 + .10 * fine + .035 * noise(r, 12) + .03 * noise(r, 5))[:, :, None]), bumps(fine * 1.6, .55)
def stone(seed):
    """Random walling in courses of different heights."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N].astype(float); wx, wy = (x + noise(r, 22) * 16 * Q) % N, (y + noise(r, 22) * 14 * Q) % N; out = np.zeros((N, N, 3)); H = np.zeros((N, N)); edge = np.zeros((N, N)); base = [(170, 158, 134), (154, 146, 130), (184, 170, 140), (142, 138, 128), (176, 154, 118), (160, 152, 142)]; ys = np.array(np.cumsum([0, 150, 118, 176, 130, 160, 120, 170])) * Q
    for i in range(7):
        w = r.uniform(.6, 1.5, int(r.integers(4, 6))); xs = np.r_[0, np.cumsum(w / w.sum() * N)]; o = r.uniform(0, N); qx = (wx + o) % N
        for a, b in zip(xs, xs[1:]):
            m = (wy >= ys[i]) & (wy < ys[i + 1]) & (qx >= a) & (qx < b); d = np.minimum(np.minimum(qx - a, b - qx), np.minimum(wy - ys[i], ys[i + 1] - wy)); out[m] = np.array(base[r.integers(6)], float) * r.uniform(.86, 1.12); edge[m] = d[m]; H[m] = r.uniform(-1, 1)
    f = np.clip((edge / Q - 7) / 12, 0, 1); f = f * f * (3 - 2 * f); s = noise(r, 60) * .5 + noise(r, 240) * .45 + noise(r, 16) * .4 + noise(r, 600) * .3; out = out * (1 + .38 * s)[:, :, None]; mortar = np.array((182, 174, 156), float) * (1 + .16 * noise(r, 300))[:, :, None]; f3 = f[:, :, None]
    return im(mortar * (1 - f3) + out * f3), bumps(f * (7 + H) + s * 4 * f + noise(r, 256) * .8, .42)
def bricks():
    """The brick wall of the models, drawn at this size: its few sizes in dots are doubled."""
    import inspect, walls; t = inspect.getsource(walls.brick_maps)
    for a, b_ in (("N=1024", f"N={N}"), ("noise(64)*7", f"noise(64)*{7 * Q}"), ("noise(64)*6", f"noise(64)*{6 * Q}"), ("(edge-4)/4", f"(edge/{Q}-4)/4"), (".55; gy", f"{.55 * Q}; gy"), ("height,1,0))*.55", f"height,1,0))*{.55 * Q}")): assert t.count(a) == 1, a; t = t.replace(a, b_)
    g = dict(vars(walls)); exec(t, g); return g["brick_maps"]()
def all_():
    import walls; b, bn = bricks(); red = ImageEnhance.Brightness(ImageEnhance.Color(b).enhance(.78)).enhance(.86); a = np.asarray(b, float); l = a.mean(2, keepdims=True); mortar = np.clip((a[:, :, 2:3] / (a[:, :, 0:1] + 1) - .62) * 6, 0, 1)
    buff = np.array((205, 172, 122)) * (.45 + .60 * l / 100) * .93; buff = buff * (1 - mortar) + a * .92 * mortar
    return [(red, bn), (im(buff), bn), boards([(196, 134, 78), (184, 120, 68), (204, 146, 90), (190, 128, 76), (178, 114, 62)], .42, 5), boards([(47, 46, 45), (41, 40, 40), (52, 51, 49)], .50, 9), render((232, 230, 222), 3), render((222, 206, 170), 4), stone(12)]
if __name__ == "__main__":
    s = Image.new("RGB", (4 * 420, 2 * 420))
    for i, (a, n) in enumerate(all_()): t = Image.new("RGB", (2 * N, 2 * N)); [t.paste(a.convert("RGB"), (x, y)) for x in (0, N) for y in (0, N)]; s.paste(t.resize((410, 410), Image.LANCZOS), (i % 4 * 420, i // 4 * 420))
    s.save(sys.argv[1])
