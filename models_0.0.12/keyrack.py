"""Machine key rack: walnut board, brass hooks and labels, keys with tags. Back at z=0, hangs at about eye level."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from decor import *
from walls import wood, moulding

NAMES=["TRACTOR 1","TRACTOR 2","TRACTOR 3","COMBINE","FORAGER","LOADER",
       "TELEHANDLER","SPRAYER","BALER","PICKUP","QUAD","MOWER",
       "WORKSHOP","GRAIN STORE","FUEL PUMP","YARD GATE","OFFICE","SPARE"]
W,H,Y=1.00,.90,1.45            # board size and centre height
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def atlas():
    """1024 square: rows 0-17 brass labels (left) and card tags (right), bottom strip the KEYS plate."""
    rng=np.random.default_rng(3); im=Image.new("RGB",(1024,1024),(190,154,80)); d=ImageDraw.Draw(im)
    def text(box,s,size,col):
        f=ImageFont.truetype(FONT,size)
        while d.textlength(s,font=f)>box[2]-box[0]-28: size-=2; f=ImageFont.truetype(FONT,size)
        d.text(((box[0]+box[2])/2,(box[1]+box[3])/2),s,font=f,fill=col,anchor="mm")
    cards=((232,220,188),(222,205,160),(236,230,210),(196,150,96))
    for i,n in enumerate(NAMES):
        y=i*48
        d.rectangle([0,y,511,y+47],fill=(188,152,78)); d.rectangle([5,y+4,506,y+43],outline=(120,92,40),width=3); text((0,y,512,y+48),n,32,(48,34,14))
        d.rectangle([512,y,1023,y+47],fill=cards[(i*5)%4]); text((512,y,1024,y+48),n,34,(30,34,60) if i%3 else (110,28,22))
    y=864
    d.rectangle([0,y,1023,1023],fill=(192,156,82)); d.rectangle([14,y+12,1009,1010],outline=(116,88,36),width=8); text((0,y,1024,1024),"MACHINE  KEYS",96,(44,30,10))
    a=np.asarray(im,float)
    n=np.asarray(Image.fromarray((rng.random((90,90))*255).astype(np.uint8)).resize((1024,1024),Image.BICUBIC),float)/255-.5
    return Image.fromarray(np.clip(a*(1+.20*n)[:,:,None],0,255).astype(np.uint8))

def label(M,cx,cy,z,w,h,box,tilt=0.0):
    x0,y0,x1,y1=[v/1024 for v in box]; ca,sa=math.cos(tilt),math.sin(tilt)
    P=[(cx+px*ca-py*sa, cy+px*sa+py*ca, z) for px,py in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
    quad(M["tags"],P,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)],(0,0,1))

def circle(m,c,r,t,n=20,k=8):
    tube(m,[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]) for a in np.linspace(0,2*math.pi,n+1)],t,k=k)

def key_bunch(M,x,y,z,i,rng):
    st=M["steel"]; br=M["brass"]; bk=M["black"]
    circle(st,(x,y-.014,z),.015,.0018)
    for j,(a,kind) in enumerate(zip((rng.uniform(-.34,-.14),rng.uniform(.14,.34)),((i%3),(i+1)%3))):
        if j==1 and i%4==3: continue
        ca,sa=math.cos(a),math.sin(a); zz=z+.004*j
        def P(u,v): return (x+u*ca+v*sa, y-.027+u*sa-v*ca, zz)                # v runs down the key
        m=br if kind==1 else st
        if kind==2:                                                            # ignition key, rubber head
            cbox(bk,P(0,.018),(.030,.038,.009),.004,tilt=a,pivot=P(0,.018))
            start=.036
        else:
            circle(m,P(0,.012),.012,.0032,16); start=.024
        tube(m,[P(0,start),P(0,start+.052)],.0032,k=8)
        for t,(dv,du) in enumerate(((.052,.010),(.042,.007),(.032,.009))):
            cbox(m,P(du/2,start+dv-.004),(du,.006,.003),.001,tilt=a,pivot=P(du/2,start+dv-.004))
    # card tag on a loop of string
    tx=x+rng.uniform(-.012,.012); ty=y-.140; tilt=rng.uniform(-.16,.16)
    tube(M["black"],[(x,y-.028,z+.008),(tx-.004,ty+.022,z+.012)],.0009,k=5)
    cbox(M["card"],(tx,ty,z+.010),(.098,.030,.002),.0008,tilt=tilt,pivot=(tx,ty,z+.010))
    label(M,tx,ty,z+.0115,.096,.028,(512,i*48,1024,i*48+48),tilt)

def keyrack():
    M=new(); t=M["timber"]; br=M["brass"]; rng=np.random.default_rng(8)
    wood(t,(0,Y,.012),(W,H,.024),.004)
    for x in (-W/2+.02,W/2-.02): wood(t,(x,Y,.038),(.04,H,.03),.010)
    wood(t,(0,Y-H/2+.02,.038),(W-.08,.04,.03),.010)
    for dy,hh,o in ((.015,.030,.02),(.042,.028,.05),(.066,.022,.075)): wood(t,(0,Y+H/2+dy-.02,.012+o/2),(W+o,hh,.024+o),.008)
    label(M,0,Y+H/2-.075,.0255,.50,.070,(0,864,1024,1023))
    for x in (-.265,.265): dome(br,(x,Y+H/2-.075,.025),(0,0,1),.008,.006)
    for row,ry in enumerate((1.715,1.505,1.295)):
        wood(t,(0,ry,.033),(W-.08,.046,.018),.006)
        for col in range(6):
            i=row*6+col; x=-.3825+.153*col
            label(M,x,ry+.004,.0425,.118,.026,(0,i*48,512,i*48+48))
            tube(br,[(x,ry-.018,.040),(x,ry-.030,.052),(x,ry-.040,.062),(x,ry-.036,.074),(x,ry-.026,.076)],.0032,k=8)
            dome(br,(x,ry-.026,.076),(0,1,0),.0048,.005)
            if i not in (4,13): key_bunch(M,x,ry-.031,.064,i,rng)
    wood(t,(0,Y-H/2-.012,.070),(W+.02,.026,.140),.006)                        # shelf
    for x in (-.36,.36):
        for dy,d in ((-.040,.09),(-.062,.05)): wood(t,(x,Y-H/2+dy+.004,d/2),(.030,.024,d),.006)
    top=Y-H/2+.001
    tube(M["black"],[(.19,top+.026,.085),(.31,top+.026,.085)],.022,k=16)                               # torch, lying down
    tube(M["black"],[(.30,top+.028,.085),(.35,top+.028,.085)],.028,k=16); tube(br,[(.345,top+.028,.085),(.358,top+.028,.085)],.029,k=16)
    cbox(br,(-.27,top+.032,.075),(.075,.064,.030),.010)                                                                 # padlock
    tube(M["steel"],[(-.294,top+.06,.075),(-.294,top+.080,.075),(-.27,top+.092,.075),(-.246,top+.080,.075),(-.246,top+.06,.075)],.007,k=10)
    lathe(br,(0,top,.075),[(.001,.004),(.075,.004),(.09,.022),(.094,.022),(.078,0),(.001,0)],36)                          # tray
    for a,x in ((.5,-.025),(-.4,.030)): circle(M["steel"],(x,top+.008,.075),.018,.002)
    return M
