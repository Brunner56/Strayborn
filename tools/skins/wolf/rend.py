# rend.py blend out.jpg size cols 'az,el,tx,ty,tz,d,fov;...'  az 0 = from the front
import bpy,sys,math,numpy as np
from mathutils import Vector
from PIL import Image
bl,out,W,cols,cs=sys.argv[1:6];W=int(W);cols=int(cols);bpy.ops.wm.open_mainfile(filepath=bl);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=False;S.render.resolution_x=S.render.resolution_y=W;S.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
def sun(r,e):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=.2;o=bpy.data.objects.new('s',l);o.rotation_euler=r;S.collection.objects.link(o);return o
sun((.9,.1,.5),2.2);sun((.9,.1,.5+math.pi),1.6)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
L=[list(map(float,c.split(','))) for c in cs.split(';')];im=Image.new('RGB',(W*cols,W*((len(L)+cols-1)//cols)));S.render.use_persistent_data=True
for i,(a,e,x,y,z,d,f) in enumerate(L):
    a,e=math.radians(a),math.radians(e);t=Vector((x,y,z));p=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d;co.location=p;co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.angle=math.radians(f)
    S.render.filepath='/tmp/w/_r.png';bpy.ops.render.render(write_still=True);im.paste(Image.open('/tmp/w/_r.png').convert('RGB'),(i%cols*W,i//cols*W))
im.save(out,quality=92)
