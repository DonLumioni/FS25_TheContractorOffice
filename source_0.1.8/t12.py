"""Staff names on the lockers: places them with a made-up roster, compares them with the model's own tags and draws the front."""
import sys; sys.path.insert(0, "/home/user/donlumioni/fs25_thecontractoroffice/models_0.0.12")
import os
from test2 import *
import test2; S = "new3/"; test2.S = S
make2.__globals__["S"] = S
def run(names, key="lockers"):
    L, C, s = make2("PlaceableOfficeAward", key, "officeAward")
    L.execute("roster={}; g_currentMission.TheContractor=g_currentMission.TheContractor or {}; g_currentMission.TheContractor.Staff={getPermanentRoster=function() local r={} for i=#roster,1,-1 do table.insert(r,{id=i,name=roster[i]}) end return r end}")
    L.globals().roster = L.table(*names); C.onLoad(s); C.onFinalizePlacement(s); return L, C, s
def words(s): return len(list(s.officeAward.letters.values()))
if __name__ == "__main__":
    for r in ([], ["Dave Hughes"], ["Dave Hughes", "Sarah Marshall"], ["Dave Hughes", "Sarah Marshall", "Tom Fitzgerald-Montgomery", "Fourth Man"]): L, C, s = run(r); print(len(r), "staff ->", words(s), "letters")
    L.globals().roster = L.table("Isla Reed"); s.updateOfficeAward(s); print("after changes:", words(s)); C.onDelete(s)
    for k in ("trophies", "tractorDisplay", "tableBoardroomSet"): L, C, s = run([], k); print(k, words(s), "letters")
    cwd = os.getcwd(); R = "/home/user/donlumioni/fs25_thecontractoroffice/models_0.0.12"; os.chdir(R); import staff as sf; sf.badge = lambda *a, **k: None; q = sf.lockers()["labels"]; os.chdir(cwd)
    P = np.array([v[0] for v in q.V]) - [0, 0, .25]; N = np.array([v[1] for v in q.V]); print("model tags:"); [print(P[i:i + 4].mean(0).round(4), N[i].round(3), "size", np.linalg.norm(P[i + 1] - P[i]).round(3), np.linalg.norm(P[i + 2] - P[i + 1]).round(3)) for i in range(0, 12, 4)]
    from PIL import ImageDraw; L, C, s = run(["Dave Hughes", "Sarah Marshall", "Tom Fitzgerald"]); im = Image.new("RGB", (1200, 380), (120, 130, 135)); d = ImageDraw.Draw(im)
    for t in range(3):
        c, n = P[t * 4:t * 4 + 4].mean(0), N[t * 4]; ux = np.array([n[2], 0, -n[0]]); f = lambda p: (200 + t * 400 + (p - c) @ ux * 2600, 190 - (p[1] - c[1]) * 2600)
        d.polygon([f(p) for p in P[t * 4:t * 4 + 4]], fill=(232, 226, 208))
        for i in range(1, L.globals().nid + 1):
            o = L.globals().nodes[i]
            if o.kind != "shape" or not o.parent or o.deleted or not o.vis: continue
            lib, k = o.src.split(":"); _, V, T = LIBS[lib][int(k)]; Q = V * [o.s[1], o.s[2], o.s[3]] + [o.t[1], o.t[2], o.t[3]]; g = L.globals().nodes[o.parent]
            while g.kind == "group": Q = Q @ rot([g.r[1], g.r[2], g.r[3]]).T + [g.t[1], g.t[2], g.t[3]]; g = L.globals().nodes[g.parent]
            off = (Q - c) @ n
            if abs(off).max() < .004 and np.abs(Q - c).max() < .12:
                for a_ in T: d.polygon([f(Q[v]) for v in a_], fill=(30, 26, 22))
        print("tag", t + 1, "ok")
    im.save("lab.png")
