import numpy as np,struct
def load(n,l):
    b=open(f'mesh/{n}_{l}.bin','rb').read();nv,ns=struct.unpack_from('ii',b);o=8;S=[]
    for s in range(ns):
        k,=struct.unpack_from('i',b,o);S.append(np.frombuffer(b,np.int32,k,o+4).reshape(-1,3));o+=4+4*k
    return np.frombuffer(b,np.float32,nv*16,o).reshape(nv,16),S
def comps(V,T):
    _,w=np.unique(V[:,:3].round(4),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def f(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for a,b,c in w[T]:
        a,b,c=f(a),f(b),f(c);p[b]=a;p[f(c)]=a
    r=np.array([f(x) for x in w[T[:,0]]]);return np.unique(r,return_inverse=True)[1]
