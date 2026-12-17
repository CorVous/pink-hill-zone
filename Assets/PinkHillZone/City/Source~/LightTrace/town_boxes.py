import json,numpy as np,sys;sys.argv=['x']
exec(open('tl/clus.py').read().split('C=[[i]')[0])
C=json.load(open('tl/hist.json'))['16'];o=[]
for c in C:
    l=np.floor(lo[c].min(0));h=np.ceil(hi[c].max(0));s=(h-l).astype(int);o.append(dict(o=[int(x) for x in l],n=[int(x) for x in s],houses=[H[i][0] for i in c]))
o.sort(key=lambda b:b['o'][0]);json.dump(o,open('tl/boxes.json','w'))
for i,b in enumerate(o):print(i,b['o'],b['n'],len(b['houses']),np.prod(b['n']))
print(sum(np.prod(b['n']) for b in o))
