"""baked light -> small grid the website can read"""
import numpy as np,sys,struct,zlib,base64,os
C=3.;OUT='/home/claude/clash-of-centuries/a/'
for i in sys.argv[1:]:
    a=np.load(f'/home/claude/bl/F_{i}.npy').astype(float);p,n,f=a[:,:3],a[:,3:6],a[:,6:9];d=np.abs(n).argmax(1)*2+(n[np.arange(len(n)),np.abs(n).argmax(1)]<0)
    c=np.round(p/C).astype(int).clip(-255,255);k=np.c_[c,d];u,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();m=np.bincount(inv);F=np.stack([np.bincount(inv,f[:,x])/m for x in range(3)],1)
    N=len(u);b=struct.pack('<I',N)+b''.join((u[:,x]+256).astype('<u2').tobytes() for x in range(3))+u[:,3].astype('u1').tobytes()+np.round(F.clip(0,1.7)/1.7*255).astype('u1').T.tobytes()
    z=base64.b64encode(zlib.compress(b,9));open(OUT+f'l_{i}.txt','wb').write(z);print(i,N,round(len(z)/1e3),'KB',F.mean(0).round(2))
