"""riders, chariots and soldiers"""
import sys;from beasts import *;import wild,people,horse
from people import person,frames,put,BONES
GOLD=(.68,.43,.1);G=(.32,1,0,0);STEEL=(.45,.46,.48);ST=(.3,1,0,0);WOOD=(.2,.095,.04)
def still(name,id_,off,yaw=.5,spread=0,k=1/9.2,wide=0):
    """one frozen person. off in meters, spread: legs apart in degrees"""
    fr=frames(name,yaw=yaw);h,_=people.raw(id_);J=h['j']
    for bs,s in(((14,15,16),1),((11,12,13),-1)):
        hp=ap(fr[0][bs[0]],J['thL' if s>0 else 'thR']);m=M(rx(np.radians(spread*.75)*s)@ry(np.radians(spread*1.15)*s),hp,hp)
        for b in bs:fr[0][b]=mul(m,fr[0][b])
    fr[...,3]+=np.array(off)/k;return fr
def helmet(fig,i,bone,kind,fr=None,k=1.,b0=0):
    """on the head joint, in the fighter's own rest space"""
    h,_=people.raw(i);e=np.array(h['e'],float);c=np.array([0,e[1]+.1,e[2]-1.12]);parts=[];T=Fig(27)
    if kind=='galea':
        T.lathe([(-.35,1.36),(.1,1.4),(.6,1.3),(1.05,1.0),(1.35,.55),(1.48,.0)],c,(0,1,0),(.6,.38,.12),(.3,1,0,0),k=22);T.lathe([(-.42,1.4),(-.36,1.78),(-.3,1.8),(-.24,1.4)],c+[0,.05,-.18],(0,1,-.22),(.6,.38,.12),(.3,1,0,0),k=22)
        for s in(-1,1):T.shell_=None;P=np.array([[1.28*s,c[1]-.2,c[2]+.35],[1.22*s,c[1]-.8,c[2]+.62],[1.0*s,c[1]-1.35,c[2]+.8]]);T.tube(P,[.34,.4,.16],(.6,.38,.12),(.3,1,0,0),k=8,flat=.22)
        for i_ in range(26):a=-1.25+2.6*i_/25;d=np.array([0,np.cos(a),-np.sin(a)]);p=c+[0,.1,0]+d*1.42;T.tube([p,p+d*.38,p+d*.72+[0,0,-.08]],[.15,.19,.1],np.array((.5,.02,.015))*(.7+.5*((i_*7)%5)/5),(.85,0,.2,0),k=6,flat=.8)
    if kind=='phryg':
        T.lathe([(-.4,1.38),(.1,1.42),(.7,1.28),(1.2,.95),(1.6,.55),(1.75,.0)],c,(0,1,-.05),(.62,.42,.13),(.28,1,0,0),k=22);T.lathe([(-.45,1.36),(-.42,1.58),(-.36,1.58),(-.33,1.38)],c,(0,1,0),(.62,.42,.13),(.28,1,0,0),k=22);T.tube([c+[0,1.5,-.1],c+[0,1.95,.15],c+[0,2.0,.55]],[.5,.38,.18],(.62,.42,.13),(.28,1,0,0),k=10)
        for s in(-1,1):T.tube([[1.3*s,c[1]-.2,c[2]+.4],[1.24*s,c[1]-.8,c[2]+.66],[1.0*s,c[1]-1.4,c[2]+.85]],[.36,.42,.16],(.62,.42,.13),(.28,1,0,0),k=8,flat=.2);T.tufts([[.18*s,c[1]+1.5,c[2]-.1]]*8,[[.3*s,.8,-.3]]*8,1.6,.12,(.6,.55,.48),np.eye(27)[[4]*8],.5,droop=1.2,back=(0,-.2,-1))
    if kind=='fedora':
        T.lathe([(-.02,1.3),(-.02,2.15),(.06,2.15),(.08,1.3),(.5,1.28),(1.0,1.12),(1.12,.8),(.95,0)],c+[0,.42,.1],(0,1,.06),(.02,.021,.026),(.9,0,0,0),k=24);T.lathe([(.08,1.32),(.34,1.31)],c+[0,.42,.1],(0,1,.06),(.004,.004,.005),(.5,0,0,0),k=24)
        for s in(-1,1):T.box((.4*s,e[1]-.02,e[2]+.42),(.56,.36,.1),(.006,.006,.008),(.08,.3,0,0));T.tube([[.66*s,e[1]+.05,e[2]+.38],[1.12*s,e[1]+.05,e[2]-.7]],.04,(.01,.01,.012),k=5)
        T.box((0,e[1]+.05,e[2]+.45),(.3,.06,.08),(.006,.006,.008))
    if kind=='pot':
        T.lathe([(-.3,1.4),(.3,1.42),(.85,1.22),(1.25,.8),(1.42,.2),(1.44,0)],c,(0,1,0),STEEL,ST,k=22);T.lathe([(-.34,1.42),(-.3,1.7),(-.25,1.7),(-.22,1.42)],c,(0,1,0),STEEL,ST,k=22)
        for q in range(4):T.tube([[-1.0+.0*q,c[1]-.35-.3*q,c[2]-1.05-.1*q],[0,c[1]-.35-.3*q,c[2]-1.52-.1*q],[1.0,c[1]-.35-.3*q,c[2]-1.05-.1*q]],.2,STEEL,ST,k=6,flat=.5)
        for x in(-.35,0,.35):T.tube([[x,c[1]+.4,c[2]+1.45],[x,c[1]-1.1,c[2]+1.5]],.035,STEEL,ST,k=5)
        T.tube([[-1.3,c[1]-.2,c[2]+.4],[-1.1,c[1]-1.0,c[2]+.6]],[.3,.2],STEEL,ST,flat=.3);T.tube([[1.3,c[1]-.2,c[2]+.4],[1.1,c[1]-1.0,c[2]+.6]],[.3,.2],STEEL,ST,flat=.3)
    return [(p[0],p[2],p[1],dict(c=p[3],ao=p[4],m=p[5],W=np.eye(27)[np.full(len(p[0]),4)])) for p in T.P]
def agents():
    """men in dark coats and hats who march in step"""
    h,p=person('c_s1',tint=lambda P,c,W:np.where((c.max(1)>.45)[:,None],c,c*.0+np.array((.022,.023,.028))*(1+1.2*c.mean(1)[:,None])));fig=Fig(27);put(fig,p);put(fig,helmet(fig,'c_s1',4,'fedora'));fig.save(OUT+'agent.sup',frames('legion'))
def soldiers():
    red=(.42,.03,.025)
    h,p=person('caes');fig=Fig(27);put(fig,p);put(fig,helmet(fig,'caes',4,'galea'));fig.save(OUT+'legion.sup',frames('legion'))
    h,p=person('alex',drop=(20,));fig=Fig(27);put(fig,p);put(fig,helmet(fig,'alex',4,'phryg'));T=Fig(27)
    T.tube([[0,-7,0],[0,16,0]],.14,(.3,.17,.07),(.55,0,0,0),bone=20,k=7);T.lathe([(16,.12),(16.3,.34),(17.8,.0)],(0,0,0),(0,1,0),STEEL,ST,bone=20,k=6);T.lathe([(-8,0),(-7.6,.2),(-6.9,.14)],(0,0,0),(0,1,0),GOLD,G,bone=20,k=6);fig.P+=T.P;fr=frames('phalanx')
    # both hands on a level pike
    for q in fr:
        g=ap(q[20],(0,0,0));q[20]=M(rz(-np.pi/2+.03),g,(0,0,0))
    J=h['j'];sh=(J['uaL'][0]*.72,J['uaL'][1]-1.7,2.0);n=len(fig.P);S=Fig(27);S.lathe([(.35,0),(.3,1.2),(.1,2.35),(-.05,2.6),(-.12,2.55),(.0,2.2),(.2,1.0),(.24,0)],(0,0,0),(0,0,1),GOLD,G,k=26)
    for a in range(16):t=a/16*2*np.pi;S.tube([[.55*np.cos(t),.55*np.sin(t),.36],[1.7*np.cos(t),1.7*np.sin(t),.27]],[.14,.02],(.3,.02,.15) if a%2 else (.7,.5,.2),(.4,.5,0,0),k=5,flat=.3)
    for q in S.P:
        v,nn=q[0]@ry(.0).T,q[1];W=np.zeros((len(v),27));W[:,9]=1;c=np.array(J['faL'],float)+[0,-.0,.75];fig.add(v+c,q[2],nn,q[3],q[4],q[5],W)
    fig.save(OUT+'phalanx.sup',fr)
    h,p=person('aman');fig=Fig(27);put(fig,p);J=h['j'];S=Fig(27);S.tube(np.array([[0,3.1,0],[0,0,0],[0,-3.1,0]]),[.1,1.55,.1],(.45,.3,.17),(.8,0,0,0),k=16,flat=.12)
    t=np.linspace(-1,1,15);S.P.clear();Y=3.2*t;X=1.45*(1-abs(t)**2.4)+.02
    vs=[];fs_=[];cs=[]
    for i in range(15):
        for j in range(9):u=j/4-1;vs.append([X[i]*u,Y[i],.35*(1-u*u)]);cs.append((.6,.5,.36) if (i//2+j//2)%2 else (.12,.055,.03))
    for i in range(14):
        for j in range(8):a=i*9+j;fs_+=[[a,a+1,a+10],[a,a+10,a+9],[a+10,a+1,a],[a+9,a+10,a]]
    S.add(vs,fs_,np.tile([0,0,1.],(len(vs),1)),np.array(cs),None,(.85,0,0,0));S.tube([[0,3.9,.4],[0,-3.9,.4]],.09,(.2,.1,.04),k=6)
    for q in S.P:W=np.zeros((len(q[0]),27));W[:,9]=1;fig.add(q[0]+np.array(J['faL'],float)+[0,-.2,.8],q[2],q[1],q[3],q[4],q[5],W)
    fig.save(OUT+'guard.sup',frames('guard'))
bay=coat((.2,.075,.028),(.018,.013,.011),(.035,.022,.018))
def saber(fig,at,d,bone,L=.95):
    at=np.array(at,float);d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(0,1,8);c=np.cross(d,[0,0,1.]);P=at+d*(t*L)[:,None]+c*(.09*t**2)[:,None];fig.tube(P,.024*(1-t**5)+.002,STEEL,(.18,1,0,0),bone=bone,k=6,flat=.25);fig.lathe([(-.02,0),(-.02,.06),(.02,.06),(.02,0)],at,d,GOLD,G,bone=bone,k=10)
def cavalry():
    def ex(f,b):
        tack(f,b,(.12,.035,.02),(.45,.3,.12));fr=still('crom','crom',(.0,.76,0),yaw=.45,spread=30);h,p=person('crom',cap=(.09,.04,.02),drop=(20,));put(f,p,bone=0,fr=fr,scale=1/9.2);put(f,helmet(f,'crom',4,'pot'),bone=0,fr=fr,scale=1/9.2);g=ap(fr[0][20],(0,0,0))/9.2;saber(f,g,(.62,.8,.05),0)
        for s in(-1,1):f.tube([[.1,1.38,.36*s],[.12,1.0,.45*s],[.13,.78,.45*s]],.012,LEA,k=5)
    fig,b,fr=make_horse('horse',bay,(.016,.012,.01),ex);return fig.save(OUT+'horse.sup',fr,9.2)
def stallion():
    fig,b,fr=make_horse('stallion',coat((.36,.34,.33),(.1,.095,.09),(.13,.11,.105),(.5,.48,.46)),(.55,.52,.48),None,neck=(-.28,.2));hair(fig,(.5,.47,.43),n=70,L=.42);return fig.save(OUT+'stallion.sup',fr,9.2)
def metal(fig):
    for q in fig.P:
        k=noise(q[0],8.);d=np.clip((.75-q[4])*1.6+k*.35-.1,0,1)[:,None];q[3][:]=np.array((.3,.15,.055))*(1-d)+np.array((.1,.24,.18))*d;q[5][:,0]=.33+.35*d[:,0];q[5][:,1]=1-.75*d[:,0];q[5][:,2]=0
def bronze():
    def ex(f,b):
        fr=still('jeff','jeff',(-.02,.76,0),yaw=.45,spread=30);h,p=person('jeff',cap=(.2,.1,.05),drop=(17,18));put(f,p,bone=0,fr=fr,scale=1/9.2);f.shell(b,lambda v:np.minimum(.34-abs(v[:,0]+.02),v[:,1]-1.1),.03,(.3,.15,.05))
        h_=people.raw('jeff')[0];c=ap(fr[0][4],(0,h_['e'][1]+.75,h_['e'][2]-1.1))/9.2
        for i in range(18):a=i/18*2*np.pi;f.tube([c+np.array([np.cos(a)*.145,0,np.sin(a)*.13]),c+np.array([np.cos(a+.3)*.17,.06,np.sin(a+.3)*.155])],[.018,.004],(.3,.15,.05),k=5,flat=.5)
        # cloak in the wind
        n,m=12,9;v=[];fc=[]
        for i in range(n):
            for j in range(m):t=i/(n-1);u=j/(m-1)-.5;v.append([-.12-.95*t,2.05-.75*t+.09*np.sin(t*7+u*4),u*(.45+.75*t)+.05*np.sin(t*9)])
        for i in range(n-1):
            for j in range(m-1):a=i*m+j;fc+=[[a,a+1,a+m+1],[a,a+m+1,a+m],[a+m+1,a+1,a],[a+m,a+m+1,a]]
        f.add(v,fc)
    fig,b,fr=make_horse('bronze',bay,(.2,.1,.05),ex,neck=(-.05,.12),pitch=.12);metal(fig);return fig.save(OUT+'bronze.sup',fr,11.5)
def wheel(fig,c,r,bone,col,metal_=GOLD,sp=8,w=.05):
    g=np.linspace(0,2*np.pi,33)[:-1];c=np.array(c,float);fig.tube(np.stack([np.cos(g)*r,np.sin(g)*r,0*g],1)+c,w*.62,col,(.6,0,0,0),bone=bone,k=8,closed=True);fig.tube(np.stack([np.cos(g)*(r+w*.5),np.sin(g)*(r+w*.5),0*g],1)+c,w*.45,STEEL if metal_!=GOLD else (.3,.2,.08),(.4,1,0,0),bone=bone,k=6,closed=True,flat=1.4)
    for i in range(sp):a=i/sp*2*np.pi;fig.tube([c,c+np.array([np.cos(a),np.sin(a),0])*r],[w*.5,w*.36],col,(.6,0,0,0),bone=bone,k=6)
    fig.lathe([(-.12,0),(-.12,w*1.0),(-.05,w*1.5),(.05,w*1.5),(.12,w*1.0),(.15,0)],c,(0,0,1),metal_,G,bone=bone,k=14)
def chariot(egypt):
    """two horses side by side, the car on joint 48, wheels 49 50"""
    NB=51;fig=Fig(NB);A=gallop(horse.J,off=(0,.14,.36,.52));B_=np.roll(gallop(horse.J,bob=.045),5,axis=0);dx=1.75;frs=[]
    for i,(z,Fr) in enumerate(((-.62,A),(.62,B_))):
        t=Fig(24);b=body(t,horse.build(),8000,coat((.3,.28,.27),(.12,.11,.1),(.12,.1,.095),(.4,.38,.36)) if egypt else (coat((.11,.045,.02),(.015,.012,.01),(.03,.02,.015)) if i else bay));hair(t,(.02,.016,.014) if not egypt else (.35,.32,.28),n=70)
        if egypt:
            t.shell(b,lambda v:np.minimum(.42-abs(v[:,0]+.02),v[:,1]-1.02),.02,GOLD,G);t.shell(b,lambda v:np.minimum(.4-abs(v[:,0]+.02),v[:,1]-1.05),.03,lambda v:np.where((((v[:,1]*8)%1<.5)&((v[:,0]*8)%1<2))[:,None],(.03,.1,.35),np.where((((v[:,1]*8)%1)<.75)[:,None],(.6,.5,.35),(.4,.04,.03))),(.85,0,0,0),fine=.045)
            for q in range(9):t.tube([[1.02,2.0,(q-4)*.012],[1.0+.0*q,2.22,(q-4)*.03],[.94-abs(q-4)*.02,2.42-abs(q-4)*.03,(q-4)*.055]],[.012,.03,.008],[(.4,.03,.03),(.03,.12,.4),(.65,.5,.3)][q%3],(.8,0,.5,0),bone=4,k=5,flat=.4)
        tack(t,b,saddle=False,rein=False,leather=GOLD if egypt else LEA);t.shell(b,lambda v:.045-abs(v[:,0]-.27+(v[:,1]-1.3)*.1),.03,GOLD if egypt else LEA,G if egypt else(.45,0,0,0))
        for p in t.P:W=np.zeros((len(p[0]),NB));W[:,i*24:i*24+24]=p[6];fig.add(p[0]+[dx,0,z],p[2],p[1],p[3],p[4],p[5],W)
        g=Fr.copy();g[...,3]+=np.array([dx,0,z])-np.einsum('fbij,j->fbi',g[...,:3],np.array([dx,0,z]));frs.append(g)
    cb=48;col=GOLD if egypt else WOOD;cm=G if egypt else(.6,0,0,0);R0=.52 if egypt else .5
    fig.tube([[-.5,.56,0],[.4,.6,0],[1.3,.95,0],[2.0,1.42,0]],.045,WOOD,bone=cb,k=8);fig.tube([[2.0,1.45,-.95],[2.02,1.58,-.62],[2.0,1.46,-.3],[2.0,1.46,.3],[2.02,1.58,.62],[2.0,1.45,.95]],.04,col,cm,bone=cb,k=8);fig.box((-.62,.6,0),(1.05,.06,1.1),WOOD,bone=cb);fig.tube([[-.62,.52,-.85],[-.62,.52,.85]],.05,(.12,.06,.03),bone=cb,k=8)
    for q in range(9):fig.box((-1.1+q*.12,.635,0),(.1,.02,1.06),np.array(WOOD)*(.8+.5*((q*5)%4)/4),bone=cb)
    if egypt:
        n,m=25,7;v=[];f=[];c=[]
        for i in range(n):
            a=(i/(n-1)-.5)*np.pi*1.15
            for j in range(m):h=j/(m-1);top=.95-.45*max(0,abs(a)-.9)/.9;v.append([-.65+.62*np.cos(a),.62+top*h,.56*np.sin(a)*1.02]);c.append(GOLD if j in(0,5,6) or i%6==0 else ((.03,.12,.35) if (i//2+j)%2 else (.45,.04,.03)))
        for i in range(n-1):
            for j in range(m-1):a=i*m+j;f+=[[a,a+m,a+m+1],[a,a+m+1,a+1],[a+m+1,a+m,a],[a+1,a+m+1,a]]
        fig.add(v,f,None,np.array(c),None,(.35,.8,0,0),bone=cb);fig.P[-1][1][:]=(np.array(v)-[-.65,.9,0])*[1,0,1];fig.P[-1][1][:]/=np.linalg.norm(fig.P[-1][1],axis=1)[:,None]
        P=np.array(v).reshape(n,m,3)[:,-1];fig.tube(P,.03,GOLD,G,bone=cb,k=7);fig.tube([[-.4,.8,.62],[-.75,1.6,.66]],[.1,.13],(.4,.04,.03),(.6,0,0,0),bone=cb,k=10)
        for q in range(5):fig.tube([[-.73-.01*q,1.55,.62+.02*q],[-.86-.02*q,1.95,.64+.02*q]],.012,(.5,.35,.15),bone=cb,k=4)
    else:
        for s in(-1,1):
            for a in range(2):g=np.linspace(0,np.pi,13);fig.tube(np.stack([-.85+a*.5+.24*np.cos(g),.62+.55*np.sin(g),0*g+.55*s],1),.032,WOOD,bone=cb,k=7)
            for y in np.linspace(.68,1.02,7):
                for q in range(12):x0=-1.07+q*.08;fig.tube([[x0,y,.55*s+.012*(-1)**q],[x0+.08,y,.55*s-.012*(-1)**q]],.022,(.33,.2,.09),bone=cb,k=4,cap=False) if abs(((x0+1.09)%.5)-.25)<.2 else None
            fig.lathe([(0,.0),(.0,.3),(.03,.29),(.07,.1),(.1,.05),(.12,0)],(-.6,.95,.6*s),(0,0,s),(.05,.12,.3) if s>0 else (.35,.05,.03),(.6,0,0,0),bone=cb,k=20);fig.lathe([(0,.3),(.02,.32),(.04,.3)],(-.6,.95,.6*s),(0,0,s),GOLD,G,bone=cb,k=20)
    for s in(-1,1):wheel(fig,(-.62,R0,.78*s),R0-.05,cb+(1 if s<0 else 2),(.45,.3,.1) if egypt else WOOD,GOLD,6 if egypt else 10)
    if egypt:
        fr=still('rame','rame',(-.68,.64,0),yaw=.2);h,p=person('rame',drop=(20,));put(fig,p,bone=cb,fr=fr,scale=1/9.2);hd=ap(fr[0][10],h['j']['haL'])/9.2;t=np.linspace(-1,1,13);fig.tube(np.stack([hd[0]+.2-.34*t**2,hd[1]+.72*t,hd[2]+0*t],1),.022*(1.2-abs(t)),GOLD,G,bone=cb,k=6);rh=ap(fr[0][7],h['j']['haR'])/9.2;tip=np.array([hd[0]-.14,hd[1],hd[2]])
        for s in(-1,1):fig.tube([tip+[0,.72*s,0],rh],.005,(.6,.55,.45),bone=cb,k=3)
        fig.tube([rh,hd+[.42,0,0]],.011,(.4,.25,.1),bone=cb,k=5);fig.lathe([(0,.03),(.1,0)],hd+[.42,0,0],(1,0,0),GOLD,G,bone=cb,k=6)
    else:
        fr=still('drive','spar',(-.52,.64,-.18),yaw=.2);h,p=person('spar',cap=(.3,.09,.03),drop=(20,21));put(fig,p,bone=cb,fr=fr,scale=1/9.2,tint=lambda c,q:c)
        hd=ap(fr[0][10],h['j']['haL'])/9.2
        for z in(-.62,.62):fig.tube([hd,[.6,1.55,z*.6],[1.9,1.6,z],[dx+1.25,1.5,z*.95]],.008,LEA,bone=cb,k=4)
        # a tall banner
        fig.tube([[-1.05,.64,.35],[-1.15,3.1,.35]],.022,WOOD,bone=cb,k=6);n,m=31,21;v=[];f=[];c=[]
        for i in range(n):
            for j in range(m):t=i/(n-1);u=j/(m-1);v.append([-1.15-.95*t,3.0-.6*u-.1*t,.35+.09*np.sin(t*7)]);r=np.hypot((t-.45)*.95,(u-.5)*.6);c.append(GOLD if .13<r<.19 else (.04,.09,.28))
        for i in range(n-1):
            for j in range(m-1):a=i*m+j;f+=[[a,a+1,a+m+1],[a,a+m+1,a+m],[a+m+1,a+1,a],[a+m,a+m+1,a]]
        q=fig.add(v,f,np.tile([0,0,1.],(len(v),1)),np.array(c),None,(.85,0,0,0),bone=cb);q[5][:,2]=np.repeat(np.linspace(0,1,n),m)
    N=len(A);out=np.zeros((N,NB,3,4))
    for k in range(N):
        out[k,:24]=frs[0][k];out[k,24:48]=frs[1][k];u=k/N*2*np.pi;c=np.array([-.62,R0,0]);out[k,cb]=M(rz(.03*np.sin(2*u)),c+[0,.025*np.sin(2*u+1),0],c)
        for i in(1,2):out[k,cb+i]=mul(out[k,cb],M(rz(-u*(1. if 1 else 0)),c,c))
    return fig.save(OUT+('chariote' if egypt else 'chariot')+'.sup',out,9.2)
if __name__=='__main__':
    sheet.w,sheet.h,sheet.cx=34,25.5,0
    w=sys.argv[1:] or ['s','h','st','b','c','ce','ca','m','e']
    if 's' in w:soldiers()
    if 'ag' in w:agents()
    T=[]
    if 'h' in w:sheet('/tmp/q0.png',cavalry(),(0,5,10));T.append(0)
    if 'st' in w:sheet('/tmp/q1.png',stallion(),(0,5,10));T.append(1)
    if 'b' in w:sheet('/tmp/q2.png',bronze(),(0,5,10),yaw=15);T.append(2)
    sheet.w,sheet.h,sheet.cx=48,36,5
    if 'c' in w:sheet('/tmp/q3.png',chariot(0),(0,5,10),yaw=12);T.append(3)
    if 'ce' in w:sheet('/tmp/q4.png',chariot(1),(0,5,10),yaw=12);T.append(4)
    sheet.w,sheet.h,sheet.cx=34,25.5,1
    if 'ca' in w:f,r=wild.make_camel();sheet('/tmp/q5.png',f.save(OUT+'camel.sup',r,8.4),(0,5,10));T.append(5)
    if 'm' in w:f,r=wild.make_moose();sheet('/tmp/q6.png',f.save(OUT+'moose.sup',r,8.6),(0,5,10),yaw=20);T.append(6)
    if 'e' in w:
        fa=still('amans','aman',(0,0,0),yaw=.2,k=1.);fm=still('mahout','mans',(0,-7.6,0),yaw=.5,spread=34,k=1.);f,r=wild.make_eleph((*person('aman',drop=(20,)),fa),None);sheet('/tmp/q7.png',f.save(OUT+'elephant.sup',r,6.4),(0,5,10),yaw=15);T.append(7)
    import subprocess;subprocess.run(['convert']+[f'/tmp/q{i}.png' for i in T]+['-append','/tmp/q.png'])
