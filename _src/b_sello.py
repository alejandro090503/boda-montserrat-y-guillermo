import cv2,numpy as np,glob,subprocess,os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
fs=sorted(glob.glob('_src/fr/*.png'))[:113]
F=list(ThreadPoolExecutor(4).map(cv2.imread,fs))
c0=(360,640);R=132
sift=cv2.SIFT_create(1500)
def feats(im,c):
    m=np.zeros(im.shape[:2],np.uint8);cv2.circle(m,(int(c[0]),int(c[1])),R-6,255,-1);return sift.detectAndCompute(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),m)
# centro real del sello en el cuadro 0: borde dorado
hsv=cv2.cvtColor(F[0],cv2.COLOR_BGR2HSV);g=((hsv[...,0]>12)&(hsv[...,0]<35)&(hsv[...,2]>90)).astype(np.uint8);g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((25,25)));k,l,st,ce=cv2.connectedComponentsWithStats(g);i=1+np.argmax(st[1:,4]);x,y,w,h=st[i][:4];c0=(x+w/2,y+h/2);print('sello',c0,w,h)
if os.path.exists('_src/P.npy'): P=np.load('_src/P.npy')
else:
    T=[np.eye(3)];pk,pd=feats(F[0],c0);bf=cv2.BFMatcher();acc=np.eye(3)
    K0,D0=pk,pd
    for n in range(1,len(F)):
        c=acc@np.array([*c0,1]);k2,d2=feats(F[n],c);best=None
        for (ka,da,base) in((pk,pd,acc),):
            ms=[a for a,b in bf.knnMatch(da,d2,k=2) if a.distance<.8*b.distance]
            M,inl=cv2.estimateAffinePartial2D(np.float32([ka[m.queryIdx].pt for m in ms]),np.float32([k2[m.trainIdx].pt for m in ms]),ransacReprojThreshold=1.5)
        if M is None: M=np.eye(3)[:2]
        acc=np.vstack([M,[0,0,1]])@acc;T.append(acc.copy());pk,pd=k2,d2
    P=np.array([[t[0,2],t[1,2],t[0,0],t[1,0]] for t in T])
    from numpy import convolve
    pad=np.pad(P,((2,2),(0,0)),'edge');P=np.stack([convolve(pad[:,j],np.ones(5)/5,'valid') for j in range(4)],1)
    np.save('_src/P.npy',P)
# relieve con SU monograma
gm=np.asarray(Image.open('assets/gm.webp').convert('RGBA'))[...,3];gh,gw=gm.shape
H=112;W=int(gw*H/gh);gm=cv2.resize(cv2.GaussianBlur(gm,(0,0),2),(W,H),interpolation=cv2.INTER_AREA);gm=cv2.dilate(gm,np.ones((2,2)))
hh,ww=F[0].shape[:2];alt=np.zeros((hh,ww),np.float32);cx,cy=c0[0]-3,c0[1]+0;ox,oy=int(cx-W/2),int(cy-H/2);alt[oy:oy+H,ox:ox+W]=gm/255.
yy,xx=np.mgrid[:hh,:ww];rr=np.hypot(xx-cx,yy-cy);disco=np.clip((65-np.hypot(xx-c0[0],yy-c0[1]))/6,0,1).astype(np.float32)
os.makedirs('_src/fo',exist_ok=True)
rng=np.random.default_rng(1);gr=cv2.GaussianBlur(rng.normal(0,1,(hh,ww)).astype(np.float32),(0,0),1.1);gr/=gr.std()
def pinta(n):
    im=F[n]
    tx,ty,a,b=P[n];M=np.float32([[a,-b,tx],[b,a,ty]])
    A=cv2.warpAffine(alt,M,(ww,hh));D=cv2.warpAffine(disco,M,(ww,hh));G=cv2.warpAffine(gr,M,(ww,hh))
    f=im.astype(np.float32)
    # fondo liso: plano ajustado al oro del disco
    ys,xs=np.where(D>.3);X=np.c_[xs-xs.mean(),ys-ys.mean(),np.ones(len(xs))];base=f.copy()
    reg=f[ys,xs]
    for ch in range(3):
        v=reg[:,ch];w_=np.abs(v-np.median(v))<28;co,*_=np.linalg.lstsq(X[w_],v[w_],rcond=None);base[ys,xs,ch]=X@co+G[ys,xs]*2.6
    o=f*(1-D[...,None])+base*D[...,None]
    s=cv2.GaussianBlur(A,(0,0),1.1);gx=cv2.Sobel(s,cv2.CV_32F,1,0);gy=cv2.Sobel(s,cv2.CV_32F,0,1)
    lz=np.clip(gx+gy*1.2,-1,1)[...,None];lum=o.mean(2,keepdims=True)
    br=np.float32([[[128,196,240]]]);br=np.maximum(br,o)
    o=o+(br-o)*.72*np.clip(lz,0,1);o=o*(1-np.clip(-lz,0,1)*np.float32([[[.62,.42,.26]]])*(.6+.5*lum/255))
    so=cv2.warpAffine(cv2.GaussianBlur(A,(0,0),2.2),np.float32([[1,0,3],[0,1,3.5]]),(ww,hh))*(1-A);o*=1-so[...,None]*np.float32([[[.5,.38,.27]]])
    o*=1-A[...,None]*np.float32([[[.16,.07,.02]]])
    cv2.imwrite(f'_src/fo/f{n:03d}.png',np.clip(o,0,255).astype(np.uint8),[16,1])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as e: list(e.map(pinta,range(len(F))))
subprocess.run('ffmpeg -v error -y -framerate 24 -i _src/fo/f%03d.png -an -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -movflags +faststart assets/sobre.mp4',shell=True)
a=cv2.imread('_src/fo/f000.png');cv2.imwrite('assets/sobre-poster.jpg',a,[1,88]);cv2.imwrite('assets/sobre-fin.jpg',cv2.imread('_src/fo/f112.png'),[1,88])
def cr(n):
    t=P[n];q=np.array([[t[2],-t[3]],[t[3],t[2]]])@np.array(c0)+t[:2];return cv2.copyMakeBorder(cv2.imread(f'_src/fo/f{n:03d}.png'),200,200,200,200,cv2.BORDER_CONSTANT)[int(q[1])+30:int(q[1])+370,int(q[0])+30:int(q[0])+370]
cv2.imwrite('_src/sello-ver.jpg',np.hstack([cr(n) for n in(0,35,50,70,112)]))
# lacre suelto con transparencia
x0,y0=int(c0[0]-160),int(c0[1]-160);p=a[y0:y0+320,x0:x0+320];gc=np.zeros((320,320),np.uint8);bg=np.zeros((1,65));fg=np.zeros((1,65));gc[:]=2;cv2.circle(gc,(160,160),145,3,-1);cv2.circle(gc,(160,160),110,1,-1);gc[np.hypot(*(np.mgrid[:320,:320]-160))>150]=0
cv2.grabCut(p,gc,None,bg,fg,6,cv2.GC_INIT_WITH_MASK);m=np.where((gc==1)|(gc==3),255,0).astype(np.uint8);m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(31,31))),(0,0),1.2)
Image.fromarray(np.dstack([cv2.cvtColor(np.clip(p*1.12,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB),m])).save('assets/lacre-oro.webp',quality=92)
