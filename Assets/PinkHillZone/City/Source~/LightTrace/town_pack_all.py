import numpy as np,json,sys,itertools
from scipy.ndimage import convolve
B=json.load(open('tl/boxes.json'));k3=np.ones((3,3,3))
def vol(i):
    X,Y,Z=B[i]['n'];O=np.fromfile(f'tl/r{i}.bin','f4').reshape(Z,Y,X,13);A=O[...,:12];L=A[...,:3].mean(-1);ok=(O[...,12]<.25)&(L>.02);f=ok.copy();V=np.where(ok[...,None],A,0)
    while not f.all():
        c=convolve(f.astype('f4'),k3,mode='constant');g=(~f)&(c>0)
        for h in range(12):
            s=convolve(V[...,h]*f,k3,mode='constant');V[...,h]=np.where(g,s/np.maximum(c,1),V[...,h])
        f|=g
    l0=np.maximum(V[...,:3],1e-4)
    for c in range(3):
        d=V[...,3+c*3:6+c*3];m=np.linalg.norm(d,axis=-1)/l0[...,c];V[...,3+c*3:6+c*3]=d*np.minimum(1,.95/np.maximum(m,1e-5))[...,None]
    P=np.pad(V,((1,1),(1,1),(1,1),(0,0)),'edge');r=P[...,3:6];g=P[...,6:9];b=P[...,9:12];T=np.zeros((3,)+P.shape[:3]+(4,),'f4');T[0,...,:3]=P[...,:3];T[0,...,3]=r[...,2]
    for q,ax in((1,0),(2,1)):T[q,...,0]=r[...,ax];T[q,...,1]=g[...,ax];T[q,...,2]=b[...,ax]
    T[1,...,3]=g[...,2];T[2,...,3]=b[...,2];return T,V.astype('f4'),ok
def pack(W,H,blocks):
    # extreme points, deepest first; island sits at the origin
    put=[];pts=[(0,0,0)]
    for j,(w,h,d) in blocks:
        best=None
        for p in sorted(pts,key=lambda p:(p[2]+d,p[2],p[1],p[0])):
            if p[0]+w>W or p[1]+h>H:continue
            if any(p[0]<q[0]+s[0] and q[0]<p[0]+w and p[1]<q[1]+s[1] and q[1]<p[1]+h and p[2]<q[2]+s[2] and q[2]<p[2]+d for _,q,s in put):continue
            best=p;break
        put.append((j,best,(w,h,d)));x,y,z=best;pts.remove(best);pts+=[(x+w,y,z),(x,y+h,z),(x,y,z+d),(x+w,y,0),(x,y+h,0)]
        pts=list(dict.fromkeys(pts))
    return put,max(q[2]+s[2] for _,q,s in put)
if __name__=='__main__':
    base=[((i,k),tuple(n+2 for n in b['n'])) for i,b in enumerate(B) for k in range(3)];isl=((-1,0),(146,12,438));tot=sum(np.prod(s) for _,s in base)+np.prod(isl[1]);best=None
    keys=[lambda b:(-b[1][2],-b[1][0]),lambda b:(-b[1][1],-b[1][2],-b[1][0]),lambda b:-np.prod(b[1]),lambda b:(-b[1][0],-b[1][2]),lambda b:(-b[1][1],-b[1][0],-b[1][2])]
    for key in keys:
        bl=[isl]+sorted(base,key=key)
        for W in range(146,330,6):
            for H in range(22,72,2):
                if W*H*438>(best[0] if best else 1e18):continue
                try:p,D=pack(W,H,bl)
                except TypeError:continue
                if D<=2048 and(best is None or W*H*D<best[0]):best=(W*H*D,W,H,D,p)
    v,W,H,D,p=best;print('atlas',W,H,D,'used %.0f%%'%(100*tot/v),'%.1f MB, was %.1f'%(v*8/1e6,146*12*438*8/1e6))
    json.dump(dict(W=W,H=H,D=D,p=[(j,q,s) for j,q,s in p]),open('tl/atlas.json','w'))
