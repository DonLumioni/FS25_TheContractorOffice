"""Pictures and shop icons of the planner, clocking-in machine, boot room and outside pieces. Argument: names of views, or icons."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); PICK = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = [HERE, "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
import look, fitlib, outdoor; fitlib.reg(globals(), look); F = fitlib.FIT
from PIL import ImageDraw
def quad_(x, y, w, h, z, im, name): im.convert("RGB").transpose(Image.FLIP_TOP_BOTTOM).save(f"tex/{name}.png"); return dict(key="r", tex=name, nm=None, solid=((0, 0, 0), 0, .6), x=0, y=0, z=0, turn=0, p=[x - w / 2, y - h / 2, z, x + w / 2, y - h / 2, z, x + w / 2, y + h / 2, z, x - w / 2, y + h / 2, z], n=[0, 0, 1] * 4, u=[0, 0, 1, 0, 1, 1, 0, 1], i=[0, 1, 2, 0, 2, 3])
def dressed(k):
    """With the writing that the scripts put on it in the game."""
    o = OLD[k]()
    if k == "staffPlanner": o.append(quad_(0, 1.65, 1.90, 1.108, .014, Image.open(HERE + "/sample_plan.png"), "s_plan"))
    if k == "clockingIn":
        o.append(quad_(0, 1.60, .35, .288, .1522, Image.open(HERE + "/sample_clock.png"), "s_clock"))
        for i, n in enumerate(("Callum", "Ellie", "Sam", "Tom", "Tomasz", "Joe", "Megan", "Priya")):
            im = Image.new("RGB", (324, 384), (246, 245, 238)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 324, 96), fill=(176, 32, 28)); d.text((162, 48), n, font=outdoor.f(64), fill=(255, 255, 255), anchor="mm"); [d.line((24, 144 + q * 51, 300, 144 + q * 51), fill=(140, 140, 135), width=4) for q in range(3)]; q = i if i < 5 else i - 5; o.append(quad_((-.44 if i < 5 else .44) + (q % 2 - .5) * .14, 1.52 + .252 - q // 2 * .165, .108, .128, .0565, im, f"s_card{i}"))
    if k == "yardSign":
        im = Image.new("RGB", (1800, 700), outdoor.GREEN); d = ImageDraw.Draw(im); [d.text((900, y), t, font=outdoor.f(s, serif=True), fill=outdoor.GOLD, anchor="mm") for t, y, s in (("Your Company Name", 190, 150), ("Agricultural Contracting", 440, 76), ("All visitors report to the office", 640, 50))]; o.append(quad_(.33, 1.62, 1.95, .76, .038, im, "s_sign"))
        b = Image.new("RGB", (512, 512), outdoor.GREEN); q = Image.open(HERE + "/new/office/images/art/companyBadgeRound.dds").convert("RGBA").resize((512, 512)); b.paste(q, (0, 0), q); o.append(quad_(-1.06, 1.62, .56, .56, .038, b.transpose(Image.FLIP_TOP_BOTTOM), "s_badge"))
    return o
OLD = dict(F); F = {k: (lambda k=k: dressed(k)) if k in outdoor.ITEMS else v for k, v in OLD.items()}
wall = lambda z=0: [dict(key="r", tex=None, nm=None, solid=((228, 224, 214), 0, .9), x=0, y=0, z=0, turn=0, p=[-5, 0, z, 5, 0, z, 5, 3, z, -5, 3, z], n=[0, 0, 1] * 4, u=[0] * 8, i=[0, 1, 2, 0, 2, 3])]
grass = lambda: [dict(o, tex=None, solid=((108, 128, 74), 0, 1)) for o in flat(-12, 12, -12, 12, .0, None, 0)]
if "wall" in PICK: go(FLOOR + wall() + at(F["staffPlanner"](), -2.3) + at(F["clockingIn"](), -.35) + at(F["coatPegs"](), 1.85) + at(F["bootDrier"](), 3.55), [("cam=.6,1.6,5.6,.6,1.15,0,48", "/tmp/w1.png"), ("cam=-.6,1.6,1.5,-.35,1.5,0,46", "/tmp/w2.png"), ("cam=1.85,1.45,2.7,1.85,1.0,0,50", "/tmp/w3.png"), ("cam=1.2,1.65,1.25,1.25,1.5,0,44", "/tmp/w7.png"), ("cam=1.5,.75,1.35,1.45,.22,.2,40", "/tmp/w8.png"), ("cam=3.2,1.3,1.6,3.55,1.0,.1,56", "/tmp/w9.png")])
if "yard" in PICK:
    o = grass() + F["firePit"]()
    for i, d in enumerate((-58, 58, 118, -118)): q = math.radians(d); o += at(F["hayBaleSeat"](), 2.1 * math.sin(q), 1.9 * math.cos(q), q + math.pi)
    go(o + at(F["tyreTableLarge"](), -3.6, 1.6) + at(F["tyreTableSmall"](), 3.3, 1.5) + at(F["barbecue"](), 3.4, -1.6, -.35) + at(F["picnicBench"](), -4.2, -1.6, .35) + at(F["yardSign"](), 0, -3.8), [("cam=0,2.3,7.4,0,.80,0,48", "/tmp/w4.png"), ("cam=-2.6,1.5,4.0,-1.6,.45,.9,50", "/tmp/w5.png"), ("cam=2.6,1.5,.9,3.4,.9,-1.6,40", "/tmp/w6.png")])
if "icons" in PICK:
    for k in (PICK[1:] or outdoor.ITEMS): go([dict(q, key="icon") for q in F[k]()], [("icon=icon", f"{HERE}/icon_{k}.png")])
