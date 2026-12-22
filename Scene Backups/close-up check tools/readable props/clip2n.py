import numpy as np,struct
from hr import al
z=np.load('ana.npz');tid=z['tid'];d=open('clip.out','rb').read();n=struct.unpack('<i',d[:4])[0];o=4
key=al['r'].astype(np.int64)*64+al['s'];uu,s0=np.unique(key,return_index=True);prim=np.arange(len(al))-s0[np.searchsorted(uu,key)]
assert (al['r'][tid]==z['r']).all() and (al['s'][tid]==z['s']).all()
D=np.zeros((n,3),'<i4');A=[]
for i in range(n):
    t,c=struct.unpack('<ii',d[o:o+8]);o+=8;g=tid[t];q=(al['r'][g],al['s'][g],prim[g]);D[i]=q
    if c:
        x=np.zeros(c,np.dtype([('r','<i4'),('s','<i4'),('p','<i4'),('v','<f4',9),('b','<f4',9),('n','<f4',9)]));x['r'],x['s'],x['p']=q;x['v']=np.nan;x['n']=np.nan;x['b']=np.frombuffer(d[o:o+36*c],'<f4').reshape(-1,9);A.append(x);o+=36*c
from scipy.spatial import cKDTree
VV=np.memmap('tt.bin',np.float32,'r',offset=4,shape=(len(z['r']),3,3));o=4;TT=[]
for i in range(n):t,c=struct.unpack('<ii',d[o:o+8]);o+=8+36*c;TT.append(t)
hit=cKDTree(np.load('nt.npz')['C']).query(np.array(VV[np.array(TT)]).mean(1),distance_upper_bound=.05)[0]<.003;ks={tuple(x) for x in D[hit]};A=[x for x in A if (x['r'][0],x['s'][0],x['p'][0]) in ks];D=D[hit];n=len(D);print('new ones',n)
A=np.concatenate(A);print(len(A),len(D),'bary sum',np.abs(A['b'].reshape(-1,3,3).sum(2)-1).max())
open('cadd.bin','wb').write(np.int32(len(A)).tobytes()+A.tobytes());open('cdel.bin','wb').write(np.int32(len(D)).tobytes()+D.tobytes())
