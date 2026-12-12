# The island's underside: a woven hem, a layered cliff, then an inverted mountain with hanging spires.
import numpy as np, glob, island
from scipy import ndimage as nd
from scipy.spatial import cKDTree
H=np.fromfile('height.bin','<f4').reshape(1201,1201); at=lambda x,z:nd.map_coordinates(H,[np.clip(z+600,0,1200),np.clip(x+600,0,1200)],order=1)
rim=[]
for f in glob.glob('ground/*_new.bin'):
    b=open(f,'rb').read(); nv,ni=np.frombuffer(b[:8],'<i4'); O=np.frombuffer(b[8:8+nv*52],'<f4').reshape(-1,13)[:,:3].astype(float); T=np.frombuffer(b[8+nv*52:],'<i4').reshape(-1,3)
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=np.sort(E,1); u,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); e=E[i[c==1]]
    S=np.abs(island.sd(O[e.ravel()][:,[0,2]])).reshape(-1,2); e=e[S.max(1)<.8]; m=O[e]; rim.append(m.reshape(-1,6))
R=np.concatenate(rim); L=np.linalg.norm(R[:,:3]-R[:,3:],axis=1); print('rim edges',len(R),'length',L.sum(),'outline',island.PERIM)
n=np.maximum(2,(L/.15).astype(int)+1); P=np.concatenate([a[:3]+(a[3:]-a[:3])*np.linspace(0,1,k)[:,None] for a,k in zip(R,n)]); th=np.arctan2(P[:,2],P[:,0]); o=np.argsort(th); P=P[o]; th=th[o]
M=1664; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,[0,2]],axis=0),axis=1))]   # roughly even columns, by angle weighted with length
ang=np.linspace(-np.pi,np.pi,M,endpoint=False); Rr=np.interp(ang,th,np.hypot(P[:,0],P[:,2]),period=2*np.pi); Ry=np.interp(ang,th,P[:,1],period=2*np.pi)
Rr=np.maximum(Rr,nd.maximum_filter1d(Rr,3,mode='wrap')*.5+Rr*.5)+.12
def grid(seed,n=64): return nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n,n,n)),1.1,mode='wrap')
def noise(p,size,seed,g={}):
    if seed not in g: a=grid(seed); g[seed]=a/a.std()
    q=(p/size)%64; return nd.map_coordinates(g[seed],q.T,order=1,mode='grid-wrap')
rng=np.random.default_rng(3); cone=[(rng.uniform(0,2*np.pi),np.sqrt(rng.uniform(.02,.6)),rng.uniform(45,120),rng.uniform(55,120)) for _ in range(16)]
cp=np.array([[np.cos(a)*r*470,np.sin(a)*r*470,h,w] for a,r,h,w in cone])
smoothY=nd.gaussian_filter1d(Ry,40,mode='wrap')
# ring: (columns divider, inset m or None, share of the way in, depth under the rim)
rings=[(1,.6,0,.16),(1,0,0,.012),(1,.02,0,.42),(1,.9,0,.75),(1,1.3,0,2.6),(2,2.2,0,6),(2,2.6,0,10),(2,5,0,12.5),(2,6,0,18),(2,10,0,21),(2,12,0,28),(2,17,0,33),(2,24,0,39)]
for k,t in enumerate(np.linspace(.07,1,27)): rings.append((2 if k<2 else 4 if k<13 else 8,None,t,None))
V=[];C=[];ids=[];cnt=0;hem=[]
for j,(dv,ins,t,dep) in enumerate(rings):
    a=ang[::dv]; r=Rr[::dv]; y=Ry[::dv]; sy=smoothY[::dv]
    if ins is not None: rr=r-ins; yy=y*(1-min(max(j-1,0)/14,1))+sy*min(max(j-1,0)/14,1)-dep
    else:
        tt=t if t<1 else .9995; rr=r*(1-tt)+0*r; rr=np.minimum(rr,r-25); x,z=np.cos(a)*rr,np.sin(a)*rr; base=sy*(1-t)+(-8)*t
        d=40+185*np.clip((t-.04)/.96,0,1)**.72; q=np.c_[x,z]; sp=sum(h*np.exp(-((q-[cx,cz])**2).sum(1)/w**2*2.2) for cx,cz,h,w in cp)*np.clip((t-.05)/.2,0,1); yy=base-d-sp
        yy=np.minimum(yy,nd.minimum_filter1d(at(x,z),3)-14)
    p=np.c_[np.cos(a)*rr,yy,np.sin(a)*rr]
    if j>=4:
        amp=np.clip((j-3)/6,0,1); out=np.c_[np.cos(a),0*a,np.sin(a)]; q=p*[1,1.6,1]
        k=2.2*noise(q,5,1)+4.5*noise(q,14,2)+(9*(1-np.abs(noise(q,30,3)))+9*noise(q,52,4))*np.clip((j-6)/8,0,1); k=np.clip(k,-30,30)*np.clip((1-t)*4,0,1)*amp
        if ins is not None: k=np.minimum(k,ins-1.0)
        lead=np.clip((j-12)/6,0,1); p+=out*(k*(1-.6*lead))[:,None]; p[:,1]-=k*.9*lead+ (14*np.maximum(noise(p*[1,0,1],20,6),0)**1.5)*lead*(1-t*.5)
        if ins is None: p[:,1]=np.minimum(p[:,1],at(p[:,0],p[:,2])-9)
    V.append(p); ids.append(np.arange(len(a))+cnt); cnt+=len(a); C.append(np.full(len(a),1. if j<4 else 0.)); hem.append(np.full(len(a),j))
V=np.concatenate(V); HEM=np.concatenate(C); RI=np.concatenate(hem); F=[]
for A,B in zip(ids,ids[1:]):
    n,m=len(A),len(B); 
    if n==m:
        i=np.arange(n); k=(i+1)%n; F+=[np.c_[A[i],A[k],B[i]],np.c_[A[k],B[k],B[i]]]
    else:
        i=np.arange(m); k=(i+1)%m; F+=[np.c_[A[2*i],A[2*i+1],B[i]],np.c_[A[2*i+1],B[k],B[i]],np.c_[A[2*i+1],A[(2*i+2)%n],B[k]]]
F=np.concatenate(F); tri=V[F]; N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); ctr=tri.mean(1); cliff=(RI[F].max(1)<12)&(RI[F].min(1)>0); outw=(N[cliff]*np.c_[ctr[cliff,0],0*ctr[cliff,0],ctr[cliff,2]]).sum(1)
if np.median(outw)<0: F=F[:,[0,2,1]]; N=-N
print('verts',len(V),'tris',len(F),'down-facing share of the belly',(N[~cliff,1]<0).mean(),'lowest',V[:,1].min(),'clearance',(at(V[RI>12][:,0],V[RI>12][:,2])-V[RI>12][:,1]).min())
vn=np.zeros_like(V); 
for k in range(3): np.add.at(vn,F[:,k],N)
vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12
kd=cKDTree(V); ao=np.ones(len(V))
for rad,g in((8,.5),(28,.6),(70,.5)):          # hollow places are darker
    _,nb=kd.query(V,k=24,distance_upper_bound=rad); ok=nb<len(V); nb=np.where(ok,nb,0); d=V[nb]-V[:,None]; l=np.linalg.norm(d,axis=2)+1e-6; h=((d*vn[:,None]).sum(2)/l*ok).sum(1)/np.maximum(ok.sum(1),1); ao-=g*np.clip(h,-.3,1)
ao*=np.where(RI==3,.35,np.where(RI==4,.6,1)); ao=np.clip(ao,.2,1.15)/1.15
a=np.arctan2(ctr[:,2],ctr[:,0]); sec=((a+np.pi)/(2*np.pi)*16).astype(int).clip(0,15)
with open('under.bin','wb') as f:
    np.array([16],'<i4').tofile(f)
    for k in range(16):
        t=F[sec==k]; u=np.unique(t); m=np.full(len(V),-1); m[u]=np.arange(len(u)); np.array([len(u),t.size],'<i4').tofile(f); np.c_[V[u],vn[u],ao[u],HEM[u]].astype('<f4').tofile(f); m[t].astype('<i4').tofile(f)
# ---- rock textures ----
from PIL import Image
D='tex/src/cliff_side/cliff_side_'; g=lambda n:np.asarray(Image.open(D+n+'_2k.jpg').convert('RGB')).astype(float)/255
d=g('diff')**2.2; arm=g('arm'); lum=d@[.21,.72,.07]; lo=nd.gaussian_filter(lum,120,mode='wrap'); l=lum/lum.mean()*(lo.mean()/lo)**.6
warm=np.clip((d[...,0]/(d[...,2]+.02)-2)/7,0,1); w=nd.gaussian_filter(warm,1.5,mode='wrap')[...,None]
c=np.array([.25,.135,.205])*(1-w)+np.array([.40,.165,.17])*w; pale=np.clip((l-1.3)/1.2,0,1)[...,None]; c=c*(1-pale)+np.array([.50,.31,.33])*pale
c=np.clip(c*l[...,None]**.85*(.35+.65*arm[...,:1]),0,1); X='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Island/'
import os; os.makedirs(X,exist_ok=True); Image.fromarray((c**(1/2.2)*255).round().astype('u1')).save(X+'Island_Rock.png'); Image.open(D+'nor_gl_2k.jpg').convert('RGB').save(X+'Island_Rock_Normal.png'); print('rock mean',c.mean((0,1)))
