import numpy as np,cv2
from PIL import Image,ImageOps
from rembg import remove,new_session
S=new_session('isnet-general-use');O='_src/orig/'
def tapa(m,c):
    if not c: return m
    p=np.pad(m,c*2);q=cv2.morphologyEx(p,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(2*c+1,2*c+1)))[2*c:-2*c,2*c:-2*c]
    inv=(q<100).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(inv);h,w=q.shape
    for i in range(1,k):
        x,y,ww,hh,ar=st[i]
        if x>0 and y>0 and x+ww<w and y+hh<h: q[l==i]=255
    return cv2.GaussianBlur(q,(0,0),1.2)
def corte(f,box=None,mw=900,cie=0):
    i=Image.open(O+f).convert('RGB');i=i.crop(box) if box else i
    r=remove(i,session=S,post_process_mask=True);a=np.asarray(r)[...,3];k,l,st,_=cv2.connectedComponentsWithStats((a>100).astype(np.uint8));j=1+np.argmax(st[1:,4]);m=np.where(l==j,a,0).astype(np.uint8);m=tapa(m,cie);o=np.dstack([np.asarray(i),m]);o[...,3]=m;r=Image.fromarray(o);r=r.crop(Image.fromarray(m).getbbox());r.thumbnail((mw,mw));return r
def sticker(r,n,b=16,tam=640):
    r=r.copy();r.thumbnail((tam,tam));p=b+34;W=Image.new('RGBA',(r.width+2*p,r.height+2*p));W.paste(r,(p,p),r);a=np.asarray(W)[...,3]
    m=cv2.dilate((a>90).astype(np.uint8)*255,cv2.getStructuringElement(2,(2*b+1,2*b+1)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41)));m=cv2.GaussianBlur(m,(0,0),4);m=np.clip((m.astype(float)-110)/36*255,0,255).astype(np.uint8)
    base=np.dstack([np.full(a.shape,v,np.uint8) for v in(255,253,248)]+[m]);B=Image.fromarray(base);B.alpha_composite(W);B.save(f'assets/sticker-{n}.webp',quality=88);return B
c={'lori':corte('f6.jpg'),'benito1':corte('f7.jpg',cie=14),'benito2':corte('f9.jpg',cie=8),'benito3':corte('f10.jpg'),'fam':corte('f5.jpg',cie=26)}
B=[sticker(v,k) for k,v in c.items()]
W=Image.new('RGB',(2000,460),'#5a1018')
for i,b in enumerate(B): b=b.copy();b.thumbnail((390,440));W.paste(b,(i*400,5),b)
W.save('_src/stickers.jpg')
for k in c: c[k].save(f'_src/corte-{k}.png')
