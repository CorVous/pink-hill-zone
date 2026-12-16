from rd import *
from collections import Counter,defaultdict
import struct,sys
def chains(V,T,e=1e-3):
    w=weld(V,e);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);W=np.sort(w[E],1);c=Counter(map(tuple,W.tolist()));adj=defaultdict(list)
    for (a,b),k in c.items():
        if k==1 and a!=b:adj[a].append(b);adj[b].append(a)
    R=np.zeros(w.max()+1,int);R[w]=np.arange(len(V));seen=set();out=[]
    for s in sorted(adj,key=lambda v:len(adj[v])!=1):
        if s in seen:continue
        L=[s];seen.add(s)
        while True:
            q=[x for x in adj[L[-1]] if x not in seen]
            if not q:break
            L.append(q[0]);seen.add(q[0])
        out.append((R[L],L[0] in adj[L[-1]]))
    return out
def tube(V,N,chain,rad,step,sides):
    """a rolled edge along a chain of vertices: verts (source id, pos, normal) and tris"""
    P=V[chain];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(2,int(d[-1]/step));t=np.linspace(0,d[-1],n+1)
    p=np.c_[[np.interp(t,d,P[:,k]) for k in range(3)]].T;src=chain[np.clip(np.searchsorted(d,t-1e-6),0,len(chain)-1)]
    r=np.interp(t,d,rad);tg=np.gradient(p,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
    f=N[src].astype(float);f-=tg*(f*tg).sum(1)[:,None];f/=np.linalg.norm(f,axis=1)[:,None]+1e-9
    for i in range(1,len(f)):
        if f[i]@f[i-1]<0:f[i]=-f[i]
    b=np.cross(tg,f);v=[];T=[];d0=t
    for i in range(len(p)):
        for s in range(sides):
            a=2*np.pi*s/sides;o=f[i]*np.cos(a)+b[i]*np.sin(a);v.append((int(src[i]),p[i]+o*r[i],o,(d0[i],r[i]*(2*np.pi*s/sides if s<=sides/2 else 2*np.pi*(s/sides-1)))))
    for i in range(len(p)-1):
        for s in range(sides):
            a,c=i*sides+s,i*sides+(s+1)%sides;T+=[(a,a+sides,c),(c,a+sides,c+sides)]
    T=np.array(T);x=v[T[0][0]],v[T[0][1]],v[T[0][2]];nn=np.cross(x[1][1]-x[0][1],x[2][1]-x[0][1])   # unity: clockwise front, so cross follows the normal
    if nn@x[0][2]<0:T=T[:,[0,2,1]]
    return v,T
def lods(n):
    b=open(f'm/{n}.lod','rb').read();k=np.frombuffer(b,'<i4',1)[0];o=4;r=[]
    for _ in range(k):
        c=np.frombuffer(b,'<i4',1,o)[0];r.append(np.frombuffer(b,'<i4',c*3,o+4).reshape(-1,3));o+=4+c*12
    return r
def write(path,V,N,parts):
    """one mesh from triangles on the original vertices plus tubes"""
    T,tubes=parts;u,iv=np.unique(T,return_inverse=True);vs=[(int(i),V[i],N[i],None) for i in u];tt=[iv.reshape(-1,3)]
    for v,t in tubes:tt.append(t+len(vs));vs+=v
    tt=np.vstack(tt)
    with open(path,'wb') as f:
        f.write(struct.pack('<ii',len(vs),tt.size));f.write(np.array([a for a,*_ in vs],'<i4').tobytes());f.write(np.array([p for _,p,*_ in vs],'<f4').tobytes());f.write(np.array([p for _,_,p,_ in vs],'<f4').tobytes());f.write(tt.astype('<i4').tobytes());f.write(np.array([(q or (-1e9,0)) for *_,q in vs],'<f4').tobytes())
    return len(vs),len(tt)
