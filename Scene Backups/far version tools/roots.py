from lan import *
V0,T0=loadl('lan_frame0');k,l=parts(V0,T0)
def grid(Q,R,S):
    "back into rings (v along) and sides (u round), from the texture coordinates"
    o=np.argsort(Q[:,7],kind='stable').reshape(R,S);G=np.stack([Q[r[np.argsort(Q[r,6],kind='stable')]] for r in o])
    assert np.ptp(G[...,7],axis=1).max()<1e-3,np.ptp(G[...,7],axis=1).max();assert np.ptp(G[...,6],axis=0).max()<1e-3
    c=G[:,:-1,:3].mean(1);st=np.linalg.norm(np.diff(c,axis=0),axis=1);seam=np.linalg.norm(G[:,0,:3]-G[:,-1,:3],axis=1).max();return G,st.max()/np.median(st),seam
P=[]  # root and toe tubes as ring x side grids
chk=[]
for i in range(k):
    q=np.flatnonzero(l==i);n=len(q)
    if n==1575:g=grid(V0[q],63,25);chk.append(g[1:]);P.append(('root',g[0]))
    elif n==171:g=grid(V0[q],19,9);chk.append(g[1:]);P.append(('toe',g[0]))
print('longest step / usual step, seam gap',np.max(chk,0));print('roots',sum(a=='root' for a,_ in P),'toes',sum(a=='toe' for a,_ in P))
def thin(G,rs,ss):
    R,S=G.shape[:2];c=G[:,:-1,:3].mean(1);d=G[...,:3]-c[:,None];rad=np.linalg.norm(d,axis=2);dirn=d/np.maximum(rad,1e-6)[...,None]
    # the strands' grooves averaged out round the ring, so a thinned ring doesn't land in a groove or on a ridge
    x=rad[:,:-1];w=max(1,(S-1)//ss//2) if S>9 else 0
    sm=np.mean([np.roll(x,j,1) for j in range(-w,w+1)],0);sm=np.c_[sm,sm[:,:1]]
    ri=np.unique(np.linspace(0,R-1,rs).round().astype(int));si=np.linspace(0,S-1,ss+1).round().astype(int);H=G[ri][:,si].copy()
    grow=1/np.sinc(1/ss)*1.0;grow=1+(grow-1)*1.0   # fewer sides cut the corners: keep the same width on average
    H[...,:3]=c[ri][:,None]+dirn[ri][:,si]*(sm[ri][:,si]*grow)[...,None]
    m=dirn[ri][:,si]*.6+H[...,3:6]*.4 if S>9 else H[...,3:6];H[...,3:6]=m/np.linalg.norm(m,axis=2,keepdims=True)
    return H
def tris(H):
    r,s=H.shape[:2];i,j=np.mgrid[0:r-1,0:s-1];q=(i*s+j).ravel();T=np.r_[np.c_[q,q+s,q+1],np.c_[q+1,q+s,q+s+1]];p=H.reshape(-1,22);f=np.cross(p[T[:,1],:3]-p[T[:,0],:3],p[T[:,2],:3]-p[T[:,0],:3])
    return T if (f*p[T[:,0],3:6]).sum()>0 else T[:,::-1]
def make(root,toe,rest=None):
    vs=[];ts=[];n=0
    if rest is not None:vs.append(rest[0]);ts.append(rest[1]);n=len(rest[0])
    for a,G in P:
        z=root if a=='root' else toe
        H=thin(G,*z);vs.append(H.reshape(-1,22));ts.append(tris(H)+n);n+=H.shape[0]*H.shape[1]
    return np.concatenate(vs),np.concatenate(ts)
def rest(n,drop,capv):
    "everything in the old far mesh but its own invented roots"
    V,T=loadl(n);k,l=parts(V,T);c=np.bincount(l);keep=np.array([x not in drop for x in c]);
    # end caps of the toes: 7 or 9 vertex fans whose centre is far from the door
    d0=np.arctan2(126-134,-178+314)
    for i in range(k):
        if c[i] in capv:
            p=V[l==i,:3].mean(0);dd=abs((np.arctan2(p[2],p[0])-d0+np.pi)%(2*np.pi)-np.pi)
            if np.hypot(p[0],p[2])>18.5:keep[i]=False
    f=keep[l[T[:,0]]];u,inv=np.unique(T[f],return_inverse=True);print(n,'kept',np.bincount(c[keep])[:700].nonzero()[0],f.sum());return V[u],inv.reshape(-1,3)
def put(n,V,T,f='newl'):
    with open(f'{f}/{n}.bin','wb') as w:w.write(struct.pack('ii',len(V),T.size)+T.astype(np.int32).tobytes()+V.astype(np.float32).tobytes())
    print(n,'verts',len(V),'tris',len(T),'bounds',V[:,:3].min(0).round(1),V[:,:3].max(0).round(1))
if __name__=='__main__':
    print('LOD0 bounds',V0[:,:3].min(0).round(1),V0[:,:3].max(0).round(1))
    put('lan_frame1',*make((32,12),(10,6),rest('lan_frame1',(455,70),(7,))))
    put('lan_frame2',*make((17,6),(5,4),rest('lan_frame2',(102,),(5,))))
    put('lan_rootcol',*make((32,12),(10,8),rest('lan_frame2',(102,),(5,))))
