# Walk-in kit for Thrum: walls with real openings on any plan, level floors, climbable stairs, rug roofs, furniture. Throwaway.
# Metres. Blender axes, the house's ground floor is z 0, the street is -y. Angles: 0 = street side, 90 = +x.
import sys,os
from mathutils import Matrix
R_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[R_,os.path.join(R_,'..','roofs')]
from wbase import *
from parts import polar
UP=V((0,0,1));up=lambda c:UP
PL=('a27554','b5845c','93684a','ad7f63','a06f58')
TURN={n:0 for n in (13,16,21,22,34,36,49,52,56,60,70,73,81)};TURN[18]=0
IN,OUT_=REED('c9a878'),SPLIT('b98a60')
def ground(n):
    g=np.fromfile(R_+f'/g/{n}.bin','<f4').reshape(61,61).astype(float);bad=g<-90
    if bad.any():g[bad]=np.nan
    return g
class K(W):
    def __init__(s,l,n):
        super().__init__(l,n);s.hn=n;s.g=ground(n);s.F=0.;s.want=[];s.start=None;s.inn=(REED('c9a878'),WICK('d9b098'),REED('c4b49a'),WICK('c9a070'),REED('d0a07c'),SPLIT('c8a888'),WICK('cfb9a4'),REED('b9a06a'))[(n*5+n//8)%8];s.rr=random.Random(n*31+7);s.feet=[]
    class _T:
        def __init__(f,s,M):f.s,f.M=s,M
        def __enter__(f):s=f.s;f.n=(len(s.I),len(s.col),len(s.lights),len(s.want))
        def __exit__(f,*e):
            s,M=f.s,f.M;a,b,c,d=f.n
            for i in range(a,len(s.I)):m,p,*r=s.I[i];s.I[i]=(m,[M@q for q in p],*r)
            for i in range(b,len(s.col)):s.col[i]=[M@q for q in s.col[i]]
            for i in range(c,len(s.lights)):s.lights[i]=(M@s.lights[i][0],s.lights[i][1])
            for i in range(d,len(s.want)):n,x,y,z=s.want[i];s.want[i]=(n,*(M@V((x,y,z))))
    def at_z(s,z):return s._T(s,Matrix.Translation((0,0,z)))
    def put(s,x,y,rot=0,z=0.):
        """everything built inside this block is placed at x,y,z and turned: rigid, so it stays straight"""
        return s._T(s,Matrix.Translation((x,y,z))@Matrix.Rotation(rad(rot),4,'Z'))
    # ---------- the ground
    def G(s,x,y,miss=-30.):
        a=min(max((x+15)*2,0),59.99);b=min(max((y+15)*2,0),59.99);i,j=int(a),int(b);u,v=a-i,b-j;q=s.g[j:j+2,i:i+2]
        if np.isnan(q).any():return miss
        return float((q[0,0]*(1-u)+q[0,1]*u)*(1-v)+(q[1,0]*(1-u)+q[1,1]*u)*v)-s.F
    def level(s,spots,lift=.05,at_least=None):
        """set the floor just above the highest ground under these circles (x,y,r)"""
        s.F=0.;m=-99.
        for x,y,r in spots:
            for k in (0,.5,1.):
                for a in range(0,360,30):m=max(m,s.G(*polar(x,y,r*k,a),-99.))
        s.F=m+lift if at_least is None else max(m+lift,at_least);return s.F
    # ---------- walls
    def wall(s,path,h,ops=(),closed=False,inner=IN,outer=OUT_,th=.14,z0=0.,k=None,c=None,nz=1,rugarc=None,skirt=0.,solid=True):
        """path: plan points, inside on the left going along it when open (closed paths run counter-clockwise from above).
        h: height or f(x,y). ops: (u, 'door', w, h[, cloth colour or None]) or (u, 'win', z, r). k(v): how the plan shrinks with height about c"""
        if inner is IN:inner=s.inn
        p=[V((a[0],a[1],0)) for a in path];n=len(p);seg=[(p[i],p[(i+1)%n]) for i in range(n if closed else n-1)]
        L=[0.]
        for a,b in seg:L.append(L[-1]+(b-a).length)
        nr=[V(((b-a).y,-(b-a).x,0)).normalized() for a,b in seg];mt=[]
        for i in range(n+(1 if closed else 0)):
            a=nr[i-1] if (i>0 or closed) else nr[0];b=nr[i%len(nr)] if (i<len(nr) or closed) else nr[-1];m=(a+b);mt.append(m/max(m.length_squared/2,.35) if m.length>1e-6 else a)
        Q=[a for a,_ in seg]+[seg[-1][1]];cc=V((c[0],c[1],0)) if c else None
        def P(off):
            def f(u,v):
                i=0
                while i<len(seg)-1 and u>L[i+1]+1e-9:i+=1
                t=(u-L[i])/max(L[i+1]-L[i],1e-9);q=Q[i].lerp(Q[i+1],t)
                if k:q=cc+(q-cc)*k(v)
                return q+mt[i].lerp(mt[i+1],t)*off+V((0,0,z0+v))
            return f
        I,O=P(0),P(th);hh=h if callable(h) else (lambda x,y:h);H=lambda u:hh(*I(u,0).xy)
        near=lambda c_:min(range(len(seg)),key=lambda i:(((seg[i][0]+seg[i][1])/2-V((c_.x,c_.y,0))).length_squared))
        def nm(sg):
            if cc is not None:return lambda q:(V((q.x,q.y,0))-cc)*sg
            return lambda q:nr[near(q)]*sg
        ops=sorted(ops,key=lambda o:o[0]);cells=[];u=0.
        for o in ops:
            w=o[2] if o[1]=='door' else o[3]*2+.3;a,b=o[0]-w/2,o[0]+w/2
            if o[1]=='win':a,b=max(a,u),min(b,L[-1])
            assert a>=u-1e-6 and b<=L[-1]+1e-6,(s.h['n'],'openings collide',o,u,L[-1]);cells.append((u,a,None));cells.append((a,b,o));u=b
        cells.append((u,L[-1],None));vs=lambda a,b,m:[a+(b-a)*i/m for i in range(m+1)];nz=s.q(nz,max(1,nz//2),1)
        def us(a,b,m):return sorted(set([round(x,5) for x in vs(a,b,m)]+[round(x,5) for x in L+pk if a+1e-4<x<b-1e-4]))
        pk=[]
        if callable(h) and not k:
            for a,b in zip(L,L[1:]):
                f=[a+(b-a)*i/64 for i in range(65)];t=[H(x) for x in f];t[0],t[-1]=H(a+1e-4),H(b-1e-4);j=max(range(65),key=lambda i:t[i]-(t[0]+(t[-1]-t[0])*i/64))
                if t[j]-(t[0]+(t[-1]-t[0])*j/64)>.04:
                    lo,hi=f[max(0,j-1)],f[min(64,j+1)]
                    for _ in range(30):
                        m1,m2=lo+(hi-lo)/3,hi-(hi-lo)/3
                        if H(m1)<H(m2):lo=m1
                        else:hi=m2
                    pk.append((lo+hi)/2)
        H0=H
        for off,F,sg,mm in ((0,I,-1,inner),(th,O,1,outer)):
            hint=nm(sg);H=(lambda u:H0(u)-.09) if sg>0 and callable(h) else H0
            def g(U,lo,hi,nz):
                if max(hi(x)-lo(x) for x in U)<1e-3:return
                uv=[(x,lo(x)+(hi(x)-lo(x))*j/nz) for j in range(nz+1) for x in U];w=len(U);s.hint=hint
                ex=None
                if rugarc and sg>0:ex=[rugarc(F(*q)) for q in uv]
                s.poly([F(*q) for q in uv],[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nz) for i in range(w-1)],mm,uv,bool(k) or len(U)>3,extra=ex);s.hint=None
            Kc=lambda v:(lambda x:v);bot=-skirt if sg>0 else 0
            for a,b,o in cells:
                if b-a<1e-4:continue
                if o is None or (s.l==2 and o[1]=='win'):e=.05 if k and s.l<2 else 0;g(us(max(0,a-(e if a>.01 else 0)),min(L[-1],b+(e if b<L[-1]-.01 else 0)),1),Kc(bot),H,nz);continue
                if o[1]=='win':
                    z,r=o[2],o[3];U=us(a,b,1);g(U,Kc(bot),Kc(z-r-.12),1);top=min(z+r+.14,min(H(x) for x in U)-.01);holepatch(s,F,(a,b,z-r-.12,top),(o[0],z),r,mm,hint,s.q(16,10,8),extra_u=[x for x in L if a+1e-4<x<b-1e-4]) if not(rugarc and sg>0) else s.rughole(F,(a,b,z-r-.12,top),(o[0],z),r,rugarc,hint);g(U,Kc(top),H,max(1,nz-1))
                else:
                    dh=o[3];ar=lambda x,a=a,b=b,dh=dh:dh*.72+dh*.28*math.sqrt(max(1-((x-(a+b)/2)/((b-a)/2))**2,0));g(sorted(set(us(a,b,s.q(10,6,4)))),ar,lambda x:max(H(x),ar(x)+.01),max(1,nz-1))
                    if bot<0:g(us(a,b,1),Kc(bot),Kc(0.),1)
        H=H0
        for o in ops:
            if o[1]=='win':
                if s.l<2:window(s,I,O,(o[0],o[2]),o[3])
            else:s.doorway(I,O,o)
        if s.l==0 and solid:
            for a,b,o in cells:
                if b-a<1e-4:continue
                U=us(a,b,1);z=o[3]*.96 if o and o[1]=='door' else 0.
                for x,y in zip(U,U[1:]):
                    m=max(1,min(nz,3))
                    for F,e in ((I,-skirt*0),(O,-skirt)):
                        ks=[z+(max(H(x),z+.02)-z)*j/m for j in range(m+1)]
                        if not z:ks[0]=e
                        for v,w in zip(ks,ks[1:]):s.cq(F(x,v),F(y,v),F(y,w),F(x,w))
                if z:
                    for x in (a,b):s.cq(I(x,0),O(x,0),O(x,z),I(x,z))
                    s.cq(I(a,z),I(b,z),O(b,z),O(a,z))
        return I,O,L[-1]
    def rughole(s,F,rect,c,r,arc,hint):
        n0=len(s.I);holepatch(s,F,rect,c,r,('rug',),hint,s.q(16,10,8))
        for i in range(n0,len(s.I)):m,p,f,u,sm,_=s.I[i];s.I[i]=(m,p,f,u,sm,[arc(q) for q in p])
    def doorway(s,I,O,o):
        u,_,w,h=o[:4];cl=o[4] if len(o)>4 else None;a,b=u-w/2,u+w/2;tl=rad(s.rr.choice((-1,1))*s.rr.uniform(.8,1.9));nk=s.q(10,8,6)
        ed=[(a,0),(a,h*.36)]+[(u-w/2*cos(pi*k/nk),h*.72+h*.28*sin(pi*k/nk)) for k in range(nk+1)]+[(b,h*.36),(b,0)]
        c=(I(u,1.1)+O(u,1.1))/2;s.hint=lambda q:c-q;s.grid([[I(*q) for q in ed],[O(*q) for q in ed]],PLANK('8a6248'),smooth=False);s.hint=None
        d=(O(u,1)-I(u,1));d.z=0;d.normalize();ro=lambda x,z:(u+(x-u)*1.08+z*sin(tl)*.6,z*1.02)
        for F,sg in ((O,1),) if s.l==2 else ((O,1),(I,-1)):s.tube([F(*ro(*q))+d*.03*sg for q in ed],[.12,.095,.09,.095,.12] if sg>0 else .065,ROOT('7c5040'),8,False,wobble=.18,caps=False)
        if s.l<2 and cl:
            sd=s.rr.choice((-1,1));x0=a+.03 if sd>0 else b-.03;m=s.q(8,4);rows=[]
            for j in range(m+1):
                v=j/m;z=h*.8-v*h*.72;ww=.3*(1-.62*math.exp(-((v-.55)/.16)**2));rows.append([I(x0+sd*ww*i/m,z)-d*(.1+.035*cos(i*8/m*1.9+v)) for i in range(m+1)])
            s.two=True;s.grid(rows,CLOTH(cl));s.two=False;s.tube([I(a-.1,h*.82)-d*.13,I(b+.1,h*.83)-d*.13],.026,BARK(),6,False)
    # ---------- floors
    def boards(s,poly,z=0.,rot=0.,w=.3,und=True,col=None,holes=()):
        """level planks filling a convex plan"""
        c,si=cos(rad(rot)),sin(rad(rot));T=lambda p:(p[0]*c+p[1]*si,-p[0]*si+p[1]*c);B_=lambda x,y:(x*c-y*si,x*si+y*c,z);q=[T(p) for p in poly];w*=s.q(1,2,5);x0,x1=min(p[0] for p in q),max(p[0] for p in q);n=max(1,round((x1-x0)/w));w=(x1-x0)/n
        def span(x):
            ys=[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(q,q[1:]+q[:1]) if abs(a[0]-b[0])>1e-7 and min(a[0],b[0])-1e-7<=x<=max(a[0],b[0])+1e-7];return (min(ys),max(ys)) if ys else (0,0)
        for i in range(n):
            a,b=x0+i*w+.006,x0+(i+1)*w-.006;xs=[a]+[p[0] for p in sorted(q) if a+1e-4<p[0]<b-1e-4]*(1 if s.l==0 else 0)+[b];xs=sorted(set(xs));S_=[span(x) for x in xs];o=s.r.random();m=col or PLANK(PL[(i*3+i//4)%5])
            pts=[(x,y) for x,(lo,hi) in zip(xs,S_) for y in (lo,hi)]
            s.hint=up;s.poly([B_(*p) for p in pts],[(2*j,2*j+2,2*j+3,2*j+1) for j in range(len(xs)-1)],m,[(p[0]-a+o,p[1]+o) for p in pts])
        s.lv(z)
        if und and s.l<2:s.hint=up;s.poly([(p[0],p[1],z-.03) for p in poly],[list(range(len(poly)))],PLANK('3d2a24'))
        s.hint=None
        if s.l==0:s.fan(poly,z)
    def fan(s,poly,z):
        p=[V((a[0],a[1],z)) for a in poly];n=len(p)
        for i in range(1,n-1,2):s.cq(p[0],p[i],p[min(i+1,n-1)],p[min(i+2,n-1)])
    def pad(s,poly,z=0.,rot=None,skirt=True,posts=True,col='6e4c3c',skip=()):
        """a level floor on the slope: boards, a woven skirt down into the rug, and posts where it stands high"""
        s.boards(poly,z,s.rr.uniform(-6,6) if rot is None else rot);n=len(poly);c=V((sum(p[0] for p in poly)/n,sum(p[1] for p in poly)/n,0))
        E=[V((p[0],p[1],0)) for p in poly];E.append(E[0]);R=[]
        for i,(a,b) in enumerate(zip(E,E[1:])):
            if i in skip:continue
            m=max(1,round((b-a).length/s.q(.6,1.2,3)));Q=[a.lerp(b,j/m) for j in range(m+1)];o=V(((b-a).y,-(b-a).x,0)).normalized()
            D=lambda p:min(s.G(p.x,p.y,z-.8)-.25,z-.12) if skirt else z-.16
            s.hint=lambda q,o=o:o;s.grid([[V((p.x,p.y,z-.0+t*(D(p)-z))) for p in Q] for t in (0,1)],SPLIT(col),smooth=False);s.hint=None
            if s.l==0:
                for p,q in zip(Q,Q[1:]):s.cq(V((p.x,p.y,z)),V((q.x,q.y,z)),V((q.x,q.y,D(q))),V((p.x,p.y,D(p))))
            if s.l<2:s.tube([p+V((0,0,z-.06))+o*.02 for p in (a,b)],.06,ROOT(),6,False,caps=False)
        if posts and s.l<2:
            per=0
            for a,b in zip(E,E[1:]):
                per+=(b-a).length
                if per<1.5:continue
                per=0;h=s.G(b.x,b.y,z-2.)
                if h<z-.35:s.tube([(b.x+(b.x-c.x)*.01,b.y+(b.y-c.y)*.01,max(h,z-4)-.3),(b.x,b.y,z-.02)],.1,BARK(),7,False)
    def circ(s,x,y,R,n=None,sy=1):n=n or s.q(28,16,10);return [polar(x,y,R,-360*i/n+180,sy)[::1] for i in range(n)][::-1]
    def rect(s,x,y,w,d,rot=0):
        c,si=cos(rad(rot)),sin(rad(rot));return [(x+a*w/2*c-b*d/2*si,y+a*w/2*si+b*d/2*c) for a,b in ((-1,1),(-1,-1),(1,-1),(1,1))]
    def steps(s,x,y,a,w=1.2,z=0.,rail=True,maxn=26,rise=.185,run=.3,turn=True):
        """from a floor edge down to the ground in direction a. Returns the foot"""
        d=V((sin(rad(a)),-cos(rad(a)),0));sd=V((d.y,-d.x,0));o=V((x,y,z));k=0
        while k<maxn:
            q=o+d*(run*(k+.3));g=s.G(q.x,q.y,-99)
            if z-rise*(k+.6)<=g:break
            k+=1
        if turn and k>6 and s.hn in TURN:                                                                                # no room straight ahead: a landing, then down along the front
            w2=min(w,1.35);c=o+d*.8;best=None
            for t in (-1,1):
                A=a+90*t;d2=V((sin(rad(A)),-cos(rad(A)),0));o2=c+d2*(w/2+.12);kk=0
                while kk<maxn and z-rise*(kk+.6)>s.G(*((o2+d2*(run*(kk+.3))).xy),-99):kk+=1
                if TURN[s.hn]==t or (TURN[s.hn]==0 and (best is None or kk<best[0])):best=(kk,t,A,o2)
            kk,t,A,o2=best;L=[o+sd*j*(w/2+.12)+d*q for j,q in ((-1,-.05),(1,-.05),(1,1.56),(-1,1.56))];L=[(p.x,p.y) for p in L]
            if (L[1][0]-L[0][0])*(L[2][1]-L[1][1])-(L[1][1]-L[0][1])*(L[2][0]-L[1][0])<0:L=L[::-1]
            s.pad(L,z-.006);far=-1 if (V((sin(rad(A)),-cos(rad(A)),0))).dot(sd)>0 else 1
            q=lambda j,u:(lambda p:(p.x,p.y))(o+sd*j*(w/2+.06)+d*u);s.rails((q(far,.0),q(far,1.5)),(q(far,1.5),q(-far,1.5)),z=z)
            return s.steps(o2.x,o2.y,A,w2,z,rail,maxn,rise,run,turn=False)
        e=o+d*(run*k+.02);ge=s.G(e.x,e.y,z-rise*k);r=(z-ge)/max(k,1) if k else 0
        for i in range(1,k+1):
            if i==k and r*k-(z-ge)>=-1e-6 and k>1:break
            q=o+d*(run*(i-.5));s.box(q.x,q.y,z-r*i-.1,w-.05*(i%2),run+.05,.1,PLANK(PL[i%5]),a+.7*sin(i*3))
        if k and s.l<2:
            for t in (-1,1):s.tube([o+sd*t*(w/2-.1)-UP*.2,e+sd*t*(w/2-.1)+UP*(ge-z-.2)],.08,BARK(),6,False)
        if s.l==0:
            if k:s.cq(o-sd*w/2,o+sd*w/2,V((e.x,e.y,ge-.02))+sd*w/2,V((e.x,e.y,ge-.02))-sd*w/2)
        if rail and k>4:
            for t in (-1,1):s.rope_rail([o+sd*t*(w/2+.06),V((e.x,e.y,ge))+sd*t*(w/2+.06)])
        f=o+d*(run*k+1.2);s.feet.append((f.x,f.y));
        if s.start is None:s.start=(f.x,f.y)
        return k
    def rope_rail(s,pts,h=1.0,post=1.35,solid=True,cols=('d96a91','e7d2ad')):
        P_=[]
        for a,b in zip(pts,pts[1:]):
            a,b=V(a),V(b);k=max(1,round((b-a).length/post));P_+=[a.lerp(b,i/k) for i in range(k)]
            if s.l==0 and solid:s.cq(a,b,b+UP*1.05,a+UP*1.05)
        P_.append(V(pts[-1]))
        if s.l==2:return
        for i,p in enumerate(P_):s.tube([p-UP*.1,p+V((.03*sin(i*3),.02*cos(i*5),h+.08+.04*sin(i*2)))],.052,BARK(),6,False)
        for z,c,r in ((h-.03,cols[0],.032),(h*.55,cols[1],.024)):
            q=[a.lerp(b,u)+UP*(z-.05*sin(pi*u)) for a,b in zip(P_,P_[1:]) for u in s.q((0,.33,.66),(0,.5))];s.tube(q+[P_[-1]+UP*z],r,ROPE(c),5,False,caps=False)
    def flight(s,a,b,w=.95,rail=True,n=None):
        """straight stair from a up to b, with a ramp to walk on"""
        a,b=V(a),V(b);d=b-a;n=n or max(2,math.ceil(d.z/.2));h=V((d.x,d.y,0)).normalized();sd=V((h.y,-h.x,0));rn=V((d.x,d.y,0)).length/n;an=math.degrees(math.atan2(h.y,h.x))
        for i in range(n):q=a.lerp(b,(i+.5)/n);s.box(q.x,q.y,a.z+d.z*(i+1)/n-.08,max(.26,rn+.03),w,.08,PLANK(PL[i%5]),an)
        if s.l<2:
            for t in (-1,1):s.tube([a+sd*t*w/2-UP*.05,b+sd*t*w/2-UP*.12],.06,BARK(),6,False)
        if s.l==0:s.cq(a-sd*w/2,a+sd*w/2,b+sd*w/2,b-sd*w/2)
        if rail:
            for t in (-1,1) if rail is True else (rail,):s.rope_rail([a+sd*t*w/2,b+sd*t*w/2],.92,1.6)
    # ---------- round rooms and towers
    def ring(s,x,y,R,sy=1,n=None,seam=180):n=n or s.q(32,20,12);t=rad(seam);return [(x+R*sin(t+2*pi*i/n),y-R*sy*cos(t+2*pi*i/n)) for i in range(n)]
    def rnd(s,x,y,R,h,doors=(),wins=(),z=0.,sy=1,inner=IN,outer=OUT_,k=None,nz=1,th=.14,floor=True,pad=True,skirt=0.,rugarc=None,n=None,seam=None):
        """round room. doors (angle,w,h,cloth) wins (angle,z,r)"""
        hf=lambda w:math.degrees(math.asin(min(.95,w/2/(R*min(sy,1)))))+3
        sp=sorted((v[0]%360,hf(v[1] if d else v[2]*2+.3)) for d,v in [(1,v) for v in doors]+[(0,v) for v in wins]);fix=seam;seam=180
        if sp:
            g=[((sp[(i+1)%len(sp)][0]-sp[(i+1)%len(sp)][1])+(360 if i==len(sp)-1 else 0)-(a+w),a+w) for i,(a,w) in enumerate(sp)];m=max(g);seam=m[1]+m[0]/2
        if fix is not None:seam=fix
        P_=s.ring(x,y,R,sy,n,seam);N=len(P_);A_=[0.]
        for i in range(N):A_.append(A_[-1]+math.dist(P_[i],P_[(i+1)%N]))
        def U(a):f=((a-seam)%360)/360*N;i=min(int(f),N-1);return A_[i]+(A_[i+1]-A_[i])*(f-i)
        ops=[(U(d[0]),'door',d[1],d[2],d[3] if len(d)>3 else None) for d in doors]+[(U(a),'win',zz,r) for a,zz,r in wins]
        s.wall(P_,h,ops,True,inner,outer,th,z,k,(x,y),nz,rugarc,skirt)
        if floor:(s.pad if pad else s.boards)(s.circ(x,y,(R+th*.6)*(k(0) if k else 1),sy=sy),z)
        return P_
    def stair_round(s,x,y,R,z0,h,a0,turn=230,w=.78,rail=True):
        """a stair up the inside of a round wall, rising from angle a0 through turn degrees"""
        n=max(6,math.ceil(h/.2));rm=R-w/2-.02
        for i in range(n):
            a=a0+turn*(i+.5)/n;da=abs(turn)/n/2*1.06;z=z0+h*(i+1)/n;q=[(*polar(x,y,r,a+t),zz) for zz in (z-.09,z) for r,t in ((R-.02,-da),(R-.02,da),(R-w,da),(R-w,-da))];c=sum((V(p) for p in q),V())/8;s.hint=lambda e,c=c:e-c
            s.poly(q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],PLANK(PL[i%5]));s.hint=None
            if i%3==1 and s.l<2:s.tube([(*polar(x,y,R-w+.04,a),max(z0,z-1.1 if i>6 else z0)),(*polar(x,y,R-w+.04,a),z-.05)],.045,BARK(),5,False)
        if s.l==0:
            m=max(4,n)
            for i in range(m):
                A,B_=a0+turn*i/m,a0+turn*(i+1)/m;za,zb=z0+h*i/m,z0+h*(i+1)/m;s.cq((*polar(x,y,R,A),za),(*polar(x,y,R-w,A),za),(*polar(x,y,R-w,B_),zb),(*polar(x,y,R,B_),zb))
        if rail:q=max(10,int(abs(turn)/22));s.rope_rail([(*polar(x,y,R-w+.02,a0+turn*i/q),z0+h*i/q) for i in range(max(1,q//6),q+1)],.92,9)
        s.lv(z0+h)
    def band(s,x,y,w,d,z):
        if s.l<2:
            q=s.rect(x,y,w+.22,d+.22)
            for a,b in zip(q,q[1:]+q[:1]):s.tube([(*a,z-.09),(*b,z-.09)],.12,ROOT('7c5040'),s.q(7,5,4),False)
    def upper(s,x,y,R,z,a0,turn,w=.78,h=2.75,ceil='c98f4a',th=.12,rail=True,clear=2.12,band=True):
        """upper floor of a tower with the stair's opening cut out. a0, turn, h: the stair arriving here"""
        f0=max(0,(h-clear)/h);lo,hi=a0+turn*f0,a0+turn;n=s.q(40,24,12);open_=lambda a:any(min(lo,hi)+1e-6<a+k<max(lo,hi)-1e-6 for k in (-720,-360,0,360,720))
        A=sorted(set([round(360*i/n,3) for i in range(n)]+[round(v%360,3) for v in (lo,hi)]));A.append(A[0]+360)
        for zz,hint,m in ((z,UP,None),(z-th,-UP,CLOTH(ceil))):
            s.hint=lambda c,hint=hint:hint
            for i,(a,b) in enumerate(zip(A,A[1:])):
                r=R-w if open_((a+b)/2) else R+.06;q=[(*polar(x,y,rr_,t),zz) for rr_,t in ((.02,a),(.02,b),(r,b),(r,a))];s.poly(q,[(0,1,2,3)],m or PLANK(PL[(i*2+i//3)%5]),[(0,0),(.05,0),(r*rad(b-a),r),(0,r)])
                if s.l==0 and m is None:s.cq(*q)
                if s.l==0 and m is not None:s.cq(*q)
        if band and s.l<2:m_=s.q(26,15,9);s.tube([(*polar(x,y,R+.09,i*360/m_),z-.1) for i in range(m_+1)],.13,ROOT('7c5040'),s.q(8,6,4),False)
        c=V((x,y,z-th/2));s.hint=lambda q:q-c;k=s.q(14,8,4);ar=[polar(x,y,R-w,lo+(hi-lo)*i/k) for i in range(k+1)];s.grid([[(*p,z-th) for p in ar],[(*p,z) for p in ar]],BARK());s.hint=None
        for t in (lo,):s.box(*polar(x,y,R-w/2,t),z-th,w,.06,th,BARK(),t+90)
        if rail:
            s.rope_rail([(*polar(x,y,R-w-.03,lo+(hi-lo)*i/8),z) for i in range(0,8)],1.,1.1);s.rope_rail([(*polar(x,y,R-w,lo),z),(*polar(x,y,R-.05,lo),z)],1.,2)
    # ---------- box rooms, halls
    def room_(s,x,y,w,d,h,ops=(),rot=0,z=0.,inner=IN,outer=OUT_,th=.14,floor=True,pad=True,frame=True,k=None,nz=1,skirt=0.):
        """ops: (side 'f','r','b','l', offset, 'door',w,h,cloth) or (side, offset,'win',z,r). h may be f(x,y)"""
        c=s.rect(x,y,w,d,rot);E=dict(l=(0,d),f=(d,w),r=(d+w,d),b=(2*d+w,w));o=[(E[q[0]][0]+E[q[0]][1]/2+q[1],*q[2:]) for q in ops]
        r=s.wall(c,h,o,True,inner,outer,th,z,k,(x,y),nz,skirt=skirt)
        if floor:(s.pad if pad else s.boards)(s.rect(x,y,w+th*1.2,d+th*1.2,rot),z)
        if frame and s.l<2:
            hh=h if callable(h) else (lambda a,b:h)
            for i,(a,b) in enumerate(s.rect(x,y,w+th*1.6,d+th*1.6,rot)):
                kk=k(hh(*c[i])) if k else 1;s.tube([(a,b,z-.1),(x+(a-x)*kk,y+(b-y)*kk,z+hh(*c[i])+(-.1 if callable(h) else .05))],.12,BARK(),7,False)
        return c
    def hall(s,path,hw=1.5,wall=1.6,rise=1.4,wins=(),d0=(0,1.1,2.4,'e7d2ad'),d1=(0,1.1,2.4,'e7d2ad'),bays=('d9b98a','b8566e','d6a24a','7d5a96'),ribs=2.6,z=0.,inner=IN,outer=OUT_,endm=WICK('b98a60'),floor=True,cord='d96a91',doors=(),rug=True,ew=((),()),hem=0.):
        """a bent hall with a vault and a rug over it. path runs along the middle; wins/doors (side -1 left / 1 right of travel, metres along, ...).
        d0,d1: end doors (offset,w,h,cloth) or None for a blind end"""
        p=smooth([(*q,0) for q in path],6) if len(path)>2 else (lambda m:[V((*path[0],0)).lerp(V((*path[1],0)),i/m) for i in range(m+1)])(4 if math.dist(*path)<6 else 6)
        if s.l==2:p=p[::2]+([] if len(p)%2 else [p[-1]])
        n=len(p);T=[(p[min(i+1,n-1)]-p[max(i-1,0)]).normalized() for i in range(n)];S_=[V((t.y,-t.x,0)) for t in T];A=[0.]
        for a,b in zip(p,p[1:]):A.append(A[-1]+(b-a).length)
        Lm=A[-1]
        def fr(u):
            i=0
            while i<n-2 and u>A[i+1]:i+=1
            t=(u-A[i])/max(A[i+1]-A[i],1e-9);return p[i].lerp(p[i+1],t),T[i].lerp(T[i+1],t).normalized(),S_[i].lerp(S_[i+1],t).normalized()
        s.at=lambda u,a=0.,zz=0.:(lambda f:V(f[0]+f[2]*a+V((0,0,z+zz))))(fr(u));s.an=lambda u:math.degrees(math.atan2(fr(u)[1].y,fr(u)[1].x));s.Lm=Lm
        for sd in (-1,1):
            q=[p[i]+S_[i]*sd*hw for i in range(n)];W_=[w for w in wins if w[0]==sd];D_=[w for w in doors if w[0]==sd]
            if sd>0:q=q[::1]
            else:q=q[::-1]
            l=[0.]
            for a,b in zip(q,q[1:]):l.append(l[-1]+(b-a).length)
            def U(m):
                i=0
                while i<n-2 and m>A[i+1]:i+=1
                t=(m-A[i])/max(A[i+1]-A[i],1e-9);v=l[i]+(l[i+1]-l[i])*t if sd>0 else l[n-1-i]+(l[n-2-i]-l[n-1-i])*t;return v
            s.wall([a.xy for a in q],wall if not D_ else (lambda x,y:wall),[(U(w[1]),'win',w[2],w[3]) for w in W_]+[(U(w[1]),'door',w[2],w[3],w[4] if len(w)>4 else None) for w in D_],False,inner,outer,z0=z)
        nj=s.q(12,6,4);pr=[(-cos(pi*k/nj),sin(pi*k/nj)) for k in range(nj+1)];axis=lambda c:min(p,key=lambda q:(q.xy-c.xy).length)+V((0,0,z+wall*.8))
        sec=lambda i,off=0.,e=0.:[p[i]+S_[i]*a*(hw+off)+T[i]*e+V((0,0,z+wall+b*(rise+off))) for a,b in pr]
        nb=max(1,round(Lm/ribs));cut=sorted(set([0,n-1]+[min(range(n),key=lambda i:abs(A[i]-Lm*k/nb)) for k in range(nb+1)]))
        s.hint=lambda c:axis(c)-c
        for k,(a,b) in enumerate(zip(cut,cut[1:])):s.grid([sec(i) for i in range(a,b+1)],CLOTH(bays[k%len(bays)]))
        s.hint=None
        if s.l<2:
            for k,i in enumerate(cut):
                e=.12 if i==0 else -.12 if i==n-1 else 0;q=[p[i]+S_[i]*-1*(hw-.04)+T[i]*e+V((0,0,z+v)) for v in (0,wall*.5)]+[v for v in sec(i,-.045,e)]+[p[i]+S_[i]*(hw-.04)+T[i]*e+V((0,0,z+v)) for v in (wall*.5,0)];s.bound(q,.08,('wpg','gbw','pwg')[k%3],1.5,n=8,d0=.4+.2*k%1,bend=False)
            for sd in (-1,1):s.tube([p[i]+S_[i]*sd*(hw-.03)+V((0,0,z+wall+.02)) for i in range(n)],.045,ROPE('d6a032'),6,False,caps=False)
        if s.l==0:
            for i in range(0,n-1):
                a,b=sec(i),sec(i+1)
                for j in range(0,nj,3):s.cq(a[j],b[j],b[j+3],a[j+3])
                a,b=sec(i,.3),sec(i+1,.3)
                for j in range(0,nj,4):s.cq(a[j],b[j],b[j+4],a[j+4])
        for e,dd in ((0,d0),(1,d1)):
            i=0 if e==0 else n-1;o=p[i];sd=S_[i]*(-1 if e==0 else 1);t=T[i]*(-1 if e==0 else 1);m=s.q(14,10,8);R=hw+.1
            a,b=o-sd*R,o+sd*R;hf=lambda x,y,o=o:wall+rise/hw*math.sqrt(max(R*R-(V((x,y,0))-o).length_squared,0))
            if dd!=0:
                o_=[(R+dd[0],'door',*dd[1:])] if dd else []
                for w in ew[e]:o_.append((R+w[0],'win',w[1],w[2]))
                s.wall([a.lerp(b,k/m).xy for k in range(m+1)],hf,o_,False,inner,endm,z0=z)
        if floor:
            for i in range(n-1):
                q=[p[i]+S_[i]*-(hw+.1),p[i]+S_[i]*(hw+.1),p[i+1]+S_[i+1]*(hw+.1),p[i+1]+S_[i+1]*-(hw+.1)];s.pad([(v.x,v.y) for v in q][::-1][::-1],z,math.degrees(math.atan2(T[i].y,T[i].x)),skip=((1,3)[0],) if False else (()),posts=i%2==0) if floor is True else s.boards([v.xy for v in q],z,s.an(A[i]))
        if rug:s.rugvault(p,T,S_,A,hw,wall,rise,z,cord,hem)
        return fr,Lm
    def rugvault(s,p,T,S_,A,hw,wall,rise,z,cord,hem=0.):
        n=len(p);nj=s.q(18,10,6);o0=.24;rows=[];ex=[];prof=[(-1,wall-.14-hem,-1,0)]+[(-cos(a),wall+rise*sin(a),-cos(a),sin(a)) for a in [pi*k/(nj-2) for k in range(nj-1)]]+[(1,wall-.14-hem,1,0)];arc=[0.];ph=s.rr.uniform(0,6)
        for a,b in zip(prof,prof[1:]):arc.append(arc[-1]+math.hypot((a[0]-b[0])*(hw+o0),a[1]-b[1]))
        for i in range(n):
            e=-.3 if i==0 else .3 if i==n-1 else 0;row=[]
            for j,(a,zz,na,nz_) in enumerate(prof):
                ed=j in (0,nj);o=o0+.025*sin(j*24/nj*1.1+A[i]*1.4+ph)+(.05 if ed else 0)+.04*sin(A[i]*.9+ph)*nz_;row.append(p[i]+S_[i]*(a*hw+na*o)+T[i]*e+V((0,0,z+zz+nz_*o-(.06*(1+sin(A[i]*2+j)) if ed else 0))))
                l=A[i]+e;ex.append((l+ph*3,arc[j]+ph*2,max(0,min(l+.3,A[-1]+.3-l,arc[j],arc[-1]-arc[j]))))
            rows.append(row)
        ax=lambda c:min(p,key=lambda q:(q.xy-c.xy).length)+V((0,0,z+wall*.8));s.hint=lambda c:c-ax(c);s.grid(rows,('rug',),extra=ex);s.hint=None
        s.hems([[r[0] for r in rows],[r[-1] for r in rows],rows[0],rows[-1]],cord,(0,1))
    def hems(s,edges,cord,fr=()):
        for k,e in enumerate(edges):
            s.tube(e[::s.q(1,1,2)] if len(e)>6 else e,s.q(.07,.07,.09),ROPE(cord),s.q(7,6,5),False,caps=False)
            if s.l==0 and k in fr:
                L=sum((b-a).length for a,b in zip(e,e[1:]));m=int(L/.2);acc=0;i=0
                for j in range(m):
                    d=(j+.5)/m*L
                    while i<len(e)-2 and acc+(e[i+1]-e[i]).length<d:acc+=(e[i+1]-e[i]).length;i+=1
                    q=e[i].lerp(e[i+1],min(1,(d-acc)/max((e[i+1]-e[i]).length,1e-6)));s.tube([q-UP*.04,q-V((s.rr.uniform(-.03,.03),s.rr.uniform(-.03,.03),.17+.1*s.rr.random()))],[.016,.01],ROPE(s.rr.choice(('e7d2ad','e7d2ad','d96a91','c98f6c'))),3,False,caps=False)
    # ---------- roofs over plans
    def cap(s,x,y,z,R,h,over=.35,kind='cone',sy=1,ceil='b8566e',ox=None,oy=None,tilt=1.,cord='d96a91',T_=.16,drop=.16,inner=True,m=('rug',),n=None,hole=0.):
        """rug laid over a round room, its top pushed off centre. z = wall top"""
        r=s.rr;ox=r.choice((-1,1))*R*r.uniform(.08,.2) if ox is None else ox;oy=r.choice((-1,1))*R*r.uniform(.04,.12) if oy is None else oy;n=n or s.q(30,18,10);nr=s.q(7,4,3);ta,tb=r.uniform(0,360),.035*tilt*r.uniform(.5,1)*R
        def rows(Rr,hh,zz,wv,a0=0.):
            o=[]
            for j in range(nr+1):
                f=j/nr;f=a0+(1-a0)*f
                if kind=='dome':q,g=sin(pi/2*f),cos(pi/2*f)
                else:q,g=f-.1*sin(pi*f),1-f
                q=max(q,.012);o.append([V((x+ox*g+Rr*q*sin(t),y+oy*g-Rr*sy*q*cos(t),zz+hh*g+tb*q*sin(t-rad(ta))*wv+wv*.03*sin(t*7+f*5)*f)) for t in [2*pi*i/n for i in range(n)]])
            return o
        if kind!='dome' and hole==0:
            best=9.
            for i in range(200):
                f=i/199;q=f-.1*sin(pi*f)
                if (R+over)*q>=R+.15:best=(h+drop+T_)*(1-f)-drop+.02-tb;break
            zc=max(0,.05-best)
        else:zc=0
        z+=zc;h-=zc;a0=hole;O=rows(R+over,h+drop+T_,z-drop+.02,1,a0);arc=[0.]
        for a,b in zip(O,O[1:]):arc.append(arc[-1]+sum((q-p_).length for p_,q in zip(a,b))/n)
        ph=r.uniform(0,40);ex=[(arc[j]*sin(2*pi*i/n)+ph,-arc[j]*cos(2*pi*i/n)+ph*.7,arc[-1]-arc[j]) for j in range(nr+1) for i in range(n)]
        w=n+1;pts=[p for rw in O for p in rw+rw[:1]];ex=[e for j in range(nr+1) for e in ex[j*n:(j+1)*n]+ex[j*n:j*n+1]]
        s.hint=lambda c:c-V((x,y,z-R*.6));s.poly(pts,[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nr) for i in range(n)],m,None if m[0]!='rug' else [(0,0)]*len(pts),True,extra=ex if m[0]=='rug' else None)
        if s.l<2:
            U_=rows(R+over-.03,h+drop+T_*.4,z-drop-.03,1,a0)[-2:];s.hint=lambda c:c-V((x,y,z+9));s.grid(U_,CLOTH('9a6f58'),True)
        s.hint=None;s.hems([O[-1]+O[-1][:1]],cord,(0,))
        if inner:
            ic=rows(R+.02,h-.04,z-.02-zc,0,a0);s.hint=lambda c:V((x,y,z-1.5))-c;s.grid(ic,CLOTH(ceil),True);s.hint=None
            if s.l==0:
                for j in range(1,len(ic)-1,2):
                    a,b=ic[j],ic[min(j+2,len(ic)-1)]
                    for i in range(0,n,3):s.cq(a[i],a[(i+3)%n],b[(i+3)%n],b[i])
        if s.l==0:
            for i in range(0,n,3):s.cq(O[0][i],O[0][(i+3)%n],O[-1][(i+3)%n],O[-1][i])
        return O
    def ridge(s,x,y,w,d,z,h,rot=0,off=None,e=None,hip=0.):
        """wall-top height over a box room whose ridge runs along w, off centre and higher at one end. Pass it to room_ as h and to gable_"""
        r=s.rr;off=r.choice((-1,1))*d*r.uniform(.07,.16) if off is None else off;e=r.choice((-1,1))*r.uniform(.06,.13) if e is None else e;c,si=cos(rad(rot)),sin(rad(rot))
        def Z(px,py):
            a,b=(px-x)*c+(py-y)*si,-(px-x)*si+(py-y)*c;b=max(-d/2,min(d/2,b));hh=h*(1+e*a/(w/2))
            f=(b+d/2)/(off+d/2) if b<off else (d/2-b)/(d/2-off);return z+hh*max(0,f)
        Z.k=(x,y,w,d,z,h,rot,off,e);return Z
    def gable_(s,Z,over=.4,ceil='d6a24a',cord='d96a91',T_=.16,z0=0.,m=('rug',),inner=True):
        x,y,w,d,z,h,rot,off,e=Z.k;c,si=cos(rad(rot)),sin(rad(rot));W_=lambda a,b,zz:V((x+a*c-b*si,y+a*si+b*c,zz+z0));ni,nj=s.q(8,5,2),s.q(4,3,1);ph=s.rr.uniform(0,40);O=[];ex=[]
        hh=lambda a:h*(1+e*a/(w/2));edge=[(-d/2-over,-1)]+[];B_=[-d/2-over+(off+d/2+over)*j/nj for j in range(nj+1)]+[off+(d/2+over-off)*j/nj for j in range(1,nj+1)]
        def zz(a,b):
            H_=hh(a);f=(b+d/2)/(off+d/2) if b<off else (d/2-b)/(d/2-off);return z+H_*f
        for b in B_:
            row=[];L=abs(b-off)*math.hypot(1,h/(d/2))
            for i in range(ni+1):
                a=-w/2-over*.8+(w+over*1.6)*i/ni;sg=.04*sin(i*1.7+ph)*(0 if abs(b-off)<1e-6 else 1)-.08*(1-(2*i/ni-1)**2);row.append(W_(a,b,zz(a,b)+T_+sg+.06));ex.append((a+ph,L*(1 if b>off else -1)+ph*.6,max(0,min(a+w/2+over*.8,w/2+over*.8-a,b+d/2+over,d/2+over-b))))
            O.append(row)
        s.hint=up;s.grid(O,m,extra=ex if m[0]=='rug' else None)
        if s.l<2:s.hint=lambda c_:-UP;s.grid([[p-UP*.07 for p in r_] for r_ in O],CLOTH('9a6f58'),smooth=False)
        s.hint=None;s.hems([O[0],O[-1],[r_[0] for r_ in O],[r_[-1] for r_ in O]],cord,(0,1))
        if inner:
            s.hint=lambda c_:-UP
            for A,Bb in ((-d/2,off),(off,d/2)):s.grid([[W_(a,b,zz(a,b)-.015) for a in (-w/2,0,w/2)] for b in (A,Bb)],CLOTH(ceil),smooth=False)
            s.hint=None
            if s.l<2:
                for a in (-w/2+.08,0,w/2-.08):s.tube([W_(a,-d/2,zz(a,-d/2)-.05),W_(a,off,zz(a,off)-.08),W_(a,d/2,zz(a,d/2)-.05)],.06,BARK(),6,False)
                s.tube([W_(-w/2,off,zz(-w/2,off)-.09),W_(w/2,off,zz(w/2,off)-.09)],.08,BARK(),6,False)
        if s.l==0:
            for A,Bb in ((0,nj),(nj,2*nj)):s.cq(O[A][0],O[A][-1],O[Bb][-1],O[Bb][0]);s.cq(*[q-UP*.25 for q in (O[A][0],O[A][-1],O[Bb][-1],O[Bb][0])])
        return O
    def skirt_(s,x,y,Ri,zi,Ro,zo,sy=1,m=('rug',),cord='d96a91',sag=.12,n=None,arc=None):
        """a collar of rug round a tower, between two storeys"""
        n=n or s.q(30,18,10);ph=s.rr.uniform(0,40);nr=s.q(3,2,1);tl=s.rr.uniform(0,6.3);O=[]
        for j in range(nr+1):f=j/nr;r=Ri+(Ro-Ri)*f;O.append([V((x+r*sin(t),y-r*sy*cos(t),zi+(zo-zi)*f-sag*sin(pi*f)+f*.09*sin(t-tl))) for t in [2*pi*i/n for i in range(n)]])
        L=math.hypot(Ro-Ri,zo-zi);w=n+1;ex=[((Ri+L*j/nr)*sin(2*pi*i/n)+ph,-(Ri+L*j/nr)*cos(2*pi*i/n)+ph,L*(1-j/nr)) for j in range(nr+1) for i in range(w)]
        F_=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nr) for i in range(n)];P_=[p for r in O for p in r+r[:1]]
        s.hint=up;s.poly(P_,F_,m,[(p.x,p.y) for p in P_],True,extra=ex if m[0]=='rug' else None)
        if s.l<2:s.hint=lambda c:-UP;s.poly([p-UP*.05 for p in P_],F_,CLOTH('9a6f58'),None,True)
        s.hint=None;s.hems([O[-1]+O[-1][:1]],cord,(0,))
    def lv(s,z):
        if not hasattr(s,'lev'):s.lev=set()
        s.lev.add(round(z,2))
    def bowl(s,x,y,z,R,h,cord='d96a91',n=None,sy=1):
        """rug gathered to a point underneath: a roof on the bottom"""
        n=n or s.q(28,16,10);nr=s.q(5,3,2);O=[[V((x+R*max(1-j/nr,.02)**.8*sin(t),y-R*sy*max(1-j/nr,.02)**.8*cos(t),z-h*j/nr)) for t in [2*pi*i/n for i in range(n)]] for j in range(nr+1)];L=math.hypot(R,h);w=n+1
        P_=[p for r in O for p in r+r[:1]];ex=[(L*(1-j/nr)*sin(2*pi*i/n)+9,-L*(1-j/nr)*cos(2*pi*i/n)+4,L*j/nr) for j in range(nr+1) for i in range(w)];c=V((x,y,z+.5));s.hint=lambda q:q-c
        s.poly(P_,[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nr) for i in range(n)],('rug',),[(0,0)]*len(P_),True,extra=ex);s.hint=None;s.hems([O[0]+O[0][:1]],cord,(0,))
        if s.l==0:
            for i in range(0,n,4):s.cq(O[0][i],O[0][(i+4)%n],O[-1][(i+4)%n],O[-1][i])
    def plug(s,poly,z0,z1):
        """closes a pocket nobody should fall into"""
        if s.l==0:
            p=[V((a[0],a[1],0)) for a in poly];s.fan(poly,z1)
            for a,b in zip(p,p[1:]+p[:1]):s.cq(a+UP*z0,b+UP*z0,b+UP*z1,a+UP*z1)
    def tent(s,apex,rim,col='o',sag=.5,nr=5,nk=4,lines=True,solid=False):
        """cloth pulled from a point to a rim of posts"""
        A_=V(apex);R=[V(p) for p in rim];nr,nk=s.q(nr,3,2),s.q(nk,2,1);rows=[]
        for j in range(nr+1):
            f=j/nr;row=[]
            for i,p in enumerate(R):
                q=R[(i+1)%len(R)]
                for k in range(nk):e=p.lerp(q,k/nk);e=e+(A_-e)*.12*sin(pi*k/nk);row.append(A_.lerp(e,f*.985+.015)-V((0,0,sag*sin(pi*f))))
            rows.append(row)
        s.two=True;s.hint=up;s.grid(rows,CLOTH(col),True);s.hint=None;s.two=False
        if s.l<2 and lines:
            s.tube(rows[-1]+rows[-1][:1],.04,ROPE('e7d2ad'),5,False,caps=False)
            for i in range(0,len(rows[0]),nk):s.tube([r[i]+UP*.03 for r in rows],.026,ROPE('e7d2ad'),4,False,caps=False)
    def dome_(s,x,y,R,h,doors=(),wins=(),z=0.,sy=1,wh=2.5,inner=WOOL('b8566e'),cord='d96a91',ceil='b8566e',hole=0.,n=None,outer=('rug',),flare=1.12):
        """a lifted hill of rug you can stand in: walls lean in, then a crown"""
        kf=lambda v:math.sqrt(max(0,1-(max(v,0)/h)**2)) if v<h else 0;H_=min(wh,h*.8);tot=h*1.25+R*.5
        def arc(q):
            f=math.asin(min(1,max(0,(q.z-z)/h)));d=V((q.x-x,(q.y-y)/sy,0));a=math.atan2(d.x,-d.y);r=(pi/2-f)*(R+h)/2;return (r*sin(a)+x*1.7+30,-r*cos(a)+y*1.3+20,max(0,q.z-z+.25))
        s.rnd(x,y,R,H_,doors,wins,z,sy,inner,outer,kf,s.q(4,3,2),.22,True,True,.35,arc if outer[0]=='rug' else None,n)
        m=s.q(5,3,2);n=n or s.q(32,20,12)
        def sh(off):
            rows=[]
            for j in range(m+1):
                f0=math.asin(H_/h);f=f0+(pi/2-f0)*j/m;rows.append([V((x+(R*cos(f)+off*cos(f*.6)+.01)*sin(t),y-(R*cos(f)+off*cos(f*.6)+.01)*sy*cos(t),z+h*sin(f)+off*sin(f)*(0 if j==0 else 1))) for t in [-pi+2*pi*i/n for i in range(n)]])
            return rows
        O,I_=sh(.22),sh(0);w=n+1;c=V((x,y,z))
        s.hint=lambda q:q-c;s.poly([p for r in O for p in r+r[:1]],[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(m) for i in range(n)],outer,[(p.x,p.y) for r in O for p in r+r[:1]],True,extra=[arc(p) for r in O for p in r+r[:1]] if outer[0]=='rug' else None)
        s.hint=lambda q:c-q;s.grid(I_,CLOTH(ceil),True);s.hint=None
        if s.l==0:
            for rows in (I_,O):
                for j in range(0,m,2):
                    for i in range(0,n,2):s.cq(rows[j][i],rows[j][(i+2)%n],rows[min(j+2,m)][(i+2)%n],rows[min(j+2,m)][i])
        return lambda a,v,o=.22:V((*polar(x,y,R*kf(v)+o,a,sy),z+v))
    # ---------- a covered link between two rooms
    def link(s,a,b,w=1.2,h=2.45,z=0.,rug=True):
        a,b=V((*a,0)),V((*b,0))
        if (b-a).length<.12:return
        hw=w/2+.06;s.hall([a.xy,b.xy],hw,h-hw*.95,hw*.95,(),0,0,('d9b98a',),9,z,rug=rug)
    # ---------- things people use. rot: which way the long side runs
    def loc(s,x,y,rot):c,si=cos(rad(rot)),sin(rad(rot));return lambda u,v:(x+u*c-v*si,y+u*si+v*c)
    def lamp_(s,x,y,z,top=None,k=.8,c='ffd79a',w=1.):hang(s,(x,y,z),(x,y,top) if top else None,c,k);s.lights[-1]=(s.lights[-1][0],k*w)
    def cot(s,x,y,rot,c,w=.92,k=1.,z=0.):
        with s.at_z(z):bed(s,x,y,rot,c,w,k)
    def bunk(s,x,y,rot,cs=('2f9d98','d6a032'),z=0.,ladder=True):
        g=s.loc(x,y,rot);top=.14+1.06*(len(cs)-1)
        for i,c in enumerate(cs):
            zz=z+.14+1.06*i;s.box(x,y,zz,1.86,.86,.13,PLANK('93684a'),rot)
            if s.l<2:pillow(s,g,0,0,1.78,.78,zz+.12,.12,WOOL('f1eadc'));pillow(s,g,.24,0,1.24,.82,zz+.17,.11,CLOTH(c));pillow(s,g,-.66,0,.36,.5,zz+.21,.11,WOOL('e7d2ad'))
        if s.l<2:
            for u in (-.92,.92):
                for v in (-.4,.4):s.tube([(*g(u,v),z),(*g(u*1.01,v*.98),z+top+.5+.05*u)],.045,BARK(),5,False)
        if s.l==0:
            s.crect(x,y,z,z+top+.3,1.9,.9,rot)
    def hammock(s,a,b,c='p',sag=.55,w=.8):
        a,b=V(a),V(b);d=(b-a);sd=V((d.y,-d.x,0)).normalized()*w/2;n=s.q(8,5,3);rows=[]
        for i in range(n+1):
            f=i/n;e=sin(pi*min(1,max(0,f)))**.6;rows.append([a.lerp(b,f)+sd*t*(.12+.88*e)-UP*(sag*4*f*(1-f)-abs(t)**2*.22*e) for t in (-1,-.5,0,.5,1)])
        s.two=True;s.grid(rows,CLOTH(c));s.two=False
        if s.l<2:s.tube([a,a+(a-b).normalized()*.12+UP*.1],.02,ROPE(),4,False);s.tube([b,b+(b-a).normalized()*.12+UP*.1],.02,ROPE(),4,False)
        if s.l==0:m=(a+b)/2;s.crect(m.x,m.y,min(a.z,b.z)-sag-.05,min(a.z,b.z)-sag+.25,d.length*.7,w*.9,math.degrees(math.atan2(d.y,d.x)))
    def stove(s,x,y,rot,top=4.,z=0.,S=1.,pot_='b',c='a85f46',pipe=True):
        """clay stove; its mouth faces rot (0 = street). The pipe goes up behind it"""
        d=V((sin(rad(rot)),-cos(rad(rot)),0));t=V((cos(rad(rot)),sin(rad(rot)),0));o=V((x,y,z));s.box(x,y,z,1.1*S,.98*S,.035,X('Cord4','8c7d86',.8),rot)
        s.rev(x,y,z+.03,[(.38*S,0),(.42*S,.1),(.4*S,.6*S),(.34*S,.76*S),(.28*S,.78*S)],X('Cord4',c,.8),n=16);s.disc(x,y,z+.8*S+.01,.29*S,X('Cord4','4a3038',.8),n=14);m=o+d*.385*S+UP*(.33*S)
        s.hint=lambda q:d;s.poly([m+t*(.15*S*cos(q*pi/4))+UP*(.13*S*sin(q*pi/4))+d*.035 for q in range(8)],[list(range(8))],('e','ff9a4a',1.));s.hint=None;s.lights.append((m+d*.3,.5*S))
        if s.l<2:s.tube([m+d*.035+t*(.17*S*cos(q*pi/5))+UP*(.15*S*sin(q*pi/5)) for q in range(11)],.035,X('Cord4','8a4a38',.8),6,False,caps=False)
        if pipe:b=o-d*.16*S;s.tube([b+UP*.78*S,V((b.x+.03,b.y,z+(top-z)*.5)),V((b.x-.03,b.y+.02,top))],[.085,.08,.085],X('Cord4','5a4650',.8),8);s.rev(b.x-.03,b.y+.02,top,[(.19,0),(.02,.14)],X('Cord4','5a4650',.8),n=9)
        if s.l==0:s.crect(x,y,z,z+.86*S,.92*S,.86*S,rot);s.pot(x,y,z+.8*S,pot_,.4*S) if pot_ else None
    def counter(s,x,y,rot,w=1.25,z=0.,things='nbg',food=2,d=.5):
        g=s.loc(x,y,rot);s.box(x,y,z+.8,w,d,.06,PLANK('a27554'),rot)
        if s.l<2:
            for u in (-w/2+.08,w/2-.08):
                for v in (-d/2+.06,d/2-.06):s.tube([(*g(u,v),z),(*g(u,v),z+.8)],.04,BARK(),5,False)
        if s.l==0:
            s.box(x,y,z+.3,w*.9,d*.8,.035,PLANK('93684a'),rot);s.crect(x,y,z,z+.86,w,d,rot)
            for i,k in enumerate(things):s.jar(*g(-w/2+.22+(w-.44)*i/max(1,len(things)-1),0),z+.335,k,.3+.04*(i%2))
            for i in range(food):loaf(s,*g(-.2+.33*i,.03-.08*i),z+.86,.95)
    def barrel(s,x,y,z=0.,c='5c8fa0',R=.24,h=.62):
        s.rev(x,y,z,[(R*.82,0),(R*1.05,h*.5),(R,h)],PLANK('93684a'),n=14);s.disc(x,y,z+h*.9,R*.95,X('Cord4',c,.6),n=12)
        if s.l==0:s.rev(x,y,z+h*.45,[(R*1.08,0),(R*1.07,.05)],ROPE('d6a032'),n=14);s.crect(x,y,z,z+h,R*1.8,R*1.8)
    def shelf(s,x,y,rot,w=.9,n=2,z=0.,cols='ptg',fold='f1eadc',d=.28,h0=.55):
        """things on boards against a wall; rot: the way the boards run"""
        g=s.loc(x,y,rot)
        for k in range(n):
            zz=z+h0+.45*k;s.box(x,y,zz,w,d,.04,PLANK('a27554'),rot+1.5*(1-2*(k%2)))
            if s.l==0:
                m=max(2,int(w/.28))
                for i in range(m):
                    u=-w/2+.15+(w-.3)*i/(m-1)
                    if (i+k)%2:s.jar(*g(u,0),zz+.04,cols[(i+k)%len(cols)],.2)
                    else:
                        for q in range(2+(i+k)%3):s.box(*g(u,0),zz+.04+q*.045,.22,.2,.04,CLOTH(fold if q%2==0 else cols[(i+q)%len(cols)]),rot+5*sin(q*3+i))
        if s.l<2:
            for u in (-w/2+.04,w/2-.04):s.tube([(*g(u,0),z),(*g(u,0),z+h0+.45*(n-1)+.2)],.03,BARK(),5,False)
        if s.l==0:s.crect(x,y,z,z+h0+.45*(n-1)+.25,w,d+.04,rot)
    def chest(s,x,y,rot,z=0.,c='pv',w=.85):
        s.box(x,y,z+.02,w,.4,.4,PLANK('7f5540'),rot+2);s.box(x,y,z+.42,w+.05,.44,.05,PLANK('a27554'),rot+2)
        if s.l==0:
            s.crect(x,y,z,z+.47,w+.05,.44,rot)
            for k in range(2):s.box(x,y,z+.47+.05*k,.36,.28,.045,WOOL(c[k%len(c)]),rot+6*k)
    def board(s,x,y,rot,w=1.9,d=.8,z=0.,stools='pgvot',cups=None,pot_='r',seat=True):
        """a table with stools round it, one cup each"""
        s.table(x,y,z,w,d,rot,cups=0);g=s.loc(x,y,rot)
        if s.l==0:
            s.crect(x,y,z,z+.82,w,d,rot);n=len(stools);per=[]
            for i,k in enumerate(stools):
                side=-1 if i%2==0 else 1;m=(n+1)//2 if side<0 else n//2;u=(i//2+.5)/m*w-w/2;per.append((u*.92,side,k))
            for u,sd,k in per:
                cup(s,*g(u,sd*d*.3),z+.82,k)
                if seat:stool_(s,*g(u,sd*(d/2+.2)),z,k)
            if pot_:s.pot(*g(.06,0),z+.82,pot_,.34)
    def rug_(s,x,y,rot,w=1.3,d=.85,c1='a5362f',c2='e7d2ad',z=0.):
        if s.l==2:return
        g=s.loc(x,y,rot);s.hint=up
        for k,(sc,cc) in enumerate(((1,c1),(.8,c2),(.6,c1))):s.poly([(*g(a*w/2*sc,b*d/2*sc),z+.014+.008*k) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],WOOL(cc))
        s.hint=None
    def curtain(s,a,b,z,h=2.15,c='c98f4a',parts=(.45,.3)):
        """a curtain on a rod from a to b, pushed back to both ends"""
        a,b=V((*a,z+h)),V((*b,z+h));d=(b-a).normalized()
        if s.l==2:return
        s.tube([a,b],.026,BARK(),5,False)
        if parts[0]:drape(s,a-UP*.03,a+d*parts[0]-UP*.03,z+.06,c,3)
        if parts[1]:drape(s,b-UP*.03,b-d*parts[1]-UP*.03,z+.06,c,3)
    def pegs(s,x,y,rot,cs,z=0.,gap=.4):
        """clothes on a wall, grown-up and child sizes: (colour,size)"""
        if s.l:return
        g=s.loc(x,y,rot);n=len(cs)
        for i,(c,k) in enumerate(cs):
            u=(i-(n-1)/2)*gap;s.tube([(*g(u,0),z+1.52),(*g(u,.1),z+1.54)],.018,BARK(),5,False);drape(s,(*g(u-.15*k,.07),z+1.49),(*g(u+.15*k,.07),z+1.49),z+1.5-.95*k,c,2)
    def shoes(s,x,y,rot,ks,z=0.,gap=.34):
        if s.l:return
        g=s.loc(x,y,rot)
        for i,(c,k) in enumerate(ks):pair(s,*g((i-(len(ks)-1)/2)*gap,0),rot,c,k) if not z else None
    def bench_(s,x,y,rot,w=1.5,z=0.,c='a27554',h=.42):
        g=s.loc(x,y,rot);s.box(x,y,z+h-.06,w,.36,.06,PLANK(c),rot)
        if s.l<2:
            for u in (-w/2+.15,w/2-.15):s.box(*g(u,0),z,.08,.3,h-.06,PLANK('7f5540'),rot)
        if s.l==0:s.crect(x,y,z,z+h,w,.36,rot)
    def seat(s,x,y,rot,c='a',z=0.):
        if s.l<2:s.chair(x,y,z,rot,c,.95)
        if s.l==0:s.crect(x,y,z,z+.95,.5,.5,rot)
    def rails(s,*segs,z=0.,drop=.4):
        """rope rails along the deck edges that stand above the ground"""
        for a,b in segs:
            if min(s.G(*a),s.G(*b),s.G((a[0]+b[0])/2,(a[1]+b[1])/2))<z-drop:s.rope_rail([(*a,z),(*b,z)])
    def wedge(s,x,y,r0,r1,a0,a1,z0,z1,m=None):
        """a solid ledge against a round wall"""
        n=s.q(4,2,1);A=[a0+(a1-a0)*i/n for i in range(n+1)];s.hint=up;s.grid([[(*polar(x,y,r,a),z1) for a in A] for r in (r0,r1)],m or PLANK(PL[int(abs(a0))%5]),smooth=False);c=V((x,y,0));s.hint=lambda q:c-V((q.x,q.y,0))
        s.grid([[(*polar(x,y,r0,a),z) for a in A] for z in (z0,z1)],PLANK('7f5540'),smooth=False)
        for a,k in ((a0,-1),(a1,1)):
            t=V((cos(rad(a)),sin(rad(a)),0))*k*(1 if a1>a0 else -1);s.hint=lambda q,t=t:t;s.poly([(*polar(x,y,r0,a),z0),(*polar(x,y,r1,a),z0),(*polar(x,y,r1,a),z1),(*polar(x,y,r0,a),z1)],[(0,1,2,3)],PLANK('7f5540'))
        s.hint=None
        if s.l==0:
            p=[polar(x,y,r0,a0),polar(x,y,r1,a0),polar(x,y,r1,a1),polar(x,y,r0,a1)];s.cq(*[(*q,z1) for q in p])
            for a,b in zip(p,p[1:]+p[:1]):s.cq((*a,z0),(*b,z0),(*b,z1),(*a,z1))
    def arch_(s,fr,u,hw,wall,rise,r,m,z=0.,n=12,low=True):
        """a rope laid over a hall at u metres along it"""
        c,t,d=fr(u);q=[(-hw*cos(pi*i/n),wall+rise*sin(pi*i/n)) for i in range(n+1)]
        if low:q=[(-hw,0.)]+q+[(hw,0.)]
        s.tube([c+d*x+V((0,0,z+v)) for x,v in q],r,m,s.q(8,6,5),False)
    def rugsheet(s,rows,cord='d96a91',under='9a6f58',solid=True,edges=(0,1,2,3),gap=.12,step=2):
        """a free sheet of rug: rows of points, its top facing up or outward. edges to hem: 0 first row, 1 last row, 2 and 3 the sides"""
        n,m=len(rows),len(rows[0]);rows=[[V(p) for p in r] for r in rows];U=[[0.]*m for _ in rows];W_=[[0.]*m for _ in rows]
        for i in range(n):
            for j in range(m):
                if j:U[i][j]=U[i][j-1]+(rows[i][j]-rows[i][j-1]).length
                if i:W_[i][j]=W_[i-1][j]+(rows[i][j]-rows[i-1][j]).length
        ph=s.rr.uniform(0,40);ex=[(U[i][j]-U[i][-1]/2+ph,W_[i][j]+ph*.6,max(0,min(U[i][j],U[i][-1]-U[i][j],W_[i][j] if 0 in edges else 9,W_[-1][j]-W_[i][j] if 1 in edges else 9))) for i in range(n) for j in range(m)]
        N=[]
        for i in range(n):
            N.append([])
            for j in range(m):
                a=rows[i][min(j+1,m-1)]-rows[i][max(j-1,0)];b=rows[min(i+1,n-1)][j]-rows[max(i-1,0)][j];N[-1].append(a.cross(b).normalized())
        sg=1 if sum(v.z for r in N for v in r)>0 else -1
        F_=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)];near=lambda c:min(((c-rows[i][j]).length_squared,i,j) for i in range(n) for j in range(m))[1:]
        def hn(k):
            def f(c):i,j=near(c);return N[i][j]*sg*k
            return f
        s.hint=hn(1);s.poly([p for r in rows for p in r],F_,('rug',),[(0,0)]*(n*m),True,extra=ex)
        if s.l<2:s.hint=hn(-1);s.poly([rows[i][j]-N[i][j]*sg*gap for i in range(n) for j in range(m)],F_,CLOTH(under),None,True)
        s.hint=None;E=(rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]);s.hems([E[k] for k in edges],cord,(0,))
        if solid and s.l==0:
            for i in range(0,n-1,step):
                for j in range(0,m-1,step):a,b=min(i+step,n-1),min(j+step,m-1);s.cq(rows[i][j],rows[i][b],rows[a][b],rows[a][j])
    def ceil_(s,poly,z,c='d6a24a',solid=True):
        """a flat cloth ceiling"""
        s.hint=lambda q:-UP;s.poly([(p[0],p[1],z) for p in poly],[list(range(len(poly)))],CLOTH(c));s.hint=None
        if s.l==0 and solid:s.fan(poly,z)
    def between(s,a,b,ra,rb):
        """angle from a to b and from b to a, and the points ra and rb out from each centre towards the other"""
        a,b=V((*a[:2],0)),V((*b[:2],0));d=(b-a).normalized();an=math.degrees(math.atan2(d.x,-d.y));return an,an+180,(a+d*ra).xy,(b-d*rb).xy
    def hoop_(s,x,y,R,L,c,front='c9a98a',z=0.,rot=0,door=(0,1.1,2.4,'e7d2ad'),back=None,wins=(),ew=((),()),ceil=('d9b98a',),wl=1.2,rim='6e4c3c',k=1.02,floor=True,cord='d96a91',rug=True,spokes=0,rings=1):
        """a barrel of a room lying on its side: x,y is the middle of its round front, it runs back L metres. rot 0 = front to the street"""
        d=V((-sin(rad(rot)),cos(rad(rot)),0));p=V((x,y,0));q=p+d*L;fr,Lm=s.hall([p.xy,q.xy],R,wl,R*k,wins,door,back,ceil,2.2,z,outer=PLANK(c),endm=REED(front),floor=floor,cord=cord,ew=ew,rug=rug)
        if floor:
            t_=V((d.y,-d.x,0))*(door[1]/2+.15)
            for o_,g_ in ((p,d),(q,-d)) if back else ((p,d),):a,b=o_-g_*.28,o_+g_*.04;s.boards([v.xy for v in ((a-t_,a+t_,b+t_,b-t_) if g_==d else (b-t_,b+t_,a+t_,a-t_))],z-.006,0) if s.l<2 else None
        for u in ([-.12] if rings==1 else [-.12,Lm+.12]):
            o=p+d*u;t=V((d.y,-d.x,0));s.tube([o+t*((R+.2)*e)+V((0,0,z+v)) for e,v in [(-1,.02),(-1,wl*.5)]]+[o+t*(-(R+.2)*cos(pi*i/s.q(12,8,6)))+V((0,0,z+wl+(R*k+.2)*sin(pi*i/s.q(12,8,6)))) for i in range(s.q(12,8,6)+1)]+[o+t*((R+.2)*e)+V((0,0,z+v)) for e,v in [(1,wl*.5),(1,.02)]],.15,BARK(rim),s.q(8,6,5),False)
        return fr
    def terraces(s,T):
        """one ground level for floors at different heights: T = [(x,y,r,z)]"""
        s.F=0.;m=-99.
        for x,y,r,z in T:
            for k in (0,.5,1.):
                for a in range(0,360,30):m=max(m,s.G(*polar(x,y,r*k,a),-99.)-z)
        s.F=m+.05;return s.F
    def spiral_(s,x,y,z0,h,a0,turn,R=1.6,w=1.12,land=60,post=1.0,foot=None,cols='rc'):
        """an open stair wound round a post, with a landing at the top that runs on for land degrees"""
        sg=1 if turn>0 else -1;s.bound([(x,y,z0-.15 if foot is None else foot),(x,y,z0+h+post)],.16,cols,1.4);s.stair_round(x,y,R,z0,h,a0,turn,w,rail=False);n=max(6,int(abs(turn)/30))
        s.rope_rail([(*polar(x,y,R,a0+turn*i/n),z0+h*i/n) for i in range(1,n+1)]);e=a0+turn
        for k in range(max(1,int(land/30))):
            u,v=e-2*sg*(k==0)+sg*30*k,e+sg*30*(k+1);q=[polar(x,y,.12,u),polar(x,y,R+.02,u),polar(x,y,R+.02,v),polar(x,y,.12,v)];s.boards(q if sg>0 else q[::-1],z0+h-.008,0)
        s.lv(z0+h);return e
    def mark(s,name,x,y,z=0.):s.want.append((name,x,y,z))
import welcome as _w
for _k in 'holepatch window hang pillow bed drape loaf pair cup'.split():globals()[_k]=getattr(_w,_k)
stool_=lambda s,x,y,z,c:(s.rev(x,y,z,[(.17,0),(.21,.06),(.16,.22),(.2,.38),(.21,.43)],WOOL(c),n=14),s.disc(x,y,z+.43,.21,CLOTH(c),n=14))
