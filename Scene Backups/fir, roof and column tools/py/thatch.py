# thatch as one thick coat: straw runs down the slope, soft overlapping courses, a fringed butt at the eaves
import numpy as np
TAU=2*np.pi;UP=np.array([0,1.,0]);THATCH,HESS=0,4
def srgb(h):return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def nz(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
class M:
    def __init__(s):s.V=[];s.T=[];s.n=0
    def add(s,P,N,U,layer,C,T):
        m=len(P);A=np.zeros((m,18));A[:,:3]=P;A[:,3:6]=N;A[:,10:12]=U;A[:,12]=layer;A[:,14:17]=np.clip(C,0,1)*255
        s.V.append(A);s.T.append(np.asarray(T)+s.n);s.n+=m
    def get(s):
        V=np.concatenate(s.V);T=np.concatenate(s.T);p=V[T,:3];w=V[T,10:12];e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0];a,b=w[:,1]-w[:,0],w[:,2]-w[:,0]
        d=a[:,0]*b[:,1]-b[:,0]*a[:,1];d=np.where(abs(d)<1e-9,1e-9,d)[:,None]
        t=nz((e1*b[:,1:2]-e2*a[:,1:2])/d);q=nz((e2*a[:,:1]-e1*b[:,:1])/d);A=np.zeros((len(V),3));B=np.zeros((len(V),3))
        for k in range(3):np.add.at(A,T[:,k],t);np.add.at(B,T[:,k],q)
        N=V[:,3:6];A=A-N*(N*A).sum(1)[:,None];bad=np.linalg.norm(A,axis=1)<1e-6;A[bad]=np.cross(N[bad],[.3,.5,.8]);V[:,6:9]=nz(A);V[:,9]=np.where((np.cross(N,A)*B).sum(1)<0,-1,1)
        return V.astype('<f4'),T.astype('<i4')
def grid(m,P,U,C,out,layer=THATCH,closed=False):
    n,k=P.shape[:2];i,j=np.mgrid[0:n-1,0:k-1];a=(i*k+j).ravel();T=np.c_[np.r_[a,a+1],np.r_[a+k,a+k],np.r_[a+1,a+k+1]]
    V=P.reshape(-1,3);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);O=np.broadcast_to(out,P.shape).reshape(-1,3)
    ok=np.linalg.norm(f,axis=1)>1e-7
    if (nz(f[ok])*O[T[ok,0]]).sum()<0:T=T[:,::-1];f=-f
    N=np.zeros(V.shape)
    for q in range(3):np.add.at(N,T[:,q],f)
    if closed:
        G=N.reshape(n,k,3);s=G[:,0]+G[:,-1];G[:,0]=s;G[:,-1]=s
    z=np.linalg.norm(N,axis=1)<1e-7;N[z]=O[z];N=nz(N)
    m.add(V,N,U.reshape(-1,2),layer,np.broadcast_to(C,P.shape).reshape(-1,3),T[ok])
def ramp(cols):
    c=np.array([srgb(x) for x in cols]);x=np.linspace(0,1,len(c))
    return lambda v:np.stack([np.interp(v,x,c[:,i]) for i in range(3)],-1)
def coat(m,r,lod):
    """r: F(u,v) the old surface (under), G optional outer surface, col, n around, courses, t0/t1 thickness"""
    F=r['F'];G=r.get('G',F);col=ramp(r['col']);closed=r['closed'];rg=np.random.default_rng(r['seed']);t0,t1=r['t']
    nu=r['n']//[1,4,7][lod]
    if closed:nu=max(nu,[10,18,11][lod])
    cs=[r['courses'],r['courses'],1][lod];uu=np.linspace(0,1,nu+1)
    def nrm(S,u,v):
        v=np.clip(v,0,.985);e=1e-3;a=S(u+e,v)-S(u-e,v);b=S(u,v+e)-S(u,np.maximum(v-e,0));n=nz(np.cross(a,b));return n*np.where(n[...,1:2]<0,-1,1)
    def lump(u,v):
        q=u*r['around']
        return .035*np.sin(q*1.9+v*5)+.025*np.sin(q*4.3-v*9+1.)+.018*np.sin(q*7.7+v*15+2.) if not closed else .035*np.sin(TAU*u*9+v*5)+.025*np.sin(TAU*u*17-v*9+1.)+.018*np.sin(TAU*u*31+v*15+2.)
    bul=lambda v:r.get('bulge',0)*np.sin(np.pi*np.clip(v,0,1))**.8
    def wrap(a):
        if closed:a[...,-1]=a[...,0]
        return a
    def soft(a):return .6*a if closed is None else (np.roll(a,1)+2*a+np.roll(a,-1))/4
    streak=wrap(rg.uniform(.9,1.07,nu+1));lips=[wrap(soft(soft(rg.uniform(-1,1,nu+1)))) for k in range(cs+1)];eave=wrap(rg.uniform(-1,1,nu+1))
    at=lambda k:np.clip(k/cs+(0 if k in(0,cs) else lips[k]*.022),0,1)
    for k in range(cs):
        a=np.broadcast_to(at(k),uu.shape);b=np.broadcast_to(at(k+1),uu.shape)
        step=[.10,.10,0][lod];fr=[np.array([0,.03,.12,.5,1.]),np.array([0,.14,1.]),np.array([0,.45,1.])][lod]
        lift=step*np.interp(fr,[0,.03,.12,1],[.55,1,.85,0]);shade=np.interp(fr,[0,.03,.12,.6,1],[.8,1.03,1.06,1.,.74 if lod<2 and k<cs-1 else .98])
        v=a+(b-a)*fr[:,None];u=np.broadcast_to(uu,v.shape);n=nrm(G,u,v);th=t0+(t1-t0)*v+lift[:,None]*(1-.3*v)+bul(v)
        if lod<2:th=th+lump(u,v)*(1-v*.7)
        P=G(u,v)+n*th[...,None]
        if k==0:P[0]+=-UP*.0-n[0]*.05
        c=col(np.clip(v,0,1))*shade[:,None,None]*streak[None,:,None]
        mid=G(uu,(a+b)/2);circ=np.linalg.norm(np.diff(mid,axis=0),axis=1).sum();rep=max(1,round(circ/2.1))
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]/2.1+rg.random()
        grid(m,P,np.stack([u*rep,np.broadcast_to(L[:,None],v.shape)],-1),c,n,closed=closed)
        if k<cs-1 and lod<2:                         # the cut ends of the straw above, as a low dark step
            va=b;na=nrm(G,uu,va);th=t0+(t1-t0)*va+lump(uu,va)*(1-va*.7)+bul(va)
            hi=G(uu,va)+na*(th+step*.55*(1-.3*va))[:,None];lo=G(uu,va)+na*(th-.012)[:,None]
            dn=nz(G(uu,np.maximum(va-.01,0))-G(uu,np.minimum(va+.001,1)))
            grid(m,np.stack([hi,lo]),np.stack([np.broadcast_to(uu*rep,(2,nu+1)),np.array([0,.1])[:,None]*np.ones(nu+1)],-1),col(va)*np.array([.62,.5])[:,None,None]*streak[None,:,None],dn,closed=closed)
    if lod==0:                                        # loose ends of straw breaking up each course's edge
        for q in range(1,cs):
            k=int(r['n']*1.8);a=(np.arange(k)+rg.uniform(0,1,k))/k;v=np.interp(a,uu,at(q));n=nrm(G,a,v);th=t0+(t1-t0)*v+step*.5*(1-.3*v)+lump(a,v)*(1-v*.7)+bul(v)
            d=nz(G(a,v-.01)-G(a,v+.001));s_=nz(np.cross(d,n));o=G(a,v)+n*th[:,None];w=rg.uniform(.03,.07,k)[:,None];L=rg.uniform(.07,.2,k)[:,None]
            P=np.stack([o-d*.05-s_*w,o-d*.05+s_*w,o+d*L-n*.03],1);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);T=np.arange(k*3).reshape(k,3).copy();rev=(f*n).sum(1)<0;T[rev]=T[rev][:,::-1]
            uv=np.stack([np.c_[a*13,v],np.c_[a*13+.06,v],np.c_[a*13+.03,v+.14]],1)
            m.add(P.reshape(-1,3),np.repeat(n,3,0),uv.reshape(-1,2),THATCH,np.repeat(col(v)*rg.uniform(.75,1.05,k)[:,None],3,0),T)
    # underside, then the rounded butt at the eaves
    vv=[np.array([0,.25,.55,.8,1]),np.array([0,.4,.75,1]),np.array([0,.5,1])][lod][:,None]*np.ones(nu+1);u=np.broadcast_to(uu,vv.shape);nf=nrm(F,u,vv);P=F(u,vv)+nf*.06
    rep=max(1,round(np.linalg.norm(np.diff(P[len(P)//2],axis=0),axis=1).sum()/2.1));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]/2.1
    grid(m,P,np.stack([u*rep,np.broadcast_to(L[:,None],vv.shape)],-1),col(np.full(vv.shape,.7))*.86,-nf,closed=closed)
    z=np.zeros(nu+1);n0=nrm(G,uu,z);dn=nz(G(uu,z)-G(uu,z+.02));top=G(uu,z)+n0*(t0+([.10,.10,0][lod])*.55-.05+(lump(uu,z) if lod<2 else 0))[...,None] if lod<2 else G(uu,z)+n0*(t0-.05)
    lo=F(uu,z)+nrm(F,uu,z)*.06;jag=(.07*eave)[:,None] if lod<2 else 0
    rows=[top,top*.72+lo*.28+dn*(.15+jag),top*.3+lo*.7+dn*(.12+jag),lo] if lod<2 else [top,lo]
    P=np.stack(rows);c=col(np.zeros(nu+1))[None]*np.linspace(.82,.5,len(rows))[:,None,None]*streak[None,:,None]
    rep=max(1,round(np.linalg.norm(np.diff(top,axis=0),axis=1).sum()/2.1));L=np.linspace(0,.35,len(rows))
    grid(m,P,np.stack([np.broadcast_to(uu*rep,P.shape[:2]),np.broadcast_to(L[:,None],P.shape[:2])],-1),c,dn,closed=closed)
    if lod<2:                                         # fringe hanging from the butt
        k=int(r['n']*[3.2,.7][lod]);a=(np.arange(k)+rg.uniform(.1,.9,k))/k;z=np.zeros(k);d=nz(G(a,z)-G(a,z+.02));s=nz(np.cross(d,nrm(G,a,z)));w=rg.random(k)[:,None]
        p=(G(a,z)+nrm(G,a,z)*t0)*w+(F(a,z)+nrm(F,a,z)*.06)*(1-w)+d*.06;hd=nz(d*.8-UP*.5);L=rg.uniform(.10,.24,k)[:,None];w2=rg.uniform(.04,.075,k)[:,None]*[1,2.2][lod]
        c=col(z)*rg.uniform(.62,1.0,k)[:,None];o=nz(np.cross(s,hd));o*=np.where(o[:,1:2]<0,-1,1)
        P=np.stack([p-s*w2,p+s*w2,p+hd*L],1);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fl=(f*o).sum(1)<0
        for sg in(1,-1):
            T=np.arange(k*3).reshape(k,3).copy();rev=fl if sg>0 else ~fl;T[rev]=T[rev][:,::-1]
            uv=np.stack([np.c_[a*9,z],np.c_[a*9+.08,z],np.c_[a*9+.04,z+.25]],1)
            m.add(P.reshape(-1,3),np.repeat(o*sg,3,0),uv.reshape(-1,2),THATCH,np.repeat(c,3,0),T)
    if not closed:                                    # close the gable ends
        for ue,sg in((0.,-1),(1.,1)):
            vv=np.linspace(0,1,[7,4,3][lod]);u=np.full(len(vv),ue);n=nrm(G,u,vv);hi=G(u,vv)+n*(t0+(t1-t0)*vv+bul(vv)+(.05 if lod<2 else 0))[:,None];lo=F(u,vv)+nrm(F,u,vv)*.06
            o=nz(F(u,vv)-F(u-sg*.02,vv));md=(hi+lo)/2+o*.09
            P=np.stack([hi,md,lo]);grid(m,P,np.stack([np.array([0,.12,.24])[:,None]*np.ones(len(vv)),vv*np.ones((3,1))*3],-1),col(vv)[None]*np.array([.85,.7,.5])[:,None,None],o)
def lathe(m,c,prof,col,layer,n,reps,vs=.6,flute=0.):
    P=np.array(prof,float);A=np.linspace(0,TAU,n+1);R=P[:,:1]*(1+flute*np.cos(A*7))
    V=np.stack([c[0]+R*np.cos(A),c[1]+P[:,1:2]*np.ones(n+1),c[2]+R*np.sin(A)],-1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/vs
    U=np.stack([np.broadcast_to(A/TAU*reps,V.shape[:2]),np.broadcast_to(L[:,None],V.shape[:2])],-1)
    grid(m,V,U,col,np.stack([np.cos(A),.2+0*A,np.sin(A)],-1),layer,True)
def topknot(m,k,lod):
    c,s,tie,st,_=k;p=lambda *q:[(a*s,b*s) for a,b in q];n=[14,8,5][lod]
    lathe(m,c,p((.78,-.32),(.5,0),(.3,.24),(.25,.4),(.36,.66),(.3,.86),(.02,.98)) if lod<2 else p((.78,-.32),(.27,.35),(.34,.7),(.02,.98)),srgb(st),THATCH,n,2,1.2,.1 if lod==0 else 0)
    if lod<2:
        for y in(.26,.40):lathe(m,c,p((.27,y-.07),(.335,y-.02),(.335,y+.04),(.26,y+.08)),srgb(tie),HESS,n,2,.5)
def cone(cx,cz,R,y0,rise,ex,ey,waves=0,amp=0.):
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));r=R*np.maximum(1-v,0)**ex;h=y0+rise*v**ey+(amp*np.sin(u*TAU*waves)*(1-v) if waves else 0)
        return np.stack([cx+r*np.cos(u*TAU),h,cz+r*np.sin(u*TAU)],-1)
    return f
def cloom(sd):
    X,TH,Z=15.7,13.4,6.2
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));x=-X+2*X*u;k=(x/X)**2
        return np.stack([x,TH-.75+.75*k+(5.2+.5*k)*np.maximum(v,0)**1.06,sd*Z*(1-v)],-1)
    return f
def gate(sg):
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));return np.stack([sg*5.5*(1-v),3.5+4.4*np.maximum(v,0)**1.1+.5*(2*u-1)**2,-1.6+12.8*u],-1)
    return f
FB=1.865;DY=1.914
def R_(F,col,n,seed,courses=5,closed=True,around=30,t=(.36,.16),**k):return dict(F=F,col=col,n=n,seed=seed,courses=courses,closed=closed,around=around,t=t,**k)
ROOFS={
'WeightedLoom':dict(keep=lambda p:p[:,1]>10.2,knots=[((0,15.55,11.8),1.15,'#4a569a','#858585',0)],roofs=[
 R_(cone(0,11.8,6.3,11.05,3.7,.62,1.0,4,.1),['#7a7a7a','#818181','#858585','#8a8a8a'],72,3,layer=8,G=cone(0,11.8,6.3,11.12,4.6,.88,1.0,4,.1))]),
'HoopLoom':dict(keep=lambda p:p[:,1]>4.0,knots=[],roofs=[
 R_(cone(-11.5,-5.,5.2,4.55,5.1,.92,1.15,5,.06),['#7a7a7a','#818181','#858585','#8a8a8a'],64,5,layer=9)]),
'SpindleTowers':dict(keep=lambda p:(p[:,1]>4.2)&(p[:,1]<8.1),knots=[],roofs=[
 R_(cone(-10.5,5.,4.8,4.4,2.4,.92,1.15,5,.06),['#7a7a7a','#818181','#858585','#8a8a8a'],60,7,4,layer=0,t=(.32,.14)),
 R_(cone(10.5,5.,4.8,FB+3.5,2.4,.92,1.15,5,.06),['#7a7a7a','#818181','#858585','#8a8a8a'],60,9,4,layer=10,t=(.32,.14))]),
'CarpetLoom':dict(keep=lambda p:p[:,1]>12.0,knots=[],roofs=[
 R_(cloom(sd),['#7a7a7a','#818181','#858585','#8a8a8a'],84,11+sd,6,False,31.4,(.34,.14),layer=0,bulge=.30) for sd in(-1,1)]),
'PierLoom':dict(keep=lambda p:(p[:,1]>2.8)&(p[:,2]<13)|(p[:,1]>3.9)&(p[:,2]>40),knots=[((0,DY+5.55,47.3),.85,'#b8445a','#858585',11)],roofs=[
 R_(gate(sg),['#7a7a7a','#818181','#858585','#8a8a8a'],44,21+sg,5,False,12.8,(.32,.14),layer=11,bulge=.14) for sg in(-1,1)]+[
 R_(cone(0,47.3,4.3,DY+2.6,2.9,.85,1.2),['#7a7a7a','#818181','#858585','#8a8a8a'],52,25,4,layer=11,t=(.3,.14),G=cone(0,47.3,4.3,DY+2.62,3.2,.92,1.1))])}
def build(name,lod):
    m=M();R=ROOFS[name]
    def plant(i,layer):
        for A in m.V[i:]:A[A[:,12]==THATCH,12]=layer
    for r in R['roofs']:i=len(m.V);coat(m,r,lod);plant(i,r['layer'])
    for k in R['knots']:i=len(m.V);topknot(m,k,lod);plant(i,k[4])
    return m.get()
