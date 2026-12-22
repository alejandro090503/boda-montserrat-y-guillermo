import numpy as np
from PIL import Image
e=Image.open('../boda-julieta-diaz-y-orlando-acosta/rep/encaje-rosas.webp').convert('RGBA');a=np.asarray(e).astype(float)
h,w=a.shape[:2];al=a[...,3]
g=(a[...,:3].mean(2)*al/255);best=[]
for p in range(120,700):
    d=np.abs(g[:,p:]-g[:,:-p]).mean();best.append((d,p))
best.sort();print(w,h,best[:8]);ys=np.where(al.max(1)>30)[0];print(ys[0],ys[-1])
