import numpy as np,cv2
from rig import noise
n=256;y,x=np.mgrid[0:n,0:n]/(n-1)*2-1;out=np.zeros((n*2,n*2,3),np.uint8)
for v in range(4):
    p=np.stack([x.ravel()*1.6,y.ravel()*1.6,0*x.ravel()+v*7.3],1);w=np.stack([noise(p,.9),noise(p+31,.9),0*p[:,0]],1)*.5
    f=sum(noise(p+w*1.2+s*9,1.3*2**s)/2**s for s in range(5)).reshape(n,n);f=(f-f.min())/(f.max()-f.min());b=(1-abs(f*2-1)); r=np.hypot(x,y);fall=np.clip(1.08-r,0,1)**.8
    d=np.clip(fall*1.35-.62*(1-f)*(.35+r),0,1);d=np.clip(d*1.5,0,1)*np.clip((1-r)*6,0,1);h=cv2.GaussianBlur((fall*.8+f*.55).astype('f4'),(0,0),3);gy,gx=np.gradient(h);sh=np.clip(.52+(-(-gy)*.8-gx*.35)*26,0,1);sh=cv2.GaussianBlur(sh.astype('f4'),(0,0),1.2)
    i,j=divmod(v,2);out[i*n:i*n+n,j*n:j*n+n]=np.stack([b,sh,d],2)*255  # stored blue=ridges green=light red=density
cv2.imwrite('/tmp/puff.png',out)
