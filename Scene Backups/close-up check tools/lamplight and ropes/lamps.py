from bm import *;import glob,sys,collections,pickle
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def comps(P,T):
    _,i=np.unique(np.round(P*2000).astype(np.int64),axis=0,return_inverse=True);i=i.ravel();t=i[T];n=i.max()+1
    return connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),False)[1][t[:,0]]
if __name__=='__main__':
    O=[];c=collections.Counter()
    for f in sorted(glob.glob('base2/*.bin')):
        k=os.path.basename(f)[:-4];V,T=rd(k);g=np.nonzero(V['c'][T[:,0],3]>128)[0]
        if not len(g):continue
        cp=comps(V['p'],T[g])
        for x in np.unique(cp):
            j=g[cp==x];q=V['p'][T[j]].reshape(-1,3);s=np.ptp(q,0);O.append((k,j,(q.min(0)+q.max(0))/2,s,V['c'][T[j,0]].mean(0)));c[k.split('_')[1],tuple((s/.02).round().astype(int)),len(j)]+=1
    pickle.dump(O,open('lamps.pkl','wb'));print(len(O));
    for a,b in c.most_common(40):print(a,b)
