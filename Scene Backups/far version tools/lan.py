import numpy as np,struct
def loadl(n):
    b=open(f'mesh/{n}.bin','rb').read();nv,ni=struct.unpack_from('ii',b);return np.frombuffer(b,np.float32,nv*22,8+4*ni).reshape(nv,22).copy(),np.frombuffer(b,np.int32,ni,8).reshape(-1,3).copy()
def parts(V,T):
    "pieces by shared vertices, in order"
    n=len(V);p=np.arange(n)
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    g=coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(n,n));k,l=cc(g,False);return k,l
