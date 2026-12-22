from hr import *
from collections import Counter
z=np.load(os.environ.get('OUT','hr.npz'));H,TT=z['H'],z['T'];comp=np.full(len(al),-1);comp[tid]=np.load('st/comp.npy')
nm=np.array(['/'.join(meta[(int(k//64),int(k%64))][2].split('/')[1:3])+'|'+meta[(int(k//64),int(k%64))][3] for k in uk])[inv]
fr=TT[:,1];big=fr>.2
print('inside:',Counter(nm[H[big][::7,2]]).most_common(14))
print('sane:',Counter(nm[H[~big][:,2]]).most_common(45))
sh=[]
# worst piece per place
c=comp[H[:,2]];o=~big
pp=np.bincount(c[o],minlength=comp.max()+1);print('pieces',(pp>0).sum(),(pp>20).sum(),(pp>100).sum(),(pp>400).sum(),'rays',pp.sum(),np.sort(pp)[::-1][:2000:200],np.cumsum(np.sort(pp)[::-1])[[100,300,1000,2000]]/pp.sum())
