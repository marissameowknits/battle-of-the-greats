import base64,os,subprocess,re,json,numpy as np
from shot import *
OUT='/home/claude/gd/game/snd/';os.makedirs(OUT,exist_ok=True)
s=open('repo/a/sound.js').read().replace("A.state==='running'","true").replace("while(next<now()+.22)","while(step<(window.LIM||0))").replace("setInterval(()=>{try{sched()}catch(e){}},70)","0").replace("return{init,","return{sched_:()=>sched(),set_:(c)=>{cur=c;step=0;next=0.02},bed_:c=>{cur=c;place(c)},cr_:(v,d)=>crowd(v,d),gs_:()=>gasp(),kn:KIND,su:SUP,init,").replace("const SND","window.SND")
s=s.replace("if(next<now()-.3)next=now()+.05;","")
R='''async([kind,name,dur,src])=>{const SR=44100;let ctx;window.AudioContext=function(){return ctx=new OfflineAudioContext(2,Math.ceil(SR*dur),SR)};(0,eval)(src);SND.init();const T=SND.TH;
 if(kind==='sfx'){const a={whoosh:[1],punch:[1],kick:[1],blade:[1]}[name];if(name==='cheer')SND.cr_(1.2,2);else if(name==='gasp')SND.gs_();else if(name.startsWith('step_'))SND.S.step(name.slice(5));else SND.S[name](...(a||[]))}
 if(kind==='mus'){window.LIM=256;SND.set_(name);SND.sched_()}
 if(kind==='bed')SND.bed_(name);
 const b=await ctx.startRendering();const o=new Int16Array(b.length*2),l=b.getChannelData(0),r=b.getChannelData(1);for(let i=0;i<b.length;i++){o[i*2]=Math.max(-1,Math.min(1,l[i]))*32767;o[i*2+1]=Math.max(-1,Math.min(1,r[i]))*32767}const u=new Uint8Array(o.buffer);let q='';for(let i=0;i<u.length;i+=32768)q+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(q)}'''
def enc(a,n,ch,q):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar','44100','-ac','2','-i','-','-ac',str(ch),'-c:a','libvorbis','-q:a',str(q),OUT+n+'.ogg'],input=a.tobytes(),check=True)
with PW() as p:
    b=p.chromium.launch();g=b.new_page();g.goto(f'http://127.0.0.1:{PORT}/stview.html')
    def go(k,n,d):
        pg=b.new_page();pg.goto(f'http://127.0.0.1:{PORT}/stview.html');r=pg.evaluate(R,[k,n,d,s]);pg.close();return np.frombuffer(base64.b64decode(r),np.int16).reshape(-1,2)
    names=re.findall(r'(?:^|,)\s?(\w+):(?:\w+|\(\))=>',s[s.index('const S={'):s.index('const KIND=')],re.M);names=list(dict.fromkeys(names))+['cheer','gasp']+['step_'+x for x in('sand','snow','soil','wood','stone')]
    print(names)
    for n in names:
        if n in('step','shout'):continue
        a=go('sfx',n,4);m=np.abs(a).max(1);e=np.nonzero(m>40)[0];a=a[:(e[-1]+800 if len(e) else 4000)].copy();f=min(600,len(a));a[-f:]=a[-f:]*np.linspace(1,0,f)[:,None];enc(a,n,1,4)
    t=re.findall(r'(?:^|\s)(\w+):\{b:(\d+)',s)
    for n,bp in t:
        L=128*60/int(bp)/2;a=go('mus',n,.02+2*L+.1);i=int((.02+L)*44100);enc(a[i:i+int(L*44100)],'m_'+n,2,3);print(n,round(L,1),int(np.abs(a).max()),flush=True)
        if n not in('menu','museum'):
            a=go('bed',n,14).astype(np.float32);
            if np.abs(a).max()>30:
                c=2*44100;x=a[44100:].copy();y=x[-c:]*np.linspace(1,0,c)[:,None];x=x[:-c];x[:c]=x[:c]*np.linspace(0,1,c)[:,None]+y;enc(x.astype(np.int16),'b_'+n,1,2)
    json.dump(dict(kind=pg_ if 0 else g.evaluate("src=>{window.AudioContext=function(){return new OfflineAudioContext(2,100,44100)};(0,eval)(src);return{kind:SND.kn,sup:SND.su}}",s)),open('/home/claude/gd/game/data/snd.json','w'))
