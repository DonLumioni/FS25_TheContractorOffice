import json, numpy as np, walls as w, decor as dc, staff as sf
from PIL import Image
exec(open('preview.py').read().split('def entry(')[0].split('import json, numpy as np, walls as w, decor as dc')[1])
sf.atlas().save("tex/staff.png")
for n in ("jd","mf"): Image.open(f"brand/{n}.png").resize((1024,512),Image.LANCZOS).save(f"tex/{n}.png")
Image.open("../co10/photos/logo.png").convert("RGB").resize((1024,1024),Image.LANCZOS).save("tex/logo.png")
S={"tan":((188,132,62),0,.75),"brownb":((92,52,28),0,.5),"blackb":((24,22,22),0,.45),"welt":((150,104,56),0,.7),"lace":((52,36,22),0,.8),"tblack":((22,22,24),0,.85),"tgrey":((82,86,90),0,.85),"tgreen":((48,62,40),0,.85),"patch":((14,14,16),0,.75),"stitch":((190,150,60),0,.7),"jblack":((3,3,3),0,.6),"jd":((0,0,0),0,.6),"mf":((0,0,0),0,.6),"green":((40,108,48),0,.7),"yellow2":((240,196,24),0,.6),"red":((160,32,30),0,.65),"grey":((92,94,98),0,.65),"brass":((184,147,74),1,.3),"steel":((196,198,200),1,.3),"black":((28,28,30),0,.55),"locker":((104,116,108),.35,.45),"lockerdark":((44,50,48),.3,.6),
   "white":((232,232,226),0,.25),"yellow":((214,232,40),0,.7),"orange":((236,104,24),0,.65),"reflect":((196,200,204),.6,.3),
   "wax":((66,70,44),0,.55),"rubber":((48,68,44),0,.4),"mud":((112,86,58),0,.95)}
def entry(M,x=0,z=0):
    out=[]
    for n,m in M.items():
        if not m.T: continue
        tex={"timber":"oak","brick":"brick","labels":"staff","logo":"logo","jd":"jd","mf":"mf"}.get(n); nm={"timber":"tn","brick":"bn"}.get(n)
        out.append(dict(mat=n,tex=tex,nm=nm,solid=S.get(n,((200,0,200),0,.5)),x=x,y=0,z=z,turn=0,
            p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    return out
a=[]
for n,f,x in (("ppe",sf.ppe,-.78),("rack",sf.rack,.82)):
    M=f(); print(n,sum(len(m.T) for m in M.values())); a+=entry(M,x)
for cx in (-2,0,2): a+=entry(w.brick_wall(2.0),cx,-.052)
json.dump(a,open("boots.json","w"))
