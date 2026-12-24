import sys,struct,base64,json
from chars import *
import chars, importlib
try: import chars2, chars3, chars4, chars5, chars6, chars7, chars8, chars9
except ImportError: pass
SOLE=dict(joan=dict(col='#7a828c',mat='metal',rough=.35,metal=1,h=.1,heel=.16,wd=.14),tomo=dict(col='#a8874e',mat='linen',rough=.95,h=.2,heel=.22),sunt=dict(col='#d8d0c0',mat='linen',rough=.9,h=.2,heel=.2),wuze=dict(col='#efe6d4',mat='linen',rough=.9,h=.3,heel=.32),eliz=dict(col='#7a4a2a'),cath=dict(col='#a8322a',heel=.5),mans=dict(col='#4a2a16',heel=.24),caes=dict(col='#3a2214',heel=.22),alex=dict(col='#3a2214',heel=.22),spar=dict(col='#2e1a10',heel=.22),boud=dict(col='#2a1810',heel=.22),nero=dict(col='#3a2214',heel=.2))
def build(i):
    d,f=CH[i];c=C(d);c.wo=Out();keep=f(c)
    if not i.startswith('c_') and i not in('cleo','rame','aris','nzin','aman','unfa','unfb','arms'):c.soles(**SOLE.get(i,{}))
    c.skin(keep)
    m=c.o.get();aoS,aoC=ao([c.sk,m]);w=c.wo.get() if c.wo.p else None
    if w:
        n=len(m['v'])
        for k in m:m[k]=np.concatenate([m[k],w[k]+(n if k=='t' else 0)])
        aoC=np.concatenate([aoC,np.ones(len(w['v']))])
    B=bytearray();idx={}
    def put_(k,a):
        """store differences between neighbours, one byte plane at a time, so the file squeezes well"""
        w=a.dtype.itemsize;st=3 if a.ndim>1 and a.shape[-1]==3 else a.shape[-1] if a.ndim>1 else 1
        f=a.reshape(-1);u=f.astype({1:'u1',2:'<u2',4:'<u4'}[w],copy=False) if f.dtype.kind=='u' else f.view({1:'u1',2:'<u2',4:'<u4'}[w])
        d=u.copy();d[st:]=u[st:]-u[:-st];idx[k]=[len(B),a.size,a.dtype.str[1:],st];B.extend(d.view('u1').reshape(-1,w).T.tobytes())
    q=lambda p:np.clip(np.round(p*2000),-32767,32767).astype('<i2');n8=lambda n:np.round(np.clip(n,-1,1)*127).astype('i1')
    s=c.sk;bi,bw=top3(s['W']);put_('sp',q(s['v']));put_('sn',n8(s['N']));put_('su',np.round(np.clip(s['uv'],0,1)*65535).astype('<u2'));put_('sa',(aoS*255).astype('u1'));put_('sb',bi);put_('sw',bw);
    EX='expression/units/caucasian/'
    def mor(L):
        z=np.zeros_like(V)
        for t,k in L:add(z,EX+t,k)
        return z
    MO=dict(mb=mor([('eye-left-closure',1),('eye-right-closure',1)]),mr=mor([('mouth-upward-retraction',1.3),('mouth-retraction',.7),('nose-left-elevation',1),('nose-right-elevation',1),('eyebrows-left-down',1),('eyebrows-right-down',1),('eye-left-closure',.12),('eye-right-closure',.12)]),mp=mor([('eye-left-closure',.72),('eye-right-closure',.72),('mouth-retraction',1.5),('eyebrows-left-inner-up',1.3),('eyebrows-right-inner-up',1.3),('neck-platysma',1),('nose-compression',.8)]),ms=mor([('mouth-corner-puller',1.),('eye-left-closure',.14),('eye-right-closure',.14)]))
    m8=lambda d:np.round(np.clip(d/.4,-1,1)*127).astype('i1')
    for k,z in MO.items():put_('s'+k,m8(s['lift'](z)))
    lb=np.zeros((len(m['v']),3))
    for n0,li in c.lash:lb[n0:n0+len(li)]=MO['mb'][li]
    put_('cmb',m8(lb))
    put_('si',s['t'].astype('<u4' if len(s['v'])>65535 else '<u2'))
    bi,bw=top3(m['W']);nb=len(m['v']);put_('cp',q(m['v']));put_('cn',n8(m['N']));put_('cc',(np.clip(m['c'],0,1)*255).astype('u1'));put_('cm',np.clip(m['m'],0,255).astype('u1'));put_('ca',(aoC*255).astype('u1'));put_('ck',m['k']);put_('cb',bi);put_('cw',bw);put_('ci',m['t'].astype('<u4' if nb>65535 else '<u2'))
    hair=[]
    for h in c.hc:
        k=len(hair);P=h['P'];hair.append(dict(n=P.shape[0],s=P.shape[1],b=int(h['b']),brow=int(h.get('brow',0))));put_(f'h{k}p',q(P));put_(f'h{k}c',(h['c']*255).astype('u1'));put_(f'h{k}w',(np.clip(h['w'],0,.5)*500).astype('u1'));put_(f'h{k}t',(h['wt']*255).astype('u1'))
    J=c.J;jn={'pelvis':J['spine05'][0],'spine':J['spine04'][0],'chest':J['spine02'][0],'neck':J['neck01'][0],'head':J['head'][0],'jaw':J['jaw'][0],'top':np.array([0,c.top,0])}
    for sd in 'LR':
        p=c.v0[np.unique(FQ[FG=='helper-%s-eye'%sd.lower()])];jn['e'+sd]=(p.min(0)+p.max(0))/2
    for sd in 'LR':
        sh,el,wr,hp,kn,an=c.limbs[sd];fg=c.v[[int(a) for a,_ in WT['finger3-2.'+sd]]].mean(0);jn.update({'ua'+sd:sh,'fa'+sd:el,'ha'+sd:wr,'gr'+sd:(fg+c.v[[int(a) for a,_ in WT['metacarpal2.'+sd]]].mean(0))/2,'th'+sd:hp,'sh'+sd:kn,'ft'+sd:an})
    foot=min(c.v[:,1].min(),c.tv[:,1].min()-.1)
    hd=dict(idx=idx,hair=hair,j={k:[round(float(x),3) for x in v] for k,v in jn.items()},floor=round(float(foot),3),e=[round(float(x),3) for x in c.E])
    hd['v']=2;j=json.dumps(hd).encode();j+=b' '*((4-(len(j)+4)%4)%4);raw=struct.pack('<I',len(j))+j+bytes(B);import zlib;raw=zlib.compress(raw,9);open(f'out/{i}.txt','w').write(base64.b64encode(raw).decode())
    c.tex[0].save(f'out/{i}.jpg',quality=88);c.tex[1].save(f'out/{i}n.jpg',quality=86)
    c.tex2[0].save(f'out/{i}_2.jpg',quality=80);c.tex2[1].save(f'out/{i}n_2.jpg',quality=78)
    print(i,'verts',nb+len(s['v']),'tris',len(m['t'])+len(s['t']),'hair',sum(h['n'] for h in hair),'KB',len(raw)//1024,flush=True)
if __name__=='__main__':
    import os,traceback;os.makedirs('out',exist_ok=True)
    for i in(sys.argv[1:] or list(CH)):
        try:build(i)
        except Exception:traceback.print_exc()
