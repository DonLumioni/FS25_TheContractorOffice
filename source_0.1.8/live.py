"""0.1.6.0: live weather screens, logos on the mugs, and the new trophy cabinet and coffee station.
Arguments: repository folder, unpacked converted 0.1.5.0 mod folder (changed in place), unconverted officeOverlay.i3d of 0.1.4.0."""
import io, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + "/"
sys.path[:0] = [HERE, R + "/models_0.0.12", R]
import numpy as np
from PIL import Image, ImageDraw
import decor as dc, tractor as tr, replica as rp, cabinet as cb, letters as lt
src = open(HERE + "/award.py").read(); exec(src[src.index("def put(p, t)"):src.index("# ---------- letters")])
exec(src[src.index("def scene(name"):src.index("put(\"i3d/officeLetters.i3d\"")])
FLIP = Image.FLIP_TOP_BOTTOM
def read_dds(p): return Image.open(S + p).convert("RGB").transpose(FLIP)
def save_dds(im, p):
    """DXT1 with mipmaps, stored upside down like the mod's other pictures."""
    im = im.convert("RGB").transpose(FLIP); levels = []; n = im.width
    while n >= 1:
        f = io.BytesIO(); im.resize((max(n, 4),) * 2, Image.LANCZOS).save(f, "DDS", pixel_format="DXT1"); levels.append(f.getvalue()); n //= 2
    h = bytearray(levels[0][:128]); g = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, g(8) | 0x20000), (28, len(levels)), (108, g(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(S + p, "wb").write(bytes(h) + b"".join(l[128:] for l in levels))
SQ = lambda w, h, z=0, x=0, y=0: [(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)]
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]

# ---------- weather pictures and screen letters ----------
def disc(m, x, y, r, k=36):
    b = len(m.V); m.V += [((x, y, 0), (0, 0, 1), (0, 0))] + [((x + r * math.cos(a), y + r * math.sin(a), 0), (0, 0, 1), (0, 0)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]; m.T += [(b, b + 1 + i, b + 1 + (i + 1) % k) for i in range(k)]
def poly(m, pts): rp.plate(m, pts, lambda x, y, _: (x, y, 0)); fix(m)
def fix(m):
    for i, (p, n, u) in enumerate(m.V): m.V[i] = (p, (0, 0, 1), u)
    q = [np.array(v[0]) for v in m.V]; m.T = [t if np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]])[2] > 0 else (t[0], t[2], t[1]) for t in m.T]
def pic(name):
    m = dc.new()["q"]
    if name == "sun":
        disc(m, 0, 0, .27)
        for i in range(8): a = i * math.pi / 4; c, s = math.cos(a), math.sin(a); poly(m, [(r * c - o * s, r * s + o * c) for r, o in ((.33, -.035), (.48, -.028), (.48, .028), (.33, .035))])
    elif "loud" in name:
        for x, y, r in ((-.27, -.06, .17), (-.08, .07, .22), (.17, .02, .19), (.32, -.08, .15)): disc(m, x, y, r)
        poly(m, [(-.27, -.23), (.32, -.23), (.32, .0), (-.27, .0)])
    elif name == "rain":
        for x, y in ((-.24, .02), (0, -.06), (.24, .02)): poly(m, [(x + r * math.cos(a) - .28 * r * math.sin(a), y + r * math.sin(a)) for a, r in [(t, .055) for t in np.linspace(math.pi * .95, math.pi * 2.05, 10)] + [(math.pi * .42, .17)]])
    elif name == "snow":
        for x, y in ((-.24, .02), (0, -.07), (.24, .02)):
            for a in (0, math.pi / 3, 2 * math.pi / 3): c, s = math.cos(a), math.sin(a); poly(m, [(x + r * c - o * s, y + r * s + o * c) for r, o in ((-.085, -.013), (.085, -.013), (.085, .013), (-.085, .013))])
    elif name == "hail":
        for x, y in ((-.24, .03), (-.08, -.08), (.08, .03), (.24, -.08)): disc(m, x, y, .045, 16)
    elif name == "bolt": poly(m, [(.06, .22), (-.13, -.04), (-.01, -.04), (-.07, -.26), (.15, .06), (.03, .06), (.12, .22)])
    elif name == "fog":
        for y, a, b in ((.22, -.30, .34), (.07, -.40, .28), (-.08, -.28, .40), (-.23, -.36, .24)): poly(m, [(a, y - .035), (b, y - .035), (b, y + .035), (a, y + .035)])
    elif name == "twister":
        for y, a, b in ((.16, -.26, .26), (.06, -.18, .20), (-.04, -.08, .16), (-.14, -.02, .12), (-.24, .03, .09)): poly(m, [(a, y - .032), (b, y - .032), (b, y + .032), (a, y + .032)])
    return m
PICS = (("sun", 2), ("cloud", 1), ("darkCloud", 3), ("rain", 4), ("snow", 1), ("hail", 1), ("bolt", 2), ("fog", 3), ("twister", 3))
sans = lt.Font(lt.SANS); shapes = ""; nodes = ""; table = []; i = 0
for n, mat in PICS: i += 1; m = pic(n); shapes += shape_xml(i, n, m.V, m.T, False); nodes += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="{mat}" castsShadows="false" receiveShadows="true"/>\n'
for c in [chr(x) for x in range(33, 127)] + ["°"]:
    V, T = sans.mesh(c, 3); i += 1; n = f"u{ord(c):04X}"; shapes += shape_xml(i, n, [((*p, 0.), (0, 0, 1), (0, 0)) for p in V], T, False); table.append((c, sans.width(c)))
    nodes += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i}" materialIds="1" castsShadows="false" receiveShadows="true"/>\n'
put("i3d/officeWeather.i3d", scene("officeWeather", "", "".join(f'<Material name="{n}" materialId="{k}" diffuseColor="{c} 1" specularColor="0.1 1 0"/>\n' for k, n, c in ((1, "whiteMat", "0.9 0.92 0.94"), (2, "yellowMat", "0.95 0.6 0.03"), (3, "greyMat", "0.36 0.42 0.5"), (4, "blueMat", "0.08 0.38 0.9"))), shapes, nodes)); unshape("officeWeather")
esc = lambda c: "\\" + c if c in '"\\' else c
rows = [f'{{ "{esc(c)}", {w_:.3f} }}' for c, w_ in table]; lua = lambda f, rows: put(f"scripts/{f}.lua", open(f"{HERE}/{f}.lua", encoding="utf-8").read().replace("--LETTERS--", "\n".join("    " + ", ".join(rows[i:i + 8]) + "," for i in range(0, len(rows), 8))))
lua("PlaceableOfficeWeather", rows)
old = get("scripts/PlaceableOfficeAward.lua"); keep = old[old.index("PlaceableOfficeAward.LETTERS = {\n") + len("PlaceableOfficeAward.LETTERS = {\n"):]; keep = keep[:keep.index("\n}")]
put("scripts/PlaceableOfficeAward.lua", open(HERE + "/PlaceableOfficeAward.lua", encoding="utf-8").read().replace("--LETTERS--", keep))
put("scripts/PlaceableOfficeLogo.lua", open(HERE + "/PlaceableOfficeLogo.lua").read())

# ---------- logo wraps for the mugs ----------
t = open(sys.argv[3], encoding="utf-8").read()
wraps = [("mugGeneric", 0, 0), ("mugLogo", 0, 0), ("mugLogoTurned", 1, 0), ("flareGeneric", 0, 1), ("flareLogo", 0, 1), ("flareLogoTurned", 1, 1)]
xs = "".join(shape_xml(13 + i, n, *(lambda m: (m.V, m.T))(cb.wrap(a, b)), True) for i, (n, a, b) in enumerate(wraps)); xn = "".join(f'<Shape name="{n}" nodeId="{14 + i}" shapeId="{13 + i}" materialIds="1" castsShadows="false" receiveShadows="true"/>\n' for i, (n, _, _) in enumerate(wraps))
for a, b in (("</Shapes>", xs), ("</TransformGroup>", xn)): assert t.count(a) == 1; t = t.replace(a, b + a)
put("i3d/officeOverlay.i3d", t); unshape("officeOverlay")
j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") for x in v)
face = lambda shape, show, t, r=(0, 0, 0), s=(1, 1, 1): f'\n        <face shape="{shape}" show="{show}" translation="{j(t)}" rotation="{j(r)}" scale="{j(s)}"/>'
def on_mug(at, turns, kind="mug"): return "".join(face(kind + "Generic", "generic", at, (0, a, 0)) + face(kind + "Logo", "player", at, (0, a, 0)) for a in turns)

# ---------- items built from scratch ----------
PAL = dict(tr.PAL); PAL.update(rp.PAL); PAL.update(cb.PAL); PAL["red"] = ((168, 20, 16), 0, .22); CLEAR = ("glass", "lens")
HIDE = 'nonRenderable="true" castsShadows="false" receiveShadows="false"'
def write_item(key, M, cfg, boxes, pictures={}):
    """cfg: part -> colour choice file; pictures: part -> texture."""
    order = [n for n, m in M.items() if m.T and n not in CLEAR] + [n for n in CLEAR if n in M and M[n].T]; files = []; mats = '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n'; shapes = vis = ""
    def f(p):
        if p not in files: files.append(p)
        return files.index(p) + 1
    for i, n in enumerate(order, 2):
        head = f'<Material name="{n}Mat" materialId="{i}"'; tex = True
        if n in cfg: mats += head + f' specularColor="0.35 1 0"><Texture fileId="{f(cfg[n])}"/>' + (f'<Normalmap fileId="{f("../images/timberNormal.dds")}"/><Glossmap fileId="{f("../images/timberGloss.dds")}"/>' if "imber" in cfg[n] or "Walnut" in cfg[n] else "") + "</Material>\n"
        elif n in pictures: mats += head + f' specularColor="0.15 1 0"><Texture fileId="{f(pictures[n])}"/></Material>\n'
        elif n in CLEAR: mats += head + f' alphaBlending="true" specularColor="0.9 1 0"><Texture fileId="{f("../images/art/cabGlass.dds")}"/></Material>\n'
        else: tex = False; c, me, ro = PAL[n]; mats += head + f' diffuseColor="{lin(c)} 1" specularColor="{1 - ro:.2f} 1 {me}"/>\n'
        shapes += shape_xml(i - 1, n, M[n].V, M[n].T, tex); vis += f'<Shape name="{n}" nodeId="{i + 1}" shapeId="{i - 1}" materialIds="{i}" castsShadows="{"false" if n in CLEAR else "true"}" receiveShadows="true"/>\n'
    k = len(order) + 1; nid = k + 1; B = dc.new()["b"]
    for c, s in boxes: dc.cbox(B, c, s, .001)
    shapes += shape_xml(k, "collision", B.V, B.T, False)
    top = (f'<TransformGroup name="visual" nodeId="2" clipDistance="{80 if key != "trophies" else 45}">\n{vis}</TransformGroup>\n<Shape name="collision" nodeId="{nid + 1}" shapeId="{k}" materialIds="1" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n'
           f'<Shape name="pickCollision" nodeId="{nid + 2}" shapeId="{k}" materialIds="1" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n'
           f'<TransformGroup name="testAreaStart" nodeId="{nid + 3}" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="{nid + 4}" translation="0.2 0.5 0.2">\n</TransformGroup>\n</TransformGroup>\n')
    put(f"i3d/{key}.i3d", scene(key, "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)), mats, shapes, top)); unshape(key); return order
def item_xml(key, kind, extra, maps=None):
    """Changes an item's type and adds settings; maps replaces its node list."""
    t = get(f"xml/{key}.xml").replace("\r\n", "\n"); t, n = re.subn(r'<placeable type="\w+">', f'<placeable type="{kind}">', t); assert n == 1
    if maps: t, n = re.subn(r"    <i3dMappings>.*</i3dMappings>", lambda _: "    <i3dMappings>\n" + "".join(f'        <i3dMapping id="{a}" node="{b}"/>\n' for a, b in maps) + "    </i3dMappings>", t, flags=re.S); assert n == 1
    elif 'id="itemRoot"' not in t: t = t.replace("    <i3dMappings>", '    <i3dMappings>\n        <i3dMapping id="itemRoot" node="0>"/>')
    assert t.count("    <i3dMappings>") == 1; put(f"xml/{key}.xml", t.replace("    <i3dMappings>", extra + "    <i3dMappings>"))
AREA = [("itemRoot", "0>"), ("testAreaStart", "0>3"), ("testAreaEnd", "0>3|0")]
logo = lambda faces: f'    <officeLogo root="itemRoot">{faces}\n    </officeLogo>\n'

M = cb.trophies(); order = write_item("trophies", M, {"timber": "../images/colour/officeTimber_2.dds"}, [((0, .995, 0), (1.25, 1.99, .44))])
px, py, pz, lean = cb.PLAQUE; on = lambda x, y, z: (px + x, py + y * math.cos(lean) - z * math.sin(lean), pz + y * math.sin(lean) + z * math.cos(lean)); deg = (math.degrees(lean), 0, 0)
LINES = [("Agricultural Contracting", .046, .0135, .33, 1), ("Excellence Award", .025, .0135, .33, 1), ("presented to", .005, .0085, .3, 1), ("{firm}", -.0185, .0190, .33, 1), ("In recognition of first-class work", -.058, .0088, .33, 1), ("and service to the farming community", -.074, .0088, .33, 1), ("{year}", -.098, .0105, .3, 1)]
def award_xml(t, r, lines): return f'    <officeAward root="itemRoot" translation="{j(t)}" rotation="{j(r)}">\n' + "".join(f'        <line text="{a}" height="{b:.4f}" size="{c:.4f}" width="{d}"' + (' materialNode="gold"' if e else "") + "/>\n" for a, b, c, d, e in lines) + "    </officeAward>\n"
item_xml("trophies", "officeTrophies", logo(face("generic", "generic", on(0, .0885, .0122), deg, (.056, .056, 1)) + face("logo", "player", on(0, .0885, .0122), deg, (.056, .056, 1))) + award_xml(on(0, 0, .0122), deg, LINES),
         AREA + [("timber", f"0>0|{order.index('timber')}"), ("gold", f"0>0|{order.index('gilt')}")])
M = cb.coffee_station(); order = write_item("coffeeStation", M, {"timber": "../images/art/panelWalnut.dds", "cabinet": "../images/colour/officeCabinet_3.dds"}, [((0, .46, .01), (.94, .92, .62)), ((-.20, 1.09, -.02), (.30, .34, .34))])
item_xml("coffeeStation", "officeLogo", logo("".join(on_mug(m[:3], (0,)) for m in cb.MUGS) + on_mug(cb.CUP, (0,))), AREA + [("cabinet", f"0>0|{order.index('cabinet')}")])
item_xml("coffeeTable", "officeLogo", logo("".join(on_mug((x, .468, z), (0, 180), "flare") for x, z in ((.22, -.08), (.34, .10)))))
t = get("xml/computer.xml"); assert t.count("    </officeLogo>") == 1; put("xml/computer.xml", t.replace("    </officeLogo>", on_mug((.36, .75, -.02), (0, 180), "flare")[1:] + "\n    </officeLogo>"))
swap("xml/tractorDisplay.xml", (re.search(r"    <officeAward[^>]*/>\n", get("xml/tractorDisplay.xml").replace("\r\n", "\n")).group(0), award_xml((0, .43, tr.PLAQUE_Z), (0, 0, 0), [("{title}", .030, .024, .6, 0), ("{firm}", -.046, .036, .6, 0)])))

# ---------- screens ----------
tv = read_dds("images/art/s_tv.dds"); W, H = tv.size; d = ImageDraw.Draw(tv); top = int(H * (1 - .30)); 
for y in range(top, H): k = (y - top) / (H - top); d.line([(0, y), (W, y)], fill=(int(20 - 8 * k), int(38 - 14 * k), int(62 - 20 * k)))
d.rectangle([0, top, W, top + 4], fill=(222, 170, 60)); save_dds(tv, "images/art/s_tv.dds"); tv.save(HERE + "/tv.png")
SW, SH = .68, .204
item_xml("wallTv", "officeWeather", f'    <officeWeather root="itemRoot" layout="strip" translation="0 {1.72 + .004 - .34 + SH / 2:.4f} 0.0530" width="1.21" height="{SH}"/>\n')
bg = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(bg)
for y in range(1024): k = y / 1023; d.line([(0, y), (1023, y)], fill=(int(24 - 12 * k), int(58 - 30 * k), int(98 - 46 * k)))
d.rectangle([0, 0, 1023, 148], fill=(12, 26, 46)); d.rectangle([0, 146, 1023, 151], fill=(222, 170, 60))
for i in range(5): x = 512 + 1024 * (-.376 + i * .188); d.rounded_rectangle([x - 88, 1024 * .555, x + 88, 1024 * .955], 14, fill=(20, 46, 76), outline=(60, 96, 134), width=3)
save_dds(bg, "images/art/s_weather.dds"); bg.save(HERE + "/board.png")
M = dc.new(); dc.cbox(M["black"], (0, 1.56, .012), (.84, .56, .044), .010); dc.cbox(M["silver"], (0, 1.292, .035), (.07, .010, .004), .0015); dc.quad(M["screenPic"], SQ(.80, .52, .0350, 0, 1.56), UV, (0, 0, 1))
order = write_item("weatherScreen", M, {}, [((0, 1.56, .012), (.84, .56, .044))], {"screenPic": "../images/art/s_weather.dds"})
item_xml("weatherScreen", "officeWeather", '    <officeWeather root="itemRoot" layout="board" translation="0 1.56 0.0360" width="0.8" height="0.52"/>\n', AREA)
TYPE = '        <type name="{}" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/>{}</type>\n'; sp = lambda *n: "".join(f'<specialization name="{x}"/>' for x in n)
swap("modDesc.xml", ("<version>0.1.5.0</version>", "<version>0.1.6.0</version>"), ("    </placeableSpecializations>", '        <specialization name="officeWeather" className="PlaceableOfficeWeather" filename="scripts/PlaceableOfficeWeather.lua"/>\n    </placeableSpecializations>'),
     ("    </placeableTypes>", TYPE.format("officeWeather", sp("officeWeather")) + TYPE.format("officeTrophies", sp("officeColour", "officeLogo", "officeAward")) + "    </placeableTypes>"))
for k in ("trophies", "coffeeStation", "weatherScreen", "wallTv"):
    if os.path.exists(f"{HERE}/icon_{k}.png"): Image.open(f"{HERE}/icon_{k}.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{S}images/{k}.dds", pixel_format="DXT5")
print({f: os.path.getsize(S + f"i3d/{f}.i3d") // 1024 for f in ("officeWeather", "officeOverlay", "trophies", "coffeeStation", "weatherScreen")}, "KB")
