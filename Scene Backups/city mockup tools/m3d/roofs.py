# Throwaway: alternative roof coverings for the house mockups. ROOF=thatch|shake|rug|leaf picks one.
import os
from kit import *
import parts
KIND=os.environ.get('ROOF','')
TINT=dict(leaf=('8f9a76','77876a','a5a07a'),blade=('6f8378','5f7468','8d8a6a'),fir=('7c8f74','6c8069','96906c'),muhly=('b58a96','9c7486','c7a3a0'),gold=('bfa068','a98a58','cdb582'),dark=('8d8688','7a7378','a39a94'),skein=('b08d5e','9c7a58','8d6a72'),pile=('a3567f','8c4a78','c07a9c'))
class Surf:
    def __init__(s,rows):
        s.R=[[V(p) for p in r] for r in rows];s.nj=len(rows)-1;s.ni=len(rows[0])-1
        s.closed=(s.R[-1][0]-s.R[-1][-1]).length<.02
        s.len=sum((s.R[j+1][s.ni//2]-s.R[j][s.ni//2]).length for j in range(s.nj))
    def w(s,f):
        return sum((s.P(f,(i+1)/12)-s.P(f,i/12)).length for i in range(12))
    def P(s,f,u):
        u=(u%1 if not(u==1) else 1) if s.closed else min(max(u,0),1);ex=0
        if f>1:ex=f-1;f=1
        f=max(f,0);a=min(int(f*s.nj),s.nj-1);b=min(int(u*s.ni),s.ni-1);x=f*s.nj-a;y=u*s.ni-b
        p=s.R[a][b].lerp(s.R[a][b+1],y).lerp(s.R[a+1][b].lerp(s.R[a+1][b+1],y),x)
        if ex:
            q=s.R[-2][b].lerp(s.R[-2][b+1],y);p=p+(p-q)*ex*s.nj
        return p
    def N(s,f,u):
        f=min(max(f,.04),.98);u=u if s.closed else min(max(u,.02),.98);a=s.P(f+.02,u)-s.P(f-.03,u);b=s.P(f,u+.015)-s.P(f,u-.015);n=a.cross(b)
        if n.length<1e-7:return V((0,0,1))
        n.normalize();return -n if n.z<0 else n
def under(s,S,cy,m,T):
    s.grid([[S.P(j/5,i/24) for i in range(25)] for j in range(6)],m,shell=cy,roof=True)
def thatch(s,S,kind,cy):
    r=s.r;t=TINT[kind];K=max(2,round(S.len/.75));under(s,S,cy,PLANK('6a5344'),0);n=max(16,int(S.w(1)/.22));T0=.3
    ph=[r.uniform(-1,1) for _ in range(n+1)];ph[-1]=ph[0]
    for k in range(K):
        a,b=max(0,(k-.35)/K),(k+1)/K+(.05 if k==K-1 else 0);tint=t[(k*2)%3] if k%2 else t[0];rows=[]
        wob=[.012*ph[(i*3+k*5)%n] for i in range(n+1)];wob[-1]=wob[0]
        top=lambda q:T0*(.5+.5*q)*(1.12 if k==K-1 else 1)
        for q in (0,.25,.5,.75,.93,1.):
            f=a+(b-a)*q;h=top(q)-(.05 if q==1 else 0);rows.append([S.P(f+wob[i]*.6*(q>.9),i/n)+S.N(f,i/n)*(h+wob[i]) for i in range(n+1)])
        s.poly([p for rw in rows for p in rw],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(5) for i in range(n)],C('%02x%02x%02x'%tuple(int(int(tint[i_:i_+2],16)*.72) for i_ in (0,2,4))),[(i*S.w(min(b,1))/n,j*.22+k*.37) for j in range(6) for i in range(n+1)],True,cy,True)
        f=b;cut=[[S.P(f+wob[i]*.6-.02*j,i/n)+S.N(f,i/n)*(top(1)-.05+wob[i]-(T0*(.95 if k==K-1 else .42))*j/2) for i in range(n+1)] for j in range(3)]
        s.grid(cut,X('Plant3',('6f5a48'),1.6),shell=cy,roof=True)
        # strands lying flat, and a fine broken edge
        W=S.w(min(b,1));L=S.len/K
        for _ in range(int(W*L*380)):
            u=r.random();q=r.random();f=a+(b-a)*(.2+.75*q);p=S.P(f,u);N=S.N(f,u);d=(S.P(f+.04,u)-S.P(max(f-.02,0),u)).normalized();e=(d+N*r.uniform(.0,.035)+d.cross(N)*r.uniform(-.06,.06)).normalized()
            w=e.cross(N)*r.uniform(.007,.014);p=p+N*(top(.2+.75*q)+.008);s.poly([p-w,p+w,p+e*r.uniform(.3,.6)],[(0,1,2)],C(t[r.randrange(3)]),shell=cy,roof=True)
        for _ in range(int(W*80)):
            u=r.random();f=b;p=S.P(f,u);N=S.N(f,u);d=(p-S.P(f-.05,u)).normalized();p=p+N*(top(1)-r.uniform(.02,.12))-d*.1;e=(d+d.cross(N)*r.uniform(-.1,.1)-N*r.uniform(0,.1)).normalized();w=e.cross(N)*.011
            s.poly([p-w,p+w,p+e*r.uniform(.14,.26)],[(0,1,2)],C(t[r.randrange(3)]),shell=cy,roof=True)
def slab(s,c,m,th,N,cy):
    k=len(c);s.poly([p for p in c]+[p-N*th for p in c],[tuple(range(k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m,shell=cy,roof=True)
def shake(s,S,kind,cy):
    r=s.r;t=TINT[kind];under(s,S,cy,PLANK('4f3d36'),0);K=max(3,round(S.len/.3));mats=[X('Cord5',r_,.8) for r_ in (t[0],t[1],t[2])]+[X('Cord0',t[1],.8)]
    for k in range(K+1):
        f=k/K+.03;W=S.w(min(f,1));u=r.uniform(-.1,0) if W<1e9 else 0
        while u<1:
            w=r.uniform(.16,.36)/max(W,.4);a,b=max(0,u+.012/W),min(.9999,u+w-.012/W);u+=w
            if b-a<.06/max(W,.4):continue
            ln=r.uniform(.5,.58)/S.len;f1=min(f+r.uniform(-.015,.015)*.3/S.len*8,1.08);f0=max(0,f1-ln);N=S.N(min(f1,1),(a+b)/2);tilt=r.uniform(-.015,.015)
            c=[S.P(f0,a)+N*.03,S.P(f0,b)+N*.03,S.P(f1,b)+N*(.085+tilt),S.P(f1+r.uniform(-.02,.02)/S.len*2,a)+N*(.085-tilt)]
            slab(s,c,mats[r.choice((0,0,1,1,2,3))],.028,N,cy)
def rug(s,S,kind,cy):
    r=s.r;n=48;T=.2;under(s,S,cy,X('Plant4','9a7a68',.8),0);ph=r.uniform(0,6);g=lambda f,u:T+.035*sin(u*23+ph)*f+.03*sin(u*9+f*7)
    col=TINT[kind][1]
    rows=[[S.P(f,i/n)+S.N(f,i/n)*(g(f,(i%n)/n)*(1 if f<1.03 else .55)) for i in range(n+1)] for f in (0,.15,.3,.45,.6,.75,.88,.97,1.04,1.075)]
    s.grid(rows,('rug',) if kind!='dark' else ('rug','dark'),shell=cy,roof=True)
    e=[S.P(1.07,i/n)+S.N(1,i/n)*.06 for i in range(n+1)];s.tube(e,.085,ROPE('d96a91' if kind!='dark' else '8fb8d2'),7,False,shell=cy,roof=True)
    for i in range(0,n,2):
        p=e[i];s.tube([p+V((0,0,-.04)),p+V((r.uniform(-.03,.03),0,-r.uniform(.18,.3)))],[.022,.012],C('e7d2ad'),4,False,shell=cy,roof=True)
def leaf(s,S,kind,cy):
    r=s.r;t=TINT[kind];under(s,S,cy,PLANK('4f4438'),0);K=max(2,round(S.len/.5));mats=[X('Plant10',c,.9) for c in t]
    for k in range(K+1):
        f1=k/K+.05;W=S.w(min(f1,1));m=max(5 if W>2 else 3,round(W/.62));ln=.95/S.len
        for i in range(m):
            u=(i+(.5 if k%2 else 0)+r.uniform(-.06,.06))/m;hw=.43/max(W,.6);pts=[];N=S.N(min(f1,1),min(max(u,0),1));sc=r.uniform(.9,1.1);dl=r.uniform(-.01,.01)
            prof=((0,.12),(.2,.62),(.45,.95),(.68,1.),(.86,.78),(1.,.3));rows=[]
            for q,wd in prof:
                f=f1-ln+ln*q*1.02+dl;row=[]
                for x in (-1,-.5,0,.5,1):
                    uu=u+x*wd*hw*sc
                    if uu<0 or uu>1:
                        if (S.P(1,0)-S.P(1,1)).length<.05:uu%=1
                        else:uu=min(max(uu,0),1)
                    fx=f-(.10*ln*(x*x)*(q>.6));row.append(S.P(max(fx,0),uu)+S.N(min(max(f,0),1),uu)*(.03+.12*q*q+.035*(1-x*x)))
                rows.append(row)
            s.grid(rows,mats[r.choice((0,0,1,1,2))],shell=cy,roof=True)
            s.tube([rw[2]+N*.012 for rw in rows],[.016,.006],C('c9b98a'),4,False,shell=cy,roof=True)
F=dict(thatch=thatch,shake=shake,rug=rug,leaf=leaf)
H=next(c for c in vars(parts).values() if isinstance(c,type) and 'blades' in vars(c));old=H.blades
def blades(s,rows,kind,cy,dens=14,flip=False,L=.6):
    if not KIND or flip or s.h['n']==31:return old(s,rows,kind,cy,dens,flip,L)
    F[KIND](s,Surf(rows),kind,cy)
H.blades=blades
_tuft=H.tuft
def tuft(s,p,L,cols,d=None,shell=None,roof=True,n=4):
    if KIND and roof and n in(4,5,8,14) and s.h['n']!=31:return  # thatch ends go, plumes stay; 31 is the thatcher's own sheaf
    return _tuft(s,p,L,cols,d,shell,roof,n)
H.tuft=tuft

STRAW=dict(dark=('a8987f','8f806c','bcae93'),leaf=('a9a47c','8e8c66','c0b98c'),blade=('a0996f','878059','b8ae80'),muhly=('b79a92','9f7f7d','cbb0a3'))
_th=F['thatch']
def th(s,S,kind,cy):
    TINT_=TINT[kind];TINT[kind]=STRAW.get(kind,TINT_)
    _th(s,S,kind,cy);TINT[kind]=TINT_
F['thatch']=th
_g=H.gable
def gable(s,x,y,z,w,d,h,kind='muhly',axis='x',ridge=1.,skew=0,sag=.2,dens=14,h2=None,m=None):
    _g(s,x,y,z,w,d,h,kind,axis,ridge,skew,sag,dens,h2,m)
    if KIND in('thatch','rug') and ridge<.97 and not m:
        T=(lambda a,b,c:(x+a,y+b,z+c)) if axis=='x' else (lambda a,b,c:(x-b,y+a,z+c));hh=h if h2 is None else h2;k=.3 if KIND=='thatch' else .2
        for e,q in ((-1,h),(1,hh)):
            for sd in(-1,1):
                P_=[]
                for j in range(6):
                    f=j/5*1.05;hw=w/2*(ridge+(1-ridge)*f);P_.append(T(e*(hw+k*.3)+skew*(1-f),sd*(d/2*(f-.08*sin(pi*min(f,1)))+k*.3),q*(1-f)+k*.75))
                if KIND=='thatch':s.tube(P_,[.13,.16],C(STRAW.get(kind,TINT[kind])[1]),9,shell=y,roof=True);[s.tube([V(P_[i]).lerp(V(P_[i+1]),.4),V(P_[i]).lerp(V(P_[i+1]),.52)],.165,ROPE(),9,False,shell=y,roof=True) for i in range(5)]
                else:s.tube(P_,.1,ROPE('d96a91' if kind!='dark' else '8fb8d2'),7,shell=y,roof=True)
H.gable=gable
