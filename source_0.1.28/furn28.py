# adds the new pieces to the drawing kit's furniture, from the text models
import pickle,copy,xml.dom.minidom as md
S=pickle.load(open('/tmp/furn27.pkl','rb'))
col={'panel':([43,46,48],0,.75),'strip':([155,200,60],0,.5),'black':([16,16,18],0,.35),'carpet':([46,49,51],0,.95)}
for k in ('controlScreenHarvest','controlScreenCare','controlWallPanel','controlCarpet'):
    d=md.parse(f'/tmp/text28/{k}.i3d');S[k]=[]
    for e in d.getElementsByTagName('IndexedTriangleSet'):
        n=e.getAttribute('name')
        if n=='collision': continue
        p=[float(q) for v in e.getElementsByTagName('v') for q in v.getAttribute('p').split()]
        S[k].append(dict(p=p,u=[0.]*(len(p)//3*2),i=[int(q) for t in e.getElementsByTagName('t') for q in t.getAttribute('vi').split()],tex=None,solid=col[n]))
def glass(tex,w,h,y,z): return dict(p=[-w/2,y-h/2,z,w/2,y-h/2,z,w/2,y+h/2,z,-w/2,y+h/2,z],u=[0,1,1,1,1,0,0,0],i=[0,1,2,0,2,3],tex=tex,solid=((0,0,0),0,.35))
S['controlScreenLarge']=[o for o in S['controlScreenLarge']]
S['controlDesk']=copy.deepcopy(S['computerDesk'])
pickle.dump(S,open('/tmp/furn28.pkl','wb'))
V=copy.deepcopy(S);V['controlScreenLarge'].append(glass('s_g_wall',2.4,1.35,1.74,.053));V['controlScreenHarvest'].append(glass('s_g_harvest',.74,1.35,1.74,.053));V['controlScreenCare'].append(glass('s_g_care',.74,1.35,1.74,.053))
for o in V['controlDesk']: o['tex']={'s_supplies':'s_g_map','s_jobs':'s_g_jobs','s_stores':'s_g_ahead'}.get(o['tex'],o['tex'])
for o in V['computerDesk']: o['tex']={'s_jobs':'s_jobs2'}.get(o['tex'],o['tex'])
pickle.dump(V,open('/tmp/furn28v.pkl','wb'))
