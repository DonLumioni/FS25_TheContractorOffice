"""0.1.7.0: the oval boardroom table laid out for a meeting. Arguments: repository folder, mod folder (changed in place)."""
import sys
SIGNS = open("signs.py").read(); exec(SIGNS[:SIGNS.index("def capsule(")]); exec(SIGNS[SIGNS.index("def moved("):SIGNS.index("if __name__")])
for line in LIVE.split("\n"):
    if line.startswith(("j = ", "face = ", "def on_mug", "def award_xml")): exec(line)
import office, meeting as mt
from PIL import ImageFont, ImageFilter
os.chdir(R + "/models_0.0.12"); HAND = lambda s: mt.font("hand", s); MARK = lambda s: mt.font("marker", s); HAND(20); fnt = lambda n, s: ImageFont.truetype(f"/usr/share/fonts/truetype/{n}.ttf", s)
SER = lambda s: fnt("liberation/LiberationSerif-Bold", s); SEP = lambda s: fnt("liberation/LiberationSerif-Regular", s); SAN = lambda s: fnt("liberation/LiberationSans-Bold", s); PLA = lambda s: fnt("liberation/LiberationSans-Regular", s)
def photo(n, w, h):
    q = read_dds(f"images/art/{n}.dds").resize((1500, 1014), Image.LANCZOS); k = max(w / 1500, h / 1014); q = q.resize((round(1500 * k) + 1, round(1014 * k) + 1), Image.LANCZOS); x, y = (q.width - w) // 2, (q.height - h) // 2; return q.crop((x, y, x + w, y + h))
def column(d, x, y, w, lines, text, size, fill=(40, 38, 36)):
    f = SEP(size); words_ = text.split(); i = 0
    for k in range(lines):
        row = []
        while d.textlength(" ".join(row + [words_[i % len(words_)]]), font=f) < w: row.append(words_[i % len(words_)]); i += 1
        gap = (w - sum(d.textlength(q, font=f) for q in row)) / max(len(row) - 1, 1); xx = x
        for q in row: d.text((xx, y + k * size * 1.16), q, font=f, fill=fill); xx += d.textlength(q, font=f) + gap
COPY = "Contractors across the county were out from first light this week as the dry spell held and the second cut came in ahead of time. Crews worked late with trailers running back to the clamp until dark, and most growers reported good yields and clean fields. Rain is expected later in the month, so every hour counts, said one farmer who has cut the same ground for forty years. Local yards say demand for baling and wrapping is well up on last season, with diaries now full and spare parts for older machines hard to find at short notice."
def newspaper():
    W, H = 1380, 1100; im = Image.new("RGB", (W, H), (226, 221, 208)); d = ImageDraw.Draw(im); K = (30, 28, 28)
    d.text((W / 2, 82), "The Farming Post", font=SER(132), fill=K, anchor="mm"); d.line([(40, 160), (W - 40, 160)], fill=K, width=4); d.text((50, 184), "NEWS FOR THE WORKING FARM", font=SAN(24), fill=K, anchor="lm"); d.text((W - 50, 184), "MARKETS  |  MACHINERY  |  WEATHER", font=SAN(24), fill=K, anchor="rm"); d.line([(40, 208), (W - 40, 208)], fill=K, width=2)
    d.text((44, 270), "Record silage harvest", font=SER(92), fill=K, anchor="lm"); d.text((44, 352), "as contractors work through the night", font=SEP(54), fill=K, anchor="lm")
    p = photo("silage", 820, 520).convert("L").convert("RGB"); p = Image.blend(p, photo("silage", 820, 520), .62); im.paste(p, (44, 400)); d.text((44, 942), "Second cut coming in ahead of the rain", font=PLA(26), fill=K, anchor="lm")
    for i in range(2): column(d, 890 + i * 226, 400, 210, 21, COPY[i * 97:] + " " + COPY, 25)
    for i in range(3): column(d, 44 + i * 276, 972, 262, 4, COPY[i * 60:], 25)
    d.rectangle([890, 1012, W - 44, 1080], outline=K, width=3); d.text((1112, 1046), "Diesel prices: page 4", font=SER(34), fill=K, anchor="mm"); return mt.grain(im, .09)
def cover(title, pic, bar, lines, ink):
    W, H = 780, 1060; im = photo(pic, W, H); d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, 190], fill=bar); s = 150
    while d.textlength(title, font=SAN(s)) > W - 60: s -= 2
    d.text((W / 2, 98), title, font=SAN(s), fill=ink, anchor="mm"); d.rectangle([0, H - 250, W, H], fill=(10, 14, 16, 165))
    for i, (t, z) in enumerate(zip(lines, (62, 38, 38))): d.text((36, H - 205 + (0, 78, 134)[i]), t, font=SAN(z), fill=(255, 255, 255) if i else (255, 214, 70), anchor="lm")
    return im
def spread():
    W, H = 1560, 1060; im = Image.new("RGB", (W, H), (240, 239, 234)); d = ImageDraw.Draw(im); im.paste(photo("harvest", 780, 560), (0, 0)); d.text((40, 640), "Ready for harvest?", font=SAN(74), fill=(30, 70, 44), anchor="lm")
    for i in range(3): column(d, 40 + i * 240, 710, 220, 10, COPY[i * 71:] + " " + COPY, 24)
    for i in range(3): column(d, 830 + i * 236, 60, 216, 17, COPY[i * 43:] + " " + COPY, 24)
    im.paste(photo("baler", 690, 400), (830, 560)); d.text((830, 995), "Ten checks before the baler leaves the yard", font=SAN(31), fill=(30, 70, 44), anchor="lm"); return im
def todo():
    W, H = 760, 1070; im = Image.new("RGB", (W, H), (250, 243, 176)); d = ImageDraw.Draw(im); d.text((W / 2, 92), "TO DO", font=MARK(104), fill=(28, 32, 60), anchor="mm"); B_ = (28, 40, 104)
    for y in range(210, H, 86): d.line([(0, y), (W, y)], fill=(170, 190, 214), width=2)
    d.line([(96, 0), (96, H)], fill=(222, 120, 116), width=2)
    for i, (t, done) in enumerate((("Order net wrap + twine", 1), ("Grease the baler", 1), ("Book trailer brake test", 0), ("Quote for 40 acres silage", 0), ("Send this month's invoices", 0), ("Fix yard gate", 1), ("Ring about new tyres", 0), ("Fuel delivery Thursday", 0), ("Biscuits!!", 0))):
        y = 168 + 43 + i * 86 - 8; d.rectangle([32, y - 22, 72, y + 18], outline=B_, width=5); d.text((116, y), t, font=HAND(68), fill=B_, anchor="lm")
        if done: d.line([(34, y - 6), (50, y + 14), (88, y - 40)], fill=(190, 40, 34), width=8); d.line([(112, y + 2), (116 + d.textlength(t, font=HAND(68)), y - 4)], fill=B_, width=5)
    return mt.grain(im, .03)
def report():
    W, H = 1000, 1410; im = Image.new("RGB", (W, H), (244, 243, 238)); d = ImageDraw.Draw(im); G = (30, 34, 40); P_ = (26, 44, 120)
    d.rectangle([40, 250, W - 40, 330], fill=(34, 70, 48)); d.text((W / 2, 291), "MECHANIC'S REPORT", font=SAN(52), fill=(255, 255, 255), anchor="mm")
    for i, (a, b_, c, e) in enumerate((("Machine", "Main tractor", "Hours", "4,812"), ("Job no.", "0147", "Mechanic", "Dave"))):
        y = 385 + i * 70; d.text((50, y), a, font=SAN(30), fill=G, anchor="lm"); d.text((200, y - 4), b_, font=HAND(58), fill=P_, anchor="lm"); d.text((560, y), c, font=SAN(30), fill=G, anchor="lm"); d.text((720, y - 4), e, font=HAND(58), fill=P_, anchor="lm"); d.line([(190, y + 26), (530, y + 26)], fill=(150, 150, 150), width=2); d.line([(710, y + 26), (W - 50, y + 26)], fill=(150, 150, 150), width=2)
    for x, t in ((50, "CHECK"), (480, "OK"), (570, "FIX"), (680, "NOTES")): d.text((x, 530), t, font=SAN(28), fill=G, anchor="lm")
    for i, (t, ok, n) in enumerate((("Engine oil and filter", 1, "changed"), ("Air filter", 1, "blown out"), ("Coolant", 1, ""), ("Brakes", 1, ""), ("Hydraulics", 0, "hose weeping"), ("PTO and guards", 1, "greased"), ("Tyres", 0, "rear left worn"), ("Lights and beacon", 0, "beacon bulb"))):
        y = 588 + i * 62; d.rectangle([42, y - 30, W - 42, y + 32], outline=(170, 172, 172), width=2, fill=(236, 238, 234) if i % 2 else None); d.text((56, y), t, font=PLA(33), fill=G, anchor="lm")
        for x in (482, 576): d.rectangle([x, y - 18, x + 36, y + 18], outline=G, width=3)
        x = 482 if ok else 576; d.line([(x + 4, y), (x + 16, y + 14), (x + 44, y - 28)], fill=P_, width=7); d.text((684, y - 3), n, font=HAND(50), fill=P_, anchor="lm")
    d.text((50, 1120), "Work needed", font=SAN(30), fill=G, anchor="lm")
    for i, t in enumerate(("New hydraulic hose before next job.", "Two rear tyres, order this week.")): y = 1175 + i * 66; d.text((56, y), t, font=HAND(60), fill=P_, anchor="lm"); d.line([(50, y + 30), (W - 50, y + 30)], fill=(150, 150, 150), width=2)
    d.text((50, 1345), "Signed", font=SAN(30), fill=G, anchor="lm"); d.text((190, 1335), "D. Miller", font=HAND(76), fill=P_, anchor="lm")
    sm = Image.new("L", (W, H), 0); q = ImageDraw.Draw(sm); q.ellipse([850, 1210, 930, 1320], fill=110); q.ellipse([100, 1060, 150, 1130], fill=70); sm = sm.filter(ImageFilter.GaussianBlur(9)); st = np.asarray(sm) * (0.55 + .45 * np.sin(np.hypot(*np.mgrid[0:H, 0:W] - np.array([1262, 885])[:, None, None]) * .75)); im.paste((58, 48, 40), (0, 0), Image.fromarray(np.clip(st, 0, 255).astype(np.uint8))); return mt.grain(im, .03)
ART = {"newspaper": newspaper(), "magTractor": cover("Tractor & Field", "cultivator", (150, 24, 28), ("Autumn cultivation", "Six tines on test", "Buying used: what to look for"), (255, 255, 255)), "magHarvest": cover("HARVEST", "lexion", (236, 176, 30), ("Combine special", "Grain drying costs explained", "Keep your crew fed"), (24, 24, 24)), "magOpen": spread(), "todo": todo(), "report": report()}
os.chdir(HERE)
for n, im in ART.items(): save_dds(im.resize((1024, 1024) if n != "todo" else (512, 512), Image.LANCZOS), f"images/art/t_{n}.dds"); os.makedirs("tex", exist_ok=True); im.resize((1024, 1024), Image.LANCZOS).save(f"tex/t_{n}.png")

# ---------- laid flat on the table: x across, z towards you, turned by a in degrees about the middle ----------
TOP = .7522
def spot(x, z, a, y=TOP): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return lambda u, h, v: (x + c * u + s * v, y + h, z - s * u + c * v)
def lay(m, P, U, at):
    """A sheet given as rows of (across, height, down), seen from above."""
    P = np.array([[at(*p) for p in r] for r in P]); m.grid(P, U, flip=dc.normals_grid(P)[len(P) // 2, len(P[0]) // 2][1] < 0)
def slab(m, at, w, d, y0, y1, r=.0004):
    q = dc.new()["q"]; dc.cbox(q, (0, (y0 + y1) / 2, 0), (w, y1 - y0, d), r); b = len(m.V); o = np.array(at(0, 0, 0)); m.V += [(at(*p), tuple(np.array(at(*n)) - o), u) for p, n, u in q.V]; m.T += [tuple(b + i for i in t) for t in q.T]
def block(m, at, w, d, y0, y1, r=.0004, drop=.0026):
    """A slab under a printed page. Its top is sunk, or the page and the top would flicker in the game."""
    b, k = len(m.V), len(m.T); slab(m, at, w, d, y0, y1, r); up = at(0, y1, 0)[1]
    m.T[k:] = [t for t in m.T[k:] if min(m.V[i][0][1] for i in t) < up - r - 1e-6]
    used = sorted({i for t in m.T[k:] for i in t}); new = {i: b + j for j, i in enumerate(used)}; m.V[b:] = [m.V[i] for i in used]; m.T[k:] = [tuple(new[i] for i in t) for t in m.T[k:]]
    dc.quad(m, [at(-w / 2, y1 - drop, d / 2), at(w / 2, y1 - drop, d / 2), at(w / 2, y1 - drop, -d / 2), at(-w / 2, y1 - drop, -d / 2)], [(0, 0)] * 4, (0, 1, 0))
def sheet(M, pic, at, w, d, y, curl=.0, corner=(1, 1), n=14, wave=.0):
    """A printed page with one corner lifting, white underneath."""
    us = np.linspace(0, 1, n); f = lambda u, v: y + curl * max(0, (u if corner[0] > 0 else 1 - u) + (v if corner[1] > 0 else 1 - v) - 1.45) ** 2 / .3 + wave * math.sin(u * 5 + v * 3) ** 2
    P = [[((u - .5) * w, f(u, v), (v - .5) * d) for u in us] for v in us]; lay(M[pic], P, [[(u, v) for u in us] for v in us], at)
    if curl: b = M["page"]; q = dc.new()["q"]; lay(q, [[(p[0], p[1] - .0003, p[2]) for p in r] for r in P], [[(u, v) for u in us] for v in us], at); k = len(b.V); b.V += [(p, tuple(-c for c in n_), u) for p, n_, u in q.V]; b.T += [(k + a, k + c, k + b_) for a, b_, c in q.T]
def coaster(M, x, z, a, y=TOP):
    at = spot(x, z, a, y); r = .012; h = .050 - r; P = [(sx * h + r * math.cos(t), sz * h + r * math.sin(t)) for sx, sz, k in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (np.linspace(k, k + 1, 6) * math.pi / 2)]
    for m, y0, y1 in ((M["cork"], 0, .0025), (M["coaster"], .0025, .0048)):
        q = P + P[:1]; lay_ = [[at(u, yy, v) for u, v in q] for yy in (y0, y1)]; m.grid(np.array(lay_), [[(0, 0)] * len(q)] * 2, flip=np.dot(dc.normals_grid(np.array(lay_))[0, 3], np.array(at(q[3][0], 0, q[3][1])) - np.array(at(0, 0, 0))) < 0)
        b = len(m.V); m.V += [(at(0, y1, 0), (0, 1, 0), (0, 0))] + [(at(u, y1, v), (0, 1, 0), (0, 0)) for u, v in P]; m.T += [(b, b + 1 + (i + 1) % len(P), b + 1 + i) for i in range(len(P))]
def pen(M, x, z, a, c):
    at = spot(x, z, a); y = .0048; dc.tube(M[c], [at(-.055, y, 0), at(.058, y, 0)], .0045, k=12); dc.tube(M["alu"], [at(.058, y, 0), at(.066, y - .001, 0)], .0030, k=10); dc.tube(M["ink"], [at(.066, y - .001, 0), at(.0735, y - .002, 0)], .0010, k=8); dc.tube(M["alu"], [at(-.055, y, 0), at(-.061, y, 0)], .0036, k=10); dc.tube(M["alu"], [at(-.052, y + .0055, 0), at(-.012, y + .0055, 0)], .0011, k=6)
MUGS_ = [(-1.38, .30, 25, 150, 1), (-.80, -.55, -12, 170, 2), (1.02, .56, 8, 15, 3), (1.62, -.18, -20, -30, 4)]; SPARE = (.70, -.57, 14)   # x, z, coaster angle, logo faces, handle
MAP = .80; MAPY = .0038; REPORT = (1.02, 0.03, -9); LOOK = []
def clip(M, at, w, d):
    slab(M["board"], at, w, d, 0, .0032, .0008); slab(M["alu"], at_ := (lambda u, h, v: at(u, h, v - d / 2 + .016)), .105, .022, .0040, .0080, .001); dc.tube(M["alu"], [at_(-.05, .0085, -.006), at_(.05, .0085, -.006)], .0032, k=10)
def props():
    M = dc.new()
    q = MAP + .05; slab(M["page"], spot(0, 0, 0), q, q, 0, MAPY - .0017, .0003)
    for x, z, a, face_, _ in MUGS_: coaster(M, x, z, a); cb.mug(M, x, TOP + .0048, z, math.radians(face_ + 0))
    coaster(M, *SPARE)
    at = spot(-.80, .12, 17); slab(M["news"], at, .388, .306, 0, .0075, .003); block(M["news"], spot(-.797, .124, 16.2), .386, .309, .0072, .0098, .0012, .0014); sheet(M, "newspaper", spot(-.80, .12, 17), .384, .304, .0102, .010, (1, 1), wave=.0008)
    at = spot(-1.52, -.20, -24); block(M["page"], at, .206, .282, 0, .0040); sheet(M, "magHarvest", at, .210, .286, .0043)
    at = spot(-1.42, -.10, 9, TOP + .0052); block(M["page"], at, .206, .282, 0, .0040); sheet(M, "magTractor", at, .210, .286, .0043, .012, (-1, 1))
    at = spot(.12, .62, -5, TOP + .0034); us = np.linspace(-1, 1, 33); arch = lambda u: .0008 + .0125 * (abs(u) ** .45) * (1 - abs(u)) ** .55 * 1.6 + .0012                                    # open magazine
    P = [[(u * .205, arch(u), v) for u in us] for v in (-.142, 0, .142)]; lay(M["magOpen"], P, [[((u + 1) / 2, v) for u in us] for v in (0, .5, 1)], at)
    for v, s in ((-.142, -1), (.142, 1)):
        E = [[(u * .205, y_ * arch(u), v) for u in us] for y_ in (-.0034 / .0145, 1)]; G_ = np.array([[at(*p) for p in r] for r in E]); o = np.array(at(0, 0, s)) - np.array(at(0, 0, 0)); M["page"].grid(G_, [[(0, 0)] * 33] * 2, flip=np.dot(dc.normals_grid(G_)[0, 8], o) < 0)
    at = spot(.60, .22, 12, TOP); block(M["page"], at, .148, .210, 0, .0085); sheet(M, "todo", at, .148, .210, .0088, .010, (1, 1)); slab(M["binding"], (lambda u, h, v: at(u, h, v - .101)), .149, .011, 0, .0108, .0006)
    at = spot(*REPORT); clip(M, at, .235, .330); sheet(M, "report", (lambda u, h, v: at(u, h, v + .008)), .210, .296, .0050)
    pen(M, .735, .20, 68, "ink"); pen(M, 1.19, .06, 100, "penBlue"); return M

if __name__ == "__main__":
    PAL.update(page=((236, 234, 226), 0, .7), news=((206, 201, 188), 0, .8), cork=((150, 104, 62), 0, .8), coaster=((30, 34, 32), 0, .35), board=((116, 78, 46), 0, .5), penBlue=((20, 54, 140), 0, .25), binding=((40, 60, 120), 0, .4), brass=((184, 146, 74), 1, .28))
    T0, boxes = office.boardroom(); M = dc.new(); M["timber"] = T0["timber"]; M["brass"] = T0["brass"]
    for n, q in props().items(): M[n] = q
    # the map lies in the middle; its picture is the running game's own map
    h = MAP / 2; y = TOP + MAPY; dc.quad(M["map"], [(-h, y, h), (h, y, h), (h, y, -h), (-h, y, -h)], [(.25, .25), (.75, .25), (.75, .75), (.25, .75)], (0, 1, 0))
    for t in (-1, 1):
        for a, b in (((t * h / 3, 0), (.0012, q := MAP + .05)), ((0, t * h / 3), (MAP + .05, .0012))): slab(M["crease"], spot(a[0], a[1], 0), b[0], b[1], MAPY + .0002, MAPY + .0008, .00005)
    PAL["crease"] = ((176, 172, 158), 0, .8); key = "tableBoardroomSet"
    pics = {n: f"../images/art/t_{n}.dds" for n in ART}; pics["map"] = "../images/mapPlaceholder.dds"
    order = write_item(key, M, {"timber": "../images/colour/officeTimber_2.dds"}, [((x, y + b / 2, z), (a, b, c)) for x, y, z, a, b, c in boxes], pics)
    flat = lambda x, z, a, s, up: "".join(face(n, w_, (x, up, z), (-90, a, 0), (s, s, 1)) for n, w_ in (("generic", "generic"), ("logo", "player")))
    at = spot(*REPORT); lx, _, lz = at(0, 0, -.148 + .008 + .020); fx, _, fz = at(0, 0, -.148 + .008 + .0415); paper = TOP + .0050 + .0014
    faces_ = "".join(on_mug((x, TOP + .0048, z), (a_, a_ + 180)) for x, z, _, a_, _ in MUGS_) + flat(SPARE[0], SPARE[1], SPARE[2], .078, TOP + .0063) + flat(lx, lz, REPORT[2], .028, paper)
    put(f"xml/{key}.xml", get("xml/tableBoardroom.xml")); t = get(f"xml/{key}.xml")
    for a, b in (("<name>Oval boardroom table</name>", "<name>Oval boardroom table, in use</name>"), ("images/tableBoardroom.dds", f"images/{key}.dds"), ("i3d/tableBoardroom.i3d", f"i3d/{key}.i3d"), ("<price>2400</price>", "<price>2600</price>")): assert t.count(a) == 1, a; t = t.replace(a, b)
    put(f"xml/{key}.xml", t)
    item_xml(key, "officeTableSet", f'    <officeMap node="mapFace"/>\n    <officeLand root="itemRoot" board="{MAP}" height="{TOP + MAPY + .0018:.4f}" flat="true"/>\n' + logo(faces_) + award_xml((fx, paper, fz), (-90, REPORT[2], 0), [("{firm}", -.004, .0095, .19, 0)]), AREA + [("timber", f"0>0|{order.index('timber')}"), ("mapFace", f"0>0|{order.index('map')}")])
    put("scripts/PlaceableOfficeLogo.lua", open("PlaceableOfficeLogo.lua").read()); old = get("scripts/PlaceableOfficeAward.lua"); a = old.index("PlaceableOfficeAward.LETTERS = {\n") + len("PlaceableOfficeAward.LETTERS = {\n")
    put("scripts/PlaceableOfficeAward.lua", open("PlaceableOfficeAward.lua", encoding="utf-8").read().replace("--LETTERS--", old[a:old.index("\n}", a)]))
    swap("modDesc.xml", ("    </placeableTypes>", '        <type name="officeTableSet" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">' + "".join(f'<specialization name="{n}"/>' for n in ("placement", "officeColour", "officeMap", "officeLand", "officeLogo", "officeAward")) + "</type>\n    </placeableTypes>"),
         ('        <storeItem xmlFilename="xml/tableBoardroom.xml"/>\n', f'        <storeItem xmlFilename="xml/tableBoardroom.xml"/>\n        <storeItem xmlFilename="xml/{key}.xml"/>\n'))
    if os.path.exists(f"icon_{key}.png"): Image.open(f"icon_{key}.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/{key}.dds", pixel_format="DXT5")
    print({n: len(q.T) for n, q in M.items()}, sum(len(q.T) for q in M.values()))
