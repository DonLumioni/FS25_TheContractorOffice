"""Pictures and shop icons of the workshop corner, certificates, darts, jukebox and coffee cabinet. Arguments: names of views, or icons. Reads the finished pictures in /tmp/art."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); PICK = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = [HERE, "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
import look, fitlib, fittings as X; fitlib.reg(globals(), look); F = dict(fitlib.FIT); MOD_ = HERE + "/new/office"
from PIL import ImageDraw, ImageFont
def look_(n):
    q = X.LOOKS[n]
    if not isinstance(q, dict): return dict(tex=None, nm=None, solid=q)
    p = os.path.basename(q["tex"])[:-4]; a = f"/tmp/art/{p}.png"; f = f"tex/y_{p}.png"
    if os.path.exists(a): im = Image.open(a); im = im.convert("RGBA" if q.get("alpha") else "RGB").transpose(Image.FLIP_TOP_BOTTOM)
    else: im = Image.open(f"{MOD_}/{q['tex'][3:]}").convert("RGBA" if q.get("alpha") else "RGB").transpose(Image.FLIP_TOP_BOTTOM)
    im.save(f, compress_level=1); nm = q.get("nm")
    if nm: Image.open(f"{MOD_}/images/art/{nm}.dds").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/y_{nm}.png")
    return dict(tex="y_" + p, nm=nm and "y_" + nm, solid=((0, 0, 0), 0, 1 - q.get("shine", .15)), **(dict(alpha=.99) if q.get("alpha") else {}))
part = lambda m, k: dict(k, key="r", x=0, y=0, z=0, turn=0, p=[float(v) for p, _, _ in m.V for v in p], n=[float(v) for _, n, _ in m.V for v in n], u=[float(v) for _, _, u in m.V for v in u], i=[int(v) for t in m.T for v in t])
SHOW = {"jukebox": ("lit",), "certificateWall": ("papers",), "coffeeStation": ()}
def made(key, on=True):
    order, groups = X.ITEMS[key](); res = [part(m, look_(n)) for n, m in order]
    for g, rows in groups.items():
        if key == "jukebox": rows = rows[:1] if g == ("lit" if on else "unlit") else []
        if key == "coffeeStation" and not on: rows = []
        res += [part(m, look_(k)) for _, m, k in rows]
    if key == "partsCounter" and os.path.exists(HERE + "/sample_parts.png"): res.append(quad_(.18, 1.31, .640, .400, .317, Image.open(HERE + "/sample_parts.png"), "s_parts"))
    if key == "certificateWall":
        f = lambda s, w="": ImageFont.truetype(f"/usr/share/fonts/truetype/liberation/LiberationSerif-{w or 'Bold'}.ttf", s)
        for i, (n, c) in enumerate((("Callum Reid", "Safe Spraying"), ("Ellie Marsh", "Tractor Mechanic"), ("Sam Doyle", "Diagnostics"), ("Megan Price", "Body Repair"), ("Joe Cooper", "Stores Keeper"))[:5]): x, y = X.CERTS[i]; im = Image.new("RGB", (1400, 200), (249, 244, 229)); ImageDraw.Draw(im).text((700, 100), n, font=f(140), fill=(24, 34, 60), anchor="mm"); res.append(quad_(x, y + .0145, .26, .030, .0136, im, f"n{i}")); im = Image.new("RGB", (1400, 200), (249, 244, 229)); ImageDraw.Draw(im).text((700, 100), c, font=f(140), fill=(26, 78, 50), anchor="mm"); res.append(quad_(x, y - .0365, .24, .030, .0136, im, f"c{i}"))
    return res
def quad_(x, y, w, h, z, im, name): im.convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{name}.png"); return dict(key="r", tex=name, nm=None, solid=((0, 0, 0), 0, .6), x=0, y=0, z=0, turn=0, p=[x - w / 2, y - h / 2, z, x + w / 2, y - h / 2, z, x + w / 2, y + h / 2, z, x - w / 2, y + h / 2, z], n=[0, 0, 1] * 4, u=[0, 0, 1, 0, 1, 1, 0, 1], i=[0, 1, 2, 0, 2, 3])
for k in X.ITEMS: F[k] = lambda k=k: made(k)
wall = lambda z=0: [dict(key="r", tex=None, nm=None, solid=((228, 224, 214), 0, .9), x=0, y=0, z=0, turn=0, p=[-6, 0, z, 6, 0, z, 6, 3, z, -6, 3, z], n=[0, 0, 1] * 4, u=[0] * 8, i=[0, 1, 2, 0, 2, 3])]
if "shop" in PICK: go(FLOOR + wall() + at(F["toolChest"](), -1.75) + at(F["workBench"](), 0) + at(F["oilStore"](), 1.95), [("cam=.1,1.6,4.6,.05,1.0,0,50", "/tmp/s1.png"), ("cam=-1.9,1.75,1.9,-1.4,.95,.2,48", "/tmp/s2.png"), ("cam=.5,1.7,1.7,.1,1.35,0,52", "/tmp/s3.png"), ("cam=1.9,1.6,2.7,1.95,.75,.3,46", "/tmp/s4.png")])
if "bench" in PICK: go(FLOOR + wall() + at(F["workBench"](), 0), [("cam=-.35,1.75,1.9,-.5,1.05,.2,42", "/tmp/s5.png"), ("cam=.6,1.6,1.4,.55,1.5,0,46", "/tmp/s6.png")])
if "counter" in PICK: go(FLOOR + wall(-.8) + F["partsCounter"](), [("cam=.5,1.65,3.0,0,.75,.3,42", "/tmp/s7.png")])
if "cert" in PICK: go(FLOOR + wall() + F["certificateWall"](), [("cam=.25,1.7,2.3,0,1.65,0,42", "/tmp/s8.png"), ("cam=-.45,1.8,.85,-.5,1.82,0,42", "/tmp/s9.png")])
if "games" in PICK: go(FLOOR + wall() + at(F["dartBoard"](), -.9) + at(F["jukebox"](), .9), [("cam=.1,1.6,3.6,0,1.15,0,44", "/tmp/s10.png"), ("cam=-.7,1.7,1.35,-.9,1.72,0,46", "/tmp/s11.png"), ("cam=1.25,1.35,1.9,.9,.95,.3,44", "/tmp/s12.png")])
if "brew" in PICK: go(FLOOR + wall(-.30) + F["coffeeStation"](), [("cam=.25,1.55,1.45,.0,1.02,0,44", "/tmp/s13.png"), ("cam=.6,1.35,.85,.25,1.0,-.05,40", "/tmp/s14.png")])
def film_(group, x, y, z, sx=1, sy=1, frame=4): o = part(group[frame][1], look_("steam" if "steam" in group[frame][0] else "smoke")); return dict(o, p=[v * (sx, sy, 1)[i % 3] + (x, y, z)[i % 3] for i, v in enumerate(o["p"])])
if "steam" in PICK:
    X.LOOKS["steam"] = dict(tex="../images/art/steam.dds", alpha=True, shine=.05); K, C = X.SPOUT, X.CUP; st = lambda w, h: [("steam", m, "") for _, m, _ in X.outdoor.film("steam", w, h, 0)]
    go(FLOOR + wall(-.30) + F["coffeeStation"]() + [film_(st(.26, .62), *K), film_(st(.13, .30), C[0], C[1] + .08, C[2] + .012, frame=9)], [("cam=.35,1.5,1.55,.02,1.12,0,44", "/tmp/s15.png")])
if "burner" in PICK:
    import pieces; M, fire = pieces.burner(); cold = X.new(); import random as rr; r_ = rr.Random(9); [pieces.log(cold, x, y, .0, .044 + r_.uniform(-.003, .003), .25, r_) for x, y in ((-.125, .300), (.005, .302), (.130, .300), (-.060, .376), (.068, .378))]
    X.LOOKS.update(iron=((30, 31, 33), .45, .5), hearth=((58, 62, 68), 0, .62), rail=((26, 27, 28), .3, .6)); b = [part(m, look_(n)) for n, m in M.items() if m.T]; c = [part(m, look_(n)) for n, m in cold.items() if m.T]
    go(FLOOR + wall(-.42) + at(b + [part(fire[3]["fire"], look_.__call__("fire") if "fire" in X.LOOKS else (X.LOOKS.update(fire=dict(tex="../images/art/officeFire.dds", shine=.05)), look_("fire"))[1])], -1.1) + at(b + c, 1.1), [("cam=0,1.35,3.4,0,.75,0,48", "/tmp/s16.png"), ("cam=1.2,.85,1.2,1.1,.48,0,40", "/tmp/s17.png")])
if "icons" in PICK:
    for k in (PICK[1:] or X.ITEMS): go([dict(q, key="icon") for q in F[k]()], [("icon=icon", f"{HERE}/icon_{k}.png")])
