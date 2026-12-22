import numpy as np
from PIL import Image,ImageFilter,ImageOps
import cv2
O='_src/orig/';A='assets/'
def tinta(im,lo,hi,col=(116,1,1)):
    a=np.asarray(im.convert('RGB')).astype(float); bg=np.array([np.percentile(a[...,c],85) for c in range(3)])
    d=(bg-a)[...,1]  # el vino absorbe verde
    al=np.clip((d-lo)/(hi-lo),0,1); o=np.zeros(a.shape[:2]+(4,),np.uint8);o[...,:3]=col;o[...,3]=(al*255).astype(np.uint8);return Image.fromarray(o)
def recorta(i,p=6):
    b=Image.fromarray((np.asarray(i)[...,3]>40).astype(np.uint8)*255).getbbox();return i.crop((max(0,b[0]-p),max(0,b[1]-p),b[2]+p,b[3]+p))
Image.open(O+'f2.jpg').convert('RGB').save(A+'cuadro.webp',quality=90)
f1=Image.open(O+'f1.jpg').convert('RGB');f1.save(A+'dibujo.webp',quality=88)
recorta(tinta(f1.crop((250,300,950,1080)),28,110)).save(A+'pareja-tinta.webp',quality=90)
f4=Image.open(O+'f4.jpg').convert('RGB');t=tinta(f4,26,110)
recorta(t).save(A+'monograma.webp',quality=92)
n=np.asarray(t).copy();g=n.copy();g[...,3]=0;g[500:1070,262:775,3]=n[500:1070,262:775,3];recorta(Image.fromarray(g)).save(A+'gm.webp',quality=92)
n[500:1070,262:775,3]=0;recorta(Image.fromarray(n)).save(A+'marco.webp',quality=92)
f4.crop((60,130,964,1470)).save(A+'tarjeta.webp',quality=90)
f3=Image.open(O+'f3.jpg').convert('RGB');s=1179/900
b=f3.crop((0,int(28*s),1179,int(462*s)));a=np.asarray(b).copy();h,w=a.shape[:2]
# limpia motas y difumina la sombra del borde inferior
pap=np.median(a[60:120,100:120].reshape(-1,3),0)
for x0,y0,x1,y1 in((140,340,170,362),(368,398,392,418)):
    x0,y0,x1,y1=[int(v*s) for v in(x0,y0,x1,y1)];oy=int(28*s);a[y0-oy:y1-oy,x0:x1]=np.median(a[y0-oy:y1-oy,x0-30:x0-5].reshape(-1,3),0)
m=(cv2.GaussianBlur(a,(0,0),1.5).min(2)>222).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
k,l,st,_=cv2.connectedComponentsWithStats(m);i=1+np.argmax(st[1:,4]);m=(l==i).astype(np.uint8)
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);M=np.zeros_like(m);cv2.drawContours(M,c,-1,255,-1);M=cv2.GaussianBlur(cv2.erode(M,np.ones((3,3))),(0,0),1)
Image.fromarray(np.dstack([a,M])).save(A+'boleto.webp',quality=92);print(w,h,M.mean())
recorta(tinta(f3.crop((int(80*s),int(226*s),int(596*s),int(362*s))),30,100)).save(A+'manos.webp',quality=92)
# tapiz William Morris «Willow Bough» 1887 (The Met, CC0)
W=Image.open('_src/willow.jpg').convert('L').crop((20,40,1080,1630)).resize((1080,1620))
for n,(d,u,lz) in {'vino':((74,3,8),(52,2,6),(100,14,18)),'olivo':((70,88,54),(54,70,42),(92,112,72))}.items():
    x=np.asarray(W).astype(float)/255; x=np.clip((x-.35)/.6,0,1)[...,None]
    im=np.array(lz)*(1-x)+np.array(d)*x
    im=np.where(x<.35,im*.88+np.array(u)*.12,im)
    r=np.random.default_rng(3).normal(0,2.2,im.shape[:2])[...,None]
    Image.fromarray(np.clip(im+r,0,255).astype(np.uint8)).save(A+f'tapiz-{n}.webp',quality=74)
# siluetas de papel recortado
for f,n in(('../boda-beatriz-y-mario/dama-zh.png','dama'),('../boda-beatriz-y-mario/caballero-zh.png','caballero')):
    i=Image.open(f).convert('RGBA');i.thumbnail((600,760));al=np.asarray(i)[...,3];al=np.where(al>110,255,0).astype(np.uint8);al=cv2.GaussianBlur(cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((7,7))),(0,0),1.2)
    o=np.zeros(al.shape+(4,),np.uint8);o[...,:3]=(84,4,10);o[...,3]=al;Image.fromarray(o).save(A+f'silueta-{n}.webp',quality=92)
import qrcode
q=qrcode.QRCode(border=1,box_size=12,error_correction=qrcode.ERROR_CORRECT_M);q.add_data('https://boda-montserrat-y-guillermo.vercel.app/album');q.make_image(fill_color='#5a0509',back_color='#fffdf8').save(A+'qr-album.png')
import shutil
for f in('anillos','arco','coctel','cena'): shutil.copy(f'../boda-jesus-y-carmen/assets/ico-{f}.png',A)
for f in('flare.webp','flare-mini.webp','borla-oro.webp','medallon-olivo.webp','papel.jpg'): shutil.copy('../boda-jesus-y-carmen/assets/'+f,A)
