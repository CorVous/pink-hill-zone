# wears the lanes and tracks into the ground: splits triangles only under them, surface stays exactly where it was
import numpy as np,json;from scipy.spatial import cKDTree;from scipy import ndimage as nd
R=json.load(open('routes.json'));LN=json.load(open('lanes2.json'));WE=dict(main=1.,rope=.95,pile=.85,knot=.85,spin=.85,sel=.7,dye=.75,cloud=.7,cloud2=.65)
TR=[(k,np.array(l['p']),R['hf'][k],WE[k],1) for k,l in LN.items()]
allp={k:cKDTree(p) for k,p,*_ in TR};tv=[]
for n in('A1','A2','A3','B1','B3','C1','C2','C3','Centre'):
    r=open(f'm/{n}.bin','rb').read();nv=np.frombuffer(r[:4],'<i4')[0];A=np.frombuffer(r[8:8+nv*72],'<f4').reshape(nv,18);tv.append(A[(A[:,14]<.5)&(A[:,15]>.3)][:,[0,2]])
tv=cKDTree(np.concatenate(tv));tracks=[]
for k,p,w,we,_ in TR:                                       # ends that stop short of another lane or trail are joined to it
    p=list(p);ends=[1,1]
    for e in(0,-1):
        q=p[e];c=[(*t.query(q),t) for kk,t in allp.items() if kk!=k]+[(*tv.query(q),tv)];d,i,t=min(c,key=lambda c:c[0])
        if d<14:
            to=t.data[i];s=[q+(to-q)*f for f in np.linspace(0,1,max(2,int(d/.5)+1))[1:]];ends[e]=0;p=(s[::-1]+p) if e==0 else (p+s)
    tracks.append((k,np.array(p),w,we,ends));print(k,'open ends',ends)
for t in R['paths']:
    p=np.array(t['p']);
    if len(p)<3:continue
    far=t['len']>40;tracks.append((f"{t['kind']}{t['n']}",p,.5 if t['kind']=='door' else .36,(.8 if not far else .6) if t['kind']=='door' else .5,[0,0]))
N=[]
for k,(nm,p,w,we,en) in enumerate(tracks):
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.linspace(0,L[-1],max(3,int(L[-1]/.5)+1));p=np.c_[np.interp(u,L,p[:,0]),np.interp(u,L,p[:,1])];n=len(p)
    no=lambda sg,sd:(lambda a:a/a.std())(nd.gaussian_filter1d(np.random.default_rng(sd+10*k).standard_normal(n+400),sg/.5)[200:n+200] if n>8 else np.r_[1.,-1.]*1.)
    if n>8:
        both=.16*np.clip(no(4.5,1),-1.7,2.4)+.08*np.clip(no(30,4),-2,2);sd=lambda a:w*np.clip(1+both+.2*np.clip(no(1.9,a),-1.5,2.4)+.08*np.clip(no(.9,a+1),-2,2),.6,1.6);WL,WR=sd(5),sd(7)
    else:WL=WR=np.full(n,w)
    s=u;F=np.ones(n)
    for e in(0,1):
        if en[e]:d=(s if e==0 else s[-1]-s);F*=np.clip(d/10,0,1)**2*(3-2*np.clip(d/10,0,1))
    N.append(dict(p=p,kd=cKDTree(p),WL=WL,WR=WR,w=w,wear=we,F=F,lo=p.min(0)-12,hi=p.max(0)+12,nm=nm))
def near(t,q):
    p=t['p'];n=len(p);_,i=t['kd'].query(q);best=np.full(len(q),1e9);ar=np.zeros(len(q));sd=np.zeros(len(q))
    for k in(-1,0):
        a=np.clip(i+k,0,n-2);A=p[a];d=p[a+1]-A;u=np.clip(((q-A)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);r=q-A-d*u[:,None];l=np.hypot(*r.T);m=l<best;best[m]=l[m];ar[m]=(a+u)[m];sd[m]=(d[:,0]*r[:,1]-d[:,1]*r[:,0])[m]
    return best,ar,sd
def prof(q,x0,w0):
    e=np.exp(-7*np.minimum(x0,9));e=np.where((x0>=4.9)|(w0<=0),0,e);ws=e*w0
    for t in N:
        m=((q>t['lo'])&(q<t['hi'])).all(1)
        if not m.any():continue
        d,ar,sd=near(t,q[m]);g=lambda v:np.interp(ar,np.arange(len(v)),v);b=.5+.5*np.clip(sd/(.35*.5),-1,1);x=d/(g(t['WL'])*b+g(t['WR'])*(1-b));f=g(t['F']);x=x+(1-f)*1.2;k=np.exp(-7*np.minimum(x,9));e[m]+=k;ws[m]+=k*t['wear']*f
    x=np.clip(-np.log(e+1e-30)/7,0,5);hit=e>np.where((x0>=4.9)|(w0<=0),0,np.exp(-7*np.minimum(x0,9)))*1.01+1e-14;return np.where(hit,x,x0),np.where(hit,np.where(x<4.9,ws/(e+1e-30),0),w0)
def need(c,L):
    "how long an edge may be here"
    o=np.full(len(c),99.)
    for t in N:
        m=((c>t['lo'])&(c<t['hi'])).all(1)
        if not m.any():continue
        d=t['kd'].query(c[m])[0];lim=np.where(d-L[m]*.35<1.35*t['w'],np.clip(t['w']*.95,.55,1.5),np.maximum(1.8,(d-L[m]*.35-1.35*t['w'])*3+1.2));o[m]=np.minimum(o[m],lim)
    return o
tot=0
for n in('A1','A2','A3','B1','B3','C1','C2','C3','Centre'):
    r=open(f'm/{n}.bin','rb').read();nv,ni=np.frombuffer(r[:8],'<i4');A=np.frombuffer(r[8:8+nv*72],'<f4').reshape(nv,18).astype(float);T=np.frombuffer(r[8+nv*72:],'<i4').reshape(-1,3).astype(np.int64);n0=len(T)
    up=np.zeros(0)
    for it in range(8):
        E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();a,c=A[U[:,0]],A[U[:,1]];L=np.hypot(*(a-c)[:,[0,2]].T);split=(L>need((a+c)[:,[0,2]]/2,L))
        if not split.any():break
        mid=np.full(len(U),-1);mid[split]=len(A)+np.arange(split.sum());M=(a[split]+c[split])/2;M[:,3:6]/=np.linalg.norm(M[:,3:6],axis=1)[:,None];A=np.r_[A,M];m=mid[inv].reshape(3,-1).T;k=(m>=0).sum(1);out=[T[k==0]];t,q=T[k==3],m[k==3];out+=[np.c_[t[:,0],q[:,0],q[:,2]],np.c_[q[:,0],t[:,1],q[:,1]],np.c_[q[:,2],q[:,1],t[:,2]],q]
        for rr in range(3):
            o=[rr,(rr+1)%3,(rr+2)%3];tt=T[:,o];mm=m[:,o];z=(k==1)&(mm[:,0]>=0);t,q=tt[z],mm[z];out+=[np.c_[t[:,0],q[:,0],t[:,2]],np.c_[q[:,0],t[:,1],t[:,2]]];z=(k==2)&(mm[:,2]<0);t,q=tt[z],mm[z];out+=[np.c_[q[:,0],t[:,1],q[:,1]],np.c_[t[:,0],q[:,0],q[:,1]],np.c_[t[:,0],q[:,1],t[:,2]]]
        T=np.concatenate(out)
    x,w=prof(A[:,[0,2]],A[:,14],A[:,15]);lift=A[:,14]>=4.99;ch=(np.abs(x-A[:,14])>1e-3)|(np.abs(w-A[:,15])>1e-3)
    z=A[:,16];dk=.13*np.clip(1.15-x,0,1)*w*(A[:,14]>1.2);A[:,16]=np.where(ch,(1+z)*(1-dk)-1,z);A[:,14]=np.where(ch,x,A[:,14]);A[:,15]=np.where(ch,w,A[:,15])
    if ch.any():
        with open(f'm/{n}_new.bin','wb') as f:np.array([len(A),T.size],'<i4').tofile(f);A.astype('<f4').tofile(f);T.astype('<i4').tofile(f)
    print(n,'tris',n0,'->',len(T),'changed',ch.sum());tot+=len(T)-n0
print('added',tot)
