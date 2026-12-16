import json,numpy as np
from scipy.spatial import cKDTree
P=json.load(open('plan.json'))
import importlib,csv,island
R=[(l['x'],l['z'],7.5,'home',i) for i,l in enumerate(P['lots'])]+[(o[0],o[1],min(o[2],o[3])/2+1,'out',i) for i,l in enumerate(P['lots']) for o in l['out']]+[(o[0],o[1],min(o[2],o[3])/2+1,'shared',-1-i) for i,o in enumerate(P['shared'])]
a=np.array([r[:2] for r in R]);hit=[]
for i,j in cKDTree(a).query_pairs(17):
    if np.hypot(*(a[i]-a[j]))<R[i][2]+R[j][2]:hit.append((R[i][3],R[j][3],R[i][4]==R[j][4]))
import collections;print('overlaps',collections.Counter(hit))
def dense(p):
    p=np.array(p);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.arange(0,s[-1],2);return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
S=cKDTree(np.concatenate([dense(s['p']) for s in P['streets']]))
print('on street',collections.Counter(r[3] for r in R if S.query(r[:2])[0]<r[2]))
for n,x,z in (('Pier',516,73),('Spindle',332,-397),('Hoop',-168,-439)):print(n,'street m',S.query((x,z))[0],'nearest roof',cKDTree(a).query((x,z))[0])
G=np.array([l.split()[1:3] for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt') if l.strip()],float)
T=np.array([(float(r[1]),float(r[3])) for r in csv.reader(open('trees.csv'))])
import plan_geo
for nm,t in (('groves',G),('forest',T)):
    i=plan_geo.inside(t,np.array(P['poly']));d=cKDTree(a).query(t)[0];d2=S.query(t)[0]
    print(nm,'in city',i.sum(),'on a roof',((d<7.5)&i).sum(),'in a street',((d2<3)&i).sum(),'either',(((d<7.5)|(d2<3))&i).sum())
