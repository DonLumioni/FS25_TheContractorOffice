"""Adds the workshop corner, the certificates, darts and the jukebox, puts the kettle on the coffee cabinet and gives the fires a switch. Run by buildings.py after markers.py."""
import fittings, sounds, random, math, re
def mark_fire(d, n):
    p = lambda q: [(x * n, y * n) for x, y in q]; curve = lambda q: p([(.5 + a * math.sin(t), b) for a, b, t in q])
    def flame(cx, y0, y1, w): h = y1 - y0; L = [(cx - w * math.sin(math.pi * t) ** .8 * (.35 + .65 * t) - .05 * math.sin(3.4 * t) * (1 - t), y0 + h * t) for t in np.linspace(0, 1, 40)]; Q = [(cx + w * math.sin(math.pi * t) ** .8 * (.35 + .65 * t) - .05 * math.sin(3.4 * t) * (1 - t), y0 + h * t) for t in np.linspace(1, 0, 40)]; return p(L + Q)
    d.polygon(flame(.5, .22, .78, .215), fill=255); d.polygon(flame(.505, .47, .745, .095), fill=0)
def mark_brew(d, n):
    p = lambda *q: [v * n for v in q]; w = int(.034 * n); d.rounded_rectangle(p(.300, .470, .610, .740), .07 * n, fill=255); d.rectangle(p(.300, .470, .610, .600), fill=255); d.arc(p(.545, .500, .720, .675), -100, 100, fill=255, width=w)
    for x in (.375, .455, .535): d.line([(n * (x + .018 * math.sin(t * 6.3)), n * (.415 - .145 * t)) for t in np.linspace(0, 1, 24)], fill=255, width=int(.026 * n), joint="curve")
MARKS.update(Fire=mark_fire, Brew=mark_brew); marker("Fire", .60, .15); marker("Brew", .60, .15)
sounds.write(sounds.fire(), "fireCrackle", .75, S); sounds.write(sounds.brew(), "makeBrew", .75, S)
fittings.outdoor.BADGE = outdoor.BADGE
for n, fn in fittings.ART.items(): up(fn(), f"images/art/{n}.dds")
for n, fn in fittings.ALPHA.items(): save_alpha(fn(), f"images/art/{n}.dds")
sound = lambda name, file, node, inner, outer, vol, loops, fade=.4: f'        <sounds>\n            <{name} file="sounds/{file}.ogg" linkNode="{node}" innerRadius="{inner}" outerRadius="{outer}" loops="{loops}" fadeOut="{fade}">\n                <volume indoor="{vol}" outdoor="{vol}"/>\n            </{name}>\n        </sounds>\n'
MARKER = lambda name, node="marker": f'    <triggerMarkers>\n        <triggerMarker node="{node}" filename="i3d/marker{name}.i3d"/>\n    </triggerMarkers>\n'
spot = lambda *p, name="marker": f'<TransformGroup name="{name}" nodeId="NODE" translation="{j(p)}"/>\n'
nothing = lambda: (lambda m: (pieces.pic(m, 0, .2, .01, .01, 0), m)[1])(dc.new()["s"])
# ---------- the log burner: cold logs, smoke for the building's pipe, a switch ----------
M, fire = pieces.burner(); order = [(n, m) for n, m in M.items() if m.T]; C = dc.new(); r_ = random.Random(9)
for x, y in ((-.125, .300), (.005, .302), (.130, .300), (-.060, .376), (.068, .378)): pieces.log(C, x, y, .0, .044 + r_.uniform(-.003, .003), .25, r_)
L18 = dict(LOOKS, smoke=dict(tex="../images/art/campSmoke.dds", alpha=True, shine=.05)); k = len(order); FIREBOX = '<Light name="fireLight" nodeId="NODE" translation="0 0.55 0.62" clipDistance="40" type="point" color="1.6 0.62 0.18" emitDiffuse="true" emitSpecular="false" castShadowMap="false" range="4.5"/>\n'
part_item("logBurner", order, L18, pieces.BURNER_BOXES, [("flames", [(f"flame{i + 1}", F["fire"], "fire") for i, F in enumerate(fire)]), ("cold", [(f"cold_{n}", m, n) for n, m in C.items() if m.T]), ("flueSmoke", outdoor.film("smoke", 1.1, 2.6, -.12))], [FIREBOX, spot(0, .42, .42)])
put("xml/logBurner.xml", settings("logBurner", "officeFire", "Log burner", "A log burner with a glowing, crackling fire on a slate hearth, with a log store beside it. Stand next to it to light it or put it out. The pipe reaches a 3 m ceiling. In the chill-out building it carries on out through the roof, and smokes.", 850,
    '    <officeFire flames="flames" light="fireLight" cold="cold" flue="flueSmoke" canSwitch="true">\n' + sound("crackle", "fireCrackle", "itemRoot", 1.5, 11, .55, 0) + "    </officeFire>\n" + MARKER("Fire"), [(n, f"0>0|{k + i}") for i, n in enumerate(("flames", "cold", "flueSmoke", "fireLight", "marker"))])); icon("logBurner")
# ---------- the fire pit gets the same switch ----------
order, films = outdoor.ITEMS["firePit"](); k = len(order); kind_, name, says, price, boxes_, middle = OUTSIDE["firePit"]
part_item("firePit", order, outdoor.LOOKS, boxes_, list(films.items()), [FIRELIGHT, spot(0, .95, 0)])
put("xml/firePit.xml", settings("firePit", kind_, name, says + " Stand next to it to light it or put it out.", price, '    <officeFire flames="flames" smoke="smoke" light="fireLight" isOpen="true" canSwitch="true">\n' + sound("crackle", "fireCrackle", "itemRoot", 2, 16, .7, 0) + "    </officeFire>\n" + MARKER("Fire"), [(n, f"0>0|{k + i}") for i, n in enumerate([*films, "fireLight", "marker"])]))
# ---------- the coffee cabinet with its kettle ----------
order, groups = fittings.station(); k = len(order); st = lambda n, w, h: [(a, m, "steam") for a, m, _ in outdoor.film(n, w, h, 0)]; L18 = dict(fittings.LOOKS, steam=dict(tex="../images/art/steam.dds", alpha=True, shine=.05)); K, C_ = fittings.KET, fittings.CUP
part_item("coffeeStation", order, L18, [((0, .4615, 0), (.94, .923, .64)), ((-.215, 1.13, .02), (.29, .42, .34)), ((.315, 1.02, -.075), (.20, .20, .20))], [("pour", groups["pour"]), (("steamKettle", fittings.SPOUT), st("steamK", .26, .62)), (("steamCup", (C_[0], C_[1] + .080, C_[2] + .012)), st("steamC", .13, .30))], [spot(.12, .88, .02)])
t = get("xml/coffeeStation.xml").replace("\r\n", "\n"); face = lambda x, y, z: "".join(f'        <face shape="{a}" show="{b}" translation="{j((x, y, z))}" rotation="0 0 0" scale="1 1 1"/>\n' for a, b in (("mugGeneric", "generic"), ("mugLogo", "player")))
a, b = t.index('    <officeLogo root="itemRoot">'), t.index("    <i3dMappings>"); t = t[:a] + '    <officeLogo root="itemRoot">\n' + "".join(face(*q[:3]) for q in fittings.MUGS) + face(*C_[:3]) + '    </officeLogo>\n    <officeBrew pour="pour" kettle="steamKettle" cup="steamCup">\n' + sound("brew", "makeBrew", "itemRoot", 1.5, 9, .6, 1, .1) + "    </officeBrew>\n" + MARKER("Brew") + t[b:]
t = t.replace("    </i3dMappings>", "".join(f'        <i3dMapping id="{n}" node="0>0|{k + i}"/>\n' for i, n in enumerate(("pour", "steamKettle", "steamCup", "marker"))) + "    </i3dMappings>")
t, n_ = re.subn(r'<placeable type="\w+"', '<placeable type="officeBrew"', t, count=1); assert n_ == 1; t, n_ = re.subn(r"<function>.*?</function>", "<function>A cupboard with a coffee machine, a kettle and mugs with your company logo. Stand next to it to make a brew.</function>", t, count=1); assert n_ == 1; put("xml/coffeeStation.xml", t); icon("coffeeStation")
# ---------- the new pieces ----------
def add18(key, kind_, name, says, price, boxes_, middle="", groups=(), light=None, maps=(), looks=None):
    global k; order, gr = fittings.ITEMS[key](); k = len(order); part_item(key, order, looks or fittings.LOOKS, boxes_, list(gr.items()) + list(groups), light); put(f"xml/{key}.xml", settings(key, kind_, name, says, price, middle, [(a, f"0>0|{k + i}" + b) for a, i, b in maps])); icon(key)
add18("toolChest", "simplePlaceable", "Tool chest", "A red roller cabinet with its top box, full of tools.", 380, [((0, .50, .24), (.98, .72, .49)), ((0, 1.09, .21), (.93, .43, .43)), ((0, .09, .24), (.90, .16, .42))])
add18("workBench", "simplePlaceable", "Workbench with tool wall", "A heavy bench with a vice, under a wall of tools with every spanner in its place.", 460, [((0, .87, .34), (2.10, .07, .68)), ((0, .25, .33), (1.95, .06, .60)), *[((x, .42, .34), (.09, .84, .66)) for x in (-.97, .97)], ((0, 1.62, .05), (2.12, 1.02, .12))])
add18("oilStore", "simplePlaceable", "Oil store", "Engine oil and hydraulic oil in drums with hand pumps, on a spill tray.", 340, [((0, .085, .42), (1.36, .17, .80)), *[((x, .61, .40), (.50, .90, .50)) for x in (-.325, .325)]])
add18("partsCounter", "officeBoard", "Parts counter", "A panelled counter with a screen that shows the stock in your stores.", 420, [((0, .51, .33), (1.96, 1.02, .72)), ((.18, 1.30, .30), (.70, .45, .05))], '    <officeBoard root="itemRoot" layout="parts" translation="0.18 1.31 0.3176" width="0.64" height="0.4"/>\n')
nk = lambda n: (n, nothing(), n); f_ = "".join(f'        <frame translation="{j((x, y, .0120))}" paper="paper{i + 1}"/>\n' for i, (x, y) in enumerate(fittings.CERTS)); LC = dict(fittings.LOOKS, dark=((24, 34, 60), 0, .7), inkGreen=((26, 78, 50), 0, .7))
add18("certificateWall", "officeCertificates", "Certificates wall", "Six frames that fill themselves in from The Contractor: who is certified for spraying, who has a workshop trade, and who is rated 9 or 10 in a kind of field work. More than six take turns.", 160, [((0, 1.645, .02), (1.62, .80, .04))],
    '    <officeCertificates root="itemRoot" dark="dark" green="inkGreen">\n' + f_ + "    </officeCertificates>\n", groups=[("spare", [nk("dark"), nk("inkGreen")])], maps=[(f"paper{i + 1}", 0, f"|{i}") for i in range(6)] + [("dark", 1, "|0"), ("inkGreen", 1, "|1")], looks=LC)
add18("dartBoard", "simplePlaceable", "Dartboard", "A dartboard in a walnut cabinet, with last night's scores still on the chalkboards.", 90, [((0, 1.73, .04), (1.56, .94, .09))])
add18("jukebox", "officeRadio", "Jukebox", "A working jukebox: stand next to it to turn it on and change channels. It plays the game's radio stations and lights up while it does.", 650, [((0, .57, .26), (.92, 1.14, .54)), ((0, 1.30, .26), (.62, .40, .50))],
    '    <officeRadio name="jukebox" lit="lit" unlit="unlit" light="jukeLight"/>\n' + MARKER("Music"), light=['<Light name="jukeLight" nodeId="NODE" translation="0 1.05 1.0" clipDistance="40" type="point" color="0.95 0.42 0.30" emitDiffuse="true" emitSpecular="false" castShadowMap="false" range="3.2"/>\n', spot(0, .62, .78)], maps=[("lit", 0, ""), ("unlit", 1, ""), ("jukeLight", 2, ""), ("marker", 3, "")])
NEW18 = ["toolChest", "workBench", "oilStore", "partsCounter", "certificateWall", "dartBoard", "jukebox"]
# ---------- the top of the building's pipe, where it smokes ----------
q = DESIGNS["chillOut"]; FLUE = q["height"] + round((q["z"] + q["wall"] / 2) * RISE_AT, 3) + 1.10 + .17
