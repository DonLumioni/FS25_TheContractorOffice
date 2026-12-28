"""The card of the TV channel "Your own pictures", with the folder's new name. Arguments: old picture (its header is kept), new picture."""
import io, sys; from PIL import Image, ImageDraw, ImageFont
f = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n); w_, y_ = (250, 248, 238), (232, 190, 84)
im = Image.new("RGB", (1280, 720), (22, 48, 34)); d = ImageDraw.Draw(im)
d.rectangle([24, 24, 1255, 695], outline=y_, width=4); d.rounded_rectangle([540, 70, 740, 190], 14, outline=w_, width=8); d.polygon([(565, 172), (620, 110), (655, 145), (680, 122), (716, 172)], fill=w_); d.ellipse([672, 88, 698, 114], fill=y_)
for y, n, c, t in ((255, 58, w_, "Your own pictures"), (335, 32, w_, "Put .png or .dds pictures in this folder on your computer:"), (412, 32, y_, "Documents / My Games / FarmingSimulator2025 / modSettings"), (460, 32, y_, "/ FS25_TheContractorsFurniture / tv"), (545, 32, w_, "Your game screenshots work. Wide pictures fit best."), (605, 32, w_, "Then change to this channel again.")): d.text((640, y), t, font=f(n), fill=c, anchor="mm")
old = open(sys.argv[1], "rb").read(); out = old[:128]; im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM); w, h = 1024, 512
while True:
    b = io.BytesIO(); im.resize((w, h), Image.Resampling.LANCZOS).save(b, "DDS", pixel_format="DXT1"); out += b.getvalue()[128:]
    if w == h == 1: break
    w, h = max(1, w // 2), max(1, h // 2)
assert len(out) == len(old), (len(out), len(old)); open(sys.argv[2], "wb").write(out)
