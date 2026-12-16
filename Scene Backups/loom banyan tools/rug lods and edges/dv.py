from tube import *
from scipy.spatial import cKDTree
import sys
def ptri(p,a,b,c):
    n=np.cross(b-a,c-a);l=np.linalg.norm(n,axis=1);n=n/np.maximum(l,1e-12)[:,None];d=((p-a)*n).sum(1);q=p-d[:,None]*n
    v0,v1,v2=b-a,c-a,q-a;d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);D=np.maximum(d00*d11-d01*d01,1e-14);v=(d11*d20-d01*d21)/D;u=(d00*d21-d01*d20)/D;ins=(v>=0)&(u>=0)&(v+u<=1)
    def seg(x,y):
        t=np.clip(((p-x)*(y-x)).sum(1)/np.maximum(((y-x)**2).sum(1),1e-14),0,1)[:,None];return np.linalg.norm(p-(x+t*(y-x)),axis=1)
    return np.where(ins,abs(d),np.minimum(np.minimum(seg(a,b),seg(b,c)),seg(c,a)))
for n in sys.argv[1:]:
    V,N,U,C,T=load(n);p=V[np.unique(T)]
    for S in lods(n):
        t=cKDTree(V[S].mean(1));_,i=t.query(p,60);d=np.min([ptri(p,V[S[i[:,j],0]],V[S[i[:,j],1]],V[S[i[:,j],2]]) for j in range(60)],0);print(n,len(S),np.percentile(d,[50,95,99,100]).round(3),flush=True)
