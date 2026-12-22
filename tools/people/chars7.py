from chars4 import *
import chars
def marble(c,half=True):
    """turn part of the skin picture to pale marble, with gold in the cracks"""
    def one(N,T):
        RT,TID,BC=uvr(N);m=TID>=0;P=(c.v0[SV][RT[TID[m]]]*BC[m][...,None]).sum(1);r=c.rel(P);hd=(MB[SV][RT[TID[m]]]*BC[m]).sum(1)>.2
        q=P+.35*np.stack([vn(P*1.7),vn(P*1.7+9),vn(P*1.7+17)],-1)
        e=r[:,0]-(.06+.17*vn(P*1.9+3)+.07*vn(P*6)+.1*np.sin(r[:,1]*4.)) if half else np.full(len(P),1.)
        k=ss(-.012,.012,e)*np.where(hd,1,(P[:,0]>0)*1. if half else 1.)
        cell=np.random.default_rng(6).normal(size=(4000,3))
        def crack(f,o,w):a=np.abs(vn(q*f+o));return np.clip(1-a/w,0,1)
        v1=crack(1.2,2,.10);v2=crack(2.9,31,.09)
        im=np.asarray(T[0]).astype(float)/255;c0=im[m];g=c0@np.array([.3,.59,.11]);g=g/np.median(g)
        mb=np.clip(np.array([.80,.785,.755])*(.62+.38*np.clip(g,.3,1.3))[:,None]-np.array([.2,.19,.16])*(v2**2*.55)[:,None],0,1)
        gl=np.maximum(ss(.35,.8,v1),np.exp(-(e/.022)**2)*hd*half);mb=mb*(1-gl[:,None])+np.array([.93,.66,.22])*gl[:,None]
        im[m]=c0*(1-k[:,None])+mb*k[:,None];gx=np.exp(-(e/.022)**2)*hd*half;im[m]=im[m]*(1-gx[:,None])+np.array([.93,.66,.22])*gx[:,None]
        return Image.fromarray((im.clip(0,1)*255).astype(np.uint8)),T[1]
    c.tex=one(1024,c.tex);c.tex2=one(2048,c.tex2)
# ---------------------------------------------------------------- the Curator: invented, no real person
@ch('cura',sex='male',old=.42,muscle=.5,weight=.2,height=.62,det={'head/head-oval':.7,'cheek/@cheek-inner-decr':1.,'cheek/@cheek-bones-incr':.9,'nose/nose-scale-vert-incr':.4,'chin/chin-width-decr':.6,'chin/chin-prominent-incr':.3,'forehead/forehead-scale-vert-incr':.5,'neck/neck-scale-vert-incr':.5},scowl=.8)
def f(c):
    c.eyes('#d8a83a');k='#15131c';w='#241f2e'
    suit(c,k,'#e9e3d6','#1b1a22',1.5,.4,'#0c0b10',True,True,tl=-7.4,cuffs=None)
    c.strip([[0,c.sh-.35],[0,c.hip+1.15]],.95,.045,'#4a1420','silk',.45,.05,n=50,taper=([0,.25,1],[.25,.85,.9]))
    for s in(-1,1):
        buttonsrow(c,s*.2,c.sh-1.0,c.hip+1.3,5,r=.055);c.strip([[s*.42,c.sh+.72],[s*.52,c.sh-.7],[s*.12,c.hip+1.4]],.07,.15,G,'metal',.3,1)
    cravat(c,'#f1ece0');ell(c,c.at(0,c.nk-.5)+[0,.05,.3],[.12,.15,.07],'#d8dfe4','metal',.1,.4,'chest')
    # a tall stiff collar that frames the head
    n,m=64,8;a=np.linspace(-2.45,2.45,n)[:,None];u=np.linspace(0,1,m)[None];R=.72+.5*u;y=c.nk-.25+1.28*u*(1-.28*np.cos(a*.5)**8);v=np.stack([-np.sin(a)*R*1.12,y+0*a,-np.cos(a)*R*1.0+c.J['neck01'][0][2]-.02+.0*u],-1).reshape(-1,3);t=tri(grid(n,m));N=nrm(v,t);j=len(v);W=rigid('chest')*.75+rigid('neck')*.25
    q=np.tile(hexc(w),(j,1));q[np.broadcast_to(u>.9,(n,m)).reshape(-1)]=hexc(G);c.o.add(np.concatenate([v,v-N*.06]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([q,q]),'silk',.5,0,W,np.concatenate([N,-N]))
    for s in 'LR':c.limb(s,'arm',1.5,1.95,.24,w,'silk',.5,0,thick=.06);c.limb(s,'arm',1.93,1.97,.28,G,'metal',.3,1);c.limb(s,'arm',1.5,1.53,.28,G,'metal',.3,1)
    # white glove on the living hand, bare marble on the other
    H=S(c)
    c.ring(c.hip+.75,c.hip+1.02,.24,'#2a1a10','leather',.4)
    kx=c.at(-.95,c.hip+.7)+[0,-.05,.22]
    a=np.linspace(0,2*np.pi,25);v,t=tube([[kx[0]+np.sin(q)*.34,kx[1]-.34+np.cos(q)*.34,kx[2]] for q in a],.035,8);put(c,v,orient(v,t),G,b='pelvis')
    for i in range(6):
        q=2.2+i*.38;p=kx+[np.sin(q)*.34,-.34+np.cos(q)*.34,.02*(i%2)];L=.62+.1*(i%3);lines(c,[p,p+[.05*(i-2.5),-L,.03]],.035,['#c9943a','#8a8f98','#a8762a'][i%3],b='pelvis');ell(c,p+[0,-.03,0],[.085,.1,.03],['#c9943a','#8a8f98','#a8762a'][i%3],b='pelvis');v,t=box(p+[.05*(i-2.5)+.07,-L+.05,.03],[.15,.11,.035]);put(c,v,t,['#c9943a','#8a8f98','#a8762a'][i%3],b='pelvis')
    soft(c,'#b9b6b4',.95,.93,.34,.0,2600,.085,.004,lambda p,o,t:np.stack([.05*np.sign(o[:,0]),-.55*np.clip(1.25-(p[:,1]-c.E[1]),.1,1.3),-1.1+0*p[:,0]],1),9,.12,.03,.07,cf=1.)
    c.brows('#7d7a78',150,1.1,.55,.13,.0);c.paint('#d9bfae','#8a5a54',.5,'#8d8a88',.93,.34,wr=.55)
    marble(c)
    # the staff: a rod of keys with a sculptor's chisel for a head
    v,t=tube([[0,-3.4,0],[0,4.7,0]],[.105,.085],14);W_(c,v,t,'#17131a','wood',.35,0)
    for y in(-3.3,-1.1,1.,3.2,4.55):v,t=tube([[0,y-.09,0],[0,y+.09,0]],.15,14);W_(c,v,t,G)
    v,t=ball([0,-3.5,0],[.17]*3);W_(c,v,t,G)
    b=[[-.2,4.7],[.2,4.7],[.26,5.2],[.52,6.5],[-.52,6.5],[-.26,5.2]];th_=[.13,.13,.12,.012,.012,.12]
    V=np.array([[s*th_[i],y,x] for s in(1,-1) for i,(x,y) in enumerate(b)]);T=[[0,1,2],[0,2,5],[5,2,3],[5,3,4]];T=T+[[a+6,c_+6,b_+6] for a,b_,c_ in T]+[q for i in range(6) for q in([i,i+6,(i+1)%6],[(i+1)%6,i+6,(i+1)%6+6])];T=orient(V,np.array(T));W_(c,V[T].reshape(-1,3),np.arange(T.size).reshape(-1,3),'#e2e6ea','metal',.18,1)
    a=np.linspace(0,2*np.pi,25);v,t=tube([[0,4.05+np.cos(q)*.42,np.sin(q)*.42+.42] for q in a],.045,8);W_(c,v,orient(v,t),G)
    for i in range(4):q=1.6+i*.75;p=np.array([0,4.05+np.cos(q)*.42,np.sin(q)*.42+.42]);v,t=tube([p,p+[.03,-.75,.04*i]],.04,8);W_(c,v,t,G);v,t=box(p+[.03,-.7,.04*i+.08],[.04,.13,.17]);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>1.85))|(~a&~l&(y>c.nk-.3))
# ---------------------------------------------------------------- the Unfinished: half-carved people without names
SHUT={'expression/units/caucasian/eye-left-closure':1.,'expression/units/caucasian/eye-right-closure':1.}
def chunk(c,p,s,b,seed):
    r=np.random.default_rng(seed);m=trimesh.creation.icosphere(2);v=np.array(m.vertices);d=r.normal(size=(9,3));d/=np.linalg.norm(d,axis=1,keepdims=True);h=r.uniform(.55,.9,9)
    for a,k in zip(d,h):x=v@a;v=v-np.outer(np.clip(x-k,0,None),a)
    t=np.array(m.faces);v=v*s@rotm(r.normal(size=3),r.uniform(0,2))+p;put(c,v[t].reshape(-1,3),np.arange(t.size).reshape(-1,3),'#b8b4ab','flat',.9,0,b)
def stoneman(c,fem):
    c.lash=[];st='#b8b4ab'
    c.cloth(lambda a,l,s,y,p:~a&(y<c.hip+.9)&~(l&(s>.35)),.12,st,'linen',.9,0,.05,torso=False)
    c.skirt(-3.2 if fem else -2.2,st,.35,'linen',.9,.16,.16,9)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip-.1)&(y<c.sh+.2)&(p[:,0]*.75+p[:,1]<c.sh+.2),.13,st,'linen',.9,0,.12,torso=True)
    return st
@ch('unfa',sex='male',old=.0,muscle=.95,weight=.62,height=.35,det={**SHUT,'head/head-square':.4},scowl=.1)
def f(c):
    st=stoneman(c,False);H=S(c)
    chunk(c,c.limbs['L'][0]+[.1,.35,0],[.85,.72,.8],'uaL',1);chunk(c,c.limbs['L'][0]+[.45,-.35,.1],[.6,.6,.62],'uaL',2);chunk(c,H+[.42,.62,-.3],[.55,.6,.68],'head',3);chunk(c,H+[.1,.95,-.45],[.6,.42,.6],'head',4);chunk(c,c.at(-.5,c.hip+.8)+[0,0,-.1],[.62,.5,.45],'pelvis',5)
    for i,(s,k) in enumerate((('R',.3),('L',.7))):a,b=c.limbs[s][4],c.limbs[s][5];chunk(c,a+(b-a)*k,[.5,.62,.52],'sh'+s,7+i)
    c.brows(st,4,.1);c.paint(st,'#b8b4ab',.0,None,wr=0);v,t=tube([[0,-1.2,0],[0,2.2,0]],[.16,.2],8);W_(c,v,t,st,'flat',.9,0)
    o=c.o;c.o=c.wo;chunk(c,np.array([0,2.9,0]),[.75,.95,.8],'wep',11);c.o=o
    return lambda a,l,s,y:np.ones_like(a,bool)
@ch('unfb',sex='female',old=.0,muscle=.6,weight=.4,height=.1,det={**SHUT,'head/head-oval':.6},scowl=.1)
def f(c):
    st=stoneman(c,True);H=S(c)
    chunk(c,c.limbs['R'][0]+[-.1,.2,0],[.6,.55,.6],'uaR',21);chunk(c,H+[-.1,.75,-.55],[.8,.62,.75],'head',22);chunk(c,H+[-.35,.2,-.75],[.55,.7,.5],'head',23);chunk(c,c.limbs['L'][2]+[.05,.1,0],[.42,.62,.42],'faL',24)
    c.brows(st,4,.1);c.paint(st,'#b8b4ab',.0,None,wr=0);v,t=tube([[0,-2.2,0],[0,4.6,0]],[.12,.13],8);W_(c,v,t,st,'flat',.9,0);v,t=lathe([[.0,6.3],[.3,5.2],[.16,4.5],[.0,4.4]],6);W_(c,v[t].reshape(-1,3),np.arange(t.size).reshape(-1,3),st,'flat',.9,0)
    return lambda a,l,s,y:np.ones_like(a,bool)
