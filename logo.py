"""Three original mod icons for The Contractor Office."""
from PIL import Image, ImageDraw, ImageFont
S=4; N=512*S
GREEN=(30,66,48); DARK=(24,29,31); OAK=(212,166,101); CREAM=(240,233,214); WHITE=(255,255,255)
def font(sz): return ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", sz*S)
class P:
    def __init__(s,bg): s.im=Image.new("RGB",(N,N),bg); s.d=ImageDraw.Draw(s.im)
    def box(s,x0,y0,x1,y1,fill=None,r=0,outline=None,w=0): s.d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],r*S,fill=fill,outline=outline,width=w*S)
    def poly(s,pts,fill): s.d.polygon([(x*S,y*S) for x,y in pts],fill=fill)
    def dot(s,x,y,r,fill): s.d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=fill)
    def line(s,pts,fill,w): s.d.line([(x*S,y*S) for x,y in pts],fill=fill,width=w*S,joint="curve")
    def text(s,y,t,sz,fill,track=0):
        f=font(sz); widths=[s.d.textlength(c,font=f) for c in t]; x=(N-sum(widths)-track*S*(len(t)-1))/2
        for c,wd in zip(t,widths): s.d.text((x,y*S),c,font=f,fill=fill,anchor="lm"); x+=wd+track*S
    def save(s,name): s.im.resize((512,512),Image.LANCZOS).save(name)
def tractor(p,x,y,k,body,bg):
    T=lambda a,b:(x+a*k,y+b*k)
    p.poly([T(34,-92),T(92,-92),T(106,-40),T(30,-40)],body); p.poly([T(44,-82),T(84,-82),T(93,-50),T(42,-50)],bg)
    p.box(*T(28,-100),*T(98,-90),body,3); p.poly([T(100,-52),T(168,-46),T(170,-10),T(100,-10)],body); p.box(*T(138,-78),*T(146,-48),body,2)
    for cx,cy,r in ((48,-10,42),(148,6,27)):
        p.dot(*T(cx,cy),(r+6)*k,bg); p.dot(*T(cx,cy),r*k,body); p.dot(*T(cx,cy),r*.55*k,bg); p.dot(*T(cx,cy),r*.22*k,body)

# A: farm office with a lit window and a tractor at the door
p=P(GREEN); p.box(18,18,494,494,r=26,outline=OAK,w=6)
p.poly([(62,160),(180,72),(298,160)],CREAM); p.poly([(92,160),(180,95),(268,160)],GREEN)
p.box(92,150,268,290,CREAM); p.box(116,178,176,232,OAK); p.line([(146,178),(146,232)],GREEN,6); p.line([(116,205),(176,205)],GREEN,6)
p.box(196,200,244,290,GREEN,3); p.dot(232,247,5,OAK); tractor(p,268,258,1.02,OAK,GREEN)
p.box(52,291,460,299,CREAM,4)
p.text(350,"THE CONTRACTOR",36,CREAM,1); p.text(424,"OFFICE",82,OAK,8); p.save("logo_A.png")

# B: round badge
p=P(DARK); p.dot(256,256,236,OAK); p.dot(256,256,222,DARK); p.dot(256,256,214,GREEN)
tractor(p,166,278,1.05,CREAM,GREEN)
for i,dy in enumerate((0,20)): p.line([(96+i*24,320+dy),(416-i*24,320+dy)],OAK,7)
p.text(122,"THE CONTRACTOR",30,CREAM,1); p.text(394,"OFFICE",66,OAK,8); p.save("logo_B.png")

# C: the office desk, with the farm on the screen
p=P(CREAM); p.box(0,372,512,512,GREEN)
p.box(112,62,400,246,DARK,14); p.box(128,78,384,230,(120,150,78))
for pts,c in (([(128,78),(226,78),(206,160),(128,148)],(96,128,62)),([(226,78),(384,78),(384,138),(216,122)],(214,176,70)),
              ([(128,148),(206,160),(196,230),(128,230)],(140,98,62)),([(212,140),(384,156),(384,230),(200,230)],(104,140,66))): p.poly(pts,c)
p.line([(128,190),(240,150),(384,176)],CREAM,9); tractor(p,222,196,.45,DARK,(214,176,70))
p.box(236,246,276,290,DARK); p.box(196,284,316,298,DARK,5)
p.box(48,298,464,326,OAK,8); p.box(72,326,92,372,DARK); p.box(420,326,440,372,DARK)
p.text(411,"THE CONTRACTOR",36,CREAM,1); p.text(466,"OFFICE",58,OAK,10); p.save("logo_C.png")

sheet=Image.new("RGB",(1600,600),(70,74,74)); d=ImageDraw.Draw(sheet)
for i,n in enumerate("ABC"):
    sheet.paste(Image.open(f"logo_{n}.png"),(16+i*528,16)); d.text((272+i*528,566),n,fill="white",anchor="mm",font=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",40))
sheet.save("logo_options.png")
