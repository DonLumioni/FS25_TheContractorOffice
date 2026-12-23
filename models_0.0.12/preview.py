import json, numpy as np, walls as w, decor as dc
from PIL import Image
def soft(im,k=1.0):
    a=np.asarray(im.convert("RGB"),float); m=a.mean((0,1)); return Image.fromarray(np.clip((m+(a-m)*.55)*k,0,255).astype(np.uint8))
shade,tn,tg=dc.timber_maps(); tn.save("tex/tn.png"); soft(dc.timber_colour(shade,dc.TIMBERS[1][1])).save("tex/timber.png")
soft(dc.timber_colour(shade,dc.TIMBERS[2][1]),.82).save("tex/oak.png")
b,bn=w.brick_maps(); from PIL import ImageEnhance as E; E.Brightness(E.Color(b).enhance(.78)).enhance(.86).save("tex/brick.png"); bn.save("tex/bn.png")
def soft(im,k=1.0):
    a=np.asarray(im.convert("RGB"),float); m=a.mean((0,1)); return Image.fromarray(np.clip((m+(a-m)*.55)*k,0,255).astype(np.uint8))
def entry(M,x,z,turn=0,wood="timber"):
    out=[]
    for k,m in M.items():
        if not m.T: continue
        tex={"timber":wood,"brick":"brick"}.get(k); nm={"timber":"tn","brick":"bn"}.get(k)
        out.append(dict(mat=k,tex=tex,nm=nm,solid=((184,147,74),1,.3) if k=="brass" else ((0,0,0),0,.5 if k=="timber" else .9),x=x,y=0,z=z,turn=turn,
            p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    return out
a=entry(w.panel_wall(2.0),-2.05,0)+entry(w.panel_door(-.75),0,0)+entry(w.panel_window(),2.05,0)
json.dump(a,open("panel.json","w"))
a=entry(w.brick_wall(2.0),-2.05,0,wood="oak")+entry(w.brick_door(-.75),0,0,wood="oak")+entry(w.brick_window(),2.05,0,wood="oak")
json.dump(a,open("brick.json","w"))
for n in ("panel_wall","panel_window","panel_door"):
    M=getattr(w,n)(2.0) if n=="panel_wall" else getattr(w,n)(); print(n,sum(len(m.T) for m in M.values()))
