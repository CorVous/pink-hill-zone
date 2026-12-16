import numpy as np,struct;from PIL import Image;from scipy.spatial import cKDTree;from lan import *
I=lambda f:np.asarray(Image.open(f).convert('RGB'),float)/255
def one(p):
    b,w=I(p+'b.png'),I(p+'w.png');return np.clip(1-(w-b).mean(-1),0,1),b
q=lambda M:M[:M.shape[0]//4*4].reshape(-1,4,192,4).mean((1,3))
for k in('O1','O2','N1','N2','C'):
    r=[]
    for a in range(7):
        A,B=one(f'lant/{a}_L0')[0],one(f'lant/{a}_{k}')[0];A,B=(q(M[330:] if a<6 else M) for M in(A,B));r.append(np.minimum(A,B).sum()/np.maximum(A,B).sum())
    print(k,'roots vs near roots, 6 sides',np.round(r[:6],2),'from above',round(r[6],2))
def samp(V,T,n=200000):
    p=V[T][:,:,:3];a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);g=np.random.default_rng(0);i=g.choice(len(T),n,p=a/a.sum());u=np.sort(g.random((n,2)),1);w=np.c_[u[:,0],u[:,1]-u[:,0],1-u[:,1]];return (p[i]*w[...,None]).sum(1)
def rd(f):
    b=open(f,'rb').read();nv,ni=struct.unpack_from('ii',b);return np.frombuffer(b,np.float32,nv*22,8+4*ni).reshape(nv,22),np.frombuffer(b,np.int32,ni,8).reshape(-1,3)
A=samp(*loadl('lan_frame0'));A=A[(A[:,1]<15)&(A[:,1]>-12)]
for n,(V,T) in dict(old_collider=loadl('lan_frame2'),new_collider=rd('newl/lan_rootcol.bin')).items():
    B=samp(V,T);d1=cKDTree(B).query(A)[0];d2=cKDTree(A).query(B[(B[:,1]<14)&(B[:,1]>-11)])[0];print(n,'root to collider: median %.2f, 95%% %.2f, worst %.2f m; collider to root: 95%% %.2f, worst %.2f'%(np.median(d1),np.percentile(d1,95),d1.max(),np.percentile(d2,95),d2.max()))
t=[]
for a in(1,6):t.append(np.hstack([one(f'lant/{a}_{k}')[1] for k in('L0','O2','N1','N2')]+[np.dstack([one(f'lant/{a}_L0')[0],one(f'lant/{a}_{k}')[0],one(f'lant/{a}_{k}')[0]]) for k in('O2','N2')]))
Image.fromarray(np.uint8(np.vstack(t)*255)).resize((1920,640)).save('L.png')
