import numpy as np,json,glob,csv,shade
from scipy.spatial import cKDTree
T=[(r[0],float(r[1]),float(r[3]),1.) for r in csv.reader(open('trees.csv'))]+[(l[0],float(l[1]),float(l[2]),float(l[4])) for l in shade.L if l[0] in shade.K and l[0]!='NetPavilion']
P=np.array([t[1:3] for t in T])
for f in sorted(glob.glob('bin/*.json')):
    d=json.load(open(f));n=d['name'];V=[]
    for k in('wood1','plant1'):
        try:V.append(np.load(f'bin/{n}_{k}.npz')['P'])
        except FileNotFoundError:pass
    V=np.concatenate(V);a=np.radians(90-d['yaw']);x=d['x']+V[:,0]*np.sin(a)+V[:,2]*np.cos(a);z=d['z']-V[:,0]*np.cos(a)+V[:,2]*np.sin(a);m=V[:,1]<(8 if n!='GiantBanyan' else 25);k=cKDTree(np.c_[x,z][m]);r,_=k.query(P)
    need=np.array([2.4 if t[0]=='Fir' else shade.K[t[0]][0]*t[3]*.75 if t[0] in shade.K else 1.5 for t in T])
    for i in np.where(r<need)[0]: print(n,T[i][0],np.round(P[i],1),'gap',r[i].round(2),'needs',need[i].round(1))
