import numpy as np, csv, json, scipy.sparse as sp
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw
H=np.fromfile('height.bin','<f4').reshape(1201,1201); h=nd.gaussian_filter(H,1.5)
T=np.array([(float(r[1]),float(r[3]),float(r[6])) for r in csv.reader(open('trees.csv'))]); U=np.array([[float(v) for v in r[:4]] for r in csv.reader(open('hummocks.csv'))])
kd=cKDTree(T[:,:2]); R0,R1,C0,C1=270,1120,40,880; n0,n1=R1-R0,C1-C0; ii,jj=np.mgrid[R0:R1,C0:C1]; P=np.stack([jj.ravel()-600,ii.ravel()-600],1).astype(float)
dt=kd.query(P)[0]; du=cKDTree(U[:,[0,2]]).query(P)[0]
den=np.zeros_like(H); np.add.at(den,(np.clip(T[:,1].round().astype(int)+600,0,1200),np.clip(T[:,0].round().astype(int)+600,0,1200)),1); den=nd.gaussian_filter(den,14)*(2*np.pi*14**2); dl=den[R0:R1,C0:C1].ravel()
base=1+6*np.clip((3.2-dt)/1.2,0,1)+np.where(dt<2.1,60,0)+1.5*np.clip((2-du)/1,0,1)+.6*np.exp(-dl/3)
N=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a or b) and np.gcd(a,b)==1]; idx=np.arange(n0*n1).reshape(n0,n1); h_=h[R0:R1,C0:C1]
def path(s,g,cost):
    c_=cost.reshape(n0,n1); I_,J_,V_=[],[],[]
    for a,b in N:
        A=(slice(max(0,-a),n0-max(0,a)),slice(max(0,-b),n1-max(0,b))); B=(slice(max(0,a),n0-max(0,-a)),slice(max(0,b),n1-max(0,-b)))
        L=np.hypot(a,b); gr=np.abs(h_[B]-h_[A])/L; I_.append(idx[A].ravel());J_.append(idx[B].ravel());V_.append((L*(.5*(c_[A]+c_[B])+(gr/.16)**2*1.3+np.maximum(0,gr-.3)*40)).ravel())
    G=sp.csr_matrix((np.concatenate(V_),(np.concatenate(I_),np.concatenate(J_))),shape=(n0*n1,)*2)
    f=lambda q:idx[int(np.clip(round(q[1])+600-R0,0,n0-1)),int(np.clip(round(q[0])+600-C0,0,n1-1))]
    si,k=f(s),f(g); D,pr=dijkstra(G,indices=si,return_predecessors=True); o=[k]
    while o[-1]!=si:o.append(pr[o[-1]])
    return np.array([P[q] for q in o[::-1]])
def res(p,st):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],max(3,int(s[-1]/st)+1)); return np.stack([np.interp(t,s,p[:,k]) for k in(0,1)],1)
def relax(p,e0,e1):
    p=res(np.r_[[e0],nd.gaussian_filter1d(p,1.5,axis=0,mode='nearest'),[e1]],.5)
    for it in range(400):
        d,i=kd.query(p); tg=np.gradient(p,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; nr=np.c_[-tg[:,1],tg[:,0]]; side=((p-T[i,:2])*nr).sum(1)
        for t in np.unique(i[d<T[i,2]+1.9]):      # one trunk pushes the whole bend to one side
            m=(i==t)&(d<T[i,2]+1.9); k=np.where(m)[0][np.argmin(d[m])]; side[m]=1 if side[k]>=0 else -1
        away=nr*np.sign(side)[:,None]; f=nd.gaussian_filter1d(away*np.clip(T[i,2]+1.9-d,0,1.5)[:,None],3,axis=0)
        q=nd.gaussian_filter1d(p+f*1.2,2.2,axis=0,mode='nearest'); q[0]=e0;q[-1]=e1; p=res(q,.5)
    return p
trails=[dict(name='Main loop',width=1.,wear=1.,p=np.fromfile('trail.bin','<f4').reshape(-1,2).astype(float))]
def snap(q):
    b=min(((np.hypot(*(t['p']-q).T).min(),k) for k,t in enumerate(trails))); p=trails[b[1]]['p']; return p[np.argmin(np.hypot(*(p-q).T))].copy()
def add(name,width,wear,W,seed,ends=(1,1),disc=0):
    """W = wished points; ends: 1 = joins an existing trail there"""
    a=snap(W[0]) if ends[0] else np.array(W[0],float); b=snap(W[-1]) if ends[1] else np.array(W[-1],float)
    w=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n0,n1)),20); w/=w.std(); old=np.concatenate([t['p'] for t in trails]); d=cKDTree(old).query(P)[0]
    fr=np.ones(len(P))
    for q in (a,b): fr*=np.clip((np.hypot(*(P-q).T)-12)/25,0,1)
    cost=base+.5*np.clip(w.ravel(),-1,2)+5*np.clip((22-d)/14,0,1)*fr
    K=[a]+[np.array(q,float) for q in W[1:-1]]+[b]; seg=[path(u,v,cost) for u,v in zip(K,K[1:])]
    if len(seg)>1:
        K=[a]+[q[len(q)//2] for q in seg]+[b]; seg=[path(u,v,cost) for u,v in zip(K,K[1:])]
    p=relax(np.concatenate(seg),a,b); trails.append(dict(name=name,width=width,wear=wear,p=p,disc=disc)); dd,i=kd.query(p); hh=nd.map_coordinates(H,[p[:,1]+600,p[:,0]+600],order=1); gr=np.abs(hh[4:]-hh[:-4])/2
    print(f'{name}: {len(p)*.5:.0f} m, clear {(dd-T[i,2]).min():.2f}, over 30% {(gr>.3).sum()*.5:.0f} m, min gap {d[idx[(p[len(p)//2,1]+600-R0).astype(int),(p[len(p)//2,0]+600-C0).astype(int)]]:.0f}')
add('North-east loop',.85,.85,[(-70,215),(40,290),(60,380),(-60,410),(-150,315)],11)
add('North-west loop',.85,.85,[(-215,315),(-235,420),(-360,440),(-400,330),(-345,212)],12)
add('North link',.7,.6,[(-70,405),(-150,430),(-232,400)],13)
add('Glade shortcut',.7,.65,[(-258,275),(-290,170),(-395,95)],14)
add('South-west loop',.8,.75,[(-350,30),(-450,-60),(-430,-180),(-300,-240),(-215,-170),(-150,130)],15)
add('West viewpoint',.65,.55,[(-395,360),(-500,330)],16,(1,0),2.4)
add('East viewpoint',.65,.55,[(60,320),(190,400)],17,(1,0),2.4)
add('Hollow spur',.6,.5,[(-440,-120),(-530,-60)],18,(1,0),2.)
add('Fir cut',.6,.5,[(-20,290),(-20,380)],19)
json.dump([dict(t,p=np.round(t['p'],3).tolist()) for t in trails],open('network.json','w'))
al=np.concatenate([t['p'] for t in trails]); ud=cKDTree(al).query(U[:,[0,2]])[0]; print('total m',len(al)*.5,'in forest',.5*(nd.map_coordinates(den,[al[:,1]+600,al[:,0]+600],order=1)>3).sum(),'hummocks <1.8:',(ud<1.8).sum())
I=Image.open('map.png').convert('RGB'); D=ImageDraw.Draw(I)
for t in trails:
    D.line([(x+600,600-z) for x,z in t['p']],fill=(255,255,255) if t['wear']==1 else (255,235,120),width=3 if t['wear']==1 else 2)
I.crop((30,120,880,900)).resize((1275,1170)).save('map2.png')
