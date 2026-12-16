from tube import *
n='LoomTreeRugLift';V,N,U,C,T=load(n);ch=[a for a,c in chains(V,T) if U[3][a,2].min()<1 and V[a][:,1].max()-V[a][:,1].min()>5 and not c and len(a)<80]
print('edges',[(len(a),V[a][:,1].min().round(1)) for a in ch])
A,B,D=lods(n)
def rads(a,R):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[a],axis=0),axis=1))];e=np.minimum(d,d[-1]-d);return R*np.clip(e/1.5,.15,1)
for i,(t,s,k) in enumerate(((A,.22,7),(B,.5,4),(D,0,0))):
    print(i,write(f'm/lift_{i}.msh',V,N,(t,[tube(V,N,a,rads(a,.04),s,k) for a in ch] if k else [])))
print('col',write('m/lift_col.msh',V,N,(B,[])))
for f in ['CarpetLoomDroop']+[g[2:-4] for g in __import__('glob').glob('m/Rug*.bin')]:
    f=f.replace('\\','');V,N,U,C,T=load(f)
    for i,t in enumerate(lods(f)):write(f'm/{f}_{i+1}.msh',V,N,(t,[]))
