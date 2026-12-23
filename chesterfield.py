"""Chesterfield sofa geometry and leather textures (metres, y up, front is +z)."""
import math, numpy as np
from PIL import Image

def normals_grid(P):                     # P: rows x cols x 3
    du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(du,dv)
    return n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9)

class Mesh:
    def __init__(s): s.V=[]; s.T=[]
    def grid(s,P,uv,flip=False,closed=False):
        P=np.array(P,float); uv=np.array(uv,float)
        if flip: P=P[:,::-1]; uv=uv[:,::-1]
        N=normals_grid(P); r,c=P.shape[:2]; k=len(s.V)
        s.V+= [(tuple(P[i,j]),tuple(N[i,j]),tuple(uv[i,j])) for i in range(r) for j in range(c)]
        for i in range(r-1):
            for j in range(c-1):
                a=k+i*c+j; b=a+1; d=a+c; e=d+1
                s.T += [(a,b,e),(a,e,d)]

def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)

def tuft(x,y,dx=.17,dy=.125,y0=.40,depth=.042):
    """Diamond buttoning: zero on the diagonal creases, full between them."""
    u=x/dx+(y-y0)/dy; v=x/dx-(y-y0)/dy
    h=(np.abs(np.sin(np.pi*u)*np.sin(np.pi*v)))**.32
    d=np.hypot((u-np.round(u))*dx,(v-np.round(v))*dy)
    return depth*(h-1) - .014*np.exp(-(d/.022)**2)

def tuft_points(x0,x1,y0_,y1,dx=.17,dy=.125,y0=.40):
    out=[]
    for a in range(-40,41):
        for b in range(-40,41):
            x=(a+b)*dx/2; y=y0+(a-b)*dy/2
            if x0<=x<=x1 and y0_<=y<=y1: out.append((x,y))
    return out

def resample(pts,step):
    pts=np.array(pts,float); seg=np.linalg.norm(np.diff(pts,axis=0),axis=1); s=np.r_[0,np.cumsum(seg)]
    n=max(int(s[-1]/step),2); t=np.linspace(0,s[-1],n)
    return np.c_[np.interp(t,s,pts[:,0]),np.interp(t,s,pts[:,1])], t

def arc(cx,cy,r,a0,a1,n=40):
    return [(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]

def rbox(m,c,size,r,crown=0,uvs=2.0,n=8,worn=0):
    if worn: n=20
    """Smooth rounded box; optional domed top."""
    h=np.array(size)/2; inner=h-r; c=np.array(c,float)
    for axis in range(3):
        for sg in (-1,1):
            u,v=[i for i in range(3) if i!=axis]
            def line(i):
                t=np.linspace(-1,1,5)
                return np.r_[-h[i]+r*(1+t[:-1])/2*1, np.linspace(-inner[i],inner[i],n), h[i]-r*(1-t[1:])/2*1]
            U,W=np.meshgrid(line(u),line(v))
            P=np.zeros(U.shape+(3,)); P[...,u]=U; P[...,v]=W; P[...,axis]=sg*h[axis]
            q=np.clip(P,-inner,inner); d=P-q; l=np.linalg.norm(d,axis=2,keepdims=True)
            P=q+d/np.maximum(l,1e-9)*r
            top=np.clip(P[...,1]/h[1],0,1)
            P[...,1]+=crown*top*(1-np.clip(P[...,0]/h[0],-1,1)**4)*(1-np.clip(P[...,2]/h[2],-1,1)**4)
            if worn:
                px=P[...,0]/h[0]; pz=P[...,2]/h[2]; on=np.clip(P[...,1]/h[1],0,1)
                dent=-.020*np.exp(-((px/.55)**2+((pz-.15)/.55)**2))
                wr=sum(a*np.exp(-(((px-x0)*math.cos(g)+(pz-z0)*math.sin(g))/.035)**2)*np.exp(-(((pz-z0)*math.cos(g)-(px-x0)*math.sin(g))/.34)**2)
                       for x0,z0,g,a in ((-.55,.50,.9,-.006),(.50,.62,-1.0,-.005),(-.35,-.35,-.6,-.004),(.62,-.15,.35,-.004),(.05,.80,1.45,-.004)))
                P[...,1]+=on*(dent+wr*(1 if worn>0 else -1))
            test=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))[len(P)//2,P.shape[1]//2]
            m.grid(P+c, np.stack([U*uvs,W*uvs],2), flip=test[axis]*sg<0)

def tube(m,path,radius,k=6,uvs=2.0):
    path=np.array(path,float); rows=[]; uv=[]; L=0
    for i,p in enumerate(path):
        t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]; t/=np.linalg.norm(t)
        a=np.cross(t,[0,1,0] if abs(t[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(t,a)
        if i: L+=np.linalg.norm(p-path[i-1])
        ang=np.linspace(0,2*np.pi,k+1)
        rows.append(p+radius*(np.cos(ang)[:,None]*a+np.sin(ang)[:,None]*b)); uv.append([(j/k*radius*6*uvs,L*uvs) for j in range(k+1)])
    P=np.array(rows); mid=len(P)//2
    n=normals_grid(P)[mid,0]; m.grid(P,uv,flip=np.dot(n,P[mid,0]-path[mid])<0)

def dome(m,c,axis,radius,height,n=None,k=None):
    big=radius>.03; n=n or (6 if big else 3); k=k or (16 if big else 8)
    axis=np.array(axis,float); axis/=np.linalg.norm(axis)
    a=np.cross(axis,[0,1,0] if abs(axis[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(axis,a)
    rows=[]
    for i in range(n):
        th=i/(n-1)*math.pi/2*.985
        rows.append([np.array(c)+radius*math.cos(th)*(math.cos(f)*a+math.sin(f)*b)+height*math.sin(th)*axis for f in np.linspace(0,2*math.pi,k+1)])
    P=np.array(rows); test=normals_grid(P)[1,0]; m.grid(P,np.zeros(P.shape[:2]+(2,)),flip=np.dot(test,P[1,0]-np.array(c))<0)

def chesterfield(seats):
    """Returns {material: Mesh} and simple collision boxes (cx,y,cz,w,h,d)."""
    inner={1:.60,2:1.30,3:1.86}[seats]; armW=.25; W=inner+2*armW; xi=inner/2
    top=.78; zb=-.46; zf=.46; seatY=.30
    leather=Mesh(); brass=Mesh(); wood=Mesh()
    # ---- rolled arms: one cross-section pushed front to back ----
    cx,cy,r=xi+.125,.645,.135
    prof=[(xi+.02,.10),(xi+.02,cy-.05)]+arc(cx,cy,r,195,-55,70)+[(xi+.20,.50),(xi+.205,.10)]
    pts,s=resample(prof,.017)
    tang=np.gradient(pts,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    nrm=np.c_[-tang[:,1],tang[:,0]]                      # outward for this winding
    zs=np.linspace(zb,zf,52)
    for side in (1,-1):
        P=[];uv=[]
        for z in zs:
            inward=(pts[:,0]<cx-.02)&(pts[:,1]>seatY)
            win=smooth((z+.22)/.06)*smooth((zf-.02-z)/.10)
            w=inward*win*smooth((pts[:,1]-.40)/.05)*smooth((cx-.02-pts[:,0])/.05)
            d=tuft(z,pts[:,1],y0=.52,depth=.030)*w
            q=pts+nrm*d[:,None]
            P.append(np.c_[side*q[:,0],q[:,1],np.full(len(q),z)]); uv.append(np.c_[s*2,np.full(len(q),z*2)])
        P=np.array(P); 
        leather.grid(P,uv,flip=normals_grid(P)[len(zs)//2,len(pts)//2][1]<0)
        for x,y in tuft_points(-.12,.30,.47,.60,y0=.52):
            dome(brass if False else leather,(side*(xi+.02-.026),y,x),(-side,0,0),.019,.012)
        # back end cap, then the pleated scroll on the front
        centre=np.array([cx,cy])
        for z,facing,pleat in ((zb,-1,0),(zf,1,1)):
            rings=np.linspace(1,.055,8); P=[]; uv=[]
            for t in rings:
                q=centre+(pts-centre)*t
                q=np.vstack([q,q[:1]])
                ang=np.arctan2(q[:,1]-cy,q[:,0]-cx)
                bulge=(.022*(1-t**2) + .007*np.abs(np.sin(ang*11))*np.sin(np.pi*min(t,1))*(np.hypot(*(pts-centre).T).mean()>0))*pleat
                P.append(np.c_[side*q[:,0],q[:,1],z+facing*bulge*np.ones(len(q))]); uv.append(q*2)
            P=np.array(P); test=normals_grid(P)[3,len(pts)//3]
            leather.grid(P,uv,flip=test[2]*facing<0)
        dome(leather,(side*cx,cy,zf+.02),(0,0,1),.040,.022)
        dome(brass,(side*cx,cy,zf+.040),(0,0,1),.012,.008)
        tube(leather,[(side*x,y,zf+.003) for x,y in pts],.007)
        nail,_=resample(prof[:2]+arc(cx,cy,r-.022,195,-55,60)+[(xi+.18,.50),(xi+.183,.12)],.027)
        nail[:2,0]+=.022
        for x,y in nail: dome(brass,(side*x,y,zf+.006),(0,0,1),.0095,.006)
    # ---- buttoned back with rolled top ----
    bz=-.235; rb=.105
    prof=[(bz,seatY),(bz,top-rb)]+arc(bz-rb,top-rb,rb,0,180,50)+[(zb,top-rb),(zb,.10)]
    pts,s=resample(prof,.017)
    tang=np.gradient(pts,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    nrm=np.c_[tang[:,1],-tang[:,0]]
    if nrm[2,0]<0: nrm=-nrm
    xs=np.linspace(-(xi+.10),xi+.10,int((inner+.2)/.0165))
    P=[];uv=[]
    for j,(z,y) in enumerate(pts):
        front=(z>=bz-.06) and nrm[j,0]>.2
        w=front*smooth((y-.44)/.05)*smooth((.715-y)/.05)
        d=(tuft(xs,y,y0=.55)*w) if front else np.zeros_like(xs)
        P.append(np.c_[xs,y+nrm[j,1]*d,z+nrm[j,0]*d]); uv.append(np.c_[xs*2,np.full(len(xs),s[j]*2)])
    P=np.array(P); test=normals_grid(P)[5,len(xs)//2]
    leather.grid(P,uv,flip=test[2]<0)
    for x,y in tuft_points(-xi+.04,xi-.04,.48,.69,y0=.55):
        dome(leather,(x,y,bz-.056),(0,0,1),.019,.012)
    # ---- base, seat cushions, piping, rail studs, feet ----
    rbox(leather,(0,.20,.0),(inner+.06,.20,.90),.02)
    cw=inner/seats
    for i in range(seats):
        x=-xi+cw*(i+.5); w=cw-.006
        rbox(leather,(x,.375,.11),(w,.14,.70),.045,crown=.030,worn=1)
        for y in (.335,.425):
            q=.045
            path=[(x-w/2+.012,y,.11)]+[(x-w/2+q-q*.72*math.cos(a),y,.46-q+q*.72*math.sin(a)) for a in np.linspace(0,math.pi/2,5)]
            path+=[(x+w/2-q+q*.72*math.sin(a),y,.46-q+q*.72*math.cos(a)) for a in np.linspace(0,math.pi/2,5)]+[(x+w/2-.012,y,.11)]
            tube(leather,path,.0055)
    for x in np.arange(-xi-.01,xi+.011,.027): dome(brass,(x,.135,.451),(0,0,1),.0095,.006)
    for x in (-(W/2-.11),W/2-.11):
        for z in (zb+.09,zf-.09):
            for (y,rad,h) in ((.062,.052,.038),):
                dome(wood,(x,y,z),(0,1,0),rad,h); dome(wood,(x,y,z),(0,-1,0),rad,.036)
            tube(wood,[(x,y,z) for y in np.linspace(0,.028,4)],.028)
            tube(wood,[(x,y,z) for y in np.linspace(.085,.11,4)],.038)
    leather.V=[(p,n,(u[0]*.5,u[1]*.5)) for p,n,u in leather.V]
    boxes=[(0,0,0,inner,.45,.92),(0,.45,-.345,inner,top-.45,.23)]+[(s*(xi+.13),0,0,.26,top,.92) for s in (-1,1)]
    return {"leather":leather,"brass":brass,"wood":wood},boxes

# ---------- tiling worn-in leather ----------
def leather_maps(N=1024, cells=150, seed=4):
    rng=np.random.default_rng(seed); jx=rng.random((cells,cells)); jy=rng.random((cells,cells))
    y,x=np.mgrid[0:N,0:N]/N*cells
    k=np.fft.fftfreq(N)*N; kx,ky=np.meshgrid(k,k)
    def fft(sx,sy=None):
        n=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*np.exp(-(kx**2/(2*sx**2)+ky**2/(2*(sy or sx)**2)))))
        return (n-n.mean())/n.std()
    x=(x+fft(40)*.25)%cells; y=(y+fft(40)*.25)%cells
    ix=x.astype(int); iy=y.astype(int); f1=np.full((N,N),9.); f2=f1.copy()
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            a=(ix+dx)%cells; b=(iy+dy)%cells
            d=np.hypot(ix+dx+jx[b,a]-x, iy+dy+jy[b,a]-y)
            f2=np.where(d<f1,f1,np.minimum(f2,d)); f1=np.minimum(f1,d)
    grain=np.clip((f2-f1)/.22,0,1)**.7
    crease=np.zeros((N,N))
    for sx,sy in ((34,9),(9,30),(22,22)):
        n=fft(sx,sy); gate=np.clip(fft(7)-.3,0,1)
        crease=np.maximum(crease,np.exp(-(n/.09)**2)*gate)
    wear=np.clip((fft(3)*.6+fft(10)*.3+fft(40)*.25-.2)/1.8,0,1)
    scuff=np.clip(fft(60,14)-2.0,0,1)*np.clip(wear*2,0,1)
    height=grain*.5+fft(120)*.08+fft(16)*.3-crease*1.3
    gx=(np.roll(height,-1,1)-np.roll(height,1,1))*.9; gy=(np.roll(height,-1,0)-np.roll(height,1,0))*.9
    nm=np.dstack([-gx,gy,np.ones_like(gx)]); nm/=np.linalg.norm(nm,axis=2,keepdims=True)
    normal=Image.fromarray(((nm*.5+.5)*255).astype(np.uint8))
    smoothness=np.clip(.40+.08*grain+.14*wear-.15*crease-.12*scuff,0,1)
    gloss=Image.fromarray((np.dstack([smoothness,1-.25*crease,np.zeros_like(grain)])*255).astype(np.uint8))
    shade=(.90+.10*grain+.05*fft(9)+.018*fft(180))*(1-.30*crease)
    return dict(shade=shade,wear=wear,scuff=scuff),normal,gloss

LEATHERS=[("Oxblood",(92,30,28)),("Chestnut",(112,58,32)),("Tan",(148,94,52)),("Racing green",(34,62,44)),("Navy",(34,44,70)),("Black",(34,31,30))]
def leather_colour(maps,rgb):
    base=np.array(rgb,float)[None,None,:]; w=maps["wear"][:,:,None]; s=maps["scuff"][:,:,None]
    faded=base*1.22+np.array((26,17,10))
    col=base*(1-.48*w)+faded*.48*w
    col=col*(1-.5*s)+(faded+30)*.5*s
    return Image.fromarray(np.clip(col*maps["shade"][:,:,None],0,255).astype(np.uint8))
