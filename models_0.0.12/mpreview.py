import json, numpy as np, walls as w, decor as dc, meeting as mt, gallery as ga, os
from PIL import Image
exec(open('preview.py').read().split('def entry(')[0].split('import json, numpy as np, walls as w, decor as dc')[1])
T=mt.textures()
here=os.getcwd(); os.chdir("../co10")
for n in ("harvest","forager","sprayer"): T["ph_"+n]=ga.photo(n)
os.chdir(here)
for k,im in T.items(): im.convert("RGB").save(f"tex/{k}.png")
S={"brass":((184,147,74),1,.3),"alu":((196,199,203),.9,.35),"black":((28,28,30),0,.5),"red":((188,36,30),0,.35),"blue":((30,74,170),0,.35),
   "yellow":((236,190,30),0,.35),"green":((34,132,66),0,.35),"white_plastic":((244,244,240),0,.4),"paint":((214,210,200),0,.95)}
def entry(M,x=0,y=0,z=0):
    out=[]
    for n,m in M.items():
        if not m.T: continue
        tex="timber" if n=="timber" else n if n in T else None
        out.append(dict(mat=n,tex=tex,nm="tn" if n=="timber" else None,solid=S.get(n,((0,0,0),0,.8)),x=x,y=y,z=z,turn=0,
            p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    return out
pos={"jobboard":(-.82,2.02),"whiteboard":(.86,2.05),"noticeboard":(-.82,.74),"wallmap":(.90,.70)}
a=[]
for n,f in mt.ITEMS:
    M,size=f(); print(n,size,sum(len(m.T) for m in M.values())); a+=entry(M,*pos[n])
wallm=dc.new(); dc.cbox(wallm["paint"],(0,1.4,-.03),(6.0,2.8,.05),.004); a+=entry(wallm)
json.dump(a,open("meeting.json","w"))
