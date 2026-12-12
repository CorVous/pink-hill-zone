import numpy as np
from scipy.spatial import cKDTree
ROPE,COIL,CHAIN,WEAVE,KNIT,PLANK,END,CORD=range(8)      # twig, ringed bark, twisted wood, root bark, fibrous bark, planks, log end, bark-fibre rope
def srgb(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def nz(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
class Mesh:
    """x, y up, z (Unity axes). c = colour RGB + own glow, l = cord surface number + lantern light coming through"""
    def __init__(s): s.P,s.N,s.U,s.L,s.C,s.T,s.n=[],[],[],[],[],[],0
    def add(s,P,N,U,layer,col,T,glow=0.,lit=0.):
        m=len(P);f=lambda v,k:np.broadcast_to(np.asarray(v,float).reshape(-1,k) if np.ndim(v) else np.full((1,k),v),(m,k));s.P.append(P);s.N.append(N);s.U.append(U);s.L.append(np.c_[f(layer,1),f(lit,1)]);s.C.append(np.c_[f(col,3),f(glow,1)]);s.T.append(np.asarray(T)+s.n);s.n+=m
    def tube(s,p,r,layer,col,sides=6,out=None,arc=None,reps=1.,vlen=None,closed=False,glow=0.,lit=0.,cap=False,flat=1.,vo=0.,flute=0.):
        """out: outward directions for half tubes (arc = half angle). vlen: metres per repeat along. reps: repeats around"""
        p=np.asarray(p,float);n=len(p);r=np.broadcast_to(np.asarray(r,float),(n,))
        t=nz(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else nz(np.gradient(p,axis=0))
        if out is None:
            a=np.array([0,1.,0]) if abs(t[0,1])<.9 else np.array([1.,0,0]);o=np.zeros((n,3));v=nz(a-t[0]*(a@t[0]))
            for i in range(n): v=nz(v-t[i]*(v@t[i]));o[i]=v
            if closed:                                                  # share out the leftover twist
                e=nz(v-t[0]*(v@t[0]));an=np.arctan2(np.cross(e,o[0])@t[0],e@o[0]);b=np.cross(t,o);k=np.arange(n)/n*an;o=o*np.cos(k)[:,None]+b*np.sin(k)[:,None]
        else: o=np.broadcast_to(out,(n,3));o=nz(o-t*(o*t).sum(1)[:,None])
        b=np.cross(t,o);w=sides+1;A=np.linspace(0,2*np.pi,w) if arc is None else np.linspace(-arc,arc,w)
        c_,s_=np.cos(A)[None,:,None],np.sin(A)[None,:,None];D=o[:,None]*c_+b[:,None]*s_
        if flat!=1.: Q=o[:,None]*c_*flat+b[:,None]*s_;D=nz(o[:,None]*c_+b[:,None]*s_*flat)
        else: Q=D
        V=p[:,None]+Q*r[:,None,None];k=n
        sg=np.linalg.norm(np.diff(p,axis=0),axis=1);L=np.r_[0,np.cumsum(sg)]
        if closed: V=np.concatenate([V,V[:1]]);D=np.concatenate([D,D[:1]]);L=np.r_[L,L[-1]+np.linalg.norm(p[0]-p[-1])];k=n+1
        if vlen is None: vlen=2*np.pi*r.mean()/reps
        L=L/vlen
        if closed: L=L/L[-1]*max(1,round(L[-1]))
        frac=1. if arc is None else arc/np.pi;U=np.stack([np.broadcast_to(np.linspace(0,1,w)*reps*frac,(k,w)),np.broadcast_to(L[:,None]+vo,(k,w))],2)
        if flute and not closed:                                          # the strands of twisted wood, in step with the picture of them
            u_,v_=U[...,0],U[...,1];ph=6*(u_+v_)+.10*np.sin(2*np.pi*(u_-v_))+.05*np.sin(2*np.pi*(2*u_+v_)+1);h_=np.sqrt(np.clip(1-(2*(ph%1)-1)**2,0,1));V=p[:,None]+(V-p[:,None])*(1-np.asarray(flute)*(1-h_))[...,None]
            du=np.gradient(V,axis=1)
            if arc is None: e_=(V[:,1]-V[:,-2])/2;du[:,0]=e_;du[:,-1]=e_
            n_=np.cross(du,np.gradient(V,axis=0));n_*=np.sign((n_*D).sum(-1).sum());n_=nz(n_);D=nz(n_*.6+D*.4)
        i,j=np.mgrid[0:k-1,0:w-1];q=(i*w+j).ravel();T=np.r_[np.c_[q,q+w,q+1],np.c_[q+1,q+w,q+w+1]]
        # the tangent frame must suit the winding: flip if the triangles face inwards
        a=V.reshape(-1,3);tri=a[T[:200]];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);
        if (fn*D.reshape(-1,3)[T[:200,0]]).sum()<0: T=T[:,::-1]
        rep=lambda v:np.repeat(np.concatenate([np.broadcast_to(np.asarray(v,float).reshape(-1,q_),(n,q_)),np.broadcast_to(np.asarray(v,float).reshape(-1,q_),(n,q_))[:1]])[:k],w,axis=0) if np.ndim(v) else v
        q_=3;col=rep(col);q_=1;glow=rep(glow);lit=rep(lit)
        s.add(a,D.reshape(-1,3),U.reshape(-1,2),layer,col,T,glow,lit)
        if cap:
            for e,sg_ in((0,-1),(-1,1)):
                m=w-1;ring=V[e][:m];ce=p[e]+t[e]*sg_*r[e]*.35;P_=np.r_[ring,[ce]];N_=nz(np.r_[D[e][:m]*.6+t[e]*sg_*.8,[t[e]*sg_]]);T_=np.array([[x,(x+1)%m,m] for x in range(m)]);f=np.cross(P_[T_[0,1]]-P_[T_[0,0]],P_[T_[0,2]]-P_[T_[0,0]])
                if f@(t[e]*sg_)<0:T_=T_[:,::-1]
                cc=np.broadcast_to(np.asarray(col,float).reshape(-1,3),(len(a),3))[0 if e==0 else -1];s.add(P_,N_,P_[:,[0,2]]*.8,layer,cc,T_,0. if np.ndim(glow) else glow,0. if np.ndim(lit) else lit)
    def rope(s,p,R,k,r,pitch,layer,cols,sides=6,step=None,closed=False,**kw):
        """k strands of radius r winding round the line p at distance R"""
        p=np.asarray(p,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[p,p[:1]] if closed else p,axis=0),axis=1))];st=step or pitch/9;m=max(4,int(L[-1]/st));t=np.linspace(0,L[-1],m,endpoint=not closed);src=np.r_[p,p[:1]] if closed else p
        c=np.stack([np.interp(t,L,src[:,q]) for q in range(3)],1);tg=nz(np.roll(c,-1,0)-np.roll(c,1,0)) if closed else nz(np.gradient(c,axis=0));a=np.array([.31,.12,.94]) ;o=np.zeros_like(c);v=nz(a-tg[0]*(a@tg[0]))
        for i in range(m): v=nz(v-tg[i]*(v@tg[i]));o[i]=v
        b=np.cross(tg,o);turn=L[-1]/pitch
        if closed:
            e=nz(v-tg[0]*(v@tg[0]));an=np.arctan2(np.cross(e,o[0])@tg[0],e@o[0]);turn=round(turn)+an/(2*np.pi)
        Rr=np.interp(t,L,np.broadcast_to(R,(len(src),))) if np.ndim(R) else R;rr=np.interp(t,L,r) if np.ndim(r) else r
        for q in range(k):
            f=2*np.pi*(q/k+turn*t/L[-1]);pp=c+(o*np.cos(f)[:,None]+b*np.sin(f)[:,None])*(np.asarray(Rr)[:,None] if np.ndim(Rr) else Rr);s.tube(pp,rr,layer,cols[q%len(cols)],sides,closed=closed,cap=not closed,vo=q*.37,**kw)
    def lathe(s,base,prof,layer,col,n=16,reps=3.,vper=1.,up=(0,1,0),glow=0.,lit=0.):
        """prof: list of (radius, height)"""
        prof=np.array(prof,float);up=nz(np.array(up,float));a=np.array([1.,0,0]) if abs(up[0])<.9 else np.array([0,0,1.]);X=nz(a-up*(a@up));Z=np.cross(X,up);A=np.linspace(0,2*np.pi,n+1);d=X*np.cos(A)[:,None]+Z*np.sin(A)[:,None]
        V=np.asarray(base)+d[None]*prof[:,0][:,None,None]+up*prof[:,1][:,None,None];g=np.gradient(prof,axis=0);nn=nz(np.c_[g[:,1],-g[:,0]]);N=d[None]*nn[:,0][:,None,None]+up*nn[:,1][:,None,None]
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]/vper;w=n+1;k=len(prof);U=np.stack([np.broadcast_to(np.linspace(0,reps,w),(k,w)),np.broadcast_to(l[:,None],(k,w))],2);i,j=np.mgrid[0:k-1,0:n];q=(i*w+j).ravel();T=np.r_[np.c_[q,q+w,q+1],np.c_[q+1,q+w,q+w+1]];P=V.reshape(-1,3);Nn=N.reshape(-1,3);fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
        if (fn*Nn[T[:,0]]).sum()<0:T=T[:,::-1]
        s.add(P,nz(Nn),U.reshape(-1,2),layer,col,T,glow,lit)
    def disc(s,c,r,col,up=(0,1,0),n=14,layer=6,lit=0.,glow=0.):
        up=nz(np.array(up,float));a=np.array([1.,0,0]) if abs(up[0])<.9 else np.array([0,0,1.]);X=nz(a-up*(a@up));Z=np.cross(X,up);A=np.linspace(0,2*np.pi,n,endpoint=False);P=np.r_[[c],c+r*(X*np.cos(A)[:,None]+Z*np.sin(A)[:,None])];T=np.array([[0,1+i,1+(i+1)%n] for i in range(n)]);f=np.cross(P[T[0,1]]-P[T[0,0]],P[T[0,2]]-P[T[0,0]])
        if f@up<0:T=T[:,::-1]
        s.add(P,np.tile(up,(n+1,1)),np.r_[[[.5,.5]],np.c_[.5+.47*np.cos(A),.5+.47*np.sin(A)]],layer,col,T,glow,lit)
    def tris(s): return sum(len(t) for t in s.T)
    def save(s,f): np.savez(f,P=np.concatenate(s.P).astype('f4'),N=np.concatenate(s.N).astype('f4'),U=np.concatenate(s.U).astype('f4'),L=np.concatenate(s.L).astype('f4'),C=np.clip(np.concatenate(s.C),0,1).astype('f4'),T=np.concatenate(s.T).astype('i4'))
def cr(K,n):
    K=np.asarray(K,float);m=len(K)-1;t=np.linspace(0,m,n+1);k=np.minimum(t.astype(int),m-1);u=(t-k)[:,None];a,b,c,d=K[np.maximum(k-1,0)],K[k],K[k+1],K[np.minimum(k+2,m)]
    return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)

LEAF=dict(red=0,sage=1,plum=2,olive=3)
def tuft(m,c,d,size,kind,seed=0.,sides=4):
    """a rosette of the island's own leaves (Grove_Leaves picture): one card seen from above, the rest standing round it. Colour = wind sway, seed"""
    d=nz(np.array(d,float));a=np.array([1.,0,0]) if abs(d[0])<.9 else np.array([0,0,1.]);X=nz(a-d*(a@d));Z=np.cross(X,d);k=LEAF[kind];px=lambda x,y:np.array([x/2048,1-y/2048]);c=np.array(c,float)
    def quad(o,e1,e2,x0,x1,y0,y1,sw,n):
        g=[(0,0),(1,0),(1,1),(0,1)];P=np.array([o+e1*i+e2*j for i,j in g]);U=np.array([px(x0+(x1-x0)*i,y0+(y1-y0)*j) for i,j in g]);m.add(P,np.tile(n,(4,1)),U,0,np.array([[w,(seed*.37)%1,0.] for w in sw]),np.array([[0,1,2],[0,2,3]]))
    q=c+d*size*.28;quad(q-X*size-Z*size,X*2*size,Z*2*size,512*k+8,512*k+504,8,504,[.6]*4,d)
    for i in range(sides):
        f=np.pi*i/sides+seed;e=X*np.cos(f)+Z*np.sin(f);quad(c-e*size,e*2*size,d*size*1.05,512*k+8,512*k+504,1004,520,[.1,.1,.7,.7],nz(d*.6+np.cross(e,d)*.5))
