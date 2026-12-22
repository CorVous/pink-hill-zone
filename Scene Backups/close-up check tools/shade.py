# large flat walls got their baked shade from their corners only (buried in posts), so they came out dark next to finely cut window panels
from hr import *
T0=time.time();world('ta.bin');key=al['r'].astype(np.int64)*64+al['s'];uu,st_=np.unique(key,return_index=True);prim=np.arange(len(al))-st_[np.searchsorted(uu,key)]
mt=np.array([meta[(int(k//64),int(k%64))][3] for k in uk])[inv];ph=np.array([meta[(int(k//64),int(k%64))][2].split('/')[0] for k in uk])[inv]
n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-12)[:,None];E=np.stack([np.linalg.norm(v[:,(i+1)%3]-v[:,i],axis=1) for i in range(3)],1);alt=A/np.maximum(E.max(1),1e-9)
b=np.nonzero(np.isin(mt,['WovenPlant','WovenCord'])&(ph!='x')&(alt>.45))[0];
if os.environ.get('SMALL'):
    kk=lambda b_:(np.round(v[b_].reshape(-1,3)*500).astype(np.int64)@np.array([73856093,19349663,83492791]))+np.repeat(np.round(n[b_]*8).astype(np.int64)@np.array([7,77,777]),3)+np.repeat(key[b_]*1000003,3)
    b0=b;b=np.nonzero((mt=='WovenPlant')&(alt>.1)&(alt<=.45)&(E.max(1)>.9))[0];dup=np.isin(kk(b),kk(b0))
print('big tris',len(b),'area',A[b].sum()/2)
TOP=np.array([-314.,205.,134.]);G=48;i=np.arange(G);r=np.sqrt((i+.5)/G);a=i*np.pi*(3-5**.5);Hm=np.stack([r*np.cos(a),r*np.sin(a),np.sqrt(1-r*r)],1)
def light(p,nn): return np.concatenate([light1(p[i:i+60000],nn[i:i+60000]) for i in range(0,len(p),60000)])
def light1(p,nn):
    P=p+nn*.025;t=np.cross(nn,np.where(np.abs(nn[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));t/=np.linalg.norm(t,axis=1)[:,None];bb=np.cross(nn,t);D=t[:,None]*Hm[None,:,:1]+bb[:,None]*Hm[None,:,1:2]+nn[:,None]*Hm[None,:,2:]
    d,h=rays(np.repeat(P,G,0),D.reshape(-1,3),14.,np.full(len(P)*G,-7));d=d.reshape(-1,G);sky=np.where(d<0,np.where(D[...,1]>-.05,1,.45),.10+.10*np.minimum(d/3,1)).mean(1)
    s=TOP-P;s/=np.linalg.norm(s,axis=1)[:,None];d,h=rays(P+s*.02,s,30.,np.full(len(P),-7));vis=(d<0)*1.;nd=np.clip(((nn*s).sum(1)+.3)/1.3,0,1)
    k=(.55*np.clip(sky*1.15,0,1)+.75*nd*vis)/(.55+.75*nd);return .105+.895*k
c=v[b].mean(1);V_=v[b].reshape(-1,3);N_=np.repeat(n[b],3,0);cc=np.repeat(c,3,0);L=np.linalg.norm(cc-V_,axis=1)[:,None]
ko=light(V_,N_);q=[light(V_+(cc-V_)*np.minimum(f,m/L),N_) for f,m in ((.3,.5),(.6,1.2))];kn=.5*q[0]+.5*q[1]
ke=np.where(ko<.25,np.interp(ko,[.15,.17,.25],[.112,.115,.25]),ko);ke=np.where(kn>.3,ke,ko);R=(kn/ke)**(1/2.2);print('ratio pct',np.percentile(R,[1,10,25,50,75,90,99]).round(2),'sec %.0f'%(time.time()-T0))
o=np.zeros(len(b)*3,np.dtype([('r','<i4'),('s','<i4'),('c','<i4'),('m','<f4')]));o['r'],o['s'],o['c']=np.repeat(r_[b],3),np.repeat(s_[b],3),(prim[b][:,None]*3+np.arange(3)).ravel();o['m']=np.where(np.abs(R-1)<.08,1,np.clip(R,.7,2.7))
if os.environ.get('SMALL'): o=o[~dup]
with open(os.environ.get('CF','col.bin'),'wb') as f: np.int32(len(o)).tofile(f);o.tofile(f)
