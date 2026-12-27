"""0.1.9.8: the trophy cabinet one shelf taller, with the toys turned and four new ones. Run by boards.py, with its helpers."""
import inspect, machines as mc
PAL.update(mc.PAL); UPPER = 1.863   # top of the new shelf
def tractors_and_machines(M):
    """Puts the toys on the two upper shelves, each as large as its place allows."""
    common = {"silver": "tLamp", "lamp": "tLamp"}; green = {"green": "tGreen", "yellow": "tYellow", "gloss": "black", "lens": "glass", "screen": "black", "silver": "tLamp", "lamp": "tLamp"}
    def put_toy(build, names, detail, x, shelf, room, turn):
        T = cb.lite(build, detail); P = np.array([v[0] for m in T.values() for v in m.V]); c, s = math.cos(turn), math.sin(turn); X, Z = P[:, 0] * c + P[:, 2] * s, P[:, 2] * c - P[:, 0] * s
        k = min(room / np.ptp(X), .285 / np.ptp(Z), .205 / P[:, 1].max()); dx, dz = (X.max() + X.min()) / 2 * k, (Z.max() + Z.min()) / 2 * k; N = dc.new()
        for n, m in T.items():
            if m.T: q = N[names.get(n, n)]; b = len(q.V); q.V += m.V; q.T += [tuple(b + i for i in t) for t in m.T]
        dc.place(M, N, np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) * k, (x - dx, shelf, -.020 - dz)); q = np.array([v[0] for m in N.values() for v in m.V]); TOYS_AT.append((build.__name__, round(k, 4), x, round(np.ptp(X) * k, 3), round(np.ptp(Z) * k, 3), round(P[:, 1].max() * k, 3), sum(len(m.T) for m in T.values())))
    m_ = lambda k: mc.TOYS[k]
    put_toy(tr.tractor, dict(common, green="tOrange", rim="black"), .5, -.375, cb.SH3, .300, math.pi + .16); put_toy(rp.tractor, green, .42, -.03, cb.SH3, .30, -math.pi / 2); put_toy(*m_("forager"), .38, .335, cb.SH3, .400, -.40)
    put_toy(*m_("baler"), .38, -.380, UPPER, .325, math.pi + .48); put_toy(*m_("combine"), .38, .0, UPPER, .385, -.40); put_toy(*m_("seeder"), .34, .385, UPPER, .315, -.30)
TOYS_AT = []
t = inspect.getsource(cb.trophies); a = t.index("    # top shelf: three toys"); b = t.index("    return M", a); t = t[:a] + "    tractors_and_machines(M)\n" + t[b:]
UP2 = UPPER - cb.SH3
for x, y in (("(x, 1.36, -.15), (.04, 1.08, .07)", f"(x, {1.36 + UP2 / 2}, -.15), (.04, {1.08 + UP2}, .07)"), ("(x, 1.36, .13), (.04, 1.08, .04)", f"(x, {1.36 + UP2 / 2}, .13), (.04, {1.08 + UP2}, .04)"), ("(0, 1.36, -.185), (W - .07, 1.08, .012)", f"(0, {1.36 + UP2 / 2}, -.185), (W - .07, {1.08 + UP2}, .012)"), ("for y in (1.25, 1.60):", f"for y in (1.25, 1.60, {UPPER - .013}):"), ("((1.92, 0), (1.96, .05))", f"(({1.92 + UP2}, 0), ({1.96 + UP2}, .05))")): assert t.count(x) == 1, x; t = t.replace(x, y)
space = dict(vars(cb), tractors_and_machines=tractors_and_machines); exec(t, space); CABINET = space["trophies"](); print(*TOYS_AT, sep="\n"); print("triangles", sum(len(m.T) for m in CABINET.values()))
high = 1.99 + UP2; order = write_item("trophies", CABINET, {"timber": "../images/colour/officeTimber_2.dds"}, [((0, high / 2, 0), (1.25, high, .44))])
x = get("xml/trophies.xml")
for n, part in (("timber", "timber"), ("gold", "gilt")): x, c = re.subn(rf'(<i3dMapping id="{n}" node=")[^"]*"', rf'\g<1>0>0|{order.index(part)}"', x); assert c == 1
put("xml/trophies.xml", x); p = f"{HERE}/icon_trophies.png"
if os.path.exists(p): Image.open(p).convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/trophies.dds", pixel_format="DXT5")
swap("modDesc.xml", ("<version>0.1.9.7</version>", "<version>0.1.9.9</version>"))
