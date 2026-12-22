from chars5 import *
import chars
AF=(('african',1),)
def mane(c,col,n=2600,L=.5,out=.9,front=.74,temple=.34,curl=.05,side=.5):
    """thick, springy hair brushed up and back"""
    H=S(c);soft(c,col,L,front,temple,.0,n,.075,curl,lambda p,o,t:(o-H-[0,.1,-.05])*[1.1,1.,1.]*out+np.stack([side*np.sign(o[:,0])*t,-.55*t+0*p[:,0],-.35*t+0*p[:,0]],1),8,.7,.03,.24,cf=2.4);return H
# ---------------------------------------------------------------- Frederick Douglass
@ch('doug',sex='male',old=.42,race=AF,muscle=.74,weight=.55,height=.12,det={'nose/nose-scale-vert-incr':.3,'cheek/@cheek-bones-incr':.5,'forehead/forehead-scale-vert-incr':.3,'head/head-rectangular':.3,'eyebrows/eyebrows-trans-down':.3},scowl=.45)
def f(c):
    c.eyes('#2a180e');k='#1b1a22'
    suit(c,k,'#ece7dc','#22222a',1.25,.5,'#0e0c10',False,True,tl=-3.2)
    c.strip([[0,c.sh-.4],[0,c.hip+1.]],1.05,.035,'#6a5a3a','silk',.5,n=50,taper=([0,.25,1],[.1,.78,.84]),cf=lambda v,q:np.where((np.sin(v[:,0]*24)*np.sin(v[:,1]*24)>.55)[:,None],hexc('#8a784c'),q))
    buttonsrow(c,0,c.sh-1.1,c.hip+1.2,6,r=.055);cravat(c,'#14121a')
    P=[c.at(x,c.hip+1.8-.35*(1-(x/.42)**2))+[0,0,.1] for x in np.linspace(-.42,.42,12)];lines(c,P,.026,G,b='spine')
    mane(c,'#5e5750',3300,.64,1.,.8,.36,.05,.9);beardy(c,'#6a635c',.34,1500,cheek=.0,curl=.06,ml=.3,mup=-.1)
    c.brows('#3a322e',150,1.35,.4);c.paint('#7a4a30','#6e3a30',.8,'#3a322e',.8,.34,wr=.6,stub=.2,stubc='#2a2422')
    v,t=tube([[0,-1.2,0],[0,1.5,.02],[0,4.6,0]],[.1,.11,.08],14);W_(c,v,t,'#2a1710','wood',.35,0);v,t=ball([0,-1.3,0],[.22,.24,.22]);W_(c,v,t,'#d8dde2','metal',.2,1)
    for y in(-1.05,4.3):v,t=tube([[0,y,0],[0,y+.16,0]],.13,14);W_(c,v,t,'#c9ced4','metal',.22,1)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk))
# ---------------------------------------------------------------- Toussaint Louverture
@ch('tous',sex='male',old=.4,race=AF,muscle=.68,weight=.36,height=-.1,det={'chin/chin-prominent-incr':.6,'cheek/@cheek-bones-incr':.5,'cheek/@cheek-inner-decr':.4,'mouth/mouth-lowerlip-volume-incr':.3,'head/head-oval':.3})
def f(c):
    c.eyes('#2a180e');bl='#1c2f66';rd='#a8202a';wh='#ece6d8'
    suit(c,bl,wh,wh,1.05,.62,'#15121a',True,True,tl=-3.6,cuffs=wh,tcol=bl);lapels(c,rd,.62,1.05,.62)
    c.ring(c.nk-.2,c.nk+.42,.13,rd,'wool',.8,0,tilt=-.1,thick=.09);c.ring(c.nk+.3,c.nk+.52,.05,wh,'linen',.8,0,tilt=-.1)
    for s in(-1,1):buttonsrow(c,s*1.05,c.sh-.2,c.hip+1.3,6,r=.075)
    c.ring(c.hip+.7,c.hip+1.25,.17,rd,'silk',.5,cf=lambda v,q:np.where((np.abs(v[:,1]-(c.hip+.97))<.1)[:,None],hexc(wh),np.where((v[:,1]<c.hip+.88)[:,None],hexc(bl),q)));c.strip([[1.0,c.hip+.9],[1.1,c.hip-1.4]],.5,.24,rd,'silk',.5,taper=([0,1],[.7,1.2]))
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]+[x*.12,.6,0];v,t=ball(sh,[.62,.13,.52],24,10);put(c,v,t,G,W=rigid('chest')*.45+rigid('ua'+s)*.55)
        for i in range(26):
            a=(i/25-.5)*3.5;q=sh+[x*np.cos(a)*.58,-.02,np.sin(a)*.5];v,t=tube([q,q+[x*.05,-.2,0],q+[x*.03,-.46,0]],.05,6);put(c,v,t,'#c9942c',W=rigid('chest')*.35+rigid('ua'+s)*.65)
        c.limb(s,'arm',1.55,1.92,.24,rd,'wool',.8);c.limb(s,'arm',1.55,1.62,.27,G,'metal',.3,1);c.limb(s,'leg',1.16,1.24,.17,G,'metal',.3,1)
    H=S(c);soft(c,'#4a443e',.3,.7,.3,.0,1500,.07,.05,lambda p,o,t:(p-H)*1.,6,.7,.02,.2,cf=3.);under(c,.64);flap(c,H+[0,.0,.05],1.75,1.15,.5,1.05,'#17141c',G,arc=-.05)
    v,t=ball(H+[0,.55,0],[c.hw+.12,.6,1.05],24,12);put(c,v,t,'#17141c','wool',.85,0)
    r=np.random.default_rng(5)
    for i,(k,z) in enumerate(((bl,-.18),(wh,0.),(rd,.18))):
        for j in range(26):
            a=r.uniform(-.5,.5);b=r.uniform(-.35,.35);q=H+[.62,1.05,.5+z];lines(c,[q,q+[.1+a*.3,.7,b*.4],q+[.28+a*.9,1.3+.2*r.random(),b]],[.05,.075,.01],k,'linen',.9,0)
    for R,k,d in((.2,bl,0),(.14,wh,.03),(.075,rd,.06)):ell(c,H+[.62,1.0,.82+d],[R,R,.05],k,'silk',.5,0)
    c.brows('#1a1412',120,1.05,.3);c.paint('#5a3520','#6e3a30',.8,'#1a1412',.72,.3,wr=.5,stub=.1)
    sword(c,5.4,.18,1.1,G,'#17141a',.45,True)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.1))
# ---------------------------------------------------------------- Mansa Musa
@ch('mans',sex='male',old=.3,race=AF,muscle=.66,weight=.6,height=.2,det={'cheek/@cheek-bones-incr':.4,'head/head-oval':.4,'nose/nose-width2-incr':.3,'mouth/mouth-lowerlip-volume-incr':.3})
def f(c):
    c.eyes('#2a180e');w='#efe6d2';bl='#1d4a86'
    def emb(v,q,t=None,th=None):
        a=np.arctan2(v[:,0],v[:,2]) if th is None else th;y=v[:,1];d=(np.abs(np.sin(a*9)+np.sin(y*5.5))<.16);return np.where(d[:,None],hexc(G),q)
    c.cloth(lambda a,l,s,y,p:l&(s>1.)&(s<1.7),.07,w,'linen',.88,0,.07)
    c.cloth(lambda a,l,s,y,p:(~a&~l&(y>c.hip+.95)&(y<c.nk-.05)),.14,w,'silk',.6,0,.09,lambda v,q:np.where(((np.abs(v[:,0])<.62)&(v[:,2]>0))[:,None],np.where((np.sin(v[:,0]*16)*np.sin(v[:,1]*8)>.2)[:,None],hexc(G),hexc(bl)),q),torso=True)
    c.cloth(lambda a,l,s,y,p:a&(s<1.55),lambda c:.16+.22*np.clip(c.S,0,1.5),w,'silk',.6,0,.13)
    c.skirt(-6.9,w,.62,'silk',.6,.12,.15,13,lambda v,q,t,th:np.where((t>.95)[:,None],hexc(G),np.where(((t>.84)&(t<.95))[:,None],np.where((np.sin(th*34)>0)[:,None],hexc(bl),hexc(G)),q)))
    c.cape(bl,-6.2,2.7,trim=G,lin='#c9942e')
    c.ring(c.hip+1.,c.hip+1.4,.2,G,'metal',.28,1,cf=lambda v,q:np.where((np.sin(np.arctan2(v[:,0],v[:,2])*26)>.6)[:,None],hexc('#a8202a'),q))
    for i in range(4):c.ring(c.nk-.7+i*.2,c.nk-.55+i*.2,.17-.02*i,G if i%2==0 else '#a8322a','metal',.27,1 if i%2==0 else .3,tilt=-.36+.06*i,thick=.05)
    ell(c,c.at(0,c.sh-.75)+[0,0,.24],[.34,.34,.09],G,b='chest');ell(c,c.at(0,c.sh-.75)+[0,0,.32],[.14,.14,.07],'#1f7a6a','metal',.12,.2,'chest')
    for s in 'LR':c.limb(s,'arm',1.66,1.92,.05,G,'metal',.26,1)
    shoes(c,'#8a5a2a',1.88);H=S(c)
    # wrapped white turban under a gold crown
    v,t=ball(H+[0,.62,-.08],[c.hw+.14,.92,1.12],32,16);put(c,v,t,w,'linen',.9,0)
    for i in range(9):
        a=np.linspace(0,6.283,40);T=.32*np.sin(i*2.1);y=.5+.12*i;R=(c.hw+.2)*(1-.055*max(0,i-3)**1.3);P=np.stack([np.sin(a)*R,y+T*np.cos(a+i*1.3)*.55,np.cos(a)*R*1.12-.08],1)+H;v,t=tube(P,.17,8,1.25);put(c,v,t,'#f3ecdc' if i%2 else '#e4dac4','linen',.9,0)
    n=84;hat(c,[[1.18,.62],[1.24,.64],[1.24,.98],[1.2,1.0]],G,'metal',.24,1,seg=n)
    for i in range(9):
        a=(i-4)*.36;q=H+[np.sin(a)*(c.hw+.1)*1.24,.95,np.cos(a)*1.32];v,t=tube([q,q+[0,.28,-.02],q+[0,.62 if i==4 else .4,-.08]],[.17,.12,.02],10,.45);put(c,v,t,G,'metal',.24,1);ell(c,q+[0,-.14,.04],[.08,.09,.05],'#a8202a' if i%2 else '#1f7a6a','metal',.12,.2)
    beardy(c,'#120c0a',.24,1500,cheek=-.02,curl=.05,ml=.24);c.brows('#120c0a',130,1.15,.2);c.paint('#5e3722','#6e3a30',.8,'#120c0a',.74,.3,wr=.3)
    v,t=tube([[0,-2.6,0],[0,4.2,0]],.11,14);W_(c,v,t,G,'metal',.27,1);v,t=ball([0,4.75,0],[.46]*3,24,16);W_(c,v,t,'#e0a83a','metal',.22,1)
    for a in range(4):v,t=tube([[.1*np.cos(a*1.571),4.1,.1*np.sin(a*1.571)],[.56*np.cos(a*1.571),4.6,.56*np.sin(a*1.571)],[.3*np.cos(a*1.571),5.2,.3*np.sin(a*1.571)],[0,5.6,0]],.05,8);W_(c,v,t,'#a8762a','metal',.3,1)
    for y in(-2.4,-.6,.6,3.6):v,t=tube([[0,y,0],[0,y+.14,0]],.17,14);W_(c,v,t,bl,'metal',.25,.3)
    return lambda a,l,s,y:(a&(s>1.3))|(~a&~l&(y>c.nk-.4))|(l&(s>1.5))
# ---------------------------------------------------------------- Amanirenas
@ch('aman',sex='female',old=.22,race=AF,muscle=.9,weight=.52,height=.3,det={'cheek/@cheek-bones-incr':.5,'mouth/mouth-lowerlip-volume-incr':.4,'chin/chin-prominent-incr':.3,'head/head-oval':.3},scowl=.4)
def f(c):
    c.eyes('#24140c');w='#e8dcc0';rd='#9a2a1e';tq='#1f8a80'
    feather=lambda v,q,t,th:np.where((t>.93)[:,None],hexc(G),np.where(((v[:,1]*3+.5*np.sin(th*18))%1<.22)[:,None],hexc(rd),np.where(((v[:,1]*3+.5*np.sin(th*18)+.5)%1<.14)[:,None],hexc(tq),q)))
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip-.3)&(y<c.sh+.1),.08,w,'linen',.85,0,.05,torso=True);c.cloth(lambda a,l,s,y,p:l&(s<.4),.06,w,'linen',.9,0,.05)
    c.skirt(-4.6,w,.4,'linen',.85,.07,.13,26,feather,slits=1)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+1.3)&(y<c.sh-.05),.14,G,'scale',.32,1,.0,torso=True,joint=0)
    c.ring(c.hip+.95,c.hip+1.5,.17,rd,'leather',.5);ell(c,c.at(0,c.hip+1.2)+[0,0,.18],[.32,.3,.1],G,b='pelvis')
    c.strip([[0,c.hip+1.1],[0,c.hip-2.6]],.7,.24,rd,'silk',.5,cf=lambda v,q:np.where((np.abs(np.sin(v[:,1]*4))<.25)[:,None],hexc(G),q),taper=([0,1],[.8,1.2]))
    for i,k in enumerate((G,tq,G,rd,G)):c.ring(c.sh-.4+i*.17,c.sh-.26+i*.17,.1-.008*i,k,'metal',.3,1 if k==G else .3,tilt=-.6+.08*i,thick=.06,n=110)
    beads(c,c.nk-.15,.1,G,30,-.25,.09)
    for s in 'LR':
        c.limb(s,'arm',.42,.72,.04,G,'metal',.27,1);c.limb(s,'arm',.54,.6,.07,tq,'metal',.25,.3);c.limb(s,'arm',1.4,1.9,.05,G,'metal',.27,1);c.limb(s,'arm',1.62,1.7,.08,rd,'metal',.25,.3)
        c.limb(s,'leg',1.2,1.85,.06,'#8a5a2a','leather',.5);c.limb(s,'leg',1.18,1.26,.1,G,'metal',.3,1);c.limb(s,'leg',1.9,1.97,.05,'#6a3a1c','leather',.5)
    H=S(c);soft(c,'#120c0b',.16,.72,.3,.0,3800,.06,.05,lambda p,o,t:(p-H)*1.,6,.8,.015,.2,cf=3.2)
    c.ring(c.E[1]+.5,c.E[1]+.8,.17,G,'metal',.25,1,tilt=.05,mesh=c.head,W='head')
    for x in(-.16,.16):z=c.E+[x,.7,.42];lines(c,[z+[0,-.1,-.05],z+[0,.12,.12],z+[0,.34,.18],z+[0,.5,.1],z+[0,.56,.26]],[.05,.08,.11,.08,.04],G,'metal',.27,1)
    for s in(-1,1):ell(c,c.E+[s*(c.hw+.02),-.72,-.86],[.09,.22,.09],G)
    # she was blind in one eye: a scar and a leather patch
    e=c.E+[-.33,.0,.1];ell(c,e,[.23,.19,.09],'#3a2016','leather',.6,0)
    a=np.linspace(0,1,14);P=[]
    for q in a:x=-.33-.15*np.sin(q*3.14)-.5*q+1.5*0;P.append(e+[-(c.hw-.38)*q,.1+.28*q,-.95*q**1.5])
    lines(c,P,.035,'#3a2016','leather',.6,0);lines(c,[e+[.15,.1,.0],e+[.45,.32,.04],e+[.85,.46,-.18]],.03,'#3a2016','leather',.6,0)
    c.brows('#0f0a09',120,1.1,.4);c.paint('#4e2c1c','#6a2a28',.7,'#120c0b',.72,.3,kohl=.5,wr=.15)
    # long war spear with a broad leaf blade
    v,t=tube([[0,-3.0,0],[0,4.0,0]],.1,14);W_(c,v,t,'#4a2a16','wood',.5,0);y=np.linspace(4.0,6.0,30);u=(y-4)/2;w_=.36*np.sin(np.clip(u,0,1)**.7*np.pi)**.8+.02;edge(c,y,-w_,w_,'#d8b060',.09)
    for y0 in(3.7,3.9,-.8,.8):v,t=tube([[0,y0,0],[0,y0+.12,0]],.15,14);W_(c,v,t,G)
    return lambda a,l,s,y:a|(~a&~l&(y>c.sh-.3))|(l&(s>.25))
# ---------------------------------------------------------------- Wu Zetian
@ch('wuze',sex='female',old=.3,race=(('asian',1),),muscle=.5,weight=.48,height=.05,det={'head/head-round':.4,'chin/chin-prominent-incr':.2,'mouth/mouth-lowerlip-volume-incr':.3,'forehead/forehead-scale-vert-incr':.3})
def f(c):
    c.eyes('#20130c');au='#d9a62e';rd='#8e1a22';bk='#17121a'
    drag=lambda v,q,t=None,th=None:np.where((np.abs(np.sin(v[:,0]*3.2+1.6*np.sin(v[:,1]*2.2))*np.cos(v[:,1]*2.6))>.86)[:,None],hexc('#fff0b0'),np.where((np.abs(np.sin(v[:,0]*3.2+1.6*np.sin(v[:,1]*2.2)))<.08)[:,None],hexc(rd),q))
    STOCK(c,'#efe6d6')
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip-.2)&(y<c.sh+.45-.5*(np.abs(p[:,0])<.7)*(p[:,2]>.3)),.1,au,'silk',.45,0,.05,drag,torso=True)
    c.cloth(lambda a,l,s,y,p:a&(s<1.7),lambda c:.14+.26*np.clip(c.S-.2,0,1.5),au,'silk',.45,0,.12,drag)
    for s in 'LR':
        for i in range(4):c.limb(s,'arm',1.3+i*.1,1.5+i*.13,.3+.05*i,rd if i==3 else au,'silk',.5,prof=([0,.5,1],[.6,1.3,2.]))
    c.skirt(-7.3,rd,.5,'silk',.5,.11,.12,17,lambda v,q,t,th:np.where((t>.95)[:,None],hexc(G),q),y0=c.hip+2.4)
    c.skirt(-7.1,au,.62,'silk',.45,.11,.26,13,lambda v,q,t,th:np.where(((np.abs(np.abs(th)-.62)<.1)|(t>.95))[:,None],hexc(rd),drag(v,q)),part=lambda th,y:np.abs(th)>.52,y0=c.hip+1.6)
    for s in(-1,1):c.strip([[s*1.1,c.sh+.6],[s*.55,c.sh-.7],[s*.1,c.hip+2.2]],.34,.16,rd,'silk',.5,cf=lambda v,q:np.where((np.sin(v[:,1]*9)>.7)[:,None],hexc(G),q))
    c.ring(c.hip+2.,c.hip+2.5,.16,bk,'silk',.5,cf=lambda v,q:np.where((np.sin(np.arctan2(v[:,0],v[:,2])*18)>.7)[:,None],hexc(G),q));c.strip([[0,c.hip+2.2],[0,c.hip-3.4]],.42,.34,'#1f7a6a','silk',.5,taper=([0,1],[.7,1.2]))
    beads(c,c.nk-.1,.075,'#1f8a6a',36,-.24,.08);shoes(c,rd);H=S(c)
    soft(c,'#120e14',1.1,.78,.36,-.02,2600,.09,.004,lambda p,o,t:(H+[0,1.3,-.35]-p)*[.8,1.,1.]+np.array([0,.35*(1-t),-.2]),8,.4,.12,.08,cf=1.)
    for dx,r,y in((0,.62,1.35),(-.52,.36,1.25),(.52,.36,1.25),(0,.4,1.95)):
        ell(c,H+[dx,y,-.3],[r,r*.8,r*.85],'#120e14','silk',.35,0)
        for k in range(5):a=np.linspace(0,6.283,26);lines(c,np.stack([dx+np.cos(a)*r*1.0,y+(k-2)*r*.28+0*a,-.3+np.sin(a)*r*.87],1)*1+H if abs(k-2)<1 else np.stack([dx+np.cos(a)*r*.86,y+(k-2)*r*.3+0*a,-.3+np.sin(a)*r*.75],1)+H,.05,'#1c1620','silk',.3,0)
    # golden phoenix crown with hanging pearls
    hat(c,[[.98,.72],[1.02,.74],[1.02,.92],[.98,.94]],G,'metal',.25,1,tilt=-.12)
    for i in range(7):
        a=(i-3)*.34;q=H+[np.sin(a)*.95,1.05+.1*np.cos(a),np.cos(a)*.85+.1];v,t=tube([q,q+[np.sin(a)*.1,.35,.05],q+[np.sin(a)*.3,.75 if i==3 else .55,.02]],[.12,.1,.02],10,.5);put(c,v,t,G,'metal',.25,1);ell(c,q+[0,.12,.08],[.07]*3,'#b01c2c' if i%2 else '#1f8a6a','metal',.12,.2)
    for s in(-1,1):
        lines(c,[H+[s*.7,.95,.45],H+[s*.98,1.12,.3],H+[s*1.12,.9,.2]],[.05,.05,.03],G);ell(c,H+[s*1.12,.9,.2],[.1,.1,.07],G)
        for k in range(6):ell(c,H+[s*1.12,.75-k*.15,.2],[.045]*3,'#f4ecdc','metal',.15,.2)
        ell(c,c.E+[s*(c.hw+.0),-.75,-.86],[.06,.18,.06],'#1f8a6a','metal',.2,.2)
    ell(c,c.E+[0,.42,.335],[.05,.1,.03],'#b01c2c','flat',.5,0)
    c.brows('#120e14',120,1.0,.2,.1);c.paint('#e8bd9a','#b01c2c',.45,'#120e14',.7,.32,wr=.15,blush=.3)
    # iron mace
    v,t=tube([[0,-1.4,0],[0,3.5,0]],.11,14);W_(c,v,t,'#3a1a16','wood',.4,0)
    for k in range(8):a=k*.7854;v,t=box([0,0,.36],[.09,1.3,.4]);v=v@rotm(np.array([0,1.,0]),a).T+[0,4.1,0];W_(c,v,t,'#4a4e56','metal',.4,1)
    v,t=tube([[0,3.4,0],[0,4.8,0]],.24,16);W_(c,v,t,'#5a5e66','metal',.35,1);v,t=ball([0,4.95,0],[.2,.26,.2]);W_(c,v,t,G)
    for y in(-1.3,3.2):v,t=tube([[0,y,0],[0,y+.16,0]],.17,14);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>1.55))|(~a&~l&(y>c.sh-.5))
# ---------------------------------------------------------------- Elizabeth I
@ch('eliz',sex='female',old=.36,muscle=.42,weight=.3,height=.1,det={'head/head-oval':.7,'nose/nose-hump-incr':.5,'nose/nose-scale-vert-incr':.3,'forehead/forehead-scale-vert-incr':.6,'chin/chin-width-decr':.3,'cheek/@cheek-bones-incr':.4})
def f(c):
    c.eyes('#4a3a26');wh='#ece4d4';st='#c9ced4'
    STOCK(c,'#ece4d6')
    def net(v,q,t=None,th=None):
        a=np.arctan2(v[:,0],v[:,2]) if th is None else th;u=np.abs(np.sin(a*8+v[:,1]*2.2));w=np.abs(np.sin(a*8-v[:,1]*2.2));q=np.where(((u<.1)|(w<.1))[:,None],hexc(G),q);return np.where(((u<.16)&(w<.16))[:,None],hexc('#a81c2c'),q)
    c.cloth(lambda a,l,s,y,p:a&(s<1.8),lambda c:.12+.3*np.exp(-((c.S-.3)/.45)**2),wh,'silk',.5,0,.09,lambda v,q:np.where((np.sin(v[:,1]*7)*np.sin(v[:,0]*7+v[:,2]*7)>.55)[:,None],hexc(G),q))
    c.skirt(-7.4,wh,1.0,'silk',.5,.1,.14,15,net,wide=.8);c.skirt(-7.2,'#7a1626',1.03,'silk',.55,.09,.3,13,lambda v,q,t,th:np.where(((np.abs(np.abs(th)-.66)<.09)|(t>.955))[:,None],hexc(G),q),part=lambda th,y:np.abs(th)>.58,wide=.85)
    # the steel breastplate she is said to have worn at Tilbury
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.5)&(y<c.sh+.35),.16,st,'metal',.24,1,0,lambda v,q:np.where(((np.abs(np.abs(v[:,0])-.55-.12*(v[:,1]-c.hip-1))<.05)|(np.abs(v[:,1]-(c.sh-.1))<.07))[:,None],hexc(G),q),torso=True,joint=0)
    c.ring(c.hip+.75,c.hip+1.05,.22,G,'metal',.28,1)
    for s in 'LR':c.limb(s,'arm',1.74,1.96,.1,'#f6f0e6','linen',.85,prof=([0,.5,1],[.3,1.5,2.4]))
    # big starched ruff
    n=150;m=10;th=np.linspace(0,6.283,n+1)[:-1][:,None];r=np.linspace(0,1,m)[None];C=np.array([c.E[0],c.nk+.38,c.E[2]-.8]);R=.72+1.08*r;V=np.stack([C[0]+np.sin(th)*R,C[1]+.1*r+.14*r*np.sin(th*32)+.34*r*(-np.cos(th)),C[2]+np.cos(th)*R*.98],-1).reshape(-1,3);t=tri(grid(n,m,True));N=nrm(V,t)
    if N[:,1].mean()<0:t=t[:,::-1];N=-N
    k=np.tile(hexc('#f8f3ea'),(len(V),1));e=np.broadcast_to(r,(n,m)).reshape(-1)>.93;k[e]=hexc('#e0cfa0');j=len(V);c.o.add(np.concatenate([V,V-N*.05]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([k,k*.85]),'linen',.85,0,rigid('chest'),np.concatenate([N,-N]))
    beads(c,c.sh-.25,.085,'#f4ece0',46,-.5,.24);beads(c,c.sh-.75,.085,'#f4ece0',50,-.62,.26);ell(c,c.at(0,c.sh-.9)+[0,0,.3],[.2,.24,.09],'#1c1a22','metal',.1,.3,'chest');shoes(c,'#d8cba8')
    H=S(c);hr='#a8431c';soft(c,hr,1.0,.86,.36,-.02,2900,.08,.05,lambda p,o,t:(H+[0,1.35,-.4]-p)*[.75,1.,1.]+np.array([0,.6*(1-t),-.25]),8,.7,.2,.16,cf=1.8)
    rr=np.random.default_rng(3)
    for i in range(22):
        a=(i-10.5)*.17;q=H+[np.sin(a)*(c.hw+.05),1.12+.32*np.cos(a)-.05*(i%2),np.cos(a)*.62-.12];n=70;u=np.linspace(0,1,9);A=rr.random((n,1))*6.28+u*5.6;Rr=.17*rr.uniform(.8,1.05,(n,1));P=np.stack([q[0]+np.cos(A)*Rr,q[1]+np.sin(A)*Rr,q[2]+(rr.random((n,1))-.5)*.3+0*A],-1);c.hc.append(dict(P=P,c=np.clip(hexc(hr)*(1+.16*rr.normal(size=(n,1))),0,1),w=np.full(n,.06),b=BI['head'],wt=np.zeros((n,9))))
    nn=72;v,t=lathe([[.5,0],[.54,.02],[.58,.22],[.55,.24]],nn);put(c,v+H+[0,1.62,-.35],t,G,'metal',.25,1)
    for i in range(8):a=i*.7854;q=H+[np.sin(a)*.56,1.84,np.cos(a)*.56-.35];lines(c,[q,q+[0,.3,0]],[.09,.02],G);ell(c,q+[0,.34,0],[.06]*3,'#f4ece0','metal',.15,.2)
    for s in(-1,1):ell(c,c.E+[s*(c.hw-.0),-.8,-.84],[.07,.13,.07],'#f2ece0','metal',.12,.3)
    c.brows('#a86a48',70,.7,.05,.1);c.paint('#f0d2c0','#b83a3a',.55,'#b8785a',.74,.32,wr=.25,blush=.18)
    sword(c,5.0,.15,0,G,'#3a1620',.6,True)
    return lambda a,l,s,y:(a&(s>1.6))|(~a&~l&(y>c.sh))
# ---------------------------------------------------------------- Ada Lovelace
@ch('adal',sex='female',old=.1,muscle=.4,weight=.36,height=-.05,det={'head/head-oval':.6,'chin/chin-width-decr':.2,'eyes/@eye-scale-incr':.3,'mouth/mouth-upperlip-volume-incr':.2})
def f(c):
    c.eyes('#4a3420');pl='#5a2350';li='#b98ab0'
    STOCK(c,'#ece6da')
    c.cloth(lambda a,l,s,y,p:(a&(s<.75))|(~a&~l&(y>c.hip+.5)&(y<c.sh+.3-.75*(np.abs(p[:,0])<1.05)*(p[:,2]>.2))),lambda c:.1+.26*np.exp(-((c.S-.35)/.25)**2)*c.isarm,pl,'silk',.42,0,.09,torso=True)
    c.skirt(-7.4,pl,1.05,'silk',.42,.14,.15,15,lambda v,q,t,th:np.where(((t>.94)|(np.abs(t-.72)<.02)|(np.abs(t-.5)<.02))[:,None],hexc(li),q),wide=.35);c.ring(c.hip+1.1,c.hip+1.4,.12,li,'silk',.5);c.ring(c.hip+1.1,c.hip+1.14,.13,G,'metal',.3,1)
    for i in range(3):c.ring(c.sh-.32+i*.13,c.sh-.12+i*.13,.13+.03*i,'#f2eadc','linen',.85,0,tilt=-.42,thick=.05,n=110)
    ell(c,c.at(0,c.sh-.62)+[0,0,.22],[.17,.2,.08],'#1f7a6a','metal',.15,.3,'chest')
    for s in 'LR':
        c.limb(s,'arm',.66,.84,.18,'#f2eadc','linen',.85,prof=([0,.5,1],[.4,1.4,2.]));c.limb(s,'arm',1.45,1.98,.03,'#f2eadc','silk',.6)
    beads(c,c.nk-.05,.055,G,46,-.2,.06);shoes(c,'#2a1626');H=S(c);h='#2e1c14'
    soft(c,h,.95,.8,.34,.0,2800,.08,.004,lambda p,o,t:np.stack([np.tanh(o[:,0]/.12)*1.0*np.clip(1.4-1.1*np.abs(p[:,0]),.1,1.4),-.8*np.clip(1.3-(p[:,1]-c.E[1]),.15,1.3),-.5+0*p[:,0]],1),9,.2,.03,.1,cf=1.)
    r=np.random.default_rng(4)
    for s in(-1,1):
        for i in range(4):
            n=150;u=np.linspace(0,1,12);a=r.random((n,1))*6.28+u*8.5;Rr=(.17-.02*i)*r.uniform(.8,1.05,(n,1));P=np.stack([H[0]+s*(c.hw+.08-.06*i)+np.cos(a)*Rr,H[1]+.08-u*1.35+0*a,H[2]+.05-.3*i+np.sin(a)*Rr],-1);c.hc.append(dict(P=P,c=np.clip(hexc(h)*(1+.16*r.normal(size=(n,1))),0,1),w=np.full(n,.06),b=BI['head'],wt=np.zeros((n,12))))
    n=520;u=np.linspace(0,1,9);a0=r.random(n)*6.28;ph=(r.random(n)-.5)*2.4;A=a0[:,None]+u*2.2;P=np.stack([np.cos(A)*.42*np.cos(ph)[:,None],np.sin(ph)[:,None]*.34+.08*np.sin(A*2),np.sin(A)*.42*np.cos(ph)[:,None]],-1)+H+[0,1.05,-.75];c.hc.append(dict(P=P,c=np.clip(hexc(h)*(1+.18*r.normal(size=(n,1))),0,1),w=np.full(n,.1),b=BI['head'],wt=np.zeros((n,9))));ell(c,H+[0,1.05,-.75],[.36,.3,.36],'#1c110c','linen',.9,0)
    for i in range(9):a=(i-4)*.3;ell(c,H+[np.sin(a)*(c.hw+.02),.95+.16*np.cos(a),np.cos(a)*.55-.35],[.08,.09,.07],['#d86a8a','#f2e6d4'][i%2],'silk',.6,0)
    for s in(-1,1):ell(c,c.E+[s*(c.hw-.02),-.78,-.84],[.05,.12,.05],G)
    c.brows('#2a1a12',110,.9,.05);c.paint('#efc9b0','#c05a5a',.6,'#2a1a12',.7,.32,wr=.05,blush=.3)
    # a brass gear on a rod
    v,t=tube([[0,-1.4,0],[0,3.3,0]],.1,14);W_(c,v,t,'#4a2a18','wood',.4,0)
    n=96;a=np.arange(n)/n*6.283;R=.98+.17*np.clip(np.sin(a*14)*3,-1,1)
    for sg in(1,-1):
        V=np.concatenate([np.stack([np.full(n,sg*.12),4.3+np.sin(a)*q*R**(q>.5),np.cos(a)*q*R**(q>.5)],1) for q in(.62,1.)]);t=np.concatenate([[[i,(i+1)%n,n+i],[(i+1)%n,n+(i+1)%n,n+i]] for i in range(n)]);N=nrm(V,t);W_(c,V,t if N[:,0].mean()*sg>0 else t[:,::-1],'#c9943a','metal',.3,1)
    V=np.concatenate([np.stack([np.full(n,x),4.3+np.sin(a)*R,np.cos(a)*R],1) for x in(-.12,.12)]);t=np.concatenate([[[i,(i+1)%n,n+i],[(i+1)%n,n+(i+1)%n,n+i]] for i in range(n)]);N=nrm(V,t);t=t if ((V-[0,4.3,0])*N).sum(1).mean()>0 else t[:,::-1];W_(c,V[t].reshape(-1,3),np.arange(t.size).reshape(-1,3),'#a8762a','metal',.35,1)
    for k in range(5):q=k*1.2566;v,t=tube([[0,4.3,0],[0,4.3+np.sin(q)*.66,np.cos(q)*.66]],.09,10);W_(c,v,t,'#c9943a')
    v,t=ball([0,4.3,0],[.24,.26,.26]);W_(c,v,t,G);v,t=tube([[0,3.2,0],[0,3.5,0]],.16,14);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>.5))|(~a&~l&(y>c.sh-.6))
