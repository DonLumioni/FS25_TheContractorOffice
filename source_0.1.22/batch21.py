"""0.1.21.0: a television channel for the player's own pictures. Run by buildings.py after batch20.py."""
def own_card():
    """What the channel shows while there are no pictures in the folder."""
    im = Image.new("RGB", (1280, 720), (22, 48, 34)); d = ImageDraw.Draw(im); f = lambda n: mt.font("sans", n); w_, y_ = (250, 248, 238), (232, 190, 84)
    d.rectangle([24, 24, 1255, 695], outline=y_, width=4); d.rounded_rectangle([540, 70, 740, 190], 14, outline=w_, width=8); d.polygon([(565, 172), (620, 110), (655, 145), (680, 122), (716, 172)], fill=w_); d.ellipse([672, 88, 698, 114], fill=y_)
    for y, n, c, t in ((255, 58, w_, "Your own pictures"), (335, 32, w_, "Put .png or .dds pictures in this folder on your computer:"), (412, 32, y_, "Documents / My Games / FarmingSimulator2025 / modSettings"), (460, 32, y_, "/ FS25_TheContractorOffice / tv"), (545, 32, w_, "Your game screenshots work. Wide pictures fit best."), (605, 32, w_, "Then change to this channel again.")): d.text((640, y), t, font=f(n), fill=c, anchor="mm")
    return im
wide(own_card(), "images/art/tvo_help.dds")
for key, at, size in (("wallTv", "0 1.724 0.0520", "1.21 0.68"), ("tvStand", "0 0.983 -0.0160", "1.01 0.555")):
    edit(key, (r'<officeTv node="tvPicture">', f'<officeTv node="tvPicture" ownTranslation="{at}" ownSize="{size}">'), (r"    </officeTv>\n", '        <channel name="Your own pictures" isOwn="true">\n            <picture filename="images/art/tvo_help.dds"/>\n        </channel>\n    </officeTv>\n'))
    says(key, "Stand in front of it to change the channel: farm photos, two more channels and your own pictures. After the last one it goes off.")
swap("modDesc.xml", ("<version>0.1.20.0</version>", "<version>0.1.21.0</version>"))
