from relamp import *;from lamps import comps;import collections
t0=time.time();X=[]
for f in sorted(glob.glob('th/base2/*_0_wood.bin')+glob.glob('th/base2/*_0_plant.bin')):
    k=os.path.basename(f)[:-4];h=int(k.split('_')[0]);V,T=rd(k);cp=comps(V['p'],T);P=V['p'][T].astype(float);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-12;c=P.mean(1)
    nc=cp.max()+1;mn=np.full((nc,3),9e9);mx=-mn;np.minimum.at(mn,cp,P.min(1));np.maximum.at(mx,cp,P.max(1));sz=np.linalg.norm(mx-mn,axis=1);cnt=np.bincount(cp);L=np.round(V['w'][T[:,0],0])
    # long tubes: bbox long against its surface area
    ar=np.bincount(cp,A/2,nc);ok=(sz>.7)&(ar<sz*2.4)&(cnt<4000)&(cnt>8)
    j=np.nonzero(ok[cp])[0]
    if len(j):X.append((k,h,j,cp[j],rot(h,c[j])+plog.PLC[h][:3],rot(h,n[j]),A[j],sz))
P=np.concatenate([x[4] for x in X]);N=np.concatenate([x[5] for x in X]);print('tris',len(P))
a=np.arange(10)*2*np.pi/10;D=np.concatenate([np.stack([np.cos(a),0*a+.12,np.sin(a)],1),[[0,1,0],[.6,.8,0],[-.6,.8,0],[0,-1,0]]]);D/=np.linalg.norm(D,axis=1)[:,None];E=np.zeros((len(P),len(D)),bool)
for i,d in enumerate(D):t,_=look.rays(P+N*.03,np.tile(d,(len(P),1)),np.full(len(P),6.5 if i<13 else 3.));E[:,i]=t>=0
enc=E.sum(1)>=13;o=0;R=[]
for k,h,j,cp,p,n,A,sz in X:
    e=enc[o:o+len(j)];o+=len(j)
    for c in np.unique(cp):
        q=cp==c;f=(A[q]*e[q]).sum()/A[q].sum()
        if .1<f<.9:
            z=p[q][e[q]];ln=np.linalg.norm(np.ptp(z,0))
            if ln>.35:R.append((h,k,c,j[q],j[q][e[q]],f,ln,z.mean(0),float(sz[c])))
pickle.dump(R,open('th/poke.pkl','wb'));print(len(R),collections.Counter(r[0] for r in R).most_common(60),'%.0fs'%(time.time()-t0))
