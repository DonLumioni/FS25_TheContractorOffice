import sys, os, json; O = os.path.abspath(sys.argv[1]); sys.argv = ["x"]; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0, ".")
from rooms import *
import look, fitlib; fitlib.reg(globals(), look); json.dump({k: [v.tolist() for v in fitlib.box_of(f())] for k, f in fitlib.FIT.items()}, open(O, "w"))
