import sys;sys.path.insert(0,'/home/claude/bl');from lib import *
from scipy.spatial import cKDTree,Delaunay
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)])
def nrm(v,t):
    n=np.zeros_like(v);f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for k in range(3):np.add.at(n,t[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
class Add:
    def __init__(s,a,src):# weights come from the closest points of the part being replaced
        s.a=a;s.src=src;s.K=cKDTree(a['cp'][src]);s.P=[];s.n=0;t=a['ci'];s.sg=np.sign((np.cross(a['cp'][t[:,1]]-a['cp'][t[:,0]],a['cp'][t[:,2]]-a['cp'][t[:,0]])*a['cn'][t[:,0]]).sum(1).mean())
    def wt(s,p,k=10):
        d,i=s.K.query(p,k=k);u=1/(d+.05)**2;u/=u.sum(1,keepdims=True);M=np.zeros((len(p),32));b=s.a['cb'][s.src][i];w=s.a['cw'][s.src][i]*u[...,None]
        for x in range(k):
            for y in range(4):np.add.at(M,(np.arange(len(p)),b[:,x,y]),w[:,x,y])
        o=np.argsort(-M,1)[:,:4];q=np.take_along_axis(M,o,1);q/=q.sum(1,keepdims=True);return np.where(q>0,o,0),q
    def put(s,v,t,col,ao,rough,metal,code,out,at=None):
        N=nrm(v,t);
        if (N*out).sum(1).mean()<0:t=t[:,::-1];N=-N
        if s.sg<0:t=t[:,::-1]
        b,w=s.wt(v if at is None else np.broadcast_to(at,v.shape));n=len(v);c=np.c_[np.broadcast_to(col,(n,3)).clip(0,1),np.broadcast_to(ao,(n,))];s.P.append(dict(cp=v,cn=N,cc=c,cu=np.tile([rough,metal],(n,1)),c2=np.tile([code,0.],(n,1)),cb=b,cw=w,ci=t+s.n));s.n+=n
    def done(s,drop):
        a=s.a;keep=~drop;m=np.cumsum(keep)-1;t=a['ci'];t=m[t[keep[t].all(1)]];o={k:a[k][keep] for k in a if k!='ci'};n=keep.sum();o['ci']=np.concatenate([t]+[p['ci']+n for p in s.P])
        for k in o:
            if k!='ci':o[k]=np.concatenate([o[k]]+[p[k] for p in s.P])
        return o
def grid(nu,nv):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij');a=(i*nv+j).ravel();return np.concatenate([np.stack([a,a+nv,a+nv+1],1),np.stack([a,a+nv+1,a+1],1)])
def dome(c,n,r,h,seg=10):
    n=n/np.linalg.norm(n);u=np.cross(n,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(n,u);v=[];
    for k,(q,z) in enumerate(((1,0),(.86,.55),(.5,.88))):
        for g in np.arange(seg)/seg*2*np.pi:v.append(c+r*q*(np.cos(g)*u+np.sin(g)*w)+n*h*z)
    v.append(c+n*h);t=[]
    for k in(0,1):
        for g in range(seg):a,b=k*seg+g,k*seg+(g+1)%seg;t+=[[a,b,b+seg],[a,b+seg,a+seg]]
    t+=[[2*seg+g,2*seg+(g+1)%seg,3*seg] for g in range(seg)];return np.array(v),np.array(t)
def strips(src,dst,out_,drop_,red_,tops,bots,cols,edge,G,frng,studs,M=30,prep=None):
    h,d=load(src);a=arr(d);n=len(a['cp']);idx=np.arange(n);out=(idx>=out_[0])&(idx<=out_[1]);drop=(idx>=drop_[0])&(idx<=drop_[1]);prep and prep(a);A=Add(a,np.where(out)[0])
    p=a['cp'][out];th=np.arctan2(p[:,0],p[:,2]);r=np.hypot(p[:,0],p[:,2])
    red=a['cp'][(idx>=red_[0])&(idx<=red_[1])];rt=np.arctan2(red[:,0],red[:,2]);rr=np.hypot(red[:,0],red[:,2])
    def R(q,y,th_=th,y_=p[:,1],r_=r,sg=.13):
        o=np.zeros(np.broadcast(q,y).shape);q=np.broadcast_to(q,o.shape).ravel();y=np.broadcast_to(y,o.shape).ravel();e=np.zeros(len(q))
        for k in range(len(q)):
            g=(th_-q[k]+np.pi)%(2*np.pi)-np.pi;w=np.exp(-(g/sg)**2-((y_-y[k])/.3)**2)+1e-12;e[k]=(w*r_).sum()/w.sum()
        return e.reshape(o.shape)
    top=tops
    for row,(bot,off,inn) in enumerate(((bots[0],0,.05),(bots[1],.5,-.05))):
        for s in range(M):
            q=(s+off)/M*2*np.pi-np.pi;nu,nv=9,16;x=np.linspace(-1,1,nu)[:,None];t=np.linspace(0,1,nv)[None];b=bot-.0*np.abs(q)
            y=top+(b-top)*t+0*x;y=y+np.where(t>.9,((np.abs(x))**2.5)*.10,0);wd=.475;qq=q+x*wd/M*2*np.pi
            c=R(np.full((1,nv),q),y[4:5]);base=np.maximum(c,R(np.full((1,nv),q),y[4:5],rt,red[:,1],rr,.2)+.07);bul=.085*np.sqrt(np.clip(1-np.abs(x)**3.2,0,1));rad=base+inn+bul-.03;v=np.stack([np.sin(qq)*rad,y,np.cos(qq)*rad],-1).reshape(-1,3);tt=grid(nu,nv);o=np.stack([np.sin(qq),0*qq,np.cos(qq)],-1)*np.ones((nu,nv,1));o=o.reshape(-1,3)
            X=np.broadcast_to(x,y.shape).ravel();T=np.broadcast_to(t,y.shape).ravel();rn=np.random.RandomState(s+row*99);k=cols[s%2]*(1+.10*rn.rand())*np.ones((len(v),1));k=np.where(((np.abs(X)>.55)&(np.abs(X)<.85)|(T>.93)&(np.abs(X)<.85))[:,None],edge,k)*np.where(np.abs(X)>.9,.55,1)[:,None]
            ao=np.where(np.abs(X)>.9,.45,.95)*(.72 if row else 1)*np.clip(.55+T*3,0,1);A.put(v,tt,k,ao,.48,0,3,o)
            vb=v-o*.05;A.put(vb,tt,k*.45,.5,.8,0,3,-o)
            # fringe
            fq=q+np.linspace(-1,1,15)[:,None]*wd/M*2*np.pi*.95;fy=np.array([[b+.04,b-.12,b-.27]])+np.random.RandomState(s).rand(15,1)*-.04*np.array([[0,.5,1]]);fr=(base[0,-1]+inn+.03)+np.where(np.arange(15)%2,.03,-.03)[:,None]+np.array([[0,.01,.02]]);f=np.stack([np.sin(fq)*fr,fy,np.cos(fq)*fr],-1).reshape(-1,3);fo=np.stack([np.sin(fq),0*fq,np.cos(fq)],-1).repeat(3,1).reshape(-1,3)
            fc=frng*np.where(np.arange(15)%2,1.,.9)[:,None,None]*np.ones((1,3,1));A.put(f,grid(15,3),fc.reshape(-1,3),.85,.9,0,1,fo);A.put(f-fo*.02,grid(15,3),fc.reshape(-1,3)*.6,.6,.9,0,1,-fo)
            if row==0:
                rx=np.interp
                for yy,sz in(*studs,):
                    tk=(yy-top)/(b-top);rd=np.interp(tk,t[0],base[0])+inn+.05;nn=np.array([np.sin(q),.0,np.cos(q)]);c0=nn*rd+np.array([0,yy,0]);v2,t2=dome(c0,nn,sz,sz*.62);A.put(v2,t2,G,.95,.26,1,4,np.tile(nn,(len(v2),1)),at=c0)
            else:
                yy=bots[1]+.28;tk=(yy-top)/(b-top);rd=np.interp(tk,t[0],base[0])+inn+.05;nn=np.array([np.sin(q),.0,np.cos(q)]);c0=nn*rd+np.array([0,yy,0]);v2,t2=dome(c0,nn,.09,.055);A.put(v2,t2,G,.85,.28,1,4,np.tile(nn,(len(v2),1)),at=c0)
    o=A.done(drop);save(dst,h,d,o);return len(o['cp']),len(o['ci'])
def alexander(src,dst):
    return strips(src,dst,(22539,28203),(22539,33868),(9481,16009),2.1,(-1.35,-1.68),[hx('#f3ead8'),hx('#ebe0ca')],hx('#6b2a78'),hx('#e2ae3c'),hx('#d9b45e'),((.9,.08),(.25,.08),(-.4,.08),(-1.05,.11)))
def caesar():
    h,d=load('raw_keep2/caes.bin');a=arr(d);n=len(a['cp']);idx=np.arange(n);out=(idx>=23320)&(idx<=29031);drop=(idx>=23320)&(idx<=34743);A=Add(a,np.where(out)[0])
    p=a['cp'][out];th=np.arctan2(p[:,0],p[:,2]);r=np.hypot(p[:,0],p[:,2])
    red=a['cp'][(idx>=10168)&(idx<=16743)];rt=np.arctan2(red[:,0],red[:,2]);rr=np.hypot(red[:,0],red[:,2])
    def R(q,y,th_=th,y_=p[:,1],r_=r,sg=.13):
        o=np.zeros(np.broadcast(q,y).shape);q=np.broadcast_to(q,o.shape).ravel();y=np.broadcast_to(y,o.shape).ravel();e=np.zeros(len(q))
        for k in range(len(q)):
            g=(th_-q[k]+np.pi)%(2*np.pi)-np.pi;w=np.exp(-(g/sg)**2-((y_-y[k])/.3)**2)+1e-12;e[k]=(w*r_).sum()/w.sum()
        return e.reshape(o.shape)
    M=30;top=2.16;cols=[hx('#6e3216'),hx('#5c2a12')]
    G=hx('#e2ae3c')
    for row,(bot,off,inn) in enumerate(((-1.42,0,.05),(-1.78,.5,-.05))):
        for s in range(M):
            q=(s+off)/M*2*np.pi-np.pi;nu,nv=9,16;x=np.linspace(-1,1,nu)[:,None];t=np.linspace(0,1,nv)[None];b=bot-.0*np.abs(q)
            y=top+(b-top)*t+0*x;y=y+np.where(t>.9,((np.abs(x))**2.5)*.10,0);wd=.475;qq=q+x*wd/M*2*np.pi
            c=R(np.full((1,nv),q),y[4:5]);base=np.maximum(c,R(np.full((1,nv),q),y[4:5],rt,red[:,1],rr,.2)+.07);bul=.085*np.sqrt(np.clip(1-np.abs(x)**3.2,0,1));rad=base+inn+bul-.03;v=np.stack([np.sin(qq)*rad,y,np.cos(qq)*rad],-1).reshape(-1,3);tt=grid(nu,nv);o=np.stack([np.sin(qq),0*qq,np.cos(qq)],-1)*np.ones((nu,nv,1));o=o.reshape(-1,3)
            X=np.broadcast_to(x,y.shape).ravel();T=np.broadcast_to(t,y.shape).ravel();rn=np.random.RandomState(s+row*99);k=cols[s%2]*(1+.10*rn.rand())*np.ones((len(v),1));k=k*np.where((np.abs(X)>.6)&(np.abs(X)<.85),1.25,1)[:,None]*np.where(np.abs(X)>.9,.55,1)[:,None]
            ao=np.where(np.abs(X)>.9,.45,.95)*(.72 if row else 1)*np.clip(.55+T*3,0,1);A.put(v,tt,k,ao,.48,0,3,o)
            vb=v-o*.05;A.put(vb,tt,k*.45,.5,.8,0,3,-o)
            # fringe
            fq=q+np.linspace(-1,1,15)[:,None]*wd/M*2*np.pi*.95;fy=np.array([[b+.04,b-.12,b-.27]])+np.random.RandomState(s).rand(15,1)*-.04*np.array([[0,.5,1]]);fr=(base[0,-1]+inn+.03)+np.where(np.arange(15)%2,.03,-.03)[:,None]+np.array([[0,.01,.02]]);f=np.stack([np.sin(fq)*fr,fy,np.cos(fq)*fr],-1).reshape(-1,3);fo=np.stack([np.sin(fq),0*fq,np.cos(fq)],-1).repeat(3,1).reshape(-1,3)
            fc=hx('#c9a25a')*np.where(np.arange(15)%2,1.,.9)[:,None,None]*np.ones((1,3,1));A.put(f,grid(15,3),fc.reshape(-1,3),.85,.9,0,1,fo);A.put(f-fo*.02,grid(15,3),fc.reshape(-1,3)*.6,.6,.9,0,1,-fo)
            if row==0:
                rx=np.interp
                for yy,sz in((.95,.085),(.28,.085),(-.39,.085),(-1.12,.125)):
                    tk=(yy-top)/(b-top);rd=np.interp(tk,t[0],base[0])+inn+.05;nn=np.array([np.sin(q),.0,np.cos(q)]);c0=nn*rd+np.array([0,yy,0]);v2,t2=dome(c0,nn,sz,sz*.62);A.put(v2,t2,G,.95,.26,1,4,np.tile(nn,(len(v2),1)),at=c0)
            else:
                yy=-1.5;tk=(yy-top)/(b-top);rd=np.interp(tk,t[0],base[0])+inn+.05;nn=np.array([np.sin(q),.0,np.cos(q)]);c0=nn*rd+np.array([0,yy,0]);v2,t2=dome(c0,nn,.09,.055);A.put(v2,t2,G,.85,.28,1,4,np.tile(nn,(len(v2),1)),at=c0)
    # shield: clean raised lightning and spine
    f=(idx>=53246)&(idx<=53965);P0=a['cp'];U=P0[:,0]/np.abs(P0[f][:,0]).max();V=P0[:,1]/np.abs(P0[f][:,1]).max();for_=f&(np.abs(U)<=.9)&(np.abs(V)<=.94);a['cc'][for_,:3]=hx('#9a1220')
    from shapely.geometry import Polygon,LineString,Point;from shapely.affinity import scale as sc
    K0,s0=A.K,A.src;A.src=np.where(f)[0];A.K=cKDTree(P0[f]);S=cKDTree(P0[f][:,:2]);Z=P0[f][:,2];pol=[]
    bolt=Polygon([(.30,.50),(.52,1.02),(.46,1.04),(.82,1.66),(.76,1.70),(1.06,2.02),(1.12,1.94),(.93,1.62),(1.0,1.58),(.68,.98),(.75,.95),(.40,.44)]).buffer(.012)
    tri_=Polygon([(1.10,2.1),(1.17,1.8),(.90,2.03)]).buffer(.01)
    for x in(-1,1):
        for y in(-1,1):pol+=[sc(bolt,x,y,origin=(0,0)),sc(tri_,x,y,origin=(0,0))]
        pol+=[LineString([(0,x*.42),(0,x*2.12)]).buffer(.055,cap_style=2),Polygon([(x*.36,-.09),(x*1.02,-.30),(x*1.12,0),(x*1.02,.30),(x*.36,.09)]).buffer(.015)]
    from shapely.affinity import translate
    for q in pol:
        c=q.centroid;big=max(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1]);v2,z,t=lilies(translate(q,-c.x,-c.y),1,.035,.05);X=v2+[c.x,c.y];dd,i=S.query(X,k=4);w=1/(dd+.01)**2;w/=w.sum(1,keepdims=True);v=np.c_[X,(w*Z[i]).sum(1)+z+.015];A.put(v,t,hx('#e6c060')*np.where(z<.008,.75,1)[:,None],.95,.32,1,4,np.tile([0,0,1.],(len(v),1)),at=P0[f].mean(0))
    o=A.done(drop);save('raw/caes.bin',h,d,o);return len(o['cp']),len(o['ci'])
def fleur():
    from shapely.geometry import Polygon,LineString,Point;from shapely.ops import unary_union
    y=np.linspace(0,1,30);w=.21*np.sin(np.pi*np.clip(y,0,1)**.75)**.95;mid=Polygon(np.r_[np.c_[w,-.12+y*.8],np.c_[-w,-.12+y*.8][::-1]]).buffer(.012);S=[mid]
    for s in(-1,1):
        c=[(s*.08,-.12),(s*.2,.1),(s*.33,.3),(s*.47,.31),(s*.54,.17),(s*.48,.04),(s*.4,.06)];from scipy.interpolate import splprep,splev
        tk,_=splprep(np.array(c).T,s=0);u=np.linspace(0,1,40);P=np.array(splev(u,tk)).T;S+=[Point(*P[k]).buffer(.035+.055*np.sin(np.pi*min(1,k/39*1.05))) for k in range(40)]
        c=[(s*.03,-.2),(s*.1,-.36),(s*.24,-.42)];S.append(LineString(c).buffer(.05))
    S+=[LineString([(-.24,-.16),(.24,-.16)]).buffer(.055),Polygon([(-.08,-.18),(.08,-.18),(0,-.56)]).buffer(.02)]
    return unary_union(S).buffer(.012).buffer(-.012)
def lilies(poly,size,h=.05,st=.045):
    from shapely.geometry import Point;import shapely
    bx=poly.bounds;g=np.stack(np.meshgrid(np.arange(bx[0],bx[2],st),np.arange(bx[1],bx[3],st)),-1).reshape(-1,2);g[::2,1]+=st*.2;B=[]
    for ring in [poly.exterior]+list(poly.interiors):B.append(np.array([ring.interpolate(x).coords[0] for x in np.arange(0,ring.length,st*.7)]))
    B=np.concatenate(B);pt=shapely.points(g);ok=shapely.contains(poly,pt)&(shapely.distance(poly.boundary,pt)>st*.45);P=np.r_[B,g[ok]];t=Delaunay(P).simplices;c=shapely.points(P[t].mean(1));t=t[shapely.contains(poly.buffer(.004),c)]
    ds=shapely.distance(poly.boundary,shapely.points(P));z=np.sqrt(np.clip(ds/.085,0,1))*h;z[:len(B)]=-.01;return P*size,z*size,t
def joan():
    h,d=load('raw_keep2/joan.bin');a=arr(d);n=len(a['cp']);idx=np.arange(n);tab=(idx>=15633)&(idx<=16892);sk=(idx>=16893)&(idx<=22646);blue=hx('#1c3f8f');k=tab&(a['cc'][:,0]>.5);a['cc'][k,:3]=blue
    # inner side of the strip was a darker gold
    k=tab&(a['cc'][:,0]>a['cc'][:,2]);a['cc'][k,:3]=blue*.5
    A=Add(a,np.where(tab|sk)[0]);poly=fleur();G=hx('#e8b63f')
    def stick(x0,y0,size,back,src):
        P,z,t=lilies(poly,size);q=a['cp'][src];q=q[q[:,2]<.2] if back else q[q[:,2]>.2];K=cKDTree(q[:,:2]);X=np.c_[P[:,0]*(-1 if back else 1)+x0,P[:,1]+y0];dd,i=K.query(X,k=12);w=1/(dd+.08)**2;w/=w.sum(1,keepdims=True);s=-1 if back else 1
        zz=(w*q[i,2]).sum(1);mx=(q[i,2]*s).max(1)*s;zz=zz*.5+mx*.5;v=np.c_[X,zz+s*(z+.012)];col=G*np.where(z<.012*size,.7,1)[:,None];A.put(v,t,col,.95,.34,1,4,np.tile([0,0,float(s)],(len(v),1)))
    for x,y,s in((.45,2.15,.62),(.46,2.95,.62),(.22,3.62,.5)):
        for m in(-1,1):stick(m*x,y,s,False,tab)
    for j,y in enumerate((2.1,2.75,3.4,4.05)):
        for x in((-.5,.5) if j%2==0 else (0,)):stick(x,y,.66,True,tab)
    stick(0,-.75,1.25,False,sk);stick(0,-.75,1.15,True,sk)
    o=A.done(np.zeros(n,bool));save('raw/joan.bin',h,d,o);return len(o['cp']),len(o['ci'])
if __name__=='__main__':print('caes',caesar());print('joan',joan())
