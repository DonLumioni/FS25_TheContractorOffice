"""0.1.9.6: live jobs on the whiteboard and on the job board's sticky notes, and the supplies and storekeeper's screens.
Arguments: repository folder, mod folder (changed in place)."""
import io, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); W_ = "/home/user/w/award" if os.path.isdir("/home/user/w/award") else HERE
R, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + "/"; sys.path[:0] = [W_, R + "/models_0.0.12", R]
import meeting as mt, decor as dc, tractor as tr, replica as rp, cabinet as cb, letters as lt
A = open(W_ + "/award.py").read(); exec(A[A.index("def put(p, t)"):A.index("# ---------- letters")]); exec(A[A.index("def scene(name"):A.index('put("i3d/officeLetters.i3d"')])
L = open(W_ + "/live.py").read(); exec(L[L.index("FLIP = "):L.index("# ---------- weather pictures")].replace("HERE", "W_")); exec(L[L.index("# ---------- items built from scratch"):L.index("logo = lambda")])
PAL["safety"] = ((236, 158, 12), 0, .4)

# ---------- letters: coloured squares first, then one shape for each letter ----------
FONTS = R + "/models_0.0.12/fonts/"; sans = lt.Font("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf" if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf") else lt.SANS); hand = lt.Font(FONTS + "caveat-latin-700-normal.woff")
esc = lambda c: "\\" + c if c in '"\\' else c
def text_file(key, colours, fonts, pins=()):
    """fonts: the first that has a letter draws it."""
    shapes = nodes = mats = ""; rows = []; i = 0
    for k, (n, c) in enumerate(colours, 1):
        i += 1; mats += f'<Material name="{n}Mat" materialId="{k}" diffuseColor="{lin(c)} 1" specularColor="0.1 1 0"/>\n'
        shapes += shape_xml(i, n, [((x, y, 0.), (0, 0, 1), (0, 0)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 2), (0, 2, 3)], False); nodes += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="{k}" castsShadows="false" receiveShadows="true"/>\n'
    for n, c in pins:   # push pins, in metres
        i += 1; k = i; mats += f'<Material name="{n}Mat" materialId="{k}" diffuseColor="{lin(c)} 1" specularColor="0.65 1 0"/>\n'; M = dc.new(); mt.pin(M, "p", 0, 0, 0); shapes += shape_xml(i, n, M["p"].V, M["p"].T, False)
        nodes += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="{k}" castsShadows="false" receiveShadows="true"/>\n'
    for c in fonts[-1].chars:
        f = next(f for f in fonts if c in f.chars); V, T = f.mesh(c, 3)
        if not T: continue
        used = sorted({v for t in T for v in t}); at = {v: n for n, v in enumerate(used)}; V = [V[v] for v in used]; T = [tuple(at[v] for v in t) for t in T]   # points no triangle uses crash the converter
        i += 1; n = f"u{ord(c):04X}"; shapes += shape_xml(i, n, [((*p, 0.), (0, 0, 1), (0, 0)) for p in V], T, False); rows.append(f'{{ "{esc(c)}", {f.width(c):.3f} }}')
        nodes += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="1" castsShadows="false" receiveShadows="true"/>\n'
    put(f"i3d/{key}.i3d", scene(key, "", mats, shapes, nodes)); unshape(key); return "\n".join("        " + ", ".join(rows[a:a + 8]) + "," for a in range(0, len(rows), 8))
SCREEN = [("white", (238, 242, 246)), ("yellow", (250, 200, 50)), ("grey", (150, 166, 184)), ("green", (74, 200, 96)), ("red", (255, 92, 70)), ("track", (48, 74, 104))]
HAND = [("black", (30, 30, 36)), ("blue", (28, 60, 150)), ("green", (30, 120, 60)), ("red", (176, 32, 30)), ("white", (246, 246, 240)), ("noteYellow", (250, 236, 130)), ("noteGreen", (176, 228, 156)), ("noteBlue", (168, 212, 240)), ("noteOrange", (250, 188, 132)), ("noteWhite", (246, 246, 238)), ("noteHead", (34, 62, 46)), ("noteLine", (150, 150, 146))]
PINS = [("pinRed", (190, 24, 20)), ("pinBlue", (24, 72, 170)), ("pinYellow", (236, 190, 20)), ("pinGreen", (28, 132, 62))]
s1 = text_file("officeScreenText", SCREEN, [sans]); s2 = text_file("officeHandText", HAND, [hand, sans], PINS)
put("scripts/PlaceableOfficeBoard.lua", open(HERE + "/PlaceableOfficeBoard.lua", encoding="utf-8").read().replace("--SCREEN--", s1).replace("--HAND--", s2))

# ---------- the whiteboard: ruled, with only the headings on it ----------
marker = lambda s: ImageFont.truetype(FONTS + "permanent-marker-latin-400-normal.woff", s); caveat = lambda s: ImageFont.truetype(FONTS + "caveat-latin-700-normal.woff", s)
im = Image.new("RGB", (1536, 1024), (244, 246, 246)); d = ImageDraw.Draw(im); r = np.random.default_rng(9); K, B, RED, G = (30, 30, 36), (28, 60, 150), (176, 32, 30), (30, 120, 60)
for _ in range(26): x, y = r.uniform(0, 1536), r.uniform(0, 1024); d.ellipse([x, y, x + r.uniform(80, 300), y + r.uniform(30, 90)], fill=(238, 241, 242))
im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im)
d.text((60, 70), "JOBS BOOKED IN", font=marker(82), fill=K, anchor="lm"); d.line([(62, 128), (770, 120)], fill=RED, width=8); d.text((1094, 128), "Who's on it", font=caveat(50), fill=G, anchor="rm")
for i in range(8): y = 225 + i * 84; d.line([(60, y + 41), (1096, y + 38 + int(r.integers(6)))], fill=(150, 154, 160), width=3)
d.text((1150, 215), "REMEMBER", font=marker(48), fill=RED, anchor="lm"); d.ellipse([1140, 620, 1480, 780], outline=RED, width=7)
d.text((66, 940), "Tea fund: you know who you are", font=caveat(50), fill=G, anchor="lm")
save_dds(im.resize((1024, 1024), Image.LANCZOS), "images/art/white.dds"); im.save(HERE + "/white.png")
j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") for x in v)
board = lambda layout, t, w, h: f'    <officeBoard root="itemRoot" layout="{layout}" translation="{j(t)}" width="{w}" height="{h}"/>\n'
item_xml("whiteboard", "officeBoard", board("jobs", (0, 1.38, .0200), 1.5, 1.0))
swap("xml/whiteboard.xml", ("<name>Freestanding whiteboard</name>", "<name>Whiteboard with your jobs</name>"), ("<function>Contractor office furniture</function>", "<function>Contractor office furniture. Shows the jobs you have booked in The Contractor and who is on them.</function>"))

# ---------- the job board: the frame, the cork and an empty strip for the days; the notes are written in the game ----------
M, (BW, BH) = mt.jobboard(); BY = 1.55
for n in ("cards", "red", "blue", "yellow", "green"): M.pop(n, None)
for m in M.values(): m.V = [((p[0], p[1] + BY, p[2]), n, u) for p, n, u in m.V]
im = Image.new("RGB", (1024, 64), (236, 230, 214)); d = ImageDraw.Draw(im)
for i in range(1, 5): d.line([(204.8 * i, 0), (204.8 * i, 64)], fill=(120, 110, 90), width=3)
save_dds(im, "images/art/days.dds"); os.remove(S + "images/art/cards.dds")
write_item("jobBoard", M, {"timber": "../images/art/panelWalnut.dds"}, [((0, BY, .03), (BW, BH, .06))], {n: f"../images/art/{n}.dds" for n in ("cork", "jobhead", "days")})
item_xml("jobBoard", "officeBoard", board("notes", (0, BY, .0310), BW, BH), AREA)
swap("xml/jobBoard.xml", ("<name>Wall job planner</name>", "<name>Job board with your jobs</name>"), ("<function>Contractor office furniture</function>", "<function>Contractor office furniture. Shows the jobs you have booked in The Contractor as sticky notes.</function>"))
if os.path.exists(HERE + "/icon_jobBoard.png"): Image.open(HERE + "/icon_jobBoard.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(S + "images/jobBoard.dds", pixel_format="DXT5")

# ---------- the two screens ----------
WW, HH, Y = 1.28, .80, 1.60
def screen(key, art, name, says, price, layout, trim, top, bottom, line):
    bg = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(bg)
    for y in range(1024): k = y / 1023; d.line([(0, y), (1023, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bottom)))
    d.rectangle([0, 0, 1023, 124], fill=tuple(v // 2 for v in top)); d.rectangle([0, 122, 1023, 127], fill=line)
    for i in range(1, 11, 2): y = 1024 * (.5 - .340 + i * .0735); d.rectangle([14, y - 37, 1009, y + 37], fill=tuple(int(v * .82) for v in (np.array(top) + bottom) / 2))
    d.rectangle([0, 936, 1023, 939], fill=line); save_dds(bg, f"images/art/{art}.dds"); bg.save(f"{HERE}/{key}.png")
    M = dc.new(); dc.cbox(M["black"], (0, Y, .014), (WW + .05, HH + .05, .046), .010); dc.quad(M["screenPic"], SQ(WW, HH, .0380, 0, Y), UV, (0, 0, 1)); dc.cbox(M["silver"], (0, Y - HH / 2 - .013, .037), (.07, .008, .003), .001)
    if trim:   # corners like a workshop tablet's
        for sx in (-1, 1):
            for sy in (-1, 1): dc.cbox(M["safety"], (sx * (WW / 2 + .012), Y + sy * (HH / 2 + .012), .016), (.075, .075, .040), .012)
    write_item(key, M, {}, [((0, Y, .014), (WW + .05, HH + .05, .046))], {"screenPic": f"../images/art/{art}.dds"})
    t = get("xml/weatherScreen.xml").replace("\r\n", "\n"); t = re.sub(r"    <officeWeather [^>]*/>\n", "", t).replace("weatherScreen", key)
    for a, b in (("<name>Weather screen</name>", f"<name>{name}</name>"), ("<price>90</price>", f"<price>{price}</price>")): assert t.count(a) == 1, a; t = t.replace(a, b)
    t = re.sub(r"<function>[^<]*</function>", f"<function>Contractor office furniture. {says}</function>", t); put(f"xml/{key}.xml", t); item_xml(key, "officeBoard", board(layout, (0, Y, .0392), WW, HH), AREA)
    if os.path.exists(f"{HERE}/icon_{key}.png"): Image.open(f"{HERE}/icon_{key}.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/{key}.dds", pixel_format="DXT5")
    else: Image.new("RGBA", (256, 256)).save(f"{S}images/{key}.dds", pixel_format="DXT5")
screen("suppliesScreen", "s_supplies", "Supplies dashboard", "Shows the supplies and bales you have in stock in The Contractor.", 350, "supplies", False, (24, 58, 98), (12, 28, 52), (222, 170, 60))
screen("storesScreen", "s_stores", "Workshop stores dashboard", "Shows the oils, grease, filters, batteries and spare parts you have in stock for Advanced Damage System.", 350, "parts", True, (44, 48, 54), (20, 22, 26), (236, 158, 12))
if os.path.exists(HERE + "/icon_whiteboard.png"): Image.open(HERE + "/icon_whiteboard.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(S + "images/whiteboard.dds", pixel_format="DXT5")
swap("modDesc.xml", ("<version>0.1.9.4</version>", "<version>0.1.9.6</version>"), ('        <storeItem xmlFilename="xml/weatherScreen.xml"/>\n', '        <storeItem xmlFilename="xml/weatherScreen.xml"/>\n        <storeItem xmlFilename="xml/suppliesScreen.xml"/>\n        <storeItem xmlFilename="xml/storesScreen.xml"/>\n'),
     ("    </placeableSpecializations>", '        <specialization name="officeBoard" className="PlaceableOfficeBoard" filename="scripts/PlaceableOfficeBoard.lua"/>\n    </placeableSpecializations>'),
     ("    </placeableTypes>", '        <type name="officeBoard" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/><specialization name="officeBoard"/></type>\n    </placeableTypes>'))
exec(open(HERE + "/desks.py").read())
exec(open(HERE + "/trophy_shelf.py").read())
exec(open(HERE + "/rotating.py").read())
