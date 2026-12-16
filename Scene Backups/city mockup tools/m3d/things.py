# furniture and the things from each story
from parts import *
class H_(P):
    def rope(s,a,b,sag=.4,col='c',r=.035):
        a,b=V(a),V(b);p=[a.lerp(b,i/8)-V((0,0,sag*4*(i/8)*(1-i/8))) for i in range(9)];s.tube(p,r,C(col),5,False);return p
    def line(s,a,b,n=5,cols='w',size=.6,sag=.5,long=1.1,kind='cloth'):
        p=s.rope(a,b,sag);A,B_=V(a),V(b);d=(B_-A).normalized()
        for i in range(n):
            f=(i+.5)/n;q=A.lerp(B_,f)-V((0,0,sag*4*f*(1-f)));c=cols[i%len(cols)];w=d*size/2
            if kind=='cloth':
                z=V((0,0,-size*long));o=V((0,-.08,0));s.poly([q-w,q+w,q+w+z+o,q-w*.9+z-o],[(0,1,2,3)],CLOTH(c))
            elif kind=='tri':s.poly([q-w,q+w,q-V((0,0,size))],[(0,1,2)],C(c))
            elif kind=='lamp':s.lamp(q.x,q.y,q.z-.25,c,size*.35)
            elif kind=='hank':s.tube([q,q-V((.1,0,size)),q-V((0,0,size*1.7)),q-V((-.1,0,size)),q],size*.17,WOOL(c),6)
            elif kind=='bell':s.bell(q.x,q.y,q.z,c,size)
            elif kind=='glove':
                s.box(q.x,q.y,q.z-size,size*.4,.1,size*.7,C(c))
                for k in range(4):s.box(q.x-size*.18+k*size*.12,q.y,q.z-size*1.3,size*.08,.1,size*.32,C(c))
    def lamp(s,x,y,z,c='l',r=.22,e=3.):
        s.ball(x,y,z,r,('e','ffb45e' if c in('l','ffd58a','ffc36b') else c,min(e,1.9)),1.35);s.tube([(x,y,z+r*1.2),(x,y,z+r*1.75)],r*.35,BARK(),6,False)
    def bell(s,x,y,z,c='g',S=.4):s.rev(x,y,z-S,[(S*.5,0),(S*.3,S*.3),(S*.24,S*.75),(.02,S*.95)],C(c),n=12)
    def jar(s,x,y,z=0,c='n',S=.5):s.rev(x,y,z,[(S*.3,0),(S*.5,S*.35),(S*.5,S*.7),(S*.22,S*1.05),(S*.28,S*1.2)],X('Plant3',c,1),n=14)
    def pot(s,x,y,z=0,c='r',S=.6):s.rev(x,y,z,[(S*.3,0),(S*.5,S*.25),(S*.45,S*.6)],X('Plant3',c,1),n=14);s.disc(x,y,z+S*.55,S*.43,C('k'),n=14)
    def vat(s,x,y,z=0,c='b',R=.8,h=.8):
        s.rev(x,y,z,[(R*.85,0),(R,h*.5),(R*.92,h)],PLANK(),n=18);s.disc(x,y,z+h*.9,R*.9,WATER(c),n=18);s.rev(x,y,z+h*.7,[(R*1.01,0),(R*.99,.12)],C(c),n=18)
    def basket(s,x,y,z=0,c='g',fill=None,S=.6):
        s.rev(x,y,z,[(S*.35,0),(S*.55,S*.7)],WICK(c),n=14);s.tube([(x-S*.5,y,z+S*.7),(x,y,z+S*1.2),(x+S*.5,y,z+S*.7)],.035,BARK(),5)
        if fill:
            for i in range(6):s.ball(x+S*.28*sin(i),y+S*.28*cos(i),z+S*.7,S*.2,C(fill),n=7)
    def chair(s,x,y,z=0,a=0,c='a',S=1.):
        si,co=sin(rad(a)),cos(rad(a));f=lambda u,v,w:(x+(u*co-v*si)*S,y+(u*si+v*co)*S,z+w*S)
        for u in (-.22,.22):
            s.tube([f(u,-.2,0),f(u,-.2,.48)],.04,BARK(c),5,False);s.tube([f(u,.22,0),f(u,.25,1.05)],.04,BARK(c),5,False)
        s.poly([f(-.26,-.24,.5),f(.26,-.24,.5),f(.26,.26,.5),f(-.26,.26,.5)],[(0,1,2,3)],SPLIT(c));s.tube([f(-.24,.25,.9),f(.24,.25,.9)],.06,ROPE(c),5,False)
    def stool(s,x,y,z=0,c='g'):
        s.rev(x,y,z,[(.24,0),(.15,.22),(.26,.45)],WOOL(c),n=12);s.disc(x,y,z+.45,.26,CLOTH(c),n=12)
    def table(s,x,y,z=0,w=2.2,d=.9,a=0,cups=3):
        s.box(x,y,z+.72,w,d,.1,PLANK(),a)
        for u in (-.4,.4):px,py=x+u*w*cos(rad(a)),y+u*w*sin(rad(a));s.tube([(px,py,z),(px,py,z+.75)],.1,ROOT(),6,False)
        for i in range(cups):u=(i+.5)/cups-.5;s.rev(x+u*w*.8*cos(rad(a)),y+u*w*.8*sin(rad(a)),z+.82,[(.07,0),(.11,.14)],C('tgrpc'[i%5]),n=8)
    def bed(s,x,y,z=0,c='p',a=0,S=1.):
        s.box(x,y,z+.12,1.9*S,.9*S,.22,PLANK(),a);s.box(x,y,z+.34,1.8*S,.82*S,.14,WOOL('w'),a);si,co=sin(rad(a)),cos(rad(a))
        s.box(x+.25*S*co,y+.25*S*si,z+.48,1.25*S,.86*S,.08,CLOTH(c),a);s.box(x-.65*S*co,y-.65*S*si,z+.48,.38*S,.6*S,.12,WOOL('c'),a)
    def boot(s,x,y,z=0,c='n',S=1.):s.box(x,y,z,.2*S,.42*S,.15*S,C(c));s.box(x,y+.1*S,z+.12*S,.2*S,.22*S,.35*S,C(c))
    def slate(s,x,y,z=0,n=5,w=.9,h=.7,c='w',leg=True):
        if leg:
            for u in (-1,1):s.tube([(x+u*w*.45,y-.1,z),(x+u*w*.3,y,z+.5+h)],.04,BARK(),5,False)
        z0=z+(.5 if leg else 0);s.box(x,y-.12,z0,w,.06,h,C('k'))
        for i in range(n):s.box(x-.04*(i%3),y-.17,z0+.12+i*(h-.2)/n,w*(.75-.15*(i%3)),.02,.035,C(c))
    def drum(s,x,y,z=0,c='r',R=.45):s.rev(x,y,z,[(R*.8,0),(R,.35),(R*.85,.7)],WOOL(c),n=16);s.disc(x,y,z+.7,R*.85,C('c'),n=16)
    def ladder(s,a,b,w=.6,n=None,col='a',rungs=None):
        a,b=V(a),V(b);d=b-a;sd=d.cross(V((0,1,0)) if abs(d.y)<abs(d.z) else V((0,0,1))).normalized()*w/2;n=n or max(3,int(d.length/.4))
        for k in (-1,1):s.tube([a+sd*k,b+sd*k],.055,ROPE(col),5,False)
        for i in range(1,n if rungs is None else rungs):q=a.lerp(b,i/n);s.tube([q-sd,q+sd],.04,BARK(),5,False)
    def stair(s,a,b,w=1.1,n=None,rail=True):
        a,b=V(a),V(b);d=b-a;n=n or max(2,int(abs(d.z)/.25));h=V((d.x,d.y,0)).normalized();sd=V((h.y,-h.x,0))*w/2;run=V((d.x,d.y,0)).length/n
        for i in range(n):q=a.lerp(b,(i+.5)/n);s.box(q.x,q.y,q.z,max(.3,run),w,.1,PLANK(),math.degrees(math.atan2(h.y,h.x)))
        if rail:
            for k in (-1,1):s.tube([a+sd*k+V((0,0,.95)),b+sd*k+V((0,0,.95))],.05,ROPE(),5,False);s.tube([a+sd*k,b+sd*k],.07,BARK(),5,False)
    def spiral(s,x,y,z,R,h,turns=1.,a0=0,w=.8):
        n=max(5,int(h/.27));p=[]
        for i in range(n):
            a=a0+360*turns*i/n;px,py=polar(x,y,R+w/2,a);zz=z+h*i/n
            s.box(px,py,zz,.42,w,.09,PLANK(),a);p.append((*polar(x,y,R+w,a),zz+.95))
            if i%3==0:s.tube([(*polar(x,y,R+w,a),zz),(*polar(x,y,R+w,a),zz+.95)],.035,BARK(),4,False)
        s.tube(p,.05,ROPE(),5)
    def rail(s,pts,h=.95,col='a',post=True,m=None):
        p=[V(v) for v in pts];up=V((0,0,h));s.tube([v+up for v in p],.06,m or ROPE(col),6,False);s.tube([v+up*.5 for v in p],.03,C('c'),4,False)
        if post:
            for v in p:s.tube([v,v+up*1.05],.07,BARK(),5,False)
    def deck(s,x,y,z,w,d,rail='flr',m=None):
        s.box(x,y,z-.14,w,d,.14,m or PLANK());a,b,c,e=(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)
        seg=dict(f=(a,b),r=(b,c),l=(e,a),b=(c,e))
        for k in rail:
            p,q=map(V,seg[k]);n=max(2,int((q-p).length/1.2));s.rail([p.lerp(q,i/n) for i in range(n+1)])
    def pool(s,x,y,z=.04,R=1.5,c='t',sy=.7,stones=True):
        s.disc(x,y,z,R,WATER(c),sy);s.rev(x,y,z-.1,[(R*1.16,0),(R*1.08,.2),(R,.16)],ROOT('6b4658'),sy)
    def pour(s,a,b,c='s',r=.06):
        a,b=V(a),V(b);m=a.lerp(b,.4);m.z=a.z-(a.z-b.z)*.12;s.tube([a,m,b],r,WATER(c),6)
    def coil(s,x,y,z=0,c='g',R=.6,turns=3):
        s.tube([(x+R*sin(i*pi/4),y+R*cos(i*pi/4),z+.1+i*.22/8) for i in range(turns*8+1)],.12,ROPE(c),7,False)
    def wheel(s,x,y,z,R=.7,c='n',a=0,spokes=10,rim=.07):
        co,si=cos(rad(a)),sin(rad(a));f=lambda g,r:(x+r*sin(g)*co,y+r*sin(g)*si,z+r*cos(g))
        s.tube([f(2*pi*i/24,R) for i in range(25)],rim,BARK(c),6,False)
        for i in range(spokes):s.tube([(x,y,z),f(2*pi*i/spokes,R)],rim*.45,BARK('a'),4,False)
        s.ball(x,y,z,rim*1.8,BARK(),n=8)
    def spinner(s,x,y,z=0,c='n',a=0):
        s.wheel(x,y,z+1,.62,c,a);s.box(x,y,z+.28,1.2,.3,.08,PLANK(),a)
        for u in (-.45,.45):s.tube([(x+u,y,z),(x+u*.3,y,z+1)],.05,BARK(),5,False)
    def sack(s,x,y,z=0,c='w',S=1.):s.ball(x,y,z+.4*S,.5*S,WOOL(c),.85);s.tuft((x,y,z+.8*S),.3*S,('b08458','e7d2ad'),roof=False,n=6)
    def sheaf(s,x,y,z=0,S=1.5,kind='muhly',n=26):
        s.tuft((x,y,z),S,THATCH[kind][1],(0,0,1),roof=False,n=n);s.tube([(x,y,z+.25*S),(x,y,z+.4*S)],.14*S,ROPE('g'),8,False)
    def tree(s,x,y,z=0,h=1.,kind='fir'):
        s.tube([(x,y,z),(x,y,z+h)],[h*.05,h*.015],BARK(),5,False);cols=THATCH[kind][1]
        for i in range(7):
            f=i/7;r=h*.38*(1-f);zz=z+h*(.22+.75*f)
            for k in range(9):a=2*pi*(k+f*3)/9;w=V((cos(a),-sin(a),0))*h*.045;c=V((x,y,zz));s.poly([c-w,c+w,(x+r*sin(a),y+r*cos(a),zz-r*.35)],[(0,1,2)],C(cols[k%3]))
    def plant(s,x,y,z=0,c='p',h=.5,leaf='e'):
        for i in range(5):a=i*1.3;e=(x+.2*sin(a),y+.2*cos(a),z+h*(.6+.4*sin(i*2)**2));s.tube([(x,y,z),e],.025,C(leaf),4,False);s.ball(*e,.1,C(c),n=6)
    def stump(s,x,y,z=0,R=.4,h=.5,leaf=False):
        s.rev(x,y,z,[(R*1.3,0),(R,.15),(R*.95,h)],BARK('8a5a46'),n=14);s.disc(x,y,z+h,R*.95,X('Cord6','c49673',.9),n=14)
        if leaf:s.tuft((x,y,z+h),.8,THATCH['leaf'][1],roof=False,n=12)
    def cart(s,x,y,z=0):
        s.box(x,y,z+.55,1.8,1,.4,PLANK())
        for u in (-.55,.55):s.wheel(x+u,y-.58,z+.45,.45,spokes=8)
        s.tube([(x+.9,y,z+.7),(x+2,y,z+.95)],.05,BARK(),5,False)
    def flag(s,x,y,z,c='r',h=2.6,w=1.1,long=.7):
        s.tube([(x,y,z),(x,y,z+h)],[.07,.04],BARK(),6,False);t=z+h-.1
        s.poly([(x,y,t),(x+w*.5,y+.15,t-.1),(x+w,y-.05,t),(x+w,y-.05,t-long),(x+w*.5,y+.15,t-long-.08),(x,y,t-long)],[(0,1,4,5),(1,2,3,4)],CLOTH(c))
    def kite(s,x,y,z,tie,c='t',S=1.):
        s.poly([(x,y,z+S*.7),(x+S*.5,y,z),(x,y,z-S*.8),(x-S*.5,y,z)],[(0,1,2,3)],CLOTH(c))
        s.ball(x,y-.06,z,S*.24,C('w'),.6,sy=.2);s.ball(x,y-.12,z,S*.11,C('k'),sy=.2);s.rope((x,y,z-S*.8),tie,.5,'c',.015)
    def scope(s,x,y,z=0,a=35):
        for i in range(3):s.tube([(*polar(x,y,.5,i*120),z),(x,y,z+1.2)],.04,BARK(),5,False)
        d=V((sin(rad(a)),-.5,.75)).normalized();c=V((x,y,z+1.3));s.tube([c-d*.6,c+d*.9],[.12,.2],C('g'),9,False)
    def darn(s,x,y,z,S=1.,cols='gc'):
        for i in range(9):
            u=(i/8-.5)*S;k=S/2*math.sqrt(max(.1,1-(2*u/S)**2));s.tube([(x+u,y,z-k),(x+u,y,z+k)],.04,WOOL(cols[0]),4,False);s.tube([(x-k,y-.05,z+u),(x+k,y-.05,z+u)],.04,WOOL(cols[1]),4,False)
    def toy(s,x,y,z,c='c'):
        s.ball(x,y,z+.18,.17,WOOL(c),n=8);s.ball(x,y,z+.43,.12,WOOL(c),n=8);s.box(x,y-.17,z+.2,.05,.03,.12,C('r'))
    def swing(s,x,y,z,drop=1.6,c='r',w=.7):
        for u in (-w/2,w/2):s.tube([(x+u,y,z),(x+u,y,z-drop)],.03,C('c'),4,False)
        s.box(x,y,z-drop,w+.1,.3,.06,C(c))
    def person(s,x,y,z=0,c='t',S=1.,skin=None):
        skin=skin or ('8a5a46','b07a5a','5f3d30')[int(abs(x*7+y*3))%3]
        s.rev(x,y,z+.3*S,[(.3*S,0),(.26*S,.5*S),(.2*S,1.05*S),(.07*S,1.18*S)],C(c),n=10)
        for u in (-.1,.1):s.box(x+u*S,y,z,.12*S,.16*S,.35*S,C('k'))
        for u in (-1,1):s.tube([(x+u*.18*S,y,z+1.36*S),(x+u*.31*S,y-.06,z+1.02*S),(x+u*.3*S,y-.16,z+.8*S)],[.09*S,.06*S],C(c),6,False)
        s.ball(x,y,z+1.61*S,.15*S,C(skin),1.15,n=10);s.ball(x,y+.03*S,z+1.69*S,.15*S,C('k'),.8,n=10)
