from human import *
from scipy.spatial import cKDTree
import trimesh
from PIL import Image
rng=np.random.default_rng(5)
# ---------- noise ----------
_P=np.random.default_rng(1).random((64,64,64)).astype(np.float32)
def vn(p):
    p=np.asarray(p,float);i=np.floor(p).astype(int);f=p-i;f=f*f*(3-2*f);r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                r=r+w*_P[(i[...,0]+dx)&63,(i[...,1]+dy)&63,(i[...,2]+dz)&63]
    return r*2-1
def fbm(p,o=4):
    r=0;a=.5
    for k in range(o): r=r+a*vn(np.asarray(p)*2**k+k*7.3);a*=.5
    return r
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.
# ---------- bones ----------
BN=['pelvis','spine','chest','neck','head','uaR','faR','haR','uaL','faL','haL','thR','shR','ftR','thL','shL','ftL','tail1','tail2','jaw','wep','off','ht','eL','eR']
BI={n:i for i,n in enumerate(BN)}
def bmap(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''
    n=b.split('.')[0]
    if n in('root','pelvis','spine05'):return 'pelvis'
    if n in('spine04','spine03'):return 'spine'
    if n in('spine02','spine01','breast','clavicle','shoulder01'):return 'chest'
    if n.startswith('neck'):return 'neck'
    if n in('jaw','special04') or n.startswith('tongue') or n in('oris06','oris07','oris02','oris01'):return 'jaw'
    if n.startswith('upperarm'):return 'ua'+s
    if n.startswith('lowerarm'):return 'fa'+s
    if n=='wrist' or n.startswith('finger') or n.startswith('metacarpal'):return 'ha'+s
    if n.startswith('upperleg'):return 'th'+s
    if n.startswith('lowerleg'):return 'sh'+s
    if n=='foot' or n.startswith('toe'):return 'ft'+s
    return 'head'
W0=np.zeros((len(V),len(BN)))
for b,l in WT.items():
    j=BI[bmap(b)]
    for a,w in l:W0[int(a),j]+=w
W0/=np.maximum(W0.sum(1,keepdims=True),1e-6)
def rotm(ax,a):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def fists(v,curl=(68,82,58),only=None):
    v=v.copy();rest=v.copy()
    for s in 'LR':
        pn=np.cross(bone(rest,'metacarpal1.'+s)[1]-joint(rest,SK['bones']['wrist.'+s]['head']),bone(rest,'metacarpal4.'+s)[1]-joint(rest,SK['bones']['wrist.'+s]['head']))
        T={}
        for k in range(1,6):
            R=np.eye(3);t=np.zeros(3)
            for j in(1,2,3):
                b=f'finger{k}-{j}.{s}';h,e=bone(rest,b);d=e-h
                ax=np.cross(pn,d)*(1 if s=='L' else -1)
                if k==1: # thumb folds across the fingers
                    idx=bone(rest,'finger3-2.'+s)[0];ax=np.cross(d,idx-h);a=(16,34,42)[j-1]
                else:a=curl[j-1]
                h2=R@h+t;Rn=R@rotm(ax,np.radians(a));t=h2-Rn@h;R=Rn;T[b]=(R.copy(),t.copy())
        W=np.zeros(len(v));acc=np.zeros_like(v)
        for b,(R,t) in T.items():
            for a,w in WT[b]:a=int(a);acc[a]+=w*(R@rest[a]+t);W[a]+=w
        m=W>0;v[m]=acc[m]+rest[m]*(1-np.minimum(W[m],1))[:,None]
    return v
# ---------- meshes ----------
def nrm(v,t):
    n=np.zeros_like(v);a=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for k in range(3):np.add.at(n,t[:,k],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def tri(q):return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def sub(v,q,att):
    """one Catmull-Clark step; att is carried linearly"""
    n=len(v);fp=v[q].mean(1);fa=att[q].mean(1)
    e=np.sort(np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2),1);u,inv,cnt=np.unique(e,axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(-1)
    fi=np.repeat(np.arange(len(q)),4);sf=np.zeros((len(u),3));np.add.at(sf,inv,fp[fi])
    mid=v[u].mean(1);b=cnt==1;ep=np.where(b[:,None],mid,(mid*2+sf/np.maximum(cnt,1)[:,None]*2)/4);ea=att[u].mean(1)
    F=np.zeros((n,3));fc=np.zeros(n);np.add.at(F,q.reshape(-1),np.repeat(fp,4,0));np.add.at(fc,q.reshape(-1),1)
    E=np.zeros((n,3));ec=np.zeros(n)
    for k in(0,1):np.add.at(E,u[:,k],mid);np.add.at(ec,u[:,k],1)
    B=np.zeros((n,3));bc=np.zeros(n)
    for k in(0,1):np.add.at(B,u[b][:,k],mid[b]);np.add.at(bc,u[b][:,k],1)
    fc=np.maximum(fc,1);ec=np.maximum(ec,1)
    nv=(F/fc[:,None]+2*E/ec[:,None]+(fc-3)[:,None]*v)/fc[:,None]
    nv=np.where((bc>0)[:,None],(B/np.maximum(bc,1)[:,None]+v)/2,nv)
    I=n+inv.reshape(-1,4);J=n+len(u)+np.arange(len(q))
    nq=np.concatenate([np.stack([q[:,k],I[:,k],J,I[:,(k-1)%4]],1) for k in range(4)])
    return np.concatenate([nv,ep,fp]),nq,np.concatenate([att,ea,fa])
def compact(v,f,*a):
    u,i=np.unique(f,return_inverse=True);return(v[u],i.reshape(f.shape))+tuple(x[u] for x in a)
MAT=dict(skin=0,wool=1,linen=2,leather=3,metal=4,scale=5,silk=6,wood=7)
def smoothedge(v,t,it=6):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);n=len(v);k=e[:,0].astype(np.int64)*n+e[:,1];r=e[:,1].astype(np.int64)*n+e[:,0];b=e[~np.isin(k,r)]
    if not len(b):return v,b
    v=v.copy();c=np.zeros(n)
    for j in(0,1):np.add.at(c,b[:,j],1)
    m=c==2
    for _ in range(it):
        s=np.zeros_like(v);np.add.at(s,b[:,0],v[b[:,1]]);np.add.at(s,b[:,1],v[b[:,0]]);v[m]=v[m]*.4+.6*s[m]/2
    return v,b
class Out:
    def __init__(s):s.p=[];s.n=0
    def add(s,v,t,col,mat,rough,metal,W,N=None,cl=0):
        k=len(v);c=np.broadcast_to(np.asarray(col,float),(k,3));W=np.asarray(W,float)
        if W.ndim==1:W=np.broadcast_to(W,(k,len(BN)))
        m=np.broadcast_to(np.array([rough*255,metal*255,MAT[mat]*32],float),(k,3))
        s.p.append(dict(v=v,t=t+s.n,c=c,m=m,W=W,N=nrm(v,t) if N is None else N,k=np.full(k,cl,'u1')));s.n+=k
    def get(s):return{k:np.concatenate([p[k] for p in s.p]) for k in s.p[0]}
def rigid(b):w=np.zeros(len(BN));w[BI[b]]=1;return w
def grid(nu,nv,cu=False):
    i,j=np.meshgrid(np.arange(nu if cu else nu-1),np.arange(nv-1),indexing='ij');a=i*nv+j;b=((i+1)%nu)*nv+j
    return np.stack([a,b,b+1,a+1],-1).reshape(-1,4)
def lathe(pr,seg=32,sx=1,sz=1,f=None):
    pr=np.array(pr,float);th=np.arange(seg)/seg*2*np.pi;r=pr[:,0];y=pr[:,1]
    v=np.stack([np.outer(np.sin(th),r)*sx,np.broadcast_to(y,(seg,len(y))),np.outer(np.cos(th),r)*sz],-1)
    if f:v=f(v,th[:,None],r[None],y[None])
    return v.reshape(-1,3),tri(grid(seg,len(pr),True))
def tube(P,R,seg=8,flat=1):
    P=np.array(P,float);R=np.broadcast_to(np.asarray(R,float),(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    up=np.array([0,0,1.]) if abs(T[0][2])<.8 else np.array([1.,0,0]);A=np.cross(T,up);A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-9;B=np.cross(T,A);th=np.arange(seg)/seg*2*np.pi
    v=P[None]+(np.cos(th)[:,None,None]*A[None]*flat+np.sin(th)[:,None,None]*B[None])*R[None,:,None];v=v.reshape(-1,3);q=tri(grid(seg,len(P),True))[:,::-1]
    k=len(v);v=np.concatenate([v,P[:1],P[-1:]]);n=len(P)
    c=[[k,((i+1)%seg)*n,i*n] for i in range(seg)]+[[k+1,i*n+n-1,((i+1)%seg)*n+n-1] for i in range(seg)]
    q=np.concatenate([q,np.array(c)[:,::-1]]);return v,orient(v,q)
def ball(c,r,seg=16,rings=10):
    a=np.linspace(0,np.pi,rings);r=np.broadcast_to(np.asarray(r,float),(3,));v,t=lathe(np.stack([np.sin(a),-np.cos(a)],1),seg);return v*r+np.array(c),t
def box(c,s,bev=.12):
    m=trimesh.creation.box(extents=np.array(s,float)).subdivide().subdivide();v=np.array(m.vertices);h=np.array(s)/2;b=min(s)*bev;q=np.clip(v,-(h-b),h-b);d=v-q;l=np.linalg.norm(d,axis=1,keepdims=True);v=q+np.where(l>0,d/np.maximum(l,1e-9)*b,0);return v+np.array(c),np.array(m.faces)
def blade(L,w,th=.07,bend=0,y0=.45,tip=.18,n=26):
    y=np.linspace(0,1,n);W=w*np.where(y>1-tip,np.sqrt(np.clip((1-y)/tip,0,1)),1)*(1-.18*y);X=bend*y**2
    s=np.stack([np.stack([X+W,y*0+y0+y*L,y*0],1),np.stack([X+W*.12,y0+y*L,y*0+th],1),np.stack([X-W*.12,y0+y*L,y*0+th],1),np.stack([X-W,y0+y*L,y*0],1),np.stack([X-W*.12,y0+y*L,y*0-th],1),np.stack([X+W*.12,y0+y*L,y*0-th],1)])
    v=s.reshape(-1,3);q=grid(6,n,True);# flat shaded
    f=tri(q)[:,::-1];return v[f].reshape(-1,3),np.arange(len(f)*3).reshape(-1,3)
def orient(v,t):
    m=trimesh.Trimesh(v,t,process=False);return (t if m.volume>0 else t[:,::-1])
