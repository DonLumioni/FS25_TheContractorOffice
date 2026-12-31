"""Shop pictures and modDesc, without painting the sets again. Argument: the mod's folder."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); s = open(HERE + "/sets26.py").read(); g = {"__name__": "x", "__file__": HERE + "/sets26.py"}
exec(s[:s.index("# ---------- shapes")], g); exec(s[s.index("ITEMS = ["):s.index("SIZE = {")], dict(g, oldBarriers=0, beaconBox=0, conesAndSigns=0) if 0 else g.update(oldBarriers=0, beaconBox=0, conesAndSigns=0) or g)
for k, *_ in g["ITEMS"]: g["Image"].open(f"{HERE}/icon_{k}.png").convert("RGBA").save(g["MOD"] + f"images/{k}.dds", pixel_format="DXT5")
exec(s[s.index("shutil.copy(HERE"):], g)
