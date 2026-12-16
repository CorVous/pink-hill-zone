# new Parasol: one winding leader carrying separated, flat tiers of leaves (no vase, no Y)
UV0=(0.372314453125,0.375732421875)
def unit(a):return a/max(np.linalg.norm(a),1e-6)
def spline(P,n):
    P=np.array(P,float);Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4]
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-1]);return np.array(o)
def tube(P,R,sides,lobes=None,tip=True):
    V=[];F=[];P=np.asarray(P,float);T=np.gradient(P,axis=0);ref=np.array([1.,0,0]) if abs(unit(T[0])[0])<.8 else np.array([0,0,1.])
    for i,p in enumerate(P):
        t=unit(T[i]);a=unit(ref-t*(ref@t));b=np.cross(t,a);ref=a
        for j in range(sides):
            q=j*2*math.pi/sides;r=R[i]*(lobes(i,q) if lobes else 1);n=a*math.cos(q)+b*math.sin(q)
            V.append([*(p+n*r),*n,UV0[0]+.004*math.cos(q),UV0[1]+.004*(i/(len(P)-1)-.5)+.002*math.sin(q),0,.5,0,1])
    for i in range(len(P)-1):
        for j in range(sides):
            A,B=i*sides+j,i*sides+(j+1)%sides;C,D=A+sides,B+sides;F+=[[A,B,C],[B,D,C]]
    if tip:
        o=len(V);V.append([*P[-1],*unit(T[-1]),*UV0,0,.5,0,1]);s=(len(P)-1)*sides
        for j in range(sides):F.append([s+j,s+(j+1)%sides,o])
    return np.array(V,np.float32),np.array(F)
def merge(L):
    V=[];F=[];n=0
    for v,f in L:V.append(v);F.append(f+n);n+=len(v)
    return np.concatenate(V),np.concatenate(F)
def orient(V,F):
    p=V[F,:3];d=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*V[F,3:6].sum(1)).sum(1);F=F.copy();m=d<0;F[m]=F[m][:,::-1];return F
AX_P=[(0,-.34,0),(.02,.9,.02),(-.22,2.1,.12),(.2,3.5,-.16),(-.36,5.2,-.26),(.3,6.8,.16),(.05,8.1,.36),(.36,9.0,.1)]
def ax(y):
    P=spline(AX_P,6);return np.array([np.interp(y,P[:,1],P[:,0]),y,np.interp(y,P[:,1],P[:,2])])
def axr(y):return float(np.interp(y,[-.34,.05,.22,.42,.66,1.2,2.5,4.0,5.8,7.5,9.0],[1.12,.94,.78,.67,.60,.53,.44,.35,.24,.13,.05]))
#       height, arms, reach, first angle, lift
TIERS=[(3.5,5,4.35,0.2,.7),(5.5,4,3.8,1.0,.5),(7.2,4,2.5,0.35,.5),(8.65,3,1.15,0.9,.3)]
def skeleton():
    R=random.Random(19);A=[];C=[]
    for k,(y,n,L,a0,lift) in enumerate(TIERS):
        for j in range(n):
            a=a0+(j+R.uniform(-.17,.17))*2*math.pi/n;l=L*(1+.2*math.cos(a-[2.6,5.4,1.2,0][k]))*R.uniform(.82,1.02)
            if k==0 and j==3:l*=.65
            d=np.array([math.cos(a),0,math.sin(a)]);s=np.array([-d[2],0,d[0]]);y0=y+R.uniform(-.45,.4)-.25;b=ax(y0);w=R.uniform(-.25,.25)
            P=[b,b+d*l*.22+[0,lift*.5,0],b+d*l*.55+s*w+[0,lift*.55,0],b+d*l*.85-s*w*.5+[0,lift*.75,0],b+d*l+[0,lift*1.15,0]]
            r=axr(y0)*(.52 if k<3 else .6);A.append((P,r,k,0));pad=y+lift
            for q,(t,e,f) in enumerate(((.38,1,.34),(.56,-1,.36),(.74,1,.24))):
                if k==3 and q:break
                if k==2 and q==2:break
                S=spline(P,5);o=S[int(t*(len(S)-1))];g=unit(d*.75+s*e*R.uniform(.65,.95));m=l*f*R.uniform(.85,1.15)
                Q=[o,o+g*m*.5+[0,.05,0],o+g*m+[0,.28,0]];A.append((Q,r*.45,k,1+q));C.append((Q[-1],k,1.0,b))
                if k<2:C.append((o+g*m*.55+[0,.22,0],k,.85,b))
            C.append((np.array(P[-1]),k,1.05,b));C.append((np.array(b+d*l*.72+[0,lift*.9,0]),k,.9,b))
            if k<3:C.append((np.array(b+d*l*.45+[0,lift*.95,0]),k,.8,b))
    C.append((ax(8.95)+[0,.25,0],3,1.1,ax(8.5)))
    return A,C
def wood(lod):
    A,C=skeleton();sides=[16,7,5][lod];P=spline(AX_P,[3,2,1][lod])
    ext=[ax(h) for h in ((.05,.22,.42,.66,1.2) if lod==0 else (.15,.5))];P=np.array(sorted([*P,*ext],key=lambda p:p[1]))
    def lobes(i,q):
        h=P[i][1];k=float(np.clip(1-(h+.1)/1.5,0,1));return 1+k*k*.42*math.cos(5*q+h*.6)+.05*math.sin(3*q+h*2.1)*(1-k)
    L=[tube(P,[axr(p[1]) for p in P],sides,lobes if lod<2 else None)]
    for (p,r,k,q) in A:
        if lod==2 and q:continue
        if lod==1 and q==3:continue
        n=[2,1,0][lod] if q==0 else [1,0,0][lod]
        S=spline(p,n) if n else np.array([p[0],p[len(p)//2],p[-1]],float)
        if q==0:S=S.copy();rr=[r*(1-.82*(i/(len(S)-1))**.7) for i in range(len(S))];rr[0]*=1.45
        else:rr=[r*(1-.75*i/(len(S)-1)) for i in range(len(S))]
        L.append(tube(S,rr,([6,4,3] if q==0 else [4,3,3])[lod],tip=lod==0))
    V,F=merge(L);return V,orient(V,F)
def leaves(lod):
    A,C=skeleton();R=random.Random(5);E=[]
    for p,k,s,b in C:
        n=2 if s>=.9 else 1
        for i in range(n):
            o=np.array([0,0,0.]) if i==0 else np.array([R.uniform(-.65,.65),R.uniform(.02,.16),R.uniform(-.65,.65)])
            E.append((np.array(p)+o,k,s*(1 if i==0 else .82),b,R.random(),R.uniform(0,6.28),R.uniform(-.22,.22),i))
    if lod==1:E=[e for i,e in enumerate(E) if e[7]==0 or i%5==0]
    if lod==2:E=[e for e in E if e[7]==0]
    grow=[1,1.12,1.28][lod];V=[];F=[]
    for j,(p,k,s,b,seed,a,tilt,i) in enumerate(E):
        d=np.array([math.cos(a),0,math.sin(a)]);t=np.array([-d[2],0,d[0]]);out=(p-b)*[1,0,1];out=unit(out)
        size=2.0*s*grow*(.85 if k==3 else 1);up=unit(np.array([0,1.,0])+out*.12+d*tilt);d=unit(d-up*(d@up));t=np.cross(d,up)
        sway=lambda q:float(np.clip(.2+np.linalg.norm((q-b)*[1,0,1])*.09,0,.7));o=len(V);nc=unit(up+out*.45);P=p+up*.13
        for e,f in ((-1,-1),(1,-1),(1,1),(-1,1),(0,0)):
            q=P+(d*e+t*f)*size/2+(up*.2*s if e==0 else -up*.05)
            V.append([*q,*unit(nc+(d*e+t*f)*.25),(e+1)/2*.25,.75+(f+1)/2*.25,sway(q),seed*.98,0,1])
        if lod<2:F+=[[o,o+1,o+4],[o+1,o+2,o+4],[o+2,o+3,o+4],[o+3,o,o+4]]
        else:F+=[[o,o+1,o+2],[o,o+2,o+3]]
        if i or (lod==2 and j%2):continue
        if lod>0 and k<3 and j%3==0:continue
        for h in ((d,t) if lod==0 or k==3 else (d,)):
            o=len(V);w=size*.82;h=h*[1,0,1];h=unit(h)
            for e,f in ((-1,0),(1,0),(1,1),(-1,1)):
                q=p+h*e*w/2+np.array([0,(f-.12)*w*.72,0])
                V.append([*q,*unit(np.array([0,.8,0])+out*.5+h*e*.2),(e+1)/2*.25,.505+f*.24,sway(q),seed*.98,0,1])
            F+=[[o,o+1,o+2],[o,o+2,o+3]]
    V=np.array(V,np.float32);return V,orient(V,np.array(F))
def parasol(lod):
    w=wood(lod);l=leaves(lod)
    return np.concatenate([w[0],l[0]]),[w[1],l[1]+len(w[0])]
