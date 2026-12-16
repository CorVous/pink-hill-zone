import numpy as np,struct
def load(n):
    b=open(f'data/tree_{n}.bin','rb');nv,ns=struct.unpack('<ii',b.read(8));V=np.frombuffer(b.read(nv*48),'<f4').reshape(nv,12);S=[]
    for s in range(ns):
        k,=struct.unpack('<i',b.read(4));S.append(np.frombuffer(b.read(4*k),'<i4').reshape(-1,3))
    return V,S
def comps(nv,T):
    p=list(range(nv))
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for t in T:
        a,b,c=[f(int(i)) for i in t];p[b]=a;p[f(c)]=a
    d={}
    for t in T:d.setdefault(f(int(t[0])),[]).append(t)
    return [np.array(x) for x in d.values()]
