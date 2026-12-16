
Y0,Y1=4.85,22.2
def whorls():
    R=random.Random(41);B=[];y=Y0;k=0
    while y<Y1:
        u=(y-Y0)/(Y1-Y0);n=8 if u<.45 else (7 if u<.8 else 5);a0=k*2.39996
        for j in range(n):
            q=min(1,max(0,u+R.uniform(-.012,.012)));L=(4.25*(1-q)**.74+.78)*R.uniform(.84,1.08)
            if k==0:L*=R.uniform(.7,1.0)
            if j and R.random()<.06:L*=.6
            B.append(dict(y=y+R.uniform(-.28,.28)*(1-u*.6),a=a0+(j+R.uniform(-.22,.22))*2*math.pi/n,L=L,u=q,roll=R.uniform(-.28,.28),top=R.random()<.5,seed=R.random(),k=k,j=j))
        y+=1.24-.66*u;k+=1
    return B
def lerp(a,b,t):return a+(b-a)*t
def card(b,ts,wide=1.0):
    u=b['u'];a=b['a'];L=b['L'];c=centre(b['y']);d=np.array([math.cos(a),0,math.sin(a)]);s=np.array([-math.sin(a),0,math.cos(a)]);up=np.array([0,1.,0])
    base=np.array([c[0],b['y'],c[1]]);out=.96 if u<1 else .45
    rise=float(np.interp(u,[0,.35,.65,.9,1,1.12],[-.12,-.14,-.02,.32,.6,1.5]))
    sag =float(np.interp(u,[0,.35,.65,.9,1,1.12],[.13,.15,.11,.05,0,0]))
    W=max(L*lerp(.56,.66,min(u,1)),.5)*wide/2;fold=float(np.interp(u,[0,.6,1],[.56,.56,.42]));V=[];F=[];v0=.513 if b['top'] else .013;v1=v0+.45
    mid=lambda t:base+d*L*out*t+up*L*(rise*t-sag*math.sin(math.pi*min(t,1))+ (0.07*t**3 if u<.6 else 0))
    for e in (-1,1):
        o=len(V);r=b['roll']+(-e)*0
        side=s*math.cos(fold+e*r)*e-up*math.sin(fold+e*r)
        for t in ts:
            m=mid(t)
            for w in (0,1):
                p=m+side*W*w
                rad=np.array([p[0]-c[0],0,p[2]-c[1]]);rad/=max(np.linalg.norm(rad),1e-3)
                n=up*.75+rad*.45+side*.25*w;n/=np.linalg.norm(n)
                vm=(v0+v1)/2+.004;v=vm if w==0 else (v1 if e>0 else v0)
                V.append([*p,*n,t,v,min(1,t*(.8+.2*w)),b['seed']*.96,1,1])
        for i in range(len(ts)-1):
            A,B,C,D=o+2*i,o+2*i+1,o+2*i+2,o+2*i+3
            F+=[[A,C,B],[B,C,D]] if e<0 else [[A,B,C],[B,D,C]]
    return V,F
def boughs(L,ts,wide=1.0):
    V=[];F=[]
    for b in L:
        v,f=card(b,ts,wide);F+=[[i+len(V) for i in t] for t in f];V+=v
    return np.array(V,np.float32),np.array(F)
def join(*parts):
    V=[];S=[];n=0
    for v,f in parts:V.append(v);S.append(np.asarray(f)+n);n+=len(v)
    return np.concatenate(V),S
def leader():
    V=[];F=[];c=centre(21.4)
    for a in (.3,.3+math.pi/2):
        o=len(V);s=np.array([math.cos(a),0,math.sin(a)]);n=np.cross(s,[0,1,0])
        for t in (0,1):
            for e,v in ((-1,.513),(1,.963)):
                p=np.array([c[0],21.2+2.5*t,c[1]])+s*e*.5
                V.append([*p,*(n*.6+np.array([0,.8,0])),t,v,t*.7,.5,1,1])
        F+=[[o,o+1,o+2],[o+1,o+3,o+2]]
    return np.array(V,np.float32),np.array(F)
def fir(lod):
    W=whorls()
    if lod==0:
        a=trunk_only('Fir_LOD0',0);t=a
        ts=(0,.5,1);wide=1
    elif lod==1:
        a=trunk_only('Fir_LOD1',0);t=a;W=[W[int((i+.5)*len(W)/83)] for i in range(83)];ts=(0,.5,1);wide=1.4
    else:
        a=trunk_only('Fir_LOD2',1);t=a;W=[W[int((i+.5)*len(W)/83)] for i in range(83)];ts=(0,1);wide=1.5
    b=boughs(W,ts,wide);l=leader();b=(np.concatenate([b[0],l[0]]),np.concatenate([b[1],l[1]+len(b[0])]))
    return join(b,t) if lod==2 else join(t,b)
