import numpy as np, json, os, functools
D=os.environ.get('MAKEHUMAN','makehuman')+'/makehuman/data/'
V=[];VT=[];FQ=[];FT=[];FG=[];g=''
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f':
        q=[x.split('/') for x in p[1:]]
        if len(q)==3:q.append(q[2])
        FQ.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]);FG.append(g)
V=np.array(V);VT=np.array(VT);FQ=np.array(FQ);FT=np.array(FT);FG=np.array(FG)
SK=json.load(open(D+'rigs/default.mhskel'));WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
@functools.lru_cache(None)
def tgt(path):
    a=np.array([[float(x) for x in l.split()] for l in open(D+'targets/'+path+'.target') if l.strip() and l[0]!='#'])
    if len(a)==0:return np.zeros(0,int),np.zeros((0,3))
    return a[:,0].astype(int),a[:,1:4]
def add(v,path,w):
    if w==0:return
    i,d=tgt(path);v[i]+=d*w
def morph(sex='male',old=0,race=(('caucasian',1),),muscle=.5,weight=.5,height=0,prop=.6,det={}):
    v=V.copy();ages=[('young',1-old),('old',old)]
    m=[('minmuscle',max(0,1-2*muscle)),('averagemuscle',1-abs(2*muscle-1)),('maxmuscle',max(0,2*muscle-1))]
    w=[('minweight',max(0,1-2*weight)),('averageweight',1-abs(2*weight-1)),('maxweight',max(0,2*weight-1))]
    for a,aw in ages:
        for r,rw in race: add(v,f'macrodetails/{r}-{sex}-{a}',aw*rw)
        for mn,mw in m:
            for wn,ww in w:
                k=aw*mw*ww
                if k: 
                    add(v,f'macrodetails/universal-{sex}-{a}-{mn}-{wn}',k)
                    if height: add(v,f'macrodetails/height/{sex}-{a}-{mn}-{wn}-{"max" if height>0 else "min"}height',k*abs(height))
                    add(v,f'macrodetails/proportions/{sex}-{a}-{mn}-{wn}-idealproportions',k*prop)
    for k,x in det.items():
        if k[:2]=='*/': pass
        if '/@' in k:
            for s in 'lr': add(v,k.replace('@',s+'-'),x)
        else: add(v,k,x)
    return v
def joint(v,n): return v[SK['joints'][n]].mean(0)
def bone(v,b): return joint(v,SK['bones'][b]['head']),joint(v,SK['bones'][b]['tail'])
def grp(n): return FG==n
