"""Pictures of the office building from its own model file. Arguments: mod folder, folder of text models, then design:view,view (out, back, in, eye, icon) for each."""
import sys, os, re, math; MOD, TXT = map(os.path.abspath, sys.argv[1:3]); JOBS = [q.split(":") for q in sys.argv[3:]]; MINE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; sys.path.insert(0, MINE)
sys.path.insert(0, "/home/user/w/bd"); os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
WALL = int(os.environ.get("WALL", 1))
import look, fitlib, xml.dom.minidom as md; exec(open(MINE + "/designs.py").read())
h = open("render.html").read(); h = h.replace("left:-5,right:5,top:5,bottom:-5", "left:-13,right:13,top:13,bottom:-13").replace("d.position.set(-1.5,5,4)", "d.position.set(-7,15,10)").replace("PlaneGeometry(20,20)", "PlaneGeometry(90,90)").replace("color:0x8d8880", "color:0x7f8a72").replace("new T.Color(0xb9b4ac)", "new T.Color(0xc9d8e4)"); open("render.html", "w").write(h)
for n in ("officePlanks", "officeSlate"): Image.open(f"{MOD}/images/art/{n}.dds").convert("RGB").save(f"tex/o_{n}.png")
Image.open(f"{MOD}/images/colour/officeWalls_{WALL}.dds").convert("RGB").save("tex/o_brick.png"); Image.open(f"{MOD}/images/colour/officeWalls_{WALL}_normal.dds").convert("RGB").save("tex/bn.png")
def building(open_=0, cut=None, skip=()):
    d = md.parse(f"{TXT}/{KEY}.i3d"); files = {f.getAttribute("fileId"): f.getAttribute("filename") for f in d.getElementsByTagName("File")}; mt_ = {}
    for x in d.getElementsByTagName("Material"):
        t = x.getElementsByTagName("Texture"); sp = [float(v) for v in x.getAttribute("specularColor").split()]; c = [round(255 * float(v) ** (1 / 2.2)) for v in (x.getAttribute("diffuseColor") or "1 1 1 1").split()[:3]]; mt_[x.getAttribute("materialId")] = (x.getAttribute("name")[:-3], c, sp, os.path.basename(files[t[0].getAttribute("fileId")])[:-4] if t else None)
    sh = {s.getAttribute("shapeId"): s for s in d.getElementsByTagName("IndexedTriangleSet")}; out = []; ang = {m[0]: float(m[1]) for m in re.findall(r'<part node="(\w+)">.*?rotation="0 (-?\d+) 0"/></part>', open(f"{MOD}/xml/{KEY}.xml").read())}
    for n in d.getElementsByTagName("Shape"):
        if n.getAttribute("nonRenderable") == "true": continue
        s = sh[n.getAttribute("shapeId")]; V = s.getElementsByTagName("v"); g = lambda a, w: np.array([[float(x) for x in (v.getAttribute(a) or " ".join("0" * w)).split()] for v in V]); T = np.array([[int(x) for x in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]); name, c, sp, tex = mt_[n.getAttribute("materialIds")]
        if name in skip: continue
        P, N, U = g("p", 3), g("n", 3), g("t0", 2); q = n.parentNode
        if q.getAttribute("translation"):
            a = math.radians(ang[q.getAttribute("name")] * open_); R3 = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); P = P @ R3.T + [float(v) for v in q.getAttribute("translation").split()]; N = N @ R3.T
        if cut:                                      # cut level, triangle by triangle
            A, F = [], []
            for t in T:
                h_ = cut(P[t]); poly = []
                for i in range(3):
                    a, b = t[i], t[(i + 1) % 3]; ya, yb = P[a][1], P[b][1]; v = lambda q: np.r_[P[q], N[q], U[q]]
                    if ya <= h_: poly.append(v(a))
                    if (ya <= h_) != (yb <= h_): k = (h_ - ya) / (yb - ya); poly.append(v(a) + (v(b) - v(a)) * k)
                for i in range(1, len(poly) - 1): F.append((len(A), len(A) + i, len(A) + i + 1))
                A += poly
            if not F: continue
            A = np.array(A); P, N, U, T = A[:, :3], A[:, 3:6], A[:, 6:], np.array(F)
        o = dict(key="r", tex=None, nm=None, solid=(c, sp[2], 1 - sp[0]), x=0, y=0, z=0, turn=0, p=P.ravel().tolist(), n=N.ravel().tolist(), u=U.ravel().tolist(), i=T.ravel().tolist())
        if name == "glass": o.update(alpha=.28, solid=((150, 185, 200), .1, .08))
        elif tex: o.update(tex="o_" + tex, nm="bn" if name == "brick" else None, solid=((0, 0, 0), 0, 1 - sp[0]))
        out.append(o)
    return out
def sign(firm="YOUR COMPANY NAME"):
    k = DESIGNS[KEY]["kind"] == "inside" and .53 or 1
    x = md.parse(f"{MOD}/xml/{KEY}.xml"); f = x.getElementsByTagName("officeLogo")[0].getElementsByTagName("face")[0]; t = [float(v) for v in f.getAttribute("translation").split()]; a = x.getElementsByTagName("officeAward")[0]; p = [float(v) for v in a.getAttribute("translation").split()]; l = a.getElementsByTagName("line")[0]
    from PIL import ImageDraw, ImageFont; w, hh = 2.5, .30; im = Image.new("RGB", (1500, 180), (24, 62, 42)); ImageDraw.Draw(im).text((750, 90), firm, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 112), fill=(236, 214, 140), anchor="mm"); im.save("tex/signx.png"); w, hh = float(l.getAttribute("width")), float(l.getAttribute("width")) * .12; side = float(f.getAttribute("scale").split()[0])
    b = Image.new("RGB", (512, 512), (24, 62, 42)); q = Image.open(S + "images/art/companyBadgeRound.dds").convert("RGBA").resize((512, 512)); b.paste(q, (0, 0), q); b.transpose(Image.FLIP_TOP_BOTTOM).save("tex/signb.png"); return [quad(p[0], p[1], w, hh, p[2] + .004, "signx"), quad(t[0], t[1], side, side, t[2] + .004, "signb")]
fitlib.reg(globals(), look); CACHE = {}
def furniture():
    T = []
    for e in md.parse(f"{MOD}/xml/{KEY}.xml").getElementsByTagName("item"):
        n = os.path.basename(e.getAttribute("filename"))[:-4]; x, y, z = map(float, e.getAttribute("translation").split())
        if n not in CACHE: CACHE[n] = fitlib.FIT[n]()
        T += at(CACHE[n], x, z, math.radians(float(e.getAttribute("turn"))), y)
    return T
for KEY, v in JOBS:
    D = DESIGNS[KEY]; X, Z, H, GH, IN = D["x"], D["z"], D["height"], D["glassHeight"], D["kind"] == "inside"; OUT = f"/tmp/b_{KEY}_{WALL if WALL > 1 else str()}"; v = v.split(","); k = X / 7
    low = lambda q: (1.0 if not IN else 1.0) if (q[:, 2] > Z - .3).all() or (abs(q[:, 0]) > X - .3).all() else GH + .02
    cams = dict(out=f"cam={-9.5 * k},{3.6 * k + .4},{Z + 14.5 * k},.2,{1.9 * k + .3},0,38", back=f"cam={11.5 * k},{6.5 * k},{-Z - 12.5 * k},0,1.5,0,36")
    if IN: cams["out"] = f"cam={-6 * k - 1},{2.4},{Z + 9 * k + 1},0,1.15,0,42"
    if "out" in v or "back" in v: go(building(0) + sign() + (furniture() if IN or "flue" in D else []), [(cams[q], OUT + q + ".png") for q in ("out", "back") if q in v])
    if "open" in D: go(building(0) + sign() + furniture(), [(f"cam={-5 * k - 1},{3.4 + k},{Z + 8 * k + 1},0,.75,0,44", OUT + "out.png"), (f"cam={X * .15},1.7,{Z + 2.6},{-X * .1},1.05,{-Z},62", OUT + "eye.png")]); v = [q for q in v if q in ("icon", "top")]
    if "in" in v: go(building(1, low) + furniture(), [(f"cam={-1.5 * k},{13.5 * k + .3},{Z + 7.2 * k},{-.1 * k},.2,.1,40", OUT + "in.png")])
    if "eye" in v: go(building(1, lambda q: H - .02) + furniture(), [(D.get("eye", f"cam={-X + 1.0},1.75,{Z - .6},{X * .4},1.0,{-Z * .4},64"), OUT + "eye.png")])
    if "lounge" in v: go(building(1, lambda q: H - .02) + furniture(), [("cam=-.55,1.75,1.5,2.75,.85,-3.0,60", OUT + "lounge.png")])
    if "top" in v: go(building(0, None if "open" in D else low) + furniture(), [(f"cam=0,{X * 1.35},{Z + X * .95},0,0,.2,46", OUT + "top.png")])
    if "icon" in v: o = building(0) + sign(); [q.update(key="icon") for q in o]; go(o, [("icon=icon", OUT + "icon.png")])
