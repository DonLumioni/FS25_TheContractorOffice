import io,glob,os,re
from PIL import Image
import meeting as mt
exec(open("../co7/build.py").read().split("def save_dds_mips")[1].join(["def save_dds_mips",""]) if False else "")
src=open("../co7/build.py").read()
exec(src[src.index("def save_dds_mips"):src.index("maps,normal,gloss=")])
S="fix13"; TILING={"panelWalnut","trimOak","brick","cork"}
done=[]
for f in sorted(glob.glob(S+"/images/art/*.dds")):
    k=os.path.basename(f)[:-4]
    if k in TILING: continue
    head=open(f,"rb").read(128); four=head[84:88]; assert four==b"DXT1",(k,four)
    im=mt.cards_image() if k=="cards" else Image.open(f)
    im=im.convert("RGB"); size=Image.open(f).size[0]
    save_dds_mips(im.resize((size,size),Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM),f); done.append(k)
print(len(done),done)
# maps: put back unconverted models with the picture the right way up
for k in ("wallMap","tableRoundMap","tableEightMap"):
    t=open(f"kit/i3d/{k}.i3d").read()
    blk=re.search(r'<IndexedTriangleSet name="mapFace".*?</IndexedTriangleSet>',t,re.S).group(0)
    new=re.sub(r't0="([\d.]+) (0\.\d+)"',lambda m:f't0="{m[1]} {1-float(m[2]):.4f}"',blk)
    assert new!=blk
    open(f"{S}/i3d/{k}.i3d","w").write(t.replace(blk,new)); os.remove(f"{S}/i3d/{k}.i3d.shapes")
    print(k,re.findall(r'p="([^"]+)"[^>]*t0="([^"]+)"',new))
p=S+"/modDesc.xml"; raw=open(p,"rb").read(); assert b"<version>0.0.12.0</version>" in raw
open(p,"wb").write(raw.replace(b"<version>0.0.12.0</version>",b"<version>0.0.13.0</version>"))
