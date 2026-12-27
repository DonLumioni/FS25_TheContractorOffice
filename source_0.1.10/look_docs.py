"""The pictures of the new furniture for the README, with made-up names."""
import json; from look import *
def words(key, firm, year):
    lib = load("officeLetters"); L = LuaRuntime(unpack_returned_tuples=True); L.execute(open(B + "office/scripts/PlaceableOfficeAward.lua", encoding="utf-8").read()); P = L.globals().PlaceableOfficeAward; ch = dict(P.getLetterIndex().items()); r = []
    e = md.parse(B + f"office/xml/{key}.xml").getElementsByTagName("officeAward")[0]; at = np.array([float(v) for v in e.getAttribute("translation").split()]); a = math.radians(float(e.getAttribute("rotation").split()[0])); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    for l in e.getElementsByTagName("line"):
        s = P.fillIn(l.getAttribute("text"), firm, year, L.table()); w = 0; line = []
        for q in s: i = ch.get(q); line.append((i, w)); w += P.LETTERS[i][2] if i else P.SPACE
        size = min(float(l.getAttribute("size")), float(l.getAttribute("width")) / w); h = float(l.getAttribute("height"))
        for i, x in line:
            if i: _, p, n, u, ii, _ = lib[i - 1]; r.append(dict(key="p", tex=None, nm=None, solid=((222, 176, 84), .8, .3) if l.getAttribute("materialNode") else ((30, 24, 20), .2, .5), x=0, y=0, z=0, turn=0, p=((np.array(p).reshape(-1, 3) * (size, size, 1) + ((x - w / 2) * size, h - size / 2, 0)) @ R.T + at).ravel().tolist(), n=(np.array(n).reshape(-1, 3) @ R.T).ravel().tolist(), u=u, i=ii))
    return r
D = "/home/user/push/office/docs/screens/"; firm = "Green Valley Contracting"
json.dump(objs("trophies") + words("trophies", firm, "Year 3"), open("scene.json", "w")); shot.shoot([("cam=.55,1.75,2.35,0,1.53,0", "/tmp/w1.png")])
json.dump(objs("computerDesk"), open("scene.json", "w")); shot.shoot([("cam=.5,1.7,2.6,0,.78,0", "/tmp/w2.png")])
json.dump(objs("financeDesk"), open("scene.json", "w")); shot.shoot([("cam=.55,1.6,2.1,0,.78,0", "/tmp/w3.png")])
json.dump(objs("tractorDisplay") + words("tractorDisplay", firm, "Year 3"), open("scene.json", "w")); shot.shoot([("cam=.45,1.2,2.4,0,.75,0", "/tmp/w4.png")])
for i, n in ((1, "3_trophy_cabinet"), (2, "7_computer_desk"), (3, "8_finance_desk"), (4, "9_contracting_award")): Image.open(f"/tmp/w{i}.png").convert("RGB").save(D + n + ".jpg", quality=88)
o = Image.new("RGB", (1408, 808)); [o.paste(Image.open(f"/tmp/w{i+1}.png").convert("RGB").resize((700, 400)), (i % 2 * 708, i // 2 * 408)) for i in range(4)]; o.save("/tmp/ws.png")
