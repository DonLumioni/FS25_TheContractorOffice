"""Book-spine atlas and oil paintings."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBold.ttf"

def fbm(h,w,rng,base=4,octs=6,sx=1,gain=.55):
    out=np.zeros((h,w)); amp=1; tot=0
    for o in range(octs):
        n=base*2**o
        small=Image.fromarray((rng.random((max(n,2),max(int(n*sx),2)))*255).astype(np.uint8))
        out+=amp*(np.asarray(small.resize((w,h),Image.BICUBIC),float)/255-.5); tot+=amp; amp*=gain
    return out/tot

# ---------- spines: 32 across, 3 high ----------
COLS,ROWS,N=32,3,2048
CW,CH=N//COLS,N//ROWS
TITLES=["SOILS","DRAINAGE","BARLEY","WHEAT","THE HERD","FENCING","FORESTRY","PLOUGHING","HUSBANDRY","THE HORSE","SILAGE","ORCHARDS","ROOT CROPS","SHEEP","DAIRY","HEDGEROWS",
        "STUD BOOK","ALMANAC","ACCOUNTS","LEDGER","MACHINERY","HARVEST","PASTURE","POULTRY","THE PLOUGH","LAND LAW","SEEDS","GRASSLAND","CATTLE","TILLAGE","FIELD BOOK","WEATHER"]
HIDES=[(98,30,28),(34,62,44),(32,42,72),(140,94,52),(84,48,28),(36,30,28),(120,52,30),(72,70,42),(158,132,96),(62,24,36)]
GOLD=(214,172,86)
def spine_atlas(seed=11):
    rng=np.random.default_rng(seed); atlas=Image.new("RGB",(N,N),(40,30,24))
    height=np.zeros((N,N)); gold=Image.new("L",(N,N),0)
    for i in range(COLS*ROWS):
        S=4; w,h=CW*S,CH*S; col=np.array(HIDES[rng.integers(len(HIDES))],float)*rng.uniform(.85,1.12)
        a=col[None,None,:]*(1+.30*fbm(h,w,rng,5,6,.5)+.10*fbm(h,w,rng,90,2,.4))[:,:,None]
        yy=np.mgrid[0:h,0:w][0]/h
        rub=np.clip((np.abs(yy-.5)-.40)*7,0,1)*np.clip(.6+2.5*fbm(h,w,rng,14,4,.4),0,1)       # worn head and tail
        a=a*(1-.6*rub[:,:,None])+np.array((196,164,122))*.6*rub[:,:,None]
        im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); g=Image.new("L",(w,h),0); d=ImageDraw.Draw(im); gd=ImageDraw.Draw(g)
        def line(y,t=5): d.rectangle((0,y*h,w,y*h+t),fill=GOLD); gd.rectangle((0,y*h,w,y*h+t),fill=255)
        bands=(.055,.21,.415,.60,.78,.935)
        for b in bands:
            for k in range(-22,23):
                f=1.32-abs(k+8)/40 if k<6 else .62
                row=im.crop((0,int(b*h)+k,w,int(b*h)+k+1)); im.paste(row.point(lambda v:int(min(v*f,255))),(0,int(b*h)+k))
            line(b-.022,4); line(b+.020,4)
        def text(y,s,size,label=None):
            font=ImageFont.truetype(F,size)
            while d.textlength(s,font=font)>w*.86 and size>18: size-=2; font=ImageFont.truetype(F,size)
            if label: d.rectangle((6,y*h-size*.8,w-6,y*h+size*.8),fill=label,outline=GOLD,width=4); gd.rectangle((6,y*h-size*.8,w-6,y*h+size*.8),outline=255,width=4)
            for dr,c in ((d,GOLD),(gd,255)): dr.text((w/2,y*h),s,font=font,fill=c,anchor="mm")
        title=TITLES[rng.integers(len(TITLES))]; label=((110,28,24),(28,44,30),(24,22,22),None)[rng.integers(4)]
        if len(title)>7 and " " in title:
            a1,a2=title.split(" ",1); text(.292,a1,58,label); text(.340,a2,58,label)
        elif len(title)>7:                                    # long titles run down the spine
            font=ImageFont.truetype(F,62); tw=int(d.textlength(title,font=font))+24
            t=Image.new("L",(tw,90),0); ImageDraw.Draw(t).text((tw/2,45),title,font=font,fill=255,anchor="mm"); t=t.rotate(-90,expand=True)
            pos=(w//2-45,int(.50*h-tw/2))
            im.paste(Image.new("RGB",t.size,GOLD),pos,t); g.paste(255,pos,t)
        else: text(.315,title,70,label)
        if not (len(title)>7 and " " not in title):
            text(.505,("VOL. "+["I","II","III","IV","V","VI"][rng.integers(6)]) if rng.random()<.7 else str(rng.integers(1884,1996)),40)
            for y in (.69,.855):
                cx,cy,r=w/2,y*h,w*.20
                for dr,c in ((d,GOLD),(gd,255)):
                    dr.polygon([(cx,cy-r*1.3),(cx+r*.35,cy-r*.35),(cx+r,cy),(cx+r*.35,cy+r*.35),(cx,cy+r*1.3),(cx-r*.35,cy+r*.35),(cx-r,cy),(cx-r*.35,cy-r*.35)],fill=c)
                    for sx in (-1,1):
                        for sy in (-1,1): dr.ellipse((cx+sx*r*1.25-7,cy+sy*r*1.4-7,cx+sx*r*1.25+7,cy+sy*r*1.4+7),fill=c)
        # gilt wears unevenly
        ga=np.asarray(g,float)*np.clip(.95+1.3*fbm(h,w,rng,24,4,.4),.25,1)/255
        base=np.asarray(im,float); plain=np.clip(a,0,255)
        mix=np.where((np.asarray(g)>0)[:,:,None], plain+(base-plain)*ga[:,:,None], base)
        x=np.linspace(-1,1,w); shade=(.55+.45*np.sqrt(np.clip(1-(x*.93)**2,0,1)))+.10*np.exp(-((x+.3)/.18)**2)
        mix=np.clip(mix*shade[None,:,None],0,255).astype(np.uint8)
        cx_,cy_=(i%COLS)*CW,(i//COLS)*CH
        atlas.paste(Image.fromarray(mix).resize((CW,CH),Image.LANCZOS),(cx_,cy_))
        gold.paste(Image.fromarray((ga*255).astype(np.uint8)).resize((CW,CH),Image.LANCZOS),(cx_,cy_))
    gm=np.asarray(gold,float)/255
    gloss=Image.fromarray((np.dstack([.42+.33*gm,np.ones((N,N)),.75*gm])*255).astype(np.uint8))
    return atlas,gloss

# ---------- oil paintings ----------
def oil(kind,W=1024,H=740):
    rng=np.random.default_rng(31+kind)
    skies=[((88,128,180),(238,214,170)),((112,142,178),(214,220,214)),((70,92,140),(246,182,112))]
    top,low=[np.array(c,float) for c in skies[kind]]; hz=int(H*.48)
    yy,xx=np.mgrid[0:H,0:W].astype(float)
    t=np.clip(yy/hz,0,1)[:,:,None]; a=top*(1-t)+low*t
    cl=fbm(H,W,rng,4,7,1.0,.62); cl2=np.roll(cl,(14,8),(0,1))
    dens=np.clip((cl+.02)*4.5,0,1)*np.clip((hz-yy)/(hz*.25),0,1); lit=np.clip((cl-cl2)*9+.55,0,1)[:,:,None]
    white=np.array(((250,232,204),(240,240,234),(255,208,150))[kind],float); grey=np.array(((150,146,164),(146,154,166),(128,100,128))[kind],float)
    a=a*(1-dens[:,:,None])+(grey*(1-lit)+white*lit)*dens[:,:,None]
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(img,"RGBA")
    haze=np.array(low)
    def mix(c,f): return tuple(int(v) for v in np.array(c)*(1-f)+haze*f)
    def ridge(y0,amp,ph): return [y0+amp*(math.sin(x/W*4.3+ph)+.5*math.sin(x/W*11+ph*2.1)+.12*math.sin(x/W*47+ph)) for x in range(W+1)]
    def land(line,col): d.polygon([(x,y) for x,y in enumerate(line)]+[(W,H),(0,H)],fill=col)
    def dab(x,y,rx,ry,c,al=255): d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c+(al,))
    def clump(x,y,r,dark,mid,light,n):
        for f,col,off,cnt in ((1.0,dark,0,n),(.8,mid,-.18,n*2//3),(.55,light,-.34,n//3)):
            for _ in range(cnt):
                ang=rng.uniform(0,6.3); rr=math.sqrt(rng.random())*r*f
                px=x+rr*math.cos(ang)+off*r*.8; py=y+rr*.8*math.sin(ang)+off*r
                c=tuple(int(np.clip(v+rng.normal(0,9),0,255)) for v in col)
                s=max(r*.075,1.2); dab(px,py,s*rng.uniform(.8,1.7),s*rng.uniform(.5,1.1),c,235)
    def tree(x,y,s,f=0.0):
        trunk=mix((66,48,34),f); greens=[np.array(mix(c,f)) for c in (((24,42,22),(62,88,34),(160,164,68)),((22,42,28),(54,92,40),(140,170,82)),((50,38,20),(124,84,32),(222,158,56)))[kind]]
        dab(x+s*.12,y+3,s*.55,s*.055,mix((24,36,18),f),120)
        tips=[]
        def limb(px,py,ang,ln,wd,depth):
            qx=px+math.cos(ang)*ln; qy=py-math.sin(ang)*ln
            d.line((px,py,qx,qy),fill=trunk+(255,),width=max(int(wd),1))
            if depth<4:
                for _ in range(3): limb(qx,qy,ang+rng.uniform(-.85,.85),ln*rng.uniform(.62,.84),wd*.55,depth+1)
            if depth>=2: tips.append((qx,qy))
        limb(x,y,math.pi/2,s*.34,s*.085,0)
        cx0=x; cy0=y-s*.66
        tips.sort(key=lambda p:rng.random())
        for tone in (0,1,2):
            for px,py in tips:
                if tone==2 and rng.random()<.45: continue
                lx=px-(tone*s*.018)+rng.normal(0,s*.015); ly=py-(tone*s*.022)
                if tone==2 and (lx-cx0)+(ly-cy0)>s*.12: continue
                for _ in range(int((26,18,10)[tone])):
                    qx=lx+rng.normal(0,s*.037); qy=ly+rng.normal(0,s*.030)
                    c=tuple(int(np.clip(v+rng.normal(0,11),0,255)) for v in greens[tone]); rr=max(s*.010,.9)
                    dab(qx,qy,rr*rng.uniform(.7,1.7),rr*rng.uniform(.6,1.3),c,225)
    # distance
    land(ridge(hz-30,17,kind),mix((70,96,128),.45)); land(ridge(hz-6,11,kind+2),mix((68,96,92),.30))
    far=ridge(hz+18,8,kind+4); land(far,mix((112,132,70),.18))
    for _ in range(420):
        x=rng.uniform(0,W); y=far[int(x)]+rng.uniform(-3,30) if rng.random()<.35 else far[int(x)]+rng.uniform(-2,4)
        clump(x,y,rng.uniform(3,8),*[mix(c,.28) for c in ((44,62,40),(66,88,48),(104,120,62))],n=14)
    mid=ridge(hz+66,9,kind+1); land(mid,((188,150,62),(108,138,52),(128,92,56))[kind])
    vx=W*(.30,.62,.55)[kind]; top_=hz+62
    if kind!=1:                                           # furrows or stubble lines to the distance
        for i,x in enumerate(np.linspace(-W*1.4,W*2.4,74)):
            c=((216,180,88),(150,116,48)) if kind==0 else ((156,110,66),(82,58,40))
            d.polygon([(vx,top_),(x,H),(x+24,H)],fill=c[i%2]+(150,))
    # hedge between fields
    for x in np.arange(0,W,9):
        if not (W*.40<x<W*.47): clump(x,mid[int(x)]+rng.uniform(-3,3),rng.uniform(8,13),(36,52,28),(58,80,36),(108,120,52),n=34)
    for _ in range(26000 if kind==1 else 16000):          # grass and straw, bigger when nearer
        y=top_+14+(H-top_-14)*rng.random()**.8; x=rng.uniform(0,W); f=(y-top_)/(H-top_)
        base=np.array((((206,168,78),(112,140,50),(140,104,62))[kind]))*(1+.34*rng.normal()*.6)
        c=tuple(int(np.clip(v,0,255)) for v in base); l=2+f*f*20
        d.line((x,y,x+rng.normal(0,l*.22),y-l*(.5 if kind==2 else 1)),fill=c+(200,),width=1+int(f*2))
    def house(x,y,s):
        d.rectangle((x-s,y-s*.7,x+s*.5,y),fill=(196,176,142)); d.rectangle((x+s*.5,y-s*.7,x+s*.85,y),fill=(136,116,96))
        d.polygon([(x-s*1.1,y-s*.68),(x-s*.75,y-s*1.25),(x+s*.3,y-s*1.25),(x+s*.62,y-s*.68)],fill=(122,68,48))
        d.polygon([(x+s*.3,y-s*1.25),(x+s*.95,y-s*.68),(x+s*.62,y-s*.68)],fill=(90,52,40))
        for cx_ in (-.72,.1): d.rectangle((x+s*cx_,y-s*1.5,x+s*cx_+s*.14,y-s*1.18),fill=(120,70,50))
        for wx in (-.82,-.42,-.02):
            for wy in (-.56,-.26): d.rectangle((x+s*wx,y+s*wy,x+s*(wx+.16),y+s*(wy+.15)),fill=(62,56,54),outline=(226,214,190))
        clump(x-s*1.2,y-s*.2,s*.45,(36,52,28),(60,84,38),(110,124,54),n=120)
    if kind==0:
        house(W*.70,hz+68,34); tree(W*.14,H*.74,250); tree(W*.90,hz+96,130,.08)
        def bale(x,y,r):
            dab(x+r*1.1,y+r*.86,r*1.8,r*.2,(70,52,20),150)
            d.rectangle((x,y-r,x+r*1.25,y+r),fill=(172,130,52)); dab(x+r*1.25,y,r*.62,r,(160,118,46))
            for _ in range(int(r*9)):
                py=rng.uniform(-1,1); px=rng.uniform(0,1.6); c=(226,190,92) if py<0 else (128,92,36)
                d.line((x+px*r,y+py*r*.96,x+px*r+rng.uniform(3,12),y+py*r*.96+rng.uniform(-1,1)),fill=c+(220,),width=2)
            dab(x,y,r*.66,r,(196,156,66))
            for k in np.linspace(.92,.08,8): d.ellipse((x-r*.66*k,y-r*k,x+r*.66*k,y+r*k),outline=(132,96,38) if int(k*9)%2 else (232,198,104),width=2)
        for x,y,r in ((.50,.67,19),(.62,.70,26),(.40,.76,34),(.66,.86,56)): bale(W*x,H*y,r)
    if kind==1:
        house(W*.20,hz+66,30); tree(W*.78,H*.80,310)
        def sheep(x,y,s,face):
            dab(x+s*.2,y+s*.85,s*1.3,s*.2,(36,60,24),130)
            for lx in (-.6,-.25,.3,.6): d.line((x+lx*s,y+s*.2,x+lx*s,y+s*.85),fill=(52,42,36),width=max(int(s*.16),2))
            for _ in range(130):
                ang=rng.uniform(0,6.3); rr=math.sqrt(rng.random()); px=x+rr*math.cos(ang)*s*.95; py=y+rr*math.sin(ang)*s*.55
                v=int(np.clip(212-(py-y)/s*75+rng.normal(0,9),80,250)); dab(px,py,s*.16,s*.13,(v,v-6,v-22))
            dab(x+face*s*1.02,y-s*.12,s*.27,s*.33,(56,46,40)); dab(x+face*s*.88,y-s*.36,s*.2,s*.08,(56,46,40))
        for x,y,s,f in ((.34,.66,11,1),(.42,.68,13,-1),(.52,.73,22,1),(.30,.80,34,1),(.58,.87,44,-1),(.12,.72,18,-1)): sheep(W*x,H*y,s,f)
    if kind==2:
        house(W*.24,hz+70,40); tree(W*.08,hz+120,180); tree(W*.86,H*.70,220); tree(W*.95,H*.74,160)
        for _ in range(40):                                # gulls following the plough
            x=rng.normal(W*.6,90); y=rng.normal(hz+10,52); s=rng.uniform(4,10)
            d.line((x-s,y-s*.3,x,y+s*.15),fill=(246,240,226),width=2); d.line((x,y+s*.15,x+s,y-s*.45),fill=(246,240,226),width=2)
    # brushwork, canvas and varnish
    a=np.asarray(img.resize((W,H),Image.LANCZOS),float)
    jx=(fbm(H,W,rng,200,2,1.4)*3).astype(int); jy=(fbm(H,W,rng,200,2,1.4)*3).astype(int)
    a=a[np.clip(yy.astype(int)+jy,0,H-1),np.clip(xx.astype(int)+jx,0,W-1)]
    relief=fbm(H,W,rng,90,3,1.4); a*=(1+.22*(relief-np.roll(relief,(2,2),(0,1))))[:,:,None]
    
    r=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)); a*=(1-.22*np.clip(r-.6,0,1))[:,:,None]
    a=(a-118)*1.06+118
    return Image.fromarray(np.clip(a*np.array((1.02,.985,.91)),0,255).astype(np.uint8)).crop((16,16,W-16,H-16)).resize((W,H),Image.LANCZOS)
