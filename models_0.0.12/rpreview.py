import json, numpy as np, walls as w, decor as dc, keyrack as kr
from PIL import Image
exec(open('preview.py').read().split('def entry(')[0].split('import json, numpy as np, walls as w, decor as dc')[1])
kr.atlas().save("tex/keys.png")
S={"brass":((184,147,74),1,.3),"steel":((196,198,200),1,.28),"black":((28,28,30),0,.45),"card":((225,212,180),0,.9)}
def entry(M,x=0,z=0):
    out=[]
    for n,m in M.items():
        if not m.T: continue
        tex={"timber":"timber","brick":"brick","tags":"keys"}.get(n); nm={"timber":"tn","brick":"bn"}.get(n)
        out.append(dict(mat=n,tex=tex,nm=nm,solid=S.get(n,((0,0,0),0,.45)),x=x,y=0,z=z,turn=0,
            p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    return out
M=kr.keyrack(); print(sum(len(m.T) for m in M.values()))
a=entry(M)
for cx in (-2,0,2): a+=entry(w.brick_wall(2.0),cx,-.052)
json.dump(a,open("rack.json","w"))
