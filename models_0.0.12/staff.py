"""Staff area: steel lockers (one left open) and a PPE station. Back at z=0, front faces +z."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from decor import *
from walls import wood

BODY=((.80,.215,.085,.09),(.95,.20,.075,.09),(1.10,.185,.072,.07),(1.28,.19,.08,.05),(1.42,.215,.082,.03),(1.50,.205,.07,.02),(1.56,.13,.055,0),(1.60,.05,.04,0),(1.63,.012,.02,0))
def shield(rows=36):
    """Left and right edge of the logo on each row (0..1), so the badge can be cut to its own outline."""
    im=Image.open("../co10/photos/logo.png").convert("RGB"); a=np.asarray(im,float)
    mark=(np.abs(a-255).sum(2)>90); ys=np.where(mark.any(1))[0]; xs=np.where(mark.any(0))[0]
    x0,x1,y0,y1=xs[0],xs[-1],ys[0],ys[-1]; out=[]
    for i in range(rows+1):
        y=int(y0+(y1-y0)*min(max(i/rows,.004),.996)); cols=np.where(mark[y])[0]
        out.append((y/im.height,cols[0]/im.width,cols[-1]/im.width))
    return out,(x0+x1)/2/im.width,(x1-x0)/im.width,(y1-y0)/im.height
def badge(M,x,top,cz,s_,dx,y,width,art="logo"):
    """A badge wrapped round the front of the jacket body: the company shield, or a supplied patch."""
    if art=="logo": rows,mid,wf,hf=shield(); full=width/wf; h=full*hf
    else:
        im=Image.open(f"brand/{art}.png"); full=width; h=width*im.height/im.width; mid=.5
        rows=[(i/20,0.0,1.0) for i in range(21)]
    ys=[b[0] for b in BODY]; P=[]; uv=[]
    for i,(v,l,r) in enumerate(rows):
        yy=y+h/2-h*i/(len(rows)-1); rx,rz,f=(np.interp(yy,ys,[b[j] for b in BODY]) for j in (1,2,3))
        line=[]; t_=[]
        for u in np.linspace(l,r,25):
            px=dx+(u-mid)*full; t=math.acos(max(min(px/rx,.98),-.98)); wob=1.6*f*math.sin(7*t+yy*5)
            line.append((x+px*s_, top-(1.63-yy)*s_, cz+(rz*math.sin(t)*(1+wob)+.007)*s_)); t_.append((u,v))
        P.append(line); uv.append(t_)
    P=np.array(P); M[art].grid(P,uv,flip=normals_grid(P)[len(rows)//2,12][2]<0)

def jacket(M,mat,x,top,cz,bands=True,s_=1.0,arm=.255,logo=None,trim=None,art="logo"):
    """Hanging jacket, collar at height top."""
    w=M[mat]; Y=lambda y: top-(1.63-y)*s_
    body=BODY
    loft(w,[((x,Y(y),cz),rx*s_,rz*s_,f) for y,rx,rz,f in body])
    sleeve=((.255,.90,.040,.06),(.252,1.05,.048,.09),(.235,1.25,.055,.10),(.205,1.42,.062,.05),(.16,1.49,.05,0))
    for s in (-1,1):
        loft(w,[((x+s*u*arm/.255*s_,Y(y),cz),r*s_,r*.8*s_,f) for u,y,r,f in sleeve])
        if logo!="back": cbox(M[trim] if trim else w,(x+s*.05*s_,Y(1.50),cz+.072*s_),(.085*s_,.10,.012),.005,tilt=s*.5)
        if bands:
            for u,y,r,f in ((.253,1.00,.047,0),(.251,1.07,.052,0)):
                loft(M["reflect"],[((x+s*u*arm/.255*s_,Y(y)+d,cz),(r+.004)*s_,(r*.8+.006)*s_,0) for d in (-.018,0,.018)])
    if bands:
        for y,rx,rz in ((.98,.197,.078),(1.10,.188,.076)):
            loft(M["reflect"],[((x,Y(y)+d,cz),(rx+.006)*s_,(rz+.010)*s_,0) for d in (-.022,0,.022)])
    if trim:                                                                               # contrast hem, waist and cuffs
        for y,rx,rz,d in ((.84,.213,.085,.035),(1.12,.187,.073,.012)):
            loft(M[trim],[((x,Y(y+e),cz),(np.interp(y+e,[b[0] for b in BODY],[b[1] for b in BODY])+.004)*s_,(np.interp(y+e,[b[0] for b in BODY],[b[2] for b in BODY])+.005)*s_,np.interp(y+e,[b[0] for b in BODY],[b[3] for b in BODY])) for e in np.linspace(-d,d,5)])
        for s in (-1,1): loft(M[trim],[((x+s*.255*arm/.255*s_,Y(.93)+e,cz),.047*s_,.040*s_,0) for e in (-.028,0,.028)])
    if logo=="chest": badge(M,x,top,cz,s_,.090,1.335,.098 if art=="logo" else .125,art)
    if logo=="back": badge(M,x,top,cz,s_,0,1.305,.285,art); return
    tube(M["black"],[(x,Y(.82),cz+.092*s_),(x,Y(1.0),cz+.081*s_),(x,Y(1.28),cz+.086*s_),(x,Y(1.45),cz+.082*s_)],.005,k=6)

def hardhat(M,mat,x,y,z,turn=0.0):
    """Base of the brim at height y."""
    m=M[mat]
    lathe(m,(x,y,z),[(.118,.012),(.140,.004),(.142,0),(.136,0),(.116,.008)],40)
    lathe(m,(x,y,z),[(.118,.010),(.114,.045),(.100,.085),(.072,.115),(.038,.130),(.001,.134)],40)
    for off in (0,-.032,.032):
        h=math.sqrt(max(1-(off/.118)**2,0))
        tube(m,[(x+off,y+.012+.126*h*math.sin(t),z+.116*h*math.cos(t)) for t in np.linspace(.15,math.pi-.15,18)],.007 if off==0 else .004,k=8)

def welly(M,x,z,lean=0.0):
    r=M["rubber"]; s=math.sin(lean)
    lathe(M["black"],(x,0,z),[(.001,0),(.058,0),(.060,.022),(.001,.023)],24)
    loft(r,[((x+s*y,y,z+dz),rx,rz,0) for y,rx,rz,dz in ((.02,.058,.060,0),(.07,.055,.058,0),(.12,.050,.054,0),(.22,.055,.060,0),(.34,.063,.068,0),(.36,.066,.071,0))])
    loft(r,[((x,y,z+dz),rx,rz,0) for y,rx,rz,dz in ((.02,.058,.060,.075),(.055,.054,.070,.075),(.085,.046,.062,.055),(.11,.030,.040,.03))])
    lathe(M["black"],(x,0,z+.078),[(.001,0),(.060,0),(.062,.022),(.001,.023)],24)
    lathe(M["black"],(x+s*.36,.355,z),[(.068,0),(.070,.012),(.060,.012),(.058,0)],24)
    loft(M["mud"],[((x,y,z+dz),rx,rz,.10) for y,rx,rz,dz in ((.016,.064,.082,.04),(.045,.061,.076,.045),(.066,.054,.062,.035))])

LW,LH,LD=.42,1.85,.48
def lockers():
    M=new(); st=M["locker"]; dk=M["lockerdark"]; br=M["brass"]; n=3
    total=n*LW; cbox(M["black"],(0,.06,LD/2),(total-.04,.12,LD-.08),.004)
    for i in range(n):
        cx=(i-1)*LW; y0=.12; h=LH-.12
        cbox(dk,(cx,y0+h/2,.012),(LW,h,.024),.002)
        for x in (-LW/2+.008,LW/2-.008): cbox(st,(cx+x,y0+h/2,LD/2),(.016,h,LD),.003)
        for y in (y0+.008,LH-.008): cbox(st,(cx,y,LD/2),(LW,.016,LD),.003)
        opened=(i==2); door=new(); w=LW-.014; dh=h-.014
        cbox(door["locker"],(0,0,0),(w,dh,.018),.004)
        cbox(door["locker"],(0,-.09,.011),(w-.07,dh-.46,.006),.003)                         # pressed panel
        for base in (dh/2-.09,-dh/2+.20):
            for k in range(5): cbox(door["lockerdark"],(0,base-k*.024,.0105),(w*.55,.010,.004),.002)
        cbox(door["brass"],(0,dh/2-.27,.014),(.15,.052,.004),.001)
        label(door,0,dh/2-.27,.0165,.138,.040,i)
        cbox(door["steel"],(w/2-.045,-.02,.018),(.028,.085,.018),.006); dome(door["black"],(w/2-.045,-.095,.010),(0,0,1),.013,.006)
        if not opened: place(M,door,t=(cx,y0+h/2,LD+.010))
        else:
            a=1.85; c_,s_=math.cos(a),math.sin(a); R=[[c_,0,s_],[0,1,0],[-s_,0,c_]]
            hinge=np.array((cx+LW/2-.007,y0+h/2,LD+.010)); place(M,door,R,tuple(hinge+np.array(R)@np.array((-w/2,0,0))))
            cbox(st,(cx,1.55,LD/2),(LW-.03,.014,LD-.05),.002)                                # shelf
            hardhat(M,"white",cx+.02,1.558,.27)
            tube(M["steel"],[(cx-.18,1.47,.25),(cx+.18,1.47,.25)],.008,k=8)
            jacket(M,"orange",cx,1.46,.27,s_=.82,arm=.215,logo="chest")
            welly(M,cx-.075,.24) if False else None
            for dx in (-.08,.07): lathe(M["black"],(cx+dx,y0+.017,.26),[(.001,0),(.055,0),(.060,.05),(.048,.09),(.046,.17),(.052,.175),(.001,.176)],20)
    cbox(st,(0,LH+.015,LD/2),(total+.02,.03,LD+.02),.006)
    lathe(M["orange"],(-.30,LH+.031,.24),[(.001,0),(.05,0),(.05,.22),(.04,.235),(.001,.236)],24)     # flask
    lathe(M["black"],(-.30,LH+.267,.24),[(.001,0),(.042,0),(.042,.04),(.001,.042)],24)
    cbox(M["timber"],(.22,LH+.09,.24),(.34,.12,.26),.012)
    return M

NAMES=["DAVE","SARAH","TOM"]
def atlas():
    im=Image.new("RGB",(512,512),(232,226,208)); d=ImageDraw.Draw(im); f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",66)
    for i,n in enumerate(NAMES): d.text((256,i*128+64),n,font=f,fill=(30,30,40),anchor="mm")
    f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",56)
    d.rectangle([0,384,511,511],fill=(30,84,52)); d.text((256,448),"PPE  STATION",font=f,fill=(240,240,230),anchor="mm")
    return im
def label(M,x,y,z,w,h,row,u=(0,1)):
    v0,v1=row*.25,row*.25+.25
    quad(M["labels"],[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],[(u[0],v1),(u[1],v1),(u[1],v0),(u[0],v0)],(0,0,1))

def ppe():
    M=new(); t=M["timber"]; br=M["brass"]; st=M["steel"]; W=1.60
    for x in (-W/2+.03,W/2-.03):
        wood(t,(x,1.02,.035),(.06,2.04,.07),.008); wood(t,(x,.02,.24),(.07,.04,.48),.008); wood(t,(x,.25,.42),(.05,.46,.05),.006)
    for y in (.62,.82,1.02,1.22,1.42,1.62): wood(t,(0,y,.022),(W-.12,.16,.022),.004)
    wood(t,(0,1.80,.17),(W+.04,.035,.34),.008); wood(t,(0,1.98,.03),(W-.02,.13,.03),.006)
    label(M,0,1.98,.047,.62,.10,3)
    for x,c in zip((-.52,-.04,.46),("yellow","white","orange")): hardhat(M,c,x,1.818,.19)
    for x in (.21,):                                                                        # ear defenders
        for s in (-1,1): lathe(M["red"],(x+s*.075,1.818,.20),[(.001,0),(.040,.004),(.048,.04),(.040,.085),(.001,.09)],24)
        tube(M["black"],[(x+.075*math.cos(a),1.86+.11*math.sin(a),.20) for a in np.linspace(0,math.pi,20)],.008,k=8)
    for x,c,tr,lg,art in ((-.47,"jblack","yellow2","back","jd"),(0,"jblack","red","back","mf"),(.47,"orange",None,"back","logo")):
        tube(br,[(x,1.66,.035),(x,1.66,.10),(x,1.645,.14),(x,1.67,.17)],.010,k=10)
        jacket(M,c,x,1.655,.14,bands=tr is None,s_=.88,arm=.225,logo=lg,trim=tr,art=art)
    wood(t,(0,.47,.30),(W-.06,.045,.36),.010); wood(t,(0,.475,.46),(W-.08,.03,.05),.008)
    for x,z,a in ((-.60,.24,0),(-.44,.23,.04),(.02,.25,0),(.19,.22,-.06),(.46,.24,0),(.62,.23,.03)): welly(M,x,z,a)
    for x,c in ((-.30,"orange"),(.30,"black")):                                              # gloves on the bench
        cbox(M[c],(x,.505,.34),(.09,.026,.12),.012)
        for k in range(4): tube(M[c],[(x-.033+.022*k,.505,.39),(x-.033+.022*k,.503,.44)],.010,k=8)
        tube(M[c],[(x+.04,.505,.33),(x+.075,.503,.37)],.011,k=8)
    return M

# ---------- work boots and trousers ----------
def boot(M,x,z,leather,kind="lace",turn=0.0,y0=0.0):
    """Safety boot, toe towards +z. kind: lace or dealer."""
    B_=new(); l=B_[leather]; top=.19 if kind=="lace" else .165
    foot=lambda m,rows: loft(m,[((0,y,dz),rx,rz,f) for y,rx,rz,dz,f in rows])
    foot(B_["black"],((0,.062,.132,.028,0),(.008,.069,.140,.028,0),(.026,.069,.140,.028,0)))          # tread
    foot(B_["welt"],((.026,.067,.137,.028,0),(.040,.066,.135,.028,0)))
    foot(l,((.040,.064,.132,.028,0),(.062,.062,.128,.026,0),(.082,.058,.108,.010,0),(.100,.053,.078,-.015,0),(.118,.051,.062,-.028,.02),(top-.03,.053,.060,-.032,.02),(top,.057,.064,-.032,0)))
    lathe(B_["black"],(0,top-.006,-.032),[(.058,0),(.061,.010),(.053,.012),(.048,0)],32)            # padded collar
    if kind=="lace":
        P=[(.066,.088),(.090,.072),(.108,.050),(.128,.036),(.150,.033),(.172,.032)]
        for i,(y,dz) in enumerate(P):
            for s in (-1,1):
                dome(B_["steel"],(s*.024,y+.006,dz-.004),(s*.4,.3,1),.0045,.004)
                if i: tube(B_["lace"],[(-s*.024,P[i-1][0]+.006,P[i-1][1]),(s*.024,y+.006,dz)],.0028,k=6)
        tube(B_["lace"],[(-.022,.176,.033),(-.040,.196,.040),(-.012,.182,.038),(.012,.182,.038),(.040,.194,.042),(.024,.172,.040)],.0028,k=6)
    else:
        for s in (-1,1): cbox(B_["black"],(s*.052,.125,-.030),(.006,.075,.052),.002)                   # elastic gussets
        for dz in (.028,-.094): tube(B_["lace"],[(-.014,top-.01,dz),(-.012,top+.028,dz),(.012,top+.028,dz),(.014,top-.01,dz)],.004,k=6)
    c,s=math.cos(turn),math.sin(turn); place(M,B_,[[c,0,s],[0,1,0],[-s,0,c]],(x,y0,z))

def trousers(M,cloth,x,top,z):
    """Work trousers on a clip hanger, waistband at height top."""
    w=M[cloth]
    loft(w,[((x,top+d,z),rx,rz,f) for d,rx,rz,f in ((-.30,.158,.042,.04),(-.24,.172,.045,.03),(-.10,.160,.042,.02),(-.045,.148,.036,0),(0,.150,.036,0))])
    for s in (-1,1):
        loft(w,[((x+s*u,top+d,z),rx,rz,f) for d,u,rx,rz,f in ((-.98,.098,.064,.026,.02),(-.95,.097,.060,.025,.06),(-.78,.093,.068,.030,.10),(-.62,.088,.066,.028,.12),
            (-.55,.087,.074,.034,.06),(-.40,.085,.080,.038,.08),(-.26,.082,.086,.040,.03))])
        cbox(M["patch"],(x+s*.091,top-.60,z+.038),(.108,.19,.012),.012)                                # knee pad pocket
        cbox(w,(x+s*.135,top-.40,z+.040),(.075,.125,.022),.010); cbox(M["patch"],(x+s*.135,top-.345,z+.056),(.080,.030,.010),.003)
        tube(M["stitch"],[(x+s*.060,top-.035,z+.040),(x+s*.082,top-.085,z+.047),(x+s*.138,top-.12,z+.040)],.0022,k=6)
        cbox(M["patch"],(x+s*.098,top-.965,z),(.128,.030,.056),.006)                                   # hem
    cbox(M["patch"],(x,top-.020,z),(.306,.045,.078),.012)
    for dx in (-.105,-.04,.04,.105): cbox(w,(x+dx,top-.020,z+.042),(.014,.056,.006),.002)
    dome(M["steel"],(x,top-.020,z+.042),(0,0,1),.010,.006)
    tube(M["stitch"],[(x,top-.045,z+.040),(x,top-.17,z+.048),(x+.02,top-.22,z+.046)],.0022,k=6)
    cbox(M["timber"],(x,top+.035,z),(.34,.022,.030),.006)
    for dx in (-.12,.12): cbox(M["steel"],(x+dx,top+.008,z+.006),(.022,.050,.050),.004)
    tube(M["steel"],[(x,top+.045,z),(x,top+.09,z),(x-.018,top+.115,z),(x,top+.135,z),(x+.022,top+.115,z)],.0045,k=8)

def rack():
    """Trouser rail with a boot shelf."""
    M=new(); t=M["timber"]; st=M["steel"]; W=1.30
    for x in (-W/2+.03,W/2-.03):
        wood(t,(x,.82,.10),(.055,1.64,.055),.008); wood(t,(x,.02,.24),(.07,.04,.48),.008)
    wood(t,(0,1.62,.10),(W,.05,.06),.008); wood(t,(0,1.66,.18),(W+.04,.03,.34),.008)
    tube(st,[(-W/2+.05,1.52,.24),(W/2-.05,1.52,.24)],.013,k=12)
    for x in (-W/2+.05,W/2-.05): tube(st,[(x,1.52,.11),(x,1.52,.24)],.010,k=10)
    for x,c in ((-.39,"tblack"),(0,"tgrey"),(.39,"tgreen")): trousers(M,c,x,1.375,.24)
    for y in (.06,.30):
        for z in (.14,.25,.36): wood(t,(0,y,z),(W-.11,.025,.085),.004)
    for i,(x,c,k) in enumerate(((-.36,"tan","lace"),(.02,"brownb","dealer"),(.40,"blackb","lace"))):
        for s in (-1,1): boot(M,x+s*.078,.25,c,k,turn=s*.07+(i-1)*.05,y0=.313)
    for x,c,k in ((-.34,"brownb","lace"),(.30,"tan","dealer")):
        for s in (-1,1): boot(M,x+s*.078,.25,c,k,turn=s*.10,y0=.073)
    hardhat(M,"yellow",-.3,1.676,.18)
    return M
