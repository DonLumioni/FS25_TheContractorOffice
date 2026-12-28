"""Pictures of the log burner and the staff sideboard, and their shop icons."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path[:0] = [HERE, "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
import look, fitlib, json; fitlib.reg(globals(), look); F = fitlib.FIT
wall = [dict(key="r", tex=None, nm=None, solid=((228, 224, 214), 0, .9), x=0, y=0, z=0, turn=0, p=[-3, 0, -.5, 3, 0, -.5, 3, 3, -.5, -3, 3, -.5], n=[0, 0, 1] * 4, u=[0] * 8, i=[0, 1, 2, 0, 2, 3])]
B, T = F["logBurner"](), F["staffSideboard"]()
go(FLOOR + wall + at(fitlib.FIT_PEOPLE["staffSideboard"](), -.9) + at(B, 1.4), [("cam=.2,1.7,4.6,.2,1.15,0,38", "/tmp/p1.png"), ("cam=-.9,1.5,1.35,-.9,1.42,0,50", "/tmp/p2.png"), ("cam=-1.9,1.75,1.1,-1.1,1.4,0,40", "/tmp/p3.png"), ("cam=1.1,1.0,1.7,1.45,.55,0,42", "/tmp/p4.png")])
for k, o in (("logBurner", B), ("staffSideboard", T)): o = [dict(q, key="icon") for q in o]; go(o, [("icon=icon", f"{HERE}/icon_{k}.png")])
