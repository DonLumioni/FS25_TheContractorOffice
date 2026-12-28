"""The shop icon of the door sign."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path[:0] = [HERE, "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
sys.argv = ["/home/user/w/award/signs.py", "/home/user/donlumioni/fs25_thecontractoroffice", "/home/user/w/be/new/office"]; import signs
part = lambda m, c, y: dict(key="icon", tex=None, nm=None, solid=c, x=0, y=0, z=0, turn=0, p=[float(v) for p, _, _ in m.V for v in p], n=[float(v) for _, n, _ in m.V for v in n], u=[float(v) for _, _, u in m.V for v in u], i=[int(v) for t in m.T for v in t])
S_ = [part(m, signs.PAL[n], y) for t, y in (("Office", 1.60), ("Staff room", 1.30), ("Toilet", 1.0), ("Briefing", .70)) for n, m in signs.moved(signs.words(t, .22)[0], y).items() if m.T]
go(S_, [("icon=icon", f"{HERE}/icon_doorSign.png")])
