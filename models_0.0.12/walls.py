"""Room dividers 2.4 m high: wood-panelled and exposed brick. Metres, y up."""
import math, numpy as np
from PIL import Image
from decor import *

T=.10
def wood(m,c,size,r=.004):
    """Chamfered timber with the grain running along the longer side."""
    k=len(m.V); cbox(m,c,size,r)
    if size[1]>size[0]: m.V[k:]=[(p,n,(u[1],u[0])) for p,n,u in m.V[k:]]
def moulding(m,x,y,w,h,s,prof):
    """Mitred moulding round a w x h opening, on the face looking towards s."""
    def corner(o,sx,sy,d): return np.array((x+sx*(w/2-o),y+sy*(h/2-o),s*d))
    for (a1,b1),(a2,b2) in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        P=np.array([[corner(o,a1,b1,d)*(1-t)+corner(o,a2,b2,d)*t for t in (0,1)] for o,d in prof])
        flip=normals_grid(P)[len(prof)//2,0][2]*s<0
        m.grid(P,[[(t*(w if b1==b2 else h),o*4) for t in (0,1)] for o,d in prof],flip=flip)
def bay(M,x0,x1,y0,y1,t=T):
    w,h=x1-x0,y1-y0; x,y=(x0+x1)/2,(y0+y1)/2; m=M["timber"]; rail=.075
    wood(m,(x,y,0),(w,h,t*.45),.001)
    for yy in (y0+rail/2,y1-rail/2): wood(m,(x,yy,0),(w-2*rail,rail,t),.004)
    for xx in (x0+rail/2,x1-rail/2): wood(m,(xx,y,0),(rail,h,t),.004)
    iw,ih=w-2*rail,h-2*rail
    for s in (-1,1):
        moulding(m,x,y,iw,ih,s,[(0,t/2),(.004,t/2+.006),(.014,t/2+.004),(.022,t/2-.010),(.030,t*.225)])
        if iw>.14 and ih>.14: wood(m,(x,y,s*(t*.225+.006)),(iw-.11,ih-.11,.020),.014)
def bays(M,x0,x1,y0,y1):
    n=max(int(round((x1-x0)/.62)),1); w=(x1-x0)/n
    for i in range(n): bay(M,x0+w*i,x0+w*(i+1),y0,y1)
def trims(M,x0,x1,parts=("skirt","dado","cornice")):
    m=M["timber"]; x,w=(x0+x1)/2,x1-x0
    if "skirt" in parts: wood(m,(x,.07,0),(w,.14,T+.035),.006); wood(m,(x,.15,0),(w,.022,T+.022),.008)
    if "dado" in parts: wood(m,(x,.95,0),(w,.045,T+.030),.010); wood(m,(x,.91,0),(w,.028,T+.012),.006)
    if "cornice" in parts:
        for y,hh,o,r in ((2.285,.030,.012,.010),(2.325,.050,.035,.018),(2.375,.050,.075,.014)): wood(m,(x,y,0),(w,hh,T+o),r)
def panel_wall(width=2.0):
    M=new(); a=width/2
    bays(M,-a,a,.14,.93); bays(M,-a,a,.93,2.27); trims(M,-a,a); return M
def sash(M,x0,x1,y0,y1):
    m=M["timber"]; x,y=(x0+x1)/2,(y0+y1)/2; w,h=x1-x0,y1-y0
    for yy in (y0+.022,y1-.022): wood(m,(x,yy,0),(w,.044,.05),.006)
    for xx in (x0+.022,x1-.022): wood(m,(xx,y,0),(.044,h,.05),.006)
    for i in (1,2): wood(m,(x0+w*i/3,y,0),(.018,h-.08,.03),.005)
    wood(m,(x,y,0),(w-.08,.018,.03),.005)
def panel_window():
    M=new(); m=M["timber"]
    bays(M,-1,1,.14,.93); trims(M,-1,1)
    bay(M,-1,-.84,.93,2.27); bay(M,.84,1,.93,2.27); bay(M,-.84,.84,2.02,2.27)
    wood(m,(0,.985,0),(1.74,.035,T+.07),.010)
    sash(M,-.84,0,1.0,2.02); sash(M,0,.84,1.0,2.02); return M
def door_leaf(M,w=1.06,h=2.09):
    """Six-panel door, brass knobs and hinges."""
    m=M["timber"]; br=M["brass"]; t=.045; st=.11
    for a,b in ((0,.22),(.86,1.0),(1.62,1.74),(h-.11,h)): wood(m,(0,(a+b)/2+.01,0),(w-2*st,b-a,t),.003)
    for x in (-w/2+st/2,w/2-st/2): wood(m,(x,h/2+.01,0),(st,h,t),.003)
    pw=(w-2*st-.09)/2
    for y0,y1 in ((.22,.86),(1.0,1.62),(1.74,h-.11)):
        y=(y0+y1)/2+.01; wood(m,(0,y,0),(.09,y1-y0,t),.003)
        for x in (-(pw+.09)/2,(pw+.09)/2):
            wood(m,(x,y,0),(pw,y1-y0,t*.35),.001)
            for s in (-1,1):
                moulding(m,x,y,pw,y1-y0,s,[(0,t/2),(.004,t/2+.006),(.014,t/2+.002),(.022,t*.18)])
                wood(m,(x,y,s*.012),(pw-.085,y1-y0-.085,.014),.010)
    for s in (-1,1):
        cbox(br,(w/2-.055,.995,s*(t/2+.004)),(.05,.19,.006),.002)
        dome(br,(w/2-.055,1.04,s*(t/2+.006)),(0,0,s),.016,.030)
        dome(br,(w/2-.055,1.04,s*(t/2+.030)),(0,0,s),.031,.026)
        dome(br,(w/2-.055,.945,s*(t/2+.007)),(0,0,s),.009,.003)
    for y in (.25,1.05,1.85): tube(br,[(-w/2,y,t/2),(-w/2,y+.10,t/2)],.012,k=8)
def door_frame(M):
    m=M["timber"]
    for x in (-.565,.565): wood(m,(x,1.06,0),(.07,2.12,T+.045),.012)
    wood(m,(0,2.155,0),(1.20,.07,T+.045),.012)
def hung(M,open_):
    leaf=new(); door_leaf(leaf)
    c,s=math.cos(open_),math.sin(open_); R=[[c,0,s],[0,1,0],[-s,0,c]]
    place(M,leaf,R,tuple(np.array((-.53,0,0))+np.array(R)@np.array((.53,0,0))))
def panel_door(open_=0.0):
    M=new()
    for x0,x1 in ((-1,-.60),(.60,1)):
        bay(M,x0,x1,.14,.93); bay(M,x0,x1,.93,2.27); trims(M,x0,x1,("skirt","dado"))
    bay(M,-.60,.60,2.19,2.27); trims(M,-1,1,("cornice",)); door_frame(M); hung(M,open_); return M

def slab(m,x0,x1,y0,y1): cbox(m,((x0+x1)/2,(y0+y1)/2,0),(x1-x0,y1-y0,T),.0015,uvs=1.0)
def brick_trims(M,x0,x1):
    m=M["timber"]; x,w=(x0+x1)/2,x1-x0
    wood(m,(x,2.355,0),(w,.09,T+.05),.012); wood(m,(x,.05,0),(w,.10,T+.03),.008)
def brick_wall(width=2.0):
    M=new(); a=width/2; slab(M["brick"],-a,a,0,2.32); brick_trims(M,-a,a); return M
def brick_window():
    M=new(); b=M["brick"]; m=M["timber"]
    slab(b,-1,1,0,.97); slab(b,-1,-.84,.97,2.02); slab(b,.84,1,.97,2.02); slab(b,-1,1,2.02,2.32)
    brick_trims(M,-1,1)
    wood(m,(0,.985,0),(1.80,.05,T+.10),.012); wood(m,(0,2.08,0),(1.90,.14,T+.02),.014)
    sash(M,-.84,0,1.01,2.01); sash(M,0,.84,1.01,2.01); return M
def brick_door(open_=0.0):
    M=new(); b=M["brick"]
    for x0,x1 in ((-1,-.60),(.60,1)): slab(b,x0,x1,0,2.12); brick_trims(M,x0,x1)
    slab(b,-1,1,2.12,2.32); wood(M["timber"],(0,2.19,0),(1.46,.15,T+.022),.014)
    wood(M["timber"],(0,2.355,0),(1.2,.09,T+.05),.012); door_frame(M); hung(M,open_); return M
def brick_maps(N=1024,seed=6):
    rng=np.random.default_rng(seed); cols,rows=4,13
    y,x=np.mgrid[0:N,0:N].astype(float)
    def noise(n): return np.asarray(Image.fromarray((rng.random((n,n))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255-.5
    wx=x+noise(64)*7; wy=y+noise(64)*6
    row=np.floor(wy/(N/rows)).astype(int)%rows
    bx=(wx+(row%2)*(N/cols/2))/(N/cols); col=np.floor(bx).astype(int)%cols
    fx=(bx%1)*(N/cols); fy=(wy/(N/rows)%1)*(N/rows)
    edge=np.minimum(np.minimum(fx,N/cols-fx),np.minimum(fy,N/rows-fy))
    face=np.clip((edge-4)/4,0,1)
    base=np.array(((150,70,48),(168,84,54),(122,56,44),(178,104,66),(104,52,44),(160,76,50)),float)
    colour=base[rng.integers(len(base),size=(rows,cols))][row,col]*rng.uniform(.86,1.12,(rows,cols))[row,col][:,:,None]
    colour=colour*(1+.30*noise(48)+.28*noise(256)+.14*noise(12))[:,:,None]
    pits=np.clip((noise(200)-.28)*4,0,1); colour=colour*(1-.35*pits)[:,:,None]
    mortar=np.array((186,176,158),float)*(1+.22*noise(300)+.14*noise(40))[:,:,None]
    out=mortar*(1-face[:,:,None])+colour*face[:,:,None]
    height=face*3.2+noise(128)*1.1+noise(32)*.8-pits*.8
    gx=(np.roll(height,-1,1)-np.roll(height,1,1))*.55; gy=(np.roll(height,-1,0)-np.roll(height,1,0))*.55
    nm=np.dstack([-gx,gy,np.ones_like(gx)]); nm/=np.linalg.norm(nm,axis=2,keepdims=True)
    return (Image.fromarray(np.clip(out,0,255).astype(np.uint8)),Image.fromarray(((nm*.5+.5)*255).astype(np.uint8)))
