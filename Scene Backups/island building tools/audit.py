# finds pieces that nothing holds up: every piece must reach the ground through pieces that touch. audit.py name...
import sys,io,contextlib,importlib,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import common
TOL=.09
def run(name):
    got={};old=common.Build.done
    def done(s):
        old(s)
        if s.l==0: got['b']=s;got['P']=[(np.asarray(p,float),np.asarray(t)-o,l,c) for m in(s.m,s.p) if m.n for p,t,o,l,c in zip(m.P,m.T,np.r_[0,np.cumsum([len(q) for q in m.P])[:-1]],m.L,m.C)]
    common.Build.done=done
    with contextlib.redirect_stdout(io.StringIO()): importlib.import_module(name)
    common.Build.done=old;b=got['b'];rg=np.random.default_rng(0);X=[];I=[]
    for i,(p,t,l,c) in enumerate(got['P']):
        A,B,D=p[t[:,0]],p[t[:,1]],p[t[:,2]];ar=np.linalg.norm(np.cross(B-A,D-A),axis=1)/2;n=np.minimum(np.ceil(ar/.004).astype(int),400);k=np.repeat(np.arange(len(t)),n);u=rg.uniform(size=(len(k),2));f=u.sum(1)>1;u[f]=1-u[f];q=np.r_[p,A[k]+(B-A)[k]*u[:,:1]+(D-A)[k]*u[:,1:]];X.append(q);I.append(np.full(len(q),i))
    X=np.concatenate(X);I=np.concatenate(I);N=len(got['P']);pr=[]
    key=np.floor(X/.05).astype(int);_,u=np.unique(np.c_[key,I],axis=0,return_index=True);X,I=X[u],I[u];T=cKDTree(X)
    for j in range(0,len(X),200000):
        d,n=T.query(X[j:j+200000],k=12,distance_upper_bound=TOL,workers=-1);r,c=np.nonzero(np.isfinite(d));e=np.c_[I[j:j+200000][r],I[n[r,c]]];pr.append(np.unique(e[e[:,0]!=e[:,1]],axis=0))
    e=np.concatenate(pr);low=np.zeros(N,bool);g=X[:,1]-b.gh(X[:,0],X[:,2]);np.logical_or.at(low,I,g<.06)
    n,L=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)),False);ok=np.zeros(n,bool);ok[L[low]]=True;bad=[k for k in range(n) if not ok[k]];print(f'{name}: {N} pieces, {len(bad)} floating groups')
    out=[]
    for k in bad[:200]: m=np.flatnonzero(L==k);q=np.isin(I,m);P=X[q];near=cKDTree(X[~q]).query(P)[0].min() if len(bad)<60 else np.nan;out.append((near,P.mean(0).round(1).tolist(),np.ptp(P,axis=0).round(2).tolist(),len(m),int(got['P'][m[0]][2][0,0])))
    for o in sorted(out,key=lambda o:-o[0])[:30]: print('   gap %.2f at %s size %s pieces %d surface %d'%o)
for n in sys.argv[1:]: run(n)
