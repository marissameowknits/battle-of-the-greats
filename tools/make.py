import sys,struct,base64,json
from chars import *
import chars, importlib
try: import chars2, chars3
except ImportError: pass
def build(i):
    d,f=CH[i];c=C(d);c.wo=Out();keep=f(c);c.skin(keep)
    m=c.o.get();aoS,aoC=ao([c.sk,m]);w=c.wo.get() if c.wo.p else None
    if w:
        n=len(m['v'])
        for k in m:m[k]=np.concatenate([m[k],w[k]+(n if k=='t' else 0)])
        aoC=np.concatenate([aoC,np.ones(len(w['v']))])
    B=bytearray();idx={}
    def put_(k,a):
        while len(B)%4:B.append(0)
        idx[k]=[len(B),a.size,a.dtype.str[1:]];B.extend(a.tobytes())
    q=lambda p:np.clip(np.round(p*2000),-32767,32767).astype('<i2');n8=lambda n:np.round(np.clip(n,-1,1)*127).astype('i1')
    s=c.sk;bi,bw=top3(s['W']);put_('sp',q(s['v']));put_('sn',n8(s['N']));put_('su',np.round(np.clip(s['uv'],0,1)*65535).astype('<u2'));put_('sa',(aoS*255).astype('u1'));put_('sb',bi);put_('sw',bw);put_('si',s['t'].astype('<u4' if len(s['v'])>65535 else '<u2'))
    bi,bw=top3(m['W']);nb=len(m['v']);put_('cp',q(m['v']));put_('cn',n8(m['N']));put_('cc',(np.clip(m['c'],0,1)*255).astype('u1'));put_('cm',np.clip(m['m'],0,255).astype('u1'));put_('ca',(aoC*255).astype('u1'));put_('cb',bi);put_('cw',bw);put_('ci',m['t'].astype('<u4' if nb>65535 else '<u2'))
    hair=[]
    for h in c.hc:
        k=len(hair);P=h['P'];hair.append(dict(n=P.shape[0],s=P.shape[1],b=int(h['b'])));put_(f'h{k}p',q(P));put_(f'h{k}c',(h['c']*255).astype('u1'));put_(f'h{k}w',(np.clip(h['w'],0,.5)*500).astype('u1'));put_(f'h{k}t',(h['wt']*255).astype('u1'))
    J=c.J;jn={'pelvis':J['spine05'][0],'spine':J['spine04'][0],'chest':J['spine02'][0],'neck':J['neck01'][0],'head':J['head'][0],'jaw':J['jaw'][0],'top':np.array([0,c.top,0])}
    for sd in 'LR':
        sh,el,wr,hp,kn,an=c.limbs[sd];fg=c.v[[int(a) for a,_ in WT['finger3-2.'+sd]]].mean(0);jn.update({'ua'+sd:sh,'fa'+sd:el,'ha'+sd:wr,'gr'+sd:(fg+c.v[[int(a) for a,_ in WT['metacarpal2.'+sd]]].mean(0))/2,'th'+sd:hp,'sh'+sd:kn,'ft'+sd:an})
    foot=min(c.v[:,1].min(),c.tv[:,1].min()-.1)
    hd=dict(idx=idx,hair=hair,j={k:[round(float(x),3) for x in v] for k,v in jn.items()},floor=round(float(foot),3),e=[round(float(x),3) for x in c.E])
    j=json.dumps(hd).encode();j+=b' '*((4-(len(j)+4)%4)%4);raw=struct.pack('<I',len(j))+j+bytes(B);open(f'out/{i}.txt','w').write(base64.b64encode(raw).decode())
    c.tex[0].save(f'out/{i}.jpg',quality=88);c.tex[1].save(f'out/{i}n.jpg',quality=86)
    print(i,'verts',nb+len(s['v']),'tris',len(m['t'])+len(s['t']),'hair',sum(h['n'] for h in hair),'KB',len(raw)//1024,flush=True)
if __name__=='__main__':
    import os,traceback;os.makedirs('out',exist_ok=True)
    for i in(sys.argv[1:] or list(CH)):
        try:build(i)
        except Exception:traceback.print_exc()
