exec(open('weld.py').read().split("m=np.ones(len(c))")[0])
import sys
lum=c.max(1);G=g.max()+1;L0=np.bincount(g,lum,G)/np.bincount(g,minlength=G)
f=g.reshape(-1,3);y=v[b][:,:,1];ea,eb=[],[]
for i,j in ((0,1),(1,2),(2,0)):
    h=np.abs(y[:,i]-y[:,j])<.04;ea+=[f[h,i],f[h,j]];eb+=[f[h,j],f[h,i]]
e=np.unique(np.stack([np.concatenate(ea),np.concatenate(eb)],1),axis=0);cur=L0.copy();tot=0
for it in range(2):
    s=np.r_[0,np.nonzero(np.diff(e[:,0]))[0]+1,len(e)];new=cur.copy()
    for a,z_ in zip(s[:-1],s[1:]):
        nb=cur[e[a:z_,1]];k=e[a,0]
        if len(nb)>=2:
            q=np.sort(nb)[-2:].min()          # the darker of the two brightest neighbours
            if cur[k]<.8*q: new[k]=q*.97;tot+=1
    cur=new
m=np.repeat(1.,len(c));m=(cur/np.maximum(L0,1e-6))[g];print('lifted',tot,'ratio',np.percentile(m[m!=1],[10,50,90]).round(2))
exec("kk=al"+open('weld.py').read().split("kk=al")[1].replace('col_weld','col_outl'))
