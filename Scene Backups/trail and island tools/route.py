import numpy as np, csv, heapq
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
H=np.fromfile('height.bin','<f4').reshape(1201,1201); h=nd.gaussian_filter(H,1.5)
T=[(float(r[1]),float(r[3]),float(r[6])) for r in csv.reader(open('trees.csv'))]; T=np.array(T)
U=np.array([[float(v) for v in r[:4]] for r in csv.reader(open('hummocks.csv'))])
near=np.zeros_like(H)
den=np.zeros_like(H); np.add.at(den,(np.clip(T[:,1].round().astype(int)+600,0,1200),np.clip(T[:,0].round().astype(int)+600,0,1200)),1); den=nd.gaussian_filter(den,14)*(2*np.pi*14**2)  # trees within ~14 m
ii,jj=np.mgrid[0:1201,0:1201]; P=np.stack([jj.ravel()-600,ii.ravel()-600],1)
dt,_=cKDTree(T[:,:2]).query(P); du,_=cKDTree(U[:,[0,2]]).query(P); dt=dt.reshape(H.shape); du=du.reshape(H.shape)
rng=np.random.default_rng(4); wob=nd.gaussian_filter(rng.standard_normal(H.shape),22); wob/=wob.std()
cost=1+6*np.clip((3.2-dt)/1.2,0,1)+np.where(dt<2.1,60,0)+1.5*np.clip((2-du)/1,0,1)+.35*np.clip(wob,-1,2)+.5*np.exp(-den/3)
N=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a or b) and np.gcd(a,b)==1]
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
R0,R1,C0,C1=560,1000,60,660     # z -40..400, x -540..60
c_=cost[R0:R1,C0:C1]; h_=h[R0:R1,C0:C1]; n0,n1=c_.shape; idx=np.arange(n0*n1).reshape(n0,n1); I_=[];J_=[];V_=[]
for a,b in N:
    A=(slice(max(0,-a),n0-max(0,a)),slice(max(0,-b),n1-max(0,b))); B=(slice(max(0,a),n0-max(0,-a)),slice(max(0,b),n1-max(0,-b)))
    L=np.hypot(a,b); gr=np.abs(h_[B]-h_[A])/L; w=L*(.5*(c_[A]+c_[B])+(gr/.16)**2*1.3+np.maximum(0,gr-.3)*40)
    I_.append(idx[A].ravel());J_.append(idx[B].ravel());V_.append(w.ravel())
G=sp.csr_matrix((np.concatenate(V_),(np.concatenate(I_),np.concatenate(J_))),shape=(n0*n1,)*2)
def astar(s,g):
    si=idx[int(s[1])+600-R0,int(s[0])+600-C0]; k=idx[int(g[1])+600-R0,int(g[0])+600-C0]
    D,pr=dijkstra(G,indices=si,return_predecessors=True); o=[k]
    while o[-1]!=si:o.append(pr[o[-1]])
    return [(q%n1+C0-600,q//n1+R0-600) for q in o[::-1]]
W=[(-6,8),(-62,205),(-120,300),(-250,290),(-400,235),(-440,110),(-370,0),(-8,-2)]
seg=[astar(a,b) for a,b in zip(W,W[1:])]
for it in range(2):      # drop the waypoints: join the middles of neighbouring stretches directly
    M=[q[int(len(q)*(.5,.45)[it])] for q in seg]; K=[W[0]]+M+[W[-1]]; seg=[astar(a,b) for a,b in zip(K,K[1:])]
pts=[]
for q in seg: pts+=q[:-1]
pts.append(W[-1]); p=np.array(pts,float)
def res(p,st):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],int(s[-1]/st)+1); return np.stack([np.interp(t,s,p[:,k]) for k in(0,1)],1)
p=res(p,.5); kd=cKDTree(T[:,:2])
e0,e1=p[0].copy(),p[-1].copy(); p=nd.gaussian_filter1d(p,10,axis=0,mode='nearest')
p=np.r_[[e0],p,[e1]]; p=res(p,.5)
for it in range(500):   # ease off trunks, stay smooth, ends pinned
    d,i=kd.query(p); away=(p-T[i,:2])/d[:,None]; need=T[i,2]+1.9
    f=nd.gaussian_filter1d(away*np.clip(need-d,0,1.5)[:,None],3,axis=0)
    p=p+f*1.2; q=nd.gaussian_filter1d(p,2.2,axis=0,mode='nearest'); q[0]=e0;q[-1]=e1; p=res(q,.5)
d,i=kd.query(p); hh=nd.map_coordinates(H,[p[:,1]+600,p[:,0]+600],order=1)
gr=np.abs(hh[4:]-hh[:-4])/2; k=np.argmax(gr); print('steepest at',p[k],'m over 30%:',(gr>.3).sum()*.5); print('len',len(p)*.5,'min clearance past trunk',(d-T[i,2]).min(),'grade pct 50/90/100',np.percentile(gr,[50,90,100]))
print('in forest m',.5*(nd.map_coordinates(den,[p[:,1]+600,p[:,0]+600],order=1)>3).sum())
ud,_=cKDTree(p).query(U[:,[0,2]]); print('hummocks within 1.2/1.8',(ud<1.2).sum(),(ud<1.8).sum())
t=p[2:]-p[:-2]; an=np.unwrap(np.arctan2(t[:,1],t[:,0])); cur=np.abs(nd.gaussian_filter1d(np.gradient(an,.5),2)); print('tightest radius',1/cur.max())
p.astype('<f4').tofile('trail.bin')
I=Image.open('map.png').convert('RGB'); D=ImageDraw.Draw(I); D.line([(x+600,600-z) for x,z in p],fill=(255,255,255),width=3); I.crop((60,160,760,760)).resize((1050,900)).save('map2.png')
