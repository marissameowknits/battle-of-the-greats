"""parts, joints, gaits and the file both games read"""
import numpy as np,struct,json,zlib
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def M(R,p,j):m=np.zeros((3,4));m[:,:3]=R;m[:,3]=np.asarray(p,float)-R@np.asarray(j,float);return m
def mul(A,B):m=np.zeros((3,4));m[:,:3]=A[:,:3]@B[:,:3];m[:,3]=A[:,:3]@B[:,3]+A[:,3];return m
def ap(m,p):return m[:,:3]@np.asarray(p,float)+m[:,3]
I4=np.c_[np.eye(3),np.zeros(3)]
def ik(A,B,T,s):
    """turns for two bones (flat vectors A then B) so that together they reach T. s: which way the joint bends"""
    a,b=np.hypot(*A),np.hypot(*B);d=np.clip(np.hypot(*T),abs(a-b)+1e-3,(a+b)*.999);t=np.arctan2(T[1],T[0]);p=np.arccos(np.clip((a*a+d*d-b*b)/(2*a*d),-1,1));q=np.arccos(np.clip((b*b+d*d-a*a)/(2*b*d),-1,1))
    w=lambda x:(x+np.pi)%(2*np.pi)-np.pi;return w(t+s*p-np.arctan2(A[1],A[0])),w(t-s*q-np.arctan2(B[1],B[0]))
def noise(p,f,seed=0):
    p=np.asarray(p)*f+seed*3.7;q=p+.9*np.sin(p[:,[1,2,0]]*1.7+np.array([1.3,4.1,.7]));q=q+.45*np.sin(q[:,[2,0,1]]*3.1+np.array([2.2,.4,5.1]));return .5+.25*np.sin(q[:,0]*1.3+q[:,1]*.7)+.25*np.sin(q[:,2]*1.9-q[:,1]*1.1)
class Fig:
    """a figure made of parts: v n f rgb ao mat(rough,metal,sway,glow) W(per bone)"""
    def __init__(s,nb):s.nb=nb;s.P=[]
    def add(s,v,f,n=None,rgb=(.5,.5,.5),ao=None,mat=(.7,0,0,0),W=None,bone=0):
        v=np.asarray(v,float);f=np.asarray(f,int);k=len(v)
        if n is None:
            n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(n,f[:,i],c) for i in range(3)];n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        if W is None:W=np.zeros((k,s.nb));W[:,bone]=1
        elif W.shape[1]<s.nb:W=np.c_[W,np.zeros((k,s.nb-W.shape[1]))]
        s.P.append([v,n,f,np.broadcast_to(np.asarray(rgb,float),(k,3)).copy(),np.ones(k) if ao is None else ao,np.broadcast_to(np.asarray(mat,float),(k,4)).copy(),W]);return s.P[-1]
    def tube(s,pts,r,rgb,mat=(.7,0,0,0),bone=0,W=None,k=6,flat=1.,cap=True,closed=False):
        """round (or flat) tube along points. r: one number or one per point"""
        p=np.asarray(pts,float);m=len(p);r=np.broadcast_to(np.asarray(r,float),m);t=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
        u=np.cross(t,[0,0,1.]);bad=np.linalg.norm(u,axis=1)<.2;u[bad]=np.cross(t[bad],[0,1.,0]);u/=np.linalg.norm(u,axis=1)[:,None];w=np.cross(t,u);a=np.arange(k)/k*2*np.pi
        d=u[:,None]*np.cos(a)[None,:,None]*1.+w[:,None]*np.sin(a)[None,:,None]*flat;v=(p[:,None]+d*r[:,None,None]).reshape(-1,3);n=(u[:,None]*np.cos(a)[None,:,None]*flat+w[:,None]*np.sin(a)[None,:,None]).reshape(-1,3);n/=np.linalg.norm(n,axis=1)[:,None]
        f=[]
        for i in range(m if closed else m-1):
            for j in range(k):a0,a1,b0,b1=i*k+j,i*k+(j+1)%k,(i+1)%m*k+j,(i+1)%m*k+(j+1)%k;f+=[[a0,b0,a1],[a1,b0,b1]]
        if cap and not closed:
            for e,o in((0,1),(m-1,-1)):
                c=len(v);v=np.r_[v,v[e*k:e*k+k]];n=np.r_[n,np.repeat((-t[0] if e==0 else t[-1])[None],k,0)]
                for j in range(1,k-1):f.append([c,c+j,c+j+1] if o>0 else [c,c+j+1,c+j])
            if W is not None:W=np.r_[W,W[:1],W[-1:]]
        if W is not None:
            W=np.asarray(W);W=np.r_[np.repeat(W[:m],k,0),np.repeat(W[m:],k,0)]
        f=np.array(f);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (c*n[f[:,0]]).sum()<0:f=f[:,::-1]
        return s.add(v,f,n,rgb,None,mat,W,bone)
    def box(s,c,size,rgb,mat=(.7,0,0,0),bone=0,R=None,W=None,bev=0.):
        x,y,z=np.array(size)/2.;v=[];f=[];n=[]
        for a in range(3):
            for sg in(-1,1):
                b,d=(a+1)%3,(a+2)%3;h=[x,y,z];k=len(v)
                for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):
                    p=[0,0,0];p[a]=sg*h[a];p[b]=i*(h[b]-bev);p[d]=j*(h[d]-bev);v.append(p);q=[0,0,0];q[a]=sg;n.append(q)
                f+=[[k,k+1,k+2],[k,k+2,k+3]] if sg>0 else [[k,k+2,k+1],[k,k+3,k+2]]
        v=np.array(v,float);n=np.array(n,float)
        if R is not None:v=v@R.T;n=n@R.T
        return s.add(v+np.asarray(c,float),f,n,rgb,None,mat,W,bone)
    def lathe(s,prof,c,ax,rgb,mat=(.6,0,0,0),bone=0,k=20,W=None):
        """spins a profile [(along, radius)..] round an axis"""
        ax=np.asarray(ax,float);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0]);u/=np.linalg.norm(u);w=np.cross(ax,u);p=np.array(prof,float);a=np.arange(k+1)/k*2*np.pi;v=[];n=[];f=[]
        for i in range(len(p)-1):
            t=p[i+1]-p[i];q=np.array([-t[1],t[0]]);q/=np.linalg.norm(q)+1e-9;b=len(v)
            for h in(p[i],p[i+1]):
                for g in a:d=u*np.cos(g)+w*np.sin(g);v.append(np.asarray(c)+ax*h[0]+d*h[1]);n.append(ax*q[0]+d*q[1])
            for j in range(k):f+=[[b+j,b+j+1,b+k+1+j],[b+j+1,b+k+2+j,b+k+1+j]]
        v,n,f=np.array(v),np.array(n),np.array(f);cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (cr*n[f[:,0]]).sum()<0:
            if ((n*(v-np.asarray(c))).sum())<0:n=-n
            else:f=f[:,::-1]
        return s.add(v,f,n,rgb,None,mat,W,bone)
    def shell(s,body,where,off,rgb,mat=(.8,0,0,0),edge=None,fine=0):
        """cloth or leather lying on a body. where(v): above zero is covered; the edge is cut cleanly at zero"""
        v,n,f,_,ao,_,W=body;g=where(v).astype(float)
        if where(v).dtype==bool:g=g-.5
        V,N_,A,Ws=[v],[n],[ao],[W];new={};cnt=[len(v)]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in new:
                a,b=k;t=g[a]/(g[a]-g[b]);V.append((v[a]+(v[b]-v[a])*t)[None]);N_.append((n[a]+(n[b]-n[a])*t)[None]);A.append(np.array([ao[a]+(ao[b]-ao[a])*t]));Ws.append((W[a]+(W[b]-W[a])*t)[None]);new[k]=cnt[0];cnt[0]+=1
            return new[k]
        ff=[]
        for t in f[(g[f]>0).any(1)]:
            p=[]
            for q in range(3):
                a,b=t[q],t[(q+1)%3]
                if g[a]>0:p.append(a)
                if (g[a]>0)!=(g[b]>0):p.append(mid(a,b))
            for q in range(1,len(p)-1):ff.append([p[0],p[q],p[q+1]])
        v,n,ao,W=np.concatenate(V),np.concatenate(N_),np.concatenate(A),np.concatenate(Ws);fk=np.array(ff,int)
        for _ in range(8 if fine else 0):
            # printed cloth needs smaller triangles to hold its pattern
            E=np.sort(np.stack([fk[:,[0,1]],fk[:,[1,2]],fk[:,[2,0]]],1),2);ln=np.linalg.norm(v[E[...,0]]-v[E[...,1]],axis=2);lg=ln.argmax(1);bad=ln.max(1)>fine
            if not bad.any():break
            U,iv=np.unique(E.reshape(-1,2),axis=0,return_inverse=True);iv=iv.reshape(-1,3);L_=np.linalg.norm(v[U[:,0]]-v[U[:,1]],axis=1);sp=L_>fine;ids=np.full(len(U),-1);ids[sp]=len(v)+np.arange(sp.sum());a,b=U[sp].T;v=np.r_[v,(v[a]+v[b])/2];q=n[a]+n[b];n=np.r_[n,q/np.linalg.norm(q,axis=1)[:,None]];ao=np.r_[ao,(ao[a]+ao[b])/2];W=np.r_[W,(W[a]+W[b])/2];o=[]
            for t,m in zip(fk,ids[iv]):
                p=[]
                for k in range(3):
                    p.append(t[k])
                    if m[k]>=0:p.append(m[k])
                if len(p)==6:o+=[[p[0],p[1],p[5]],[p[1],p[2],p[3]],[p[5],p[3],p[4]],[p[1],p[3],p[5]]]
                else:
                    c=next((k for k in range(len(p)) if p[k]>=len(v)-sp.sum()),0);p=p[c:]+p[:c];o+=[[p[0],p[k],p[k+1]] for k in range(1,len(p)-1)]
            fk=np.array(o)
        u,ix=np.unique(fk,return_inverse=True);c=np.broadcast_to(np.asarray(rgb,float),(len(v),3)).copy() if not callable(rgb) else rgb(v)
        nv=v[u]+n[u]*off;m=s.add(nv,ix.reshape(-1,3),n[u],c[u],ao[u],mat,W[u]);
        # rim, so the edge has thickness
        e={};g=ix.reshape(-1,3)
        for t in g:
            for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
                if (b,a) in e:del e[(b,a)]
                else:e[(a,b)]=1
        if e:
            E=np.array(list(e));q=np.r_[nv[E[:,0]],nv[E[:,1]],v[u][E[:,0]],v[u][E[:,1]]];h=len(E);i=np.arange(h);s.add(q,np.r_[np.c_[i,i+2*h,i+h],np.c_[i+h,i+2*h,i+3*h]],None,(c[u][np.r_[E[:,0],E[:,1],E[:,0],E[:,1]]]*.8 if edge is None else edge),None,mat,np.r_[W[u][E[:,0]],W[u][E[:,1]],W[u][E[:,0]],W[u][E[:,1]]])
        return m
    def tufts(s,roots,dirs,L,r,rgb,W,sway=.6,seg=6,droop=.5,rng=None,back=(-1,0,0)):
        """locks of hair"""
        rng=rng or np.random.default_rng(1)
        for i,(p,d) in enumerate(zip(np.asarray(roots,float),np.asarray(dirs,float))):
            l=L*(.75+.5*rng.random());q=[p];v=d/np.linalg.norm(d)+rng.normal(0,.1,3)
            for k in range(seg):v=v+np.array([0,-droop/seg,0])+np.asarray(back)*.22;v/=np.linalg.norm(v);q.append(q[-1]+v*l/seg)
            t=np.linspace(0,1,seg+1);rr=r*(1-t**1.6)*(.6+.6*np.minimum(t*5,1))+.0015;c=np.asarray(rgb)*(.65+.7*rng.random());m=s.tube(q,rr,c,(.5,0,0,0),W=np.repeat(W[i][None],seg+1,0),k=4,flat=.45,cap=False);m[5][:,2]=np.repeat(t,4)*sway;m[4]=np.repeat(.45+.55*t,4)
    def save(s,path,frames,scale=1.,extra=None):
        """frames: F x bones x 3 x 4, rest pose to pose"""
        o=0;V,N,C,A,Q,B,Fc=[],[],[],[],[],[],[]
        for v,n,f,c,a,m,w in s.P:V.append(v);N.append(n);C.append(c);A.append(a);Q.append(m);B.append(w);Fc.append(f+o);o+=len(v)
        V,N,C,A,Q,B,Fc=[np.concatenate(x) for x in(V,N,C,A,Q,B,Fc)];V=V*scale;fr=np.array(frames,float);fr[...,3]*=scale
        w=np.argsort(-B,1)[:,:4] if B.shape[1]>=4 else np.argsort(-np.c_[B,np.zeros((len(B),4-B.shape[1]))],1)[:,:4];BB=np.c_[B,np.zeros((len(B),max(0,4-B.shape[1])))];ww=np.take_along_axis(BB,w,1);ww/=ww.sum(1)[:,None];w=np.where(ww<.004,0,w);wq=np.round(ww*255).astype(int);wq[:,0]+=255-wq.sum(1)
        lo=V.min(0);sp=float(np.ptp(V,axis=0).max())+1e-6;u16=np.round((V-lo)/sp*65535).astype('<u2');srgb=lambda x:np.round(np.clip(x,0,1)**(1/2.2)*255).astype('u1')
        h=dict(n=len(V),t=len(Fc),b=B.shape[1],F=len(fr),lo=lo.tolist(),sp=sp,**(extra or {}));j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
        b=struct.pack('<I',len(j))+j+u16.tobytes()+np.round(np.clip(N,-1,1)*127).astype('i1').tobytes()+srgb(C).tobytes()+np.round(np.clip(A,0,1)*255).astype('u1').tobytes()+np.round(np.clip(Q,0,1)*255).astype('u1').tobytes()+w.astype('u1').tobytes()+np.clip(wq,0,255).astype('u1').tobytes();b+=b'\0'*(-len(b)%4)+Fc.astype('<u4').tobytes()+fr.astype('<f4').tobytes()
        z=zlib.compress(b,9);open(path,'wb').write(z);print(path,len(V),'corners',len(Fc),'triangles',round(len(z)/1e3),'KB');return V,N,C,A,Q,B,Fc,fr
def gallop(J,N=16,lift=(.36,.42),reach=((.5,.62),(.56,.5)),off=(0.,.14,.36,.52),st=.27,bob=.05,pitch=.07,neck=(-.34,.12),spine=.16,tail=(-.95,.25),nb=24,extra=None):
    """bones: 0 barrel 1 pelvis 2 neck 3 neck top 4 head | fore R 5-8 L 9-12 | hind R 13-16 L 17-20 | tail 21 22 23
    off: when each foot lands: hind left, hind right, fore left, fore right. st: share of the stride a foot stands"""
    S=lambda x:x*x*(3-2*x);out=[]
    for k in range(N):
        u=k/N;w=2*np.pi;B=[I4]*nb;pt=pitch*np.sin(w*(u-.08));by=bob*np.sin(w*(u-.72));b=B[0]=M(rz(pt),np.array(J['barrel'])+[0,by,0],J['barrel'])
        sp=spine*np.sin(w*(u-.86));B[1]=mul(b,M(rz(sp),J['pelvis'],J['pelvis']))
        nk=neck[0]+neck[1]*np.sin(w*(u-.3));B[2]=mul(b,M(rz(nk*.55),J['neck'],J['neck']));B[3]=mul(B[2],M(rz(nk*.45),J['neck2'],J['neck2']));B[4]=mul(B[3],M(rz(-nk*.75+.1*np.sin(w*(u-.45))),J['head'],J['head']))
        for q,(o,hind,sd) in enumerate(((off[0],1,-1),(off[1],1,1),(off[2],0,-1),(off[3],0,1))):
            z=np.array([1,1,sd]);p=(u-o)%1;fw,bk=reach[0] if hind else reach[1]
            if p<st:x=fw-(fw+bk)*p/st;y=0;fl=0
            else:
                e=(p-st)/(1-st);x=-bk+(fw+bk)*(S(min(1,e*1.08))+.1*np.sin(np.pi*e)*e);y=(lift[0] if hind else lift[1])*np.sin(np.pi*min(1,e*1.0))**1.2;fl=-1.25*np.sin(np.pi*min(1,e*1.25))**1.0 if e<.8 else 0
            if hind:
                i0=13 if sd>0 else 17;hp,sf,hk,ft=[np.array(J[n])*z for n in('hip','st','ho','hf')];H=ap(B[1],hp);T=np.array([hp[0]+x,ft[1]+y]);a,c=ik((sf-hp+ft-hk)[:2],(hk-sf)[:2],T-H[:2],1)
                B[i0]=M(rz(a),H,hp);B[i0+1]=M(rz(c),ap(B[i0],sf),sf);B[i0+2]=M(rz(a),ap(B[i0+1],hk),hk);B[i0+3]=M(rz(a*.25+fl if p>=st else 0.),ap(B[i0+2],ft),ft)
            else:
                i0=5 if sd>0 else 9;sh,el,kn,ft=[np.array(J[n])*z for n in('sh','el','kn','fe')];B[i0]=mul(b,M(rz(.42*x*.9),sh,sh));E=ap(B[i0],el);T=np.array([el[0]+x,ft[1]+y]);a,c=ik((kn-el)[:2],(ft-kn)[:2],T-E[:2],1)
                B[i0+1]=M(rz(a),E,el);B[i0+2]=M(rz(c),ap(B[i0+1],kn),kn);B[i0+3]=M(rz(c*.4+fl if p>=st else 0.),ap(B[i0+2],ft),ft)
        if 't1' in J:
            tl=tail[0]+tail[1]*np.sin(w*(u-.2));B[21]=mul(B[1],M(rz(tl),J['t1'],J['t1']));B[22]=mul(B[21],M(rz(.25*np.sin(w*(u-.4))),J['t2'],J['t2']));B[23]=mul(B[22],M(rz(.3*np.sin(w*(u-.6))),J['t3'],J['t3']))
        if extra:extra(u,B)
        out.append(np.array(B))
    return np.array(out)
def posed(V,N,B,Fr):
    w=B/B.sum(1)[:,None];return np.einsum('vb,bij,vj->vi',w,Fr[:,:,:3],V)+np.einsum('vb,bi->vi',w,Fr[:,:,3]),np.einsum('vb,bij,vj->vi',w,Fr[:,:,:3],N)
