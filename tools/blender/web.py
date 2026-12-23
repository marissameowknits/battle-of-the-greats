"""raw fighter -> the website's packed file: only the clothes change"""
import sys,json,struct,base64,zlib,numpy as np;sys.path[:0]=['/home/claude/bl','/home/claude/gd']
import conv_f;from lib import *;from scipy.spatial import cKDTree
SRC='/home/claude/webold/';OUT='/home/claude/clash-of-centuries/a/';conv_f.SRC=SRC
def enc(a,t,st):
    a=np.ascontiguousarray(a).astype({'i2':'<i2','i1':'i1','u1':'u1','u2':'<u2','u4':'<u4'}[t]).reshape(-1);w=a.itemsize;U={1:np.uint8,2:np.uint16,4:np.uint32}[w];v=a.view(U).copy();d=v.copy();d[st:]=v[st:]-v[:-st];b=d.view(np.uint8).reshape(-1,w);return b.T.tobytes()
def go(i):
    h,g=conv_f.load(i);R,d=load(f'/home/claude/gd/raw/{i}.bin');a=arr(d);old=g('cp').reshape(-1,3)/2000.;n0,n=len(old),len(a['cp'])
    # which old corner each new one is (same place, in order), or the nearest for new pieces
    kd=cKDTree(old);dd,j=kd.query(a['cp']);
    k=0;same=np.zeros(n,int)-1
    if n==n0 and np.abs(old-a['cp']).max()<.01:same=np.arange(n)
    else:
        q=0
        for x in range(n):# kept corners stay in their old order
            y=q
            while y<n0 and y<q+13000 and np.abs(old[y]-a['cp'][x]).max()>2e-3:y+=1
            if y<n0 and y<q+13000:same[x]=y;q=y+1
            else:break
        same[same<0]=j[same<0]
    P={}
    P['cp']=(np.round(a['cp']*2000),'i2',3);P['cn']=(np.round(a['cn'].clip(-1,1)*127),'i1',3);P['cc']=(np.round(a['cc'][:,:3].clip(0,1)*255),'u1',3);P['ca']=(np.round(a['cc'][:,3].clip(0,1)*255),'u1',1)
    P['cm']=(np.c_[np.round(a['cu'].clip(0,1)*255),np.minimum(255,np.round(a['c2'][:,0])*32+np.round(a['c2'][:,1])*4)],'u1',3)
    o=np.argsort(-a['cw'],1)[:,:3];w=np.take_along_axis(a['cw'],o,1);b=np.take_along_axis(a['cb'],o,1);w=w/w.sum(1,keepdims=True);wi=np.floor(w*255).astype(int);wi[:,0]+=255-wi.sum(1);b=np.where(wi>0,b,0)
    P['cb']=(b,'u1',3);P['cw']=(wi,'u1',3);P['ck']=(g('ck')[same],'u1',1);P['cmb']=(g('cmb').reshape(-1,3)[same],'i1',3)
    if n==n0:# untouched corners keep their exact old joints
        P['cb']=(g('cb').reshape(-1,3),'u1',3);P['cw']=(g('cw').reshape(-1,3),'u1',3)
    P['ci']=(a['ci'][:,::-1],'u4' if n>65535 else 'u2',3)
    B=b'';ix={}
    raw=zlib.decompress(base64.b64decode(open(SRC+i+'.txt').read()));hn=struct.unpack('<I',raw[:4])[0]
    for key,(off,c,t,st) in h['idx'].items():
        if key in P:A,t,st=P[key];e=enc(A,t,st);c=np.size(A)
        else:e=raw[4+hn+off:4+hn+off+c*int(t[1])]
        ix[key]=[len(B),int(c),t,st];B+=e
    h2=dict(h,idx=ix)
    if R.get('pt'):h2['pt']=R['pt']
    j=json.dumps(h2,separators=(',',':')).encode();z=base64.b64encode(zlib.compress(struct.pack('<I',len(j))+j+B,9)).decode();open(OUT+i+'.txt','w').write(z);return i,n0,n,int((dd>.01).sum()),round(len(z)/1e6,2)
if __name__=='__main__':
    for i in sys.argv[1:]:print(go(i))
