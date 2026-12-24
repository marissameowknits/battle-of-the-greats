"""puts the long film together: picture order, soundtrack, captions"""
import numpy as np,subprocess,os,sys,json
F=[('film',0,120),('film',120,115),('s',0,288),('y',0,32),('film',235,115),('e',0,120),('f1',0,80),('x',0,62),('u',0,210),('v',0,120),('q',0,84),('o',0,99),('z',0,80),('m',0,96),('r',0,84),('w',0,84),('a1',0,70),('a2',0,100),('a4',0,80),('a5',0,84),('film',350,125),('film',475,105),('film',580,95)]
T=["Outside of time, there is a room full of empty pedestals.|bell rings","Fifty-three figures from history have been called to fill it.|horn blows, crowd cheers","Twenty stages, from a pirate deck to the pyramids.|brass and war drums","And the Moon. And the Berlin Wall.|slow, lonely synth","Queens and pirates. Painters and presidents. Thinkers and tyrants.|marching feet","Meet them face to face.|marimba, kora and drums","Everyone fights in their own way.|swords clash, punches land","Block at the last moment to turn an attack around.|metal rings, sharp and bright","Fill your energy, then let go of a Super.|marching feet, train whistle, waves crash","Every fighter has one of their own.|rocket roars, stone breaks, dogs bark, hooves pound","A knockout slows everything down.|deep bell","Wear new colors, and win your way to gold.|lyre and double pipes","In the adventure, the Curator throws you into the past.|glass bells, stone rumbles","Fight your way home through seven eras.|strings and a reed pipe","Ride.|hooves pound, coins ring","Run.|train whistle","Break crates for coins, and buy new weapons.|wood breaks, coins ring","Bring back the greats you freed to fight beside you.|heavy steps, metal rings","Decide who deserves to leave the stone.|stone cracks and hardens","He is waiting for you in the museum.|glass bells, keys rattle","Lose, and you turn to stone.|stone cracks","Win, and you make history.|crowd cheers","|"]
SR=44100;S='game/snd/';cache={}
def snd(n):
    if n not in cache:cache[n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',n if '/' in n else S+n+'.ogg','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
    return cache[n]
def path(s,i):return f'film/{i:04d}.jpg' if s=='film' else f'tr/{s}_{i:04d}.jpg'
def build(L):
    t=0;at=[];pics=[]
    for s,a,n in L:at.append(t);pics+=[path(s,a+i) for i in range(n)];t+=n
    A=np.zeros((int(t/30*SR)+1,2),np.float32)
    def put(x,f,v=1.):
        i=int(f/30*SR);x=x[:len(A)-i];A[i:i+len(x)]+=x*v
    def env(x,a=.12,b=.25):
        x=x.copy();k=int(a*SR);x[:k]*=np.linspace(0,1,k)[:,None];k=int(b*SR);x[-k:]*=np.linspace(1,0,k)[:,None];return x
    o=snd('open.wav') if os.path.exists('open.wav') else None
    o=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','open.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    runs=[]
    for (s,a,n),f in zip(L,at):
        if s=='film':put(env(o[int(a/30*SR):int((a+n)/30*SR)],.06,.12),f)
        m={'s':'m_arena','f1':'m_castle','f2':'m_patio','e':'m_court','x':'m_ship','q':'m_nile','o':'m_temple','f3':'m_bloom','f4':'m_night','a1':'m_nile','a2':'m_arena','a3':'m_mali','a4':'m_arena','a5':'m_museum','y':'m_moon','u':'m_arena','v':'m_berl','z':'m_museum','m':'m_nile','r':'m_mali','w':'m_plain'}.get(s)
        if m:x=snd(m);put(env(np.tile(x,(1+int(n/30*SR/len(x)),1))[:int(n/30*SR)],.1,.3),f,.55)
        if s=='s':put(snd('cheer'),f+16,.5)
        if s=='a3':put(snd('unlock'),f+3,.8)
        for l in open('/tmp/sfx_new.txt'):
            w=l.split()
            if s not in 'eo' and w[1]==s and int(w[2])<n and os.path.exists(S+w[3]+'.ogg'):
                x=snd(w[3]);p=float(w[5])
                if abs(p-1)>.02:x=x[np.clip((np.arange(int(len(x)/p))*p).astype(int),0,len(x)-1)]
                put(x,f+int(w[2]),.75*float(w[4]))
    A=np.tanh(A*1.05);return at,pics,A,t
def write(L,name):
    at,pics,A,t=build(L);miss=[p for p in pics if not os.path.exists(p)];assert not miss,(len(miss),miss[:3])
    os.makedirs('cut_'+name,exist_ok=True)
    for i,p in enumerate(pics):
        q=f'cut_{name}/{i:05d}.jpg'
        if os.path.lexists(q):os.remove(q)
        os.symlink(os.path.abspath(p),q)
    A.tofile('/tmp/%s.f32'%name);return at,t
if __name__=='__main__':
    at,t=write(F,'open');q=[[round(a/30,2),*T[i].split('|')] for i,a in enumerate(at) if T[i]];print(json.dumps(q,ensure_ascii=False),t/30)
    G=[x for x in F if x[0]!='film']+[F[-1]];at,t=write(G,'play');TT=[T[F.index(x)] for x in G];json.dump([[at[i],(at+[t])[i+1],TT[i]] for i in range(len(G))],open('/tmp/play.json','w'));print(t/30)
