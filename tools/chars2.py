from chars import *
import chars
def S(c):chars.seth(c);return hc(c)
def ell(c,p,r,col,mat='metal',ro=.3,m=1,b='head'):v,t=ball(p,r,20,12);put(c,v,t,col,mat,ro,m,b)
def flap(c,H,L,h,yb,zw,col,trim=G,back=True,arc=.0,k=.55):
    """a felt hat brim turned up on both sides (bicorne)"""
    n,m=60,12;u=np.linspace(-1,1,n)[:,None];w=np.linspace(0,1,m)[None];q=np.sqrt(np.clip(1-u**2,0,1));top=h*np.clip(1-np.abs(u)**2.2,0,1)**.6
    for s in(1,-1):
        x=u*L;y=yb+arc*np.abs(u)**2+w*top*(1. if s>0 else 1.12)+.12*(1-w);z=s*(zw*q**k*(1-.42*w)+.03);v=np.stack([x+0*w,y,z],-1).reshape(-1,3)+H;t=tri(grid(n,m));N=nrm(v,t)
        if N[:,2].mean()*s<0:t=t[:,::-1];N=-N
        c0=np.tile(hexc(col),(len(v),1));W=np.broadcast_to(w,(n,m)).reshape(-1);c0[W>.93]=hexc(trim);j=len(v)
        c.o.add(np.concatenate([v,v-N*.07]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([c0,c0*.5]),'wool',.8,0,rigid('head'),np.concatenate([N,-N]))
        P=np.stack([x[:,0],yb+arc*np.abs(u[:,0])**2+top[:,0]*(1. if s>0 else 1.12)+0*x[:,0],s*(zw*q[:,0]**k*.58+.05)],1)+H;v,t=tube(P,.045,8);put(c,v,t,trim,'metal',.35,1)
def ruff(c,y,r0,r1,col='#f4efe2',amp=.17,n=26,tilt=.25,th=1.):
    a=np.arange(n*10)/(n*10)*2*np.pi;w=np.linspace(0,1,6)[None];A=a[:,None];r=r0+(r1-r0)*w;v=np.stack([np.sin(A)*r*1.02,y+amp*np.sin(A*n)*(w**.7)*1.+.0*A,np.cos(A)*r+c.J['neck01'][0][2]+.02],-1).reshape(-1,3);v[:,1]-=tilt*(v[:,2]-.1)*.35;t=tri(grid(n*10,6,True));N=nrm(v,t);j=len(v);k=np.tile(hexc(col),(j,1))*(.8+.2*np.broadcast_to(np.sin(A*n)*.5+.5,(n*10,6)).reshape(-1,1));w_=rigid('chest')*.6+rigid('neck')*.4
    c.o.add(np.concatenate([v,v-N*.02]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([k,k]),'linen',.8,0,w_,np.concatenate([N,-N]))
def lines(c,pts,r,col,mat='metal',ro=.3,m=1,b='head'):v,t=tube(pts,r,8);put(c,v,t,col,mat,ro,m,b)
def cravat(c,col='#f4efe6',kn=True):
    c.ring(c.nk-.2,c.nk+.36,.07,col,'linen',.75,0,tilt=-.12,thick=.08)
    if kn:
        for i,(x,l) in enumerate(((-.12,1.),(.13,1.25),(0,.7))):c.strip([[x*.4,c.nk-.3],[x,c.nk-.3-l]],.34-.05*i,.12+.05*i,col,'linen',.75,taper=([0,.4,1],[.6,1,1.15]),n=16)
        ell(c,c.at(0,c.nk-.42)+[0,.05,.16],[.17,.15,.12],col,'linen',.75,0,'chest')
def buttonsrow(c,x,y0,y1,n,**k):c.buttons([(x,y0+(y1-y0)*i/(n-1)) for i in range(n)],**k)
def soft(c,col,L=.5,front=.74,temple=.36,side=0,n=1600,w=.11,curl=.02,fn=None,seg=7,lift=.35,clear=.05,var=.11,grav=.0,seed=2,back=1.,down=.4,cf=2.):
    n=int(n*1.45);w*=.62
    c.hair(n,lambda p:(c.scalp(p,front,side,temple)>0).astype(float),L,fn or comb(back,down,.3),col,w,seg,grav,curl,cf,clear,lift,var,seed)
# ---------------------------------------------------------------- Napoleon
@ch('napo',sex='male',old=.18,muscle=.58,weight=.62,height=-.28,det={'chin/chin-prominent-incr':.4,'nose/nose-greek-incr':.4,'head/head-round':.4,'head/head-fat-incr':.25,'chin/chin-cleft-incr':.4})
def f(c):
    c.eyes('#5a7486');navy='#182548';white='#ece4d2'
    suit(c,navy,white,white,1.05,.75,'#15121a',True,False,tl=-3.6,cuffs='#efe9dc')
    c.skirt(-3.4,navy,.35,'wool',.88,.05,.16,7,part=lambda th,y:np.abs(th)>1.05+.16*np.clip(c.hip-y,0,6),W='tail',cf=lambda v,k,t,th:np.where((np.abs(np.abs(th)-1.15-.16*np.clip(c.hip-v[:,1],0,6))<.07)[:,None],hexc('#a31c26'),k))
    c.ring(c.nk-.22,c.nk+.42,.13,'#a31c26','wool',.8,0,tilt=-.1,thick=.09);c.ring(c.nk+.3,c.nk+.5,.05,white,'linen',.8,0,tilt=-.1)
    for s in(-1,1):buttonsrow(c,s*.98,c.sh-.2,c.hip+1.3,6,r=.075)
    buttonsrow(c,0,c.sh+.1,c.hip+1.1,8,r=.05)
    c.strip([[-1.25,c.sh+.5],[-.3,c.sh-1.6],[1.1,c.hip+.75]],.5,.09,'#a31c26','silk',.5,cf=lambda v,k:k);c.strip([[1.25,c.sh+.55],[.35,c.sh-1.5],[-1.1,c.hip+.75]],.05,.05,G,'metal',.3,1)
    p=c.at(.72,c.sh-1.35)+[0,0,.12]
    for a in np.arange(5)*1.2566:lines(c,[p,p+[.2*np.sin(a),.2*np.cos(a),0]],[.03,.075],'#f2ead6','metal',.3,.3,'chest')
    ell(c,p,[.09,.09,.06],G,b='chest')
    c.ring(c.hip+.75,c.hip+1.05,.14,white,'leather',.5);v,t=box(c.at(0,c.hip+.9)+[0,0,.16],[.42,.34,.08]);put(c,v,t,G,b='pelvis')
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*.12,.6,0];v,t=ball(sh,[.62,.13,.52],24,10);put(c,v,t,G,W=rigid('chest')*.45+rigid('ua'+s)*.55)
        for i in range(26):
            a=(i/25-.5)*3.5;q=sh+[x*np.cos(a)*.58,-.02,np.sin(a)*.5];v,t=tube([q,q+[x*.05,-.2,0],q+[x*.03,-.46,0]],.05,6);put(c,v,t,'#c9942c',W=rigid('chest')*.35+rigid('ua'+s)*.65)
        c.limb(s,'arm',1.55,1.92,.24,'#a31c26','wool',.8);c.limb(s,'leg',1.16,1.24,.17,G,'metal',.3,1)
    H=S(c);soft(c,'#3a2416',.38,.7,.3,.1,1200,.1,.01,comb(-.8,.5,.3));under(c,.64);flap(c,H+[0,.0,.05],1.9,1.2,.5,1.1,'#17141c',G,arc=-.05)
    v,t=ball(H+[0,.55,0],[c.hw+.12,.6,1.05],24,12);put(c,v,t,'#17141c','wool',.85,0)
    for r,k,d in((.2,'#b01c2a',0),(.14,'#f0ece0',.03),(.075,'#22438f',.06)):ell(c,H+[.55,1.05,.86+d],[r,r,.05],k,'silk',.5,0)
    c.brows('#33211a',120,1.05,.4);c.paint('#e2b394','#a8605a',1.1,'#3a2416',.7,.3,stub=.12)
    sword(c,5.7,.17,.8,G,'#17141a',.45,True)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.1))
# ---------------------------------------------------------------- Tesla
@ch('tesl',sex='male',old=.25,muscle=.45,weight=.28,height=.3,det={'head/head-oval':.6,'cheek/@cheek-inner-decr':.4,'nose/nose-scale-vert-incr':.35,'chin/chin-width-decr':.4,'cheek/@cheek-bones-incr':.3,'ears/@ear-wing-incr':.4})
def f(c):
    c.eyes('#5f8296')
    suit(c,'#20242f','#ece8de','#1b1e28',2.3,.34,'#0e0d12',False,False);c.skirt(-1.4,'#20242f',.22,'wool',.88,.05,.15,7,part=lambda th,y:np.abs(th)>.3+.14*np.clip(c.hip+.6-y,0,6),W='tail')
    c.ring(c.nk-.1,c.nk+.5,.05,'#f4f0e6','linen',.7,0,tilt=-.1);c.strip([[0,c.nk-.25],[0,c.hip+2.4]],.36,.13,'#5a1726','silk',.45,taper=([0,.12,1],[.8,.7,1.1]),n=30);ell(c,c.at(0,c.nk-.3)+[0,0,.12],[.17,.17,.13],'#5a1726','silk',.45,0,'chest')
    buttonsrow(c,0,c.hip+2.2,c.hip+.75,3,r=.085,col='#0c0c10',mat='flat',rough=.35,metal=0);c.strip([[.55,c.sh-.95],[1.1,c.sh-.9]],.18,.08,'#f0ece2','linen',.8,n=10);lines(c,[c.at(-.35,c.hip+1.8)+[0,0,.05],c.at(-.6,c.hip+1.5)+[0,0,.08],c.at(-.95,c.hip+1.75)+[0,0,.05]],.025,G,b='spine')
    S(c);soft(c,'#17121a',.62,.7,.3,.02,2000,.085,.004,lambda p,o,t:np.stack([np.sign(o[:,0]+.0)*np.clip(1.3-1.0*np.abs(p[:,0]),.2,2)*np.clip(p[:,1]-c.E[1]+.2,0,1),-.6-0*t-np.clip(1-(p[:,1]-c.E[1]),0,1),-.75+0*p[:,0]],1),clear=.035,lift=.12,var=.12)
    beardy(c,'#17121a',jaw=False,ml=.25,mn=420);c.brows('#17121a',140,1.2,.3);c.paint('#e2b496','#a8625a',.8,'#17121a',.7,.3,stub=.14)
    v,t=lathe([[.0,-.55],[.2,-.55],[.22,-.4],[.22,.35],[.3,.42],[.3,.55],[.18,.6],[0,.6]],24);W_(c,v,t,'#8a4a22','metal',.35,1)
    for y in(.44,.49,.54):v,t=lathe([[.28,y-.02],[.33,y],[.28,y+.02]],24);W_(c,v,t,G)
    a=np.linspace(0,np.pi,18);v,t=lathe(np.stack([np.sin(a)*np.where(a>1.2,.62,.62*(.35+.65*ss(0,1.2,a))),1.45-np.cos(a)*.86],1)[::1],32);W_(c,v,t,'#bfe9f4','flat',.04,.0)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Lincoln
@ch('linc',sex='male',old=.5,muscle=.6,weight=.22,height=.5,det={'head/head-rectangular':.7,'cheek/@cheek-inner-decr':.9,'cheek/@cheek-bones-incr':.8,'nose/nose-scale-vert-incr':.5,'nose/nose-scale-depth-incr':.4,'nose/nose-hump-incr':.3,'chin/chin-prominent-incr':.5,'chin/chin-height-incr':.4,'ears/@ear-scale-incr':.7,'ears/@ear-wing-incr':.7,'mouth/mouth-lowerlip-volume-incr':.5})
def f(c):
    c.eyes('#6a7278')
    suit(c,'#1a181f','#e9e5da','#18161c',1.2,.5,'#0e0c10',False,True,tl=-3.0)
    c.strip([[0,c.sh-.35],[0,c.hip+1.0]],1.05,.03,'#141218','wool',.5,n=50,taper=([0,.25,1],[.1,.75,.8]));buttonsrow(c,0,c.sh-1.1,c.hip+1.2,6,r=.055)
    c.ring(c.nk-.1,c.nk+.52,.06,'#f0ece2','linen',.75,0,tilt=-.12)
    for s in(-1,1):v,t=ball(c.at(s*.26,c.nk-.18)+[0,.03,.14],[.27,.15,.09],14,10);put(c,v,t,'#0e0c11','wool',.4,0,'chest')
    ell(c,c.at(0,c.nk-.18)+[0,.03,.18],[.09,.1,.08],'#0e0c11','wool',.4,0,'chest')
    P=[c.at(x,c.hip+1.75-.35*(1-(x/.42)**2))+[0,0,.09] for x in np.linspace(-.42,.42,12)];lines(c,P,.026,G,b='spine')
    H=S(c);soft(c,'#1d1512',.5,.72,.32,.12,1500,.1,.03,comb(.9,.5,.4));beardy(c,'#1d1512',.5,1300,mus=False,cheek=-.02,curl=.05)
    hw=c.hw+.1;r=lambda y:1.0+.03*np.cos((y-1)*2)
    hat(c,[[.9,.52],[1.05,.55],[1.62,.66],[1.66,.70],[1.62,.72],[1.08,.64],[1.05,.7],[1.02,1.4],[1.03,2.1],[1.07,2.72],[1.05,2.79],[.9,2.8],[0,2.8]],'#121016','wool',.42,f=lambda v,th,r,y:v+np.stack([0*r*th,.18*np.clip(r-1.05,0,1)*np.cos(2*th)*-1.3,0*r*th],-1),tilt=-.05);hat(c,[[1.055,.64],[1.09,.66],[1.075,1.02],[1.04,1.03]],'#2a2632','wool',.6,tilt=-.05)
    c.hc=[dict(h,P=h['P'][k],c=h['c'][k],w=h['w'][k],wt=h['wt'][k]) for h in c.hc for k in [h['P'][...,1].max(1)<c.E[1]+.50]];c.brows('#1d1512',150,1.4,.35,.2);c.paint('#c8926e','#8a5248',.9,'#1d1512',.72,.32,stub=.2,wr=1.)
    v,t=tube([[0,-1.9,0],[0,1.5,.03],[0,4.9,0]],[.14,.12,.12],14,1.35);W_(c,v,t,'#9a6a3c','wood',.55,0)
    n=16;u=np.linspace(0,1,n)[:,None];w=np.linspace(-1,1,14)[None];x=-.35+2.1*u+.0*w;y=4.35+w*(.42+.5*u**1.8)-.05*u;z=.2*(1-u)**.8+.0*w;v=np.concatenate([np.stack([x+0*w,y,z+0*w],-1).reshape(-1,3),np.stack([x+0*w,y,-z+0*w],-1).reshape(-1,3)]);g=tri(grid(n,14));k=n*14;rim=[]
    t=np.concatenate([g[:,::-1],g+k]);N=nrm(v,t)
    if N[:k,2].mean()<0:t=t[:,::-1]
    cc=np.where((v[:,0]>1.35)[:,None],hexc('#e6eef4'),hexc('#58626c'));f_=v[t].reshape(-1,3);W_(c,f_,np.arange(len(f_)).reshape(-1,3),cc[t].reshape(-1,3),'metal',.3,1);v,t=box([-.32,4.35,0],[.5,.8,.42]);W_(c,v,t,'#4a525c','metal',.4,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Curie
@ch('curi',sex='female',old=.32,muscle=.42,weight=.42,det={'head/head-square':.25,'nose/nose-width1-incr':.3,'mouth/mouth-angles-down':.3,'forehead/forehead-scale-vert-incr':.4,'eyes/@eye-bag-incr':.4})
def f(c):
    c.eyes('#7f8c90');k='#232a33'
    c.cloth(lambda a,l,s,y,p:(l&(s<2.))|(~a&(y<c.hip+.6)),.05,'#15171c','silk',.7,0,.03)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip+.6)&(y<c.nk+.2)),lambda c:.1+.16*np.exp(-((c.S-.1)/.3)**2)*c.isarm,k,'wool',.88,0,.09,torso=True)
    c.skirt(-7.3,k,.75,'wool',.9,.13,.12,13);c.ring(c.hip+1.45,c.hip+1.8,.07,'#14181e','leather',.5);v,t=box(c.at(0,c.hip+1.62)+[0,0,.13],[.34,.3,.07]);put(c,v,t,'#b9c2c8','metal',.3,1,'spine')
    for x in(-.62,-.38,.38,.62):c.strip([[x,c.sh+.2],[x*.62,c.hip+1.8]],.07,.06,k,'silk',.6)
    buttonsrow(c,0,c.sh+.3,c.hip+2.,9,r=.06,col='#c9d2d8');c.ring(c.nk-.15,c.nk+.5,.05,'#e8e2d4','linen',.8,0,tilt=-.1)
    for s in(-1,1):c.strip([[s*.05,c.nk-.2],[s*.75,c.nk-.42]],.42,.07,'#e8e2d4','linen',.8,taper=([0,1],[1,.5]),n=16)
    ell(c,c.at(0,c.nk-.3)+[0,0,.12],[.14,.17,.07],'#c9d2d8','metal',.25,1,'chest')
    for s in 'LR':c.limb(s,'arm',1.78,1.98,.08,'#e8e2d4','linen',.8);c.limb(s,'arm',1.72,1.8,.1,k,'wool',.9)
    shoes(c,'#121014')
    H=S(c);soft(c,'#7a6350',.95,.74,.34,-.02,2400,.085,.035,lambda p,o,t:(H+[0,1.1,-.6]-p)*[.8,1.,1.]+np.array([0,.25*(1-t),-.35]),clear=.12,lift=.4,var=.28,cf=1.4)
    soft(c,'#8a7460',.5,.76,.36,-.05,260,.05,.09,lambda p,o,t:(H+[0,1.0,-.6]-p)*.8+np.stack([.5*np.sign(o[:,0]),.2-.5*t+0*p[:,0],0*p[:,0]],1),clear=.16,lift=.6,seed=5,cf=1.2)
    r=np.random.default_rng(3);n=420;u=np.linspace(0,1,9);a0=r.random(n)*6.28;tl=r.random((n,3))-.5;P=np.zeros((n,9,3));R=.42*r.uniform(.85,1.08,n);A=a0[:,None]+u*2.4;ph=(r.random(n)-.5)*2.4
    P[...,0]=np.cos(A)*R[:,None]*np.cos(ph)[:,None];P[...,1]=np.sin(ph)[:,None]*R[:,None]*.75+.12*np.sin(A*2);P[...,2]=np.sin(A)*R[:,None]*np.cos(ph)[:,None];P+=H+[0,1.12,-.55];c.hc.append(dict(P=P,c=np.clip(hexc('#7a6350')*(1+.25*r.normal(size=(n,1))),0,1),w=np.full(n,.13),b=BI['head'],wt=np.zeros((n,9))))
    ell(c,H+[0,1.1,-.55],[.36,.3,.36],'#4a3a2e','linen',.9,0)
    c.brows('#6b5544',100,.9,.1);c.paint('#e4b89e','#a8635c',.8,'#6a5442',.74,.34,wr=.45)
    v,t=lathe([[.0,.3],[.16,.3],[.17,.42],[.17,1.0],[.24,1.15],[.86,2.3],[.86,2.45],[.75,2.52],[0,2.52]],40);v=v*[1,-1,1]+[0,2.95,0];W_(c,v,t[:,::-1],'#bfe8dc','flat',.05,0)
    v,t=lathe([[.0,.52],[.74,.52],[.8,.62],[.45,1.3],[0,1.32]],36);W_(c,v,t,'#7dff2a','flat',.2,0);v,t=lathe([[.19,2.55],[.24,2.6],[.19,2.65]],24);W_(c,v,t,'#c9f0e4','flat',.1,0)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Shakespeare
@ch('shak',sex='male',old=.35,muscle=.5,weight=.45,det={'head/head-oval':.7,'forehead/forehead-scale-vert-incr':.6,'nose/nose-scale-vert-incr':.3,'chin/chin-width-decr':.3})
def f(c):
    c.eyes('#5a4a34');w='#4a1526'
    c.cloth(lambda a,l,s,y,p:l&(s<2.),.06,'#1e1722','silk',.7,0,.02);shoes(c,'#2e1a12',1.9)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip+.5)&(y<c.nk+.1)),lambda c:.13+.2*np.exp(-((c.S-.12)/.22)**2)*c.isarm,w,'silk',.55,0,.06,lambda v,k:np.where((np.abs(np.sin(v[:,0]*9))<.10)[:,None]&(np.abs(v[:,0])<1.6)[:,None],hexc(G),k),torso=True)
    c.skirt(-1.7,w,.75,'silk',.6,.12,.3,15,lambda v,k,t,th:np.where((np.abs(np.sin(th*7.5))<.28)[:,None],hexc('#c08a30'),k),slits=1)
    c.ring(-1.95,-1.6,.02,'#1e1722','silk',.6) if 0 else None
    c.ring(c.hip+.95,c.hip+1.25,.1,'#2a1610','leather',.5);buttonsrow(c,0,c.nk-.5,c.hip+1.3,12,r=.07)
    for s in 'LR':
        c.limb(s,'arm',1.7,1.95,.08,'#f0ebde','linen',.8,prof=([0,.6,1],[.3,1.5,3]));c.limb(s,'leg',1.0,1.1,.06,G,'silk',.5,.6)
        for i in range(5):a=c.limbs[s];
    for s in(-1,1):c.strip([[s*1.3,c.sh+.5],[s*.5,c.hip+1.2]],.09,.06,G,'silk',.45,.7)
    ruff(c,c.nk+.22,.55,1.5)
    c.cape('#1d1420',-2.6,2.2,'wool','#5a1a2c')
    S(c);soft(c,'#3f281a',1.15,1.35,.75,.02,1700,.12,.05,lambda p,o,t:np.stack([.5*np.sign(o[:,0])*(1-t),-1-0*p[:,0],-.35+.1*t+0*p[:,0]],1),clear=.06,lift=.4,cf=1.2)
    beardy(c,'#3f281a',.42,320,True,False,True,ml=.27,mn=420,mup=.35);c.brows('#3f281a',120,1.,.05);c.paint('#e2b294','#a3605a',.9,'#3f281a',1.35,.75,stub=.16,wr=.35)
    v,t=ball(c.E+[c.hw+.1,-.55,-.92],.06);put(c,v,t,G)
    u=np.linspace(0,1,40)[:,None];q=np.linspace(-1,1,13)[None];wd=.62*np.sin(np.clip(u*1.04+.06,0,1)*np.pi)**.6*(1-.3*u);x=.9*u**2+wd*q;y=.2+5.2*u-.35*np.abs(q)*(1-u);z=.12*np.abs(q)*1.+.05*np.sin(y*20)*np.abs(q);v=np.stack([x,y,z],-1).reshape(-1,3);t=tri(grid(40,13));n=len(v);kk=np.tile(hexc('#f0ebdf'),(n,1))*(.82+.18*np.sin(np.broadcast_to(y*26,(40,13)).reshape(-1,1)));kk[v[:,1]>4.6]*=[.45,.4,.45];N=nrm(v,t);c.wo.add(np.concatenate([v,v-N*.02]),np.concatenate([t,t[:,::-1]+n]),np.concatenate([kk,kk]),'silk',.8,0,rigid('wep'),np.concatenate([N,-N]))
    v,t=tube([[0,-1.1,0],[0,.4,0],[.22,2.6,.03],[.85,5.2,.03]],[.03,.075,.06,.02],10);W_(c,v,t,'#e8dcc0','flat',.35,0);v,t=tube([[0,-1.5,0],[0,-1.05,0]],[.01,.05],10);W_(c,v,t,'#14101c','metal',.3,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.1))
# ---------------------------------------------------------------- Beethoven
@ch('beet',sex='male',old=.42,muscle=.62,weight=.62,height=-.15,det={'head/head-square':.5,'chin/chin-prominent-incr':.4,'chin/chin-cleft-incr':.6,'mouth/mouth-angles-down':.6,'nose/nose-width2-incr':.4,'nose/nose-scale-vert-decr':.2,'eyebrows/eyebrows-trans-down':.4},scowl=1.)
def f(c):
    c.eyes('#5a5248');g='#2a2f2a'
    suit(c,g,'#ece6d8','#a3977e',1.3,.55,'#14100f',True,True,tl=-3.4)
    c.strip([[0,c.sh-.5],[0,c.hip+1.]],1.1,.04,'#6a5530','silk',.5,.1,n=50,taper=([0,.25,1],[.2,.8,.85]))
    for s in(-1,1):buttonsrow(c,s*.2,c.sh-1.2,c.hip+1.2,5,r=.055)
    cravat(c,'#a81c26')
    H=S(c)
    def wild(p,o,t):
        r=o-H-[0,.35,-.1];r=r/np.linalg.norm(r,axis=1,keepdims=True);return r*(1.2-.5*t)+np.stack([.3*np.sin(o[:,2]*9),-.55*t-.05+0*p[:,0],-.35+0*p[:,0]],1)
    soft(c,'#8a837a',.95,.76,.36,.12,3200,.095,.08,wild,9,.75,.12,.3,seed=2,cf=1.1);c.brows('#5e564e',190,1.7,.7,.2,-.03);c.paint('#d8a486','#96534c',1.2,'#6a625a',.76,.36,stub=.3,stubc='#4a4440',wr=.8)
    v,t=tube([[0,-.5,0],[0,-.1,0],[0,4.8,0]],[.12,.07,.025],12);W_(c,v,t,'#f0e8d6','flat',.35,0);v,t=ball([0,-.55,0],[.17,.32,.17]);W_(c,v,t,'#5a2f18','wood',.4,0)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Blackbeard
@ch('blac',sex='male',old=.3,muscle=.92,weight=.66,height=.25,det={'nose/nose-scale-horiz-incr':.4,'nose/nose-hump-incr':.4,'head/head-square':.4,'cheek/@cheek-bones-incr':.4,'eyebrows/eyebrows-trans-down':.3},scowl=1.)
def f(c):
    c.eyes('#3a2a1c');r='#4f1219'
    c.cloth(lambda a,l,s,y,p:(l&(s<1.34))|(~a&~l&(y<c.hip+.7)),.2,'#262a36','linen',.9,0,.12);c.cloth(lambda a,l,s,y,p:l&(s>1.2),.17,'#2e1a10','leather',.45,0,.07)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip-.1)&(y<c.nk+.05)),.2,r,'leather',.6,0,.09,coatc(c,r,'#d8ccb0',.8,.85),torso=True);lapels(c,r,.85,.8,.55,'leather')
    c.skirt(-4.6,r,.6,'leather',.6,.1,.2,9,part=lambda th,y:np.abs(th)>.7+.15*np.clip(c.hip-y,0,6),W='tail')
    for s in(-1,1):buttonsrow(c,s*1.0,c.sh-.4,c.hip+1.2,6,r=.085)
    c.strip([[1.35,c.sh+.5],[-.1,c.sh-1.5],[-1.35,c.hip+.8]],.42,.12,'#2e1a10','leather',.45);c.strip([[-1.35,c.sh+.5],[.1,c.sh-1.5],[1.35,c.hip+.8]],.42,.17,'#2e1a10','leather',.45)
    for(x,y,s)in((-.5,c.sh-1.15,1),(.55,c.sh-1.25,-1),(-.95,c.sh-2.1,1)):
        p=c.at(x,y)+[0,0,.38];a=np.array([s*.5,-.85,0]);lines(c,[p,p+a*.95],.075,'#3a3f48','metal',.35,1,'chest');v,t=tube([p-a*.05,p-a*.35+[-s*.1,0,0],p-a*.55+[-s*.34,.0,0]],[.1,.12,.1],10);put(c,v,t,'#7a4522','wood',.45,0,'chest');ell(c,p-a*.6+[-s*.36,0,0],[.12,.12,.12],G,b='chest');ell(c,p+[0,0,.08],[.1,.12,.06],G,b='chest')
    c.ring(c.hip+.7,c.hip+1.2,.24,'#2a160c','leather',.45);v,t=box(c.at(0,c.hip+.95)+[0,0,.3],[.72,.62,.1]);put(c,v,t,G,b='pelvis')
    for s in 'LR':c.limb(s,'arm',1.45,1.9,.26,'#2a0a0e','leather',.55);c.limb(s,'arm',1.45,1.5,.32,G,'metal',.3,1);c.limb(s,'leg',1.12,1.32,.2,'#3a2214','leather',.45,prof=([0,.8,1],[.2,2.4,2.6]))
    H=S(c);bk='#120d10';soft(c,bk,1.9,.74,.34,.05,2300,.1,.05,lambda p,o,t:np.stack([.45*np.sign(o[:,0])*(1-t),-1+0*p[:,0],-.45+.35*t+0*p[:,0]],1),9,.5,.1,.15,cf=1.6);beardy(c,bk,1.5,2300,cheek=.1,curl=.055,w=.1,ml=.75,mn=520,grav=.5,d=(0,-1,.55))
    for i,x in enumerate((-.42,-.14,.18,.46)):v,t=tube([[x,c.my-1.1,c.E[2]+.0],[x*1.15,c.my-1.75,c.E[2]+.12],[x*1.1,c.my-2.15,c.E[2]+.1]],[.13,.11,.05],10);put(c,v,t,bk,'wool',.6,0);v,t=lathe([[.12,-.05],[.16,0],[.12,.05]],12);put(c,v+[x*1.14,c.my-1.75,c.E[2]+.12],t,'#a01824','silk',.5,0)
    def tri3(v,th,r,y):
        e=np.clip((r-1.02)/1.05,0,1);up=(.5+.5*np.cos(3*(th-np.pi)))**1.0;pinch=1-.30*e*(1-up)*0-.42*e*(1-(.5+.5*np.cos(3*th)));return np.stack([v[...,0]*pinch,v[...,1]+e**.75*(1.25*(1-(.5+.5*np.cos(3*th)))+.12),v[...,2]*pinch],-1)
    hat(c,[[.96,.5]]+[[1.02+1.05*q,.56] for q in np.linspace(0,1,10)]+[[2.05,.62]]+[[1.02+1.0*q,.64] for q in np.linspace(1,0,8)]+[[1.0,.9],[.92,1.2],[.6,1.42],[0,1.5]],'#17120f','leather',.6,f=tri3,seg=96)
    P=[];
    for th in np.linspace(0,2*np.pi,97)[:-1]:
        g=.5+.5*np.cos(3*th);k=1-.42*(1-g);P.append([np.sin(th)*2.07*k*(c.hw+.1),.6+1.25*(1-g)+.12,np.cos(th)*2.07*k*1.06])
    lines(c,np.array(P+P[:1])+H,.05,G)
    z=H+[0,1.12,.98];ell(c,z,[.2,.2,.08],'#efe8d6','flat',.6,0);ell(c,z+[0,-.17,.0],[.12,.09,.07],'#efe8d6','flat',.6,0)
    for s in(-1,1):ell(c,z+[s*.075,.0,.07],[.05,.06,.03],'#0a0808','flat',.8,0);lines(c,[z+[s*.3,-.36,-.03],z+[-s*.3,-.14,-.03]],.04,'#efe8d6','flat',.6,0)
    for s in(-1,1):
        q=H+[s*(c.hw+.2),.5,.35];lines(c,[q,q+[s*.18,-.2,.1],q+[s*.22,-.5,.14]],.035,'#a08a5a','wool',.9,0);ell(c,q+[s*.22,-.54,.14],[.07,.09,.07],'#ff9a30','flat',.9,0)
    c.brows(bk,190,1.7,.7,.2,-.02);c.paint('#b87a58','#7a4038',1.3,bk,.74,.34,stub=.4,stubc='#1a1216',wr=.6)
    sword(c,5.2,.32,1.1,G,'#1d1210',.4,True,.09)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.5))
# ---------------------------------------------------------------- Newton
@ch('newt',sex='male',old=.4,muscle=.45,weight=.38,det={'nose/nose-scale-vert-incr':.5,'nose/nose-hump-incr':.5,'chin/chin-prominent-incr':.4,'cheek/@cheek-inner-decr':.4,'head/head-rectangular':.4,'chin/chin-cleft-incr':.4})
def f(c):
    c.eyes('#6a7a7c');b='#5a2416'
    c.cloth(lambda a,l,s,y,p:l&(s>1)&(s<2),.06,'#e4dcc8','silk',.6,0,.02);c.cloth(lambda a,l,s,y,p:(l&(s<1.12))|(~a&~l&(y<c.hip+.6)),.15,'#2e2822','wool',.9,0,.08);shoes(c,'#17110f',1.9)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.88))|(~a&~l&(y>c.hip-.1)&(y<c.nk+.05)),.19,b,'silk',.62,0,.08,coatc(c,b,'#38464e',.6,.8),torso=True)
    c.skirt(-3.3,b,.7,'silk',.62,.1,.2,9,part=lambda th,y:np.abs(th)>.62+.1*np.clip(c.hip-y,0,6),W='tail',cf=lambda v,k,t,th:np.where((np.abs(np.abs(th)-.72-.1*np.clip(c.hip-v[:,1],0,6))<.07)[:,None],hexc(G),k))
    c.skirt(-1.2,'#38464e',.2,'silk',.6,.03,.1,8,part=lambda th,y:np.abs(th)<.8)
    for s in(-1,1):c.strip([[s*.2,c.hip+.5],[s*.55,c.sh-1.4],[s*.85,c.sh+.5]],.18,.08,G,'silk',.45,.6);buttonsrow(c,s*.98,c.sh-.2,c.hip+.8,8,r=.07)
    buttonsrow(c,0,c.sh-.7,c.hip+.3,9,r=.05);cravat(c,'#f2ecde')
    for s in 'LR':c.limb(s,'arm',1.35,1.85,.24,'#6a2c1a','silk',.6,prof=([0,.1,.9,1],[.6,1.8,1.2,.4]));c.limb(s,'arm',1.35,1.4,.36,G,'silk',.4,.6);c.limb(s,'arm',1.85,2.05,.08,'#f2ecde','linen',.8,prof=([0,.6,1],[.3,1.5,3]));c.limb(s,'leg',1.04,1.12,.1,G,'metal',.3,1)
    H=S(c);h='#8f8172';soft(c,h,2.7,.8,.4,-.1,3000,.1,.12,lambda p,o,t:np.stack([np.sign(o[:,0])*(1.0*(1-t)**2+.05),np.where(t<.15,.5,-1.)*np.ones(len(p)),-.35*(1-t)+0*p[:,0]+.15*(o[:,2]>H[2])],1),13,.7,.2,.2,cf=3.2)
    c.brows('#5e5348',110,1.,.2);c.paint('#e2b498','#9a5c54',.8,'#7a6c5e',.8,.4,wr=.6,stub=.1)
    for i,(y0,y1,rr) in enumerate(((-1.,1.6,.3),(1.4,3.2,.25),(3.,4.7,.2))):
        v,t=lathe([[0,y0],[rr,y0],[rr,y1],[0,y1]],28);W_(c,v,t,'#5a2a16' if i==0 else '#c08a3a','leather' if i==0 else 'metal',.5 if i==0 else .25,0 if i==0 else 1)
        for y in(y0+.04,y1-.04):v,t=lathe([[rr-.02,y-.07],[rr+.07,y-.04],[rr+.07,y+.04],[rr-.02,y+.07]],28);W_(c,v,t,G)
    v,t=ball([0,4.7,0],[.18,.05,.18]);W_(c,v,t,'#7fc4d8','flat',.03,.2)
    return lambda a,l,s,y:(a&(s>1.75))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Roosevelt
@ch('tedd',sex='male',old=.35,muscle=.85,weight=.72,det={'head/head-square':.5,'head/head-fat-incr':.3,'neck/neck-scale-horiz-incr':.4,'nose/nose-width2-incr':.3,'chin/chin-width-incr':.3})
def f(c):
    c.eyes('#5f86a3');k='#93774c'
    c.cloth(lambda a,l,s,y,p:(l&(s<1.4))|(~a&(y<c.hip+.6)),lambda c:.12+.2*np.exp(-((c.S-.45)/.3)**2)*c.isleg,k,'linen',.92,0,.1);c.cloth(lambda a,l,s,y,p:l&(s>1.08),.24,'#5a321c','leather',.4,0,.04)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.92))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.1)),.16,k,'linen',.92,0,.09,torso=True);c.skirt(-.4,k,.2,'linen',.92,.04,.14,7)
    c.strip([[0,c.nk-.3],[0,c.hip+1.]],.26,.05,'#86693f','linen',.92);buttonsrow(c,0,c.sh+.05,c.hip+1.45,5,r=.085)
    for s in(-1,1):
        for y,hh in((c.sh-1.25,.75),(c.hip+.25,.8)):c.strip([[s*.95,y+hh/2],[s*.95,y-hh/2]],.85,.08,k,'linen',.92,n=16);c.strip([[s*.5,y+hh/2],[s*1.4,y+hh/2]],.24,.13,'#86693f','linen',.92,n=16);c.buttons([(s*.95,y+hh/2-.04)],r=.06)
    c.ring(c.nk-.15,c.nk+.4,.1,k,'linen',.92,0,tilt=-.12,thick=.08)
    dots=lambda v,q:np.where(((np.sin(v[:,0]*17)*np.sin(v[:,1]*17))>.62)[:,None],hexc('#f0ece0'),q)
    c.strip([[-.75,c.nk-.15],[0,c.nk-.85],[.75,c.nk-.15]],.5,.13,'#1c3f86','silk',.6,cf=dots,taper=([0,.5,1],[.5,1.2,.5]));c.strip([[.02,c.nk-.8],[.16,c.nk-1.7]],.42,.16,'#1c3f86','silk',.6,cf=dots,n=20,taper=([0,1],[.5,1.2]))
    c.ring(c.hip+.9,c.hip+1.3,.12,'#5a321c','leather',.4);v,t=box(c.at(0,c.hip+1.1)+[0,0,.18],[.5,.44,.08]);put(c,v,t,G,b='spine')
    for i in range(9):
        a=(i-4)*.2;x=np.sin(a)*1.35
        if abs(x)>.3:p=c.at(x,c.hip+1.1)+[0,0,.13];lines(c,[p+[0,-.2,0],p+[0,.2,0]],.05,G,b='spine')
    for s in 'LR':
        c.limb(s,'arm',1.7,1.92,.1,'#86693f','linen',.92)
        for y in(1.2,1.4,1.6,1.8):c.limb(s,'leg',y,y+.05,.17,'#3a1e10','leather',.4)
    H=S(c);soft(c,'#5a3f2a',.3,.72,.34,.05,1100,.09,.005,comb(-.4,.9,.2),lift=.2);beardy(c,'#6b4a30',jaw=False,ml=.5,mn=750,mup=.1);c.brows('#5a3f2a',130,1.2,.2);c.paint('#dda382','#9a5448',1.5,'#5a3f2a',.72,.34,stub=.14,wr=.4)
    for s in(-1,1):
        a=np.linspace(0,2*np.pi,33);o=c.E+[s*c.ex,-.03,.43];lines(c,o+np.stack([np.cos(a)*.235,np.sin(a)*.21,-.06*np.cos(a)*s-.03*np.abs(np.cos(a))],1),.017,'#d8dde2','metal',.2,1)
    lines(c,[c.E+[-.07,.02,.43],c.E+[0,.07,.47],c.E+[.07,.02,.43]],.02,'#d8dde2','metal',.2,1)
    br=lambda v,th,r,y:v+np.stack([0*r*th,np.clip(r-1.05,0,1)*(.32*np.sin(th)**2-.22*np.cos(th)**2)-.35*np.clip(y-1.3,0,1)*np.exp(-(np.cos(th)*2.2)**2)*np.clip(1-r,0,1)*0,0*r*th],-1)
    hat(c,[[.95,.55],[1.05,.58],[1.4,.6],[1.85,.62],[1.88,.65],[1.85,.68],[1.4,.67],[1.06,.68],[1.03,1.0],[.98,1.4],[.84,1.68],[.55,1.72],[0,1.52]],'#9a7a4a','wool',.92,f=br,seg=72);hat(c,[[1.05,.68],[1.09,.7],[1.075,.9],[1.02,.92]],'#4a2f1c','leather',.5)
    v,t=tube([[0,-1.3,0],[0,0,0],[.05,2,0],[-.05,3.6,0],[0,4.7,0],[0,5.,0]],[.13,.16,.22,.31,.37,.22],20);v+=.025*vn(v*5)[:,None];W_(c,v,t,'#6b3f20','wood',.5,0)
    for y,a in((1.4,.4),(2.6,2.6),(3.5,4.4),(4.2,1.2)):v,t=ball([.24*np.cos(a)*1.2,y,.24*np.sin(a)*1.2],[.13,.16,.13]);W_(c,v,t,'#4a2914','wood',.6,0)
    v,t=lathe([[.17,-1.3],[.2,-1.25],[.2,-1.05],[.15,-1.0]],20);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Tubman
@ch('tubm',sex='female',old=.3,race=(('african',1),),muscle=.72,weight=.5,height=-.1,det={'head/head-round':.3,'cheek/@cheek-bones-incr':.4,'mouth/mouth-lowerlip-volume-incr':.3})
def f(c):
    c.eyes('#2a180e');p='#3c3050'
    c.cloth(lambda a,l,s,y,p:(l&(s<2.))|(~a&(y<c.hip+.6)),.06,'#5a4c3c','linen',.9,0,.05)
    c.cloth(lambda a,l,s,y,p_:(a&(s<1.9))|(~a&~l&(y>c.hip+.6)&(y<c.nk+.1)),.12,p,'linen',.92,0,.09,torso=True)
    pl=lambda v,k,t,th:k*np.where((np.sin(v[:,1]*7)>.8)|(np.abs(np.sin(th*15))>.93),.62,1.)[:,None]
    c.skirt(-7.1,'#6a2e28',.8,'wool',.92,.14,.12,13,pl);c.skirt(-4.6,'#cbbd9c',.62,'linen',.92,.10,.26,11,part=lambda th,y:np.abs(th)<.95);c.ring(c.hip+1.45,c.hip+1.8,.12,'#cbbd9c','linen',.9);shoes(c,'#1d120e')
    c.strip([[-.1,c.hip+1.7],[-.4,c.hip-.8]],.05,.05,'#cbbd9c','linen',.9)
    sw='#8f8468'
    for i,s in enumerate((1,-1)):c.strip([[s*1.75,c.sh+.25],[s*1.05,c.sh-.45],[-s*.25,c.sh-1.9]],1.15,.13+.06*i,sw,'wool',.95,taper=([0,.6,1],[1.0,.95,.45]),n=50,cf=lambda v,k:k*(1+.25*np.sin((v[:,0]+v[:,1]*.6)*9))[:,None])
    c.ring(c.sh+.0,c.sh+.75,.12,sw,'wool',.95,0,tilt=-.35,thick=.1);ell(c,c.at(0,c.sh-1.6)+[0,0,.28],[.17,.17,.09],G,b='chest')
    for s in 'LR':c.limb(s,'arm',1.75,1.95,.07,'#cbbd9c','linen',.9);c.limb(s,'arm',-.1,.35,.2,sw,'wool',.95)
    c.ring(c.nk-.1,c.nk+.4,.04,'#cbbd9c','linen',.9,0,tilt=-.1)
    H=S(c);hv=c.hv;m=c.scalp(hv,.6,-.0,.28)>-.02;q=c.hm.reshape(-1,4);v=hv+c.hn*(.15+.13*(1-np.abs(np.sin(hv[:,1]*4.5+hv[:,0]*2.5+hv[:,2]*2+vn(hv*1.5)*1.5)))**1.5+.03*vn(hv*4))[:,None];q=q[m[q].all(1)];sm=v.copy();v2,q2=compact(v,q);v2,_=smoothedge(v2,tri(q2),14);w='#a8722a'
    k=np.where((vn(v2*7)>.5)[:,None],hexc('#f0dca8'),hexc(w))*(.85+.2*np.sin(v2[:,1]*6+v2[:,0]*3+v2[:,2]*2))[:,None];c.o.add(v2,tri(q2),np.clip(k,0,1),'linen',.88,0,rigid('head'))
    c.ring(c.E[1]+.5,c.E[1]+.8,.12,'#a8732a','linen',.92,0,tilt=.12,mesh=c.head,W='head',thick=.06)
    ell(c,H+[0,-.1,-1.25],[.27,.24,.22],w,'linen',.88,0)
    for s in(-1,1):v,t=tube([H+[0,-.1,-1.25],H+[s*.28,-.5,-1.42],H+[s*.4,-1.15,-1.38]],[.1,.2,.14],10,.35);put(c,v,t,w,'linen',.88,0)
    c.brows('#120b0c',110,1.05,.2);c.paint('#5a3320','#6a2c2a',.8,'#120b0c',.6,.28,wr=.35)
    v,t=tube([[0,0,0],[.35,.25,0],[.62,.9,0],[.4,1.5,0],[0,1.68,0],[-.4,1.5,0],[-.62,.9,0],[-.35,.25,0],[0,0,0]],.04,8);W_(c,v,t,'#3a3a40','metal',.4,1)
    for pr,co,ro,me in(([[0,1.6],[.42,1.65],[.55,1.85],[.55,1.95],[.48,2.0]],'#33343a',.4,1),([[.42,2.0],[.55,2.3],[.55,2.9],[.42,3.2]],'#ffb347','x',0),([[.45,3.2],[.62,3.25],[.62,3.7],[.5,3.75],[0,3.75]],'#33343a',.4,1)):
        v,t=lathe(pr,28);W_(c,v,t,co,'metal' if me else 'flat',ro if me else .9,me)
    for a in np.arange(4)*1.5708:v,t=tube([[.58*np.cos(a),1.9,.58*np.sin(a)],[.6*np.cos(a),2.6,.6*np.sin(a)],[.58*np.cos(a),3.3,.58*np.sin(a)]],.035,8);W_(c,v,t,'#33343a','metal',.4,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Sun Tzu
@ch('sunt',sex='male',old=.4,race=(('asian',1),),muscle=.66,weight=.46,det={'cheek/@cheek-bones-incr':.4,'head/head-rectangular':.3,'nose/nose-scale-vert-incr':.2})
def f(c):
    c.eyes('#2a1a12');g='#123f3c'
    c.cloth(lambda a,l,s,y,p:l&(s<1.5),.16,'#1c2428','linen',.9,0,.1);c.cloth(lambda a,l,s,y,p:l&(s>1.35),.15,'#14100f','leather',.5,0,.05)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.75))|(~a&~l&(y>c.hip+.3)&(y<c.nk-.15)),lambda c:.16+.22*ss(.9,1.7,c.S)*c.isarm,g,'silk',.5,0,.10,lambda v,k:np.where((vn(v*1.9+3)>.5)[:,None],hexc('#1f6a60'),k),torso=True)
    c.skirt(-5.2,g,.45,'silk',.5,.1,.16,10,lambda v,k,t,th:np.where((t>.94)[:,None],hexc(G),np.where((np.abs(th)<.12)[:,None],hexc('#8c1f26'),k)))
    for i in range(6):
        y=c.hip+1.5+i*.44;c.ring(y,y+.46,.12+.02*(5-i),'#3a2a20' if i%2 else '#4a1a16','leather',.4,.25,thick=.07,cf=lambda v,k:np.where((np.abs(np.sin(np.arctan2(v[:,0],v[:,2])*15))<.13)[:,None],hexc(G),k))
    for s in(-1,1):c.strip([[s*1.15,c.sh+.55],[s*.75,c.sh-.6]],.36,.12,'#3a1a14','leather',.4,n=20)
    ell(c,c.at(0,c.sh-.95)+[0,0,.12],[.42,.42,.13],'#d0a548','metal',.25,1,'chest');ell(c,c.at(0,c.sh-.95)+[0,0,.22],[.16,.16,.1],'#1f7a68','metal',.1,.2,'chest')
    c.skirt(-1.6,'#3a2a20',.5,'leather',.42,.03,.3,12,lambda v,k,t,th:np.where((np.abs(np.sin(th*6))<.14)[:,None],hexc('#0e0a08'),np.where((np.floor(t*6)%2>0)[:,None],hexc('#5a1f1a'),k)),metal=.25,slits=1)
    c.ring(c.hip+1.0,c.hip+1.5,.2,'#8c1f26','silk',.5);v,t=box(c.at(0,c.hip+1.25)+[0,0,.26],[.5,.42,.1]);put(c,v,t,'#1f7a68','metal',.12,.2,'pelvis');c.strip([[.35,c.hip+1.],[.45,c.hip-1.8]],.2,.2,'#8c1f26','silk',.5)
    c.strip([[-.6,c.nk-.3],[.1,c.sh-.35]],.3,.08,'#d8ccb0','silk',.6,n=20);c.strip([[.6,c.nk-.3],[-.1,c.sh-.35]],.3,.1,'#d8ccb0','silk',.6,n=20)
    for s in 'LR':c.plate(s,4,'#4a1a16',.38,.3,'leather',.82,.34,G);c.limb(s,'arm',1.5,1.95,.05,'#3a2a20','leather',.4)
    c.cape('#5a1218',-5.4,2.3,trim=G,lin='#1a0c0e')
    H=S(c);bk='#1c1816';soft(c,bk,.95,.74,.34,.02,1900,.095,.004,lambda p,o,t:(H+[0,1.02,-.35]-p)*1.0+np.array([0,.12,0]),8,.12,.035,.12);ell(c,H+[0,1.12,-.35],[.3,.34,.3],bk,'silk',.6,0);v,t=lathe([[.3,-.1],[.36,0],[.36,.12],[.28,.2]],24);put(c,v+H+[0,.98,-.35],t,G);lines(c,[H+[-.62,1.16,-.35],H+[.62,1.16,-.35]],[.05,.03],G)
    beardy(c,'#2a2422',1.35,420,True,False,True,ml=.85,mn=240,mup=-1.2,curl=.03);c.brows(bk,140,1.2,.5,.2);c.paint('#d2a07a','#8f5448',.6,bk,.74,.34,wr=.6,stub=.08)
    sword(c,6.,.19,0,G,'#7a1a20',.36);lines_=tube([[0,-.95,0],[.12,-1.5,.05],[.05,-2.3,0]],[.05,.09,.05],8);W_(c,*lines_,'#a01824','silk',.6,0)
    return lambda a,l,s,y:(a&(s>1.65))|(~a&~l&(y>c.nk-.5))
# ---------------------------------------------------------------- Leonardo
@ch('leon',sex='male',old=.75,muscle=.5,weight=.45,height=.15,det={'nose/nose-hump-incr':.3,'nose/nose-scale-vert-incr':.3,'forehead/forehead-scale-vert-incr':.3})
def f(c):
    c.eyes('#6a7a70');r='#5c1a2a'
    c.cloth(lambda a,l,s,y,p:l&(s<2),.07,'#33261c','wool',.9,0,.03);shoes(c,'#2e1c12',1.86)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.88))|(~a&~l&(y>c.hip+.4)&(y<c.nk-.05)),lambda c:.15+.14*np.exp(-((c.S-.8)/.45)**2)*c.isarm,r,'silk',.68,0,.12,torso=True)
    c.skirt(-4.2,r,.55,'silk',.68,.15,.14,11,lambda v,k,t,th:np.where((t>.95)[:,None],hexc(G),k));c.ring(c.hip+1.1,c.hip+1.45,.1,'#2e1a10','leather',.45);v,t=box(c.at(0,c.hip+1.28)+[0,0,.15],[.4,.36,.08]);put(c,v,t,G,b='spine')
    v,t=box(c.at(-1.0,c.hip+.75)+[-.1,-.15,.22],[.75,.85,.35],.3);put(c,v,t,'#6b3f22','leather',.5,0,'pelvis');v,t=box(c.at(-1.0,c.hip+.75)+[-.1,.12,.26],[.8,.4,.36],.3);put(c,v,t,'#56301a','leather',.5,0,'pelvis')
    c.strip([[-.5,c.nk-.15],[0,c.sh-.6],[.5,c.nk-.15]],.24,.1,'#d8ccb0','linen',.8);c.ring(c.nk-.25,c.nk+.15,.08,'#d8ccb0','linen',.8,0,tilt=-.2)
    for s in(-1,1):c.strip([[s*1.35,c.sh+.5],[s*.72,c.sh-1.4],[s*.55,c.hip+1.5]],.5,.11,'#3a0f1b','silk',.6)
    for s in 'LR':c.limb(s,'arm',1.72,1.92,.1,'#d8ccb0','linen',.8);c.limb(s,'arm',.42,.5,.16,'#3a0f1b','silk',.6)
    H=S(c);h='#9c948a';soft(c,h,2.3,.74,.4,-.05,2500,.095,.07,lambda p,o,t:np.stack([.6*np.sign(o[:,0])*(1-t),-1+0*p[:,0],-.35+.3*t+0*p[:,0]],1),10,.5,.1,.16,cf=1.8);beardy(c,h,1.8,2300,cheek=.06,curl=.06,w=.1,ml=.7,mn=480,grav=.6,d=(0,-1,.5))
    hat(c,[[1.02,.36],[1.14,.38],[1.2,.5],[1.18,.62],[1.4,.7],[1.62,.86],[1.55,1.08],[1.1,1.3],[.5,1.4],[0,1.38]],'#7a1524','silk',.72,tilt=-.12,f=lambda v,th,r,y:v+np.stack([.18*np.clip(y-.7,0,1)+0*r*th,.05*np.sin(th*5+2)*(r>1.2)-.25*np.clip(y-.8,0,1)*np.sin(th-.9),-.2*np.clip(y-.7,0,1)+.0*r*th],-1),seg=72);hat(c,[[1.16,.34],[1.24,.38],[1.24,.52],[1.16,.56]],'#4a0c16','silk',.7,tilt=-.12)
    c.brows('#a89e92',170,1.6,.1,.22);c.paint('#d8a88a','#96584e',1.1,'#a89e92',.74,.4,wr=1.)
    v,t=tube([[0,-1.6,0],[0,0,0],[0,2.6,0]],[.05,.14,.12],14);W_(c,v,t,'#7a4a26','wood',.4,0);v,t=lathe([[.13,2.5],[.2,2.55],[.23,3.1],[.18,3.2]],20);W_(c,v,t,'#cfd4d8','metal',.25,1)
    v,t=lathe([[.17,3.15],[.3,3.6],[.27,4.1],[.12,4.55],[0,4.75]],20);kk=np.where((v[:,1]>4.05)[:,None],hexc('#1f7ab8'),hexc('#5a3a22'));W_(c,v,t,kk,'wool',.8,0)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.15))
