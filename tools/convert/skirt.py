"""long clothes: drop the inner lining, and let cloth between the legs share both legs' movement"""
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc
LEG=[11,12,13,14,15,16]
def fix(P,N,I,bo,w):
    _,inv=np.unique(np.round(P/.004).astype(np.int64),axis=0,return_inverse=True);inv=inv.ravel();m=inv.max()+1;e=inv[np.concatenate([I[:,:2],I[:,1:],I[:,[2,0]]])]
    A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)).tocsr();A=((A+A.T)>0).astype(np.float64);k,l=cc(A,directed=False);L=l[inv];cnt=np.bincount(L)
    D=np.zeros((len(P),25));[np.add.at(D,(np.arange(len(P)),bo[:,i]),w[:,i]) for i in range(4)]
    drop=np.zeros(len(P),bool);both=[]
    for c in range(k):
        q=L==c
        if cnt[c]>300 and D[q][:,11:14].sum(1).mean()>.08 and D[q][:,14:17].sum(1).mean()>.08:both.append(c)
    gone=set()
    for i,a in enumerate(both):
        for c in both[i+1:]:
            if a in gone or c in gone or cnt[a]!=cnt[c]:continue
            x,y=np.nonzero(L==a)[0],np.nonzero(L==c)[0];v=P[y]-P[x]
            if np.linalg.norm(v,axis=1).mean()>.35:continue
            s=(v*N[x]).sum(1).mean();s2=(v*N[y]).sum(1).mean();inner=c if s<0 else a;gone.add(inner);drop|=L==inner
    # smooth the weights of what hangs across both legs
    M=np.zeros((m,25));C=np.bincount(inv,minlength=m);np.add.at(M,inv,D);M/=C[:,None];act=np.isin(l,[c for c in both if c not in gone]);W=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(40):
        S=.4*M+.6*(W@M);M=np.where(act[:,None],S,M)
    D2=M[inv];q=act[inv];o=np.argsort(-D2,1)[:,:4];v=np.take_along_axis(D2,o,1);v/=v.sum(1,keepdims=True);bo=bo.copy();w=w.copy();bo[q]=o[q];w[q]=v[q]
    keep=~drop[I].any(1);used=np.zeros(len(P),bool);used[I[keep]]=True;mp=np.cumsum(used)-1
    return used,mp[I[keep]],bo,w,int(drop.sum())
