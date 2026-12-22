from relamp import *
B=[];t0=time.time();SC=1/.38;KEY=sys.argv[1] if len(sys.argv)>1 else ''
for f in sorted(glob.glob('th/base2/*.bin')):
    k=os.path.basename(f)[:-4];h=int(k.split('_')[0])
    if KEY and str(h) not in KEY.split(','):continue
    V,T=rd(k);P=V['p'][T].astype(float);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-12;E=np.stack([np.linalg.norm(P[:,(i+1)%3]-P[:,i],axis=1) for i in range(3)],1).max(1)
    c=rot(h,P.mean(1))+plog.PLC[h][:3];b=np.nonzero((A/E>.12)&(V['c'][T[:,0],3]<128)&(tk.query(c)[0]<8))[0]
    if len(b):B.append((k,h,b,rot(h,P[b].reshape(-1,3)).reshape(-1,3,3)+plog.PLC[h][:3],rot(h,n[b]),A[b]))
print('meshes',len(B),'tris',sum(len(x[2]) for x in B),'%.0fs'%(time.time()-t0))
P=np.concatenate([x[3] for x in B]);N=np.repeat(np.concatenate([x[4] for x in B]),3,0);cc=np.repeat(P.mean(1),3,0);P=P.reshape(-1,3);d=cc-P;L=np.linalg.norm(d,axis=1)[:,None]
S=np.concatenate([P+d*np.minimum(f,m/L) for f,m in((.3,.5),(.6,1.2))]);NN=np.concatenate([N,N])
_,i,v=np.unique(np.round(np.c_[S*50,NN*8]).astype(np.int32)@np.array([73856093,19349663,83492791,7919,104729,1299709],np.int64),return_index=True,return_inverse=True);print('samples',len(S),len(i))
q=lamp(S[i],NN[i])[v.ravel()].reshape(2,-1).mean(0)*SC;print('%.0fs'%(time.time()-t0));o=0;tot=0;OUT={}
for k,h,b,p,n,a in B:
    m=len(b)*3;x=q[o:o+m];o+=m;V,T=rd(k);vi=T[b].ravel()
    # same spot, same facing: one value, so split vertices stay together
    kk=np.round(np.c_[V['p']*200,V['n']*4]).astype(np.int64)@np.array([73856093,19349663,83492791,7919,104729,1299709]);_,g=np.unique(kk,return_inverse=True);g=g.ravel();w=np.repeat(a,3);G=g.max()+1
    s=np.bincount(g[vi],w*x,G);z=np.bincount(g[vi],w,G);new=np.where(z>0,s/np.maximum(z,1e-12),0)[g];big=np.zeros(len(V),bool);big[vi]=1;old=V['w'][:,1];u=big&(new>old*1.12+.01)
    if u.any():OUT[k]=(np.nonzero(u)[0],new[u].astype(np.float32));tot+=u.sum()
pickle.dump(OUT,open('th/relamp.pkl','wb'));print('vertices raised',tot,'in',len(OUT),'meshes; new pct',np.percentile(np.concatenate([x[1] for x in OUT.values()]),[10,50,90,99]).round(2),'%.0fs'%(time.time()-t0))
