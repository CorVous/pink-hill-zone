
def axis(V,T):
    i=np.unique(T);y=V[i,1];hs=np.arange(-.5,22.6,1.0);c=[];r=[]
    for h in hs:
        m=np.abs(y-h)<1.1
        p=V[i][m][:,[0,2]] if m.sum()>2 else None
        if p is None: c.append(c[-1] if c else np.zeros(2));r.append(r[-1] if r else 1.2);continue
        k=(p.max(0)+p.min(0))/2;c.append(k);r.append(float(np.median(np.hypot(*(p-k).T))))
    c=np.array(c);r=np.array(r)
    for k in range(3):
        c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4;r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
    return hs,c,r
HS,AX,RM=axis(*(lambda a:(a[0],a[1][0]))(load('Fir_LOD0')))
def centre(y):
    return np.stack([np.interp(y,HS,AX[:,0]),np.interp(y,HS,AX[:,1])],-1)
def target(y):
    u=np.clip((y-3.0)/19.0,0,1)
    return .66*(1-.94*u**.8)
def retaper(V):
    V=V.copy();y=V[:,1].astype(float);c=centre(y);m=np.clip((y-2.4)/2.4,0,1);m=m*m*(3-2*m)
    f=1+(np.minimum(1,target(y)/np.interp(y,HS,RM))-1)*m
    q=c+(V[:,[0,2]]-c)*f[:,None];V[:,0]=q[:,0];V[:,2]=q[:,1];V[:,1]=np.where(y>20,20+(y-20)*1.15,y)
    return V
def trunk_only(n,sub):
    V,S=load(n);i=np.unique(S[sub]);k=np.zeros(len(V),int);k[i]=np.arange(len(i))
    return retaper(V[i]),k[S[sub]]
