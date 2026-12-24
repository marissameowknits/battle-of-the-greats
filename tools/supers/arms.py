"""weapons for the market. grip at 0, pointing up, 1 unit is about 10 cm"""
from small import *
def blade(fig,P,W,T,col=STEEL,mat=ST,fl=True):
    """edge along x, thin along z"""
    P=np.array(P,float);n=len(P);v=[];f=[];d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];s=np.stack([d[:,1],-d[:,0],0*d[:,0]],1)
    for p,q,w in zip(P,s,W):v+=[p-q*w,p+[0,0,T*(.4 if fl else 1)],p+q*w,p-[0,0,T*(.4 if fl else 1)]]
    for i in range(n-1):
        for k in range(4):a=i*4+k;b=i*4+(k+1)%4;f+=[[a,b,b+4],[a,b+4,a+4]]
    v=np.array(v);w=[];nn=[];ff=[]
    for t in f:
        a,b,c=v[t];m=np.cross(b-a,c-a);l=np.linalg.norm(m)
        if l<1e-9:continue
        m/=l;ce=(a+b+c)/3;i=np.argmin(((P-ce)**2).sum(1))
        if m@(ce-P[i])<0:b,c=c,b;m=-m
        ff.append([len(w)+k for k in range(3)]);w+=[a,b,c];nn+=[m]*3
    fig.add(np.array(w),ff,nn,col,None,mat)
def grip(fig,a=-1,b=.9,r=.16,c=(.12,.055,.03)):
    fig.tube([[0,a,0],[0,b,0]],r,c,(.7,0,0,0),k=9)
    for i in range(7):y=a+(b-a)*(i+.5)/7;g=np.linspace(0,6.283,9)[:-1];fig.tube(np.stack([np.cos(g)*r*1.02,0*g+y,np.sin(g)*r*1.02],1),.035,np.array(c)*1.8,(.6,0,0,0),k=4,closed=True)
def make(k):
    f=Fig(1);t=np.linspace(0,1,16)
    if k=='khop':
        BZ=(.55,.33,.12);grip(f);P=[[0,.9,0],[0,2.2,0],[-.1,3,0]]+[[.95*np.sin(a)-.1,4.3-1.0*np.cos(a)+a*.72,0] for a in np.linspace(.3,3.0,11)];blade(f,P,[.17,.17,.2]+[.36,.44,.5,.52,.52,.5,.46,.4,.32,.2,.03],.12,BZ,(.25,1,0,0));f.lathe([(.8,.0),(.8,.3),(1.0,.3),(1.05,0)],(0,0,0),(0,1,0),GOLD,G,k=12)
    if k=='spear':f.tube([[0,-5,0],[0,7.2,0]],.13,(.34,.19,.08),(.55,0,0,0),k=8);blade(f,[[0,y,0] for y in(7,7.3,7.8,8.5,9.3,10)],[.12,.3,.44,.36,.2,.01],.16,(.55,.33,.12),(.25,1,0,0));f.lathe([(6.6,.15),(6.7,.2),(7.2,.17)],(0,0,0),(0,1,0),(.55,.33,.12),(.3,1,0,0),k=10);f.lathe([(-5.5,0),(-5,.16),(-4.7,.14)],(0,0,0),(0,1,0),(.55,.33,.12),(.3,1,0,0),k=8)
    if k=='glad':grip(f,-.9,.8,.17,(.5,.42,.3));f.box((0,.95,0),(1.1,.32,.5),(.3,.17,.08),bev=.06);f.lathe([(-1.5,0),(-1.4,.3),(-1.1,.36),(-.85,.2)],(0,0,0),(0,1,0),(.3,.17,.08),k=16);blade(f,[[0,y,0] for y in(1.1,1.6,3,4.6,5.6,6.6)],[.38,.36,.33,.4,.34,.01],.13)
    if k=='torch':
        f.tube([[0,-2,0],[.05,1,0],[0,3.4,0]],[.17,.2,.26],(.2,.1,.045),k=8)
        for i in range(5):g=np.linspace(0,6.283,11)[:-1];f.tube(np.stack([np.cos(g)*.33,0*g+2.6+i*.24,np.sin(g)*.33],1),.12,(.33,.26,.17),k=5,closed=True)
        f.lathe([(3.3,.3),(3.7,.44),(4.1,.3),(4.3,0)],(0,0,0),(0,1,0),(1.,.42,.08),(.8,0,0,1.),k=10)
    if k=='axe':
        f.tube([[0,-3.2,0],[.05,1,0],[0,6.4,0]],.15,(.3,.17,.07),(.55,0,0,0),k=8);v=np.array([[.12,5.5],[.7,5.55],[1.35,4.5],[1.75,4.2],[2.05,5.2],[1.95,6.2],[1.6,6.75],[1.2,6.25],[.7,6.1],[.12,6.15]]);w=[];ff=[];nn=[];c=v.mean(0)+[-.3,0]
        for s in(1,-1):
            for i in range(10):a=v[i];b=v[(i+1)%10];h=lambda q:.16*(1-min(1,max(0,(q[0]-.1)/1.7)))*s;T_=[[a[0],a[1],h(a)],[b[0],b[1],h(b)],[c[0],c[1],.12*s]];T_=T_ if s>0 else T_[::-1];m=np.cross(np.subtract(T_[1],T_[0]),np.subtract(T_[2],T_[0]));m/=np.linalg.norm(m)+1e-9;ff.append([len(w),len(w)+1,len(w)+2]) ;w+=T_;nn+=[m*(1 if m[2]*s>0 else -1)]*3
        ff+=[q[::-1] for q in ff];f.add(np.array(w),ff,nn,np.where((np.array(w)[:,:1]>1.5),(.62,.63,.65),(.2,.2,.21)),None,ST);f.box((0,5.8,0),(.42,.75,.42),(.2,.2,.21),ST,bev=.04)
    if k in('tachi','sabre','cutl'):
        L,cv,w=dict(tachi=(7.6,.5,.2),sabre=(7.2,.85,.24),cutl=(5.4,.45,.36))[k];grip(f,-1.9 if k=='tachi' else -.9,.8,.15,(.03,.03,.06) if k=='tachi' else (.1,.05,.03));blade(f,[[-cv*np.sin(q*1.5)**2,.9+L*q,0] for q in t],[w*(1-.15*q)*(1 if q<.9 else max(.02,(1-q)*9)) for q in t],.11)
        if k=='tachi':f.lathe([(.82,0),(.82,.5),(.92,.5),(.94,0)],(0,0,0),(0,1,0),(.35,.22,.08),(.35,1,0,0),k=18)
        else:
            f.lathe([(.78,0),(.78,.36),(.9,.36),(.92,0)],(0,0,0),(0,1,0),GOLD,G,k=14);f.tube([[.3,.85,0],[.85,.5,0],[.8,-.5,0],[.15,-1.05,0]],.08 if k=='sabre' else .14,GOLD,G,k=7,flat=1 if k=='sabre' else 2.2);f.lathe([(-1.2,0),(-1.1,.22),(-.85,.18)],(0,0,0),(0,1,0),GOLD,G,k=12)
    if k=='mace':
        f.tube([[0,-1.4,0],[0,4.6,0]],.14,(.25,.25,.27),(.35,1,0,0),k=9);grip(f,-1.3,.6,.18)
        for i in range(7):a=i/7*6.283;d=np.array([np.cos(a),0,np.sin(a)]);V=[[.12,4.0],[.75,4.5],[.85,5.0],[.6,5.5],[.12,5.9]];w=[d*r+[0,y,0] for r,y in V];nr=np.array([-d[2],0,d[0]]);q=[[0,1,2],[0,2,3],[0,3,4]];f.add(np.array(w)+nr*.05,q,np.tile(nr,(5,1)),(.42,.43,.46),None,ST);f.add(np.array(w)+nr*.05,[x[::-1] for x in q],np.tile(nr,(5,1)),(.42,.43,.46),None,ST);f.add(np.array(w)-nr*.05,q+[x[::-1] for x in q],np.tile(-nr,(5,1)),(.42,.43,.46),None,ST)
        f.lathe([(5.7,.2),(6.1,.16),(6.4,0)],(0,0,0),(0,1,0),GOLD,G,k=10)
    if k=='coil':
        f.tube([[0,-3.6,0],[0,4.4,0]],.13,(.09,.045,.025),(.35,0,0,0),k=9);CU=(.72,.28,.1);f.tube([[np.cos(q)*.24,2.2+q*.026,np.sin(q)*.24] for q in np.linspace(0,75,300)],.035,CU,(.25,1,0,0),k=4);f.lathe([(4.2,.3),(4.35,.42),(4.5,.3)],(0,0,0),(0,1,0),GOLD,G,k=16)
        g=np.linspace(0,6.283,25)[:-1];f.tube(np.stack([np.cos(g)*.62,0*g+5.0,np.sin(g)*.62],1),.2,STEEL,(.15,1,0,0),k=10,closed=True);P=ball(.34,16,12)+[0,5.0,0];grid(f,P[:,::-1],(.35,.7,1.),(.1,0,0,1.),two=False);f.tube([[0,4.4,0],[0,4.8,0]],.1,GOLD,G,k=8)
    return f
import cv2,subprocess
for k in('khop','spear','glad','torch','axe','tachi','cutl','mace','sabre','coil'):
    R=make(k).save(OUT+'w_'+k+'.sup',np.array([[I4]]),1);sheet.w,sheet.h,sheet.cx=9,17,0;sheet(f'/tmp/w_{k}.png',(R[0]+[0,6,0],*R[1:]),(0,),yaw=20,size=(180,340))
subprocess.run(['convert']+[f'/tmp/w_{k}.png' for k in('khop','spear','glad','torch','axe','tachi','cutl','mace','sabre','coil')]+['+append','/tmp/w.png'])
