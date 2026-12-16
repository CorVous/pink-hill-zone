import numpy as np,os,re
from scipy.spatial import cKDTree
exec(open('py/roofio.py').read());exec(open('py/thatch.py').read())
os.makedirs('data/roofnew',exist_ok=True);out=open('data/roofnew/list.txt','w');tot=[[0,0] for i in range(3)]
for name,R in ROOFS.items():
    SEC={};pts=[];sid=[]
    for n in IDX:
        g=re.match(name+r'_(\d+)_plant(\d)$',n)
        if not g:continue
        V,T=load(n);m=(np.rint(V[T,12])==0).all(1);m&=R['keep'](V[T,:3].mean(1));s,l=int(g[1]),int(g[2]);SEC[s,l]=(n,V,T,m)
        if l==0 and m.any():pts+=list(V[T[m],:3].mean(1));sid+=[s]*int(m.sum())
    pts=np.array(pts);sid=np.array(sid)
    for l in range(3):
        NV,NT=build(name,l);have=sorted({s for (s,k),e in SEC.items() if k==l and e[3].any()});ok=np.isin(sid,have)
        own=sid[ok][cKDTree(pts[ok]).query(NV[NT,:3].mean(1))[1]];used=0
        for (s,k),(n,V,T,m) in SEC.items():
            if k!=l or not m.any():continue
            keep=T[~m];add=NT[own==s];i=np.unique(keep);j=np.unique(add);used+=len(add)
            mi=np.zeros(len(V),'i4');mi[i]=np.arange(len(i));mj=np.zeros(len(NV),'i4');mj[j]=np.arange(len(j))+len(i)
            O=V[i].copy();b=np.rint(O[:,12])==0   # the brooms: their straw is muhly now, so keep the shading and drop the dye
            if b.any():y=O[b,14:17]@np.array([.3,.59,.11]);O[b,14:17]=np.clip(128*y/max(np.median(y),1),70,165)[:,None]
            A=np.concatenate([O,NV[j]]).astype('<f4');B=np.concatenate([mi[keep].reshape(-1),mj[add].reshape(-1)]).astype('<i4')
            assert len(B),n
            with open(f'data/roofnew/{n}.bin','wb') as f:np.array([len(A),len(B)],'<i4').tofile(f);A.tofile(f);B.tofile(f)
            out.write(n+'|'+IDX[n][1]+'\n');tot[l][0]+=len(T);tot[l][1]+=len(B)//3
            assert len(keep)+m.sum()==len(T)
        assert used==len(NT),(name,l,used,len(NT))
out.close();print('tris per lod old,new',tot)
