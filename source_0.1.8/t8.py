"""Renders the laid-out table with the logos and company name placed by the scripts."""
from test3 import *
from PIL import Image, ImageDraw, ImageFont
def built3(key):
    d = m.parse(S + f"i3d/{key}.i3d"); sets = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}; F = {x.getAttribute("fileId"): x.getAttribute("filename") for x in d.getElementsByTagName("File")}; mats = {x.getAttribute("materialId"): x for x in d.getElementsByTagName("Material")}; out = []
    for n in kids(kids(kids(d.getElementsByTagName("Scene")[0])[0])[0]):
        s = sets[n.getAttribute("shapeId")]; name = n.getAttribute("name"); g = lambda a: np.array([[float(q) for q in (v.getAttribute(a) or "0 0").split()] for v in s.getElementsByTagName("v")]); P = g("p"); N = g("n"); T = np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")])
        f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); bad = ((f * N[T].mean(1)).sum(1) < -1e-9).sum(); assert np.isfinite(P).all() and np.isfinite(N).all()
        if bad: print("facing", name, bad, len(T))
        q = mats[n.getAttribute("materialIds")]; o = dict(key=key, tex=None, nm=None, solid=((0, 0, 0), 0, .5), x=0, y=0, z=0, turn=0, p=P.ravel().tolist(), n=N.ravel().tolist(), u=g("t0").ravel().tolist(), i=T.ravel().tolist()); tx = q.getElementsByTagName("Texture")
        if name == "timber": o.update(tex="panelWalnut", nm="tn")
        elif tx: p_ = F[tx[0].getAttribute("fileId")][3:]; Image.open(S + p_).convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{name}.png"); o["tex"] = name
        else: sp = q.getAttribute("specularColor").split(); o["solid"] = ([round(255 * float(v) ** (1 / 2.2)) for v in q.getAttribute("diffuseColor").split()[:3]], float(sp[2]), 1 - float(sp[0]))
        out.append(o)
    return out
K = "tableBoardroomSet"; L, C, s = award(K, "Green Valley Contracting", 4); text = placed(L); base = built3(K) + text; o = base + faces(K, "generic")
if "view" in sys.argv:
    go(o, [("cam=0,2.3,2.6,0,.7,.05", "b1.png"), ("cam=-1.15,1.6,.95,-1.12,.75,.02", "b2.png"), ("cam=.95,1.45,.85,.85,.75,.08", "b3.png"), ("cam=.1,1.25,1.25,.1,.76,.45", "b4.png")]) 
    im = Image.new("RGB", (1800, 1030))
    for i in range(4): im.paste(Image.open(f"b{i+1}.png").convert("RGB").resize((900, 514)), ((i % 2) * 900, (i // 2) * 515))
    im.save("b.png")
else:
    for q in o: q["key"] = K
    go(o, [(f"icon={K}", f"icon_{K}.png")])
