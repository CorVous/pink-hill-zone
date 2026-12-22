# views at the new pieces: 8 per kind at .4-2.5 m, plus 200 where coplanar pieces are left near new ones
from look import *
z=np.load('nt.npz');rng=np.random.RandomState(9);P=[]
C,lab=z['C'],z['lab']
for i in range(len(z['tags'])):k=np.nonzero(lab==i)[0];P+=list(C[rng.choice(k,14*16)])
P=np.array(P);g=np.repeat(np.arange(len(P)//16),16);D=rng.randn(len(P),3);D[:,1]=np.abs(D[:,1])*.7;D/=np.linalg.norm(D,axis=1)[:,None];R=rng.uniform(.4,2.5,len(P));t,_=rays(P+D*R[:,None],-D,R+.05);ok=np.abs(t-R)<.01
out=[];seen=set()
for i in np.nonzero(ok)[0]:
    if g[i] in seen:continue
    seen.add(g[i]);e=P[i]+D[i]*R[i];q=-D[i];out.append('%.4f %.4f %.4f %.3f %.3f\n'%(*e,np.degrees(np.arctan2(q[0],q[2])),-np.degrees(np.arcsin(q[1]))))
print('views',len(out));rng.shuffle(out)
import glob,os
for k in range(4):open('zz_0%d'%k,'w').write(''.join(out[k::4]))
