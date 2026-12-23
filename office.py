"""Office set: L-shaped Chesterfield, partner's desk, captain's chair, filing cabinet. Metres, y up, front +z."""
import math, numpy as np
from PIL import Image
from chesterfield import *

MATS=("leather","timber","brass","card","black")
def new(): return {k:Mesh() for k in MATS}

def place(dst,src,M=np.eye(3),t=(0,0,0)):
    """Copy meshes through a rotation or mirror."""
    M=np.array(M,float); flip=np.linalg.det(M)<0; t=np.array(t,float)
    for k,m in src.items():
        d=dst[k]; o=len(d.V)
        d.V+=[(tuple(M@np.array(p)+t),tuple(M@np.array(n)),u) for p,n,u in m.V]
        d.T+=[(a+o,c+o,b+o) if flip else (a+o,b+o,c+o) for a,b,c in m.T]

def lathe(m,c,prof,k=16):
    """Turned shape: prof is (radius, height) from bottom to top."""
    ang=np.linspace(0,2*np.pi,k+1)
    P=np.array([[(c[0]+r*math.cos(a),c[1]+y,c[2]+r*math.sin(a)) for a in ang] for r,y in prof])
    L=np.r_[0,np.cumsum([math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]) for i in range(len(prof)-1)])]
    uv=[[(l,a*.05) for a in ang] for l in L]
    mid=len(prof)//2; n=normals_grid(P)[mid,0]
    m.grid(P,uv,flip=np.dot(n,(1,0,0))<0)

def scale_uv(m,f): m.V=[(p,n,(u[0]*f,u[1]*f)) for p,n,u in m.V]

# ---------- chesterfield parts in a local frame ----------
def arm(length):
    """Inner face at x=0, arm grows to +x; back outer face at z=0, scroll at z=length."""
    M=new(); leather=M["leather"]; brass=M["brass"]
    cx,cy,r=.125,.645,.135; seatY=.30; zf=length
    prof=[(.02,.10),(.02,cy-.05)]+arc(cx,cy,r,195,-55,70)+[(.20,.50),(.205,.10)]
    pts,s=resample(prof,.017)
    tang=np.gradient(pts,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    nrm=np.c_[-tang[:,1],tang[:,0]]
    zs=np.linspace(0,zf,int(length/.018)); P=[];uv=[]
    for z in zs:
        w=((pts[:,0]<cx-.02)&(pts[:,1]>seatY))*smooth((z-.24)/.06)*smooth((zf-.02-z)/.10)*smooth((pts[:,1]-.40)/.05)*smooth((cx-.02-pts[:,0])/.05)
        q=pts+nrm*(tuft(z-.46,pts[:,1],y0=.52,depth=.030)*w)[:,None]
        P.append(np.c_[q[:,0],q[:,1],np.full(len(q),z)]); uv.append(np.c_[s*2,np.full(len(q),z*2)])
    P=np.array(P); leather.grid(P,uv,flip=normals_grid(P)[len(zs)//2,len(pts)//2][1]<0)
    for z,y in tuft_points(-.12,length-.62,.47,.60,y0=.52):
        dome(leather,(.02-.026,y,z+.46),(-1,0,0),.019,.012)
    centre=np.array([cx,cy])
    for z,facing,pleat in ((0,-1,0),(zf,1,1)):
        P=[];uv=[]
        for t in np.linspace(1,.055,8):
            q=centre+(pts-centre)*t; q=np.vstack([q,q[:1]])
            ang=np.arctan2(q[:,1]-cy,q[:,0]-cx)
            bulge=(.022*(1-t**2)+.007*np.abs(np.sin(ang*11))*np.sin(np.pi*min(t,1)))*pleat
            P.append(np.c_[q[:,0],q[:,1],z+facing*bulge*np.ones(len(q))]); uv.append(q*2)
        P=np.array(P); test=normals_grid(P)[3,len(pts)//3]; leather.grid(P,uv,flip=test[2]*facing<0)
    dome(leather,(cx,cy,zf+.02),(0,0,1),.040,.022); dome(brass,(cx,cy,zf+.040),(0,0,1),.012,.008)
    tube(leather,[(x,y,zf+.003) for x,y in pts],.007)
    nail,_=resample(prof[:2]+arc(cx,cy,r-.022,195,-55,60)+[(.18,.50),(.183,.12)],.027); nail[:2,0]+=.022
    for x,y in nail: dome(brass,(x,y,zf+.006),(0,0,1),.0095,.006)
    return M

def back(length):
    """Buttoned back facing +z, outer face at z=0, mitred at x=0 end."""
    M=new(); leather=M["leather"]; bz=.225; rb=.105; top=.78; seatY=.30
    prof=[(bz,seatY),(bz,top-rb)]+arc(bz-rb,top-rb,rb,0,180,50)+[(.0,top-rb),(.0,.10)]
    pts,s=resample(prof,.017)
    tang=np.gradient(pts,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    nrm=np.c_[tang[:,1],-tang[:,0]]
    if nrm[2,0]<0: nrm=-nrm
    n=int(length/.0165); P=[];uv=[]
    for j,(z,y) in enumerate(pts):
        front=(z>=bz-.06) and nrm[j,0]>.2
        x0=z+nrm[j,0]*0; xs=np.linspace(x0,length,n)
        w=front*smooth((y-.44)/.05)*smooth((.715-y)/.05)*smooth((xs-bz)/.05)
        d=tuft(xs,y,y0=.55)*w if front else np.zeros(n)
        P.append(np.c_[xs,y+nrm[j,1]*d,z+nrm[j,0]*d]); uv.append(np.c_[xs*2,np.full(n,s[j]*2)])
    P=np.array(P); leather.grid(P,uv,flip=normals_grid(P)[5,n//2][2]<0)
    for x,y in tuft_points(bz+.06,length-.04,.48,.69,y0=.55): dome(leather,(x,y,bz-.056+.0),(0,0,1),.019,.012)
    return M

def seat(w,d=.70,piped=True):
    """Cushion centred on x=0, running from z=0 to z=d."""
    M=new(); leather=M["leather"]
    rbox(leather,(0,.375,d/2),(w,.14,d),.045,crown=.030,worn=1)
    if piped:
        for y in (.335,.425):
            q=.045
            path=[(-w/2+.012,y,.05)]+[(-w/2+q-q*.72*math.cos(a),y,d-q+q*.72*math.sin(a)) for a in np.linspace(0,math.pi/2,5)]
            path+=[(w/2-q+q*.72*math.sin(a),y,d-q+q*.72*math.cos(a)) for a in np.linspace(0,math.pi/2,5)]+[(w/2-.012,y,.05)]
            tube(leather,path,.0055)
    return M

def foot(M,x,z):
    lathe(M["timber"],(x,0,z),[(.02,0),(.03,.004),(.028,.022),(.045,.036),(.054,.06),(.042,.085),(.034,.09),(.04,.11)],14)

SWAP=[[0,0,1],[0,1,0],[1,0,0]]          # local x runs along world z
def l_chesterfield():
    M=new(); X=2.90; Z=2.30; XI=X-.26; ZI=Z-.26; D=.92
    place(M,back(XI+.10)); place(M,back(ZI+.10),SWAP)
    place(M,arm(D),t=(XI,0,0)); place(M,arm(D),SWAP,t=(0,0,ZI))
    rbox(M["leather"],((XI+.06)/2,.20,D/2),(XI+.02,.20,D-.04),.02,n=6)
    rbox(M["leather"],(D/2,.20,(D+ZI+.02)/2),(D-.04,.20,ZI+.06-D),.02,n=4)
    place(M,seat(.70,.70,False),t=(.57,0,.22))
    w=(XI-.92)/2
    for i in range(2): place(M,seat(w-.006),t=(.92+w*(i+.5),0,.22))
    w=(ZI-.92)/2
    for i in range(2): place(M,seat(w-.006),SWAP,t=(.22,0,.92+w*(i+.5)))
    for x in np.arange(.92,XI,.027): dome(M["brass"],(x,.135,D-.008),(0,0,1),.0095,.006)
    for z in np.arange(.92,ZI,.027): dome(M["brass"],(D-.008,.135,z),(1,0,0),.0095,.006)
    for x,z in ((.10,.10),(X-.11,.10),(X-.11,D-.09),(.10,Z-.11),(D-.09,Z-.11),(D-.07,D-.07)): foot(M,x,z)
    scale_uv(M["leather"],.5)
    out=new(); place(out,M,t=(-X/2,0,-Z/2))
    boxes=[(x-X/2,y,z-Z/2,w,h,d) for x,y,z,w,h,d in ((X/2,0,D/2,X,.45,D),(D/2,0,(D+Z)/2,D,.45,Z-D),(X/2,.45,.115,X,.33,.23),
           (.115,.45,(.23+Z)/2,.23,.33,Z-.23),(X-.13,.45,D/2,.26,.33,D),(D/2,.45,Z-.13,D,.33,.26))]
    return out,boxes

# ---------- partner's desk ----------
def handle(M,x,y,z,s):
    """Brass swan-neck drawer pull facing s along z."""
    for dx in (-.045,.045):
        dome(M["brass"],(x+dx,y,z),(0,0,s),.012,.006)
    tube(M["brass"],[(x-.045,y,z),(x-.043,y-.004,z+s*.017),(x-.022,y-.022,z+s*.020),(x,y-.026,z+s*.021),(x+.022,y-.022,z+s*.020),(x+.043,y-.004,z+s*.017),(x+.045,y,z)],.0042)
def keyhole(M,x,y,z,s):
    dome(M["brass"],(x,y,z),(0,0,s),.009,.004); dome(M["black"],(x,y-.001,z+s*.004),(0,0,s),.003,.001)

def desk():
    M=new(); t=M["timber"]; W,D=1.60,.80
    for side in (-1,1):
        x=side*.555
        rbox(t,(x,.035,0),(.47,.07,.72),.012); rbox(t,(x,.08,0),(.45,.024,.70),.008)
        rbox(t,(x,.385,0),(.43,.59,.68),.006)
        for y,h in ((.19,.19),(.39,.17),(.57,.15)):
            for s in (-1,1):
                z=s*.34
                rbox(t,(x,y,z+s*.004),(.385,h,.016),.006)
                tube(t,[(x-.185,y-h/2+.008,z+s*.014),(x+.185,y-h/2+.008,z+s*.014),(x+.185,y+h/2-.008,z+s*.014),(x-.185,y+h/2-.008,z+s*.014),(x-.185,y-h/2+.008,z+s*.014)],.0045)
                handle(M,x,y+.012,z+s*.013,s); keyhole(M,x,y+h/2-.03,z+s*.012,s)
    rbox(t,(0,.697,0),(1.56,.044,.74),.004)                      # frieze
    for s in (-1,1):
        rbox(t,(0,.697,s*.372),(.56,.040,.012),.004)
        for x in (-.16,.16): handle(M,x,.706,s*.378,s)
        for x in (-.555,.555): rbox(t,(x,.697,s*.372),(.385,.040,.012),.004); handle(M,x,.706,s*.378,s)
    rbox(t,(0,.725,0),(W,.030,D),.010); rbox(t,(0,.743,0),(W-.012,.012,D-.012),.005)
    lw,ld=W-.20,D-.18
    rbox(M["leather"],(0,.7485,0),(lw,.005,ld),.002)
    for inset,r in ((.028,.0017),(.046,.0011)):
        a,b=lw/2-inset,ld/2-inset
        tube(M["brass"],[(-a,.7511,-b),(a,.7511,-b),(a,.7511,b),(-a,.7511,b),(-a,.7511,-b)],r)
    scale_uv(M["leather"],.5)
    return M,[(0,.69,0,W,.06,D),(-.555,0,0,.47,.69,.72),(.555,0,0,.47,.69,.72)]

# ---------- captain's chair ----------
def captain():
    M=new(); t=M["timber"]; le=M["leather"]; br=M["brass"]
    for i in range(5):
        a=2*math.pi*i/5+math.pi/2; d=np.array((math.cos(a),0,math.sin(a))); n=np.array((-math.sin(a),0,math.cos(a)))
        P=[];uv=[]
        for u,y,w,h in ((.03,.135,.030,.030),(.12,.125,.028,.026),(.21,.105,.024,.022),(.28,.082,.022,.019)):
            c=d*u+(0,y,0)
            P.append([c+n*w*math.cos(f)+np.array((0,h*math.sin(f),0)) for f in np.linspace(0,2*np.pi,13)]); uv.append([(u,f*.04) for f in np.linspace(0,2*np.pi,13)])
        P=np.array(P); t.grid(P,uv,flip=np.dot(normals_grid(P)[1,0],P[1,0]-d*.12-(0,.125,0))<0)
        e=d*.285
        dome(br,(e[0],.082,e[2]),(0,1,0),.026,.018); tube(br,[(e[0],y,e[2]) for y in (.050,.065,.082)],.008)
        for s in (-1,1):
            c=e+n*s*.016+(0,.030,0)
            tube(M["black"],[c-n*.009,c,c+n*.009],.020,k=12)
            for side in (-1,1): dome(M["black"],tuple(c+n*side*.009),tuple(n*side),.0295,.004)
    lathe(t,(0,0,0),[(.055,.11),(.062,.13),(.04,.17),(.052,.20),(.033,.24),(.033,.30)],20)
    lathe(br,(0,0,0),[(.026,.29),(.026,.37),(.075,.385),(.075,.40)],20)
    rbox(t,(0,.425,.01),(.54,.055,.50),.024)
    rbox(le,(0,.474,.015),(.47,.075,.43),.034,crown=.022,worn=1)
    q=.034
    tube(br,[(-.20,.455,.262),(.20,.455,.262)],.002)
    for x in np.arange(-.21,.215,.024): dome(br,(x,.452,.231),(0,0,1),.0075,.005)
    def around(deg,rad,y): a=math.radians(deg); return (rad*math.cos(a)*1.06,y,.02+rad*math.sin(a)*.98)
    # horseshoe rail, lower at the arm ends
    angs=np.linspace(160,380,70)
    def rail_y(a): return .675+.11*smooth((np.cos(np.radians(a-270))-.2)/.6)
    P=[];uv=[]
    for a in angs:
        c=np.array(around(a,.275,float(rail_y(a)))); out=c-np.array((0,c[1],.02)); out/=np.linalg.norm(out)
        P.append([c+out*.030*math.cos(f)+np.array((0,.028*math.sin(f),0)) for f in np.linspace(0,2*np.pi,15)]); uv.append([(math.radians(a)*.28,f*.03) for f in np.linspace(0,2*np.pi,15)])
    P=np.array(P); t.grid(P,uv,flip=np.dot(normals_grid(P)[35,0],P[35,0]-np.array(around(angs[35],.275,float(rail_y(angs[35])))))<0)
    for a in (160,380):
        c=around(a,.275,float(rail_y(a))); dome(t,c,(c[0]*.2,0,1),.031,.026)
    for a in (163,188,213,240,300,327,352,377):
        c=around(a,.265,0); h=float(rail_y(a))-.445
        lathe(t,(c[0],.445,c[2]),[(.020,0),(.012,.02),(.017,h*.22),(.010,h*.36),(.014,h*.62),(.009,h*.86),(.015,h)],10)
    # buttoned leather pad across the back
    ang=np.linspace(225,315,60); ys=np.linspace(.555,.775,30); P=[];uv=[]
    for y in ys:
        v=(y-.555)/.22; row=[]
        for a in ang:
            u=(a-225)/90; edge=(math.sin(math.pi*min(max(u,.001),.999))*math.sin(math.pi*min(max(v,.001),.999)))**.25
            d=tuft(math.radians(a-270)*.24,y,dx=.11,dy=.085,y0=.665,depth=.016)*edge
            row.append(around(a,.262-.036*edge-d,y))
        P.append(row); uv.append([(math.radians(a)*.26,y) for a in ang])
    P=np.array(P); n=normals_grid(P)[15,30]; le.grid(P,uv,flip=np.dot(n,P[15,30]-(0,P[15,30][1],.02))>0)
    for x,y in tuft_points(-.14,.14,.60,.73,dx=.11,dy=.085,y0=.665):
        a=270+math.degrees(x/.24); c=around(a,.262-.036+.016+.004,y); dome(le,c,(-c[0],0,.02-c[2]),.012,.008)
    for y in (.555,.775):
        tube(le,[around(a,.262,y) for a in ang],.009)
    P=np.array([[around(a,.272,y) for a in ang] for y in ys]); n=normals_grid(P)[15,30]
    le.grid(P,[[(math.radians(a)*.26,y) for a in ang] for y in ys],flip=np.dot(n,P[15,30]-(0,P[15,30][1],.02))<0)
    return M,[(0,0,0,.6,.5,.56),(0,.5,-.22,.56,.32,.14)]

# ---------- filing cabinet ----------
def filing():
    M=new(); t=M["timber"]; br=M["brass"]; W,D,H=.50,.62,1.34
    rbox(t,(0,.045,0),(W+.03,.09,D+.03),.014); rbox(t,(0,.095,0),(W+.008,.02,D+.008),.008)
    rbox(t,(0,.69,0),(W,1.18,D),.006)
    rbox(t,(0,1.29,0),(W+.016,.025,D+.016),.009); rbox(t,(0,1.322,0),(W+.05,.04,D+.05),.012)
    for i in range(4):
        y=.255+i*.29; z=D/2
        rbox(t,(0,y,z+.004),(W-.07,.262,.018),.007)
        tube(t,[(-.19,y-.11,z+.014),(.19,y-.11,z+.014),(.19,y+.11,z+.014),(-.19,y+.11,z+.014),(-.19,y-.11,z+.014)],.006)
        rbox(br,(0,y+.055,z+.015),(.13,.060,.006),.002); rbox(M["card"],(0,y+.055,z+.019),(.105,.040,.002),.0008)
        for j,w in enumerate((.075,.05)): rbox(M["black"],(0,y+.062-j*.014,z+.0202),(w,.004,.0006),.0002,n=2)
        rbox(br,(0,y-.035,z+.028),(.12,.030,.030),.013); rbox(M["black"],(0,y-.049,z+.028),(.10,.003,.018),.001,n=2)
        for x in (-.05,.05): dome(br,(x,y-.028,z+.0435),(0,0,1),.006,.003)
        keyhole(M,.17,y+.07,z+.013,1)
    for x in (-.245,.245): tube(t,[(x,.11,D/2),(x,1.27,D/2)],.009)
    return M,[(0,0,0,W+.05,H,D+.05)]

ITEMS={"sofaL":l_chesterfield,"officeDesk":desk,"officeChair":captain,"filingCabinet":filing}

# ---------- polished timber textures ----------
def timber_maps(N=1024,seed=9):
    rng=np.random.default_rng(seed); k=np.fft.fftfreq(N)*N; kx,ky=np.meshgrid(k,k)
    def fft(sx,sy):
        n=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*np.exp(-(kx**2/(2*sx**2)+ky**2/(2*sy**2)))))
        return (n-n.mean())/n.std()
    y=np.mgrid[0:N,0:N][0]/N
    warp=fft(3,5)*.022+fft(8,14)*.005
    rings=np.abs(np.sin((y+warp)*np.pi*34))**5*np.clip(.6+.35*fft(4,10),0,1.2)
    figure=fft(14,2.5); fibres=fft(5,190); pores=np.clip(fft(40,260)-1.6,0,1)
    shade=1.04-.38*rings+.11*fft(2.5,9)+.075*fibres+.05*figure-.25*pores
    height=-rings*.25-pores*.8+fibres*.08
    gx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5; gy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5
    nm=np.dstack([-gx,gy,np.ones_like(gx)]); nm/=np.linalg.norm(nm,axis=2,keepdims=True)
    smoothness=np.clip(.66+.04*fft(6,6)-.2*pores,0,1)
    gloss=Image.fromarray((np.dstack([smoothness,np.ones_like(y),np.zeros_like(y)])*255).astype(np.uint8))
    return shade,Image.fromarray(((nm*.5+.5)*255).astype(np.uint8)),gloss
TIMBERS=[("Mahogany",(96,42,26)),("Dark walnut",(78,52,34)),("Antique oak",(146,102,58))]
def timber_colour(shade,rgb): return Image.fromarray(np.clip(np.array(rgb)[None,None,:]*shade[:,:,None],0,255).astype(np.uint8))

# ---------- oval boardroom table ----------
def boardroom(A=2.2,Bz=.85):
    M=new(); t=M["timber"]; br=M["brass"]; ang=np.linspace(0,2*np.pi,161)
    def ring(off,y): return [((A-off)*math.cos(a),y,(Bz-off)*math.sin(a)) for a in ang]
    def sweep(m,prof,planar=True):
        P=np.array([ring(o,y) for o,y in prof])
        uv=np.stack([P[...,0],P[...,2]],2) if planar else [[(a*1.6,y*2) for a in ang] for o,y in prof]
        mid=len(prof)//2; n=normals_grid(P)[mid,0]; m.grid(P,uv,flip=n[0]<0 if abs(n[0])>.3 else n[1]<0)
    def flat(m,off,y,up=True,steps=8):
        P=np.array([[((A-off)*s*math.cos(a),y,(Bz-off)*s*math.sin(a)) for a in ang] for s in np.linspace(1,.002,steps)])
        n=normals_grid(P)[1,3]; m.grid(P,np.stack([P[...,0],P[...,2]],2),flip=(n[1]<0)==up)
    # moulded edge and top
    sweep(t,[(.035,.695),(.012,.700),(.004,.712),(.012,.722),(.000,.731),(.000,.742),(.006,.749),(.016,.752)],False)
    flat(t,.016,.752); flat(t,.035,.695,False,3)
    for off,r in ((.17,.0035),(.195,.0018)): tube(br,ring(off,.7522),r)
    sweep(t,[(.17,.615),(.17,.695)],False); flat(t,.17,.615,False,3)        # apron
    tube(br,ring(.17,.622),.004)
    for x in (-1.25,1.25):
        lathe(t,(x,0,0),[(.20,.10),(.215,.13),(.15,.17),(.135,.22),(.17,.30),(.16,.36),(.11,.46),(.095,.56),(.13,.60),(.17,.618)],32)
        for y,r in ((.135,.214),(.585,.122)): tube(br,[(x+r*math.cos(a),y,r*math.sin(a)) for a in np.linspace(0,2*math.pi,33)],.006)
        for i in range(4):
            a=math.pi/4+i*math.pi/2; d=np.array((math.cos(a),0,math.sin(a))); n=np.array((-math.sin(a),0,math.cos(a)))
            P=[];uv=[]
            for u,y,w,h in ((.10,.135,.050,.040),(.24,.110,.042,.033),(.38,.065,.034,.027),(.47,.042,.030,.022)):
                c=np.array((x,y,0))+d*u
                P.append([c+n*w*math.cos(f)+np.array((0,h*math.sin(f),0)) for f in np.linspace(0,2*np.pi,15)]); uv.append([(u,f*.05) for f in np.linspace(0,2*np.pi,15)])
            P=np.array(P); t.grid(P,uv,flip=np.dot(normals_grid(P)[1,0],P[1,0]-(np.array((x,.12,0))+d*.24))<0)
            e=np.array((x,0,0))+d*.485
            lathe(br,(e[0],0,e[2]),[(.022,.004),(.036,.015),(.036,.052),(.022,.064),(.003,.066)],14)
    rbox(t,(0,.20,0),(2.20,.055,.09),.02)                                   # stretcher
    boxes=[(0,.60,0,3.0,.152,1.68),(1.75,.60,0,.5,.152,1.28),(-1.75,.60,0,.5,.152,1.28),(-1.25,0,0,.6,.6,.6),(1.25,0,0,.6,.6,.6)]
    return M,boxes
ITEMS["tableBoardroom"]=boardroom
