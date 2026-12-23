"""Crop the in-game shots and paint out the on-screen rings and icons."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
A="/mnt/user-data/attachments/4b530992-26a2-5ec6-ad88-2d024bcc015c"
def heal(im,x,y,r):
    """Fill a small disc from its surroundings, spreading inwards, with a little grain."""
    a=np.asarray(im,float).copy(); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; m=(xx-x)**2+(yy-y)**2<=r*r
    y0,y1,x0,x1=y-r-2,y+r+3,x-r-2,x+r+3; p=a[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]; p[mm]=p[~mm].mean(0)
    for _ in range(600):
        s=(np.roll(p,1,0)+np.roll(p,-1,0)+np.roll(p,1,1)+np.roll(p,-1,1))/4; p[mm]=s[mm]
    p[mm]+=np.random.default_rng(x).normal(0,5,(mm.sum(),1))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def prep(src,out,marks,box):
    im=Image.open(f"{A}/{src}-image.png").convert("RGB")
    for x,y,r in marks: im=heal(im,x,y,r)
    im.crop(box).save(f"photos/{out}.png"); print(out,im.crop(box).size)
prep("82e7a165","y1",[(543,308,16)],(230,40,1040,544))
prep("53788239","y2",[(72,353,15),(486,235,10),(543,319,12),(845,283,11)],(0,95,830,625))
prep("2ecbc15f","y3",[(993,482,17)],(900,150,2150,850))
