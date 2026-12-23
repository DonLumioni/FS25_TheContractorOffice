"""The remaining items. Each stands on y=0 (wall items are centred on y=0), front faces +z."""
import math, numpy as np
from PIL import Image, ImageDraw
from decor import *
from walls import wood, moulding, panel_wall, panel_window, panel_door
from meeting import font, sheet, grain

def ball(m,c,r): dome(m,c,(0,1,0),r,r,n=9,k=20); dome(m,c,(0,-1,0),r,r,n=9,k=20)
def shell(m,cx,cz,prof,inward=False,k=48):
    """Oval turned surface: prof is (half width, half depth, height)."""
    a=np.linspace(0,2*math.pi,k+1)
    P=np.array([[(cx+rx*math.cos(t),y,cz+rz*math.sin(t)) for t in a] for rx,rz,y in prof])
    i=max(len(prof)//2,1); n=normals_grid(P)[i,0]; side=n[0] if abs(n[0])>.05 else n[1]
    m.grid(P,[[(t*.2,y*2) for t in a] for rx,rz,y in prof],flip=(side>0) if inward else (side<0))

# ---------- desk kit ----------
def keyboard(M,x,z,w=.42):
    cbox(M["beige"],(x,.012,z),(w,.022,.16),.008)
    for r,(n,zz) in enumerate(((13,-.052),(13,-.025),(12,.002),(11,.029))):
        for i in range(n): cbox(M["key"],(x-w/2+.028+i*(w-.056)/12,.027,z+zz),((w-.08)/13,.010,.022),.004)
    cbox(M["key"],(x,.027,z+.056),(w*.42,.010,.022),.004)
def computer():
    M=new(); cbox(M["black"],(0,.012,-.08),(.22,.018,.17),.008); cbox(M["black"],(0,.11,-.11),(.05,.19,.025),.008)
    cbox(M["black"],(0,.34,-.09),(.58,.36,.035),.010); sheet(M,"s_plan",0,.343,-.0715,.55,.326)
    keyboard(M,-.04,.11)
    shell(M["black"],.27,.12,((.030,.048,0),(.033,.052,.010),(.028,.046,.026),(.012,.022,.034),(.001,.001,.035)))
    tube(M["black"],[(.27,.008,.072),(.25,.006,-.02),(.10,.006,-.10)],.0025,k=6)
    shell(M["ceramic"],.36,-.02,((.001,.001,.004),(.036,.036,0),(.040,.040,.095),(.036,.036,.096)))
    shell(M["coffee"],.36,-.02,((.036,.036,.096),(.001,.001,.078)),inward=True)
    tube(M["ceramic"],[(.398,.075,-.02),(.428,.064,-.02),(.424,.034,-.02),(.397,.026,-.02)],.006,k=8)
    return M
def laptop():
    M=new(); cbox(M["alu"],(0,.011,0),(.37,.018,.26),.007); cbox(M["black"],(0,.021,.075),(.11,.002,.07),.001)
    for zz in (-.085,-.06,-.035,-.01,.015):
        for i in range(12): cbox(M["key"],(-.154+i*.028,.022,zz),(.022,.004,.019),.0015)
    lid=new(); cbox(lid["alu"],(0,.12,0),(.37,.24,.009),.004); sheet(lid,"s_mail",0,.122,.0052,.35,.218)
    a=-.28; c,s=math.cos(a),math.sin(a); place(M,lid,[[1,0,0],[0,c,-s],[0,s,c]],(0,.02,-.128))
    cbox(M["black"],(.27,.006,.07),(.075,.010,.150),.004)
    return M
def printer():
    M=new(); cbox(M["beige"],(0,.10,0),(.46,.19,.38),.028); cbox(M["black"],(0,.075,.19),(.34,.045,.012),.004)
    cbox(M["paperw"],(0,.062,.235),(.30,.006,.11),.001); cbox(M["beige"],(0,.052,.25),(.32,.008,.12),.002)
    cbox(M["black"],(0,.205,-.03),(.44,.022,.30),.009); cbox(M["beige"],(0,.226,-.04),(.43,.026,.29),.010)
    lay=new(); cbox(lay["paperw"],(0,.11,0),(.25,.23,.004),.001)
    a=-.42; c,s=math.cos(a),math.sin(a); place(M,lay,[[1,0,0],[0,c,-s],[0,s,c]],(0,.20,-.165))
    cbox(M["black"],(.12,.168,.192),(.15,.050,.008),.003); sheet(M,"s_lcd",.095,.168,.197,.08,.034)
    for i in range(3): dome(M["green" if i==0 else "alu"],(.152+i*.018,.170,.196),(0,0,1),.006,.004)
    return M
def wastebin():
    M=new(); m=M["steel"]
    for y,r in ((.008,.118),(.30,.150)): tube(m,[(r*math.cos(a),y,r*math.sin(a)) for a in np.linspace(0,2*math.pi,41)],.007,k=8)
    for i in range(30):
        a=i*math.pi/15; b=a+.55
        tube(m,[(.118*math.cos(a),.008,.118*math.sin(a)),(.150*math.cos(b),.30,.150*math.sin(b))],.0022,k=5)
        tube(m,[(.118*math.cos(b),.008,.118*math.sin(b)),(.150*math.cos(a),.30,.150*math.sin(a))],.0022,k=5)
    lathe(m,(0,0,0),[(.001,.006),(.118,.006),(.118,.002),(.001,.002)],40)
    r=np.random.default_rng(2)
    for x,y,z,s in ((0,.05,0,.05),(.05,.10,.02,.042),(-.045,.12,-.02,.045),(.01,.16,.03,.035)):
        cbox(M["paperw"],(x,y,z),(s*1.5,s*1.1,s*1.3),s*.55,tilt=float(r.uniform(-.8,.8)))
    return M
def radio():
    M=new(); t=M["timber"]
    cbox(t,(0,.12,0),(.40,.22,.15),.030); cbox(M["cream"],(0,.12,.077),(.36,.18,.006),.002)
    for i in range(11): tube(M["brass"],[(-.165,.05+i*.0135,.082),(-.015,.05+i*.0135,.082)],.0028,k=6)
    sheet(M,"s_dial",.085,.165,.0815,.15,.062)
    for x in (.045,.125): lathe_c=(x,.075,.08); dome(M["brass"],lathe_c,(0,0,1),.024,.022); dome(M["black"],(x,.075,.10),(0,0,1),.010,.008)
    for x in (-.15,.15): cbox(M["black"],(x,.006,0),(.04,.014,.10),.004)
    tube(M["brown"],[(-.14,.228,0),(-.11,.268,0),(.11,.268,0),(.14,.228,0)],.011,k=10)
    tube(M["steel"],[(.17,.23,-.05),(.29,.48,-.05)],.0028,k=6); ball(M["steel"],(.29,.48,-.05),.007)
    return M

# ---------- meeting room ----------
def turned_leg(M,x,z,h,r=.032,y0=0):
    lathe(M["timber"],(x,y0,z),[(.001,0),(r*.55,0),(r*.75,h*.05),(r*.55,h*.10),(r*.62,h*.16),(r,h*.55),(r*1.08,h*.66),(r*.6,h*.72),(r*.95,h*.76),(r*.6,h*.80),(r*1.05,h*.84),(r*1.05,h)],20)
    cbox(M["timber"],(x,y0+h*.92,z),(r*2.3,h*.16,r*2.3),.006)
def chair(leather="leather"):
    M=new(); t=M["timber"]
    for x in (-.20,.20):
        turned_leg(M,x,.19,.45,.026)
        tube(t,[(x,0,-.24),(x,.20,-.205),(x,.45,-.19),(x,.66,-.205),(x,.96,-.265)],.022,k=10)
    for x in (-.20,.20): wood(t,(x,.17,.0),(.024,.028,.40),.006)
    wood(t,(0,.17,.0),(.40,.028,.024),.006)
    wood(t,(0,.435,0),(.46,.055,.45),.012); rbox(M[leather],(0,.485,.01),(.41,.075,.39),.034,crown=.014)
    for k,(y,z,h) in enumerate(((.91,-.257,.11),(.66,-.21,.055))): wood(t,(0,y,z),(.40,h,.028),.012)
    wood(t,(0,.78,-.232),(.13,.20,.016),.007)
    for x in np.linspace(-.17,.17,9): dome(M["brass"],(x,.462,.228),(0,0,1),.006,.004)
    return M
def table_round():
    M=new(); t=M["timber"]
    lathe(t,(0,0,0),[(.001,.738),(.585,.738),(.600,.745),(.592,.752),(.602,.762),(.596,.775),(.001,.775)],72)
    lathe(t,(0,0,0),[(.55,.69),(.56,.738)],72)
    lathe(t,(0,0,0),[(.09,.12),(.10,.16),(.055,.20),(.05,.30),(.085,.40),(.09,.46),(.045,.56),(.06,.62),(.13,.69),(.001,.70)],40)
    for i in range(4):
        a=i*math.pi/2+math.pi/4; d=np.array((math.cos(a),0,math.sin(a)))
        tube(t,[d*u+(0,y,0) for u,y in ((.05,.17),(.16,.14),(.29,.07),(.40,.045),(.46,.04))],.036,k=12)
        dome(M["brass"],tuple(d*.47+(0,.012,0)),(0,1,0),.032,.038)
    return M
def table_long(L=1.8,W=.95):
    M=new(); t=M["timber"]
    cbox(t,(0,.755,0),(L,.040,W),.010); wood(t,(0,.727,0),(L-.05,.018,W-.05),.006)
    for z in (-W/2+.09,W/2-.09): wood(t,(0,.675,z),(L-.20,.09,.028),.006)
    for x in (-L/2+.09,L/2-.09): wood(t,(x,.675,0),(.028,.09,W-.20),.006)
    for x in (-L/2+.10,L/2-.10):
        for z in (-W/2+.10,W/2-.10): turned_leg(M,x,z,.72,.048)
    return M
def walltv():
    M=new(); cbox(M["black"],(0,0,.035),(1.26,.73,.05),.012); sheet(M,"s_tv",0,.004,.0615,1.21,.68)
    cbox(M["alu"],(0,-.358,.062),(.09,.012,.006),.002); return M

# ---------- staff room ----------
def coffee_table():
    M=new(); t=M["timber"]
    cbox(t,(0,.44,0),(1.15,.055,.62),.012); wood(t,(0,.15,0),(1.00,.025,.48),.006)
    for x in (-.51,.51):
        for z in (-.245,.245): turned_leg(M,x,z,.415,.040)
    for z in (-.245,.245): wood(t,(0,.375,z),(.96,.065,.024),.005)
    for x in (-.51,.51): wood(t,(x,.375,0),(.024,.065,.44),.005)
    lay=new(); sheet(lay,"s_mag",0,0,0,.21,.28,.3); place(M,lay,[[1,0,0],[0,0,1],[0,-1,0]],(-.25,.4685,.02))
    for x,z in ((.22,-.08),(.34,.10)):
        shell(M["ceramic"],x,z,((.001,.001,.472),(.036,.036,.468),(.040,.040,.56),(.036,.036,.561)))
        shell(M["coffee"],x,z,((.036,.036,.561),(.001,.001,.545)),inward=True)
        tube(M["ceramic"],[(x+.038,.540,z),(x+.068,.529,z),(x+.064,.500,z),(x+.037,.492,z)],.006,k=8)
    return M
def pooltable():
    M=new(); t=M["timber"]; L,W=2.24,1.28
    for x in (-L/2+.17,L/2-.17):
        for z in (-W/2+.17,W/2-.17): turned_leg(M,x,z,.60,.085)
    wood(t,(0,.655,0),(L-.10,.19,W-.10),.015)
    moulding(M["timber"],0,.655,L-.16,.17,1,[(0,W/2-.05),(.008,W/2-.035),(.022,W/2-.05)])
    for z in (-W/2+.07,W/2-.07): wood(t,(0,.785,z),(L,.07,.14),.022)
    for x in (-L/2+.07,L/2-.07): wood(t,(x,.785,0),(.14,.07,W-.28),.022)
    cbox(M["baize"],(0,.755,0),(L-.26,.03,W-.26),.002)
    for z in (-W/2+.158,W/2-.158):
        for x in (-.50,.50): cbox(M["baize"],(x,.795,z),(.84,.040,.042),.014)
    for x in (-L/2+.158,L/2-.158): cbox(M["baize"],(x,.795,0),(.042,.040,.86),.014)
    for x in (-L/2+.135,0,L/2-.135):
        for z in (-W/2+.135,W/2-.135):
            lathe(M["black"],(x,.771,z),[(.001,.001),(.058,.001)],32); lathe(M["brass"],(x,.812,z),[(.056,0),(.070,.004),(.074,.010),(.064,.012)],32)
    cols=("yellow","blue","red","purple","orange","green","maroon","black")
    k=0
    for row in range(5):
        for i in range(row+1):
            ball(M[cols[k%8] if k!=4 else "black"],(.40+row*.050,.799,(i-row/2)*.058),.0285); k+=1
    ball(M["ceramic"],(-.48,.799,.06),.0285)
    tube(M["ash"],[(-.95,.835,.30),(-.52,.808,.075)],.0085,k=12); tube(M["blue"],[(-.52,.808,.075),(-.51,.8074,.070)],.0075,k=10)
    return M
def tvstand():
    M=new(); t=M["timber"]
    cbox(t,(0,.56,0),(1.40,.035,.46),.008); wood(t,(0,.31,0),(1.32,.46,.42),.008)
    for x in (-.44,0,.44):
        wood(M["timber"],(x,.31,.218),(.40,.38,.016),.006); moulding(M["timber"],x,.31,.32,.30,1,[(0,.226),(.006,.234),(.016,.232),(.026,.224)])
        dome(M["brass"],(x+.15,.33,.228),(0,0,1),.014,.022)
    for x in (-.62,.62):
        for z in (-.17,.17): turned_leg(M,x,z,.09,.030)
    cbox(M["black"],(0,.592,-.02),(.42,.022,.22),.008); cbox(M["black"],(0,.65,-.06),(.07,.11,.03),.008)
    cbox(M["black"],(0,.98,-.04),(1.05,.60,.045),.010); sheet(M,"s_match",0,.983,-.0165,1.01,.555)
    cbox(M["black"],(.45,.592,.13),(.050,.016,.16),.006)
    return M
def cooler():
    M=new(); cbox(M["beige"],(0,.50,0),(.34,1.00,.34),.040); cbox(M["black"],(0,.79,.166),(.24,.22,.022),.008)
    for x,c in ((-.055,"blue"),(.055,"red")):
        cbox(M["alu"],(x,.86,.195),(.035,.035,.055),.008); cbox(M[c],(x,.89,.20),(.042,.022,.048),.008)
    cbox(M["alu"],(0,.69,.205),(.24,.014,.085),.004)
    for i in range(6): cbox(M["black"],(-.075+i*.03,.699,.205),(.008,.003,.07),.001)
    lathe(M["water"],(0,1.0,0),[(.05,0),(.055,.035),(.135,.075),(.140,.14),(.132,.155),(.140,.17),(.140,.27),(.132,.285),(.140,.30),(.136,.38),(.10,.42),(.001,.43)],40)
    lathe(M["beige"],(0,1.0,0),[(.085,0),(.080,.035),(.060,.04)],40)
    for i in range(7): shell(M["paperw"],.22,.06,((.024,.024,.62+i*.016),(.036,.036,.70+i*.016)))
    cbox(M["beige"],(.19,.66,.04),(.05,.08,.05),.012)
    return M
def coffee_station():
    M=new(); cab=M["cabinet"]; cbox(M["black"],(0,.05,-.02),(.86,.10,.50),.002); cbox(cab,(0,.49,0),(.90,.78,.56),.004); wood(M["timber"],(0,.90,.02),(.94,.045,.62),.006)
    for x,s in ((-.22,1),(.22,-1)):
        cbox(cab,(x,.49,.286),(.43,.74,.012),.002)
        for yy in (.148,.832): cbox(cab,(x,yy,.294),(.434,.055,.020),.004)
        for xx in (x-.19,x+.19): cbox(cab,(xx,.49,.294),(.055,.63,.020),.004)
        dome(M["brass"],(x+s*.16,.66,.304),(0,0,1),.016,.024)
    cbox(M["red"],(-.20,1.09,-.04),(.30,.335,.30),.045); cbox(M["black"],(-.20,1.04,.105),(.20,.17,.02),.006)
    cbox(M["alu"],(-.20,1.155,.13),(.12,.05,.08),.014)
    for dx in (-.03,.03): tube(M["alu"],[(-.20+dx,1.13,.14),(-.20+dx,1.085,.14)],.007,k=8)
    cbox(M["alu"],(-.20,.935,.12),(.24,.025,.14),.006)
    shell(M["ceramic"],-.20,.13,((.001,.001,.952),(.033,.033,.950),(.037,.037,1.03),(.033,.033,1.031)))
    for dx in (-.09,.09): dome(M["alu"],(-.20+dx,1.21,.112),(0,0,1),.018,.016)
    for i,(x,c) in enumerate(((.10,"ceramic"),(.24,"blue"),(.36,"ceramic"))):
        lathe(M[c],(x,.923,-.10),[(.001,0),(.052,0),(.056,.13),(.048,.145),(.001,.146)],32); lathe(M["timber"],(x,1.069,-.10),[(.045,0),(.045,.022),(.001,.024)],32)
    for i,x in enumerate((.12,.24,.36)):
        shell(M["ceramic"],x,.14,((.001,.001,.927),(.034,.034,.924),(.040,.040,1.015),(.036,.036,1.016)))
        tube(M["ceramic"],[(x,.995,.178),(x,.984,.208),(x,.954,.204),(x,.946,.177)],.006,k=8)
    return M
def dining_table():
    M=table_long(1.4,.85)
    shell(M["ceramic"],0,0,((.001,.001,.779),(.08,.08,.776),(.15,.15,.83),(.14,.14,.832)))
    for x,z,c in ((-.04,.02,"red"),(.05,-.02,"green"),(0,-.06,"yellow"),(.02,.06,"red")): ball(M[c],(x,.835,z),.042)
    return M

# ---------- washroom and safety ----------
def toilet():
    M=new(); c=M["ceramic"]
    shell(c,0,.06,((.12,.17,0),(.115,.165,.03),(.085,.125,.14),(.095,.145,.22),(.16,.22,.31),(.185,.255,.39),(.188,.258,.405)))
    shell(c,0,.06,((.188,.258,.405),(.140,.200,.408)),inward=True)
    shell(c,0,.07,((.140,.195,.408),(.125,.17,.34),(.07,.09,.27),(.001,.001,.26)),inward=True)
    lathe(M["water"],(0,.29,.075),[(.001,0),(.085,0)],40)
    shell(M["timber"],0,.065,((.19,.265,.410),(.195,.270,.424),(.180,.255,.436),(.135,.200,.432),(.130,.195,.416)))
    cbox(c,(0,.62,-.235),(.44,.42,.17),.040); cbox(c,(0,.85,-.235),(.47,.045,.19),.018); cbox(c,(0,.34,-.19),(.20,.14,.14),.040)
    cbox(M["alu"],(-.16,.76,-.142),(.085,.022,.022),.008)
    return M
def washbasin():
    M=new(); c=M["ceramic"]
    shell(c,0,0,((.085,.09,0),(.075,.08,.03),(.055,.06,.30),(.065,.07,.60),(.10,.10,.70)))
    shell(c,0,0,((.10,.10,.70),(.22,.17,.76),(.29,.22,.84),(.30,.23,.862)))
    shell(c,0,0,((.30,.23,.862),(.265,.195,.866)),inward=True)
    shell(c,0,.02,((.255,.165,.866),(.22,.14,.81),(.10,.07,.775),(.001,.001,.772)),inward=True)
    cbox(c,(0,.855,-.19),(.58,.045,.10),.016)
    br=M["brass"]; lathe(br,(0,.876,-.17),[(.028,0),(.028,.012),(.016,.022),(.016,.09),(.001,.096)],24)
    tube(br,[(0,.94,-.17),(0,.985,-.13),(0,.985,-.07),(0,.95,-.055)],.012,k=12)
    for x in (-.10,.10):
        lathe(br,(x,.876,-.17),[(.022,0),(.013,.014),(.013,.05),(.001,.052)],20)
        for dx,dz in ((.03,0),(-.03,0),(0,.03),(0,-.03)): tube(br,[(x,.916,-.17),(x+dx,.916,-.17+dz)],.005,k=8)
    wood(M["timber"],(0,1.42,-.225),(.56,.70,.035),.014); cbox(M["mirror"],(0,1.42,-.204),(.47,.61,.008),.003)
    cbox(M["alu"],(.42,1.12,-.22),(.10,.20,.07),.022); cbox(M["paperw"],(-.45,.98,-.22),(.17,.26,.025),.006)
    tube(br,[(-.56,1.12,-.215),(-.34,1.12,-.215)],.010,k=10)
    return M
def firstaid():
    M=new(); cbox(M["green"],(0,0,.06),(.42,.34,.12),.022); cbox(M["green"],(0,0,.124),(.39,.31,.010),.004)
    for w,h in ((.15,.05),(.05,.15)): cbox(M["paperw"],(0,.022,.131),(w,h,.005),.001)
    sheet(M,"s_aid",0,-.105,.132,.26,.050); cbox(M["alu"],(.175,0,.132),(.018,.07,.012),.004); return M
def extinguisher():
    M=new(); r=M["red"]
    lathe(r,(0,.04,0),[(.001,0),(.070,0),(.082,.015),(.082,.40),(.074,.44),(.045,.475),(.024,.49),(.001,.492)],40)
    lathe(M["black"],(0,.02,0),[(.001,0),(.085,0),(.085,.035),(.080,.04)],40)
    lathe(M["brass"],(0,.53,0),[(.022,0),(.022,.04),(.012,.05),(.012,.07),(.001,.072)],20)
    for y,dz in ((.605,.0),(.635,.0)): tube(M["black"],[(-.015,y-.01,0),(.10,y+(y-.605)*.3,0)],.008,k=8)
    tube(M["black"],[(-.01,.565,0),(-.10,.55,.02),(-.125,.44,.05),(-.10,.30,.082),(-.06,.22,.085)],.011,k=10)
    lathe(M["black"],(-.055,.17,.085),[(.022,0),(.014,.045),(.012,.05)],20)
    a=np.linspace(math.pi*.20,math.pi*.80,17)
    P=np.array([[(.0832*math.cos(t),y,.0832*math.sin(t)) for t in a[::-1]] for y in (.40,.16)])
    M["s_ext"].grid(P,[[(i/16,v) for i in range(17)] for v in (0,1)],flip=normals_grid(P)[0,8][2]<0)
    lathe(M["alu"],(.035,.545,.0),[(.012,0),(.012,.012),(.001,.014)],16)
    return M
def clock(hands=True):
    M=new(); t=M["timber"]
    for r0,r1,z0,z1 in ((.262,.262,0,.05),(.262,.235,.05,.072),(.235,.212,.072,.055)):
        P=np.array([[(r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,2*math.pi,73)] for r,z in ((r0,z0),(r1,z1))])
        t.grid(P,[[(a*.1,v*.1) for a in np.linspace(0,6.28,73)] for v in (0,1)],flip=normals_grid(P)[0,0][0]<0 and z0!=z1 and r0==r1)
    tube(M["brass"],[(.212*math.cos(a),.212*math.sin(a),.056) for a in np.linspace(0,2*math.pi,73)],.008,k=8)
    face=np.array([[(r*math.cos(a),r*math.sin(a),.050) for a in np.linspace(0,2*math.pi,73)] for r in (.001,.21)])
    uv=[[(.5+.5*(r/.21)*math.cos(a),.5-.5*(r/.21)*math.sin(a)) for a in np.linspace(0,2*math.pi,73)] for r in (.001,.21)]
    M["s_clock"].grid(face,uv,flip=normals_grid(face)[0,0][2]<0)
    for ang,L,w in (((math.radians(145),.11,.016),(math.radians(30),.17,.010)) if hands else ()):
        cbox(M["black"],(math.cos(ang)*L*.42,math.sin(ang)*L*.42,.058),(L,w,.005),.002,tilt=ang,pivot=(math.cos(ang)*L*.42,math.sin(ang)*L*.42,.058))
    if hands: dome(M["brass"],(0,0,.058),(0,0,1),.014,.012)
    return M

# ---------- pictures used on screens and labels ----------
def photo(n): return Image.open(f"../co10/photos/{n}.png").convert("RGB")
def textures():
    def screen(w,h,bg): im=Image.new("RGB",(w,h),bg); return im,ImageDraw.Draw(im)
    T={}
    im,d=screen(1024,600,(246,248,246)); d.rectangle([0,0,1024,64],fill=(34,86,56)); d.text((24,32),"Cornhill Job Planner",font=font("sans",30),fill=(255,255,255),anchor="lm")
    for i,n in enumerate(("Jobs","Fields","Fleet","Staff","Invoices")): d.text((24,110+i*56),n,font=font("sans",26),fill=(40,70,50),anchor="lm")
    for r in range(8):
        y=90+r*60; d.line([(200,y),(1000,y)],fill=(200,206,200),width=2)
    for i,(x,y,w,c) in enumerate(((220,100,300,(92,160,90)),(430,160,240,(230,170,60)),(260,220,420,(80,130,190)),(610,280,260,(92,160,90)),(330,340,200,(190,90,70)),(520,400,380,(80,130,190)),(240,460,260,(230,170,60)))):
        d.rounded_rectangle([x,y,x+w,y+40],8,fill=c); d.text((x+12,y+20),("Silage","Baling","Drilling","Spraying","Muck","Mowing","Hedges")[i],font=font("sans",22),fill=(255,255,255),anchor="lm")
    T["s_plan"]=im
    im,d=screen(1024,640,(250,250,252)); d.rectangle([0,0,1024,60],fill=(40,60,110)); d.text((24,30),"Inbox",font=font("sans",30),fill=(255,255,255),anchor="lm")
    for i,(a,b) in enumerate((("Mr Hughes","Can you bale Tuesday?"),("Feed merchant","Invoice attached"),("Bank Farm","Gate code for Friday"),("Dealer","Service due: baler"),("Weather","Rain from Thursday"),("Dave","Running 10 mins late"))):
        y=70+i*92; d.text((30,y+26),a,font=font("sans",28),fill=(20,20,30),anchor="lm"); d.text((30,y+64),b,font=font("plain",26),fill=(90,90,100),anchor="lm"); d.line([(20,y+88),(1004,y+88)],fill=(215,215,220),width=2)
    T["s_mail"]=im
    im,d=screen(256,110,(150,196,178)); d.text((128,36),"Ready",font=font("sans",30),fill=(20,40,30),anchor="mm"); d.text((128,80),"A4  x1",font=font("plain",24),fill=(20,40,30),anchor="mm"); T["s_lcd"]=im
    im,d=screen(512,212,(236,220,170))
    for i,v in enumerate((88,92,96,100,104,108)): d.text((40+i*86,60),str(v),font=font("serif",34),fill=(60,40,20),anchor="mm")
    for i in range(51): d.line([(30+i*9,110),(30+i*9,140 if i%5 else 165)],fill=(60,40,20),width=2)
    d.line([(300,20),(300,195)],fill=(200,40,30),width=6); T["s_dial"]=im
    tv=photo("p1").resize((1280,720)); d=ImageDraw.Draw(tv); d.rectangle([0,560,1280,720],fill=(16,30,50))
    d.text((40,604),"FARM WEATHER",font=font("sans",40),fill=(255,214,80),anchor="lm")
    for i,(a,b) in enumerate((("Today","Dry 14"),("Wed","Sun 16"),("Thu","Rain 11"),("Fri","Showers 12"))): d.text((60+i*310,668),f"{a}: {b}",font=font("sans",34),fill=(255,255,255),anchor="lm")
    T["s_tv"]=tv
    m=photo("p2").resize((1280,720)); d=ImageDraw.Draw(m); d.rectangle([30,30,470,96],fill=(0,0,0)); d.text((50,63),"HARVEST LIVE",font=font("sans",38),fill=(255,255,255),anchor="lm"); T["s_match"]=m
    im,d=screen(480,640,(30,80,44)); im.paste(photo("p3").resize((480,420)),(0,150)); d.text((240,72),"FARMING",font=font("serif",74),fill=(245,215,90),anchor="mm"); d.text((240,610),"Silage special",font=font("sans",40),fill=(255,255,255),anchor="mm"); T["s_mag"]=im
    im,d=screen(520,100,(246,246,240)); d.text((260,50),"FIRST AID",font=font("sans",66),fill=(20,110,60),anchor="mm"); T["s_aid"]=im
    im,d=screen(400,400,(238,238,232)); d.rectangle([0,0,400,84],fill=(170,28,26)); d.text((200,44),"FOAM",font=font("sans",56),fill=(255,255,255),anchor="mm")
    for i,s in enumerate(("1. Pull pin","2. Aim at base","3. Squeeze","4. Sweep")): d.text((24,130+i*62),s,font=font("sans",38),fill=(20,20,24),anchor="lm")
    T["s_ext"]=im
    im,d=screen(1024,1024,(244,238,222))
    for i in range(60):
        a=i*math.pi/30; r0=452 if i%5 else 424; d.line([(512+r0*math.sin(a),512-r0*math.cos(a)),(512+478*math.sin(a),512-478*math.cos(a))],fill=(20,20,20),width=6 if i%5==0 else 3)
    for i,n in enumerate(("XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI")):
        a=i*math.pi/6; d.text((512+350*math.sin(a),512-350*math.cos(a)),n,font=font("serif",78),fill=(20,20,20),anchor="mm")
    d.text((512,360),"CORNHILL",font=font("serif",46),fill=(60,50,40),anchor="mm"); T["s_clock"]=grain(im,.05)
    return T
