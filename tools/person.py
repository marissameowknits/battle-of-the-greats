import os
from kit import *
MASK={n:np.asarray(Image.open(os.environ.get('MPFB','mpfb2')+f'/src/mpfb/data/textures/mpfb_{n}.jpg').convert('L').resize((1024,1024)),float)/255 for n in['lips','eyelids','fingernails','ears','inside-mouth']}
BQ=FQ[FG=='body'];BT=FT[FG=='body']
# one uv per vertex-corner for the skin mesh
_k=BQ.reshape(-1).astype(np.int64)*100000+BT.reshape(-1);_u,_i=np.unique(_k,return_inverse=True)
SV=_u//100000;SUV=VT[_u%100000];SQ=_i.reshape(-1,4)
def samp(m,uv):return m[np.clip(((1-uv[:,1])*1023).astype(int),0,1023),np.clip((uv[:,0]*1023).astype(int),0,1023)]
EARV=np.zeros(len(V));EARV[SV]=samp(MASK['ears'],SUV)
MB=(W0[:,BI['head']]+W0[:,BI['jaw']])
def uvraster(N=1024):
    t=tri(SQ);uv=SUV*[N,-N]+[0,N];tid=np.full((N,N),-1);bc=np.zeros((N,N,3),np.float32)
    for i,(a,b,c) in enumerate(uv[t]):
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,N-1);y1=min(y1,N-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        l=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;m=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;n=1-l-m;k=(l>-.35)&(m>-.35)&(n>-.35)
        ys,xs=Y[k].astype(int),X[k].astype(int);inside=(l[k]>=0)&(m[k]>=0)&(n[k]>=0);ok=inside|(tid[ys,xs]<0);tid[ys[ok],xs[ok]]=i;bc[ys[ok],xs[ok]]=np.stack([l[k],m[k],n[k]],1)[ok]
    return t,tid,bc
import os,pickle
if not os.path.exists('uv.pkl'):pickle.dump(uvraster(),open('uv.pkl','wb'))
UVR={1024:pickle.load(open('uv.pkl','rb'))}
def uvr(N):
    if N not in UVR:
        if not os.path.exists(f'uv{N}.pkl'):pickle.dump(uvraster(N),open(f'uv{N}.pkl','wb'))
        UVR[N]=pickle.load(open(f'uv{N}.pkl','rb'))
    return UVR[N]
SKC={}
def sheet(d,N):
    """the MakeHuman skin sheet (public domain) closest to this person's age, sex and background"""
    a=d.get('old',0);n='%s_%s_%s'%('young' if a<.2 else 'middleage' if a<.41 else 'old',max(d.get('race',(('caucasian',1),)),key=lambda q:q[1])[0],d['sex'])
    if (n,N) not in SKC:SKC[n,N]=np.asarray(Image.open(SKINS+n+'.png').convert('RGB').resize((N,N),Image.BICUBIC),float)/255
    return SKC[n,N]
def pores(P):
    """small skin cells: distance to the nearest of many jittered points"""
    q=P*34;i=np.floor(q);b=np.full(len(P),9.);c=np.full(len(P),9.)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                k=i+[dx,dy,dz];h=np.sin(k@np.array([127.1,311.7,74.7]))*43758.5453;h2=np.sin(k@np.array([269.5,183.3,246.1]))*43758.5453;h3=np.sin(k@np.array([113.5,271.9,124.6]))*43758.5453
                e=((q-k-np.stack([h-np.floor(h),h2-np.floor(h2),h3-np.floor(h3)],-1))**2).sum(-1);m=e<b;c=np.where(m,b,np.minimum(c,e));b=np.where(m,e,b)
    return np.sqrt(b),np.sqrt(c)
SKINS=os.environ.get('SKINS','skins').rstrip('/')+'/'
class C:
    def __init__(s,d):
        s.d=d;s.v0=morph(d['sex'],d.get('old',0),d.get('race',(('caucasian',1),)),d.get('muscle',.7),d.get('weight',.5),d.get('height',0),d.get('prop',.6),d.get('det',{}))
        for t in('eyebrows-left-down','eyebrows-right-down'):add(s.v0,'expression/units/caucasian/'+t,d.get('scowl',.55))
        s.v=fists(s.v0);s.o=Out();s.hc=[];s.J={b:bone(s.v0,b) for b in SK['bones']}
        el,er=s.J['eye.L'][0],s.J['eye.R'][0];s.E=(el+er)/2;s.ex=el[0]
        t=tri(BQ);s.bn=nrm(s.v,t);u,s.hm=np.unique(BQ[MB[BQ].mean(1)>.3],return_inverse=True);s.head=trimesh.Trimesh(s.v[u],tri(s.hm.reshape(-1,4)),process=False)
        s.hv=s.v[u];s.hn=s.bn[u];s.kd=cKDTree(s.hv);s.top=s.hv[:,1].max();s.hw=np.abs(s.hv[(EARV[u]<.3)&(s.hv[:,1]>s.E[1]+.3),0]).max()
        # clothing base: the smooth body stocking, refined once
        q=FQ[FG=='helper-tights'];u,q=np.unique(q,return_inverse=True);s.tv,s.tq,a=sub(s.v[u],q.reshape(-1,4),W0[u]);s.tW=a/a.sum(1,keepdims=True);s.tn=nrm(s.tv,tri(s.tq));s.sm=s.tn.copy()
        q=FQ[FG=='helper-skirt'];u,q=np.unique(q,return_inverse=True);s.kv,s.kq,a=sub(s.v[u],q.reshape(-1,4),W0[u]);s.kv,s.kq,a=sub(s.kv,s.kq,a);s.kW=a/a.sum(1,keepdims=True);s.kn=nrm(s.kv,tri(s.kq))
        s.par();s.torso=None
    def seg(s,p,a,b):
        d=b-a;return ((p-a)@d)/(d@d)
    def par(s):
        W=s.tW;ar=sum(W[:,BI[k]] for k in('uaL','faL','haL','uaR','faR','haR'));lg=sum(W[:,BI[k]] for k in('thL','shL','ftL','thR','shR','ftR'))
        s.arm=ar;s.leg=lg;L=s.tv[:,0]>0;s.L=L;J=s.J;S=np.zeros(len(W))
        s.limbs={}
        for sd,m in(('L',L),('R',~L)):
            sh,el,wr=J['upperarm01.'+sd][0],J['lowerarm01.'+sd][0],J['wrist.'+sd][0];hp,kn,an=J['upperleg01.'+sd][0],J['lowerleg01.'+sd][0],J['foot.'+sd][0]
            s.limbs[sd]=(sh,el,wr,hp,kn,an)
            a=np.where(s.seg(s.tv,sh,el)<1,np.clip(s.seg(s.tv,sh,el),-.5,1),1+np.clip(s.seg(s.tv,el,wr),0,1.3));l=np.where(s.tv[:,1]>kn[1],np.clip(s.seg(s.tv,hp,kn),-.3,1),1+np.clip(s.seg(s.tv,kn,an),0,1.4))
            S=np.where(m&(ar>.5),a,np.where(m&(ar<=.5)&(lg>.3),l,S))
        s.S=S;s.isarm=ar>.5;s.isleg=(lg>.5)&~s.isarm;s.y=s.tv[:,1]
        s.hip=J['upperleg01.R'][0][1];s.sh=J['upperarm01.R'][0][1];s.nk=J['neck01'][0][1]
    def folds(s,p,amp):
        w=np.stack([vn(p*.8+1),vn(p*.8+5),vn(p*.8+9)],-1)*.5;q=p+w;a=np.clip(1-3.2*np.abs(vn(q*[.8,1.9,.8]+3)),0,1)**1.5;b=np.clip(1-3*np.abs(vn(q*[1.5,3.4,1.5]+9)),0,1)**1.5;return amp*(a*1.1+b*.55+.25*vn(p*[.9,1.3,.9]+20)-.35)
    def cloth(s,sel,off=.07,col='#888888',mat='wool',rough=.85,metal=0,fold=.05,cf=None,torso=False,joint=1):
        """sel: function of the face-centre values -> bool"""
        f=lambda x:x[s.tq].mean(1);m=sel(f(s.isarm.astype(float))>.5,f(s.isleg.astype(float))>.5,f(s.S),f(s.y),s.tv[s.tq].mean(1))
        q=s.tq[m];near=1+joint*(np.exp(-((s.S-1)/.22)**2)*1.3+np.exp(-((s.S-1.9)/.2)**2))*((s.isarm|s.isleg))
        o=off(s) if callable(off) else off
        o=np.where(s.isarm,np.minimum(o,.10+(np.asarray(o)-.10)*.55),o) if np.max(o)<.3 or callable(off) else o
        v=s.tv+s.sm*(o+s.folds(s.tv,fold*near*np.where(s.isarm,.8,np.where(s.isleg,.42,1))))[:,None] if np.ndim(o) or 1 else 0
        c=np.broadcast_to(hexc(col),(len(v),3)).copy()
        if cf:c=cf(v,c)
        c=c*(1+.10*fbm(v*2.2)[:,None])
        v2,q2,c2,w2=compact(v,q,c,s.tW);t=tri(q2);v2,b=smoothedge(v2,t)
        # a turned-in hem so cloth edges look thick
        
        N=nrm(v2,t)
        if len(b):
            u,i=np.unique(b,return_inverse=True);i=i.reshape(-1,2)+len(v2);vi=v2[u]-N[u]*.09;t=np.concatenate([t,np.stack([b[:,1],b[:,0],i[:,0]],1),np.stack([b[:,1],i[:,0],i[:,1]],1)]);v2=np.concatenate([v2,vi]);N=np.concatenate([N,-N[u]*.2+N[u]]);c2=np.concatenate([c2,c2[u]*.6]);w2=np.concatenate([w2,w2[u]])
        s.o.add(v2,t,np.clip(c2,0,1),mat,rough,metal,w2,N)
        if torso:s.base(v)
        return v
    def soles(s,col='#1a120c',mat='leather',rough=.5,metal=0,h=.17,heel=.42,wd=.215):
        """a sole and a heel under each shoe, shaped from the outline of the foot"""
        from scipy.spatial import ConvexHull
        for sd,sg in(('L',1),('R',-1)):
            p=s.tv[s.isleg&(s.S>1.9)&(s.tv[:,0]*sg>0)];y0=p[:,1].min()-.2;q=p[p[:,1]<p[:,1].min()+.5][:,[0,2]];o=q[ConvexHull(q).vertices];c=o.mean(0)
            d=np.linalg.norm(np.roll(o,-1,0)-o,axis=1);u=np.concatenate([[0],np.cumsum(d)]);n=72;t=np.linspace(0,u[-1],n,endpoint=False);o2=np.concatenate([o,o[:1]]);O=np.stack([np.interp(t,u,o2[:,i]) for i in(0,1)],1)
            for _ in range(6):O=.5*O+.25*(np.roll(O,1,0)+np.roll(O,-1,0))
            T=np.roll(O,-1,0)-np.roll(O,1,0);Nn=np.stack([T[:,1],-T[:,0]],1);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
            if ((O-c)*Nn).sum()<0:Nn=-Nn
            O=O+Nn*wd;z=(O[:,1]-O[:,1].min())/np.ptp(O[:,1]);top=y0+h+(heel-h)*np.clip((.335-z)/.03,0,1)+.05*np.clip((z-.8)/.2,0,1)
            lay=[(O-Nn*.05,np.full(n,y0-.05)),(O,np.full(n,y0-.02)),(O+Nn*.012,(y0+top)/2),(O,top),(O-Nn*.03,top+.02),(O-Nn*.16,top+.0)]
            V=np.concatenate([np.stack([a[:,0],y,a[:,1]],1) for a,y in lay]+[[[c[0],y0-.05,c[1]]]]);F=[]
            for k in range(len(lay)-1):
                a=np.arange(n);b=(a+1)%n;F+=[np.stack([k*n+a,k*n+b,(k+1)*n+a],1),np.stack([k*n+b,(k+1)*n+b,(k+1)*n+a],1)]
            a=np.arange(n);F.append(np.stack([(a+1)%n,a,np.full(n,len(V)-1)],1));F=np.concatenate(F);N=nrm(V,F)
            if (N[2*n:3*n,[0,2]]*Nn).sum()<0:F=F[:,::-1];N=-N
            s.o.add(V,F,np.tile(hexc(col),(len(V),1)),mat,rough,metal,rigid('ft'+sd),N)
    def base(s,v):
        f=~(s.isarm[s.tq].mean(1)>.6)&(s.y[s.tq].mean(1)>s.hip-.8);s.torso=trimesh.Trimesh(v,tri(s.tq[f]),process=False);s.tkd=cKDTree(s.tv)
    def near(s,p):return s.tW[s.tkd.query(p)[1]]
    def cast(s,o,d,mesh=None):
        m=mesh or s.torso;loc,ri,_=m.ray.intersects_location(o,d,multiple_hits=True);r=np.full((len(o),3),np.nan);best=np.full(len(o),-1e9)
        for p,i in zip(loc,ri):
            k=(p-o[i])@d[i]
            if k>best[i]:best[i]=k;r[i]=p
        return r
    def ring(s,y0,y1,off=.05,col='#7a4322',mat='leather',rough=.6,metal=0,tilt=0,prof=None,mesh=None,W=None,cf=None,zc=None,n=84,sag=0,thick=.05):
        neck=mesh is None and y0>s.nk-.4
        if neck:
            m=(W0[:,BI['neck']][BQ].mean(1)>.25)|((np.abs(s.v[BQ].mean(1)[:,0])<.85)&(np.abs(s.v[BQ].mean(1)[:,1]-s.nk)<.9)&(s.v[BQ].mean(1)[:,1]>s.nk-.75));mesh=s.neckm=trimesh.Trimesh(s.v,tri(BQ[m]),process=False);zc=s.J['neck01'][0][2]-.05
        th=np.arange(n)/n*2*np.pi;ys=np.linspace(0,1,7);P=[]
        zc=zc if zc is not None else (.1 if mesh is None else s.E[2]-.85)
        for u in ys:
            y=y0+(y1-y0)*u+tilt*np.cos(th)-sag*np.cos(th)**2*(np.cos(th)>0);o=np.stack([th*0,y,th*0+zc],1);d=np.stack([np.sin(th),th*0,np.cos(th)],1);p=s.cast(o,d,mesh)
            bad=np.isnan(p[:,0])
            if bad.all():p=o+d*1.
            elif bad.any():
                r=np.linalg.norm(p-o,axis=1);r[bad]=np.interp(th[bad],th[~bad],r[~bad],period=2*np.pi);p=o+d*r[:,None]
            P.append(p)
        P=np.array(P);r=np.linalg.norm(P-np.array([0,0,zc])*[1,0,1]-P*[0,1,0],axis=2).max(0) if mesh is None and y1-y0<.6 else None
        cen=P.copy();cen[...,0]=0;cen[...,2]=zc;d=P-cen;l=np.linalg.norm(d,axis=2,keepdims=True)
        if r is not None:l=np.maximum(l,r[None,:,None]*.985)
        b=(np.sin(ys*np.pi)**.35 if prof is None else np.interp(ys,*prof))
        if neck:l=np.minimum(l,1.02*np.median(l)+.12)
        d=d/np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-6);P=cen+d*(l+off+thick*b[:,None,None]);P[0]-=d[0]*.08;P[-1]-=d[-1]*.08
        v=P.transpose(1,0,2).reshape(-1,3);t=tri(grid(n,7,True));c=np.broadcast_to(hexc(col),(len(v),3)).copy()
        if cf:c=cf(v,c)
        s.o.add(v,t,c,mat,rough,metal,s.near(v) if W is None else rigid(W));return P
    def limb(s,sd,kind,t0,t1,off,col,mat='leather',rough=.6,metal=0,prof=None,thick=.05,W=None):
        """band around an arm or leg; t runs 0..1..2 along the two bones"""
        sh,el,wr,hp,kn,an=s.limbs[sd];a,b,c=(sh,el,wr) if kind=='arm' else (hp,kn,an);n=28;ys=np.linspace(0,1,7);th=np.arange(n)/n*2*np.pi;Q=[]
        f=(s.isarm if kind=='arm' else s.isleg)[s.tq].all(1)&(s.L[s.tq].mean(1)>.5 if sd=='L' else s.L[s.tq].mean(1)<.5);M=trimesh.Trimesh(s.tv+s.sm*.02,tri(s.tq[f]),process=False)
        for u in ys:
            t=t0+(t1-t0)*u;p,d=(a+(b-a)*t,b-a) if t<1 else (b+(c-b)*(t-1),c-b);d=d/np.linalg.norm(d);A=np.cross(d,[0,0,1.]);A/=np.linalg.norm(A);B=np.cross(d,A)
            D=np.outer(np.cos(th),A)+np.outer(np.sin(th),B);h=s.cast(np.repeat(p[None],n,0),D,M);r=np.linalg.norm(h-p,axis=1);r=np.where(np.isnan(r),np.nanmedian(r) if not np.isnan(r).all() else .4,r);k=np.sin(u*np.pi)**.35 if prof is None else np.interp(u,*prof)
            Q.append(p+D*(r+off+thick*k-(.08 if u in(0,1) else 0))[:,None])
        v=np.array(Q).transpose(1,0,2).reshape(-1,3);t=orient(v,tri(grid(n,7,True)));s.o.add(v,t,hexc(col),mat,rough,metal,s.near(v) if W is None else rigid(W))
    def strip(s,pts,w,th=.05,col='#cccccc',mat='wool',rough=.8,metal=0,back=False,n=40,taper=None,cf=None):
        p=np.array(pts,float);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);u=np.linspace(0,L[-1],n);P=np.stack([np.interp(u,L,p[:,k]) for k in(0,1)],1)
        for _ in range(3):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.stack([-T[:,1],T[:,0]],1);ww=w*np.interp(np.linspace(0,1,n),*(taper or([0,1],[1,1])));R=[]
        for k,h in((-1,-.02),(-1,th),(-.5,th*1.25),(0,th*1.35),(.5,th*1.25),(1,th),(1,-.02)):
            q=P+N*(ww*k/2)[:,None];o=np.stack([q[:,0],q[:,1],q[:,0]*0],1);d=np.tile([0,0,-1. if back else 1.],(n,1));o[:,2]=.1;hit=s.cast(o,d);z=hit[:,2];g=~np.isnan(z)
            if g.any():z=np.interp(np.arange(n),np.arange(n)[g],z[g])
            else:z=z*0+1
            R.append(np.stack([q[:,0],q[:,1],z+(-h if back else h)],1))
        R=np.array(R);v=R.reshape(-1,3);t=tri(grid(7,n));t=t[:,::-1] if back else t
        v0=v[t[:,0]];nn=np.cross(v[t[:,1]]-v0,v[t[:,2]]-v0).sum(0)
        if nn[2]*(-1 if back else 1)<0:t=t[:,::-1]
        c=np.broadcast_to(hexc(col),(len(v),3)).copy()
        if cf:c=cf(v,c)
        s.o.add(v,t,c,mat,rough,metal,s.near(v));return R
    def at(s,x,y,back=False):
        h=s.cast(np.array([[x,y,.1]]),np.array([[0,0,-1. if back else 1.]]))[0];return h if not np.isnan(h[0]) else np.array([x,y,1.])
    def buttons(s,pts,r=.07,col='#e2b23a',mat='metal',rough=.3,metal=1):
        for x,y in pts:
            p=s.at(x,y);v,t=ball(p+[0,0,.07],[r,r,r*.55],12,8);s.o.add(v,t,hexc(col),mat,rough,metal,s.near(p[None])[0])
    def plate(s,sd,layers,col,rough=.35,metal=1,mat='metal',size=.62,drop=.3,trim=None):
        sh,el=s.limbs[sd][:2];d=(el-sh)/np.linalg.norm(el-sh);x=1 if sd=='L' else -1
        for i in range(layers):
            a=np.linspace(.05,1.75-.12*i,9);r=size*(1+.02*(layers-i));v,t=lathe(np.stack([np.sin(a)*r,np.cos(a)*r*.62],1),28,1,1.12)
            v[:,1]+=.0;up=np.array([x*.62,.78,0]);ax=np.cross([0,1,0],up);R=rotm(ax,np.arccos(up[1]/np.linalg.norm(up)));v=v@R.T+sh+d*(i*drop+.12)+np.array([0,.02,0]);t=orient(v,t)
            c=np.broadcast_to(hexc(col),(len(v),3)).copy()
            if trim:c[np.tile(np.arange(9),28)>=8]=hexc(trim)
            w=rigid('ua'+sd)*(.45+.18*i)+rigid('chest')*(.55-.18*i);s.o.add(v,t,c,mat,rough,metal,w/w.sum())
    def skirt(s,y1,col,flare=0,mat='wool',rough=.9,fold=.09,off=.1,nf=17,cf=None,part=None,W=None,y0=None,metal=0,slits=0,wide=0):
        """part: function(angle)->bool keeps some of the cloth, angle 0 = front"""
        v=s.kv.copy();y=v[:,1];top=y0 if y0 is not None else s.hip+1.1;t=np.clip((top-y)/max(top-y1,.1),0,1);th=np.arctan2(v[:,0],v[:,2]);h=np.stack([np.sin(th),0*th,np.cos(th)],1)
        wob=np.sin(th*nf+vn(np.stack([th*2,y*.3,th*0],1))*2.4+1.2*np.sin(y*.5))
        if slits:wob=np.sign(wob)*np.abs(wob)**.5
        v+=h*(off+flare*t**1.2+wide*np.abs(np.sin(th))**1.6*np.sin(np.clip(t*3.4,0,1.5708))+fold*(.25+t)*wob+.04*vn(v*3))[:,None]
        f=(y[s.kq].mean(1)>y1)&(y[s.kq].mean(1)<top);
        if part:f&=part(np.arctan2(v[s.kq].mean(1)[:,0],v[s.kq].mean(1)[:,2]),y[s.kq].mean(1))
        c=np.broadcast_to(hexc(col),(len(v),3)).copy()*(1+.12*(wob*.5)[:,None])
        if cf:c=cf(v,c,t,th)
        w=s.kW.copy()
        # blend left and right legs near the middle so long skirts stay whole
        m=.5+.5*np.tanh(v[:,0]/.75);thg=np.clip((s.hip+.9-y)/1.6,0,1);k=s.J['lowerleg01.R'][0][1];sh=ss(k+.9,k-1.2,y);w[:]=0;w[:,BI['pelvis']]=1-thg
        for n,q in(('L',m),('R',1-m)):w[:,BI['th'+n]]=thg*q*(1-sh);w[:,BI['sh'+n]]=thg*q*sh
        if W=='tail':
            w[:]=0;a=ss(s.hip+.4,y1,y);w[:,BI['pelvis']]=1-np.clip(a*2.2,0,1);w[:,BI['tail1']]=np.clip(a*2.2,0,1)*(1-ss(.45,1,a));w[:,BI['tail2']]=np.clip(a*2.2,0,1)*ss(.45,1,a)
        v2,q2,c2,w2=compact(v,s.kq[f],c,w);t2=tri(q2);v2,_=smoothedge(v2,t2,8);N=nrm(v2,t2);n=len(v2)
        s.o.add(np.concatenate([v2,v2-N*.05]),np.concatenate([t2,t2[:,::-1]+n]),np.clip(np.concatenate([c2,c2*.55]),0,1),mat,rough,metal,np.concatenate([w2,w2]),np.concatenate([N,-N]),1)
    def cape(s,col,y1,wid=2.3,mat='wool',lin='#5a0f1c',trim=None):
        nu,nv=60,40;u=np.linspace(-1,1,nu)[:,None];t=np.linspace(0,1,nv)[None];x=u*(1.75+(wid-1.75)*t);y=s.sh+.55-.35*np.abs(u)**2*(1-t)+(y1-s.sh)*t*1.0+0*u;z=-.95-.35*(1-np.abs(u)**3)-.9*t**1.3+.75*np.abs(u)**4*(1-t)
        z=z+(.06+.2*t)*np.sin(u*17+1.5*np.sin(t*4))+.05*vn(np.stack([x*2,y,x*0],-1));v=np.stack([x+0*t,y,z],-1).reshape(-1,3);q=grid(nu,nv);tt=tri(q);N=nrm(v,tt)
        if N[:,2].mean()>0:tt=tt[:,::-1];N=-N
        T=np.broadcast_to(t,(nu,nv)).reshape(-1);w=np.zeros((len(v),len(BN)));a=ss(.0,.3,T);b=ss(.35,1,T);w[:,BI['chest']]=1-a;w[:,BI['tail1']]=a*(1-b);w[:,BI['tail2']]=a*b
        c=np.broadcast_to(hexc(col),(len(v),3)).copy()
        if trim:c[(T>.965)]=hexc(trim)
        n=len(v);s.o.add(np.concatenate([v,v-N*.06]),np.concatenate([tt,tt[:,::-1]+n]),np.concatenate([c,np.broadcast_to(hexc(lin),c.shape)]),mat,.85,0,np.concatenate([w,w]),np.concatenate([N,-N]),2)
        s.capekeep=True
    # ----- head -----
    def rel(s,p):return p-s.E
    def scalp(s,p,front=.74,side=.0,temple=.36):
        r=s.rel(p);L=np.interp(r[...,2],[-1.9,-1.25,-1.02,-.98,-.74,-.55,-.2,.3],[-.72,-.68,-.5,.1,-.05-side,temple,front*.86,front]);return r[...,1]-L
    def roots(s,n,mask,seed=0):
        r=np.random.default_rng(seed);T=s.head.triangles;ar=s.head.area_faces;c=T.mean(1);w=ar*np.clip(mask(c),0,1);i=r.choice(len(ar),n,p=w/w.sum());a=r.random((n,2));k=a.sum(1)>1;a[k]=1-a[k];p=T[i,0]+(T[i,1]-T[i,0])*a[:,:1]+(T[i,2]-T[i,0])*a[:,1:];return p,s.head.face_normals[i]
    def hair(s,n,mask,L,dirf,col,w=.16,seg=8,grav=.0,curl=0,cf=2.,clear=.05,lift=.5,var=.18,seed=0,bone='head',tail=None,jit=.12,push=True,guard=True):
        n=int(n*1.25);r=np.random.default_rng(seed+11);p,nn=s.roots(n,mask,seed);p=p-nn*.03;P=[p.copy()];ln=(L(p) if callable(L) else np.full(n,float(L)))*r.uniform(.75,1.12,n);st=ln/(seg-1);ph=r.random(n)*6.3;d0=nn;D=None;root=p.copy();layer=r.random(n)
        side=None
        for k in range(1,seg):
            t=k/(seg-1);g=dirf(p,root,t);g=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)+np.array([0,-grav*t,0])+jit*(np.stack([vn(root*6+3),vn(root*6+7),vn(root*6+11)],1));l=lift*max(0,1-t*3.2);g=g*(1-l)+nn*l;g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
            sd=np.cross(g,s.rel(p)+[0,0,.8]);sd/=np.maximum(np.linalg.norm(sd,axis=1,keepdims=True),1e-6);p=p+g*st[:,None]
            if push:
                dd,j=s.kd.query(p);h=((p-s.hv[j])*s.hn[j]).sum(1);c=clear*(1+2.2*layer)*(min(1,t*3));m=(h<c)&(dd<.7);p[m]+=(s.hn[j]*(c-h)[:,None])[m]
            if guard:
                rr=s.rel(p);m=(rr[:,2]>-.45)&(rr[:,1]<.56)&(np.abs(rr[:,0])<.74);p[m,0]=s.E[0]+np.where(root[m,0]>=0,1,-1)*(np.abs(rr[m,0])*.45+.74*.55)
            q=p+sd*(curl*np.sin(t*cf*6.28+ph)*min(1,t*2.5))[:,None]+np.cross(sd,g)*(curl*.6*np.cos(t*cf*6.28+ph)*min(1,t*2.5))[:,None];P.append(q)
        P=np.stack(P,1);c0=hexc(col);sh=1+var*r.normal(size=n);tone=np.clip(c0[None]*sh[:,None],0,1)
        wt=np.zeros((n,seg)) if tail is None else np.clip((s.E[1]-tail-P[...,1])/1.6,0,1)
        s.hc.append(dict(P=P,c=tone,w=np.full(n,w)*r.uniform(.55,1.,n),b=BI[bone],wt=wt))
    def brows(s,col,n=130,thick=1.,ang=.0,L=.16,up=.0):
        n=int(n*1.7);L=L*.6
        r=np.random.default_rng(3);P=[]
        for sd in(1,-1):
            u=r.random(n);x=s.E[0]+sd*(.10+.44*u);y=s.E[1]+.21+up+.09*np.sin(u*2.4)-ang*(1-u)*.12+r.normal(size=n)*.022*thick*(1.25-u);o=np.stack([x,y,np.full(n,4.)],1);h=s.head.ray.intersects_location(o,np.tile([0,0,-1.],(n,1)),multiple_hits=False);p=np.zeros((n,3));p[h[1]]=h[0];ok=p[:,2]!=0
            d=np.stack([sd*np.ones(n),.55-u*1.05,-.35-u*.5],1);d/=np.linalg.norm(d,axis=1,keepdims=True);t=np.linspace(0,1,5);Q=p[:,None]+[0,0,.012]+d[:,None]*t[None,:,None]*L*r.uniform(.7,1.2,(n,1,1))*thick**.5
            for k in range(1,5):
                dd,j=s.kd.query(Q[:,k]);hh=((Q[:,k]-s.hv[j])*s.hn[j]).sum(1);m=hh<.018;Q[m,k]+=s.hn[j[m]]*(.018-hh[m])[:,None]
            P.append(Q[ok])
        P=np.concatenate(P);s.hc.append(dict(P=P,c=np.clip((hexc(col)*.78+.13)*(1+.28*r.normal(size=(len(P),1))),0,1),w=np.full(len(P),0.0085*thick**.5),b=BI['head'],wt=np.zeros(P.shape[:2]),brow=1))
    def beardmask(s,lo=-.2,cheek=.0,mus=True,jaw=True,chin=False):
        """region of the face where a beard grows"""
        def f(p):
            r=s.rel(p);x=np.abs(r[:,0]);y=r[:,1];z=r[:,2];my=s.my-s.E[1];lip=(x<.27)&(np.abs(y-my)<.1)
            line=np.interp(x,[0,.28,.42,.62,.72],[my+.23,my+.17,my+.16+cheek,-.22+cheek,.0]);b=(y<line)&(y>my-.95)&(z>-1.02);ch=(x<.24)&(y<my-.1)
            up=(y>my+.02)&(x<.36);m=(b&~up if jaw else b&False)|(up&b if mus else b&False)
            if chin:m=(m&up)|(b&ch)
            return (m&~lip).astype(float)
        return f
    @property
    def my(s):
        if not hasattr(s,'_my'):
            m=np.zeros(len(V));m[SV]=samp(MASK['lips'],SUV);i=m>.5;s._my=s.v[i,1].mean();s.mz=s.v[i,2].max()
        return s._my
    def eyes(s,iris='#5a3518'):
        s.lash=[]
        for sd in 'LR':
            c=s.J['eye.'+sd][0];g=np.unique(FQ[FG=='helper-%s-eye'%sd.lower()]);pts=s.v0[g];c=(pts.min(0)+pts.max(0))/2;r=(pts[:,0].max()-pts[:,0].min())/2;c[2]=pts[:,2].max()-r
            a=np.concatenate([np.linspace(0,.2,5),np.linspace(.22,.24,2),np.linspace(.27,.46,8),np.linspace(.485,.52,2),np.linspace(.6,np.pi,12)]);rr=r*(1+.045*np.exp(-(a/.42)**4));v,t=lathe(np.stack([np.sin(a)*rr,np.cos(a)*rr],1),36);v=v[:,[0,2,1]]*[1,1,1];
            A=np.tile(a,36);th=np.repeat(np.arange(36),len(a));ic=hexc(iris);fib=1+.35*np.sin(th*7.3)*np.sin(th*2.1);c3=np.where((A<.21)[:,None],.012,np.where((A<.47)[:,None],ic*(.55+1.0*ss(.44,.26,A)[:,None])*fib[:,None],np.where((A<.53)[:,None],np.array([.25,.2,.2]),np.array([.80,.76,.73])-[.0,.12,.12]*(ss(.8,1.4,A)[:,None]))))
            up=ss(.05,.8,v[:,1]/r);sd_=ss(.45,.95,np.abs(v[:,0])/r);wh=(A>.5)[:,None];c3=np.where(wh,np.asarray(c3)*np.array([.93,.90,.86])*(1-.42*up-.1*sd_)[:,None]*(1-sd_[:,None]*np.array([0,.18,.2])),np.asarray(c3)*(1-.45*up)[:,None]);v=v+c;t=orient(v,t);s.o.add(v,t,np.clip(c3,0,1),'flat',.03,0,rigid('e'+sd),nrm(v,t))
        for n in FG_L:
            q=FQ[FG==n];li,q=np.unique(q,return_inverse=True);v=s.v0[li];q=q.reshape(-1,4);ec=s.J['eye.'+('L' if '-l-' in n else 'R')][0];
            if v[:,1].mean()<ec[1]:continue
            dd,_=s.kd.query(v);rt=dd<.035;tr=cKDTree(v[rt]).query(v)[1] if rt.sum()>3 else np.arange(len(v));v=v+(v[rt][tr]-v)*.42 if rt.sum()>3 else v;s.lash.append((s.o.n,np.concatenate([li,li])));t=tri(q);s.o.add(np.concatenate([v,v]),np.concatenate([t,t[:,::-1]+len(v)]),[.03,.02,.02],'flat',.7,0,rigid('head'))
        for n in('helper-upper-teeth','helper-lower-teeth'):
            q=FQ[FG==n];v,q=compact(s.v0,q);s.o.add(v,tri(q),[.78,.74,.66],'flat',.25,0,rigid('head' if 'upper' in n else 'jaw'))
    # ----- output -----
    def skin(s,keep):
        W=W0;p=s.v;ar=sum(W[:,BI[k]] for k in('uaL','faL','haL','uaR','faR','haR'))>.5
        S=np.zeros(len(V))
        for sd,m in(('L',p[:,0]>0),('R',p[:,0]<=0)):
            sh,el,wr,hp,kn,an=s.limbs[sd];a=np.where(s.seg(p,sh,el)<1,np.clip(s.seg(p,sh,el),-.5,1),1+np.clip(s.seg(p,el,wr),0,2));l=np.where(p[:,1]>kn[1],np.clip(s.seg(p,hp,kn),-.3,1),1+np.clip(s.seg(p,kn,an),0,2));S=np.where(m&ar,a,np.where(m&~ar&(p[:,1]<s.hip+.2),l,S))
        f=lambda x:x[BQ].mean(1);y=f(p[:,1]);m=keep(f(ar.astype(float))>.5,(y<s.hip)&(f(ar.astype(float))<=.5),f(S),y)
        # the head gets twice the detail: one smoothing step that still passes through the original points
        hm_=m&(y>s.nk-.75)&(f(ar.astype(float))<.05);P2=p+0;nn0=nrm(p,tri(BQ))
        def smooth(p,Q):
            u,i=np.unique(Q,return_inverse=True);i=i.reshape(-1,4);x=p[u];e=np.sort(np.stack([i,np.roll(i,-1,1)],2).reshape(-1,2),1);w,ct=np.unique(e,axis=0,return_counts=True);bd=np.zeros(len(u),bool);bd[w[ct==1].reshape(-1)]=1
            a=x.copy()
            for _ in range(2):a=a+(x-sub(a,i,x)[0][:len(u)])*.85*(~bd)[:,None]
            v,q,_=sub(a,i,x);v[:len(u)][bd]=x[bd];k=np.nonzero(ct==1)[0];v[len(u)+k]=x[w[k]].mean(1);return v,q
        hv,hq=smooth(p,BQ[hm_]);hn=nrm(hv,tri(hq))
        sq=SQ[hm_];u,i=np.unique(sq,return_inverse=True);i=i.reshape(-1,4);_,q3,_=sub(p[SV[u]],i,np.zeros((len(u),1)));nq=q3.max()+1;pos=np.zeros((nq,3));nor=np.zeros((nq,3));pos[q3.reshape(-1)]=hv[hq.reshape(-1)];nor[q3.reshape(-1)]=hn[hq.reshape(-1)]
        q=SQ[m&~hm_];u2,i2=np.unique(q,return_inverse=True);i2=i2.reshape(-1,4)
        def lift(XV=None,XS=None):
            """carry a value given per body point (XV) or per texture point (XS) to the finer mesh"""
            A=(XV[SV] if XS is None else XS).astype(float);return np.concatenate([sub(p[SV[u]],i,A[u])[2],A[u2]])
        s.sk=dict(v=np.concatenate([pos,p[SV[u2]]]),t=np.concatenate([tri(q3),tri(i2)+nq]),N=np.concatenate([nor,nn0[SV[u2]]]),uv=lift(XS=SUV),W=lift(W0),lift=lift)
    def paint(s,*a,**k):
        s._paint(2048,*a,**k);s.tex2=s.tex;s._paint(1024,*a,**k)
    def _paint(s,N,base,lips='#a35a4e',red=1.,hairc=None,front=.74,temple=.36,stub=0,stubc='#3a2a22',wr=0,freck=0,kohl=0,blush=.0,scalpon=True):
        RT,TID,BC=uvr(N);Q=N-1;P=np.zeros((N,N,3));m=TID>=0;t=RT[TID[m]];pv=s.v0[SV];P=(pv[t]*BC[m][...,None]).sum(1);r=s.rel(P);x=np.abs(r[:,0]);y=r[:,1];z=r[:,2];b=hexc(base);c=np.tile(b,(len(P),1));hd=(MB[SV][t]*BC[m]).sum(1)>.4;my=s.my-s.E[1]
        ph=sheet(s.d,N)[m];fc=samp(MASK['lips'],np.stack([np.nonzero(m)[1]/Q,1-np.nonzero(m)[0]/Q],1))*0>1;ux=np.nonzero(m)[1]/Q;uy=np.nonzero(m)[0]/Q;fc=(ux>.86)&(ux<.905)&(np.abs(uy-.483)>.03)&(np.abs(uy-.483)<.09);LM=np.array([.3,.59,.11]);nb=(ux<.62)&(uy<.75)
        def even(q,ref,k,kc):
            mu=np.median(q[ref],0);l=(q@LM)/(mu@LM);ch=(q/np.maximum(q@LM,1e-3)[:,None])/(mu/(mu@LM));return (np.clip(l,.32,1.35)**k)[:,None]*np.clip(ch,.72,1.35)**kc,l
        ra,lum=even(ph,fc,.8,.6);bd,_=even(ph,nb,.7,.5);c*=np.where(hd[:,None],ra,bd);p1,p2=pores(P);c*=(1+.035*fbm(P*3.1,4)+.03*vn(P*14)-.05*ss(.34,.08,p1)+.02*vn(P*60))[:,None]
        def tint(k,h,a):nonlocal c;k=np.clip(k*a,0,1)[:,None];c=c*(1-k)+hexc(h)*k
        rd='#b04a3a' if b.mean()>.45 else '#6a2a20'
        g=lambda cx,cy,sx,sy:np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)*hd*(z>-.6)
        tint(g(0,-.42,.17,.2),rd,.17*red);tint(g(.42,-.42,.24,.2),rd,.13*red+blush*.8);tint(g(0,my-.42,.2,.14),rd,.06*red);tint(samp(MASK['ears'],np.stack([np.nonzero(m)[1]/Q,1-np.nonzero(m)[0]/Q],1)),rd,.14*red)
        tint(g(.29,-.02,.26,.16),'#5a3038',.10);tint(g(.27,-.24,.2,.07),'#5a3a4a',.05+.16*wr)
        uvp=np.stack([np.nonzero(m)[1]/Q,1-np.nonzero(m)[0]/Q],1);lp=samp(MASK['lips'],uvp);tint(lp*(.85+.25*vn(P*[30,4,30])),lips,.46);tint(np.exp(-((y-my)/.022)**2)*(x<.27)*hd*(z>.0),'#3a1512',.4);tint(samp(MASK['inside-mouth'],uvp),'#5a1a1a',.8)
        tint(samp(MASK['fingernails'],uvp),'#e0b8a4',.4)
        kn=np.clip(vn(P*5),0,1);tint((~hd)*kn*.5,rd,.09*red)
        if freck:tint(ss(.5,.72,vn(P*24))*g(.3,-.3,.5,.3),'#8a5030',freck*.75)
        tint(ss(.80,.86,vn(P*21+50))*hd,'#6a3a28',.30)
        if stub:
            bm=(y<np.interp(x,[0,.28,.42,.62,.75],[my+.26,my+.2,my+.18,-.2,.05]))&(y>my-1.0)&(z>-1.0)&(lp<.3);ed=np.interp(x,[0,.28,.42,.62,.75],[my+.26,my+.2,my+.18,-.2,.05]);bm=bm*ss(0,.2,ed-y+.06*vn(P*7))*ss(-1.0,-.8,z);tint(bm*(.75+.5*np.random.default_rng(0).random(len(P))),stubc,stub)
        if kohl:tint(np.exp(-((y+.0)/.085)**2)*np.exp(-((x-.30)/.24)**2)*hd*(z>-.35),'#120c12',.95);tint(np.exp(-((y-.015-.12*(x-.4))/.03)**2)*(x>.4)*(x<.72)*hd,'#120c12',.95);tint(np.exp(-((y-.13)/.06)**2)*np.exp(-((x-.30)/.2)**2)*hd*(z>-.3),'#1f7f86',.8)
        if hairc and scalpon:
            sc=ss(-.05,.16,s.scalp(P,front,0,temple)+.05*vn(P*9))*hd;tint(sc,hairc,.93)
        # height for wrinkles and pores becomes a normal map
        h=np.zeros((N,N));w=.05*fbm(P*26,2)+.085*np.minimum(p1,.6)+.03*np.minimum(p2-p1,.4)+.22*np.where(hd,np.clip(lum-1,-.3,.1),0)
        if wr:
            f=lambda q,k:-(np.exp(-((((q*k)%1)-.5)/.16)**2));wob=.05*vn(P*3.1)
            w+=.27*wr*(f(y+wob+.05*x*x,7.5)*g(0,.56,.6,.26)*1.6+f(np.hypot(x-.27,(y+.02)*1.1)+wob*.5,11)*g(.62,.0,.14,.24)*1.2+f(y+wob*.6-.3*x,13)*g(.3,-.24,.2,.1)*.9)
            for s0 in(.0,):w-=wr*.55*np.exp(-((x-(.2+.15*np.clip((-.3-y)/.62,0,1))-wob*.6)/.026)**2)*((y<-.3)&(y>my-.16))*hd*(z>-.6)
            w-=wr*.5*np.exp(-((x-.055)/.018)**2)*((y>.12)&(y<.36))*hd*(z>0)
        h[m]=w;im=np.zeros((N,N,3));im[...]=b;im[m]=np.clip(c,0,1)
        gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);nm=np.stack([-gx*2.2*N/1024,gy*2.2*N/1024,np.ones((N,N))],-1);nm/=np.linalg.norm(nm,axis=2,keepdims=True);e=~(m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1));nm[e]=[0,0,1]
        s.tex=(Image.fromarray((im*255).astype(np.uint8)),Image.fromarray(((nm*.5+.5)*255).astype(np.uint8)))
FG_L=['helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2']
MAT['flat']=8
def ao(meshes):
    """ambient occlusion by casting rays over the whole figure"""
    V_=np.concatenate([m['v'] for m in meshes]);N_=np.concatenate([m['N'] for m in meshes]);T=[];n=0
    for m in meshes:T.append(m['t']+n);n+=len(m['v'])
    M=trimesh.Trimesh(V_,np.concatenate(T),process=False);r=np.random.default_rng(2);K=36;hit=np.zeros(len(V_));u=r.normal(size=(K,3));u/=np.linalg.norm(u,axis=1,keepdims=True)
    for k in range(K):
        d=N_*1.02+u[k];d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6);loc,i,_=M.ray.intersects_location(V_+N_*.03,d,multiple_hits=False);L=np.linalg.norm(loc-V_[i],axis=1);hit[i]+=np.clip(1-L/3.2,0,1)
    a=1-hit/K;out=[];n=0
    for m in meshes:out.append(np.clip(a[n:n+len(m['v'])],0,1)**1.25);n+=len(m['v'])
    return out
def top3(W):
    i=np.argsort(-W,1)[:,:3];w=np.take_along_axis(W,i,1);w/=w.sum(1,keepdims=True);q=np.round(w*255).astype(int);q[:,0]=255-q[:,1]-q[:,2];return i.astype(np.uint8),q.astype(np.uint8)
