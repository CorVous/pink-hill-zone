# geometry additions: tubes, triangles; writes add.bin / move bin
from S import *
r_=np.asarray(L('r'));s_=np.asarray(L('s'));key=al['r'].astype(np.int64)*64+al['s'];uk,st_=np.unique(key,return_index=True);primA=np.arange(len(al))-st_[np.searchsorted(uk,key)];prim=primA[tid]
rec=[]
def tri(src,p,b,n): rec.append((r_[src],s_[src],prim[src],np.ravel(p),np.ravel(b),np.ravel(n)))
def tube(a,b,r,src,k=6,r1=None):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;ln=np.linalg.norm(d);d/=ln;u=np.cross(d,[1,0,0] if abs(d[0])<.8 else [0,0,1]);u/=np.linalg.norm(u);w=np.cross(d,u);r1=r if r1 is None else r1
    t=np.arange(k)*2*np.pi/k;N_=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w
    E=np.eye(3);
    for i in range(k):
        j=(i+1)%k;A0,A1,B0,B1=a+r*N_[i],a+r*N_[j],b+r1*N_[i],b+r1*N_[j]
        for tr,nn,bb in (((A0,A1,B0),(N_[i],N_[j],N_[i]),E),((A1,B1,B0),(N_[j],N_[j],N_[i]),E)):
            tr=np.array(tr);fn=np.cross(tr[1]-tr[0],tr[2]-tr[0])
            o3=[0,1,2] if fn@np.sum(nn,0)>0 else [0,2,1]
            tri(src,tr[o3],bb,np.array(nn)[o3])
        for c0,ring,dd in ((a,(A0,A1),-d),(b,(B0,B1),d)):
            tr=np.array([c0,*ring]);fn=np.cross(tr[1]-tr[0],tr[2]-tr[0]);o3=[0,1,2] if fn@dd>0 else [0,2,1];tri(src,tr[o3],E,np.tile(dd,(3,1)))
def save_add(name):
    D_=np.zeros(len(rec),np.dtype([('r','<i4'),('s','<i4'),('p','<i4'),('v','<f4',9),('b','<f4',9),('n','<f4',9)]))
    for i,x in enumerate(rec): D_[i]=x
    with open(name,'wb') as f: np.int32(len(rec)).tofile(f);D_.tofile(f)
    print('added tris',len(rec))
def save_move(disp,name):
    d=np.asarray(disp).reshape(-1,9);ch=np.nonzero(np.abs(d).max(1)>1e-6)[0]
    with open(name,'wb') as fo:
        np.int32(len(ch)).tofile(fo);r=np.zeros(len(ch),np.dtype([('r','<i4'),('s','<i4'),('p','<i4'),('o','<f4',9)]));r['r']=r_[ch];r['s']=s_[ch];r['p']=prim[ch];r['o']=d[ch];r.tofile(fo)
    print('moved tris',len(ch))
