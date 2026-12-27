"""0.1.7.0: the weather screen shows today only. Arguments: repository folder, mod folder (changed in place)."""
import sys
src = open("signs.py").read(); exec(src[:src.index("BOLD = ")])
get_ = get("scripts/PlaceableOfficeWeather.lua"); a = get_.index("PlaceableOfficeWeather.LETTERS = {\n") + len("PlaceableOfficeWeather.LETTERS = {\n")
put("scripts/PlaceableOfficeWeather.lua", open("PlaceableOfficeWeather.lua", encoding="utf-8").read().replace("--LETTERS--", get_[a:get_.index("\n}", a)]))
bg = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(bg)
for y in range(1024): k = y / 1023; d.line([(0, y), (1023, y)], fill=(int(24 - 12 * k), int(58 - 30 * k), int(98 - 46 * k)))
d.rectangle([0, 0, 1023, 148], fill=(12, 26, 46)); d.rectangle([0, 146, 1023, 151], fill=(222, 170, 60))
for i in range(3): x = 512 + 1024 * (i - 1) * .31; d.rounded_rectangle([x - 146, 1024 * .545, x + 146, 1024 * .955], 16, fill=(20, 46, 76), outline=(60, 96, 134), width=3)
save_dds(bg, "images/art/s_weather.dds"); bg.save("board.png")
import os
if os.path.exists("icon_weatherScreen.png"): Image.open("icon_weatherScreen.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(S + "images/weatherScreen.dds", pixel_format="DXT5")
