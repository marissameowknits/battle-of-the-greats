"""packs each fighter's skin pictures (color + bumps) into one file per quality, and all roster faces into one"""
import os,json,struct,glob,sys
A='/home/claude/clash-of-centuries/a/';G='/home/claude/g/out/'
def pack(out,fs):
    b=[open(f,'rb').read() for _,f in fs];h=json.dumps({k:len(x) for (k,_),x in zip(fs,b)}).encode();open(out,'wb').write(struct.pack('<I',len(h))+h+b''.join(b))
NEW='fdro lbjo nixo reag kenn arms chis that gorb qeii cast amin gadd ceau'.split()
if __name__=='__main__':
    for i in NEW:
        if os.path.exists(G+i+'.txt'):
            open(A+i+'.txt','w').write(open(G+i+'.txt').read())
            for q in('','_2'):pack(A+i+q+'.pic',[('c',G+i+q+'.jpg'),('n',G+i+'n'+q+'.jpg')])
    for f in glob.glob(A+'*_2.jpg'):
        i=os.path.basename(f)[:-6]
        if not os.path.exists(A+i+'n_2.jpg'):continue
        for q in('','_2'):pack(A+i+q+'.pic',[('c',A+i+q+'.jpg'),('n',A+i+'n'+q+'.jpg')])
        for q in('','_2'):os.remove(A+i+q+'.jpg');os.remove(A+i+'n'+q+'.jpg')
    P=sorted(glob.glob(A+'p_*.jpg'))
    if P:pack(A+'faces.pic',[(os.path.basename(p)[2:-4],p) for p in P])
    print(len(P),len(glob.glob(A+'*.pic')))
