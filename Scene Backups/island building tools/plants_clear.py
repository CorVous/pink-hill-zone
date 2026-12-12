import numpy as np,json,glob,rut,island,pads,csv
from scipy.spatial import cKDTree
from common import ground,ground0,H
F=[];SH=[]
for f in glob.glob('bin/*.json'):
    d=json.load(open(f));a=np.radians(90-d['yaw'])
    for part in('wood1','plant1'):
        try:m=np.load(f"bin/{d['name']}_{part}.npz")
        except FileNotFoundError:continue
        V=m['P'].astype(float);T=m['T'].reshape(-1,3);A=V[T];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2;A=A[A[:,:,1].min(1)<5];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2;n=np.minimum((ar/.04).astype(int)+1,4000);i=np.repeat(np.arange(len(A)),n);r=np.random.default_rng(1).random((len(i),2));r=np.where(r.sum(1,keepdims=True)>1,1-r,r);P=A[i,0]+(A[i,1]-A[i,0])*r[:,:1]+(A[i,2]-A[i,0])*r[:,1:]
        x=d['x']+P[:,0]*np.sin(a)+P[:,2]*np.cos(a);z=d['z']-P[:,0]*np.cos(a)+P[:,2]*np.sin(a);y=P[:,1]+d['y'];g=ground(x,z);k=(y>g-.35)&(y<g+1.3);F.append(np.c_[x,z][k])
for f in glob.glob('bin/*_sheet.npz'): P=np.load(f)['P'].reshape(-1,3);k=P[:,1]-ground(P[:,0],P[:,2])>.12;SH.append(P[k][:,[0,2]])
F=np.concatenate(F);F=np.unique(np.round(F/.12),axis=0)*.12;kf=cKDTree(F);ks=cKDTree(np.concatenate(SH));R={'Oxalis':.65,'Muhly':.55,'Sundew':.45}
def bad(q,r,f):
    x=rut.profile(q)[0];return (x<=.80+f*r/.85),(kf.query(q)[0]<.12+.6*r),(ks.query(q)[0]<.45)
for k in R:
    a=np.fromfile(k+'_inst.bin','<f4').reshape(-1,12).copy();q=a[:,[3,11]].astype(float);r=R[k]*np.linalg.norm(a[:,[1,5,9]],axis=1);t,b,s=bad(q,r,{'Oxalis':.6,'Muhly':.6,'Sundew':.5}[k]);cells=len({tuple(c) for c in np.floor(q/25).astype(int)});h=ground0(q[:,0],q[:,1]);dy=pads.fill(q,h);a[:,7]+=dy;keep=~(t|b|s);a[keep].tofile(f'newinst/{k}_inst.bin');print(k,len(a),'in',cells,'cells; on trails',t.sum(),'under buildings',(b&~t).sum(),'under cloth',(s&~t&~b).sum(),'moved with the ground',(np.abs(dy[keep])>.02).sum(),'left',keep.sum())
U=np.array([[float(v) for v in r[:4]] for r in csv.reader(open('hummocks.csv'))]);q=U[:,[0,2]];t,b,s=bad(q,U[:,3]*.9,1.);S=island.sd(q);g=(t|b|s)&(S>=7);U[g][:,:3].astype('<f4').tofile('newinst/hummocks_gone.bin');print('hummocks to clear',g.sum(),'trail',(t&g).sum(),'buildings',(b&g).sum())
