"""ships, trains, the tank, planes, gears and growing things"""
import sys;from beasts import *;from people import person,put;from cast import still,GOLD,G,STEEL,ST,WOOD,wheel
from sculpt import Clay
R0=np.random.default_rng(9);IRON=(.045,.047,.052);IR=(.45,.8,0,0)
def grid(fig,P,rgb,mat=(.8,0,0,0),bone=0,two=True,sway=None):
    """a sheet through a grid of points"""
    P=np.asarray(P,float);n,m=P.shape[:2];f=[]
    for i in range(n-1):
        for j in range(m-1):
            a=i*m+j;f+=[[a,a+1,a+m+1],[a,a+m+1,a+m]]
    v=P.reshape(-1,3);f=np.array(f);nn=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(nn,f[:,i],c) for i in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    q=fig.add(v,f,nn,rgb,None,mat,None,bone)
    if sway is not None:q[5][:,2]=np.asarray(sway).ravel()
    if two:
        q=fig.add(v-nn*.004,f[:,::-1],-nn,rgb,None,mat,None,bone)
        if sway is not None:q[5][:,2]=np.asarray(sway).ravel()
def hull(fig,L,beam,deck,keel,prow,stern,col,planks=16,stripe=None,nx=30,bone=0,top=None):
    """planked hull. deck(t): height of the rail, t from stern 0 to bow 1"""
    for s in(-1,1):
        for k in range(planks):
            u0,u1=k/planks,(k+1)/planks;P=[];cc=np.array(col)*(.72+.5*R0.random())
            if stripe and stripe(k/planks) is not None:cc=np.array(stripe(k/planks))
            for i in range(nx+1):
                t=i/nx;b=beam*np.clip(1-abs(2*t-.86)**3.2/ (1.5 if t>.43 else .9),0,1)**.55;h=deck(t);x0=-L/2+L*t;row=[]
                for u,o in((u0,.0),(u0+.0,.012),(u1,.012),(u1,.0)):
                    w=np.sin(min(1,u*1.25)*np.pi/2)**.62*(1-.13*max(0,u-.6)/.4);y=keel+(h-keel)*u;x=x0+(prow*u**1.4*max(0,t-.8)/.2 if t>.8 else 0)-(stern*u*max(0,.12-t)/.12);row.append([x,y,s*(b*w+o)])
                P.append(row)
            P=np.array(P);grid(fig,P if s<0 else P[:,::-1],cc*(1 if stripe is None or stripe(k/planks) is None else 1),(.75,0,0,0),bone,two=k>planks*.7)
def flag(fig,p,w,h,paint,bone=0,n=25,m=17,amp=.1,d=-1):
    P=np.array([[[p[0]+d*w*i/(n-1),p[1]-h*j/(m-1)-.06*w*(i/(n-1))**2,p[2]+amp*np.sin(i/(n-1)*7+j*.05)*min(1,i/6)] for j in range(m)] for i in range(n)]);c=np.array([[paint(i/(n-1),j/(m-1)) for j in range(m)] for i in range(n)]).reshape(-1,3);grid(fig,P,c,(.9,0,0,0),bone,sway=np.repeat(np.linspace(0,1,n),m))
def skull(u,v):
    x,y=(u-.5)*1.5,(v-.5);h=np.hypot(x,(y+.1)*1.15)<.17;j=abs(x)<.085 and .0<y<.13;e=np.hypot(abs(x)-.065,y+.09)<.042 or np.hypot(x,(y+.02)*.8)<.02;b=abs(abs(x)*.55-(y-.02))<.028 and abs(x)<.36 and y>-.15 and not h;b2=abs(abs(x)*.45+(y-.32))<.027 and abs(x)<.34
    return (.012,.012,.014) if not(h or j or b or b2) or e else (.62,.58,.5)
def sail(fig,x,y,w,h,z0,rgb,bul=.35,bone=0,tear=0,n=13,m=11):
    P=[];sw=[];c=[]
    for i in range(n):
        for j in range(m):
            u=i/(n-1)-.5;t=j/(m-1);b=np.cos(u*np.pi)*np.sin(np.pi*(t*.8+.12));ww=w*(.88+.12*t);P.append([x+bul*b,y-h*t+(.07*h*(4*u*u) if j==m-1 else 0),u*ww]);sw.append(.25*b);c.append(np.array(rgb)*(.75+.35*noise([[u*3,t*3,x]],2.)[0]-.12*(j%5==4)))
    P=np.array(P).reshape(n,m,3);grid(fig,P,np.array(c),(.92,0,0,0),bone,sway=np.array(sw));fig.tube([[x-.02,y+.03,-w*.5],[x-.02,y+.05,0],[x-.02,y+.03,w*.5]],[.028,.045,.028],WOOD,bone=bone,k=6)
def ship(fire=False):
    """a three-masted ship, 12 long. joint 0 rolls"""
    fig=Fig(1);dk=lambda t:1.75+1.25*max(0,.34-t)/.34*(1 if t<.3 else .6)+.75*max(0,t-.78)/.22;col=(.075,.045,.028) if not fire else (.13,.06,.025);yel=(.5,.32,.08)
    hull(fig,11.5,1.35,dk,-.35,1.0,.5,col,18,lambda u:yel if (.60<u<.66 if not fire else(.55<u<.61 or .78<u<.84)) else((.3,.03,.02) if fire and .66<u<.78 else((.02,.018,.016) if u<.3 else None)))
    grid(fig,[[[x,dk((x+5.75)/11.5)-.32,z*1.25] for z in(1,-1)] for x in np.linspace(-5.4,5,18)],np.array(WOOD)*1.2)
    # stern: windows, balcony, lanterns
    fig.box((-6.1,2.2,0),(.5,1.5,2.0),col,bev=.03)
    for y in(1.95,2.45):
        for z in np.linspace(-.72,.72,5):fig.box((-6.37,y,z),(.05,.34,.22),(1.,.55,.15),(.4,0,0,1.));fig.box((-6.39,y,z),(.03,.02,.22),yel);fig.box((-6.39,y,z),(.03,.34,.02),yel)
    for y in(1.68,2.2,2.72,3.0):fig.box((-6.35,y,0),(.12,.07,2.15),yel,(.45,.6,0,0))
    for x in(-5.2,-4.7,-4.2):
        for s in(-1,1):fig.box((x,2.25,s*1.2),(.3,.3,.06),(1.,.5,.13),(.4,0,0,1.));fig.box((x,2.25,s*1.235),(.36,.035,.03),yel)
    for z in(-.7,0,.7):fig.tube([[-6.3,3.0,z],[-6.55,3.35,z]],.025,IRON,IR,k=5);fig.lathe([(-.16,.05),(-.1,.13),(.1,.13),(.16,.05),(.24,0)],(-6.55,3.5,z),(0,1,0),(1.,.6,.2),(.3,0,0,1.),k=8)
    # guns and ports
    for x in np.linspace(-3.6,3.4,8):
        for s in(-1,1):t=(x+5.75)/11.5;b=1.35*np.clip(1-abs(2*t-.86)**3.2/(1.5 if t>.43 else .9),0,1)**.55;fig.box((x,.98,s*(b+.0)),(.36,.36,.08),(.015,.012,.01));fig.box((x,1.3,s*(b+.16)),(.38,.04,.34),(.3,.03,.02) if not fire else col,R=rx(s*.35));fig.lathe([(-.3,.09),(.28,.075),(.3,.1),(.36,.1),(.36,.05),(.1,.045)],(x,.98,s*(b+.1)),(0,.03,s),IRON,IR,k=12)
    # rails, figurehead, bowsprit
    for s in(-1,1):fig.tube([[-5.75+11.5*t+(1.0*max(0,t-.8)/.2),dk(t)+.05,s*1.35*np.clip(1-abs(2*t-.86)**3.2/(1.5 if t>.43 else .9),0,1)**.55*.88] for t in np.linspace(0,.995,26)],.05,yel if fire else WOOD,k=6)
    fig.tube([[5.3,2.1,0],[8.3,3.6,0]],[.13,.05],WOOD,k=8);fig.tube([[6.4,1.6,0],[6.9,1.95,0],[7.05,2.4,0]],[.16,.13,.05],GOLD if not fire else (.6,.4,.1),G,k=8)
    sc=(.17,.16,.14) if not fire else (.42,.34,.24)
    for x,h,w in((3.1,8.2,3.3),(-.2,9.6,3.9),(-3.3,7.6,2.8)):
        y0=dk((x+5.75)/11.5)-.3;fig.tube([[x,y0,0],[x,y0+h*.55,0],[x,y0+h,0]],[.13,.1,.04],WOOD,k=8);fig.lathe([(-.08,.12),(0,.34),(.05,.36),(.2,.34),(.2,.3)],(x,y0+h*.5,0),(0,1,0),WOOD,k=14)
        sail(fig,x+.1,y0+h*.48,w,h*.36,0,sc,.5);sail(fig,x+.08,y0+h*.78,w*.78,h*.26,0,sc,.38);sail(fig,x+.06,y0+h*.96,w*.52,h*.15,0,sc,.22)
        for s in(-1,1):
            top=np.array([x,y0+h*.5,.14*s]);ft=[np.array([x+q,y0+.35,1.28*s]) for q in(-.5,-.25,0,.25,.5)]
            for a in ft:fig.tube([a,top+[0,0,.12*s]],.012,(.05,.04,.03),k=3,cap=False)
            for r in np.linspace(.08,.9,11):fig.tube([ft[0]+(top-ft[0])*r,ft[-1]+(top-ft[-1])*r],.008,(.05,.04,.03),k=3,cap=False)
        fig.tube([[x,y0+h*.95,0],[x+3.0,y0+h*.35 if x<3 else 3.4,0]],.01,(.05,.04,.03),k=3,cap=False)
    for a,b_,c in(((8.0,3.45,0),(3.3,8.6,0),(3.9,3.3,0)),((6.9,2.95,0),(3.3,7.0,0),(4.0,2.9,0))):
        P=[[np.array(a)*(1-u)*(1-t)+np.array(b_)*u*(1-t*0)+np.array(c)*(1-u)*t+[0,0,.35*np.sin(np.pi*u)*np.sin(np.pi*t)] for t in np.linspace(0,1,7)] for u in np.linspace(0,.96,9)];grid(fig,P,np.array(sc)*.95,(.92,0,0,0),sway=.2*np.ones(63))
    if not fire:flag(fig,(-.2,11.6,0),1.9,1.2,skull,amp=.16)
    else:flag(fig,(-.2,11.6,0),1.6,1.0,lambda u,v:(.5,.03,.03) if abs(u-.5)<.09 or abs(v-.5)<.13 else (.7,.66,.58),amp=.14)
    N=8;fr=[[M(rz(.035*np.sin(k/N*2*np.pi)),(0,.16*np.sin(k/N*2*np.pi-1),0),(0,0,0))] for k in range(N)];return fig,fr
def boat():
    """black Durham boat in river ice: Washington standing, men at the oars. joints: hull, oars 1-4"""
    fig=Fig(5);dk=lambda t:.95+.35*max(0,t-.72)/.28+.18*max(0,.2-t)/.2;hull(fig,6.6,.82,dk,-.1,.55,.2,(.05,.043,.04),9,None,24);col=(.2,.13,.08);K=1/9.2
    grid(fig,[[[x,.35,z*.68] for z in(1,-1)] for x in np.linspace(-2.9,2.6,8)],col)
    for s in(-1,1):fig.tube([[-3.3+6.6*t+(.55*max(0,t-.8)/.2),dk(t)+.03,s*.82*np.clip(1-abs(2*t-.86)**3.2/(1.5 if t>.43 else .9),0,1)**.55*.9] for t in np.linspace(0,.995,20)],.04,(.35,.24,.14),k=6)
    for x in(-1.9,-.85,.2,2.0):fig.box((x,.78,0),(.26,.05,1.4),col)
    fw=still('wash','wash',(1.35,.42,0),yaw=.35,k=K);put(fig,person('wash',cap=(.6,.58,.54))[1],bone=0,fr=fw,scale=K)
    _,p=person('gran',2200,4200,cap=(.12,.06,.03),drop=(20,));red=(.32,.05,.04);cols=[(.16,.13,.09),(.3,.06,.05),(.05,.09,.2),(.2,.17,.1)]
    for i,(x,s,w) in enumerate(((-1.95,-1,'row1'),(-1.6,1,'row2'),(-.75,-1,'row2'),(-.35,1,'row1'))):
        f=still(w,'gran',(x,-.03,.33*s),yaw=.35,k=K);c=np.array(cols[i]);put(fig,p,bone=0,fr=f,scale=K,tint=lambda q,v,c=c:np.where((q.max(1)<.06)[:,None],c*(.6+6*q.max(1)[:,None]),q));h=ap(f[0][7 if s<0 else 10],(0,0,0));
        P=np.array([[x+.35,1.12,.2*s],[x+.3,1.0,.85*s],[x-.35,.0,2.1*s]]);fig.tube(P,.026,(.45,.3,.16),bone=i+1,k=6);d=(P[2]-P[1])/np.linalg.norm(P[2]-P[1]);fig.tube([P[2],P[2]+d*.25,P[2]+d*.6],[.03,.09,.08],(.45,.3,.16),bone=i+1,k=6,flat=.25)
    f=still('drive','gran',(.55,.4,.12),yaw=.35,k=K);put(fig,p,bone=0,fr=f,scale=K);fig.tube([[.95,.5,.05],[.55,3.6,.1]],.025,(.4,.26,.13),k=6)
    def stars(u,v):
        if u<.42 and v<.54:
            a=np.arctan2(v-.27,(u-.21)*1.5);r=np.hypot(v-.27,(u-.21)*1.5);return (.8,.78,.72) if abs(r-.17)<.03 and (a*13/6.283)%1<.5 else (.02,.035,.12)
        return (.45,.025,.03) if int(v*13)%2==0 else (.75,.72,.66)
    flag(fig,(.56,3.55,.1),1.75,1.05,stars,n=40,m=40,amp=.13)
    # broken ice round the bow
    for i in range(16):
        x,z=R0.uniform(-3.4,4.2),R0.choice([-1,1])*R0.uniform(1.0,2.0);r=R0.uniform(.25,.6);a=np.sort(R0.uniform(0,6.28,6));t=np.stack([x+r*np.cos(a),0*a,z+r*.7*np.sin(a)],1);n=6;v=np.r_[t+[0,.1,0],t-[0,.12,0]];f=[[0,k+1,k] for k in range(1,5)]+[q for k in range(6) for q in([k,(k+1)%6,k+6],[(k+1)%6,(k+1)%6+6,k+6])];fig.add(v+[0,.08,0],f+[x_[::-1] for x_ in f],None,(.6,.72,.8),None,(.15,0,0,0))
    N=16;fr=[]
    for k in range(N):
        w=k/N*2*np.pi;b=M(rz(.05*np.sin(w))@rx(.03*np.sin(w+1)),(0,.1+.1*np.sin(w-1),0),(0,0,0));B=[b]
        for i,(x,s) in enumerate(((-1.95,-1),(-1.6,1),(-.75,-1),(-.35,1))):p=np.array([x+.3,1.0,.85*s]);B.append(mul(b,M(ry(-s*.42*np.sin(2*w))@rx(-s*(.16*np.cos(2*w)-.02)),p,p)))
        fr.append(B)
    return fig,fr
def loco(kind='west'):
    """steam engine, tender and one car. joints: 0 body 1 big wheels 2 small wheels 3 side rod 4 tender 5 car. wheels turn round their own axles through copies"""
    AX=[(1.05,.86,.84),(-1.0,.86,.84)];SM=[(3.25,.42,.4),(4.35,.42,.4)];TN=[(-4.1,.42,.4),(-5.0,.42,.4),(-6.2,.42,.4),(-7.1,.42,.4)];CR=[(-9.0,.42,.4),(-9.9,.42,.4),(-13.3,.42,.4),(-14.2,.42,.4)]
    W=AX+SM+TN+CR;nb=4+len(W);fig=Fig(nb);it=kind=='late';BODY=(.028,.03,.034) if not it else (.03,.085,.05);RED=(.42,.035,.025);BR=(.72,.46,.12);B=(.25,1,0,0);GR=(.03,.12,.08) if not it else (.28,.03,.025)
    fig.lathe([(-1.7,0),(-1.7,.86),(-.4,.86),(.0,.74),(3.55,.74),(3.55,.8),(4.35,.8),(4.35,.0)],(.35,2.05,0),(1,0,0),BODY,(.3,.55,0,0),k=30)
    for x in(-1.0,.15,1.0,1.85,2.7,3.6):fig.lathe([(-.035,.752),(-.035,.785),(.035,.785),(.035,.752)] if x>0 else [(-.035,.87),(-.035,.895),(.035,.895),(.035,.87)],(x+.35,2.05,0),(1,0,0),BR,B,k=30)
    fig.lathe([(0,.62),(.05,.62),(.09,.5),(.11,0)],(4.7,2.05,0),(1,0,0),BODY,(.35,.6,0,0),k=26);fig.lathe([(.1,.0),(.1,.09),(.16,.07),(.2,0)],(4.7,2.05,0),(1,0,0),BR,B,k=12);fig.box((4.78,2.28,.0),(.04,.05,.9),BR,B)
    # chimney, domes, bell, lamp
    fig.lathe([(0,.3),(.15,.2),(.55,.19),(.95,.52),(1.12,.52),(1.3,.32),(1.3,.22),(1.0,.2)] if not it else [(0,.3),(.1,.22),(.55,.22),(.62,.28),(.7,.28),(.7,.18),(.3,.17)],(4.05,2.75,0),(0,1,0),BODY,(.4,.6,0,0),k=24)
    for x,h in((2.6,.5),(1.35,.62)):fig.lathe([(-.1,.36),(.1,.3),(h*.6,.28),(h*.9,.2),(h,.0)],(x,2.72,0),(0,1,0),BR,B,k=22);fig.lathe([(.02,.33),(.05,.36),(.09,.33)],(x,2.72,0),(0,1,0),RED,(.3,.3,0,0),k=22)
    fig.lathe([(0,.17),(.05,.15),(.22,.1),(.28,0)],(3.4,3.02,0),(0,1,0),BR,B,k=16);fig.tube([[3.4,2.75,-.2],[3.4,3.35,-.2],[3.4,3.35,.2],[3.4,2.75,.2]],.03,BR,B,k=6)
    fig.box((4.85,3.05,0),(.46,.56,.5),RED,(.3,.3,0,0),bev=.02);fig.lathe([(.0,.2),(.03,.2),(.03,0)],(5.08,3.05,0),(1,0,0),(1.,.9,.6),(.2,0,0,1.),k=18);fig.lathe([(0,.2),(.02,.25),(.06,.25),(.06,.2)],(5.08,3.05,0),(1,0,0),BR,B,k=18);fig.box((4.85,3.37,0),(.3,.1,.34),BR,B)
    # cab with lit windows
    fig.box((-1.85,2.35,.86),(1.35,1.5,.06),GR,(.35,.1,0,0));fig.box((-1.85,2.35,-.86),(1.35,1.5,.06),GR,(.35,.1,0,0));fig.box((-1.2,2.55,0),(.06,1.1,1.7),GR,(.35,.1,0,0))
    for s in(-1,1):
        for x in(-2.17,-1.55):fig.box((x,2.62,.89*s),(.46,.62,.04),(1.,.6,.2),(.25,0,0,.8));fig.box((x,2.62,.915*s),(.03,.62,.03),(.35,.2,.08));fig.box((x,2.94,.91*s),(.54,.05,.05),BR,B);fig.box((x,2.3,.91*s),(.54,.05,.05),BR,B)
        for y,h_ in((1.72,.05),(2.05,.03)):fig.box((-1.85,y,.9*s),(1.3,h_,.03),BR,B)
    P=[[[x,3.13+.32*np.cos(a),np.sin(a)*1.08] for a in np.linspace(-1.25,1.25,11)] for x in(-2.75,-1.05)];grid(fig,P,BODY,(.5,.4,0,0));fig.tube([p for p in P[1]],.035,BR,B,k=6);fig.tube([p for p in P[0]],.035,BR,B,k=6)
    # frame, running board, cylinders, cowcatcher
    fig.box((1.4,1.02,0),(7.2,.22,.8),BODY,(.5,.5,0,0));[fig.box((1.2,1.55,.92*s),(5.0,.05,.34),RED if not it else BODY,(.4,.2,0,0)) for s in(-1,1)];fig.box((4.85,.98,0),(.2,.34,1.9),RED,(.4,.1,0,0))
    for s in(-1,1):
        fig.lathe([(-.55,0),(-.55,.32),(.5,.32),(.52,.24),(.56,0)],(3.75,1.0,.98*s),(1,0,0),BODY,(.35,.6,0,0),k=20);[fig.lathe([(-.03,.325),(-.03,.345),(.03,.345),(.03,.325)],(3.75+q,1.0,.98*s),(1,0,0),BR,B,k=20) for q in(-.48,.45)];fig.box((3.75,1.42,.96*s),(.8,.24,.34),BODY,(.35,.6,0,0))
        fig.tube([[3.2,1.0,1.02*s],[1.9,.95,1.05*s]],.04,STEEL,ST,k=7);fig.tube([[4.1,2.9,.5*s],[2.2,2.95,.62*s],[-.9,2.75,.8*s]],.022,BR,B,k=5)
        for x in np.linspace(-.8,3.4,7):fig.tube([[x,2.6,.62*s],[x,2.88,.66*s]],.014,BR,B,k=4)
    if not it:
        for i in range(15):z=(i/14-.5);fig.tube([[4.95,.88,z*1.75],[5.95-abs(z)*1.5,.2,z*1.5]],.034,RED,(.45,.1,0,0),k=5)
        for z in(-1,1):fig.tube([[4.95,.2,.82*z],[5.98,.17,0]],.05,RED,(.45,.1,0,0),k=5)
    else:
        for z in(-.6,.6):fig.lathe([(0,.07),(.3,.07),(.3,.2),(.36,.2),(.38,0)],(4.95,1.0,z),(1,0,0),IRON,IR,k=14)
    # tender with coal, then the car
    tc=GR;fig.box((-5.6,1.75,0),(3.6,1.35,1.75),tc,(.35,.15,0,0),bev=.03);fig.box((-5.6,.95,0),(3.8,.2,1.5),BODY)
    for s in(-1,1):
        for y in(1.18,2.3):fig.box((-5.6,y,.885*s),(3.5,.04,.02),BR,B)
        for x in(-7.3,-3.9):fig.box((x,1.74,.885*s),(.04,1.15,.02),BR,B)
        fig.lathe([(0,.0),(0,.34),(.02,.34),(.02,.3)],(-5.6,1.74,.88*s),(0,0,s),BR,B,k=5 if not it else 24)
    for i in range(70):p=[R0.uniform(-7.1,-4.1),2.42+R0.uniform(0,.28),R0.uniform(-.7,.7)];fig.box(p,R0.uniform(.16,.34,3),(.012,.012,.014),(.35,0,0,0),R=ry(R0.uniform(0,3))@rx(R0.uniform(0,3)))
    cc=(.33,.05,.035) if not it else (.05,.12,.07);fig.box((-11.6,2.0,0),(6.2,1.9,1.85),cc,(.4,.05,0,0),bev=.03);fig.box((-11.6,.95,0),(6.4,.2,1.5),BODY);P=[[[x,2.93+.42*np.cos(a),np.sin(a)*1.02] for a in np.linspace(-1.5,1.5,13)] for x in(-14.85,-8.35)];grid(fig,P,(.09,.08,.08),(.7,.1,0,0))
    fig.box((-11.6,3.42,0),(5.4,.22,.7),cc,(.5,0,0,0))
    for s in(-1,1):
        for i in range(8):x=-14.2+i*.75;fig.box((x,2.3,.94*s),(.48,.78,.03),(1.,.62,.22),(.2,0,0,.85));fig.box((x,2.3,.955*s),(.48,.03,.03),BR,B);fig.box((x+.375,2.3,.95*s),(.06,1.0,.04),(.45,.27,.1));fig.box((x,3.42,.355*s),(.4,.13,.02),(1.,.6,.2),(.2,0,0,.6))
        fig.box((-11.6,1.62,.94*s),(6.1,.05,.03),BR,B);fig.box((-11.6,2.8,.94*s),(6.1,.05,.03),BR,B)
    for x in(-8.3,-14.9):fig.box((x-.2 if x<-10 else x+.2,1.12,0),(.5,.06,1.6),WOOD)
    for i,(x,y,r) in enumerate(W):
        for s in(-1,1):
            c=np.array([x,y,.72*s]);b=4+i;g=np.linspace(0,2*np.pi,29)[:-1] if i<2 else np.linspace(0,2*np.pi,19)[:-1];C=np.stack([np.cos(g),np.sin(g),0*g],1);fig.tube(C*(r-.05)+c,.06,RED,(.4,.2,0,0),bone=b,k=6,closed=True);fig.tube(C*r+c,.045,STEEL,ST,bone=b,k=6,closed=True,flat=1.7);sp=14 if i<2 else 6
            for q in range(sp):a=q/sp*2*np.pi;fig.tube([c,c+np.array([np.cos(a),np.sin(a),0])*(r-.05)],.03,RED,(.4,.2,0,0),bone=b,k=5,cap=False)
            fig.lathe([(-.06,.0),(-.06,.13),(.08,.13),(.1,0)],c,(0,0,s),BR,B,bone=b,k=12)
            if i<2:fig.lathe([(0,0),(0,.07),(.34,.07),(.34,0)],c+np.array([.38,0,0]),(0,0,s),STEEL,ST,bone=b,k=10)
    for s in(-1,1):fig.box((.38+.025,.86,1.02*s),(2.3,.13,.06),STEEL,ST,bone=2);fig.tube([[.38+1.05,.86,1.1*s],[3.0,.98,1.1*s]],.05,STEEL,ST,bone=3,k=6)
    N=16;fr=[]
    for k in range(N):
        u=-k/N*2*np.pi;F=[I4,I4,None,None];d=np.array([.38*np.cos(u)-.38,.38*np.sin(u),0]);F[0]=M(rz(.004*np.sin(2*u)),(0,.02*np.sin(2*u),0),(0,0,0));F[1]=F[0];F[2]=np.c_[np.eye(3),d];a=np.array([1.43,.86,0]);e=np.array([3.0,.98,0]);na=a+d;q=np.array([na[0]+np.sqrt(max(.1,np.hypot(*(e-a)[:2])**2-(.98-na[1])**2)),.98,0]);th=np.arctan2(*(q-na)[1::-1])-np.arctan2(*(e-a)[1::-1]);F[3]=M(rz(th),na,a)
        for i,(x,y,r) in enumerate(W):c=np.array([x,y,0]);F.append(M(rz(u if i<2 else u*2),c,c))
        fr.append(F)
    return fig,fr
def tank():
    """Leonardo's covered war cart, about 1487. joints: body, wheels 1-4, guns 5"""
    fig=Fig(6);n=36
    for k in range(6):
        t0,t1=k/6,(k+1)/6;f=lambda t:(1.75*(1-t)**.86+.1,.62+1.55*t)
        for i in range(n):
            a0,a1=i/n*2*np.pi,(i+1)/n*2*np.pi-.012;r0,y0=f(t0);r1,y1=f(t1);c=np.array((.33,.19,.085))*(.65+.6*R0.random());v=[[r*np.cos(a),y,r*np.sin(a)] for r,y,a in((r0+.03,y0,a0),(r0+.03,y0,a1),(r1+.0,y1+.02,a1),(r1+.0,y1+.02,a0))];nr=np.array([np.cos((a0+a1)/2),.95,np.sin((a0+a1)/2)]);fig.add(v,[[0,2,1],[0,3,2]],np.tile(nr/np.linalg.norm(nr),(4,1)),c,None,(.72,0,0,0))
        r,y=f(t0);g=np.linspace(0,2*np.pi,41)[:-1];fig.tube(np.stack([np.cos(g)*(r+.035),0*g+y+.02,np.sin(g)*(r+.035)],1),.028,IRON,IR,k=5,closed=True)
        for i in range(18):a=i/18*2*np.pi;fig.lathe([(0,.026),(.02,.018),(.028,0)],(np.cos(a)*(r+.06),y+.03,np.sin(a)*(r+.06)),(np.cos(a),.4,np.sin(a)),(.45,.3,.12),(.35,1,0,0),k=6)
    for i in range(14):
        a=i/14*2*np.pi+.12;d=np.array([np.cos(a),0,np.sin(a)]);fig.box(d*1.72+[0,.74,0],(.12,.3,.36),(.02,.015,.012),R=ry(-a));fig.lathe([(-.3,.1),(.0,.115),(.35,.085),(.45,.085),(.46,.115),(.52,.115),(.52,.06),(.2,.05)],d*1.72+[0,.72,0],d+[0,.05,0],(.5,.32,.12),(.35,1,0,0),bone=5,k=12)
    fig.lathe([(.0,.32),(.3,.3),(.34,.36),(.4,.36),(.75,.05),(.82,0)],(0,2.12,0),(0,1,0),(.35,.2,.09),(.6,0,0,0),k=12);[fig.box((np.cos(a)*.3,2.28,np.sin(a)*.3),(.05,.16,.1),(1.,.55,.15),(.3,0,0,.9),R=ry(-a)) for a in np.linspace(0,6.28,7)[:-1]];fig.tube([[0,2.9,0],[0,3.75,0]],.022,WOOD,k=6);flag(fig,(0,3.72,0),.95,.5,lambda u,v:(.62,.42,.1) if (u-.45)**2*3.4+(v-.5)**2<.05 else((.4,.03,.03) if v<.5 else (.65,.6,.5)),amp=.08)
    fig.lathe([(0,0),(0,1.8),(.12,1.8),(.12,0)],(0,.52,0),(0,1,0),np.array(WOOD),k=36)
    P=[(1.05,.8),(-1.05,.8),(1.05,-.8),(-1.05,-.8)];[wheel(fig,(x,.42,z*1.3),.38,i+1,WOOD,(.4,.26,.1),8,.07) for i,(x,z) in enumerate(P)]
    N=16;fr=[]
    for k in range(N):
        u=k/N*2*np.pi;b=M(rz(.012*np.sin(3*u)),(0,.015*np.sin(4*u),0),(0,0,0));fr.append([b]+[M(rz(-u),(x,.42,z*1.3),(x,.42,z*1.3)) for x,z in P]+[b])
    return fig,fr
def plane():
    """twin-engine transport with invasion stripes. joints: body, two propellers"""
    fig=Fig(3);ol=(.085,.1,.05);gr=(.3,.32,.33);n=22;m=26;X=np.linspace(-6,5.6,n);v=[];c=[];t=(X+6)/11.6;r=.95*np.clip(1-abs(2*t-1.12)**2.6/ (1.55),.03,1)**.62*np.clip((1-t)*6+.05,0,1)**.45;yc=.28*(1-t)**2
    X=np.linspace(-6,5.6,90);t=(X+6)/11.6;r=.95*np.clip(1-abs(2*t-1.12)**2.6/1.55,.03,1)**.62*np.clip((1-t)*6+.02,0,1)**.45;P=np.array([[[x,.42*(1-q)**2+rr*np.cos(a),rr*np.sin(a)] for a in np.linspace(0,2*np.pi,m)] for x,rr,q in zip(X,r,t)]);st=lambda x:int((x+2.9)/.32)%2 if -2.9<x<-1.3 else None
    c=np.array([[((.7,.68,.64) if st(x)==0 else (.02,.02,.022)) if st(x) is not None else (np.array(ol)*(.8+.4*noise([[x,a,0]],1.5)[0]) if np.cos(a)>-.35 else gr) for a in np.linspace(0,2*np.pi,m)] for x in X]).reshape(-1,3);grid(fig,P[:,::-1],c.reshape(90,m,3)[:,::-1].reshape(-1,3),(.5,.2,0,0),two=False)
    def wing(root,tip,cr,ct,th,z,strp=False):
        for s in(-1,1):
            Q=[];cc=[]
            for i in range(41):
                u=i/40;o=np.array(root)+(np.array(tip)-root)*u;ch=cr+(ct-cr)*u;row=[]
                for a in np.linspace(0,2*np.pi,15):
                    row.append([o[0]+ch*.5*np.cos(a),o[1]+th*ch*np.sin(a)*(.6+.4*np.cos(a)),s*o[2]]);k=int((u-.34)/.035) if strp and .34<u<.515 else None;cc.append(((.7,.68,.64) if k%2==0 else (.02,.02,.022)) if k is not None else (ol if np.sin(a)>-.05 else gr))
                Q.append(row)
            Q=np.array(Q);cc=np.array(cc).reshape(41,15,3);grid(fig,Q if s>0 else Q[:,::-1],(cc if s>0 else cc[:,::-1]).reshape(-1,3),(.5,.2,0,0),two=False)
    wing((1.3,-.35,.3),(.35,.35,8.2),2.7,.9,.09,1,True);wing((-5.1,.55,.1),(-5.4,.6,2.5),1.5,.7,.06,1)
    P=[[[-4.2-.75*u-(1.25-.55*u)*w,.45+1.45*u,.04*s] for w in(0,.5,1)] for u in np.linspace(0,1,6) for s in(1,)];grid(fig,np.array(P),ol,(.5,.2,0,0))
    for s in(-1,1):
        fig.lathe([(-1.9,.0),(-1.2,.36),(.6,.56),(1.15,.56),(1.25,.45),(1.2,.0)],(1.9,-.3,1.95*s),(1,0,0),ol,(.5,.2,0,0),k=20);fig.lathe([(0,.14),(.2,.1),(.28,0)],(3.12,-.3,1.95*s),(1,0,0),IRON,IR,k=12);b=1 if s<0 else 2
        for q in range(3):a=q/3*2*np.pi;d=np.array([0,np.cos(a),np.sin(a)]);o=np.array([3.25,-.3,1.95*s]);fig.tube([o,o+d*.8,o+d*1.25],[.05,.1,.03],(.02,.02,.022),bone=b,k=6,flat=.25);fig.tube([o+d*1.2,o+d*1.35],[.06,.03],(.7,.45,.05),bone=b,k=6,flat=.25)
        for x in np.linspace(-2.6,2.2,7):fig.box((x,.42,.9*s*(1 if x>-1 else .9)),(.3,.3,.08),(.05,.07,.09),(.08,.2,0,0))
        fig.box((4.35,.62,.42*s),(.7,.36,.1),(.05,.07,.09),(.08,.2,0,0),R=ry(-.35*s)@rz(-.25))
    N=8;fr=[[M(rx(.02*np.sin(k/N*6.283)),(0,0,0),(0,0,0))]+[M(rx(k/N*2*np.pi/3*5+.2),(3.25,-.3,1.95*s),(3.25,-.3,1.95*s)) for s in(-1,1)] for k in range(N)];return fig,fr
def gear():
    """a brass calculating wheel: teeth, spokes and a ring of number drums"""
    fig=Fig(2);c=np.array([0,1.,0]);n=30;v=[];out=[]
    for i in range(n):
        for a,r in((.0,.86),(.22,.86),(.34,1.0),(.62,1.0),(.76,.86)):w=(i+a)/n*2*np.pi;out.append([np.cos(w)*r,np.sin(w)*r])
    o=np.array(out);k=len(o);inn=o/np.linalg.norm(o,axis=1)[:,None]*.72;v=[];f=[];nn=[]
    for z,s in((.13,1),(-.13,-1)):
        b=len(v);v+=[[*p,z] for p in o]+[[*p,z] for p in inn];nn+=[[0,0,s]]*(2*k)
        for i in range(k):j=(i+1)%k;q=[[b+i,b+j,b+k+j],[b+i,b+k+j,b+k+i]];f+=q if s<0 else [x[::-1] for x in q]
    for P,s in((o,1),(inn,-1)):
        for i in range(k):
            j=(i+1)%k;b=len(v);d=P[j]-P[i];q=np.array([d[1],-d[0],0])*s;q/=np.linalg.norm(q)+1e-9;v+=[[*P[i],.13],[*P[j],.13],[*P[j],-.13],[*P[i],-.13]];nn+=[q]*4;f+=[[b,b+2,b+1],[b,b+3,b+2]] if s>0 else [[b,b+1,b+2],[b,b+2,b+3]]
    BR=(.66,.42,.13);v=np.array(v)+c;fig.add(v,f,nn,np.array(BR)*(.8+.35*noise(v,6.))[:,None],None,(.28,1,0,0),bone=1);fig.lathe([(-.16,.0),(-.16,.2),(-.1,.24),(.1,.24),(.16,.2),(.18,0)],c,(0,0,1),(.42,.24,.08),(.3,1,0,0),bone=1,k=24)
    for i in range(6):a=i/6*2*np.pi;d=np.array([np.cos(a),np.sin(a),0]);e=np.array([-d[1],d[0],0]);fig.tube([c+d*.2,c+d*.42+e*.04,c+d*.74],[.075,.05,.07],BR,(.28,1,0,0),bone=1,k=8,flat=1.5)
    for i in range(12):a=(i+.5)/12*2*np.pi;p=c+np.array([np.cos(a),np.sin(a),0])*.79;[fig.lathe([(0,.036),(.018,.03),(.024,0)],p+[0,0,.13*s],(0,0,s),STEEL,ST,bone=1,k=8) for s in(-1,1)]
    for s in(-1,1):
        fig.lathe([(.13,.6),(.17,.6),(.17,.45),(.13,.45)],c,(0,0,s),(.62,.6,.55),(.3,.9,0,0),bone=1,k=40)
        for i in range(20):a=i/20*2*np.pi;fig.box(c+np.array([np.cos(a)*.525,np.sin(a)*.525,.172*s]),(.09,.02 if i%2 else .035,.008),(.02,.015,.01),bone=1,R=rz(a))
    N=16;return fig,[[I4,M(rz(-k/N*2*np.pi),c,c)] for k in range(N)]
if __name__=='__main__':
    J={'ship':(ship,2.1,30,30),'fireship':(lambda:ship(True),1.9,30,30),'boat':(boat,7.2,60,36),'train':(loco,4.6,100,40),'late':(lambda:loco('late'),4.6,100,40),'tank':(tank,5.2,30,24),'plane':(plane,1.7,24,18),'gear':(gear,5.2,14,12)};ks=sys.argv[1:] or list(J);T=[]
    for k in ks:
        fn,s,w,h=J[k];fig,fr=fn();R=fig.save(OUT+k+'.sup',np.array(fr),s);sheet.w,sheet.h=w,h;V=R[0];sheet.cx=float(V[:,0].min()+V[:,0].max())/2;sheet(f'/tmp/v_{k}.png',R,(0,len(fr)//3),yaw=25,size=(960,540 if k!='gear' else 540));T.append(f'/tmp/v_{k}.png')
    import subprocess;subprocess.run(['convert']+T+['-append','/tmp/v.png'])
