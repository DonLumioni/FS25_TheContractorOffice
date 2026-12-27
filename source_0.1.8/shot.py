import sys, json, subprocess, time, io
R="/home/user/donlumioni/fs25_thecontractoroffice"; sys.path[:0]=[R+"/models_0.0.12",R]
import os, decor as dc, tractor as tr, letters as L
from playwright.sync_api import sync_playwright
from PIL import Image
os.makedirs("tex",exist_ok=True)
Image.open("/home/user/w/conv2/images/art/panelWalnut.dds").convert("RGB").save("tex/panelWalnut.png")
Image.open("/home/user/w/conv2/images/timberNormal.dds").convert("RGB").save("tex/tn.png")
h=open(R+"/models_0.0.12/render.html").read().replace("const k=new T.Mesh(g,m);","if(o.alpha){m.transparent=true;m.opacity=o.alpha;} const k=new T.Mesh(g,m);"); open("render.html","w").write(h)
def scene(M,texts):
    f=L.Font(L.SERIF); 
    for t,y,s in texts: f.text(M["line"],t,0,y,tr.PLAQUE_Z,s)
    out=[]
    for n,m in M.items():
        if not m.T: continue
        o=dict(key="tractorDisplay",tex=None,nm=None,solid=((60,80,90),0,.05),x=0,y=0,z=0,turn=0)
        if n=="timber": o.update(tex="panelWalnut",nm="tn",solid=((0,0,0),0,.5))
        elif n in("glass","lens"): o["alpha"]=.28
        else: o["solid"]=tr.PAL[n]
        out.append(dict(o,p=[float(v) for a in m.V for v in a[0]],n=[float(v) for a in m.V for v in a[1]],u=[float(v) for a in m.V for v in a[2]],i=[int(v) for t in m.T for v in t]))
    json.dump(out,open("scene.json","w")); print({n:len(m.T) for n,m in M.items()})
def shoot(views):
    s=subprocess.Popen(["python3","-m","http.server","8765","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/real/chrome-linux64/chrome',args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
            for q,f in views:
                p=b.new_page(viewport={"width":1400,"height":800}); p.on("pageerror",lambda e:print(e)); p.goto("http://127.0.0.1:8765/render.html?"+q); p.wait_for_function("window.done",timeout=30000)
                if "icon" in q: p.set_viewport_size({"width":768,"height":768})
                p.screenshot(path=f,omit_background=True); p.close()
    finally: s.terminate()
if __name__=="__main__":
    scene(tr.award(),[("Best New Contracting Firm of Year 3",.462,.024),("Green Valley Contracting",.392,.036)])
    shoot([("cam=.75,1.25,1.5,0,.72,0","a.png"),("cam=.35,1.12,.85,.03,.98,0","b.png"),("cam=-.75,1.3,-.6,0,.98,0","c.png"),("cam=0,.6,1.1,0,.45,0","d.png")])
    im=Image.new("RGB",(1400,800))
    for i,f in enumerate("abcd"): im.paste(Image.open(f+".png").convert("RGB").resize((700,400)),((i%2)*700,(i//2)*400))
    im.save("sheet.png")
