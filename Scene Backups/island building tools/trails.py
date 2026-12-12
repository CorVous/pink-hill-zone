# Plans the paths to the new buildings and the Loom Road round the edge (2 m grid), and adds them to network.json
import numpy as np,csv,json,scipy.sparse as sp,shade,island,pads,glob
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float);h=nd.gaussian_filter(H,1.5)[::2,::2];n=601;ii,jj=np.mgrid[:n,:n];P=np.stack([jj.ravel()*2-600,ii.ravel()*2-600],1).astype(float)
gone=lambda q:(np.hypot(q[:,0]+124,q[:,1]-324)<33)|(np.hypot(q[:,0]+456,q[:,1]+235)<9)
T=np.array([(float(r[1]),float(r[3]),float(r[6])) for r in csv.reader(open('trees.csv'))]+[(float(l[1]),float(l[2]),1.2) for l in shade.L if l[0] in ('Parasol','LaceParasol','NetCanopy','Bristlecone','SkeinParasol','YarnColumn','KnotTree','LoomBanyan','NetPavilion')]);T=T[~gone(T[:,:2])];kd=cKDTree(T[:,:2]);dt=kd.query(P)[0];S=island.sd(P)
B={};BP=[]                                                                   # building feet: keep off them
for f in glob.glob('bin/*.json'):
    d=json.load(open(f));a=np.radians(90-d['yaw']);w=lambda x,z,d=d,a=a:np.array([d['x']+x*np.sin(a)+z*np.cos(a),d['z']-x*np.cos(a)+z*np.sin(a)]);B[d['name']]=w;V=np.load(f"bin/{d['name']}_wood1.npz")['P'];V=V[V[:,1]<3.2];BP.append(np.stack(w(V[:,0],V[:,2]),1)[::9])
kb=cKDTree(np.concatenate(BP));db=kb.query(P)[0]
base=1+6*np.clip((3.2-dt)/1.2,0,1)+np.where(dt<2.1,60,0)+60*np.clip((4.2-db)/2.,0,1)+np.where(S<11,200,0)+3*np.clip((24-S)/13,0,1);idx=np.arange(n*n).reshape(n,n);N=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a or b) and np.gcd(a,b)==1]
def path(s,g,cost):
    c_=cost.reshape(n,n);I_,J_,V_=[],[],[]
    for a,b in N:
        A=(slice(max(0,-a),n-max(0,a)),slice(max(0,-b),n-max(0,b)));Q=(slice(max(0,a),n-max(0,-a)),slice(max(0,b),n-max(0,-b)));L=np.hypot(a,b)*2;gr=np.abs(h[Q]-h[A])/L;I_.append(idx[A].ravel());J_.append(idx[Q].ravel());V_.append((L*(.5*(c_[A]+c_[Q])+(gr/.15)**2*1.3+np.maximum(0,gr-.28)*40)).ravel())
    G=sp.csr_matrix((np.concatenate(V_),(np.concatenate(I_),np.concatenate(J_))),shape=(n*n,)*2);f=lambda q:idx[int(round((q[1]+600)/2)),int(round((q[0]+600)/2))];si,k=f(s),f(g);D,pr=dijkstra(G,indices=si,return_predecessors=True);o=[k]
    while o[-1]!=si:o.append(pr[o[-1]])
    return P[o[::-1]]
def res(p,st): s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.linspace(0,s[-1],max(3,int(s[-1]/st)+1));return np.stack([np.interp(t,s,p[:,k]) for k in(0,1)],1)
def relax(p,e0,e1):
    p=res(np.r_[[e0],nd.gaussian_filter1d(p,2.2,axis=0,mode='nearest'),[e1]],.5)
    for it in range(300):
        d,i=kd.query(p);tg=np.gradient(p,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;nr=np.c_[-tg[:,1],tg[:,0]];side=((p-T[i,:2])*nr).sum(1)
        for t in np.unique(i[d<T[i,2]+1.9]): m=(i==t)&(d<T[i,2]+1.9);k=np.where(m)[0][np.argmin(d[m])];side[m]=1 if side[k]>=0 else -1
        f=nd.gaussian_filter1d(nr*np.sign(side)[:,None]*np.clip(T[i,2]+1.9-d,0,1.5)[:,None],3,axis=0);q=nd.gaussian_filter1d(p+f*1.2,2.6,axis=0,mode='nearest');q[0]=e0;q[-1]=e1;p=res(q,.5)
    return p
NET=json.load(open('network_before.json'));trails=[dict(t,p=np.array(t['p'])) for t in NET];H2=lambda p:nd.map_coordinates(H,[p[:,1]+600,p[:,0]+600],order=1)
def near(q): b=min((np.hypot(*(t['p']-q).T).min(),k) for k,t in enumerate(trails));p=trails[b[1]]['p'];return p[np.argmin(np.hypot(*(p-q).T))].copy()
def add(name,width,wear,a,b_,seed=1,disc=0,snap=(0,0),straight=None):
    """straight: a point in front of b_ that the path passes, so it arrives square on"""
    a=near(a) if snap[0] else np.array(a,float);b_=near(b_) if snap[1] else np.array(b_,float);w=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n,n)),10);w/=w.std();old=np.concatenate([t['p'] for t in trails]);d=cKDTree(old).query(P)[0];fr=np.ones(len(P))
    for q in(a,b_): fr*=np.clip((np.hypot(*(P-q).T)-12)/25,0,1)
    cost=base+.6*np.clip(w.ravel(),-1,2)+3*np.clip((16-d)/12,0,1)*fr;g=b_ if straight is None else np.array(straight,float);p=path(a,g,cost)
    if straight is not None: p=np.r_[p,res(np.array([g,b_]),1.)]
    p=relax(p,a,b_);trails.append(dict(name=name,width=width,wear=wear,p=p,disc=disc));dd,i=kd.query(p);hh=H2(p);gr=np.abs(hh[4:]-hh[:-4])/2;print(f'{name}: {len(p)*.5:.0f} m, tree clearance {(dd-T[i,2]).min():.2f}, over 30% {(gr>.3).sum()*.5:.0f} m, steepest {gr.max():.2f}, rim {island.sd(p).min():.0f}, off buildings {(lambda r:(r.min().round(1),p[r.argmin()].round(0).tolist(),'m from its ends',round(min(r.argmin(),len(p)-r.argmin())*.5)))(kb.query(p)[0])}')
C=lambda n_,x,z:B[n_](x,z)
add('Bundle Hall path',1.1,.9,C('BundleHall',0,34),C('BundleHall',0,14.3),2,0,(1,0),C('BundleHall',0,18.5))
add('Rug House path',1.1,.95,C('RugHouse',0,40),C('RugHouse',0,4.2),3,0,(1,0),C('RugHouse',0,9))
add('Tower path',.85,.8,C('RootTower',0,60),C('RootTower',0,3.6),4,0,(1,0),C('RootTower',0,15))
w=B['GiantBanyan'];K=[]
for i in range(9): a=np.radians(i*40+20-1);K.append((w(12.6*np.cos(a),12.6*np.sin(a)),w(25*np.cos(a),25*np.sin(a))))
al=np.concatenate([t['p'] for t in trails]);dd=[np.hypot(*(al-k[1]).T).min() for k in K];o=np.argsort(dd);i0=o[0];sl=[np.abs(np.diff(H2(res(np.array(k),2.)))).max()/2 for k in K];print('slopes',np.round(sl,2));i1=min((i for i in range(9) if min((i-i0)%9,(i0-i)%9)>=3),key=lambda i:sl[i]+dd[i]*.002);i0=min((i for i in o[:4]),key=lambda i:sl[i])
for j,i in enumerate((i0,i1)): add(('Banyan path','Banyan back path')[j],.85,.8,K[i][1],w(0,0)*.6+K[i][0]*.4,5+j,0,(1,0),K[i][1])
add('Carpet Loom path',.8,.75,C('CarpetLoom',14,-30),C('CarpetLoom',11.9,-6.4),8,0,(1,0),C('CarpetLoom',17,-7.5))
st=[C('CarpetLoom',18,-15),C('HoopLoom',0,1.2),C('SpindleTowers',-1.,-4.5),C('PierLoom',0,-1.2),C('WeightedLoom',0,-8.6)];fr=[None,C('HoopLoom',0,-11),C('SpindleTowers',-1,-13),C('PierLoom',0,-12),C('WeightedLoom',0,-16)]
for k,nm in enumerate(('Loom Road, south-west','Loom Road, south','Loom Road, south-east','Loom Road, north-east')): add(nm,.8,.65,st[k] if k==0 else fr[k],st[k+1],20+k,[0,0,1.6,0][k],(1,0),fr[k+1])
add('Loom Road, north',.8,.65,fr[4],(190.,400.),30,0,(1,1));add('Loom Road, middle link',.7,.6,C('PierLoom',0,-60),C('BundleHall',0,-14.3),31,0,(1,0),C('BundleHall',0,-21));add('Tower link',.7,.6,C('RootTower',0,16),C('BundleHall',0,-27),32,0,(1,1))
json.dump([dict(t,p=np.round(t['p'],3).tolist()) for t in trails],open('network.json','w'));new=trails[len(NET):];print('new trail',sum(len(t['p']) for t in new)*.5,'m')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f=plt.figure(figsize=(11,11));plt.imshow(H,origin='lower',extent=(-600,600,-600,600),cmap='gray');plt.contour(np.arange(-600,601,4),np.arange(-600,601,4),island.sd(np.stack(np.meshgrid(np.arange(-600,601,4),np.arange(-600,601,4)),-1).reshape(-1,2)).reshape(301,301),[0],colors='c')
plt.plot(T[:,0],T[:,1],'g.',ms=1);[plt.plot(*t['p'].T,'y' if i<len(NET) else 'r',lw=1.6) for i,t in enumerate(trails)];[plt.annotate(k,v(0,0),color='w',fontsize=9) for k,v in B.items()];plt.savefig('trails.png',dpi=90,bbox_inches='tight')
