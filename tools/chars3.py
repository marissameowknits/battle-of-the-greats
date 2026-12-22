from chars2 import *
import chars
def star(c,p,r,col,b='chest',n=5):
    for a in np.arange(n)*2*np.pi/n:lines(c,[p,p+[r*np.sin(a),r*np.cos(a),0]],[r*.3,r*.07],col,'metal',.3,1,b)
def frock(c,coat,l,flare=.4,op=.35):
    c.skirt(l,coat,flare,'wool',.88,.05,.17,8,part=lambda th,y:np.abs(th)>op*.5,W=None)
def tunic(c,col,mat='wool'):
    c.cloth(lambda a,l,s,y,p:(a&(s<1.93))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.12)),.16,col,mat,.88,0,.07,torso=True)
def legs(c,tr,bt,top=1.12,puff=0):
    c.cloth(lambda a,l,s,y,p:(l&(s<1.4))|(~a&(y<c.hip+.6)),lambda c:.11+puff*np.exp(-((c.S-.45)/.32)**2)*c.isleg,tr,'wool',.9,0,.08);c.cloth(lambda a,l,s,y,p:l&(s>top),.22,bt,'leather',.3,0,.03)
def belt(c,y,col='#2a1a10',buckle=G,w=.38,strap=None):
    c.ring(c.hip+y,c.hip+y+w,.14,col,'leather',.4);v,t=box(c.at(0,c.hip+y+w/2)+[0,0,.2],[.5,.42,.08]);put(c,v,t,buckle,b='spine')
    if strap:c.strip([[-1.2,c.sh+.55],[0,c.sh-1.3],[1.25,c.hip+y+.2]],.24,.1,col,'leather',.4)
def boards(c,col,trim=G):
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*-.28,.62,0];v,t=box([0,0,0],[1.05,.1,.52],.3);v=v@rotm(np.array([0,0,1.]),-x*.28).T+sh;put(c,v,orient(v,t),trim,'metal',.35,1,W=rigid('chest')*.6+rigid('ua'+s)*.4);v,t=box([0,.03,0],[.92,.1,.38],.3);v=v@rotm(np.array([0,0,1.]),-x*.28).T+sh;put(c,v,orient(v,t),col,'wool',.7,0,W=rigid('chest')*.6+rigid('ua'+s)*.4)
def quill(c,sc=1.):
    u=np.linspace(0,1,40)[:,None];q=np.linspace(-1,1,13)[None];wd=.62*np.sin(np.clip(u*1.04+.06,0,1)*np.pi)**.6*(1-.3*u);x=-.7*u**2+wd*q;y=.2+5.*u-.35*np.abs(q)*(1-u);z=.12*np.abs(q)+.05*np.sin(y*20)*np.abs(q);v=np.stack([x,y,z],-1).reshape(-1,3);t=tri(grid(40,13));n=len(v);k=np.tile(hexc('#e8e2d2'),(n,1))*(.82+.18*np.sin(np.broadcast_to(y*26,(40,13)).reshape(-1,1)));N=nrm(v,t);c.wo.add(np.concatenate([v,v-N*.02]),np.concatenate([t,t[:,::-1]+n]),np.concatenate([k,k]),'silk',.8,0,rigid('wep'),np.concatenate([N,-N]))
    v,t=tube([[0,-1.1,0],[0,.4,0],[-.18,2.6,.03],[-.66,5.,.03]],[.03,.075,.06,.02],10);W_(c,v,t,'#e8dcc0','flat',.35,0);v,t=tube([[0,-1.5,0],[0,-1.05,0]],[.01,.05],10);W_(c,v,t,'#14101c','metal',.3,1)
def queue(c,H,col,L=2.2,rib='#14121a'):
    r=np.random.default_rng(4);n=260;u=np.linspace(0,1,10);o=r.normal(size=(n,3))*[.12,.07,.07];P=np.zeros((n,10,3));P[:]=(H+[0,-.35,-1.22])[None,None]+o[:,None];P[...,1]-=L*u*r.uniform(.8,1.05,(n,1));P[...,2]-=.3*np.sin(u*2.6);c.hc.append(dict(P=P,c=np.clip(hexc(col)*(1+.15*r.normal(size=(n,1))),0,1),w=np.full(n,.11),b=BI['head'],wt=np.tile(np.clip(u*1.4-.1,0,1),(n,1))))
    v,t=ball(H+[0,-.42,-1.25],[.24,.16,.18]);put(c,v,t,rib,'silk',.5,0)
    for s in(-1,1):v,t=ball(H+[s*.33,-.4,-1.3],[.27,.17,.07]);put(c,v,t,rib,'silk',.5,0)
def curls(c,H,col):
    for s in(-1,1):
        for i in range(2):
            r=np.random.default_rng(i+5);n=150;u=np.linspace(0,1,9);a=r.random((n,1))*6.28+u*5;R=.17*r.uniform(.7,1.05,(n,1));P=np.stack([H[0]+s*(c.hw+.13)+np.broadcast_to(r.normal(size=(n,1))*.02,(n,9)),H[1]+.12-i*.36+np.cos(a)*R,H[2]-.2+(r.random((n,1))-.5)*.55+np.sin(a)*R],-1);c.hc.append(dict(P=P,c=np.clip(hexc(col)*(1+.12*r.normal(size=(n,1))),0,1),w=np.full(n,.09),b=BI['head'],wt=np.zeros((n,9))))
back=lambda c,H:(lambda p,o,t:(H+[0,.0,-1.3]-p)*[.35,.4,1.]+np.stack([0*p[:,0],-.35*t+0*p[:,0],-.4+0*p[:,0]],1))
# ---------------------------------------------------------------- Washington
@ch('wash',sex='male',old=.42,muscle=.7,weight=.5,height=.4,det={'nose/nose-scale-vert-incr':.6,'nose/nose-scale-depth-incr':.4,'nose/nose-width2-incr':.3,'head/head-rectangular':.5,'chin/chin-prominent-incr':.4,'mouth/mouth-scale-horiz-incr':.3,'mouth/mouth-lowerlip-height-decr':.4,'cheek/@cheek-volume-incr':.3})
def f(c):
    c.eyes('#6f8796');b='#1a2c55';bf='#d8c190'
    suit(c,b,bf,bf,.7,.62,'#15110f',True,False,tl=-3.4);c.skirt(-3.6,b,.5,'wool',.88,.06,.18,8,part=lambda th,y:np.abs(th)>.8+.14*np.clip(c.hip-y,0,6),W='tail',cf=lambda v,k,t,th:np.where((np.abs(np.abs(th)-.95-.14*np.clip(c.hip-v[:,1],0,6))<.11)[:,None],hexc(bf),k))
    for s in(-1,1):c.strip([[s*.62,c.sh+.5],[s*.98,c.sh-.6],[s*.9,c.hip+.9]],.72,.09,bf,'wool',.85,taper=([0,.5,1],[.8,1.1,.7]));buttonsrow(c,s*1.05,c.sh-.05,c.hip+1.2,7,r=.075)
    buttonsrow(c,0,c.sh-.2,c.hip+.8,9,r=.05);cravat(c,'#f4efe4')
    for s in 'LR':
        c.limb(s,'arm',1.4,1.82,.23,bf,'wool',.85);x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*.12,.6,0];v,t=ball(sh,[.6,.12,.5],24,10);W=rigid('chest')*.45+rigid('ua'+s)*.55;put(c,v,t,G,W=W)
        for i in range(24):
            a=(i/23-.5)*3.5;q=sh+[x*np.cos(a)*.56,-.02,np.sin(a)*.48];v,t=tube([q,q+[x*.05,-.2,0],q+[x*.03,-.46,0]],.05,6);put(c,v,t,'#c9942c',W=W)
    c.strip([[-1.3,c.sh+.5],[0,c.sh-1.5],[1.2,c.hip+.8]],.42,.13,'#6f9fd0','silk',.45)
    H=S(c);w='#cfcac0';soft(c,w,1.25,.76,.34,-.02,2000,.11,.01,back(c,H),8,.45,.11,.12,cf=1.);curls(c,H,w);queue(c,H,w)
    c.brows('#8d857a',120,1.1,.2);c.paint('#dfaa8c','#9a5a50',1.4,'#bdb6aa',.76,.34,wr=.8,stub=.08);sword(c,5.7,.18,.7,G,'#1a1412',.45,True)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Jefferson
@ch('jeff',sex='male',old=.35,muscle=.5,weight=.32,height=.42,det={'head/head-rectangular':.6,'nose/nose-point-up':.4,'nose/nose-scale-vert-incr':.3,'chin/chin-prominent-incr':.4,'mouth/mouth-angles-up':.3,'chin/chin-width-decr':.2})
def f(c):
    c.eyes('#7a7a52');b='#3a2a22'
    suit(c,b,'#7a1f24','#c9b88f',.9,.6,'#17110f',False,True,tl=-3.6,tend=1.1);c.cloth(lambda a,l,s,y,p:l&(s>1.0)&(s<1.95),.12,'#ece4d2','silk',.6,0,.02);shoes(c,'#17110f',1.9)
    for s in 'LR':c.limb(s,'leg',1.0,1.08,.14,G,'metal',.3,1);c.limb(s,'arm',1.9,2.06,.07,'#f2ecde','linen',.8,prof=([0,.6,1],[.3,1.5,3]))
    buttonsrow(c,0,c.sh-.6,c.hip+1.0,8,r=.055);cravat(c,'#f4efe4')
    for s in(-1,1):buttonsrow(c,s*.95,c.sh-.6,c.hip+1.3,5,r=.08)
    H=S(c);h='#a0785a';soft(c,h,1.2,.76,.34,.0,2100,.12,.03,back(c,H),8,.55,.12,.22,cf=1.3);curls(c,H,h);queue(c,H,h,1.7);c.brows('#8a6446',110,1.,.0);c.paint('#e2ab8c','#a65a50',1.5,'#9a745a',.76,.34,freck=.3,wr=.45);quill(c)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Grant
@ch('gran',sex='male',old=.32,muscle=.68,weight=.55,height=-.05,det={'head/head-square':.5,'nose/nose-scale-vert-incr':.2,'eyes/@eye-bag-incr':.3})
def f(c):
    c.eyes('#5f7f92');b='#18213c'
    legs(c,'#3d5478','#14110f',1.15);tunic(c,b);frock(c,b,-3.2)
    for s in(-1,1):buttonsrow(c,s*.52,c.sh+.1,c.hip+1.3,7,r=.085)
    c.strip([[.0,c.nk-.4],[0,c.hip+.6]],.07,.04,'#0e1426','wool',.9);c.ring(c.nk-.2,c.nk+.36,.1,b,'wool',.88,0,tilt=-.12,thick=.08);belt(c,.8,'#17120e');c.strip([[.4,c.hip+.9],[.55,c.hip-1.3]],.3,.22,'#a5802e','silk',.5)
    boards(c,'#10182c')
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*-.28,.72,0]
        for k in(-.3,0,.3):star(c,sh+[x*k*.95,-abs(k)*.0-x*x*k*.28,.0],.12,'#f0e2b0','chest')
        c.limb(s,'arm',1.72,1.92,.2,'#10182c','wool',.8)
    H=S(c);h='#4a3020';soft(c,h,.45,.72,.32,.1,1300,.1,.02,comb(.7,.6,.3));beardy(c,h,.34,1700,cheek=.04,curl=.03,w=.1,ml=.36,mn=420)
    br=lambda v,th,r,y:v+np.stack([0*r*th,np.clip(r-1.05,0,1)*(.34*np.sin(th)**2-.2*np.cos(th)**2),0*r*th],-1)
    hat(c,[[.95,.5],[1.05,.53],[1.4,.55],[1.75,.58],[1.77,.61],[1.4,.62],[1.06,.63],[1.03,1.0],[.99,1.3],[.8,1.5],[.4,1.46],[0,1.4]],'#15131a','wool',.9,f=br,seg=72);hat(c,[[1.05,.62],[1.1,.65],[1.1,.76],[1.04,.8]],G,'metal',.35,1)
    q=np.array([c.E[0]-.12,c.my-.01,c.mz-.04]);lines(c,[q,q+[-.12,-.06,.5]],[.06,.07],'#5a3320','wood',.7,0,'jaw');ell(c,q+[-.125,-.063,.53],[.066,.066,.05],'#ff8a40','flat',.9,0,'jaw')
    c.brows(h,140,1.2,.3);c.paint('#dba27e','#94544a',1.1,h,.72,.32,stub=.35,wr=.4);sword(c,5.6,.17,.9,G,'#14100e',.4,True)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Eisenhower
@ch('ikee',sex='male',old=.55,muscle=.62,weight=.5,height=.15,det={'head/head-oval':.6,'forehead/forehead-scale-vert-incr':.6,'mouth/mouth-scale-horiz-incr':.6,'mouth/mouth-angles-up':.6,'ears/@ear-wing-incr':.4,'nose/nose-width2-incr':.2},scowl=.2)
def f(c):
    c.eyes('#5a86a8');o='#4a4630'
    c.cloth(lambda a,l,s,y,p:(l&(s<1.92))|(~a&(y<c.hip+.6)),.11,'#8a7a5c','wool',.9,0,.07);shoes(c,'#3a2012',1.84)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.93))|(~a&~l&(y>c.hip+.55)&(y<c.nk+.12)),.17,o,'wool',.88,0,.1,coatc(c,o,'#a8987a',2.4,.5),torso=True);lapels(c,o,.45,2.4,.5);c.ring(c.hip+.65,c.hip+1.15,.16,o,'wool',.88);c.ring(c.nk-.2,c.nk+.36,.06,'#a8987a','linen',.8,0,tilt=-.12)
    c.strip([[0,c.nk-.2],[0,c.hip+2.5]],.3,.11,'#6a5f46','silk',.6,taper=([0,.12,1],[.9,.7,1.1]));buttonsrow(c,0,c.hip+2.2,c.hip+1.35,3,r=.07)
    for s in(-1,1):c.strip([[s*.98,c.sh-1.0],[s*.98,c.sh-1.75]],.8,.07,o,'wool',.88,n=14);c.strip([[s*.58,c.sh-1.0],[s*1.38,c.sh-1.0]],.24,.12,'#3c3926','wool',.88,n=14)
    for r in range(3):
        for k in range(3):v,t=box(c.at(.72+k*.27,c.sh-.55-.13*r)+[0,0,.09],[.25,.11,.05]);put(c,v,t,['#a8202c','#2a5a9a','#d8b23a','#3a7a4a','#c8c4b8','#7a3a8a'][(r*2+k*5)%6],'silk',.5,0,'chest')
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*-.2,.52,0];v,t=box([0,0,0],[1.1,.08,.44],.3);v=v@rotm(np.array([0,0,1.]),-x*.3).T+sh;put(c,v,orient(v,t),o,'wool',.88,0,W=rigid('chest')*.6+rigid('ua'+s)*.4)
        for a in np.arange(5)*1.2566:star(c,sh+[x*-.02+.16*np.sin(a),.1,.16*np.cos(a)],.08,'#e6e8ea','chest')
        c.limb(s,'arm',1.76,1.93,.2,'#3c3926','wool',.88)
    H=S(c);c.hair(600,lambda p:((c.scalp(p,.95,.12,.5)>0)&(c.rel(p)[:,1]<.36)).astype(float),.24,comb(-.3,1.,.2),'#b8a890',.07,6,0,.003,1,.03,.12,seed=2);tl=-.06
    hat(c,[[1.04,.42],[1.1,.44],[1.1,.72],[1.06,.76]],'#3a2616','leather',.4,tilt=tl);hat(c,[[1.06,.72],[1.2,.8],[1.48,1.12],[1.5,1.2],[1.3,1.3],[.6,1.36],[0,1.34]],o,'wool',.88,tilt=tl-.06,f=lambda v,th,r,y:v+np.stack([0*r*th,.22*np.clip(r-1.05,0,1)*np.cos(th)+0*y,0*r*th],-1))
    n=30;a=np.linspace(-1.05,1.05,n)[:,None];w=np.linspace(0,1,8)[None];v=np.stack([np.sin(a)*(c.hw+.12+.12*w),.47-.2*w-.03*np.cos(a)*w,np.cos(a)*(1.08+.62*w*np.cos(a)**.6)],-1).reshape(-1,3)+H;t=tri(grid(n,8));N=nrm(v,t);t=t if N[:,1].mean()>0 else t[:,::-1];N=nrm(v,t);j=len(v);c.o.add(np.concatenate([v,v-N*.05]),np.concatenate([t,t[:,::-1]+j]),np.tile(hexc('#2e1c10'),(2*j,1)),'leather',.2,0,rigid('head'),np.concatenate([N,-N]))
    p=H+[0,.92,1.3];ell(c,p,[.15,.17,.06],G);
    for s in(-1,1):lines(c,[p,p+[s*.26,.1,-.04]],[.07,.03],G)
    c.brows('#b0a08a',90,.9,-.2);c.paint('#e2ac90','#a05e52',1.5,'#b8a890',.95,.5,wr=.9,scalpon=False)
    v,t=tube([[0,-1.6,0],[0,4.8,0]],.42,24);W_(c,v,t,'#d9c79a','linen',.85,0)
    for y in(-1.2,1.6,4.3):v,t=lathe([[.41,y-.12],[.46,y-.1],[.46,y+.1],[.41,y+.12]],24);W_(c,v,t,'#7a1c22','silk',.5,0)
    for y in(-1.62,4.82):v,t=ball([0,y,0],[.3,.02,.3]);W_(c,v,t,'#b8a272','linen',.9,0)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Stalin
@ch('stal',sex='male',old=.48,muscle=.6,weight=.66,height=-.25,det={'head/head-square':.3,'nose/nose-scale-vert-incr':.3,'nose/nose-width2-incr':.4,'cheek/@cheek-bones-incr':.3,'forehead/forehead-scale-vert-decr':.4,'eyes/@eye-height2-decr':.4})
def f(c):
    c.eyes('#6a5426');k='#8d8a78'
    legs(c,'#26304a','#100e0e',1.08,.3)
    for sd,x in(('L',1),('R',-1)):pass
    tunic(c,k);c.skirt(-1.7,k,.3,'wool',.88,.05,.36,7);c.strip([[0,c.nk-.3],[0,c.hip+.2]],.24,.05,'#827f6d','wool',.88);buttonsrow(c,0,c.sh+.1,c.hip+.7,5,r=.1)
    for s in(-1,1):
        for y,h in((c.sh-1.2,.75),(c.hip+.3,.8)):c.strip([[s*.95,y+h/2],[s*.95,y-h/2]],.85,.07,k,'wool',.88,n=16);c.strip([[s*.52,y+h/2],[s*1.38,y+h/2]],.24,.12,'#827f6d','wool',.88,n=16);c.buttons([(s*.95,y+h/2-.03)],r=.06)
    c.ring(c.nk-.22,c.nk+.42,.1,k,'wool',.88,0,tilt=-.12,thick=.09);c.ring(c.nk+.3,c.nk+.5,.05,'#ece6d8','linen',.8,0,tilt=-.12);boards(c,'#b8923a')
    for s in 'LR':c.limb(s,'arm',1.72,1.92,.2,k,'wool',.88);c.limb(s,'arm',1.72,1.76,.26,'#8a1c22','wool',.8)
    H=S(c);h='#4f4a48';soft(c,h,.95,.66,.26,.04,2200,.11,.01,lambda p,o,t:np.stack([.2*np.sign(o[:,0]),.45*(1-t)-.35*t+0*p[:,0],-1+0*p[:,0]],1),8,.7,.12,.24);beardy(c,'#443d3a',jaw=False,ml=.52,mn=900,mup=.05);c.brows('#3a3432',150,1.3,.35);c.paint('#cf9c7c','#8a5048',1.1,h,.66,.26,stub=.2,wr=.7,freck=.35)
    # an outsized smoking pipe
    v,t=tube([[0,-1.4,0],[0,0,0],[0,2.6,0],[.1,3.5,0],[.5,4.1,0]],[.1,.13,.15,.22,.36],14);W_(c,v,t,'#1a1210','wood',.25,0);v,t=lathe([[.0,3.6],[.5,3.62],[.68,4.0],[.72,4.6],[.66,5.3],[.5,5.32],[.48,4.7],[0,4.6]],28);W_(c,v+[.75,0,0],t,'#5a2a16','wood',.22,0);v,t=lathe([[.0,4.9],[.48,4.92]],20);W_(c,v+[.75,0,0],t[:,::-1],'#ff7a30','flat',.9,0);v,t=lathe([[.16,2.5],[.2,2.55],[.2,2.75],[.16,2.8]],18);W_(c,v,t,'#c8ccd0','metal',.25,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Mussolini
@ch('muss',sex='male',old=.4,muscle=.72,weight=.72,height=-.12,det={'head/head-square':.7,'chin/chin-prominent-incr':1.,'chin/chin-prognathism-incr':.7,'chin/chin-width-incr':.6,'mouth/mouth-lowerlip-volume-incr':.6,'mouth/mouth-angles-down':.6,'neck/neck-scale-horiz-incr':.5,'neck/neck-double-incr':.4,'head/head-fat-incr':.3},scowl=1.)
def f(c):
    c.eyes('#2e2016');k='#565a48'
    legs(c,k,'#0f0d0d',1.05,.42);tunic(c,k);c.skirt(-1.2,k,.35,'wool',.88,.05,.4,7);c.ring(c.nk-.2,c.nk+.3,.06,'#17161a','linen',.8,0,tilt=-.12)
    for s in(-1,1):c.strip([[s*.05,c.sh-.75],[s*.42,c.sh+.1],[s*.62,c.nk-.1]],.5,.08,'#4a4e3e','wool',.88)
    c.strip([[0,c.nk-.25],[0,c.sh-.8]],.28,.1,'#17161a','silk',.5);buttonsrow(c,0,c.sh-1.0,c.hip+1.6,3,r=.085)
    for s in(-1,1):
        for y,h in((c.sh-1.3,.7),(c.hip+.2,.75)):c.strip([[s*.98,y+h/2],[s*.98,y-h/2]],.82,.07,k,'wool',.88,n=16);c.strip([[s*.56,y+h/2],[s*1.4,y+h/2]],.24,.12,'#4a4e3e','wool',.88,n=16)
    # far too many medals
    r=np.random.default_rng(3)
    for i in range(4):
        for j in range(5):
            p=c.at(.5+j*.24,c.sh-.05-i*.0-.34*i)+[0,0,.13];
            v,t=box(p,[.19,.16,.04]);put(c,v,t,['#a8202c','#d8d4c8','#2a5a9a','#3a7a4a','#d8b23a'][r.integers(5)],'silk',.5,0,'chest');ell(c,p+[0,-.16,.03],[.085,.085,.035],G if (i+j)%2 else '#cfd4d8',b='chest')
    belt(c,.95,'#1a120e',G,.4,True);boards(c,'#4a4e3e')
    for s in 'LR':c.limb(s,'arm',1.7,1.92,.2,'#17161a','wool',.85)
    H=S(c);c.brows('#1a1412',150,1.3,.6);c.paint('#d8a07c','#8e5046',1.3,None,wr=.5,stub=.34,stubc='#3a3230')
    v,t=tube([[0,-1.2,0],[0,.5,0]],.16,12);W_(c,v,t,'#1a1a1e','leather',.5,0)
    v,t=lathe([[.0,.5],[.3,.52],[.34,.8],[.42,1.4],[.7,2.8],[1.15,4.0],[1.6,4.6],[1.66,4.62],[1.62,4.7],[1.1,4.1],[.62,2.8],[.3,1.4],[0,1.3]],36);W_(c,v,t,'#c8a24a','metal',.28,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.05))
# ---------------------------------------------------------------- Nero
@ch('nero',sex='male',old=.05,muscle=.42,weight=.86,height=.0,det={'head/head-fat-incr':.7,'neck/neck-double-incr':.8,'neck/neck-scale-horiz-incr':.5,'head/head-round':.6,'mouth/mouth-lowerlip-volume-incr':.4,'eyebrows/eyebrows-trans-down':.4,'chin/chin-prominent-incr':.3})
def f(c):
    c.eyes('#6a8290');p='#4c1448';wt='#e6dcc6'
    c.cloth(lambda a,l,s,y,q:(l&(s<.55))|(~a&(y<c.hip+.6)),.06,wt,'linen',.9,0,.06)
    c.cloth(lambda a,l,s,y,q:(a&(s<.8))|(~a&~l&(y>c.hip-.2)&(y<c.nk-.25)),.1,wt,'linen',.85,0,.09,torso=True)
    g=lambda v,k,t,th:np.where((t>.94)[:,None],hexc(G),k)
    c.skirt(-6.3,wt,.35,'linen',.85,.12,.12,13,g);c.skirt(-4.4,p,.5,'silk',.5,.15,.22,11,g,part=lambda th,y:(th>-2.4)&(th<.95+.16*(y+4)))
    c.strip([[1.45,c.sh+.62],[.4,c.sh-1.1],[-.8,c.hip+.9],[-1.5,c.hip+.2]],1.35,.16,p,'silk',.5,taper=([0,.5,1],[.75,1.,1.1]),n=60,cf=lambda v,k:k*(1+.35*np.sin((v[:,0]*.8+v[:,1])*7))[:,None]);c.strip([[1.0,c.sh+.65],[-.1,c.sh-1.35],[-1.3,c.hip+1.5]],.12,.24,G,'silk',.35,.8,n=60)
    c.strip([[1.45,c.sh+.6],[.9,c.sh-1.],[.2,c.hip+.8]],1.1,.14,p,'silk',.5,back=True,n=50);c.ring(c.hip+1.0,c.hip+1.3,.14,G,'metal',.3,1);ell(c,c.at(1.05,c.sh+.35)+[0,0,.2],[.28,.28,.12],G,b='chest')
    for s in 'LR':c.limb(s,'arm',1.6,1.9,.03,G,'metal',.25,1);c.limb(s,'arm',.78,.86,.1,G,'silk',.4,.7);c.limb(s,'leg',1.9,1.98,.05,'#5a2f18','leather',.5)
    shoes(c,'#5a2f18',1.97);H=S(c);h='#8a4f26'
    soft(c,h,.55,.72,.32,.1,2300,.1,.07,comb(-.7,.5,.4),7,.5,.1,.25,cf=2.2)
    m=lambda q:((c.rel(q)[:,1]<c.my-c.E[1]-.38)&(c.rel(q)[:,1]>c.my-c.E[1]-1.15)&(c.rel(q)[:,2]>-1.1)&(c.rel(q)[:,2]<.2)).astype(float);c.hair(1300,m,.3,lambda q,o,t:np.stack([.2*np.sign(o[:,0]),-.7-0*q[:,0],.3+0*q[:,0]],1),h,.08,6,.2,.05,2,.03,.6,seed=6,guard=False)
    for s in(-1,1):
        for i in range(11):
            a=s*(.35+i*.235);R=np.array([np.sin(a)*(c.hw+.33),.66+.1*np.cos(a),np.cos(a)*1.3])+H
            for k in(-1,0,1):v,t=ball([0,0,0],[.075,.24,.02],8,8);v=v@rotm(np.array([0,0,1.]),s*(-1.25+k*.5)).T@rotm(np.array([0,1.,0]),a).T+R+np.array([np.sin(a)*.05,k*.09,np.cos(a)*.05]);put(c,v,t,'#e0b040','metal',.25,1)
    c.brows(h,130,1.1,.3);c.paint('#e6b294','#b05a54',1.5,h,.72,.32,blush=.2)
    v,t=tube([[0,-1.1,0],[0,1.2,0]],.13,12);W_(c,v,t,G);v,t=ball([0,1.6,0],[.95,.62,.3]);W_(c,v,t,'#7a4520','wood',.35,0)
    for s in(-1,1):v,t=tube([[s*.6,1.7,0],[s*1.35,2.6,0],[s*1.2,3.7,0],[s*.85,4.5,0],[s*1.15,5.1,0],[s*1.4,5.0,0]],[.17,.15,.13,.12,.1,.05],12);W_(c,v,t,G)
    v,t=tube([[-1.15,4.4,0],[1.15,4.4,0]],.09,10);W_(c,v,t,G)
    for x in np.linspace(-.5,.5,7):v,t=tube([[x*.6,1.7,.3],[x*1.2,4.4,.08]],.02,6);W_(c,v,t,'#f4ecd0','metal',.3,.6)
    return lambda a,l,s,y:(a&(s>.7))|(~a&~l&(y>c.sh-.1))|(l&(s>.4))
# ---------------------------------------------------------------- Cromwell
@ch('crom',sex='male',old=.45,muscle=.76,weight=.62,height=.05,det={'nose/nose-width2-incr':.6,'nose/nose-width3-incr':.5,'nose/nose-scale-vert-incr':.4,'head/head-square':.5,'chin/chin-width-incr':.3,'eyes/@eye-bag-incr':.4})
def f(c):
    c.eyes('#6a7a80');bf='#9a7440'
    c.cloth(lambda a,l,s,y,p:(l&(s<1.2))|(~a&~l&(y<c.hip+.6)),.2,'#2a2220','wool',.9,0,.1);c.cloth(lambda a,l,s,y,p:l&(s>1.0),.17,'#3a2214','leather',.42,0,.06)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip-.1)&(y<c.nk+.05)),.13,bf,'leather',.62,0,.06,torso=True);c.skirt(-2.4,bf,.4,'leather',.62,.05,.36,7,part=lambda th,y:np.abs(th)>.1)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.95)&(y<c.sh+.5),.27,'#2c3036','metal',.34,1,0,torso=True,joint=0);c.strip([[0,c.sh-.1],[0,c.hip+1.1]],.1,.08,'#4a5058','metal',.3,1)
    for s in(-1,1):
        for i in range(9):y=c.hip+1.15+i*.4;x=1.35-.02*i;ell(c,c.at(s*min(x,1.3),y)+[0,0,.03],[.06,.06,.04],G,b='chest')
    for s in(-1,1):c.strip([[s*.75,c.sh+.6],[s*.62,c.sh-.5]],.26,.12,'#3a2214','leather',.45,n=16)
    c.ring(c.hip+.6,c.hip+1.0,.2,'#8a1c22','silk',.5);c.strip([[-1.0,c.hip+.8],[-1.15,c.hip-1.4]],.4,.24,'#8a1c22','silk',.5)
    n=120;a=np.linspace(0,2*np.pi,n,endpoint=False)[:,None];w=np.linspace(0,1,9)[None];rx=.52+1.15*w;rz=.52+.85*w;v=np.stack([np.sin(a)*rx,c.nk+.18-.75*w**1.3-.1*w*np.cos(a)*(np.cos(a)>0),np.cos(a)*rz+c.J['neck01'][0][2]+.05+.18*w*(np.cos(a)>0)],-1).reshape(-1,3);t=tri(grid(n,9,True));N=nrm(v,t)
    if N[:,1].mean()<0:t=t[:,::-1];N=-N
    j=len(v);c.o.add(np.concatenate([v,v-N*.05]),np.concatenate([t,t[:,::-1]+j]),np.tile(hexc('#ece6d8'),(2*j,1)),'linen',.85,0,rigid('chest'),np.concatenate([N,-N]))
    for s in 'LR':c.limb(s,'arm',1.45,1.9,.12,'#ece6d8','linen',.85,prof=([0,.8,1],[2.6,.6,.2]));c.limb(s,'leg',1.02,1.24,.22,'#3a2214','leather',.45,prof=([0,.8,1],[.2,2.2,2.4]))
    H=S(c);h='#5f4a38';soft(c,h,1.6,.86,.44,-.02,1900,.13,.05,lambda p,o,t:np.stack([.5*np.sign(o[:,0])*(1-t),-1+0*p[:,0],-.4+.2*t+0*p[:,0]],1),9,.4,.09,.24,cf=1.4);beardy(c,h,.2,160,True,False,True,ml=.24,mn=260)
    for x,y in((-.42,-.34),(.3,.42),(-.14,-.98)):  # painted "warts and all"
        o=np.array([[c.E[0]+x,c.E[1]+y,4.]]);hh=c.head.ray.intersects_location(o,np.array([[0,0,-1.]]),multiple_hits=False)[0]
        if len(hh):ell(c,hh[0],[.05,.05,.04],'#b4745a','skin',.5,0,'head' if y>-.8 else 'jaw')
    c.brows(h,150,1.4,.3);c.paint('#d89f80','#8e5048',1.5,h,.86,.44,stub=.24,wr=.8);sword(c,6.,.19,0,'#9aa2aa','#2a1810',.6)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.1))
