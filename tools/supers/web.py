import base64,glob,os,shutil,json
S='/home/claude/sup/out/';O='/home/claude/clash-of-centuries/a/';sz={};kit=[]
for f in glob.glob(S+'*.sup'):
    k=os.path.basename(f)[:-4];b=base64.b64encode(open(f,'rb').read());sz[k]=len(b)
    if len(b)<52000:kit.append(k+' '+b.decode())  # small pieces share one file
    else:open(O+'s_'+k+'.txt','wb').write(b)
open(O+'s_kit.txt','w').write('\n'.join(sorted(kit)))
G='/home/claude/gd/game/sup/'
os.makedirs(O+'i',exist_ok=True)
import subprocess
subprocess.run(['convert',G+'puff.png',O+'puff.png']);shutil.copy(G+'map.jpg',O+'map.jpg')
for f in glob.glob(G+'i/*.png'):subprocess.run(['convert',f,'-quality','88',O+'i/'+os.path.basename(f)[:-4]+'.webp'])
J=open('/home/claude/gd/game/data/journey.json').read();open(O+'journey.js','w').write('/* the adventure: eras, stops, weapons and lines. the story is invented, the facts on the memory pages are real */\nconst JOURNEY='+J+';\n')
print(sum(sz.values())/1e6,len(sz))
import re
p=O+'super.js';s=open(p).read();s=re.sub(r"const KIT=new Set\('[^']*'","const KIT=new Set('"+' '.join(sorted(l.split(' ',1)[0] for l in kit))+"'",s);open(p,'w').write(s)
