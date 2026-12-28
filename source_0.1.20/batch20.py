"""0.1.20.0, from Stampy's test of 28 December: a waxed jacket worth the name, a brew on the range cooker, backs on the boards, the marker above the radio, and a television with channels. Run by buildings.py at the very end.
The glowing lamps are in buildings.py."""
import refit20, gallery, meeting as mt
from PIL import ImageDraw
for n, fn in refit20.ART.items(): up(fn(), f"images/art/{n}.dds")
def mark_tv(d, n):
    q = lambda *p: [v * n for v in p]; d.rounded_rectangle(q(.255, .300, .745, .610), .035 * n, outline=255, width=int(.036 * n)); d.rectangle(q(.40, .655, .60, .690), fill=255); d.rectangle(q(.48, .61, .52, .66), fill=255)
    for s in (-1, 1): d.polygon(q(.5 + s * .140, .455, .5 + s * .055, .390, .5 + s * .055, .520), fill=255)
MARKS["Tv"] = mark_tv; marker("Tv", .60, .15)
def edit(key, *pairs):
    t = get(f"xml/{key}.xml").replace("\r\n", "\n")
    for a, b in pairs: t, k_ = re.subn(a, lambda _: b, t, flags=re.S); assert k_ == 1, (key, a, k_)
    put(f"xml/{key}.xml", t)
def says(key, text): edit(key, (r"<function>.*?</function>", f"<function>{text}</function>"))
maps_ = lambda rows: "    <i3dMappings>\n" + "".join(f'        <i3dMapping id="{a}" node="{b}"/>\n' for a, b in [("itemRoot", "0>"), ("testAreaStart", "0>3"), ("testAreaEnd", "0>3|0")] + rows) + "    </i3dMappings>"; MAPS = r"    <i3dMappings>.*</i3dMappings>"
# ---------- the coat stand, and the same jacket on the pegs ----------
order, _ = refit20.ITEMS["coatStand"](); part_item("coatStand", order, refit20.LOOKS, [((0, .915, 0), (.5, 1.83, .5))], trigger=((-.95, 0, -.95), (.95, 2.2, 1.45), (0, .03, .95)))
edit("coatStand", (MAPS, maps_([("timber", f"0>0|{[n for n, _ in order].index('pole')}"), ("wardrobeTrigger", "0>4"), ("wardrobeTriggerIcon", "0>5")]))); says("coatStand", "A waxed jacket with a corduroy collar and a tweed cap. Change clothes here."); icon("coatStand")
coat_, outdoor.garments.coat = outdoor.garments.coat, lambda M, x, y, z, kind, seed=1.0, turn=0.0: refit20.hang(M, x, y, z - .004, turn) if kind == "olive" else coat_(M, x, y, z, kind, seed, turn)
order, _ = outdoor.ITEMS["coatPegs"](); part_item("coatPegs", order, dict(refit20.LOOKS, **outdoor.LOOKS), OUTSIDE["coatPegs"][4], trigger=((-1.25, 0, .25), (1.25, 2.2, 1.45), (0, .03, .95)))
# ---------- a brew on the range cooker ----------
st = lambda n, w, h: [(a, m, "steam") for a, m, _ in outdoor.film(n, w, h, 0)]; C_ = refit20.CUPS[0]; T_ = refit20.TOP; order, _ = refit20.ITEMS["rangeCooker"](); k = len(order)
part_item("rangeCooker", order, dict(refit20.LOOKS, steam=dict(tex="../images/art/steam.dds", alpha=True, shine=.05)), [((0, .605, .03), (1.04, 1.21, .68))], [(("steamKettle", (refit20.SPOUT[0], refit20.SPOUT[1], refit20.SPOUT[2] + T_)), st("steamK", .26, .62)), (("steamCup", (C_[0], C_[1] + .080, C_[2] + T_)), st("steamC", .13, .30))], [spot(.0, .92, .02)])
edit("rangeCooker", (r'<placeable type="\w+"', '<placeable type="officeRange"'), (MAPS, '    <officeBrew kettle="steamKettle" cup="steamCup">\n' + sound("brew", "kettleBoil", "itemRoot", 1.5, 9, .6, 1) + "    </officeBrew>\n" + MARKER("Brew") + maps_([("steamKettle", f"0>0|{k}"), ("steamCup", f"0>0|{k + 1}"), ("marker", f"0>0|{k + 2}")])))
says("rangeCooker", "A cream range cooker with the kettle on. Stand next to it to make a brew."); icon("rangeCooker"); sounds.write(sounds.brew(machine=False), "kettleBoil", .75, S)
# ---------- the radio, with its marker above it ----------
order, _ = refit20.ITEMS["radioBase"](); k = len(order); part_item("radioBase", order, refit20.LOOKS, [((0, .87, 0), (.42, .24, .20))], light=[spot(0, .68, 0)]); icon("radioBase")
edit("radioBase", (r"    <triggerMarkers>.*?</triggerMarkers>\n", MARKER("Music")), (MAPS, maps_([("marker", f"0>0|{k}")])))
# ---------- parts added to finished models ----------
def add_nodes(key, nodes, mats=""):
    """nodes: text with NODE for a new number and HIDDEN for the shape of the box to walk into; gives the index of the first new node under the root."""
    t = get(f"i3d/{key}.i3d").replace("\r\n", "\n"); n = max(map(int, re.findall(r'nodeId="(\d+)"', t))); box_ = re.search(r'<Shape name="collision" shapeId="(\d+)"', t)[1]
    import xml.dom.minidom as mini; root = [c for c in mini.parseString(t).getElementsByTagName("Scene")[0].childNodes if c.nodeType == 1][0]; first = sum(c.nodeType == 1 for c in root.childNodes); nodes = nodes.replace("HIDDEN", box_)
    while "NODE" in nodes: n += 1; nodes = nodes.replace("NODE", str(n), 1)
    a = t.rindex("</TransformGroup>", 0, t.index("</Scene>")); t = t[:a] + nodes + t[a:]; t = t.replace("</Materials>", mats + "</Materials>"); put(f"i3d/{key}.i3d", t); return first
# the backs: thin boards, made of the box that every item has for walking into, pressed flat
B_ = open(R + "/models_0.0.12/build.py").read(); env = {}; exec("import math, numpy as np\nimport decor as dc, walls as w, rest as R, meeting as mt\n" + B_[B_.index("def move(M"):B_.index("def cf(fn")] + B_[B_.index("def clock_body"):B_.index("def hand(")], env)
def bounds(M): (x, y, z, a, b, c), = env["bounds_box"](M); return (x, y + b / 2, z), (a, b, c)
from_floor = lambda q: ((q[0], q[1] + q[4] / 2, q[2]), q[3:]); BOARD = (146, 110, 74)
framed_ = lambda layout, mount: [((x, y, .003), (gallery.SHOTS[n][1] + 2 * mount + .090, gallery.SHOTS[n][2] + 2 * mount + .090, .004), 0) for n, x, y in layout]
BACKS = {"jobBoard": (((0, 1.55, .03), (1.40, 1.02, .06)), [((0, 1.55, .004), (1.33, .95, .004), 0)]), "noticeboard": (bounds(env["move"](env["model"](mt.noticeboard()), (0, 1.48, 0))), [((0, 1.48, .004), (1.06, .80, .004), 0)]),
         "wallMap": (bounds(env["add"]((env["wallmap"](), (0, 0, 0)), (env["mapface"](1.40, cy=1.61, z=.018), (0, 0, 0)))), [((0, 1.61, .004), (1.45, 1.45, .004), 0)]), "whiteboard": (bounds(env["whiteboard"]()), [((0, 1.38, .004), (1.53, 1.03, .004), 0)]),
         "wallClock": (bounds(env["clock_body"]()), [((0, 2.0, .003 + i * .0003), (.362, .362, .004), a) for i, a in enumerate(q * 11.25 for q in range(8))]),
         "wallPictures": (from_floor(gallery.set_one()[1][0]), framed_((("forager", -.83, 1.5), ("harvest", 0, 1.5), ("silage", .83, 1.5)), .035)), "wallPicturesTwo": (from_floor(gallery.set_two()[1][0]), framed_((("sprayer", -.38, 1.79), ("cultivator", .38, 1.79), ("baler", -.38, 1.25), ("plough", .38, 1.25)), .035)),
         "wallPicturesYard": (from_floor(gallery.set_yard()[1][0]), framed_((("yardair", -.87, 1.5), ("yardshed", 0, 1.5), ("yardgate", .87, 1.5)), .035)), "photoLarge": (from_floor(gallery.large()[1][0]), [((0, 1.55, .003), (1.51, 1.13, .004), 0)]), "signCornhill": (from_floor(gallery.sign()[1][0]), [((0, 1.75, .003), (1.29, 1.29, .004), 0)])}
def slab(C, D, c, d, a):
    s = [q / p for p, q in zip(D, d)]; v = [q * p for p, q in zip(C, s)]; e = math.radians(a); v = (v[0] * math.cos(e) - v[1] * math.sin(e), v[0] * math.sin(e) + v[1] * math.cos(e), v[2]); g = lambda q: " ".join(f"{x:.5f}" for x in q)
    return f'<Shape name="back" shapeId="HIDDEN" nodeId="NODE" translation="{g([p - q for p, q in zip(c, v)])}" rotation="0 0 {a}" scale="{g(s)}" castsShadows="true" receiveShadows="true" materialIds="MAT"/>\n'
for key, ((C, D), slabs) in BACKS.items():
    t = get(f"i3d/{key}.i3d"); i = max(map(int, re.findall(r'materialId="(\d+)"', t))) + 1; col = (170, 173, 176) if key == "whiteboard" else BOARD; add_nodes(key, "".join(slab(C, D, *q) for q in slabs).replace("MAT", str(i)), f'<Material name="backMat" materialId="{i}" diffuseColor="{lin(col)} 1" specularColor="0.12 1 0"/>\n')
# ---------- the televisions ----------
def wide(im, p):
    """A photograph for a screen: cut to 1.78 : 1, stored like the mod's other pictures at 1024 x 512 with its smaller sizes."""
    levels = []; im = im.convert("RGB").transpose(Image.FLIP_TOP_BOTTOM); a, b = 1024, 512
    while True:
        o = io.BytesIO(); im.resize((max(a, 4), max(b, 4)), Image.LANCZOS).save(o, "DDS", pixel_format="DXT1"); levels.append(o.getvalue())
        if a == b == 1: break
        a, b = max(a // 2, 1), max(b // 2, 1)
    h = bytearray(levels[0][:128]); g = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, g(8) | 0x20000), (28, len(levels)), (108, g(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(S + p, "wb").write(bytes(h) + b"".join(q[128:] for q in levels))
SLIDES = ("harvest", "yardshed", "forager", "baler", "plough", "lexion", "yardair", "cultivator", "silage", "sprayer", "yardgate")
for n in SLIDES:
    _, w_, h_, _f = gallery.SHOTS[n]; im = Image.open(f"{S}images/art/{n}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM); q = im.height * (w_ / 1.78) / h_; a = (im.height - q) * .6 if q < im.height else 0; wide(im.crop((0, int(a), im.width, int(a + min(q, im.height)))), f"images/art/tvp_{n}.dds")
shots = lambda pre, *n: [f"{pre}_{x}" for x in n]; ALL_ = ("harvest", "plough", "lexion", "cultivator", "baler", "sprayer")
def channels(node, *rows): return f'    <officeTv node="{node}">\n' + "".join(f'        <channel name="{n}"' + (' hasForecast="true"' if fc else "") + ">\n" + "".join(f'            <picture filename="images/art/{p}.dds"/>\n' for p in pics) + "        </channel>\n" for n, fc, pics in rows) + "    </officeTv>\n"
PHOTOS = ("Farm photos", False, shots("tvp", *SLIDES))
for key, rows, y, z in (("wallTv", [PHOTOS, ("News and weather", True, ["s_tv"] + shots("tvw", *ALL_)), ("Farming today", False, shots("tv", *ALL_, "forager"))], 1.67, .10), ("tvStand", [PHOTOS, ("Harvest live", False, ["s_match"]), ("Farming today", False, shots("tv", *ALL_, "forager"))], .87, .02)):
    i = add_nodes(key, spot(0, y, z)); edit(key, (r"    <officeTv .*?</officeTv>\n", channels("tvPicture", *rows) + MARKER("Tv")), (r"    </i3dMappings>", f'        <i3dMapping id="marker" node="0>{i}"/>\n    </i3dMappings>')); says(key, "Stand in front of it to change the channel: farm photos that take turns, and two more. After the last one it goes off.")
put("scripts/PlaceableOfficeTv.lua", open(f"{HERE}/PlaceableOfficeTv.lua", encoding="utf-8").read())
t = get("modDesc.xml")
for name in ("officeTv", "officeWeatherTv"): t, k_ = re.subn(rf'(<type name="{name}".*?)(</type>)', r'\1<specialization name="triggerMarkers"/>\2', t); assert k_ == 1, name
put("modDesc.xml", t); swap("modDesc.xml", ("<version>0.1.19.0</version>", "<version>0.1.20.0</version>"), ("    </placeableTypes>\n", own("officeRange", "officeBrew", "triggerMarkers") + "    </placeableTypes>\n"))
