"""soft shapes -> smooth skinned mesh. x forward, y up, z to the side, in meters"""
import numpy as np,ctypes,fast_simplification as fs
from skimage.measure import marching_cubes
L=ctypes.CDLL('/home/claude/sup/sdf.so');F=np.ctypeslib.ndpointer(np.float32,flags='C');L.grid.argtypes=[F,ctypes.c_int,F,ctypes.c_float]+[ctypes.c_int]*3+[F];L.pts.argtypes=L.near_.argtypes=[F,ctypes.c_int,F,ctypes.c_int,F]
class Clay:
    def __init__(s):s.p=[];s.b=[];s.c=[]
    def add(s,a,b,ra,rb=None,sz=1.,k=.05,bone=0,col=0,cut=0,mirror=False):
        rb=ra if rb is None else rb;a=tuple(a)+(0,)*(3-len(a));b=tuple(b)+(0,)*(3-len(b))
        s.p.append([*a,*b,ra,rb,sz,k,cut]);s.b.append(bone);s.c.append(col)
        if mirror:s.p.append([a[0],a[1],-a[2],b[0],b[1],-b[2],ra,rb,sz,k,cut]);s.b.append(mirror if mirror is not True else bone);s.c.append(col)
    def mesh(s,step=.012,tris=9000,pad=.05,floor=None):
        P=np.array(s.p,np.float32);lo=np.minimum(P[:,:3],P[:,3:6]).min(0)-P[:,6:8].max()-pad;hi=np.maximum(P[:,:3],P[:,3:6]).max(0)+P[:,6:8].max()+pad
        n=np.ceil((hi-lo)/step).astype(int);g=np.empty(int(n.prod()),np.float32);L.grid(P,len(P),lo.astype(np.float32),step,*map(int,n),g);g=g.reshape(n)
        if floor is not None:y=lo[1]+np.arange(n[1])*step;g=np.maximum(g,(floor-y)[None,:,None])
        g[[0,-1]]=1;g[:,[0,-1]]=1;g[:,:,[0,-1]]=1
        v,f,_,_=marching_cubes(g,0.);v=v*step+lo;v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=4) if len(f)>tris else(v,f)
        v=np.ascontiguousarray(v,np.float32);return v,f,*s.attr(v,P)
    def attr(s,v,P=None):
        P=np.array(s.p,np.float32) if P is None else P;q=np.empty(len(v),np.float32)
        def d(x):r=np.empty(len(x),np.float32);L.pts(P,len(P),np.ascontiguousarray(x,np.float32),len(x),r);return r
        e=.004;N=np.stack([d(v+np.eye(3,dtype=np.float32)[i]*e)-d(v-np.eye(3,dtype=np.float32)[i]*e) for i in range(3)],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        ao=np.ones(len(v))
        for t,w in((.03,.9),(.07,.6),(.14,.35),(.28,.18)):ao-=w*np.clip(t-d(v+N*t),0,t)/t*.5
        D=np.empty((len(v),len(P)),np.float32);L.near_(P,len(P),v,len(v),D);cut=P[:,10]>.5;D[:,cut]=9;W=np.exp(-np.maximum(D,0)/.02)*1.;nb=max(s.b)+1;B=np.zeros((len(v),nb))
        for i,b in enumerate(s.b):B[:,b]=np.maximum(B[:,b],W[:,i])
        D2=D.copy();P2=np.array(s.p,np.float32);D2[:]=D
        c=np.array(s.c)[D.argmin(1)]
        return N,np.clip(ao,.15,1),B,c
