from knot import *
for n,na,ys in (('LOD0',36,np.linspace(-.15,1.15,16)),('LOD1',16,np.linspace(-.15,1.15,8)),('LOD2',16,np.linspace(-.15,1.15,8))):
    x,T=load('LOD0' if n=='LOD0' else n);V=x[T];fy=np.linspace(-.14,1.2,54);fa=np.arange(120)*2*np.pi/120;R=np.zeros((54,120))
    c=lambda y:np.array([np.interp(y,[0,.4,1.2],[-.02,.02,-.25]),0*y,np.interp(y,[0,1.2],[.0,-.08])])
    for i,y in enumerate(fy):
        D=np.stack([np.cos(fa),0*fa,np.sin(fa)],1);C=c(y);d,f=cast(np.array([C[0],y,C[2]])+D*1.45,-D,V[np.abs(V[:,:,1]-y).min(1)<.6]);R[i]=np.where(np.isinf(d)|(d>1.2),np.nan,1.45-d)
    P=np.zeros((len(ys),na,3))
    for i,y in enumerate(ys):
        for j in range(na):
            a=j*2*np.pi/na;w=np.abs(np.angle(np.exp(1j*(fa-a))))<np.pi/na*1.6;h=np.abs(fy-y)<(ys[1]-ys[0])*.7;q=R[np.ix_(h,w)];q=q[~np.isnan(q)];r=max((np.percentile(q,35) if len(q) else .4)-.028,.25);C=c(y);P[i,j]=[C[0]+r*np.cos(a),y,C[2]+r*np.sin(a)]
    L=[]
    for i in range(len(ys)-1):
        for j in range(na):
            k=(j+1)%na;a,b,e,g=(i,j),(i,k),(i+1,j),(i+1,k)
            for t in ((a,e,b),(b,e,g)):
                p=np.array([P[q] for q in t]);nn=np.cross(p[1]-p[0],p[2]-p[0]);o=p.mean(0)-c(p[:,1].mean())-[0,p[:,1].mean(),0]
                L.append(t if nn@o>0 else (t[0],t[2],t[1]))
    vi={};vs=[];ti=[]
    # one extra column so the wool pattern has a seam, not a smear
    flat=[(i,j) for i in range(len(ys)) for j in range(na+1)]
    for t in L:
        js=[q[1] for q in t];wrap=max(js)-min(js)>1;ti.append([q[0]*(na+1)+(na if wrap and q[1]==0 else q[1]) for q in t])
    pp=lambda a,h:abs((a+h)%(2*h)-h)/h
    U_=lambda i,h:.29+.065*pp(i,h);W_=lambda j,h:.70+.13*pp(j,h)
    near=[int(np.linalg.norm(x-P[i,j%na],axis=1).argmin()) for i,j in flat]
    with open('liner_%s.txt'%n,'w') as f:
        f.write('%d %d\n'%(len(flat),len(ti)))
        for (i,j),k in zip(flat,near): p=P[i,j%na];a=j*2*np.pi/na;f.write('%.5f %.5f %.5f %.4f %.4f %.4f %.4f %d\n'%(*p,np.cos(a),np.sin(a),U_(i,4),W_(j,6 if na==36 else 4),k))
        for t in ti: f.write('%d %d %d\n'%tuple(t))
    print(n,len(ti),np.hypot(P[...,0],P[...,2]).round(2).min(1),np.hypot(P[...,0],P[...,2]).round(2).max(1))
