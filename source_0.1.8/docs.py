"""Makes the README's pictures and catalogue from the finished mod. Arguments: mod folder, repository folder."""
import sys, re, xml.dom.minidom as m
from PIL import Image, ImageDraw, ImageFont
S, R = (a.rstrip("/") + "/" for a in sys.argv[1:3]); F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
rows = []
for s in m.parse(S + "modDesc.xml").getElementsByTagName("storeItem"):
    d = m.parse(S + s.getAttribute("xmlFilename")); t = lambda n: d.getElementsByTagName(n)[0].firstChild.data.strip(); rows.append((t("name"), int(float(t("price"))), t("image")))
C, W, H = 8, 200, 222; n = -(-len(rows) // C); o = Image.new("RGB", (C * W, n * H), (232, 230, 224)); d = ImageDraw.Draw(o)
for i, (name, _, pic) in enumerate(rows):
    x, y = i % C * W, i // C * H; im = Image.open(S + pic).convert("RGBA").resize((176, 176), Image.LANCZOS); o.paste(im, (x + 12, y + 4), im); f = F(12)
    words, line, lines = name.split(), "", []
    for w in words:
        if d.textlength((line + " " + w).strip(), font=f) > W - 12: lines.append(line); line = w
        else: line = (line + " " + w).strip()
    for k, l in enumerate(lines + [line]): d.text((x + W / 2, y + 190 + k * 15), l, font=f, fill=(30, 34, 32), anchor="mm")
o.save(R + "docs/items.png")
open("/tmp/catalogue.md", "w").write("| Item | Price |\n|---|---|\n" + "".join(f"| {a} | €{b} |\n" for a, b, _ in rows)); print(len(rows), "items")
