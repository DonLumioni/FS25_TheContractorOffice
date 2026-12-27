"""Computer-rendered pictures of the mod's models laid out in rooms, for the GitHub page. Arguments: names of the pictures to make (default: all)."""
import sys, os, re, math; WANT = sys.argv[1:]; sys.argv = sys.argv[:1]
import shot
from t12 import *
from test3 import faces
import t12, test3 as T3, walls as w, rest as Rm, staff as sf, meeting as mt, chesterfield as cf, office as of, decor as dc
from PIL import Image
T3.S = S = "new3/"; NAME = "Green Valley Contracting"
src = open("t8.py").read(); exec(src[src.index("def built3"):src.index('K = "table')].replace('S + ', '"shotmod/" + '))
def flip(p, n): Image.open(S + "images/" + p).convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{n}.png"); return n
def plain(p, n): Image.open(S + "images/" + p).convert("RGB").save(f"tex/{n}.png"); return n
plain("leatherNormal.dds", "ln"); plain("brickNormal.dds", "bn"); plain("art/trimOak.dds", "oak"); plain("oak.dds", "floor"); plain("colour/officeLeather_1.dds", "red"); plain("art/rug.dds", "rugx"); flip("art/companyBadgeRound.dds", "badge")
def mats(key):
    d = m.parse(S + f"i3d/{key}.i3d"); F = {x.getAttribute("fileId"): x.getAttribute("filename") for x in d.getElementsByTagName("File")}; out = {}
    for x in d.getElementsByTagName("Material"):
        n = x.getAttribute("name")[:-3]; t = x.getElementsByTagName("Texture"); sp = (x.getAttribute("specularColor") or ".4 1 0").split()
        if t: p = F[t[0].getAttribute("fileId")][10:]; tile = any(k in p for k in ("panelWalnut", "trimOak", "brick", "cork", "colour/", "oak")); out[n] = dict(tex=(plain if tile else flip)(p, "r_" + os.path.basename(p)[:-4]), nm={"timber": "tn", "brick": "bn", "leather": "ln"}.get(n), solid=((0, 0, 0), 0, 1 - float(sp[0])))
        else: out[n] = dict(tex=None, nm=None, solid=([round(255 * float(v) ** (1 / 2.2)) for v in x.getAttribute("diffuseColor").split()[:3]], float(sp[2]), 1 - float(sp[0])))
    return out
def obj(M, key, extra={}):
    M = M[0] if isinstance(M, tuple) else M
    pal = mats(key); pal.update(extra); out = []
    for n, q in M.items():
        if q.T and n in pal: out.append(dict(pal[n], key="r", x=0, y=0, z=0, turn=0, p=[float(v) for a in q.V for v in a[0]], n=[float(v) for a in q.V for v in a[1]], u=[float(v) for a in q.V for v in a[2]], i=[int(v) for t in q.T for v in t]))
        elif q.T: print("no material", key, n)
    return out
def at(objs, x=0, z=0, turn=0, y=0):
    c, s = math.cos(turn), math.sin(turn); out = []
    for o in objs:
        P = np.array(o["p"]).reshape(-1, 3); N = np.array(o["n"]).reshape(-1, 3); Q = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); out.append(dict(o, p=(P @ Q + [x, y, z]).round(4).ravel().tolist(), n=(N @ Q).round(3).ravel().tolist()))
    return out
def flat(x0, x1, z0, z1, y, tex, k, rough=.6): return [dict(key="r", tex=tex, nm=None, solid=((0, 0, 0), 0, rough), x=0, y=0, z=0, turn=0, p=[x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z0], n=[0, 1, 0] * 4, u=[x0 * k, z1 * k, x1 * k, z1 * k, x1 * k, z0 * k, x0 * k, z0 * k] if k else [0, 1, 1, 1, 1, 0, 0, 0], i=[0, 1, 2, 0, 2, 3])]
def mapped(M, side, y=None, cy=None, z=None):                       # the stand-in drawing the shop pictures use
    cwd = os.getcwd(); os.chdir(shot.R + "/models_0.0.12"); g = dict(mt.__dict__); t = open("/home/user/fs25_thecontractoroffice/models_0.0.12/meeting.py").read(); exec(t[t.index("def map_image"):], g); im = g["map_image"]().convert("RGB").crop((341, 0, 1707, 1365)); os.chdir(cwd); im.save("tex/mapx.png")
    return M
def lawn(): return []
def words_on(key, firm=NAME): L, C, s = run([], key); L.globals().firm = firm; s.officeAward.signature = "-"; L.globals().g_currentMission.environment.currentYear = 4; s.updateOfficeAward(s); return placed(L)
def chairs(): 
    M = of.captain() if hasattr(of, "captain") else Rm.chair(); return obj(M, "officeChair") if hasattr(of, "captain") else obj(M, "meetingChair")
def walls_(kind, xs, z, turn=0, x0=0):
    out = []
    for i, (fn, key) in enumerate(xs): out += at(obj(fn(), key), *( (x0 + i * 2, z) if not turn else (x0, z + i * 2)), turn)
    return out
def shoot(objs, views): go(objs, views)
h = open("render.html").read(); h = h.replace("W=icon?768:1400,H=icon?768:800", "W=icon?768:1920,H=icon?768:1080").replace("if(q.get('cam')){const c=q.get('cam').split(',').map(Number); cam=new T.PerspectiveCamera(32", "if(q.get('cam')){const c=q.get('cam').split(',').map(Number); cam=new T.PerspectiveCamera(c[6]||32").replace("d.position.set(-2.5,4,3)", "d.position.set(-1.5,5,4)")
open("render.html", "w").write(h); sh = open("shot.py").read(); shot.shoot.__globals__["__name__"]
import inspect; exec(inspect.getsource(shot.shoot).replace("def shoot(", "def big(").replace('"width":1400,"height":800', '"width":1920,"height":1080').replace("timeout=30000", "timeout=120000"), shot.__dict__); shot.shoot = shot.big
sf.badge = lambda *a, **k: None
def planks():
    im = Image.open("tex/floor.png").resize((512, 512)); r_ = np.random.default_rng(3); o = np.zeros((1024, 1024, 3)); a = np.asarray(im, float)
    for i in range(8):
        y = i * 128; q = np.roll(a, int(r_.integers(512)), 1)[int(r_.integers(380)):][:128]; q = np.tile(q, (1, 2, 1)); cut = int(r_.integers(200, 824)); k = np.where(np.arange(1024) < cut, r_.uniform(.36, .50), r_.uniform(.36, .50))[None, :, None]; o[y:y + 128] = q * k * [1.0, .86, .70]; o[y:y + 3] *= .35; o[y:y + 128, cut:cut + 3] *= .4
    Image.fromarray(o.clip(0, 255).astype("uint8")).save("tex/planks.png"); return "planks"
FLOOR = flat(-6, 6, -4, 6, .004, planks(), .8, .45)
PW = (lambda: w.panel_wall(2.0), "wallPanel"); PN = (w.panel_window, "wallPanelWindow"); BW = (lambda: w.brick_wall(2.0), "wallBrick"); BN = (w.brick_window, "wallBrickWindow")
def table():
    K = "tableBoardroomSet"; L, C, s = run([], K); L.globals().firm = NAME; s.officeAward.signature = "-"; s.updateOfficeAward(s); o = built3(K)
    mapped(None, 0); o = [dict(q, tex="mapx", u=[0, 1, 1, 1, 1, 0, 0, 0]) if q["tex"] == "map" else q for q in o]; return o + placed(L) + faces(K, "generic")
def boardroom():
    o = FLOOR + walls_("p", [PW, PN, PW, PW, PN], -2.9, 0, -4) + walls_("p", [PW, PW, PW], -1.9, math.pi / 2, -5)
    o += table(); ch = chairs()
    for x, z, t in ((-1.15, -1.25, 0), (0, -1.4, 0), (1.15, -1.25, 0), (-1.2, 1.3, math.pi), (1.25, 1.3, math.pi), (-2.65, 0, math.pi / 2), (2.65, 0, -math.pi / 2)): o += at(ch, x, z, t)
    o += at(built("trophies") + words_on("trophies"), 0, -2.58) + at(built("tractorDisplay") + words_on("tractorDisplay"), -4, -2.45, .25)
    W, *_ = weather("weatherScreen", MIX); o += at(built("weatherScreen", {"screenPic": flip("art/s_weather.dds", "wboard")}) + placed(W), 2.05, -2.80)
    return o
def staffroom():
    o = FLOOR + walls_("b", [BW, BN, BW, BN, BW], -2.9, 0, -4) + walls_("b", [BW, BW, BW], -1.9, math.pi / 2, -5)
    P = [dict(q, tex=plain("colour/officeCloth_2.dds", "blue")) if q["tex"] == "cloth" else q for q in built3("poolTable")]; o += at(P, -2.0, .1, .10)
    o += at(built3("cueStand"), -4.55, -2.45); L, C, s = run(["Dave Hughes", "Sarah Marshall", "Tom Fitzgerald"]); o += at(obj(sf.lockers() and moved(sf.lockers(), -.25), "lockers") + placed(L), 4.1, -2.5)
    o += at(obj(cf.chesterfield(3), "sofaThree"), 1.9, -2.2) + at(obj(Rm.coffee_table(), "coffeeTable") + faces("coffeeTable", "generic"), 1.95, -.95)
    o += at(signs(), 0, -2.80); return o
def moved(M, dz): out = dc.new(); dc.place(out, M, t=(0, 0, dz)); return out
def signs():
    M = dc.new(); [dc.cbox(M["timber"], (x, y + 1.6, .02), (a, b, .05), .008) for x, y, a, b in ((0, .42, .90, .06), (0, -.42, .90, .06), (.42, 0, .06, .90), (-.42, 0, .06, .90))]
    return obj(M, "wallPanel") + [quad(0, 1.6, .80, .80, .012, "badge")]
def lockers():
    L, C, s = run(["Dave Hughes", "Sarah Marshall", "Tom Fitzgerald"]); return FLOOR + walls_("b", [BW, BW, BW, BW], -.32, 0, -3) + obj(moved(sf.lockers(), -.25), "lockers") + placed(L)
SHOTS = {"boardroom": (boardroom, {"boardroom": "cam=1.6,2.25,4.7,-.1,.72,-.8,43", "table": "cam=.75,1.95,1.75,.1,.76,.06,40", "cabinet": "cam=.55,1.75,-.35,0,1.42,-2.6,38"}),
         "staffroom": (staffroom, {"staffroom": "cam=.3,2.1,4.6,-.05,.82,-.9,48", "pool": "cam=-.55,1.75,1.75,-2.15,.75,-.35,42"}), "lockers": (lockers, {"lockers": "cam=.15,1.7,1.9,.05,1.45,0,34"})}
if __name__ == "__main__":
    for n in WANT or SHOTS: fn, v = SHOTS[n]; go(fn(), [(c, f"room_{k}.png") for k, c in v.items()]); print(n, "done")
