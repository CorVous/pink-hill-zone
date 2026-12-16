import numpy as np,json,math,heapq;from scipy.spatial import cKDTree;from scipy import ndimage as nd;from PIL import Image,ImageDraw
b=np.fromfile('occ.bin',np.dtype([('i','<i4'),('j','<i4'),('g','<f4')]));i0,j0=b['i'].min()-2,b['j'].min()-2;W,Hh=b['i'].max()-i0+3,b['j'].max()-j0+3
g=np.full((W,Hh),np.nan);bl=np.ones((W,Hh),bool);ok=b['g']>-900;v=b[ok];g[v['i']-i0,v['j']-j0]=np.where(v['g']>5000,v['g']-10000,v['g']);bl[v['i']-i0,v['j']-j0]=v['g']>5000
solid=bl&~np.isnan(g);free=~bl&~np.isnan(g);clr=nd.distance_transform_edt(~solid)*.5
C=lambda x,z:(int(round(x*2))-i0,int(round(z*2))-j0);X=lambda i,j:((i+i0)/2,(j+j0)/2)
gx,gy=np.gradient(np.where(np.isnan(g),0,g),.5);sl=np.hypot(gx,gy);sl[np.isnan(g)]=9
LN=json.load(open('lanes2.json'));T=json.load(open('town.json'))
HF={'main':2.05,'rope':1.7,'pile':1.3,'knot':1.3,'spin':1.3,'sel':.95,'dye':.95,'cloud':.95,'cloud2':.9}
LP=np.concatenate([np.array(l['p']) for l in LN.values()]);LW=np.concatenate([np.full(len(l['p']),HF[k]) for k,l in LN.items()]);lk=cKDTree(LP)
ds,di=lk.query(np.stack(np.meshgrid((np.arange(W)+i0)/2,(np.arange(Hh)+j0)/2,indexing='ij'),-1).reshape(-1,2));dl=(ds-LW[di]).reshape(W,Hh)
# trails already worn
tv=[]
for n in('A1','A2','A3','B1','B3','C1','C2','C3','Centre'):
    r=open(f'm/{n}.bin','rb').read();nv,ni=np.frombuffer(r[:8],'<i4');A=np.frombuffer(r[8:8+nv*72],'<f4').reshape(nv,18);tv.append(A[(A[:,14]<.6)&(A[:,15]>.3)][:,[0,2]])
tv=np.concatenate(tv);old=np.zeros((W,Hh),bool);q=np.round(tv*2).astype(int)-[i0,j0];m=((q>=0)&(q<[W,Hh])).all(1);old[q[m,0],q[m,1]]=True;target=((dl<-.3)|old)&~np.isnan(g)
HS={}
for l in open('houses.txt'):a=l.split();HS[int(a[0])]=(*map(float,a[1:5]),a[5])
def w2(n,u,v):x,y,z,r,_=HS[n];a=math.radians(r);return x+u*math.cos(a)+v*math.sin(a),z-u*math.sin(a)+v*math.cos(a)
ST={}
for n in HS:
    if n==48:ST[n]=w2(48,0,-8);continue
    a=open(f'../th/out/{n}/at.txt').read().splitlines()[1].split();ST[n]=w2(n,float(a[0]),float(a[1]))
cost=1+np.clip(1.0-clr,0,None)*6+np.clip(sl-.18,0,None)*9
def path(s,goal,cap=90):
    s=C(*s)
    if not free[s]:
        k=np.argwhere(free[max(s[0]-8,0):s[0]+9,max(s[1]-8,0):s[1]+9])+[max(s[0]-8,0),max(s[1]-8,0)];s=tuple(k[np.hypot(*(k-s).T).argmin()])
    D={s:0};pr={};h=[(0,s)];e=None
    while h:
        d,u=heapq.heappop(h)
        if goal[u]:e=u;break
        if d>D[u] or d>cap*2*3:continue
        for a,c in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,1),(1,2),(-2,1),(-1,2),(2,-1),(1,-2),(-2,-1),(-1,-2)):
            w=(u[0]+a,u[1]+c)
            if not(0<=w[0]<W and 0<=w[1]<Hh) or not free[w]:continue
            nd_=d+math.hypot(a,c)*(cost[u]+cost[w])/2
            if nd_<D.get(w,1e9):D[w]=nd_;pr[w]=u;heapq.heappush(h,(nd_,w))
    if e is None:return None
    P=[e]
    while P[-1]!=s:P.append(pr[P[-1]])
    P=np.array([X(*p) for p in P[::-1]]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];
    if L[-1]<1:return P
    u=np.linspace(0,L[-1],int(L[-1]/.5)+2);P=np.c_[np.interp(u,L,P[:,0]),np.interp(u,L,P[:,1])]
    for _ in range(12):
        S=P.copy();S[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:];good=np.array([free[C(*p)] for p in S]);P[good]=S[good]
    return P
# ---- sheds: near the planned spot, clear of walls, steps, trunks and lanes, flattest first ----
hk=list(HS);hp=np.array([[HS[n][0],HS[n][2]] for n in hk]);SH=[];occs=solid.copy();MG={45:1.0,38:1.8,47:1.0,20:.9,23:1.2,26:2.2,52:2.8,64:1.1,72:.9,81:1.8,83:1.6}
for s in T['sheds']:
    x,z,w,d,a=s;n=hk[np.hypot(*(hp-[x,z]).T).argmin()];best=None;R=math.hypot(w,d)/2
    for r in np.arange(0,20.1 if n==23 else 9.1,.5):
        for k in range(1 if r==0 else 16):
            cx,cz=x+r*math.cos(k*math.pi/8),z+r*math.sin(k*math.pi/8);i,j=C(cx,cz);rr=int(R*2)+8;I,J=np.mgrid[i-rr:i+rr+1,j-rr:j+rr+1]
            if I.min()<0 or J.min()<0 or I.max()>=W or J.max()>=Hh:continue
            px,pz=(I+i0)/2-cx,(J+j0)/2-cz;u=px*math.cos(a)-pz*math.sin(a);v_=px*math.sin(a)+pz*math.cos(a);mg=MG.get(n,.5);ins=(abs(u)<w/2+min(mg,2.8 if n==23 else 1.8))&(abs(v_)<d/2+mg)
            if (n==23 and min(math.hypot(cx-HS[m_][0],cz-HS[m_][2]) for m_ in HS)<11.5) or occs[I,J][ins].any() or np.isnan(g[I,J][ins]).any() or dl[I,J][ins].min()<.5 or old[I,J][ins].any() or min(math.hypot(cx-q[0],cz-q[1]) for q in ST.values())<R+1.2:continue
            G_=g[I,J][ins];c=r*.3+np.ptp(G_)*2.4
            if best is None or c<best[0]:best=(c,cx,cz,np.ptp(G_),G_.max(),G_.min(),r,I[ins],J[ins])
    if best is None:print('no room for shed of',n,np.round(s[:2]));continue
    occs[best[7],best[8]]=True;SH.append(dict(n=int(n),x=best[1],z=best[2],w=w,d=d,a=a,top=float(best[4]),low=float(best[5]),moved=float(best[6])))
solid|=occs;free&=~occs;clr=nd.distance_transform_edt(~solid)*.5;cost=1+np.clip(1.0-clr,0,None)*6+np.clip(sl-.18,0,None)*9
print('fall of ground: median',np.median([s['top']-s['low'] for s in SH]));print(len(SH),'sheds, moved more than 1 m:',sum(s['moved']>1 for s in SH),'worst fall of ground under one',max(s['top']-s['low'] for s in SH),'houses without',[n for n in HS if n not in {s['n'] for s in SH}])
PT=[]
for n in sorted(HS):
    p=path(ST[n],target)
    if p is None:print('no way from',n,HS[n][4]);continue
    L=np.hypot(*np.diff(p,axis=0).T).sum();PT.append(dict(n=n,kind='door',p=p.tolist(),len=L))
    for q in p:target[C(*q)]=True
for s in SH:
    n=s['n'];f=min([(s['x']+math.sin(s['a']+k*math.pi)*(s['d']/2+.9),s['z']+math.cos(s['a']+k*math.pi)*(s['d']/2+.9),k) for k in(0,1)],key=lambda q:math.hypot(q[0]-HS[n][0],q[1]-HS[n][2])+(0 if free[C(q[0],q[1])] else 50)+5*max(0,s['top']-g[C(q[0],q[1])]-.5));s['door']=f[2];s['dx'],s['dz']=f[:2]
    go=np.zeros_like(target);e=C(*ST[n])
    for a in range(-2,3):
        for c in range(-2,3):go[e[0]+a,e[1]+c]=True
    go|=target;p=path(f[:2],go)
    if p is None:print('shed of',n,'cannot be reached');continue
    PT.append(dict(n=n,kind='shed',p=p.tolist(),len=float(np.hypot(*np.diff(p,axis=0).T).sum())))
for k in('door','shed'):L=sorted((round(p['len']),p['n']) for p in PT if p['kind']==k);print(k,len(L),'paths, metres: median',L[len(L)//2],'longest',L[-8:])
json.dump(dict(paths=PT,sheds=SH,hf=HF),open('routes.json','w'))
im=np.zeros((W,Hh,3),'u1')+np.array([112,74,116],'u1');im[np.isnan(g)]=[70,45,75];im[dl<0]=[214,180,160];im[old]=[190,140,130];im[solid]=[60,40,60];im[occs&~bl]=[240,200,60];I=Image.fromarray(im.transpose(1,0,2));D=ImageDraw.Draw(I)
for p in PT:D.line([((x*2-i0),(z*2-j0)) for x,z in p['p']],fill=(255,240,220) if p['kind']=='door' else (120,220,220),width=2)
I=I.transpose(Image.FLIP_TOP_BOTTOM);I.save('map.png');print(I.size)
