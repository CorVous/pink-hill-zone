import numpy as np,sys
from scipy.ndimage import convolve
O=np.fromfile(sys.argv[1],'f4').reshape(60,16,28,13);A=O[...,:12].astype('f4');L=A[...,:3].mean(-1);ok=(O[...,12]<.25)&(L>.02)
print('filled in walls and ground: %.0f%%'%(100*(~ok).mean()))
k=np.ones((3,3,3));f=ok.copy();V=np.where(ok[...,None],A,0)
while not f.all():
    c=convolve(f.astype(float),k,mode='constant');g=(~f)&(c>0)
    for h in range(12):
        s=convolve(V[...,h]*f,k,mode='constant');V[...,h]=np.where(g,s/np.maximum(c,1),V[...,h])
    f|=g
# keep one-sided light from going negative on the far side
l0=np.maximum(V[...,:3],1e-4)
for c in range(3):
    d=V[...,3+c*3:6+c*3];m=np.linalg.norm(d,axis=-1)/l0[...,c];V[...,3+c*3:6+c*3]=d*np.minimum(1,.95/np.maximum(m,1e-5))[...,None]
P=np.pad(V,((1,1),(1,1),(1,1),(0,0)),'edge') # z y x
r=P[...,3:6];g=P[...,6:9];b=P[...,9:12];T=np.zeros((3,)+P.shape[:3]+(4,),'f4')
T[0,...,:3]=P[...,:3];T[0,...,3]=r[...,2]
for i,ax in((1,0),(2,1)):T[i,...,0]=r[...,ax];T[i,...,1]=g[...,ax];T[i,...,2]=b[...,ax]
T[1,...,3]=g[...,2];T[2,...,3]=b[...,2];T.tofile(sys.argv[2]);V.astype('f4').tofile('probes.f32')
