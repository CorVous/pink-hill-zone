import json,math,numpy as np
from scipy.spatial import cKDTree
import island
P=json.load(open('plan.json'));D={}
for l in open('m3d/audit.txt'):
    n=int(l.split()[1]);w,d,h=json.loads(l[l.index('['):]);D[n]=(w,d,h)
def dense(p,step=1.):
    p=np.array(p,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.arange(0,s[-1],step);return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
roads=[(cKDTree(dense(s['p'])),s['w']/2) for s in P['streets']]+[(cKDTree(dense(t['p'])),2.0) for t in json.load(open('network.json'))]
groves=np.array([l.split()[1:3] for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt') if l.strip()],float)
def rect(x,z,w,d,ang):
    a=np.array([math.cos(ang),math.sin(ang)]);b=np.array([-a[1],a[0]])
    g=np.array([(i,j) for i in np.linspace(-w/2,w/2,int(w)+2) for j in np.linspace(-d/2,d/2,int(d)+2)]);return np.array([x,z])+g[:,:1]*a+g[:,1:]*b
def hit(P_,x,z,w,d,ang):
    a=np.array([math.cos(ang),math.sin(ang)]);b=np.array([-a[1],a[0]]);q=P_-np.array([x,z]);return bool(((abs(q@a)<w/2)&(abs(q@b)<d/2)).any())
sheds=[('own' ,i,o) for i,l in enumerate(P['lots']) for o in l['out']]+[('shared',i,o) for i,o in enumerate(P['shared'])]
R=[]
for l in P['lots']:
    n=l['n'];w,d,h=D[n];a=l['face']+math.pi/2;R.append((l['x'],l['z'],w,d,a))
bad=dict(house=[],shed=[],street=[],tree=[],rim=[]);rem=set()
for i,(l,r) in enumerate(zip(P['lots'],R)):
    p=rect(*r)
    for j in range(i+1,96):
        if math.hypot(r[0]-R[j][0],r[1]-R[j][1])<26 and hit(p,*R[j]):bad['house'].append((i+1,j+1))
    for k,(kind,o_,o) in enumerate(sheds):
        if math.hypot(r[0]-o[0],r[1]-o[1])<24 and (hit(p,*o[:5]) or hit(rect(*o[:5]),*r)):bad['shed'].append((i+1,kind,o_,k));rem.add(k)
    if any(t.query(p)[0].min()<w for t,w in roads):bad['street'].append(i+1)
    if hit(groves,*r):bad['tree'].append(i+1)
    if island.sd(p).min()<0 and 'rim' not in l:bad['rim'].append(i+1)
for k,v in bad.items():print(k,len(v),v if k!='shed' else sorted({x[0] for x in v}))
print('sheds touched',len(rem),'of',len(sheds))
ws=sorted((v[0],n) for n,v in D.items());print('width',ws[0],ws[-1],'height',min((v[2],n) for n,v in D.items()),max((v[2],n) for n,v in D.items()))
print('rimward',[(n,round(float(island.sd(np.array([[P['lots'][n-1]['x'],P['lots'][n-1]['z']]]))[0]))) for n in (74,75,78,80,82,85,87,92,93,94,96)])
