import numpy as np
from PIL import Image
P,B,K=100,152,3
e=Image.open('../boda-julieta-diaz-y-orlando-acosta/rep/encaje-rosas.webp').convert('RGBA').resize((600,B),Image.LANCZOS)
L=2*B+K*P;a=np.asarray(e);t=np.concatenate([a]*4,1);off=int((600-L/2)%P)+P*2;s=t[:,off:off+L].copy()
top=s[::-1].copy() # ondas hacia afuera
im=np.zeros((L,L,4),np.uint8);yy,xx=np.mgrid[:L,:L];d=np.stack([yy,L-1-yy,xx,L-1-xx]);q=d.argmin(0);band=d.min(0)<B
sides=[np.zeros((L,L,4),np.uint8) for _ in range(4)]
sides[0][:B]=top;sides[1][-B:]=top[::-1];sides[2][:,:B]=np.transpose(top,(1,0,2));sides[3][:,-B:]=np.transpose(top,(1,0,2))[:,::-1]
for i in range(4): im[(q==i)&band]=sides[i][(q==i)&band]
Image.fromarray(im).save('assets/servilleta.webp',quality=88);print(L)
e2=Image.fromarray(a);e2.save('assets/encaje.webp',quality=86)
W=Image.new('RGB',(L,L),'#4c0810');W.paste(Image.fromarray(im),(0,0),Image.fromarray(im));W.save('_src/serv-ver.jpg')
