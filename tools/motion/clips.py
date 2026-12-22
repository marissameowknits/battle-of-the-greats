"""recorded movement (CMU Graphics Lab, free for all uses) -> small clips aimed at the opponent.
each frame: pelvis, chest, head turns (3 quats), 8 limb directions, 2 foot directions, pelvis place (x, y, z in leg lengths)"""
from bvh import *
import json,struct
from scipy.ndimage import gaussian_filter1d as gf
# name: file, first frame, contact, last frame, limb that must point at the rival (or a yaw to add), mirror
C=dict(
 jab=('13_17',1282,1298,1311,'LeftHand'),jab2=('14_01',902,919,938,'LeftHand'),cross=('13_17',1295,1311,1336,'RightHand'),cross2=('143_23',142,158,184,'RightHand'),hook=('14_01',815,833,860,'LeftHand'),hookr=('14_01',2098,2117,2142,'RightHand'),body=('13_17',1184,1201,1226,'RightHand'),bodyl=('13_17',1212,1228,1244,'LeftHand'),over=('14_01',2222,2242,2270,'RightHand'),hay=('17_10',1060,1081,1112,'RightHand'),
 upr=('13_17',640,663,690,'RightHand'),upr2=('14_02',2018,2045,2072,'RightHand'),reverse=('135_09',832,858,884,'RightHand'),oi=('135_09',626,658,684,'RightHand'),
 front=('135_04',380,405,440,'RightFoot'),round=('135_07',352,385,424,'RightFoot'),side=('135_11',408,441,478,'RightFoot'),push=('144_05',998,1030,1066,'RightFoot'),stomp=('143_24',284,310,346,'RightFoot'),lowk=('141_14',108,129,146,'RightFoot'),sweep=('74_03',94,113,142,'RightFoot'),fly=('90_05',112,139,168,'LeftFoot'),
 cut=('02_08',86,120,160,'RightHand'),cut2=('02_08',384,418,456,'RightHand'),back=('02_09',226,258,296,'RightHand'),sweepb=('135_05',0,0,0,0),
 slip=('90_17',150,226,300,0),rug=('90_18',38,66,110,0),face=('90_16',140,250,300,0),getup=('140_08',150,300,384,0),getup2=('139_18',190,262,292,0),
 run=('09_01',10,10,66,0),walk=('143_32',40,40,128,0),wback=('143_39',140,140,248,0))
SP={}
def seg(X,a,b):return X[b]-X[a]
nz=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
LB=[('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('RightArm','RightForeArm'),('RightForeArm','RightHand'),('LeftFoot','LeftToeBase'),('RightFoot','RightToeBase')]
def rest(q):# the file's own rest pose, to know which way each foot and the chest point when standing
    L=open(f'/home/claude/mc/bvh/{q}.bvh').read()
    return None
def clip(n):
    q,a,c,b,k=C[n];X,O,hz=load(q);a=max(0,a);b=min(len(X['Hips'])-1,b)
    if isinstance(k,str):d=X[k][c]-X['Hips'][c];y=np.arctan2(d[0],d[2])
    elif n in('run','walk','wback'):w=yawof(X)[a:b];y=np.arctan2(np.sin(w).mean(),np.cos(w).mean())
    else:y=yawof(X)[a]
    r=Ro.from_euler('y',-y);s=slice(a,b+1);N=b-a+1;P={j:r.apply(X[j][s]) for j in X};o0=P['Hips'][0]*[1,0,1]
    # torso frames from joint places, which every recording shares
    def frame(up,left):
        u=nz(up);l=nz(left-(left*u).sum(1)[:,None]*u);f=np.cross(l,u);return Ro.from_matrix(np.stack([l,u,f],2))
    pel=frame(P['Spine1']-P['Hips'],P['LeftUpLeg']-P['RightUpLeg']);che=frame(P['Neck']-P['Spine'],P['LeftArm']-P['RightArm']);hea=r*O['Head'][s]
    F=np.concatenate([pel.as_quat(),che.as_quat(),hea.as_quat()]+[nz(P[v]-P[u]) for u,v in LB]+[P['Hips']-o0],1)
    for i in(0,4,8):
        for t in range(1,N):
            if (F[t,i:i+4]*F[t-1,i:i+4]).sum()<0:F[t,i:i+4]*=-1
    if n in('run','walk','wback'):# keep exactly one full step cycle and close the loop
        L=F[:,12:24];best=min(range(36,N-8),key=lambda p:np.abs(L[p:p+8]-L[:8]).mean());z=(F[best,44]-F[0,44])/best;F[:,44]-=z*np.arange(N);F[:,42]-=F[:,42].mean()
        u=np.arange(best)/best;F=np.stack([F[i]+(F[0]-F[best])*(u[i]-.5) for i in range(best)]);SP[n]=round(abs(float(z*60)),2);print(n,'cycle',best,'speed',round(z*60,2))
    F=gf(F,.8,axis=0,mode='wrap' if n in('run','walk','wback') else 'nearest');return F,c-a
if __name__=='__main__':
    import sys
    M={};B=bytearray()
    for n in C:
        if C[n][3]==0:continue
        F,c=clip(n);k=C[n][4];X_=load(C[n][0])[0] if k else None;q_=C[n][2];rr=round(float(np.hypot(*(X_[k][q_]-X_['Hips'][q_])[[0,2]])),3)+(.12 if k and 'Foot' in k else 0) if k else 0;M[n]=[len(B)//2,len(F),int(c),SP.get(n,0),rr];B.extend(np.round(F*8000).clip(-32767,32767).astype('<i2').tobytes())
        e=F[c];print(n,len(F),c,'pel h%.2f z%.2f'%(e[43],e[44]),'head',np.round(Ro.from_quat(F[0,8:12]).as_euler('YXZ',degrees=True)),'pelvis',np.round(Ro.from_quat(F[0,:4]).as_euler('YXZ',degrees=True)),'->',np.round(Ro.from_quat(F[c,:4]).as_euler('YXZ',degrees=True)),'chest',np.round(Ro.from_quat(F[c,4:8]).as_euler('YXZ',degrees=True)))
    j=json.dumps(M).encode();j+=b' '*(-len(j)%2);open('/home/claude/gd/game/data/moves.bin','wb').write(struct.pack('<I',len(j))+j+bytes(B));print(len(B))
