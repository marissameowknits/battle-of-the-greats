from chars3 import *
import chars
_tube=tube
def tube(*a,**k):v,t=_tube(*a,**k);return v,orient(v,t)
def lines(c,pts,r,col,mat='metal',ro=.3,m=1,b='head'):v,t=tube(pts,r,8);put(c,v,t,col,mat,ro,m,b)
STOCK=lambda c,col,mat='silk':c.cloth(lambda a,l,s,y,p:(l&(s<2.))|(~a&(y<c.hip+.6)),.05,col,mat,.7,0,.03)
def beads(c,y,r,col,n=40,tilt=-.3,off=.1,cols=None):
    """a string of beads lying around the neck"""
    P=c.ring(y,y+.1,off,col if isinstance(col,str) else '#ffffff','metal',.3,.4,tilt=tilt,thick=.01,n=n);m=P[3]
    for i,p in enumerate(m):v,t=ball(p,[r]*3,10,7);put(c,v,t,(cols or [col])[i%len(cols or [col])],'metal',.28,.3,'chest')
def plaid(a,b,n=15,m=6.):
    return lambda v,k,t,th:np.where(((np.abs(np.sin(th*n))<.2)|(np.abs(np.sin(v[:,1]*m))<.16))[:,None],hexc(b),np.where(((np.sin(th*n/2)>.0)^(np.sin(v[:,1]*m/2)>0))[:,None],hexc(a),hexc(a)*.72))
# ---------------------------------------------------------------- Nzinga
@ch('nzin',sex='female',old=.22,race=(('african',1),),muscle=.72,weight=.46,height=.12,det={'cheek/@cheek-bones-incr':.5,'mouth/mouth-lowerlip-volume-incr':.4,'head/head-oval':.4,'chin/chin-prominent-incr':.2})
def f(c):
    c.eyes('#24140c');r='#8e1f1c';o='#c9761e';k='#17120f'
    def kente(v,q,t=None,th=None):
        a=np.arctan2(v[:,0],v[:,2]);u=np.floor(a*7/np.pi*2);w=np.floor(v[:,1]*2.1+u*.5);j=(u+w)%4;fy=(v[:,1]*2.1+u*.5)%1;fx=(a*14/np.pi)%1
        q=np.where((j==0)[:,None],hexc(r),np.where((j==1)[:,None],hexc(o),np.where((j==2)[:,None],hexc(k),hexc('#1f5a48'))));e=(np.abs(fx-.5)<.18)&(np.abs(fy-.5)<.3);q=np.where(e[:,None],hexc('#e6bf58'),q);return np.where(((fx<.05)|(fy<.06))[:,None],hexc(k),q)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip-.2)&(y<c.sh+.05),.09,r,'silk',.6,0,.05,lambda v,q:kente(v,q),torso=True)
    c.skirt(-6.5,r,.38,'silk',.62,.09,.13,13,kente);c.skirt(-2.0,'#d8b45a',.3,'silk',.55,.06,.26,11,lambda v,q,t,th:np.where((t>.9)[:,None],hexc(r),q),part=lambda th,y:np.abs(th)>.35)
    c.ring(c.hip+1.2,c.hip+1.75,.15,G,'metal',.28,1,cf=lambda v,q:np.where((np.sin(np.arctan2(v[:,0],v[:,2])*26)>.6)[:,None],hexc('#8e1f1c'),q))
    c.strip([[1.5,c.sh+.6],[.6,c.sh-.7],[-.7,c.hip+1.6]],1.05,.14,'#c9761e','silk',.6,n=60,cf=lambda v,q:np.where((np.sin((v[:,0]-v[:,1])*7)>.55)[:,None],hexc(k),q),taper=([0,.5,1],[.8,1.,.6]));c.strip([[1.5,c.sh+.6],[.8,c.sh-1.],[0,c.hip+1.5]],1.,.12,'#c9761e','silk',.6,back=True,n=50)
    for i in range(5):c.ring(c.nk-.62+i*.2,c.nk-.45+i*.2,.13-.018*i,[G,'#a8321e',G,'#1f6a5a',G][i],'metal',.27,1 if i%2==0 else .3,tilt=-.34+.06*i,thick=.05)
    for s in 'LR':
        c.limb(s,'arm',.45,.62,.05,G,'metal',.26,1)
        for a in(1.6,1.7,1.8,1.9):c.limb(s,'arm',a-.035,a+.035,.06,G if int(a*10)%2 else '#8e1f1c','metal',.27,1 if int(a*10)%2 else .3)
        for a in(1.74,1.82):c.limb(s,'leg',a-.03,a+.03,.05,G,'metal',.27,1)
    H=S(c);soft(c,'#130d0c',.34,.72,.3,.0,3000,.07,.05,lambda p,o,t:(p-H)*[1,1,1.],6,.9,.02,.2,cf=3.2);under(c,.66)
    # gold crown with a red cap
    n=96;hat(c,[[1.02,.52],[1.06,.54],[1.1,.78],[1.14,.98],[1.17,1.02],[1.14,1.06]],G,'metal',.25,1,seg=n);hat(c,[[1.1,.98],[1.02,1.25],[.7,1.5],[.3,1.6],[0,1.62]],'#7a1420','silk',.6)
    for i in range(12):
        a=i/12*6.283;q=H+[np.sin(a)*(c.hw+.1)*1.15,1.05,np.cos(a)*(c.hw+.1)*1.22];d=np.array([np.sin(a),0,np.cos(a)]);v,t=tube([q,q+d*.05+[0,.2,0],q+d*.1+[0,.46 if i%2 else .62,0]],[.13,.1,.02],10,.5);put(c,v,t,G,'metal',.25,1);ell(c,q+d*.11+[0,.5 if i%2 else .68,0],[.065]*3,'#f0e4d0' if i%2 else '#b01c2c','metal',.15,.2)
        ell(c,q+d*.0+[0,-.26,0],[.075,.09,.05],'#b01c2c' if i%2 else '#1f7a6a','metal',.12,.2)
    for s in(-1,1):ell(c,c.E+[s*(c.hw+.02),-.72,-.86],[.07,.2,.07],G)
    c.brows('#0f0a09',120,1.05,.35);c.paint('#5e3722','#6e2a2a',.7,'#130d0c',.72,.3,kohl=.35,wr=.15)
    # ceremonial war axe
    v,t=tube([[0,-1.7,0],[0,4.3,0]],.12,14);W_(c,v,t,'#3a2214','wood',.5,0)
    for y in(-1.5,-.75,.75,1.5,3.1):v,t=tube([[0,y,0],[0,y+.12,0]],.16,14);W_(c,v,t,G)
    a=np.linspace(-1.15,1.15,26);w=np.linspace(0,1,8);R=lambda u:.25+u*1.75;x=np.outer(R(w),np.cos(a*.0+a*1.0*(.25+.75)))*1.;X=np.array([[.1+R(u)*np.cos(b*(.35+.65*u)) for b in a] for u in w]);Y=np.array([[3.6+R(u)*np.sin(b*(.35+.65*u))*.95 for b in a] for u in w]);th=np.array([[.11*(1-u)**.8+.004 for b in a] for u in w])
    for sg in(1,-1):
        v=np.stack([th*sg,Y,X],-1).reshape(-1,3);t=tri(grid(8,26));N=nrm(v,t);t=t if N[:,0].mean()*sg>0 else t[:,::-1];q=np.where((np.repeat(w,26)>.86)[:,None],hexc('#f2f5f8'),hexc('#aeb7c0'));W_(c,v,t,q,'metal',.18,1)
    v,t=ball([0,3.6,-.3],[.18,.22,.3]);W_(c,v,t,G);v,t=lathe([[0,4.3],[.17,4.35],[.12,4.6],[0,5.1]],14);W_(c,v,t,G)
    return lambda a,l,s,y:a|(~a&~l&(y>c.sh-.7))|(l&(s>.3))
# ---------------------------------------------------------------- Boudica
@ch('boud',sex='female',old=.24,muscle=.86,weight=.5,height=.5,det={'head/head-square':.35,'chin/chin-prominent-incr':.3,'nose/nose-scale-vert-incr':.2,'cheek/@cheek-bones-incr':.3},scowl=.9)
def f(c):
    c.eyes('#5f8a6a');gr='#2f5a3c';bl='#1f3f66'
    pl=plaid(gr,'#d0a03a',13,4.6)
    c.cloth(lambda a,l,s,y,p:(l&(s<1.5))|(~a&~l&(y<c.hip+.6)),.13,'#5a3a26','wool',.95,0,.1);c.cloth(lambda a,l,s,y,p:l&(s>1.25),.17,'#4a2c18','leather',.6,0,.07)
    c.cloth(lambda a,l,s,y,p:(a&(s<.5))|(~a&~l&(y>c.hip-.2)&(y<c.nk-.2)),.13,gr,'wool',.92,0,.09,lambda v,k:np.where(((np.abs(np.sin(v[:,0]*5.4))<.17)|(np.abs(np.sin(v[:,1]*4.6))<.16))[:,None],hexc('#d0a03a'),np.where(((np.sin(v[:,0]*2.7)>0)^(np.sin(v[:,1]*2.3)>0))[:,None],hexc(gr),hexc(gr)*.7)),torso=True)
    c.skirt(-4.6,gr,.6,'wool',.92,.12,.2,13,pl)
    # leather and bronze war belt
    c.ring(c.hip+1.0,c.hip+1.75,.2,'#5a3218','leather',.5);ell(c,c.at(0,c.hip+1.38)+[0,0,.3],[.42,.42,.12],'#c08a3a','metal',.3,1,'spine')
    for s in(-1,1):
        for i in(1,2):ell(c,c.at(s*.5*i,c.hip+1.38)+[0,0,.26],[.11,.11,.07],'#c08a3a','metal',.3,1,'spine')
    # torc: a twisted gold ring, open at the throat
    P=c.ring(c.nk-.3,c.nk-.2,.2,G,'metal',.3,1,tilt=-.42,thick=.01,n=120);a=np.arange(120)/120*2*np.pi;m=P[3]
    for h in(0,2.1,4.2):
        i=(np.abs((a+np.pi)%(2*np.pi)-np.pi)>.24);q=m[i];b=a[i];o=np.argsort((b-.24)%(2*np.pi));q=q[o];b=b[o];v,t=tube(q+.075*np.stack([np.sin(b*22+h)*np.sin(b),np.cos(b*22+h),np.sin(b*22+h)*np.cos(b)],1),.085,8);put(c,v,t,G,'metal',.25,1,'chest')
    for s in(1,-1):q=m[8 if s>0 else 112];ell(c,q+[0,0,.03],[.17,.17,.17],G,'metal',.22,1,'chest')
    ell(c,c.at(1.05,c.sh+.2)+[0,.0,.28],[.32,.32,.1],'#c08a3a','metal',.28,1,'chest');ell(c,c.at(1.05,c.sh+.2)+[0,.0,.36],[.12,.12,.08],'#b01c2c','metal',.15,.2,'chest')
    for s in 'LR':
        c.limb(s,'arm',.56,.74,.06,G,'metal',.28,1);c.limb(s,'arm',1.3,1.9,.09,'#5a3218','leather',.5)
        for a_ in(1.36,1.6,1.84):c.limb(s,'arm',a_-.03,a_+.03,.15,'#c08a3a','metal',.3,1)
    c.cape(bl,-4.6,2.4,'wool','#4a2a1c',trim='#c08a3a')
    c.strip([[1.6,c.sh+.62],[1.0,c.sh+.1],[.4,c.sh-.5]],.8,.17,bl,'wool',.92,taper=([0,1],[1,.35]));c.strip([[-1.6,c.sh+.62],[-.6,c.sh+.25],[.8,c.sh+.18]],.75,.17,bl,'wool',.92,taper=([0,1],[1,.5]))
    H=S(c);h='#8a4522'
    c.hair(700,lambda p:((c.scalp(p,.78,.03,.34)>-.06)&(np.abs(p[:,0])<.42)).astype(float),1.5,lambda p,o,t:np.stack([np.sign(o[:,0]-.05)*(.5+1.2*t),.1-.7*t+0*p[:,0],-.9+0*p[:,0]],1),h,.13,8,.1,.02,1.5,.09,.3,.25,seed=12)
    # long loose hair, down past the waist
    fall=lambda p,o,t:np.stack([np.sign(o[:,0]-.05)*(np.clip(p[:,1]-c.E[1]-.25,0,1)*1.7+.1),-np.clip(1.5-np.clip(p[:,1]-c.E[1]-.4,0,1.1),.25,2),-.55*np.clip(p[:,1]-c.E[1]+1.4,0,1)-.05+0*p[:,0]],1)
    c.hair(2600,lambda p:(c.scalp(p,.74,.03,.34)>0).astype(float),lambda p:4.2+1.4*np.clip(-c.rel(p)[:,2],0,1.6),fall,h,.14,13,.25,.075,2.2,.1,.45,.3,seed=2,tail=1.0)
    c.hair(420,lambda p:((c.scalp(p,.74,.03,.34)>0)&(np.abs(p[:,0])>.45)&(c.rel(p)[:,2]>-1.)).astype(float),3.4,lambda p,o,t:np.stack([.25*np.sign(o[:,0])*(1-t),-np.ones(len(p)),.12+0*p[:,0]],1),h,.12,12,.1,.09,2.6,.12,.4,.32,seed=7,tail=1.4)
    for s in(-1,1):
        # one plait each side, tied with gold
        n=170;r=np.random.default_rng(8);u=np.linspace(0,1,12);ph=r.integers(0,3,n)*2.094;P=np.zeros((n,12,3));P[...,0]=s*(c.hw+.12)+.1*np.sin(u*17+ph[:,None])+r.normal(size=(n,1))*.03;P[...,1]=H[1]+.35-2.7*u;P[...,2]=H[2]+.35+.35*np.sin(u*1.5)+.08*np.cos(u*34+2*ph[:,None])+r.normal(size=(n,1))*.03
        c.hc.append(dict(P=P,c=np.clip(hexc(h)*(1+.2*r.normal(size=(n,1))),0,1),w=np.full(n,.09),b=BI['head'],wt=np.zeros((n,12))));v,t=tube([[s*(c.hw+.12),H[1]-2.2,H[2]+.7],[s*(c.hw+.12),H[1]-2.42,H[2]+.7]],.17,12);put(c,v,t,G)
    c.ring(c.E[1]+.5,c.E[1]+.62,.13,G,'metal',.25,1,tilt=.05,mesh=c.head,W='head')
    c.brows('#7a3216',120,1.1,.45);c.paint('#e6b497','#a8564c',1.4,'#8a3a1a',.74,.34,freck=.6,wr=.2)
    # blue war paint
    for im in c.tex2[:1]+c.tex[:1]:pass
    v,t=tube([[0,-3.4,0],[0,5.4,0]],.1,14);W_(c,v,t,'#6a4424','wood',.55,0);y=np.linspace(0,1,14);w=.34*np.sin(np.clip(y*1.02+.12,0,1)*np.pi)**.8
    for sg in(1,-1):
        v=np.array([[sg*.1*(1-abs(q)),5.3+1.9*y[i],w[i]*q] for i in range(14) for q in(-1,-.5,0,.5,1)]);t=tri(grid(14,5));N=nrm(v,t);W_(c,v,t if N[:,0].mean()*sg>0 else t[:,::-1],'#d4dbe2','metal',.18,1)
    for y0 in(5.0,5.2,-.6,.6):v,t=tube([[0,y0,0],[0,y0+.13,0]],.16,14);W_(c,v,t,'#c08a3a')
    for i in range(16):a_=i/16*6.283;v,t=tube([[.14*np.cos(a_),4.95,.14*np.sin(a_)],[.26*np.cos(a_),4.5,.26*np.sin(a_)],[.2*np.cos(a_),4.0,.2*np.sin(a_)]],[.05,.05,.01],6);W_(c,v,t,'#8e1f1c','wool',.95,0)
    return lambda a,l,s,y:(a&(s>.3))|(~a&~l&(y>c.nk-.6))
# ---------------------------------------------------------------- Catherine the Great
@ch('cath',sex='female',old=.36,muscle=.42,weight=.66,height=.0,det={'head/head-round':.35,'chin/chin-prominent-incr':.45,'nose/nose-greek-incr':.4,'mouth/mouth-angles-up':.35,'neck/neck-double-incr':.2,'forehead/forehead-scale-vert-incr':.3})
def f(c):
    c.eyes('#5f86a6');iv='#d9d3c4';gd='#c79a45'
    STOCK(c,'#ece6da')
    emb=lambda v:((np.abs(np.sin(v[:,0]*4.+np.sin(v[:,1]*3)*1.1))<.16)&(np.sin(v[:,1]*5)>-.3))
    c.cloth(lambda a,l,s,y,p:(a&(s<1.05))|(~a&~l&(y>c.hip+.5)&(y<c.sh+.42-.55*(np.abs(p[:,0])<.95)*(p[:,2]>.3))),lambda c:.1+.14*np.exp(-((c.S-.1)/.3)**2)*c.isarm,iv,'silk',.45,0,.05,lambda v,k:np.where(emb(v)[:,None],hexc(gd),k),torso=True)
    def gown(v,k,t,th):
        k=np.where((np.abs(np.sin(th*9+np.sin(v[:,1]*2.4)))<.13)[:,None],hexc(gd),k);return np.where(((t>.93)|((t>.8)&(t<.83)))[:,None],hexc(gd),k)
    c.skirt(-7.4,iv,.95,'silk',.45,.11,.14,15,gown,wide=.95)
    c.skirt(-7.2,'#8e1a2c',.98,'silk',.5,.09,.3,13,lambda v,k,t,th:np.where((np.abs(np.abs(th)-.85)<.13)[:,None]|(t>.955)[:,None],hexc('#efe9dc'),np.where((np.sin(th*17)*np.sin(v[:,1]*3.4)>.72)[:,None],hexc(G),k)),part=lambda th,y:np.abs(th)>.78,wide=1.0)
    c.ring(c.hip+1.05,c.hip+1.35,.12,G,'metal',.3,1)
    c.strip([[1.35,c.sh+.4],[.2,c.sh-1.2],[-1.0,c.hip+1.25]],.62,.12,'#2f62a8','silk',.4,n=60);star(c,c.at(.85,c.sh-.95)+[0,0,.2],.42,'#e8ecf0',n=8);ell(c,c.at(.85,c.sh-.95)+[0,0,.24],[.13,.13,.07],'#2f62a8','metal',.2,.2,'chest')
    for i in range(3):ell(c,c.at(0,c.sh-.55-i*.55)+[0,0,.13],[.2-.03*i,.13,.08],gd,'metal',.3,1,'chest')
    # lace at the elbows and neckline, long gloves of pale skin
    for s in 'LR':
        for i in range(3):c.limb(s,'arm',1.0+i*.1,1.16+i*.12,.1+.05*i,'#f4efe4','linen',.85,prof=([0,.5,1],[.2,1.6,3.4]))
        c.limb(s,'arm',1.84,1.93,.03,'#eef2f6','metal',.15,.8)
    beads(c,c.nk-.02,.062,'#f2ece0',44,-.2,.07);beads(c,c.nk-.26,.07,'#f2ece0',50,-.38,.09)
    # ermine shoulder cape
    for s in(-1,1):c.strip([[s*1.75,c.sh+.45],[s*1.3,c.sh-.1],[s*1.12,c.sh-.7]],.55,.16,'#f2ede2','wool',.98,cf=lambda v,k:np.where((vn(v*5.2)>.62)[:,None],hexc('#1a1618'),k),taper=([0,1],[1,.5]),n=26)
    shoes(c,'#d8cba8')
    H=S(c);w='#cfc8bd'
    soft(c,w,1.35,.76,.34,-.02,2800,.1,.03,lambda p,o,t:(H+[0,1.35,-.65]-p)*[.75,1.,1.]+np.array([0,.45*(1-t),-.3]),8,.6,.18,.12,cf=1.3)
    r=np.random.default_rng(3)
    for j,(y0,R,n) in enumerate(((1.05,.72,700),(1.42,.6,560),(1.74,.44,380))):
        u=np.linspace(0,1,9);a0=r.random(n)*6.28;ph=(r.random(n)-.5)*2.2;rr=R*r.uniform(.9,1.06,n);A=a0[:,None]+u*1.7;P=np.stack([np.sin(A)*rr[:,None]*np.cos(ph)[:,None],np.sin(ph)[:,None]*.3+.05*np.sin(A*5),np.cos(A)*rr[:,None]*np.cos(ph)[:,None]],-1)+H+[0,y0,-.42];c.hc.append(dict(P=P,c=np.clip(hexc(w)*(1+.1*r.normal(size=(n,1))),0,1),w=np.full(n,.13),b=BI['head'],wt=np.zeros((n,9))));ell(c,H+[0,y0,-.42],[R*.88,.3,R*.88],w,'linen',.9,0)
    for s in(-1,1):
        for i in range(3):
            n=130;u=np.linspace(0,1,10);a=r.random((n,1))*6.28+u*5.4;Rr=.16*r.uniform(.8,1.05,(n,1));P=np.stack([H[0]+s*(c.hw+.02-.12*i)+np.cos(a)*Rr,H[1]-.55-i*.05-u*1.25+0*a,H[2]-.75-.22*i+np.sin(a)*Rr],-1);c.hc.append(dict(P=P,c=np.clip(hexc(w)*(1+.12*r.normal(size=(n,1))),0,1),w=np.full(n,.08),b=BI['head'],wt=np.zeros((n,10))))
    # small crown set on the hair, with pearls
    n=72;v,t=lathe([[.56,0],[.6,.02],[.62,.18],[.6,.2]],n);put(c,v+H+[0,1.62,-.3],t,'#e8edf2','metal',.15,1)
    for i in range(10):
        a=i/10*6.283;q=H+[np.sin(a)*.61,1.82,np.cos(a)*.61-.3];lines(c,[q,q+[0,.26,0],[H[0]+np.sin(a)*.34,H[1]+2.34,H[2]+np.cos(a)*.34-.3],[H[0],H[1]+2.42,H[2]-.3]],.04,'#e8edf2','metal',.15,1);ell(c,q+[0,.05,0],[.075]*3,'#f4efe6' if i%2 else '#3f7ac0','metal',.1,.2)
    ell(c,H+[0,2.52,-.3],[.12]*3,'#b01c3c','metal',.1,.3)
    for s in(-1,1):ell(c,c.E+[s*(c.hw-.0),-.74,-.84],[.07,.13,.07],'#f2ece0','metal',.12,.3)
    c.brows('#6a5a4c',110,.95,.05);c.paint('#efcdb8','#b04a50',1.5,'#b8b0a4',.76,.34,wr=.35,blush=.25)
    # sceptre with the eagle's orb
    v,t=lathe([[0,-1.7],[.14,-1.66],[.1,-1.3],[.1,-.5],[.13,-.45],[.13,.45],[.1,.5],[.09,3.6],[.2,3.7],[.24,3.85],[.12,4.0]],24);W_(c,v,t,G)
    v,t=ball([0,4.35,0],[.38,.36,.38],24,16);W_(c,v,t,'#dfe8f2','metal',.05,.5);v,t=lathe([[.39,4.3],[.41,4.35],[.39,4.4]],24);W_(c,v,t,G)
    for s in(-1,1):v,t=tube([[0,4.75,0],[0,4.95,s*.3],[0,5.25,s*.55],[0,4.85,s*.45]],[.1,.1,.03,.06],8,.5);W_(c,v,t,G);v,t=tube([[0,4.7,0],[0,5.05,s*.08],[0,5.2,s*.2]],[.12,.09,.03],8);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>.8))|(~a&~l&(y>c.sh-.6))
# ---------------------------------------------------------------- Frida Kahlo
@ch('frid',sex='female',old=.16,race=(('caucasian',.7),('asian',.3)),muscle=.46,weight=.4,height=-.2,det={'head/head-oval':.4,'mouth/mouth-lowerlip-volume-incr':.35,'nose/nose-scale-vert-incr':.1,'cheek/@cheek-bones-incr':.3})
def f(c):
    c.eyes('#2a150c');rd='#a8182c';gn='#14503c'
    STOCK(c,'#3a1a20')
    def huip(v,k):
        x=np.abs(v[:,0]);b=((np.abs(x-.78)<.12)|(np.abs(x-1.05)<.05)|(np.abs(v[:,1]-(c.hip+1.75))<.16));fl=(vn(v*4.4)>.38)&(np.abs(x-.78)<.3);k=np.where(b[:,None],hexc('#d8a02c'),k);return np.where(fl[:,None],hexc('#e8c8b0'),np.where((vn(v*4.4+7)>.5)[:,None]&(np.abs(x-.78)<.34)[:,None],hexc('#2f8a5a'),k))
    c.cloth(lambda a,l,s,y,p:(a&(s<.62))|(~a&~l&(y>c.hip+.6)&(y<c.nk-.25)),lambda c:.17+.12*ss(.1,.6,c.S)*c.isarm,rd,'linen',.88,0,.08,huip,torso=True)
    def fal(v,k,t,th):
        w=t>.83;pl=.82+.3*(np.sin(th*52)*.5+.5);k=np.where(w[:,None],hexc('#f4efe6')*pl[:,None],k);e=(t>.76)&(t<=.83);k=np.where(e[:,None],np.where((np.sin(th*30)>0)[:,None],hexc('#d8a02c'),hexc(rd)),k)
        f=(~w)&(~e)&(vn(np.stack([np.sin(th)*5,v[:,1]*1.6,np.cos(th)*5],1))>.42);f2=(~w)&(~e)&(vn(np.stack([np.sin(th)*5,v[:,1]*1.6,np.cos(th)*5],1))>.58);k=np.where(f[:,None],hexc('#c83a50'),k);return np.where(f2[:,None],hexc('#f0b8a0'),k)
    c.skirt(-7.3,gn,.95,'linen',.88,.13,.13,14,fal);c.ring(c.hip+1.2,c.hip+1.6,.14,'#6a1030','wool',.9)
    # rebozo shawl over both arms
    st=lambda v,k:np.where((np.sin((v[:,0]*.6+v[:,1])*13)>.55)[:,None],hexc('#e8d8c0'),k)
    for s in(-1,1):c.strip([[s*1.4,c.sh+.42],[s*1.22,c.sh-.6],[s*1.15,c.hip+1.7]],.55,.18,'#5a2440','wool',.94,cf=st,n=46,taper=([0,.6,1],[1.1,.9,.6]))
    for s in 'LR':c.limb(s,'arm',.55,1.15,.2,'#5a2440','wool',.94,prof=([0,.5,1],[1,2,1.4]));c.limb(s,'arm',1.82,1.9,.05,'#d8dce0','metal',.25,1);c.limb(s,'arm',1.72,1.78,.05,'#d8dce0','metal',.25,1)
    beads(c,c.nk-.12,.12,'#4f8f78',30,-.24,.1,['#4f8f78','#5a9a80','#3f7a68']);beads(c,c.nk-.5,.15,'#6fa890',30,-.5,.13,['#5a9a80','#8a5a3a','#3f7a68'])
    ell(c,c.at(0,c.sh-.35)+[0,0,.26],[.2,.24,.09],'#4f8f78','metal',.3,.2,'chest');shoes(c,'#3a1a14')
    H=S(c);h='#16100f'
    c.hair(3000,lambda p:(c.scalp(p,.74,.0,.34)>0).astype(float),lambda p:.25+.75*np.clip(c.rel(p)[:,2]+1.75,0,1.4),lambda p,o,t:(H+[0,.35,-1.12]-p)*[1.,1.,1.]+np.stack([np.sign(o[:,0]+.001)*.35*(1-t),.25*(1-t)+0*p[:,0],0*p[:,0]],1),h,.095,8,.0,.006,1,.04,.12,.16,seed=2);ell(c,H+[0,.3,-1.1],[.42,.36,.26],h,'linen',.6,0)
    # a braid wound over the head like a crown
    r=np.random.default_rng(4);n=900;ph=r.integers(0,3,n)*2.094;a0=r.uniform(-2.5,2.2,n);u=np.linspace(0,1,8);A=a0[:,None]+u*.55;Rr=c.hw+.0;ox=.13*np.sin(A*11+ph[:,None])+r.normal(size=(n,1))*.03;oy=.1*np.cos(A*22+2*ph[:,None])+r.normal(size=(n,1))*.03
    B0=lambda A,ox,oy:np.stack([np.sin(A)*(Rr*.86+ox),.92+oy+.12*np.cos(A),np.cos(A)*(Rr*.98+ox)-.28],-1)+H
    P=B0(A,ox,oy);c.hc.append(dict(P=P,c=np.clip(hexc(h)*(1+.25*r.normal(size=(n,1))),0,1),w=np.full(n,.1),b=BI['head'],wt=np.zeros((n,8))));A=np.linspace(-2.7,2.7,60);v,t=tube(B0(A,0*A,0*A),.17,12);put(c,v,t,h,'linen',.7,0)
    # flowers across the top
    def rose(p,R,col,up):
        up=np.array(up,float);up/=np.linalg.norm(up);ax=np.cross([0,0,1.],up);M=rotm(ax if np.linalg.norm(ax)>1e-3 else np.array([1.,0,0]),np.arccos(np.clip(up[2],-1,1)))
        for k,(m_,rr,tl,z) in enumerate(((7,1.,.5,0),(6,.72,.85,.06),(5,.45,1.15,.1))):
            for i in range(m_):
                b=i/m_*6.283+k*.5;x,y=np.meshgrid(np.linspace(0,1,6),np.linspace(-1,1,7),indexing='ij');w=np.sin(np.clip(x*.9+.12,0,1)*np.pi)**.6*.52*rr;v=np.stack([x*rr*np.cos(tl*x),y*w,x*rr*np.sin(tl*x)*1.+z-.12*(1-y**2)*x*0+.12*y**2*x],-1).reshape(-1,3)*R;cs,sn=np.cos(b),np.sin(b);v=v@np.array([[cs,sn,0],[-sn,cs,0],[0,0,1]]);v=v@M.T+p;t=tri(grid(6,7));N=nrm(v,t)
                if (N@up).mean()<0:t=t[:,::-1];N=-N
                q=hexc(col)*(.72+.4*np.repeat(np.linspace(0,1,6),7))[:,None];nn=len(v);c.o.add(np.concatenate([v,v-N*.012]),np.concatenate([t,t[:,::-1]+nn]),np.clip(np.concatenate([q,q*.8]),0,1),'silk',.75,0,rigid('head'),np.concatenate([N,-N]))
        ell(c,p+up*R*.32,[R*.17]*3,'#e8b030','linen',.9,0)
    for a,R,col in((-.95,.3,'#e0708c'),(-.5,.4,'#c01830'),(0,.46,'#e8485c'),(.5,.4,'#f0a030'),(.95,.32,'#c01830'),(-1.4,.25,'#f0e0d0'),(1.4,.26,'#e0708c')):
        d=np.array([np.sin(a),.62,np.cos(a)*.75]);rose(H+[np.sin(a)*(Rr*.86),1.12,np.cos(a)*Rr*.86-.26]+d*.06,R,col,d)
    for a in(-1.15,-.72,-.25,.25,.75,1.2):
        q=H+[np.sin(a)*Rr*.92,1.0,np.cos(a)*Rr*.95-.26];x,y=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,5),indexing='ij');v=np.stack([y*.13*np.sin(np.clip(x+.05,0,1)*np.pi),x*.42,.1*x**2-.05*np.abs(y)],-1).reshape(-1,3)@rotm(np.array([0,0,1.]),-a*.9).T@rotm(np.array([0,1.,0]),a).T+q;t=tri(grid(7,5));N=nrm(v,t);nn=len(v);c.o.add(np.concatenate([v,v]),np.concatenate([t,t[:,::-1]+nn]),hexc('#2f6a34'),'silk',.7,0,rigid('head'),np.concatenate([N,-N]))
    for s in(-1,1):lines(c,[c.E+[s*(c.hw-.01),-.62,-.86],c.E+[s*(c.hw+.03),-.95,-.84]],.035,G);ell(c,c.E+[s*(c.hw+.03),-1.05,-.84],[.12,.16,.05],G)
    # brows that meet in the middle
    c.brows('#100a0a',190,1.45,.0,.17);r=np.random.default_rng(5);n=46;x=c.E[0]+r.uniform(-.13,.13,n);y=c.E[1]+.23+r.normal(size=n)*.022;h_=c.head.ray.intersects_location(np.stack([x,y,np.full(n,4.)],1),np.tile([0,0,-1.],(n,1)),multiple_hits=False);p=np.zeros((n,3));p[h_[1]]=h_[0];p=p[p[:,2]!=0];n=len(p);d=np.stack([np.sign(p[:,0]-c.E[0]+.001)*.5,.9+0*p[:,0],.12+0*p[:,0]],1);P=p[:,None]+[0,0,.02]+d[:,None]*np.linspace(0,1,5)[None,:,None]*.12;c.hc.append(dict(P=P,c=np.tile(hexc('#100a0a'),(n,1)),w=np.full(n,.028),b=BI['head'],wt=np.zeros((n,5)),brow=1))
    c.paint('#c98f6c','#a81c30',1.3,'#16100f',.74,.34,blush=.2,wr=.12)
    # an artist's brush, much too large
    v,t=lathe([[0,-2.6],[.05,-2.55],[.1,-1.4],[.17,.2],[.2,1.6],[.15,2.8],[.17,3.0]],20);W_(c,v,t,'#1f4a8a','wood',.3,0);v,t=lathe([[.17,3.0],[.23,3.05],[.21,3.3],[.24,3.35],[.24,3.9],[.2,3.92]],22);W_(c,v,t,'#d8dce0','metal',.2,1)
    v,t=lathe([[.21,3.9],[.31,4.3],[.29,4.8],[.16,5.3],[.03,5.65],[0,5.66]],26);q=np.where((v[:,1]>4.55+.16*np.sin(np.arctan2(v[:,0],v[:,2])*5))[:,None],hexc('#d81c3c'),hexc('#8a6238'))*(.8+.25*np.sin(np.arctan2(v[:,0],v[:,2])*16))[:,None];W_(c,v,t,np.clip(q,0,1),'wool',.55,0)
    return lambda a,l,s,y:(a&(s>.4))|(~a&~l&(y>c.nk-.6))
