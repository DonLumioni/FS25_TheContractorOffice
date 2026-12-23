import glob,re,zipfile,os,xml.dom.minidom as m
from xml.dom import Node
md=open('kit/modDesc.xml','rb').read(); m.parseString(md); bad=[]; missing=[]
keys=re.findall(r'xml/(\w+)\.xml',md.decode('iso-8859-1'))
for k in keys:
    d=m.parse(f'kit/xml/{k}.xml'); j=m.parse(f'kit/i3d/{k}.i3d')
    top=[c for c in j.getElementsByTagName('Scene')[0].childNodes if c.nodeType==1]
    for f in j.getElementsByTagName('File'):
        n=f.getAttribute('filename')
        if not n.startswith('$') and not os.path.exists(os.path.normpath('kit/i3d/'+n)): missing.append((k,n))
    for e in d.getElementsByTagName('i3dMapping'):
        r,_,rest=e.getAttribute('node').partition('>'); n=top[int(r)]
        for s in filter(None,rest.split('|')): n=[c for c in n.childNodes if c.nodeType==1][int(s)]
        if n.getAttribute('name')!=e.getAttribute('id'): bad.append((k,e.getAttribute('id')))
    for e in d.getElementsByTagName('image'):
        if not os.path.exists('kit/'+e.firstChild.data): missing.append((k,'icon'))
print(len(keys),'items; mismatches',bad,'missing',missing)
z=zipfile.ZipFile('FS25_TheContractorOffice.zip').namelist()
print(sorted({p.split('/')[0] for p in z}), sum(p.endswith('.i3d') for p in z), sum(p.endswith('.shapes') for p in z))
