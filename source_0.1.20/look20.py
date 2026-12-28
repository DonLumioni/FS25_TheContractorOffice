"""Pictures of the pieces of 0.1.20.0. Arguments: names of views."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); PICK = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = [HERE, "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
import look, fitlib; fitlib.reg(globals(), look); F = dict(fitlib.FIT)
wall = lambda z=0: [dict(key="r", tex=None, nm=None, solid=((228, 224, 214), 0, .9), x=0, y=0, z=0, turn=0, p=[-6, 0, z, 6, 0, z, 6, 3, z, -6, 3, z], n=[0, 0, 1] * 4, u=[0] * 8, i=[0, 1, 2, 0, 2, 3])]
if "old" in PICK: go(FLOOR + wall(-.45) + at(F["coatStand"](), -1.6) + at(F["coatPegs"](), .7) + at(F["rangeCooker"](), 2.9), [("cam=-1.4,1.5,2.0,-1.6,1.2,0,42", "/tmp/o1.png"), ("cam=.5,1.5,2.0,.2,1.4,0,42", "/tmp/o2.png"), ("cam=2.9,1.6,2.0,2.9,.95,0,42", "/tmp/o3.png")])
import refit20 as X, time
ARTS = "/tmp/art20"; os.makedirs(ARTS, exist_ok=True)
if "art" in PICK: [fn().save(f"{ARTS}/{n}.png", compress_level=1) for n, fn in X.ART.items()]
MOD_ = HERE + "/new/office"
def look_(n):
    q = X.LOOKS[n]
    if not isinstance(q, dict): return dict(tex=None, nm=None, solid=q)
    p = os.path.basename(q["tex"])[:-4]; a = f"{ARTS}/{p}.png"; im = Image.open(a) if os.path.exists(a) else Image.open(f"{MOD_}/{q['tex'][3:]}").convert("RGB")
    if os.path.exists(a): im = im.convert("RGB")
    im.transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{p}.png", compress_level=1) if os.path.exists(a) else im.transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{p}.png", compress_level=1); nm = q.get("nm")
    if nm: Image.open(f"{ARTS}/{nm}.png" if os.path.exists(f"{ARTS}/{nm}.png") else f"{MOD_}/images/art/{nm}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{nm}.png", compress_level=1)
    return dict(tex="y_" + p, nm=nm and "y_" + nm, solid=((0, 0, 0), 0, 1 - q.get("shine", .15)))
part = lambda m, k: dict(k, key="r", x=0, y=0, z=0, turn=0, p=[float(v) for p, _, _ in m.V for v in p], n=[float(v) for _, n, _ in m.V for v in n], u=[float(v) for _, _, u in m.V for v in u], i=[int(v) for t in m.T for v in t])
made = lambda k: [part(m, look_(n)) for n, m in X.ITEMS[k]()[0]]
if "new" in PICK: go(FLOOR + wall(-.45) + at(made("coatStand"), -1.6) + at(made("rangeCooker"), 0) + at(made("radioBase"), 1.6), [("cam=-1.35,1.5,1.7,-1.6,1.25,0,44", "/tmp/o1.png"), ("cam=.35,1.6,1.8,0,.85,0,42", "/tmp/o2.png"), ("cam=1.75,1.1,.8,1.6,.95,0,42", "/tmp/o3.png")])
if "close" in PICK: go(FLOOR + wall(-.45) + at(made("coatStand"), 0), [("cam=.12,1.55,.95,0,1.42,0,42", "/tmp/o1.png"), ("cam=-.35,1.2,1.0,0,1.08,0,42", "/tmp/o2.png"), ("cam=.8,1.75,.5,0,1.4,0,44", "/tmp/o3.png")])
if "icons" in PICK:
    for k in X.ITEMS: go([dict(q, key="icon") for q in made(k)], [("icon=icon", f"{HERE}/icon_{k}.png")])
if "backs" in PICK:       # from behind, with the backs as they are in the finished model files
    import re, gallery as ga
    boxes = {"jobBoard": ((0, 1.55, .03), (1.40, 1.02, .06))}
    def slabs(k, objs):
        P = np.concatenate([np.array(o["p"]).reshape(-1, 3) + (o["x"], o["y"], o["z"]) for o in objs]); lo, hi = P.min(0), P.max(0); C, D = boxes.get(k, ((lo + hi) / 2, hi - lo)); print(k, np.round(C, 3), np.round(D, 3)); res = []
        for q in re.findall(r'<Shape name="back"[^>]*translation="([^"]+)" rotation="0 0 ([\d.]+)" scale="([^"]+)"', open(f"{MOD_}/i3d/{k}.i3d").read()):
            m = X.new()["b"]; dc.cbox(m, C, D, .0001); t, s, a = np.array(q[0].split(), float), np.array(q[2].split(), float), math.radians(float(q[1])); R_ = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); m.V = [(tuple(R_ @ (np.array(p) * s) + t), n, u) for p, n, u in m.V]
            res.append(part(m, dict(tex=None, nm=None, solid=((146, 110, 74), 0, .88))))
        return res
    S_ = []
    for i, k in enumerate(("jobBoard", "whiteboard", "wallClock", "noticeboard")): o = F[k](); S_ += at(o + slabs(k, o), (i - 1.5) * 1.75)
    ph, bx = ga.set_one(); boxes["wallPictures"] = ((0, 1.505, .005), (2.37, .63, .02)); 
    go(FLOOR + S_, [("cam=0,1.6,-4.6,0,1.5,0,52", "/tmp/s1.png"), ("cam=0,1.6,4.6,0,1.5,0,52", "/tmp/s2.png")])
if "pegs" in PICK:
    import outdoor; old = outdoor.garments.coat; outdoor.garments.coat = lambda M, x, y, z, k, s=1.0, t=0.0: X.hang(M, x, y, z - .004, t) if k == "olive" else old(M, x, y, z, k, s, t); keep = dict(X.LOOKS); X.LOOKS.update(outdoor.LOOKS); go(FLOOR + wall() + [part(m, look_(n)) for n, m in outdoor.ITEMS["coatPegs"]()[0]], [("cam=-.2,1.5,2.7,-.2,1.1,0,48", "/tmp/s3.png")])
