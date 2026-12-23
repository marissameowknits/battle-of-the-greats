"""fighters -> game/fighters/<id>.fig : arrays stored as lossless WebP pictures, unpacked by engine code"""
import json,struct,io,os,sys,glob,numpy as np,skirt,expr,conv_f
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
OUT='game/fighters/'
def webp(b):# b: uint8 (n,4k)
    b=np.ascontiguousarray(b).reshape(len(b),-1);k=b.shape[1]//4;n=len(b);w=max(1,(2048//k))*k;px=b.reshape(-1,4);h=-(-len(px)//w);a=np.zeros((h*w,4),np.uint8);a[:len(px)]=px
    f=io.BytesIO();Image.fromarray(a.reshape(h,w,4),'RGBA').save(f,'WEBP',lossless=True,quality=70,method=4,exact=True);return f.getvalue()
def u16(a,lo,sp):return np.round((a-lo)/sp*65535).clip(0,65535).astype('<u2')
def strands(hh,h,P,w,cp,cb,cw):
    """how loose each bit of hair is: the length of strand hanging free above it, plus a number that sets each strand apart"""
    ey,ez=h['e'][1],h['e'][2];L=np.zeros(len(P));rnd=np.zeros(len(P));rg=np.random.default_rng(7);o=0
    m=(np.where(np.isin(cb,(1,2)),cw,0).sum(1)>.9)&(np.abs(cp[:,0])<1.2);z=cp[m][:,2];top=h['j']['uaR'][1]+.75
    zb,zf=(np.percentile(z,4),np.percentile(z,96)) if m.sum()>50 else(-1.2,1.1);zb=max(zb,-1.9);E=[top,float((zb+zf)/2),1.55,float((zf-zb)/2*.95)]
    for q in hh['hair']:
        n,s=q['n'],q['s'];c=n*s*2;p=P[o:o+c].reshape(n,s,2,3).mean(2);t=w[o:o+c,1].reshape(n,s,2)[:,:,0]
        if not q['brow']:
            be=(p[:,0,2]>ez-.75)&(p[:,0,1]<ey-.55);a=np.clip((ey+.1-p[...,1])/.9,0,1);t=np.maximum(t,a*a*(3-2*a));t=np.where(be[:,None],np.clip((ey-1.-p[...,1])/.6,0,1)*.55,t)
            d=np.linalg.norm(np.diff(p,axis=1),axis=2);l=np.concatenate([np.zeros((n,1)),np.cumsum(d*(t[:,1:]+t[:,:-1])/2,1)],1);l[l<.02]=0
            L[o:o+c]=np.repeat(l.reshape(-1),2);rnd[o:o+c]=np.repeat(rg.random(n),s*2)
        o+=c
    qx,qz=P[:,0]/E[2],(P[:,2]-E[1])/E[3];u=np.clip((P[:,1]-(top-1))/1,0,1);ok=(qx*qx+qz*qz>=(1-u*u))
    return np.stack([L/12,rnd],1),ok.astype(np.uint8),[float(np.percentile(L[L>0],99.5)) if (L>0).any() else 0.]+E
def one(i):
    b=open(f'raw/{i}.bin','rb').read();n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);ix=h['ix']
    g=lambda k,t='<f4',w=1:np.frombuffer(b,t,ix[k][1]//4,4+n+ix[k][0]).reshape(-1,w)
    tg=np.fromfile(f'raw_t/{i}.bin','<f4').reshape(-1,4);B=[];M={}
    def put(k,a):q=webp(a);M[k]=[len(a),len(q)];B.append(q)
    P=np.concatenate([g(s+'p',w=3) for s in'sch']);lo=P.min(0)-.01;sp=float((P.max(0)-lo).max()+.01)
    used,ci,cbo,cw,nd=skirt.fix(g('cp',w=3),g('cn',w=3),g('ci','<i4',3),g('cb','<i4',4),g('cw',w=4));g0=g
    def g(k,t='<f4',w=1):
        if k=='ci':return ci.astype(np.uint32)
        if k=='cb':return cbo.astype(np.int32)[used]
        if k=='cw':return cw.astype(np.float32)[used]
        a=g0(k,t,w);return a[used] if k in('cp','cn','cu','cc','c2') else a
    s8=lambda a:np.round(a.clip(-1,1)*127).astype(np.int8).view(np.uint8);u8=lambda a:np.round(a.clip(0,1)*255).astype(np.uint8);z=lambda a,k:np.concatenate([a,np.zeros((len(a),k),a.dtype)],1)
    # eyebrows ride on two bones of their own, moved by the same amount as the skin under them
    hh,_=conv_f.load(i);hb=g0('hb','<i4',4).copy();hw=g0('hw',w=4).copy();hp=g0('hp',w=3);o=0;bv=np.zeros(len(hp),bool)
    for q in hh['hair']:
        c_=q['n']*q['s']*2
        if q['brow']:bv[o:o+c_]=1
        o+=c_
    assert o==len(hp),(i,o,len(hp))
    X,_=expr.shapes(g('su',w=2));sp_=g('sp',w=3);BC=[];BW=[[0,0,0]]*8
    if bv.any():
        hb[bv]=0;hb[bv,0]=np.where(hp[bv,0]>0,25,26);hw[bv]=[1,0,0,0]
        BC=[hp[bv&(hp[:,0]>0)].mean(0).tolist(),hp[bv&(hp[:,0]<=0)].mean(0).tolist()]
        from scipy.spatial import cKDTree
        k=np.unique(cKDTree(sp_).query(hp[bv])[1]);ax=np.abs(sp_[k,0])-abs(BC[0][0]);A=np.stack([ax*0+1,ax],1)
        BW=[[float(v) for v in(*np.linalg.lstsq(A,X[k,m,1],rcond=None)[0],X[k,m,2].mean())] for m in range(8)]
    H2,OK,HI=strands(hh,h,g0('hp',w=3),g0('hw',w=4),g0('cp',w=3),g0('cb','<i4',4),g0('cw',w=4))
    k=~bv;hb[k]=0;hb[k,0]=4;hw[k]=[1,0,0,0];h2=np.concatenate([u8(H2),u8(H2)],1);put('h2',h2)
    for s in'sch':
        p=z(u16(g(s+'p',w=3),lo,sp),1);put(s+'p',p.view(np.uint8).reshape(len(p),8));put(s+'n',z(s8(g(s+'n',w=3)),1))
        uv=u16(g(s+'u',w=2),0,1);c=u8(g(s+'c',w=4))
        if s=='h':c[:,3]=OK*255
        put(s+'u',uv.view(np.uint8).reshape(len(uv),4));put(s+'c',c)
        bo=(hb if s=='h' else g(s+'b','<i4',4)).copy();put(s+'b',bo.view(np.uint8).reshape(len(bo),16));put(s+'w',u8(hw if s=='h' else g(s+'w',w=4)))
        put(s+'i',g(s+'i','<u4',3).copy().view(np.uint8).reshape(-1,12))
    cc=g('c2',w=2);cc=np.concatenate([u8(cc[:,:1]*28/255),u8(cc[:,1:]*60/255)],1);put('c2',np.concatenate([cc,cc],1));put('st',s8(tg))
    for m in('smb','smr','smp'):put(m,z(np.round((g(m,w=3)-g('sp',w=3))/.4*127).clip(-127,127).astype(np.int8).view(np.uint8),1))
    for m,n_ in enumerate(expr.NEW):put('sm%d'%m,z(np.round(X[:,3+m]/.4*127).clip(-127,127).astype(np.int8).view(np.uint8),1))
    j=json.dumps(dict(hr=HI,bc=BC,bw=BW,m=M,j=h['j'],floor=h['floor'],e=h['e'],lo=lo.tolist(),sp=sp,pt=h.get('pt',[]))).encode();d=struct.pack('<I',len(j))+j+b''.join(B);open(OUT+i+'.fig','wb').write(d);return i,len(d),nd
if __name__=='__main__':
    ids=sys.argv[1:] or [os.path.basename(p)[:-4] for p in sorted(glob.glob('raw/*.bin'))]
    with ProcessPoolExecutor(2) as e:r=list(e.map(one,ids))
    print([(x[0],x[2]) for x in r],sum(x[1] for x in r)/1e6,'MB')
