import sys;sys.path.insert(0,'.')
import struct,numpy as np,glob,os,collections
from lan import parts
def rd(f):
    b=open(f,'rb').read();nv,ni=struct.unpack_from('ii',b);return np.frombuffer(b,np.float32,nv*22,8+4*ni).reshape(nv,22).copy(),np.frombuffer(b,np.int32,ni,8).reshape(-1,3).copy()
def comps(V,T):
    k,l=parts(V,T);o=np.argsort(l,kind='stable');c=np.bincount(l,minlength=k);e=np.cumsum(c);tl=l[T[:,0]];to=np.argsort(tl,kind='stable');tc=np.bincount(tl,minlength=k);te=np.cumsum(tc)
    for i in range(k):yield o[e[i]-c[i]:e[i]],T[to[te[i]-tc[i]:te[i]]]
def grid(Q):
    "rings x sides if this piece is a tube (rows share v, columns share u)"
    n=len(Q);v=np.round(Q[:,7],4);_,cnt=np.unique(v,return_counts=True)
    if len(cnt)<2 or cnt.min()!=cnt.max() or cnt[0]<3:return None
    R,S=len(cnt),cnt[0];o=np.argsort(Q[:,7],kind='stable').reshape(R,S);G=np.stack([Q[r[np.argsort(Q[r,6],kind='stable')]] for r in o])
    return G if np.ptp(G[...,6],axis=0).max()<2e-3 else None
if __name__=='__main__':
    tot=collections.Counter();tri=collections.Counter()
    for l in open('bld/groups.txt'):
        f=l.rstrip('\n').split('\t')
        if f[3]!='0' or f[1].startswith('Thrum'):continue
        V,T=rd('bld/'+f[7]+'.bin');kind=f[1].split('/')[1].split('#')[0] if f[1].startswith('Island') else 'Rug'
        for vi,t in comps(V,T):
            G=grid(V[vi]);c='tube%d'%(G.shape[1]-1) if G is not None and len(t)==(G.shape[0]-1)*(G.shape[1]-1)*2 else 'other%d'%min(len(t)//20*20,400);tot[kind,c]+=1;tri[kind,c]+=len(t)
    for k in sorted(tri,key=lambda k:(k[0],-tri[k])):
        if tri[k]>3000:print(k,tot[k],'pieces',tri[k],'tris')
