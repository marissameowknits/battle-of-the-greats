import json,numpy as np,os,sys,hashlib,base64,io,glob
from PIL import Image
G='/home/claude/gd/game/';TX={}
IMP='[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=%d\ncompress/normal_map=%d\nmipmaps/generate=true\nroughness/mode=0\ndetect_3d/compress_to=0\nprocess/fix_alpha_border=true\n'
def imp(p,mode=2,nm=0):open(p+'.import','w').write(IMP%(mode,nm))
def tex(im,norm=False,keep=True):
    a=np.array(im)
    if norm:a=a[...,:3].copy();a[...,1]=255-a[...,1]
    h=hashlib.md5(a.tobytes()+(b'n' if norm else b'')).hexdigest()[:10]
    if h not in TX:
        i=Image.fromarray(a);al=a.shape[-1]==4;p=G+'stages/tex/'+h+('.png' if al else '.jpg');i.save(p,**({} if al else dict(quality=93)));imp(p,2,1 if norm else 2);TX[h]='res://stages/tex/'+os.path.basename(p)
    return TX[h]
def tri(ix,n):
    ix=np.arange(n,dtype=np.int64) if ix is None else ix.astype(np.int64);return ix.reshape(-1,3)[:,::-1]
class Out:
    def __init__(s):s.b=bytearray()
    def put(s,a,t='<f4'):
        a=np.ascontiguousarray(a,t);o=len(s.b);s.b.extend(a.tobytes());return[o,a.nbytes]
def arena(i):
    d=f'raw_a/{i}/';J=json.load(open(d+'m.json'));B=open(d+'m.bin','rb').read();O=Out();ext=json.load(open('raw_a/extra.json'))[i]
    f=lambda q,w:None if q is None else np.frombuffer(B,'<f4',q[1]//4,q[0]).reshape(-1,w)
    T=J['tex'];cache={}
    def tx(k,norm=False):
        if k<0:return''
        im=Image.open(d+f't{k}.png')
        if T[k]['flip']:im=im.transpose(Image.FLIP_TOP_BOTTOM)
        return tex(im,norm)
    mats=[dict(c=m['c'],r=m['r'],m=m['m'],map=tx(m['map']),n=tx(m['n'],True),rm=tx(m['rm']),mm=m['mm'],ns=m['ns'],at=m['at'],two=m['two'],tr=m['tr'],op=m['op'],vc=m['vc'],e=m['e'],rep=T[m['map']]['rep'] if m['map']>=0 else[1,1]) for m in J['M']]
    W=[(w['y'],w['z']) for w in ext['W']];S={};inst=[];nw=0
    for q in J['ms']:
        P=f(q['p'],3);N=f(q['nn'],3);n=q['n'];U=f(q['uv'],2) if q['uv'] else np.zeros((n,2));C=np.frombuffer(B,'<f4',q['vc'][1]//4,q['vc'][0]).reshape(n,-1)[:,:3] if q['vc'] else np.ones((n,3));I=tri(np.frombuffer(B,'<u4',q['ix'][1]//4,q['ix'][0]) if q['ix'] else None,n);M=np.array(q['x']).reshape(4,4).T;mm=J['M'][q['mat']]
        water=any(abs(M[1,3]-y)<1e-3 and abs(M[2,3]-z)<1e-3 for y,z in W) and n==61*41
        if 'inst' in q:
            im=f(q['im'],16).reshape(-1,4,4).transpose(0,2,1);im=(M@im)[:,:3,:];c=f(q['ic'],3) if q.get('ic') else np.ones((len(im),3))
            inst.append(dict(mat=q['mat'],p=O.put(P),n=O.put(N),u=O.put(U),c=O.put(np.c_[C,np.ones(n)]),i=O.put(I.reshape(-1),'<i4'),sh=q['sh'],cnt=len(im),x=O.put(np.concatenate([im.reshape(-1,12),c,np.ones((len(im),1))],1))));continue
        A=M[:3,:3];P=P@A.T+M[:3,3];N=N@np.linalg.inv(A);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        if np.linalg.det(A)<0:I=I[:,::-1]
        k=('w',nw) if water else(q['mat'],q['sh']);nw+=water;S.setdefault(k,[[],[],[],[],[],0,q['mat'],q['sh'],water]);s=S[k]
        s[0].append(P);s[1].append(N);s[2].append(U);s[3].append(C);s[4].append(I+s[5]);s[5]+=n
    ms=[]
    for s in S.values():
        n=s[5];ms.append(dict(mat=s[6],sh=s[7],water=s[8],p=O.put(np.concatenate(s[0])),n=O.put(np.concatenate(s[1])),u=O.put(np.concatenate(s[2])),c=O.put(np.c_[np.concatenate(s[3]),np.ones(n)]),i=O.put(np.concatenate(s[4]).reshape(-1),'<i4')))
    ppl=[]
    for q in J['ppl']:
        n=q['n'];x=f(q['mtx'],16).reshape(-1,4,4).transpose(0,2,1)[:,:3].reshape(-1,12);R=f(q['R'],4);t=np.stack([np.c_[f(q[k],3),np.zeros(n)] for k in'SCDH']+[R]) # 5 rows by n
        w=128;rows=(n+w-1)//w;a=np.zeros((rows*5,w,4),np.float32)
        for r in range(5):a[r*rows:(r+1)*rows].reshape(-1,4)[:n]=t[r]
        ppl.append(dict(n=n,rows=rows,x=O.put(x),t=O.put(a)))
    open(d+'g.bin','wb').write(bytes(O.b));json.dump(dict(mats=mats,ms=ms,inst=inst,ppl=ppl,fires=J['fires'],st=J['st'],S=ext['S'],P=ext['P']),open(d+'g.json','w'));print(i,len(J['ms']),'->',len(ms),'+',len(inst))
def model(p):
    k=os.path.basename(p)[:-5];J=json.load(open(p));D=lambda s,t,w:np.frombuffer(base64.b64decode(s),t).reshape(-1,w);F=J['F'];T=np.frombuffer(base64.b64decode(J['T']),'<f4').reshape(F,len(J['N']),3,4).astype(np.float64);O=Out()
    full=np.zeros((F,len(J['N']),4,4));full[:,:,:3]=T;full[:,:,3,3]=1;gr=[]
    for ni,(g,m) in enumerate(J['N']):
        if not np.abs(full[:,ni,:3,:3]).max()>1e-6:continue
        if g<0:gr.append([m,ni,[(ni,np.eye(4))]]);continue
        for q in gr:
            if q[0]!=m or J['N'][q[1]][0]<0:continue
            R=full[:,q[1]]
            if abs(np.linalg.det(R[:,:3,:3])).min()<1e-9 or abs(np.linalg.det(full[:,ni,:3,:3])).min()<1e-9:continue
            rel=np.linalg.inv(R)@full[:,ni]
            if np.abs(rel-rel[0]).max()<2e-3:q[2].append((ni,rel[0]));break
        else:gr.append([m,ni,[(ni,np.eye(4))]])
    parts=[]
    for m,ref,L in gr:
        if J['N'][ref][0]<0:parts.append(dict(m=m,g=-1));continue
        P=[];N=[];U=[];C=[];I=[];o=0
        for ni,X in L:
            g=J['G'][J['N'][ni][0]];p_=D(g['p'],'<f4',3);n_=D(g['nn'],'<f4',3);n=len(p_);i_=tri(np.frombuffer(base64.b64decode(g['ix']),'<u4') if g['ix'] else None,n);A=X[:3,:3]
            if np.linalg.det(A)<0:i_=i_[:,::-1]
            P.append(p_@A.T+X[:3,3]);z=n_@np.linalg.pinv(A);N.append(z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-9));U.append(D(g['uv'],'<f4',2) if g['uv'] else np.zeros((n,2)));C.append(D(g['vc'],'<f4',3) if g['vc'] else np.ones((n,3)));I.append(i_+o);o+=n
        parts.append(dict(m=m,g=1,p=O.put(np.concatenate(P)),n=O.put(np.concatenate(N)),u=O.put(np.concatenate(U)),c=O.put(np.c_[np.concatenate(C),np.ones(o)]),i=O.put(np.concatenate(I).reshape(-1),'<i4')))
    fr=O.put(np.stack([full[:,q[1],:3] for q in gr],1).reshape(-1));
    for m in J['M']:
        m.pop('src',0)
        if m.get('map'):m['map']=tex(Image.open(io.BytesIO(base64.b64decode(m['map'].split(',')[1]))).convert('RGB').transpose(Image.FLIP_TOP_BOTTOM))
    json.dump(dict(M=J['M'],parts=parts,F=F,fr=fr),open(f'raw_m/{k}.gj','w'));open(f'raw_m/{k}.gb','wb').write(bytes(O.b));return k,len(J['N']),len(gr)
if __name__=='__main__':
    os.chdir('/home/claude/gd')
    for i in 'ship arena temple castle bloom nile lab karst stage plain night snow hall court mali moor patio'.split():arena(i)
    print([model(p) for p in sorted(glob.glob('raw_m/*.json'))])
    for p in glob.glob(G+'skins/*.jpg'):
        n=p.endswith('_n.jpg')
        if n:
            a=np.array(Image.open(p).convert('RGB'))
            if not os.path.exists(p+'.import'):a[...,1]=255-a[...,1];Image.fromarray(a).save(p,quality=94)
        imp(p,1,2)
    for p in glob.glob(G+'faces/*.jpg'):imp(p,1,2)
    print(len(TX),'textures')
