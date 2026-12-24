"""real fighters, made light enough to march in rows"""
import json,struct,numpy as np,fast_simplification as fs
from PIL import Image
from scipy.spatial import cKDTree
from rig import *
BONES=json.load(open('/home/claude/sup/bones.json'))
G='/home/claude/gd/'
TURN=np.array([[0,0,1.],[0,1,0],[-1,0,0]])  # fighters face +z, Super models face +x
def raw(i):
    b=open(G+f'raw/{i}.bin','rb').read();n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);ix=h['ix'];return h,lambda k,t='<f4',w=1:np.frombuffer(b,t,ix[k][1]//4,4+n+ix[k][0]).reshape(-1,w)
def lean(v,f,A,tris):
    """fewer triangles; every corner takes colors and joints from the closest old corner"""
    q,ix,inv=np.unique(np.round(v,3),axis=0,return_index=True,return_inverse=True);g=inv.ravel()[f];g=g[(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2])]
    if len(g)>tris:p,t=fs.simplify(q.astype(np.float32),g.astype(np.int32),target_count=int(tris),agg=5)
    else:p,t=q,g
    n=np.zeros_like(p,float);c=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);[np.add.at(n,t[:,i],c) for i in range(3)];n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    k=cKDTree(np.c_[v,A['n']*.12]).query(np.c_[p,n*.12])[1];return p,t,n,{a:b[k] for a,b in A.items()}
def person(i,skin=3600,cloth=7500,drop=(),tint=None,cap=None,near=1.):
    h,g=raw(i);out=[]
    def jw(b,w):W=np.zeros((len(b),27));[np.add.at(W,(np.arange(len(b)),b[:,k]),w[:,k]) for k in range(4)];return W/W.sum(1)[:,None]
    im=np.asarray(Image.open(G+f'game/skins/{i}.jpg').convert('RGB') if __import__('os').path.exists(G+f'game/skins/{i}.jpg') else Image.open(__import__('glob').glob(G+f'game/skins/{i}*')[0]).convert('RGB'))/255.
    P=g('sp',w=3);u=g('su',w=2);H,W_=im.shape[:2];c=im[np.clip(((1-u[:,1])*H).astype(int),0,H-1),np.clip((u[:,0]*W_).astype(int),0,W_-1)]**2.2;W=jw(g('sb','<i4',4),g('sw',w=4));f=g('si','<u4',3).astype(int);hd=(W[:,[3,4,19,23,24]].sum(1)>.5);A=dict(n=g('sn',w=3),c=c,ao=g('sc',w=4)[:,0],W=W,m=np.tile([.5,0,0,0.],(len(P),1)))
    e=h['e'];MO=json.load(open('/tmp/mouth.json')).get(i,[e[1]-.72,e[2]+.33]);bx=(np.abs(P[:,0])<.62)&(np.abs(P[:,1]-MO[0])<.5)&(P[:,2]<MO[1]-.1)&(P[:,2]>e[2]-2.2)&hd;an=np.arctan2(P[:,0],P[:,2]-(e[2]-1.2));rr=np.hypot(P[:,0],P[:,2]-(e[2]-1.2));q=np.where(bx)[0]
    if len(q):
        T=cKDTree(np.c_[an[hd],P[hd,1]]);R_=rr[hd];nb=T.query_ball_point(np.c_[an[q],P[q,1]],.06);inn=np.zeros(len(P),bool);inn[q]=[R_[k].max()>rr[a]+.13 if len(k) else False for a,k in zip(q,nb)];f=f[~inn[f].any(1)]
    for part,t in((hd,skin*.55),(~hd,skin*.45)):
        k=f[part[f].sum(1)>1];
        if len(k):us,ix=np.unique(k,return_inverse=True);out.append(lean(P[us],ix.reshape(-1,3),{a:b[us] for a,b in A.items()},t))
    if cap is not None:
        e=h['e'];k=(P[:,1]>e[1]+.42)|((P[:,2]<e[2]-1.25)&(P[:,1]>e[1]-.7));k&=W[:,4]>.8;fk=f[k[f].all(1)];us,ix=np.unique(fk,return_inverse=True);p,t,n,a=lean(P[us],ix.reshape(-1,3),{x:b[us] for x,b in A.items()},500);a['c']=np.asarray(cap)*(.7+.6*noise(p,9.))[:,None];a['m'][:,0]=.6;out.append((p+n*.16,t,n,a))
    P=g('cp',w=3);uv=g('cu',w=2);c=np.clip(g('cc',w=4)[:,:3],0,1)**2.2;c2=np.round(g('c2',w=2));W=jw(g('cb','<i4',4),g('cw',w=4));f=g('ci','<u4',3).astype(int);keep=~(W[:,list(drop)].sum(1)>.5) if drop else np.ones(len(P),bool)
    fl=c2[:,1]
    if h.get('pt') and fl.max()>0:
        pm=np.asarray(Image.open(G+f'game/pats/{i}.webp').convert('RGBA'))/255.
        for b in range(1,int(fl.max())+1):
            k=fl==b;y0,y1,v0,v1=h['pt'][b-1];x=(np.arctan2(P[k,0],P[k,2])/2/np.pi+.5)%1;y=(v0+(y1-P[k,1])*(v1-v0)/(y1-y0))%1;q=pm[np.minimum((y*pm.shape[0]).astype(int),pm.shape[0]-1),np.minimum((x*pm.shape[1]).astype(int),pm.shape[1]-1)];c[k]=q[:,:3]**2.2
    if tint is not None:c=tint(P,c,W)
    f=f[keep[f].all(1)];us,ix=np.unique(f,return_inverse=True);A=dict(n=g('cn',w=3),c=c,ao=g('cc',w=4)[:,3],W=W,m=np.c_[uv[:,0],uv[:,1],np.zeros((len(P),2))]);wp=W[:,[20,21]].sum(1)>.5
    ix=ix.reshape(-1,3);A={a:b[us] for a,b in A.items()};p=P[us];w=wp[us];big=w[ix].any(1)
    if big.any():k=ix[big];uu,iy=np.unique(k,return_inverse=True);out.append(lean(p[uu],iy.reshape(-1,3),{a:b[uu] for a,b in A.items()},900))
    k=ix[~big];uu,iy=np.unique(k,return_inverse=True);out.append(lean(p[uu],iy.reshape(-1,3),{a:b[uu] for a,b in A.items()},cloth));return h,out
def frames(name,off=(0,0,0),yaw=0.,b0=0):
    """joint matrices turned to face +x. rest pose stays as the model was built"""
    F=np.array(BONES[name]).reshape(-1,27,3,4);R=ry(yaw)@TURN;o=F.copy();o[...,:3]=np.einsum('ij,fbjk->fbik',R,F[...,:3]);o[...,3]=np.einsum('ij,fbj->fbi',R,F[...,3])+np.asarray(off,float);return o
def put(fig,parts,b0=0,fr=None,bone=None,tint=None,scale=1.):
    """b0: first joint of this person in the figure. with bone: freeze in frame fr[0] and ride on that one joint"""
    for p,f,n,a in parts:
        c=a['c'] if tint is None else tint(a['c'],p)
        if bone is not None:
            q,m=posed(p,n,a['W'],fr[0]);W=np.zeros((len(p),fig.nb));W[:,bone]=1;fig.add(q*scale,f,m/(np.linalg.norm(m,axis=1)[:,None]+1e-6),c,a['ao'],a['m'],W)
        else:W=np.zeros((len(p),fig.nb));W[:,b0:b0+27]=a['W'];fig.add(p,f,n,c,a['ao'],a['m'],W)
if __name__=='__main__':
    from beasts import sheet,OUT
    for nm,i in(('legion','caes'),('phalanx','alex'),('guard','aman')):
        h,p=person(i);fig=Fig(27);put(fig,p);fr=frames(nm);fr[...,1,3]-=h['floor']*0;R=fig.save(f'/tmp/{nm}.sup',fr);sheet.w,sheet.h,sheet.cx=22,22,0;sheet(f'/tmp/p_{nm}.png',R,(0,4,8,12))
