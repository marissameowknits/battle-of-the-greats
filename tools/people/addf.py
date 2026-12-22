"""brings newly built people into the app: arrays, tangents, skin pictures"""
import sys,struct,json,numpy as np,conv_f,shutil,os
from PIL import Image
G='game/skins/'
def tang(i):
    b=open(f'raw/{i}.bin','rb').read();n=struct.unpack('<I',b[:4])[0];ix=json.loads(b[4:4+n])['ix'];g=lambda k,t,w:np.frombuffer(b,t,ix[k][1]//4,4+n+ix[k][0]).reshape(-1,w)
    P,N,U,I=g('sp','<f4',3).astype(float),g('sn','<f4',3).astype(float),g('su','<f4',2).astype(float),g('si','<i4',3)
    a,b_,c=[P[I[:,k]] for k in range(3)];u,v,w=[U[I[:,k]] for k in range(3)];e,f=b_-a,c-a;s,t=v-u,w-u;d=s[:,0]*t[:,1]-t[:,0]*s[:,1];r=1/np.where(np.abs(d)<1e-12,1e-12,d)
    T=(e*t[:,1:]-f*s[:,1:])*r[:,None];B=(f*s[:,:1]-e*t[:,:1])*r[:,None];ar=np.linalg.norm(np.cross(e,f),axis=1)[:,None]
    nz=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9);T=nz(T)*ar;B=nz(B)*ar;A=np.zeros_like(P);C=np.zeros_like(P)
    for k in range(3):np.add.at(A,I[:,k],T);np.add.at(C,I[:,k],B)
    A=nz(A-N*(A*N).sum(1)[:,None]);h=np.where((np.cross(N,A)*C).sum(1)<0,-1,1);return np.concatenate([A,h[:,None]],1).astype('<f4')
if __name__=='__main__':
    t=tang('cleo');o=np.fromfile('raw_t/cleo.bin','<f4').reshape(-1,4);print('direction match',round(float((t[:,:3]*o[:,:3]).sum(1).mean()),3),'sign match',round(float((t[:,3]*o[:,3]).mean()),3));sg=np.sign((t[:,3]*o[:,3]).mean())
    for i in sys.argv[1:]:
        print(i,conv_f.conv(i));t=tang(i);t[:,3]*=sg;t.tofile(f'raw_t/{i}.bin');Z=1024 if i[:3]=='unf' else 2048
        for q in('','_n'):
            im=Image.open(f'/home/claude/g/out/{i}{"n" if q else ""}_2.jpg').convert('RGB').resize((Z,Z));a=np.array(im)
            if q:a[...,1]=255-a[...,1]
            Image.fromarray(a).save(G+i+q+'.jpg',quality=92);s=open(G+'cleo'+q+'.jpg.import').read()
            open(G+i+q+'.jpg.import','w').write('[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=1\ncompress/normal_map=2\nmipmaps/generate=true\nroughness/mode=0\ndetect_3d/compress_to=0\nprocess/fix_alpha_border=true\n')
