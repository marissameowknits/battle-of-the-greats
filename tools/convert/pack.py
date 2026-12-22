"""fighters -> game/fighters/<id>.fig : arrays stored as lossless WebP pictures, unpacked by engine code"""
import json,struct,io,os,sys,glob,numpy as np,skirt
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
OUT='game/fighters/'
def webp(b):# b: uint8 (n,4k)
    b=np.ascontiguousarray(b).reshape(len(b),-1);k=b.shape[1]//4;n=len(b);w=max(1,(2048//k))*k;px=b.reshape(-1,4);h=-(-len(px)//w);a=np.zeros((h*w,4),np.uint8);a[:len(px)]=px
    f=io.BytesIO();Image.fromarray(a.reshape(h,w,4),'RGBA').save(f,'WEBP',lossless=True,quality=70,method=4,exact=True);return f.getvalue()
def u16(a,lo,sp):return np.round((a-lo)/sp*65535).clip(0,65535).astype('<u2')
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
    for s in'sch':
        p=z(u16(g(s+'p',w=3),lo,sp),1);put(s+'p',p.view(np.uint8).reshape(len(p),8));put(s+'n',z(s8(g(s+'n',w=3)),1))
        uv=u16(g(s+'u',w=2),0,1);c=u8(g(s+'c',w=4));put(s+'u',uv.view(np.uint8).reshape(len(uv),4));put(s+'c',c)
        bo=g(s+'b','<i4',4).copy();put(s+'b',bo.view(np.uint8).reshape(len(bo),16));put(s+'w',u8(g(s+'w',w=4)))
        put(s+'i',g(s+'i','<u4',3).copy().view(np.uint8).reshape(-1,12))
    cc=g('c2',w=2)[:,:1];put('c2',np.concatenate([u8(cc*28/255)]*4,1));put('st',s8(tg))
    for m in('smb','smr','smp'):put(m,z(np.round((g(m,w=3)-g('sp',w=3))/.4*127).clip(-127,127).astype(np.int8).view(np.uint8),1))
    j=json.dumps(dict(m=M,j=h['j'],floor=h['floor'],e=h['e'],lo=lo.tolist(),sp=sp)).encode();d=struct.pack('<I',len(j))+j+b''.join(B);open(OUT+i+'.fig','wb').write(d);return i,len(d),nd
if __name__=='__main__':
    ids=sys.argv[1:] or [os.path.basename(p)[:-4] for p in sorted(glob.glob('raw/*.bin'))]
    with ProcessPoolExecutor(2) as e:r=list(e.map(one,ids))
    print([(x[0],x[2]) for x in r],sum(x[1] for x in r)/1e6,'MB')
