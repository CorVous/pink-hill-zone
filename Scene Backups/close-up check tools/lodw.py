exec(open('lodm.py').read().split("ch=(np.abs")[0])
meta={}
for l in open('meta.tsv',encoding='utf8'):
    f=l.rstrip('\n').split('\t');meta[(int(f[0]),int(f[1]))]=f
mt=np.array([meta[(int(k//64),int(k%64))][3] for k in uu])[np.searchsorted(uu,key)];lay=np.nan_to_num(U0[:,0,2],nan=-1).round().astype(int)
e=np.stack([np.linalg.norm(V[:,(i+1)%3]-V[:,i],axis=1) for i in range(3)],1);A=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)
w=np.nonzero((((mt=='WovenPlant')&(lay>=1)&(lay<=6))|((mt=='WovenCord')&(lay==7)))&(np.abs(n[:,1])<.5)&(A/np.maximum(e.max(1),1e-9)>.08)&(A>.004))[0]
k=np.clip(np.ceil(A[w]/2/.03),1,60).astype(int);t=np.repeat(w,k);rng=np.random.RandomState(1);r=np.sort(rng.rand(len(t),2),1);B=np.stack([r[:,0],r[:,1]-r[:,0],1-r[:,1]],1)
SPt=np.einsum('ij,ijk->ik',B,V[t]);SC=np.einsum('ij,ijk->ik',B,C1[t]);SN=n[t];SL=lay[t];SR=al['r'][t];o=np.argsort(SR,kind='stable');SPt,SC,SN,SL,SR=[x[o] for x in(SPt,SC,SN,SL,SR)];SH=SC/np.maximum(SC.max(1),1)[:,None];print('samples',len(SR),'%.0f'%(time.time()-T0))
L=np.fromfile('lodv.bin','<f4').reshape(-1,12);a=0;out=open('lodset.bin','wb');nv=nm=0;rat=[]
F=lambda p,nn,l,h:np.c_[p,nn*.35,l*5.,h*2.]
for l in open('lodv.txt'):
    f=l.rstrip('\n').split('\t');kk=int(f[2]);x=L[a:a+kk].astype(float);a+=kk;I=np.concatenate([np.arange(*np.searchsorted(SR,[int(q),int(q)+1])) for q in f[3].split(',')])
    if len(I)<8: continue
    c=x[:,9:12];h=c/np.maximum(c.max(1),1)[:,None];m=np.nonzero(np.abs(x[:,4])<.5)[0]
    if not len(m): continue
    d,i=cKDTree(F(SPt[I],SN[I],SL[I],SH[I])).query(F(x[m,:3],x[m,3:6],np.round(x[m,8]),h[m]),k=8,distance_upper_bound=.45,workers=8);g=np.isfinite(d).sum(1)>=4
    if not g.any(): continue
    lum=np.r_[SC[I].max(1),np.nan][np.where(np.isfinite(d[g]),i[g],len(I))];q=np.nanpercentile(lum,55,axis=1);w=m[g];R=q/np.maximum(c[w].max(1),1);s=np.abs(R-1)>.02;w=w[s]
    if not len(w): continue
    r=np.zeros(len(w),np.dtype([('i','<i4'),('u','<f4',2),('c','<f4',3)]));r['i'],r['u'],r['c']=w,x[w,6:8],np.clip(np.round(c[w]*R[s][:,None]),0,255);out.write(np.array([int(f[0]),len(w)],'<i4').tobytes());out.write(r.tobytes());nv+=len(w);nm+=1;rat.append(R[s])
out.close();print('meshes',nm,'verts',nv,np.percentile(np.concatenate(rat),[1,10,50,90,99]).round(2),'%.0f s'%(time.time()-T0))
