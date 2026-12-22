from look import *
import numpy as np,glob
rng=np.random.RandomState(5);P=[];tag=[]
for kind,per in(('before',12),('after',150)):
    for f in sorted(glob.glob('rdpts_%s_zz_*.txt'%kind)):
        try: a=np.loadtxt(f,ndmin=2)
        except Exception: continue
        if not a.size: continue
        for v in np.unique(a[:,0]):
            q=a[a[:,0]==v];P+=list(q[rng.choice(len(q),per),1:4]);tag+=[(kind,f[-2:],int(v))]*per
P=np.array(P);print('groups',{k:len({t for t in tag if t[0]==k}) for k in('before','after')})
done=np.zeros(len(P),bool);E=np.zeros_like(P)
for it in range(25):
    D=rng.randn(len(P),3);D/=np.linalg.norm(D,axis=1)[:,None];R=rng.uniform(.4,3,len(P));t,h=rays(P+D*R[:,None],-D,R+.05);ok=(np.abs(t-R)<.006)&~done;E[ok]=(P+D*R[:,None])[ok];done|=ok
out=[];cnt={}
for i in np.nonzero(done)[0]:
    k=tag[i];c=cnt.get(k,0)
    if c>=(6 if k[0]=='before' else 60): continue
    cnt[k]=c+1;q=P[i]-E[i];out.append('%.4f %.4f %.4f %.3f %.3f\n'%(*E[i],np.degrees(np.arctan2(q[0],q[2])),-np.degrees(np.arcsin(q[1]/np.linalg.norm(q)))))
open('zs_all.txt','w').write(''.join(out));print('groups aimed at',{k:sum(1 for t in cnt if t[0]==k) for k in('before','after')},'views',len(out))
