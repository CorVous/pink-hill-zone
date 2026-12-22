# world centroids of this job's new triangles
import sys;sys.path.insert(0,'th')
from relamp import *;from scipy.spatial import cKDTree as KD
def rn(k):
    b=open('th/fix1/%s.bin'%k,'rb').read();n,m=map(int,np.frombuffer(b[:8],'<i4'));return np.frombuffer(b[8:8+n*DT.itemsize],DT),np.frombuffer(b[8+n*DT.itemsize:],'<i4').reshape(-1,3)
C=[];Lb=[];tags=['lamp','rope','cut or weave','rug']
for f in glob.glob('th/fix1/*_0_*.bin'):
    k=os.path.basename(f)[:-4];h=int(k.split('_')[0]);V,T=rn(k);v,t=rd(k);a=V['p'][T].mean(1);b=v['p'][t].mean(1);d=KD(b).query(a)[0];m=d>.0005
    if m.any():L=np.round(V['w'][T[m,0],0]);g=V['c'][T[m,0],3]>128;C.append(wo(h,a[m].astype(float)) if 0 else rot(h,a[m].astype(float))+plog.PLC[h][:3]);Lb.append(np.where(g,0,np.where(L==7,1,2)))
C=np.concatenate(C);np.savez('nt.npz',C=C,lab=np.concatenate(Lb),tags=np.array(tags));print(len(C),np.bincount(np.concatenate(Lb)))
