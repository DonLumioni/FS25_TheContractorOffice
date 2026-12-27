"""Mugs with the generic badge and a made-up player logo, using the game's picture orientation."""
from test2 import *
from PIL import Image, ImageDraw, ImageFont
Image.open(S + "images/art/companyBadgeRound.dds").convert("RGB").save("tex/badge.png")
p = Image.new("RGB", (512, 512), (24, 70, 40)); d = ImageDraw.Draw(p); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110)
for i, w in enumerate(("GREEN", "VALLEY")): d.text((256, 180 + i * 140), w, fill=(240, 220, 120), font=f, anchor="mm")
p.save("tex/player.png")
D = m.parse("full/i3d/officeOverlay.i3d"); SH = {s.getAttribute("name"): s for s in D.getElementsByTagName("IndexedTriangleSet")}
def faces(key, show):
    out = []
    for e in m.parse(S + f"xml/{key}.xml").getElementsByTagName("officeLogo")[0].getElementsByTagName("face"):
        if e.getAttribute("show") != show: continue
        s = SH[e.getAttribute("shape") + ("Turned" if show == "player" else "")]; at, r, sc = ([float(q) for q in e.getAttribute(a).split()] for a in ("translation", "rotation", "scale"))
        vs = s.getElementsByTagName("v"); g = lambda a: np.array([[float(q) for q in v.getAttribute(a).split()] for v in vs]); Rm = rot([math.radians(q) for q in r])
        P = g("p") * sc @ Rm.T + at; N = g("n") @ Rm.T; U = g("t0"); U[:, 1] = 1 - U[:, 1]
        out.append(dict(key="f", tex="badge" if show == "generic" else "player", nm=None, solid=((0, 0, 0), 0, .4), x=0, y=0, z=0, turn=0, p=P.ravel().tolist(), n=N.ravel().tolist(), u=U.ravel().tolist(), i=[int(q) for t in s.getElementsByTagName("t") for q in t.getAttribute("vi").split()]))
    return out
def raw(M):
    out = []
    for n, q in M.items():
        if q.T: out.append(dict(key="r", tex=None, nm=None, solid=((235, 232, 224) if n in ("white", "ceramic", "cream") else (90, 70, 50), 0, .4), x=0, y=0, z=0, turn=0, p=[float(v) for a in q.V for v in a[0]], n=[float(v) for a in q.V for v in a[1]], u=[0, 0] * len(q.V), i=[int(v) for t in q.T for v in t]))
    return out
if __name__ == "__main__":
    b = built("coffeeStation"); go(b + faces("coffeeStation", "generic"), [("cam=.25,1.25,.75,.02,.98,0", "m1.png")]); go(b + faces("coffeeStation", "player"), [("cam=.25,1.25,.75,.02,.98,0", "m2.png")])
