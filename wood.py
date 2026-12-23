"""Three light-oak textures drawn from scratch, shown on the round table top."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
N=1024
def noise(rng, sx, sy):
    a=rng.random((max(2,N//sy), max(2,N//sx)))
    return np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((N,N), Image.BICUBIC),float)/255-.5
def oak(base, seed, planks, contrast):
    rng=np.random.default_rng(seed); y,x=np.mgrid[0:N,0:N]
    out=np.zeros((N,N,3)); h=N//planks
    warp=noise(rng,256,64)*40+noise(rng,96,24)*10
    for i in range(planks):
        m=(y//h==i) if i<planks-1 else (y//h>=i)
        phase=rng.random()*100; spacing=rng.uniform(16,30)
        rings=np.abs(np.sin((y+warp*rng.uniform(.6,1.4)+phase)/spacing*np.pi))**6
        tone=1+rng.uniform(-.05,.05)
        g=tone - contrast*.55*rings + contrast*.7*noise(rng,64,2) + contrast*.35*noise(rng,12,1) + .04*noise(rng,256,128)
        # short pale flecks and dark pores typical of oak
        pores=(noise(rng,9,2)>.27)*-contrast*.6 + (noise(rng,26,3)>.31)*contrast*.45
        out[m]=(np.array(base)[None,None,:]*(g+pores)[:,:,None])[m]
        if planks>1 and i: out[i*h:i*h+2] *= .72
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
OPTIONS=[("A  Pale natural oak",(202,170,126),3,6,.16),("B  Honey oak",(184,139,88),11,6,.20),("C  Smooth light oak",(196,162,118),5,1,.11)]
def top(tex, d=620):
    s=tex.resize((d,d),Image.LANCZOS)
    mask=Image.new("L",(d*4,d*4),0); ImageDraw.Draw(mask).ellipse((0,0,d*4-1,d*4-1),fill=255); mask=mask.resize((d,d),Image.LANCZOS)
    im=Image.new("RGB",(d+40,d+100),(60,64,62)); dr=ImageDraw.Draw(im)
    dr.ellipse((20,34,d+20,d+34),fill=(40,40,40))
    edge=Image.eval(s,lambda v:int(v*.7)); im.paste(edge,(20,32),mask); im.paste(s,(20,20),mask)
    c=20+d//2; dr.ellipse((c-105,c-105,c+105,c+105),outline=(40,40,40),width=8); dr.ellipse((c-24,c-24,c+24,c+24),fill=(30,32,34))
    return im
font=ImageFont.load_default(size=34)
sheet=Image.new("RGB",(660*3,720),(60,64,62))
for k,(name,base,seed,planks,con) in enumerate(OPTIONS):
    t=oak(base,seed,planks,con); t.save(f"oak_{name[0]}.png"); sheet.paste(top(t),(660*k,0))
    ImageDraw.Draw(sheet).text((660*k+30,665),name,fill="white",font=font)
sheet.save("oak_options.png")
