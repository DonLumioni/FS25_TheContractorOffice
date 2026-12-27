"""Pictures of the new furniture from its text models, with the monitors as test_boards.py drew them."""
import sys, os, json, math, xml.dom.minidom as md, numpy as np
B = "/home/user/w/bd/"; os.chdir("/home/user/w/award"); sys.path.insert(0, "."); import shot; from PIL import Image
from lupa import LuaRuntime
for i, a in enumerate(("supplies", "jobs", "stores", "finances", "overheads"), 1): Image.open(f"/tmp/m{i}.png").convert("RGB").resize((1024, 1024)).save(f"tex/s_{a}.png")
def load(key):
    d = md.parse(B + f"text/{key}.i3d"); mats = {}; files = {f.getAttribute("fileId"): f.getAttribute("filename") for f in d.getElementsByTagName("File")}
    for m in d.getElementsByTagName("Material"):
        t = m.getElementsByTagName("Texture"); c = [int(255 * float(v) ** (1 / 2.2)) for v in (m.getAttribute("diffuseColor") or "1 1 1 1").split()[:3]]; sp = [float(v) for v in (m.getAttribute("specularColor") or ".3 1 0").split()]
        mats[m.getAttribute("materialId")] = (c, sp, files[t[0].getAttribute("fileId")] if t else None)
    sh = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}; out = []
    for n in d.getElementsByTagName("Shape"):
        if n.getAttribute("collisionFilterGroup") or n.getAttribute("nonRenderable") == "true" or n.getAttribute("shapeId") not in sh: continue
        s = sh[n.getAttribute("shapeId")]; V = s.getElementsByTagName("v"); g = lambda a, w: [float(x) for v in V for x in (v.getAttribute(a) or " ".join(["0"] * w)).split()]
        out.append((n.getAttribute("name"), g("p", 3), g("n", 3), g("t0", 2), [int(x) for t in s.getElementsByTagName("t") for x in t.getAttribute("vi").split()], mats[n.getAttribute("materialIds").split(",")[0]]))
    return out
def objs(key, x=0, turn=0, k2=None):
    r = []
    for name, p, n, u, i, (c, sp, tex) in load(key):
        if name in ("mugLogo",) or "rigger" in name: continue
        o = dict(key=k2 or key, tex=None, nm=None, solid=(c, max(0, min(1, sp[2])), 1 - sp[0]), x=x, y=0, z=0, turn=turn, p=p, n=n, u=u, i=i)
        if name.startswith("s_"): o.update(tex=name, solid=((0, 0, 0), 0, .6))
        elif name == "timber": o.update(tex="panelWalnut", nm="tn", solid=((0, 0, 0), 0, .5))
        elif name in ("glass", "lens"): o["alpha"] = .28
        r.append(o)
    return r
def plaque():
    """The award's lettering, placed by the mod's own script."""
    lib = load("officeLetters"); L = LuaRuntime(unpack_returned_tuples=True); L.execute(open(B + "office/scripts/PlaceableOfficeAward.lua", encoding="utf-8").read())
    P = L.globals().PlaceableOfficeAward; idx = P.getLetterIndex(); assert len(list(P.LETTERS)) == len(lib), (len(list(P.LETTERS)), len(lib)); ch = {}
    for k, v in idx.items(): ch[k] = v
    r = []; e = md.parse(B + "office/xml/tractorDisplay.xml").getElementsByTagName("officeAward")[0]; t = [float(v) for v in e.getAttribute("translation").split()]
    for l in e.getElementsByTagName("line"):
        s = P.fillIn(l.getAttribute("text"), "Test Contracting Company", "Year 1", L.table()); w = 0; line = []
        for q in s:
            i = ch.get(q); line.append((i, w)); w += P.LETTERS[i][2] if i else P.SPACE
        size = min(float(l.getAttribute("size")), float(l.getAttribute("width")) / w); h = float(l.getAttribute("height")); print(s.encode("ascii", "replace").decode(), "size", round(size, 4), "width", round(size * w, 3))
        for i, x in line:
            if not i: continue
            _, p, n, u, ii, _ = lib[i - 1]; p = (np.array(p).reshape(-1, 3) * (size, size, 1) + (t[0] + (x - w / 2) * size, t[1] + h - size / 2, t[2])).ravel().tolist()
            r.append(dict(key="p", tex=None, nm=None, solid=((30, 24, 20), .2, .5), x=0, y=0, z=0, turn=0, p=p, n=n, u=u, i=ii))
    return r
if __name__ == "__main__":
    json.dump(objs("computerDesk") + objs("financeDesk"), open("scene.json", "w")); shot.shoot([("icon=computerDesk", B + "icon_computerDesk.png"), ("icon=financeDesk", B + "icon_financeDesk.png")])
    json.dump(objs("computerDesk"), open("scene.json", "w")); shot.shoot([("cam=.9,1.75,2.5,0,.8,0", "/tmp/r1.png"), ("cam=-1.4,1.7,-2.2,0,.7,0", "/tmp/r2.png")])
    json.dump(objs("financeDesk"), open("scene.json", "w")); shot.shoot([("cam=.8,1.7,2.1,0,.8,0", "/tmp/r3.png"), ("cam=.75,1.35,.95,.55,.78,0", "/tmp/r4.png")])
    json.dump(objs("tractorDisplay") + plaque(), open("scene.json", "w")); shot.shoot([("cam=.35,.85,2.0,0,.62,0", "/tmp/r5.png"), ("cam=0,.55,.95,0,.52,0", "/tmp/r6.png")])
    o = Image.new("RGB", (1408, 1216))
    for i in range(6): o.paste(Image.open(f"/tmp/r{i+1}.png").convert("RGB").resize((700, 400)), ((i % 2) * 708, (i // 2) * 408))
    o.save("/tmp/rs.png")
