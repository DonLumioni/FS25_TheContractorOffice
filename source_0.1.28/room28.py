import copy
def swap(FU): pass
def glowing(m,v=None):
    N=m.node_tree.nodes;b=N["Principled BSDF"];t=next(n for n in N if n.type=="TEX_IMAGE");m.node_tree.links.new(t.outputs[0],b.inputs["Emission Color"]);b.inputs["Emission Strength"].default_value=v or G("glow",1.);b.inputs["Roughness"].default_value=.35
def finer(m,glass=False):
    if m.name.startswith('f') and abs(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[1]-(200/255)**2.2)<.01: q=m.node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(.35,.62,.06,1);q.inputs['Emission Strength'].default_value=1.2;return

    if glass: return
    T=m.node_tree;N=T.nodes;b=N["Principled BSDF"];q=N.new("ShaderNodeBevel");q.samples=4;q.inputs[0].default_value=.004
    n=N.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=6;n.inputs["Detail"].default_value=6;c=N.new("ShaderNodeTexCoord");T.links.new(c.outputs["Object"],n.inputs["Vector"])
    r=b.inputs["Roughness"].default_value;mr=N.new("ShaderNodeMapRange");mr.inputs[3].default_value=max(.05,r-.13);mr.inputs[4].default_value=min(1,r+.13);T.links.new(n.outputs[0],mr.inputs[0]);T.links.new(mr.outputs[0],b.inputs["Roughness"])
    if not b.inputs["Normal"].is_linked: T.links.new(q.outputs[0],b.inputs["Normal"])
def plain(n,c,ro,me=0): return shader(n,[(v/255)**2.2 for v in c],ro,me,cull=False)
def block(n,a,b,m):
    (x0,y0,z0),(x1,y1,z1)=a,b;V=np.array([(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],float);T=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]);mesh(n,V,np.zeros((8,2)),T,m)
def screen(tex,zc,yc,w,h,x=.10):
    bz=plain("bezel",(16,16,18),.35);block("bezel",(x-.01,yc-h/2-.018,zc-w/2-.018),(x+.035,yc+h/2+.018,zc+w/2+.018),bz)
    m=shader("s",(0,0,0),.3,0,f"{KIT}/tex/{tex}.png",cull=False);glowing(m)
    q=[(x+.037,yc-h/2,zc+w/2),(x+.037,yc-h/2,zc-w/2),(x+.037,yc+h/2,zc-w/2),(x+.037,yc+h/2,zc+w/2)];mesh("scr",np.array(q),np.array([(0,0),(1,0),(1,1),(0,1)],float),np.array([(0,1,2),(0,2,3)]),m)
def extras():
    # floor and plaster less perfect
    for m in bpy.data.materials:
        if m.name in ("floorMat","plasterMat","whiteMat","doorMat"):
            T=m.node_tree;b=T.nodes["Principled BSDF"];n=T.nodes.new("ShaderNodeTexNoise");fl=m.name in("floorMat","doorMat");n.inputs["Scale"].default_value=2.5 if fl else 90;n.inputs["Detail"].default_value=8;c=T.nodes.new("ShaderNodeTexCoord");T.links.new(c.outputs["Object"],n.inputs["Vector"])
            if fl: mr=T.nodes.new("ShaderNodeMapRange");mr.inputs[3].default_value=.22;mr.inputs[4].default_value=.52;T.links.new(n.outputs[0],mr.inputs[0]);T.links.new(mr.outputs[0],b.inputs["Roughness"])
            elif not b.inputs["Normal"].is_linked: bu=T.nodes.new("ShaderNodeBump");bu.inputs["Strength"].default_value=.12;bu.inputs["Distance"].default_value=.002;T.links.new(n.outputs[0],bu.inputs["Height"]);T.links.new(bu.outputs[0],b.inputs["Normal"])
    # outside: a hedge line, so the windows look on to something
    he=shader("hedge",(.035,.07,.018),1,0,cull=False);rng=np.random.default_rng(4)
    for zz in (-34,31):
        block("hedge",(-60,0,zz),(60,1.9,zz+2),he)
    T=he.node_tree;n=T.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=5;n.inputs["Detail"].default_value=10;c=T.nodes.new("ShaderNodeTexCoord");T.links.new(c.outputs["Object"],n.inputs["Vector"]);r=T.nodes.new("ShaderNodeValToRGB");r.color_ramp.elements[0].position=.35;r.color_ramp.elements[0].color=(.008,.018,.004,1);r.color_ramp.elements[1].position=.7;r.color_ramp.elements[1].color=(.09,.16,.04,1);T.links.new(n.outputs[0],r.inputs[0]);T.links.new(r.outputs[0],T.nodes["Principled BSDF"].inputs["Base Color"])
    # sky instead of one flat colour
    T=w.node_tree;k=T.nodes.new("ShaderNodeTexSky");ty=[e.identifier for e in k.bl_rna.properties["sky_type"].enum_items];k.sky_type="MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in ty else ty[0];k.sun_disc=False;k.sun_elevation=math.radians(32);T.links.new(k.outputs[0],T.nodes["Background"].inputs[0]);T.nodes["Background"].inputs[1].default_value=G("sky",.15)
    # soft light under each long lamp of this room
    for x,z in ((1.7,-3.6),(4.3,-3.6),(1.7,0),(4.3,0),(1.7,3.2),(4.3,3.2)):
        l=bpy.data.lights.new("soft","AREA");l.shape="RECTANGLE";l.size=.14;l.size_y=1.4;l.energy=G("soft",22.);l.color=(1,.93,.84);q=bpy.data.objects.new("soft",l);q.location=(x,-z,2.75);q.visible_camera=False;S.collection.objects.link(q)
