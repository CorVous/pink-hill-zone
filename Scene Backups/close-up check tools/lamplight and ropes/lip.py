from stray import *;t0=time.time();log=collections.Counter()
al=np.load('ana_base.npz');W=al['V'];Rn=al['r'];nm={int(l.split('\t')[0]):l.split('\t')[2] for l in open('meta_base.tsv',encoding='utf8')}
first={};u,i=np.unique(Rn,return_index=True)
for a,b in zip(u,i):first[nm[a]]=(b,(Rn==a).sum())

RM={h:rot for h in KILL};M={};RUG={}
for h in KILL:
    for l in range(3):
        for g in('wood','plant'):M[f'{h}_{l}_{g}']=rd(f'{h}_{l}_{g}')
        k=f'{h}_{l}_rug'
        if os.path.exists('th/rug0/%s.bin'%k):RUG[k]=rdr(k)
# what each world triangle is: 1 = may belong to a stray roof (rope, rug, lining), 0 = solid. sheet number for linings
kind=np.zeros(len(W),np.int8);sheet=np.full(len(W),-1)
for h in KILL:
    full=[n for n in first if ('/%d '%h) in n and '(by' not in n]
    for n in full:
        b,c=first[n]
        if n.endswith('rug LOD0'):kind[b:b+c]=1
        for g in('wood','plant'):
            if n.endswith(g+' LOD0'):
                V,T=M[f'{h}_0_{g}'];assert len(T)==c,(n,len(T),c);assert np.abs(wd(h,V['p'][T[:50,0]].astype(float))-W[b:b+50,0]).max()<.02,n
                L=np.round(V['w'][T[:,0],0]);cp=comps(V['p'],T);kind[b:b+c]=np.isin(L,(4,5,7));m=np.isin(L,(4,5));sheet[b:b+c]=np.where(m,h*1000000+(g=='plant')*500000+cp,-1)
def splitp(V,T,j,mx):                               # halving tree: NT node corners, NP parent node, S leaf nodes
    F=np.asarray(j).copy();NT=[T[j]];NP=[np.full(len(j),-1)];S=T[j];I_=np.arange(len(j));cnt=len(j)
    for _ in range(18):
        p=V['p'][S];e=np.stack([np.linalg.norm(p[:,(i+1)%3]-p[:,i],axis=1) for i in range(3)],1);a=e.argmax(1);b=e.max(1)>mx
        if not b.any():break
        s=S[b];a=a[b];r=np.arange(len(s));x,y,z=s[r,a],s[r,(a+1)%3],s[r,(a+2)%3];n=len(V)+r;V=np.concatenate([V,lerp(V,x,y)]);c=np.concatenate([np.stack([x,n,z],1),np.stack([n,y,z],1)]);NT.append(c);NP.append(np.r_[I_[b],I_[b]]);S=np.concatenate([S[~b],c]);F=np.concatenate([F[~b],F[b],F[b]]);I_=np.r_[I_[~b],cnt+np.arange(len(c))];cnt+=len(c)
    return V,S,F,(np.concatenate(NT),np.concatenate(NP),I_)
def collapse(tree,gone):                              # biggest whole pieces that lose nothing
    NT,NP,I_=tree;ok=np.ones(len(NT),bool);ok[I_[gone]]=0
    for k in range(len(NT)-1,-1,-1):
        if not ok[k] and NP[k]>=0:ok[NP[k]]=0
    top=ok.copy();h=NP>=0;top[h]&=~ok[NP[h]];return NT[top]
def local(C,rad):                                     # small ray world: only triangles near these points
    global SEL
    lo=W.min(1);hi=W.max(1);m=np.zeros(len(W),bool)
    for c in C:m|=((lo<c+rad)&(hi>c-rad)).all(1)
    SEL=np.nonzero(m)[0];look.BIN=look.SP+'local%d.bin'%os.getpid()
    with open(look.BIN,'wb') as f:np.int32(len(SEL)).tofile(f);W[SEL].astype(np.float32).tofile(f);np.arange(len(SEL),dtype=np.int32).tofile(f)
    print('local world',len(SEL),'%.0fs'%(time.time()-t0))
def lray(o,d,t):
    a,h=look.rays(o,d,t);return a,np.where(a>=0,SEL[np.clip(h,0,len(SEL)-1)],0)
def reach(P,Q,own,steps=9):                           # straight from P to Q, through anything that may be stray, but not the room's own ceiling
    o=P.copy();n=len(o);ok=np.zeros(n,bool);act=np.arange(n)
    for _ in range(steps):
        if not len(act):break
        d=Q[act]-o[act];L=np.linalg.norm(d,axis=1);z=L<.03;ok[act[z]]=1;act=act[~z];d=d[~z]/L[~z,None];L=L[~z]
        if not len(act):break
        t,h=lray(o[act],d,L-.012);free=t<0;ok[act[free]]=1;hh=np.maximum(h,0);go=~free&(kind[hh]==1)&((sheet[hh]<0)|~np.isin(sheet[hh]*64+own[act],OWK));o[act[go]]+=d[go]*(t[go]+.004)[:,None];act=act[go]
    return ok
OWK=np.zeros(0,int)
K,I,CM=pickle.load(open('th/rope.pkl','rb'));S=collections.defaultdict(list)      # house -> (eye, seeds in world)
for (h,k,c,ja,je,ln),cm in zip(K,CM):
    if h in KILL and c in KILL[h]:V,T=M[k];S[h].append((np.array(cm),wd(h,V['p'][T[je]].astype(float).mean(1))))
Ii,Pi=pickle.load(open('sv_in.pkl','rb'))
local(np.array([cm for (h,*_),cm in zip(K,CM) if h in KILL]+[p for i,p in zip(Ii,Pi) if int(str(i[0]).split()[0]) in(27,75,79)]),4.6)
cams={int(str(i[0]).split()[0]):np.array(p,float) for i,p in zip(Ii,Pi)}
for h in(27,75,79):
    V,T=M[f'{h}_0_wood'];cp=comps(V['p'],T);P,n,ar=tri(V,T);L=np.round(V['w'][T[:,0],0]);extra=[]
    if h==75:extra=[402,572]
    else:
        for c in np.unique(cp[L==7]):
            j=cp==c;k=V['c'][T[j]].reshape(-1,4).max(0).astype(int);q=P[j].reshape(-1,3);s=np.ptp(q,0)
            if k[0]>1.6*k[1] and k[2]>1.12*k[1] and k[2]<.8*k[0] and np.linalg.norm(s)>.45 and q[:,1].min()>1.1 and q[:,1].max()<3.4:extra.append(int(c))
    KILL[h]=tuple(sorted(set(KILL[h])|set(extra)));eyes=[e for e,_ in S[h]]+[cams[h]];pt=wd(h,P[np.isin(cp,extra)].mean(1))
    for e in eyes:
        d=np.linalg.norm(pt-e,axis=1);x=pt[d<4.5]
        if len(x):
            r=reach(np.tile(e,(len(x),1)),x,np.full(len(x),-9),1)
            if r.sum()>5:S[h].append((e,x[r]))
KILL[76]=KILL[76]+(170,)
for h,e,p in pickle.load(open('th/hand.pkl','rb')):S[h].append((e,p))
# own ceilings
sites=[(h,e,a) for h in S for e,a in S[h]];E=np.array([s[1] for s in sites]);g=(np.arange(700)+.5);ph=np.arccos(1-2*g/700);th_=g*np.pi*(1+5**.5);SD=np.stack([np.cos(th_)*np.sin(ph),np.cos(ph),np.sin(th_)*np.sin(ph)],1)
o=np.repeat(E,700,0);d=np.tile(SD,(len(E),1));fh=np.full(len(o),-1);act=np.arange(len(o))
for _ in range(8):                                    # first lining sheet or solid each way, looking through ropes and rugs
    t,hh=lray(o[act],d[act],np.full(len(act),7.));m=t>=0;thr=m&(kind[hh]==1)&(sheet[hh]<0);x=m&(sheet[hh]>=0);fh[act[x]]=sheet[hh[x]];o[act[thr]]+=d[act[thr]]*(t[thr]+.004)[:,None];act=act[thr]
    if not len(act):break
own=[];okk=[]
for i in range(len(E)):
    u,c=np.unique(fh[i*700:i*700+700],return_counts=True);z=set(int(a) for a,b in zip(u,c) if a>=0 and b>=28);h=sites[i][0]
    if z:                                             # and the sheet lying against it (its back)
        near=KD(W[np.isin(sheet,list(z))].reshape(-1,3));q=SEL[(sheet[SEL]//1000000)==h]
        for a in np.unique(sheet[q]):
            x=W[q[sheet[q]==a]].reshape(-1,3);x=x[np.linalg.norm(x-E[i],axis=1)<3.5]
            if len(x) and a not in z and (near.query(x)[0]<.07).mean()>.6:z.add(int(a))
    own.append(sorted(z));okk+=[a*64+i for a in z]
OWK=np.array(okk)
for i in range(len(sites)):log[f'site {sites[i][0]} own {own[i]} seeds {len(sites[i][2])}']+=1
print(dict(log),'%.0fs'%(time.time()-t0));log.clear();J=[];GEO={}
for h in S:
    st=[i for i in range(len(sites)) if sites[i][0]==h];V,T=M[f'{h}_0_wood'];cp=comps(V['p'],T);tR=KD(wd(h,V['p'][T[np.isin(cp,KILL[h])]].astype(float).mean(1)))
    lo_=np.min([sites[i][2].min(0) for i in st],0)-1;hi_=np.max([sites[i][2].max(0) for i in st],0)+1;AA=KD(np.concatenate([sites[i][2] for i in st]))
    ow={a for i in st for a in own[i]};pt=W[np.isin(sheet,list(ow))].reshape(-1,3);pt=pt[((pt>lo_)&(pt<hi_)).all(1)];oT=KD(pt) if len(pt) else None
    for l in range(3):
        for g in('wood','plant','rug'):
            kk=f'{h}_{l}_{g}';src=RUG if g=='rug' else M
            if kk not in src:continue
            V,T=src[kk];P,n,ar=tri(V,T);w=wd(h,P.reshape(-1,3)).reshape(-1,3,3);box=((w.min(1)<hi_)&(w.max(1)>lo_)).all(1);cn=np.zeros(0,int);fr=np.zeros(len(T),bool);fc=np.full(len(T),-1)
            if g=='wood':
                Ls=np.round(V['w'][T[:,0],0]);x=np.nonzero(Ls==7)[0];q=w[x].mean(1);cx=comps(V['p'],T[x]);nc=cx.max()+1;lo=np.full((nc,3),9e9);hi=-lo;np.minimum.at(lo,cx,P[x].min(1));np.maximum.at(hi,cx,P[x].max(1));sz=np.linalg.norm(hi-lo,axis=1);dr=tR.query(q)[0];md=np.bincount(cx,dr,nc)/np.maximum(np.bincount(cx,minlength=nc),1);nr=np.full(nc,9e9);np.minimum.at(nr,cx,dr);z=(md[cx]<(.01,.1,.16)[l]);f_=(sz[cx]<.45)&(nr[cx]<.12)&~z;fr[x[f_]]=1;fc[x]=cx;cn=x[(z|f_)&box[x]]
            if g=='rug':cn=np.nonzero(box&(h!=27))[0]
            elif h not in(75,27,57,15,41):
                Ls=np.round(V['w'][T[:,0],0]);c2=np.nonzero(np.isin(Ls,(4,5)))[0];cx=comps(V['p'],T[c2]);a=np.bincount(cx,ar[c2]);k=(a[cx]>1.5)&box[c2]
                if oT is not None and len(c2):
                    dd=oT.query(w[c2].reshape(-1,3))[0].reshape(-1,3).min(1);bx=box[c2];f=np.bincount(cx,(dd<(.03,.12,.2)[l])&bx)/np.maximum(np.bincount(cx,bx),1);k&=f[cx]<.5
                cn=np.r_[cn,c2[k]]
            if not len(cn):continue
            V2,s,F,tree=splitp(V,T,cn,(.06,.09,.12)[l]);c=wd(h,V2['p'][s].astype(float).mean(1));z=np.nonzero(AA.query(c)[0]<.75)[0]
            if not len(z):continue
            GEO[kk]=(tree,V2,s,F,fr,fc,c,np.zeros(len(s),bool))
            for i in st:
                d,q=KD(sites[i][2]).query(c[z]);y=d<.75
                if y.any():J.append((kk,z[y],c[z[y]],np.full(y.sum(),i),sites[i][2][q[y]]))
P=np.concatenate([j[2] for j in J]);sA=np.concatenate([j[3] for j in J]);Q=np.concatenate([j[4] for j in J]);print('small pieces',len(P),'%.0fs'%(time.time()-t0))
v1=reach(E[sA],P,sA);v2=np.zeros(len(P),bool);x=np.nonzero(v1)[0];v2[x]=reach(Q[x]+0,P[x],sA[x]);v=v1&v2;print('seen',v1.sum(),'same side',v2.sum(),'%.0fs'%(time.time()-t0));o=0
for kk,z,c,si,q in J:GEO[kk][7][z[v[o:o+len(z)]]]=1;o+=len(z)
# anything the open air can see is still doing its job as a roof: it stays
dd=np.arange(32)+.5;ph=np.arccos(1-2*dd/32);tt_=dd*np.pi*(1+5**.5);UD=np.stack([np.cos(tt_)*np.sin(ph),np.cos(ph),np.sin(tt_)*np.sin(ph)],1);UD=UD[UD[:,1]>-.35]
PO=[];PN=[];PK=[]
for kk,(tree,V2,s,F,fr,fc,c,g) in GEO.items():
    z=np.nonzero(g)[0];p=V2['p'][s[z]].astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;PO.append(c[z]);PN.append(rot(int(kk.split('_')[0]),n));PK.append((kk,z))
PO,PN=np.concatenate(PO),np.concatenate(PN);sky=np.zeros(len(PO))
for a in range(0,len(PO),60000):
    o_=PO[a:a+60000];n_=PN[a:a+60000];x=[]
    for q in(1,-1):t,_=lray(np.repeat(o_+n_*q*.02,len(UD),0),np.tile(UD,(len(o_),1)),np.full(len(o_)*len(UD),30.));x.append((t<0).reshape(-1,len(UD)).mean(1))
    sky[a:a+60000]=np.maximum(*x)
o=0;KEEP={}
for kk,z in PK:
    b=sky[o:o+len(z)];o+=len(z);g=GEO[kk][7];c=GEO[kk][6]
    wd_=kk.endswith('wood') and kk[:3]=='55_';TH=.03 if wd_ else .12;b=np.where(b>TH,1.,0.)
    if (b>.12).any():log['sky '+kk]=int((b>.12).sum());KEEP[kk]=KD(c[z[b>.12]]);bad=KD(c[z[b>.12]]).query(c[z])[0]<(.16 if wd_ else .04);g[z[bad]]=0
print('open air %.0fs'%(time.time()-t0))
SKY={kk:c_ for kk,c_ in ((kk,GEO[kk][6]) for kk,_ in PK)}
for kk,(tree,V2,s,F,fr,fc,c,g) in GEO.items():
    if not g.any():continue
    g0=g.copy();g|=KD(c[g]).query(c)[0]<(.075,.08,.1)[int(kk.split('_')[1])]
    KP=KEEP.get(kk)
    if KP is not None:g&=~(KP.query(c)[0]<(.15 if kk[:3]=='55_' and kk.endswith('wood') else .03))
    if fr.any():                                      # a tassel goes whole
        a=fr[F];b=np.bincount(fc[F[a]],g0[a])/np.maximum(np.bincount(fc[F[a]]),1);g[a]=b[fc[F[a]]]>.3
    src=RUG if kk.endswith('rug') else M;V,T=src[kk];hit=np.zeros(len(T),bool);hit[F[g]]=1;src[kk]=(V2,np.concatenate([np.delete(T,np.unique(F),0),collapse(tree,g)]));log[kk]=(int(hit.sum()),len(src[kk][1])-len(T))
pickle.dump((M,RUG),open('th/stray_all.pkl','wb'));print(dict(log),'%.0fs'%(time.time()-t0))
