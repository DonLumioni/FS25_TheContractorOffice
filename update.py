"""0.0.7.0: removes every light and applies the new logo. No model conversion needed.
Argument 1: the converted 0.0.6.0 mod folder."""
import io, os, re, shutil, sys, zipfile, xml.dom.minidom as dom
from PIL import Image
shutil.rmtree("mod", ignore_errors=True); shutil.copytree(sys.argv[1], "mod")
def rd(p):
    raw=open(p,"rb").read(); enc="iso-8859-1" if b"iso-8859-1" in raw[:60] else "utf-8"; return raw.decode(enc), enc
def wr(p,t,enc): open(p,"wb").write(t.encode(enc))
md,e=rd("mod/modDesc.xml")
for k in ("ceilingLight","floorLamp","deskLamp"):
    md=re.sub(r'[ \t]*<storeItem xmlFilename="xml/%s\.xml"/>\n'%k, "", md)
    for f in (f"xml/{k}.xml", f"i3d/{k}.i3d", f"i3d/{k}.i3d.shapes", f"images/{k}.dds"): os.remove("mod/"+f)
md=re.sub(r'\s*<type name="officeLight".*?</type>', "", md, flags=re.S)
md=md.replace('<specialization name="lights"/>',"").replace("<version>0.0.6.0</version>","<version>0.0.7.0</version>")
wr("mod/modDesc.xml",md,e)
# toilet room: take out the lamp and its switch, then re-point the node paths
p="mod/i3d/toiletRoom.i3d"; t,e=rd(p)
t,n1=re.subn(r'\s*<Light name="lamp"[^>]*/>', "", t)
t,n2=re.subn(r'\s*<TransformGroup name="lightTriggerPos".*?</TransformGroup>', "", t, flags=re.S)
assert n1==1 and n2==1; wr(p,t,e)
paths={}
def walk(n,path):
    paths[n.getAttribute("name")]=path
    for i,c in enumerate([c for c in n.childNodes if c.nodeType==1]): walk(c,f"{path}|{i}")
scene=dom.parseString(t.encode(e)).getElementsByTagName("Scene")[0]
root=[c for c in scene.childNodes if c.nodeType==1][0]
for i,c in enumerate([c for c in root.childNodes if c.nodeType==1]): walk(c,f"0>{i}")
p="mod/xml/toiletRoom.xml"; x,e=rd(p)
x=re.sub(r'\s*<lights>.*?</lights>', "", x, flags=re.S)
x=re.sub(r'\s*<i3dMapping id="(lamp|lightTrigger|lightTriggerPos)" [^/]*/>', "", x)
x=re.sub(r'<i3dMapping id="(\w+)" node="[^"]*"/>', lambda m:f'<i3dMapping id="{m[1]}" node="{paths[m[1]]}"/>', x); wr(p,x,e)

logo=Image.open("logo_A.png").convert("RGB"); logo.save("mod/icon.dds", pixel_format="DXT1")
dom.parse("mod/modDesc.xml"); dom.parse("mod/xml/toiletRoom.xml")
with zipfile.ZipFile("FS25_TheContractorOffice.zip","w",zipfile.ZIP_DEFLATED) as z:
    for r,_,fs in os.walk("mod"):
        for f in sorted(fs):
            q=os.path.join(r,f); z.write(q, os.path.relpath(q,"mod"))
refs=set(re.findall(r'<storeItem xmlFilename="([^"]+)"',md))
assert all(os.path.exists("mod/"+r) for r in refs)
print(len(refs),"items;", len([f for f in os.listdir("mod/i3d") if f.endswith(".shapes")]),"converted models; lights left:",
      [f for f in os.listdir("mod/i3d") if f.endswith(".i3d") and "<Light " in rd("mod/i3d/"+f)[0]], re.findall(r"light",md,re.I))
