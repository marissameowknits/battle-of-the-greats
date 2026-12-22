from chars4 import *
import chars
def drape(c,pts,w,col,off=.15,back=False,n=60,mat='linen',trim=None):
    c.strip(pts,w,off,col,mat,.88,back=back,n=n,taper=([0,.5,1],[.8,1.,.9]),cf=lambda v,k:k*(1+.16*np.sin((v[:,0]*.9+v[:,1]*.7)*8))[:,None])
def laurel(c,H,col=G,lift=.68,out=.14):
    for s in(-1,1):
        for i in range(12):
            a=s*(.3+i*.225);R=np.array([np.sin(a)*(c.hw+out),lift+.1*np.cos(a),np.cos(a)*(1.02+out)])+H
            for k in(-1,0,1):v,t=ball([0,0,0],[.06,.2,.018],8,8);v=v@rotm(np.array([0,0,1.]),s*(-1.25+k*.5)).T@rotm(np.array([0,1.,0]),a).T+R+np.array([np.sin(a)*.05,k*.08,np.cos(a)*.05]);put(c,v,t,col,'metal',.3,.9)
def edge(c,Y,Z0,Z1,col='#ccd4dc',th=.07,X=0):
    """a flat blade seen from the side: two outlines along y"""
    n=len(Y);w=np.linspace(0,1,5)
    for sg in(1,-1):
        v=np.array([[X+sg*th*(1-abs(2*u-1))**.7,Y[i]+0*u,Z0[i]+(Z1[i]-Z0[i])*u] for i in range(n) for u in w]);t=tri(grid(n,5));N=nrm(v,t);W_(c,v,t if N[:,0].mean()*sg>0 else t[:,::-1],col,'metal',.2,1)
# ---------------------------------------------------------------- Ramesses II
@ch('rame',sex='male',old=.16,race=(('caucasian',.55),('african',.45)),muscle=.84,weight=.42,height=.3,det={'nose/nose-hump-incr':.7,'nose/nose-scale-vert-incr':.4,'cheek/@cheek-bones-incr':.4,'chin/chin-prominent-incr':.3,'head/head-oval':.4,'mouth/mouth-lowerlip-volume-incr':.2})
def f(c):
    c.eyes('#2e1a0e');lin='#e4dac2';bl='#1d4a7a'
    c.cloth(lambda a,l,s,y,p:(l&(s<.35))|(~a&~l&(y<c.hip+.7)),.06,lin,'linen',.9,0,.05,torso=False);c.base(c.tv+c.sm*.04)
    pl=lambda v,k,t,th:np.where((t>.93)[:,None],hexc(G),k*(.86+.18*np.sin(th*44))[:,None])
    c.skirt(-2.6,lin,.38,'linen',.86,.05,.12,40,pl,slits=1)
    c.ring(c.hip+.95,c.hip+1.4,.1,G,'metal',.3,1,cf=lambda v,k:np.where((np.sin(np.arctan2(v[:,0],v[:,2])*28)>.4)[:,None],hexc(bl),k))
    c.strip([[0,c.hip+1.1],[0,c.hip-2.2]],.85,.3,G,'silk',.4,.7,taper=([0,1],[.7,1.35]),cf=lambda v,k:np.where((np.abs(np.sin(v[:,1]*5.2))<.32)[:,None],hexc(bl),np.where((np.abs(np.sin(v[:,1]*5.2+1.2))<.2)[:,None],hexc('#a8322a'),k)))
    for i,(k,y) in enumerate(((G,0),(bl,.2),('#2f8a80',.4),(G,.6),('#a8322a',.8),(G,1.0))):c.ring(c.sh-.42+y*.62,c.sh-.23+y*.62,.07-.008*i,k,'metal',.32,1 if k==G else .3,tilt=-.66+.4*y,thick=.06,n=120)
    for s in 'LR':
        c.limb(s,'arm',.5,.7,.03,G,'metal',.27,1);c.limb(s,'arm',1.6,1.92,.03,G,'metal',.27,1);c.limb(s,'arm',1.72,1.8,.06,bl,'metal',.25,.3)
        c.limb(s,'leg',1.92,1.99,.05,'#7a4a24','leather',.5)
    H=S(c)
    # striped royal headcloth
    hv=c.hv;m=c.scalp(hv,.62,-.05,.32)>-.03;q=c.hm.reshape(-1,4);v=hv+c.hn*.17;q=q[m[q].all(1)];v2,q2=compact(v,q);v2,_=smoothedge(v2,tri(q2),14);st=lambda y,x:(np.sin(y*15+np.abs(x)*4)>0)[:,None];c.o.add(v2,tri(q2),np.where(st(v2[:,1],v2[:,0]),hexc(G),hexc(bl)),'linen',.7,.15,rigid('head'))
    c.ring(c.E[1]+.44,c.E[1]+.62,.2,G,'metal',.27,1,tilt=.05,mesh=c.head,W='head')
    for s in(-1,1):
        n,k_=26,12;u=np.linspace(0,1,n)[:,None];w=np.linspace(0,1,k_)[None];ang=np.interp(w,[0,1],[.95,2.95]);r0=c.hw+.2;fl=np.sin(np.clip(u*1.25,0,1)*1.5708)
        x=s*(np.sin(ang)*(r0+.62*fl*(1-.35*w)));y=H[1]+.75-u*(2.35-.55*w)+0*w;z=H[2]+np.cos(ang)*(1.05+.12*fl)+.08*(1-w)
        v=np.stack([x+0*u,y,z+0*u],-1).reshape(-1,3);t=tri(grid(n,k_));N=nrm(v,t);cen=v-H;
        if (N*cen).sum(1).mean()<0:t=t[:,::-1];N=-N
        kk=np.where(st(v[:,1],0*v[:,0]),hexc(G),hexc(bl));j=len(v);c.o.add(np.concatenate([v,v-N*.06]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([kk,kk*.6]),'linen',.7,.15,rigid('head'),np.concatenate([N,-N]))
        c.strip([[s*.82,c.sh+.62],[s*.72,c.sh-.35]],.62,.2,G,'linen',.7,.15,cf=lambda v,k:np.where((np.sin(v[:,1]*15)>0)[:,None],hexc(G),hexc(bl)),n=26)
    v,t=tube([H+[0,.2,-1.3],H+[0,-.8,-1.35],H+[0,-1.9,-1.2]],[.3,.2,.13],12);put(c,v,t,np.where((np.sin(v[:,1]*16)>0)[:,None],hexc(G),hexc(bl)),'linen',.7,.1)
    z=c.E+[0,.62,.46];v,t=tube([z+[0,-.1,-.06],z+[0,.1,.12],z+[0,.34,.2],z+[0,.56,.12],z+[0,.68,.2],z+[0,.64,.36]],[.05,.09,.13,.11,.09,.04],12,1.5);put(c,v,t,G)
    b=c.E*[1,0,1]+[0,c.my-.62,0];pz=c.at(0,1.) if 0 else None;v,t=tube([[0,c.my-.5,c.mz-.08],[0,c.my-.95,c.mz-.02],[0,c.my-1.45,c.mz+.1]],[.12,.14,.17],14);put(c,v,t,np.where((np.sin(v[:,1]*22)>0)[:,None],hexc('#1a1310'),hexc(G)),'linen',.8,.1)
    c.brows('#120c0c',130,1.05,.2,.17);c.paint('#a56c46','#7a3a30',.8,'#1a1210',.7,.32,kohl=1,wr=.3)
    # khopesh, the curved Egyptian sword
    v,t=tube([[0,-1.1,0],[0,.5,0]],.13,14);W_(c,v,t,'#3a2114','wood',.5,0);v,t=tube([[0,.4,0],[0,1.9,0]],[.13,.09],14);W_(c,v,t,'#c9963e');
    a=np.linspace(-.15,2.6,40);R=1.45;Yc=3.2;y=Yc-R*np.cos(a);z=-R*np.sin(a)*.62+.0;W=.3*np.sin(np.clip(np.linspace(.06,1,40),0,1)*np.pi)**.5+.11;edge(c,y,z-W*.9,z+W*.35,'#d9a64a',.08);v,t=ball([0,-1.2,0],[.18,.16,.18]);W_(c,v,t,G)
    return lambda a,l,s,y:a|(~a&~l&(y>c.hip+.6))|(l&(s>.2))
# ---------------------------------------------------------------- Aristotle
@ch('aris',sex='male',old=.52,muscle=.46,weight=.5,height=.05,det={'forehead/forehead-scale-vert-incr':.6,'nose/nose-scale-vert-incr':.3,'nose/nose-width2-incr':.2,'head/head-oval':.3,'eyes/@eye-bag-incr':.3})
def f(c):
    c.eyes('#5a4630');w='#e2dac6';oc='#a8763a'
    c.cloth(lambda a,l,s,y,q:(l&(s<.6))|(~a&~l&(y<c.hip+.6)),.06,w,'linen',.9,0,.06)
    c.cloth(lambda a,l,s,y,q:(a&(s<.6))|(~a&~l&(y>c.hip-.2)&(y<c.nk-.3)),.1,w,'linen',.88,0,.1,torso=True)
    c.skirt(-6.6,w,.35,'linen',.88,.14,.12,14);c.skirt(-5.2,oc,.52,'wool',.92,.16,.24,11,lambda v,k,t,th:np.where((t>.95)[:,None],hexc('#5a2f1c'),k),part=lambda th,y:(th>-2.6)&(th<1.1+.17*(y+4)))
    drape(c,[[1.5,c.sh+.62],[.7,c.sh-.9],[-.6,c.hip+1.1],[-1.5,c.hip+.4]],1.5,oc,.24,mat='wool');drape(c,[[1.5,c.sh+.6],[1.,c.sh-1.],[.3,c.hip+.7]],1.35,oc,.15,back=True,mat='wool');drape(c,[[1.45,c.sh+.55],[1.35,c.sh-1.2],[1.2,c.hip+.6]],.7,oc,.3,mat='wool')
    for s in 'LR':c.limb(s,'leg',1.9,1.97,.05,'#5a3520','leather',.55);c.limb(s,'leg',1.72,1.77,.05,'#5a3520','leather',.55)
    H=S(c);h='#8d857a'
    soft(c,h,.42,.98,.46,.18,1700,.09,.05,comb(.5,.7,.6),6,.5,.05,.25,cf=2.2)
    beardy(c,'#978f84',.62,1300,cheek=.02,curl=.07,ml=.42,mup=.1);c.brows('#7d756b',130,1.15,.1);c.paint('#d3a283','#9a5c50',1.1,'#9a8a7a',1.05,.55,wr=1.,stub=.1,stubc='#8a8078')
    # walking staff with a scroll tied to it
    v,t=tube([[0,-3.2,0],[.03,0,.02],[-.02,2.4,-.03],[0,4.2,.05],[0,4.7,.3]],[.1,.12,.12,.13,.1],14);v+=.012*vn(v*6)[:,None];W_(c,v,t,'#6a4526','wood',.55,0)
    v,t=tube([[0,3.0,-.62],[0,3.0,.62]],.24,18);W_(c,v,t,'#e6d9b6','linen',.85,0)
    for z in(-.68,.68):v,t=ball([0,3.0,z],[.13,.13,.13]);W_(c,v,t,'#8a5a2c','wood',.5,0)
    v,t=tube([[.0,2.74,0],[.27,3.0,0],[0,3.27,0],[-.27,3.0,0],[0,2.74,0]],.035,8);W_(c,v,t,'#8e1f1c','wool',.9,0)
    return lambda a,l,s,y:(a&(s>.3))|(~a&~l&(y>c.nk-.8))|(l&(s>.4))
# ---------------------------------------------------------------- Alexander the Great
@ch('alex',sex='male',old=.0,muscle=.84,weight=.42,height=-.05,det={'nose/nose-greek-incr':.7,'head/head-oval':.4,'chin/chin-cleft-incr':.3,'mouth/mouth-upperlip-volume-incr':.2,'eyes/@eye-scale-incr':.2})
def f(c):
    c.eyes('#5f7f8a');ln='#e8e0cc';pu='#5a2468'
    c.cloth(lambda a,l,s,y,p:(l&(s<.35))|(~a&~l&(y<c.hip+.6)),.06,pu,'wool',.9,0,.05);c.cloth(lambda a,l,s,y,p:a&(s<.6),.09,pu,'wool',.9,0,.07)
    def cu(v,k):
        y=v[:,1];b=(np.abs(y-(c.hip+1.5))<.13)|(np.abs(y-(c.sh-.95))<.1);k=np.where(b[:,None],hexc(G),k);return np.where(((np.abs(y-(c.hip+2.1))<.36)&((np.floor(v[:,0]*3.4)+np.floor(y*5))%2==0))[:,None],hexc('#8e2a24'),k)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.25)&(y<c.sh+.5),.13,ln,'linen',.7,0,.01,cu,torso=True,joint=0)
    # Medusa's face on the breastplate
    p=c.at(0,c.sh-.55)+[0,0,.06];ell(c,p,[.34,.36,.12],G,'metal',.3,1,'chest')
    for i in range(12):a=i/12*6.283;lines(c,[p+[.3*np.sin(a),.32*np.cos(a),.02],p+[.46*np.sin(a+.2),.48*np.cos(a+.2),.06],p+[.55*np.sin(a-.1),.56*np.cos(a-.1),.02]],.04,G,'metal',.3,1,'chest')
    for s in(-1,1):c.strip([[s*1.15,c.sh+.62],[s*.92,c.sh-.2],[s*.62,c.sh-.85]],.62,.16,ln,'linen',.7,cf=lambda v,k:np.where((np.abs(v[:,1]-(c.sh-.62))<.09)[:,None],hexc(G),k),n=30);ell(c,c.at(s*.62,c.sh-.85)+[0,0,.2],[.13,.13,.07],G,b='chest')
    c.skirt(-2.4,pu,.5,'wool',.92,.08,.12,16)
    c.skirt(-1.7,ln,.6,'leather',.6,.05,.26,24,lambda v,k,t,th:np.where((np.abs(np.sin(th*12))<.2)[:,None],hexc('#6a5a44'),np.where((t>.86)[:,None],hexc(G),k)),slits=1)
    c.ring(c.hip+1.0,c.hip+1.3,.16,'#6a1f2c','leather',.5)
    for s in 'LR':
        c.limb(s,'leg',1.06,1.88,.05,'#b8823a','metal',.3,1);c.limb(s,'leg',1.02,1.12,.1,'#d8a64a','metal',.25,1);c.limb(s,'arm',1.5,1.9,.05,'#7a4a24','leather',.5);c.limb(s,'arm',1.66,1.74,.09,G,'metal',.3,1)
    shoes(c,'#5a3018',1.9);c.cape(pu,-5.6,2.4,trim=G,lin='#3a1648')
    for s in(-1,1):ell(c,c.at(0,c.sh)+[s*1.3,.62,-.35],[.22,.22,.12],G,b='chest')
    H=S(c);h='#8a5c2e'
    soft(c,h,.85,.8,.36,.0,2900,.095,.07,lambda p,o,t:np.stack([np.tanh(o[:,0]/.25)*(.5+.4*t)+0*p[:,0],np.where(o[:,2]>H[2]+.35,1.1*(1-2.4*t),-.5-.4*t),np.where(o[:,2]>H[2]+.35,.45-1.2*t,-.45+0*t)],1),9,.6,.1,.25,cf=1.5);laurel(c,H,'#c9a23a',.62,.24)
    c.brows('#6a4420',120,1.05,.05);c.paint('#e0aa84','#b0605a',1.2,'#8a5c2e',.78,.35,wr=.1,blush=.12)
    sword(c,4.4,.26,0,G,'#e8dcc0',.4)
    return lambda a,l,s,y:(a&(s>.45))|(~a&~l&(y>c.sh+.25))|(l&(s>.25))
# ---------------------------------------------------------------- Spartacus
@ch('spar',sex='male',old=.2,muscle=1.,weight=.5,height=.2,det={'head/head-square':.5,'nose/nose-hump-incr':.4,'nose/nose-width2-incr':.4,'chin/chin-prominent-incr':.4,'neck/neck-scale-horiz-incr':.5},scowl=.95)
def f(c):
    c.eyes('#4a3a22');lt='#5a3418'
    c.cloth(lambda a,l,s,y,p:(l&(s<.3))|(~a&~l&(y<c.hip+.75)),.07,'#8e2a22','wool',.92,0,.08,torso=False);c.base(c.tv+c.sm*.04)
    c.skirt(-1.7,'#8e2a22',.3,'wool',.93,.1,.14,12);c.strip([[0,c.hip+1.1],[0,c.hip-2.1]],1.15,.2,'#8e2a22','wool',.93,taper=([0,1],[.9,1.1]))
    c.ring(c.hip+.75,c.hip+1.75,.14,lt,'leather',.5);
    for i in range(9):a=(i-4)*.3;ell(c,c.at(np.sin(a)*1.15,c.hip+1.25)+[0,0,.2],[.11,.11,.06],'#c08a3a','metal',.35,1,'spine')
    c.strip([[-1.35,c.sh+.58],[-.2,c.sh-1.1],[1.1,c.hip+1.6]],.34,.09,lt,'leather',.5,n=50);c.strip([[-1.35,c.sh+.58],[-.3,c.sh-1.1],[1.0,c.hip+1.6]],.34,.09,lt,'leather',.5,back=True,n=50)
    # padded and plated sword arm
    c.plate('R',3,'#8a6a3a',size=.8,drop=.3,trim='#c08a3a')
    for i in range(12):c.limb('R','arm',.42+i*.125,.56+i*.125,.1+.02*(i%2),'#9a7440' if i%2 else '#7a5a30','metal',.38,1,thick=.06)
    c.limb('L','arm',1.4,1.92,.05,lt,'leather',.5)
    for a_ in(1.48,1.66,1.84):c.limb('L','arm',a_-.03,a_+.03,.1,'#c08a3a','metal',.35,1)
    for s in 'LR':c.limb(s,'leg',.92,1.86,.08,'#8a6a3a','metal',.36,1);c.limb(s,'leg',.88,1.0,.14,'#c08a3a','metal',.3,1);c.limb(s,'leg',.55,.9,.1,'#8a7a5c','linen',.95)
    shoes(c,'#4a2a16',1.9);H=S(c);h='#2a1c14'
    soft(c,h,.3,.74,.32,.04,2400,.09,.02,comb(-.5,.5,.3),6,.4,.05,.25);beardy(c,h,.16,1500,mup=.0,ml=.2,curl=.01);c.brows(h,140,1.25,.35);c.paint('#c0855e','#8a4a42',1.2,h,.74,.33,stub=.55,wr=.4)
    # curved Thracian blade and a small square shield
    v,t=tube([[0,-.8,0],[0,.4,0]],.12,12);W_(c,v,t,lt,'leather',.6,0);v,t=ball([0,-.9,0],[.17,.15,.17]);W_(c,v,t,'#c08a3a');v,t=box([0,.45,0],[.2,.14,.75]);W_(c,v,t,'#c08a3a')
    y=np.linspace(.5,4.3,40);u=(y-.5)/3.8;z=.55*np.clip((u-.45)/.55,0,1)**1.6*-1.8;w=.24*np.clip((1-u)*6,0,1)**.7;edge(c,y,z-w,z+w,'#cfd6de',.08)
    nu,nv=20,20;u=np.linspace(-1,1,nu)[:,None];w=np.linspace(-1,1,nv)[None];v=np.stack([.95*u+0*w,1.05*w+0*u,.55*np.cos(u*1.1)-.2+0*w],-1).reshape(-1,3);U=np.broadcast_to(u,(nu,nv)).reshape(-1);V2=np.broadcast_to(w,(nu,nv)).reshape(-1);k=np.tile(hexc('#6a2a1c'),(len(v),1));k[(np.abs(U)>.86)|(np.abs(V2)>.88)]=hexc('#c08a3a');k[np.abs(U*V2)<.03]=hexc('#c08a3a');q=tri(grid(nu,nv));N=nrm(v,q);q=q if N[:,2].mean()>0 else q[:,::-1];N=N*np.sign(N[:,2].mean());j=len(v);c.wo.add(np.concatenate([v,v-N*.1]),np.concatenate([q,q[:,::-1]+j]),np.concatenate([k,k*.4]),'leather',.45,.2,rigid('off'),np.concatenate([N,-N]));v,t=ball([0,0,.42],[.3,.3,.2]);W_(c,v,t,'#c08a3a',b='off')
    return lambda a,l,s,y:a|(~a&~l&(y>c.hip+.7))|(l&(s>.2))
