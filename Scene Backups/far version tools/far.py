import sys,subprocess,json
from cmpn import *
PX=1/20*np.pi/180          # a headset pixel, in radians
TOLPX=float(sys.argv[1]) if len(sys.argv)>1 else 1.;NEAR=25.  # nothing swaps nearer than this many metres
G=collections.OrderedDict()
for l in open('bld/mats.txt'):
    f=l.rstrip('\n').split('\t');G.setdefault(f[1],[]).append(f)
def dp(c,r,tol):
    "which rings to keep: path within tol, thickness within tol"
    n=len(c);k={0,n-1};st=[(0,n-1)]
    if np.linalg.norm(c[0]-c[-1])<1e-3 and n>4:k|={n//3,2*n//3};st=[(0,n//3),(n//3,2*n//3),(2*n//3,n-1)]
    while st:
        a,b=st.pop()
        if b-a<2:continue
        i=np.arange(a+1,b);ab=c[b]-c[a];L=ab@ab;u=np.clip((c[i]-c[a])@ab/L,0,1) if L>1e-12 else np.zeros(len(i));e=np.linalg.norm(c[i]-c[a]-u[:,None]*ab,axis=1);e=np.maximum(e,np.abs(r[i]-(r[a]+u*(r[b]-r[a]))));j=e.argmax()
        if e[j]>tol:j=i[j];k.add(j);st+=[(a,j),(j,b)]
    return np.array(sorted(k))
def tube(G_,tol):
    R,S=G_.shape[:2];closed=np.linalg.norm(G_[:,0,:3]-G_[:,-1,:3],axis=1).max()<2e-3
    if not closed:return None
    c=G_[:,:-1,:3].mean(1);d=G_[...,:3]-c[:,None];rad=np.linalg.norm(d,axis=2).mean(1);ri=dp(c,rad,tol);rm=rad.max();s=S-1
    for q in range(3,S):
        if rm*(1-np.cos(np.pi/q))<=tol:s=q;break
    s=min(s,S-1);si=np.linspace(0,S-1,s+1).round().astype(int);H=G_[ri][:,si].copy();f=lambda k:(np.pi/k)/np.sin(np.pi/k);g=f(s)/f(S-1);H[...,:3]=c[ri][:,None]+d[ri][:,si]*g;return H
def gtris(H,ref):
    r,s=H.shape[:2];i,j=np.mgrid[0:r-1,0:s-1];q=(i*s+j).ravel();T=np.r_[np.c_[q,q+s,q+1],np.c_[q+1,q+s,q+s+1]];p=H.reshape(-1,22);f=np.cross(p[T[:,1],:3]-p[T[:,0],:3],p[T[:,2],:3]-p[T[:,0],:3]);return T if (f*p[T[:,0],3:6]).sum()*ref>=0 else T[:,::-1]
jobs=[];out=[];before=collections.Counter();after=collections.Counter();cache={};new_h={}
for gid,fs in G.items():
    size=float(fs[0][2]);n=int(fs[0][4]);h=[next((float(f[6]) for f in fs if int(f[5])==i),None) for i in range(n)];kind='/'.join(fs[0][0].split('/')[:2])
    if 'Older droops' in kind or 'Net Pav' in kind or fs[0][11]=='RugLift':continue
    for lv in range(1,n):
        hs=h[lv-1]
        if hs is None:continue
        dist=size*1.732/hs
        if lv==1 and dist<NEAR and h[-1]:new_h[gid]=size*1.732/NEAR;dist=NEAR
        tol=dist*PX*TOLPX
        for f in fs:
            if int(f[5])!=lv:continue
            src=[q for q in fs if q[5]=='0' and q[11]==f[11]]
            before[kind,lv]+=int(f[10])
            if not src:print('no near part for',f[0],f[7],f[11]);after[kind,lv]+=int(f[10]);continue
            inv=np.linalg.inv(np.array(f[13].split(','),float).reshape(4,4));rec=[];out.append(dict(key=f[9],id=f[8],kind=kind,lv=lv,tol=tol,rec=rec))
            for q in src:
                if q[9] not in cache:
                    V,T=rd('bld/'+q[9]+'.bin');cache[q[9]]=[(V[vi],np.searchsorted(vi,t)) for vi,t in comps(V,T) if len(t)]
                M=inv@np.array(q[13].split(','),float).reshape(4,4);I=np.allclose(M,np.eye(4),atol=1e-5);sc=np.cbrt(abs(np.linalg.det(M[:3,:3])));Nm=np.linalg.inv(M[:3,:3]).T
                for V,t in cache[q[9]]:
                    ext=np.ptp(V[:,:3],0).max()*sc
                    if ext<tol*1.0:continue                # smaller than a pixel from here
                    H=None
                    g=grid(V) if len(t)>=8 else None
                    if g is not None and len(t)==(g.shape[0]-1)*(g.shape[1]-1)*2:H=tube(g,tol/sc)
                    if H is not None:
                        a=V[t];ref=np.sign((np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3])*a[:,0,3:6]).sum()) or 1;A=H.reshape(-1,22);B=gtris(H,ref);j=-1
                    else:
                        A=V;B=t;j=-1
                        if len(t)>4:j=len(jobs);jobs.append((V[:,:3],t,tol/sc))
                    if not I:A=A.copy();A[:,:3]=A[:,:3]@M[:3,:3].T+M[:3,3];A[:,3:6]=A[:,3:6]@Nm.T;A[:,3:6]/=np.maximum(np.linalg.norm(A[:,3:6],axis=1,keepdims=True),1e-9);A[:,18:21]=A[:,18:21]@M[:3,:3].T;A[:,18:21]/=np.maximum(np.linalg.norm(A[:,18:21],axis=1,keepdims=True),1e-9);B=B if np.linalg.det(M[:3,:3])>0 else B[:,::-1]
                    rec.append((A,B,j,I or np.linalg.det(M[:3,:3])>0))
with open('jobs.bin','wb') as w:
    w.write(struct.pack('i',len(jobs)))
    for p,t,tol in jobs:w.write(struct.pack('iif',len(p),len(t),tol)+p.astype('<f4').tobytes()+t.astype('<i4').tobytes())
print(len(jobs),'pieces to collapse');subprocess.check_call([os.path.abspath('qem/bin/qem.exe'),'jobs.bin','jobs.out']);b=open('jobs.out','rb').read();o=0;res=[]
for _ in jobs:n=struct.unpack_from('i',b,o)[0];res.append(np.frombuffer(b,'<i4',n*3,o+4).reshape(-1,3));o+=4+12*n
for f in glob.glob('newb/*'):os.remove(f)
lst=[]
for r in out:
    vs=[];ts=[];n=0
    for A,B,j,up in r['rec']:
        if j>=0:B=res[j] if up else res[j][:,::-1]
        if not len(B):continue
        u,i=np.unique(B,return_inverse=True);vs.append(A[u]);ts.append(i.reshape(-1,3)+n);n+=len(u)
    if not vs:vs=[np.zeros((3,22))];ts=[np.array([[0,0,0]])]
    V=np.concatenate(vs);T=np.concatenate(ts);after[r['kind'],r['lv']]+=len(T)
    with open('newb/'+r['key']+'.bin','wb') as w:w.write(struct.pack('ii',len(V),T.size)+T.astype('<i4').tobytes()+V.astype('<f4').tobytes())
    lst.append(r['id']+'\t'+r['key'])
open('newb/list.txt','w').write('\n'.join(lst));json.dump(new_h,open('newb/h.json','w'))
near=collections.Counter()
for fs in G.values():
    for f in fs:
        if f[5]=='0':near['/'.join(f[0].split('/')[:2])]+=int(f[10])
for k in sorted(before):print(k,'near',near[k[0]],'old far',before[k],'new far',after[k])
print('totals',sum(before.values()),'->',sum(after.values()),'groups swapped later',len(new_h))
