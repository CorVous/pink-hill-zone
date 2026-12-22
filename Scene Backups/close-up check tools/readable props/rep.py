import pickle,glob,collections,sys
S=collections.defaultdict(lambda:[0]*5);B=[];N=[];L=[];CP=collections.Counter();XT=collections.Counter();MV=[];CC=collections.Counter()
for f in glob.glob(sys.argv[1]+'/ap*.pkl'):
    s,b,n,l,mv,cc,xt,cp=pickle.load(open(f,'rb'));MV+=mv;CC.update(cc);XT.update(xt);CP.update(cp);B+=b;N+=n;L+=l
    for k,v in s.items():S[k]=[a+c for a,c in zip(S[k],v)]
for k in sorted(S):print('%-24s L%d n %4d missing %3d moved %3d tris %d'%(*k,S[k][0],S[k][1],S[k][4],S[k][3]))
for l in range(3):q=[x for x in N if x[0].split('_')[1]==str(l)];print('LOD',l,'meshes',len(q),'tris',sum(x[1] for x in q),'->',sum(x[2] for x in q))
print('no mesh for',L[:5],len(L));print(len(B),B[:40])

import numpy as np;q=collections.defaultdict(list)
for m in MV:q[m[2]].append(np.linalg.norm(m[3:]))
print('moved',{k:(len(v),*np.percentile(v,[50,90,100]).round(3)) for k,v in q.items()});print('recoloured',{k:v for k,v in CC.items() if v})
print('extra pieces',{k:v for k,v in XT.items() if v})
print('caps',dict(CP))
