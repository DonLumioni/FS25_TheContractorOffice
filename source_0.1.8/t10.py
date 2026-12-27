"""Renders the pool table and the cue stand from the built files. Arguments: view or icon."""
import sys, shot
import test3 as T3
from test3 import *
from PIL import Image, ImageDraw, ImageFont
src = open("t8.py").read(); S = "new3/"; exec(src[src.index("def built3"):src.index('K = "table')])
def colour(objs, name, file): Image.open(S + file).convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{name}_x.png"); return [dict(o, tex=name + "_x") if o["tex"] == name else o for o in objs]
P, Q = built3("poolTable"), built3("cueStand")
for o in P + Q:
    if o["tex"] in ("balls", "cues") or "cue" == o.get("name"): o["solid"] = ((0, 0, 0), 0, .1)
if sys.argv[1] == "view":
    go(P, [("cam=1.0,2.15,2.05,.05,.70,.0", "p1.png"), ("cam=.02,1.02,.35,.62,.78,-.02", "p2.png"), ("cam=-.55,1.12,-.12,-.95,.78,-.46", "p3.png")])
    go(Q, [("cam=.95,1.35,3.0,0,.76,0", "p4.png"), ("cam=.45,1.0,.85,0,.38,0", "p5.png")])
    go(colour(P, "cloth", "images/colour/officeCloth_2.dds"), [("cam=1.9,1.6,1.5,0,.62,0", "p6.png")]); go(colour(P, "cloth", "images/colour/officeCloth_3.dds"), [("cam=1.9,1.6,1.5,0,.62,0", "p7.png")]); go(colour(Q, "board", "images/colour/officeStand_2.dds"), [("cam=.45,1.0,.85,0,.38,0", "p8.png")])
    im = Image.new("RGB", (1800, 2060))
    for i in range(8): im.paste(Image.open(f"p{i+1}.png").convert("RGB").resize((896, 512)), ((i % 2) * 900, (i // 2) * 515))
    im.save("p.png")
else:
    h = open("render.html").read().replace(")*.93)", ")*1.12)"); open("render.html", "w").write(h)
    go(P + Q, [("icon=poolTable", "icon_poolTable.png"), ("icon=cueStand", "icon_cueStand.png")])
