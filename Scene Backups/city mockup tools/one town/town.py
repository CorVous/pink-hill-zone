exec(open('base.py').read())
import heapq
SIZE={int(l.split()[1]):json.loads(l[l.index('['):]) for l in open('audit.txt')}
import os
KEEP=set(map(int,open('../roofs/keep.txt').read().split()));miss=[n for n in KEEP if not os.path.exists(f'../roofs/final/{n}.json')];print('old size used for',miss)
for n in KEEP-set(miss):SIZE[n]=json.load(open(f'../roofs/final/{n}.json'))['dim']
L0=P['lots'];Q={q:[l['n'] for l in L0 if l['q']==q and l['n'] in KEEP] for q in range(8)}
def lcp(a,b,wl=9,step=4):
    xs=np.arange(-580,581,step);n=len(xs);sl=nd.map_coordinates(nd.gaussian_filter(h,5),[ (np.repeat(xs,n)+600),(np.tile(xs,n)+600)],order=1).reshape(n,n)
    tr=GT.query(np.c_[np.tile(xs,n),np.repeat(xs,n)])[0].reshape(n,n);ins=nd.map_coordinates(IN,[(np.repeat(xs,n)+600),(np.tile(xs,n)+600)],order=1).reshape(n,n)
    s=(int(round((a[1]+580)/step)),int(round((a[0]+580)/step)));e=(int(round((b[1]+580)/step)),int(round((b[0]+580)/step)))
    D={s:0};pr={};pq=[(0,s)]
    while pq:
        d,c=heapq.heappop(pq)
        if c==e:break
        if d>D[c]:continue
        for i in range(-2,3):
            for j in range(-2,3):
                if math.gcd(i,j)!=1:continue
                q=(c[0]+i,c[1]+j)
                if not(0<=q[0]<n and 0<=q[1]<n) or ins[q]<14:continue
                r=math.hypot(i,j)*step;g=abs(sl[q]-sl[c])/r;k=d+r*(1+wl*(g/.2)**2+(2.5 if tr[q]<4 else 0))
                if k<D.get(q,1e9):D[q]=k;pr[q]=c;heapq.heappush(pq,(k,q))
    p=[e]
    while p[-1]!=s:p.append(pr[p[-1]])
    p=np.array([(xs[j],xs[i]) for i,j in p[::-1]],float);return dense(nd.gaussian_filter1d(dense(p,2),6,axis=0,mode='nearest'),2)
def dense(p,s=2):
    p=np.array(p,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.arange(0,d[-1],s);return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def via(*pts):return np.vstack([lcp(a,b) for a,b in zip(pts,pts[1:])])
MARKET=(122,-212);SP=(282,-366);TOP=(20,-112);HALL=(60,62)
main=via(TOP,(70,-160),MARKET,(146,-258),(196,-300),SP,(332,-385))
lanes=dict(main=(main,5.5),rope=(via(HALL,(112,-40),(131,-120),MARKET),4.5),
 pile=(via(MARKET,(60,-262),(96,-318),(150,-325),(196,-300)),3.5),
 knot=(via((70,-160),(128,-150),(178,-190),(172,-246),(146,-258)),3.5),
 spin=(via((232,-330),(250,-300),(305,-318),(318,-352),SP),3.5))
ROADS=[(dense(t['p']),2.2) for t in NET]
lanes['sel']=(dense([p for t in NET if t['name']=='Loom Road, south-east' for p in t['p']]),2.6)
lanes['dye']=(dense([p for t in NET if t['name']=='Loom Road, south' for p in t['p']])[:150],2.6)
lanes['cloud']=(dense([p for t in NET if t['name']=='Loom Road, north-east' for p in t['p']])[:110],2.6)
lanes['cloud2']=(dense([p for t in NET if t['name']=='Loom Road, middle link' for p in t['p']])[:90],2.4)
TR=[(cKDTree(p),w/2) for p,w in lanes.values()]+[(cKDTree(p),w/2) for p,w in ROADS]
FIX=[(516,73,30),(332,-397,30),(-168,-439,32),(28,84,24)]
def rect(x,z,w,d,t,g=0):
    u=np.array([math.cos(t),math.sin(t)]);v=np.array([-u[1],u[0]]);a,b=np.linspace(-.5,.5,5),np.linspace(-.5,.5,5)
    return np.array([np.array([x,z])+u*i*(w+g)+v*j*(d+g) for i in a for j in b])
def overlap(A,B):
    (x,z,w,d,t),(X_,Z_,W,D_,T)=A,B
    if math.hypot(x-X_,z-Z_)>(math.hypot(w,d)+math.hypot(W,D_))/2:return False
    for a in (t,t+math.pi/2,T,T+math.pi/2):
        n=np.array([math.cos(a),math.sin(a)]);r=lambda w,d,t:(abs(w*math.cos(t-a))+abs(d*math.sin(t-a)))/2
        if abs((np.array([X_-x,Z_-z]))@n)>r(w,d,t)+r(W,D_,T):return False
    return True
put=[];boxes=[]
SQ=[]
def ok(b,gap,tree=2.2,slope=.3,road=1.2):
    x,z,w,d,t=b;p=rect(*b)
    if island.sd(p).min()<6:return False
    if at(S,p).mean()>slope:return False
    if GT.query(p)[0].min()<tree:return False
    if any(T.query(p)[0].min()<r+road for T,r in TR):return False
    if any(math.hypot(x-a,z-c)<k+max(w,d)/2 for a,c,k in FIX):return False
    if any(math.hypot(x-a,z-c)<k+min(w,d)/2-.5 for a,c,k in SQ):return False
    return not any(overlap((x,z,w+gap,d+gap,t),o) for o in boxes)
def along(names,lane,f0,f1,gap=3.2,setb=2.,q=None,**k):
    """walk one lane, dropping houses on whichever side fits next"""
    p,wd=lanes[lane];i0,i1=int(f0*(len(p)-1)),int(f1*(len(p)-1));todo=list(names);left=[]
    for n in todo:
        w,d,_=SIZE[n];best=None
        for i in range(i0,i1):
            g=p[min(i+2,len(p)-1)]-p[max(i-2,0)];g/=np.hypot(*g);nn=np.array([-g[1],g[0]])
            for sd in (-1,1):
                c=p[i]+nn*sd*(wd/2+setb+d/2);a=math.atan2(-nn[1]*sd,-nn[0]*sd);b=(*c,w,d,a+math.pi/2)
                if ok(b,gap,**k):best=(b,a);break
            if best:break
        if best:boxes.append(best[0]);put.append(dict(n=n,x=best[0][0],z=best[0][1],face=best[1],q=q))
        else:left.append(n)
    return left
def ring(names,c,r,q,gap=2.5,a0=0,**k):
    left=[]
    for n in names:
        w,d,_=SIZE[n];hit=None
        for e in (0,2,4,6):
            for a in np.linspace(a0,a0+2*math.pi,72)[:-1]:
                R=r+d/2+e;x,z=c[0]+R*math.cos(a),c[1]+R*math.sin(a);b=(x,z,w,d,a+math.pi/2)
                if ok(b,gap,**k):hit=b;break
            if hit:break
        if hit:boxes.append(hit);put.append(dict(n=n,x=hit[0],z=hit[1],face=a+math.pi,q=q))
        else:left.append(n)
    return left
rimset={74,75,78,80,82,85,87,90,92,93,94,96,95}
for l in L0:
    if l.get('rim') and l['n'] in KEEP:
        w,d,_=SIZE[l['n']];boxes.append((l['x'],l['z'],w,d,l['face']+math.pi/2));put.append(dict(n=l['n'],x=l['x'],z=l['z'],face=l['face'],q=l['q'],rim=1))
rim={m['n'] for m in put};print('rim kept',sorted(rim))
SQ+= [(*MARKET,15),(*SP,12),(80,-166,9)]
R=lambda q:[n for n in Q[q] if n not in rim]
big=lambda a:sorted(a,key=lambda n:-SIZE[n][0]*SIZE[n][1])
left=[]
k=big(R(3));left+=ring(k[:7],MARKET,15,3);left+=along(k[7:],'knot',.15,1,q=3)
s=big(R(5));left+=ring(s[:5],SP,12,5);left+=along(s[5:],'main',.80,1,q=5) and [] 
done=lambda:{m['n'] for m in put}
left+=along([n for n in s if n not in done()],'spin',0,1,q=5)
left+=along(R(0),'main',.02,.62,q=0)
left+=along(R(1),'rope',.18,1,q=1)
left+=along(R(2),'pile',.04,1,q=2,slope=.38)
left+=along(R(4),'dye',0,1,q=4)
left+=along(R(6),'sel',.06,.6,q=6)
left+=along(R(7),'cloud2',0,1,q=7);left+=along([n for n in R(7) if n not in done()],'cloud',0,1,q=7)
left=[n for n in sorted(KEEP) if n not in done()];print('left over',left)
for n in list(left):
    q=L0[n-1]['q'];ln={0:['main','knot'],1:['rope','knot'],2:['pile','main'],3:['knot','main'],4:['dye'],5:['spin','main'],6:['sel'],7:['cloud2','cloud','sel']}[q]
    for a,t in [(a,t) for t in (2.2,1) for a in ln+(['main','pile','rope'] if t>2 and q in (0,1,2,3,5) else [])]:
        if not along([n],a,0,1,gap=2,setb=1.5,q=q,tree=t,slope=.4):left.remove(n);print('fallback',n,a,t);break
print('still left',left)
sheds=[]
rng=np.random.default_rng(3)
for m in put:
    if m.get('rim'):continue
    w,d,_=SIZE[m['n']];b=np.array([math.cos(m['face']),math.sin(m['face'])])
    for s_ in (0,1,-1):
        v=np.array([-b[1],b[0]]);c=np.array([m['x'],m['z']])-b*(d/2+3.8)+v*s_*w*.35;bx=(*c,float(rng.uniform(3.5,5.5)),float(rng.uniform(2.6,3.6)),m['face']+math.pi/2)
        if ok(bx,.8):boxes.append(bx);sheds.append(bx);break
XY=np.array([[m['x'],m['z']] for m in put]);nn=cKDTree(XY).query(XY,2)[0][:,1]
town=[m for m in put if m['q'] in (0,1,2,3,5)]
A=np.vstack([XY,np.array([s[:2] for s in sheds])]);TA=cKDTree(A);st={}
for k,(p,w) in lanes.items():
    g=np.gradient(p,axis=0);b=0
    for c,t in zip(p,g):
        i=TA.query_ball_point(c,16);b+=len({np.sign(t[0]*(A[j]-c)[1]-t[1]*(A[j]-c)[0]) for j in i})==2
    st[k]=round(b/len(p),2)
new=sum(np.hypot(*np.diff(lanes[k][0],axis=0).T).sum() for k in ('main','rope','pile','knot','spin'))
grad=lambda p:np.abs(np.diff(at(h,p[::2])))/4
t2=sum(GT.query(rect(m['x'],m['z'],*SIZE[m['n']][:2],m['face']+math.pi/2))[0].min()<2 for m in put)
tl=len(set(sum([GT.query_ball_point(c,w/2+1) for p,w in [lanes[k] for k in('main','rope','pile','knot','spin')] for c in p],[])))
from scipy.spatial import ConvexHull
tw=np.array([[m['x'],m['z']] for m in town]);print('tree touch',[m['n'] for m in put if GT.query(rect(m['x'],m['z'],*SIZE[m['n']][:2],m['face']+math.pi/2))[0].min()<2]);print('households',len(put),'sheds',len(sheds),'nn',np.percentile(nn,[0,25,50,75]).round(1),'both sides',st,'new lanes m',round(new),'main m',round(len(main)*2),'main grade p95',np.percentile(grad(main),95).round(3),'max slope',max(float(at(S,[m['x'],m['z']])[0]) for m in put if not m.get('rim')),'houses near tree',t2,'lane trees',tl)
print('town hull ha',ConvexHull(tw).volume/1e4,'town houses',len(town),'30m of square',[sum(math.hypot(m['x']-a,m['z']-b)<32 for m in put) for a,b,_ in SQ])
json.dump(dict(put=put,sheds=sheds,lanes={k:dict(p=p.tolist(),w=w) for k,(p,w) in lanes.items()},sq=SQ),open('town.json','w'),default=float)
