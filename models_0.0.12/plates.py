"""Blue-and-white transferware plates: shaped rim, painted pattern, leaning on the rack."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter

def plate_image(N=2048,seed=11):
    rng=np.random.default_rng(seed); c=N/2; R=N/2
    im=Image.new("RGB",(N,N),(238,238,232)); d=ImageDraw.Draw(im)
    DEEP,MID,PALE,WHITE=(28,48,112),(62,92,156),(128,154,200),(238,238,232)
    def pt(r,a): return (c+r*R*math.cos(a), c+r*R*math.sin(a))
    def ring(r,w,col): d.ellipse([c-r*R,c-r*R,c+r*R,c+r*R],outline=col,width=max(int(w*R),1))
    def blob(x,y,a,l,w,col):
        P=[]
        for i in range(24):
            t=i/24*2*math.pi; u=l*math.cos(t)*R; v=w*math.sin(t)*R*(1-.35*math.cos(t))
            P.append((x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a)))
        d.polygon(P,fill=col)
    def leaf(x,y,a,l):
        blob(x,y,a,l,l*.45,DEEP if rng.random()<.5 else MID)
        e=(math.cos(a)*l*R*.9,math.sin(a)*l*R*.9); d.line([(x-e[0],y-e[1]),(x+e[0],y+e[1])],fill=PALE,width=max(int(l*R*.07),1))
    def flower(x,y,r,petals=7):
        for layer,(s,col,edge) in enumerate(((1.0,MID,DEEP),(.68,PALE,MID),(.40,WHITE,MID))):
            off=rng.random()*6
            for i in range(petals):
                a=off+i*2*math.pi/petals; px,py=x+math.cos(a)*r*s*R*.55,y+math.sin(a)*r*s*R*.55
                blob(px,py,a,r*s*.55,r*s*.40,edge); blob(px,py,a,r*s*.45,r*s*.30,col)
        for i in range(14):
            a=rng.random()*6.3; q=rng.random()**.5*r*.2*R; d.ellipse([x+math.cos(a)*q-4,y+math.sin(a)*q-4,x+math.cos(a)*q+4,y+math.sin(a)*q+4],fill=DEEP)
    # rim: blue ground, scrolling vine, flowers
    d.ellipse([c-.975*R,c-.975*R,c+.975*R,c+.975*R],fill=MID); d.ellipse([c-.69*R,c-.69*R,c+.69*R,c+.69*R],fill=WHITE)
    for _ in range(900):
        a=rng.random()*6.29; r=rng.uniform(.73,.93); x,y=pt(r,a); leaf(x,y,rng.random()*6.29,rng.uniform(.018,.034))
    for i in range(8):
        a=i*math.pi/4
        for s in (-1,1):
            for k in range(5):
                b=a+s*(.14+.055*k); x,y=pt(.83+.05*math.sin(k*1.4),b); leaf(x,y,b+math.pi/2+s*.8,.05-.004*k)
        x,y=pt(.83,a); d.ellipse([x-.115*R,y-.115*R,x+.115*R,y+.115*R],fill=WHITE); flower(x,y,.105)
    for i in range(96):
        x,y=pt(.955,i*math.pi/48); d.ellipse([x-.017*R,y-.017*R,x+.017*R,y+.017*R],fill=WHITE); d.ellipse([x-.007*R,y-.007*R,x+.007*R,y+.007*R],fill=DEEP)
    ring(.99,.016,DEEP); ring(.928,.008,DEEP); ring(.722,.012,DEEP); ring(.69,.022,DEEP)
    for i in range(72):
        x,y=pt(.645,i*math.pi/36); blob(x,y,i*math.pi/36,.030,.012,MID)
    ring(.605,.006,MID)
    # centre spray
    for a0,L in ((-2.6,.40),(-1.2,.36),(.3,.42),(1.7,.34),(2.8,.30)):
        prev=(c,c)
        for k in range(1,9):
            a=a0+.09*k; r=L*k/8; x,y=pt(r,a); d.line([prev,(x,y)],fill=DEEP,width=7); prev=(x,y)
            for s in (-1,1): leaf(x+math.cos(a+s*1.4)*.028*R,y+math.sin(a+s*1.4)*.028*R,a+s*.9,.040-.002*k)
        flower(*prev,.07,6)
    flower(c,c+.02*R,.21,9)
    im=im.filter(ImageFilter.GaussianBlur(1.1))
    mott=np.asarray(Image.fromarray((rng.random((160,160))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255-.5
    a=np.asarray(im,float); ink=np.clip((236-a.mean(2))/160,0,1)
    return Image.fromarray(np.clip(a*(1+.22*mott*ink)[:,:,None],0,255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS)

def plate(M,x,y,z,r,lean=.17,spin=0.0,K=56):
    # (radius, depth) from centre of the face, out over the rim and round to the back
    face=[(.001,.000),(.30,.000),(.56,.001),(.64,.004),(.72,.013),(.86,.019),(.965,.024),(1.0,.022)]
    back=[(1.0,.022),(.97,.014),(.74,.004),(.62,-.006),(.54,-.006),(.52,-.001),(.001,-.001)]
    ca,sa=math.cos(lean),math.sin(lean)
    def turn(px,py,pz):                                   # tip the top back, pivoting on the bottom edge
        dy=py+r
        return (x+px, y-r+dy*ca+pz*sa, z-dy*sa+pz*ca)
    for prof,is_back in ((face,False),(back,True)):
        P=[]; uv=[]
        for f,dz in prof:
            ring=[]; t=[]
            for i in range(K+1):
                a=i/K*2*math.pi
                ring.append(turn(f*r*math.cos(a),f*r*math.sin(a),dz*r/.125))
                if is_back: t.append((.5,.5+.0))
                else: t.append((.5+.5*f*math.cos(a+spin),.5-.5*f*math.sin(a+spin)))
            P.append(ring); uv.append(t)
        M["ceramic" if is_back else "plate"].grid(P,uv,flip=True)

# ---------- scenic centre in the old English transfer-printed style ----------
def scene(S=1400,seed=5):
    rng=np.random.default_rng(seed); ink=np.zeros((S,S))
    im=Image.new("L",(S,S),0); d=ImageDraw.Draw(im); U=S/100
    def pts(P): return [(x*U,y*U) for x,y in P]
    def poly(P,v): d.polygon(pts(P),fill=v)
    def line(P,v,w=.25): d.line(pts(P),fill=v,width=max(int(w*U),1),joint="curve")
    def dabs(cx,cy,rx,ry,n,v,s=.55):
        for _ in range(n):
            a=rng.random()*6.29; q=rng.random()**.5; x,y=cx+math.cos(a)*q*rx, cy+math.sin(a)*q*ry
            shade=v*(.45+.75*max(0,(y-cy)/ry*.6+(x-cx)/rx*.3+.45))
            b=rng.random()*3.1; l=s*(.7+rng.random())
            d.line([((x-math.cos(b)*l)*U,(y-math.sin(b)*l*.6)*U),((x+math.cos(b)*l)*U,(y+math.sin(b)*l*.6)*U)],fill=int(min(shade,255)),width=int(.45*U))
    def clump(cx,cy,r,v):
        for i in range(9): dabs(cx+rng.uniform(-r,r)*.8,cy+rng.uniform(-r,r)*.6,r*.55,r*.42,110,v)
    # sky: thin engraved strokes, heavier at the top
    for k in range(34):
        y=4+k*1.3
        for _ in range(9): x=rng.uniform(0,100); line([(x,y),(x+rng.uniform(3,11),y)],int(max(70-k*2.2,8)),.18)
    for cx,cy,r in ((62,20,9),(74,24,7),(38,16,6)):
        for i in range(14): x,y=cx+rng.uniform(-r,r),cy+rng.uniform(-r,r)*.35; rr=rng.uniform(2,4); d.ellipse(pts([(x-rr,y-rr*.7),(x+rr,y+rr*.7)]),fill=0)
    # far hills
    for base,v,amp in ((45,55,5),(50,80,3.5)):
        ridge=[(x,base+amp*math.sin(x*.07+base)+rng.random()*.6) for x in range(0,101,4)]
        poly(ridge+[(100,62),(0,62)],v//2); line(ridge,v+30,.3)
        for _ in range(260):
            x=rng.uniform(0,100); y=np.interp(x,[p[0] for p in ridge],[p[1] for p in ridge])+rng.uniform(.5,8); line([(x,y),(x+1.2,y+.5)],v,.2)
    for x in (44,48,52,70,73,86): clump(x,52,2.6,110)
    # farmhouse with barn
    def house(x,y,w,h,roof):
        poly([(x,y),(x+w,y),(x+w,y-h),(x,y-h)],18); line([(x,y),(x+w,y),(x+w,y-h),(x,y-h),(x,y)],190,.3)
        poly([(x-1,y-h),(x+w*.5,y-h-roof),(x+w+1,y-h)],150); 
        for i in range(1,7): line([(x-1+i*(w+2)/14,y-h-i*roof/7),(x+w+1-i*(w+2)/14,y-h-i*roof/7)],225,.2)
        for i in range(int(w//3.4)): wx=x+1.3+i*3.4; poly([(wx,y-h+1.4),(wx+1.6,y-h+1.4),(wx+1.6,y-h+3.6),(wx,y-h+3.6)],215)
        line([(x+w*.75,y-h-roof*.45),(x+w*.75,y-h-roof-1)],210,1.2)
    house(55,58,14,8,6); house(69,58,9,5.5,4)
    # river and arched bridge
    poly([(0,62),(100,59),(100,82),(0,86)],14)
    for _ in range(420):
        x=rng.uniform(0,100); y=rng.uniform(62,83); line([(x,y),(x+rng.uniform(2,7),y)],int(rng.uniform(40,130)),.2)
    deck=[(x,62.5-4.2*math.sin(math.pi*(x-22)/34)) for x in range(22,57,2)]
    poly(deck+[(56,70),(22,70)],75)
    for row in range(14):
        yy=59.6+row*.8
        for k in range(22,56,3):
            xx=k+(row%2)*1.5
            if yy>62.5-4.2*math.sin(math.pi*(min(max(xx,22),56)-22)/34)+.6: line([(xx,yy),(xx+2.4,yy)],int(rng.uniform(110,190)),.2); line([(xx,yy),(xx,yy+.8)],120,.15)
    line(deck,220,.7); line([(x,y-2.2) for x,y in deck],160,.35)
    for x,y in deck[::2]: line([(x,y),(x,y-2.2)],160,.3)
    for cx,r in ((31,4.6),(45,4.6)):
        d.pieslice(pts([(cx-r,70-r),(cx+r,70+r)]),180,360,fill=200); d.pieslice(pts([(cx-r+.9,70-r+.9),(cx+r-.9,70+r-.9)]),180,360,fill=25)
    for cx in (31,45):
        for i in range(8): line([(cx-3+i*.2,71+i*.8),(cx+3-i*.2,71+i*.8)],110-i*9,.25)
    # near bank, grazing cattle, fence
    bank=[(0,80),(15,77),(33,82),(55,85),(72,79),(88,75),(100,73)]
    poly(bank+[(100,100),(0,100)],70)
    for _ in range(1500):
        x=rng.uniform(0,100); y=np.interp(x,[p[0] for p in bank],[p[1] for p in bank])+rng.uniform(-1,16); line([(x,y),(x+rng.uniform(-.6,.6),y-rng.uniform(.8,2.2))],int(rng.uniform(70,235)),.22)
    def cow(x,y,s,face):
        def P(q): return [(x+face*a*s,y+b*s) for a,b in q]
        def oval(cx,cy,rx,ry,v):
            (ax,ay),=P([(cx,cy)]); d.ellipse(pts([(ax-rx*s,ay-ry*s),(ax+rx*s,ay+ry*s)]),fill=v)
        for lx,v in ((-3.3,150),(-2.3,240),(2.0,150),(3.0,240)): line(P([(lx,0),(lx+.15,2.0),(lx,3.8)]),v,.55*s)
        oval(-.2,-1.2,4.6,2.3,235); oval(-.2,-1.25,4.25,2.0,28); oval(-2.8,-1.6,1.8,1.8,28)
        for cx,cy,rx,ry in ((-2.3,-1.7,1.5,1.2),(1.1,-.9,1.7,1.3),(.2,-2.4,.8,.6)): oval(cx,cy,rx,ry,190)
        poly(P([(2.8,-2.8),(5.0,-1.8),(6.0,.2),(4.6,.6),(3.2,-.4)]),205); oval(5.6,.6,1.15,.8,225); oval(4.9,-.7,.35,.7,240)
        line(P([(-4.5,-2.0),(-5.3,-.4),(-5.1,1.8)]),220,.3); oval(-5.1,2.1,.35,.6,240)
        for k in range(60): lx=rng.uniform(-4,3.6); line(P([(lx,rng.uniform(.0,.9)),(lx+.6,rng.uniform(-.3,.4))]),120,.15)
    cow(62,81,1.25,-1); cow(77,79,.85,1)
    for x in range(6,34,5): line([(x,83),(x,89)],240,.8)
    line([(5,84.5),(33,85.5)],220,.55); line([(5,87),(33,88)],220,.55)
    # framing oak on the left, shrubs right
    line([(13,86),(12,66),(14,52),(11,40)],250,4.2); line([(13,62),(22,48),(27,42)],240,1.6); line([(12,52),(3,40)],240,1.6)
    for y in range(44,86,2): line([(11+rng.random(),y),(12+rng.random(),y+3)],120,.35)
    for cx,cy,r in ((10,24,10),(22,32,9),(3,34,8),(28,43,6),(16,14,7)): clump(cx,cy,r,200)
    clump(93,62,7,190); clump(97,50,6,170); clump(4,82,6,230); clump(95,88,9,235); clump(46,94,8,225)
    return im

def scenic_image(N=2048):
    base=np.asarray(plate_image(N).resize((N,N),Image.LANCZOS),float)
    c=N/2; rad=.685*N/2; S=int(2*rad)
    art=scene().resize((S,S),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7))
    v=np.asarray(art,float)/255
    white=np.array((238,238,232.)); mid=np.array((70,100,164.)); deep=np.array((18,34,96.))
    t=v[:,:,None]; col=np.where(t<.55, white+(mid-white)*(t/.55), mid+(deep-mid)*((t-.55)/.45))
    yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-S/2,yy-S/2)/(S/2); a=np.clip((.955-rr)/.02,0,1)[:,:,None]
    out=base.copy(); o=int(c-S/2); inner=np.empty((S,S,3)); inner[:]=white; inner=inner*(1-a)+col*a
    disc=(rr<=1)[:,:,None]; out[o:o+S,o:o+S]=np.where(disc,inner,out[o:o+S,o:o+S])
    img=Image.fromarray(np.clip(out,0,255).astype(np.uint8)); d=ImageDraw.Draw(img); R=N/2
    for r,w in ((.69,.022),(.655,.007),(.625,.004)): d.ellipse([c-r*R,c-r*R,c+r*R,c+r*R],outline=(28,48,112),width=int(w*R))
    return img.resize((1024,1024),Image.LANCZOS)
