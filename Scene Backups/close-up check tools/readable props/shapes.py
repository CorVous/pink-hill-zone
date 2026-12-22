# readable versions of the town's props. each takes the same arguments as the kit function it replaces
from wk import *
import random as _r
SM=lambda c:('x','Cord9',COL.get(c,c),.01)          # plain matte paint: no grain
def mix(c,d,f):
    a,b=COL.get(c,c),COL.get(d,d);return ''.join('%02x'%round(int(a[i:i+2],16)*(1-f)+int(b[i:i+2],16)*f) for i in(0,2,4))
def Fr(x,y,rot):
    c,si=cos(rad(rot)),sin(rad(rot));return lambda u,v,w:V((x+u*c-v*si,y+u*si+v*c,w))
def face(s,pts,d,m,sm=False):
    h=s.hint;s.hint=lambda c:d;s.poly(pts,[list(range(len(pts)))],m,None,sm);s.hint=h
def loft(s,rings,m,cap0=None,cap1=None,two=False):
    C_=[sum((V(p) for p in r),V())/len(r) for r in rings];h,t=s.hint,s.two
    def out(c):
        k=min(range(len(C_)-1),key=lambda i:abs((c-(C_[i]+C_[i+1])/2).length)) if len(C_)>1 else 0;a,b=C_[k],C_[k+1];d=b-a;f=max(0,min(1,(c-a).dot(d)/max(d.length_squared,1e-9)));q=c-(a+d*f);return q-d.normalized()*q.dot(d.normalized())*.999
    s.hint=out;s.two=two;s.grid(rings,m,True);s.two=False
    if cap0:s.hint=lambda c:C_[0]-C_[1];s.poly(rings[0],[list(range(len(rings[0])))],cap0)
    if cap1:s.hint=lambda c:C_[-1]-C_[-2];s.poly(rings[-1],[list(range(len(rings[-1])))],cap1)
    s.hint,s.two=h,t
def cyl(s,x,y,z,r,h,m,n=12,r1=None,top=None,bot=False):
    r1=r if r1 is None else r1;s.rev(x,y,z,[(r,0),(r1,h)],m,n=n);n=max(5,round(n*s.q(1,.6,.4)));P=lambda R,w:[(x+R*sin(2*pi*i/n),y-R*cos(2*pi*i/n),w) for i in range(n)]
    face(s,P(r1,z+h),UP,top or m)
    if bot:face(s,P(r,z),-UP,m)
def torus(s,c,a,b,r,m,n=14,k=5,t0=0.,t1=1.):
    """a ring round c; a and b are its two half-axes"""
    c,a,b=V(c),V(a),V(b);n=max(5,round(n*s.q(1,.6,.5)));s.tube([c+a*sin(2*pi*(t0+(t1-t0)*i/n))+b*cos(2*pi*(t0+(t1-t0)*i/n)) for i in range(n+1)],r,m,k,False,caps=t1-t0<.99)
def ell(s,c,a,b,d,m,n=10,k=6):
    """an egg with three half-axes"""
    c,a,b,d=V(c),V(a),V(b),V(d);n=max(5,round(n*s.q(1,.7,.5)));k=max(3,round(k*s.q(1,.7,.5)));h=s.hint;s.hint=lambda q:q-c
    s.grid([[c+(a*cos(2*pi*i/n)+b*sin(2*pi*i/n))*max(.004,sin(pi*j/k))-d*cos(pi*j/k) for i in range(n)] for j in range(k+1)],m,True);s.hint=h
def orb(s,x,y,z,r,m,sz=1.,n=8,k=6):ell(s,(x,y,z),(r,0,0),(0,r,0),(0,0,r*sz),m,n,k)
# ---- clothes
def boot(s,x,y,z=0,c='n',S=1.,a=0.):
    g=Fr(x,y,a);n=s.q(14,8,6);K_=SM(mix(c,'241a33',.12));H_=s.l<2
    def R(w,b,f,h,ball=0.):
        o=[]
        for i in range(n):
            t=2*pi*i/n;v=(b+f)/2+(b-f)/2*cos(t);u=h*math.copysign(abs(sin(t))**.8,sin(t))*(1+ball*max(0,-cos(t)));o.append(g(u*S,v*S,z+w*S))
        return o
    if H_:loft(s,[R(0,.205,-.225,.088,.16),R(.035,.205,-.225,.088,.16)],SM('3a2a2e'),None,None);face(s,R(.035,.205,-.225,.088,.16),UP,SM('3a2a2e'))
    loft(s,[R(.034,.195,-.212,.08,.16),R(.075,.195,-.213,.083,.16),R(.12,.192,-.185,.082,.12),R(.155,.19,-.115,.078,.05),R(.19,.188,-.052,.074),R(.25,.186,-.018,.07),R(.35,.19,-.024,.075),R(.455,.196,-.034,.083)] if s.l==0 else [R(0,.2,-.21,.085,.1),R(.12,.19,-.18,.08,.1),R(.2,.19,-.04,.074),R(.455,.196,-.034,.083)],K_)
    top=R(.455,.196,-.034,.083);face(s,R(.44,.19,-.028,.078),UP,SM('1c1420'))
    if s.l==0:
        s.tube([top[i%n] for i in range(n+1)],.017*S,WOOL(mix(c,'f1eadc',.72)),5,False,caps=False);torus(s,g(0,.2*S,z+.5*S),g(0,0,0)-g(0,.018*S,0),V((0,0,.03*S)),.007*S,SM('3a2a2e'),8,3)
def pair(s,x,y,r,c,k):
    g=Fr(x,y,r)
    for u in(-1,1):p=g(u*.082*1.3*k*.86,.03*u*k,0);boot(s,p.x,p.y,0,c,.62*k,r+u*5)
def garment(s,g,zt,k,c,i=0):
    """a knitted jumper-tunic on a peg; g(u,v,w), its back to the wall at v 0"""
    n=18;m=WOOL(c);v0=.085;two=True
    def R(w,h,d,fold=0.,dv=0.):return [g(h*k*math.copysign(abs(cos(t))**.75,cos(t))*(1+fold*sin(6*t)),v0+dv+d*sin(t)*(1+fold*1.6*sin(6*t+1)),zt-w*k) for t in(2*pi*j/n for j in range(n))]
    loft(s,[R(-.015,.05,.03),R(.02,.07,.034),R(.055,.125,.04),R(.13,.13,.05),R(.3,.118,.05),R(.5,.125,.05,.04),R(.7,.145,.052,.08),R(.9,.165,.055,.12)],m,two=True)
    s.tube([p for p in R(-.02,.052,.032)]+R(-.02,.052,.032)[:1],.014,WOOL(mix(c,'f1eadc',.6)),5,False,caps=False)
    h_=R(.9,.167,.056,.12);s.tube(h_+h_[:1],.011,WOOL(mix(c,'f1eadc',.6)),4,False,caps=False)
    for sd in(-1,1):
        p=[g(sd*.1*k,v0,zt-.08*k),g(sd*.185*k,v0+.012,zt-.17*k),g(sd*.24*k,v0+.02,zt-.32*k),g(sd*.262*k,v0+.028,zt-.48*k)];s.tube(p,[.046*k,.042*k,.036*k],m,7);d=(p[3]-p[2]).normalized();s.tube([p[3]-d*.02*k,p[3]+d*.025*k],.042*k,WOOL(mix(c,'f1eadc',.6)),7,False)
    for q in range(3):p=g(0,v0+.052,zt-(.12+.1*q)*k);orb(s,p.x,p.y,p.z,.011,SM('f1eadc'),1.,5,4)
def pegs(s,x,y,rot,cs,z=0.,gap=.4):
    if s.l:return
    g=Fr(x,y,rot);n=len(cs)
    for i,(c,k) in enumerate(cs):u=(i-(n-1)/2)*gap;s.tube([g(u,-.01,z+1.5),g(u,.12,z+1.53)],.016,BARK(),5,False);p=g(u,.12,z+1.53);orb(s,p.x,p.y,p.z,.024,BARK(),1.,6,4);garment(s,lambda a,b,w,u=u:g(u+a,b,w),z+1.5,k,c,i)
def glove(s,g,zt,H,c):
    """a dye glove hung by its cuff, fingers down; H: how long"""
    m=SM(c);n=s.q(12,7,5);k=H/.4
    def R(w,h,d):return [g(h*k*cos(t),d*k*sin(t),zt-w*k) for t in(2*pi*j/n for j in range(n))]
    loft(s,[R(.0,.05,.026),R(.03,.05,.026),R(.1,.036,.02),R(.15,.046,.021),R(.21,.053,.02),R(.245,.048,.015)],m,None,m)
    if s.l:return
    r=R(.0,.052,.028);s.tube(r+r[:1],.009*k,m,4,False,caps=False);face(s,R(.012,.046,.022),UP,SM('3a1216'))
    for q,(u,l) in enumerate(((-.037,.345),(-.0125,.385),(.0125,.395),(.037,.36))):s.tube([g(u*k,0,zt-.225*k),g(u*1.25*k,.006*k*(q%2),zt-(l-.03)*k),g(u*1.3*k,.006*k*(q%2),zt-l*k)],[.0135*k,.012*k,.006*k],m,6,False)
    s.tube([g(.034*k,0,zt-.14*k),g(.075*k,.004,zt-.19*k),g(.088*k,.008,zt-.25*k)],[.017*k,.014*k,.007*k],m,6)
# ---- cloth, wool, rope
def puff(s,g,w,d,z,h,m,n=6,flat=.0):
    """a stuffed cushion: fat middle, pinched corners"""
    n=s.q(n,4,2);H_=s.hint
    for sg in(1,-1):
        rows=[]
        for j in range(n+1):
            r=[];b=-cos(pi*j/n)
            for i in range(n+1):
                a=-cos(pi*i/n);pin=1-.09*(1-a*a)*abs(b)**3;pin2=1-.09*(1-b*b)*abs(a)**3;e=max(0,(1-abs(a)**3)*(1-abs(b)**3))**.45;r.append(g(a*w/2*pin2,b*d/2*pin,z+h*.32+h*e*(.68 if sg>0 else -.32)))
            rows.append(r)
        s.hint=lambda c,sg=sg:UP*sg;s.grid(rows,m)
    s.hint=H_
def cushion(s,x,y,z,w,d,h,c,rot):
    g=Fr(x,y,rot);puff(s,g,w,d,z,h,WOOL(c));q=mix(c,'f1eadc',.55)
    if s.l==0:
        for a in(-1,1):
            for b in(-1,1):p=g(a*w/2,b*d/2,z+h*.32);s.tube([p,g(a*(w/2+.035),b*(d/2+.035),z+h*.32-.018)],[.006,.017],WOOL(q),5,False)
def fold(s,x,y,z,w,d,h,m,rot):
    """folded cloth: soft round folds, one layer on another"""
    n=max(2,min(6,round(h/.036))) if h>.03 else 1;t=h/n;g=Fr(x,y,rot);r=t/2
    for i in range(n):
        q=(i*37%5-2)*.004;zz=z+t*i;D=d/2-.008*(i%2);prof=[(-D+r,0),(D-r,0),(D-r*.3,t*.15),(D,t*.5),(D-r*.3,t*.85),(D-r,t),(-D+r,t),(-D+r*.3,t*.85),(-D,t*.5),(-D+r*.3,t*.15)]
        W_=w/2-.004*(i%2);loft(s,[[g(sd*W_+q,v,zz+b*.97) for v,b in prof] for sd in(-1,1)],m,m,m)
def hank(s,top,L_,k,c,e=V((1,0,0)),loop=True):
    """a twisted skein hanging from top"""
    top=V(top);e=V(e).normalized();f=UP.cross(e);n=s.q(12,6,3);m=ROPE(c);z0=.07*k
    for ph in(0,pi):s.tube([top-UP*(z0+(L_-z0*2)*i/n)+(e*cos(2.6*pi*i/n+ph)+f*sin(2.6*pi*i/n+ph)*.8)*.043*k*(.55+.6*sin(pi*i/n)) for i in range(n+1)],[.03*k,.05*k,.052*k,.03*k],m,s.q(7,5,4),False)
    if s.l==0:
        torus(s,top-UP*z0*.45,e*.045*k,UP*z0*.75,.018*k,m,10,5);torus(s,top-UP*(L_-z0*.6),e*.04*k,UP*z0*.7,.02*k,m,8,5)
        for q in(z0*1.1,L_-z0*1.25):torus(s,top-UP*q,e*.04*k,f*.036*k,.012*k,WOOL(mix(c,'f1eadc',.6)),10,4)
def wallcoil(s,p,e,f,c,R=.22):
    """rope coiled and hung on a peg: p its centre, e along the wall, f out of it"""
    p,e,f=V(p),V(e).normalized(),V(f).normalized();m=ROPE(c)
    if s.l:torus(s,p,e*R,UP*R*1.12,.05,m,14,5);return
    for i,(r,d,q) in enumerate(((1.,0,0),(.9,.028,.01),(1.03,.05,-.012),(.86,-.012,.018))):torus(s,p+f*d+UP*q-UP*.0,e*R*r,UP*R*r*1.12,.026,m,18,6)
    t=p+UP*R*1.08
    for i in range(4):torus(s,t+e*(.024*i-.036)-UP*.006*abs(i-1.5)+f*.02,UP*.055,f*.066,.013,m,9,4)
    s.tube([t+e*.05+f*.05,t+e*.075+f*.06-UP*.16,t+e*.05+f*.065-UP*.34],[.02,.02,.026],m,5);s.tube([t+UP*.02-f*.09,t+UP*.045+f*.12],.018,BARK(),5,False)
def sack(s,x,y,z=0,c='w',S=1.,H_=.88):
    """a full sack, tied at the neck"""
    n=s.q(18,9,6);ph=x*3+y*5;P=[(.34,0),(.46,.05),(.5,.2),(.48,.38),(.38,.55),(.22,.66),(.1,.72),(.15,.79),(.2,.88)] if s.l==0 else [(.36,0),(.5,.2),(.4,.52),(.1,.72),(.19,.88)]
    def R(r,w):
        o=[]
        for i in range(n):
            a=2*pi*i/n;pl=max(0,min(1,(w-.4)/.25));q=r*(1+.035*sin(3*a+ph)*(1-pl)+(.12 if w<.76 else .2)*pl*(sin(6*a+ph) if s.l==0 else 0));o.append(V((x+q*S*sin(a),y-q*S*cos(a),z+w*S*H_/.88)))
        return o
    k=6 if s.l==0 else 3;m=CLOTH(c);loft(s,[R(*p) for p in P[:k+1]],m);loft(s,[R(*p) for p in P[k:]],m,two=True)
    if s.hn==87:s.tube([(x,y,z+.7*S*H_/.88),(x,y,z+.84)],.022,WOOL('f1eadc'),5,False)      # hangs under the kites
    if s.l<2:zz=z+.72*S*H_/.88;face(s,[(x+.13*S*sin(q*pi/5),y-.13*S*cos(q*pi/5),zz+.01*S) for q in range(10)],UP,CLOTH(mix(c,'241a33',.45)));torus(s,(x,y,zz),(.115*S,0,0),(0,.115*S,0),.026*S,ROPE('8a5a30'),10,5)
    if s.l==0:
        for q in(-.5,.5):s.tube([(x+.1*S*sin(q),y-.12*S*cos(q),zz),(x+.22*S*sin(q),y-.26*S*cos(q),zz-.08*S),(x+.27*S*sin(q),y-.36*S*cos(q),zz-.24*S)],.014*S,ROPE('8a5a30'),4)
def netheap(s,x,y,c,k=1.):
    """a fishing net in a heap, with cork floats"""
    ph=x*4+y;f=lambda r,a:V((x+r*k*(1+.1*sin(2*a+ph)+.05*sin(5*a))*sin(a),y+r*k*(1+.1*sin(2*a+ph)+.05*sin(5*a))*cos(a),(.3*max(0,1-(r/.43)**1.7)**.8)*k*(1+.12*sin(3*a+ph)*(r/.43))));n=s.q(20,10,6)
    s.hint=lambda q:q-V((x,y,-.2));s.grid([[f(r,2*pi*i/n) for i in range(n)] for r in((.43,.36,.27,.17,.08,.005) if s.l==0 else (.43,.27,.005))],WOOL(mix(c,'241a33',.45)),True);s.hint=None
    if s.l:return
    up_=V((0,0,.012));m=ROPE(mix(c,'f1eadc',.45))
    for w in(-1,1):
        for j in range(12):
            a0=2*pi*j/12;s.tube([f(.425*(1-q/5.6),a0+w*q*.24)+up_ for q in range(6)],.0085,m,3,False,caps=False)
    r=[f(.44,2*pi*i/20)+UP*.018 for i in range(21)];s.tube(r,.016,ROPE('b08458'),4,False,caps=False)
    for i in range(7):a=2*pi*i/7+.3;p=f(.445,a)+UP*.035;t=V((cos(a),-sin(a),0));s.tube([p-t*.045,p-t*.03,p+t*.03,p+t*.045],[.018,.036,.036,.018],SM(('d9692c','f1eadc')[i%2]),7,False)
def stool_(s,x,y,z,c):
    """a cotton reel to sit on"""
    m=PLANK('a27554');n=14
    cyl(s,x,y,z,.19,.04,m,n);s.rev(x,y,z+.04,[(.135,0),(.15,.06),(.128,.14),(.15,.24),(.14,.3)] if s.l==0 else [(.14,0),(.14,.3)],X('Plant3',c,.45),n=n)
    if s.l==0:cyl(s,x,y,z+.335,.195,.035,m,n,bot=True)
    s.rev(x,y,z+.365,[(.19,0),(.215,.025),(.2,.055),(.12,.075),(.004,.08)] if s.l==0 else [(.21,0),(.2,.05),(.004,.075)],WOOL(c),n=n)
    if s.l==0:orb(s,x,y,z+.444,.018,SM(mix(c,'f1eadc',.55)),.5,6,4)
def drum(s,x,y,z=0,c='r',R=.45,h=.7):
    n=16;s.rev(x,y,z,[(R*.8,0),(R*.94,h*.25),(R,h*.5),(R*.95,h*.78),(R*.86,h)] if s.l==0 else [(R*.8,0),(R,h*.5),(R*.86,h)],PLANK(mix(c,'f1eadc',.06)),n=n)
    sk=SM('ecdcb8');s.rev(x,y,z+h-.05,[(R*.93,0),(R*.93,.045),(R*.87,.062),(.004,.066)] if s.l==0 else [(R*.92,0),(R*.88,.06),(.004,.066)],sk,n=n)
    if s.l>1:return
    for w,r in((.045,R*.83),(h-.055,R*.945)):torus(s,(x,y,z+w),(r,0,0),(0,r,0),.02+.012*R,BARK('c98f4a'),n,5)
    if s.l:return
    k=8 if R>.28 else 6;m=ROPE('f1eadc')
    for i in range(k):
        a,b=2*pi*i/k,2*pi*(i+.5)/k;p=lambda r,t,w:V((x+r*sin(t),y-r*cos(t),z+w));T,M_,B_=p(R*.965,a,h-.07),lambda t:p(R*1.012,t,h*.5),lambda t:p(R*.87,t,.06)
        for q in(b,b-2*pi/k):s.tube([T,p(R*1.0,a+(q-a)*.25,h*.76),M_((a+q)/2),p(R*.965,a+(q-a)*.75,h*.24),B_(q)],.008,m,3,False,caps=False)
    if R>.27:
        for q,a in((-.1,.5),(.1,-.35)):e=V((sin(a),cos(a),0));o=V((x+q*R*3,y,z+h+.032));s.tube([o-e*R*.6,o+e*R*.5],.011,BARK('d9b98a'),5,False);t=o+e*R*.52;orb(s,t.x,t.y,t.z,.026,SM('d9b98a'),1,7,5)
def bell(s,x,y,z,c='g',S=.4):
    m=SM('d9a531' if c in('g','d6a032') else c);n=18;P=[(.5,0),(.47,.05),(.385,.16),(.32,.33),(.285,.52),(.265,.64),(.2,.74),(.1,.79),(.004,.8)]
    s.rev(x,y,z-S,[(r*S,w*S) for r,w in(P if s.l==0 else P[::2])],m,n=n)
    if s.l<2:h=s.hint;o=V((x,y,z-S*.45));s.hint=lambda q:o-q;s.grid([[(x+r*S*sin(2*pi*i/12),y-r*S*cos(2*pi*i/12),z-S+w*S) for i in range(12)] for r,w in((.49,.001),(.36,.17),(.26,.5),(.004,.7))],SM('6e4a1c'),True);s.hint=h
    if s.l:return
    for w,r in((.105,.425),(.6,.274)):torus(s,(x,y,z-S+w*S),(r*S,0,0),(0,r*S,0),.014*S,SM('b07a22'),18,4)
    torus(s,(x,y,z-S*.135),(.075*S,0,0),(0,0,.085*S),.028*S,m,10,5);s.tube([(x,y,z-S*.3),(x,y,z-S*.98)],.02*S,SM('5a4650'),4,False);orb(s,x,y,z-S*1.0,.085*S,SM('5a4650'),1.1,8,6)
# ---- food and drink
def loaf(s,x,y,z,k=1.):
    a=(x*7+y*13)%3.1;e,f=V((cos(a),sin(a),0)),V((-sin(a),cos(a),0));n=s.q(14,8,6);o=V((x,y,z));P=[(.85,0),(1.,.022),(1.03,.045),(.93,.075),(.7,.1),(.38,.115),(.01,.12)] if s.l==0 else [(.9,0),(1.03,.045),(.6,.105),(.01,.12)]
    f0=lambda r,t,w:o+(e*.145*sin(t)+f*.115*cos(t))*r*k+UP*w*k;h=s.hint;s.hint=lambda q:q-o-UP*.03;R_=lambda rs,m:s.grid([[f0(r,2*pi*i/n,w) for i in range(n)] for r,w in rs],m,True)
    if s.l==0:R_(P[:4],SM('9a5a2a'));R_(P[3:],SM('c98a42'))
    else:R_(P,SM('b87a38'))
    if s.l==0:
        zt=lambda u,v:next((P[j][1]+(P[j+1][1]-P[j][1])*(P[j][0]-q)/max(P[j][0]-P[j+1][0],1e-6) for q in(math.hypot(u/.145,v/.115),) for j in range(2,6) if P[j+1][0]<=q<=P[j][0]),.12)
        for c in(-.062,0,.062):
            rows=[]
            for i in range(6):v=(-1+2*i/5)*(.078 if c==0 else .062);w=.013*(1-(v/.085)**2);u=c+v*.35;rows.append([o+(e*(u+q*w)+f*v+UP*(zt(u+q*w,v)+(.0065 if q==0 else -.001)))*k for q in(-1,0,1)])
            s.hint=up;s.grid(rows,SM('f0dcae'))
    s.hint=h
def liquid(s,x,y,z,r,c,sy=1,k=None):
    c=COL.get(c,c);n=s.q(22 if r>.6 else 16,12,8);face(s,[(x+r*sin(i*2*pi/n),y-r*sy*cos(i*2*pi/n),z) for i in range(n)],UP,SM(c))
    if s.l:return
    L_=SM(mix(c,'f1eadc',.24));o=(x*3+y*7)%6.28;b=min(.05,r*.06);h=s.hint;s.hint=lambda q:UP
    for j,(cx,cy,q,t0,t1) in enumerate(((.12,.1,.3,.1,4.6),(.12,.1,.52,2.9,6.6),(.12,.1,.74,.4,2.2))+(((-.45,-.35,.14,0,6.29),(-.45,-.35,.27,1.,5.)) if r>1 else ())):
        m=s.q(max(5,int((t1-t0)*3)),4,3);rows=[[V((x+(cx*r+(q*r+d*b)*sin(o+t)),y+(cy*r+(q*r+d*b)*cos(o+t))*sy,z+(.0015 if d else .012+.004*(r>1)))) for t in(t0+(t1-t0)*i/m for i in range(m+1))] for d in(-1,0,1)];s.grid(rows,L_)
    s.hint=h
def pot(s,x,y,z=0,c='r',S=.6):
    s.rev(x,y,z,[(S*.3,0),(S*.44,S*.12),(S*.5,S*.27),(S*.485,S*.45),(S*.45,S*.6)] if s.l==0 else [(S*.3,0),(S*.5,S*.25),(S*.45,S*.6)],X('Plant3',c,1),n=16)
    face(s,[(x+S*.462*sin(i*2*pi/14),y-S*.462*cos(i*2*pi/14),z+S*.53) for i in range(14)],UP,SM('b4602a'))
    if s.l:return
    torus(s,(x,y,z+S*.6),(S*.452,0,0),(0,S*.452,0),S*.032,X('Plant3',c,1),16,5);a=(x*5+y*3)%3
    for q in(a,a+pi):e=V((sin(q),cos(q),0));f=V((cos(q),-sin(q),0));o=V((x,y,z+S*.42))+e*S*.485;s.tube([o-f*S*.13,o-f*S*.12+e*S*.12+UP*S*.03,o+f*S*.12+e*S*.12+UP*S*.03,o+f*S*.13],S*.034,X('Plant3',c,1),5)
    for i,cc in enumerate(('e8a23a','7f9a3a','e8dcb8','d9692c','7f9a3a')):t=i*2.4;r=S*(.1+.06*i);orb(s,x+r*sin(t),y+r*cos(t),z+S*.535,S*(.05+.012*(i%3)),SM(cc),.7,6,4)
def cup(s,x,y,z,k):
    m=('x','Plant4',COL.get(k,k),.8);s.rev(x,y,z,[(.04,0),(.052,.03),(.056,.065),(.054,.1)] if s.l==0 else [(.04,0),(.054,.1)],m,n=12)
    face(s,[(x+.053*sin(i*2*pi/10),y-.053*cos(i*2*pi/10),z+.085) for i in range(10)],UP,SM('8a4a22'))
    if s.l==0:
        a=(x*9+y*4)%6.28;e=V((sin(a),cos(a),0));torus(s,V((x,y,z+.055))+e*.056,e*.034,UP*.03,.0085,m,10,4,0.,.5);torus(s,(x,y,z+.1),(.054,0,0),(0,.054,0),.005,m,12,4)
# ---- toys and tools
def toy(s,x,y,z,c='c'):
    """a stuffed bear, sitting"""
    m=WOOL(c);p=WOOL(mix(c,'f1eadc',.6));d=SM('241a33');orb(s,x,y,z+.145,.125,m,1.12,10,7);orb(s,x,y-.01,z+.345,.105,m,.95,10,7)
    ell(s,(x,y-.092,z+.14),(.075,0,0),(0,.045,0),(0,0,.085),p,8,5);ell(s,(x,y-.1,z+.318),(.048,0,0),(0,.034,0),(0,0,.036),p,7,5)
    for u in(-1,1):
        ell(s,(x+u*.078,y,z+.425),(.042,0,0),(0,.022,0),(0,0,.042),m,8,5);s.tube([(x+u*.1,y-.02,z+.225),(x+u*.15,y-.07,z+.17),(x+u*.135,y-.13,z+.12)],[.036,.04,.032],m,6);s.tube([(x+u*.06,y-.04,z+.05),(x+u*.1,y-.2,z+.05)],[.048,.044],m,7,False)
        ell(s,(x+u*.101,y-.2,z+.056),(.048,0,0),(0,.02,0),(0,0,.056),p,8,5)
        if s.l==0:orb(s,x+u*.04,y-.101,z+.372,.0125,d,1,6,4)
    if s.l==0:orb(s,x,y-.134,z+.33,.0155,d,.8,6,4);torus(s,(x,y-.005,z+.255),(.088,0,0),(0,.086,0),.022,WOOL('a5362f' if c!='r' else '2f9d98'),12,5);s.tube([(x+.05,y-.075,z+.25),(x+.07,y-.115,z+.19),(x+.075,y-.125,z+.13)],[.018,.024],WOOL('a5362f'),4)
def scope(s,x,y,z=0,a=35):
    """a brass telescope on three legs"""
    b,k=SM('cf9a32'),SM('6e4028');c=V((x,y,z+1.3));d=V((sin(rad(a)),-.5,.75)).normalized()
    for i in range(3):p=V((*polar(x,y,.5,i*120),z));s.tube([p,V((x,y,z+1.17))+(p-V((x,y,z)))*.09],[.026,.034],BARK('b5845c'),6,False)
    if s.l>1:s.tube([c-d*.6,c+d*.9],[.08,.14],b,9,False);return
    cyl(s,x,y,z+1.12,.075,.07,k,10);s.tube([(x,y,z+1.17),(x,y,z+1.25)],.035,b,7,False)
    s.tube([c-d*.42,c+d*.12],.066,b,12,False);s.tube([c+d*.1,c+d*.52],.088,SM('8a3a30'),12,False);s.tube([c+d*.5,c+d*.9],.112,b,12,False);s.tube([c-d*.52,c-d*.42],[.05,.04],k,10,False);s.tube([c-d*.6,c-d*.52],[.062,.05],SM('241a33'),10,False)
    if s.l:return
    n=d.cross(UP).normalized();m=n.cross(d)
    for f,r in((-.42,.068),(.1,.09),(.5,.114),(.89,.117)):torus(s,c+d*f,n*r,m*r,.014,SM('e8bc58'),14,5)
    P=lambda r,f:[c+d*f+n*r*cos(2*pi*i/12)+m*r*sin(2*pi*i/12) for i in range(12)];face(s,P(.1,.905),d,SM('26405e'));face(s,[c+d*.909+n*.04+m*.035+(n*cos(t)*.022+m*sin(t)*.034) for t in(2*pi*i/7 for i in range(7))],d,SM('b8dcec'));torus(s,(x,y,z+.55),(.27,0,0),(0,.27,0),.012,ROPE('e7d2ad'),9,4)
def script(s,o,e,up_,out,w,h,n,m,seed=0,r=.0045,sums=False):
    """handwriting: n lines of joined-up scribble in a box w by h; o is its top left"""
    R=_r.Random(seed);lh=h/n;a=lh*.26;out=V(out).normalized()
    for i in range(n):
        u=0;end=w*R.uniform(.62,.98)
        while u<end-.03:
            L_=min(R.uniform(1.6,4.2)*lh*.75,end-u);p_=a*1.25;k=max(1,round(L_/p_));p_=L_/k;P=[o+e*u-up_*(lh*(i+.55)+a*.5)+out*r*.7]
            for j in range(k):                       # joined-up loops, some tall like l or b
                H_=a*(2. if R.random()<.28 else .95)
                for x,y in((.62,.35),(.7,1.),(.38,.95),(.42,.1),(.72,-.45),(1.,-.5)):P.append(o+e*(u+p_*(j+x))-up_*(lh*(i+.55)-(y*H_ if y>0 else y*a))+out*r*.7)
            s.tube(P,r,m,3,False,caps=False);u+=L_+lh*.45
def slate(s,x,y,z=0,n=5,w=.9,h=.7,c='w',leg=True):
    f=BARK('b5845c')
    if leg:
        for u in(-1,1):s.tube([(x+u*w*.47,y-.12,z),(x+u*w*.3,y-.02,z+.56+h)],.03,f,6,False)
        s.tube([(x,y+.32,z),(x,y,z+.5+h)],.028,f,6,False);s.tube([(x-w*.36,y-.13,z+.47),(x+w*.36,y-.13,z+.47)],.024,f,5,False)
    z0=z+(.5 if leg else 0);s.box(x,y-.12,z0,w,.04,h,SM('2c2838'))
    if s.l>1:return
    for zz in(z0-.02,z0+h-.02):s.box(x,y-.125,zz,w+.05,.065,.045,PLANK('b5845c'))
    for u in(-1,1):s.box(x+u*w/2,y-.125,z0+.02,.045,.063,h-.03,PLANK('b5845c'))
    if s.l==0:script(s,V((x-w*.42,y-.141,z0+h*.9)),V((1,0,0)),UP,V((0,-1,0)),w*.84,h*.82,n,SM(c),int(x*31+y*17)&255,.006)
def darn_none(s,*a,**k):pass
def goose(s,x,y,z,k=1.):
    """facing +x"""
    w,o,d=WOOL('f7f2e6'),SM('e07a2a'),SM('241a33');q=lambda a,b,c:V((x+a*k,y+b*k,z+c*k))
    loft(s,[[q(u,r*.82*cos(t),h+r*sin(t)*(1. if sin(t)<0 else .85)) for t in(2*pi*i/12 for i in range(12))] for u,h,r in((-.42,.5,.01),(-.36,.475,.05),(-.26,.42,.12),(-.12,.37,.19),(.03,.35,.215),(.16,.37,.195),(.25,.42,.14),(.3,.46,.08),(.31,.48,.01))],w)
    s.tube([q(.2,0,.42),q(.31,0,.56),q(.28,0,.74),(q(.31,0,.88))],[.115,.075,.055,.056],w,9);ell(s,q(.345,0,.905),V((.085*k,0,0)),V((0,.062*k,0)),V((0,0,.062*k)),w,9,6)
    s.tube([q(.405,0,.9),q(.47,0,.885),q(.52,0,.872)],[.042*k,.03*k,.014*k],o,7,False)
    for u in(-1,1):
        orb(s,*q(.375,u*.054,.925),.0115*k,d,1,6,4);ell(s,q(-.08,u*.165,.4),V((.23*k,0,.035*k)),V((0,.035*k,0)),V((-.01*k,0,.115*k)),WOOL('e2dccb'),10,6);s.tube([q(-.24,u*.15,.41),q(-.4,u*.1,.47)],[.05*k,.01],WOOL('e2dccb'),6,False)
        s.tube([q(.0,u*.075,.2),q(.02,u*.08,.02)],.017*k,o,5,False);p=q(.02,u*.08,.018);s.two=True;s.poly([p-V((.02*k,0,0)),p+V((.12*k,-.055*k,-.012)),p+V((.135*k,0,-.01)),p+V((.12*k,.055*k,-.012))],[(0,1,2,3)],o);s.two=False
def skep(s,x,y,g,k=1.):
    """a straw bee hive on a board"""
    s.box(x,y,g-.05,.7*k,.62*k,.12,PLANK('8a5a46'));P=((.3,.05),(.31,.13),(.3,.21),(.275,.29),(.235,.37),(.175,.44),(.1,.485))
    if s.l<2:
        for r,w in P:torus(s,(x,y,g+.07+w*k),(r*k,0,0),(0,r*k,0),.05*k,ROPE('d6a84a'),16,7)
        orb(s,x,y,g+.07+.52*k,.06*k,ROPE('d6a84a'),.9,8,5)
    if s.l==0:
        ell(s,(x,y-.335*k,g+.07+.09*k),(.06*k,0,0),(0,.03*k,0),(0,0,.07*k),SM('1c1420'),8,5)
        for a,b,c in((.12,-.38,.3),(-.16,-.36,.2),(.2,-.33,.46)):
            R_=min(P,key=lambda p:abs(p[1]-c))[0]+.05;f_=(R_*k+.012)/math.hypot(a*k,b*k);q=V((x+a*k*f_,y+b*k*f_,g+.07+c*k));ell(s,q,V((.026,0,0)),V((0,.016,0)),V((0,0,.017)),SM('e8b02c'),7,4);ell(s,q+V((.012,0,0)),V((.007,0,0)),V((0,.0175,0)),V((0,0,.0185)),SM('241a33'),7,4)
            for u in(-1,1):ell(s,q+V((-.004,u*.014,.022)),V((.012,0,0)),V((0,u*.016,.007)),V((0,0,.003)),SM('eef4f6'),6,3)
def moth(s,p,k=1.):
    p=V(p);b=SM('8a6a4a');ell(s,p,V((.016*k,0,0)),V((0,.05*k,0)),V((0,0,.016*k)),b,7,5);s.two=True
    for u in(-1,1):
        s.poly([p+V((u*.01,-.04,.01))*k,p+V((u*.13,-.075,.05))*k,p+V((u*.15,-.01,.055))*k,p+V((u*.07,.02,.025))*k,p+V((u*.01,.01,.01))*k],[(0,1,2,3,4)],SM('e8d2a0'));s.poly([p+V((u*.01,.0,.008))*k,p+V((u*.08,.02,.024))*k,p+V((u*.085,.075,.03))*k,p+V((u*.03,.07,.012))*k],[(0,1,2,3)],SM('c98f5a'))
        orb(s,*(p+V((u*.105,-.03,.05))*k),.014*k,SM('69438f'),.7,6,4);s.tube([p+V((u*.006,-.05,.01))*k,p+V((u*.035,-.095,.03))*k],[.004,.002],b,3,False)
    s.two=False
def bow(s,p,e,out,k,m):
    p,e,out=V(p),V(e).normalized(),V(out).normalized();u=out.cross(e);u=u if u.z>0 else -u
    for sd in(-1,1):s.tube([p,p+(e*sd*.38+u*.26+out*.06)*k,p+(e*sd*.72+u*.3+out*.08)*k,p+(e*sd*.84+u*.02+out*.08)*k,p+(e*sd*.68-u*.2+out*.07)*k,p+(e*sd*.34-u*.12+out*.05)*k,p],.05*k,m,8);s.tube([p,p+(e*sd*.2-u*.4+out*.05)*k,p+(e*sd*.42-u*.85+out*.02)*k],.05*k,m,7)
    ell(s,p,e*.13*k,u*.12*k,out*.11*k,m,9,6)
