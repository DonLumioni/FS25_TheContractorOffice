"""0.1.9.7: the computer desk, the finance desk, changing television pictures and the fancier plaque. Run by boards.py, with its helpers."""
import json, shutil, tempfile
import walls as wd, rest
PAL.update(alu=((150, 154, 158), .9, .35), key=((58, 60, 64), 0, .6), white=((226, 226, 222), 0, .5), paper=((240, 239, 232), 0, .9), beige=((40, 42, 45), 0, .5), legs=((34, 36, 39), 0, .5), cable=((14, 14, 15), 0, .6), blueCable=((26, 66, 150), 0, .5), folder=((150, 34, 30), 0, .6))
def backdrop(name, top, bottom, line, panels=None):
    """A screen's picture: a header bar, then stripes for a list or boxes for figures. Boxes are x0, x1, y0, y1 in parts from the middle."""
    bg = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(bg)
    for y in range(1024): k = y / 1023; d.line([(0, y), (1023, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bottom)))
    d.rectangle([0, 0, 1023, 124], fill=tuple(v // 2 for v in top)); d.rectangle([0, 122, 1023, 127], fill=line); dark = tuple(int(v * .78) for v in (np.array(top) + bottom) / 2)
    if panels:
        for x0, x1, y0, y1 in panels: d.rectangle([1024 * (.5 + x0), 1024 * (.5 - y1), 1024 * (.5 + x1), 1024 * (.5 - y0)], fill=dark)
    else:
        for i in range(1, 11, 2): y = 1024 * (.5 - .340 + i * .0735); d.rectangle([14, y - 37, 1009, y + 37], fill=dark)
        d.rectangle([0, 936, 1023, 939], fill=line)
    save_dds(bg, f"images/art/{name}.dds"); bg.save(f"{HERE}/{name}.png")
backdrop("s_jobs", (26, 66, 44), (12, 32, 22), (222, 170, 60)); backdrop("s_overheads", (62, 44, 84), (28, 20, 40), (222, 170, 60))
backdrop("s_finances", (22, 66, 74), (10, 30, 36), (222, 170, 60), [(-.486, .486, .015, .358), (-.486, -.008, -.485, -.003), (.008, .486, -.485, -.003)])

DESK = .75; MW, MH = .70, .4375; MY = DESK + .335
def monitor(M, art, x, z, turn):
    """A 32 inch monitor on its stand; returns the middle of its face and a function for points on it."""
    m = dc.new(); a = math.radians(turn); R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); at = lambda *p: tuple(R_ @ np.array(p) + (x, 0, z))
    dc.cbox(m["black"], (0, MY, 0), (MW + .022, MH + .030, .024), .006); dc.cbox(m["black"], (0, MY, -.022), (MW * .62, MH * .62, .026), .010)
    dc.quad(m[art], SQ(MW, MH, .0126, 0, MY), UV, (0, 0, 1)); dc.cbox(m["alu"], (0, MY - MH / 2 - .0085, .0125), (.05, .005, .002), .0006)
    dc.cbox(m["alu"], (0, DESK + .13, -.058), (.055, .25, .016), .005); dc.cbox(m["alu"], (0, MY - .03, -.044), (.10, .10, .024), .006); dc.cbox(m["alu"], (0, DESK + .007, -.03), (.27, .013, .19), .006)
    dc.place(M, m, R_, (x, 0, z)); return at(0, MY, .0138), at
def keys(M, x, z): t = dc.new(); rest.keyboard(t, 0, 0); dc.place(M, t, np.eye(3), (x, DESK, z))
def mouse(M, x, z):
    dc.cbox(M["legs"], (x, DESK + .0015, z), (.22, .003, .19), .001); t = dc.new(); rest.shell(t["black"], 0, 0, ((.029, .047, 0), (.032, .051, .010), (.027, .045, .026), (.012, .022, .034), (.001, .001, .035))); dc.place(M, t, np.eye(3), (x, DESK + .003, z))
def cable(M, pts, mat="cable", r=.0032): dc.tube(M[mat], rp.bez(pts, 5), r, k=7)
def drawers(M, x, w, z, d):
    t = M["timber"]; wd.wood(t, (x, .36, z), (w, .70, d), .005)
    for i, (y, h) in enumerate(((.60, .17), (.41, .17), (.17, .27))): wd.wood(t, (x, y, z + d / 2 + .008), (w - .03, h, .018), .004); dc.cbox(M["alu"], (x, y + h / 2 - .045, z + d / 2 + .026), (.16, .012, .012), .003); [dc.cbox(M["alu"], (x + s * .07, y + h / 2 - .045, z + d / 2 + .019), (.010, .010, .014), .002) for s in (-1, 1)]
def paper(M, x, z, turn, w=.21, d=.297, n=3):
    for i in range(n): t = dc.new(); dc.cbox(t["paper"], (0, .0008, 0), (w, .0012, d), .0002); a = math.radians(turn + i * 3 - 3); dc.place(M, t, [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], (x + i * .004, DESK + .0002 + i * .0016, z))
def phone(M, x, z):
    b = M["black"]; dc.cbox(b, (x, DESK + .022, z), (.17, .040, .19), .012); dc.cbox(M["legs"], (x - .055, DESK + .056, z), (.045, .030, .20), .012); dc.cbox(M["alu"], (x + .030, DESK + .043, z - .055), (.085, .003, .045), .001)
    for i in range(12): dc.cbox(M["key"], (x + .004 + (i % 3) * .026, DESK + .044, z - .008 + (i // 3) * .022), (.018, .006, .014), .002)

def computer_desk():
    M = dc.new(); t = M["timber"]; W, D = 2.60, .90
    wd.wood(t, (0, DESK - .018, 0), (W, .036, D), .007)
    for s in (-1, 1): wd.wood(t, (s * (W / 2 - .03), .357, 0), (.036, .714, D - .06), .004); dc.cbox(M["legs"], (s * (W / 2 - .03), .012, 0), (.05, .024, D - .02), .005)
    wd.wood(t, (0, .47, -D / 2 + .06), (W - .10, .48, .020), .003); drawers(M, W / 2 - .29, .44, .02, .74)
    faces = [monitor(M, a, x, z, r)[0] + (r,) for a, x, z, r in (("s_supplies", -.775, -.10, 21), ("s_jobs", 0, -.23, 0), ("s_stores", .775, -.10, -21))]
    # the computer under the desk, and the cables over the back
    dc.cbox(M["black"], (-W / 2 + .22, .235, -.05), (.20, .43, .44), .010); dc.cbox(M["legs"], (-W / 2 + .22, .24, .173), (.17, .38, .006), .002); dc.dome(M["lamp"], (-W / 2 + .27, .40, .177), (0, 0, 1), .006, .003)
    for i in range(5): dc.cbox(M["black"], (-W / 2 + .22, .12 + i * .022, .177), (.13, .006, .003), .001)
    for x, z in ((-.775, -.18), (0, -.29), (.775, -.18)): dc.dome(M["black"], (x, DESK, -.385), (0, 1, 0), .032, .004); cable(M, [(x, MY - .12, z + .01), (x + .02, DESK + .10, z - .06), (x + .01, DESK + .02, -.36), (x, DESK - .02, -.385)]); cable(M, [(x, DESK - .03, -.385), ((x - 1) / 2, .52, -.375), (-1.05, .42, -.36), (-1.08, .34, -.27)])
    keys(M, -.03, .20); mouse(M, .34, .21); cable(M, [(-.03, DESK + .010, .12), (-.06, DESK + .004, .02), (.02, DESK + .004, -.12), (0, DESK + .004, -.36)], r=.0024); cable(M, [(.34, DESK + .012, .165), (.33, DESK + .005, .05), (.12, DESK + .004, -.10), (.02, DESK + .004, -.36)], r=.0022)
    phone(M, -.62, .24); paper(M, .86, .22, -12); dc.tube(M["blueCable"], [(.80, DESK + .010, .16), (.90, DESK + .010, .27)], .004, k=8); cb.mug(M, -.36, DESK, .27, 2.4)
    boxes = [((0, DESK - .018, 0), (W, .036, D)), ((0, .47, -D / 2 + .06), (W - .1, .48, .03)), ((W / 2 - .29, .36, .02), (.44, .70, .74)), ((-W / 2 + .13, .36, -.03), (.26, .70, .60)), ((0, MY, -.20), (2.2, .46, .16))]
    return M, faces, boxes, (-.36, DESK, .27)
def finance_desk():
    M = dc.new(); t = M["timber"]; W, D = 2.10, .85
    wd.wood(t, (0, DESK - .018, 0), (W, .036, D), .007); wd.wood(t, (0, .50, -D / 2 + .06), (W - .10, .42, .020), .003); drawers(M, -W / 2 + .27, .44, .02, .70); drawers(M, W / 2 - .27, .44, .02, .70)
    faces = [monitor(M, a, x, z, r)[0] + (r,) for a, x, z, r in (("s_finances", -.60, -.15, 10), ("s_overheads", .145, -.15, -10))]
    # the closed laptop at the side, with a cable to each monitor and its charger
    L = dc.new(); dc.cbox(L["alu"], (0, .0085, 0), (.36, .014, .25), .005); dc.cbox(L["alu"], (0, .0195, 0), (.36, .007, .25), .003); dc.cbox(L["black"], (0, .0155, .002), (.352, .0016, .247), .0004); dc.cbox(L["black"], (0, .0155, -.126), (.24, .010, .006), .002)
    for s in (-1, 1): dc.cbox(L["black"], (s * .14, .0012, .0), (.03, .0024, .20), .0008)
    a = math.radians(-8); LX, LZ = .80, .14; dc.place(M, L, [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], (LX, DESK, LZ)); port = lambda x, z: (LX + x * math.cos(a) + z * math.sin(a), DESK + .010, LZ - x * math.sin(a) + z * math.cos(a))
    for z in (-.075, -.045): p = port(-.187, z); dc.cbox(M["black"], p, (.026, .009, .014), .002)
    p, q = port(-.198, -.075), port(-.198, -.045)
    cable(M, [p, (p[0] - .07, DESK + .005, p[2] - .01), (.46, DESK + .004, -.22), (.30, DESK + .004, -.31), (.20, DESK + .03, -.30), (.150, DESK + .17, -.245), (.145, MY - .06, -.196)])
    cable(M, [q, (q[0] - .05, DESK + .005, q[2]), (.40, DESK + .004, -.30), (.0, DESK + .004, -.365), (-.45, DESK + .004, -.36), (-.60, DESK + .03, -.31), (-.61, DESK + .17, -.245), (-.60, MY - .06, -.196)])
    for x in (-.60, .145): dc.cbox(M["black"], (x, MY - .06, -.190), (.030, .018, .022), .004)
    w0 = port(.10, -.128); cable(M, [w0, (w0[0] + .01, DESK + .005, -.08), (.96, DESK + .004, -.24), (.94, DESK + .004, -.36), (.94, DESK - .02, -.415)], r=.0026)
    keys(M, -.25, .20); mouse(M, .13, .21)
    # a calculator, and invoices with a pen
    c = dc.new(); dc.cbox(c["black"], (0, .010, 0), (.10, .018, .15), .005); dc.cbox(c["alu"], (0, .0195, -.048), (.082, .002, .030), .0006); [dc.cbox(c["white" if i % 4 < 3 else "folder"], (-.033 + (i % 4) * .022, .021, -.018 + (i // 4) * .021), (.016, .006, .014), .002) for i in range(16)]; dc.place(M, c, np.eye(3), (.375, DESK, .23))
    paper(M, -.80, .20, 9); dc.tube(M["blueCable"], [(-.86, DESK + .010, .14), (-.76, DESK + .010, .25)], .004, k=8)
    cb.mug(M, -.56, DESK, .20, 2.4)
    boxes = [((0, DESK - .018, 0), (W, .036, D)), ((0, .50, -D / 2 + .06), (W - .1, .42, .03)), ((-W / 2 + .27, .36, .02), (.44, .70, .72)), ((W / 2 - .27, .36, .02), (.44, .70, .72)), ((-.23, MY, -.16), (1.5, .46, .14))]
    return M, faces, boxes, (-.56, DESK, .20)
WOOD = re.search(r"    <officeTimberConfigurations.*?</officeTimberConfigurations>\n", get("xml/tableBoardroomSet.xml").replace("\r\n", "\n"), re.S)[0]
SCENES = {}
def desk(key, build, name, says, price, layouts):
    M, faces, boxes, mug = build(); arts = [k for k in M if k.startswith("s_")]
    order = write_item(key, M, {"timber": "../images/colour/officeTimber_2.dds"}, boxes, {a: f"../images/art/{a}.dds" for a in arts}); SCENES[key] = (M, faces, mug)
    t = get("xml/weatherScreen.xml").replace("\r\n", "\n"); t = re.sub(r"    <officeWeather [^>]*/>\n", "", t).replace("weatherScreen", key)
    for a, b in (("<name>Weather screen</name>", f"<name>{name}</name>"), ("<price>90</price>", f"<price>{price}</price>")): assert t.count(a) == 1, a; t = t.replace(a, b)
    put(f"xml/{key}.xml", re.sub(r"<function>[^<]*</function>", f"<function>Contractor office furniture. {says}</function>", t))
    screens = "".join(f'        <screen layout="{l}" translation="{j(f[:3])}" turn="{f[3]}" width="{MW}" height="{MH}"/>\n' for l, f in zip(layouts, faces))
    logos = "\n".join(f'        <face shape="mug{k}" show="{s}" translation="{j(mug)}" rotation="0 {a} 0" scale="1 1 1"/>' for a in (20, 200) for k, s in (("Generic", "generic"), ("Logo", "player")))
    item_xml(key, "officeScreenDesk", WOOD + f'    <officeColour>\n        <face node="timber" kind="officeTimber"/>\n    </officeColour>\n    <officeLogo root="itemRoot">\n{logos}\n    </officeLogo>\n    <officeBoard root="itemRoot">\n{screens}    </officeBoard>\n', AREA + [("timber", f"0>0|{order.index('timber')}")])
    p = f"{HERE}/icon_{key}.png"; (Image.open(p).convert("RGBA").resize((256, 256), Image.LANCZOS) if os.path.exists(p) else Image.new("RGBA", (256, 256))).save(f"{S}images/{key}.dds", pixel_format="DXT5")
desk("computerDesk", computer_desk, "Large computer desk, three monitors", "Live monitors with the supplies, the jobs and the workshop stores from The Contractor.", 1450, ("supplies", "jobList", "parts"))
desk("financeDesk", finance_desk, "Finance desk, two monitors", "Live monitors with the finances and the overheads from The Contractor.", 1250, ("finances", "overheads"))

# ---------- television pictures ----------
def save_wide(im, p):
    """Like save_dds, for pictures twice as wide as high."""
    im = im.convert("RGB").transpose(FLIP); levels = []; w, h = im.size
    while True:
        f = io.BytesIO(); im.resize((max(w, 4), max(h, 4)), Image.LANCZOS).save(f, "DDS", pixel_format="DXT1"); levels.append(f.getvalue())
        if w == 1 and h == 1: break
        w, h = max(w // 2, 1), max(h // 2, 1)
    q = bytearray(levels[0][:128]); g = lambda o: int.from_bytes(q[o:o + 4], "little")
    for o, v in ((8, g(8) | 0x20000), (28, len(levels)), (108, g(108) | 0x400008)): q[o:o + 4] = v.to_bytes(4, "little")
    open(S + p, "wb").write(bytes(q) + b"".join(l[128:] for l in levels))
SHOWS = [("harvest", "COMBINING TODAY"), ("plough", "PLOUGHING MATCH"), ("lexion", "GRAIN REPORT"), ("cultivator", "FIELD TEST"), ("baler", "BALING SEASON"), ("sprayer", "MACHINE OF THE WEEK"), ("forager", "SILAGE SPECIAL")]
def programme(photo, title, strip=None):
    p = read_dds(f"images/art/{photo}.dds").resize((1500, 1014), Image.LANCZOS); W, H = 1280, 720; k = W / 1500; p = p.resize((W, round(1014 * k)), Image.LANCZOS); y = int((p.height - H) * .55); im = p.crop((0, y, W, y + H)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38); w = d.textlength(title, font=f); d.rectangle([30, 30, 70 + w, 96], fill=(0, 0, 0)); d.text((50, 63), title, font=f, fill=(255, 255, 255), anchor="lm")
    if strip is not None: q = strip.resize((W, H), Image.LANCZOS); im.paste(q.crop((0, int(H * .705), W, H)), (0, int(H * .705)))
    return im.resize((1024, 512), Image.LANCZOS)
wall = read_dds("images/art/s_tv.dds"); shows = {"tvStand": ["s_match"], "wallTv": ["s_tv"]}
for ph, title in SHOWS:
    save_wide(programme(ph, title), f"images/art/tv_{ph}.dds"); shows["tvStand"].append(f"tv_{ph}")
    if ph != "forager": save_wide(programme(ph, title, wall), f"images/art/tvw_{ph}.dds"); shows["wallTv"].append(f"tvw_{ph}")
import xml.dom.minidom as md
for key, node, kind in (("tvStand", "s_match", "officeTv"), ("wallTv", "s_tv", "officeWeatherTv")):
    names = [c.getAttribute("name") for g in md.parse(S + f"i3d/{key}.i3d").getElementsByTagName("TransformGroup") if g.getAttribute("name") == "visual" for c in g.childNodes if c.nodeType == 1]
    item_xml(key, kind, '    <officeTv node="tvPicture">\n' + "".join(f'        <picture filename="images/art/{n}.dds"/>\n' for n in shows[key]) + "    </officeTv>\n")
    swap(f"xml/{key}.xml", ("    </i3dMappings>", f'        <i3dMapping id="tvPicture" node="0>0|{names.index(node)}"/>\n    </i3dMappings>'), ("<function>Contractor office furniture</function>", "<function>Contractor office furniture. The picture changes every hour.</function>"))
put("scripts/PlaceableOfficeTv.lua", open(HERE + "/PlaceableOfficeTv.lua").read())

# ---------- the award: plaque higher up, swirls beside the title ----------
UP = .09; t = open(W_ + "/full/i3d/tractorDisplay.i3d", encoding="utf-8").read()
def lift(name, test):
    global t; a = t.index(f'<IndexedTriangleSet name="{name}"'); b = t.index("</IndexedTriangleSet>", a); n = [0]
    def one(m):
        x, y, z = map(float, m[1].split())
        if not test(x, y, z): return m[0]
        n[0] += 1; return f'<v p="{x:.5f} {y + UP:.5f} {z:.5f}"'
    t = t[:a] + re.sub(r'<v p="([^"]+)"', one, t[a:b]) + t[b:]; assert n[0], name; print("plaque:", name, n[0])
lift("plaque", lambda x, y, z: True); lift("line", lambda x, y, z: z > .2 and y < .56); lift("brass", lambda x, y, z: z > .2 and .32 < y < .54 and abs(x) > .32)
put("i3d/tractorDisplay.i3d", t); unshape("tractorDisplay")
O_ = open(HERE + "/office_trigger.py").read(); keep = get("xml/tractorDisplay.xml"); put("xml/tractorDisplay.xml", open(W_ + "/new3/xml/tractorDisplay.xml", encoding="utf-8").read()); exec(O_)
trigger("tractorDisplay", 2.4, -1.2, 1.7, "officeTractorAward", "tractorSoundTrigger", '<officeTractorSound triggerNode="tractorSoundTrigger"/>', "Start the tractor to hear its engine.", "ExclamationMark"); put("xml/tractorDisplay.xml", keep)
def ribbon(m, pts, half):
    """A stroke along a curve, as wide as half says at each point."""
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; b = len(m.V); w = np.array([half(k) for k in np.linspace(0, 1, len(P))])[:, None]
    for a, c in zip(P + N * w, P - N * w): m.V += [((*a, 0.), (0, 0, 1), (0, 0)), ((*c, 0.), (0, 0, 1), (0, 0))]
    for i in range(len(P) - 1): k = b + 2 * i; m.T += [(k, k + 1, k + 3), (k, k + 3, k + 2)]
def curl(cx, cy, r0, r1, a0, a1, n=30): return [(cx + r * math.cos(a), cy + r * math.sin(a)) for r, a in zip(np.linspace(r0, r1, n), np.linspace(a0, a1, n))]
def swirl():
    """One flourish, one capital letter high round .5, from a point by the title (x 0) out to a scroll."""
    m = dc.new()["s"]; pi = math.pi; body = lambda k: .016 + .068 * math.sin(pi * min(k * 1.05, 1)) ** 1.2
    ribbon(m, rp.bez([(0, .42), (.45, .60), (.95, .72), (1.45, .40), (1.95, .02), (2.55, .16), (2.62, .55)], 6) + curl(2.28, .56, .34, .07, 0, 2.6 * pi, 40)[1:], body)
    ribbon(m, [(1.42, .43)] + curl(1.55, .86, .30, .06, -1.25 * pi + pi * .8, 1.7 * pi, 30), lambda k: .050 * (1 - k * .5)); ribbon(m, [(.98, .60)] + curl(.92, .16, .27, .05, .42 * pi, -1.75 * pi, 30), lambda k: .046 * (1 - k * .5))
    for x, y, r in ((2.28, .56, .085), (1.55, .86, .07), (.92, .16, .065), (-.14, .42, .07)): b = len(m.V); m.V += [((x, y, 0.), (0, 0, 1), (0, 0))] + [((x + r * math.cos(a), y + r * math.sin(a), 0.), (0, 0, 1), (0, 0)) for a in np.linspace(0, 2 * pi, 14, endpoint=False)]; m.T += [(b, b + 1 + i, b + 1 + (i + 1) % 14) for i in range(14)]
    return m
def facing(m):
    q = [np.array(v[0]) for v in m.V]; m.T = [k if np.cross(q[k[1]] - q[k[0]], q[k[2]] - q[k[0]])[2] > 0 else (k[0], k[2], k[1]) for k in m.T]; return m
right = facing(swirl()); left = dc.new()["s"]; G = 1.42; SW = round(2.95 * G, 2); right.V = [((p[0] * G + .30, (p[1] - .5) * G + .5, p[2]), n, u) for p, n, u in right.V]; left.V = [((SW - p[0], p[1], p[2]), n, u) for p, n, u in right.V]; left.T = list(right.T); facing(left)
t = open(W_ + "/full/i3d/officeLetters.i3d", encoding="utf-8").read(); k = max(int(v) for v in re.findall(r'shapeId="(\d+)"', t)); a = get("scripts/PlaceableOfficeAward.lua"); table = a[a.index("PlaceableOfficeAward.LETTERS = {"):]; table = table[:table.index("\n}")]; assert len(re.findall(r'\{ "', table)) == k, k
for i, (n, m) in enumerate((("swirlLeft", left), ("swirlRight", right)), k + 1): i0 = t.rindex("</TransformGroup>"); t = t[:i0] + f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="1" castsShadows="false" receiveShadows="true"/>\n' + t[i0:]; t = t.replace("</Shapes>", shape_xml(i, n, m.V, m.T, False) + "</Shapes>")
put("i3d/officeLetters.i3d", t); unshape("officeLetters")
swap("scripts/PlaceableOfficeAward.lua", (table, table + f'\n    -- the swirls, under two characters no name has\n    {{ "\\238\\128\\128", {SW} }}, {{ "\\238\\128\\129", {SW} }},'), ("local values = { title = title, firm = firm, year = year }", 'local values = { title = title, firm = firm, year = year, left = "\\238\\128\\128", right = "\\238\\128\\129" }'),
     ('--   {firm} ', '--   {left}   and {right}, swirls for the two sides of a line\n--   {firm} '))
swap("xml/tractorDisplay.xml", ('translation="0 0.43 0.2152"', f'translation="0 {.43 + UP:.2f} 0.2152"'), ('text="{title}" height="0.0300" size="0.0240" width="0.6"', 'text="{left} {title} {right}" height="0.0320" size="0.0235" width="0.625"'), ('height="-0.0460" size="0.0360"', 'height="-0.0420" size="0.0360"'))

kind = lambda name, *sp: f'        <type name="{name}" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">' + "".join(f'<specialization name="{s}"/>' for s in ("placement",) + sp) + "</type>\n"
swap("modDesc.xml", ("<version>0.1.9.6</version>", "<version>0.1.9.7</version>"), ('        <storeItem xmlFilename="xml/weatherScreen.xml"/>\n', '        <storeItem xmlFilename="xml/weatherScreen.xml"/>\n        <storeItem xmlFilename="xml/computerDesk.xml"/>\n        <storeItem xmlFilename="xml/financeDesk.xml"/>\n'),
     ("    </placeableSpecializations>", '        <specialization name="officeTv" className="PlaceableOfficeTv" filename="scripts/PlaceableOfficeTv.lua"/>\n    </placeableSpecializations>'), ("    </placeableTypes>", kind("officeScreenDesk", "officeColour", "officeLogo", "officeBoard") + kind("officeTv", "officeTv") + kind("officeWeatherTv", "officeWeather", "officeTv") + "    </placeableTypes>"))
