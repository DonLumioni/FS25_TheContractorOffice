import json, numpy as np, walls as w, decor as dc, rest as R, os
from PIL import Image
exec(open('preview.py').read().split('def entry(')[0].split('import json, numpy as np, walls as w, decor as dc')[1])
T=R.textures()
for k,im in T.items(): im.save(f"tex/{k}.png")
maps,ln,lg=dc.leather_maps(); ln.save("tex/ln.png")
S={"brass":((184,147,74),1,.3),"alu":((196,199,203),.9,.35),"steel":((150,154,160),.9,.35),"black":((24,24,26),0,.4),"key":((52,52,56),0,.6),
   "beige":((214,210,196),0,.4),"paperw":((244,244,238),0,.8),"green":((24,128,70),0,.35),"red":((172,28,26),0,.3),"blue":((32,70,160),0,.3),
   "yellow":((232,188,30),0,.25),"purple":((90,44,120),0,.2),"orange":((226,108,26),0,.2),"maroon":((110,30,34),0,.2),"ceramic":((238,236,230),0,.12),
   "coffee":((68,40,22),0,.2),"cream":((222,208,174),0,.6),"brown":((86,50,28),0,.55),"leather":((88,34,30),0,.42),"baize":((24,108,62),0,.95),
   "ash":((206,166,110),0,.4),"water":((150,196,220),.1,.05),"cabinet":((132,146,120),0,.55),"mirror":((186,204,214),.35,.12),"paint":((214,210,200),0,.95)}
def entry(M,x=0,y=0,z=0,turn=0):
    out=[]
    for n,m in M.items():
        if not m.T: continue
        tex="timber" if n=="timber" else n if n in T else None
        out.append(dict(mat=n,tex=tex,nm="tn" if n=="timber" else "ln" if n=="leather" else None,solid=S.get(n,((200,0,200),0,.5)),x=x,y=y,z=z,turn=turn,
            p=[round(float(v),4) for a in m.V for v in a[0]],n=[round(float(v),3) for a in m.V for v in a[1]],u=[round(float(v),4) for a in m.V for v in a[2]],i=[v for t in m.T for v in t]))
    return out
def slab(c,size,mat):
    M=dc.new(); dc.cbox(M[mat],c,size,.006); return M
def wall(y=2.8,z=-.6,w_=7): return entry(slab((0,y/2,z),(w_,y,.05),"paint"))
S_={}
# desk kit on a long desk-height table
a=wall()+entry(R.table_long(2.5,.9))
for f,x,z,t in ((R.computer,-.75,-.05,.12),(R.laptop,.06,.12,-.1),(R.printer,.80,-.12,-.18),(R.radio,.18,-.28,0)): a+=entry(f(),x,.776,z,t)
a+=entry(R.wastebin(),1.50,0,-.30)
S_["desk"]=(a,(.55,1.8,3.15),(.05,.74,0))
a=wall(2.8,-1.0)+entry(R.walltv(),.55,1.85,-.975)+entry(R.table_round(),-1.15,0,.0)+entry(R.chair(),-1.15,0,-.62)+entry(R.chair(),-1.85,0,.15,1.4)
a+=entry(R.table_long(),.95,0,-.1)+entry(R.chair(),.55,0,.55,3.1416)+entry(R.chair(),1.40,0,.55,3.0)+entry(R.chair(),1.0,0,-.68)
S_["meeting"]=(a,(1.0,2.35,4.9),(-.05,.82,0))
a=wall(2.8,-1.35,9)+entry(R.pooltable(),-1.55,0,.25,.18)+entry(R.tvstand(),.55,0,-1.05)+entry(R.coffee_table(),.55,0,.35)+entry(R.coffee_station(),1.95,0,-1.0)+entry(R.cooler(),2.75,0,-1.0)+entry(R.dining_table(),2.45,0,.75,-.15)
S_["staff"]=(a,(.9,2.55,6.0),(.35,.62,-.15))
a=wall(2.8,-.30)+entry(R.toilet(),-1.55,0,.02,.35)+entry(R.washbasin(),-.55,0,-.02)+entry(R.firstaid(),.45,1.55,-.275)+entry(R.extinguisher(),.45,0,-.12)
a+=entry(R.clock(),1.35,1.75,-.275)+entry(w.panel_wall(1.0),1.35,0,-.21) if False else entry(R.clock(),1.20,1.55,-.275)
S_["wash"]=(a,(.35,1.65,3.6),(-.1,.95,-.1))
def build(n,T_): return n
for n,(data,cam,look) in S_.items(): json.dump(data,open(f"all_{n}.json","w"))
# wash scene rebuilt plainly, and the painted dividers
a=wall(2.8,-.30)+entry(R.toilet(),-1.55,0,.02,.35)+entry(R.washbasin(),-.55,0,-.02)+entry(R.firstaid(),.45,1.55,-.275)+entry(R.extinguisher(),.45,0,-.12)+entry(R.clock(),1.20,1.55,-.275)
json.dump(a,open("all_wash.json","w"))
def painted(M):
    out=entry(M)
    for o in out:
        if o["mat"]=="timber": o.update(tex=None,nm=None,solid=((226,220,204),0,.6))
    return out
def shift(o,x): return [dict(e,x=x) for e in o]
a=shift(painted(w.panel_wall(2.0)),-2.05)+shift(painted(w.panel_door(-.75)),0)+shift(painted(w.panel_window()),2.05)
json.dump(a,open("all_paint.json","w"))
CAMS={n:(c,l) for n,(d,c,l) in S_.items()}; CAMS["paint"]=((2.6,2.1,7.4),(0,1.15,0))
json.dump(CAMS,open("cams.json","w"))
