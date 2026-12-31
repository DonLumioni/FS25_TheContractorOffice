import sys,re,json
R='/home/user/fs25_thecontractorscontrolcentre/tools/test.py'
src=open(R).read().split("\nL = boot(); scan(L)\n")[0].replace("os.path.dirname(os.path.abspath(__file__))","'/home/user/fs25_thecontractorscontrolcentre/tools'")
sys.argv=['x','/tmp/out']; exec(src)
farm=r'''
local function crop(s,i,g) s.fruitTypeIndex=i;s.growthState=g end
addField(4,4,{{0,0},{330,15},{320,230},{10,240}},function(s) crop(s,1,8) end)
addField(5,5,{{370,20},{640,30},{650,220},{360,230}},function(s,x) crop(s,3,5) end)
addField(7,7,{{690,30},{960,10},{1010,250},{700,225}},function(s) s.plowLevel=0 end)
addField(9,9,{{0,290},{220,285},{230,560},{20,540}},function(s,x,z) crop(s,1,2);if z<420 then s.weedState=2 end end)
addField(12,12,{{270,280},{560,275},{570,420},{420,430},{415,570},{275,565}},function(s) crop(s,1,8) end)
addField(14,14,{{620,280},{1000,300},{1040,420},{1030,560},{630,550}},function(s) crop(s,4,1) end)
addField(18,18,{{20,600},{400,620},{390,800},{40,790}},function(s) crop(s,5,2) end)
addField(21,21,{{450,620},{740,600},{745,800},{445,805}},function(s) crop(s,2,2);s.sprayLevel=0 end)
addField(23,23,{{790,610},{1040,615},{1000,790},{800,800}},function(s) crop(s,5,3) end)
g_currentMission.environment.currentPeriod=8
'''
L=boot(farm);scan(L)
for t,nm in ((4,'ov_jobs.png'),(2,'ov_fields.png')):
    L.execute('C:selectTab(%d)'%t);draw(L,nm)
S=L.eval('C.snapshot'); J=[dict(field=str(j.field),job=j.job,level=j.level,why=j.why,area=L.eval('CCCJobs.about')(j.area),crop=j.crop) for j in S.jobs.rows.values()]
J.sort(key=lambda j:j['level'])
F_=[dict(id=str(r.id),crop=r.crop,status=r.status,area=r.area,pts=[(p.x,p.z) for p in r.points.values()]) for r in S.rows.values()]
P=re.findall(r'addField\((\d+),\d+,(\{\{.*?\}\}),',farm)
for f in F_: f['poly']=[tuple(map(float,q)) for q in re.findall(r'\{([\d.]+),([\d.]+)\}',dict(P)[f['id']])]
json.dump(dict(jobs=J,fields=F_),open('/tmp/out/farm.json','w'))
for j in J:print(j)
for f in F_:print(f['id'],f['crop'],f['status'],f['area'],len(f['pts']),f['pts'][:2])
