from small import *;import cast
def coin():
    f=Fig(1);f.lathe([(-.12,0),(-.12,.9),(-.16,.95),(-.16,1.08),(.16,1.08),(.16,.95),(.12,.9),(.12,0)],(0,0,0),(0,0,1),(.8,.52,.13),(.2,1,0,.06),k=30)
    for s in(-1,1):
        P=ball(.42,12,9)*np.array([.85,1.05,.3])+[0,.12,.1*s];grid(f,P[:,::-1],(.85,.58,.17),(.25,1,0,.06),two=False)
        for i in range(9):a=.5+i/8*2.14*1.0+.0;f.box((np.cos(a)*.62,np.sin(a)*.62-.02,.13*s),(.13,.07,.05),(.85,.58,.17),(.25,1,0,.06),R=rz(a))
    return f,[[I4]]
def marb():
    f=Fig(1);P=ball(1.0,18,14,lambda d:.3*noise(d+2,1.6))*np.array([1,1.15,.7]);v=P.reshape(-1,3);v[:]=np.where(v[:,1:2]<-.5,v*[1,.2,1]+[0,-.4,0],v);grid(f,P[:,::-1],(.72,.7,.66),(.3,0,0,.12),two=False)
    # a carved ear of laurel
    for i in range(7):leaf(f,(-.55+i*.18,.05+.35*np.sin(i*.5),.72),(.5,.75,.1),.55,.13,(.8,.6,.25),curl=.1,sw=0,n=5)
    return f,[[I4]]
def hurdle():
    """a painted jump: red and white boards face the player, with a flag behind, so it shows against sand, snow and grass"""
    f=Fig(1);RED=(.62,.012,.02);WH=(.9,.88,.82);NV=(.01,.018,.05);M=(.55,0,0,.05)
    for z in(-3.3,3.3):
        for x in(-1.75,1.75):f.box((x,1.95,z),(.42,4.3,.42),NV,(.6,0,0,0));f.box((x,4.2,z),(.6,.3,.6),WH,M)
        for i in range(4):f.box((0,.62+i*.95,z),(3.2,.9,.26),WH if i%2 else RED,M)
    for i in range(6):f.tube([[0,3.85,-3.3+i*1.1],[0,3.85,-3.3+(i+1)*1.1]],.36,WH if i%2 else RED,M,k=10);f.tube([[0,2.1,-3.3+i*1.1],[0,2.1,-3.3+(i+1)*1.1]],.3,RED if i%2 else WH,M,k=10)
    f.box((0,.05,0),(4.4,.14,8.2),NV,(.9,0,0,0))
    f.tube([[-1.75,4.,-3.3],[-1.75,8.4,-3.3]],.13,WH,M,k=8)
    n=9;t=np.linspace(0,1,n);z=-3.3+.35*np.sin(t*5);v=np.r_[np.c_[-1.75-3.1*t,8.3-.75*t,z],np.c_[-1.75-3.1*t,6.4+.95*t,z]];q=np.array([[a,a+1,a+n] for a in range(n-1)]+[[a+1,a+n+1,a+n] for a in range(n-1)]);f.add(v,q,rgb=RED,mat=(.7,0,.5,.08));f.add(v-[0,0,.03],q[:,::-1],rgb=RED,mat=(.7,0,.5,.08))
    return f,[[I4]]
def roller():
    f=Fig(1);P=ball(8,56,40,lambda d:.05*noise(d,2.2)+.018*noise(d,9.));q=P.reshape(-1,3);n=noise(q/8,2.);m=noise(q/8+5,6.);c=np.array((.5,.47,.42))*(.75+.4*n+.25*m)[:,None];c[abs(n)<.035]*=.35;grid(f,P[:,::-1],c.reshape(P.shape)[:,::-1].reshape(-1,3),(.85,0,0,0),two=False);return f,[[I4]]
def steed():
    f,b,fr=make_horse('steed',cast.bay,(.016,.012,.01),lambda f,b:tack(f,b,(.03,.07,.2),(.6,.42,.14)));return f,fr
T=[]
ONLY=sys.argv[1:]
for k,(fn,s,w,h) in dict(coin=(coin,1.25,4,3),marb=(marb,1.4,4,3),hurdle=(hurdle,1,12,9),roller=(roller,1,20,15),steed=(steed,9.2,34,25)).items():
    if ONLY and k not in ONLY:continue
    f,fr=fn();R=f.save(OUT+k+'.sup',np.array(fr),s);sheet.w,sheet.h,sheet.cx=w,h,0;lo=R[0][:,1].min();sheet(f'/tmp/b_{k}.png',(R[0]-[0,min(0,lo),0] if k!='steed' else R[0],*R[1:]),(0,),yaw=30,size=(300,225));T.append(f'/tmp/b_{k}.png')
import subprocess;subprocess.run(['convert']+T+['+append','/tmp/b.png'])
