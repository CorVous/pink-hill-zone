# Splits the hill triangles along the trail (cracks-free: an edge is split by its own ends only), then presses the rut in.
import numpy as np, glob, os
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import json, sys, island, lantern_mound as LM, pads
def grade(q,h): f=LM.fill(q,h); return f+pads.fill(q,h+f)            # the lantern path's cut and fill, and the level places for buildings
NET=json.load(open('network.json')); rng=np.random.default_rng(9)
def sm(t): return t*t*(3-2*t)
for k,t in enumerate(NET):
    p=t['p']=np.array(t['p']); n=len(p); s=np.arange(n)*.5; t['kd']=cKDTree(p)
    def noise(sig,seed):
        a=nd.gaussian_filter1d(np.random.default_rng(seed+10*k).standard_normal(n+400),sig/.5)[200:-200]; return a/a.std()
    # feet don't keep to a line: each edge wanders by itself, with pinches, and wide places where people pass each other
    both=.24*np.clip(noise(4.5,1),-1.7,2.4)+.1*np.clip(noise(30,4),-2,2); side=lambda a:np.clip(1+both+.34*np.clip(noise(1.9,a),-1.5,2.4)+.16*np.clip(noise(.9,a+1),-2,2),.38,2.2)
    t['WL'],t['WR']=t['width']*side(5),t['width']*side(7); t['W']=(t['WL']+t['WR'])/2; t['D']=np.clip(1+.22*noise(8,3),.6,1.5)*(.35+.65*t['wear'])
    t['F']=sm(np.clip(np.minimum(s,s[-1]-s)/9,0,1)) if t.get('fade') else np.ones(n)
def near(t,q):
    p=t['p']; n=len(p); _,i=t['kd'].query(q); best=np.full(len(q),1e9); ar=np.zeros(len(q)); sd=np.zeros(len(q))
    for k in (-1,0):
        a=np.clip(i+k,0,n-2); A=p[a]; d=p[a+1]-A; u=np.clip(((q-A)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1); r=q-A-d*u[:,None]; l=np.hypot(*r.T); m=l<best; best[m]=l[m]; ar[m]=(a+u)[m]; sd[m]=(d[:,0]*r[:,1]-d[:,1]*r[:,0])[m]
    return best,ar,sd
def dist(q): return np.min([t['kd'].query(q)[0] for t in NET],0)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def blob(v): a=np.arctan2(v[:,1],v[:,0]); return 1+.3*np.sin(a*2+.7)+.22*np.sin(a*3+2.1)+.16*np.sin(a*5+4)+.1*np.sin(a*9+1)
def profile(q):
    """x = distance / width, 0 in the middle of a trail, 5 away from all; w = how worn; y = height change"""
    e=np.zeros(len(q)); ws=np.zeros(len(q)); ds=np.zeros(len(q)); rise=np.zeros(len(q))
    for t in NET:
        d,ar,sd=near(t,q); n=len(t['p']); g=lambda v:np.interp(ar,np.arange(n),v); b=.5+.5*np.clip(sd/(.35*np.hypot(*(t['p'][1]-t['p'][0]))),-1,1); x=d/(g(t['WL'])*b+g(t['WR'])*(1-b))
        if t.get('disc'): x=np.minimum(x,np.maximum(np.hypot(*(q-t['p'][-1]).T)-t['disc']*blob(q-t['p'][-1]),0)/t['width'])    # a worn round where people stop and look
        f=g(t['F']); x=x+(1-f)*1.2; k=np.exp(-7*np.minimum(x,9)); e+=k; ws+=k*t['wear']*f; ds+=k*g(t['D'])*f
    x=np.minimum(-np.log(e+1e-30)/7,5); w=ws/(e+1e-30); D=ds/(e+1e-30); a=np.maximum(x,0)
    y=D*(-.115*(1-sst(.2,1.1,a))+.022*np.exp(-((a-1.3)/.28)**2)); y*=1-sst(1.9,2.4,a)
    return a,np.where(a<4.9,w,0),y
def tile(p): r='A' if p[1]>200 else 'C' if p[1]<-200 else 'B'; c='1' if p[0]>200 else '3' if p[0]<-200 else '2'; return 'Centre' if r+c=='B2' else r+c
if __name__=='__main__':
    import shade
    lit=lambda n,P:(n*shade.tosun(P)).sum(1)
    tot=0
    for f in sorted(glob.glob('ground/*.bin')):
        if '_new' in f or (len(sys.argv)>1 and os.path.basename(f)[:-4] not in sys.argv[1:]): continue
        b=np.fromfile(f,'u1'); nv,ni=np.frombuffer(b[:8],'<i4'); A=np.frombuffer(b[8:8+nv*40],'<f4').reshape(-1,10).astype(float); T=np.frombuffer(b[8+nv*40:],'<i4').reshape(-1,3).astype(np.int64); n0=len(T); b0=A.copy()
        for it in range(8):
            E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); U,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.ravel()
            a,c=A[U[:,0]][:,[0,2]],A[U[:,1]][:,[0,2]]; L=np.hypot(*(a-c).T)
            dm=np.full(len(U),99.); rm=np.full(len(U),99.); c0=(a+c)/2; z=dist(c0)<L/2+9; ts=np.linspace(0,1,9)
            if z.any(): dm[z]=np.min([dist((a+(c-a)*t)[z]) for t in ts],0)
            z=np.abs(island.sd(c0))<L/2+14
            if z.any(): rm[z]=np.min([np.abs(island.sd((a+(c-a)*t)[z])) for t in ts],0)
            split=L>np.minimum(np.where(dm<1.5,.75,np.maximum(1.3,(dm-1.5)*2)),np.where(rm<.8,1.3,2.7+np.maximum(rm-5,0)*1.5))
            split|=L>pads.fine(c0)
            if it<5:                                                     # finer along the edges of the tree shadows and round the trunks
                co=np.full(len(A),0.); ok=A[:,4]>-9; f3=lambda P,M:shade.factor(P,M/np.linalg.norm(M,axis=1)[:,None]); co=f3(A[:,:3],A[:,3:6]); big=(L>1.15)&~split; Pm=(A[U[big,0]]+A[U[big,1]])/2; cm=f3(Pm[:,:3],Pm[:,3:6]); ca,cb=co[U[big,0]],co[U[big,1]]; err=np.maximum(np.abs(ca-cb)*.5,np.abs(cm-(ca+cb)/2)*1.6); split[np.where(big)[0][(err*np.minimum(L[big]/2.2,1.6)>.085)]]=True
            if not split.any(): break
            mid=np.full(len(U),-1); mid[split]=len(A)+np.arange(split.sum()); M=(A[U[split,0]]+A[U[split,1]])/2; M[:,3:6]/=np.linalg.norm(M[:,3:6],axis=1)[:,None]; A=np.r_[A,M]
            m=mid[inv].reshape(3,-1).T; k=(m>=0).sum(1); out=[T[k==0]]
            t,q=T[k==3],m[k==3]; out+=[np.c_[t[:,0],q[:,0],q[:,2]],np.c_[q[:,0],t[:,1],q[:,1]],np.c_[q[:,2],q[:,1],t[:,2]],np.c_[q[:,0],q[:,1],q[:,2]]]
            for r in range(3):
                o=[r,(r+1)%3,(r+2)%3]; tt=T[:,o]; mm=m[:,o]
                z=(k==1)&(mm[:,0]>=0); t,q=tt[z],mm[z]; out+=[np.c_[t[:,0],q[:,0],t[:,2]],np.c_[q[:,0],t[:,1],t[:,2]]]
                z=(k==2)&(mm[:,2]<0); t,q=tt[z],mm[z]; out+=[np.c_[q[:,0],t[:,1],q[:,1]],np.c_[t[:,0],q[:,0],q[:,1]],np.c_[t[:,0],q[:,1],t[:,2]]]
            T=np.concatenate(out)
        q=A[:,[0,2]]; x,w,y=profile(q); N=A[:,3:6].copy(); e=.06
        hx,hz=-N[:,0]/N[:,1],-N[:,2]/N[:,1]; h0=A[:,1].copy(); fl=grade(q,h0); E=.25; F=lambda a,b:grade(q+[a,b],h0+hx*a+hz*b); fx=(F(E,0)-F(-E,0))/(2*E); fz=(F(0,E)-F(0,-E))/(2*E); A[:,1]+=fl; graded=np.abs(fl)+np.abs(fx)+np.abs(fz)>2e-3   # the hillside graded along the lantern path
        gx=(profile(q+[e,0])[2]-profile(q-[e,0])[2])/(2*e); gz=(profile(q+[0,e])[2]-profile(q-[0,e])[2])/(2*e)
        N2=np.c_[-hx-fx-gx,np.ones(len(N)),-hz-fz-gz]; N2/=np.linalg.norm(N2,axis=1)[:,None]
        sh=(.35+.65*np.clip(lit(N2,A[:,:3]),0,1)/np.clip(lit(N,A[:,:3]),.15,1)); sh*=1-.22*np.clip(-y/.115,0,1.3); touched=(x<3.5)|graded; sh=np.where(touched,sh,1); fs=shade.factor(A[:,:3],N); sh=sh*fs
        A[:,1]+=y; A[:,3:6]=np.where(touched[:,None],N2,N)
        S=island.sd(q); A[:,1]+=island.droop(S)
        e=.3; g=lambda o:island.droop(island.sd(q+o)); rim=S<9; gx=(g([e,0])-g([-e,0]))/(2*e); gz=(g([0,e])-g([0,-e]))/(2*e); M=A[:,3:6]; N3=np.c_[M[:,0]/M[:,1]-gx,np.ones(len(M)),M[:,2]/M[:,1]-gz]; N3/=np.linalg.norm(N3,axis=1)[:,None]
        sh=np.where(rim,sh*(.35+.65*np.clip(lit(N3,A[:,:3]),0,1)/np.clip(lit(N,A[:,:3]),.15,1)).clip(.5,1.5),sh); A[:,3:6]=np.where(rim[:,None],N3,M)
        O=np.c_[A,x,w,sh-1,S]                                        # last column: distance inside the rim
        k=(O[T][:,:,13]>0).sum(1); keep=[T[k==3]]; V=[O]; nv2=len(O); cache={}
        def cut(i,j):
            global nv2
            key=(min(i,j),max(i,j))
            if key not in cache:
                u=O[key[0],13]/(O[key[0],13]-O[key[1],13]); V.append((O[key[0]]+(O[key[1]]-O[key[0]])*u)[None]); cache[key]=nv2; nv2+=1
            return cache[key]
        ex=[]
        for t in T[(k==1)|(k==2)]:
            poly=[]
            for r in range(3):
                i,j=t[r],t[(r+1)%3]
                if O[i,13]>0: poly.append(i)
                if (O[i,13]>0)!=(O[j,13]>0): poly.append(cut(i,j))
            for r in range(1,len(poly)-1): ex.append([poly[0],poly[r],poly[r+1]])
        O=np.concatenate(V); T=np.concatenate(keep+([np.array(ex)] if ex else [])); used=np.unique(T); m=np.full(len(O),-1); m[used]=np.arange(len(used)); O=O[used]; T=m[T]
        P=O[:,:3][T]; ar=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); print('tree shade',fs.min().round(2),'mean',fs.mean().round(3)); print(os.path.basename(f),n0,'->',len(T),'flipped',(ar[:,1]<-1e-6).sum(),'shade',sh.min().round(2),sh.max().round(2),'dip',y.min().round(3),'rim verts',len(cache))
        for sf in sorted(glob.glob('bin/*_sheet*.npz')):                  # rug that lifts off the ground: part of the same mesh, so it has the same wool and the same light
            d=np.load(sf); SP=d['P']; n,k=SP.shape[:2]; V=SP.reshape(-1,3); mid=V[:,[0,2]].mean(0)
            if tile(mid)!=os.path.basename(f)[:-4]: continue
            G=b0; LQ=d['Q'].reshape(-1,2) if 'Q' in d else V[:,[0,2]]; kd=cKDTree(G[:,[0,2]]); _,nn=kd.query(LQ,k=2); M=np.c_[G[:,[0,2]],np.ones(len(G))]; fit=np.linalg.lstsq(M,G[:,6:10],rcond=None)[0]; res=np.abs(M@fit-G[:,6:10]).max(0); print(sf,'uv fit error',res)
            Nn=np.cross(np.gradient(SP,axis=0),np.gradient(SP,axis=1)).reshape(-1,3); Nn/=np.maximum(np.linalg.norm(Nn,axis=1),1e-9)[:,None]; up=d['up'] if 'up' in d else np.array([0,1.,0]); Nn*=np.sign((Nn@up).sum()); gn=G[nn[:,0],3:6]
            s2=(.35+.65*np.clip(lit(Nn,V),0,1)/np.clip(lit(gn,V),.15,1)).clip(.3,1.6); s2=np.maximum(s2,float(d['least']) if 'least' in d else 0); ok=1. if 'Rug' in sf else shade.factor(np.c_[V[:,0],V[:,1],V[:,2]],Nn); uvs=np.c_[LQ,np.ones(len(V))]@fit
            i,j=np.mgrid[0:n-1,0:k-1]; a=(i*k+j).ravel(); ST=np.r_[np.c_[a,a+1,a+k],np.c_[a+1,a+k+1,a+k]]; fn=np.cross(V[ST[:,1]]-V[ST[:,0]],V[ST[:,2]]-V[ST[:,0]]); fl_=(fn*Nn[ST[:,0]]).sum(1)<0; ST[fl_]=ST[fl_][:,::-1]; ST=ST[np.linalg.norm(fn,axis=1)>1e-5]
            R_=np.c_[V,Nn,uvs,np.full(len(V),5.),np.zeros(len(V)),s2*ok-1,np.full(len(V),50.)]; ST=ST+len(O); O=np.r_[O,R_]; T=np.r_[T,ST]
        with open(f.replace('.bin','_new.bin'),'wb') as g_: np.array([len(O),T.size],'<i4').tofile(g_); O[:,:13].astype('<f4').tofile(g_); T.astype('<i4').tofile(g_)
        tot+=len(T)-n0
    print('added',tot)
