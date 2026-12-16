import sys;from ml import *
ORD={'Fir':{2:(1,0)}} # which source submesh goes first
def fir2(V,T,mode):
    c=comps(V,T);v=[];f=[];n=0
    for k in range(c.max()+1):
        t=T[c==k];i=np.unique(t);P=V[i]
        if len(t)==2:v.append(P);m={a:b+n for b,a in enumerate(i)};f+=[[m[x] for x in q] for q in t];n+=len(i);continue
        u=P[:,10].round(2);w=P[:,11];lo,hi=w.min(),w.max();R={}
        for r in(0,.5,1):
            s=np.abs(u-r)<.1;R[r]=[P[s&(np.abs(w-x)<.05)].mean(0) for x in(lo,(lo+hi)/2,hi)]
        if mode=='fold':  # spine and both edges, no middle
            rows=[R[0],R[1]];L=[a for q in rows for a in q];F=[(0,3,1),(1,3,4),(1,4,2),(2,4,5)]
        elif mode=='six':
            rows=[R[0],R[.5],R[1]];L=[rows[0][1],*rows[1],*rows[2]];F=[(0,2,1),(0,3,2),(1,2,4),(2,5,4),(2,3,5),(3,6,5)]
        else:             # spine's bend kept, the fold flattened to its mean height
            L=[]
            for r in(0,.5,1):
                a,m,b=R[r];d=(m[:3]-(a[:3]+b[:3])/2)*.5;a,b=a.copy(),b.copy();a[:3]+=d;b[:3]+=d;nn=a[3:6]+b[3:6]+m[3:6];nn/=np.linalg.norm(nn);a[3:6]=a[3:6]*.5+nn*.5;b[3:6]=b[3:6]*.5+nn*.5;L+=[a,b]
            F=[(0,2,1),(1,2,3),(2,4,3),(3,4,5)]
        v.append(np.array(L));f+=[[x+n for x in q] for q in F];n+=len(L)
    return np.concatenate(v).astype(np.float32),np.array(f)
def put(name,parts):
    vs=[];S=[];n=0
    for V,T in parts:
        i,inv=np.unique(T,return_inverse=True);vs.append(V[i]);S.append(inv.reshape(-1,3)+n);n+=len(i)
    V=np.concatenate(vs)
    with open(f'new/{name}.bin','wb') as w:
        w.write(struct.pack('ii',len(V),len(S)))
        for s in S:w.write(struct.pack('i',s.size)+s.astype(np.int32).tobytes())
        w.write(V.astype(np.float32).tobytes())
    print(name,'verts',len(V),'tris',[len(s) for s in S],flush=True)
def part(n,l,s):V,S=load(n,l);return V,S[s]
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else 'flat'
    put('Fir_LOD1',[part('Fir',1,0),part('Fir',0,1)])
    put('Fir_LOD2',[fir2(*part('Fir',0,1),m),part('Fir',2,1)])
    for n in'KnotTree,NetCanopy,Parasol,SkeinParasol,LaceParasol,YarnColumn,Bristlecone,LoomBanyan'.split(','):
        put(n+'_LOD1',[part(n,1,0),part(n,0,1)]);put(n+'_LOD2',[part(n,2 if n=='YarnColumn' else 1,0),part(n,0,1)])
    put('Gum2_LOD2',[part('Gum2',1,0),part('Gum2',0,1)])
