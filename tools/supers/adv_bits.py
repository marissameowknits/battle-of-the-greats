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
    f=Fig(1);W1=(.27,.16,.08)
    for z in(-3.2,3.2):
        f.tube([[0,-.2,z],[0,4.1,z]],.3,W1,(.9,0,0,0),k=8);f.tube([[-1.7,-.1,z],[0,3.0,z]],.2,W1,(.9,0,0,0),k=7);f.tube([[1.7,-.1,z],[0,3.0,z]],.2,W1,(.9,0,0,0),k=7)
    for i,y in enumerate((1.2,2.4,3.6)):f.tube([[.1,y,-3.7],[0,y+.08*(i-1),0],[.1,y,3.7]],.27,(.62,.58,.5) if i%2 else (.5,.06,.04),(.7,0,0,0),k=9)
    return f,[[I4]]
def roller():
    f=Fig(1);P=ball(8,56,40,lambda d:.05*noise(d,2.2)+.018*noise(d,9.));q=P.reshape(-1,3);n=noise(q/8,2.);m=noise(q/8+5,6.);c=np.array((.5,.47,.42))*(.75+.4*n+.25*m)[:,None];c[abs(n)<.035]*=.35;grid(f,P[:,::-1],c.reshape(P.shape)[:,::-1].reshape(-1,3),(.85,0,0,0),two=False);return f,[[I4]]
def steed():
    f,b,fr=make_horse('steed',cast.bay,(.016,.012,.01),lambda f,b:tack(f,b,(.03,.07,.2),(.6,.42,.14)));return f,fr
T=[]
for k,(fn,s,w,h) in dict(coin=(coin,1.25,4,3),marb=(marb,1.4,4,3),hurdle=(hurdle,1,12,9),roller=(roller,1,20,15),steed=(steed,9.2,34,25)).items():
    f,fr=fn();R=f.save(OUT+k+'.sup',np.array(fr),s);sheet.w,sheet.h,sheet.cx=w,h,0;lo=R[0][:,1].min();sheet(f'/tmp/b_{k}.png',(R[0]-[0,min(0,lo),0] if k!='steed' else R[0],*R[1:]),(0,),yaw=30,size=(300,225));T.append(f'/tmp/b_{k}.png')
import subprocess;subprocess.run(['convert']+T+['+append','/tmp/b.png'])
