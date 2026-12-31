# shop pictures of the new pieces: python3 icons28.py
import bpy,pickle,math,numpy as np
from mathutils import Vector
S=pickle.load(open('/tmp/furn28v.pkl','rb'))
for k,view in (('controlScreenHarvest',(.35,.05,1)),('controlScreenCare',(.35,.05,1)),('controlWallPanel',(.4,.12,1)),('controlCarpet',(.5,.75,1)),('controlDesk',(.45,.55,1))):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;P=[]
    for o in S[k]:
        p=np.array(o['p']).reshape(-1,3);P.append(p);me=bpy.data.meshes.new('m');me.from_pydata([(a,-c,b) for a,b,c in p],[],np.array(o['i']).reshape(-1,3).tolist());u=np.array(o['u'],'f').reshape(-1,2)
        t=str(o['tex'] or '');scr=t.startswith('s_') and t!='s_badge'
        if scr:u=u*[1,-1]+[0,1]
        l=me.uv_layers.new();l.data.foreach_set('uv',u[np.array(o['i'])].astype('f').ravel());m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c,me_,ro=o['solid'];c=[(v/255)**2.2 for v in c];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me_;b.inputs['Roughness'].default_value=ro
        if o['tex']:
            n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(f'/tmp/k/tex/{t}.png');m.node_tree.links.new(n.outputs[0],b.inputs['Base Color'])
            if scr:m.node_tree.links.new(n.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.9
        if tuple(o['solid'][0])==(155,200,60):b.inputs['Emission Color'].default_value=(.35,.62,.06,1);b.inputs['Emission Strength'].default_value=1
        me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new('o',me))
    P=np.concatenate(P);mid=(P.min(0)+P.max(0))/2;r=np.linalg.norm(P.max(0)-P.min(0))/2
    d=Vector((view[0],-view[2],view[1])).normalized();c=bpy.data.cameras.new('c');c.lens_unit='FOV';c.angle=math.radians(30);co=bpy.data.objects.new('c',c);co.location=Vector((mid[0],-mid[2],mid[1]))+d*r*3.75;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(co);sc.camera=co
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    s=bpy.data.lights.new('s','SUN');s.energy=2.5;so=bpy.data.objects.new('s',s);so.rotation_euler=(.7,.3,.4);sc.collection.objects.link(so)
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.render.resolution_x=sc.render.resolution_y=512;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.filepath=f'/tmp/b28/icon_{k}.png';bpy.ops.render.render(write_still=True)
