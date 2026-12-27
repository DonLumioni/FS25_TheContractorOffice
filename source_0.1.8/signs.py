"""0.1.7.0: proper printed door signs in place of the blocky ones, and one over the toilet room's door.
Arguments: repository folder, unpacked converted 0.1.6.0 mod folder (changed in place)."""
import math, os, re, sys
LIVE = open(os.path.dirname(os.path.abspath(__file__)) + "/live.py").read()
exec(LIVE[LIVE.index("import io, math"):LIVE.index("# ---------- weather pictures")].replace("__file__", "sys.argv[0]"))
exec(LIVE[LIVE.index("def disc("):LIVE.index("def pic(")]); exec(LIVE[LIVE.index("# ---------- items built from scratch"):LIVE.index("M = cb.trophies()")])
BOLD = lt.Font("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
PAL.update(plate=((238, 239, 236), 0, .3), ink=((14, 14, 15), 0, .45)); T_ = .012; BACK = -.015; FACE = BACK + T_ + .0006

def capsule(m, a, b, w, w2=None):
    r, r2 = w / 2, (w2 or w) / 2; t = math.atan2(b[1] - a[1], b[0] - a[0])
    poly(m, [(a[0] + r * math.cos(t + q), a[1] + r * math.sin(t + q)) for q in np.linspace(math.pi / 2, 3 * math.pi / 2, 14)] + [(b[0] + r2 * math.cos(t + q), b[1] + r2 * math.sin(t + q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 14)])
def border(m, w, h, r, t):
    def loop(w, h, r): return [(sx * (w / 2 - r) + r * math.cos(q), sy * (h / 2 - r) + r * math.sin(q)) for sx, sy, a in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for q in np.linspace(a, a + 1, 9) * math.pi / 2]
    o, i = loop(w, h, r), loop(w - 2 * t, h - 2 * t, max(r - t, .001)); n = len(o); b = len(m.V); m.V += [((*p, 0), (0, 0, 1), (0, 0)) for p in o + i]
    for k in range(n): j_ = (k + 1) % n; m.T += [(b + k, b + j_, b + n + j_), (b + k, b + n + j_, b + n + k)]
def plate(w, h, draw):
    """A flat sign centred at 0, 0 with its back at BACK."""
    M = dc.new(); dc.cbox(M["plate"], (0, 0, BACK + T_ / 2), (w, h, T_), .0022); s = min(w, h); q = M["ink"]; border(q, w - .07 * s, h - .07 * s, .035 * s, .011 * s); draw(q); fix(q)
    q.V = [((p[0], p[1], FACE), (0, 0, 1), (0, 0)) for p, n, u in q.V]; return M
def toilet(size):
    P = lambda x, y: ((x - 252) / 444 * size, (235 - y) / 444 * size); W = lambda w: w / 444 * size
    def draw(m):
        cap = lambda a, b, w, w2=None: capsule(m, P(*a), P(*b), W(w), W(w2 or w)); area = lambda *p: poly(m, [P(*q) for q in p])
        for x in (178, 345): disc(m, *P(x, 76), W(27), 48); area((x - 8, 98), (x + 8, 98), (x + 8, 110), (x - 8, 110))
        cap((149, 119), (208, 119), 27); cap((148, 119), (112, 192), 27); cap((209, 119), (240, 192), 27); area((142, 110), (215, 110), (203, 200), (154, 200)); cap((167, 196), (128, 310), 29); cap((190, 196), (228, 310), 29)
        cap((321, 119), (371, 119), 27); cap((319, 119), (288, 188), 26); cap((372, 119), (404, 188), 26); area((314, 110), (377, 110), (366, 176), (325, 176)); area((325, 175), (366, 175), (394, 243), (390, 249), (308, 249), (304, 243)); cap((348, 246), (348, 317), 34, 28)
        BOLD.text(m, "Toilet", *P(252, 419), 0, W(56))
    return plate(size, size, draw)
def words(text, h):
    c = h * .44; w = sum(BOLD.width(q) if q != " " else .38 for q in text) * c + h * .62; return plate(w, h, lambda m: BOLD.text(m, text, 0, -c * .5, 0, c)), w
def moved(M, dy, dz=0):
    for m in M.values(): m.V = [((p[0], p[1] + dy, p[2] + dz), n, u) for p, n, u in m.V]
    return M

if __name__ == "__main__":
    for key, M, w, h, y in [("signToilet", toilet(.40), .40, .40, 1.86)] + [(k, *words(t, h), h, y) for k, t, h, y in (("signOffice", "Office", .22, 1.91), ("signBriefing", "Briefing", .22, 1.91), ("signStaff", "Staff room", .22, 1.91), ("signContracting", "Contracting", .36, 2.19))]:
        write_item(key, moved(M, y), {}, [((0, y, BACK + T_ / 2), (w, h, T_))]); item_xml(key, "simplePlaceable", "", AREA); print(key, round(w, 2), "x", h)
    # the toilet room again from its own source, without the old sign, plus the new one over the door
    sys.path.insert(0, R); sys.modules.pop("build", None); import build as b
    p = open(R + "/proto.py").read(); g = dict(b=b, B=b.B, CYL=b.CYL, C=b.C, S=S.rstrip("/"), os=os, write=lambda f, t, nl=None: open(f, "w", encoding="utf-8").write(t), icon=lambda *a: None)
    room = p[p.index("W,D,H = 1.8"):p.index('placeable("toiletRoom"')]
    for x, y in (('fittings += b.move(b.sign("TOILET",2.16,.016),0,0,D/2+.02)\n', ""), (r"""         m.node("TransformGroup","lightTriggerPos",'translation="0 1 0"',[m.hidden("lightTrigger",[B("charcoal",0,-1,0,1.5,2,1.6,0)],TRIGGER)]),""" + "\n", ""), ("""         m.node("Light","lamp",'translation="0 2.25 0" '+LIGHT.format(4)), m.test_area()]""", "         m.test_area()]")): assert room.count(x) == 1, x; room = room.replace(x, y)
    room = room.replace("maps=m.save(", "maps=save(m,")
    def save(m, key, kids):
        q = moved(toilet(.27), 2.25, 1.0 - BACK - .001); vis = kids[0][3]
        for n in ("plate", "ink"): vis.append(m.shape("sign_" + n, m.add("sign_" + n, q[n].V, q[n].T, False), "sign_" + n))
        return m.save(key, kids)
    lin3 = lambda c: tuple(float(v) for v in lin(c).split()); b.C.update(sign_plate=lin3(PAL["plate"][0]), sign_ink=lin3(PAL["ink"][0])); g["save"] = save
    exec(p[p.index("GAME_TEX ="):p.index("def placeable(")] + p[p.index("TRIGGER="):p.index("def lights_xml")] + room, g)
    t = get("xml/toiletRoom.xml").replace("\r\n", "\n"); put("xml/toiletRoom.xml", re.sub(r"    <i3dMappings>.*</i3dMappings>", lambda _: "    <i3dMappings>\n" + "".join(f'        <i3dMapping id="{a}" node="{c}"/>\n' for a, c in g["maps"].items()) + "    </i3dMappings>", t, flags=re.S))
    swap("modDesc.xml", ("<version>0.1.6.0</version>", "<version>0.1.7.0</version>"))
    for k in ("signToilet", "signOffice", "signBriefing", "signStaff", "signContracting", "toiletRoom"):
        if os.path.exists(f"{HERE}/icon_{k}.png"): Image.open(f"{HERE}/icon_{k}.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/{k}.dds", pixel_format="DXT5")
