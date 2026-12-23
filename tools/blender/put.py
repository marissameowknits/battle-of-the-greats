import pickle,json,numpy as np
SRC='/home/claude/gd/raw_keep2/arena/';DST='/home/claude/gd/raw_a/arena/';g=json.load(open(SRC+'g.json'));B=bytearray(open(SRC+'g.bin','rb').read());Ms,K,Q=pickle.load(open('bake.pkl','rb'))
def put(a,t='<f4'):
    a=np.ascontiguousarray(a,t);o=len(B);B.extend(a.tobytes());return[o,a.nbytes]
sand=Ms[0][0];far=(np.abs(sand[:,0]-52)<20)&(np.abs(sand[:,2])<8);print('sand sky',K[0][far].mean(0),'bounce',Q[0][far].mean(0));U=np.array([.62,.76,1.])
for m,(A,T),k,q in zip(g['ms'],Ms,K,Q):
    ny=A[:,4:5];E0=U*(.5*(1+ny)+.5*(1-ny)*.42);E=(k+q*1.0);F=E/E0
    # same spot, same direction: same light
    key=np.round(np.c_[A[:,:3]*20,A[:,3:6]*4]).astype(np.int64);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();s=np.zeros((inv.max()+1,3));c=np.bincount(inv);[np.add.at(s[:,x],inv,F[:,x]) for x in range(3)];F=(s/c[:,None])[inv]
    # corners hidden where two blocks touch get the light of the open surface beside them, then a light smoothing
    from scipy.spatial import cKDTree
    X=np.c_[A[:,:3],A[:,3:6]*6];ux,ui,uv=np.unique(np.round(X,2),axis=0,return_index=True,return_inverse=True);uv=uv.ravel();G=F[ui];good=(G@[.3,.59,.11])>.2;kd=cKDTree(ux[good]);Gg=G[good]
    dd,ii=kd.query(ux,k=min(16,good.sum()));w=np.exp(-(dd/2.2)**2)+1e-9;S=(Gg[ii]*w[...,None]).sum(1)/w.sum(1,keepdims=True);near=dd[:,0]<6;F=np.where(near[:,None],S,G)[uv]
    lum=F@[.3,.59,.11];print(m['mat'],np.percentile(lum,[2,25,50,75,98]).round(2),F.mean(0).round(2))
    F=F*.45+(F@np.array([.3,.59,.11]))[:,None]*.55;F=np.clip(F,.3,1.5)**.85;A=A.copy();A[:,8:11]=np.clip(A[:,8:11]*F,0,2)
    r=np.round(np.c_[A[:,:3]*500,A[:,3:6]*200,A[:,6:8]*2000,A[:,8:11]*200]).astype(np.int64);_,i,inv=np.unique(r,axis=0,return_index=True,return_inverse=True);A=A[i];T=inv.ravel()[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    m.update(p=put(A[:,:3]),n=put(A[:,3:6]),u=put(A[:,6:8]),c=put(A[:,8:12]),i=put(T.reshape(-1),'<i4'));print('   ',len(A),len(T))
open(DST+'g.bin','wb').write(bytes(B));json.dump(g,open(DST+'g.json','w'))
