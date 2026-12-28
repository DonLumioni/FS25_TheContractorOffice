"""Checks the finished mod folder against the last release."""
import os, re, struct, xml.dom.minidom as md
S, O = "office/", "../award/new3/"; kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; bad = 0
def scene(p): return kids(md.parse(p).getElementsByTagName("Scene")[0])
def tree(n): return (n.getAttribute("name"), [tree(c) for c in kids(n)])
for r, _, fs in os.walk(S):
    for f in fs:
        p = os.path.join(r, f)
        if f.endswith((".xml", ".i3d")):
            t = open(p, encoding="latin-1").read(); md.parseString(t.encode("latin-1") if f.endswith("i3d") else open(p, "rb").read())
            for q in re.findall(r'filename="([^"$]+)"', t) + re.findall(r' file="(sounds/[^"]+)"', t) + re.findall(r'<(?:image|filename|iconFilename)>([^<$]+)<', t) + re.findall(r'xmlFilename="([^"]+)"', t):
                a = os.path.join(r, q) if f.endswith("i3d") else S + q
                if not os.path.exists(a): bad += 1; print("missing", p, q)
        if f.endswith(".i3d") and ("<IndexedTriangleSet" in t or not os.path.exists(p + ".shapes")): bad += 1; print("not converted", p)
types = {t.getAttribute("name") for t in md.parse(S + "modDesc.xml").getElementsByTagName("type")}
for f in sorted(os.listdir(S + "xml")):
    d = md.parse(S + "xml/" + f)
    if d.documentElement.tagName != "placeable": continue
    y = d.documentElement.getAttribute("type"); assert y in types or y == "simplePlaceable", (f, y); ref = d.getElementsByTagName("base")[0].getElementsByTagName("filename")[0].firstChild.data; top = scene(S + ref)
    for e in d.getElementsByTagName("i3dMapping"):
        a, _, b = e.getAttribute("node").partition(">"); n = top[int(a)]
        for q in filter(None, b.split("|")): n = kids(n)[int(q)]
        if e.getAttribute("id").endswith("TriggerIcon"): assert n.getAttribute("name") == e.getAttribute("id"); print(f, "icon ok")
        elif e.getAttribute("id").endswith("Trigger"): assert n.getAttribute("name") == e.getAttribute("id") and n.getAttribute("trigger") == "true"; print(f, y, "trigger ok")
    if not os.path.exists(O + ref): continue
    if f in ("coffeeStation.xml", "coatStand.xml", "rangeCooker.xml", "radioBase.xml"): continue   # made again in 0.1.18.0 and 0.1.20.0
    if f == "jobBoard.xml": continue   # its made-up cards are gone
    if f == "trophies.xml":   # one shelf more; its wood and its lettering's gold are still the right parts
        for i, n in (("timber", "timber"), ("gold", "gilt")): e = [e for e in d.getElementsByTagName("i3dMapping") if e.getAttribute("id") == i][0]; assert kids(kids(top[0])[0])[int(e.getAttribute("node").split("|")[1])].getAttribute("name") == n, i
        print("trophies ok"); continue
    old = tree(scene(O + ref)[0]); new = tree(top[0]); assert new[1][:len(old[1])] == old[1], f
print("problems:", bad, "| new files:", sorted(set(os.path.join(r, f)[len(S):] for r, _, x in os.walk(S) for f in x) - set(os.path.join(r, f)[len(O):] for r, _, x in os.walk(O) for f in x)), "| exe/bat:", [f for _, _, x in os.walk(S) for f in x if f.endswith((".exe", ".bat"))])
