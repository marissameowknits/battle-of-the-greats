"""web fighter files -> plain arrays that the Godot build script turns into meshes"""
import base64,zlib,json,struct,sys,os,numpy as np
SRC='/home/claude/clash-of-centuries/a/';OUT='/home/claude/gd/raw/'
def load(i):
    p=SRC+i+'.txt';p=p if os.path.exists(p) else '/home/claude/g/out/'+i+'.txt';b=zlib.decompress(base64.b64decode(open(p).read()));n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);o=4+n
    def g(k):
        a,c,t,st=h['idx'][k];w=int(t[1]);p=np.frombuffer(b,np.uint8,c*w,o+a).reshape(w,c);U={1:np.uint8,2:np.uint16,4:np.uint32}[w];v=np.zeros(c,U)
        for j in range(w):v|=p[j].astype(U)<<U(8*j)
        pad=(-c)%st;v=np.cumsum(np.concatenate([v,np.zeros(pad,U)]).reshape(-1,st),axis=0,dtype=U).reshape(-1)[:c]
        return v.view({'i2':np.int16,'i1':np.int8,'u1':np.uint8,'u2':np.uint16,'u4':np.uint32}[t])
    return h,g
def hair(h,g):
    V=[[] for _ in range(6)];n0=0;C=np.array([0,h['e'][1]+.1,h['e'][2]-.9]);rg=np.random.default_rng(4)
    for k,q in enumerate(h['hair']):
        n,s=q['n'],q['s'];P=g(f'h{k}p').reshape(n,s,3)/2000.;c=g(f'h{k}c').reshape(n,3)/255.;w=g(f'h{k}w')/500.;t=g(f'h{k}t').reshape(n,s)/255.
        if not q['brow']:
            Q=np.concatenate([P[:,:1],P,P[:,-1:]],1);L=[]
            for j in range(s-1):
                for f in(0,):
                    a,b,cc,d=Q[:,j],Q[:,j+1],Q[:,j+2],Q[:,j+3];L.append(.5*(2*b+(cc-a)*f+(2*a-5*b+4*cc-d)*f*f+(3*b-a-3*cc+d)*f**3))
            L.append(P[:,-1]);t=np.stack([np.interp(np.linspace(0,s-1,len(L)),np.arange(s),x) for x in t]);P=np.stack(L,1);s=len(L)
        T=np.concatenate([P[:,1:2]-P[:,:1],P[:,2:]-P[:,:-2],P[:,-1:]-P[:,-2:-1]],1);nz=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9);T=nz(T);N=nz((P-C)*[1,.8,1]);S=nz(np.cross(T,N));r=(rg.random(n)-.5)*1.1;S=S*np.cos(r)[:,None,None]+np.cross(T,S)*np.sin(r)[:,None,None];N2=nz(np.cross(S,T))
        u=np.linspace(0,1,s);W=(w[:,None]*.5*(1-.55*u*u))[...,None];A,B=P-S*W,P+S*W;m=[nz(N*.75+N2*.3+S*e*.35) for e in(-1,1)]
        V[0].append(np.stack([A,B],2).reshape(-1,3));V[1].append(np.stack(m,2).reshape(-1,3));uv=np.zeros((n,s,2,2));uv[:,:,1,0]=1;uv[...,1]=u[None,:,None];V[2].append(uv.reshape(-1,2));V[3].append(np.repeat(c,s*2,0));V[4].append(np.repeat(t.reshape(-1),2))
        j=np.arange(s-1)*2;q0=np.stack([j,j+1,j+2,j+1,j+3,j+2],1).reshape(-1);V[5].append((np.arange(n)[:,None]*s*2+q0+n0).reshape(-1));n0+=n*s*2
    return [np.concatenate(v) for v in V]
def w3(b,w):
    b=np.concatenate([b.reshape(-1,3),np.zeros((len(b)//3,1),np.uint8)],1).astype(np.int32);w=np.concatenate([w.reshape(-1,3),np.zeros((len(w)//3,1),np.uint8)],1).astype(np.float32);return b,w/np.maximum(w.sum(1,keepdims=True),1)
flip=lambda t:t.reshape(-1,3)[:,::-1].reshape(-1)
def conv(i):
    h,g=load(i);B=bytearray();ix={}
    def put(k,a,t):a=np.ascontiguousarray(a,t);ix[k]=[len(B),a.nbytes];B.extend(a.tobytes())
    f='<f4';d=lambda k:g(k).reshape(-1,3)
    # skin
    put('sp',d('sp')/2000.,f);put('sn',d('sn')/127.,f);uv=g('su').reshape(-1,2)/65535.;put('su',uv,f);a=g('sa')/255.;put('sc',np.stack([a,a,a,a*0+1],1),f);b,w=w3(g('sb'),g('sw'));put('sb',b,'<i4');put('sw',w,f);put('si',flip(g('si')),'<i4')
    for m in('mb','mr','mp'):put('s'+m,d('sp')/2000.+g('s'+m).reshape(-1,3)/127.*.4,f)
    # clothes and weapon
    put('cp',d('cp')/2000.,f);put('cn',d('cn')/127.,f);m=d('cm');put('cc',np.concatenate([d('cc')/255.,g('ca')[:,None]/255.],1),f);put('cu',m[:,:2]/255.,f);put('c2',np.stack([np.round(m[:,2]/32.),m[:,2]*0.],1),f);b,w=w3(g('cb'),g('cw'));put('cb',b,'<i4');put('cw',w,f);put('ci',flip(g('ci')),'<i4')
    p,n,u,c,t,ii=hair(h,g);k=len(p);put('hp',p,f);put('hn',n,f);put('hu',u,f);put('hc',np.concatenate([c,np.ones((k,1))],1),f);put('hb',np.tile([4,22,0,0],(k,1)),'<i4');put('hw',np.stack([1-t,t,t*0,t*0],1),f);put('hi',flip(ii),'<i4')
    j=json.dumps(dict(ix=ix,j=h['j'],floor=h['floor'],e=h['e'])).encode();open(OUT+i+'.bin','wb').write(struct.pack('<I',len(j))+j+bytes(B));return len(B),k
if __name__=='__main__':
    ids=sys.argv[1:] or [x[:-4] for x in sorted(os.listdir(SRC)) if x.endswith('.txt')]
    for i in ids:print(i,conv(i))
