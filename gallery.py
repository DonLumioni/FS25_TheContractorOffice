"""Framed farm photographs and the company sign."""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from decor import *

def framed(M,key,x,y,w,h,mount=.035,depth=1.0):
    """Walnut moulded frame, cream mount, gilt slip, photograph."""
    t=M["timber"]; br=M["brass"]; ow,oh=w/2+mount,h/2+mount
    quad(M[key],[(x-w/2,y-h/2,.010),(x+w/2,y-h/2,.010),(x+w/2,y+h/2,.010),(x-w/2,y+h/2,.010)],[(0,1),(1,1),(1,0),(0,0)],(0,0,1))
    quad(M["mount"],[(x-ow,y-oh,.008),(x+ow,y-oh,.008),(x+ow,y+oh,.008),(x-ow,y+oh,.008)],[(0,0)]*4,(0,0,1))
    tube(br,[(x-w/2-.002,y-h/2-.002,.011),(x+w/2+.002,y-h/2-.002,.011),(x+w/2+.002,y+h/2+.002,.011),(x-w/2-.002,y+h/2+.002,.011),(x-w/2-.002,y-h/2-.002,.011)],.0028,k=6)
    prof=[(-.002,.008),(.003,.022),(.010,.020),(.018,.030),(.030,.034),(.040,.028),(.044,.016),(.046,0)]
    def corner(o,sx,sy,z): return np.array((x+sx*(ow+o),y+sy*(oh+o),z*depth))
    for (a1,b1),(a2,b2) in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        P=np.array([[corner(o,a1,b1,z)*(1-s)+corner(o,a2,b2,z)*s for s in (0,1)] for o,z in prof])
        uv=[[(s*(ow*2 if b1==b2 else oh*2),o*3) for s in (0,1)] for o,z in prof]
        t.grid(P,uv,flip=normals_grid(P)[4,0][2]<0)

# name: (file, width, height, vertical focus)
SHOTS={"harvest":("p3",.74,.47,.62),"forager":("p1",.54,.36,.5),"silage":("p2",.54,.36,.55),
       "sprayer":("p5",.56,.36,.5),"cultivator":("p7",.56,.36,.55),"baler":("p4",.56,.36,.55),"plough":("p6",.56,.36,.6),
       "lexion":("p8",1.30,.92,.55),
       "yardair":("y1",.58,.37,.5),"yardshed":("y2",.78,.50,.5),"yardgate":("y3",.58,.37,.5)}
def photo(name,size=1024):
    f,w,h,focus=SHOTS[name]; im=Image.open(f"photos/{f}.png").convert("RGB"); r=w/h
    W,H=im.size
    if W/H>r: nw=int(H*r); im=im.crop(((W-nw)//2,0,(W-nw)//2+nw,H))
    else: nh=int(W/r); top=int((H-nh)*focus); im=im.crop((0,top,W,top+nh))
    im=im.resize((size,size),Image.LANCZOS)
    if W<700: im=im.filter(ImageFilter.UnsharpMask(2,80,2))
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.04)).enhance(1.04)
def logo(size=1024):
    im=Image.open("photos/logo.png").convert("RGBA"); bg=Image.new("RGBA",im.size,(248,247,242,255)); bg.alpha_composite(im)
    return bg.convert("RGB").resize((size,size),Image.LANCZOS)

def wall(layout):
    M=new()
    for name,x,y in layout:
        _,w,h,_f=SHOTS[name]; framed(M,"ph_"+name,x,y,w,h)
    return M
def flatbox(M,boxes): return M,boxes
def set_one():
    return wall((("forager",-.83,1.5),("harvest",0,1.5),("silage",.83,1.5))),[(0,1.19,.005,2.37,.63,.02)]
def set_two():
    return wall((("sprayer",-.38,1.79),("cultivator",.38,1.79),("baler",-.38,1.25),("plough",.38,1.25))),[(0,.98,.005,1.50,1.08,.02)]
def set_yard():
    return wall((("yardair",-.87,1.5),("yardshed",0,1.5),("yardgate",.87,1.5))),[(0,1.16,.005,2.49,.70,.02)]
def large():
    M=new(); framed(M,"ph_lexion",0,1.55,1.30,.92,mount=.06,depth=1.3); return M,[(0,1.02,.005,1.50,1.06,.02)]
def sign():
    M=new(); framed(M,"ph_logo",0,1.75,1.16,1.16,mount=.02,depth=1.5); return M,[(0,1.1,.005,1.30,1.30,.02)]
