"""Makes Furniture 0.1.22.0 from a finished 0.1.21.0 folder, with batch22.py. Argument: the folder, which is changed."""
import sys; MOD = sys.argv[1]
def get(p): return open(f"{MOD}/{p}", encoding="utf-8", newline="").read()
def put(p, t): open(f"{MOD}/{p}", "w", encoding="utf-8", newline="").write(t)
def swap(p, *pairs):
    t = get(p)
    for a, b in pairs: assert t.count(a) == 1, (p, a, t.count(a)); t = t.replace(a, b)
    put(p, t)
exec(open(__file__.replace("split.py", "batch22.py")).read())
