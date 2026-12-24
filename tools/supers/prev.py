"""quick look at a mesh: python prev.py file.npz out.png [yaw]"""
import bpy,sys,numpy as np,math
from mathutils import Vector
d=np.load(sys.argv[1]);v,f=d['v'],d['f'];col=d['rgb'] if 'rgb' in d else np.array([[.23,.11,.05],[.03,.025,.02],[.05,.04,.035],[.09,.06,.05],[.01,.01,.01],[.03,.01,.01]])[d['c']]
yaws=[float(x) for x in (sys.argv[3] if len(sys.argv)>3 else '0,50').split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
m=bpy.data.meshes.new('m');m.from_pydata(np.c_[v[:,0],-v[:,2],v[:,1]].tolist(),[],f.tolist());n=d['n'];a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[col*(d['ao'][:,None]*.6+.4),np.ones(len(v))].astype(np.float32).ravel())
m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.normals_split_custom_set_from_vertices(np.c_[n[:,0],-n[:,2],n[:,1]].tolist())
o=bpy.data.objects.new('o',m);S.collection.objects.link(o);t=bpy.data.materials.new('t');t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'];c=t.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='c';t.node_tree.links.new(c.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45;m.materials.append(t)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.lights.new('s','SUN');l.energy=4;l.angle=.1;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,.3,.4);S.collection.objects.link(lo)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.lens=60
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=False;S.render.resolution_x=800;S.render.resolution_y=640;S.view_settings.view_transform='Standard'
ctr=Vector(((v[:,0].min()+v[:,0].max())/2,0,(v[:,1].min()+v[:,1].max())/2));sz=float(np.ptp(v[:,0]).clip(np.ptp(v[:,1])))
for i,y in enumerate(yaws):
    a=math.radians(y);co.location=ctr+Vector((math.sin(a),-math.cos(a),.12))*sz*2.15;co.rotation_euler=(ctr-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/pv{i}.png';bpy.ops.render.render(write_still=True)
import subprocess;subprocess.run(['convert']+[f'/tmp/pv{i}.png' for i in range(len(yaws))]+['+append',sys.argv[2]])
