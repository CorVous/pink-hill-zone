import numpy as np
def load(n):
    b=open(f'm/{n}.bin','rb').read();nv,nt=np.frombuffer(b,'<i4',2);o=8;V=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3).astype(float);o+=nv*12;N=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3);o+=nv*12;U=[]
    for _ in range(8):
        k=np.frombuffer(b,'<i4',1,o)[0];o+=4;U.append(np.frombuffer(b,'<f4',k*4,o).reshape(-1,4));o+=k*16
    k=np.frombuffer(b,'<i4',1,o)[0];o+=4;C=np.frombuffer(b,'<f4',k*4,o).reshape(-1,4);o+=k*16;return V,N,U,C,np.frombuffer(b,'<i4',nt,o).reshape(-1,3)
def weld(V,e=1e-4):
    _,i=np.unique(np.round(V/e).astype(np.int64),axis=0,return_inverse=True);return i.ravel()
def loops(T,w):
    """boundary edges of the welded mesh, as chains of original vertex ids"""
    from collections import Counter,defaultdict
    E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);W=w[E];c=Counter(map(tuple,np.sort(W,1)));nx={}
    for (a,b),(x,y) in zip(E.tolist(),W.tolist()):
        if x!=y and c[(min(x,y),max(x,y))]==1:nx.setdefault(x,[]).append((y,a))
    out=[];
    while nx:
        s=next(iter(nx));cur=s;L=[]
        while cur in nx:
            y,a=nx[cur].pop();
            if not nx[cur]:del nx[cur]
            L.append(a);cur=y
            if cur==s:break
        out.append((L,cur==s))
    return out
