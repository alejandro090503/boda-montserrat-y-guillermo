import cv2,numpy as np
from PIL import Image,ImageDraw
# monograma sin restos del marco: solo componentes grandes
g=np.asarray(Image.open('assets/gm.webp').convert('RGBA')).copy();k,l,st,_=cv2.connectedComponentsWithStats((g[...,3]>40).astype(np.uint8))
print([tuple(s) for s in st[1:] if s[4]>60])
big=1+np.argmax(st[1:,4]);keep=np.zeros(l.shape,np.uint8)
X0,Y0,W0,H0,A0=st[big]
for i in range(1,k):
    if st[i][4]>.18*A0: keep[l==i]=1
g[...,3]=np.where(cv2.dilate(keep,np.ones((5,5)))>0,g[...,3],0);i=Image.fromarray(g);i=i.crop(i.getchannel('A').getbbox());i.save('assets/gm.webp',lossless=True);print('gm',i.size)
# boleto con troquel limpio
o=np.asarray(Image.open('_src/orig/f3.jpg').convert('RGB')).astype(np.float32)
pap=np.median(o[60:90,130:300].reshape(-1,3),0);print(pap)
for x0,y0,x1,y1 in((185,482,225,515),(180,595,1179,655)): o[y0:y1,x0:x1]=pap
C=np.ones((569,1179,3),np.float32)*pap
src=o[37:606];m=np.zeros((569,1179),np.float32);m[22:502,62:1118]=1;m=cv2.GaussianBlur(m,(0,0),6)[...,None]
C=C*(1-m)+src*m
S=4;M=Image.new('L',(1179*S,569*S),0);d=ImageDraw.Draw(M);d.rectangle((6*S,4*S,1173*S,565*S),fill=255)
def q(x,y,r):d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=0)
for x in(6,788,1173):
    for y in(4,565): q(x,y,38)
for x in(6,1173):
    q(x,284,36)
    for y in list(range(62,240,22))+list(range(330,515,22)): q(x,y,8)
M=M.resize((1179,569),Image.LANCZOS)
Image.fromarray(np.dstack([np.clip(C,0,255).astype(np.uint8),np.asarray(M)])).save('assets/boleto.webp',quality=92)
# lino
r=np.random.default_rng(4);n=260;a=r.normal(0,1,(n,n));h=cv2.GaussianBlur(np.tile(a,(3,3)),(0,0),sigmaX=5,sigmaY=.7)[n:2*n,n:2*n];v=cv2.GaussianBlur(np.tile(r.normal(0,1,(n,n)),(3,3)),(0,0),sigmaX=.7,sigmaY=5)[n:2*n,n:2*n]
t=(h/h.std()+v/v.std())*1.9;Image.fromarray(np.clip(np.array([251,246,236])+t[...,None],0,255).astype(np.uint8)).save('assets/lino.webp',quality=80)
# sticker del monograma
s=420;B=Image.new('RGBA',(s*2,s*2));d=ImageDraw.Draw(B);d.ellipse((6,6,834,834),fill=(255,253,248,255));d.ellipse((44,44,796,796),fill=(116,1,1,255));d.ellipse((66,66,774,774),outline=(210,176,106,255),width=5)
gg=i.copy();gg.thumbnail((470,470));W=Image.new('RGBA',gg.size,(247,231,206,255));W.putalpha(gg.getchannel('A'));B.alpha_composite(W,((840-gg.width)//2,(840-gg.height)//2));B.resize((s,s),Image.LANCZOS).save('assets/sticker-gm.webp',quality=90)
