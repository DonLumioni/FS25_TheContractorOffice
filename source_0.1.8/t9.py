"""Runs the logo, map, land and colour side of the table through the real scripts and checks every surface lands where the preview shows it."""
from test3 import *
for key in ("tableBoardroomSet", "trophies", "coffeeStation", "computer"):
    L, C, s = make2("PlaceableOfficeLogo", key, "officeLogo"); s.updateOfficeLogo = C.updateOfficeLogo; L.execute("setMaterialDiffuseMapFromFile=function(m,f) return 'M:'..f end FS25_TheContractor={TCCompanyLogo={getFilename=function() return 'logo.png' end,getDefaultFilename=function() return 'd.png' end}} fileExists=function() return true end g_farmManager.getFarmById=function() return {name='x'} end")
    C.onLoad(s); C.onFinalizePlacement(s); got = []; hidden = 0
    for i in range(1, L.globals().nid + 1):
        n = L.globals().nodes[i]
        if n.kind != "shape" or not n.parent: continue
        if not n.vis: hidden += 1; continue
        lib, k = n.src.split(":"); name, V, T = OV[int(k)]; P = V * [n.s[1], n.s[2], n.s[3]] @ rot([n.r[1], n.r[2], n.r[3]]).T; q = L.globals().nodes[n.parent]; P = P @ rot([q.r[1], q.r[2], q.r[3]]).T + [q.t[1], q.t[2], q.t[3]]; got.append(P); assert n.mat == "M:logo.png", n.mat
    want = [np.array(f["p"]).reshape(-1, 3) for f in faces(key, "player")]; assert len(got) == len(want) and all(np.abs(a - b).max() < 1e-4 for a, b in zip(got, want)); print(key, "player logos:", len(got), "generic hidden:", hidden)
d = m.parse(S + "modDesc.xml"); names = {x.getAttribute("name") for x in d.getElementsByTagName("specialization") if x.getAttribute("className")}; T = {t.getAttribute("name"): [x.getAttribute("name") for x in t.getElementsByTagName("specialization")] for t in d.getElementsByTagName("type")}; print(T["officeTableSet"], set(T["officeTableSet"]) - names)
k = "tableBoardroomSet"; top = kids(m.parse(S + f"i3d/{k}.i3d").getElementsByTagName("Scene")[0])
for e in m.parse(S + f"xml/{k}.xml").getElementsByTagName("i3dMapping"):
    n = top[0]
    for q in filter(None, e.getAttribute("node").partition(">")[2].split("|")): n = kids(n)[int(q)]
    print(e.getAttribute("id"), "->", n.getAttribute("name"), end="; ")
for f in glob.glob(S + "i3d/*.i3d"):
    for x in re.findall(r'filename="(\.\./[^"]+)"', open(f, encoding="utf-8", errors="replace").read()): assert os.path.exists(S + "i3d/" + x), (f, x)
print()
