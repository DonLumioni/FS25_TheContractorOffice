"""Meeting wall: job board, whiteboard, noticeboard and wall map. Back at z=0, centred on y=0 (placed by the builder)."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from decor import *
from walls import wood, moulding

F="/usr/share/fonts/truetype/dejavu/"
def font(n,s):
    p={"hand":"fonts/caveat-latin-700-normal.woff","marker":"fonts/permanent-marker-latin-400-normal.woff",
       "serif":F+"DejaVuSerif-Bold.ttf","sans":F+"DejaVuSans-Bold.ttf","plain":F+"DejaVuSans.ttf"}[n]
    return ImageFont.truetype(p,s)
def grain(im,amt,n=160,seed=1):
    a=np.asarray(im,float); r=np.random.default_rng(seed)
    g=np.asarray(Image.fromarray((r.random((n,n))*255).astype(np.uint8)).resize(im.size,Image.BICUBIC),float)/255-.5
    return Image.fromarray(np.clip(a*(1+amt*g)[:,:,None],0,255).astype(np.uint8))
def sheet(M,tex,cx,cy,z,w,h,tilt=0.0,uv=(0,0,1,1)):
    u0,v0,u1,v1=uv; ca,sa=math.cos(tilt),math.sin(tilt)
    P=[(cx+x*ca-y*sa,cy+x*sa+y*ca,z) for x,y in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
    quad(M[tex],P,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],(0,0,1))
def pin(M,c,x,y,z):
    lathe_z=None
    dome(M[c],(x,y,z),(0,0,1),.009,.006); dome(M[c],(x,y,z+.006),(0,0,1),.006,.008)
def frame(M,mat,w,h,t,d):
    m=M[mat]
    for y in (-h/2+t/2,h/2-t/2): wood(m,(0,y,d/2),(w,t,d),.006)
    for x in (-w/2+t/2,w/2-t/2): wood(m,(x,0,d/2),(t,h-2*t,d),.006)

# ---------- job board ----------
DAYS=["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY"]
JOBS=[("Mowing","Top Field","Dave - Tractor 1"),("Baling","Long Meadow","Tom - Baler"),("Muck cart","Bank Farm","Sarah - Loader"),
      ("Drilling","12 Acre","Dave - Tractor 2"),("Spraying","Brook Side","Sarah - Sprayer"),("Hedges","Mill Lane","Tom - Tractor 3"),
      ("Silage","Home Farm","ALL HANDS"),("Ploughing","Far Piece","Dave - Tractor 1"),("Servicing","Workshop","Tom - Combine"),
      ("Haulage","Grain store","Sarah - Pickup"),("Rolling","Church Field","Dave - Quad"),("Fencing","Top Field","Tom - Post driver")]
CARDS=((250,240,150),(250,250,244),(178,218,240),(186,232,170),(248,196,150))
def cards_image():
    im=Image.new("RGB",(1024,1024),(250,250,244))
    for i,(a,b,c) in enumerate(JOBS):
        t=Image.new("RGB",(256,340),CARDS[(i*3)%5]); d=ImageDraw.Draw(t)
        d.rectangle([0,0,255,54],fill=(34,62,46)); d.text((128,28),"JOB %03d"%(141+i),font=font("sans",28),fill=(255,255,255),anchor="mm")
        for j,(s,sz) in enumerate(((a,66),(b,52),(c,38))):
            f=font("hand",sz)
            while s and d.textlength(s,font=f)>236: sz-=2; f=font("hand",sz)
            d.text((128,104+j*78),s,font=f,fill=(24,30,70),anchor="mm")
        for y in (140,218,296): d.line([(20,y),(236,y)],fill=(150,150,150),width=2)
        im.paste(grain(t,.08,seed=i),((i%4)*256,(i//4)*340))
    return im
def head_image(text,bg=(34,62,46),fg=(240,214,130)):
    im=Image.new("RGB",(1024,128),bg); d=ImageDraw.Draw(im); d.rectangle([8,8,1015,119],outline=fg,width=4)
    d.text((512,64),text,font=font("serif",66),fill=fg,anchor="mm"); return grain(im,.1)
def days_image():
    im=Image.new("RGB",(1024,64),(236,230,214)); d=ImageDraw.Draw(im)
    for i,n in enumerate(DAYS): d.text((102+i*205,32),n,font=font("sans",28),fill=(30,40,34),anchor="mm"); d.line([(205*i,0),(205*i,64)],fill=(120,110,90),width=3)
    return im

def cork_image():
    r=np.random.default_rng(4); a=np.full((1024,1024,3),(172,126,78),float)
    im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im)
    for _ in range(26000):
        x,y=r.uniform(0,1024,2); s=r.uniform(1,6); k=r.uniform(.55,1.45)
        d.ellipse([x,y,x+s*r.uniform(.6,1.8),y+s],fill=tuple(int(min(v*k,255)) for v in (168,122,76)))
    return grain(im,.22,n=300)

def jobboard():
    M=new(); W,H=1.40,1.02
    frame(M,"timber",W,H,.06,.05); sheet(M,"cork",0,0,.020,W-.10,H-.10)
    sheet(M,"jobhead",0,.385,.032,.80,.10); sheet(M,"days",0,.285,.030,1.26,.06)
    r=np.random.default_rng(12); k=0
    for row,y in enumerate((.135,-.085,-.305)):
        for col in range(5):
            if (row,col) in ((1,3),(2,1),(2,4),(2,2)): continue
            x=-.504+.252*col+r.uniform(-.012,.012); t=r.uniform(-.06,.06); z=.028+.001*r.random()
            sheet(M,"cards",x,y+r.uniform(-.008,.008),z,.145,.190,t,((k%4)/4,(k//4)*340/1024,(k%4+1)/4,(k//4+1)*340/1024)); k+=1
            pin(M,("red","blue","yellow","green")[int(r.integers(4))],x,y+.092,z)
    return M,(W,H)

# ---------- whiteboard ----------
def white_image():
    W,H=1536,1024; im=Image.new("RGB",(W,H),(244,246,246)); d=ImageDraw.Draw(im); r=np.random.default_rng(9)
    for _ in range(26):                                                          # faint old rubbing
        x,y=r.uniform(0,W),r.uniform(0,H); d.ellipse([x,y,x+r.uniform(80,300),y+r.uniform(30,90)],fill=(238,241,242))
    im=im.filter(ImageFilter.GaussianBlur(9)); d=ImageDraw.Draw(im)
    K,B,R,G=(30,30,36),(28,60,150),(176,32,30),(30,120,60)
    d.text((60,70),"THIS WEEK",font=font("marker",82),fill=K,anchor="lm"); d.line([(62,128),(500,120)],fill=R,width=8)
    y=215
    for day,job,who,c in (("Mon","1st cut silage - Home Farm","all",B),("Tue","Baling - Long Meadow","TB",B),("Wed","Muck away - Bank Farm","SJ",G),
                          ("Thu","Drill 12 Acre (if dry!)","DM",B),("Fri","Service combine","TB",R)):
        d.text((70,y),day,font=font("marker",50),fill=K,anchor="lm"); d.text((220,y),job,font=font("hand",64),fill=c,anchor="lm")
        d.text((1010,y),who,font=font("marker",46),fill=K,anchor="lm"); d.line([(60,y+54),(1090,y+50+int(r.integers(8)))],fill=(120,124,130),width=3); y+=118
    d.text((1150,215),"REMEMBER",font=font("marker",48),fill=R,anchor="lm")
    for i,s in enumerate(("Diesel order","Ring Mr Hughes","Grease baler","Timesheets!")):
        d.text((1150,300+i*70),"- "+s,font=font("hand",56),fill=K,anchor="lm")
    d.ellipse([1150,610,1470,760],outline=R,width=7); d.text((1310,685),"Rain Thurs?",font=font("hand",60),fill=B,anchor="mm")
    d.line([(1180,900),(1240,840),(1300,880),(1400,790)],fill=G,width=8,joint="curve"); d.line([(1360,790),(1402,788),(1398,830)],fill=G,width=8)
    d.text((70,900),"Tea fund: you know who you are",font=font("hand",54),fill=G,anchor="lm")
    return im
def whiteboard():
    M=new(); W,H=1.56,1.06
    frame(M,"alu",W,H,.035,.030); sheet(M,"white",0,0,.018,W-.06,H-.06)
    for x in (-W/2+.02,W/2-.02):
        for y in (-H/2+.02,H/2-.02): cbox(M["black"],(x,y,.020),(.048,.048,.026),.008)
    cbox(M["alu"],(0,-H/2-.005,.05),(.90,.014,.085),.004); cbox(M["alu"],(0,-H/2+.006,.090),(.90,.022,.008),.002)
    for x,c in ((-.30,"red"),(-.13,"blue"),(.04,"black"),(.21,"green")):
        tube(M["white_plastic"],[(x,-H/2+.014,.058),(x+.11,-H/2+.014,.060)],.012,k=12); tube(M[c],[(x+.11,-H/2+.014,.060),(x+.145,-H/2+.014,.0607)],.013,k=12)
    cbox(M["blue"],(.36,-H/2+.026,.055),(.11,.034,.055),.008); cbox(M["black"],(.36,-H/2+.008,.055),(.11,.012,.055),.003)
    return M,(W,H+.05)

# ---------- noticeboard ----------
def memo(title,lines,bg):
    im=Image.new("RGB",(360,480),bg); d=ImageDraw.Draw(im); sz=40
    while d.textlength(title,font=font("sans",sz))>330: sz-=2
    d.text((180,50),title,font=font("sans",sz),fill=(20,20,24),anchor="mm"); d.line([(30,92),(330,92)],fill=(20,20,24),width=4)
    for i,s in enumerate(lines):
        sz=42
        while d.textlength(s,font=font("hand",sz))>320: sz-=2
        d.text((30,140+i*58),s,font=font("hand",sz),fill=(30,36,70),anchor="lm")
    return grain(im,.07)
def memos_image():
    im=Image.new("RGB",(1440,480),(255,255,255))
    for i,a in enumerate((("HEALTH & SAFETY",["Isolate the PTO","Chock the trailer","Watch overhead","power lines","Tell someone","where you are"],(250,250,244)),
        ("HOLIDAY ROTA",["June - Sarah","July - (nobody!)","Aug - HARVEST","Sept - Tom","Oct - Dave"],(196,226,244)),
        ("FOR SALE",["Set of 10 ewes","ask in office","","Old quad trailer","needs a wheel"],(250,238,160)),
        ("BBQ",["Friday after","silage!","","Bring a chair","Burgers on us"],(198,236,180)))): im.paste(memo(*a),(i*360,0))
    return im
def noticeboard():
    M=new(); W,H=1.12,.86
    frame(M,"timber",W,H,.05,.045); sheet(M,"cork",0,0,.018,W-.08,H-.08)
    sheet(M,"notehead",0,.325,.030,.62,.078)
    for i,(x,y,w,h,t) in enumerate(((-.36,.07,.22,.29,.04),(-.11,.09,.21,.28,-.03),(.36,-.20,.19,.25,.06),(-.33,-.24,.18,.24,-.07))):
        sheet(M,"memos",x,y,.026+.0005*i,w,h,t,(i/4,0,(i+1)/4,1)); pin(M,("red","blue","yellow","red")[i],x,y+h/2-.022,.027)
    for x,y,n,t in ((.17,.12,"ph_harvest",-.04),(.37,.07,"ph_forager",.07),(.11,-.19,"ph_sprayer",.03)):
        sheet(M,"white_plastic",x,y,.028,.20,.152,t); sheet(M,n,x,y+.004,.0292,.182,.128,t); pin(M,"green",x,y+.066,.030)
    return M,(W,H)

# ---------- wall map ----------
def map_image():
    W,H=2048,1365; r=np.random.default_rng(21); im=Image.new("RGB",(W,H),(232,228,208)); d=ImageDraw.Draw(im)
    nx,ny=9,7; P=np.array([[(70+i*(W-140)/nx+(r.uniform(-62,62) if 0<i<nx else 0), 70+j*(H-140)/ny+(r.uniform(-52,52) if 0<j<ny else 0)) for i in range(nx+1)] for j in range(ny+1)])
    fills=((198,214,160),(226,216,162),(212,224,180),(230,208,170),(188,206,150),(236,232,204))
    ours=[(2,2),(2,3),(3,2),(3,3),(3,4),(4,3),(4,4),(1,5),(2,5),(4,6),(5,6)]
    n=1; cells=[]
    for j in range(ny):
        for i in range(nx):
            q=[tuple(P[j,i]),tuple(P[j,i+1]),tuple(P[j+1,i+1]),tuple(P[j+1,i])]; d.polygon(q,fill=fills[int(r.integers(6))],outline=(110,120,80))
            cx,cy=np.mean(q,0); cells.append((cx,cy,q,(j,i)))
    for j,i in ((0,6),(0,7),(1,7),(5,1),(6,1),(3,8)):                               # woods
        q=[tuple(P[j,i]),tuple(P[j,i+1]),tuple(P[j+1,i+1]),tuple(P[j+1,i])]; d.polygon(q,fill=(148,182,126))
        cx,cy=np.mean(q,0)
        for _ in range(60): x,y=cx+r.uniform(-75,75),cy+r.uniform(-50,50); d.ellipse([x-9,y-9,x+9,y+9],fill=(96,138,86),outline=(70,100,62))
    for cx,cy,q,k in cells:
        if k in ours: d.line(q+[q[0]],fill=(196,40,36),width=9,joint="curve"); d.text((cx,cy),str(n),font=font("serif",46),fill=(60,40,30),anchor="mm"); n+=1
    river=[(x,330+120*math.sin(x/300)+40*math.sin(x/90)+x*.28) for x in range(0,W+40,40)]
    d.line(river,fill=(84,138,184),width=26,joint="curve"); d.line(river,fill=(146,190,220),width=14,joint="curve")
    for road,w in (([(0,1050),(420,960),(760,1010),(1180,860),(1500,900),(2048,720)],30),([(760,0),(820,420),(760,1010),(880,1365)],20),([(1180,860),(1260,520),(1640,300),(2048,260)],16)):
        d.line(road,fill=(120,90,60),width=w+6,joint="curve"); d.line(road,fill=(244,196,110),width=w,joint="curve")
    for x,y,name in ((860,610,"Home Farm"),(1500,1010,"Bank Farm"),(430,420,"Cornhill"),(1620,470,"Mill Lane")):
        for _ in range(9): a,b=x+r.uniform(-46,46),y+r.uniform(-30,30); d.rectangle([a,b,a+r.uniform(16,34),b+r.uniform(12,22)],fill=(130,74,58),outline=(60,40,30))
        d.text((x,y+58),name,font=font("serif",40),fill=(20,20,20),anchor="mm",stroke_width=5,stroke_fill=(240,236,220))
    d.rectangle([20,20,W-20,H-20],outline=(60,60,50),width=6)
    d.rectangle([60,H-230,620,H-60],fill=(244,240,226),outline=(60,60,50),width=4)
    d.text((340,H-185),"CORNHILL CONTRACTING",font=font("serif",36),fill=(30,60,40),anchor="mm")
    d.line([(90,H-125),(160,H-125)],fill=(196,40,36),width=10); d.text((180,H-125),"Our fields",font=font("plain",32),fill=(20,20,20),anchor="lm")
    d.line([(400,H-125),(470,H-125)],fill=(84,138,184),width=14); d.text((490,H-125),"River",font=font("plain",32),fill=(20,20,20),anchor="lm")
    d.polygon([(1950,80),(1920,170),(1950,148),(1980,170)],fill=(30,30,30)); d.text((1950,205),"N",font=font("serif",44),fill=(30,30,30),anchor="mm")
    for x in range(W//3,W,W//3): d.line([(x,20),(x,H-20)],fill=(214,210,192),width=3)       # folds
    d.line([(20,H//2),(W-20,H//2)],fill=(214,210,192),width=3)
    return grain(im,.12,n=420)
def wallmap():
    M=new(); W,H=1.80,1.22
    frame(M,"timber",W,H,.055,.045); sheet(M,"map",0,0,.018,W-.09,H-.09)
    for c,x,y in (("red",-.20,.12),("red",.14,-.05),("blue",.05,.19),("yellow",.42,-.22),("green",-.42,.26)): dome(M[c],(x,y,.030),(0,0,1),.016,.016); tube(M["alu"],[(x,y,.018),(x,y,.031)],.002,k=6)
    cbox(M["brass"],(0,H/2+.045,.012),(.46,.06,.016),.006); sheet(M,"maphead",0,H/2+.045,.022,.44,.048)
    return M,(W,H+.15)

def textures():
    return {"cork":cork_image(),"cards":cards_image(),"jobhead":head_image("JOB  BOARD"),"notehead":head_image("NOTICES"),
            "maphead":head_image("OUR  PATCH",(186,152,80),(44,30,10)),"days":days_image(),"white":white_image(),"memos":memos_image(),"map":map_image()}
ITEMS=[("jobboard",jobboard),("whiteboard",whiteboard),("noticeboard",noticeboard),("wallmap",wallmap)]
