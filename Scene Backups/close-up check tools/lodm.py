import numpy as np,time
from scipy.spatial import cKDTree
T0=time.time();dt=np.dtype([('r','<i4'),('s','<i4'),('v','<f4',(9,))]);al=np.fromfile('preclip/tris.bin',dt);key=al['r'].astype(np.int64)*64+al['s'];uu,s0=np.unique(key,return_index=True)
def rd(f,w,ty):
    A=np.full((len(al),3,w),np.nan if ty=='<f4' else 255,np.float32);d=open(f,'rb').read();o=0;k=w*np.dtype(ty).itemsize
    while o<len(d):
        r,s,n=np.frombuffer(d[o:o+12],'<i4');o+=12;q=np.frombuffer(d[o:o+k*n],ty).reshape(-1,3,w);o+=k*n
        if n: j=s0[np.searchsorted(uu,int(r)*64+int(s))];A[j:j+n//3]=q
    return A
C0=rd('cols0.bin',4,np.uint8)[:,:,:3];C1=rd('cols4.bin',4,np.uint8)[:,:,:3];U0=rd('uvs0.bin',3,'<f4');U1=rd('uvs.bin',3,'<f4')
z=np.fromfile('col_outl.bin',np.dtype([('r','<i4'),('s','<i4'),('c','<i4'),('m','<f4')]),offset=4);j=s0[np.searchsorted(uu,z['r'].astype(np.int64)*64+z['s'])]+z['c']//3;C1[j,z['c']%3]=np.minimum(255,C1[j,z['c']%3]*z['m'][:,None])
V=al['v'].reshape(-1,3,3);n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
ch=(np.abs(C1-C0).max(2)>2)|(np.nan_to_num(np.abs(U1[:,:,:2]-U0[:,:,:2]).max(2))>.004);print('changed corners',ch.sum(),'%.0f s'%(time.time()-T0))
ok=~np.isnan(U0[:,0,0]);use=ok&np.isin(al['r'],np.unique(al['r'][ch.any(1)]))
R=np.repeat(al['r'][use],3);P=V[use].reshape(-1,3);Nn=np.repeat(n[use],3,0);c0=C0[use].reshape(-1,3);c1=C1[use].reshape(-1,3);u0=U0[use].reshape(-1,3);u1=U1[use].reshape(-1,3);o=np.argsort(R,kind='stable');R,P,Nn,c0,c1,u0,u1=[x[o] for x in(R,P,Nn,c0,c1,u0,u1)]
L=np.fromfile('lodv.bin','<f4').reshape(-1,12);lines=[l.rstrip('\n').split('\t') for l in open('lodv.txt')];a=0;out=open('lodset.bin','wb');tot=hit=0;nm=0;cu=cc=0;loose=[0];far_=[0]
for f in lines:
    k=int(f[2]);x=L[a:a+k];a+=k;I=np.concatenate([np.arange(*np.searchsorted(R,[int(r),int(r)+1])) for r in f[3].split(',')]) if f[3] else []
    if not len(I): continue
    F=lambda p,nn,u,c:np.c_[p*20,nn*.5,u[:,:2]*20,u[:,2:3]*10,c*.15]
    t=cKDTree(F(P[I],Nn[I]*0,u0[I],c0[I]));d,i=t.query(F(x[:,:3],x[:,3:6]*0,x[:,6:9],x[:,9:12]),distance_upper_bound=1.6,workers=8);g=np.isfinite(d);tot+=k;hit+=g.sum();q=I[i[g]]
    miss=np.nonzero(~g)[0]
    if len(miss):
        G=lambda p,nn,u:np.c_[p*20,nn*1.2,u[:,2:3]*10];t2=cKDTree(G(P[I],Nn[I],u0[I]));d2,i2=t2.query(G(x[miss,:3],x[miss,3:6],x[miss,6:9]),distance_upper_bound=1.2,workers=8);g2=np.isfinite(d2);i[miss[g2]]=i2[g2];q2=I[i2[g2]];near=np.abs((x[miss[g2],9:12].max(1)+1)/(c0[q2].max(1)+1)-1)<.25;g[miss[g2][near]]=True;loose[miss.shape[0] and 0]+=near.sum();far_[0]+=(~near).sum()
        q_=np.zeros(k,bool);q_[miss]=True
    else: q_=np.zeros(k,bool)
    w=np.nonzero(g)[0];q=I[i[g]];du=u1[q,:2]-u0[q,:2];du[q_[g]]=0;rc=(c1[q].max(1)+.5)/(c0[q].max(1)+.5);m=(np.abs(du).max(1)>.004)|(np.abs(rc-1)>.012)
    if not m.any(): continue
    w=w[m];nu=x[w,6:8]+du[m];nc=np.clip(np.round(x[w,9:12]*rc[m][:,None]),0,255);cu+=(np.abs(du[m]).max(1)>.004).sum();cc+=(np.abs(rc[m]-1)>.012).sum();nm+=1
    r=np.zeros(len(w),np.dtype([('i','<i4'),('u','<f4',2),('c','<f4',3)]));r['i'],r['u'],r['c']=w,nu,nc;out.write(np.array([int(f[0]),len(w)],'<i4').tobytes());out.write(r.tobytes())
out.close();print('loose',loose,'shade differs',far_,'verts',tot,'matched',hit,'meshes to edit',nm,'uv',cu,'colour',cc,'%.0f s'%(time.time()-T0))
