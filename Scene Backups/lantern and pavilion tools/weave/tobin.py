import numpy as np,glob,os
os.makedirs('weave/bin',exist_ok=True)
def w(n,d):
    with open(f'weave/bin/{n}.bin','wb') as f: np.array([len(d['P']),d['T'].size],'<i4').tofile(f);np.c_[d['P'],d['N'],d['U'],d['L'],d['C']].astype('<f4').tofile(f);d['T'].astype('<i4').tofile(f)
    print(n,len(d['P']),len(d['T']))
for g in glob.glob('weave/lan_*.npz')+glob.glob('weave/pav_*.npz')+glob.glob('weave/stair_*.npz'): w(os.path.basename(g)[:-4],dict(np.load(g)))
d=dict(np.load('weave/lan_cloth.npz'));k=d['P'][d['T']][:,:,1].min(1)<15;T=d['T'][k];u=np.unique(T);m=np.full(len(d['P']),-1);m[u]=np.arange(len(u));w('lan_wall',{**{q:d[q][u] for q in 'PNULC'},'T':m[T]})
