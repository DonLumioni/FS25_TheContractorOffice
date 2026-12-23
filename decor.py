"""Office character set. Metres, y up, front +z."""
import math, numpy as np
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFilter
from office import *
from art import *

def new(): return defaultdict(Mesh)

def cbox(m,c,size,r=.004,tilt=0,uvs=2.0,pivot=None):
    """Cheap box with chamfered edges, optionally leaning (rotation about z)."""
    h=np.array(size)/2; r=min(r,h.min()*.6); c=np.array(c,float); ca,sa=math.cos(tilt),math.sin(tilt)
    R=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]]); piv=c-(0,h[1],0) if pivot is None else np.array(pivot)
    def P(s,ax): return np.array([s[i]*(h[i]-(0 if i==ax else r)) for i in range(3)])+c
    def face(pts):
        pts=[R@(p-piv)+piv for p in pts]; n=np.cross(pts[1]-pts[0],pts[2]-pts[0]); n/=np.linalg.norm(n)
        mid=sum(pts)/len(pts)-(R@(c-piv)+piv)
        if np.dot(n,mid)<0: pts=pts[::-1]; n=-n
        k=len(m.V); ax=int(np.argmax(np.abs(n))); u,v=[i for i in range(3) if i!=ax]
        m.V.extend((tuple(p),tuple(n),(p[u]*uvs,p[v]*uvs)) for p in pts); m.T.extend((k,k+i,k+i+1) for i in range(1,len(pts)-1))
    for ax in range(3):
        u,v=[i for i in range(3) if i!=ax]
        for sg in (-1,1):
            q=[]
            for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1)):
                s=[0,0,0]; s[ax]=sg; s[u]=su; s[v]=sv; q.append(P(s,ax))
            face(q)
    for a1,a2 in ((0,1),(0,2),(1,2)):
        o=3-a1-a2
        for s1 in (-1,1):
            for s2 in (-1,1):
                def Q(so,ax):
                    s=[0,0,0]; s[a1]=s1; s[a2]=s2; s[o]=so; return P(s,ax)
                face([Q(-1,a1),Q(1,a1),Q(1,a2),Q(-1,a2)])
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1): face([P((sx,sy,sz),i) for i in range(3)])

def quad(m,pts,uv,n):
    k=len(m.V); a,b,c=[np.array(p) for p in pts[:3]]
    if np.dot(np.cross(b-a,c-a),n)<0: pts=pts[::-1]; uv=uv[::-1]
    m.V+=[(tuple(p),tuple(n),tuple(t)) for p,t in zip(pts,uv)]; m.T+=[(k,k+1,k+2),(k,k+2,k+3)]

# ---------- bookcase ----------
def bookcase():
    M=new(); t=M["timber"]; br=M["brass"]; rng=np.random.default_rng(5); W,D,H=1.10,.38,2.05
    cbox(t,(0,.045,0),(W+.04,.09,D+.04),.012)
    for x in (-W/2+.025,W/2-.025): cbox(t,(x,1.02,0),(.05,1.86,D),.006)
    cbox(t,(0,1.02,-D/2+.01),(W-.08,1.86,.02))
    for y,h,o in ((1.94,.07,.0),(1.99,.03,.03),(2.025,.045,.07)): cbox(t,(0,y,0),(W+o,h,D+o*.7),.008)
    for y in (.11,.66,.99,1.32,1.62): cbox(t,(0,y,0),(W-.08,.032,D-.015),.004)
    for s in (-1,1):                                         # cupboard doors
        x=s*.252; cbox(t,(x,.385,D/2-.012),(.495,.515,.022),.005)
        tube(t,[(x-.17,.19,D/2+.001),(x+.17,.19,D/2+.001),(x+.17,.58,D/2+.001),(x-.17,.58,D/2+.001),(x-.17,.19,D/2+.001)],.009)
        cbox(t,(x,.385,D/2+.001),(.27,.32,.008),.004); dome(br,(s*.04,.42,D/2+.003),(0,0,1),.016,.02); keyhole(M,s*.04,.34,D/2+.002,1)
    def volume(x,y,w,h,d,tilt=0,pivot=None,spine=None):
        spine=int(rng.integers(COLS*ROWS)) if spine is None else spine
        z=D/2-.040+rng.uniform(-.014,.008); ca,sa=math.cos(tilt),math.sin(tilt); R=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]])
        piv=np.array((x+w/2,y,0) if pivot is None else pivot,float)
        u0=(spine%COLS)/COLS; v0=(spine//COLS)/ROWS
        vs=[0,.03,.055,.08,.19,.21,.23,.39,.415,.44,.58,.60,.62,.76,.78,.80,.91,.935,.96,1]
        band={.055,.21,.415,.60,.78,.935}; k=8; P=[]; uv=[]
        for v in vs:
            lift=.0022 if v in band else 0; row=[]; ur=[]
            for i in range(k+1):
                s=i/k*2-1
                p=np.array((x+w/2+s*(w/2+lift*.3*abs(s)), y+h*v, z-.012+(.012+lift)*math.sqrt(max(1-(s*.94)**2,0))))
                row.append(R@(p-piv)+piv); ur.append((u0+(.04+.92*i/k)/COLS, v0+(1-v)*.997/ROWS+.0005))
            P.append(row); uv.append(ur)
        P=np.array(P); M["books"].grid(P,uv,flip=normals_grid(P)[2,k//2][2]<0)
        hide=("bookRed","bookGreen","bookNavy","bookTan","bookBrown","bookBlack")[int(rng.integers(6))]
        for sx in (-1,1):                                      # boards
            cbox(M[hide],(x+w/2+sx*(w/2-.0022),y+h/2,z-.012-d/2),(.0044,h,d),.0014,tilt,pivot=piv)
        cbox(M["pages"],(x+w/2,y+h/2,z-.016-d/2),(w-.008,h-.012,d-.008),.001,tilt,pivot=piv)
        cbox(M[hide],(x+w/2,y+h-.001,z-.014),(w-.002,.002,.006),.0005,tilt,pivot=piv)
    for row,(y,room) in enumerate(((.676,.29),(1.006,.29),(1.336,.26),(1.636,.27))):
        x=-.495; urn=False; run=None
        while x<.495:
            left=.495-x; roll=rng.random()
            if row==0 and roll<.45 and left>.09:                  # box files
                w=.078; cbox(M["boxfile"],(x+w/2,y+.14,.02),(w-.004,.28,.27),.004)
                cbox(M["card"],(x+w/2,y+.19,.156),(.052,.08,.002),.0006); cbox(M["black"],(x+w/2,y+.205,.1575),(.035,.006,.001),.0003); cbox(M["black"],(x+w/2,y+.185,.1575),(.026,.004,.001),.0003)
                dome(br,(x+w/2,y+.07,.155),(0,0,1),.012,.004); x+=w; continue
            if row==2 and roll<.5 and left>.24 and x>-.2 and not urn:
                urn=True; lathe(br,(x+.10,y,.03),[(.03,0),(.035,.008),(.012,.03),(.05,.07),(.062,.11),(.045,.14),(.022,.155),(.03,.17),(.001,.175)],18); x+=.21; continue
            if row==1 and roll<.10 and left>.3:                    # a small stack lying flat
                yy=y
                for i in range(3):
                    th=rng.uniform(.030,.044); ww=rng.uniform(.17,.21)
                    hide=("bookRed","bookGreen","bookTan","bookNavy")[int(rng.integers(4))]
                    cbox(M[hide],(x+.11,yy+.003,.05),(ww,.006,.17),.002); cbox(M["pages"],(x+.112,yy+th/2,.047),(ww-.008,th-.012,.162),.001); cbox(M[hide],(x+.11,yy+th-.003,.05),(ww,.006,.17),.002); cbox(M[hide],(x+.11,yy+th/2,.134),(ww,th,.006),.002)
                    for gx in (-.06,.06): cbox(br,(x+.11+gx,yy+th/2,.1375),(.004,th*.8,.001),.0003)
                    yy+=th
                x+=.23; continue
            if run is None or run[0]==0:                           # sets of matching volumes
                n=int(rng.integers(3,7)) if rng.random()<.4 else 1
                run=[n,rng.uniform(.028,.055),rng.uniform(.205,room-.008),rng.uniform(.17,.23),int(rng.integers(COLS*ROWS))]
            n,w,h,d,sp=run
            if left<w+.12:
                if left>.11: volume(x+.075,y,.032,min(h,.225),d,tilt=.28,pivot=(x+.107,y,0))
                break
            volume(x,y,w,h,d,spine=sp); x+=w+.0008; run[0]-=1
    return M,[(0,0,0,W+.04,H,D+.04)]

# ---------- persian rug ----------
def rug():
    M=new(); W,D=3.0,2.0
    top=[(-W/2,.012,-D/2),(W/2,.012,-D/2),(W/2,.012,D/2),(-W/2,.012,D/2)]
    quad(M["rug"],top,[(0,0),(1,0),(1,1),(0,1)],(0,1,0))
    for i,(a,b) in enumerate(zip(top,top[1:]+top[:1])):
        n=np.cross(np.subtract(b,a),(0,-1,0)); n=tuple(n/np.linalg.norm(n))
        if np.dot(n,a)<0: n=tuple(-np.array(n))
        quad(M["fringe"],[a,b,(b[0],0,b[2]),(a[0],0,a[2])],[(0,0)]*4,n)
    rng=np.random.default_rng(2)
    for s in (-1,1):
        for z in np.arange(-D/2+.008,D/2,.016):
            x=s*W/2; l=rng.uniform(.075,.1); dz=rng.uniform(-.008,.008)
            quad(M["fringe"],[(x,.006,z-.004),(x+s*l,.001,z+dz-.0025),(x+s*l,.001,z+dz+.0025),(x,.006,z+.004)],[(0,0)]*4,(0,1,0))
    return M,[]
def rug_image(w=1536,h=1024,seed=4):
    rng=np.random.default_rng(seed)
    red,dark,navy,cream,gold,teal=(122,32,28),(70,18,18),(28,36,66),(214,195,154),(170,128,62),(52,92,88)
    S=2; im=Image.new("RGB",(w*S,h*S),dark); d=ImageDraw.Draw(im)
    def rect(i,c): d.rectangle((i*S,i*S,(w-i)*S,(h-i)*S),fill=c)
    def diamond(x,y,rx,ry,c): d.polygon([((x-rx)*S,y*S),(x*S,(y-ry)*S),((x+rx)*S,y*S),(x*S,(y+ry)*S)],fill=c)
    def flower(x,y,r,c,centre,n=8):
        for i in range(n):
            a=2*math.pi*i/n; px,py=x+r*.62*math.cos(a),y+r*.62*math.sin(a)
            d.ellipse(((px-r*.42)*S,(py-r*.42)*S,(px+r*.42)*S,(py+r*.42)*S),fill=c)
        d.ellipse(((x-r*.45)*S,(y-r*.45)*S,(x+r*.45)*S,(y+r*.45)*S),fill=centre)
    rect(14,cream); rect(22,navy); rect(46,gold); rect(52,red)
    rect(150,gold); rect(156,navy); rect(176,cream); rect(181,red)
    def around(inset,step,fn):
        nx=round((w-2*inset)/step); ny=round((h-2*inset)/step)
        for i in range(nx+1):
            x=inset+i*(w-2*inset)/nx; fn(x,inset,i); fn(x,h-inset,i)
        for i in range(1,ny):
            y=inset+i*(h-2*inset)/ny; fn(inset,y,i); fn(w-inset,y,i)
    around(34,34,lambda x,y,i: diamond(x,y,13,10,cream if i%2 else gold))
    around(101,74,lambda x,y,i: (flower(x,y,30,cream if i%2 else teal,navy), flower(x,y,13,gold,dark,6)))
    around(101+0,37,lambda x,y,i: diamond(x,y,7,12,gold) if i%2 else None)
    around(166,18,lambda x,y,i: diamond(x,y,5,5,cream))
    # field
    for j,y in enumerate(range(215,h-190,52)):
        for x in range(215+(j%2)*30,w-190,60):
            diamond(x,y,11,15,navy); diamond(x,y,4,6,cream if (x+y)%3 else gold)
    cx,cy=w/2,h/2
    for sx in (-1,1):                                    # corner pieces
        for sy in (-1,1):
            x=cx+sx*(cx-181); y=cy+sy*(cy-181)
            for r,c in ((190,gold),(178,navy),(132,cream),(124,teal),(78,navy)): diamond(x,y,r*1.2,r,c)
    d.rectangle((0,0,w*S,14*S),fill=dark); d.rectangle((0,(h-14)*S,w*S,h*S),fill=dark); d.rectangle((0,0,14*S,h*S),fill=dark); d.rectangle(((w-14)*S,0,w*S,h*S),fill=dark)
    def star(r,c,n=16,wob=.14):
        d.polygon([((cx+1.35*r*(1+wob*(1 if i%2 else -1))*math.cos(math.pi*i/n))*S,(cy+r*(1+wob*(1 if i%2 else -1))*math.sin(math.pi*i/n))*S) for i in range(2*n)],fill=c)
    for r,c in ((262,gold),(250,navy),(206,cream),(194,red),(142,teal),(100,cream),(88,navy)): star(r,c)
    for i in range(16):
        a=2*math.pi*i/16; flower(cx+232*math.cos(a),cy+172*math.sin(a),17,cream,red,6)
    for i in range(8):
        a=2*math.pi*(i+.5)/8; flower(cx+160*math.cos(a),cy+118*math.sin(a),24,gold,navy)
    flower(cx,cy,74,cream,red,12); flower(cx,cy,36,gold,navy)
    for s in (-1,1): diamond(cx+s*418,cy,52,70,gold); diamond(cx+s*418,cy,42,58,navy); flower(cx+s*418,cy,22,cream,red)
    a=np.asarray(im.resize((w,h),Image.LANCZOS),float)
    def noise(s): return np.asarray(Image.fromarray((rng.random((h//s,w//s))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255-.5
    pile=1+.20*noise(3)+.10*noise(2)+.14*noise(90)+.08*noise(24)
    a=a*pile[:,:,None]; a=a*.93+np.array((150,120,90))*.07          # slightly faded
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))

# ---------- coat stand ----------
def loft(m,rows,uvs=2.0):
    """rows: list of (centre, half width x, half depth z, folds) from bottom up."""
    a=np.linspace(0,2*np.pi,41)
    P=np.array([[(c[0]+rx*np.cos(t)*(1+f*math.sin(7*t+c[1]*5)),c[1],c[2]+rz*np.sin(t)*(1+f*1.6*math.sin(7*t+c[1]*5))) for t in a] for c,rx,rz,f in rows])
    n=normals_grid(P)[len(rows)//2,0]
    m.grid(P,[[(t*.2*uvs,c[1]*uvs) for t in a] for c,rx,rz,f in rows],flip=n[0]<0)
def coatstand():
    M=new(); t=M["timber"]; br=M["brass"]
    lathe(t,(0,0,0),[(.03,.12),(.05,.16),(.028,.22),(.024,.9),(.034,.93),(.024,.96),(.022,1.66),(.04,1.70),(.02,1.74),(.038,1.79),(.001,1.83)],16)
    for i in range(4):
        d=np.array((math.cos(i*math.pi/2+.785),0,math.sin(i*math.pi/2+.785)))
        tube(t,[d*u+(0,y,0) for u,y in ((.02,.22),(.08,.16),(.17,.07),(.25,.025),(.29,.022))],.022,k=8)
    for i in range(6):
        a=i*math.pi/3+.3; d=np.array((math.cos(a),0,math.sin(a)))
        tube(br,[d*u+(0,y,0) for u,y in ((.02,1.62),(.07,1.615),(.11,1.64),(.125,1.69),(.12,1.71))],.008,k=8); dome(br,tuple(d*.12+(0,1.712,0)),(0,1,0),.015,.012)
    tube(br,[(.13*math.cos(a),.80,.13*math.sin(a)) for a in np.linspace(0,2*math.pi,25)],.007)
    for a in (.785,2.356,3.927,5.498): tube(br,[(0,.80,0),(.13*math.cos(a),.80,.13*math.sin(a))],.005,k=6)
    # waxed jacket on a front hook
    w=M["wax"]; cz=.14
    loft(w,[((0,y,cz-(.02 if y>1.5 else 0)),rx,rz,f) for y,rx,rz,f in
        ((.80,.215,.085,.10),(.95,.20,.075,.09),(1.10,.185,.072,.07),(1.28,.19,.08,.05),(1.42,.215,.082,.03),(1.50,.205,.07,.02),(1.56,.13,.055,0),(1.60,.05,.04,0),(1.63,.012,.02,0))])
    for s in (-1,1):
        loft(w,[((s*x,y,cz),r,r*.8,f) for x,y,r,f in ((.255,.90,.040,.06),(.252,1.05,.048,.09),(.235,1.25,.055,.10),(.205,1.42,.062,.05),(.16,1.49,.05,0))])
    for s in (-1,1):
        cbox(M["cord"],(s*.052,1.50,cz+.072),(.085,.10,.012),.005,tilt=s*.5)
        cbox(w,(s*.105,1.03,cz+.078),(.125,.13,.016),.007); cbox(w,(s*.105,1.10,cz+.085),(.135,.035,.014),.006); dome(br,(s*.105,1.095,cz+.092),(0,0,1),.008,.004)
    tube(br,[(0,.82,cz+.090),(0,1.0,cz+.079),(0,1.28,cz+.082),(0,1.45,cz+.080)],.004,k=6)
    # flat cap on top hook
    c=np.array((-.125,1.70,-.02))
    rows=[((c[0],c[1]+y,c[2]+z),rx,rz,0) for y,rx,rz,z in ((0,.085,.095,0),(.012,.108,.12,.004),(.035,.106,.118,.012),(.058,.078,.09,.008),(.068,.035,.042,0),(.070,.002,.002,0))]
    loft(M["tweed"],rows,uvs=6.0)
    dome(M["tweed"],(c[0],c[1]+.008,c[2]+.10),(0,1,.12),.07,.012)
    return M,[(0,0,0,.5,1.83,.5)]

# ---------- plant in a brass pot ----------
def leaf(M,base,direction,length,width,droop):
    d=np.array(direction,float); d/=np.linalg.norm(d); side=np.cross(d,(0,1,0)); side/=np.linalg.norm(side); up=np.cross(side,d)
    n,k=9,5; P=np.zeros((n,k,3)); uv=np.zeros((n,k,2))
    for i in range(n):
        s=i/(n-1); ww=width*math.sin(math.pi*min(s*.88+.06,1))**.75*(1-.25*s)*(1 if i<n-1 else .04)
        c=np.array(base)+d*length*s+up*(math.sin(s*math.pi)*.02)-np.array((0,droop*s*s,0))
        for j in range(k):
            q=j/(k-1)*2-1
            P[i,j]=c+side*ww/2*q+up*(abs(q)*ww*.16+.004*math.sin(s*14)*abs(q)); uv[i,j]=(j/(k-1),s)
    m=M["leaf"]; m.grid(P,uv,flip=np.dot(normals_grid(P)[4,2],up)<0)
    k0=len(m.V); cnt=n*k
    m.V+=[(p,tuple(-np.array(nn)),t) for p,nn,t in m.V[k0-cnt:k0]]          # underside
    m.T+=[(a+cnt,c+cnt,b+cnt) for a,b,c in m.T[-(n-1)*(k-1)*2:]]
def plant():
    M=new(); br=M["brass"]; rng=np.random.default_rng(8)
    lathe(br,(0,0,0),[(.15,0),(.165,.015),(.15,.03),(.175,.09),(.215,.22),(.22,.34),(.205,.40),(.232,.425),(.232,.445),(.21,.45),(.195,.43)],32)
    lathe(M["soil"],(0,0,0),[(.198,.40),(.15,.415),(.08,.425),(.001,.43)],24)
    for s,(dx,dz,h) in enumerate(((0,0,1.55),(.07,.04,1.20),(-.06,-.03,1.0))):
        path=[(dx*f*1.8+.015*math.sin(f*5+s),.40+(h-.40)*f,dz*f*1.8) for f in np.linspace(0,1,9)]
        tube(M["stem"],path,.011,k=7)
        for i in range(17):
            f=.22+.78*i/16; c=np.array((dx*f*1.8+.015*math.sin(f*5+s),.40+(h-.40)*f,dz*f*1.8))
            a=i*2.4+s; lift=.25+.9*f**3+rng.uniform(-.15,.15)
            direction=(math.cos(a),lift,math.sin(a)); e=c+np.array(direction)/np.linalg.norm(direction)*.045
            tube(M["stem"],[c,e],.004,k=5)
            leaf(M,e,direction,rng.uniform(.17,.27),rng.uniform(.10,.155),rng.uniform(.05,.12))
    return M,[(0,0,0,.44,.45,.44)]
def leaf_image(n=512):
    rng=np.random.default_rng(3); y,x=np.mgrid[0:n,0:n]/n
    base=np.array((42,88,34))+(y*np.ones(3)[:,None,None]).transpose(1,2,0)*np.array((14,20,6))
    vein=np.exp(-((x-.5)/.010)**2)
    for k in np.arange(.08,.95,.11): vein=np.maximum(vein,.8*np.exp(-((y-k-np.abs(x-.5)*.55)/.0045)**2)*np.clip(1-np.abs(x-.5)*1.9,0,1))
    blot=np.asarray(Image.fromarray((rng.random((24,24))*255).astype(np.uint8)).resize((n,n),Image.BICUBIC),float)/255-.5
    col=base*(1+.22*blot)[:,:,None]; col=col*(1-vein[:,:,None]*.7)+np.array((150,172,88))*vein[:,:,None]*.7
    return Image.fromarray(np.clip(col,0,255).astype(np.uint8))

# ---------- framed farm paintings ----------
def pictures():
    M=new(); br=M["brass"]; g=M["gilt"]
    prof=[(-.004,.006),(.004,.020),(.012,.017),(.018,.024),(.030,.040),(.043,.046),(.053,.040),(.058,.028),(.066,.032),(.072,.026),(.074,.012),(.074,0)]
    for i,(x,w,h) in enumerate(((-.70,.50,.38),(0,.70,.50),(.70,.50,.38))):
        y=1.5
        quad(M[f"art{i}"],[(x-w/2,y-h/2,.006),(x+w/2,y-h/2,.006),(x+w/2,y+h/2,.006),(x-w/2,y+h/2,.006)],[(0,1),(1,1),(1,0),(0,0)],(0,0,1))
        def corner(o,sx,sy,z): return np.array((x+sx*(w/2+o),y+sy*(h/2+o),z))
        for (a1,b1),(a2,b2) in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            P=np.array([[corner(o,a1,b1,z)*(1-s)+corner(o,a2,b2,z)*s for s in np.linspace(0,1,2)] for o,z in prof])
            g.grid(P,np.zeros(P.shape[:2]+(2,)),flip=normals_grid(P)[5,0][2]<0)
            for o,z,r,step in ((.011,.019,.0046,.012),(.062,.031,.0052,.014)):
                p0,p1=corner(o,a1,b1,z),corner(o,a2,b2,z); n=int(np.linalg.norm(p1-p0)/step)
                for k in range(n): dome(g,tuple(p0+(p1-p0)*(k+.5)/n),(0,0,1),r,r*.8)
        for sx in (-1,1):
            for sy in (-1,1):
                c=corner(.043,sx,sy,.046); dome(g,tuple(c),(0,0,1),.017,.012)
                for a in range(6): dome(g,tuple(c+(.020*math.cos(a*1.047),.020*math.sin(a*1.047),-.004)),(0,0,1),.008,.007)
        cbox(br,(x,y-h/2-.040,.047),(.10,.022,.004),.001)
    return M,[]
def painting(kind): return oil(kind)

# ---------- trophy cabinet ----------
def trophies():
    M=new(); t=M["timber"]; br=M["brass"]; st=M["silver"]; W,D=1.20,.40
    cbox(t,(0,.045,0),(W+.04,.09,D+.04),.012)
    cbox(t,(0,.43,0),(W,.68,D),.006); cbox(t,(0,.795,0),(W+.05,.05,D+.04),.012)
    for x in (-.29,.29):
        cbox(t,(x,.43,D/2+.006),(.545,.60,.018),.005); cbox(t,(x,.43,D/2+.018),(.38,.43,.01),.004)
        tube(t,[(x-.21,.19,D/2+.017),(x+.21,.19,D/2+.017),(x+.21,.67,D/2+.017),(x-.21,.67,D/2+.017),(x-.21,.19,D/2+.017)],.009)
    for x in (-.05,.05): dome(br,(x,.47,D/2+.016),(0,0,1),.016,.02); keyhole(M,x,.39,D/2+.017,1)
    for x in (-W/2+.02,W/2-.02):
        cbox(t,(x,1.36,-.15),(.04,1.08,.07),.008); cbox(t,(x,1.36,.13),(.04,1.08,.04),.008)
    cbox(M["baize"],(0,1.36,-.185),(W-.07,1.08,.012))
    for y in (1.25,1.60): cbox(t,(0,y,-.02),(W-.06,.026,D-.09),.004)
    for y,o in ((1.92,0),(1.96,.05)): cbox(t,(0,y,-.02),(W+o,.045,D-.04+o*.6),.01)
    def cup(x,y,s,m):
        cbox(t,(x,y+.022*s,.0),(.095*s,.044*s,.095*s),.006); cbox(br,(x,y+.022*s,.048*s),(.06*s,.018*s,.002),.0006)
        lathe(m,(x,y+.044*s,0),[(a*s,b*s) for a,b in ((.042,0),(.014,.014),(.010,.05),(.018,.062),(.012,.072),(.042,.095),(.058,.14),(.062,.175),(.066,.18),(.058,.178),(.052,.14),(.006,.10))],24)
        for sg in (-1,1):
            tube(m,[(x+sg*a*s,y+(b+.044)*s,0) for a,b in ((.056,.165),(.09,.172),(.098,.145),(.082,.112),(.046,.10))],.006*s,k=8)
    cup(-.36,.82,1.25,st); cup(0,.82,1.6,br); cup(.36,.82,1.25,st)
    cup(-.30,1.263,.95,br); cup(.02,1.263,.8,st); cup(.34,1.263,1.0,br)
    for x,c in ((-.36,"rosRed"),(0,"rosBlue"),(.36,"rosGold")):
        y=1.79
        for i in range(20):
            a=2*math.pi*i/20; dome(M[c],(x+.048*math.cos(a),y+.048*math.sin(a),-.176),(0,0,1),.017,.006)
        dome(M[c],(x,y,-.176),(0,0,1),.048,.008); dome(M["card"],(x,y,-.168),(0,0,1),.028,.006)
        for s in (-1,1): cbox(M[c],(x+s*.022,y-.105,-.174),(.032,.13,.006),.001,tilt=s*.16,pivot=(x,y,0))
    return M,[(0,0,0,W+.05,1.99,D+.04)]

ITEMS={"bookcase":bookcase,"rug":rug,"coatStand":coatstand,"plant":plant,"wallPictures":pictures,"trophies":trophies}
SOLID={ # rgb (sRGB 0-255), metal, roughness
 "brass":((184,147,74),1,.3),"gilt":((196,152,66),1,.38),"pages":((226,213,180),0,.85),"silver":((200,202,206),1,.25),"black":((22,20,18),0,.45),"card":((230,221,194),0,.8),"bookRed":((112,30,28),0,.55),
 "bookGreen":((34,70,46),0,.55),"bookNavy":((30,42,72),0,.55),"bookTan":((158,110,62),0,.6),"bookBrown":((80,48,28),0,.55),"bookBlack":((30,28,28),0,.5),
 "boxfile":((60,78,70),0,.7),"fringe":((214,200,168),0,.95),"wax":((68,70,42),0,.5),"cord":((110,74,40),0,.9),"tweed":((110,96,70),0,.95),
 "soil":((48,34,24),0,1),"stem":((86,74,40),0,.8),"baize":((30,72,50),0,.95),"rosRed":((165,28,30),0,.45),"rosBlue":((30,62,140),0,.45),"rosGold":((200,158,44),0,.45)}
