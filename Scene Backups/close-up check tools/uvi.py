# uv islands on walls: line the smaller island's pattern up with the larger one it is set into
from uvm import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
def edges(U):
    ok=np.nonzero(~np.isnan(U[:,0,0]))[0];lay=U[ok,0,2].round().astype(np.int64);P=v[ok];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=np.maximum(2*A,1e-12)[:,None]
    g=np.round(P*500).astype(np.int64);h=(g[...,0]*73856093)^(g[...,1]*19349663)^(g[...,2]*83492791);key=al['r'][ok].astype(np.int64)*64+lay;E=[]
    for i,j in ((0,1),(1,2),(2,0)):
        a,b=h[:,i],h[:,j];sw=a>b;E.append((np.where(sw,b,a)*31+np.where(sw,a,b)*17+key*1000003,np.arange(len(ok)),np.where(sw,j,i),np.where(sw,i,j)))
    K,T,I0,I1=[np.concatenate([e[q] for e in E]) for q in range(4)];o=np.argsort(K,kind='stable');K,T,I0,I1=K[o],T[o],I0[o],I1[o];has=np.zeros(len(K),bool);pa,pb=[],[]
    for s in (1,2,3,4,5):
        m=np.nonzero(K[s:]==K[:-s])[0];a,b=T[m],T[m+s];d0=U[ok[a],I0[m],:2]-U[ok[b],I0[m+s],:2];d1=U[ok[a],I1[m],:2]-U[ok[b],I1[m+s],:2];g_=((n[a]*n[b]).sum(1)>.7)&(np.maximum(np.abs(d0).max(1),np.abs(d1).max(1))<.01);m=m[g_];has[m]=has[m+s]=True;pa.append(T[m]);pb.append(T[m+s])
    pa,pb=np.concatenate(pa),np.concatenate(pb);_,isl=cc(coo_matrix((np.ones(len(pa)),(pa,pb)),shape=(len(ok),len(ok))),directed=False)
    return ok,lay,P,n,A,isl,T[~has],I0[~has],I1[~has]
if __name__=='__main__':
    U=uvs();T0=time.time();ok,lay,P,n,A,isl,Te,E0,E1=edges(U);ia=np.bincount(isl,A);print('islands',len(ia),(ia>.1).sum(),'%.0f'%(time.time()-T0));world('ta.bin')
    p0,p1=P[Te,E0],P[Te,E1];L=np.linalg.norm(p1-p0,axis=1);m=(L>.06)&(ia[isl[Te]]>.05)&(np.abs(n[Te,1])<.5);Te,E0,E1,p0,p1,L=[x[m] for x in(Te,E0,E1,p0,p1,L)]
    d=(p1-p0)/L[:,None];nn=n[Te];o=np.cross(d,nn);cen=P[Te].mean(1);mid=(p0+p1)/2;sg=np.sign(((mid-cen)*o).sum(1));o*=sg[:,None]
    q=mid+o*.012+nn*.03;t,h=rays(q,-nn,.06,np.full(len(q),-7));inv_=np.full(len(al),-1);inv_[ok]=np.arange(len(ok));H_=np.where(h>=0,inv_[np.maximum(h,0)],-1)
    g=(H_>=0);g&=(al['r'][ok][Te]==al['r'][ok][np.maximum(H_,0)])&(lay[Te]==lay[np.maximum(H_,0)])&(isl[Te]!=isl[np.maximum(H_,0)])&((n[Te]*n[np.maximum(H_,0)]).sum(1)>.7);w=np.nonzero(g)[0];print('probes',len(q),'touching another island',len(w))
    hp=q[w]-nn[w]*t[w][:,None];hp=hp-o[w]*.012   # back onto the shared line
    def uvat(tri,p):
        a,b,c=P[tri,0],P[tri,1],P[tri,2];v0,v1,v2=b-a,c-a,p-a;d00,d01,d11,d20,d21=[(x*y).sum(1) for x,y in((v0,v0),(v0,v1),(v1,v1),(v2,v0),(v2,v1))];D=d00*d11-d01*d01;y=(d11*d20-d01*d21)/D;z=(d00*d21-d01*d20)/D;u=U[ok[tri],:,:2];return u[:,0]*(1-y-z)[:,None]+u[:,1]*y[:,None]+u[:,2]*z[:,None]
    me=uvat(Te[w],mid[w]);ot=uvat(H_[w],hp);df=ot-me;a=isl[Te[w]];b=isl[H_[w]];sm=ia[a]<ia[b]
    import collections;gr=collections.defaultdict(list)
    for x,y,dd,ll,s in zip(a,b,df,L[w],sm):
        if s: gr[x].append((y,dd,ll))
    fix={};st=collections.Counter()
    for x,l in gr.items():
        by=collections.Counter()
        for y,dd,ll in l: by[y]+=ll
        y=by.most_common(1)[0][0];D=np.array([dd for yy,dd,_ in l if yy==y]);ref=D[0];D=ref+(D-ref)-np.round(D-ref);md=np.median(D,0);sp_=np.abs(D-md).max()
        r=md-np.round(md);st['ok' if np.abs(r).max()<.02 else 'shift' if sp_<.08 else 'uneven']+=1
        if np.abs(r).max()>=.02 and sp_<.08: fix[x]=(y,md)
    print(st);cx=collections.Counter(lay[np.nonzero(isl==x)[0][0]] for x in list(fix)[:400]);print('layers (first 400)',cx)
    # follow the chain up to the biggest island
    off=np.zeros((len(ia),2))
    for x in fix:
        y,o_=fix[x];s=o_.copy();k=0
        while y in fix and k<6: s+=fix[y][1];y=fix[y][0];k+=1
        off[x]=s
    ch=np.nonzero(np.abs(off[isl]).max(1)>0)[0];key=al['r'].astype(np.int64)*64+al['s'];uu,st_=np.unique(key,return_index=True);prim=np.arange(len(al))-st_[np.searchsorted(uu,key)];kk=ok[ch]
    rec=np.zeros(len(ch)*3,np.dtype([('r','<i4'),('s','<i4'),('c','<i4'),('u','<f4'),('v','<f4')]));rec['r'],rec['s'],rec['c']=np.repeat(r_[kk],3),np.repeat(s_[kk],3),(prim[kk][:,None]*3+np.arange(3)).ravel();nu=U[kk,:,:2]+off[isl[ch]][:,None];rec['u'],rec['v']=nu[...,0].ravel(),nu[...,1].ravel()
    with open('uvfix.bin','wb') as f: np.int32(len(rec)).tofile(f);rec.tofile(f)
    print('islands moved',len(fix),'tris',len(ch),'%.0f'%(time.time()-T0))
