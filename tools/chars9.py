"""the Cold War era: presidents, leaders and dictators of the 1930s to 1991"""
from chars6 import *
from chars5 import edge
import chars,person
AF=(('african',1),)
def trous(c,col,mat='wool',w=.2,jk=True):
    """straight trousers that hang from the knee to the shoe"""
    c.cloth(lambda a,l,s,y,p:(l&(s<1.965)&~((s<.24)&(np.abs(np.arctan2(p[:,0],p[:,2]-.1))>.75)&jk))|(~a&~l&(y<c.hip+.2)&~(jk&(np.abs(np.arctan2(p[:,0],p[:,2]-.1))>.75))),lambda c:.05+.07*np.clip((c.S-.3)/.4,0,1)+w*np.clip((c.S-.45)/.5,0,1)*c.isleg+(w*.9)*np.clip((c.S-1.15)/.5,0,1)*c.isleg,col,mat,.9,0,.055)
def turned(x,k):
    r=lambda a:np.stack([a[:,2]*k,a[:,1],-a[:,0]*k],1);return dict(x,v=r(x['v']),N=r(x['N']))
def turn(c,k=1):
    """quarter turn in the hand, so the broad side faces the audience"""
    c.wo.p=[turned(x,k) for x in c.wo.p]
def mods(c,col,tie,shirt='#f1eee6',shoe='#15110f',tcol=None,mat='wool',btn='#15120f',open_=2.15,w0=.36,trim=None,tpat=None,l=-.95):
    """a business suit of the 1900s: jacket, collar, long tie"""
    suit(c,col,shirt,tcol or col,open_,w0,shoe,False,False,mat=mat,cuffs=shirt,tend=.02)
    trous(c,tcol or col,mat);c.skirt(l,col,.36,mat,.88,.03,.27,5,part=lambda th,y:np.abs(th)>.03+.13*np.clip(c.hip+.2-y,0,6),y0=c.hip+.6)
    for s in(-1,1):c.strip([[s*.06,c.nk-.16],[s*.42,c.nk-.42]],.36,.09,shirt,'linen',.75,taper=([0,1],[1,.35]),n=14)
    c.strip([[0,c.nk-.25],[0,c.hip+open_-.05]],.36,.13,tie,'silk',.45,taper=([0,.12,1],[.75,.62,1.15]),n=36,cf=tpat);ell(c,c.at(0,c.nk-.28)+[0,0,.13],[.15,.15,.11],tie,'silk',.45,0,'chest')
    buttonsrow(c,0,c.hip+open_-.25,c.hip+open_-.95,2,r=.08,col=btn,mat='flat',rough=.4,metal=0)
    for s in(-1,1):c.strip([[s*.78,c.hip+.55],[s*1.32,c.hip+.62]],.2,.08,col,mat,.88,n=12)
def stripes(col2,k=9,w=.25):return lambda v,q:np.where((((v[:,1]+v[:,0]*1.1)*k/3.%1)<w)[:,None],hexc(col2),q)
def square(c,col='#f3f0e8'):c.strip([[.62,c.sh-.92],[1.06,c.sh-.86]],.17,.09,col,'linen',.8,n=10)
def parted(side=-.35,back=.55,down=.75,lift=.0):
    """combed across from a side parting"""
    return lambda p,o,t:np.stack([np.sign(o[:,0]-side)*np.clip(1.2-.7*np.abs(p[:,0]),.2,1.2),lift*(1-t)-down*np.clip(1.1-(p[:,1]-chars.H_[1]),.05,1.4),-back+0*p[:,0]],1)
def bald(c,col,L=.35,n=1100,y=.42,curl=.02):
    """hair only around the sides and back"""
    c.hair(n,lambda p:((c.scalp(p,1.2,.0,.3)>0)&(c.rel(p)[:,1]<y)&(c.rel(p)[:,2]<-.35)).astype(float),L,comb(.7,.9,.2),col,.08,7,.05,curl,1.,.03,.16,.12,seed=2)
def setcurls(c,H,col,R=1.,n=2600,L=.75,curl=.1,seed=2,front=.72,temple=.3,up=.12):
    """a set hairdo: short waves brushed up and away from the face"""
    soft(c,col,L,front,temple,0,n,.1,curl,lambda p,o,t:(p-(H+[0,-.05,-.15]))*[1.,1.,1.]*(1-t)*R+np.stack([.35*np.sign(o[:,0])*t,up-.9*t+0*p[:,0],-.55*t+0*p[:,0]],1),8,.8,.1,.16,seed=seed,cf=2.2)
def neat(part=-.4,rise=.5,back=.6):
    """short barbered hair: parted, swept over the top, lying flat down the back and sides"""
    def f(p,o,t):
        r=o-chars.H_;q=p-chars.H_;x,y,z=q[:,0],q[:,1],q[:,2];top=np.clip((r[:,1]-.45)/.4,0,1);dn=1.7*np.clip(-z/.9,0,1)+1.6*np.clip((np.abs(x)-.45)/.35,0,1)+1.5*np.clip(.6-y,0,1)
        return np.stack([top*.8*np.where(o[:,0]>part,1,-.6)*np.clip(1.3-np.abs(x),0,1),rise*top*(1-t)**2-dn,-back*np.clip(1.2+z,.1,1.2)],1)
    return f
def crop(c,top,low=.3):
    """longer on top, short at the back and sides"""
    return lambda p:low+(top-low)*np.clip((c.rel(p)[:,1]-.05)/.6,0,1)
def stain(c,f,col,k=.6):
    """tint one patch of skin; f gets the place relative to the eyes"""
    def one(ims):
        im=np.array(ims[0]).astype(float)/255;N=len(im);RT,TID,BC=person.uvr(N);m=TID>=0;P=(c.v0[person.SV][RT[TID[m]]]*BC[m][...,None]).sum(1);a=np.clip(f(c.rel(P)),0,1)[:,None]*k;q=im[m];im[m]=q*(1-a)+q*hexc(col)*1.35*a;return(Image.fromarray((im.clip(0,1)*255).astype(np.uint8)),ims[1])
    c.tex=one(c.tex);c.tex2=one(c.tex2)
def glasses(c,col='#1a1412',r=(.27,.23),z=.45,lens=None,th=.024,sq=.7,y=-.03,arms=True,mat='flat',ro=.3,m=0):
    a=np.linspace(0,2*np.pi,41);f=lambda u:np.sign(u)*np.abs(u)**sq
    for s in(-1,1):
        o=c.E+[s*(c.ex+.02),y,z];P=o+np.stack([f(np.cos(a))*r[0],f(np.sin(a))*r[1],-.1*np.clip(s*np.cos(a),0,1)**2],1);lines(c,P,th,col,mat,ro,m)
        if lens:
            v=np.concatenate([[o+[0,0,.0]],P[:-1]]);t=np.array([[0,i+1,(i+1)%40+1] for i in range(40)]);N=nrm(v,t);t=t if N[:,2].mean()>0 else t[:,::-1];put(c,np.concatenate([v,v-[0,0,.02]]),np.concatenate([t,t[:,::-1]+len(v)]),lens,'flat',.08,0)
        if arms:lines(c,[o+[s*r[0],.05,-.08],[s*(c.hw+.03),c.E[1]+.04,c.E[2]-.35],[s*(c.hw+.05),c.E[1]+.02,c.E[2]-.95]],th,col,mat,ro,m)
    lines(c,[c.E+[-c.ex+r[0]-.02,y+.05,z],c.E+[0,y+.1,z+.05],c.E+[c.ex-r[0]+.02,y+.05,z]],th,col,mat,ro,m)
def pearls(c,y=None,rows=1,r=.075):
    for i in range(rows):beads(c,(y or c.nk-.22)-.16*i,r,'#f1ebe0',34+4*i,-.26-.04*i,.07)
KEEP=lambda c,n=0.:(lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-n)))
def ribbons(c,x0,y0,nx,ny,cols,w=.24,h=.12,sg=1):
    k=0
    for r in range(ny):
        for i in range(nx):v,t=box(c.at(sg*(x0+i*(w+.02)),y0-r*(h+.02))+[0,0,.09],[w,h,.05]);put(c,v,t,cols[(r*2+i*5+k)%len(cols)],'silk',.5,0,'chest')
RIB=['#a8202c','#2a5a9a','#d8b23a','#3a7a4a','#d8d4c8','#7a3a8a']
def ringband(c,y,h,r,col,mat='metal',ro=.25,m=1):v,t=lathe([[r,y],[r+.04,y+.02],[r+.04,y+h-.02],[r,y+h]],24);W_(c,v,t,col,mat,ro,m)
# ---------------------------------------------------------------- Franklin Roosevelt
@ch('fdro',sex='male',old=.5,muscle=.66,weight=.56,height=.2,det={'head/head-rectangular':.45,'chin/chin-prominent-incr':.6,'chin/chin-width-incr':.35,'mouth/mouth-scale-horiz-incr':.3,'mouth/mouth-angles-up':.3,'nose/nose-scale-vert-incr':.25,'eyes/@eye-bag-incr':.4},scowl=.2)
def f(c):
    c.eyes('#5c7f98');mods(c,'#5b6068','#1c2f55',tpat=stripes('#c9ccd2'));square(c);c.cape('#141a2c',-4.6,2.5,trim='#0c1020',lin='#2a3a62')
    c.ring(c.nk-.6,c.nk-.3,.12,'#0f1424','wool',.7,0,tilt=-.3,thick=.02);lines(c,[c.at(-.42,c.nk-.62)+[0,0,.22],c.at(0,c.nk-.78)+[0,0,.28],c.at(.42,c.nk-.62)+[0,0,.22]],.045,G,b='chest')
    for s in(-1,1):ell(c,c.at(s*.44,c.nk-.62)+[0,0,.24],[.12,.12,.06],G,b='chest')
    S(c);soft(c,'#8d8882',crop(c,.6,.2),.86,.46,0,1900,.08,.004,neat(-.4,.1,.8),lift=.15,var=.14);c.brows('#6f6a64',110,1.05,.1);c.paint('#e2b096','#a4605a',1.2,'#8d8882',.84,.44,wr=.75)
    a=np.linspace(0,2*np.pi,33)
    for s in(-1,1):o=c.E+[s*(c.ex+.01),-.04,.43];lines(c,o+np.stack([np.cos(a)*.22,np.sin(a)*.18,-.05*np.cos(a)*s],1),.014,'#d9c27a','metal',.2,1)
    lines(c,[c.E+[-.08,.0,.44],c.E+[0,.05,.5],c.E+[.08,.0,.44]],.02,'#d9c27a','metal',.2,1)
    v,t=tube([[0,-1.3,0],[0,1.5,0],[0,4.7,0]],[.11,.11,.08],14);W_(c,v,t,'#3a1f12','wood',.3,0)
    v,t=tube([[0,-1.2,0],[0,-1.6,0],[.2,-1.9,0],[.55,-1.92,0],[.75,-1.62,0],[.74,-1.3,0]],[.12,.12,.12,.12,.11,.08],14);W_(c,v,t,'#3a1f12','wood',.3,0);ringband(c,-1.18,.22,.11,G);ringband(c,4.45,.3,.08,'#c9ced4')
    turn(c)
    return KEEP(c)
# ---------------------------------------------------------------- John F. Kennedy
@ch('kenn',sex='male',old=.2,muscle=.64,weight=.44,height=.2,det={'head/head-square':.3,'head/head-oval':.15,'mouth/mouth-scale-horiz-incr':.2,'nose/nose-scale-vert-incr':.1,'chin/chin-width-incr':.25,'cheek/@cheek-bones-incr':.2,'eyes/@eye-bag-incr':.35,'mouth/mouth-angles-up':.25},scowl=.25)
def f(c):
    c.eyes('#5f8290');mods(c,'#28304a','#1f2c50',tpat=stripes('#a9b3c8',8,.2),open_=2.0);square(c)
    v,t=box(c.at(0,c.hip+3.05)+[0,0,.17],[.5,.08,.05]);put(c,v,t,G,b='chest')
    S(c);soft(c,'#6a4327',crop(c,.85,.22),.62,.32,0,2800,.085,.008,neat(-.42,.9,.5),9,.6,.1,.15);c.brows('#5a3820',100,.95,.1);c.paint('#e0a582','#a86058',1.,'#6a4327',.66,.32,wr=.3,freck=.12)
    # a model of the rocket he promised
    v,t=lathe([[0,-.9],[.34,-.88],[.36,-.6],[.34,1.4],[.34,2.4],[.26,2.62],[.26,3.6],[.18,3.8],[.18,4.3],[.09,4.62],[.03,4.7],[.03,5.05],[0,5.1]],32);W_(c,v,t,'#eceae4','flat',.35,0)
    for y,h in((-.35,.5),(1.35,.22),(2.55,.12)):ringband(c,y,h,.345 if y<2.5 else .27,'#17181c','flat',.4,0)
    for q in range(4):
        a=q*1.571+.785;v,t=lathe([[0,-1.2],[.16,-1.2],[.1,-.95],[0,-.9]],14);W_(c,v+[.2*np.cos(a),0,.2*np.sin(a)],t,'#8a8f96','metal',.3,1);v,t=box([.4*np.cos(a),-.72,.4*np.sin(a)],[.05,.4,.05]);v2=v;W_(c,v2,t,'#eceae4','flat',.4,0)
        v,t=box([.35*np.cos(a),.6,.35*np.sin(a)],[.1,.9,.1]);W_(c,v,t,'#17181c','flat',.4,0)
    return KEEP(c)
# ---------------------------------------------------------------- Neil Armstrong
@ch('arms',sex='male',old=.12,muscle=.64,weight=.5,height=.12,det={'head/head-round':.3,'mouth/mouth-angles-up':.35,'nose/nose-width2-incr':.15,'chin/chin-width-decr':.1},scowl=.15)
def f(c):
    c.eyes('#5a8aa8');w='#e9e7e0';g='#a9adb2'
    pf=lambda c:.24+.07*np.sin(c.S*26)*((np.abs(c.S-1)<.3)&(c.isarm|c.isleg))+.05*c.isleg
    c.cloth(lambda a,l,s,y,p:(l&(s<1.9))|(~a&(y<c.hip+.7)),pf,w,'linen',.8,0,.13);c.cloth(lambda a,l,s,y,p:(a&(s<1.95))|(~a&~l&(y>c.hip-.3)&(y<c.nk+.05)),pf,w,'linen',.8,0,.13,torso=True)
    c.cloth(lambda a,l,s,y,p:l&(s>1.62),.34,'#8f97a0','leather',.6,0,.05);c.cloth(lambda a,l,s,y,p:a&(s>1.8),.1,'#cfd3d6','linen',.7,0,.03)
    for s in 'LR':
        c.limb(s,'arm',1.84,1.95,.2,'#b0282c' if s=='R' else '#2a5a9a','metal',.25,1,thick=.1);c.limb(s,'arm',.62,.7,.24,'#b0282c','linen',.7);c.limb(s,'leg',1.58,1.68,.36,'#5a6068','leather',.6)
    c.ring(c.nk-.35,c.nk+.1,.42,'#b9bec4','metal',.2,1,tilt=-.12,thick=.14);c.ring(c.nk-.02,c.nk+.12,.52,'#a8282c','metal',.3,.6,tilt=-.12,thick=.06);c.ring(c.hip+.85,c.hip+1.15,.26,'#c9c6bc','linen',.8)
    for i,(x,y,k) in enumerate(((-.62,.2,'#2a5a9a'),(.62,.2,'#a8282c'),(-.62,-.45,'#2a5a9a'),(.62,-.45,'#a8282c'))):
        p=c.at(x,c.sh-.9+y);v,t=tube([p,p+[0,0,.34]],.17,16);put(c,v,t,k,'metal',.25,1,'chest');lines(c,[p+[0,0,.3],p+[np.sign(x)*.35,-.2,.42],p+[np.sign(x)*.72,-.55,.05],[np.sign(x)*1.35,p[1]-.7,-.5]],.1,'#d7d5cc','linen',.7,0,'chest')
    v,t=box(c.at(0,c.sh-1.75)+[0,0,.3],[1.1,.62,.42],.2);put(c,v,t,'#d5d2c8','flat',.5,0,'spine')
    for x in(-.3,0,.3):v,t=box(c.at(0,c.sh-1.75)+[x,.12,.54],[.16,.14,.08]);put(c,v,t,['#a8282c','#2a2c30','#d8b23a'][int(x*3.4+1)],'flat',.4,0,'spine')
    v,t=box([0,c.sh-.55,-1.72],[2.0,3.1,.95],.22);put(c,v,t,w,'linen',.8,0,'chest');v,t=box([0,c.sh+.9,-1.7],[1.7,.55,.85],.25);put(c,v,t,'#d9d6cc','linen',.8,0,'chest')
    # small flag patch
    p=c.at(.62,c.sh+.2)+[0,0,.09];v,t=box(p,[.5,.32,.04]);put(c,v,t,'#f0eee8','linen',.7,0,'chest')
    for i in range(3):v,t=box(p+[0,-.1+.1*i,.03],[.5,.045,.02]);put(c,v,t,'#a8202c','linen',.7,0,'chest')
    v,t=box(p+[-.15,.07,.04],[.2,.17,.02]);put(c,v,t,'#243a70','linen',.7,0,'chest')
    H=S(c);h='#b08a58';soft(c,h,.3,.72,.34,0,900,.08,.004,comb(.2,.9,.3),lift=.1);under(c,.3);c.brows(h,100,.95,0);c.paint('#e6ae90','#aa625a',1.2,h,.72,.34,wr=.2)
    # the cloth headset worn under the helmet
    v,t=ball(H+[0,.3,-.12],[c.hw+.13,1.12,1.2],48,32);r=v-H;k=~((r[:,2]>.35)&(r[:,1]<.72)&(np.abs(r[:,0])<.78));f3=k[t].any(1);v2=v.copy();u,ix=np.unique(t[f3],return_inverse=True);v2=v[u];t2=ix.reshape(-1,3);cc=np.tile(hexc('#efece4'),(len(u),1));cc[np.abs(v2[:,0])>c.hw*.72]=hexc('#4a3626');n=len(v2);N=nrm(v2,t2);N=N if ((v2-H)*N).sum()>0 else -N;tt=orient(v2,t2);put(c,np.concatenate([v2,v2-N*.05]),np.concatenate([tt,tt[:,::-1]+n]),np.concatenate([cc,cc*.6]),'linen',.8,0)
    for s in(-1,1):ell(c,H+[s*(c.hw+.12),-.05,-.0],[.14,.34,.32],'#4a3626','leather',.5,0);lines(c,[H+[s*(c.hw+.12),-.25,.15],H+[s*.62,-.72,.85],H+[s*.2,-.72,1.18]],.028,'#16171a','flat',.4,0)
    # the flag, held stiff by a rod along the top
    v,t=tube([[0,-2.2,0],[0,6.2,0]],.075,14);W_(c,v,t,'#c9ced4','metal',.22,1);v,t=tube([[0,6.1,0],[2.9,6.1,0]],.05,10);W_(c,v,t,'#c9ced4','metal',.22,1);v,t=ball([0,6.25,0],.12);W_(c,v,t,G)
    nu,nv=66,40;u=np.linspace(0,1,nu)[:,None];q=np.linspace(0,1,nv)[None];x=.06+2.8*u+0*q;y=6.05-1.75*q+0*u;z=.09*np.sin(u*13+q*2)*(.3+q)+.05*np.sin(u*29+1);v=np.stack([x,y,z],-1).reshape(-1,3);t=tri(grid(nu,nv));st=(np.floor(q*13)%2==0);kk=np.where((st+0*u>0)[...,None],hexc('#b02430'),hexc('#f1ede4'));cn=(u<.4)&(q<7/13);kk=np.where(cn[...,None],hexc('#26386e'),kk);sx=np.abs(((u*2.5*5.5)%1)-.5);sy=np.abs(((q*13/7*4.5)%1)-.5);kk=np.where((cn&(sx+sy<.27))[...,None],hexc('#f4f1ea'),kk).reshape(-1,3);n=len(v);N=nrm(v,t);c.wo.add(np.concatenate([v,v-N*.02]),np.concatenate([t,t[:,::-1]+n]),np.concatenate([kk,kk]),'silk',.7,0,rigid('wep'),np.concatenate([N,-N]))
    turn(c)
    return KEEP(c,-.1)
# ---------------------------------------------------------------- Shirley Chisholm
@ch('chis',sex='female',old=.34,race=AF,muscle=.5,weight=.36,height=-.25,det={'head/head-oval':.4,'cheek/@cheek-bones-incr':.5,'mouth/mouth-scale-horiz-incr':.35,'mouth/mouth-lowerlip-volume-incr':.2,'chin/chin-width-decr':.2,'nose/nose-width2-incr':.1},scowl=.3)
def f(c):
    c.eyes('#2a180e')
    def pr(v,q,*_):
        a=np.arctan2(v[:,0],v[:,2]);y=v[:,1];d=np.sin(a*8+np.sin(y*2.2)*1.6)*np.sin(y*3.4+np.cos(a*4));e=np.hypot((a*2.6)%1-.5,(y*.9+.5*np.floor(a*2.6))%1-.5);return np.where((d>.45)[:,None],hexc('#e8a03a'),np.where((d<-.55)[:,None],hexc('#f3e6d0'),np.where((e<.16)[:,None],hexc('#2f7f86'),q)))
    k='#a02a3e';pass
    c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip-.1)&(y<c.nk+.02)),lambda c:.11+.12*np.exp(-((c.S-1.6)/.25)**2)*c.isarm,k,'silk',.6,0,.08,pr,torso=True);c.skirt(-4.5,k,.42,'silk',.6,.1,.13,11,pr)
    c.ring(c.hip+1.2,c.hip+1.5,.1,'#2a1a18','leather',.4);v,t=box(c.at(0,c.hip+1.35)+[0,0,.15],[.36,.32,.07]);put(c,v,t,G,b='spine');pearls(c,rows=2,r=.085)
    for s in 'LR':c.limb(s,'arm',1.86,1.95,.12,k,'silk',.6);c.limb(s,'arm',1.9,1.97,.08,G,'metal',.25,1)
    shoes(c,'#2a1414',2.03)
    H=S(c);h='#17110f';v,t=ball(H+[0,.42,-.28],[c.hw+.12,.98,1.06],32,20);r=v-H
    put(c,v,t,h,'wool',.95,0);setcurls(c,H,h,1.,3600,.85,.13,front=.62,temple=.28,up=.5);setcurls(c,H,'#241a16',1.,1500,.7,.16,seed=7,front=.66,temple=.3,up=.5)
    glasses(c,'#2a1810',(.3,.26),.46,None,.026,.8);c.brows(h,110,.85,.0);c.paint('#7a4c33','#8a3238',.7,h,.62,.28,wr=.35)
    for s in(-1,1):ell(c,c.E+[s*(c.hw+.02),-.5,-.82],[.09,.09,.06],'#f1ebe0','metal',.25,.2)
    # a folding chair, folded
    M='#8c949c'
    for x in(-.62,.62):v,t=tube([[x,-.9,0],[x,4.6,0]],.075,12);W_(c,v,t,M,'metal',.3,1);v,t=tube([[x*.82,-.7,.16],[x*.82,3.4,.16]],.07,12);W_(c,v,t,M,'metal',.3,1)
    for y in(-.05,4.6):v,t=tube([[-.62,y,0],[.62,y,0]],.075,12);W_(c,v,t,M,'metal',.3,1)
    v,t=tube([[-.5,-.6,.16],[.5,-.6,.16]],.06,12);W_(c,v,t,M,'metal',.3,1);v,t=box([0,2.15,.2],[1.0,1.7,.12],.4);W_(c,v,t,'#7a5a34','wood',.45,0);v,t=box([0,4.05,.03],[1.14,.8,.1],.4);W_(c,v,t,'#7a5a34','wood',.45,0)
    turn(c)
    return lambda a,l,s,y:(a&(s>1.75))|(~a&~l&(y>c.nk-.5))|(l&(s>.35))
# ---------------------------------------------------------------- Lyndon Johnson
@ch('lbjo',sex='male',old=.5,muscle=.7,weight=.6,height=.42,det={'head/head-rectangular':.6,'nose/nose-scale-vert-incr':.5,'nose/nose-scale-depth-incr':.45,'nose/nose-width2-incr':.4,'nose/nose-point-down':.3,'ears/@ear-scale-incr':.9,'ears/@ear-wing-incr':.5,'chin/chin-cleft-incr':.5,'chin/chin-prominent-incr':.3,'eyes/@eye-bag-incr':.6,'neck/neck-double-incr':.3},scowl=.5)
def f(c):
    c.eyes('#4a3420');mods(c,'#8c7452','#6a2420',tpat=stripes('#c9a25a',7,.18),shoe='#4a2a16',shirt='#efe8d8');square(c)
    v,t=box(c.at(0,c.hip+.85)+[0,0,.2],[.62,.44,.08],.3);put(c,v,t,'#d3d8dc','metal',.2,1,'spine')
    H=S(c);h='#57504a';soft(c,h,crop(c,.5,.2),.8,.4,0,1300,.08,.003,neat(-9,0,.9),lift=.08);under(c,.62);c.brows('#4a4440',140,1.35,.25);c.paint('#d79f80','#96544c',1.4,h,.8,.4,wr=1.)
    br=lambda v,th,r,y:v+np.stack([0*r*th,np.clip(r-1.05,0,1)*(.62*np.sin(th)**4-.16*np.cos(th)**2)-.3*np.clip(y-1.45,0,1)*np.exp(-(np.sin(th)*2.6)**2)*np.clip(1-r,0,1),0*r*th],-1)
    hat(c,[[.96,.56],[1.05,.58],[1.4,.6],[1.78,.62],[1.81,.65],[1.78,.68],[1.4,.67],[1.06,.68],[1.03,1.1],[.95,1.62],[.8,1.86],[.45,1.8],[0,1.66]],'#d8c8a4','wool',.9,f=br,seg=80);hat(c,[[1.05,.68],[1.09,.7],[1.075,.9],[1.02,.92]],'#4a2f1c','leather',.5)
    # a branding iron, still hot
    v,t=tube([[0,-1.6,0],[0,4.4,0]],.09,14);W_(c,v,t,'#3a3c40','metal',.5,.9);v,t=tube([[0,-1.7,0],[0,-.2,0]],.15,14);W_(c,v,t,'#5a3418','wood',.5,0)
    v,t=box([0,4.45,0],[2.5,.14,.14],.2);W_(c,v,t,'#3a3c40','metal',.5,.9)
    for pts in([[-1.05,5.7,0],[-1.05,4.65,0],[-.5,4.65,0]],[[-.25,4.65,0],[-.25,5.7,0],[.12,5.62,0],[.16,5.35,0],[-.2,5.2,0],[.2,5.08,0],[.2,4.75,0],[-.25,4.65,0]],[[.95,5.7,0],[.95,4.95,0],[.72,4.65,0],[.45,4.9,0]]):v,t=tube(pts,.085,8);W_(c,v,t,'#ff6a24','flat',.6,0)
    turn(c,-1)
    return KEEP(c)
# ---------------------------------------------------------------- Richard Nixon
@ch('nixo',sex='male',old=.45,muscle=.52,weight=.54,height=.1,det={'head/head-square':.35,'head/head-fat-incr':.25,'nose/nose-scale-depth-incr':.6,'nose/nose-scale-vert-incr':.35,'nose/nose-width3-incr':.5,'nose/nose-point-up':.4,'neck/neck-double-incr':.4,'eyes/@eye-bag-incr':.6,'mouth/mouth-angles-down':.45,'eyebrows/eyebrows-trans-down':.4},scowl=.85)
def f(c):
    c.eyes('#3a2818');mods(c,'#1f2430','#5a1a22',tpat=stripes('#1a1c28',8,.4));v,t=box(c.at(-.62,c.sh-.35)+[0,0,.1],[.22,.15,.04]);put(c,v,t,'#a8202c','metal',.4,0,'chest')
    S(c)
    def sc(p):x=np.abs(c.rel(p)[:,0]);return (c.scalp(p,.68,0,.36)>.42*np.exp(-((x-.46)/.17)**2)*(c.rel(p)[:,2]>-.5)).astype(float)
    h='#2a2320';c.hair(2700,sc,crop(c,.7,.2),neat(-9,.5,1.1),h,.055,8,0,.012,2,.06,.22,.12,seed=2)
    c.brows('#241c18',160,1.5,.5);c.paint('#d6a284','#8f5148',1.1,h,.72,.34,wr=.7,stub=.42,stubc='#3a3636')
    # a stage microphone
    v,t=tube([[0,-1.6,0],[0,3.5,0]],.075,14);W_(c,v,t,'#c9ced4','metal',.2,1);v,t=lathe([[0,-2.1],[.62,-2.1],[.66,-1.98],[.6,-1.86],[.16,-1.74],[.1,-1.5],[0,-1.5]],32);W_(c,v,t,'#1a1b1f','metal',.4,.8);ringband(c,1.6,.36,.09,'#1a1b1f','metal',.4,.8)
    v,t=box([0,4.35,0],[.78,1.5,.62],.35);W_(c,v,t,'#b9bfc6','metal',.25,1)
    for i in range(9):
        y=3.85+i*.125
        for z in(.32,-.32):v,t=box([0,y,z],[.6,.045,.04]);W_(c,v,t,'#1a1b1f','flat',.5,0)
    for x in(-.4,.4):v,t=box([x,4.35,0],[.03,1.2,.12]);W_(c,v,t,G)
    turn(c)
    return KEEP(c)
# ---------------------------------------------------------------- Ronald Reagan
@ch('reag',sex='male',old=.55,muscle=.72,weight=.5,height=.25,det={'head/head-square':.35,'chin/chin-width-incr':.2,'chin/chin-cleft-incr':.2,'mouth/mouth-scale-horiz-incr':.4,'mouth/mouth-angles-up':.45,'nose/nose-scale-vert-incr':.2,'neck/neck-double-incr':.35,'cheek/@cheek-bones-incr':.35},scowl=.1)
def f(c):
    c.eyes('#5f86a0');mods(c,'#5a4030','#8a2226',tpat=stripes('#23304e',7,.35),shoe='#3a2216');square(c)
    S(c);h='#3a241a';soft(c,h,crop(c,1.0,.24),.62,.32,0,2800,.085,.006,neat(-.4,1.3,.75),9,.7,.1,.14);c.brows('#4a2e20',120,1.1,.1);c.paint('#dba080','#a45a50',1.5,h,.64,.32,wr=1.)
    # a film slate from his acting days
    v,t=tube([[0,-1.2,0],[0,2.2,0]],.12,14);W_(c,v,t,'#4a2a18','wood',.4,0);v,t=box([0,3.35,0],[2.5,2.0,.14],.3);W_(c,v,t,'#1c1d22','flat',.7,0)
    for y in(3.95,3.3,2.85):v,t=box([0,y,.08],[2.3,.035,.03]);W_(c,v,t,'#efece2','flat',.7,0)
    for x in(-.4,.42):v,t=box([x,3.05,.08],[.035,.46,.03]);W_(c,v,t,'#efece2','flat',.7,0)
    for rot,oy in((0,4.5),(.2,4.86)):
        for i in range(8):
            v,t=box([-1.25+.3125*(i+.5),0,0],[.3125,.28,.16],.05);v=v+np.stack([v[:,1]*.6,0*v[:,0],0*v[:,0]],1);v=(v+[1.25,0,0])@rotm(np.array([0,0,1.]),rot).T+[-1.25,oy,0];W_(c,v,t,'#f1eee4' if i%2 else '#17181c','flat',.6,0)
    turn(c)
    return KEEP(c)
# ---------------------------------------------------------------- Margaret Thatcher
@ch('that',sex='female',old=.42,muscle=.45,weight=.46,height=.02,det={'head/head-oval':.4,'nose/nose-scale-vert-incr':.3,'nose/nose-hump-incr':.25,'nose/nose-scale-horiz-decr':.2,'chin/chin-width-decr':.2,'cheek/@cheek-bones-incr':.3,'mouth/mouth-angles-down':.2},scowl=.7)
def f(c):
    c.eyes('#5a86b0');k='#1f3f86';w='#f1ede4'
    c.skirt(-4.1,k,.16,'wool',.88,.05,.12,7)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.92))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.02)),.16,k,'wool',.86,0,.07,coatc(c,k,w,2.2,.42),torso=True);c.skirt(-.9,k,.24,'wool',.86,.04,.2,7,part=lambda th,y:np.abs(th)>.05);lapels(c,k,.42,2.2,.52);buttonsrow(c,0,c.hip+2.,c.hip+.7,3,r=.1)
    for s in 'LR':c.limb(s,'arm',1.72,1.92,.17,k,'wool',.86);c.limb(s,'arm',1.88,2.,.06,w,'silk',.6)
    # the bow of the blouse
    c.ring(c.nk-.2,c.nk+.25,.09,w,'silk',.5,0,tilt=-.15,thick=.08)
    for s in(-1,1):c.strip([[s*.03,c.nk-.45],[s*.45,c.nk-.32],[s*.62,c.nk-.55],[s*.08,c.nk-.56]],.24,.2,w,'silk',.5,n=20);c.strip([[s*.04,c.nk-.5],[s*.2,c.nk-1.5]],.28,.15,w,'silk',.5,n=16,taper=([0,1],[.5,1.2]))
    ell(c,c.at(0,c.nk-.48)+[0,0,.24],[.12,.13,.09],w,'silk',.5,0,'chest');pearls(c,c.nk-.02,1,.07);shoes(c,'#14141c',2.03)
    ell(c,c.at(.85,c.sh-.35)+[0,0,.12],[.15,.18,.06],G,b='chest')
    H=S(c);h='#c08f4e';v,t=ball(H+[0,.45,-.3],[c.hw+.1,.86,1.02],32,20);put(c,v,t,'#8a6030','wool',.95,0);[soft(c,q,crop(c,1.0,.7),.5,.14,0,n,.1,.035,lambda p,o,t:np.stack([.55*np.sign(o[:,0])*(1-t)*np.clip(1.2-np.abs(p[:,0]),0,1)-.45*np.sign(o[:,0])*np.clip(t-.6,0,1),.6*(1-t)**2-1.15*t*np.clip(1.5-(p[:,1]-H[1]),.2,1.6),-.8*np.clip(1.3-t*1.2,.05,1)+0*p[:,0]],1),10,.7,.2,.14,seed=sd,cf=1.3) for q,n,sd in((h,3800,2),('#dcb274',1100,9))]
    c.brows('#8a6234',95,.8,.15);c.paint('#e9b89e','#b0444a',.9,h,.66,.3,wr=.55,blush=.25)
    for s in(-1,1):ell(c,c.E+[s*(c.hw+.0),-.52,-.82],[.09,.09,.07],'#f1ebe0','metal',.25,.2)
    # the handbag
    hb='#17161c';a=np.linspace(0,np.pi,24);v,t=tube(np.stack([-np.cos(a)*.62,1.9-np.sin(a)*1.75-.1,0*a],1),.07,10);W_(c,v+[0,-.1,0],t,hb,'leather',.3,0)
    v,t=box([0,2.85,0],[2.1,1.7,.72],.35);x=v[:,1]-2.;v=v*[1,1,1]+0;v[:,0]*=1+.1*np.clip(x,0,2)*.6;W_(c,v,t,hb,'leather',.25,0);v,t=box([0,2.05,0],[2.0,.12,.3],.3);W_(c,v,t,G)
    for z in(.13,-.13):v,t=ball([0,1.95,z*.6],[.13,.13,.1]);W_(c,v,t,G)
    for s in(-1,1):v,t=ball([s*.62,1.93,0],[.1,.1,.1]);W_(c,v,t,G)
    turn(c)
    return lambda a,l,s,y:(a&(s>1.8))|(~a&~l&(y>c.nk-.2))|(l&(s>.35))
# ---------------------------------------------------------------- Ruth Bader Ginsburg
@ch('ruth',sex='female',old=.62,muscle=.42,weight=.3,height=-.45,det={'head/head-oval':.45,'nose/nose-scale-vert-incr':.35,'nose/nose-hump-incr':.15,'nose/nose-scale-horiz-incr':.1,'chin/chin-width-decr':.25,'cheek/@cheek-bones-incr':.4,'mouth/mouth-scale-horiz-incr':.15,'eyes/@eye-bag-incr':.3},scowl=.45)
def f(c):
    c.eyes('#3f6a8a');k='#15151b';w='#f4f0e6'
    # the robe: deep folds, sleeves that open wide
    STOCK(c,'#1a1a20');c.skirt(-7.3,k,.6,'wool',.8,.12,.16,13)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.84))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.02)),lambda c:.16+c.isarm*(.1+.42*np.clip((c.S-1.)/.84,0,1)**1.4),k,'wool',.8,0,.11,torso=True)
    c.strip([[0,c.nk-.3],[0,c.hip-.1]],.12,.17,'#0c0c11','silk',.5,n=30)
    for s in(-1,1):c.strip([[s*.62,c.sh+.1],[s*.5,c.hip]],.1,.13,'#0d0d12','wool',.8,n=24)
    for s in 'LR':c.limb(s,'arm',1.8,1.97,.05,w,'linen',.8)
    # the lace collar: three rows of points over a wide yoke
    def lace(v,q,*_):
        a=np.arctan2(v[:,0],v[:,2]);y=v[:,1];d=np.hypot((a*7)%1-.5,(y*5.2+.5*np.floor(a*7))%1-.5);return np.where(((d<.2)|(np.abs(d-.36)<.05))[:,None],hexc('#a9a294'),q)
    c.ring(c.nk-.46,c.nk+.2,.17,w,'linen',.8,cf=lace,thick=.06)
    for r,(rad,y,n) in enumerate(((.92,c.nk-.46,15),(.78,c.nk-.28,13))):
        for i in range(n):
            a=(i/(n-1)-.5)*3.5;x=np.sin(a)*rad;z=np.cos(a);p=c.at(x*.95,y+.1-.32*max(z,0)-.06*r) if z>.05 else None
            if p is None:continue
            p=np.asarray(p)+[0,0,.2+.05*r];ell(c,p,[.16,.2,.035],w,'linen',.8,0,'chest');ell(c,p+[0,-.03,.045],[.05,.075,.025],'#a9a294','linen',.8,0,'chest')
    for y,wd in((c.nk-.72,.34),(c.nk-1.12,.42),(c.nk-1.52,.36)):c.strip([[0,y+.2],[0,y-.42]],wd,.27,w,'linen',.8,n=14,taper=([0,.7,1],[.7,1.1,.75]),cf=lace)
    shoes(c,'#121217',2.03)
    # dark hair pulled straight back, tied low
    H=S(c);h='#241d1c';v,t=ball(H+[0,.27,-.28],[c.hw+.05,.83,1.02],32,20);put(c,v,t,h,'wool',.9,0)
    # every strand runs over the skull to one knot, low at the back
    K=H+np.array([0,-.3,-1.12])
    def back(p,o,t):
        r=p-H-np.array([0,.15,-.25]);n=r/np.maximum(np.linalg.norm(r/[c.hw,.8,.95],axis=1),.5)[:,None];d=K-p;d=d/np.maximum(np.linalg.norm(d,axis=1),.2)[:,None];q=np.clip((r[:,2]-.0)/.55,0,1)[:,None];d=d*(1-q)+q*np.stack([p[:,0]*.35,.35+0*p[:,0],-1+0*p[:,0]],1);u=n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None];d=d-u*(d*u).sum(1)[:,None]*.95;return d*1.1+u*np.clip(.08-t*.35,-.22,.08)
    soft(c,h,1.15,.62,.2,0,4600,.07,.002,back,9,.02,.03,.1,cf=1.);soft(c,'#4c4340',1.,.62,.2,0,380,.045,.002,back,9,.02,.04,.1,seed=8,cf=1.)
    ell(c,K+[0,-.02,-.08],[.24,.2,.17],'#1a3a6a','silk',.5,0,'head');v,t=ball(K+[0,-.42,-.14],[.2,.5,.17],20,14);put(c,v,t,h,'wool',.9,0)
    c.brows('#3a302c',75,.75,.05);c.paint('#e6b99f','#a2434a',.8,h,.55,.2,wr=1.,blush=.12)
    glasses(c,'#2a201c',(.255,.235),.42,None,.028,.85)
    for s in(-1,1):ell(c,c.E+[s*(c.hw+.0),-.55,-.82],[.1,.1,.07],'#e8c878','metal',.22,.9)
    # a long gavel, turned walnut with brass bands
    W0='#5a2f1a';v,t=lathe([[0,-1.7],[.15,-1.66],[.17,-1.4],[.1,-1.15],[.085,.4],[.12,1.4],[.085,2.6],[.1,3.7],[0,3.7]],24);W_(c,v,t,W0,'wood',.35,0)
    v,t=lathe([[0,-1.12],[.5,-1.1],[.58,-1.],[.58,-.72],[.47,-.62],[.47,-.45],[.54,-.36],[.54,.36],[.47,.45],[.47,.62],[.58,.72],[.58,1.],[.5,1.1],[0,1.12]],36);q=np.stack([v[:,1],-v[:,0],v[:,2]],1)+[0,4.05,0];W_(c,q,t,W0,'wood',.32,0)
    for x in(-.3,.3):v,t=lathe([[.545,x-.07],[.575,x-.05],[.575,x+.05],[.545,x+.07]],36);q=np.stack([v[:,1],-v[:,0],v[:,2]],1)+[0,4.05,0];W_(c,q,t,G)
    turn(c)
    return lambda a,l,s,y:(a&(s>1.75))|(~a&~l&(y>c.nk-.25))|(l&(s>.35))
# ---------------------------------------------------------------- Mikhail Gorbachev
@ch('gorb',sex='male',old=.45,muscle=.58,weight=.6,height=-.05,det={'head/head-round':.45,'head/head-fat-incr':.25,'mouth/mouth-angles-up':.3,'chin/chin-width-incr':.1,'neck/neck-double-incr':.3,'nose/nose-width2-incr':.2},scowl=.2)
def f(c):
    c.eyes('#3a2616');mods(c,'#474c56','#7e1f28',tpat=stripes('#3a1418',9,.3));v,t=box(c.at(.72,c.sh-.35)+[0,0,.1],[.2,.24,.04]);put(c,v,t,'#a8202c','metal',.35,.3,'chest')
    S(c);bald(c,'#8a847e',.34,1500,.5);c.brows('#5a5048',100,.95,.05);c.paint('#dda88a','#a05a50',1.3,'#c49a84',1.5,.9,wr=.6,scalpon=False)
    def mark(r):
        q=.5*person.vn(r*5.5+2)+.35*person.vn(r*13);d=np.minimum(np.hypot((r[:,0]-.12)/.2,(r[:,1]-.9)/.13),np.minimum(np.hypot((r[:,0]-.3)/.1,(r[:,1]-.76)/.09),np.hypot((r[:,0]-.02)/.09,(r[:,1]-.72)/.06)));return ss(1.05,.75,d+q*.9)*(r[:,2]>-.9)
    stain(c,mark,'#8a3a3c',.6)
    # the hammer
    v,t=tube([[0,-1.5,0],[0,4.4,0]],[.12,.1],14);W_(c,v,t,'#a87a44','wood',.5,0);v,t=box([0,4.3,0],[1.9,.72,.72],.25);W_(c,v,t,'#5a6068','metal',.4,1)
    for s in(-1,1):v,t=box([s*.95,4.3,0],[.16,.8,.8],.3);W_(c,v,t,'#8a9098','metal',.25,1)
    for y in np.linspace(-1.3,0,6):ringband(c,y,.12,.12,'#2a1a12','leather',.6,0)
    turn(c)
    return KEEP(c)
# ---------------------------------------------------------------- Elizabeth II
@ch('qeii',sex='female',old=.2,muscle=.42,weight=.4,height=-.2,det={'head/head-oval':.35,'head/head-round':.2,'nose/nose-scale-vert-incr':.1,'chin/chin-width-decr':.15,'mouth/mouth-angles-up':.25,'eyes/@eye-scale-incr':.15,'cheek/@cheek-bones-incr':.2},scowl=.2)
def f(c):
    c.eyes('#4f7fae');w='#efece6';STOCK(c,'#e8e2da')
    def emb(v,q,t=None,th=None):
        a=np.arctan2(v[:,0],v[:,2]);y=v[:,1];d=np.hypot(((a*4.)%1-.5)*.8,((y*.85+.5*np.floor(a*4.))%1-.5));m=(d<.13)|(np.abs(d-.27)<.035);return np.where(m[:,None],hexc('#cfae66'),q)
    c.cloth(lambda a,l,s,y,p:(a&(s<.35))|(~a&~l&(y>c.hip+.3)&(y<c.sh+.45-.7*(np.abs(p[:,0])<1.0)*(p[:,2]>.2))),.1,w,'silk',.45,0,.06,emb,torso=True);c.skirt(-7.4,w,1.0,'silk',.45,.13,.13,14,emb)
    c.strip([[-1.2,c.sh+.5],[-.2,c.sh-.7],[1.15,c.hip+1.]],.66,.12,'#2a5aa8','silk',.4);c.strip([[-1.2,c.sh+.5],[-.2,c.sh-.7],[1.15,c.hip+1.]],.66,.1,'#2a5aa8','silk',.4,back=True)
    for a in np.arange(8)*.785:p=c.at(.62,c.hip+1.75)+[0,0,.16];lines(c,[p,p+[np.sin(a)*.32,np.cos(a)*.32,0]],[.09,.02],'#e6e8ec','metal',.2,1,'spine')
    ell(c,c.at(.62,c.hip+1.75)+[0,0,.22],[.12,.12,.06],'#a8202c','metal',.2,.4,'spine')
    for s in 'LR':c.limb(s,'arm',1.0,2.0,.03,'#f6f3ec','silk',.55)
    c.cloth(lambda a,l,s,y,p:a&(s>.92),.05,'#f6f3ec','silk',.55,0,.03);pearls(c,c.nk-.12,3,.07);shoes(c,'#d8d2c4',1.92)
    c.cape('#5a1f6a',-7.,2.2,trim='#efe9da',lin='#e8e0cc');H=S(c);h='#3a241a'
    v,t=ball(H+[0,.36,-.26],[c.hw+.07,.86,1.02],32,20);put(c,v,t,h,'wool',.95,0);setcurls(c,H,h,.8,3600,.72,.09,front=.7,temple=.3,up=.1)
    r=np.random.default_rng(6)
    for s in(-1,1):
        for i in range(4):
            n=130;u=np.linspace(0,1,10);a=r.random((n,1))*6.28+u*5.5;R=.2*r.uniform(.75,1.05,(n,1));P=np.stack([H[0]+s*(c.hw+.08-.05*i)+np.cos(a)*R*.7,H[1]+.02-.12*i+np.sin(a)*R,H[2]-.05-.32*i+(r.random((n,1))-.5)*.4+0*a],-1);c.hc.append(dict(P=P,c=np.clip(hexc(h)*(1+.16*r.normal(size=(n,1))),0,1),w=np.full(n,.06),b=BI['head'],wt=np.zeros((n,10))))
    c.brows('#4a3024',80,.7,.02);c.paint('#efc6ae','#b8343e',.7,h,.7,.3,wr=.08,blush=.3)
    # the tiara
    n=120;a=np.linspace(-1.75,1.75,n);R=c.hw+.1;P=lambda y,o:np.stack([np.sin(a)*(R+o),y+0*a,np.cos(a)*(R+o)*1.1-.12],1)+H
    for y in(.74,.9):lines(c,P(y,.04),.035,'#e8ebf0','metal',.12,1)
    for i in range(-6,7):
        q=i*.27;hh=.62-.055*abs(i);p=H+np.array([np.sin(q)*(R+.04),.9,np.cos(q)*(R+.04)*1.1-.12]);lines(c,[p,p+[0,hh*.6,-.02],p+[0,hh,-.04]],[.05,.03,.02],'#e8ebf0','metal',.12,1);ell(c,p+[0,hh,-.03],[.065,.075,.05],'#f4f7fb','metal',.06,.6);ell(c,p+[0,hh*.42,.02],[.06,.08,.04],'#f4f7fb','metal',.06,.6)
    for s in(-1,1):ell(c,c.E+[s*(c.hw-.0),-.55,-.82],[.07,.13,.06],'#f1ebe0','metal',.2,.3)
    # the sceptre
    v,t=tube([[0,-2.,0],[0,4.4,0]],.09,16);W_(c,v,t,G,'metal',.22,1)
    for y in(-1.9,-.7,.6,2.,3.4):ringband(c,y,.16,.1,'#f0d890')
    v,t=ball([0,4.75,0],[.34,.42,.34],10,8);W_(c,v,t,'#eaf4ff','metal',.05,.5)
    for q in range(4):a=q*1.571;v,t=tube([[.1*np.cos(a),4.2,.1*np.sin(a)],[.46*np.cos(a),4.75,.46*np.sin(a)],[.08*np.cos(a),5.3,.08*np.sin(a)]],.05,8);W_(c,v,t,G)
    v,t=ball([0,5.45,0],.2);W_(c,v,t,'#7a3a9a','metal',.12,.4);v,t=box([0,5.95,0],[.1,.62,.1]);W_(c,v,t,'#f0f3f8','metal',.1,.8);v,t=box([0,6.02,0],[.44,.1,.1]);W_(c,v,t,'#f0f3f8','metal',.1,.8)
    turn(c)
    return lambda a,l,s,y:(a&(s<1.1))|(a&(s>1.9))|(~a&~l&(y>c.sh-.6))
# ---------------------------------------------------------------- Fidel Castro
@ch('cast',sex='male',old=.28,muscle=.7,weight=.54,height=.42,det={'head/head-rectangular':.4,'nose/nose-scale-vert-incr':.45,'nose/nose-greek-incr':.3,'forehead/forehead-scale-vert-incr':.3,'eyebrows/eyebrows-trans-down':.2},scowl=.6)
def f(c):
    c.eyes('#33210f');k='#5a5f3c';d='#4c5133'
    legs(c,k,'#14110f',1.3,.22);tunic(c,k,'linen');c.skirt(-.6,k,.36,'linen',.9,.03,.34,6);c.strip([[0,c.nk-.4],[0,c.hip+.2]],.24,.05,d,'linen',.9);buttonsrow(c,0,c.sh+.1,c.hip+1.4,4,r=.065,col='#2a2c1c',mat='flat',rough=.5,metal=0)
    for s in(-1,1):c.strip([[s*.1,c.nk-.25],[s*.75,c.nk-.55]],.5,.1,d,'linen',.9,taper=([0,1],[1,.3]),n=14);c.strip([[s*.92,c.sh-.75],[s*.92,c.sh-1.6]],.8,.07,k,'linen',.9,n=16);c.strip([[s*.52,c.sh-.75],[s*1.33,c.sh-.75]],.26,.12,d,'linen',.9,n=16)
    c.ring(c.nk-.3,c.nk+.2,.02,'#23241c','linen',.9,0,tilt=-.2);belt(c,.9,'#3a3a26','#6a6a4a',.42)
    for x in(-1.1,1.1):v,t=box(c.at(x,c.hip+.85)+[0,0,.22],[.55,.6,.3],.25);put(c,v,t,'#4a4c30','linen',.9,0,'spine')
    for s in 'LR':c.limb(s,'arm',1.35,1.5,.17,d,'linen',.9)
    H=S(c);h='#1c1512';soft(c,h,.5,.72,.34,0,1400,.09,.05,comb(.6,.7,.3));under(c,.5);beardy(c,h,.72,2600,cheek=.06,curl=.07,ml=.42,mup=-.15,w=.12,mn=420);c.brows(h,150,1.35,.35);c.paint('#cf9672','#8a4c42',1.2,h,.72,.34,wr=.35,stub=.3)
    tl=-.04;hat(c,[[1.06,.5],[1.1,.52],[1.1,.72],[1.1,.86],[1.06,.98],[.9,1.04],[.4,1.06],[0,1.05]],k,'linen',.9,tilt=tl)
    n=30;a=np.linspace(-1.05,1.05,n)[:,None];w=np.linspace(0,1,8)[None];v=np.stack([np.sin(a)*(c.hw+.12+.1*w),.55-.12*w-.02*np.cos(a)*w,np.cos(a)*(1.08+.62*w*np.cos(a)**.6)],-1).reshape(-1,3)+H;t=tri(grid(n,8));N=nrm(v,t);t=t if N[:,1].mean()>0 else t[:,::-1];N=nrm(v,t);j=len(v);c.o.add(np.concatenate([v,v-N*.05]),np.concatenate([t,t[:,::-1]+j]),np.tile(hexc(d),(2*j,1)),'linen',.9,0,rigid('head'),np.concatenate([N,-N]))
    # a baseball bat
    v,t=tube([[0,-1.35,0],[0,-1.2,0],[0,0,0],[0,1.4,0],[0,3.,0],[0,4.4,0],[0,5.1,0],[0,5.28,0]],[.17,.1,.1,.13,.24,.3,.29,.16],20);W_(c,v,t,'#c99a5c','wood',.35,0);v,t=ball([0,-1.35,0],[.19,.1,.19]);W_(c,v,t,'#c99a5c','wood',.35,0)
    for y in np.linspace(-1.1,.5,8):ringband(c,y,.17,.1,'#17120e','leather',.6,0)
    return KEEP(c,.45)
# ---------------------------------------------------------------- Idi Amin
@ch('amin',sex='male',old=.35,race=AF,muscle=.82,weight=.8,height=.24,det={'head/head-round':.5,'head/head-fat-incr':.6,'neck/neck-scale-horiz-incr':.6,'neck/neck-double-incr':.6,'nose/nose-width2-incr':.5,'mouth/mouth-lowerlip-volume-incr':.4,'chin/chin-width-incr':.3},scowl=.7)
def f(c):
    c.eyes('#22120a');k='#3c5378';d='#30446a'
    trous(c,k);shoes(c,'#0f0d0d',1.85)
    c.cloth(lambda a,l,s,y,p:(a&(s<1.93))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.12)),.17,k,'wool',.88,0,.08,coatc(c,k,'#e9e4d6',2.6,.4),torso=True);lapels(c,d,.4,2.6,.5);c.skirt(-1.2,k,.36,'wool',.88,.04,.3,6);c.ring(c.nk-.25,c.nk+.32,.06,'#e9e4d6','linen',.8,0,tilt=-.12)
    c.strip([[0,c.nk-.25],[0,c.hip+2.6]],.34,.13,'#15161c','silk',.5);belt(c,.95,'#17120f',G,.42,True);buttonsrow(c,0,c.hip+2.3,c.hip+.55,3,r=.1)
    # medals down to the waist, on both sides
    r=np.random.default_rng(5)
    for sg in(1,-1):
        for i in range(4):
            for j in range(4):
                p=c.at(sg*(.52+.25*j),c.sh-.3-.52*i)+[0,0,.13];v,t=box(p,[.2,.24,.05]);put(c,v,t,RIB[r.integers(6)],'silk',.5,0,'chest' if i<2 else 'spine');ell(c,p+[0,-.24,.05],[.12,.12,.04],G if (i+j)%2 else '#cfd4d8',b='chest' if i<2 else 'spine')
                if j%2==0:star(c,p+[0,-.24,.08],.13,'#f2d890' if i%2 else '#e8ecf0','chest' if i<2 else 'spine')
    boards(c,'#8a1c24')
    for s in 'LR':
        c.limb(s,'arm',1.62,1.92,.2,d,'wool',.88)
        for q in(1.66,1.76,1.86):c.limb(s,'arm',q,q+.045,.24,G,'metal',.3,1)
    P=[c.at(x,c.sh-.05-.75*np.sin(u*np.pi))+[0,0,.2] for u,x in zip(np.linspace(0,1,14),np.linspace(-1.3,-.35,14))];lines(c,P,.055,G,b='chest')
    H=S(c);soft(c,'#0f0b0a',.1,.7,.3,0,1400,.07,.02,comb(.5,.6,.2));under(c,.42);c.brows('#0f0b0a',120,1.1,.4);c.paint('#40271b','#54302a',.7,'#0f0b0a',.7,.3,wr=.35)
    tl=-.06;hat(c,[[1.08,.42],[1.13,.44],[1.13,.74],[1.09,.78]],'#a01c26','wool',.8,tilt=tl);hat(c,[[1.09,.74],[1.24,.84],[1.56,1.18],[1.58,1.28],[1.36,1.4],[.6,1.46],[0,1.44]],k,'wool',.88,tilt=tl-.06,f=lambda v,th,r,y:v+np.stack([0*r*th,.3*np.clip(r-1.05,0,1)*np.cos(th)+0*y,0*r*th],-1))
    n=30;a=np.linspace(-1.05,1.05,n)[:,None];w=np.linspace(0,1,8)[None];v=np.stack([np.sin(a)*(c.hw+.14+.12*w),.47-.2*w+0*a,np.cos(a)*(1.1+.62*w*np.cos(a)**.6)],-1).reshape(-1,3)+H;t=tri(grid(n,8));N=nrm(v,t);t=t if N[:,1].mean()>0 else t[:,::-1];N=nrm(v,t);j=len(v);kk=np.tile(hexc('#121014'),(j,1));kk[(np.broadcast_to(w,(n,8)).reshape(-1)>.55)]=hexc(G);c.o.add(np.concatenate([v,v-N*.05]),np.concatenate([t,t[:,::-1]+j]),np.concatenate([kk,kk*.4]),'leather',.25,.2,rigid('head'),np.concatenate([N,-N]))
    p=H+[0,.94,1.36];star(c,p,.24,G,'head');ell(c,p+[0,0,.04],[.1,.1,.06],'#a01c26','metal',.3,.3)
    sword(c,4.6,.2,.35,G,'#17120f',.6,True)
    return KEEP(c,.05)
# ---------------------------------------------------------------- Muammar Gaddafi
@ch('gadd',sex='male',old=.42,race=(('caucasian',.7),('african',.3)),muscle=.55,weight=.46,height=.15,det={'head/head-rectangular':.45,'chin/chin-prominent-incr':.4,'chin/chin-width-incr':.3,'cheek/@cheek-inner-decr':.5,'cheek/@cheek-bones-incr':.4,'nose/nose-width2-incr':.2,'mouth/mouth-angles-down':.35,'neck/neck-scale-vert-incr':.2},scowl=.6)
def f(c):
    c.eyes('#2a1a0e');b='#8a5a2c';g='#2e6a3e'
    def strp(v,q,t=None,th=None):
        a=np.arctan2(v[:,0],v[:,2]);return np.where((np.abs(((a*3.2)%1)-.5)<.045)[:,None],hexc('#c9a24a'),q)
    c.cloth(lambda a,l,s,y,p:l&(s<1.95),.07,'#e8dfca','linen',.9,0,.06);c.cloth(lambda a,l,s,y,p:(a&(s<1.9))|(~a&~l&(y>c.hip-.1)&(y<c.nk+.1)),lambda c:.14+.2*np.clip(c.S-.6,0,1)*c.isarm,'#e8dfca','linen',.9,0,.1,torso=True);c.skirt(-6.9,'#e8dfca',.5,'linen',.9,.12,.14,12)
    c.skirt(-6.2,b,.72,'wool',.9,.16,.26,12,strp,part=lambda th,y:np.abs(th)>.42);drape(c,[[1.5,c.sh+.6],[.6,c.sh-.6],[-.7,c.hip+1.2],[-1.5,c.hip+.5]],1.5,b,.26,mat='wool',trim='#c9a24a');drape(c,[[1.5,c.sh+.6],[1.,c.sh-1.],[.3,c.hip+.7]],1.6,b,.2,back=True,mat='wool')
    c.cape(b,-6.4,2.6,trim='#c9a24a',lin='#6a4420');v,t=box(c.at(-.7,c.sh-.5)+[0,0,.2],[.42,.52,.06],.2);put(c,v,t,g,'silk',.5,0,'chest')
    shoes(c,'#2a1810',1.9);H=S(c);h='#17110f';soft(c,h,.62,.68,.3,.0,2700,.08,.13,lambda p,o,t:(p-(H+[0,.1,-.2]))*(1-t)+np.stack([.3*np.sign(o[:,0]),-.5*t+0*p[:,0],-.3*t+0*p[:,0]],1),8,.8,.08,.18);under(c,.66)
    hat(c,[[1.03,.62],[1.07,.64],[1.05,1.12],[.98,1.24],[.5,1.28],[0,1.27]],'#5a3218','wool',.9,cf=lambda v,q:np.where((np.sin(np.arctan2(v[:,0]-H[0],v[:,2]-H[2])*14)*np.sin((v[:,1]-H[1])*22)>.35)[:,None],hexc('#c9a24a'),q))
    c.brows(h,130,1.2,.2);c.paint('#b98260','#7e463c',1.,h,.68,.3,wr=.8,stub=.5,stubc='#1c1512')
    glasses(c,'#c9a24a',(.31,.25),.47,'#15110e',.02,.75,y=-.02,mat='metal',ro=.2,m=1)
    # a gilded staff
    v,t=tube([[0,-2.4,0],[0,4.4,0]],.1,14);W_(c,v,t,'#4a2a16','wood',.35,0);v,t=ball([0,4.75,0],[.4,.46,.4],24,16);W_(c,v,t,G,'metal',.2,1);v,t=ball([0,5.25,0],[.17,.26,.17]);W_(c,v,t,g,'metal',.15,.3)
    for y in(-2.3,-.5,.7,2.4,4.1):ringband(c,y,.24,.1,G)
    return KEEP(c,.05)
# ---------------------------------------------------------------- Nicolae Ceausescu
@ch('ceau',sex='male',old=.72,muscle=.48,weight=.5,height=-.35,det={'head/head-rectangular':.35,'nose/nose-scale-vert-incr':.45,'nose/nose-width2-incr':.35,'nose/nose-scale-depth-incr':.25,'mouth/mouth-angles-down':.6,'eyes/@eye-bag-incr':.7,'neck/neck-double-incr':.3,'cheek/@cheek-inner-decr':.3},scowl=.9)
def f(c):
    c.eyes('#33261a');k='#1b1c22'
    mods(c,'#33363e','#5e1820',l=-1.);c.cloth(lambda a,l,s,y,p:(a&(s<1.94))|(~a&~l&(y>c.hip-.2)&(y<c.nk+.05)&~((np.abs(p[:,0])<.42)&(p[:,2]>.2)&(y>c.hip+1.6))),.3,k,'wool',.92,0,.07,torso=True)
    c.skirt(-4.6,k,.42,'wool',.92,.06,.3,9,part=lambda th,y:np.abs(th)>.05);lapels(c,'#141519',.55,1.5,.78);buttonsrow(c,.28,c.hip+1.3,c.hip-.3,3,r=.11,col='#0b0b0e',mat='flat',rough=.35,metal=0);buttonsrow(c,-.28,c.hip+1.3,c.hip-.3,3,r=.11,col='#0b0b0e',mat='flat',rough=.35,metal=0)
    c.ring(c.nk-.45,c.nk+.1,.2,'#7a1f26','wool',.9,0,tilt=-.4,thick=.14)
    for s in(-1,1):c.strip([[s*.3,c.nk-.4],[s*.36,c.hip+1.9]],.36,.24,'#7a1f26','wool',.9,n=24)
    for s in 'LR':c.limb(s,'arm',1.62,1.92,.3,'#141519','wool',.92)
    H=S(c);h='#9b9690';soft(c,h,.6,.74,.34,0,1900,.08,.03,comb(.9,.55,.2),lift=.2);under(c,.62);c.brows('#5a5450',130,1.2,.4);c.paint('#d5a68c','#93564e',1.1,h,.74,.34,wr=1.)
    # a hat of black lambskin
    v,t=lathe([[1.04,.5],[1.14,.52],[1.17,.8],[1.12,1.2],[.98,1.46],[.6,1.56],[0,1.5]],96,c.hw+.12,1.12);v+=(.045*np.sin(v[:,0]*19+3*np.sin(v[:,1]*7))*np.sin(v[:,1]*21)+.03*person.vn(v*9))[:,None]*np.sign(v)*[1,0,1];put(c,v+H,t,'#17161a','wool',.95,0)
    # a presidential sceptre of his own
    v,t=tube([[0,-1.8,0],[0,4.2,0]],[.11,.09],16);W_(c,v,t,'#e6dcc4','flat',.3,0)
    for y in(-1.75,-.6,.6,1.9,3.2,4.):ringband(c,y,.22,.105,G)
    v,t=lathe([[0,4.1],[.3,4.2],[.44,4.6],[.36,5.],[.18,5.2],[.24,5.35],[0,5.6]],28);W_(c,v,t,G,'metal',.2,1)
    for q in range(5):a=q*1.2566;v,t=ball([.43*np.cos(a),4.6,.43*np.sin(a)],[.09,.13,.09]);W_(c,v,t,'#a8202c','metal',.12,.3)
    return KEEP(c)
