import json,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=json.load(open('/tmp/play.json'));A='game/fonts/'
f1=ImageFont.truetype('/tmp/cap.ttf',34);f2=ImageFont.truetype('/tmp/cap.ttf',20)
cur=['','']
for a,b,t in P:
    if t:cur=t.split('|')
    if not cur[0]:continue
    L=Image.new('RGBA',(1280,720));d=ImageDraw.Draw(L);d.text((640,634),cur[0],font=f1,fill='#fff3dc',anchor='mm',stroke_width=2,stroke_fill='#140810')
    if cur[1]:d.text((640,672),'['+cur[1]+']',font=f2,fill='#f4e3c4',anchor='mm',stroke_width=2,stroke_fill='#140810')
    Y=475 if t.startswith('Fight your way') else 600
    M=np.array(L)[600:700];al=M[...,3:].astype(np.uint16);rgb=M[...,2::-1].astype(np.uint16)
    for i in range(a,b):
        q=f'cut_play/{i:05d}.jpg';im=cv2.imread(q);os.remove(q);r=im[Y:Y+100].astype(np.uint16);im[Y:Y+100]=((r*(255-al)+rgb*al)//255).astype(np.uint8);cv2.imwrite(q,im,[1,95])
