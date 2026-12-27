import sys,re,numpy as np,xml.dom.minidom as m
for f in sys.argv[1:]:
    raw=open(f,encoding="utf-8").read(); d=m.parseString(raw.encode()); print("==",f,len(raw)//1024,"KB","nan" in raw.lower(), re.findall(r"\d+e-\d+|inf\b",raw)[:3]); print(raw[:200].replace("\n"," "))
    for s in d.getElementsByTagName("IndexedTriangleSet"):
        g=lambda a:np.array([[float(q) for q in v.getAttribute(a).split()] for v in s.getElementsByTagName("v") if v.getAttribute(a)])
        P,N,U=g("p"),g("n"),g("t0"); T=np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")])
        A=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1); same=sum(len({tuple(P[i]) for i in t})<3 for t in T); nl=np.linalg.norm(N,axis=1)
        uz=0
        if len(U): e1=U[T[:,1]]-U[T[:,0]]; e2=U[T[:,2]]-U[T[:,0]]; uz=(np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])<1e-12).sum()
        print(f"{s.getAttribute('name'):12} v{len(P):6} t{len(T):6} zeroarea {(A<1e-10).sum():5} coincident {same:5} uvflat {uz:5} n {nl.min():.3f}-{nl.max():.3f} maxidx {T.max()} {s.getAttribute('bvRadius')} unused {len(P)-len(np.unique(T))}")
