# apply.py <run folder> <part> <of> [houses]
import numpy as np,pickle,glob,sys,collections,time
from scipy.spatial import cKDTree
RD=sys.argv[1];part=int(sys.argv[2]);of=int(sys.argv[3]);only=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None;t0=time.time()
DT=np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',4),('c','u1',4),('u','<f4',2),('w','<f4',2)]);IX={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open('base/index.tsv')}
R=collections.defaultdict(list)
import os
RK={f:i for i,f in enumerate(sorted(glob.glob(RD+'/*.rec'),key=lambda f:-os.path.getsize(f)))}
for f in RK:
    hh=int(f.rsplit('_',1)[1][:-4])
    if RK[f]%of!=part or (only and hh not in only):continue
    for r in pickle.load(open(f,'rb')):
        if 1:R[r['h'],r['l']].append(r)
sw=lambda a:np.asarray(a,float)[:,[0,2,1]]
def ptri(P,T):
    a,b,c=T[:,0],T[:,1],T[:,2];best=np.full(len(P),9.)
    for i in range(0,len(P),400):
        p=P[i:i+400][:,None];ab,ac,ap=b-a,c-a,p-a;n=np.cross(ab,ac);nn=(n*n).sum(1)+1e-18;d=(ap*n).sum(2)/np.sqrt(nn);w=(np.cross(ab,ap)*n).sum(2)/nn;v=(np.cross(ap,ac)*n).sum(2)/nn;ins=(v>=-1e-3)&(w>=-1e-3)&(v+w<=1.001);D=np.where(ins,np.abs(d),9.)
        for s,e in((a,b),(b,c),(c,a)):
            q=e-s;t=np.clip(((p-s)*q).sum(2)/((q*q).sum(1)+1e-18),0,1);D=np.minimum(D,np.linalg.norm(p-s-t[...,None]*q,axis=2))
        best[i:i+400]=D.min(1)
    return best
lum=lambda c:c@np.array([.3,.6,.1]);area=lambda X:.5*np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1).sum();nz=lambda x:x/(np.linalg.norm(x,axis=1)[:,None]+1e-12)
FB={};DB=collections.Counter();CP=collections.Counter();XT=collections.Counter();MV=[];CC=collections.Counter();stat=collections.defaultdict(lambda:[0,0,0,0,0]);bad=[];NM=[];left=[]
for (h,l),RR in R.items():
    M={}
    for g in('wood','plant'):
        k=f'{h}_{l}_{g}'
        if k in IX:
            b=open(f'base/{k}.bin','rb').read();nv,st,ni=map(int,np.frombuffer(b[:12],'<i4'));assert st==DT.itemsize,(k,st);V=np.frombuffer(b[12:12+nv*st],DT);T=np.frombuffer(b[12+nv*st:],'<i4').reshape(-1,3);P=V['p'].astype(float);C=P[T].mean(1);M[g]=dict(V=V,T=T,P=P,C=C,k=cKDTree(C),dead=np.zeros(len(T),bool),lin=(V['c'][:,:3]/255.)**2.2,addV=[],addT=[],nv=nv,E=np.sort(np.linalg.norm(P[T]-P[T[:,[1,2,0]]],axis=2),1));M[g]['ke']=cKDTree(M[g]['E'])
    for r,ps in [(r,0) for r in RR]+[(r,1) for r in RR]:
        if r.get('done'):continue
        S=stat[r['tag'],l];S[0]+=1-ps;tol=.04 if r['tag']=='shed_cushions' else .006;src=r['old'] or r['shade'];off=np.zeros(3)
        def match(off,nc=False):
            H={};g0=w0=0
            for g,(P,T,dye,lay,E) in src.items():
                if g not in M or not len(T):continue
                m=M[g];tr=(sw(P)+off)[T];lo,hi=tr.min((0,1))-.015-(tol>.01)*.03,tr.max((0,1))+.015+(tol>.01)*.03;w0+=area(tr)
                J=np.array(m['k'].query_ball_point((lo+hi)/2,np.linalg.norm(hi-lo)/2+.3),int)
                if not len(J):continue
                J=J[~m['dead'][J]];X=m['P'][m['T'][J]];J=J[((X>lo)&(X<hi)).all((1,2))];J=J[np.isin(np.round(m['V']['w'][m['T'][J,0],0]),np.unique(np.round(lay)))]
                if not len(J):continue
                col=m['lin'][m['T'][J]].mean(1);D=np.clip(np.unique(np.round(dye,4),axis=0)*1.12,0,1);ok=nc|(tol>.01)|((nz(col)@nz(D).T).max(1)>.965)|(col.max(1)<.02);J=J[ok if isinstance(ok,np.ndarray) else slice(None)]
                if len(J):J=J[ptri(m['C'][J],tr)<tol]
                if len(J):J=J[(ptri(m['P'][m['T'][J]].reshape(-1,3),tr).reshape(-1,3)<tol).all(1)]
                X=m['P'][m['T'][J]];ok=slice(None);H[g]=J[ok];g0+=area(X[ok])
            return H,g0,w0
        hit,got,want=match(off);nc=False
        if got<.6*want:                               # same shape in another colour: the town was re-dyed after it was built
            h2,g2,w2=match(off,True)
            if g2>got+.2*want:hit,got,want,nc=h2,g2,w2,True
        if got<.93*want and ps==0:continue
        if got<.93*want:
            Vt=[np.zeros((0,3))]                      # moved by hand since? let equal triangles vote for the shift
            for g,(P,T,dye,lay,E) in src.items():
                if g not in M or not len(T):continue
                m=M[g];Q=sw(P)[T];e=np.sort(np.linalg.norm(Q-Q[:,[1,2,0]],axis=2),1);c=Q.mean(1)
                for i,j in enumerate(m['ke'].query_ball_point(e[:60],.0006)):
                    j=np.array(j,int);j=j[~m['dead'][j]] if len(j) else j
                    if len(j):o=m['C'][j]-c[i];Vt.append(o[(np.abs(o)<(2. if r['tag']=='toy' else .2)).all(1)])
            Vt=np.concatenate(Vt)
            if len(Vt):
                c=np.array([len(q) for q in cKDTree(Vt).query_ball_point(Vt,.004)]);z=np.where(c>=.75*c.max())[0];o=Vt[z[np.linalg.norm(Vt[z],axis=1).argmin()]]
                if c.max()>=3:
                    for q in(False,True):
                        h2,g2,w2=match(o,q)
                        if g2>got+(.2 if q else .03)*want:off,hit,got,want,nc=o,h2,g2,w2,q
                    if off.any():S[4]+=1;MV.append((h,l,r['tag'],*off.round(3)))
        if got<.3*want or not hit or want==0:bad.append((h,l,r['tag'],r['src'],round(got/max(want,1e-9),2)));S[1]+=1;continue
        if r['tag']!='fold':                          # single pieces that were nudged on their own
            lim=.25 if r['tag'][:7]=='one-off' else .06
            for g,(P,T,dye,lay,E) in src.items():
                if g not in M or not len(T) or not r['old']:continue
                m=M[g];Q=(sw(P)+off)[T];e=np.sort(np.linalg.norm(Q-Q[:,[1,2,0]],axis=2),1);c=Q.mean(1);D=np.clip(np.asarray(dye)[T[:,0]]*1.12,1e-4,1);la=np.round(np.asarray(lay)[T[:,0]]);n0=nz(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]));add=[]
                for i,j in enumerate(m['ke'].query_ball_point(e,.0012)):
                    j=np.array(j,int)
                    if not len(j) or e[i,2]<.01:continue
                    X=m['P'][m['T'][j]];n1=nz(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]));col=m['lin'][m['T'][j]].mean(1);k=(np.linalg.norm(m['C'][j]-c[i],axis=1)<lim)&~m['dead'][j]&(np.round(m['V']['w'][m['T'][j,0],0])==la[i])&(np.abs(n1@n0[i])>.98)&((nz(col)@nz(D[i:i+1])[0])>.965);add+=list(j[k])
                if add:h0=hit.get(g,np.zeros(0,int));z=np.union1d(h0,add).astype(int);XT[r['tag'],l]+=len(z)-len(h0);hit[g]=z
        r['done']=1;S[2]+=1;SP,SN,SK,SL,SC=[],[],[],[],[];CC[r['tag']]+=nc
        for g,J in hit.items():                       # how the old surface was lit
            if not len(J):continue
            m=M[g];i=np.unique(m['T'][J]);i=i[m['V']['c'][i,3]<128]
            if not len(i):continue
            D=np.clip(np.unique(np.round(src[g][2],4),axis=0)*1.12,1e-4,1);col=m['lin'][i];j=(nz(col)@nz(D).T).argmax(1);SP.append(m['P'][i]);SN.append(m['V']['n'][i]);SK.append(lum(col)/lum(D[j]));SL.append(m['V']['w'][i,1]);SC.append(col)
        if SP:
            SP,SN,SK,SL,SC=map(np.concatenate,(SP,SN,SK,SL,SC))
            if nc:SK=np.clip(lum(SC)/max(np.percentile(lum(SC),90)*1.8,.02),.08,.6)
        else:
            q=np.concatenate([sw(a[0]) for a in src.values()]).mean(0)+off;m=M['wood'];i=np.unique(m['T'][m['k'].query(q,80)[1]]);SP,SN,SL=m['P'][i],m['V']['n'][i],m['V']['w'][i,1];SK=np.full(len(i),np.median(np.clip(lum(m['lin'][i])/.25,.1,1)))
        sk=cKDTree(SP);K_=min(24,len(SP))
        if r['old']:
            for g,J in hit.items():
                m=M[g];m['dead'][J]=True
                if not len(J) or not len(r['old'].get(g,(0,()))[1]):continue
                D=np.clip(np.unique(np.round(src[g][2],4),axis=0)*1.12,0,1);la=np.unique(np.round(src[g][3]));lo,hi=m['P'][m['T'][J]].min((0,1))-.02,m['P'][m['T'][J]].max((0,1))+.02
                near=np.array(m['k'].query_ball_point((lo+hi)/2,np.linalg.norm(hi-lo)/2+.1),int);VJ=m['T'][J].ravel()
                for _ in range(3):                    # end caps and patches that were sewn onto the old piece
                    n_=near[~m['dead'][near]];X=m['P'][m['T'][n_]]
                    if not len(n_):break
                    c=(cKDTree(m['P'][np.unique(VJ)]).query(X.reshape(-1,3))[0].reshape(-1,3)<.0012).sum(1)>=2;c&=np.isin(np.round(m['V']['w'][m['T'][n_,0],0]),la)&((nz(m['lin'][m['T'][n_]].mean(1))@nz(D).T).max(1)>.965)
                    if not c.any():break
                    m['dead'][n_[c]]=True;CP[r['tag'],l]+=int(c.sum());VJ=np.concatenate([VJ,m['T'][n_[c]].ravel()])
        if r['tag']=='fold':                          # never two cloths in one place
            q=np.concatenate([sw(a[0]) for a in r['new'].values()])+off;b=(q.min(0)+q.max(0))/2;hh_=np.ptp(q[:,1]);cl=any(abs(b[1]-c_[1])<.45*min(hh_,h_) and np.hypot(b[0]-c_[0],b[2]-c_[2])<.1 for c_,h_ in FB.get((h,l),()))
            if cl:DB[l]+=1;continue
            FB.setdefault((h,l),[]).append((b,hh_))
        for g,a in r['new'].items():
            P,N,U,L,C_,E,X_,Tr=a
            if g not in M:left.append((h,l,g));continue
            L,E=np.asarray(L),np.asarray(E);q=sw(P)+off;n=sw(N)
            if tol>.01:y1=max(M[z]['P'][M[z]['T'][J]][...,1].max() for z,J in hit.items() if len(J));q[:,1]*=y1/q[:,1].max()
            d,j=sk.query(q,K_);d,j=d.reshape(len(q),K_),j.reshape(len(q),K_);w=(np.clip((SN[j]*n[:,None]).sum(2),0,1)**2+.03)/(d*d+.0009);w/=w.sum(1)[:,None];k_=np.clip((SK[j]*w).sum(1),.05,1);la=(SL[j]*w).sum(1)
            k_=np.where(E>.5,1,k_*(1-.22*np.clip(-n[:,1],0,1)));dye=np.clip(np.array(C_)*1.12,0,1)*k_[:,None];
            if nc and len(SC):
                sd=np.concatenate([np.unique(np.round(a[2],4),axis=0) for a in src.values()]);mt=(nz(np.array(C_)+1e-4)@nz(sd+1e-4).T).max(1)>.985;oc=(SC[j]*w[...,None]).sum(1);oc*=(1-.22*np.clip(-n[:,1],0,1))[:,None];ch=r['tag'] in('fold','shed_cushions');dye=np.where(mt[:,None],oc,oc*.45+np.array([.86,.82,.7])*k_[:,None]*.55 if ch else dye)
            v=np.zeros(len(q),DT);v['p']=q;v['n']=n;v['c'][:,:3]=np.round(np.clip(dye,0,1)**(1/2.2)*255);v['c'][:,3]=np.where(E>.5,255,0);u=np.array(U,float);s9=np.round(L)==9
            if s9.any():z=u[s9];u[s9]=[.3535,.1191]+(z-z.min(0))/(np.ptp(z,0)+1e-6)*.0012
            v['u']=u;v['w'][:,0]=np.where(s9,4,L);v['w'][:,1]=np.where(E>.5,0,la);T=np.asarray(Tr)[:,::-1]
            e1,e2=q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]];d1,d2=u[T[:,1]]-u[T[:,0]],u[T[:,2]]-u[T[:,0]];rr=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];f=np.sign(rr)[:,None];t_=(e1*d2[:,1:]-e2*d1[:,1:])*f;b_=(e2*d1[:,:1]-e1*d2[:,:1])*f;tt=np.zeros_like(q);bb=np.zeros_like(q)
            for z in range(3):np.add.at(tt,T[:,z],nz(t_));np.add.at(bb,T[:,z],nz(b_))
            tt-=n*(tt*n).sum(1)[:,None];b0=np.linalg.norm(tt,axis=1)<1e-6;tt[b0]=np.cross(n[b0],[.3,.9,.2]);tt=nz(tt);v['t'][:,:3]=tt;v['t'][:,3]=np.where((np.cross(n,tt)*bb).sum(1)<0,-1,1)
            m=M[g];m['addV'].append(v);m['addT'].append(T+m['nv']);m['nv']+=len(v);S[3]+=len(T)
    for g,m in M.items():
        if not m['addV'] and not m['dead'].any():continue
        V=np.concatenate([m['V'],*m['addV']]);T=np.concatenate([m['T'][~m['dead']],*m['addT']]);u,i=np.unique(T,return_inverse=True);V=V[u];T=i.reshape(-1,3).astype('<i4');k=f'{h}_{l}_{g}'
        assert all(np.isfinite(V[c]).all() for c in 'pntuw'),k
        with open(f'{RD}/out/{k}.bin','wb') as o:np.array([len(V),T.size],'<i4').tofile(o);V.tofile(o);T.tofile(o)
        NM.append((k,len(m['T']),len(T)))
pickle.dump((dict(stat),bad,NM,left,MV,CC,XT,CP),open(f'{RD}/ap{part}.pkl','wb'));print('double cloths',dict(DB));print('part',part,'meshes',len(NM),'recs',sum(map(len,R.values())),'bad',len(bad),'%.0fs'%(time.time()-t0))
