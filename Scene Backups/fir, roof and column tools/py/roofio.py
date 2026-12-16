import numpy as np
D='data/roof/'
IDX={}
for l in open(D+'index.txt',encoding='utf-8-sig'):
    f=l.strip().split('|')
    if len(f)>5:IDX[f[0]]=f
def load(n):
    b=open(D+n+'.bin','rb').read();nv,ni=np.frombuffer(b,'<i4',2);V=np.frombuffer(b,'<f4',nv*18,8).reshape(nv,18);T=np.frombuffer(b,'<i4',ni,8+nv*72).reshape(-1,3)
    return V,T
def comps(nv,T):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    e=np.r_[T[:,[0,1]],T[:,[1,2]]];return cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nv,nv)),directed=False)[1]
