# Light probes from traced light: a LightProbes asset with its net of tetrahedra, written as Unity text.
import numpy as np,sys
from scipy.spatial import Delaunay
src,out,name=sys.argv[1:4]
a=np.fromfile(src,'f4').reshape(-1,15).astype('f8');rng=np.random.default_rng(1)
a[:,:3]+=rng.uniform(-.04,.04,(len(a),3))
# A far box round everything, so that nobody is ever outside the net. It holds plain outdoor light.
isl=a[-200:];mean=np.r_[np.median(a[a[:,1]>-900][-1200:,3:6],0),np.zeros(9)]
box=np.array([[x,y,z] for x in(-1500,1510) for y in(-610,900) for z in(-1490,1500)],float)
a=np.vstack([a,np.hstack([box,np.tile(mean,(8,1))])])
P=a[:,:3].astype('f4').astype('f8');D=Delaunay(P,qhull_options='Qbb Qc Qz Q12');T=D.simplices.copy();N=D.neighbors.copy()
def M(t):return np.linalg.det(np.stack([P[t[:,0]]-P[t[:,3]],P[t[:,1]]-P[t[:,3]],P[t[:,2]]-P[t[:,3]]],-1))
d=M(T);f=d<0;T[f]=T[f][:,[1,0,2,3]];N[f]=N[f][:,[1,0,2,3]];d=np.abs(M(T))
print('probes',len(P),'tets',len(T),'smallest volume',d.min()/6,'coplanar left out',len(D.coplanar))
K=np.linalg.inv(np.stack([P[T[:,0]]-P[T[:,3]],P[T[:,1]]-P[T[:,3]],P[T[:,2]]-P[T[:,3]]],-1))
# outer cells: one for each face of the hull
H=[];face={}
for t,k in np.argwhere(N<0):
    v=[T[t][j] for j in range(4) if j!=k];n=np.cross(P[v[1]]-P[v[0]],P[v[2]]-P[v[0]])
    if n@(P[T[t][k]]-P[v[0]])>0:v[1],v[2]=v[2],v[1]
    i=len(T)+len(H);N[t,k]=i;H.append([v,t])
for i,(v,t) in enumerate(H):
    for k in range(3):face.setdefault(frozenset(v[j] for j in range(3) if j!=k),[]).append((i,k))
nb=[[0,0,0] for _ in H]
for e in face.values():
    (i,k),(j,l)=e;nb[i][k]=len(T)+j;nb[j][l]=len(T)+i
rays=np.zeros((len(P),3))
for v,t in H:
    n=np.cross(P[v[1]]-P[v[0]],P[v[2]]-P[v[0]]);n/=np.linalg.norm(n)
    for q in v:rays[q]+=n
hull=sorted({q for v,_ in H for q in v})
print('hull probes',hull[:10],'first index expected',len(P)-8)
L=a[:,3:];c=np.zeros((len(P),27))
for k in range(3):
    l0=np.maximum(L[:,k],1e-4);v=L[:,3+3*k:6+3*k];v=v*np.minimum(1,1/np.maximum(np.linalg.norm(v,axis=1)/l0,1e-5))[:,None]
    c[:,k*9]=l0;c[:,k*9+1]=v[:,1];c[:,k*9+2]=v[:,2];c[:,k*9+3]=v[:,0]
g=lambda x:format(float(x),'.6g');o=[]
o.append(f'''%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!258 &25800000
LightProbes:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {name}
  m_Data:
    m_Tetrahedralization:
      m_Tetrahedra:''')
def tet(i,n,m):
    o.append('\n'.join(f'      {"- " if k==0 else "  "}indices[{k}]: {i[k]}' for k in range(4)));o.append('\n'.join(f'        neighbors[{k}]: {n[k]}' for k in range(4)));o.append('        matrix:');o.append('\n'.join(f'          e{r}{q}: {g(m[r][q])}' for r in range(3) for q in range(4)));o.append('        isValid: 1')
for i in range(len(T)):tet(T[i],N[i],np.hstack([K[i],np.zeros((3,1))]))
for i,(v,t) in enumerate(H):tet(v+[-1],nb[i]+[t],np.zeros((3,4)))
o.append('      m_HullRays:');o+=[f'      - {{x: {g(r[0])}, y: {g(r[1])}, z: {g(r[2])}}}' for r in rays]
o.append(f'''    m_ProbeSets:
    - m_Hash:
        serializedVersion: 2
        Hash: 5069706b48696c6c5a6f6e6550726f62
      m_Offset: 0
      m_Size: {len(P)}
    m_Positions:''');o+=[f'    - {{x: {g(p[0])}, y: {g(p[1])}, z: {g(p[2])}}}' for p in P]
o.append('    m_NonTetrahedralizedProbeSetIndexMap: []\n  m_BakedCoefficients:')
for r in c:o.append('\n'.join(f'  {"- " if k==0 else "  "}sh[{k:2d}]: {g(x)}' for k,x in enumerate(r)))
o.append('  m_BakedLightOcclusion:');occ='''  - m_ProbeOcclusionLightIndex: ffffffffffffffffffffffffffffffff
    m_Occlusion:
    - 1
    - 1
    - 1
    - 1
    m_OcclusionMaskChannel: ffffffff''';o+=[occ]*len(P)
open(out,'w',newline='\n').write('\n'.join(o)+'\n')
# reference values at random places, to check Unity reads the net the same way
q=np.vstack([rng.uniform([88,0,-234],[120,16,-170],(150,3)),rng.uniform([-560,-20,-560],[560,60,560],(150,3))]);s=D.find_simplex(q);b=D.transform[s];w=np.einsum('nij,nj->ni',b[:,:3],q-b[:,3]);w=np.c_[w,1-w.sum(1)];V=(c[D.simplices[s]]*w[...,None]).sum(1)
np.hstack([q,V]).astype('f4').tofile(out+'.check')
