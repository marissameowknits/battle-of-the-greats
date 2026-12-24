import sys;from rig import *;import horse
RNG=np.random.default_rng(4)
def body(fig,c,tris,paint,mat=(.55,0,0,0)):
    v,f,n,ao,B,col=c.mesh(tris=tris,floor=0.);rgb,m=paint(v,n,col);return fig.add(v,f,n,rgb,ao,m,B)
def coat(main,leg,muz,belly=None,hoof=(.035,.028,.022)):
    main,leg,muz,hoof=map(np.array,(main,leg,muz,hoof));belly=main*1.25 if belly is None else np.array(belly)
    def p(v,n,col):
        k=noise(v,5.)[:,None]*.25+noise(v,17.,2)[:,None]*.12+.82;c=np.repeat(main[None],len(v),0);u=np.clip((1.05-v[:,1])/.3,0,1)*np.clip(-n[:,1]+.2,0,1);c=c+(belly-c)*u[:,None]
        l=np.clip((.62-v[:,1])/.25,0,1)[:,None];c=c+(leg-c)*l;q=np.clip((v[:,0]-1.22)/.14,0,1)[:,None]*(v[:,1]>1.3)[:,None];c=c+(muz-c)*q*.85;c=c*k;m=np.tile(np.array([.5,0,0,0.]),(len(v),1))
        c[col==2]=hoof;m[col==2,0]=.35;c[col==4]=(.012,.008,.006);m[col==4,0]=.05;c[col==5]=(.02,.012,.01);return c,m
    return p
def hair(fig,rgb,n=95,L=.3,nb=24,tl=1.,up=.3):
    t=np.linspace(0,1,n);r=[];d=[];W=[]
    for x in t:
        a,b,c,e=np.array([.2,1.55]),np.array([.52,1.8]),np.array([.78,1.96]),np.array([1.0,2.01]);p=(1-x)**3*a+3*(1-x)**2*x*b+3*(1-x)*x*x*c+x**3*e;s=RNG.choice([-1,1]);r.append([p[0],p[1]-.02,s*.02]);d.append([-.55,up,s*(.35+.4*RNG.random())]);w=np.zeros(nb);w[2],w[3],w[4]=max(0,1-x*2),1-abs(x*2-1),max(0,x*2-1.6);w[3]+=1e-3;W.append(w/w.sum())
    fig.tufts(r,d,L,.021,rgb,W,.7,rng=RNG,droop=.9)
    for i in range(6):w=np.zeros(nb);w[4]=1;fig.tufts([[1.03,1.96,0]],[[.5,.1,(i-2.5)*.12]],.2,.016,rgb,[w],.3,rng=RNG,back=(0,-.5,0))
    for i in range(46):
        q=[np.array([-.84,1.4,0.])+RNG.normal(0,.022,3)];v=np.array([-.55,.12,RNG.normal(0,.12)]);l=(.95+.35*RNG.random())*tl;k=9
        for j in range(k):v=v*.8+np.array([-.05,-.36,RNG.normal(0,.03)]);q.append(q[-1]+v/np.linalg.norm(v)*l/k)
        q=np.array(q);T=np.linspace(0,1,k+1);W=np.zeros((k+1,nb));W[:,21]=np.clip(1-T*2,0,1);W[:,22]=1-abs(T*2-1);W[:,23]=np.clip(T*2-1,0,1);m=fig.tube(q,.02*(1-T**2)*(.7+.5*np.minimum(T*4,1))+.002,np.asarray(rgb)*(.6+.8*RNG.random()),(.5,0,0,0),W=W,k=4,flat=.5,cap=False);m[5][:,2]=np.repeat(T,4)*.5;m[4]=np.repeat(.5+.5*T,4)
LEA=(.09,.035,.015);BRASS=(.55,.36,.1)
def tack(fig,b,cloth=(.35,.03,.03),trim=(.6,.42,.12),leather=LEA,saddle=True,rein=True):
    if saddle:
        sq=lambda v:np.minimum(.33-abs(v[:,0]+.02),v[:,1]-1.05);fig.shell(b,sq,.02,trim,(.7,.3,0,0));fig.shell(b,lambda v:sq(v)-.035,.028,cloth,(.9,0,0,0))
        fig.shell(b,lambda v:np.minimum(.2-abs(v[:,0]-.04),v[:,1]-1.2),.045,leather,(.4,0,0,0));fig.shell(b,lambda v:.03-abs(v[:,0]-.18),.034,leather,(.45,0,0,0))
        fig.tube([[.25,1.53,-.1],[.27,1.6,0],[.25,1.53,.1]],.035,leather,(.4,0,0,0));fig.tube([[-.17,1.5,-.17],[-.22,1.6,-.08],[-.22,1.6,.08],[-.17,1.5,.17]],.035,leather,(.4,0,0,0))
    fig.shell(b,lambda v:np.minimum(.026-abs((v[:,0]-.68)*.25+(v[:,1]-1.2)),v[:,0]-.24),.018,leather,(.45,0,0,0))
    h=4;loops=[(1.3,1.55,.075,.062,-.75),(1.09,1.87,.1,.075,-.6)]
    for x,y,a,z,r in loops:
        g=np.linspace(0,2*np.pi,17)[:-1];R=rz(r);P=np.stack([0*g,np.cos(g)*a*1.18,np.sin(g)*z*1.12],1)@R.T+[x,y,0];fig.tube(P,.0095,leather,(.45,0,0,0),bone=h,k=5,closed=True)
    for s in(-1,1):
        fig.tube([[1.0,1.96,.05*s],[1.12,1.77,.079*s],[1.27,1.6,.063*s],[1.36,1.475,.052*s]],.0085,leather,(.45,0,0,0),bone=h,k=5);fig.lathe([(-.004,0),(-.004,.022),(.006,.022),(.006,0)],[1.345,1.47,.06*s],[0,0,s],BRASS,(.3,1,0,0),bone=h,k=12)
        if rein:
            P=np.array([[1.345,1.47,.062*s],[1.1,1.5,.12*s],[.8,1.56,.14*s],[.5,1.66,.1*s],[.32,1.72,.05*s]]);W=np.zeros((5,fig.nb));W[0,4]=1;W[1,[4,3]]=.5;W[2,[3,2]]=.5;W[3,[2,0]]=.5;W[4,0]=1;fig.tube(P,.007,leather,(.5,0,0,0),W=W,k=4)
def sheet(out,R,ks=(0,4,8,12),yaw=0,size=(480,360),bg=(150,160,170)):
    """fast shaded pictures of a figure in motion"""
    import cv2
    V,N,C,A,Q,B,F,fr=R;im=[]
    for k in ks:
        v,n=posed(V,N,B,fr[k]);Y=ry(np.radians(yaw));v=v@Y.T;n=n@Y.T;n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;L=np.array([.35,.75,.55]);L/=np.linalg.norm(L);sh=(np.clip(n@L,0,1)*1.5+.45+.25*n[:,1])*(A*.7+.3);H=L+[0,0,1];H/=np.linalg.norm(H);sp=np.clip(n@H,0,1)**(4+60*(1-Q[:,0]))*(1-Q[:,0])*.5;c=C*sh[:,None]+sp[:,None]*(1-Q[:,1:2]+Q[:,1:2]*C*3);c=np.clip(c,0,1)**(1/2.2)*255
        W,H_=size[0]*2,size[1]*2;s=min(W/sheet.w,H_/sheet.h);p=np.c_[W/2+(v[:,0]-sheet.cx)*s,H_*.93-(v[:,1])*s];z=np.full((H_,W),-1e9,np.float32);I=np.full((H_,W,3),bg,np.float32);render(p,v[:,2],c,F,z,I);im.append(cv2.resize(I,size,interpolation=cv2.INTER_AREA))
    n=len(im);cv2.imwrite(out,np.concatenate(im,1)[...,::-1] if n<5 else np.concatenate([np.concatenate(im[i:i+4],1) for i in range(0,n,4)],0)[...,::-1])
import numba
@numba.njit(cache=True)
def render(p,z,c,F,Z,I):
    h,w=Z.shape
    for t in range(len(F)):
        a,b,d=F[t];x0,y0,x1,y1,x2,y2=p[a,0],p[a,1],p[b,0],p[b,1],p[d,0],p[d,1];A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if A>=-1e-9:continue
        for y in range(max(0,int(min(y0,y1,y2))),min(h,int(max(y0,y1,y2))+2)):
            for x in range(max(0,int(min(x0,x1,x2))),min(w,int(max(x0,x1,x2))+2)):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/A;v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/A;q=1-u-v
                if u<0 or v<0 or q<0:continue
                e=u*z[a]+v*z[b]+q*z[d]
                if e>Z[y,x]:
                    Z[y,x]=e
                    for k in range(3):I[y,x,k]=u*c[a,k]+v*c[b,k]+q*c[d,k]
sheet.w=3.2*8.2;sheet.h=2.4*8.2;sheet.cx=.1
OUT='/home/claude/sup/out/'
def make_horse(name,paint,mane,extra=None,**k):
    fig=Fig(24);b=body(fig,horse.build(),10000,paint);hair(fig,mane);extra and extra(fig,b);return fig,b,gallop(horse.J,**k)
if __name__=='__main__':
    import os;os.makedirs(OUT,exist_ok=True);bay=coat((.2,.075,.028),(.018,.013,.011),(.035,.022,.018))
    fig,b,fr=make_horse('horse',bay,(.016,.012,.01),lambda f,b:tack(f,b));R=fig.save(OUT+'horse.sup',fr,8.2);sheet('/tmp/h.png',R,(0,2,4,6,8,10,12,14))
