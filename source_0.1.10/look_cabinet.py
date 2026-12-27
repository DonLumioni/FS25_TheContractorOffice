"""The trophy cabinet, for its shop picture and for checking."""
import json; from look import *
o = objs("trophies"); json.dump(o, open("scene.json", "w")); shot.shoot([("icon=trophies", B + "icon_trophies.png"), ("cam=0,1.7,3.3,0,1.12,0", "/tmp/q1.png"), ("cam=.0,1.85,1.25,0,1.86,0", "/tmp/q2.png"), ("cam=.7,2.05,1.1,.1,1.85,0", "/tmp/q3.png"), ("cam=-.7,1.8,1.1,-.1,1.80,0", "/tmp/q4.png")])
s = Image.new("RGB", (1408, 808)); [s.paste(Image.open(f"/tmp/q{i+1}.png").convert("RGB").resize((700, 400)), (i % 2 * 708, i // 2 * 408)) for i in range(4)]; s.save("/tmp/qs.png")
