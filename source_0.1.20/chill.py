"""Adds the log burner and the staff sideboard to the mod. Run by buildings.py, before the buildings that hold them."""
import pieces, numpy as np
def clean(m):
    """Leaves out triangles without an area and gives every point a normal: the converter stops on them."""
    if not m.T: return m
    P = np.round(np.array([v[0] for v in m.V], float), 5); T = np.array(m.T); c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); long = np.max([np.linalg.norm(P[T[:, i]] - P[T[:, i - 1]], axis=1) for i in range(3)], 0); keep = np.linalg.norm(c, axis=1) > long * 2e-5; T = T[keep]
    used = np.unique(T); new_ = {int(o): i for i, o in enumerate(used)}; face = {int(i): c_ for t, c_ in zip(T, c[keep]) for i in t}; V = []
    for i in used: p, n, u = m.V[int(i)]; n = np.nan_to_num(np.array(n, float)); l = np.linalg.norm(n); n = n / l if l > .5 else face[int(i)] / np.linalg.norm(face[int(i)]); V.append((p, tuple(n.tolist()), u))
    o = dc.new()["c"]; o.V += V; o.T += [tuple(new_[int(i)] for i in t) for t in T]; return o
def part_item(key, order, looks, boxes, groups=(), light=None, trigger=None):
    """order: (name, part); looks: part -> (texture, bumps, gloss) or a colour of PAL; groups: (name, [(name, part, look)]) after the plain parts; trigger: two corners of the walk-up box of a wardrobe and the place of its marker."""
    files, mats, made, shapes, vis, sid, nid = [], '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n', {}, "", "", 0, 2
    def f(p):
        if p not in files: files.append(p)
        return files.index(p) + 1
    def material(k):
        nonlocal mats
        if k in made: return made[k]
        i = made[k] = len(made) + 2; q = looks[k]; h = f'<Material name="{k}Mat" materialId="{i}"'
        if isinstance(q, dict): mats += h + (' alphaBlending="true"' if q.get("alpha") else "") + (' emissiveColor="1 1 1 1"' if q.get("glow") else "") + f' specularColor="{q.get("shine", .15)} 1 0"><Texture fileId="{f(q["tex"])}"/>' + (f'<Emissivemap fileId="{f(q["tex"])}"/>' if q.get("glow") else "") + (f'<Normalmap fileId="{f("../images/timberNormal.dds")}"/><Glossmap fileId="{f("../images/timberGloss.dds")}"/>' if q.get("wood") else f'<Normalmap fileId="{f("../images/art/" + q["nm"] + ".dds")}"/>' if q.get("nm") else "") + "</Material>\n"
        else: c, me, ro = q; mats += h + f' diffuseColor="{lin(c)} 1" specularColor="{1 - ro:.2f} 1 {me}"/>\n'
        return i
    def shape(name, m, look, more=""):
        nonlocal shapes, sid, nid; m = clean(m); sid += 1; nid += 1; shapes += shape_xml(sid, name, m.V, m.T, isinstance(looks[look], dict)); return f'<Shape name="{name}" nodeId="{nid}" shapeId="{sid}" materialIds="{material(look)}" {more or PLAIN}/>\n'
    PLAIN = 'castsShadows="true" receiveShadows="true"'
    for name, m in order: vis += shape(name, m, name)
    for g, rows in groups: nid += 1; g, at_place = g if isinstance(g, tuple) else (g, None); vis += f'<TransformGroup name="{g}" nodeId="{nid}"' + (f' translation="{j(at_place)}"' if at_place else "") + '>\n' + "".join(shape(n, m, k, 'castsShadows="false" receiveShadows="true"' + (' visibility="false"' if g == "spare" else "")) for n, m, k in rows) + "</TransformGroup>\n"
    for l in ([light] if isinstance(light, str) else light or []): nid += 1; vis += l.replace("NODE", str(nid))
    B = dc.new()["b"]; [dc.cbox(B, c, s, .001) for c, s in boxes]; sid += 1; shapes += shape_xml(sid, "collision", B.V, B.T, False); HIDE = 'nonRenderable="true" castsShadows="false" receiveShadows="false"'
    top = (f'<TransformGroup name="visual" nodeId="2" clipDistance="80">\n{vis}</TransformGroup>\n<Shape name="collision" nodeId="{nid + 1}" shapeId="{sid}" materialIds="1" static="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {HIDE}/>\n'
           f'<Shape name="pickCollision" nodeId="{nid + 2}" shapeId="{sid}" materialIds="1" static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {HIDE}/>\n'
           f'<TransformGroup name="testAreaStart" nodeId="{nid + 3}" translation="-0.1 0 -0.1">\n<TransformGroup name="testAreaEnd" nodeId="{nid + 4}" translation="0.2 0.5 0.2">\n</TransformGroup>\n</TransformGroup>\n')
    if trigger:
        lo, hi, mark = trigger; T = dc.new()["t"]; dc.cbox(T, tuple((a + b) / 2 for a, b in zip(lo, hi)), tuple(b - a for a, b in zip(lo, hi)), .001); sid += 1; shapes += shape_xml(sid, "wardrobeTrigger", T.V, T.T, False)
        top += f'<Shape name="wardrobeTrigger" nodeId="{nid + 5}" shapeId="{sid}" materialIds="1" static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000" {HIDE}/>\n<TransformGroup name="wardrobeTriggerIcon" nodeId="{nid + 6}" translation="{j(mark)}"/>\n'
    put(f"i3d/{key}.i3d", scene(key, "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)), mats, shapes, top)); unshape(key); print(key, "triangles", sum(len(m.T) for _, m in order) + sum(len(r[1].T) for _, g in groups for r in g))
def settings(key, kind, name, says, price, middle, maps):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<placeable type="{kind}">
    <storeData>
        <name>{name}</name>
        <functions><function>{says}</function></functions>
        <image>images/{key}.dds</image>
        <price>{price}</price>
        <dailyUpkeep>0</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>contractorOffice</tab></brush>
    </storeData>
    <base><filename>i3d/{key}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>
{middle}    <i3dMappings>
""" + "".join(f'        <i3dMapping id="{a}" node="{b}"/>\n' for a, b in [("itemRoot", "0>"), ("testAreaStart", "0>3"), ("testAreaEnd", "0>3|0")] + maps) + "    </i3dMappings>\n</placeable>\n"
up = lambda im, p: save_dds(im.transpose(Image.FLIP_TOP_BOTTOM), p)
def icon(key): p = f"{HERE}/icon_{key}.png"; (Image.open(p).convert("RGBA").resize((512, 512), Image.LANCZOS) if os.path.exists(p) else Image.new("RGBA", (512, 512))).save(f"{S}images/{key}.dds", pixel_format="DXT5")
LOOKS = {"iron": ((30, 31, 33), .45, .50), "hearth": ((58, 62, 68), 0, .62), "chrome": ((196, 198, 200), 1, .25), "rail": ((26, 27, 28), .3, .6), "bark": ((84, 60, 42), 0, .95), "brass": ((206, 164, 84), 1, .28), "paper": ((243, 237, 222), 0, .8), "photoBack": ((214, 221, 226), 0, .9), "bar": ((190, 140, 44), 0, .5), "star": ((224, 160, 40), 0, .4), "light": ((240, 222, 158), 0, .6), "dark": ((40, 36, 30), 0, .7), "green": ((24, 62, 42), 0, .6),
         "fire": dict(tex="../images/art/officeFire.dds", glow=True, shine=.05), "photo": dict(tex="../images/art/campSmoke.dds", alpha=True, shine=.05), "logEnd": dict(tex="../images/art/logEnd.dds"), "card": dict(tex="../images/art/teamCard.dds"), "timber": dict(tex="../images/colour/officeTimber_2.dds", wood=True, shine=.35)}
up(pieces.flames(), "images/art/officeFire.dds"); up(pieces.logend(), "images/art/logEnd.dds"); up(pieces.team_art(), "images/art/teamCard.dds")
M, fire = pieces.burner(); order = [(n, m) for n, m in M.items() if m.T]
part_item("logBurner", order, LOOKS, pieces.BURNER_BOXES, [("flames", [(f"flame{i + 1}", F["fire"], "fire") for i, F in enumerate(fire)])], '<Light name="fireLight" nodeId="NODE" translation="0 0.55 0.62" clipDistance="40" type="point" color="1.6 0.62 0.18" emitDiffuse="true" emitSpecular="false" castShadowMap="false" range="4.5"/>\n')
k = len(order); put("xml/logBurner.xml", settings("logBurner", "officeFire", "Log burner", "A log burner with a glowing fire on a slate hearth, with a log store beside it. The pipe reaches a 3 m ceiling. In the chill-out building it carries on out through the roof.", 850, '    <officeFire flames="flames" light="fireLight"/>\n', [("flames", f"0>0|{k}"), ("fireLight", f"0>0|{k + 1}")]))
M = pieces.sideboard(); order = [(n, m) for n, m in M.items() if m.T]; tiny = lambda: (lambda m: (pieces.pic(m, 0, .4, .01, .01, 0), m)[1])(dc.new()["s"]); spare = [("bar", pieces.square(), "bar"), ("star", pieces.star(), "star")] + [(n, tiny(), n) for n in ("light", "dark", "green")]
part_item("staffSideboard", order, LOOKS, pieces.SIDEBOARD_BOXES, [("blanks", [(f"blank{i + 1}", pieces.blank(c), "card") for i, c in enumerate(pieces.CARDS)]), ("spare", spare), ("photos", [(f"photo{i + 1}", pieces.photo(c), "photo") for i, c in enumerate(pieces.CARDS)])])
t = get("xml/trophies.xml").replace("\r\n", "\n"); TIMBER = t[t.index("    <officeTimberConfigurations"):t.index("</officeTimberConfigurations>\n") + len("</officeTimberConfigurations>\n")]; k = len(order); names = [n for n, _ in order]
put("xml/staffSideboard.xml", settings("staffSideboard", "officeTeam", "Staff profile sideboard", "A walnut sideboard with a card for each of your staff in The Contractor: their name, their photo, their best skills and how well they handle each size of tractor. More than eight take turns.", 750,
    TIMBER + '    <officeColour>\n        <face node="timber" kind="officeTimber"/>\n    </officeColour>\n    <officeTeam root="itemRoot" bar="bar" star="star" light="light" dark="dark" green="green">\n' + "".join(f'        <card translation="{j((x, y, pieces.ZC))}"' + (' photoRight="true"' if r else "") + f' blank="blank{i + 1}" photo="photo{i + 1}"/>\n' for i, (x, y, r) in enumerate(pieces.CARDS)) + "    </officeTeam>\n",
    [("timber", f"0>0|{names.index('timber')}")] + [(f"blank{i + 1}", f"0>0|{k}|{i}") for i in range(8)] + [(n, f"0>0|{k + 1}|{i}") for i, (n, *_) in enumerate(spare)] + [(f"photo{i + 1}", f"0>0|{k + 2}|{i}") for i in range(8)]))
for q in ("logBurner", "staffSideboard"): icon(q)
