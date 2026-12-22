"""face shapes for every fighter: MakeHuman (public domain) expression units, carried to each skin by its picture coordinates, which all fighters share"""
import os,sys,pickle,numpy as np
from scipy.spatial import cKDTree
P='/home/claude/gd/expr.pkl'
EX='expression/units/caucasian/'
both=lambda s,k:[(s.replace('@',q),k) for q in('left','right')]
SH=dict(
 smile=[('mouth-corner-puller',1.25),('mouth-elevation',.12)]+both('eye-@-closure',.2),
 anger=both('eyebrows-@-down',1.25)+both('eye-@-slit',.55)+[('nose-compression',.55),('mouth-compression',.25)]+both('nose-@-dilatation',.7),
 lift=both('eyebrows-@-up',1.15)+both('eye-@-opened-up',.55),
 oo=[('mouth-pursing',.55),('mouth-protusion',.5)],
 frown=[('mouth-depression',1.),('mouth-depression-retraction',.45)])
def make():
    os.chdir('/home/claude/g');sys.path.insert(0,'/home/claude/g');from person import V,add,SV,SUV,SQ,sub
    old=dict(blink=both('eye-@-closure',1),effort=[('mouth-upward-retraction',1.3),('mouth-retraction',.7)]+both('nose-@-elevation',1)+both('eyebrows-@-down',1)+both('eye-@-closure',.12),pain=both('eye-@-closure',.72)+[('mouth-retraction',1.5),('neck-platysma',1),('nose-compression',.8)]+both('eyebrows-@-inner-up',1.3))
    D=[]
    for n,L in {**old,**SH}.items():
        z=np.zeros_like(V)
        for t,k in L:add(z,EX+t,k)
        D.append(z)
    D=np.concatenate(D,1);A=sub(V[SV],SQ,np.concatenate([SUV,D[SV]],1))[2]
    pickle.dump((A[:,:2],A[:,2:].astype(np.float32)),open(P,'wb'));os.chdir('/home/claude/gd')
if not os.path.exists(P):make()
UV,DD=pickle.load(open(P,'rb'));KT=cKDTree(UV)
def shapes(uv):
    d,i=KT.query(uv);return DD[i].reshape(len(uv),-1,3),d.max()
NEW=list(SH)
if __name__=='__main__':print(UV.shape,DD.shape,[round(float(np.abs(DD[:,k*3:k*3+3]).max()),3) for k in range(8)])
