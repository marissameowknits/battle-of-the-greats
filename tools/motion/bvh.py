import numpy as np,re
from scipy.spatial.transform import Rotation as Ro
def load(q,hz=60):
    L=open(f'/home/claude/mc/bvh/{q}.bvh').read().split('MOTION');nm=[];par=[];off=[];ch=[];st=[];end=0
    for l in L[0].split('\n'):
        w=l.split()
        if not w:continue
        if w[0] in('ROOT','JOINT'):nm.append(w[1]);par.append(st[-1] if st else -1);cur=len(nm)-1
        elif w[0]=='End':end=1
        elif w[0]=='{':st.append(cur if not end else -9)
        elif w[0]=='}':
            z=st.pop()
            if z==-9:end=0
        elif w[0]=='OFFSET' and not end:off.append([float(x) for x in w[1:4]])
        elif w[0]=='CHANNELS':ch.append(w[2:])
    m=L[1].strip().split('\n');dt=float(m[1].split()[-1]);D=np.array([[float(x) for x in l.split()] for l in m[2:]]);n=len(D);R=[None]*len(nm);P=[None]*len(nm);c=0
    for i in range(len(nm)):
        k=ch[i];a=D[:,c:c+len(k)];c+=len(k);pos=np.array(off[i])[None].repeat(n,0);j=0
        if len(k)==6:pos=a[:,:3];j=3
        r=Ro.from_euler(''.join(x[0] for x in k[j:]).upper(),a[:,j:],degrees=True)
        if par[i]<0:R[i]=r;P[i]=pos
        else:R[i]=R[par[i]]*r;P[i]=P[par[i]]+R[par[i]].apply(pos)
    s=max(1,round(1/dt/hz));ix=np.arange(0,n,s);X={k:P[i][ix] for i,k in enumerate(nm)};O={k:R[i][ix] for i,k in enumerate(nm)}
    leg=np.linalg.norm(np.array(off[nm.index('LeftLeg')]))+np.linalg.norm(np.array(off[nm.index('LeftFoot')]))
    for k in X:X[k]=X[k]/leg
    fl=np.percentile(np.minimum(X['LeftToeBase'][:,1],X['RightToeBase'][:,1]),5)
    for k in X:X[k][:,1]-=fl
    return X,O,1/(dt*s)
def yawof(X):
    a=X['LeftUpLeg']-X['RightUpLeg']+.6*(X['LeftArm']-X['RightArm']);return np.arctan2(-a[:,2],a[:,0])# forward=(sin,cos)
