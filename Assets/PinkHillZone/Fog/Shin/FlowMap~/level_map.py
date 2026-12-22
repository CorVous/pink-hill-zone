# Where fog would lie level, and how high: ShinLevel.asset's data (level.bin). Needs g2048.npy (see flow_map.py).
# Valleys that lead somewhere carry a slow river of it: flat from side to side, sloping only along the valley, waist deep in the middle.
# In each dip its top is flat: no higher than the dip's rim, where it would run over, and at most WAIST above the lowest ground there.
import numpy as np,sys
from scipy.ndimage import gaussian_filter as G,zoom,maximum_filter,minimum_filter,distance_transform_edt
WAIST,R=1.0,32.0          # m; dips up to twice R across are filled
h=np.load('g2048.npy').astype(float);isl=np.isfinite(h)&(h>-23.5);i=distance_transform_edt(~np.isfinite(h),return_distances=False,return_indices=True);h=h[tuple(i)]
N=1024;z=h.reshape(N,2,N,2).mean((1,3));S=1200/N
def disc(r):k=int(np.ceil(r/S));a,b=np.mgrid[-k:k+1,-k:k+1];return a*a+b*b<=(r/S)**2
def far(f,a,r):                 # a disc of radius r, in quick small steps
    n=4
    for _ in range(n):a=f(a,footprint=disc(r/n))
    return a
rim=far(minimum_filter,far(maximum_filter,z,R),R)
low=far(minimum_filter,z,R)
# Across a valley the smoothed ground is flat where the ground itself is bowed. Deep valleys are filled from the floor up, not to the brim.
def river(s):
    d=G(z,s/S)-z;hz,hx=np.gradient(G(z,4/S),S);xz=np.gradient(hx,S);zx=np.gradient(hz,S)
    a,b,c=xz[1],zx[0],xz[0];bow=(a+b)/2+np.hypot((a-b)/2,c)          # how sharply the ground bows up across the valley (1/m)
    # Walk off sideways until the ground is waist high: that is where the river's edge lies. In between the top is flat.
    fl=far(minimum_filter,z+0.0,9.0)+WAIST;return np.where(bow>.002,np.minimum(fl,z+np.clip(d,0,None)*2.2),z-1)
level=G(np.maximum(np.minimum(rim,low+WAIST),np.maximum(river(9),river(16))),2.0/S)
np.clip((level+40)/100*65535,0,65535).round().astype('<u2').tofile('level.bin')
if __name__=='__main__':
    p=np.clip(zoom(level,2,order=1,grid_mode=True,mode='nearest')-h-.06,0,None);X,Z=np.meshgrid(*(2*[(np.arange(2048)+.5)/2048*1200-600]));m=isl&(np.hypot(X,Z)<480)
    print('share of ground with a pool over .2 m',(p[m]>.2).mean().round(3),'.5 m',(p[m]>.5).mean().round(3),'.8 m',(p[m]>.8).mean().round(3),'deepest',p[m].max().round(2))
    gz,gx=np.gradient(h,1200/2048);tz,tx=np.gradient(h+p,1200/2048);q=m&(p>.4);print('in pools: ground slope',np.median(np.hypot(gx,gz)[q]).round(3),'top slope',np.median(np.hypot(tx,tz)[q]).round(3))
    from PIL import Image
    sh=np.clip(.6-.9*gx+.9*gz,0,1);c=np.dstack([sh*(1-p*.8),sh*(1-p*.4),sh*(1-p)+p]);Image.fromarray((np.clip(c,0,1)*255).astype('u1')[::-1]).resize((1200,1200)).save('z.jpg')
    np.save('pool.npy',p.astype('f4'))
    from scipy.ndimage import label
    l,n=label(p>.6);s=np.bincount(l.ravel())[1:];o=np.argsort(-s)[:40]
    for k in o:
        a,b=np.where(l==k+1);x,zz=b.mean()*1200/2048-600,a.mean()*1200/2048-600
        if np.hypot(x,zz)<330:print(int(x),int(zz),'m2',int(s[k]*.343),end=' | ')
