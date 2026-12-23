"""First-release furniture set. python3 build.py makes the conversion kit (text i3d + convert_and_pack.bat).
FS25 needs binary models, so the kit is converted on Windows with GIANTS i3dConverter before use."""
import os, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw

KIT = "kit"
import math
C = {"lime": (.16,.3,.04), "soil": (.12,.062,.025), "felt": (.01,.14,.065), "gold": (.62,.4,.05), "tyre": (.012,.012,.013), "oak": (.45,.27,.12), "charcoal": (.03,.035,.04), "grey": (.18,.2,.21), "green": (.035,.11,.06),
     "white": (.75,.76,.74), "steel": (.4,.42,.44), "screen": (.015,.04,.07), "red": (.35,.02,.02), "blue": (.02,.08,.3),
     "walnut": (.13,.065,.03), "cream": (.62,.57,.45), "leaf": (.04,.17,.025), "terracotta": (.36,.11,.045), "yellow": (.75,.5,.02)}

def B(colour, x, y, z, w, h, d, r=None):
    """Box with chamfered edges; y is the bottom."""
    if r is None: r = min(.012, min(w,h,d)*.25)
    c = (x, y+h/2, z); e = (w/2, h/2, d/2)
    def P(sx,sy,sz,axis):  # corner point lying on the face of the given axis
        s = (sx,sy,sz)
        return tuple(c[i] + s[i]*(e[i] - (0 if i==axis else r)) for i in range(3))
    faces = []
    for axis in range(3):
        u, v = [i for i in range(3) if i != axis]
        for sg in (-1,1):
            q = []
            for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1)):
                s=[0,0,0]; s[axis]=sg; s[u]=su; s[v]=sv; q.append(P(*s,axis))
            faces.append(q)
    for a1,a2 in ((0,1),(0,2),(1,2)):
        o = 3-a1-a2
        for s1 in (-1,1):
            for s2 in (-1,1):
                def Q(so,axis):
                    s=[0,0,0]; s[a1]=s1; s[a2]=s2; s[o]=so; return P(*s,axis)
                faces.append([Q(-1,a1),Q(1,a1),Q(1,a2),Q(-1,a2)])
    faces += [[P(sx,sy,sz,0),P(sx,sy,sz,1),P(sx,sy,sz,2)] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
    return (colour, outward(faces, c))

def CYL(colour, x, y, z, radius, h, n=32, top=None):
    """Upright cylinder or cone section; y is the bottom."""
    top = radius if top is None else top
    ring = lambda rr, yy: [(x+rr*math.cos(2*math.pi*i/n), yy, z+rr*math.sin(2*math.pi*i/n)) for i in range(n)]
    lo, hi = ring(radius,y), ring(top,y+h)
    faces = [lo, hi] + [[lo[i], lo[(i+1)%n], hi[(i+1)%n], hi[i]] for i in range(n)]
    return (colour, outward(faces, (x,y+h/2,z)))

def normal(f):
    nx=ny=nz=0
    for i,p in enumerate(f):
        q=f[(i+1)%len(f)]
        nx+=(p[1]-q[1])*(p[2]+q[2]); ny+=(p[2]-q[2])*(p[0]+q[0]); nz+=(p[0]-q[0])*(p[1]+q[1])
    l=math.sqrt(nx*nx+ny*ny+nz*nz) or 1
    return (nx/l, ny/l, nz/l)

def outward(faces, c):
    out=[]
    for f in faces:
        n=normal(f); m=[sum(p[i] for p in f)/len(f)-c[i] for i in range(3)]
        out.append(f if sum(n[i]*m[i] for i in range(3))>0 else f[::-1])
    return out

def move(parts, dx=0, dy=0, dz=0, turn=0):
    """Turn in quarter steps about the upright axis, then shift."""
    def T(p):
        x,y,z=p
        for _ in range(turn%4): x,z = z,-x
        return (x+dx, y+dy, z+dz)
    return [(col, [[T(p) for p in f] for f in faces]) for col,faces in parts]

# ---------- office and meeting ----------
def table(w, d, h=.75, leg=.08, ix=None, iz=None, top="oak"):
    ix = w/2-.12 if ix is None else ix; iz = d/2-.12 if iz is None else iz
    out = [B(top,0,h-.045,0,w,.045,d)]
    out += [B("charcoal",x,0,z,leg,h-.045,leg) for x in (-ix,ix) for z in (-iz,iz)]
    out += [B("charcoal",0,h-.11,z,2*ix-leg,.064,.04) for z in (-iz,iz)]
    out += [B("charcoal",x,h-.11,0,.04,.064,2*iz-leg) for x in (-ix,ix)]
    return out

desk = table(1.6,.8) + [B("grey",.52,.12,0,.4,.52,.6), B("steel",.52,.47,.306,.14,.02,.012), B("steel",.52,.27,.306,.14,.02,.012)]
computer = [B("charcoal",-.1,.75,.18,.22,.015,.16), B("charcoal",-.1,.765,.2,.04,.14,.03),
            B("charcoal",-.1,.86,.18,.58,.35,.03), B("screen",-.1,.875,.16,.54,.31,.008),
            B("charcoal",-.1,.75,-.17,.44,.02,.15), B("charcoal",.22,.75,-.17,.06,.03,.1),
            CYL("red",.62,.75,.12,.04,.1,20), B("white",-.58,.75,-.05,.21,.008,.3,0)]
cabinet = [B("grey",0,0,0,.45,1.32,.6)] + [b for y in (.04,.47,.9) for b in (B("steel",0,y,.306,.41,.39,.012), B("charcoal",0,y+.29,.322,.16,.025,.02))]

round_table = [CYL("charcoal",0,0,0,.85,.05,48), CYL("charcoal",0,.05,0,.32,.62,32,.22), CYL("charcoal",0,.67,0,.22,.035,32,1.2),
               CYL("oak",0,.705,0,1.6,.045,64), CYL("walnut",0,.75,0,.62,.008,48), CYL("charcoal",0,.758,0,.14,.015,32),
               CYL("green",0,.773,0,.1,.035,6)]
def blade(a, r=1.3):
    return [B("white",r*math.cos(a),.75,r*math.sin(a),.2,.006,.2,0)]
for i in range(10): round_table += blade(2*math.pi*i/10)

whiteboard = [B("white",0,.9,0,1.5,1.0,.03), B("steel",0,1.9,0,1.56,.03,.05), B("steel",0,.87,0,1.56,.03,.05),
              B("steel",-.765,.87,0,.03,1.06,.05), B("steel",.765,.87,0,.03,1.06,.05), B("steel",0,.85,.05,1.2,.02,.08),
              B("red",-.3,.87,.06,.12,.025,.025), B("blue",-.1,.87,.06,.12,.025,.025)]
whiteboard += [b for x in (-.7,.7) for b in (B("charcoal",x,0,-.045,.05,1.9,.04), B("charcoal",x,0,-.045,.06,.05,.6))]
tv = [B("charcoal",0,1.35,0,1.25,.73,.06), B("screen",0,1.37,.033,1.21,.69,.008), B("grey",0,1.55,-.045,.3,.3,.03)]

# job board: coloured cards in columns on a cork-coloured panel
jobboard = [B("walnut",0,1.0,0,1.8,1.1,.04), B("cream",0,1.04,.022,1.72,1.02,.008,0), B("charcoal",0,1.96,.03,1.72,.008,.005,0)]
for i,col in enumerate(("white","yellow","white","blue")):
    for j in range(3 - i%2):
        jobboard.append(B(col,-.64+.43*i,1.72-.22*j,.03,.3,.16,.006,0))
    jobboard.append(B("red" if i==0 else "green",-.64+.43*i,1.99,.03,.3,.05,.006,0))

reception = [B("walnut",0,0,.25,2.2,1.05,.1), B("oak",0,1.05,.25,2.3,.045,.3), B("green",0,.35,.303,2.0,.45,.012),
             B("charcoal",0,0,.3,2.2,.08,.02), B("walnut",-1.05,0,-.2,.1,.75,.8), B("walnut",1.05,0,-.2,.1,.75,.8),
             B("oak",0,.72,-.2,2.0,.04,.8), B("charcoal",.45,.76,-.15,.44,.02,.15), B("charcoal",.45,.76,.02,.2,.015,.14),
             B("charcoal",.45,.86,.04,.5,.3,.03), B("charcoal",.45,.77,.06,.04,.1,.03)]

# ---------- staff room ----------
def cushion(x,y,z,w,h,d): return B("green",x,y,z,w,h,d,.045)
def sofa(seats):
    inner = .65*seats; w = inner+.36
    out = [B("green",0,.12,0,inner,.22,.82,.02), cushion(0,.3,-.31,inner,.58,.2)]
    out += [cushion(x,.12,0,.18,.52,.85) for x in (-(inner/2+.09), inner/2+.09)]
    for i in range(seats):
        cx=-inner/2+.65*i+.325
        out += [cushion(cx,.34,.11,.635,.13,.6), cushion(cx,.47,-.17,.62,.4,.14)]
    out += [CYL("charcoal",x,0,z,.035,.12,16) for x in (-(w/2-.1), w/2-.1) for z in (-.34,.34)]
    return out

# L-shaped sofa: long run along the back, short run coming forward on the left
lsofa = [B("green",0,.12,-.85,2.8,.22,.85,.02), B("green",-.975,.12,.35,.85,.22,1.55,.02),
         cushion(0,.3,-1.17,2.8,.58,.2), cushion(-1.31,.3,.035,.18,.58,2.18),
         cushion(1.49,.12,-.85,.18,.52,.85), cushion(-.975,.12,1.215,.85,.52,.18)]
for x in (-.85,-.15,.55,1.05):
    pass
lsofa += [cushion(-.89,.34,-.76,.66,.13,.66), cushion(-.13,.34,-.76,.84,.13,.66), cushion(.73,.34,-.76,.84,.13,.66),
          cushion(1.27,.34,-.76,.22,.13,.66), cushion(-.89,.34,-.06,.66,.13,.72), cushion(-.89,.34,.68,.66,.13,.74),
          cushion(-.3,.47,-1.02,.8,.4,.14), cushion(.6,.47,-1.02,.8,.4,.14), cushion(-1.17,.47,-.2,.14,.4,.7), cushion(-1.17,.47,.58,.14,.4,.7)]
lsofa += [CYL("charcoal",x,0,z,.035,.12,16) for x,z in ((-1.3,-1.18),(1.45,-1.18),(1.45,-.52),(-1.3,1.2),(-.65,1.2),(-.65,-.52))]

lockers = []
for i in range(3):
    x=-.42+.42*i
    lockers += [B("charcoal",x,0,0,.41,.1,.45), B("grey",x,.1,0,.415,1.7,.5), B("green",x,.13,.256,.37,1.64,.015),
                B("steel",x+.11,.95,.272,.025,.12,.02)] + [B("charcoal",x,1.55+.05*j,.266,.22,.015,.006,0) for j in range(3)]
cooler = [B("white",0,0,0,.34,.95,.34,.03), B("charcoal",0,.62,.172,.24,.22,.008), CYL("blue",-.05,.76,.2,.018,.04,12),
          CYL("red",.05,.76,.2,.018,.04,12), CYL("steel",0,.95,0,.13,.05), CYL("blue",0,1.0,0,.14,.38,32), CYL("blue",0,1.38,0,.14,.06,32,.06)]
plant = [CYL("terracotta",0,0,0,.17,.36,24,.23), CYL("walnut",0,.34,0,.21,.025,24), CYL("walnut",0,.36,0,.025,.45,10)]
plant += [CYL("leaf",0,.6,0,.18,.3,10,.34), CYL("leaf",0,.9,0,.34,.28,10,.16), CYL("leaf",.05,1.18,.02,.2,.24,10,.03)]
rug = [B("charcoal",0,0,0,3.0,.008,2.0,0), B("cream",0,.008,0,2.8,.003,1.8,0), B("green",0,.011,0,2.6,.003,1.6,0)]

# ---------- kitchen ----------
def base(x, w=.6, fronts=True):
    out = [B("charcoal",x,0,-.03,w,.1,.52,0), B("cream",x,.1,0,w-.004,.76,.58), B("walnut",x,.86,.01,w,.04,.62)]
    if fronts:
        out += [B("cream",x,.12,.298,w-.03,.55,.018), B("cream",x,.69,.298,w-.03,.15,.018),
                B("steel",x,.6,.318,.18,.018,.022), B("steel",x,.755,.318,.18,.018,.022)]
    return out
def cooker(x):
    out = [B("charcoal",x,0,0,.598,.87,.6), B("steel",x,.87,0,.6,.03,.62), B("screen",x,.2,.306,.48,.4,.012),
           B("steel",x,.66,.325,.46,.022,.03), B("steel",x,.72,.306,.58,.13,.012), B("steel",x,.9,-.29,.6,.12,.03)]
    for dx,dz,rr in ((-.14,-.13,.085),(.14,-.13,.065),(-.14,.14,.065),(.14,.14,.085)):
        out += [CYL("charcoal",x+dx,.9,dz,rr,.012,24), CYL("grey",x+dx,.912,dz,rr*.45,.012,20)]
    out += [B("charcoal",x-.2+.1*i,.76,.318,.038,.038,.022) for i in range(5)]
    return out
def sink(x, w=1.0):
    return base(x,w) + [B("steel",x,.9,0,.8,.008,.5), B("grey",x-.18,.908,0,.36,.003,.38,0), CYL("steel",x+.02,.9,-.21,.022,.26,16),
                        B("steel",x-.07,1.14,-.21,.2,.025,.03), B("white",x+.26,.908,.02,.2,.012,.3)]
def kettle(x,z=0):
    return [CYL("charcoal",x,.9,z,.095,.025), CYL("steel",x,.925,z,.085,.2,32,.065), CYL("charcoal",x,1.125,z,.065,.02),
            CYL("charcoal",x,1.145,z,.018,.025,16), B("charcoal",x+.11,.97,z,.03,.16,.035), B("charcoal",x+.09,1.11,z,.06,.025,.035),
            B("steel",x-.09,1.05,z,.06,.035,.035)]
def microwave(x,z=-.05):
    return [B("steel",x,.9,z,.52,.3,.38,.02), B("screen",x-.07,.93,z+.192,.33,.24,.008), B("charcoal",x+.19,.93,z+.192,.11,.24,.008),
            B("steel",x+.095,.94,z+.207,.022,.22,.025), B("blue",x+.19,1.12,z+.198,.08,.03,.004,0)] + [B("white",x+.19,.95+.045*i,z+.198,.06,.025,.004,0) for i in range(3)]
def wallunits(x, n):
    out=[]
    for i in range(n):
        cx=x-(n-1)*.3+.6*i
        out += [B("cream",cx,1.45,-.14,.596,.7,.32), B("cream",cx,1.46,.028,.57,.68,.018), B("steel",cx+.2,1.5,.048,.02,.16,.022)]
    return out
tiles = lambda x,w: [B("white",x,.9,-.3,w,.55,.012,0)]

kitchen_run = (base(-1.5) + kettle(-1.55,-.08) + [CYL("white",-1.3,.9,.08,.038,.09,20), CYL("red",-1.38,.9,.18,.038,.09,20)]
               + cooker(-.9) + sink(-.1) + base(.7) + microwave(.7) + base(1.3) + tiles(-1.5,.6) + tiles(.4,1.4) + tiles(1.45,.3)
               + wallunits(-1.5,1) + wallunits(.7,3)
               + [B("steel",-.9,1.5,-.1,.6,.09,.42), B("steel",-.9,1.59,-.2,.24,.56,.2)])
kettle_unit = base(0) + kettle(-.08) + [CYL("white",.17,.9,.05,.038,.09,20)] + tiles(0,.6)
micro_unit = base(0) + microwave(0) + tiles(0,.6)
fridge = [B("steel",0,0,0,.6,1.75,.62,.025), B("white",0,.04,.318,.58,1.03,.015), B("white",0,1.1,.318,.58,.62,.015),
          B("charcoal",.22,.65,.345,.025,.35,.035), B("charcoal",.22,1.2,.345,.025,.3,.035)]
coffee = [B("charcoal",0,0,0,.68,.08,.55), B("grey",0,.08,0,.7,.77,.58), B("oak",0,.85,0,.76,.04,.64),
          B("steel",0,.6,.296,.3,.025,.012), B("charcoal",-.1,.89,-.06,.26,.36,.24,.03), B("steel",-.1,1.13,.09,.2,.09,.07),
          B("charcoal",-.1,.89,.11,.22,.025,.14), CYL("white",-.1,.915,.11,.035,.07,20), CYL("white",.2,.89,.08,.038,.09,20),
          CYL("red",.2,.89,-.12,.038,.09,20)]

# ---------- washroom ----------
toilet = [CYL("white",0,0,-.33,.13,.3,32,.11), CYL("white",0,.3,-.3,.12,.1,32,.2), CYL("white",0,.4,-.3,.215,.025,32),
          CYL("grey",0,.425,-.3,.14,.004,32), B("white",0,.4,-.62,.42,.4,.18,.03), B("white",0,.8,-.62,.45,.035,.2),
          CYL("steel",.1,.835,-.62,.03,.012,16)]
def panel(x,z,w,d): return [B("green",x,.15,z,w,1.85,d), B("steel",x,2.0,z,w+.012,.04,d+.012)]
cubicle = (panel(-.63,0,.04,1.65) + panel(.63,0,.04,1.65) + panel(0,-.805,1.22,.04)
           + panel(-.5,.805,.22,.04) + panel(.5,.805,.22,.04)
           + [B("cream",.39,.17,1.17,.035,1.8,.7), B("steel",.365,1.05,1.42,.02,.03,.1), B("red",.368,1.12,1.42,.006,.05,.05,0)]
           + [CYL("steel",x,0,z,.022,.15,12) for x in (-.63,.63) for z in (-.79,.79)]
           + toilet + [B("steel",-.6,.7,-.2,.03,.02,.14), CYL("white",-.555,.63,-.2,.055,.07,20)])
washbasin = [B("cream",0,0,-.02,.7,.78,.46), B("steel",.08,.5,.215,.02,.16,.02), B("walnut",0,.78,0,.76,.04,.52),
             CYL("white",0,.82,.02,.16,.11,40,.21), CYL("grey",0,.93,.02,.17,.004,32), CYL("steel",0,.82,-.2,.018,.22,12),
             B("steel",0,1.02,-.15,.03,.022,.12), B("charcoal",0,1.2,-.26,.66,.76,.025), B("screen",0,1.225,-.245,.61,.71,.008),
             B("white",.5,1.15,-.24,.2,.3,.08,.02)]

# ---------- wall dividers, all 2.4 m high and joining end to end ----------
def trim(x,w): return [B("charcoal",x,0,0,w,.08,.12), B("charcoal",x,2.36,0,w,.04,.12)]
wall_solid = [B("white",0,.08,0,2.0,2.28,.08,0)] + trim(0,2.0)
wall_short = [B("white",0,.08,0,1.0,2.28,.08,0)] + trim(0,1.0)
wall_window = ([B("white",0,.08,0,2.0,.92,.08,0), B("white",0,2.0,0,2.0,.36,.08,0), B("white",-.92,1.0,0,.16,1.0,.08,0),
                B("white",.92,1.0,0,.16,1.0,.08,0), B("charcoal",0,1.0,0,1.68,.035,.11), B("charcoal",0,1.965,0,1.68,.035,.11),
                B("charcoal",-.825,1.035,0,.03,.93,.11), B("charcoal",.825,1.035,0,.03,.93,.11), B("charcoal",0,1.035,0,.03,.93,.07)] + trim(0,2.0))
wall_door = [B("white",x,.08,0,.45,2.28,.08,0) for x in (-.775,.775)] + [B("white",0,2.12,0,1.1,.24,.08,0)]
wall_door += [B("charcoal",x,0,0,.45,.08,.12) for x in (-.775,.775)] + [B("charcoal",0,2.36,0,2.0,.04,.12)]
wall_door += [B("oak",x,0,0,.05,2.12,.12) for x in (-.55,.55)] + [B("oak",0,2.12,0,1.15,.05,.12)]
screen_low = [B("green",0,.12,0,1.6,1.3,.06,.02), B("oak",0,1.42,0,1.64,.04,.09)] + [B("charcoal",x,0,0,.06,.12,.45) for x in (-.7,.7)]

# key, menu name, price, parts
ITEMS = [
 ("officeDesk","Office desk",250,desk),
 ("officeDeskComputer","Office desk with computer",400,desk+computer),
 ("receptionDesk","Reception counter",600,reception),
 ("filingCabinet","Filing cabinet",100,cabinet),
 ("jobBoard","Wall job planner",90,jobboard),
 ("tableRound","Round conference table",950,round_table),
 ("tableSix","Meeting table, six seats",350,table(2.4,1.2,ix=.4,iz=.35)),
 ("tableSolid","Meeting table, eight seats",450,table(3.6,1.2,ix=.6,iz=.35)),
 ("whiteboard","Freestanding whiteboard",120,whiteboard),
 ("wallTv","Wall-mounted television",250,tv),
 ("sofaL","L-shaped sofa",750,lsofa),
 ("sofaTwo","Two-seater sofa",300,sofa(2)),
 ("sofaThree","Three-seater sofa",400,sofa(3)),
 ("coffeeTable","Coffee table",80,table(1.1,.6,h=.45,leg=.06,ix=.48,iz=.23)),
 ("rug","Rug",60,rug),
 ("plant","Potted plant",40,plant),
 ("lockers","Staff lockers",220,lockers),
 ("waterCooler","Water cooler",90,cooler),
 ("kitchenRun","Fitted kitchen",1800,kitchen_run),
 ("cooker","Cooker",350,cooker(0)),
 ("sinkUnit","Sink unit",250,sink(0)+tiles(0,1.0)),
 ("kettleUnit","Kitchen unit with kettle",180,kettle_unit),
 ("microwaveUnit","Kitchen unit with microwave",220,micro_unit),
 ("fridge","Refrigerator",200,fridge),
 ("coffeeStation","Coffee machine and cabinet",150,coffee),
 ("diningTable","Dining table",200,table(1.6,.9)),
 ("toiletCubicle","Toilet cubicle",500,cubicle),
 ("washbasin","Washbasin with mirror",180,washbasin),
 ("wallSolid","Wall divider, 2 m",100,wall_solid),
 ("wallShort","Wall divider, 1 m",60,wall_short),
 ("wallWindow","Wall divider with window",140,wall_window),
 ("wallDoor","Wall divider with doorway",130,wall_door),
 ("screenLow","Low office screen",70,screen_low),
]

# ---------- extra shapes ----------
def prism(colour, pts, y, h):
    """Flat convex outline in x,z, given a thickness."""
    lo=[(x,y,z) for x,z in pts]; hi=[(x,y+h,z) for x,z in pts]; n=len(pts)
    faces=[lo,hi]+[[lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]] for i in range(n)]
    c=(sum(p[0] for p in pts)/n, y+h/2, sum(p[1] for p in pts)/n)
    return (colour, outward(faces,c))

def stand(parts, y0, z0=0):
    """Turn a flat drawing upright, facing forwards, centred at height y0."""
    return [(col, [[(x, y0-z, y+z0) for x,y,z in f] for f in faces]) for col,faces in parts]

def disc(colour, x, z, y, r, h=.004, n=12): return CYL(colour,x,y,z,r,h,n)

def line(colour, a, b, w, y, h=.002):
    dx,dz=b[0]-a[0], b[1]-a[1]; l=math.hypot(dx,dz) or 1; ox,oz=-dz/l*w/2, dx/l*w/2
    return prism(colour, [(a[0]+ox,a[1]+oz),(b[0]+ox,b[1]+oz),(b[0]-ox,b[1]-oz),(a[0]-ox,a[1]-oz)], y, h)

def farm_map(w, d, y=0):
    """An invented farming district: fields, lanes, river, farmyard and job pins."""
    X=lambda u:(u-.5)*w; Z=lambda v:(v-.5)*d
    out=[B("cream",0,y,0,w+.06,.006,d+.06,0)]
    cols=("leaf","yellow","lime","soil","leaf","lime","yellow","soil","lime","leaf","soil","yellow")
    us=[0,.23,.5,.74,1]; vs=[0,.36,.66,1]
    jit=lambda i,j: (((i*7+j*13)%5)-2)*.018
    P=[[(X(min(1,max(0,us[i]+(jit(i,j) if 0<i<4 else 0)))), Z(min(1,max(0,vs[j]+(jit(j,i+2) if 0<j<3 else 0))))) for j in range(4)] for i in range(5)]
    k=0
    for i in range(4):
        for j in range(3):
            q=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]]
            cx=sum(p[0] for p in q)/4; cz=sum(p[1] for p in q)/4
            out.append(prism(cols[k], [(cx+(x-cx)*.94, cz+(z-cz)*.93) for x,z in q], y+.006, .002)); k+=1
    road=[(X(a),Z(b)) for a,b in ((0,.3),(.24,.37),(.5,.35),(.72,.66),(1,.7))]
    river=[(X(a),Z(b)) for a,b in ((.8,0),(.72,.2),(.8,.42),(.93,.55),(1,.56))]
    for a,b in zip(road,road[1:]): out.append(line("charcoal",a,b,.022*w/1.6,y+.008))
    for a,b in zip(river,river[1:]): out.append(line("blue",a,b,.03*w/1.6,y+.0085))
    out.append(line("grey",(X(.5),Z(.35)),(X(.45),Z(.98)),.012*w/1.6,y+.008))
    s=w/1.6
    for dx,dz in ((0,0),(.06,.01),(.02,.07)):
        out.append(B("terracotta",X(.47)+dx*s,y+.008,Z(.27)+dz*s*.8,.045*s,.008,.035*s,0))
    for a,b,c in ((.12,.18,"red"),(.62,.16,"white"),(.34,.8,"red"),(.86,.82,"white"),(.6,.52,"red")):
        out += [disc(c,X(a),Z(b),y+.008,.022*s,.018), disc("charcoal",X(a),Z(b),y+.026,.008*s,.006)]
    return out

# 5x7 lettering for signs
FONT={'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01111 10000 10000 10000 10000 10000 01111",'E':"11111 10000 10000 11110 10000 10000 11111",
 'F':"11111 10000 10000 11110 10000 10000 10000",'G':"01111 10000 10000 10111 10001 10001 01111",
 'I':"11111 00100 00100 00100 00100 00100 11111",'K':"10001 10010 10100 11000 10100 10010 10001",
 'L':"10000 10000 10000 10000 10000 10000 11111",'M':"10001 11011 10101 10101 10001 10001 10001",
 'N':"10001 11001 10101 10011 10001 10001 10001",'O':"01110 10001 10001 10001 10001 10001 01110",
 'R':"11110 10001 10001 11110 10100 10010 10001",'S':"01111 10000 10000 01110 00001 00001 11110",
 'T':"11111 00100 00100 00100 00100 00100 00100",'D':"11110 10001 10001 10001 10001 10001 11110",
 'H':"10001 10001 10001 11111 10001 10001 10001",'U':"10001 10001 10001 10001 10001 10001 01110",
 'P':"11110 10001 10001 11110 10000 10000 10000",'Y':"10001 10001 01010 00100 00100 00100 00100"}
def text(word, y, z, px, colour="white"):
    out=[]; x0=-(len(word)*6-1)*px/2
    for i,ch in enumerate(word):
        if ch==' ': continue
        for r,row in enumerate(FONT[ch].split()):
            c=0
            while c<5:
                if row[c]=='1':
                    e=c
                    while e<5 and row[e]=='1': e+=1
                    out.append(B(colour,x0+(i*6+(c+e)/2)*px,y+(6-r)*px,z,(e-c)*px,px,.006,0)); c=e
                else: c+=1
    return out
def sign(word, y=1.8, px=.022):
    w=(len(word)*6+3)*px
    return [B("green",0,y,0,w,11*px,.03)] + text(word,y+2*px,.018,px)

def ring(colour, r0, r1, y, h, n=32):
    out=[]
    for i in range(n):
        a,b=2*math.pi*i/n, 2*math.pi*(i+1)/n
        out.append(prism(colour, [(r*math.cos(t), r*math.sin(t)) for r,t in ((r0,a),(r1,a),(r1,b),(r0,b))], y, h))
    return out

def rod(colour, a, b, t=.02):
    """Bar between two points in a vertical x,y plane."""
    dx,dy=b[0]-a[0], b[1]-a[1]; l=math.hypot(dx,dy) or 1; ox,oy=-dy/l*t/2, dx/l*t/2; z=a[2]
    q=[(a[0]+ox,a[1]+oy),(b[0]+ox,b[1]+oy),(b[0]-ox,b[1]-oy),(a[0]-ox,a[1]-oy)]
    f0=[(x,y,z-t/2) for x,y in q]; f1=[(x,y,z+t/2) for x,y in q]
    faces=[f0,f1]+[[f0[i],f0[(i+1)%4],f1[(i+1)%4],f1[i]] for i in range(4)]
    return (colour, outward(faces, ((a[0]+b[0])/2,(a[1]+b[1])/2,z)))

# ---------- chairs ----------
def office_chair():
    out=[B("charcoal",0,.05,0,.6,.03,.06), B("charcoal",0,.05,0,.06,.03,.6)]
    out+=[CYL("charcoal",x,0,z,.03,.055,12) for x,z in ((-.29,0),(.29,0),(0,-.29),(0,.29))]
    out+=[CYL("steel",0,.08,0,.035,.36,16), B("grey",0,.44,.0,.5,.08,.48,.03), B("grey",0,.62,-.26,.46,.55,.08,.035),
          B("charcoal",0,.48,-.27,.07,.2,.04)]
    for x in (-.27,.27): out+=[B("charcoal",x,.47,-.02,.03,.19,.04), B("charcoal",x,.66,0,.06,.035,.3)]
    return out
def meeting_chair(seat="grey"):
    out=[B("charcoal",x,0,z,.035,.45,.035) for x in (-.2,.2) for z in (-.19,.19)]
    out+=[B(seat,0,.43,0,.47,.06,.45,.02)]
    out+=[B("charcoal",x,.45,-.21,.035,.45,.035) for x in (-.2,.2)] + [B(seat,0,.66,-.2,.46,.22,.05,.02)]
    return out
dining_chair=[B("walnut",x,0,z,.04,.44,.04) for x in (-.18,.18) for z in (-.18,.18)]
dining_chair+=[B("oak",0,.43,0,.43,.04,.43)]+[B("walnut",x,.45,-.19,.04,.45,.04) for x in (-.18,.18)]
dining_chair+=[B("oak",0,y,-.19,.34,.07,.025) for y in (.62,.78)]
armchair=sofa(1)

# ---------- office ----------
corner_desk=[B("walnut",-.3,.73,-.55,2.2,.045,.8), B("walnut",-1.0,.73,.35,.8,.045,1.0)]
corner_desk+=[B("charcoal",x,0,z,.08,.73,.08) for x,z in ((-1.33,-.88),(.72,-.88),(.72,-.22),(-1.33,.78),(-.68,.78),(-.68,-.22))]
corner_desk+=[B("grey",.4,.1,-.55,.45,.6,.65), B("steel",.4,.45,-.215,.16,.02,.012)]
monitor=[B("charcoal",0,.75,0,.22,.015,.16), B("charcoal",0,.765,-.02,.04,.14,.03), B("charcoal",0,.86,0,.58,.35,.03),
         B("screen",0,.875,.018,.54,.31,.006), B("charcoal",0,.75,.24,.44,.02,.15), B("charcoal",.31,.75,.24,.06,.03,.1)]
# a little field-planning screen
monitor+=stand(farm_map(.46,.26),1.03,.017)
laptop=[B("charcoal",0,.75,0,.36,.018,.25), B("grey",0,.768,.02,.3,.003,.13,0), B("charcoal",0,.76,-.13,.36,.25,.016), B("screen",0,.775,-.12,.33,.22,.004,0)]
bookcase=[B("walnut",x,0,0,.03,1.9,.34) for x in (-.5,.5)]+[B("walnut",0,0,-.16,1.0,1.9,.02)]+[B("walnut",0,y,0,1.0,.03,.34) for y in (.05,.5,.95,1.4,1.87)]
for row,y in enumerate((.08,.53,.98,1.43)):
    x=-.45
    for i in range(9 if row%2 else 11):
        w=.045+.012*((i+row)%3); h=.28+.03*((i*2+row)%4)
        bookcase.append(B(("red","blue","green","charcoal","cream")[(i+row)%5],x+w/2,y,.02,w-.006,h,.24,.004)); x+=w
desk_lamp=[CYL("charcoal",0,.75,0,.09,.02,24), rod("charcoal",(0,.77,0),(-.1,1.0,0),.018), rod("charcoal",(-.1,1.0,0),(.1,1.17,0),.018),
           CYL("green",.14,1.08,0,.09,.09,24,.035), CYL("cream",.14,1.075,0,.07,.006,24)]
printer=[B("grey",0,0,0,.6,.6,.5), B("steel",0,.3,.256,.54,.012,.012), B("white",0,.6,0,.5,.24,.42,.03), B("charcoal",0,.65,.213,.34,.05,.008),
         B("charcoal",0,.84,-.02,.46,.035,.36), B("screen",.14,.875,.1,.12,.006,.08,0), B("white",-.02,.652,.26,.24,.008,.1,0)]
waste_bin=[CYL("charcoal",0,0,0,.13,.34,24,.16), CYL("screen",0,.34,0,.145,.003,24), CYL("white",.03,.34,.02,.05,.02,8)]
cupboard=[B("charcoal",0,0,0,1.0,.08,.42), B("walnut",0,.08,0,1.02,1.75,.45)]+[B("grey",x,.12,.23,.49,1.66,.018) for x in (-.255,.255)]+[B("steel",x,.95,.247,.022,.22,.022) for x in (-.05,.05)]

# ---------- meeting room ----------
noticeboard=[B("walnut",0,1.05,0,1.2,.85,.035), B("terracotta",0,1.09,.02,1.12,.77,.006,0)]
for x,y,w,h,c in ((-.36,1.5,.22,.3,"white"),(-.08,1.56,.24,.18,"yellow"),(.22,1.46,.2,.28,"white"),(-.32,1.18,.26,.18,"blue"),(.02,1.16,.2,.28,"white"),(.38,1.22,.2,.16,"cream"),(.4,1.62,.14,.14,"yellow")):
    noticeboard+=[B(c,x,y,.026,w,h,.004,0), B("red",x,y+h-.035,.03,.025,.025,.012)]
wall_map=[B("walnut",0,.86,-.012,2.02,1.34,.03)]+stand(farm_map(1.88,1.2),1.53,.006)
def with_map(parts,w,d,y): return parts+farm_map(w,d,y)
round_map=[p for p in round_table[:5]]+[CYL("walnut",0,.75,0,.98,.006,48)]+farm_map(1.55,1.05,.756)+[q for i in range(10) for q in blade(2*math.pi*i/10)]

# ---------- staff room ----------
side_table=[CYL("oak",0,.5,0,.26,.035,32), CYL("charcoal",0,0,0,.03,.5,12), CYL("charcoal",0,0,0,.18,.025,32), CYL("red",.08,.535,.04,.038,.09,20)]
tv_stand=[B("walnut",0,.12,0,1.5,.42,.42)]+[B("charcoal",x,0,0,.05,.12,.34) for x in (-.68,.68)]+[B("screen",x,.17,.213,.42,.3,.008) for x in (-.47,0,.47)]+[B("steel",x,.46,.222,.14,.015,.012) for x in (-.47,0,.47)]
floor_tv=tv_stand+[B("charcoal",0,.54,0,.4,.02,.24), B("charcoal",0,.56,-.03,.08,.1,.04), B("charcoal",0,.64,0,1.25,.72,.05), B("screen",0,.665,.028,1.2,.67,.006)]
pool=[B("walnut",0,.66,0,2.3,.18,1.3,.02), B("felt",0,.84,0,2.08,.006,1.08,0)]
pool+=[B("walnut",x,0,z,.14,.66,.14,.02) for x in (-.98,.98) for z in (-.48,.48)]
pool+=[B("walnut",0,.84,z,2.3,.04,.11,.015) for z in (-.595,.595)]+[B("walnut",x,.84,0,.11,.04,1.08,.015) for x in (-1.095,1.095)]
pool+=[CYL("charcoal",x,.846,z,.06,.003,20) for x in (-1.01,0,1.01) for z in (-.51,.51)]
for i,(dx,dz) in enumerate(((0,0),(.055,-.03),(.055,.03),(.11,-.06),(.11,0),(.11,.06),(.165,-.09),(.165,-.03),(.165,.03),(.165,.09))):
    pool.append(CYL(("red","yellow")[i%2],.45+dx,.846,dz,.028,.045,14,.018))
pool+=[CYL("white",-.55,.846,0,.028,.045,14,.018), line("oak",(-.95,-.3),(-.6,-.02),.02,.89,.018)]

# ---------- kitchen pieces ----------
base_unit=base(0)
worktop=base(-.6,.6,False)+base(0,.6,False)+base(.6,.6,False)+[B("cream",x,.12,.298,.57,.72,.018) for x in (-.6,0,.6)]+[B("steel",x,.72,.318,.18,.018,.022) for x in (-.6,0,.6)]

# ---------- decorations ----------
clock=[CYL("charcoal",0,0,0,.19,.04,40), CYL("white",0,.04,0,.165,.004,40)]
clock+=[B("charcoal",.14*math.sin(i*math.pi/6),.044,-.14*math.cos(i*math.pi/6),.014,.003,.014,0) for i in range(12)]
clock+=[line("charcoal",(0,0),(.07,-.04),.014,.046), line("charcoal",(0,0),(-.02,-.125),.009,.049), disc("red",0,0,.052,.012)]
clock=stand(clock,2.0)
floor_lamp=[CYL("charcoal",0,0,0,.17,.03,32), CYL("charcoal",0,.03,0,.015,1.5,12), CYL("cream",0,1.45,0,.22,.32,32,.14)]
coat_stand=[CYL("charcoal",0,0,0,.24,.03,24), CYL("walnut",0,.03,0,.025,1.75,12)]
coat_stand+=[rod("walnut",(0,y,0),(x,y+.1,0),.022) for x,y in ((-.18,1.65),(.18,1.65))]
coat_stand+=[B("yellow",-.19,1.05,0,.24,.62,.13,.05), B("white",-.19,1.25,.068,.24,.045,.006,0), B("green",.19,1.1,0,.22,.58,.12,.05), CYL("yellow",0,1.78,0,.13,.08,20,.08)]
def picture_frame(x,y,w,h,parts): return [B("walnut",x,y,0,w,h,.03), B("cream",x,y+.03,.017,w-.06,h-.06,.004,0)]+parts
def scene_art(x,y,w,h,sky):
    a=w-.12; b=h-.12
    return [B(sky,x,y+.06+b*.45,.022,a,b*.55,.003,0), B("leaf",x,y+.06,.022,a,b*.3,.003,0), B("yellow",x,y+.06+b*.3,.022,a,b*.16,.003,0),
            B("terracotta",x+a*.2,y+.06+b*.42,.026,a*.16,b*.16,.003,0)]
pictures=[]
for x,w,sky in ((-.62,.5,"blue"),(0,.62,"cream"),(.62,.5,"blue")):
    h=w*.72; pictures+=picture_frame(x,1.5-h/2,w,h,scene_art(x,1.5-h/2,w,h,sky))
extinguisher=[B("charcoal",0,.55,-.09,.12,.1,.03), CYL("red",0,.3,0,.085,.48,24), CYL("red",0,.78,0,.085,.06,24,.03), CYL("charcoal",0,.84,0,.028,.07,12),
              B("charcoal",.05,.9,0,.13,.025,.03), rod("charcoal",(-.02,.87,.09),(-.07,.5,.09),.022), B("white",0,.45,.083,.08,.14,.006,0)]
def cup(x,y,s=1,c="gold"):
    return [B("charcoal",x,y,0,.12*s,.05*s,.12*s), CYL(c,x,y+.05*s,0,.018*s,.08*s,12), CYL(c,x,y+.13*s,0,.03*s,.11*s,20,.08*s),
            B(c,x-.09*s,y+.17*s,0,.025*s,.07*s,.02*s), B(c,x+.09*s,y+.17*s,0,.025*s,.07*s,.02*s)]
trophies=[B("walnut",0,1.35,-.02,1.1,.04,.24), B("charcoal",-.4,1.23,-.11,.03,.12,.05), B("charcoal",.4,1.23,-.11,.03,.12,.05)]
trophies+=cup(-.33,1.39,1.0)+cup(0,1.39,1.35)+cup(.33,1.39,.85,"steel")
for x,c in ((-.3,"red"),(0,"blue"),(.3,"yellow")):
    trophies+=stand([CYL(c,x,0,0,.08,.012,14), CYL("white",x,.012,0,.04,.006,14)],1.9,-.11)+[B(c,x-.025,1.69,-.105,.04,.15,.008,0), B(c,x+.025,1.69,-.105,.04,.15,.008,0)]

# ---------- contracting touches ----------
def hivis(x):
    return [B("yellow",x,.95,-.02,.4,.68,.1,.04), B("yellow",x-.23,1.05,-.02,.09,.52,.09,.03), B("yellow",x+.23,1.05,-.02,.09,.52,.09,.03),
            B("white",x,1.12,.033,.41,.05,.006,0), B("white",x,1.24,.033,.41,.05,.006,0), B("charcoal",x,.97,.034,.014,.66,.006,0)]
def boots(x): return [b for dx in (-.09,.09) for b in (B("soil",x+dx,0,.06,.13,.09,.28,.035), B("soil",x+dx,.07,-.01,.12,.2,.14,.035))]
ppe=[B("walnut",0,1.68,-.1,2.0,.14,.03), B("walnut",0,1.92,-.02,2.0,.035,.3)]
ppe+=[B("charcoal",x,0,-.1,.06,1.92,.05) for x in (-.97,.97)]
for x,c in ((-.65,"white"),(0,"yellow"),(.65,"red")):
    ppe+=hivis(x)+[CYL(c,x,1.955,0,.14,.08,24,.11), CYL(c,x,2.035,0,.11,.05,24,.04)]+boots(x)+[B("steel",x,1.66,-.06,.03,.03,.07)]
keys=[B("grey",0,1.1,0,.7,.6,.07), B("charcoal",0,1.13,.038,.64,.54,.006,0)]
for i in range(6):
    for j in range(3):
        x=-.25+.1*i; y=1.54-.17*j
        keys+=[B("steel",x,y+.04,.045,.02,.02,.02), B(("red","yellow","blue","white","green","terracotta")[(i+2*j)%6],x,y-.05,.047,.05,.075,.012), B("steel",x,y-.005,.05,.012,.06,.008)]
radio=[B("charcoal",-.12,.75,0,.28,.1,.22), B("screen",-.16,.775,.113,.11,.05,.004,0), CYL("steel",-.04,.775,.11,.02,.03,12),
       CYL("charcoal",-.23,.85,-.07,.007,.34,8), B("charcoal",.18,.75,0,.3,.035,.12)]
radio+=[b for i in range(3) for b in (B("charcoal",.08+.1*i,.785,0,.06,.15,.04), CYL("charcoal",.065+.1*i,.935,0,.008,.08,8), B("leaf",.08+.1*i,.88,.022,.04,.03,.003,0))]
tyre_table=ring("tyre",.34,.6,0,.34,36)+ring("steel",.22,.34,.05,.24,24)+[CYL("steel",0,.1,0,.23,.16,24), CYL("oak",0,.34,0,.56,.045,48)]
for i in range(18):
    a=2*math.pi*i/18
    tyre_table.append(prism("tyre",[(r*math.cos(t),r*math.sin(t)) for r,t in ((.59,a),(.645,a+.04),(.645,a+.16),(.59,a+.12))],.03,.28))
def wheel(x,z,r,w):
    return stand([CYL("tyre",x,-w/2,0,r,w,24), CYL("red",x,-w/2-.004,0,r*.5,w+.008,16)],0,z)
def model_at(parts,dy): return move(parts,0,dy,0)
tractor=[]
for z in (-.11,.11): tractor+=model_at(wheel(-.14,z,.12,.07),.12)
for z in (-.09,.09): tractor+=model_at(wheel(.17,z,.075,.05),.075)
tractor+=[B("charcoal",0,.08,0,.36,.06,.1), B("green",.11,.13,0,.24,.11,.11,.02), B("green",-.11,.13,0,.17,.08,.14)]
tractor+=[B("screen",-.11,.21,0,.15,.15,.13), B("green",-.11,.36,0,.18,.025,.16)]+[B("green",x,.21,z,.015,.15,.015,0) for x in (-.18,-.04) for z in (-.065,.065)]
tractor+=[CYL("charcoal",.06,.24,.045,.012,.13,10)]
display=[B("walnut",0,0,0,.9,.78,.45), B("walnut",0,.78,0,.96,.035,.5), B("green",0,.815,0,.72,.012,.34,0)]+move(tractor,0,.827,0)+[B("gold",0,.3,.23,.3,.08,.006,0)]
first_aid=[B("green",0,1.3,0,.42,.34,.13,.02), B("white",0,1.42,.068,.2,.065,.006,0), B("white",0,1.355,.068,.065,.2,.006,0)]
weather=[B("charcoal",0,1.3,0,.8,.52,.05), B("screen",0,1.32,.028,.76,.48,.004,0)]
weather+=stand([CYL("yellow",-.2,0,0,.09,.004,20)],1.64,.031)+[B("white",-.14,1.57,.038,.2,.07,.004,0)]
weather+=[B("white" if i<3 else "blue",-.26+.13*i,1.37,.033,.08,.05+.02*((i*3)%4),.004,0) for i in range(5)]+text("SUN",1.62,.034,.012) 

EXTRA = [
 ("officeDeskCorner","Executive corner desk",350,corner_desk),
 ("officeChair","Office chair",75,office_chair()),
 ("computer","Computer and monitor, desk height",150,monitor),
 ("laptop","Laptop, desk height",100,laptop),
 ("bookcase","Office bookcase",120,bookcase),
 ("deskLamp","Desk lamp, desk height",25,desk_lamp),
 ("printer","Printer and stand",90,printer),
 ("wasteBin","Waste bin",10,waste_bin),
 ("meetingChair","Meeting room chair",75,meeting_chair()),
 ("noticeboard","Noticeboard",50,noticeboard),
 ("wallMap","Large wall map",50,wall_map),
 ("cupboard","Storage cupboard",150,cupboard),
 ("tableRoundMap","Round conference table with map",1000,round_map),
 ("tableEightMap","Eight-seat table with map",500,with_map(table(3.6,1.2,ix=.6,iz=.35),1.5,.85,.75)),
 ("armchair","Armchair",180,armchair),
 ("tvStand","Television stand",100,tv_stand),
 ("floorTv","Freestanding television",300,floor_tv),
 ("sideTable","Side table",40,side_table),
 ("poolTable","Pool table",600,pool),
 ("diningChair","Dining chair",40,dining_chair),
 ("baseUnit","Kitchen base unit",120,base_unit),
 ("worktop","Kitchen worktop run",250,worktop),
 ("wallClock","Wall clock",15,clock),
 ("floorLamp","Floor lamp",30,floor_lamp),
 ("coatStand","Coat stand",30,coat_stand),
 ("wallPictures","Wall pictures",30,pictures),
 ("extinguisher","Fire extinguisher",20,extinguisher),
 ("trophies","Agricultural trophies",50,trophies),
 ("ppeStation","Hi-vis and boot rack",90,ppe),
 ("keyCabinet","Machine key board",40,keys),
 ("radioBase","Radio base station, desk height",120,radio),
 ("tyreTable","Tractor tyre coffee table",110,tyre_table),
 ("tractorDisplay","Model tractor display",50,display),
 ("firstAid","First aid cabinet",25,first_aid),
 ("weatherScreen","Weather screen",90,weather),
 ("signOffice","Sign: Office",15,sign("OFFICE")),
 ("signBriefing","Sign: Briefing",15,sign("BRIEFING")),
 ("signStaff","Sign: Staff room",15,sign("STAFF ROOM")),
 ("signToilet","Sign: Toilet",10,sign("TOILET")),
 ("signContracting","Sign: Contracting",40,sign("CONTRACTING",2.0,.035)),
]
ITEMS += EXTRA

TABS = [("contractorOffice","Contractor Office", "officeDesk officeDeskComputer officeDeskCorner receptionDesk officeChair computer laptop filingCabinet bookcase cupboard deskLamp printer wasteBin radioBase keyCabinet"),
 ("contractorMeeting","Contractor Meeting","tableRound tableRoundMap tableSix tableSolid tableEightMap meetingChair whiteboard wallTv noticeboard wallMap jobBoard weatherScreen"),
 ("contractorStaff","Contractor Staff Room","sofaL sofaTwo sofaThree armchair coffeeTable tyreTable sideTable tvStand floorTv poolTable rug lockers ppeStation"),
 ("contractorKitchen","Contractor Kitchen","kitchenRun fridge cooker sinkUnit baseUnit worktop kettleUnit microwaveUnit coffeeStation waterCooler diningTable diningChair"),
 ("contractorDecor","Contractor Decor","plant wallClock floorLamp coatStand wallPictures extinguisher firstAid trophies tractorDisplay signOffice signBriefing signStaff signToilet signContracting"),
 ("contractorWalls","Contractor Walls","wallSolid wallShort wallWindow wallDoor screenLow toiletCubicle washbasin")]

def mesh(name, sid, parts):
    V, T = [], []
    for _, faces in parts:
        for f in faces:
            n = normal(f); base_i = len(V); V += [(p,n) for p in f]
            T += [(base_i, base_i+i, base_i+i+1) for i in range(1,len(f)-1)]
    r = max(sum(c*c for c in p)**.5 for p,_ in V)
    v = "".join(f'<v p="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" n="{n[0]:.4f} {n[1]:.4f} {n[2]:.4f}"/>' for p,n in V)
    t = "".join(f'<t vi="{a} {b} {c}"/>' for a,b,c in T)
    return (f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(V)}" normal="true">{v}</Vertices>'
            f'<Triangles count="{len(T)}">{t}</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{len(T)*3}"/></Subsets></IndexedTriangleSet>\n')

def i3d(key, parts):
    mats = list(C); used = [m for m in mats if any(p[0]==m for p in parts)]
    shapes, nodes, nid = "", "", 2
    for sid, m in enumerate(used, 1):
        shapes += mesh(m, sid, [p for p in parts if p[0]==m])
        nodes += f'<Shape name="{m}" shapeId="{sid}" nodeId="{nid}" materialIds="{mats.index(m)+1}" castsShadows="true" receiveShadows="true"/>\n'; nid += 1
    bid = len(used)+1
    shapes += mesh("block", bid, parts)
    # small placement test area, so seat markers can go close to the furniture
    nodes += f'<TransformGroup name="testAreaStart" translation="-0.1 0 -0.1" nodeId="{nid}"><TransformGroup name="testAreaEnd" translation="0.2 0.5 0.2" nodeId="{nid+1}"/></TransformGroup>\n'
    attrs = 'static="true" nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="1"'
    nodes += f'<Shape name="collision" shapeId="{bid}" nodeId="{nid+2}" collisionFilterGroup="0x100000" collisionFilterMask="0x100000" {attrs}/>\n'
    nodes += f'<Shape name="pickCollision" shapeId="{bid}" nodeId="{nid+3}" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001" {attrs}/>\n'
    materials = "".join(f'<Material name="{m}" materialId="{i}" diffuseColor="{C[m][0]} {C[m][1]} {C[m][2]} 1" specularColor="0.25 0.5 0"/>\n' for i,m in enumerate(mats,1) if m in used or i==1)
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{key}" version="1.6">\n<Materials>\n{materials}</Materials>\n<Shapes>\n{shapes}</Shapes>\n'
            f'<Scene>\n<TransformGroup name="{key}" nodeId="1">\n{nodes}</TransformGroup>\n</Scene>\n</i3D>\n'), len(used)

def picture(parts, size):
    """Simple angled view from the front, drawn from the same boxes as the model."""
    proj = lambda p: (p[0]*.87 - p[2]*.5, -p[1]*.87 + p[0]*.25 + p[2]*.43)
    depth = lambda p: p[0]*.43 + p[1]*.5 + p[2]*.75
    faces = []
    for colour, fs in parts:
        for f in fs:
            n = normal(f)
            if depth(n) <= 0: continue
            light = .62 + .38*max(0, n[1]) + .2*max(0, n[2]) + .06*max(0, n[0])
            col = tuple(min(255,int(255*(c**(1/2.2))*light)) for c in C[colour])
            faces.append(([(*proj(p), depth(p)) for p in f], col))
    q = np.array([v for f,_ in faces for v in f])
    big = size*4; lo, hi = q.min(0), q.max(0)
    s = .86*big/max(hi[0]-lo[0], hi[1]-lo[1])
    off = np.array([big/2 - s*(lo[0]+hi[0])/2, big/2 - s*(lo[1]+hi[1])/2])
    img = np.zeros((big,big,4),np.uint8); img[:] = (120,128,122,255)
    zbuf = np.full((big,big),-1e9)
    for f, col in faces:
        v = np.array(f); xy = v[:,:2]*s + off
        for tri in [(0,i,i+1) for i in range(1,len(v)-1)]:
            (x0,y0),(x1,y1),(x2,y2) = xy[list(tri)]; z = v[list(tri),2]
            den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den) < 1e-9: continue
            ax, bx = int(min(x0,x1,x2)), int(max(x0,x1,x2))+2; ay, by = int(min(y0,y1,y2)), int(max(y0,y1,y2))+2
            X, Y = np.meshgrid(np.arange(ax,bx), np.arange(ay,by))
            a = ((y1-y2)*(X-x2)+(x2-x1)*(Y-y2))/den; b = ((y2-y0)*(X-x2)+(x0-x2)*(Y-y2))/den; c = 1-a-b
            d = a*z[0]+b*z[1]+c*z[2]
            m = (a>=-1e-6)&(b>=-1e-6)&(c>=-1e-6)&(d>zbuf[ay:by,ax:bx])
            zbuf[ay:by,ax:bx][m] = d[m]; img[ay:by,ax:bx][m] = (*col,255)
    return Image.fromarray(img).resize((size,size), Image.LANCZOS)

if __name__ == "__main__":
  shutil.rmtree(KIT, ignore_errors=True)
  for d in ("i3d","xml","images"): os.makedirs(f"{KIT}/{d}")
  def write(p, t, nl=None): open(f"{KIT}/{p}","w",encoding="utf-8",newline=nl).write(t)

  tab_of = {k: t for t,_,keys in TABS for k in keys.split()}
  assert sorted(tab_of) == sorted(i[0] for i in ITEMS), set(tab_of) ^ {i[0] for i in ITEMS}
  tabs = "".join(f'\n        <tab categoryName="buildings" name="{t}" title="{n}"/>' for t,n,_ in TABS)
  sheet = Image.new("RGB",(256*8,256*((len(ITEMS)+7)//8)),(120,128,122))
  for k,(key,name,price,parts) in enumerate(ITEMS):
      model, n = i3d(key, parts); write(f"i3d/{key}.i3d", model)
      im = picture(parts,256); im.save(f"{KIT}/images/{key}.dds", pixel_format="DXT5")
      sheet.paste(im,((k%8)*256,(k//8)*256)); ImageDraw.Draw(sheet).text(((k%8)*256+8,(k//8)*256+8),name,fill="white",font_size=16)
      write(f"xml/{key}.xml", f'''<?xml version="1.0" encoding="utf-8"?>
<placeable type="simplePlaceable">
    <storeData>
        <name>{name}</name>
        <functions><function>Contractor office furniture</function></functions>
        <image>images/{key}.dds</image>
        <price>{price}</price>
        <dailyUpkeep>0</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>{tab_of[key]}</tab></brush>
    </storeData>
    <base><filename>i3d/{key}.i3d</filename></base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testAreaStart" endNode="testAreaEnd"/></testAreas>
    </placement>
    <i3dMappings>
        <i3dMapping id="testAreaStart" node="0>{n}"/>
        <i3dMapping id="testAreaEnd" node="0>{n}|0"/>
    </i3dMappings>
</placeable>
''')
  sheet.save("sheet.png")
  picture(round_table,512).save(f"{KIT}/icon.dds", pixel_format="DXT5")
  items = "".join(f'\n        <storeItem xmlFilename="xml/{i[0]}.xml"/>' for i in ITEMS)
  write("modDesc.xml", f'''<?xml version="1.0" encoding="utf-8"?>
<modDesc descVersion="116">
    <author>DonLumioni</author>
    <version>0.3.0.0</version>
    <title><en>Contractor Office Furniture</en></title>
    <description><en>Office, meeting room, staff room, kitchen and washroom furniture, plus wall dividers, for use alongside The Contractor.</en></description>
    <iconFilename>icon.dds</iconFilename>
    <multiplayer supported="true"/>
    <storeItems>{items}
    </storeItems>
    <constructionCategories>{tabs}
    </constructionCategories>
</modDesc>
''')
  write("convert_and_pack.bat", r'''@echo off
setlocal
set "GAME=C:\Program Files (x86)\Steam\steamapps\common\Farming Simulator 25/"
cd /d "%~dp0"
if not exist "i3dConverter.exe" goto noconverter
if not exist "%GAME%data" goto nogame
for %%F in (i3d\*.i3d) do i3dConverter.exe -in "%~dp0i3d\%%~nxF" -out "%~dp0i3d\%%~nxF" -gamePath "%GAME%"
set FAILED=
for %%F in (i3d\*.i3d) do if not exist "i3d\%%~nxF.shapes" set FAILED=1
if defined FAILED goto failed
if not exist "READY" mkdir "READY"
tar -a -cf "READY\FS25_ContractorOfficeFurniture.zip" modDesc.xml icon.dds xml images i3d
if errorlevel 1 goto failed
echo.
echo SUCCESS. The mod is in the READY folder.
goto end
:noconverter
echo Copy i3dConverter.exe into the same folder as this file, then run it again.
goto end
:nogame
echo Farming Simulator 25 was not found at the path set near the top of this file.
goto end
:failed
echo FAILED. Send a screenshot of this window.
:end
echo.
pause
''', nl="\r\n")
  with zipfile.ZipFile("FS25_ContractorOfficeFurniture.zip","w",zipfile.ZIP_DEFLATED) as z:
      for root,_,files in os.walk(KIT):
          for f in sorted(files):
              p = os.path.join(root,f); z.write(p, os.path.relpath(p,KIT))
