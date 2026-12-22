# same wall, same spot, same dye: one shade
from uvm import *
U=uvs();C=cols()[:,:,:3].astype(float)/255;mt=np.array([meta[(int(k//64),int(k%64))][3] for k in uk])[inv]
lay=np.nan_to_num(U[:,0,2],nan=-1).round().astype(int);n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-12)[:,None];E=np.stack([np.linalg.norm(v[:,(i+1)%3]-v[:,i],axis=1) for i in range(3)],1).max(1)
b=np.nonzero((((mt=='WovenPlant')&(lay>=1)&(lay<=6))|((mt=='WovenCord')&(lay==7)))&(np.abs(n[:,1])<.5)&(A>.01)&(A/np.maximum(E,1e-9)>.08))[0]
P=np.round(v[b].reshape(-1,3)*200).astype(np.int64);key=np.repeat(al['r'][b].astype(np.int64)*64+lay[b],3);c=C[b].reshape(-1,3);N_=np.repeat(n[b],3,0)
_,g=np.unique(np.c_[P,key],axis=0,return_inverse=True);g=g.ravel();o=np.argsort(g,kind='stable');st=np.r_[0,np.nonzero(np.diff(g[o]))[0]+1,len(o)]
m=np.ones(len(c));lum=c.max(1);hue=c/np.maximum(lum,1e-6)[:,None];cnt=0
for a,e in zip(st[:-1],st[1:]):
    if e-a<2: continue
    i=o[a:e]
    if np.ptp(lum[i])<.025: continue
    W=(N_[i]@N_[i].T>.8)&(np.abs(hue[i][:,None]-hue[i][None]).max(2)<.06);t=(W*lum[i][None]).sum(1)/W.sum(1);m[i]=t/np.maximum(lum[i],1e-6);cnt+=1
print('corner groups',cnt,'pct',np.percentile(m[m!=1],[1,10,50,90,99]).round(2))
kk=al['r'].astype(np.int64)*64+al['s'];uu,s0=np.unique(kk,return_index=True);prim=np.arange(len(al))-s0[np.searchsorted(uu,kk)]
q=np.zeros(len(m),np.dtype([('r','<i4'),('s','<i4'),('c','<i4'),('m','<f4')]));q['r'],q['s'],q['c'],q['m']=np.repeat(r_[b],3),np.repeat(s_[b],3),(prim[b][:,None]*3+np.arange(3)).ravel(),m
with open('col_weld.bin','wb') as f: np.int32(len(q)).tofile(f);q.tofile(f)
