import numpy as np,math,random
exec(open('py/treebin.py').read())
load0=load
exec(open('py/fir_trunk.py').read());exec(open('py/fir_bough.py').read())
exec(open('py/parasol.py').read())
P={}
for n,new in(('Fir',fir(0)),('Parasol',parasol(0))):
    for tag,(V,S) in(('old',load0(n+'_LOD0')),('new',new)):
        q=V[S[1]][...,:3];w=np.linspace(0,1,9);s=[(1-a-b)*q[:,0]+a*q[:,1]+b*q[:,2] for a in w for b in w if a+b<=1];p=np.concatenate(s);r=np.hypot(p[:,0],p[:,2]);b=np.floor(p[:,1]*2).astype(int)
        prof=[float(r[b==i].max()) if (b==i).any() else 0. for i in range(50)];P[n+tag]=prof
        print(n,tag,'lowest',p[:,1].min().round(2),'lowest within r<2.5',p[r<2.5,1].min().round(2) ,'within r<1.5',p[r<1.5,1].min().round(2))
open('data/profiles.txt','w').write('\n'.join(k+' '+' '.join('%.3f'%x for x in v) for k,v in P.items()))
