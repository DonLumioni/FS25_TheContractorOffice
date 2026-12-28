"""Adds the shop menu's workshop tab to the finished office: python3 workshop_tab.py office"""
import math, os, re, shutil, sys
from PIL import Image, ImageDraw
S = sys.argv[1]; os.makedirs(S + "/gui", exist_ok=True); shutil.copy("OfficeWorkshopTab.lua", S + "/scripts/")
GUI = '''<?xml version="1.0" encoding="utf-8"?>
<GUI name="officeWorkshopTabFrame">
    <GuiElement profile="fs25_shopContainer">
        <GuiElement profile="fs25_shopHeaderPanel">
%s            <Text profile="fs25_menuHeaderTitle" text="Workshop"/>
        </GuiElement>
        <Text profile="fs25_menuHeaderTitle" id="siteLabel" position="50px -180px" anchorTopLeft="true" text="Workshop"/>
    </GuiElement>
</GUI>
'''
open(S + "/gui/workshopTabDamageSystem.xml", "w").write(GUI % '            <Bitmap profile="fs25_menuHeaderIconBg"><Bitmap profile="ads_menuHeaderIcon"/></Bitmap>\n')
open(S + "/gui/workshopTab.xml", "w").write(GUI % "")
Z = 1024; a = Image.new("L", (Z, Z)); d = ImageDraw.Draw(a); c = (512, 512); P = []     # a cog with a spanner in it, white on clear
for k in range(10):
    for t, r in ((-.27, 350), (-.17, 440), (.17, 440), (.27, 350)): t = (k + t) * math.pi / 5; P.append((c[0] + r * math.sin(t), c[1] - r * math.cos(t)))
d.polygon(P, fill=255); d.ellipse((252, 252, 772, 772), fill=0)
s = Image.new("L", (Z, Z)); e = ImageDraw.Draw(s); e.rounded_rectangle((468, 420, 556, 730), 44, fill=255); e.ellipse((402, 300, 622, 520), fill=255); e.rectangle((470, 280, 554, 415), fill=0)
a.paste(255, (0, 0), s.rotate(-40, center=c, resample=Image.BICUBIC)); a = a.resize((256, 256), Image.LANCZOS)
im = Image.new("RGBA", a.size, (255, 255, 255, 255)); im.putalpha(a); im.save(S + "/gui/workshopTab.dds", pixel_format="DXT5"); im.save("/tmp/tabicon.png")
p = S + "/modDesc.xml"; t = open(p, encoding="utf-8").read()
t, n = re.subn(r"<version>[^<]+</version>", "<version>0.1.11.0</version>", t); assert n == 1 and "extraSourceFiles" not in t
t = t.replace("</modDesc>", '    <extraSourceFiles>\n        <sourceFile filename="scripts/OfficeWorkshopTab.lua"/>\n    </extraSourceFiles>\n</modDesc>'); open(p, "w", encoding="utf-8").write(t)
