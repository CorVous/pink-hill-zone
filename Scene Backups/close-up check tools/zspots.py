from look import *
import numpy as np,struct
z=np.load('ana.npz');VV=np.fromfile('tt.bin',np.float32,offset=4,count=len(z['r'])*9).reshape(-1,3,3).astype(float)
d=open('clip.out','rb').read();n=struct.unpack('<i',d[:4])[0];o=4;T=[]
for _ in range(n):
    t,c=struct.unpack('<ii',d[o:o+8]);o+=8+36*c;T.append(t)
T=np.array(T);print('clip tris',n)
nn=np.cross(VV[T,1]-VV[T,0],VV[T,2]-VV[T,0]);A=np.linalg.norm(nn,axis=1)/2;nn/=np.maximum(2*A,1e-12)[:,None]
np.savez('clipT.npz',T=T,A=A,n=nn)
B={};o=4
for _ in range(n):
    t,c=struct.unpack('<ii',d[o:o+8]);o+=8;B[t]=np.frombuffer(d[o:o+36*c],np.float32).reshape(-1,3,3).astype(float);o+=36*c
rng=np.random.RandomState(3);M=8;rr=np.sort(rng.rand(len(T),M,2),2);bc=np.stack([rr[...,0],rr[...,1]-rr[...,0],1-rr[...,1]],2)
gone=np.ones((len(T),M),bool)
for i,t in enumerate(T):
    for K in B[t]:
        try: L=np.linalg.solve(K.T,bc[i].T)
        except np.linalg.LinAlgError: continue
        gone[i]&=~(L.min(0)>-1e-6)
P=np.einsum('imk,ikd->imd',bc,VV[T])[gone];pn=np.repeat(nn,gone.sum(1),0);pt=np.repeat(T,gone.sum(1));wA=np.repeat(A,gone.sum(1))
print('overlap points',len(P),'overlap m2',(A*gone.mean(1)).sum())
best=[]
for it in range(6):
    D=rng.randn(len(P),3);D/=np.linalg.norm(D,axis=1)[:,None];s=(D*pn).sum(1);D[s<0]*=-1;D=D+pn*.4;D/=np.linalg.norm(D,axis=1)[:,None];R=rng.uniform(.5,3,len(P));t_,h=rays(P+D*R[:,None],-D,R+.05);ok=np.abs(t_-R)<.003;best.append((ok,P+D*R[:,None]))
vis=np.array([b[0] for b in best]);print('seen from .5-3 m',vis.any(0).sum(),'of',len(P))
idx=np.nonzero(vis.any(0))[0];cell={}
for i in rng.permutation(idx): cell.setdefault(tuple(np.floor(P[i]/2.5).astype(int)),i)
c=np.array(list(cell.values()));c=c[rng.permutation(len(c))];f=open('zs_all.txt','w');print('places',len(cell))
for i in c:
    k=vis[:,i].argmax();e=best[k][1][i];q=P[i]-e;f.write('%.4f %.4f %.4f %.3f %.3f\n'%(*e,np.degrees(np.arctan2(q[0],q[2])),-np.degrees(np.arcsin(q[1]/np.linalg.norm(q)))))
f.close()
