from person import *
G='#d9a93a'
def put(c,v,t,col,mat='metal',r=.3,m=1,b='head',W=None):c.o.add(v,orient(v,t) if False else t,hexc(col) if isinstance(col,str) else col,mat,r,m,rigid(b) if W is None else W)
def hc(c):return np.array([0,c.E[1],c.E[2]-.86])
def hat(c,pr,col,mat='wool',r=.85,m=0,f=None,tilt=0,seg=64,cf=None,dx=0,dz=0):
    v,t=lathe(pr,seg,c.hw+.1,1.06,f);v=v@rotm(np.array([1.,0,0]),tilt).T+hc(c)+[dx,0,dz];cc=np.broadcast_to(hexc(col),(len(v),3)).copy()
    if cf:cc=cf(v,cc)
    put(c,v,t,cc,mat,r,m);return v
def dirto(*d):
    d=np.array(d,float);return lambda p,o,t:np.broadcast_to(d,p.shape).copy()
def comb(back=1,down=.35,side=0,part=None,fr=0):
    """hair combed back from the face and down over the skull"""
    def f(p,o,t):
        r=p-H_;x=r[:,0];s=np.tanh((x if part is None else x-part)/.3);y=r[:,1]
        return np.stack([s*side*np.clip(y,0,1)+0*x,-down*np.ones(len(x))*(1.4-np.clip(y,0,1.2)),-back*np.ones(len(x))],1)
    return f
H_=np.zeros(3)
def seth(c):
    global H_;H_=hc(c)
def wood(c0):return dict(col=c0,mat='wood',r=.6,m=0)
# weapon helpers: grip at the origin, pointing along +y
def W_(c,v,t,col,mat='metal',r=.28,m=1,b='wep'):c.wo.add(v,t,hexc(col) if isinstance(col,str) else col,mat,r,m,rigid(b))
def sword(c,L,w,bend=0,g=G,grip='#4a2415',guard=.8,knuckle=False,th=.07):
    v,t=blade(L,w,th,bend);W_(c,v,t,'#dfe6ec','metal',.16,1);v,t=tube([[0,-.75,0],[0,.36,0]],.115,12);W_(c,v,t,grip,'leather',.6,0)
    for y in np.linspace(-.66,.26,7):v,t=tube([[.0,y,.0],[0,y+.03,0]],.135,12);W_(c,v,t,g,'metal',.35,1)
    v,t=ball([0,-.86,0],[.17,.15,.17]);W_(c,v,t,g);v,t=tube([[-guard,.42,0],[-guard*.4,.38,0],[guard*.4,.38,0],[guard,.42,0]],[.09,.075,.075,.09],10);W_(c,v,t,g)
    for s in(-1,1):v,t=ball([s*guard,.42,0],.12);W_(c,v,t,g)
    if knuckle:v,t=tube([[.3,.4,0],[.62,.2,0],[.66,-.3,0],[.42,-.7,0],[0,-.86,0]],[.1,.08,.07,.07,.06],10);W_(c,v,t,g)
def coatc(c,col,shirt,open_=.9,w0=.55,ybot=None):
    """colour the front of a coat as the shirt that shows between the lapels"""
    def f(v,k):
        yb=c.hip+open_;u=np.clip((v[:,1]-yb)/(c.sh+.7-yb),0,1);m=(np.abs(v[:,0])<w0*u+.02)&(v[:,2]>.3)&(v[:,1]>yb)&(np.abs(v[:,0])<1.2);k[m]=hexc(shirt);return k
    return f
def lapels(c,col,w0,open_,w=.5,mat='wool',col2=None):
    yb=c.hip+open_;yt=c.sh+.72
    for s in(-1,1):c.strip([[s*.03,yb],[s*(w0*.5+.12),yb+(yt-yb)*.45],[s*(w0+.2),yb+(yt-yb)*.8],[s*(w0+.02),yt]],w,.07,col,mat,taper=([0,.35,.8,1],[.35,.9,1.1,.8]))
def suit(c,coat,shirt,trous,open_=1.6,w0=.42,boots='#17141a',sh_hi=False,tail=True,mat='wool',tie=None,cuffs='#efe9dc',tl=-3.4,tcol=None,tend=None):
    c.cloth(lambda a,l,s,y,p:(l&(s<(tend or (1.4 if sh_hi else 1.93))))|(~a&(y<c.hip+.6)&~l),.09,trous,mat,.9,0,.07)
    c.cloth(lambda a,l,s,y,p:l&(s>(1.25 if sh_hi else 1.86)),.2 if sh_hi else .19,boots,'leather',.32,0,.03)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.93))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.12)),.17,coat,mat,.88,0,.08,coatc(c,coat,shirt,open_,w0),torso=True)
    lapels(c,coat,w0,open_)
    c.ring(c.nk-.25,c.nk+.32,.06,shirt,'linen',.8,0,tilt=-.12,thick=.05)
    if tail:c.skirt(tl,tcol or coat,.35,mat,.88,.07,.16,9,part=lambda th,y:np.abs(th)>.75+.18*np.clip(c.hip-y,0,6),W='tail')
    if cuffs:
        for s in 'LR':c.limb(s,'arm',1.84,2.02,.06,cuffs,'linen',.8)
    for s in 'LR':c.limb(s,'arm',1.6,1.9,.2,tcol or coat,mat,.88,0,thick=.05)
def shoes(c,col,t=1.88,h=False):c.cloth(lambda a,l,s,y,p:l&(s>t),.19,col,'leather',.45,0,.03)
def soles(c,col='#1a1210'):
    for sd in 'LR':
        a=c.J['foot.'+sd][0];x=c.tv[(c.isleg)&(c.S>1.9)&(c.L==(sd=='L'))];b=trimesh.path.polygons if 0 else None
def beardy(c,col,L=.5,n=900,mus=True,jaw=True,chin=False,cheek=0,curl=.03,w=.12,d=(0,-1,.35),ml=.36,mdir=1.,seg=8,grav=.3,mn=260,mup=0):
    w*=.5;n=int(n*1.9);mn=int(mn*1.9);curl*=.7;ml*=.7
    if jaw or chin:
        m=c.beardmask(mus=False,jaw=True,chin=chin,cheek=cheek)
        if chin:m0=m;m=lambda p:((np.abs(c.rel(p)[:,0])<.24)&(c.rel(p)[:,1]<c.my-c.E[1]-.12)&(c.rel(p)[:,1]>c.my-c.E[1]-.7)&(c.rel(p)[:,2]>-.5)).astype(float)
        ll=lambda p:L*(.45+.75*np.clip(1-np.abs(c.rel(p)[:,0])/.9,0,1))*(1+.25*np.clip(-(c.rel(p)[:,1]+.6),0,.6))
        c.hair(n,m,ll,lambda p,o,t:np.stack([-.16*p[:,0]*t+.12*np.sign(o[:,0]),-np.ones(len(p)),d[2]*(1-t)*np.ones(len(p))],1),col,w,seg,grav,curl,1.6,.03,.55,seed=4,guard=False)
    if mus:
        m=lambda p:((np.abs(c.rel(p)[:,0])<.34)&(p[:,1]>c.my+.07)&(p[:,1]<c.my+.23)&(c.rel(p)[:,2]>-.12)).astype(float)
        c.hair(mn,m,ml,guard=False,dirf=lambda p,o,t:np.stack([np.sign(o[:,0])*(.55+.75*t)*mdir,-.75*(1-t)+mup*t-.1+0*o[:,0],.25*(1-t)-.35*t+0*o[:,0]],1),col=col,w=.032,seg=7,curl=.006,cf=1,clear=.02,lift=.12,seed=8)
def under(c,top):
    """drop hair that would poke through a hat or crown"""
    h=c.hc[-1];k=(h['P'][:,:,1].max(1)-c.E[1])<top
    for q in('P','c','w','wt'):h[q]=h[q][k]
CH={}
def ch(i,**d):
    def w(f):CH[i]=(d,f);return f
    return w
N_,F_,M_,K_,H__,E_='nose/','forehead/','mouth/','chin/','head/','eyes/@'
# ---------------------------------------------------------------- Cleopatra
@ch('cleo',sex='female',old=.05,race=(('caucasian',.62),('african',.38)),muscle=.62,weight=.4,height=.1,det={'nose/nose-hump-incr':.5,'nose/nose-greek-incr':.4,'chin/chin-prominent-incr':.3,'head/head-oval':.5,'mouth/mouth-lowerlip-volume-incr':.4,'cheek/@cheek-bones-incr':.4})
def f(c):
    c.eyes('#4a2a14')
    lin='#efe4cb'
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip-.3)&(y<c.sh+.42-.9*(np.abs(p[:,0])<.6)*(p[:,2]>.5)),.07,lin,'linen',.8,0,.05,torso=True)
    def g(v,k,t,th):
        b=(t>.955)|((t>.90)&(t<.92));k[b]=hexc(G);z=(t>.92)&(t<=.955);k[z]=np.where((np.sin(th*46)>0)[z][:,None],hexc('#16617a'),hexc('#a8222c'));return k
    c.skirt(-6.2,lin,.12,'linen',.78,.085,.08,44,g,slits=1)
    for i,(k,y) in enumerate((('#16617a',0),(G,.2),('#a8222c',.4),(G,.6),('#16617a',.8),(G,1.0))):c.ring(c.sh-.32+y*.62-.1,c.sh-.32+y*.62+.09,.1-.012*i,k,'metal',.28,1 if k==G else .35,tilt=-.62+.36*y,thick=.07,n=120)
    c.ring(c.hip+1.55,c.hip+1.95,.06,G,'metal',.28,1);c.strip([[0,c.hip+1.7],[0,c.hip-3.4]],.62,.09,G,'silk',.4,.7,taper=([0,1],[.8,1.25]),cf=lambda v,k:np.where((np.sin(v[:,1]*9)>.3)[:,None],hexc('#16617a'),k))
    for y in(1.75,):v,t=ball(c.at(0,c.hip+y)+[0,0,.12],[.24,.2,.1]);put(c,v,t,'#1b8a9c','metal',.12,.2,'spine')
    for s in 'LR':c.limb(s,'arm',.52,.72,.03,G,'metal',.25,1);c.limb(s,'arm',1.55,1.92,.03,G,'metal',.25,1);c.limb(s,'arm',1.7,1.78,.06,'#1b8a9c','metal',.2,.3)
    seth(c)
    c.hair(1700,lambda p:((c.scalp(p,.7,.0,.2)>0)&(c.rel(p)[:,2]<-.42)).astype(float),lambda p:1.15+1.25*np.clip(p[:,1]-c.E[1]+.5,0,1.7),lambda p,o,t:np.stack([np.sign(p[:,0])*np.clip(p[:,1]-c.E[1]-.3,0,1)*1.6,-np.clip(1.3-np.clip(p[:,1]-c.E[1]-.4,0,1.1),.2,2),-.10*np.ones(len(p))],1),'#15101a',.13,10,.5,.012,3,.1,.25,seed=2)
    c.hair(700,lambda p:((c.scalp(p,.66,0,.3)>0)&(c.rel(p)[:,2]>-.7)).astype(float),lambda p:.14+.8*np.clip(p[:,1]-c.E[1]-.36,0,1.),lambda p,o,t:np.stack([.12*p[:,0],-(.05+1.1*np.maximum(t,np.clip(1.15-(p[:,1]-c.E[1]),0,1))),1.05-1.25*t*np.ones(len(p))],1),'#15101a',.09,8,.3,.004,3,.06,.05,.12,seed=3)
    c.ring(c.E[1]+.52,c.E[1]+.7,.25,G,'metal',.24,1,tilt=.03,mesh=c.head,W='head')
    z=c.E+[0,.64,.50];v,t=tube([z+[0,-.1,-.06],z+[0,.1,.12],z+[0,.34,.2],z+[0,.56,.12],z+[0,.68,.2],z+[0,.64,.36]],[.05,.09,.13,.11,.09,.04],12,1.5);put(c,v,t,G);v,t=ball(z+[0,.36,.2],[.17,.2,.05]);put(c,v,t,'#16617a','metal',.2,.4)
    for s in(-1,1):v,t=ball(c.E+[s*.78,-.82,-.9],[.09,.13,.09]);put(c,v,t,G)
    c.brows('#120c12',150,1.1,.2,.17);c.paint('#b98058','#8a2430',.55,'#15101a',.66,.25,kohl=1)
    v,t=tube([[0,-1.6,0],[0,4.6,0]],.11,14);n=len(v);k=np.where((np.sin(v[:,1]*7)>0)[:,None],hexc(G),hexc('#16617a'));W_(c,v,t,k,'metal',.28,.9)
    a=np.linspace(np.pi,-.9,18);v,t=tube(np.stack([.62+.62*np.cos(a),4.6+.62*np.sin(a),0*a],1),np.linspace(.12,.09,18),12);W_(c,v,t,G)
    return lambda a,l,s,y:(a&(s>.05))|(~a&~l&(y>c.sh-.9))|(l&(s>.9))
# ---------------------------------------------------------------- Caesar
@ch('caes',sex='male',old=.52,muscle=.86,weight=.42,det={'nose/nose-hump-incr':.6,'nose/nose-scale-vert-incr':.3,'cheek/@cheek-inner-decr':.7,'chin/chin-prominent-incr':.4,'head/head-rectangular':.3,'neck/neck-scale-vert-incr':.3,'forehead/forehead-scale-vert-incr':.4})
def f(c):
    c.eyes('#4a3a28');red='#8e1420'
    c.cloth(lambda a,l,s,y,p:a&(s<.66),.1,red,'wool',.92,0,.07)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.25)&(y<c.sh+.55),.13,'#b8883a','metal',.34,1,0,lambda v,k:k*(1+.10*vn(v*5))[:,None],torso=True,joint=0)
    y0=c.sh
    for s in(-1,1):
        c.strip([[s*.12,y0-.55],[s*.55,y0-1.25],[s*1.15,y0-1.2],[s*1.5,y0-.6]],.12,.07,'#d9ab55','metal',.25,1);
        for j,yy in enumerate((1.55,2.1,2.65)):c.strip([[s*.1,y0-yy],[s*.62,y0-yy-.06]],.34,.06,'#c59440','metal',.3,1,taper=([0,.5,1],[.7,1,.6]),n=16)
    c.strip([[0,y0-.4],[0,y0-3.3]],.08,.05,'#e6bd6a','metal',.25,1);v,t=ball(c.at(0,y0-.1)+[0,0,.05],[.3,.34,.14]);put(c,v,t,'#e6bd6a',b='chest');
    c.ring(c.hip+1.0,c.hip+1.42,.1,'#5a2a18','leather',.5);c.ring(c.hip+.98,c.hip+1.08,.13,G,'metal',.3,1);c.ring(c.hip+1.36,c.hip+1.46,.13,G,'metal',.3,1)
    v,t=ball(c.at(0,c.hip+1.2)+[0,0,.1],[.3,.24,.12]);put(c,v,t,G,b='pelvis')
    c.skirt(-2.5,red,.55,'wool',.92,.08,.12,16)
    def st(v,k,t,th):
        k[np.abs(np.sin(th*13))<.22]=hexc('#2a100a');b=(np.sin(t*22)>.55)&(np.abs(np.sin(th*13))>.75);k[b]=hexc(G);return k
    c.skirt(-1.75,'#6a3018',.62,'leather',.5,.05,.24,26,st,slits=1)
    for s in 'LR':
        c.plate(s,4,'#b8883a',trim='#e6bd6a',size=.86,drop=.3);c.limb(s,'arm',1.42,1.94,.05,'#6a3018','leather',.5)
        for t0 in(1.5,1.68,1.86):c.limb(s,'arm',t0-.025,t0+.025,.11,G,'metal',.3,1)
        c.limb(s,'leg',1.08,1.86,.05,'#b8883a','metal',.34,1);c.limb(s,'leg',1.06,1.12,.1,'#e6bd6a','metal',.25,1);c.limb(s,'leg',1.82,1.88,.09,'#e6bd6a','metal',.25,1)
    shoes(c,'#4a2415',1.9)
    c.cape('#a01524',-6.2,2.6,trim=G)
    for s in(-1,1):v,t=ball([s*1.35,c.sh+.62,.55],[.24,.24,.12]);put(c,v,t,G,b='chest')
    seth(c);H=hc(c)
    c.hair(1500,lambda p:(c.scalp(p,.86,.12,.52)>0).astype(float)*(.35+.65*(c.rel(p)[:,2]<-.35)),.42,comb(-.9,.25,.25),'#77706a',.085,6,.0,.012,1,.03,.3,var=.3,seed=2)
    for s in(-1,1):
        for i in range(11):
            a=s*(.35+i*.235);R=np.array([np.sin(a)*(c.hw+.12),.62+.10*np.cos(a),np.cos(a)*1.1])+H
            for k in(-1,0,1):
                v,t=ball([0,0,0],[.075,.24,.02],8,8);v=v@rotm(np.array([0,0,1.]),s*(-1.25+k*.5)).T@rotm(np.array([0,1.,0]),a).T+R+np.array([np.sin(a)*.05,k*.09,np.cos(a)*.05]);put(c,v,t,'#c9a23a' if (i+k)%3 else '#8f9a3a','metal',.32,.85)
    c.brows('#6a6058',130,1.15,.45);c.paint('#c98f68','#9a5a4c',1.,'#8a7a6c',.86,.52,stub=.28,stubc='#5a4a44',wr=1.)
    sword(c,4.6,.27,0,G,'#e8dcc0',.42);
    # curved shield on the other arm
    nu,nv=24,30;u=np.linspace(-1,1,nu)[:,None];w=np.linspace(-1,1,nv)[None];x=1.35*np.sin(u*.95)/.81;y=w*2.3+0*u;z=1.0*(np.cos(u*.95))-.4;v=np.stack([x+0*w,y,z+0*w],-1).reshape(-1,3)
    U=np.broadcast_to(u,(nu,nv)).reshape(-1);V2=np.broadcast_to(w,(nu,nv)).reshape(-1);k=np.tile(hexc('#9a1220'),(len(v),1));e=(np.abs(U)>.9)|(np.abs(V2)>.94);k[e]=hexc(G);k[(np.abs(np.abs(U)-np.abs(V2)*.8)<.06)&(np.abs(V2)>.24)&~e]=hexc('#e6c060');k[(np.abs(U)<.05)&~e]=hexc('#e6c060')
    q=tri(grid(nu,nv));N=nrm(v,q);q=q if N[:,2].mean()>0 else q[:,::-1];N=N*np.sign(N[:,2].mean());n=len(v);c.wo.add(np.concatenate([v,v-N*.1]),np.concatenate([q,q[:,::-1]+n]),np.concatenate([k,k*.4]),'leather',.42,.15,rigid('off'),np.concatenate([N,-N]))
    v,t=ball([0,0,.62],[.42,.42,.3]);W_(c,v,t,G,b='off')
    return lambda a,l,s,y:(a&(s>.5))|(~a&~l&(y>c.sh+.3))|(l&(s>.3))
# ---------------------------------------------------------------- Joan
@ch('joan',sex='female',old=0,muscle=.66,weight=.42,det={'nose/nose-scale-vert-decr':.2,'head/head-oval':.4,'chin/chin-width-decr':.2,'eyes/@eye-scale-incr':.3})
def f(c):
    c.eyes('#4a6b86');st='#aeb9c4'
    c.cloth(lambda a,l,s,y,p:(l&(s<2))|(~a&(y<c.hip+.7)),.07,'#6f7883','scale',.4,1,.03)
    c.cloth(lambda a,l,s,y,p:a&(s<1.95),.1,'#7b858f','scale',.38,1,.03)
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.9)&(y<c.nk-.2),.17,st,'metal',.26,1,0,torso=True,joint=0)
    for s in(-1,1):c.strip([[s*.05,c.sh-.2],[s*.9,c.sh-1.6],[s*1.15,c.sh-3.]],.07,.05,'#e2e8ee','metal',.2,1)
    c.strip([[0,c.nk-.6],[0,c.hip+1.]],.07,.06,'#e2e8ee','metal',.2,1)
    for i,y in enumerate((1.05,.68,.31)):c.ring(c.hip+y-.02,c.hip+y+.4,.14+.05*i,st,'metal',.27,1,thick=.04,prof=([0,.12,.8,1],[1.5,1.6,.6,.2]))
    # blue tabard with lilies
    for b in(0,1):
        def lily(v,k):
            x=(v[:,0]+.36)%.72-.36;y=(v[:,1]+.45*(np.floor((v[:,0]+.36)/.72)%2))%.95-.45;m=((np.abs(x)<.045)&(np.abs(y)<.26))|((np.abs(np.hypot(np.abs(x)-.13,y-.02)-.12)<.035)&(y>-.06))|((np.abs(y+.07)<.03)&(np.abs(x)<.15));k[m]=hexc(G);return k
        c.strip([[0,c.sh+.05],[0,c.hip+.9]],1.9,.05,'#1c3f8f','silk',.6,0,back=bool(b),n=90,cf=lily,taper=([0,1],[.8,1.]))
    c.skirt(-2.2,'#1c3f8f',.3,'silk',.6,.08,.24,9,part=lambda th,y:(np.abs(th)<.85)|(np.abs(th)>2.3),cf=lambda v,k,t,th:np.where((t>.95)[:,None],hexc(G),k))
    c.ring(c.hip+1.2,c.hip+1.5,.2,'#5a2a18','leather',.5);v,t=box(c.at(0,c.hip+1.35)+[0,0,.26],[.4,.36,.1]);put(c,v,t,G,b='pelvis')
    for s in 'LR':
        c.plate(s,3,st,size=.7,drop=.27,trim='#e2e8ee');c.limb(s,'arm',.42,.88,.08,st,'metal',.26,1);c.limb(s,'arm',.9,1.12,.13,st,'metal',.24,1,prof=([0,.5,1],[.1,2.2,.1]));c.limb(s,'arm',1.2,1.92,.09,st,'metal',.26,1);c.limb(s,'arm',1.8,2.02,.16,'#c3ccd4','metal',.24,1)
        c.limb(s,'leg',.12,.86,.1,st,'metal',.26,1);c.limb(s,'leg',.88,1.1,.14,'#c3ccd4','metal',.24,1,prof=([0,.5,1],[.1,2.2,.1]));c.limb(s,'leg',1.1,1.92,.1,st,'metal',.26,1)
    c.cloth(lambda a,l,s,y,p:l&(s>1.9),.12,st,'metal',.3,1,.01)
    c.ring(c.nk-.45,c.nk+.02,.12,st,'metal',.26,1,tilt=-.12);c.ring(c.nk-.05,c.nk+.42,.05,'#7b858f','scale',.4,1,tilt=-.1)
    seth(c)
    c.hair(1500,lambda p:(c.scalp(p,.74,.02,.34)>0).astype(float),lambda p:.75+1.05*np.clip(p[:,1]-c.E[1]+.4,0,1.6),lambda p,o,t:np.stack([np.sign(o[:,0]-.1)*(np.clip(p[:,1]-c.E[1]-.3,0,1)*1.6+np.clip(c.rel(o)[:,2]+.55,0,1)*np.clip(1-np.abs(p[:,0])/.8,0,1)*3.5),-np.clip(1.3-np.clip(p[:,1]-c.E[1]-.4,0,1.1),.2,2),-.35+.2*t-1.3*np.clip(c.rel(p)[:,2]+.5,0,1)],1),'#5a3319',.12,10,.4,.03,1.3,.07,.3,seed=2)
    c.brows('#4a2a16',110,.9,.15);c.paint('#e0ad8c','#b05a52',1.,'#5a3319',.74,.34,freck=.35,blush=.1)
    sword(c,6.3,.2,0,G,'#5a2a18',.72)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.3))
# ---------------------------------------------------------------- Tomoe
@ch('tomo',sex='female',old=0,race=(('asian',1),),muscle=.62,weight=.38,det={'head/head-oval':.6,'chin/chin-width-decr':.3,'nose/nose-scale-horiz-decr':.2})
def f(c):
    c.eyes('#2e1a10');rd='#a31626'
    c.cloth(lambda a,l,s,y,p:(l&(s<1.4))|(~a&(y<c.hip+.6)),.24,'#2e2148','silk',.6,0,.14)
    c.cloth(lambda a,l,s,y,p:a&(s<1.75),lambda c:.2+.12*np.clip(c.S,0,1.4),'#4a2f78','silk',.55,0,.14,lambda v,k:np.where((vn(v*2.6)>.42)[:,None],hexc('#c9a24a'),k))
    c.cloth(lambda a,l,s,y,p:~a&~l&(y>c.hip+.6)&(y<c.nk-.1),.14,'#efe6d4','silk',.6,0,.03,torso=True,joint=0)
    for i in range(8):
        y=c.hip+.9+i*.42;c.ring(y,y+.44,.1+.015*(7-i),rd if i%2 else '#1a1218','scale' if i%2 else 'leather',.3 if i%2 else .25,.35,thick=.07,cf=lambda v,k:np.where(((np.sin(np.arctan2(v[:,0],v[:,2])*44)>.5))[:,None],hexc(G),k))
    c.ring(c.hip+.75,c.hip+1.15,.2,'#efe6d4','silk',.6)
    def lam(v,k,t,th):
        b=np.floor(t*5)%2>0;k[b]=hexc('#1a1218');k[(np.abs((t*5)%1-.5)<.08)]=hexc(G);k[np.abs(np.sin(th*3.5))<.09]=hexc('#0c080c');return k
    c.skirt(-1.7,rd,.42,'scale',.32,.05,.2,7,lam,metal=.3,slits=1)
    for s in 'LR':
        x=1 if s=='L' else -1;sh=c.limbs[s][0]
        for i in range(6):
            v,t=box([0,0,0],[.98+.03*i,.3,.1],.3);v[:,2]-=.22*(v[:,0])**2;R=rotm(np.array([0,0,1.]),x*.62)@rotm(np.array([0,1.,0]),x*1.5708);v=v@R.T+sh+np.array([x*(.52+.16*i),.18-.24*i,0]);w=rigid('ua'+s)*.7+rigid('chest')*.3;c.o.add(v,orient(v,t),hexc(rd if i%2 else '#1a1218'),'leather',.24,.35,w)
        c.limb(s,'arm',1.35,1.95,.06,'#1a1218','leather',.3);c.limb(s,'leg',1.12,1.86,.08,'#1a1218','leather',.25,.4);c.limb(s,'leg',1.08,1.16,.12,G,'metal',.3,1)
        for a in(1.45,1.62,1.8):c.limb(s,'arm',a-.02,a+.02,.1,G,'metal',.3,1)
    shoes(c,'#efe6d4',1.85)
    c.strip([[-.42,c.sh+.55],[0,c.sh-.35]],.26,.06,'#efe6d4','silk',.6);c.strip([[.42,c.sh+.55],[.0,c.sh-.35]],.26,.08,'#efe6d4','silk',.6)
    seth(c);H=hc(c)
    c.hair(1100,lambda p:(c.scalp(p,.74,.06,.36)>0).astype(float),lambda p:1.9+.4*np.clip(c.rel(p)[:,2]+1,0,1),lambda p,o,t:np.array([0,-.12,-2.0])+H-p+np.array([0,.1,0]) if t<.72 else np.stack([.02*p[:,0],-.6-0*p[:,0],-.9+0*p[:,0]],1),'#120d14',.11,10,.0,.006,2,.05,.12,seed=2)
    r=np.random.default_rng(6);n=420;P=np.zeros((n,14,3));u=np.linspace(0,1,14);o=r.normal(size=(n,3))*[.16,.1,.08];P[:]=(H+[0,-.05,-1.35])[None,None]+o[:,None]*(1+1.6*np.sin(u*2.6))[None,:,None]
    P[...,1]+=-5.2*u**1.25*r.uniform(.8,1.05,(n,1))+.25*np.sin(u*3);P[...,2]-=.75*np.sin(np.clip(u*3.4,0,1.57))+.35*u;P[...,0]+=.07*np.sin(u*9+r.random((n,1))*6)
    c.hc.append(dict(P=P,c=np.clip(hexc('#120d14')*(1+.25*r.normal(size=(n,1))),0,1),w=np.full(n,.12),b=BI['head'],wt=np.tile(np.clip(u*1.5-.12,0,1),(n,1))))
    v,t=ball(H+[0,-.05,-1.38],[.2,.2,.18]);put(c,v,t,'#efe6d4','silk',.6,0)
    c.ring(c.E[1]+.44,c.E[1]+.66,.07,'#f0ebe0','silk',.7,0,tilt=.06,mesh=c.head,W='head',cf=lambda v,k:np.where(((v[:,0]**2+(v[:,1]-c.E[1]-.61)**2<.011)&(v[:,2]>c.E[2]))[:,None],hexc('#b01020'),k))
    for s in(-1,1):c.hair(60,lambda p,s=s:((c.scalp(p,.74,.06,.36)>0)&(p[:,0]*s>.5)&(c.rel(p)[:,2]>-.7)&(c.rel(p)[:,1]<.5)).astype(float),1.5,dirto(.05*s,-1,.12),'#120d14',.08,10,.3,.01,1,.06,.3,seed=9)
    c.brows('#120d14',110,.95,.4);c.paint('#e6b893','#a8323a',.6,'#120d14',.74,.36)
    sword(c,6.4,.15,.75,G,'#efe6d4',.0,th=.06);v,t=lathe([[0,.34],[.36,.36],[.38,.42],[.36,.48],[0,.5]],24);W_(c,v,t,G);v,t=tube([[0,-1.7,0],[0,.36,0]],.12,12);W_(c,v,t,np.where((np.sin(v[:,1]*13)>0)[:,None],hexc('#efe6d4'),hexc('#1a1218')),'silk',.7,0)
    return lambda a,l,s,y:(a&(s>1.6))|(~a&~l&(y>c.sh-.5))
