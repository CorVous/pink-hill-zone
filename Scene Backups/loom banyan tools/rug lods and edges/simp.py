import numpy as np,heapq,sys,glob,os
from rd import *
def simplify(V,T,attr,targets,lockb=True,wa=.02):
    """half-edge collapse: kept vertices are original ones, so every attribute stays exact. returns tris per target"""
    w=weld(V);nw=w.max()+1;rep=np.zeros(nw,int);rep[w]=np.arange(len(V));cnt=np.bincount(w);seam=cnt>1
    P=V[rep];A=attr[rep];F=[tuple(t) for t in w[T].tolist()];orig=T.tolist()
    # corner -> original vertex, only needed at seams; seams stay put
    Q=np.zeros((nw,4,4));alive=[len(set(f))==3 for f in F];vf=[set() for _ in range(nw)]
    from collections import Counter
    ec=Counter()
    for i,f in enumerate(F):
        if not alive[i]:continue
        a,b,c=(P[j] for j in f);n=np.cross(b-a,c-a);ar=np.linalg.norm(n)
        if ar<1e-12:alive[i]=False;continue
        n/=ar;p=np.r_[n,-n@a];K=np.outer(p,p)*ar/2
        for j in f:Q[j]+=K;vf[j].add(i)
        for x,y in((0,1),(1,2),(2,0)):ec[(min(f[x],f[y]),max(f[x],f[y]))]+=1
    bd=np.zeros(nw,bool)
    for i,f in enumerate(F):
        if not alive[i]:continue
        for x,y in((0,1),(1,2),(2,0)):
            e=(min(f[x],f[y]),max(f[x],f[y]))
            if ec[e]==1:
                a,b=P[f[x]],P[f[y]];n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]);m=np.cross(b-a,n);l=np.linalg.norm(m)
                if l>0:
                    m/=l;p=np.r_[m,-m@a];K=np.outer(p,p)*((b-a)@(b-a))*30;Q[f[x]]+=K;Q[f[y]]+=K
                bd[f[x]]=bd[f[y]]=True
    nb=lambda v:{j for i in vf[v] for j in F[i]}-{v}
    def cost(a,b):
        q=np.r_[P[b],1.];K=Q[a]+Q[b];d=P[a]-P[b];return float(q@K@q)+wa*float(((A[a]-A[b])**2).sum())*float(d@d)
    h=[];ver=[0]*nw
    def push(a):
        if seam[a]:return
        best=None
        for b in nb(a):
            if bd[a] and not(bd[b] and ec.get((min(a,b),max(a,b)),0)!=2):continue
            c=cost(a,b)
            if best is None or c<best[0]:best=(c,b)
        if best:heapq.heappush(h,(best[0],a,best[1],ver[a]))
    for a in range(nw):
        if vf[a]:push(a)
    n=sum(alive);out=[];ts=sorted(targets,reverse=True)
    def snap():
        r=[]
        for i,f in enumerate(F):
            if alive[i]:r.append([orig[i][k] if w[orig[i][k]]==f[k] else int(rep[f[k]]) for k in range(3)])
        return np.array(r)
    last=0
    while ts and h:
        if n<=ts[0]:out.append((snap(),last));ts.pop(0);continue
        c,a,b,vr=heapq.heappop(h)
        if vr!=ver[a] or not vf[a]:continue
        if b not in nb(a):ver[a]+=1;push(a);continue
        sh=vf[a]&vf[b]
        if len(nb(a)&nb(b))>len(sh):continue
        bad=False
        for i in vf[a]-sh:
            f=F[i];p=[P[j] for j in f];q=[P[b] if j==a else P[j] for j in f];n0=np.cross(p[1]-p[0],p[2]-p[0]);n1=np.cross(q[1]-q[0],q[2]-q[0]);l=np.linalg.norm(n0)*np.linalg.norm(n1)
            if l==0 or n0@n1<.35*l:bad=True;break
        if bad:continue
        last=max(last,c);ring=nb(a)
        for i in sh:
            alive[i]=False;n-=1
            for j in F[i]:vf[j].discard(i)
        for i in list(vf[a]):F[i]=tuple(b if j==a else j for j in F[i]);vf[b].add(i)
        vf[a]=set();Q[b]+=Q[a]
        # edges that became boundary / interior are re-counted around b
        for j in nb(b):
            e=(min(b,j),max(b,j));ec[e]=sum(1 for i in vf[b] if j in F[i])
        for j in ring|{b}:
            if vf[j]:ver[j]+=1;push(j)
    for _ in ts:out.append((snap(),last))
    return out
def dev(V,T,S):
    """how far kept surface is from the original vertices (m): p95, max"""
    from scipy.spatial import cKDTree
    a,b,c=V[S[:,0]],V[S[:,1]],V[S[:,2]];pts=[a,b,c]
    for u in np.linspace(0,1,8):
        for v in np.linspace(0,1-u,max(2,int(8*(1-u)))):pts.append(a*(1-u-v)+b*u+c*v)
    d=cKDTree(np.vstack(pts)).query(V[np.unique(T)])[0];return np.percentile(d,95).round(3),d.max().round(2)
if __name__=='__main__':
    f=sys.argv[1];n=os.path.basename(f)[:-4];V,N,U,C,T=load(n);at=np.c_[C if len(C) else np.zeros((len(V),4)),U[4][:,:2] if len(U[4]) else np.zeros((len(V),2))]
    fr=[.28,.07] if n!='LoomTreeRugLift' else [.28,.08,.035];o=simplify(V,T,at,[int(len(T)*x) for x in fr])
    with open(f'm/{n}.lod','wb') as g:
        g.write(np.int32(len(o)).tobytes())
        for t,_ in o:g.write(np.int32(len(t)).tobytes());g.write(t.astype('<i4').tobytes())
    print(n,'seams',int((np.bincount(weld(V))>1).sum()),[len(T)]+[len(t) for t,_ in o],[dev(V,T,t) for t,_ in o],flush=True)
