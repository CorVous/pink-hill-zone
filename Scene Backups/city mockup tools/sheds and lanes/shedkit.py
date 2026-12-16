# What stands and hangs in the sheds of Thrum, and how it is laid along a wall. Local: door side is -y, floor is z 0.
from wk import *
P_=polar
cl=lambda c:COL.get(c,c)
def low(s,kind,arg,g,rot,u):
    """one thing standing on the floor, its back to a wall; u: where it starts along the wall. Returns its width"""
    L=s.l;A=lambda a,b=-.3:g(u+a,b);n=len(arg)
    def col(w,h,d=.5,v=-.3):
        if L==0:s.crect(*g(u+w/2,v),0,h,w*.96,d,rot)
    if kind=='jars':
        for i,c in enumerate(arg):s.jar(*A(.19+.38*i,-.24-.05*(i%2)),0,c,.36+.07*(i%3))
        w=.38*n+.04;col(w,.5,.45);return w
    if kind=='big':
        for i,c in enumerate(arg):s.jar(*A(.4+.78*i,-.42),0,c,.8)
        w=.78*n;col(w,.95,.75,-.42);return w
    if kind=='barrels':
        for i,c in enumerate(arg):s.barrel(*A(.3+.56*i,-.32),0,cl(c),.25,.64+.07*(i%2))
        return .56*n+.05
    if kind=='shelf':
        w=1.15 if n<5 else 1.5;s.shelf(*A(w/2,-.2),rot,w,3,0,arg);return w+.08
    if kind=='coils':
        for i,c in enumerate(arg):
            x,y=A(.42+.84*i,-.45);m=s.q(8,5,0)
            if L<2:
                for k in range(4-i%2):s.tube([(x+(.36-.02*k)*sin(j*2*pi/m),y+(.36-.02*k)*cos(j*2*pi/m),.09+.16*k) for j in range(m+1)],.088,ROPE(cl(c)),s.q(6,4,3),False,caps=False)
            else:s.rev(x,y,0,[(.45,0),(.43,.55),(.2,.56)],ROPE(cl(c)),n=8)
        w=.84*n;col(w,.6,.8,-.45);return w
    if kind=='baskets':
        c,_,f=arg.partition('+')
        for i,k in enumerate(c):
            if L==2:s.rev(*A(.3+.58*i,-.32),0,[(.2,0),(.3,.4)],WICK(cl(k)),n=8)
            else:s.basket(*A(.3+.58*i,-.32),0,k,f or None,.56)
        w=.58*len(c);col(w,.5,.55,-.32);return w
    if kind=='sacks':
        for i,c in enumerate(arg):s.rev(*A(.3+.56*i,-.34),0,[(.22,0),(.29,.16),(.27,.42),(.12,.6),(.15,.68)],WOOL(cl(c)),n=s.q(12,8,6))
        w=.56*n;col(w,.65,.55,-.34);return w
    if kind=='bales':
        for i,c in enumerate(arg):
            a,z=.45+.88*(i//2),.5*(i%2);x,y=A(a+.05*(i%2),-.38);s.box(x,y,z,.8,.56,.48,WOOL(cl(c)),rot+4*(i%2))
            if L==0:
                for q in(-.2,.2):s.box(*A(a+.05*(i%2)+q,-.38),z-.004,.05,.585,.5,ROPE('d6a032'),rot+4*(i%2))
        w=.88*((n+1)//2)+.04;col(w,.98 if n>1 else .5,.6,-.38);return w
    if kind=='bench':
        w=1.5;x,y=A(w/2,-.33);s.box(x,y,.82,w,.6,.07,PLANK('a27554'),rot)
        if L<2:
            for a in(.1,w-.1):
                for b in(-.1,-.56):s.tube([(*A(a,b),0),(*A(a,b),.82)],.045,BARK(),5,False)
            s.box(x,y,.25,w*.9,.5,.04,PLANK('93684a'),rot)
        col(w,.89,.6,-.33)
        if L==0:
            for i,c in enumerate(arg):
                a=.2+(w-.4)*i/max(n-1,1);t=i%3
                if t==0:s.jar(*A(a,-.3),.89,c,.22)
                elif t==1:s.rev(*A(a,-.36),.89,[(.07,0),(.07,.02),(.035,.03),(.035,.17),(.07,.18),(.07,.2)],WOOL(cl(c)),n=8)
                else:s.box(*A(a,-.32),.89,.26,.2,.05,CLOTH(cl(c)),rot+12)
        return w+.06
    if kind=='planks':
        w=1.6;K_=s.q(5,3,1);m=s.q(3,2,1)
        for k in range(K_):
            for q in range(m):s.box(*A(w/2+.04*((k*q)%3-1),-.06-.5/m*(q+.5)),.6/K_*k,w-.1*((k+q)%3),.46/m,.6/K_*.92,PLANK(PL[(k*3+q)%5]),rot+.8*((k+q)%3-1))
        col(w,.6,.55,-.3);return w+.05
    if kind=='tools':                                               # s spade, a axe, b broom, h hook, r rake, p pole, o paddle, n net on a stick
        if L==2:return .28*n+.06
        e=V((*g(1,0),0))-V((*g(0,0),0))
        for i,c in enumerate(arg):
            a=.16+.28*i;H_=dict(s=1.35,a=1.1,b=1.45,h=1.7,r=1.5,p=2.0,o=1.6,n=1.75)[c];B=V((*A(a,-.34),.02));T=V((*A(a+.04*(i%2),-.06),H_));s.tube([B,T],.02,BARK('a' if i%2 else 'n'),5,False)
            if L:continue
            F=lambda f,k:B.lerp(T,f)+e*k;dark=C('5a5560')
            if c in'so':s.two=True;s.poly([F(0,-.1),F(0,.1),F(.2,.11),F(.24,0),F(.2,-.11)],[(0,1,2,3,4)],dark if c=='s' else PLANK());s.two=False
            elif c=='a':p=F(.93,.06);s.box(p.x,p.y,p.z-.08,.2,.035,.15,dark,rot)
            elif c=='b':p=F(.04,0);s.rev(p.x,p.y,0,[(.12,0),(.07,.2),(.025,.3)],WICK('d6a24a'),n=8)
            elif c=='h':s.tube([F(1,0),F(1.04,.07),F(1.0,.14),F(.94,.12)],.018,dark,5,False)
            elif c=='r':s.box(*A(a,-.34),.02,.4,.04,.05,BARK(),rot)
            elif c=='n':s.tube([F(1,0)+e*.2*sin(q*pi/5)+UP*(.2-.2*cos(q*pi/5)) for q in range(11)],.015,BARK('a'),4,False)
        return .28*n+.06
    if kind=='wheel':
        w=1.3;x,y=A(w/2,-.4);f=lambda a,r:(*A(w/2+r*sin(a),-.4),.98+r*cos(a));m=s.q(18,10,6);s.tube([f(2*pi*i/m,.56) for i in range(m+1)],.05,BARK(arg[0]),s.q(6,4,3),False,caps=False)
        k=s.q(9,5,0)
        for i in range(k):s.tube([f(0,0),f(2*pi*i/k,.55)],.02,BARK('a'),4,False)
        if L<2:
            s.box(x,y,.26,1.15,.26,.07,PLANK(),rot)
            for q in(-.42,.42):s.tube([(*A(w/2+q,-.4),0),(*A(w/2+q*.1,-.3),.98)],.04,BARK(),5,False)
        col(w,1.4,.45,-.4);return w
    if kind=='vats':
        for i,c in enumerate(arg):s.vat(*A(.48+.94*i,-.5),0,c,.45,.72)
        w=.94*n;col(w,.8,.85,-.5);return w
    if kind=='seed':
        w=1.3
        for k,(h,v) in enumerate(((.3,-.52),(.62,-.2))):
            s.box(*A(w/2,v),h-.05,w,.3,.05,PLANK('93684a'),rot);m=s.q(5,3,0)
            for i in range(m):
                a=.15+(w-.3)*i/(m-1);x,y=A(a,v);s.rev(x,y,h,[(.06,0),(.09,.12)],WICK('b98a60'),n=8);c=arg[(i+k)%n]
                for q in range(5):s.tube([(x,y,h+.1),(x+.1*sin(q*1.3+i),y+.1*cos(q*1.3+i),h+.26+.06*((q+i)%3))],[.018,.004],WOOL(cl(c)),3,False,caps=False)
        if L<2:
            for a in(.06,w-.06):
                for v,h in((-.62,.27),(-.1,.58)):s.tube([(*A(a,v),0),(*A(a,v),h)],.03,BARK(),5,False)
        col(w,.7,.65,-.35);return w+.06
    if kind=='drums':
        for i,c in enumerate(arg):
            x,y=A(.36+.7*i,-.36);R=.34-.05*(i%3);h=.6-.08*(i%2);s.rev(x,y,0,[(R*.8,0),(R,h*.5),(R*.85,h)],WOOL(cl(c)),n=s.q(14,9,7));s.disc(x,y,h,R*.85,C('c'),n=s.q(14,9,7))
        w=.7*n;col(w,.6,.65,-.36);return w
    if kind=='pipes':
        for i in range(n*2):
            a=.1+.17*i;h=1.9-.13*i+.05*(i%2)
            if L<2 or i%2==0:s.tube([(*A(a,-.26),0),(*A(a,-.07),h)],.06 if L<2 else .1,ROOT(('c9a070','a27554','b5845c')[i%3]),s.q(8,5,4),False)
        w=.34*n+.05;col(w,1.4,.3,-.16);return w
    if kind=='bread':
        w=1.2
        for k in range(4):
            s.box(*A(w/2,-.24),.3+.4*k,w,.42,.035,PLANK('a27554'),rot)
            if L==0:
                for i in range(4):loaf(s,*A(.2+.27*i,-.24+.06*((i+k)%2)),.335+.4*k,1.02)
        if L<2:
            for a in(.03,w-.03):s.tube([(*A(a,-.24),0),(*A(a,-.24),1.75)],.035,BARK(),5,False)
        col(w,1.75,.44,-.24);return w+.06
    if kind=='slates':
        w=.95
        for i in range(s.q(4,2,1)):s.box(*A(w/2+.05*(i%2),-.08-.07*i),0,w*(.9-.08*i),.03,.95-.1*i,C('3a3142'),rot)
        if L==0:
            for i in range(4):s.box(*A(w/2-.03*i,-.312),.11+.12*i,w*(.48-.1*(i%3)),.008,.03,C('w'),rot)
        col(w,.95,.36,-.2);return w
    if kind=='chairs':
        if L<2:
            for i,c in enumerate(arg):s.chair(*A(.3+.56*i,-.34),0,rot+6*(-1)**i,c,.9)
        w=.56*n;col(w,.95,.5,-.34);return w
    if kind=='cushions':
        m=s.q(5,3,1);h=.8/m
        for i in range(m):s.box(*A(.36+.03*((i*2)%3-1),-.34),h*i,.62,.52,h*.95,WOOL(cl(arg[i%n])),rot+7*((i*2)%3-1))
        col(.72,.8,.55,-.34);return .74
    if kind=='chest':s.chest(*A(.46,-.28),rot,0,[cl(c) for c in arg]);return .95
    if kind=='boots':
        if L==0:
            for i,c in enumerate(arg):pair(s,*A(.18+.36*i,-.26),rot,cl(c),1.-.07*i)
        return .36*n
    if kind=='loom':
        w=1.35;F=lambda a,h:(*A(a,-.12-.2*(1-h/1.8)),h);m=s.q(14,7,0)
        for a in(.05,w-.05):s.tube([F(a,0),F(a,1.8)],.05,BARK(),s.q(6,5,4),False)
        for h in(.35,1.72):s.tube([F(0,h),F(w,h)],.045,BARK('a'),s.q(6,5,4),False)
        for i in range(m):a=.14+(w-.28)*i/(m-1);s.tube([F(a,.35),F(a,1.72)],.011,ROPE('e7d2ad'),3,False,caps=False)
        s.two=True;s.poly([F(.12,.37),F(w-.12,.37),F(w-.12,.95),F(.12,.85)],[(0,1,2,3)],CLOTH(cl(arg[0])));s.two=False;col(w,1.7,.4,-.22);return w
    if kind=='ladder':
        if L<2:
            a,b=.12,.55
            for k in(a,b):s.tube([(*A(k,-.5),0),(*A(k,-.07),2.05)],.035,BARK('a'),5,False)
            for i in range(s.q(6,3,0)):f=(i+.6)/s.q(6,3,1);s.tube([(*A(a,-.5+.43*f),2.05*f),(*A(b,-.5+.43*f),2.05*f)],.022,BARK(),4,False)
        col(.6,1.6,.4,-.25);return .68
    if kind=='cage':
        for i,c in enumerate(arg):
            x,y=A(.34+.64*i,-.36);s.disc(x,y,.05,.26,PLANK(),n=10);m=s.q(10,6,4)
            for j in range(m):t=2*pi*j/m;s.tube([(x+.26*sin(t),y+.26*cos(t),0),(x+.26*sin(t),y+.26*cos(t),.45),(x+.02*sin(t),y+.02*cos(t),.7)],.012,BARK(c),3,False,caps=False)
        w=.64*n;col(w,.7,.55,-.36);return w
    if kind=='scope':
        if L<2:s.scope(*A(.5,-.5),0,rot+35)
        col(1.,1.3,.8,-.45);return 1.
    if kind=='spools':
        for i,c in enumerate(arg):
            x,y=A(.24+.44*i,-.28);s.rev(x,y,0,[(.2,0),(.2,.04),(.08,.05)],PLANK(),n=s.q(12,7,5));s.rev(x,y,.05,[(.1,0),(.18,.12),(.18,.42),(.1,.54)],WOOL(cl(c)),n=s.q(12,8,6));s.rev(x,y,.59,[(.08,0),(.2,.01),(.2,.05),(.01,.051)],PLANK(),n=s.q(12,7,5))
        w=.44*n;col(w,.65,.42,-.28);return w
    if kind=='stumps':
        for i,c in enumerate(arg):
            x,y=A(.36+.7*i,-.4)
            if L<2:s.stump(x,y,0,.26,.42+.1*(i%2),False)
            if L==0 and c=='e':
                for q in range(6):s.tube([(x,y,.45),(x+.22*sin(q),y+.22*cos(q),.75+.05*(q%3))],[.02,.004],WOOL('7f9a52'),3,False,caps=False)
        w=.7*n;col(w,.55,.6,-.4);return w
    if kind=='nets':
        for i,c in enumerate(arg):
            x,y=A(.45+.86*i,-.44);s.rev(x,y,0,[(.42,0),(.36,.18),(.2,.36),(.03,.43)],WOOL(cl(c)),n=s.q(12,8,6))
            for k in range(s.q(5,0,0)):s.tube([(x+(.43-.1*q)*sin(q*1.1+k*1.26),y+(.43-.1*q)*cos(q*1.1+k*1.26),.04+.12*q) for q in range(4)],.022,ROPE('e7d2ad'),4,False,caps=False)
        w=.86*n;col(w,.4,.7,-.44);return w
    if kind=='roll':                                                # rolled cloth lying in a heap
        for i,c in enumerate(arg):
            r,k=(i,0) if i<2 else (i-1.5,1);s.tube([(*A(.03,-.17-.3*r),.15+.26*k),(*A(1.45,-.17-.3*r),.15+.26*k)],.145,CLOTH(cl(c)),s.q(10,7,5),False)
        col(1.5,.58 if n>2 else .3,.6,-.32);return 1.52
    raise KeyError(kind)
def high(s,kind,arg,g,rot,u):
    """hung on the wall above the things on the floor; no collider"""
    A=lambda a,b=-.06:g(u+a,b);n=len(arg);L=s.l
    if kind=='hanks':
        for i,c in enumerate(arg):
            if L==2:continue
            a=.2+.32*i;z=1.97;q=.05*(i%2);s.tube([(*A(a,0),1.98),(*A(a,-.14),2.0)],.018,BARK(),4,False);s.tube([(*A(a,-.1),z),(*A(a-.09,-.1),z-.28),(*A(a-.05,-.1),z-.62-q),(*A(a+.05,-.1),z-.62-q),(*A(a+.09,-.1),z-.28),(*A(a,-.1),z)],.05,WOOL(cl(c)),s.q(6,4,3),False,caps=False)
        return .32*n+.1
    if kind=='cloths':
        if L==0:
            for i,c in enumerate(arg):drape(s,(*A(.08+.5*i,-.08),2.0),(*A(.48+.5*i,-.08),1.98),1.12+.12*(i%2),cl(c),2)
            s.tube([(*A(0,-.07),2.01),(*A(.5*n+.08,-.07),2.01)],.018,BARK(),4,False)
        return .5*n+.12
    if kind=='letters':
        if L==0:
            s.two=True
            for r in range(2):
                s.tube([(*A(0,-.1),1.98-.42*r),(*A(.23*n+.1,-.1),1.98-.42*r)],.009,ROPE('e7d2ad'),3,False)
                for i in range(n):a=.07+.23*i+.04*r;z=1.97-.42*r;s.poly([(*A(a,-.1),z),(*A(a+.16,-.1),z),(*A(a+.165,-.13),z-.24),(*A(a+.01,-.12),z-.25)],[(0,1,2,3)],CLOTH(cl(arg[(i+r)%n])))
            s.two=False
        return .23*n+.12
    if kind=='swatch':
        for i,c in enumerate(arg):
            if L==0:s.box(*A(.12+.27*i,-.03),1.5+.27*(i%2),.22,.012,.2,CLOTH(cl(c)),rot)
        return .27*n+.05
    if kind=='coils':
        for i,c in enumerate(arg):
            a=.28+.5*i;m=s.q(12,7,5)
            for r in range(s.q(3,1,0)):s.tube([(*A(a+(.23-.05*r)*sin(2*pi*j/m),-.07),1.65+(.23-.05*r)*cos(2*pi*j/m)) for j in range(m+1)],.03,ROPE(cl(c)),s.q(5,4,3),False,caps=False)
        return .5*n+.06
    if kind=='baskets':
        for i,c in enumerate(arg):
            if L<2:s.rev(*A(.25+.46*i,-.2),1.5+.1*(i%2),[(.1,0),(.19,.12),(.2,.3)],WICK(cl(c)),n=s.q(10,6,5))
        return .46*n+.05
    if kind=='bells':
        for i,c in enumerate(arg):
            if L==0:s.bell(*A(.15+.3*i,-.12),1.92-.1*(i%2),c,.2);s.tube([(*A(.15+.3*i,-.12),1.9-.1*(i%2)),(*A(.15+.3*i,-.02),2.05)],.008,ROPE('e7d2ad'),3,False)
        return .3*n+.05
    if kind=='gloves':
        for i,c in enumerate(arg):
            if L==0:
                s.box(*A(.12+.2*i,-.07),1.55,.1,.04,.28,WOOL(cl(c)),rot)
                for k in range(3):s.box(*A(.085+.035*k+.2*i,-.07),1.45,.026,.035,.11,WOOL(cl(c)),rot)
        return .2*n+.08
    if kind=='tape':                                                # a knotted measuring cord along the wall
        if L<2:
            s.tube([(*A(.1,-.05),1.75),(*A(.1+.3*n,-.05),1.68)],.018,ROPE('d6a032'),4,False)
            for i,c in enumerate(arg):s.ball(*A(.2+.3*i,-.05),1.745-.07*i/n,.045,WOOL(cl(c)),n=6)
        return .3*n+.2
    if kind=='map':
        if L==0:
            s.box(*A(.6,-.02),1.25,1.1,.012,.75,CLOTH('e7d2ad'),rot)
            for i,c in enumerate(arg):s.tube([(*A(.2+.1*i,-.035),1.35+.12*i),(*A(.55+.06*i,-.035),1.5+.05*i),(*A(1.05-.05*i,-.035),1.4+.13*i)],.012,WOOL(cl(c)),3,False)
        return 1.2
    raise KeyError(kind)
def lay(s,txt,g,rot,W_):
    """'things on the floor / things on the wall', spread along a wall that runs from u 0 to W_. What does not fit is left out, last first"""
    for fn,part in zip((low,high),(txt+'/').split('/')):
        it=[(a.split(':')+[''])[:2] for a in part.split()]
        if not it:continue
        b=(len(s.I),len(s.col));w=[fn(s,k,a,g,rot,0) for k,a in it];del s.I[b[0]:];del s.col[b[1]:]          # measure, then place
        while w and sum(w)>W_+.04:
            if s.l==0:print('   left out',s.hn,it[-1],'room',round(W_,2),'needs',round(sum(w),2))
            it.pop();w.pop()
        if not w:continue
        gap=max((W_-sum(w))/(len(w)+1),0);u=gap
        for (k,a),ww in zip(it,w):fn(s,k,a,g,rot,u);u+=ww+gap
