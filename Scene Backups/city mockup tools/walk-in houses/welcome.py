# 48 Welcome as a walk-in house. Throwaway builder. Blender axes, floor at z 0, front is -y.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wbase import *
import json
FLOOR=3.30
_g=np.loadtxt(HERE+'/ground48.txt')[:,2].reshape(41,49)
def G(x,y):
    a=min(max((x+12)*2,0),47.99);b=min(max((y+10)*2,0),39.99);i,j=int(a),int(b);u,v=a-i,b-j
    return float(_g[j,i]*(1-u)*(1-v)+_g[j,i+1]*u*(1-v)+_g[j+1,i]*(1-u)*v+_g[j+1,i+1]*u*v)-FLOOR
UP=V((0,0,1));up=lambda c:UP
HW,WALL,RISE=1.55,1.6,1.5;TH=.15
PATH=smooth([(-4.85,-2.4,0),(-4.5,.95,0),(-2.15,3.05,0),(2.05,3.1,0),(4.45,.9,0),(4.85,-2.45,0)],5);N=len(PATH)-1
def frame(f):
    f=max(0,min(N,f));i=min(int(f),N-1);u=f-i;p=PATH[i].lerp(PATH[i+1],u)
    T=lambda i:(PATH[min(i+1,N)]-PATH[max(i-1,0)]).normalized()
    t=T(i).lerp(T(i+1),u).normalized();return p,t,V((t.y,-t.x,0))             # side points to the court
WZ=[0,.3,.65,1.1,WALL]
PROF=[(-1,z,-1,0) for z in WZ]+[(-cos(a),WALL+RISE*sin(a),-cos(a),sin(a)) for a in [pi*k/12 for k in range(1,12)]]+[(1,z,1,0) for z in WZ[::-1]]
NP=len(PROF)-1
def S(f,j,off=0.):
    p,t,sd=frame(f);a,z,na,nz_=PROF[j];return p+sd*(a*HW+na*off)+V((0,0,z+nz_*off))
def SZ(f,side,z,off=0.):
    p,t,sd=frame(f);return p+sd*side*(HW+off)+V((0,0,z))
def at(f,a,z=0):p,t,sd=frame(f);return p+sd*a+V((0,0,z))
def ang(f):t=frame(f)[1];return math.degrees(math.atan2(t.y,t.x))
MIDS=[frame(i/2)[0]+V((0,0,1.35)) for i in range(2*N+1)]
def mid(c):return min(MIDS,key=lambda p:(p.xy-c.xy).length)
inn=lambda c:mid(c)-c
out=lambda c:c-mid(c)
def holepatch(s,P,rect,c,r,m,hint,n=20,extra_u=()):
    """the rectangle (u0,u1,v0,v1) of surface P(u,v) with a round hole"""
    u0,u1,v0,v1=rect;cu,cv=c;su=(P(cu+1e-2,cv)-P(cu-1e-2,cv)).length/2e-2
    A=sorted(set([2*pi*k/n for k in range(n)]+[math.atan2(v-cv,(u-cu)*su)%(2*pi) for u in(u0,u1,*extra_u) for v in(v0,v1)]));rows=[[],[],[]]
    for a in A:
        dx,dy=cos(a)/su,sin(a);k=min(((u1-cu)/dx if dx>1e-9 else (u0-cu)/dx if dx<-1e-9 else 9e9),((v1-cv)/dy if dy>1e-9 else (v0-cv)/dy if dy<-1e-9 else 9e9))
        for i,e in enumerate((r,(r+k)/2,k)):rows[i].append((cu+dx*e,cv+dy*e))
    w=len(A);pts=[P(u,v) for rw in rows for u,v in rw];uv=[(u*su,v) for rw in rows for u,v in rw];s.hint=hint
    s.poly(pts,[(j*w+i,j*w+(i+1)%w,(j+1)*w+(i+1)%w,(j+1)*w+i) for j in range(2) for i in range(w)],m,uv,True);s.hint=None
def window(s,P0,P1,c,r):
    """reveal, frame and bars. P0 inside face, P1 outside face"""
    cu,cv=c;su=(P0(cu+1e-2,cv)-P0(cu-1e-2,cv)).length/2e-2;n=s.q(16,10,8);R=lambda P,k:[P(cu+cos(2*pi*i/n)*r*k/su,cv+sin(2*pi*i/n)*r*k) for i in range(n)]
    a,b=R(P0,1),R(P1,1);m=(P0(cu,cv)+P1(cu,cv))/2;s.hint=lambda q:m-q;s.grid([a,b],PLANK('8a6248'),True);s.hint=None
    d=(P1(cu,cv)-P0(cu,cv)).normalized()
    for ring,o in((R(P0,1.06),-.01),(R(P1,1.06),.02)):
        q=[p+d*o for p in ring];s.tube(q+q[:2],.055,ROOT('7c5040'),6,False,caps=False,wobble=.18)
    tl=.12;M=lambda x,y:(P0(cu+(x*cos(tl)-y*sin(tl))*r/su,cv+(x*sin(tl)+y*cos(tl))*r)+P1(cu+(x*cos(tl)-y*sin(tl))*r/su,cv+(x*sin(tl)+y*cos(tl))*r))/2
    s.tube([M(-1,.05),M(1,.05)],.024,BARK(),5,False,caps=False);s.tube([M(.08,-1),M(.08,1)],.024,BARK(),5,False,caps=False)
# windows: side (-1 outside, 1 court), first section, sections, place along, height, radius
WIN=[(-1,4,2,.45,1.16,.29),(-1,7,2,.5,1.1,.3),(-1,11,2,.4,1.04,.34),(-1,16,2,.35,.91,.22),(-1,20,2,.6,1.1,.31),(1,2,3,.5,1.12,.3),(1,11,3,.45,1.05,.35),(1,19,3,.5,1.14,.26)]
BAYS=['d9b98a','b8566e','d6a24a','7d5a96','cfa07a','a8446a','c98f4a']
RIBS=[.35,3.7,9.6,14.4,19.0,N-.35]
WIN_IN,WIN_OUT=REED('c9a878'),SPLIT('b98a60')
def steps(st):
    r=list(range(0,N,st));return r+[N]
def hall(s):
    secs=steps(s.q(1,1,4));hole=set()
    for side,i0,k,*_ in(WIN if s.l<2 else []):hole|={(side,i) for i in range(i0,i0+k)}
    zs=s.q(WZ,[0,.65,WALL],[0,WALL])
    for side in(-1,1):
        for off,h,m in((0,inn,WIN_IN),(TH,out,WIN_OUT)):
            for a,b in zip(secs,secs[1:]):
                zz=[z for z in zs if z<=.66] if (side,a) in hole else zs
                s.hint=h;s.grid([[SZ(i,side,z,off) for i in(a,b)] for z in zz],m,smooth=False)
                if off and s.l<2:s.grid([[SZ(i,side,WALL,off) for i in(a,b)],[SZ(i,side,WALL+.35,off-.05) for i in(a,b)]],m,smooth=False)
                s.hint=None
    if s.l<2:
        for side,i0,k,cu,cz,r in WIN:
            def mk(o):
                def P(u,v):i=int(max(0,min(u,k-1e-6)));return SZ(i0+i,side,v,o).lerp(SZ(i0+i+1,side,v,o),u-i)
                return P
            P0,P1=mk(0),mk(TH);c=(cu*k,cz)
            for Pp,h,m in((P0,inn,WIN_IN),(P1,out,WIN_OUT)):holepatch(s,Pp,(0,k,.65,WALL),c,r,m,h,s.q(16,10,8),extra_u=range(1,k))
            window(s,P0,P1,c,r)
    # ceiling cloth between the ribs
    j0,j1=len(WZ)-1,NP-len(WZ)+1;js=list(range(j0,j1,s.q(1,2,4)))+[j1]
    ed=[0]+(RIBS[1:-1] if s.l<2 else [])+[N]
    for k,(a,b) in enumerate(zip(ed,ed[1:])):
        s.hint=inn;s.grid([[S(i,j) for j in js] for i in [a]+[i for i in secs if a<i<b]+[b]],CLOTH(BAYS[k%len(BAYS)]),smooth=True);s.hint=None
    if s.l<2:
        for k,f in enumerate(RIBS):
            s.bound([S(f+.06*sin(k*2+j*.5),j,-.045) for j in (range(NP+1) if s.l==0 else range(0,NP+1,2))],.085,['wpg','gbw','pwg'][k%3],1.45,n=9,d0=.35+.17*k%1,bend=False)
        for side in(-1,1):s.tube([SZ(f,side,WALL+.02,-.03) for f in np.linspace(.2,N-.2,s.q(40,16))],.05,ROPE('d6a032'),6,False)
    if s.l==0:                                                                  # coarse walls and vault to bump into
        cs=steps(2);cp=[0,j0,j0+3,NP//2,j1-3,j1,NP]
        for a,b in zip(cs,cs[1:]):
            for j,k in zip(cp,cp[1:]):s.cq(S(a,j),S(b,j),S(b,k),S(a,k))
            for j,k in zip(cp[1:-1],cp[2:-1]):s.cq(S(a,j,.34),S(b,j,.34),S(b,k,.34),S(a,k,.34))
            for sd in(-1,1):s.cq(SZ(a,sd,0,TH),SZ(b,sd,0,TH),SZ(b,sd,WALL,TH+.19),SZ(a,sd,WALL,TH+.19))
DOOR=[(.24,1.12,2.44,1.6),(.2,1.08,2.5,-1.9)]                                  # off centre toward the court, width, height, frame tilt
def endwall(s,e):
    f=0 if e==0 else N;p,t,sd=frame(f);n=-t if e==0 else t;dx,w,h,tilt=DOOR[e];R=HW+.1
    P=lambda o:lambda x,z:p+sd*x+n*o+V((0,0,z))
    hi=lambda x:WALL+RISE/HW*math.sqrt(max(R*R-x*x,0))
    arch=lambda x:h*.72+h*.28*math.sqrt(max(1-((x-dx)/(w/2))**2,0))
    L,Rr=dx-w/2,dx+w/2;wc=((-R+L)/2+.02,1.12);wr=.25 if e==0 else .22;K=lambda v:lambda x:v
    for o,hint,m in((-.07,lambda c:-n,WIN_IN),(.09,lambda c:n,WICK('b98a60'))):
        Q=P(o)
        def g(x0,x1,lo,hi_,nx,nz):
            uv=[(x,(1-j/nz)*lo(x)+j/nz*hi_(x)) for j in range(nz+1) for x in [x0+(x1-x0)*i/nx for i in range(nx+1)]];w_=nx+1;s.poly([Q(*q) for q in uv],[(j*w_+i,j*w_+i+1,(j+1)*w_+i+1,(j+1)*w_+i) for j in range(nz) for i in range(nx)],m,uv)
        s.hint=hint;g(-R,L,K(0),K(.7),s.q(3,2,1),s.q(2,1,1))
        if s.l<2:holepatch(s,Q,(-R,L,.7,1.55),wc,wr,m,hint,s.q(16,10,8))
        else:g(-R,L,K(.7),K(1.55),1,1)
        s.hint=hint;g(-R,L,K(1.55),hi,s.q(4,3,2),s.q(2,1,1));g(L,Rr,arch,hi,s.q(10,6,4),s.q(2,1,1));g(Rr,R,K(0),hi,s.q(3,2,1),s.q(5,3,1));s.hint=None
    ed=[(L,0),(L,h*.36)]+[(dx-w/2*cos(pi*k/10),h*.72+h*.28*sin(pi*k/10)) for k in range(11)]+[(Rr,h*.36),(Rr,0)]
    c=P(0)(dx,1.1);s.hint=lambda q:c-q;s.grid([[P(-.07)(*q) for q in ed],[P(.09)(*q) for q in ed]],PLANK('8a6248'),smooth=False);s.hint=None
    tl=rad(tilt);ro=lambda x,z:(dx+(x-dx)*1.08+z*sin(tl)*.7,z*1.02)
    for o in((.13,) if s.l==2 else(.13,-.1)):s.tube([P(o)(*ro(*q)) for q in ed],[.125,.1,.095,.1,.125] if o>0 else .07,ROOT('7c5040'),9,False,wobble=.2,caps=False)
    if s.l<2:
        window(s,P(-.07),P(.09),wc,wr)
        x0,k=(L+.02,1) if e==0 else (Rr-.02,-1);rows=[];a=s.q(8,4)                # the door cloth, drawn to one side and tied
        for j in range(a+1):
            v=j/a;z=h*.8-v*h*.72;ww=.34*(1-.62*math.exp(-((v-.55)/.16)**2));rows.append([P(-.16-.035*cos(i*8/a*1.9+v))(x0+k*ww*i/a,z) for i in range(a+1)])
        s.two=True;s.grid(rows,CLOTH('e7d2ad'));s.two=False
        s.tube([P(-.2)(L-.12,h*.82),P(-.2)(Rr+.12,h*.83)],.03,BARK(),6,False);v=h*.8-.55*h*.72;s.tube([P(-.21)(x0-k*.02,v),P(-.12)(x0+k*.16,v)],.05,ROPE('d96a91'),6,False)
    if s.l==0:
        for o in(-.07,.09):
            q=P(o);s.cq(q(-R,0),q(L,0),q(L,3.2),q(-R,3.2));s.cq(q(Rr,0),q(R,0),q(R,3.2),q(Rr,3.2));s.cq(q(L,h*.97),q(Rr,h*.97),q(Rr,3.2),q(L,3.2))
        for x in(L,Rr):s.cq(P(-.07)(x,0),P(.09)(x,0),P(.09)(x,h),P(-.07)(x,h))
def rugroof(s):
    ni,nj=s.q(N*2,N,N//2),s.q(24,12,6);T_=.27;rows=[];ex=[];fs=np.linspace(0,N,ni+1);L=[0]
    for a,b in zip(fs,fs[1:]):L.append(L[-1]+(frame(b)[0]-frame(a)[0]).length)
    prof=[(-1,WALL-.14,-1,0)]+[(-cos(a),WALL+RISE*sin(a),-cos(a),sin(a)) for a in [pi*k/(nj-2) for k in range(nj-1)]]+[(1,WALL-.14,1,0)];arc=[0]
    for a,b in zip(prof,prof[1:]):arc.append(arc[-1]+math.hypot((a[0]-b[0])*(HW+T_),a[1]-b[1]))
    for i,f in enumerate(fs):
        p,t,sd=frame(f);e=.32 if i==ni else -.32 if i==0 else 0;fi=i*52/ni;sag=.05*sin(fi*.35)+.03*sin(fi*1.1);row=[];x=[];l=L[i]+e
        for j,(a,z,na,nz_) in enumerate(prof):
            ed=j in(0,nj);o=T_+.025*sin(j*24/nj*1.1+fi*.8)+sag*nz_*.5+(.05 if ed else 0);dn=-.07*(1+sin(f*1.7+(j>0)*2)) if ed else 0
            row.append(p+sd*(a*HW+na*o)+V((0,0,z+nz_*o+dn))+t*e);x.append((l,arc[j],max(0,min(l+.32,L[-1]+.32-l,arc[j],arc[-1]-arc[j]))))
        rows.append(row);ex.append(x)
    s.hint=out;s.grid(rows,('rug',),extra=[e for x in ex for e in x]);s.hint=None
    for j in(0,nj):s.tube([r[j] for r in rows[::s.q(1,2,1)]],s.q(.075,.075,.1),ROPE('d96a91'),s.q(8,8,6),False)
    for i in(0,ni):s.tube(rows[i],s.q(.075,.075,.1),ROPE('d96a91'),s.q(8,8,6),False)
    if s.l==0:
        rg=random.Random(4)
        for j in(0,nj):
            for k in range(84):
                f=(k+.5)/84*ni;i=min(int(f),ni-1);p=rows[i][j].lerp(rows[i+1][j],f-i);ln=.14+.1*rg.random();c=rg.choice(('e7d2ad','d96a91','e7d2ad','c98f6c'))
                s.tube([p-V((0,0,.04)),p-V((rg.uniform(-.03,.03),rg.uniform(-.03,.03),.06+ln))],[.017,.011],ROPE(c),4,False,caps=False)
Y0=-3.95;X0,X1=-6.5,6.55;SX,SW=.25,2.5                                             # deck edges, steps
def base(s):
    n=s.q(42,21,10);cs=('a27554','b5845c','93684a','ad7f63','a06f58');L=np.linspace(0,N,n+1);g=.012
    for k in range(n):                                                          # hall floor: planks laid across, like spokes
        a,b=L[k],L[k+1];q=[SZ(a+g,1,0,.02),SZ(b-g,1,0,.02),SZ(b-g,-1,0,.02),SZ(a+g,-1,0,.02)];w=(q[0]-q[1]).length;o=s.r.random();s.hint=up
        s.poly([q[0],q[1],q[1].lerp(q[2],.5),q[2],q[3],q[0].lerp(q[3],.5)],[(0,1,2,5),(5,2,3,4)],PLANK(cs[(k*3+k//4)%5]),[(o,o),(o+w,o),(o+w,o+1.6),(o+w,o+3.2),(o,o+3.2),(o,o+1.6)])
    s.hint=up
    for a,b in zip(steps(1),steps(1)[1:]):s.poly([SZ(a,1,-.03,TH),SZ(b,1,-.03,TH),SZ(b,-1,-.03,TH),SZ(a,-1,-.03,TH)],[(0,1,2,3)],PLANK('3d2a24')) if s.l<2 else None
    O=[SZ(i,1,0,TH) for i in range(N+1)]+[SZ(i,-1,0,TH) for i in range(N,-1,-1)];O+=O[:1]
    def back(x):
        ys=[a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x) for a,b in zip(O,O[1:]) if (a.x-x)*(b.x-x)<=0 and abs(a.x-b.x)>1e-6];return min(ys) if ys else -2.35
    m=s.q(36,18,9);w=(X1-X0)/m
    for k in range(m):                                                          # courtyard deck, front to back
        a,b=X0+k*w,X0+(k+1)*w;e=(max if abs((a+b)/2)<3.2 else min)(back(a+.01),back((a+b)/2),back(b-.01))+.06;y0=Y0-.05*s.r.random();parts=max(1,round((e-y0)/1.3));o=s.r.random();c=cs[(k*2+k//3)%5]
        pts=[(x,y0+(e-y0)*j/parts,0) for j in range(parts+1) for x in(a+.009,b-.009)];s.hint=up;s.poly(pts,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(parts)],PLANK(c),[(p[0]-a+o,p[1]+o) for p in pts])
        s.hint=lambda c:V((0,-1,0));s.poly([(a+.009,y0,0),(b-.009,y0,0),(b-.009,y0,-.1),(a+.009,y0,-.1)],[(0,1,2,3)],PLANK(c))
    s.hint=up
    if s.l<2:s.poly([(X0,Y0,-.035),(X1,Y0,-.035),(X1,2,-.035),(X0,2,-.035)],[(0,1,2,3)],PLANK('3d2a24'))
    # skirt of split stems down into the rug
    loop=[V((x,Y0+.04,0)) for x in np.linspace(X0,X1,s.q(27,14,5))]+[SZ(f,-1,0,TH-.02) for f in np.linspace(N,0,s.q(N+1,N//2+1,7))]+[V((X0,Y0+.04,0))]
    s.hint=lambda c:V((c.x,c.y+.3,0));D=lambda p:min(G(p.x,p.y)-.3,-.1);s.grid([[V((p.x,p.y,-.05+k*(D(p)+.05))) for p in loop] for k in(0,.5,1)],SPLIT('6e4c3c'),smooth=False);s.hint=None
    if s.l<2:
        for x in np.linspace(X0+.12,X1-.12,8):
            h=G(x,Y0)
            if h<-.2 and abs(x-SX)>SW/2-.1:s.tube([(x,Y0-.02,h-.3),(x,Y0-.02,-.02)],.11,BARK(),8,False)
        for f in(2.2,5.4,8.6,11.5):
            p=SZ(f,-1,0,TH+.02);h=G(p.x,p.y)
            if h<-.3:s.tube([(p.x,p.y,h-.3),(p.x,p.y,.1)],.11,BARK(),8,False)
        s.tube([p+V((0,0,-.06)) for p in loop[s.q(27,14):-1]],.07,ROOT(),7,False)
    h=G(SX,Y0-1.1);k=max(1,math.ceil(-h/.19));ri=-h/k
    for i in range(1,k):s.box(SX+.03*sin(i*4),Y0-.04-(i-.5)*.31,-ri*i-.11,SW-.05*(i%2),.36,.11,PLANK(cs[i%5]),.8*sin(i*3))
    for sd in(-1,1):s.tube([(SX+sd*(SW/2-.14),Y0+.05,-.2),(SX+sd*(SW/2-.14),Y0-.31*k-.05,h-.2)],.09,BARK(),7,False)
    print('steps',k,'rise',round(ri,3))
    if s.l==0:
        e=Y0-.31*k;ge=G(SX,e);a,b=SX-SW/2,SX+SW/2;s.cq((a,Y0,0),(b,Y0,0),(b,e,ge-.02),(a,e,ge-.02))
        for a,b in zip(steps(2),steps(2)[1:]):s.cq(SZ(a,1,0,.2),SZ(b,1,0,.2),SZ(b,-1,0,.2),SZ(a,-1,0,.2))
        s.cq((X0,Y0,0),(X1,Y0,0),(X1,-2.1,0),(X0,-2.1,0));s.cq((-3.4,-2.1,0),(3.4,-2.1,0),(3.4,1.9,0),(-3.4,1.9,0))
        for p,q in zip(loop,loop[1:]):
            if abs((p.x+q.x)/2-SX)<SW/2-.2 and p.y<Y0+.1:continue
            s.cq(p,q,(q.x,q.y,D(q)),(p.x,p.y,D(p)))
    # rope rail where the drop is more than a step
    for run in([(X0+.08,-2.55),(X0+.08,Y0+.1),(SX-SW/2-.05,Y0+.1)],[(SX+SW/2+.05,Y0+.1),(3.3,Y0+.1)]):
        P=[]
        for a,b in zip(run,run[1:]):
            a,b=V((*a,0)),V((*b,0));k=max(1,round((b-a).length/1.35));P+=[a.lerp(b,i/k) for i in range(k)]
            if s.l==0:s.cq(a,b,b+UP*1.05,a+UP*1.05)
        P.append(b)
        for i,p in enumerate(P if s.l<2 else []):s.tube([p-UP*.1,p+V((.03*sin(i*3),.02*cos(i*5),1.08+.05*sin(i*2)))],.06,BARK(),7,False)
        if s.l<2:
            for z,c,r in((.97,'d96a91',.034),(.55,'e7d2ad',.026)):
                q=[a.lerp(b,u)+UP*(z-.05*sin(pi*u)*(1+.4*sin(i*2))) for i,(a,b) in enumerate(zip(P,P[1:])) for u in(0,.25,.5,.75)];s.tube(q+[P[-1]+UP*z],r,ROPE(c),5,False)
def sail(s):
    top=V((.45,.5,7.05));R=[V((-6.1,-3.15,3.95)),V((6.15,-3.3,4.2)),V((3.5,3.0,4.45)),V((-3.1,3.2,4.2))]
    s.bound([(.3,.75,-.05),(.36,.6,3.5),tuple(top+UP*.25)],.14,'wg',1.7,n=12);nr,nk=s.q(7,4,2),s.q(6,3,1);rows=[]
    for j in range(nr+1):
        f=j/nr;row=[]
        for i,p in enumerate(R):
            q=R[(i+1)%4]
            for k in range(nk):e=p.lerp(q,k/nk);e=e+(top-e)*.13*sin(pi*k/nk);row.append(top.lerp(e,f*.985+.015)-UP*(.8*sin(pi*f)+.05))
        rows.append(row)
    s.two=True;s.hint=up;s.grid(rows,CLOTH('f1eadc'),True);s.hint=None;s.two=False
    if s.l<2:
        s.tube(rows[-1]+rows[-1][:1],.045,ROPE('e7d2ad'),6,False,caps=False)
        for rw in rows[2:-1:2]:s.tube([p+UP*.03 for p in rw+rw[:1]],.028,ROPE('e7d2ad'),4,False,caps=False)
        for i in range(0,len(rows[0]),3):s.tube([r[i]+UP*.03 for r in rows],.028,ROPE('e7d2ad'),4,False,caps=False)
    for p,b in((R[0],V((-6.3,-3.45,0))),(R[1],V((6.35,-3.6,0)))):s.bound([b-UP*.1,p+UP*.12],.11,'wg',1.6)
    for p,f in((R[2],16.2),(R[3],9.0)):s.tube([p,S(f,NP//2+(2 if p.x<0 else -2),.3)],.04,ROPE('e7d2ad'),5,False)
    if s.l==0:
        for x,y,r in((.32,.7,.17),(-6.3,-3.45,.13),(6.35,-3.6,.13)):s.crect(x,y,-.1,3,2*r,2*r)
def hang(s,p,top,c='ffd79a',k=1.):
    s.lights.append((V(p),k));s.rev(*p,[(.02,-.2*k),(.13*k,-.15*k),(.19*k,0),(.15*k,.14*k),(.05*k,.2*k)],('e',c,1.),n=16)
    s.rev(p[0],p[1],p[2]+.17*k,[(.09*k,0),(.07*k,.05),(.02,.09)],BARK(),n=8)
    if top:s.tube([(p[0],p[1],p[2]+.22*k),top],.012,ROPE('e7d2ad'),4,False,caps=False)
def pillow(s,g,cx,cy,w,d,z,h,m):
    prof=[(-1,0),(-1,.55),(-.86,.92),(0,1),(.86,.92),(1,.55),(1,0)] if s.l==0 else [(-1,0),(-.95,.8),(.95,.8),(1,0)];rows=[]
    for u in([-1,-.97,-.8,-.4,0,.4,.8,.97,1] if s.l==0 else [-1,-.9,.9,1]):
        e=(1-abs(u)**9)**.5;rows.append([V((*g(cx+u*w/2,cy+v*d/2*(.97+.03*e)),z+h*t*(.2+.8*e)*(1+.05*sin(u*7+v*3)))) for v,t in prof])
    o=V((*g(cx,cy),z));s.hint=lambda c:c-o+V((0,0,.02));s.grid(rows,m);s.hint=None
def bed(s,x,y,r,c,w=.92,k=1.02):
    co,si=cos(rad(r)),sin(rad(r));g=lambda u,v:(x+u*co-v*si,y+u*si+v*co);s.box(x,y,.13,1.95*k,w,.2,PLANK('93684a'),r)
    for u in(-.9,.9):
        for v in(-.42,.42):s.tube([(*g(u*k,v*w/.92),0),(*g(u*k,v*w/.92),.62 if u<0 else .46)],.05,BARK(),6,False)
    pillow(s,g,0,0,1.86*k,w-.08,.33,.16,WOOL('f1eadc'));pillow(s,g,.28*k,0,1.28*k,w-.02,.4,.135,CLOTH(c))
    for a in((-.24,.24) if w>1.15 else(0,)):pillow(s,g,-.68*k,a*w,.4,.56 if w<1.15 else .5,.46,.14,WOOL('e7d2ad'))
    if s.l==0:s.crect(x,y,0,.5,2*k,w,r)
def hbed(s,f,a,c,turn,w=.92):p=at(f,a);bed(s,p.x,p.y,ang(f)+turn,c,w)
def drape(s,a,b,low,c,folds=4,tie=None):
    """a hanging cloth from a to b, pushed together in folds"""
    a,b=V(a),V(b);d=b-a;n=V((d.y,-d.x,0)).normalized();k=s.q(folds*4,folds*2);m=s.q(6,3);rows=[]
    for j in range(m+1):
        v=j/m;p=1-.45*math.exp(-((v-.55)/.17)**2) if tie else 1
        rows.append([a+d*(i/k*p)+n*(.05*sin(i/k*folds*2*pi+v)*(.6+.4*v))+V((0,0,-(a.z+d.z*i/k-low)*v+.015*sin(i*2)*v)) for i in range(k+1)])
    s.two=True;s.grid(rows,CLOTH(c));s.two=False
    if tie:q=a+d*.28+V((0,0,-(a.z-low)*.55));s.tube([q-d*.3,q+d*.32],.06,ROPE(tie),6,False)
def across(s,f,c,w=.55,w2=.3):
    """a curtain across the hall, pushed back to both walls"""
    s.tube([at(f,-1.36,2.27),at(f+.03,1.36,2.24)],.028,BARK(),6,False);drape(s,at(f,1.36,2.22),at(f,1.36-w,2.22),.06,c);drape(s,at(f,-1.36,2.22),at(f,-1.36+w2,2.22),.06,c,3)
def rugmat(s,f,a,w,d,c1,c2):
    o=at(f,a);r=ang(f)+6*sin(f*3);c,si=cos(rad(r)),sin(rad(r));R=lambda x,y,z:(o.x+x*c-y*si,o.y+x*si+y*c,z);s.hint=up
    for k,(sc,cc) in enumerate(((1,c1),(.8,c2),(.6,c1))):s.poly([R(x*w/2*sc,y*d/2*sc,.014+.008*k) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],WOOL(cc))
    s.hint=None
    for u in(-1,1):
        for k in range(9):y=d*(k/8-.5)*.96;s.tube([R(u*w/2,y,.012),R(u*(w/2+.09),y,.01)],.012,ROPE('e7d2ad'),3,False,caps=False)
def loaf(s,x,y,z,k=1.):s.rev(x,y,z,[(.01,0),(.12*k,.01),(.13*k,.05),(.09*k,.1),(.01,.115)],('x','Plant6','c98a4e',1.2),n=12)
def pair(s,x,y,r,c,k):
    co,si=cos(rad(r)),sin(rad(r))
    for u in(-.07,.07):s.boot(x+u*1.3*k*co,y+u*1.3*k*si,0,c,.62*k)
def stool(s,x,y,c):s.rev(x,y,0,[(.17,0),(.21,.06),(.16,.22),(.2,.38),(.21,.43)],WOOL(c),n=16);s.disc(x,y,.43,.21,CLOTH(c),n=16)
def inside(s):
    P=lambda f,a,z=0:tuple(at(f,a,z))
    for f,a,z,k in((2.2,.1,2.6,.8),(7.2,.3,2.62,.8),(12.0,-.45,2.5,1.),(16.6,.45,2.62,.75),(N-3.2,.3,2.6,.8)):hang(s,P(f,a,z),P(f+.05,a*.8,3.08),k=k)
    # the left arm is the kitchen: first up, first smoke, and the stranger smells breakfast through the hatch
    o=at(2.75,-1.02);t=ang(2.75);n=frame(2.75)[2];s.box(o.x,o.y,.0,1.15,.98,.035,X('Cord4','8c7d86',.8),t+3)
    s.rev(o.x,o.y,.03,[(.4,0),(.44,.1),(.42,.62),(.36,.78),(.3,.8)],X('Cord4','a85f46',.8),n=18);s.disc(o.x,o.y,.83,.31,X('Cord4','4a3038',.8),n=16)
    m=o+n*.4+V((0,0,.33));td=frame(2.75)[1];s.hint=lambda c:n;s.poly([m+td*(.15*cos(q*pi/4))+V((0,0,.13*sin(q*pi/4)))+n*.035 for q in range(8)],[list(range(8))],('e','ff9a4a',1.));s.hint=None
    s.tube([m+n*.035+td*(.17*cos(q*pi/5))+V((0,0,.15*sin(q*pi/5))) for q in range(11)],.035,X('Cord4','8a4a38',.8),6,False,caps=False);s.lights.append((m+n*.3,.55))
    b=o-n*.16;s.tube([b+V((0,0,.8)),b+V((.02,.0,2.3)),b+V((-.04,.05,4.05))],[.085,.08,.085],X('Cord4','5a4650',.8),9);e=b+V((-.04,.05,4.05));s.rev(e.x,e.y,4.05,[(.2,0),(.02,.14)],X('Cord4','5a4650',.8),n=10);s.tube([b+V((-.02,.02,2.62)),b+V((-.03,.03,2.9))],.14,ROOT(),8,False)
    # grandmother sleeps in the warm, beside the stove and the court window
    hbed(s,7.75,-1.0,'b8566e',3)
    # two children, one above the other
    q=at(16.75,-1.02);r=ang(16.75)-2;co,si=cos(rad(r)),sin(rad(r));g=lambda u,v:(q.x+u*co-v*si,q.y+u*si+v*co)
    for z,c in((.13,'2f9d98'),(1.18,'d6a032')):
        s.box(q.x,q.y,z,1.86,.86,.14,PLANK('93684a'),r);pillow(s,g,0,0,1.78,.78,z+.12,.13,WOOL('f1eadc'));pillow(s,g,.24,0,1.24,.82,z+.17,.12,CLOTH(c));pillow(s,g,-.66,0,.36,.5,z+.22,.12,WOOL('e7d2ad'))
    for u in(-.9,.9):
        for v in(-.4,.4):s.tube([(*g(u,v),0),(*g(u*1.01,v*.98),1.72+.05*u+.06*v)],.045,BARK(),6,False)
    s.tube([(*g(-.9,.41),1.58),(*g(.2,.41),1.55)],.03,ROPE('d96a91'),5,False)
    if s.l==0:s.crect(q.x,q.y,0,1.4,1.9,.9,r)
    # the parents at the quiet end, next to the door nearest the stranger's bed
    hbed(s,21.35,-.82,'69438f',-3,1.34)
    across(s,14.75,'c98f4a');across(s,19.15,'7d5a96',.6,.0001) if False else across(s,19.15,'7d5a96',.6,.25)
    if s.l:return
    s.crect(o.x,o.y,0,.9,.95,.9,t);s.pot(o.x+.02,o.y,.83,'b',.42)
    # kitchen bench, water, wood, onions
    p=at(5.05,-1.2);t=ang(5.05)+2;c,si=cos(rad(t)),sin(rad(t));Q=lambda u,v:(p.x+u*c-v*si,p.y+u*si+v*c);s.box(p.x,p.y,.8,1.25,.5,.06,PLANK('a27554'),t)
    for u in(-.55,.55):
        for v in(-.19,.19):s.tube([(*Q(u,v),0),(*Q(u,v),.8)],.04,BARK(),6,False)
    s.box(p.x,p.y,.3,1.12,.4,.035,PLANK('93684a'),t);s.crect(p.x,p.y,0,.86,1.25,.5,t)
    for u,k,z,S_ in((-.4,'n',.335,.34),(0,'b',.335,.3),(.38,'g',.335,.36),(.48,'t',.86,.24)):s.jar(*Q(u,0),z,k,S_)
    s.box(*Q(-.2,.03),.86,.42,.28,.03,PLANK('c08a5c'),t+9);loaf(s,*Q(-.2,.04),.89);loaf(s,*Q(.14,-.08),.86,.9)
    p=at(.95,-1.22);s.rev(p.x,p.y,0,[(.2,0),(.26,.3),(.24,.62)],PLANK('93684a'),n=14);s.disc(p.x,p.y,.56,.235,X('Cord4','5c8fa0',.6),n=14);s.crect(p.x,p.y,0,.62,.45,.45);s.rev(p.x,p.y,.3,[(.265,0),(.262,.05)],ROPE('d6a032'),n=14)
    p=at(3.75,-1.3);s.basket(p.x,p.y,0,'a',None,.55)
    for k in range(5):s.tube([(p.x-.1+.05*k,p.y-.12,.12+.02*k),(p.x-.12+.06*k,p.y+.14,.5+.03*(k%3))],.035,BARK(),5,False)
    for k in range(3):
        u=at(4.2+.45*k,-1.34,1.98)
        s.tube([u,u-V((0,0,.42))],.01,ROPE('e7d2ad'),3,False,caps=False)
        for z in range(4):s.ball(u.x+.03*(-1)**z,u.y,u.z-.1-.09*z,.05,X('Plant3',('c98f4a','a8446a','c98f4a')[k],1),1,7)
    # the hatch to the court has a sill for passing bowls out
    for z,o_ in((.76,.2),):a_=SZ(3.5,1,z,TH+.1);t=ang(3.5);s.box(a_.x,a_.y,z,.5,.24,.04,PLANK('a27554'),t+2);cup(s,a_.x+.08,a_.y+.03,z+.04,'t');loaf(s,a_.x-.1,a_.y,z+.04,.75)
    # her chair faces the stove and the door
    p=at(4.9,1.17);s.chair(p.x,p.y,0,ang(4.9)+120,'a',.95);s.crect(p.x,p.y,0,.95,.5,.6,ang(4.9))
    # her wool, between the bench and her bed
    s.basket(-5.12,2.28,0,'a',None,.6);s.crect(-5.2,2.3,0,.5,.5,.5,30)
    for k,c_ in enumerate(('d96a91','2f9d98','d6a032')):s.ball(-5.12+.1*cos(k*2.1),2.28+.1*sin(k*2.1),.3,.085,WOOL(c_),1,9)
    # one table for everybody, with a white stool left over
    p=at(11.75,-.62);r=ang(11.75)+5;s.table(p.x,p.y,0,1.95,.8,r,cups=0);w=at(11.75,-.95);s.crect(w.x,w.y,0,.82,1.95,1.45,r);c,si=cos(rad(r)),sin(rad(r));Q=lambda u,v:(p.x+u*c-v*si,p.y+u*si+v*c)
    for u,v,k in((-.6,-.7,'p'),(.05,-.76,'w'),(.68,-.66,'g'),(-1.28,-.05,'v'),(1.27,.1,'o'),(.35,.62,'t')):stool(s,*Q(u,v),k)
    s.pot(*Q(.1,.05),.82,'r',.36)
    for u,v,k in((-.72,.1,'p'),(-.5,-.24,'v'),(.05,-.27,'w'),(.52,-.2,'g'),(.78,.14,'o'),(.38,.26,'t')):cup(s,*Q(u,v),.82,k)
    # blank cloths, folded and ready, and the dyes to mark them
    o=at(9.75,-HW+.17);r=ang(9.75);c,si=cos(rad(r)),sin(rad(r));w=at(9.6,-1.3);s.crect(w.x,w.y,0,1.3,1.35,.5,r)
    for k in range(2):
        z=.7+.5*k;s.box(o.x,o.y,z,.88,.28,.045,PLANK('a27554'),r+1.5*(1-2*k))
        for i in range(3):
            x,y=o.x+(-.28+i*.28)*c,o.y+(-.28+i*.28)*si
            if k==1:s.jar(x,y,z+.045,'ptg'[i],.2)
            else:
                for q_ in range(3+(i%2)*2):s.box(x,y,z+.045+q_*.045,.23,.21,.04,CLOTH('f1eadc'),r+5*sin(q_*3+i))
    for u in(-.41,.41):x,y=o.x+u*c,o.y+u*si;s.tube([(x,y,0),(x,y,1.35)],.032,BARK(),5,False)
    # the family's clothes on pegs, big and small, and their chest
    for k,(f_,L,w_,cc) in enumerate(((13.15,.95,.3,'4452a6'),(13.55,.85,.28,'a5362f'),(13.95,.55,.22,'2f9d98'),(14.3,.48,.2,'d6a032'))):
        u=at(f_,-1.47,1.52);d=frame(f_)[1];s.tube([u,u+frame(f_)[2]*.12],.018,BARK(),5,False);drape(s,u+frame(f_)[2]*.09-d*w_/2+V((0,0,-.03)),u+frame(f_)[2]*.09+d*w_/2+V((0,0,-.03)),1.5-L,cc,2)
    o=at(20.2,1.28);s.box(o.x,o.y,.02,.85,.38,.42,PLANK('7f5540'),ang(20.2)+2);s.box(o.x,o.y,.44,.9,.42,.05,PLANK('a27554'),ang(20.2)+2);s.crect(o.x,o.y,0,.49,.9,.42,ang(20.2))
    for k in range(2):s.box(o.x,o.y,.49+.05*k,.36,.28,.045,WOOL('pv'[k]),ang(20.2)+6*k)
    # a small ladder to the top bunk
    a_,b_=at(17.9,-.22),at(17.9,-.5,1.3);s.ladder(tuple(a_),tuple(b_),.36)
    rugmat(s,7.9,.25,1.3,.8,'a5362f','e7d2ad');rugmat(s,16.4,.4,1.2,.85,'4452a6','d6a032');rugmat(s,21.6,.5,1.5,.8,'d96a91','69438f')
    for k,(c_,z) in enumerate((('n',1.1),('b',1.),('r',.85),('t',.62),('g',.55))):p=at(N-.75-.5*k,-1.3);pair(s,p.x,p.y,ang(N-.75-.5*k),c_,z)    # five pairs, two of them small
def cup(s,x,y,z,k):s.rev(x,y,z,[(.04,0),(.055,.05),(.052,.1)],('x','Plant4',COL[k],.8),n=10);s.disc(x,y,z+.085,.05,C('4a2b1c'),n=10)
def court(s):
    bed(s,-1.32,-.6,9,'f1eadc',1.2,1.06)
    if s.l<2:
        # a curtain the stranger can draw against the square
        s.tube([(.0,-1.72,-.05),(.03,-1.7,2.28)],.055,BARK(),7,False);s.tube([(-3.05,-1.62,2.2),(.03,-1.7,2.2)],.026,ROPE('e7d2ad'),5,False);drape(s,(-2.98,-1.63,2.17),(-2.3,-1.65,2.17),.08,'e7d2ad',4,'d96a91')
        s.table(.85,-.95,0,.95,.6,-14,cups=0);s.jar(1.08,-.86,.82,'t',.28);cup(s,.9,-1.08,.82,'w');loaf(s,.6,-.85,.82,.9)
        s.tube([(1.55,.1,0),(1.57,.13,1.75),(1.45,.05,2.05),(1.2,-.07,2.02)],.05,BARK(),7);hang(s,(1.2,-.07,1.68),(1.2,-.07,2.0),k=1.1)
        a,b=at(10.7,HW+.36,2.3),at(14.9,HW+.36,2.36);s.tube([a,(a+b)/2-UP*.1,b],.022,ROPE('e7d2ad'),5);o,d=a.lerp(b,.16),(b-a)*.36          # your door cloth, still blank
        s.two=True;s.grid([[o+d*(i/8)+V((0,.035*sin(i*1.7+j*.3),-.07-1.35*j/6-.02*sin(i))) for i in range(9)] for j in range(7)],CLOTH('f1eadc'));s.two=False
        # sit down, wash your feet, borrow some shoes
        s.box(2.72,-.75,.4,.36,1.5,.06,PLANK('a27554'),2)
        for y in(-1.35,-.15):
            for x in(2.6,2.84):s.tube([(x,y,0),(x,y,.4)],.04,BARK(),6,False)
    if s.l==0:
        s.crect(.0,-1.71,-.1,2.2,.12,.12);s.crect(.85,-.95,0,.82,.95,.6,-14);s.crect(2.72,-.75,0,.46,.36,1.5,2)
        for k,(y,c,z) in enumerate(((-1.3,'a',1.1),(-.98,'m',.95),(-.68,'q',.8),(-.42,'a',.62))):pair(s,2.68,y,90,c,z)
        s.rev(2.2,-.15,0,[(.17,0),(.25,.1),(.24,.17)],X('Plant3','2f9d98',1),n=16);s.disc(2.2,-.15,.13,.235,X('Cord4','8fb8d2',.6),n=16)
        for k in range(2):s.box(2.72,-.2,.46+.045*k,.26,.3,.04,WOOL('wp'[k]),4*k)
        s.basket(-.02,-1.2,0,'u',None,.55)                                         # empty, for whatever you came with
        s.rev(2.35,.75,0,[(.3,0),(.36,.18),(.31,.36)],WOOL('d96a91'),n=18);s.disc(2.35,.75,.36,.31,CLOTH('d96a91'),n=18)
def far(s):
    b=at(2.75,-1.18);s.tube([b+V((0,0,2.6)),b+V((-.04,.05,4.1))],.1,X('Cord4','5a4650',.8),9)
    for f,a,z,k in((2.6,-.15,2.56,1.2),(N-2.4,.05,2.55,1.2)):hang(s,tuple(at(f,a,z)),None,k=k)
    hang(s,(1.15,-.32,1.68),None,k=1.4)
def build(l):
    s=W(l);hall(s);endwall(s,0);endwall(s,1);rugroof(s);base(s);sail(s)
    if l<2:inside(s)
    else:far(s)
    court(s);return s
if __name__=='__main__':
    D=[build(l) for l in range(3)];T=[tris(s) for s in D]
    for l,t in enumerate(T):print('LOD',l,{g:(len(a[0]),len(a[7])) for g,a in t.items()},'total',sum(len(a[7]) for a in t.values()))
    print('collider quads',len(D[0].col))
    f=5.530972981672171;ox,oz=106.82638857,-197.80148517;yaw=math.atan2(-cos(f),-sin(f));dx,dz=-314-ox,134-oz
    sun=V((dx*cos(yaw)-dz*sin(yaw),dx*sin(yaw)+dz*cos(yaw),205-FLOOR)).normalized();print('lantern seen from the house',sun)
    lightbake(T,D[0].lights,sun,G,HERE+'/w48/');np.save(HERE+'/w48/col.npy',np.array([[tuple(v) for v in q] for q in D[0].col]));json.dump(dict(sun=list(sun)),open(HERE+'/w48/m.json','w'))
