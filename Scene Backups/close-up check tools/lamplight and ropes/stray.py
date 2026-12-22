# takes the parts of a neighbouring roof (rim rope, fringe, rug edge, lining) out of a room, up to the wall
from relamp import *;from lamps import comps;from scipy.spatial import cKDTree as KD;import collections
W=np.load('ana_base.npz')['V'];AZ=np.arange(10)*np.pi/5;DR=np.concatenate([np.stack([np.cos(AZ),0*AZ+.12,np.sin(AZ)],1),[[0,1,0],[.6,.8,0],[-.6,.8,0],[0,-1,0]]]);DR/=np.linalg.norm(DR,axis=1)[:,None]
KILL={11:(2,304),3:(0,318),57:(269,),79:(0,3,120,298,429,536,542,112,287),35:(28,421),41:(13,14,232),15:(170,),33:(59,),16:(197,),55:(41,107),75:(402,572),76:(158,),27:(275,)}
RD=np.dtype([('p','<f4',3),('r','<f4',22)])
def rdr(k):
    b=open('th/rug0/%s.bin'%k,'rb').read();nv,st,ni=map(int,np.frombuffer(b[:12],'<i4'));assert st==100;return np.frombuffer(b[12:12+nv*st],RD).copy(),np.frombuffer(b[12+nv*st:],'<i4').reshape(-1,3).copy()
def wd(h,p):return rot(h,p)+plog.PLC[h][:3]
def room(P,N):                                        # does either side look into a room
    n,k=len(P),len(DR);O=np.concatenate([np.repeat(P+N*q*.04,k,0) for q in(1,-1)]);D=np.tile(DR,(2*n,1));L=np.tile(np.r_[np.full(k-1,6.5),3.6],2*n)
    t=look.rays(O,D,L)[0].reshape(2,n,k);return (((t>=0).sum(2)>=12)&((t[:,:,:10]>.7).sum(2)>=4)).any(0)
def lerp(V,ia,ib):
    a,b=V[ia],V[ib];o=a.copy()
    for n in V.dtype.names:
        x=a[n].astype(float);y=b[n].astype(float);m=(x+y)/2
        if n=='w':m[:,0]=x[:,0]
        o[n]=m.round() if n=='c' else m
    return o
def split(V,T,j,mx):                                  # halve the longest edge until small; returns V, rest T, small tris
    keep=np.ones(len(T),bool);keep[j]=0;S=T[j]
    for _ in range(14):
        p=V['p'][S];e=np.stack([np.linalg.norm(p[:,(i+1)%3]-p[:,i],axis=1) for i in range(3)],1);a=e.argmax(1);b=e.max(1)>mx
        if not b.any():break
        s=S[b];a=a[b];r=np.arange(len(s));x,y,z=s[r,a],s[r,(a+1)%3],s[r,(a+2)%3];n=len(V)+r;V=np.concatenate([V,lerp(V,x,y)]);S=np.concatenate([S[~b],np.stack([x,n,z],1),np.stack([n,y,z],1)])
    return V,T[keep],S
def sees(Q,E,WL,tol=.03,chunk=400):                   # which points Q are seen from any eye in E, walls only (segments against wall triangles)
    a,e1,e2=WL[:,0],WL[:,1]-WL[:,0],WL[:,2]-WL[:,0];n=np.cross(e1,e2);out=np.zeros(len(Q),bool);_,nb=KD(E).query(Q,min(6,len(E)));nb=nb.reshape(len(Q),-1)
    for c in range(nb.shape[1]):
        for s in range(0,len(Q),chunk):
            q=Q[s:s+chunk];o=E[nb[s:s+chunk,c]];d=q-o;L=np.linalg.norm(d,axis=1)[:,None];d=d*(1-tol/np.maximum(L,tol*2));det=-(d@n.T);det=np.where(abs(det)<1e-12,1e-12,det);ao=o[:,None]-a[None];t=(ao*n[None]).sum(2)/det;da=np.cross(ao,d[:,None]);u=(da@np.zeros(3)) if 0 else (e2[None]*da).sum(2)/det;v=-(e1[None]*da).sum(2)/det
            hit=((t>0)&(t<1)&(u>=-.001)&(v>=-.001)&(u+v<=1.001)).any(1);out[s:s+chunk]|=~hit
    return out
def tri(V,T):
    P=V['p'][T].astype(float);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1);return P,n/(A[:,None]+1e-12),A/2
def run(M,RUG,log):
    pk={(r[0],r[2]):r for r in pickle.load(open('th/poke.pkl','rb')) if r[1].endswith('_0_wood')}
    for h,cs in KILL.items():
        V,T=rd(f'{h}_0_wood');cp=comps(V['p'],T);P,n,ar=tri(V,T);L=np.round(V['w'][T[:,0],0]);cs=list(cs)
        if h in(79,27):                               # pink arches of the little passage roofs
            for c in np.unique(cp[L==7]):
                j=cp==c;k=V['c'][T[j]].reshape(-1,4).max(0).astype(int);q=P[j].reshape(-1,3);s=np.ptp(q,0)
                if k[0]>190 and k[1]<125 and k[2]>125 and np.linalg.norm(s)>.45 and q[:,1].min()>1.1 and q[:,1].max()<3.2:cs.append(int(c))
            cs=sorted(set(cs))
        S=[]
        for c in cs:
            ja=np.nonzero(cp==c)[0];S.append(P[pk[h,c][4]].mean(1) if (h,c) in pk else P[ja].mean(1)[room(wd(h,P[ja].mean(1)),rot(h,n[ja]))])
        A=np.concatenate([x for x in S if len(x)])
        A=A[np.unique(np.round(A/.12).astype(int),axis=0,return_index=True)[1]]
        WL=[]
        for g in('wood','plant'):
            v,t=rd(f'{h}_0_{g}');p,m,a=tri(v,t);l=np.round(v['w'][t[:,0],0]);k=np.isin(l,(0,1,2,3))&(abs(m[:,1])<.35)&(a>.03);p=p[k];d=KD(A).query(p.mean(1))[0];WL.append(p[d<3.5])
        WL=np.concatenate(WL)
        az=np.arange(24)*np.pi/12;D=np.stack([np.cos(az),0*az,np.sin(az)],1);o=np.repeat(A,24,0);d=np.tile(D,(len(A),1));t=np.full(len(o),2.);e1,e2=WL[:,1]-WL[:,0],WL[:,2]-WL[:,0];n_=np.cross(e1,e2)
        for s in range(0,len(o),400):
            det=-(d[s:s+400]@n_.T);det=np.where(abs(det)<1e-12,1e-12,det);ao=o[s:s+400,None]-WL[None,:,0];tt=(ao*n_[None]).sum(2)/det;da=np.cross(ao,d[s:s+400,None]);u=(e2[None]*da).sum(2)/det;v=-(e1[None]*da).sum(2)/det;tt=np.where((tt>.0)&(u>=0)&(v>=0)&(u+v<=1),tt,9);t[s:s+400]=np.minimum(tt.min(1),2.)
        t=t.reshape(-1,24);k=t.argmax(1);E=np.concatenate([A+D[k]*np.minimum(t.max(1)*.55,.9)[:,None],A+D[k]*np.minimum(t.max(1)*.3,.3)[:,None]]);tA=KD(A)
        # the room's own ceiling: the sheet over most of the eyes. It hides what is above it.
        EE=E[:len(A)];CL=[];own={}
        for g in('wood','plant'):
            v,t=rd(f'{h}_0_{g}');p,m,a=tri(v,t);l_=np.round(v['w'][t[:,0],0]);x=np.nonzero(np.isin(l_,(4,5))&(a>1e-5))[0];x=x[(p[x].min(1)[:,[0,2]]<EE.max(0)[[0,2]]+.1).all(1)&(p[x].max(1)[:,[0,2]]>EE.min(0)[[0,2]]-.1).all(1)]
            cx=comps(v['p'],t[np.isin(l_,(4,5))]);full=np.full(len(t),-1);full[np.isin(l_,(4,5))]=cx;H=np.full((len(EE)),9.);W_=np.full(len(EE),-1)
            for i,e in enumerate(EE):
                q=p[x][:,:,[0,2]]-e[[0,2]];c=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0];s0,s1,s2=c(q[:,0],q[:,1]),c(q[:,1],q[:,2]),c(q[:,2],q[:,0]);ok=((s0>=0)&(s1>=0)&(s2>=0))|((s0<=0)&(s1<=0)&(s2<=0));b=s0+s1+s2;ok&=abs(b)>1e-9
                if not ok.any():continue
                y=(s1[ok]*p[x][ok][:,0,1]+s2[ok]*p[x][ok][:,1,1]+s0[ok]*p[x][ok][:,2,1])/b[ok]-e[1];y=np.where(y>.02,y,9);k_=y.argmin()
                if y[k_]<9:H[i]=y[k_];W_[i]=full[x[ok][k_]]
            own[g]=(H,W_,p,full)
        HH=np.minimum(own['wood'][0],own['plant'][0]);OC=set()
        for g in own:
            H,W_,p,full=own[g];m=(H==HH)&(H<9)
            for c in np.unique(W_[m]):
                f=(W_[m]==c).sum()/len(EE);z=p[full==c]
                if f>.3:OC.add((g,int(c)));CL.append(z[KD(A).query(z.mean(1))[0]<3.])
                log[f'{h} over {g} {c} {f:.2f}']+=1
        OP=[c.reshape(-1,3)for c in CL];OT=KD(np.concatenate(OP)) if OP else None
        if CL:WL=np.concatenate([WL]+CL)
        RP=[P[cp==c].mean(1) for c in cs];tR=KD(np.concatenate(RP));step=np.concatenate(RP)[::7];step=step[tA.query(step)[0]<.3]
        for l in range(3):
            for g in('wood','plant','rug'):
                kk=f'{h}_{l}_{g}';src=RUG if g=='rug' else M
                if kk not in src:continue
                V,T=src[kk];P,n,ar=tri(V,T);cut=[]
                if g!='rug':
                    Ls=np.round(V['w'][T[:,0],0])
                    if g=='wood':                     # rope and fringe: whole pieces of tube, no cutting
                        x=np.nonzero((Ls==7)&(ar<.05 if l==0 else ar<9))[0];q=P[x].mean(1);cx=comps(V['p'],T[x]);nc=cx.max()+1;lo=np.full((nc,3),9e9);hi=-lo;np.minimum.at(lo,cx,P[x].min(1));np.maximum.at(hi,cx,P[x].max(1));sz=np.linalg.norm(hi-lo,axis=1);dr=tR.query(q)[0]
                        if l==0:onr=np.isin(cx,np.unique(cx[dr<.004]))
                        else:md=np.bincount(cx,dr,nc)/np.bincount(cx,minlength=nc);onr=(np.nan_to_num(md,nan=9)[cx]<(.1,.12,.2)[l])
                        near=np.full(nc,9e9);np.minimum.at(near,cx,dr);onr|=(sz[cx]<.45)&(near[cx]<.1);z=np.nonzero(onr&(tA.query(q)[0]<.6))[0]
                        if len(z):
                            s=sees(q[z],E,WL);f=np.array([s[i].mean() for i in KD(q[z]).query_ball_point(q[z],(.12,.2,.35)[l])]);z=z[f>=.45];keep=np.ones(len(T),bool);keep[x[z]]=0;T=T[keep];P,n,ar=tri(V,T);src[kk]=(V,T);Ls=np.round(V['w'][T[:,0],0]);log[f'rope{l}']+=len(z)
                    cn=np.nonzero(np.isin(Ls,(4,5)))[0]
                else:cn=np.arange(len(T))
                if not len(cn):continue
                cx=comps(V['p'],T[cn]);good=[]
                for c in np.unique(cx):
                    j=cn[cx==c];q=P[j];e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]);kk_=np.sort(np.unique(np.round(e.reshape(-1,3)*2000).astype(int),axis=0,return_inverse=True)[1].reshape(-1,2),1);u,i,ct=np.unique(kk_,axis=0,return_index=True,return_counts=True);e=e[i[ct==1]]
                    if not len(e):continue
                    s=np.linspace(0,1,12)[None,:,None];s=(e[:,:1]*(1-s)+e[:,1:]*s).reshape(-1,3);f=(KD(s).query(step)[0]<.26).mean()
                    if f<.15:continue
                    if g!='rug' and OT and (OT.query(q.reshape(-1,3)[((q.reshape(-1,3)>A.min(0)-1)&(q.reshape(-1,3)<A.max(0)+1)).all(1)])[0]<.06 if ((q.reshape(-1,3)>A.min(0)-1)&(q.reshape(-1,3)<A.max(0)+1)).all(1).any() else np.zeros(1)).mean()>.6:continue
                    w=q.mean(1);b=np.random.RandomState(0).rand(len(j),2);bb=np.where(b.sum(1)[:,None]>1,1-b,b);w=q[:,0]+(q[:,1]-q[:,0])*bb[:,:1]+(q[:,2]-q[:,0])*bb[:,1:];s=sees(w,E,WL) if len(w)<6000 else sees(w[::4],E,WL);a=ar[j] if len(w)<6000 else ar[j][::4];fr=(a*s).sum()/a.sum()
                    log[f'{h} {g}{l} sheet {ar[j].sum():.1f}m2 near {f:.2f} seen {fr:.2f}']+=1
                    if fr<.6:good.append(j)
                if not good:continue
                j=np.concatenate(good);lo,hi=P[j].min(1)-.6,P[j].max(1)+.6;j=j[np.array([((A>a)&(A<b)).all(1).any() for a,b in zip(lo,hi)])]
                if not len(j):continue
                V,R,S=split(V,T,j,(.06,.09,.12)[l]);c=V['p'][S].astype(float).mean(1);z=np.nonzero(tA.query(c)[0]<.7)[0];s=sees(c[z],E,WL);gone=np.zeros(len(S),bool);gone[z[s]]=1
                if gone.any():src[kk]=(V,np.concatenate([R,S[~gone]]));log[f'{g}{l}']+=int(gone.sum())
if __name__=='__main__':
    t0=time.time();log=collections.Counter();hs=[int(x) for x in sys.argv[1].split(',')];KILL={h:KILL[h] for h in hs};M={};RUG={}
    for h in hs:
        for l in range(3):
            for g in('wood','plant'):M[f'{h}_{l}_{g}']=rd(f'{h}_{l}_{g}')
            k=f'{h}_{l}_rug'
            if os.path.exists('th/rug0/%s.bin'%k):RUG[k]=rdr(k)
    for k in M:
        pass
    run(M,RUG,log);pickle.dump((M,RUG),open('th/stray_%d.pkl'%hs[0],'wb'));print(hs,dict(log),'%.0fs'%(time.time()-t0))
