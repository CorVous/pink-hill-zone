# blender -b -P repo.py -- <dir> <out> [houses] : for every prop that gets a new shape, dump the old pieces and the new ones, three detail levels
import sys,os,glob,importlib,pickle,time,random as _r
A_=sys.argv[sys.argv.index('--')+1:];D=A_[0];OUT=A_[1];ONLY=set(map(int,A_[2].split(','))) if len(A_)>2 else None
sys.path[:0]=[D,os.path.dirname(os.path.abspath(__file__))]
import wk
from wk import *
if D.endswith('sd'):
    _g=wk.ground
    def ground(n):
        try:return _g(n)
        except Exception:return np.zeros((61,61))
    wk.ground=ground
import wbase,shapes as X_
from shapes import *
from mathutils.geometry import tessellate_polygon
K_=wk.K
def src():
    f=sys._getframe(2)
    while f:
        n=os.path.basename(f.f_code.co_filename)
        if n[0]=='q' and n.endswith('.py'):return n[:-3],f.f_lineno
        f=f.f_back
    return '?',0
_i=K_.__init__
def init(s,l,n):_i(s,l,n);s.recs=[];s.new=False;s.sup=False;s.src=[]
K_.__init__=init
_p=K_.poly
def poly(s,*a,**k):
    i=len(s.I);r=_p(s,*a,**k)
    if not s.new:del s.src[i:];s.src+=[src()]*(len(s.I)-i)
    return r
K_.poly=poly
_e=K_._T.__exit__
def ex(f,*e):
    a=f.n[0]
    for r in f.s.recs:
        if r['at']>=a:
            for i,(m,p,*q) in enumerate(r['new']):r['new'][i]=(m,[f.M@v for v in p],*q)
    return _e(f,*e)
K_._T.__exit__=ex
def build(s,fn,*a,**k):
    keep=(s.I,s.col,s.lights,s.hint,s.two,s.r.getstate(),s.rr.getstate());s.I=[];s.col=[];s.lights=[];s.hint=None;s.two=False;s.new=True
    try:fn(s,*a,**k);return s.I
    finally:s.new=False;s.I,s.col,s.lights,s.hint,s.two=keep[:5];s.r.setstate(keep[5]);s.rr.setstate(keep[6])
def rec(s,tag,at,old,shade,new):
    if new or old:s.recs.append(dict(tag=tag,at=at,old=old,shade=shade,new=new,src=s.src[at] if at<len(s.src) else ('?',0)))
def wrap(tag,oldf,newf,pick=None,when=None):
    def g(s,*a,**k):
        if not isinstance(s,K_) or s.sup:return oldf(s,*a,**k)
        if s.new:return newf(s,*a,**k) if pick is None else oldf(s,*a,**k)
        if when and not when(s,*a,**k):return oldf(s,*a,**k)
        i=len(s.I);s.recs=[r for r in s.recs if r['at']<i];s.sup=pick is None
        try:o=oldf(s,*a,**k)
        finally:s.sup=False
        R=range(i,len(s.I))
        if len(R):rec(s,tag,i,[j for j in R if pick is None or pick(s,s.I[j],a,k)],list(R),build(s,newf,*a,**k))
        return o
    return g
def meth(n,newf,pick=None,when=None):setattr(K_,n,wrap(n,getattr(K_,n),newf,pick,when))
isC=lambda m,*n:m[0]=='x' and m[1] in n
# --- whole props
def pot2(s,x,y,z=0,c='r',S=.6):                     # on a stove it stands clear of the pipe
    d=getattr(s,'_st',None)
    if d is None and s.hn==48 and .825<z<.84:import welcome as w;d=w.frame(2.75)[2]
    if d is None:return X_.pot(s,x,y,z,c,S)
    X_.pot(s,x+d.x*.31*S,y+d.y*.31*S,z,c,S*.8)
meth('pot',pot2)
for n in('boot','pegs','sack','drum','bell','toy','scope','slate'):meth(n,getattr(X_,n))
for n in('loaf','pair','cup','stool_'):
    w=wrap(n,getattr(wk,n),getattr(X_,n));setattr(wk,n,w)
    for q in('welcome',):
        if q in sys.modules and hasattr(sys.modules[q],n):setattr(sys.modules[q],n,w)
def pool2(s,x,y,z=.04,R=1.5,c='t',sy=.7,stones=True):      # the ground rose through the water here
    h=.22;s.rev(x,y,z-.3,[(R*1.18,0),(R*1.1,.32+h),(R*1.03,.35+h),(R*.97,.3+h),(R*.95,.15+h)],ROOT('6b4658'),sy);liquid(s,x,y,z+h,R*.985,WATER(c)[1],sy)
meth('pool',pool2,None,lambda s,*a,**k:s.hn in(1,12))
# --- parts of props
def new_stove(s,x,y,rot,top=4.,z=0.,S=1.,pot_='b',c='a85f46',pipe=True):
    d=V((sin(rad(rot)),-cos(rad(rot)),0));t=V((cos(rad(rot)),sin(rad(rot)),0));m=V((x,y,z))+d*.385*S+UP*(.33*S)
    fire(s,m,t,d,S,S)
def fire(s,m,t,d,sw_,sh_):
    S=sw_;P=lambda a,b,f,k=1.:m+t*(a*sw_*k)+UP*(b*sh_*k)+d*f;face(s,[P(.15*cos(q*pi/5),.13*sin(q*pi/5),.036) for q in range(10)],d,SM('1e1216'))
    if s.l==0:
        for u,h,w,f,c in((-.06,.13,.045,.041,'ff7a2a'),(.055,.15,.05,.041,'ff7a2a'),(0,.2,.06,.045,'ff9a3a'),(-.005,.12,.034,.05,'ffd070')):face(s,[P(u-w*.5,-.1,f),P(u+w*.5,-.1,f),P(u+w,-.1+h*.35,f),P(u+w*.45,-.1+h*.7,f),P(u+w*.1,-.1+h,f),P(u-w*.5,-.1+h*.6,f),P(u-w,-.1+h*.3,f)],d,('e',c,1.))
        for a,b,h in((-.12,.1,-.095),(-.1,.125,-.07)):s.tube([P(a,h,.05),P(b,h+(-.02 if a<-.11 else .015),.062)],.019*S,BARK('7c4a33'),6,False)
    elif s.l==1:face(s,[P(-.08,-.1,.044),P(.08,-.1,.044),P(.09,0,.044),P(0,.1,.044),P(-.09,0,.044)],d,('e','ff9a4a',1.))
    else:face(s,[P(-.08,-.1,.044),P(.08,-.1,.044),P(0,.1,.044)],d,('e','ff9a4a',1.))
meth('stove',new_stove,lambda s,I,a,k:I[0][0]=='e')
_os=K_.stove
def st_(s,x,y,rot,*a,**k):
    s._st=V((sin(rad(rot)),-cos(rad(rot)),0))
    try:return _os(s,x,y,rot,*a,**k)
    finally:s._st=None
K_.stove=st_
def new_chest(s,x,y,rot,z=0.,c='pv',w=.85):
    if s.l>1:return
    r=rot+2;g=Fr(x,y,r);m=SM('4a4038')
    for u in(-.31,.31):s.box(*g(u*w,0,0)[:2],z+.021,.045,.412,.4,m,r);s.box(*g(u*w,0,0)[:2],z+.421,.045,.452,.056,m,r)
    if s.l:return
    s.box(*g(0,-.226,0)[:2],z+.33,.09,.02,.13,SM('cf9a32'),r);p=g(0,-.238,z+.355);torus(s,p,(g(.022,0,0)-g(0,0,0)),UP*.024,.006,SM('6e4a1c'),9,4)
    for u in(-1,1):s.tube([g(u*w*.5,-.09,z+.29),g(u*(w*.5+.04),-.06,z+.25),g(u*(w*.5+.04),.06,z+.25),g(u*w*.5,.09,z+.29)],.013,ROPE('b08458'),5)
meth('chest',new_chest,lambda s,I,a,k:False)
def new_basket(s,x,y,z=0,c='g',fill=None,S=.6):
    if not fill:return
    plum=s.hn%200==39
    for i in range(7):
        r=0 if i==6 else S*.29;px,py,pz=x+r*sin(i),y+r*cos(i),z+S*(.7+(.09 if i==6 else 0))
        if plum:orb(s,px,py,pz,S*.19,SM(mix(fill,'7a1f3a',.4)),.95,8,6);s.tube([(px,py,pz+S*.16),(px+.01,py,pz+S*.27)],.007,BARK(),4,False)
        else:
            orb(s,px,py,pz,S*.19,WOOL(fill),1,9,6)
            if s.l==0:
                for q in(.3,1.9):torus(s,(px,py,pz),V((sin(i+q),cos(i+q),.3)).normalized()*S*.193,V((cos(i+q),-sin(i+q),.5)).normalized()*S*.193,.008,ROPE(fill),12,3)
meth('basket',new_basket,lambda s,I,a,k:I[0][0]=='c')
def lineq(a,b,sag,n):A,B_=V(a),V(b);return (B_-A).normalized(),[A.lerp(B_,f)-V((0,0,sag*4*f*(1-f))) for f in((i+.5)/n for i in range(n))]
def new_line(s,a,b,n=5,cols='w',size=.6,sag=.5,long=1.1,kind='cloth'):
    d,Q=lineq(a,b,sag,n);out=V((d.y,-d.x,0)).normalized()
    for i,q in enumerate(Q):
        c=cols[i%len(cols)]
        if kind=='glove':
            rot=math.degrees(math.atan2(d.y,d.x))+(18 if i%2 else -14);g0=Fr(q.x,q.y,rot);glove(s,lambda u,v,w:g0(u,v,w),q.z+.02,size*1.45,COL.get(c,c))
            if s.l==0:s.box(q.x,q.y,q.z-.03,.022,.075,.07,PLANK('d9b98a'),rot)
        elif kind=='cloth':
            w=size/2;m,k=s.q(7,3,1),s.q(4,2,1);H=size*long;rows=[[q+d*(-w+size*u/m)*(1-.05*v/k)-UP*(H*v/k-(.03*size*sin(pi*u/m) if v==0 else 0)*-1)+out*(.035*size*sin(u*1.9+i*2)*(.3+v/k)+.06*(v/k)**2) for u in range(m+1)] for v in range(k+1)]
            s.two=True;s.grid(rows,CLOTH(c));s.two=False
            if s.l==0:
                for e in(-.42,.42):p=q+d*size*e;s.box(p.x,p.y,p.z-.045,.02,.045,.085,PLANK('d9b98a'),math.degrees(math.atan2(d.y,d.x)))
meth('line',new_line,lambda s,I,a,k:I[0][0]=='c' if k.get('kind')=='glove' else I[0]==CLOTH(I[0][2]) if I[0][0]=='x' else False,lambda s,*a,**k:k.get('kind','cloth') in('cloth','glove'))
def new_darn(s,x,y,z,S=1.,cols='gc'):
    n=9;P=lambda u:S/2*math.sqrt(max(.1,1-(2*u/S)**2))
    for i in range(n):
        u=(i/(n-1)-.5)*S*.96;k=P(u);s.tube([(x+u,y+.03,z-k),(x+u,y+.03,z+k)],.017,WOOL(cols[0]),5,False);s.tube([(x-k+2*k*j/12,y+.03+.02*cos(pi*(j+i)),z+u) for j in range(13)],.016,WOOL(cols[1]),5,False)
    torus(s,(x,y+.03,z),(S*.53,0,0),(0,0,S*.53),.028,ROPE('a5362f'),22,6)
meth('darn',new_darn)
# --- things made straight from boxes, discs and tubes
SKIPL={('qc',218)}
_b,_d,_t,_r2=K_.box,K_.disc,K_.tube,K_.rev
def box(s,x,y,z,w,d,h,m,rot=0,*a,**k):
    i=len(s.I);r=_b(s,x,y,z,w,d,h,m,rot,*a,**k)
    if not s.new and not s.sup and isC(m,'Plant4','Plant5') and min(w,d)>=.12 and .02<h<=.55 and src() not in SKIPL:
        s.recs=[q for q in s.recs if q['at']<i];rec(s,'fold',i,list(range(i,len(s.I))),list(range(i,len(s.I))),build(s,fold,x,y,z,w,d,h,m,rot))
    return r
def disc(s,x,y,z,r,m,sy=1,*a,**k):
    i=len(s.I);o=_d(s,x,y,z,r,m,sy,*a,**k)
    if not s.new and not s.sup and (m[0]=='water' or isC(m,'Cord4') and m[3]==.6):
        s.recs=[q for q in s.recs if q['at']<i];rec(s,'liquid',i,list(range(i,len(s.I))),list(range(i,len(s.I))),build(s,liquid,x,y,z,r,m[1] if m[0]=='water' else m[2],sy))
    return o
def stream(s,p,r):
    p=[V(q) for q in p];k=s.q(9,5,3);P=smooth(p,4) if len(p)>2 else p;f=lambda t:P[int(t*(len(P)-1))].lerp(P[min(len(P)-1,int(t*(len(P)-1))+1)],t*(len(P)-1)%1);d=(p[-1]-p[0]).normalized();e=(UP.cross(d) if abs(d.z)<.95 else V((1,0,0))).normalized();g=e.cross(d)
    for j,c in enumerate(('8fc4dc','c4e4ee','a4d2e4')[:s.q(3,2,1)]):
        ph=j*2.1;s.tube([f(i/k)+(e*cos(ph+3*i/k)+g*sin(ph+3*i/k))*r*(.35+.75*i/k) for i in range(k+1)],[r*.62,r*.5,r*.42],SM(c),6,False)
def tube(s,pts,r,m,*a,**k):
    i=len(s.I);o=_t(s,pts,r,m,*a,**k)
    if s.new or s.sup:return o
    f=None
    if m[0]=='water':f=(stream,pts,max(r) if isinstance(r,(list,tuple)) else r)
    elif isC(m,'Plant5') and len(pts)==5 and (V(pts[0])-V(pts[-1])).length<1e-4 and not isinstance(r,(list,tuple)):
        q=[V(p) for p in pts];L_=q[0].z-min(p.z for p in q);f=(hank,q[0]+UP*.02,L_*1.02,L_/.62,m[2],q[1]-q[3])
    if f:s.recs=[q for q in s.recs if q['at']<i];rec(s,'water' if m[0]=='water' else 'hank',i,list(range(i,len(s.I))),list(range(i,len(s.I))),build(s,*f))
    return o
def rev(s,x,y,z,prof,m,*a,**k):
    i=len(s.I);o=_r2(s,x,y,z,prof,m,*a,**k)
    if not s.new and not s.sup and m[0]=='c' and list(prof)==[(.07,0),(.11,.14)]:
        s.recs=[q for q in s.recs if q['at']<i];rec(s,'cup',i,list(range(i,len(s.I))),list(range(i,len(s.I))),build(s,cup,x,y,z,m[1]))
    return o
K_.box,K_.disc,K_.tube,K_.rev=box,disc,tube,rev
# --- the sheds' own
cl=lambda c:COL.get(c,c)
def prism(s,pts,t,n,m):
    """a flat outline pts, thickness t along n; m its colour"""
    n=V(n).normalized();a=[V(p)-n*t/2 for p in pts];b=[V(p)+n*t/2 for p in pts];face(s,b,n,m);face(s,a,-n,m);c=sum(a+b,V())/len(a+b);h=s.hint;s.hint=lambda q:q-c
    for i in range(len(a)):j=(i+1)%len(a);s.poly([a[i],a[j],b[j],b[i]],[(0,1,2,3)],m)
    s.hint=h
def spade(s,B,T,e,k=1.):
    """blade down at B, grip at T"""
    B,T,e=V(B),V(T),V(e).normalized();d=(T-B).normalized();n=e.cross(d).normalized();st=SM('77727c')
    if s.l:prism(s,[B-e*.1*k,B+e*.1*k,B+e*.11*k+d*.28*k,B-e*.11*k+d*.28*k],.02,n,st);return
    rows=[]
    for q,w in((0,.025),(.03,.07),(.09,.1),(.2,.108),(.29,.106)):rows.append([B+e*w*k*u+d*q*k+n*(.03*u*u-.012)*k for u in(-1,-.5,0,.5,1)])
    s.two=True;s.grid(rows,st);s.two=False;s.tube([B+d*.16*k,B+d*.44*k],[.012*k,.026*k],st,7,False);s.tube([B+d*.29*k-e*.106*k,B+d*.29*k+e*.106*k],.009*k,st,5,False)
    for u in(-1,1):s.tube([T-d*.1*k,T-d*.05*k+e*u*.045*k,T+d*.03*k+e*u*.06*k],.012*k,BARK('b5845c'),5,False)
    s.tube([T+d*.03*k-e*.07*k,T+d*.03*k+e*.07*k],.017*k,BARK('b5845c'),7,False)
def axe(s,p,d,f,k=1.):
    """head on a handle at p; d along the handle, f the way the edge points"""
    p,d,f=V(p),V(d).normalized(),V(f).normalized();f=(f-d*f.dot(d)).normalized();n=d.cross(f);st,ed=SM('5c5864'),SM('b9b8c2');h=s.hint
    A=[(-.07,.045,.032),(.03,.04,.03),(.1,.065,.017),(.15,.1,.008)];s.hint=None
    R=[[p+f*u*k+d*w*a*k+n*t*b*k for a,b in((-1,-1),(1,-1),(1,1),(-1,1))] for u,w,t in A];c=p+f*.04*k;s.hint=lambda q:q-c
    for i in range(3):
        for j in range(4):q=(j+1)%4;s.poly([R[i][j],R[i][q],R[i+1][q],R[i+1][j]],[(0,1,2,3)],st if i<2 else ed)
    s.poly(R[0],[(0,1,2,3)],st);s.hint=None
    m=[p+f*.185*k+d*a*k for a in(-.11,-.04,.04,.11)];m[1]+=f*.02*k;m[2]+=f*.02*k;s.hint=lambda q:q-c
    for sd in(-1,1):s.poly([p+f*.15*k-d*.1*k+n*sd*.008*k,p+f*.15*k+d*.1*k+n*sd*.008*k]+m[::-1],[(0,1,2,3,4,5)],ed)
    s.hint=h
def shed(s,kind,arg,g,rot,u):
    L=s.l;A=lambda a,b=-.3:g(u+a,b);n=len(arg);e=V((*g(1,0),0))-V((*g(0,0),0));F_=V((*g(0,-1),0))-V((*g(0,0),0))
    if kind=='sacks':
        for i,c in enumerate(arg):sack(s,*A(.3+.56*i,-.34),0,cl(c),.56,1.2)
    elif kind=='drums':
        for i,c in enumerate(arg):drum(s,*A(.36+.7*i,-.36),0,cl(c),.34-.05*(i%3),.6-.08*(i%2))
    elif kind=='nets':
        for i,c in enumerate(arg):netheap(s,*A(.45+.86*i,-.44),cl(c))
    elif kind=='cushions':
        m=s.q(5,3,1);h=.8/m
        for i in range(m):
            if L<2:cushion(s,*A(.36+.03*((i*2)%3-1),-.34),h*i*.98-.004,.66,.56,h*1.16,cl(arg[i%n]),rot+7*((i*2)%3-1))
            else:s.box(*A(.36,-.34),0,.6,.5,.78,WOOL(cl(arg[0])),rot)
    elif kind=='spools':
        for i,c in enumerate(arg):
            x,y=A(.24+.44*i,-.28);w=PLANK('b5845c');cyl(s,x,y,0,.195,.045,w,16);s.rev(x,y,.045,[(.075,0),(.165,.05),(.172,.25),(.165,.45),(.075,.5)] if L==0 else [(.16,0),(.16,.5)],X('Plant3',cl(c),.45),n=16);cyl(s,x,y,.545,.195,.045,w,16,bot=L==0)
            if L==0:face(s,[(x+.05*sin(t),y-.05*cos(t),.593) for t in(2*pi*q/10 for q in range(10))],UP,SM('241a1c'));s.tube([(x+.168*sin(i+q*.45),y-.168*cos(i+q*.45),.42-.035*q) for q in range(4)]+[(x+.26*sin(i+1.6),y-.26*cos(i+1.6),.02),(x+.3*sin(i+2),y-.3*cos(i+2),.012)],.008,ROPE(cl(c)),4)
    elif kind=='tools':
        if L==2:return
        for i,c in enumerate(arg):
            a=.16+.28*i;H_=dict(s=1.35,a=1.1,b=1.45,h=1.7,r=1.5,p=2.0,o=1.6,n=1.75)[c];B=V((*A(a,-.34),.02));T=V((*A(a+.04*(i%2),-.06),H_));d=(T-B).normalized();w=BARK('b5845c' if i%2 else '9a6a4c');F=lambda f,k:B.lerp(T,f)+e*k
            s.tube([B+d*(.2 if c in'so' else 0),T],[.021,.018],w,6,False)
            if c=='s':spade(s,B,T,e,1.1)
            elif c=='o':prism(s,[B-e*.05,B+e*.05,B+e*.09+d*.1,B+e*.085+d*.34,B+e*.02+d*.46,B-e*.02+d*.46,B-e*.085+d*.34,B-e*.09+d*.1],.026,e.cross(d),PLANK('b5845c'))
            elif c=='a':axe(s,F(.93,0),d,e,1.15)
            elif c=='b':
                p=B
                if L==0:
                    for q in range(16):t=q*2.4;r=.028+.02*(q%3);s.tube([p+d*.32+V((sin(t),cos(t),0))*r*.5,p+V((sin(t)*r*2.3,cos(t)*r*2.3,-.018))],[.012,.007],WICK('d6a24a'),4,False)
                    for q in(.25,.3):torus(s,p+d*q,e*.047,e.cross(d)*.047,.009,ROPE('a5362f'),9,4)
                else:s.tube([p+d*.33,p],[.03,.11],WICK('d6a24a'),7,False)
            elif c=='h':s.tube([F(.93,0),F(1.0,0),F(1.035,.07),F(1.0,.14),F(.93,.13)],[.02,.017,.015,.013,.006],SM('5c5864'),6)
            elif c=='r':
                n_=e.cross(d);n_=n_ if n_.dot(F_)>0 else -n_;s.tube([B-e*.2+d*.03,B+e*.2+d*.03],.017,w,6,False)
                if L==0:
                    for q in range(8):p=B+e*(-.185+.053*q)+d*.03;s.tube([p,p+n_*.09-d*.01],[.009,.005],w,4,False)
                    for q in(-1,1):s.tube([B+e*q*.12+d*.03,B+d*.24],.008,w,4,False)
            elif c=='n':
                o=T+V((0,0,.2));torus(s,o,e*.19,UP*.2,.014,BARK('b5845c'),14,5)
                if L==0:
                    f=lambda r,t,dp:o+e*.19*r*sin(t)+UP*.2*r*cos(t)+F_*dp
                    for w_ in(-1,1):
                        for q in range(9):t=2*pi*q/9;s.tube([f(1,t,0),f(.88,t+w_*.25,.13),f(.62,t+w_*.5,.25),f(.12,t+w_*.7,.33)],.005,ROPE('e7d2ad'),3,False,caps=False)
            if c in'phb' and L==0:s.tube([T-d*.12,T-d*.04],.024,ROPE('a5362f'),6,False)
    elif kind=='cage':
        for i,c in enumerate(arg):
            x,y=A(.34+.64*i,-.36);w=BARK('d9b98a' if c in 'a' else c);cyl(s,x,y,0,.275,.05,PLANK('93684a'),14);m=s.q(14,7,4);P=lambda t,r,h:(x+r*sin(t),y+r*cos(t),h)
            for j in range(m):t=2*pi*j/m;s.tube([P(t,.25,.04),P(t,.25,.44),P(t,.2,.58),P(t,.1,.675),P(t,.02,.7)] if L==0 else [P(t,.25,.04),P(t,.25,.44),P(t,.02,.7)],.0075 if L==0 else .012,w,4,False,caps=False)
            if L<2:
                for h in((.06,.25,.44) if L==0 else (.44,)):torus(s,(x,y,h),(.25,0,0),(0,.25,0),.01,w,16,4)
            if L==0:torus(s,(x,y,.755),e*.045,UP*.05,.009,w,10,4);orb(s,x,y,.7,.03,w,.7,7,4);s.tube([(x-.16,y,.2),(x+.16,y,.2)],.011,BARK(),5,False);moth(s,(x+.02,y,.222),.9)
    elif kind=='slates':
        w=.95
        for i in range(s.q(4,2,1)):
            q=(.05*(i%2),-.08-.075*i);W_,H_=w*(.9-.08*i),.95-.1*i;x,y=A(w/2+q[0],q[1]);s.box(x,y,.02,W_,.022,H_-.02,SM('2c2838'),rot)
            if L==0:
                for zz in(0,H_-.02):s.box(x,y,zz,W_+.05,.04,.04,PLANK('b5845c'),rot)
                for sd in(-1,1):s.box(*A(w/2+q[0]+sd*W_/2,q[1]),.03,.04,.038,H_-.05,PLANK('b5845c'),rot)
        if L==0:W_=w*.66;script(s,V((*A(w/2+.05-W_*.43,-.3075-.012),.58)),e,UP,F_,W_*.86,.5,6,SM('f1eadc'),int(s.hn),.0045)
    elif kind=='pipes':
        W5=s.hn%200==41
        for i in range(n*2):
            a=.1+.17*i;h=1.9-.13*i+.05*(i%2)
            if not(L<2 or i%2==0):continue
            c=('c9a070','b98a50','b5845c')[i%3];B,T=V((*A(a,-.26),0)),V((*A(a,-.07),h));d=(T-B).normalized();n_=e.cross(d).normalized();n_=n_ if n_.dot(F_)>0 else -n_
            s.tube([B,T],.058 if L<2 else .1,REED(c),s.q(10,6,4),False,caps=False)
            if L==0:
                for q in(0,.28,.62,1.):torus(s,B.lerp(T,q)+d*(.012 if q==0 else -.004),e*.059,n_*.059,.009,BARK('8a5a46'),12,4)
                face(s,[T-d*.02+e*.056*sin(t)+n_*.056*cos(t) for t in(2*pi*q/10 for q in range(10))],d,SM('1c1418'))
                if W5:
                    for q in range(6):ell(s,B.lerp(T,.68-.055*q)+n_*.054,e*.013,d*.017,n_*.008,SM('1c1418'),7,4)
                    ell(s,B.lerp(T,.9)+n_*.053,e*.026,d*.022,n_*.01,SM('1c1418'),4,4)
    elif kind=='hanks':
        if L==2:return
        for i,c in enumerate(arg):a=.2+.32*i;s.tube([(*A(a,.02),1.98),(*A(a,-.15),2.01)],.018,BARK(),5,False);hank(s,V((*A(a,-.1),1.985)),.68+.05*(i%2),1.12,cl(c),e)
    elif kind=='coils':
        for i,c in enumerate(arg):
            a=.28+.5*i
            if L<2:wallcoil(s,V((*A(a,-.075),1.65)),e,F_,cl(c))
            else:torus(s,V((*A(a,-.075),1.65)),e*.22,UP*.24,.05,ROPE(cl(c)),7,4)
    elif kind=='gloves':
        if L:return
        x0,x1=A(.02,-.09),A(.2*n+.04,-.09);s.tube([(*x0,1.845),(*x1,1.845)],.008,ROPE('e7d2ad'),4,False)
        for i,c in enumerate(arg):g0=lambda p,v,w,a=.12+.2*i:V((*A(a+p*(1 if i%2 else -1)*.92,-.09-v),w));glove(s,g0,1.85,.4,cl(c));s.box(*A(.12+.2*i,-.09),1.81,.02,.075,.065,PLANK('d9b98a'),rot)
    elif kind=='map':
        if L:return
        s.box(*A(.6,-.02),1.25,1.1,.012,.75,CLOTH('ecdcb8'),rot);P=lambda a,h,o=.034:V((*A(.05+1.1*a,-o),1.25+.75*h));k=SM('6e4028')
        for h in(0,1):s.tube([P(-.03,h,.03),P(1.03,h,.03)],.02,BARK('b5845c'),7,False)
        s.tube([P(.07,.3),P(.16,.52),P(.12,.72),P(.3,.86),P(.52,.8),P(.7,.88),P(.9,.72),P(.86,.46),P(.93,.26),P(.7,.12),P(.42,.17),P(.24,.12),P(.07,.3)],.0065,SM('3a5a8a'),3,caps=False)
        for a,h in((.3,.66),(.38,.7),(.34,.6)):s.tube([P(a-.045,h-.05),P(a,h+.05),P(a+.045,h-.05)],.006,k,3,False)
        for j in range(9):t=j/8;p=P(.2+.52*t,.3+.16*sin(t*5)+.12*t);q=P(.2+.52*t+.03,.3+.16*sin(t*5+.3)+.12*t);s.tube([p,q],.006,SM(cl(arg[0])),3,False)
        for a,h,c in((.6,.62,'a5362f'),(.7,.68,'2f9d98'),(.62,.3,'d6a032')):face(s,[P(a-.03,h-.04),P(a+.03,h-.04),P(a+.03,h+.02),P(a,h+.07),P(a-.03,h+.02)],F_,SM(c))
        for q in(-1,1):s.tube([P(.79-.03,.5+q*.045),P(.79+.03,.5-q*.045)],.009,SM('a5362f'),3,False)
        s.tube([P(.88,.08),P(.88,.22)],.006,k,3,False);face(s,[P(.86,.19),P(.9,.19),P(.88,.26)],F_,SM('a5362f'))
        for a,h in((.02,.96),(.98,.96)):p=P(a,h,.03);orb(s,p.x,p.y,p.z,.016,SM('a5362f'),1,6,4)
KW={'low':('sacks','drums','nets','cushions','spools','tools','cage','slates','pipes'),'high':('hanks','coils','gloves','map')}
if os.path.exists(D+'/shedkit.py'):
    import shedkit
    for f in('low','high'):
        o=getattr(shedkit,f);w={k:wrap('shed_'+k,o,shed) for k in KW[f]}
        setattr(shedkit,f,(lambda o,w:lambda s,kind,arg,*a:w.get(kind,o)(s,kind,arg,*a))(o,w))
    for n in('loaf','pair','cup','stool_'):
        if hasattr(shedkit,n):setattr(shedkit,n,getattr(wk,n))
# --- one-offs, by the line that made them
bb=lambda P:(V([min(p[i] for p in P) for i in range(3)]),V([max(p[i] for p in P) for i in range(3)]))
def groups(I,n):return [[p for it in I[i:i+n] for p in it[1]] for i in range(0,len(I),n)]
mid=lambda P:sum(bb(P),V())/2
def each(n,f):return lambda s,I:[f(s,mid(P),bb(P),k) for k,P in enumerate(groups(I,n))]
def fluff(s,c,b,k):
    r=max((b[1]-b[0]).x/2,.03)
    for q in range(4 if r>.05 else 2):a=k+q*2.2;z=r*(.5 if q else .72);orb(s,c.x+r*.62*sin(a)*(q>0),c.y+r*.62*cos(a)*(q>0),z-.012,r*(.55 if q else .8),WOOL('fbf6ea'),.9,6,4)
def ear(s,I):
    rim=max((it for it in I if isC(it[0],'Plant3')),key=lambda it:len(it[1]));b=bb(rim[1]);t=V((.7,-.7,0)).normalized();d=V((-.6,-.6,.25)).normalized();o=(b[0]+b[1])/2-t*.2025;m,p,k=REED('c98f6c'),SM('d98a86'),s.q(22,12,8)
    def O(a,f=1.,dp=0.):
        c=cos(a);w=(1.12+.28*c);return o+t*(w*sin(a)*f)+UP*((1.5*c if c>0 else 1.62*c)*f)+d*dp
    s.two=True;R=((1.,.0),(.86,-.13),(.62,-.27),(.34,-.36),(.02,-.4));s.grid([[O(2*pi*i/k,f,dp) for i in range(k)] for f,dp in R],p,True);s.two=False
    s.tube([O(-2.45+5.35*i/(k),1.0,.02) for i in range(k+1)],[.1,.2,.21,.2,.17,.2,.14],m,9);s.tube([O(2.75,1.,.0),O(3.14,1.02,.0),O(3.65,.98,.0),O(3.95,.9,.02)],[.18,.24,.2,.08],m,9)
    if s.l<2:
        P=lambda a,b_,dp:o+t*a+UP*b_+d*dp
        s.tube([P(.5,.95,-.1),P(.72,.45,-.1),P(.6,-.1,-.12),P(.3,-.6,-.12),P(-.05,-.75,-.1)],[.07,.13,.14,.13,.07],m,8);s.tube([P(.0,1.0,-.12),P(.4,.7,-.13),P(.66,.3,-.12)],[.05,.1,.1],m,7);ell(s,P(-.62,-.28,-.02),t*.2,UP*.3,d*.17,m,9,6);ell(s,P(-.1,-.2,-.31),t*.34,UP*.42,d*.06,SM('2a1420'),12,5)
def banner(s,I):
    for it in I[::2]:
        P=it[1];T=tessellate_polygon([P]);s.two=True;s.hint=lambda c:V((0,-1,0));s.poly(P,[tuple(f) for f in T],it[0]);s.hint=None;s.two=False
def painted(s,I):
    for k,it in enumerate(I[::2]):
        b=bb(it[1]);x,y,z=(b[0].x+b[1].x)/2,b[0].y-.018,b[0].z;R=lambda a,c,w,h,m,dy=0.:face(s,[(x+a-w/2,y-dy,z+c),(x+a+w/2,y-dy,z+c),(x+a+w/2,y-dy,z+c+h),(x+a-w/2,y-dy,z+c+h)],V((0,-1,0)),m)
        R(-.12 if k%2 else .1,.0,.22,.4,CLOTH('b5623c'))
        for a,c in((-.2,.58),(.2,.58),((.24,.2) if k%2 else (-.22,.2))):
            R(a,c,.2,.2,CLOTH('f2c04a'))
            if s.l==0:R(a,c+.09,.2,.02,CLOTH('3d2c55'),.012);R(a,c,.02,.2,CLOTH('3d2c55'),.012)
        if s.l<2:s.two=True;s.poly([(x-.56,y-.01,z+.78),(x,y-.01,z+1.34),(x+.56,y-.01,z+.78),(x+.44,y-.01,z+.78),(x,y-.01,z+1.2),(x-.44,y-.01,z+.78)],[(0,1,4,5),(1,2,3,4)],CLOTH('d96a91'));s.two=False
def headline(s,I):
    for k,P in enumerate(groups(I,6)):b=bb(P);w=b[1].x-b[0].x;h=.36;script(s,V((b[0].x,b[1].y+.031,(b[0].z+b[1].z)/2+h/2)),V((1,0,0)),UP,V((0,-1,0)),w*1.3,h,1,ROPE('f2c04a'),k+3,.03 if s.l<2 else .04)
def skeincase(s,I):
    x,y=3.75,-2.95;w=BARK('d6a032')
    for u in(-.33,.33):
        for v in(-.23,.23):s.tube([(x+u,y+v,.94),(x+u,y+v,1.66)],.022,w,6,False)
    s.box(x,y,1.655,.8,.6,.05,PLANK('6b4658'));s.rev(x,y,1.705,[(.3,0),(.2,.07),(.05,.12),(.004,.16)],PLANK('6b4658'),n=12);s.tube([(x,y,1.66),(x,y,1.57)],.014,BARK(),5,False);hank(s,V((x,y,1.6)),.56,1.15,'b4aeb4')
def button(s,c,b,k):
    m=SM('d9a531');n=s.q(24,12,8);O=lambda r,dy:[c+V((r*sin(2*pi*i/n),dy,r*cos(2*pi*i/n))) for i in range(n)]
    loft(s,[O(.17,.02),O(.185,.0),O(.17,-.025),O(.14,-.03)],m);h=s.hint;s.hint=lambda q:V((0,-1,0));s.grid([O(.14,-.03),O(.125,-.0145)],m,True);s.hint=h;face(s,O(.127,-.0145),V((0,-1,0)),m);loft(s,[O(.17,.02),O(.16,.03)],m,None,m)
    if s.l==0:
        for u in(-.04,.04):
            for v in(-.04,.04):face(s,[c+V((u+.02*sin(t),-.017,v+.02*cos(t))) for t in(2*pi*i/8 for i in range(8))],V((0,-1,0)),SM('3a2414'))
        for u in(-.04,.04):s.tube([c+V((u,-.02,-.04)),c+V((u,-.028,0)),c+V((u,-.02,.04))],.01,ROPE('a5362f'),5,False)
    s.tube([c+V((0,-.01,.04)),c+V((0,-.02,.2))],.014,ROPE('a5362f'),5,False)
def note(s,c,b,k):
    m=SM('241a33');u=V((1,0,.38)).normalized();o=c-UP*.055;ell(s,o,u*.2,V((0,.1,0)),V((-u.z,0,u.x))*.135,m,12,7);t=o+V((.175,0,.05));s.tube([t,t+UP*.85],.022,m,6,False)
    if s.l<2 and k%3!=2:
        for q in range(1+k%2):e=t+UP*(.85-.16*q);s.two=True;s.poly([e,e+V((.09,0,-.13)),e+V((.2,0,-.24)),e+V((.19,0,-.42)),e+V((.14,0,-.28)),e-UP*.17],[(0,1,5),(1,4,5),(1,2,4),(2,3,4)],m);s.two=False
def mothbox(s,I):
    x,y,z=-1.75,-3.4,.85;w=PLANK('c98f4a');s.box(x,y,z,.36,.32,.03,w);s.box(x,y,z+.29,.36,.32,.03,w);s.box(x,y+.145,z+.03,.34,.02,.26,w)
    for u in(-.165,.165):
        for v in(-.145,.145):s.box(x+u,y+v,z+.03,.03,.03,.26,w)
    if s.l==0:
        for i in range(7):s.tube([(x-.12+.04*i,y-.15,z+.03),(x-.12+.04*i,y-.15,z+.29)],.004,SM('e7d2ad'),4,False)
        for u in(-1,1):
            for i in range(6):s.tube([(x+u*.17,y-.1+.04*i,z+.03),(x+u*.17,y-.1+.04*i,z+.29)],.004,SM('e7d2ad'),4,False)
        s.tube([(x-.1,y+.05,z+.03),(x-.02,y,z+.13),(x+.1,y-.02,z+.2)],[.012,.006],BARK(),5);moth(s,(x+.01,y-.01,z+.17),1.05)
    for a in(-1,1):s.two=True;s.poly([(x-.21,y+a*.2,z+.31),(x+.21,y+a*.2,z+.31),(x+.21,y,z+.43),(x-.21,y,z+.43)],[(0,1,2,3)],PLANK('8a5a46'));s.two=False
    for u in(-.18,.18):s.two=True;s.poly([(x+u,y-.18,z+.315),(x+u,y+.18,z+.315),(x+u,y,z+.425)],[(0,1,2)],w);s.two=False
def cellbeds(s,I):
    for k,P in enumerate(groups(I,6)):
        b=bb(P);c=(b[0]+b[1])/2;m=max((it for it in I[k*6:k*6+6]),key=lambda q:1)[0];g=Fr(c.x,c.y,0);w,d=b[1].x-b[0].x,b[1].y-b[0].y;z=b[0].z;s.box(c.x,c.y,z-.02,w+.03,d,.05,PLANK('93684a'));puff(s,g,w,d*.98,z+.01,.12,WOOL('f1eadc'));g2=Fr(c.x,c.y-.09,0);puff(s,g2,w+.02,d*.7,z+.05,.12,m);g3=Fr(c.x,c.y+.2,0);puff(s,g3,w*.7,.16,z+.1,.09,WOOL('e7d2ad'),5)
def sheafs(s,I):
    B=[it[1] for it in I if isC(it[0],'Plant5') and len(it[1])>12];R=_r.Random(4)
    for P in B:
        b=bb(P);c=(b[0]+b[1])/2;r=(b[1].x-b[0].x)/2*.92;n=s.q(34,14,7)
        for i in range(n):
            a=i*2.4;f=math.sqrt((i+.5)/n);o=V((c.x+r*.85*f*sin(a),c.y+r*.85*f*cos(a),b[1].z-.05));e=V((sin(a)*f*.75+R.uniform(-.1,.1),cos(a)*f*.75+R.uniform(-.1,.1),1)).normalized();L_=r*(1.5+R.random()*.6);col=('c26a92','eaa3bf','e7a0a8','a8537c')[i%4]
            s.tube([o,o+e*L_*.6,o+e*L_+V((sin(a)*f,cos(a)*f,-.25))*r*.35],[r*.07*(1 if s.l==0 else 1.7),r*.055,r*.008],WOOL(col),4)
def cradle(s,I):
    P=[p for it in I if isC(it[0],'Plant5') and len(it[1])>=20 and np.ptp([q[0] for q in it[1]])<.75 and np.ptp([q[2] for q in it[1]])<.2 and abs(min(q[2] for q in it[1])-.2)<.01 for p in it[1]]
    if not P:return
    c=mid(P);x,y=c.x,c.y
    for v in(-.17,.17):s.tube([(x-.5,y+v,.13),(x-.28,y+v,.035),(x,y+v,.005),(x+.28,y+v,.035),(x+.5,y+v,.13)],.024,BARK('b5845c'),6)
    if s.l==0:puff(s,Fr(x-.13,y,90),.3,.2,.3,.09,WOOL('f1eadc'),5);orb(s,x-.12,y,.42,.062,SM('b07a5a'),1,9,6);orb(s,x-.145,y,.43,.066,WOOL('d6a032'),.95,9,6);puff(s,Fr(x+.1,y,90),.4,.36,.28,.13,WOOL('d96a91'),6)
def axe28(s,I):
    b=bb([p for it in I if it[0][0]=='c' for p in it[1]]);q=V(((b[0].x+b[1].x)/2,(b[0].y+b[1].y)/2,b[0].z));h=q+V((0,0,.2));t=h+V((-.62,-.2,1.3));s.tube([h-(t-h)*.05,h.lerp(t,.5)+V((.05,0,0)),t],[.05,.038,.046],BARK('c49673'),8);axe(s,h,t-h,V((.45,.1,-1)),2.1)
def spades27(s,I):
    for k,P in enumerate(groups([i for i in I if i[0][0]=='c'],6)):c=mid(P);b=bb(P);u=c.x;B=V((u,-1.77,.02));T=V((u+.05,-1.35,1.35));spade(s,B,T,V((1,0,0)),1.15)
def hives(s,I):
    for k,P in enumerate(groups(I,6)):b=bb(P);c=mid(P);skep(s,c.x,c.y,b[0].z+.05,1.)
def bow92(s,I):bow(s,(1.9,-2.68,2.62),(1,-.15,0),(0,-1,0),1.0,WOOL('f1eadc'))
def stones(s,c,b,k):ell(s,V((c.x,c.y,.09)),V((.15,.03,0)),V((-.03,.12,0)),V((0,.01,.095)),SM(('9a8f88','857a78','a89a8c')[k%3]),9,6)
isB=lambda *n:lambda it:isC(it[0],*n)
def oven(s,I):t=V((.34,-.17,0)).normalized();d=V((-.5,-1,0)).normalized();fire(s,V((.5,.42,.75))-d*.03,t,d,.38/.15,.28/.13)
SITES=[('qd',(75,),lambda it:it[0][0]=='e',oven),('qa',(168,169),lambda it:True,lambda s,I:goose(s,.95,-2.75,0)),('qb',(91,),lambda it:it[0][0]=='c',each(1,stones)),('qb',(111,),isB('Plant5'),each(1,fluff)),('qb',(40,),None,cradle),
 ('qc',(72,73),lambda it:True,ear),('qc',(91,),lambda it:it[0][0]=='c' or it[0]==BARK('a'),axe28),('qc',(79,),lambda it:it[0][0]=='c',spades27),('qc',(160,),None,sheafs),('qc',(218,),lambda it:isC(it[0],'Plant5'),cellbeds),('qc',(230,),isB('Cord5'),hives),
 ('qd',(17,),lambda it:isC(it[0],'Plant4'),banner),('qd',(21,),None,painted),('qd',(22,),isB('Plant4'),headline),
 ('qf',(134,),lambda it:isC(it[0],'Plant5') or it[0]==BARK('d6a032'),skeincase),('qf',(213,),isB('Plant5'),each(1,button)),('qg',(191,),isB('Plant5'),each(1,note)),('qh',(114,),lambda it:it[0]==PLANK('d6a032'),mothbox),('qh',(122,),isB('Plant5'),bow92)]
def sites(s):
    for f,L_,pick,fn in SITES:
        J=[i for i,q in enumerate(s.src) if q[0]==f and q[1] in L_ and i<len(s.I)]
        if not J:continue
        O=[i for i in J if pick is None or pick(s.I[i])]
        if O:rec(s,'one-off '+fn.__name__ if fn.__name__!='<lambda>' else f'one-off {f}{L_[0]}',O[0],[] if pick is None else O,O,build(s,fn,[s.I[i] for i in O]))
def pk(s,items):
    q=s.I;s.I=items
    try:return tris(s)
    finally:s.I=q
def welcome48(s):
    import welcome as w
    n48=wk.ground
    if not hasattr(w,'_done'):
        w._done=1;w.stool=wrap('stool_',w.stool,lambda s,x,y,c:X_.stool_(s,x,y,0,c));od=w.drape;z0=w.frame(13)[1].cross(w.frame(13)[2]).z
        def coat(s,a,b,low,c,folds=4,tie=None):
            a,b=V(a),V(b);d=(b-a).normalized();n=V((-d.y,d.x,0))*(1 if z0>0 else -1);o=(a+b)/2-n*.09;garment(s,lambda u,v,h:V((o.x+d.x*u+n.x*v,o.y+d.y*u+n.y*v,h)),a.z+.03,(a.z-low)/.92,c)
        w.drape=wrap('pegs',od,coat,None,lambda s,a,b,low,c,folds=4,tie=None:folds==2)
    w.W=lambda l:s;w.build(s.l)
    if s.l<2:
        i=next(i for i,it in enumerate(s.I) if it[0][0]=='e' and len(it[1])==8);o=w.at(2.75,-1.02);n=w.frame(2.75)[2];rec(s,'stove',i,[i],[i],build(s,new_stove,o.x+n.x*.015,o.y+n.y*.015,math.degrees(math.atan2(n.x,-n.y))))
if __name__=='__main__':
    H={}
    for f in sorted(glob.glob(D+'/q*.py')):
        if not f.endswith('_.py'):H.update(importlib.import_module(os.path.basename(f)[:-3]).H)
    if not D.endswith('sd'):H[48]=welcome48
    t0=time.time();R=[]
    for n in sorted(H):
        if ONLY and n not in ONLY:continue
        for l in range(3):
            s=K_(l,n)
            try:H[n](s)
            except Exception:
                import traceback;print('FAILED',n,l,traceback.format_exc()[-700:],flush=True);continue
            s.recs=[r for r in s.recs if r['at']<len(s.I)]
            if not D.endswith('sd'):sites(s)
            for r in s.recs:
                o=pk(s,[s.I[i] for i in r['old']]);sh=o if r['old'] else pk(s,[s.I[i] for i in r['shade']]);R.append(dict(h=n,l=l,tag=r['tag'],src=r['src'],old={g:(a[0],a[7],a[4],a[3],a[5]) for g,a in o.items()},shade={g:(a[0],a[7],a[4],a[3],a[5]) for g,a in sh.items()},new=pk(s,r['new'])))
    for h in {r['h'] for r in R}:pickle.dump([r for r in R if r['h']==h],open(f'{OUT}_{h}.rec','wb'))
    import collections
    c=collections.Counter();o=collections.Counter();w=collections.Counter()
    for r in R:
        if r['l']==0:c[r['tag']]+=1;o[r['tag']]+=sum(len(a[1]) for a in r['old'].values());w[r['tag']]+=sum(len(a[7]) for a in r['new'].values())
    print('DONE %.0fs'%(time.time()-t0),len(R));print(' | '.join(f'{k} {v}: {o[k]//v}>{w[k]//v}' for k,v in c.most_common()));print('LOD0 tris',sum(o.values()),'->',sum(w.values()))
