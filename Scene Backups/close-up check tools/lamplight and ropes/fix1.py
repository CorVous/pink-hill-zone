from relamp import *;from lamps import comps;from scipy.spatial import cKDTree as KD;import shutil,collections
t0=time.time();only=sys.argv[1].split(',') if len(sys.argv)>1 else None
keys=[os.path.basename(f)[:-4] for f in sorted(glob.glob('th/base2/*.bin'))]
if only:keys=[k for k in keys if k.split('_')[0] in only]
M={k:rd(k) for k in keys};ADD=collections.defaultdict(list);DEL=collections.defaultdict(list);RL=pickle.load(open('th/relamp.pkl','rb'));log=collections.Counter();CR=np.array([362.04,.1,-341.79])
wo=lambda h,p:rot(h,p)+plog.PLC[h][:3]
def verts(p,n,t,c,u,w):
    v=np.zeros(len(p),DT);v['p']=p;v['n']=n;v['t']=t;v['c']=c;v['u']=u;v['w']=w;return v
def grid(P,N,Tn,C_,U,w,closed=False):              # rows x cols, facing along N
    a,b=P.shape[:2];i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);p=P.reshape(-1,3);n=N.reshape(-1,3);f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);T=T[np.linalg.norm(f,axis=1)>1e-9]
    f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);bad=(f*n[T].mean(1)).sum(1)<0;T[bad]=T[bad][:,::-1];return verts(p,n,Tn.reshape(-1,4),C_.reshape(-1,4),U.reshape(-1,2),w),T
def tube(P,R,n,layer,col,vs=1.2,lamp=0.,ends=True):
    P=np.asarray(P,float);k=len(P);R=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(R)),R);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];pn=np.cross(t[0],[0,1,0] if abs(t[0,1])<.9 else [1,0,0]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    p=np.zeros((k,n+1,3));N=p.copy();Tn=np.zeros((k,n+1,4));U=np.zeros((k,n+1,2))
    for i in range(k):
        pn=pn-t[i]*(pn@t[i]);pn/=np.linalg.norm(pn);bn=np.cross(t[i],pn);g=np.arange(n+1)*2*np.pi/n;d=pn*np.cos(g)[:,None]+bn*np.sin(g)[:,None];p[i]=P[i]+d*R[i];N[i]=d;Tn[i,:,:3]=-pn*np.sin(g)[:,None]+bn*np.cos(g)[:,None];Tn[i,:,3]=-1;U[i]=np.c_[g/2/np.pi,np.full(n+1,L[i]*vs)]
    sh=.62+.38*np.clip(N[...,1]*.5+.5,0,1);C_=np.zeros((k,n+1,4));C_[...,:3]=np.asarray(col)[:3]*sh[...,None];o=[grid(p,N,Tn,C_.round(),U,(layer,lamp))]
    if ends:
        for i,s in((0,-1),(-1,1)):
            v=verts(np.r_[p[i][:-1],P[i][None]],np.tile(t[i]*s,(n+1,1)),np.r_[Tn[i][:-1],Tn[i][:1]],np.r_[C_[i][:-1],C_[i].mean(0)[None]],np.r_[U[i][:-1],U[i][:1]],(layer,lamp));q=np.array([[j,(j+1)%n,n] for j in range(n)]);f=np.cross(v['p'][q[0,1]]-v['p'][q[0,0]],v['p'][n]-v['p'][q[0,0]]);o.append((v,q if f@(t[i]*s)>0 else q[:,::-1]))
    return o
RUG={};DONE=set()
# relamp indices first (they count the original vertices), then the cut meshes, whose first vertices are the same ones
for f in glob.glob('th/stray_*.pkl'):
    m,r=pickle.load(open(f,'rb'))
    for k in m:
        if k in M:M[k]=m[k];DONE.add(k)
    for k in r:RUG[k]=r[k]
for k in keys:
    if k in RL:i,x=RL[k];M[k][0]['w'][i,1]=x
# ---- 1 lamplight on the big pieces
# ---- 2 lamps
B7=7
for k,j,c,s,col in L_:
    if k not in M or len(j) not in(142,80,48):continue
    if min(s)<.75*max(s) or max(s)<.1:continue
    V,T=M[k];l=int(k.split('_')[1]);g=T[:,0];qq=V['p'][T].mean(1);jj=np.nonzero((V['c'][g,3]>128)&(abs(qq-c)<=s/2+.002).all(1))[0];DEL[k].append(jj);log['lampmiss']+=len(jj)!=len(j);old=V[np.unique(T[jj])];R=max(s[0],s[2])/2;Hh=s[1]/2
    n,rows=((18,15),(12,7),(8,5))[l];y=np.linspace(-1,1,rows);y=np.sign(y)*abs(y)**.9;r=np.sqrt(np.clip(1-abs(y)**2.5,0,1))**.95;r=np.maximum(r,.3);dim=np.ones(rows)
    if l==0:g=np.arange(rows)%2==0;r=np.where(g,r*.955,r*1.01);dim=np.where(g,.66,1.)
    else:dim*=.86
    dim=dim*(1-.22*abs(y)**2);g=np.arange(n+1)*2*np.pi/n;P=np.stack([r[:,None]*R*np.cos(g),np.repeat((y*Hh)[:,None],n+1,1),r[:,None]*R*np.sin(g)],-1);N=P/np.array([R,Hh,R])**1.;N/=np.linalg.norm(N,axis=2)[...,None];Tn=np.stack([-np.sin(g),0*g,np.cos(g),0*g-1],-1);Tn=np.repeat(Tn[None],rows,0);U=np.stack(np.broadcast_arrays(g*R*.9,(y*Hh)[:,None]),-1)
    cc=np.zeros((rows,n+1,4));base=np.array([255,214,150.]);cc[...,:3]=np.where(True,base,0)*dim[:,None,None];cc[...,2]*=(1-.12*abs(y))[:,None];cc[...,3]=255
    w=(np.median(old['w'][:,0]),np.median(old['w'][:,1]));ADD[k].append(grid(P+c,N,Tn,cc.round(),U,w))
    for e in(0,-1):                                  # ends: a dark wooden ring
        q=np.r_[P[e][:-1],[[0,P[e][0,1],0]]]+c;d=1 if e else -1;v=verts(q,np.tile([0,d,0],(n+1,1)),np.tile([1,0,0,-1],(n+1,1)),np.tile([70,42,28,0],(n+1,1)),q[:,[0,2]],(0,0));f=np.array([[a,(a+1)%n,n] for a in range(n)]);x=np.cross(q[1]-q[0],q[n]-q[0]);ADD[k].append((v,f if x[1]*d>0 else f[:,::-1]))
    log['lamps%d'%l]+=1
# ---- 3 see stray.py, run first
import look as _b;_b.BIN=_b.SP+'base_tt.bin'            # measure on the world without these additions
# ---- 4 ridge ropes
XS=[]
for k in [k for k in keys if k.endswith('_0_wood')]:
    h=int(k.split('_')[0]);V,T=M[k];L=np.round(V['w'][T[:,0],0]);x=np.nonzero(L==7)[0]
    if h==31 or not len(x):continue
    cp=comps(V['p'],T[x])
    for c in np.unique(cp):
        j=x[cp==c]
        if len(j)<100:continue
        q=V['p'][np.unique(T[j])].astype(float);s=np.ptp(q,0)
        if s.max()<2 or s[1]<.35 or min(s[0],s[2])<.8 or s[1]>4:continue
        a=q[q[:,1].argmax()];d=np.linalg.norm((q-a)[:,[0,2]],axis=1);o=q[d>.5*max(s[0],s[2])]
        if not len(o):continue
        b=o[o[:,1].argmax()]
        if abs(a[1]-b[1])>.6:continue
        def drop(e):
            d=np.linalg.norm((q-e)[:,[0,2]],axis=1);m=(d>.35)&(d<.75);return min(((e[1]-q[m][:,1])/d[m]).min(),9) if m.sum()>3 else 0
        if min(drop(a),drop(b))<.3:continue
        XS.append((h,a,b,V['c'][np.unique(T[j])]))
S=[];RI=[];RP=[];n=25
for h,a,b,c in XS:
    p=a+(b-a)*np.linspace(.0,1,n)[:,None];s=np.cross((b-a)/np.linalg.norm(b-a),[0,1,0])
    for o in(-.05,0,.05):S.append(rot(h,p+s*o)+plog.PLC[h][:3])
S=np.array(S).reshape(-1,3);t,_=look.rays(S+[0,1.2,0],np.tile([0,-1.,0],(len(S),1)),np.full(len(S),2.4));t=t.reshape(-1,3,n);yy=np.where(t<0,-9,1.2-t).max(1);acc=[]
for (h,a,b,c),dy in zip(XS,yy):
    if (np.abs(dy[1:-1])>.55).sum()>1:continue                # not a ridge line
    e_=np.r_[[dy[1:4].mean()]*3,dy[1:-1],[np.median(dy[-6:-1])]*3];e_=np.array([np.median(e_[i:i+7]) for i in range(n-2)]);dy[1:-1]=np.where(abs(dy[1:-1]-e_)>.15,e_,dy[1:-1])   # a strut or a chimney is not the roof
    p=a+(b-a)*np.linspace(0,1,n)[:,None];dy=np.clip(dy,-.55,.55);dy[0]=dy[1]=dy[1] if abs(dy[1])<.3 else 0;dy[-1]=dy[-2];sm=np.convolve(np.r_[dy[0],dy,dy[-1]],[.25,.5,.25],'valid');p[:,1]+=np.maximum(sm,dy)-.004;p[0,1]=max(p[0,1],a[1]-.05);p[-1,1]=max(p[-1,1],b[1]-.05)
    lum=c[:,:3].sum(1);col=c[lum>=np.percentile(lum,80)][:,:3].mean(0)*1.05;acc.append((h,(a+b)/2));RP.append((h,p.copy()));RI.append((h,*wo(h,p[[0,-1]])))
    for l,sd in((0,8),(1,5),(2,4)):ADD[f'{h}_{l}_wood']+=tube(p[::(1,2,3)[l]],(.075,.075),sd,7,np.minimum(col,255),ends=l==0)
    log['ridge']+=1
pickle.dump(RP,open('th/ridgepath.pkl','wb'));pickle.dump(RI,open('th/ridgeline.pkl','wb'));pickle.dump(acc,open('th/ridges.pkl','wb'))
# ---- 5 bare round sheds get a weave
for h in(261,262,264,271):
    for l in range(3):
        k=f'{h}_{l}_plant'
        if k not in M:continue
        V,T=M[k];P=V['p'][T].astype(float);n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n_,axis=1);L=np.round(V['w'][T[:,0],0]);cp=comps(V['p'],T);ar=np.bincount(cp,A/2*((L==5)&(abs(n_[:,1])<.5*A)));z=np.nonzero((ar[cp]>4)&(L==5)&(abs(n_[:,1])<.5*A))[0];i=np.unique(T[z]);V['w'][i,0]=1;V['u'][i]*=.55/.84;log['shed walls%d %.0fm2'%(l,A[z].sum()/2)]+=1
# ---- 6 horns on 81
def cat(P,m):
    P=np.array(P,float);Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]];o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(m)/m:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
for l in range(3):
    k=f'81_{l}_wood'
    if k not in M:continue
    V,T=M[k];cp=comps(V['p'],T);hi=np.full(cp.max()+1,-9.);np.maximum.at(hi,cp,V['p'][T][:,:,1].max(1));DEL[k].append(np.nonzero(hi[cp]>6)[0])
    for sd in(-1,1):
        q=cat([(sd*1.0,3.6,3.2),(sd*1.75,4.35,3.18),(sd*2.35,5.05,3.05),(sd*2.45,5.8,2.88),(sd*2.05,6.4,2.75),(sd*1.75,6.62,2.7)],(4,2,1)[l]);ADD[k]+=tube(q,(.27,.24,.19,.13,.07,.025),(14,9,6)[l],3,(236,216,180),.7);log['horn']+=1
for h,e,p in pickle.load(open('th/hand.pkl','rb')):
    if h not in(76,27):continue
    for l in range(3):
        k=f'{h}_{l}_wood'
        if k in M:V,T=M[k];z=np.nonzero((np.round(V['w'][T[:,0],0])==7)&(KD(p).query(wo(h,V['p'][T].astype(float).mean(1)))[0]<.32))[0];DEL[k].append(z);log['hand']+=len(z)
def cen(V,T,x):
    c=comps(V['p'],T[x]);p=V['p'][T[x]];n=c.max()+1;a=np.full((n,3),9e9);b=-a;np.minimum.at(a,c,p.min(1));np.maximum.at(b,c,p.max(1));return c,(a+b)/2,np.linalg.norm(b-a,axis=1)
for h in {int(k.split('_')[0]) for k in DONE}:         # crumbs of rope left inside a wall by the cut
    for l in range(3):
        k=f'{h}_{l}_wood';V,T=M[k];kp=np.ones(len(T),bool)
        for d in DEL[k]:kp[d]=0
        v,t=rd(k);x=np.nonzero(kp&(np.round(V['w'][T[:,0],0])==7))[0];y=np.nonzero(np.round(v['w'][t[:,0],0])==7)[0]
        if len(x) and len(y):c,m,z=cen(V,T,x);_,m0,_=cen(v,t,y);g=(KD(m0).query(m)[0]>.002)&(z<.45);DEL[k].append(x[g[c]]);log['crumbs']+=int(g.sum())
import look as _l
if '76_0_plant' in M:                                 # the next door's frame shows as a crescent through the round wall
    for l in range(3):
        k=f'76_{l}_plant';V,T=M[k];w=wo(76,V['p'][T].astype(float).mean(1));z=np.nonzero((np.round(V['w'][T[:,0],0])==6)&(np.abs(w-CR)<(.28,.55,.28)).all(1))[0];DEL[k].append(z);log['crescent%d'%l]=len(z)
for k in RUG:
    V,T=RUG[k]
    if len(T):
        c=comps(V['p'],T);p=V['p'][T];n=c.max()+1;a=np.full((n,3),9e9);b=-a;np.minimum.at(a,c,p.min(1));np.maximum.at(b,c,p.max(1));g=np.linalg.norm(b-a,axis=1)[c]>.4;log['rug crumbs']+=int((~g).sum());RUG[k]=(V,T[g])
for h in {int(k.split('_')[0]) for k in DONE}:
    for l in range(3):
        k=f'{h}_{l}_plant';V,T=M[k];v,t=rd(k);x=np.nonzero(np.isin(np.round(V['w'][T[:,0],0]),(4,5)))[0];y=np.nonzero(np.isin(np.round(v['w'][t[:,0],0]),(4,5)))[0];c,m,z=cen(V,T,x);_,m0,_=cen(v,t,y);g=(KD(m0).query(m)[0]>.002)&(z<.4);DEL[k].append(x[g[c]]);log['lining crumbs']+=int(g.sum())
# the rug is drawn as deep as its carving, and 74's steep lining came through it along the ridge
if '74_0_plant' in M:
    _,A,B=[r for r in RI if r[0]==74][0];d_=(B-A)[[0,2]];L_=np.linalg.norm(d_);d_/=L_
    for l in range(3):
        V,T=M[f'74_{l}_plant'];w=wo(74,V['p'].astype(float));q=w[:,[0,2]]-A[[0,2]];al=q@d_;of=np.abs(q[:,0]*d_[1]-q[:,1]*d_[0]);y=A[1]+(B[1]-A[1])*al/L_
        m=(np.round(V['w'][:,0])!=6)&(al>-.3)&(al<L_+.3)&(of<.5)&(np.abs(w[:,1]-y)<.7);print('74 lining',l,m.sum(),(w[m,1]-y[m]).round(2)[:8],np.unique(np.round(V['w'][m,0])));V=V.copy();V['p'][m,1]-=.07;M[f'74_{l}_plant']=(V,T)
# ---- 7 the ground falls away under 84's stair: its wall goes on down in the house's own foot weave
if '84_0_plant' in M:
    xs=np.linspace(-7.2,.44,20);bt=[]
    for y in(-.2,.8):
        o=wo(84,np.stack([xs,0*xs+.0,0*xs+y+(-.12 if y<0 else .12)],1));t,_=look.rays(o-[0,.1,0],np.tile([0,-1.,0],(20,1)),np.full(20,8.));g=np.where((t<0)|(t<.3),np.nan,-.1-t);i=np.isfinite(g);bt.append(np.interp(xs,xs[i],g[i])-.35)
    for l in range(3):
        k=f'84_{l}_plant';q=np.arange(20)[::(1,3,19)[l]]
        for y,g,sg in((-.2,bt[0],-1),(.8,bt[1],1)):
            P=np.stack([np.stack([xs[q],0*q+.03,0*q+y-sg*.012],1),np.stack([xs[q],g[q],0*q+y-sg*.012],1)]);ADD[k].append(grid(P,np.broadcast_to([0,0,sg],P.shape),np.broadcast_to([1,0,0,1.],(2,len(q),4)),np.broadcast_to([74,51,40,0],(2,len(q),4)),np.stack([P[...,0]*.6,-P[...,1]*.6],-1),(2,0)))
        P=np.array([[[-7.188,.03,-.188],[-7.188,.03,.788]],[[-7.188,bt[0][0],-.188],[-7.188,bt[1][0],.788]]]);ADD[k].append(grid(P,np.broadcast_to([-1,0,0],P.shape),np.broadcast_to([0,0,1,1.],(2,2,4)),np.broadcast_to([70,48,38,0],(2,2,4)),np.stack([P[...,2]*.6,-P[...,1]*.6],-1),(2,0)))
    for l in range(3):                                # and its inside, seen between the treads
        for v,t in list(ADD[f'84_{l}_plant'])[-3:]:
            v=v.copy();n=v['n'].copy();v['p']-=n*.03;v['n']=-n;ADD[f'84_{l}_plant'].append((v,t[:,::-1]))
    log['stair foot']+=1;print(np.array(bt).round(2)[:,::5])
# ---- write
out='fix1' if not only else 'fix1t';os.makedirs('th/'+out,exist_ok=True);n0=n1=0
for k in keys:
    V,T=M[k];l=k.split('_')[1];n0+=len(T)*(l=='0');keep=np.ones(len(T),bool)
    for d in DEL[k]:keep[d]=0
    Vs=[V];Ts=[T[keep]];o=len(V)
    for v,t in ADD[k]:Vs.append(v);Ts.append(t+o);o+=len(v)
    V,T=np.concatenate(Vs),np.concatenate(Ts);assert np.isfinite(V['p']).all();n1+=len(T)*(l=='0')
    if k in RL or DEL[k] or ADD[k] or k.split('_')[0] in('261','262','264','271'):wr(k,V,T,out);log['written']+=1

os.makedirs('th/'+out+'r',exist_ok=True)
for k,(V,T) in RUG.items():
    u,i=np.unique(T,return_inverse=True)
    with open('th/'+out+'r/%s.bin'%k,'wb') as o:np.array([len(u),T.size],'<i4').tofile(o);V[u].tofile(o);i.astype('<i4').tofile(o)
print(dict(log));print('tris',n0,n1,'ridge houses',sorted({x[0] for x in acc}),'%.0fs'%(time.time()-t0))
