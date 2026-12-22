# loose assemblies: real distance to anything, leaves included
from S import *
world();n=len(q);S_=[];ow=[]
rng=np.random.RandomState(1)
for x in q:
    v=pts(x);v=v if len(v)<=24 else v[np.r_[np.argsort(P[v][:,1])[[0,1,-1,-2]],rng.permutation(len(v))[:20]]];S_.append(P[v]);ow+= [x]*len(v)
O=np.concatenate(S_);ow=np.array(ow);dirs=SPH[::6];d,_=rays(np.repeat(O,len(dirs),0),np.tile(dirs,(len(O),1)),3.,np.repeat(ow,len(dirs)));d[d<0]=9;d=d.reshape(len(O),-1).min(1)
g=np.full(q.max()+1,9.);np.minimum.at(g,ow,d);g=g[q];side=np.load('st/side.npy')[q];g=np.minimum(g,side);np.save('st/gap.npy',g)
print(n,np.histogram(g,[0,.005,.01,.02,.04,.1,.2,.5,1,3,10]))
from collections import Counter
print(Counter('/'.join(path[i].split('/')[1:3]) for i in range(n) if g[i]>.03).most_common(40))
