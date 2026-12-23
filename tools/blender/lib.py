import json,struct,numpy as np
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);d={}
    for k,(o,s,*r) in h['ix'].items():d[k]=b[4+n+o:4+n+o+s]
    return h,d
W=dict(cp=('<f4',3),cn=('<f4',3),cc=('<f4',4),cu=('<f4',2),c2=('<f4',2),cb=('<i4',4),cw=('<f4',4),ci=('<i4',3))
def arr(d):return{k:np.frombuffer(d[k],t).reshape(-1,w).copy() for k,(t,w) in W.items()}
def save(p,h,d,a):
    for k,(t,w) in W.items():d[k]=np.ascontiguousarray(a[k],t).tobytes()
    B=b'';o=0;ix={}
    for k,v in h['ix'].items():ix[k]=[o,len(d[k])]+v[2:];o+=len(d[k])
    h=dict(h,ix=ix);j=json.dumps(h).encode();j+=b' '*(-len(j)%4);open(p,'wb').write(struct.pack('<I',len(j))+j+b''.join(d[k] for k in ix))
