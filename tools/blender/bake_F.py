"""real light for every stage, worked out by Blender and kept in the stage's own corner colours"""
import json,sys,numpy as np,bpy,math,time,os
from mathutils import Vector
from PIL import Image
from scipy.spatial import cKDTree
ID=sys.argv[1];SPP=int(sys.argv[2]);SRC=f'/home/claude/gd/raw_keep2/{ID}/';DST=f'/tmp/baketmp_';R='/home/claude/gd/game/';g=json.load(open(SRC+'g.json'));b=open(SRC+'g.bin','rb').read();B=bytearray(b);st=g['st'];t0=time.time()
rd=lambda q,t='<f4',w=1:np.frombuffer(b,t,q[1]//4,q[0]).reshape(-1,w).copy()
lin=lambda h:np.array([(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)])
def put(a,t='<f4'):
    a=np.ascontiguousarray(a,t);o=len(B);B.extend(a.tobytes());return[o,a.nbytes]
def split(A,T,L):
    for _ in range(10):
        P=A[:,:3];e=np.stack([np.linalg.norm(P[T[:,k]]-P[T[:,(k+1)%3]],axis=1) for k in range(3)],1);mid=np.stack([(P[T[:,k]]+P[T[:,(k+1)%3]])/2 for k in range(3)],1);near=(mid[...,0]>-45)&(mid[...,0]<150)&(mid[...,2]>-80)&(mid[...,2]<36)&(mid[...,1]<48);s=e>np.where(near,L,13.)
        if not s.any():break
        E=np.stack([np.sort(np.stack([T[:,k],T[:,(k+1)%3]],1),1) for k in range(3)],1);q=E[s];u,inv=np.unique(q,axis=0,return_inverse=True);n=len(A);A=np.concatenate([A,(A[u[:,0]]+A[u[:,1]])/2]);M=np.full(s.shape,-1);M[s]=n+inv.ravel();c=s.sum(1);out=[T[c==0]]
        t=T[c==3];m=M[c==3];out+=[np.stack(x,1) for x in((t[:,0],m[:,0],m[:,2]),(m[:,0],t[:,1],m[:,1]),(m[:,2],m[:,1],t[:,2]),(m[:,0],m[:,1],m[:,2]))]
        for k in range(3):# one long side / two long sides
            j=(c==1)&s[:,k];t=np.roll(T[j],-k,1);m=M[j,k];out+=[np.stack([t[:,0],m,t[:,2]],1),np.stack([m,t[:,1],t[:,2]],1)]
            j=(c==2)&~s[:,k];t=np.roll(T[j],-k,1);m1=M[j][:,(k+1)%3];m2=M[j][:,(k+2)%3];out+=[np.stack([t[:,0],t[:,1],m1],1),np.stack([t[:,0],m1,m2],1),np.stack([m2,m1,t[:,2]],1)]
        T=np.concatenate(out)
    A[:,3:6]/=np.maximum(np.linalg.norm(A[:,3:6],axis=1,keepdims=True),1e-9);return A,T

bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=4
U=lin(st['sky'][1]);U=U/U.max();U=U*.5+.5*np.ones(3)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;bg=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(*U,1)
Ms=[]
for k,m in enumerate(g['ms']):
    M=g['mats'][m['mat']];glow=max(M['e'])>0 or M['op']<1 or M['at']>0 or M.get('tr')
    if m['water'] or glow or (not M['map'] and not m['sh']):continue
    A=np.concatenate([rd(m['p'],w=3),rd(m['n'],w=3),rd(m['u'],w=2),rd(m['c'],w=4)],1).astype(float);T=rd(m['i'],'<i4',3).astype(int);keep=bool(M['map'] and M['vc'])
    if keep:A,T=split(A,T,2. if len(T)<=12 and np.ptp(A[:,1])<1 else 4.4)
    me=bpy.data.meshes.new('m%d'%k);V=np.stack([A[:,0],-A[:,2],A[:,1]],1);me.from_pydata(V.tolist(),[],T[:,::-1].tolist());me.update();me.normals_split_custom_set_from_vertices(np.stack([A[:,3],-A[:,5],A[:,4]],1).tolist())
    at=me.color_attributes.new('B','FLOAT_COLOR','POINT');me.color_attributes.active_color=at;o=bpy.data.objects.new('m%d'%k,me);S.collection.objects.link(o)
    mt=bpy.data.materials.new('x%d'%k);mt.use_nodes=True;bs=mt.node_tree.nodes['Principled BSDF'];im=(np.array(Image.open(R+M['map'][6:]).convert('RGB').resize((8,8))).reshape(-1,3).mean(0)/255)**2.2 if M['map'] else np.array(M['c']).clip(0,.9);im=im*np.clip(A[:,8:11].mean(0),0,1.2);bs.inputs['Base Color'].default_value=(*im.clip(0,.85),1);bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0;me.materials.append(mt)
    if keep:Ms.append([m,A,T,o])
print(ID,'meshes',len(Ms),'verts',sum(len(x[1]) for x in Ms),flush=True)
sl=bpy.data.lights.new('s','SUN');sl.color=lin(st['key'][0]);sl.angle=.02;so=bpy.data.objects.new('s',sl);S.collection.objects.link(so);x,y,z=st['key'][2];so.rotation_euler=Vector((-x,z,-y)).to_track_quat('-Z','Y').to_euler()
fs=[f for f in g['fires'] if -50<f[0]<155 and f[2]>-90];fl=[]
for f in fs:
    l=bpy.data.lights.new('f','POINT');l.color=(1,.5,.2);l.shadow_soft_size=1.;o=bpy.data.objects.new('f',l);o.location=(f[0],-f[2]-1.2,f[1]+1.6);S.collection.objects.link(o);fl.append(l)
def bake(f):
    r=[]
    for *_,o in Ms:
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='DIFFUSE',pass_filter=f,target='VERTEX_COLORS',use_clear=True)
        c=np.zeros(len(o.data.vertices)*4,np.float32);o.data.color_attributes['B'].data.foreach_get('color',c);r.append(c.reshape(-1,4)[:,:3].astype(float))
    return r
def fire(e):
    for l in fl:l.energy=e
bg.inputs[1].default_value=1;sl.energy=0;fire(0);K=bake({'DIRECT','INDIRECT'})
bg.inputs[1].default_value=0;sl.energy=3.2;Q=bake({'INDIRECT'})
sl.energy=0;Fr=None
if fl:fire(1500*min(1,8/len(fl)));Fr=bake({'DIRECT','INDIRECT'})
L_=np.array([.3,.59,.11]);Fs=[]
for j,((m,A,T,o),k,q) in enumerate(zip(Ms,K,Q)):
    ny=A[:,4:5];E0=U*(.5*(1+ny)+.5*(1-ny)*.42);F=(k+q)/E0
    X=np.c_[A[:,:3],A[:,3:6]*6];ux,inv=np.unique(np.round(X,1),axis=0,return_inverse=True);inv=inv.ravel();c=np.bincount(inv)
    mean=lambda v:np.stack([np.bincount(inv,v[:,x])/c for x in range(3)],1)
    G=mean(F);H=mean(Fr[j]) if Fr else 0*G;Fs.append([ux,inv,G,H])
V=np.concatenate([u[(np.abs(u[:,0]-52)<70)&(u[:,2]>-60)&(u[:,1]<40)][:,:0].sum(1)+ (G[(np.abs(u[:,0]-52)<70)&(u[:,2]>-60)&(u[:,1]<40)]@L_) for u,_,G,_ in Fs]);ref=float(np.percentile(V,70));dark=ref<.8;print('ref',round(ref,3),np.percentile(V,[5,25,50,75,95]).round(2))
nv=0;SV=[]
for (m,A,T,o),(ux,inv,G,H) in zip(Ms,Fs):
    G=G/max(ref,.02) if dark else G
    good=(G@L_)>.14
    if good.sum()>16:
        kd=cKDTree(ux[good]);dd,ii=kd.query(ux,k=12);w=np.exp(-(dd/2.)**2)+1e-9;Sx=(G[good][ii]*w[...,None]).sum(1)/w.sum(1,keepdims=True);G=np.where((dd[:,0]<5)[:,None],Sx,G)
    kd=cKDTree(ux);dd,ii=kd.query(ux,k=min(8,len(ux)));w=np.exp(-(dd/1.6)**2)+1e-9;H=(H[ii]*w[...,None]).sum(1)/w.sum(1,keepdims=True) if H.any() else H
    F=G*.45+(G@L_)[:,None]*.55;F=np.clip(F,.32,1.4)**.85+np.minimum(H,.9)*.8;F=np.clip(F,0,1.7);SV.append(np.c_[ux[:,:3],ux[:,3:]/6,F]);F=F[inv];A=A.copy();A[:,8:11]=np.clip(A[:,8:11]*F,0,2.2)
    r=np.round(np.c_[A[:,:3]*500,A[:,3:6]*200,A[:,6:8]*2000,A[:,8:11]*200]).astype(np.int64);_,i,inv=np.unique(r,axis=0,return_index=True,return_inverse=True);A=A[i];T=inv.ravel()[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    m.update(p=put(A[:,:3]),n=put(A[:,3:6]),u=put(A[:,6:8]),c=put(A[:,8:12]),i=put(T.reshape(-1),'<i4'));nv+=len(A)
np.save(f'/home/claude/bl/F_{ID}.npy',np.concatenate(SV).astype('f4'));print(ID,'saved',sum(map(len,SV)),round(time.time()-t0))
