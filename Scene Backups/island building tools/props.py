# Everyday things for the island's buildings, all made from the island's wood, bark, pods, grass and yarn. Adds methods to Build.
from common import *
from contextlib import contextmanager
import functools
@contextmanager
def place(s,x,y,z,yaw=0.,k=1.):
    """everything made inside is built at the origin (front towards +z) and then moved"""
    M=[s.m,s.p,s.f,s.col];n=[len(m.P) for m in M];yield
    a=np.radians(yaw);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
    for m,i in zip(M,n):
        for j in range(i,len(m.P)): m.P[j]=m.P[j]@R*k+np.array([x,y,z]);m.N[j]=m.N[j]@R
Build.place=place
def prop(small=False):
    def d(f):
        @functools.wraps(f)
        def g(s,x,y,z,yaw=0.,*a,k=1.,**kw):
            if s.l==2 or (small and s.l==1): return
            rg=s.rg;s.rg=np.random.default_rng(int(abs(x*131+z*977+y*53))%99991)
            with s.place(x,y,z,yaw,k): f(s,*a,**kw)
            s.rg=rg
        setattr(Build,f.__name__,g);return g
    return d
def block(s,w,h,d,y=0.,x=0.,z=0.):
    if s.l: return
    a,b,c,e=x-w/2,x+w/2,z-d/2,z+d/2;s.solid([[[a,y,c],[a,y,e]],[[a,y+h,c],[a,y+h,e]],[[b,y+h,c],[b,y+h,e]],[[b,y,c],[b,y,e]]]);[s.solid([[[a,y,q],[b,y,q]],[[a,y+h,q],[b,y+h,q]]]) for q in(c,e)]
Build.block=block
I=np.eye(3);W4=('gold','tan','ivory','fir')
YC=('rose','indigo','sun','teal','muhly','lilac','coral','peri','moss','mauve','cream')
def _c(c): return C[c] if isinstance(c,str) else np.asarray(c,float)
def bx(s,c,size,col='tan',layer=PLANK,ax=I,m=None,tile=1.2): s.box(c,ax,size,layer,_c(col),m=m,tile=tile)
def lg(s,a,b,r=.04,col='fir',layer=ROPE,ends=False): s.log([a,b],r,r*.92,_c(col),n=2,sides=8,layer=layer,ends=ends)
def lt(s,c,pr,col,layer=COIL,n=12,reps=2.,vp=.4,m=None,up=(0,1,0),glow=0.): (m or s.m).lathe(np.asarray(c,float),pr,layer,_c(col),s.q(n,max(6,n//2),5),reps,vp,up,glow)
def yarn(s,c,r,col): t=np.linspace(-np.pi/2,np.pi/2,s.q(8,5,4));lt(s,c,np.c_[np.cos(t)*r+.001,(np.sin(t)+1)*r*.96],col,CORD,12,5.,.3)
def soft(s,c,w,l,h,col): s.pad(np.asarray(c,float),w,l,h,_c(col))
def flat(s,x0,x1,z0,z1,y,col,layer=WICK,tile=.8): s.grid(np.array([[[x0,y,z1],[x1,y,z1]],[[x0,y,z0],[x1,y,z0]]]),layer,_c(col),tile,tile,two=False)

# ---- tables, seats, storage ----
@prop()
def table(s,w=1.6,d=.8,h=.74,col='gold'):
    n=max(2,int(round(d/.2)))
    for i in range(n): bx(s,[0,h-.03,-d/2+d*(i+.5)/n],[w+.02*np.sin(i*3),.055,d/n-.012],_c(W4[(i+int(w*10))%3])*.85)
    for i in(-1,1):
        bx(s,[i*(w/2-.16),h-.1,0],[.07,.09,d*.86],'fir')
        for j in(-1,1): lg(s,[i*(w/2-.1),0,j*(d/2-.09)],[i*(w/2-.15),h-.05,j*(d/2-.12)],.042,'plum')
    if h>.5: lg(s,[-w/2+.12,h*.3,0],[w/2-.12,h*.3,0],.03,'fir');[lg(s,[i*(w/2-.12),h*.3,-d/2+.1],[i*(w/2-.12),h*.3,d/2-.1],.028,'fir') for i in(-1,1)]
    s.block(w,h,d)
@prop()
def bench(s,w=1.6,h=.44,d=.36,pad=None):
    bx(s,[0,h-.035,0],[w,.07,d],_c('gold')*.9)
    for i in(-1,1): bx(s,[i*(w/2-.18),(h-.06)/2,0],[.08,h-.06,d*.85],'fir')
    if pad: soft(s,[0,h,0],w*.96,d*.95,.09,pad)
    s.block(w,h,d)
@prop()
def stool(s,h=.45,r=.2,col='rose'):
    s.m.disc(np.array([0,h,0]),r,_c('gold'),n=s.q(14,8));lt(s,[0,h-.06,0],[(r*.9,0),(r,.01),(r,.06)],'fir',COIL,14);[lg(s,[r*1.05*np.cos(a),0,r*1.05*np.sin(a)],[r*.6*np.cos(a),h-.04,r*.6*np.sin(a)],.025,'plum') for a in(.5,2.6,4.7)]
    if col: lt(s,[0,h,0],[(r*.9,0),(r*.97,.03),(r*.8,.07),(.005,.08)],col,CORD,14,5.,.3)
@prop()
def shelf(s,w=1.8,h=1.9,d=.36,rows=4,fill=('yarn','jars','cloth','baskets')):
    for i in(-1,1):
        for j in(-1,1): lg(s,[i*w/2,0,j*d*.42],[i*w/2,h+.08,j*d*.42],.032,'plum')
    lg(s,[-w/2,h*.15,-d*.44],[w/2,h*.95,-d*.44],.014,'gold')
    for r in range(rows):
        y=.16+(h-.2)*r/max(rows-1,1);bx(s,[0,y-.02,0],[w+.05,.04,d],_c(W4[r%3])*.85);kd=fill[r%len(fill)];x=-w/2+.2
        while x<w/2-.12:
            q=s.rg.uniform()
            if kd=='yarn': yarn(s,[x,y,s.rg.uniform(-.04,.04)],.085+.03*q,YC[int(s.rg.integers(len(YC)))]);x+=.22+.03*q
            elif kd=='jars': h_=.16+.12*q;lt(s,[x,y,0],[(.06,0),(.09,h_*.3),(.085,h_*.65),(.05,h_*.85),(.065,h_*.88),(.065,h_*.95),(.004,h_*1.05)],('gold','plum','coral','teal','ivory')[int(s.rg.integers(5))],COIL,9);x+=.24+.1*q
            elif kd=='cloth':
                if x>w/2-.3: break
                [soft(s,[x+.12,y+.06*i,0],.4,d*.85,.065,YC[int(s.rg.integers(len(YC)))]) for i in range(2+int(q*3))];x+=.5
            elif kd=='baskets':
                if x>w/2-.25: break
                lt(s,[x+.08,y,0],[(.11,0),(.14,.1),(.15,.2),(.135,.2),(.11,.05)],'tan',WICK,10,3.,.4,m=s.p);yarn(s,[x+.08,y+.08,0],.115,YC[int(s.rg.integers(len(YC)))]);x+=.4
            elif kd=='bowls': [lt(s,[x,y+.03*i,0],[(.04,0),(.085,.04),(.1,.07),(.09,.068),(.004,.03)],('gold','cream','rose','teal')[(i+int(q*9))%4],COIL,9) for i in range(1+int(q*4))];x+=.28
            elif kd=='rolls': lt(s,[x,y+.055,-d*.42],[(.004,0),(.055,.004),(.055,d*.84),(.004,d*.85)],YC[int(s.rg.integers(len(YC)))],CORD,8,3.,.3,up=(0,0,1));x+=.125
    s.block(w,h,d)
@prop()
def chest(s,w=.9,h=.5,d=.5,col='fir'):
    bx(s,[0,h*.37,0],[w,h*.74,d],_c(col)*1.1);t=np.linspace(0,np.pi,s.q(9,6,4));P=np.stack([np.stack([np.full(len(t),x),h*.74+np.sin(t)*h*.26,np.cos(t)*(d/2+.015)],-1) for x in(-w/2-.015,w/2+.015)]);s.grid(P,PLANK,_c('gold')*.85,1.,1.,m=s.m)
    for x in(-w/2-.01,w/2+.01): s.m.add(np.r_[[[x,h*.74,0]],np.c_[np.full(len(t),x),h*.74+np.sin(t)*h*.26,np.cos(t)*(d/2)]],np.tile([np.sign(x),0,0.],(len(t)+1,1)),np.zeros((len(t)+1,2)),PLANK,_c('gold')*.7,np.array([[0,i+1,i+2][::-1 if x>0 else 1] for i in range(len(t)-1)]))
    for x in(-w*.3,w*.3): bx(s,[x,h*.4,d/2+.01],[.06,h*.74,.02],'plum')
    bx(s,[0,h*.68,d/2+.015],[.1,.1,.03],'sun',COIL);s.block(w,h,d)
@prop()
def crate(s,w=.6,h=.42,d=.45,fill='cloth'):
    for y in(.06,h*.5,h-.06):
        for z in(-1,1): bx(s,[0,y,z*d/2],[w,h*.22,.025],_c('tan')*.85)
        for x in(-1,1): bx(s,[x*w/2,y,0],[.025,h*.22,d],_c('gold')*.8)
    for x in(-1,1): [lg(s,[x*(w/2-.03),0,z*(d/2-.03)],[x*(w/2-.03),h,z*(d/2-.03)],.02,'fir') for z in(-1,1)]
    bx(s,[0,.02,0],[w,.03,d],'fir');bx(s,[0,h*.5,0],[w*.94,.02,d*.94],'brown')
    if fill=='cloth': [soft(s,[(i%2-.5)*w*.44,h*.5+.09*(i//2),0],w*.45,d*.85,.1,YC[int(s.rg.integers(11))]) for i in range(4)]
    if fill=='yarn': [yarn(s,[(i%3-1)*w*.3,h*.5,(i//3-.5)*d*.45],.1,YC[int(s.rg.integers(11))]) for i in range(6)]
    if fill=='fruit': [yarn(s,[(i%4-1.5)*w*.22,h*.5+.03*(i%2),(i//4-1)*d*.28],.065,('coral','rose','orange')[i%3]) for i in range(12)]
    s.block(w,h,d)
@prop()
def bed(s,w=1.1,l=2.,col='rose',col2='indigo'):
    for i in(-1,1): lg(s,[i*w/2,.28,-l/2-.05],[i*w/2,.28,l/2+.05],.06,'fir',KNIT,True);[lg(s,[i*w/2,0,j*l/2],[i*w/2,.62 if j<0 else .42,j*l/2],.05,'plum') for j in(-1,1)]
    for j,y in((-1,.55),(-1,.4),(1,.36)): lg(s,[-w/2,y,j*l/2],[w/2,y,j*l/2],.035,'tan')
    bx(s,[0,.27,0],[w-.06,.06,l],'gold');soft(s,[0,.29,0],w-.05,l-.04,.2,'cream');soft(s,[.02,.46,-l/2+.28],w*.66,.38,.17,col2)
    U,V=np.meshgrid(np.linspace(-1,1,s.q(21,9,5)),np.linspace(0,1,s.q(13,6,4)));x=U*(w/2+.07);z=-l/2+.62+V*(l-.68);y=.515-.2*np.clip((np.abs(U)-.82)/.18,0,1)**1.4+.016*np.sin(U*7+V*5)+.012*np.sin(V*14+U*3);st=np.array([_c(col),_c('cream'),_c(col2),_c(col),_c('sun')])[np.floor(V*8.99).astype(int)%5];s.grid(np.stack([x,y,z],-1),WOOL,st*.95,.6,.6);soft(s,[0,.49,-l/2+.66],w*1.02,.2,.06,'cream');s.block(w,.5,l)
# ---- things on tables and floors ----
@prop(True)
def bowl(s,r=.14,h=.09,col='gold',fill=None,fc='coral'):
    lt(s,[0,0,0],[(r*.4,0),(r*.85,h*.5),(r,h),(r*.9,h*.97),(r*.6,h*.4),(.005,h*.3)],col,COIL,12)
    if fill=='fruit':
        for i in range(5): a=i*1.257;q=r*.5*(i>0);lt(s,[q*np.cos(a),h*.4+.04*(i==0),q*np.sin(a)],[(.005,0),(r*.3,r*.12),(r*.36,r*.33),(r*.22,r*.58),(.005,r*.66)],(fc,'rose','sun')[i%3],COIL,8)
    if fill=='soup': s.m.disc(np.array([0,h*.75,0]),r*.8,_c(fc),n=12,layer=WEAVE)
@prop(True)
def cups(s,n=4,r=.3,col='cream'):
    for i in range(n): a=i*2*np.pi/n+s.rg.uniform(-.25,.25);q=r*s.rg.uniform(.85,1.15);lt(s,[q*np.cos(a),0,q*np.sin(a)],[(.025,0),(.04,.03),(.042,.075),(.035,.074),(.03,.03),(.004,.025)],(col,'rose','teal','sun')[i%4],COIL,8);s.m.disc(np.array([q*np.cos(a),.06,q*np.sin(a)]),.034,_c('coral')*.6,n=8,layer=WEAVE)
@prop(True)
def kettle(s,r=.13,col='plum'):
    lt(s,[0,0,0],[(r*.6,0),(r,r*.5),(r*.97,r*.95),(r*.55,r*1.4),(r*.2,r*1.48),(r*.24,r*1.62),(.004,r*1.75)],col,COIL,14);s.m.tube(cr([[r*.85,r*.6,0],[r*1.35,r*.85,0],[r*1.7,r*1.4,0]],5),np.linspace(.03,.015,6),ROPE,_c('gold'),6,vlen=.3)
    t=np.linspace(0,np.pi,9);s.m.tube(np.c_[np.cos(t)*r*.8,r*1.05+np.sin(t)*r*1.25,0*t],.013,CORD,_c('cream'),5,vlen=.2)
@prop(True)
def jar(s,r=.1,h=.24,col='gold',lid='fir'):
    lt(s,[0,0,0],[(r*.7,0),(r,h*.3),(r*.95,h*.65),(r*.6,h*.85),(r*.66,h*.9)],col,COIL,10)
    if lid: lt(s,[0,h*.88,0],[(r*.74,0),(r*.74,h*.06),(r*.2,h*.1),(r*.14,h*.2),(.004,h*.22)],lid,COIL,10)
@prop(True)
def loaf(s): bx(s,[0,.012,0],[.42,.024,.24],'fir');lt(s,[-.16,.07,0],[(.005,0),(.055,.03),(.065,.12),(.06,.2),(.055,.21),(.002,.215)],'gold',HESS,10,2.,.3,m=s.p,up=(1,0,0));[bx(s,[.09+.035*i,.07,.01*i],[.018,.1,.1],'tan',HESS,m=s.p) for i in range(2)]
@prop(True)
def game(s):
    bx(s,[0,.02,0],[.42,.035,.42],'gold')
    for i in range(6):
        for j in range(6):
            if (i+j)%2: bx(s,[-.175+.07*i,.038,-.175+.07*j],[.068,.004,.068],'plum')
    for k in range(11): lt(s,[-.175+.07*int(s.rg.integers(6)),.04,-.175+.07*int(s.rg.integers(6))],[(.018,0),(.02,.012),(.008,.03),(.012,.045),(.002,.055)],('rose','teal')[k%2],COIL,7)
@prop(True)
def chart(s,w=.9,d=.6):
    U,V=np.meshgrid(np.linspace(-1,1,9),np.linspace(1,-1,5));s.grid(np.stack([U*w/2,.008+.15*np.clip(np.abs(U)-.85,0,1),V*d/2],-1),MAT,_c('cream'),2.,2.);t=np.linspace(0,2*np.pi,24,endpoint=False);q=.75+.12*np.sin(t*3+1)+.07*np.sin(t*5);s.m.tube(np.c_[np.cos(t)*w*.36*q,0*t+.014,np.sin(t)*d*.4*q],.005,CORD,_c('rose'),4,closed=True,vlen=.2)
    for x,z in((-.2,.05),(.1,-.1),(.22,.08),(-.05,.15)): lt(s,[x*w,.01,z*d],[(.012,0),(.014,.012),(.004,.03)],'indigo',COIL,6)
    for x,z in((-.38,-.4),(.38,.38)): lt(s,[x*w,.01,z*d],[(.03,0),(.04,.02),(.02,.05),(.004,.06)],'plum',COIL,8)
@prop()
def basket(s,r=.28,h=.3,fill='yarn',col='tan',cols=YC,handle=False):
    lt(s,[0,0,0],[(r*.78,.0),(r*.92,h*.4),(r,h),(r*.93,h),(r*.8,h*.3)],col,WICK,14,3.,.5,m=s.p);lt(s,[0,h-.02,0],[(r*.93,.0),(r*1.05,.012),(r*1.05,.035),(r*.93,.045)],'fir',CORD,14,6.,.3)
    s.m.disc(np.array([0,h*.45,0]),r*.9,_c('brown')*.7,n=10,layer=WEAVE)
    if fill in('yarn','fruit'):
        for i in range(7): a=i*2*np.pi/6;q=r*.55*(i<6);b=r*(.36 if fill=='yarn' else .3)*s.rg.uniform(.85,1.1);yarn(s,[q*np.cos(a),h*(.5 if i<6 else .7),q*np.sin(a)],b,cols[(i+int(s.rg.integers(9)))%len(cols)])
    if fill=='cloth': [soft(s,[.03*i,h*.45+.1*i,-.02*i],r*1.4,r*1.3,.12,cols[(i*3+int(s.rg.integers(9)))%len(cols)]) for i in range(3)]
    if fill=='grass' and s.l==0: [tuft(s.f,[.3*r*np.cos(i*2.1),h*.7,.3*r*np.sin(i*2.1)],[np.cos(i*2.1)*.5,1,np.sin(i*2.1)*.5],r*1.1,('red','olive','sage')[i%3],i) for i in range(3)]
    if handle: t=np.linspace(0,np.pi,9);s.m.tube(np.c_[np.cos(t)*r*.97,h+np.sin(t)*r*1.1,0*t],.018,CORD,_c('fir'),5,vlen=.2)
@prop()
def rolls(s,n=6,L=1.6,r=.13,cols=YC):
    """rolled rugs, stacked and tied; they lie along z"""
    row=int(np.ceil((np.sqrt(8*n+1)-1)/2));k=0
    for j in range(row):
        for i in range(row-j):
            if k>=n: break
            c=np.array([(i-(row-j-1)/2)*2.02*r,r+j*r*1.74,0]);l=L*s.rg.uniform(.88,1.);q=s.rg.uniform(-.06,.06);s.p.tube(np.array([c+[0,0,q-l/2],c+[0,0,q+l/2]]),r,WOOL,_c(cols[k%len(cols)]),s.q(12,7,5),vlen=.8,reps=2.)
            for sg in(-1,1):
                e=c+[0,0,q+sg*l/2];s.m.disc(e,r,_c('cream')*.8,[0,0,sg],s.q(12,7,5),layer=END);lt(s,c+[0,0,q+sg*l*.28-.025],[(r*.98,0),(r*1.06,.01),(r*1.06,.04),(r*.98,.05)],'cream',CORD,12,5.,.3,up=(0,0,1))
            k+=1
    s.block(row*2*r,row*r*1.7,L)
@prop(True)
def folded(s,n=4,w=.5,d=.38,cols=YC):
    o=int(s.rg.integers(9));y=0
    for i in range(n): h=.065+.02*s.rg.uniform();soft(s,[s.rg.uniform(-.02,.02),y,s.rg.uniform(-.02,.02)],w*s.rg.uniform(.92,1.),d*s.rg.uniform(.92,1.),h,cols[(i*3+o)%len(cols)]);y+=h*.93
@prop(True)
def broom(s,lean=.16,h=1.35): lg(s,[0,.25,lean*.6],[0,h,-lean],.016,'tan');lt(s,[0,.0,lean],[(.15,0),(.12,.12),(.05,.3),(.03,.36)],'muhly',THATCH,10,1.,.4,m=s.p,up=(0,1,-lean*1.4));lt(s,[0,.28,lean*.62],[(.05,0),(.055,.03),(.045,.07)],'rose',CORD,8,4.,.2)
@prop()
def bucket(s,r=.17,h=.3,water='teal'):
    lt(s,[0,0,0],[(r*.8,0),(r*.9,h*.5),(r,h),(r*.92,h),(r*.85,h*.5)],'gold',PLANK,12,2.,.6);[lt(s,[0,h*f,0],[(r*(.8+.2*f),0),(r*(.8+.2*f)+.012,.008),(r*(.8+.2*f)+.012,.03),(r*(.8+.2*f),.038)],'plum',CORD,12,5.,.2) for f in(.2,.75)]
    if water: s.m.disc(np.array([0,h*.8,0]),r*.95,_c(water),n=12,layer=WEAVE)
    t=np.linspace(0,np.pi,9);s.m.tube(np.c_[np.cos(t)*r,h*.95+np.sin(t)*r*.95,.25*np.sin(t)*r],.01,CORD,_c('cream'),4,vlen=.2)
@prop(True)
def slippers(s,n=3,cols=('rose','teal','indigo','sun')):
    for i in range(n):
        for j in(-1,1): q=s.rg.uniform(-.03,.03);x=(i-(n-1)/2)*.34+j*.065;soft(s,[x,0,q],.1,.27,.035,'cream');soft(s,[x,.015,q+.06],.1,.15,.07,cols[i%len(cols)])
@prop(True)
def mat(s,w=1.3,d=.75,col='tan',edge='rose'):
    flat(s,-w/2,w/2,-d/2,d/2,.022,_c(col)*.9,MAT);[bx(s,[0,.012,j*d/2],[w,.024,.05],edge,WICK,m=s.p) for j in(-1,1)];[bx(s,[i*w/2,.012,0],[.05,.024,d],edge,WICK,m=s.p) for i in(-1,1)]
@prop()
def rug(s,w=2.,d=1.4,cols=('rose','cream','indigo','sun')):
    U,V=np.meshgrid(np.linspace(-1,1,s.q(21,11,3)),np.linspace(1,-1,s.q(17,9,3)));m=np.floor(np.maximum(np.abs(U),np.abs(V))*4.99+np.where(np.abs(U)+np.abs(V)<.7,1,0)).astype(int)%len(cols);s.grid(np.stack([U*w/2,.025+.006*np.sin(U*9+V*7),V*d/2],-1),WICK,np.array([_c(c) for c in cols])[m],.7,.7,two=False)
    if s.l==0: [s.thread([-w/2+w*(i+.5)/24,.02,j*d/2],[-w/2+w*(i+.5)/24+.01*np.sin(i*3),.012,j*(d/2+.1)],.007,_c('cream')) for i in range(24) for j in(-1,1)]
@prop()
def plant(s,r=.24,h=.34,kinds=('red','olive','sage')):
    lt(s,[0,0,0],[(r*.7,0),(r*.95,h*.4),(r,h),(r*.9,h)],'gold',WICK,12,3.,.4,m=s.p);s.m.disc(np.array([0,h*.9,0]),r*.92,_c('brown')*.6,n=10,layer=WEAVE)
    if s.l==0: [tuft(s.f,[.3*r*np.cos(i*2.1),h*.85,.3*r*np.sin(i*2.1)],[np.cos(i*2.1)*.5,1,np.sin(i*2.1)*.5],r*1.7,kinds[i%len(kinds)],i) for i in range(3)]
# ---- cloth ----
def hang(s,c,w,h,col,layer=WOOL,fold=.03,right=(1,0,0),stripe=None):
    """cloth hanging from a line, its top at c"""
    r=nz(np.asarray(right,float));n=np.cross(r,UP);U,V=np.meshgrid(np.linspace(-1,1,s.q(15,6,3)),np.linspace(0,1,s.q(7,4,2)));P=np.asarray(c,float)+r*(U*w/2*(1-.06*V))[...,None]-UP*(V*h*(1+.03*np.sin(U*6)))[...,None]+n*(fold*np.sin(U*8+c[0])*V)[...,None];cc=_c(col)*np.ones(P.shape)
    if stripe is not None: cc=np.where((np.abs(V-.8)<.1)[...,None],_c(stripe),cc)
    s.grid(P,layer,cc,.6,.6)
@prop()
def hooks(s,w=1.6,n=5,y=1.6,things=('shawl','hat','bag','shawl','scarf')):
    """pegs on a wall; the wall is at z=0"""
    bx(s,[0,y,.02],[w,.09,.05],'fir')
    for i in range(n):
        x=-w/2+w*(i+.5)/n;lg(s,[x,y,.04],[x,y+.03,.14],.014,'gold');t=things[i%len(things)]
        if t=='shawl': hang(s,[x,y+.02,.11],.34,.85,YC[int(s.rg.integers(10))],fold=.04,stripe='cream')
        elif t=='scarf': hang(s,[x,y+.02,.11],.16,1.,YC[int(s.rg.integers(10))],fold=.02,stripe='sun')
        elif t=='hat': lt(s,[x,y-.02,.06],[(.23,0),(.12,.05),(.1,.1),(.085,.17),(.004,.19)],'tan',WICK,14,3.,.4,m=s.p,up=(0,.25,1));lt(s,[x,y-.01,.1],[(.125,0),(.128,.03)],'rose',CORD,12,4.,.2,up=(0,.25,1))
        elif t=='bag': [s.thread([x+j*.1,y-.42,.11],[x,y+.02,.11],.01,_c('cream')) for j in(-1,1)];lt(s,[x,y-.72,.12],[(.1,0),(.14,.1),(.13,.3),(.1,.31)],'gold',WICK,10,3.,.4,m=s.p)
def dryline(s,a,b,n=7,kind='skein',sag=.12,cols=YC,h=.6):
    """a line with washing or fresh-dyed yarn on it"""
    if s.l==2: return
    a,b=np.asarray(a,float),np.asarray(b,float);s.thread(a,b,.012,_c('cream'),sag=sag,n=s.q(12,6,3));d=nz((b-a)*[1,0,1])
    for i in range(n):
        t=(i+.6)/(n+.2);p=a+(b-a)*t-UP*sag*4*t*(1-t);c=cols[(i*3)%len(cols)]
        if kind=='skein' or (kind=='mix' and i%2): L=h*(.9+.2*np.sin(i*2.3));[s.m.tube(np.array([p+UP*.015+d*j*.012,p-UP*L*.5+d*j*.05,p-UP*L+d*j*.02]),np.array([.02,.034,.03]),CORD,_c(c),s.q(7,5),vlen=.25,cap=True) for j in(-1,0,1)];lt(s,p-UP*L*.28,[(.05,0),(.068,.015),(.05,.03)],'cream',CORD,8,4.,.2)
        else: hang(s,p+UP*.01,.42+.1*np.sin(i*1.7),h*(1.1+.25*np.sin(i*2.9)),c,right=d,fold=.035,stripe='cream' if i%3 else 'sun')
def bunting(s,a,b,n=14,sag=.5,cols=('rose','sun','teal','cream','indigo','coral')):
    if s.l==2: return
    a,b=np.asarray(a,float),np.asarray(b,float);s.thread(a,b,.014,_c('cream'),sag=sag,n=s.q(14,7));d=nz(b-a)
    for i in range(n):
        t=(i+.5)/n;p=a+(b-a)*t-UP*sag*4*t*(1-t);q=np.array([p-d*.11,p+d*.11,p-UP*.3+np.cross(d,UP)*.03*np.sin(i*2.)]);nn=nz(np.cross(q[1]-q[0],q[2]-q[0]));c=_c(cols[i%len(cols)])
        for T,m_ in(([[0,1,2]],nn),([[0,2,1]],-nn)): s.p.add(q,np.tile(m_,(3,1)),np.array([[0,0],[.22,0],[.11,.3]])*2,WOOL,c,np.array(T))
def hammock(s,a,b,col='rose',w=1.1,sag=.75):
    if s.l==2: return
    a,b=np.asarray(a,float),np.asarray(b,float);d=nz((b-a)*[1,0,1]);r=np.cross(UP,d);T,U=np.meshgrid(np.linspace(.17,.83,s.q(17,9)),np.linspace(-1,1,s.q(9,5)),indexing='ij');y=4*sag*T*(1-T);ww=w/2*np.sin(np.pi*((T-.17)/.66*.8+.1))**.6;P=a+(b-a)*T[...,None]-UP*(y-.22*U**2)[...,None]+r*(U*ww)[...,None];st=np.array([_c(col),_c('cream'),_c('sun'),_c(col),_c('indigo')])[np.floor((U+1)*2.49).astype(int)];s.grid(P,WICK,st,.7,.7)
    for e,q in((a,P[0]),(b,P[-1])): [s.thread(e,q[j],.01,_c('cream')) for j in range(0,len(q),s.q(1,2))]
def drape(s,p,col='rose',w=.5,h=.5,right=(1,0,0)):
    """a blanket thrown over a rail at p"""
    if s.l: return
    r=nz(np.asarray(right,float));n=np.cross(r,UP);T,U=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,9),indexing='ij');y=-np.maximum(np.abs(T)-.12,0)*h*(1+.06*np.sin(U*5));o=np.clip(T/.12,-1,1)*.075*(1+.25*np.sin(U*7)*np.abs(T));P=np.asarray(p,float)+UP*.085+r*(U*w/2)[...,None]+UP*y[...,None]+n*o[...,None];s.grid(P,WOOL,np.where((np.abs(np.abs(T)-.75)<.09)[...,None],_c('cream'),_c(col)),.5,.5)
def chime(s,p,n=6,L=.5,r=.1):
    if s.l: return
    p=np.asarray(p,float);s.thread(p,p-UP*.2,.006,_c('cream'));s.m.disc(p-UP*.2,r+.03,_c('gold'),n=10);s.m.disc(p-UP*.205,r+.03,_c('gold'),-UP,n=10)
    for k in range(n): a=k*2*np.pi/n;q=p-UP*.2+[r*np.cos(a),0,r*np.sin(a)];l_=L*(.6+.07*k);s.thread(q,q-UP*.12,.004,_c('cream'));lt(s,q-UP*(.12+l_),[(.004,0),(.018,.01),(.018,l_-.01),(.004,l_)],('coral','gold','teal')[k%3],COIL,7)
for f in(dryline,bunting,hammock,drape,chime): setattr(Build,f.__name__,f)
# ---- work ----
def shuttle(s,c,L=.3,col='gold',d=(1,0,.2)): d=nz(np.array(d,float));lt(s,np.asarray(c,float)-d*L/2,[(.003,0),(.022,L*.25),(.026,L*.5),(.022,L*.75),(.003,L)],col,PLANK,7,1.,.4,up=d)
@prop()
def loom(s,w=1.3,cols=('rose','sun','indigo','cream','teal')):
    """a floor loom with cloth on it; the weaver sits at +z"""
    for i in(-1,1):
        lg(s,[i*w/2,0,-.75],[i*w/2,1.75,-.1],.05,'fir',KNIT);lg(s,[i*w/2,0,.6],[i*w/2,.85,.6],.05,'fir',KNIT);lg(s,[i*w/2,.8,.62],[i*w/2,.8,-.48],.04,'plum');lg(s,[i*w/2,.22,.6],[i*w/2,.22,-.72],.035,'plum')
    for y,z,r in((.8,.6,.06),(.8,-.46,.065),(1.7,-.12,.05),(.3,.6,.05)): lg(s,[-w/2-.12,y,z],[w/2+.12,y,z],r,'gold',ROPE,True)
    n=s.q(36,14)
    for k in range(n): x=-w*.42+w*.84*(k+.5)/n;s.thread([x,.865,.6],[x,.865,-.46],.005,_c('cream') if k%5 else _c('peri'))
    z=np.linspace(.62,.16,s.q(15,7));u=np.linspace(-1,1,5);P=np.stack([np.broadcast_to(u*w*.42,(len(z),5)),np.full((len(z),5),.872),np.broadcast_to(z[:,None],(len(z),5))],-1);s.grid(P,WOOL,np.array([_c(cols[int(i*1.3)%len(cols)]) for i in range(len(z))])[:,None]*np.ones((1,5,1)),.5,.5)
    s.p.tube(np.array([[-w*.42,.3,.6],[w*.42,.3,.6]]),.11,WOOL,_c(cols[0]),s.q(12,7),vlen=.6,reps=2.,cap=True);s.grid(np.array([[[-w*.42,.872,.65],[w*.42,.872,.65]],[[-w*.42,.3,.71],[w*.42,.3,.71]]]),WOOL,_c(cols[1]),.5,.5)
    for zz in(-.05,-.16):
        for y in(.62,1.12): lg(s,[-w*.46,y,zz],[w*.46,y,zz],.014,'tan')
        if s.l==0: [s.thread([-w*.42+w*.84*(k+.5)/24,.62,zz],[-w*.42+w*.84*(k+.5)/24,1.12,zz],.004,_c('cream')) for k in range(24)]
        for j in(-.3,.3): s.thread([w*j,1.12,zz],[w*j,1.7,-.12],.008,_c('cream'))
    shuttle(s,[.12,.895,.12],.28);s.block(w+.1,1.,1.3,0,0,-.06)
@prop()
def wheel(s,r=.5,col='cream'):
    """a spinning wheel, seen side on along x; the spinner sits at +x"""
    c=np.array([0,r+.32,0]);t=np.linspace(0,2*np.pi,s.q(32,16),endpoint=False);s.m.tube(np.c_[np.cos(t)*r,c[1]+np.sin(t)*r,0*t],.03,ROPE,_c('gold'),s.q(6,4),closed=True,vlen=.6);[lg(s,c,c+[np.cos(a)*r,np.sin(a)*r,0],.013,'fir') for a in np.arange(s.q(10,6))*2*np.pi/s.q(10,6)];lt(s,c-[0,0,.12],[(.02,0),(.02,.06),(.06,.08),(.06,.16),(.02,.18),(.02,.24)],'plum',COIL,10,up=(0,0,1))
    for j in(-1,1): lg(s,[-.1,.3,j*.1],[0,c[1]+.03,j*.1],.03,'plum')
    bx(s,[.3,.33,0],[1.35,.07,.22],_c('tan')*.9);[lg(s,[x,.33,z*.5],[x*1.12-.02,0,z],.028,'fir') for x,z in((-.28,.2),(-.28,-.2),(.9,.16),(.9,-.16))]
    for z in(-.09,.09): lg(s,[.82,.35,z],[.82,.72,z],.018,'plum')
    lg(s,[.82,.68,-.2],[.82,.68,.16],.012,'gold');lt(s,[.82,.68,-.07],[(.03,0),(.06,.02),(.065,.06),(.05,.12),(.012,.14)],'rose',CORD,10,5.,.2,up=(0,0,1))
    for dy in(-1,1): s.thread([0,c[1]+dy*r*.99,.0],[.82,.68+dy*.05,.0],.005,_c('cream'))
    lg(s,[.55,.36,-.08],[.58,1.2,-.1],.014,'tan');lt(s,[.575,.9,-.1],[(.016,0),(.09,.1),(.075,.22),(.016,.34)],'cream',HESS,10,2.,.3,m=s.p);s.thread([.82,.68,-.19],[.6,1.0,-.1],.005,_c(col));bx(s,[.35,.1,0],[.42,.025,.14],'gold');lg(s,[.2,.1,0],[.05,c[1]-.04,.07],.01,'fir');lg(s,[.35,.1,-.16],[.35,.1,.16],.012,'fir');[lg(s,[.35,.1,j*.15],[.35,.33,j*.1],.012,'fir') for j in(-1,1)];s.block(1.4,.9,.4,0,.25)
@prop(True)
def tools(s,w=1.5,y=1.5,n=7):
    """shuttles, combs and beaters hung on a wall at z=0"""
    bx(s,[0,y,.025],[w,.07,.05],'plum')
    for i in range(n):
        x=-w/2+w*(i+.5)/n;s.thread([x,y,.055],[x,y-.14,.055],.005,_c('cream'))
        if i%3==0: shuttle(s,[x,y-.28,.055],.32,('gold','coral')[i%2],(0,1,0))
        elif i%3==1: bx(s,[x,y-.17,.055],[.17,.06,.02],'tan');[bx(s,[x-.07+.0233*j,y-.25,.055],[.009,.12,.01],'ivory') for j in range(7)]
        else: lg(s,[x,y-.12,.055],[x,y-.48,.055],.014,'gold');bx(s,[x,y-.46,.055],[.1,.1,.03],'fir')
@prop()
def pot(s,r=.42,h=.5,dye='indigo',glow=True):
    """a dye pot standing over glowing seeds"""
    y=.2 if glow else 0.
    if glow: lt(s,[0,0,0],[(r*.5,0),(r*.95,.04),(r*1.02,.12),(r*.9,.11),(r*.8,.06)],'plum',COIL,14);s.m.disc(np.array([0,.1,0]),r*.9,_c('orange'),n=14,layer=WEAVE,glow=.8);[lg(s,[r*.95*np.cos(a),0,r*.95*np.sin(a)],[r*.8*np.cos(a),y+.16,r*.8*np.sin(a)],.035,'brown') for a in(.3,2.4,4.5)]
    lt(s,[0,y,0],[(.01,0),(r*.5,0),(r*.92,h*.3),(r,h*.65),(r*.9,h*.95),(r*.98,h),(r*.86,h),(r*.86,h*.7)],'brown',COIL,18,3.,.5);s.m.disc(np.array([0,y+h*.84,0]),r*.95,_c(dye),n=s.q(18,9),layer=WEAVE);lg(s,[r*.2,y+h*.7,.1],[r*1.0,y+h*1.6,.2],.02,'tan');s.block(r*1.8,y+h,r*1.8)
@prop()
def embers(s,r=.45,kettle=True):
    """a bowl of warm glowing seeds with a kettle hung over it: a hearth that cannot burn the house"""
    lt(s,[0,0,0],[(r*.55,0),(r*.9,.07),(r,.2),(r*.9,.19),(r*.7,.1)],'plum',COIL,18,3.,.5);s.m.disc(np.array([0,.12,0]),r*.88,_c('orange'),n=s.q(16,9),layer=WEAVE,glow=.7)
    for i in range(s.q(16,8)): a=i*2.4;q=r*.72*np.sqrt((i+.5)/16);lt(s,[q*np.cos(a),.11,q*np.sin(a)],[(.005,0),(.05,.03),(.055,.07),(.005,.12)],('orange','sun','coral')[i%3],COIL,7,glow=.55+.35*(i%2))
    if kettle:
        for a in(.4,2.5,4.6): lg(s,[r*1.35*np.cos(a),0,r*1.35*np.sin(a)],[.02*np.cos(a),1.28,.02*np.sin(a)],.022,'fir')
        s.thread([0,1.25,0],[0,.83,0],.008,_c('cream'));lt(s,[0,.42,0],[(.01,0),(.1,0),(.17,.09),(.165,.16),(.09,.24),(.04,.25),(.04,.28),(.004,.3)],'brown',COIL,14);t=np.linspace(0,np.pi,9);s.m.tube(np.c_[np.cos(t)*.14,.61+np.sin(t)*.22,0*t],.012,CORD,_c('cream'),4,vlen=.2)
    s.block(r*1.7,.45,r*1.7)
@prop()
def spyglass(s,tilt=.06):
    for a in(1.57,3.67,5.76): lg(s,[.42*np.cos(a),0,.42*np.sin(a)],[.03*np.cos(a),1.22,.03*np.sin(a)],.025,'fir')
    d=nz(np.array([0,tilt,1.]));c=np.array([0,1.32,0]);lt(s,c-UP*.12,[(.05,0),(.06,.05),(.02,.1)],'plum',COIL,10);lt(s,c-d*.5,[(.05,0),(.055,.02),(.04,.04),(.04,.35),(.055,.36),(.055,.7),(.07,.72),(.07,1.05),(.08,1.06),(.08,1.12),(.06,1.12)],'gold',COIL,12,2.,.3,up=d);s.m.disc(c+d*.6,.07,_c('peri'),d,12,layer=WEAVE);[lt(s,c-d*(.5-q),[(r,0),(r+.008,.01),(r+.008,.05),(r,.06)],'rose',CORD,12,5.,.2,up=d) for q,r in((.38,.056),(.74,.07))]
@prop()
def hoist(s,drop=8.,reach=1.5):
    """a beam with a wheel and a basket on a rope, reaching out along +z"""
    lg(s,[0,-.3,-.1],[0,2.5,-.1],.1,'fir',KNIT,True);lg(s,[0,2.35,-.5],[0,2.45,reach+.2],.075,'brown',KNIT,True);lg(s,[0,1.2,-.08],[0,2.36,reach*.62],.05,'plum');c=np.array([0,2.2,reach]);lt(s,c-[.05,0,0],[(.02,0),(.17,.01),(.13,.05),(.17,.09),(.02,.1)],'gold',COIL,14,up=(1,0,0));lg(s,c-[.09,0,0],c+[.09,0,0],.02,'plum');[lg(s,[j*.08,2.2,reach],[j*.06,2.44,reach],.015,'plum') for j in(-1,1)]
    y=2.24-drop;zr=reach+.15;s.thread([0,2.25,zr],[0,y+.62,zr],.016,_c('cream'));s.thread([0,2.34,reach-.05],[.02,1.0,.0],.016,_c('cream'),sag=.1,n=6);lt(s,[0,.85,-.1],[(.1,0),(.13,.04),(.13,.2),(.1,.24)],'cream',CORD,12,5.,.2)
    for m in range(4): a=m*1.571;s.thread([0,y+.62,zr],[.3*np.cos(a),y+.3,zr+.3*np.sin(a)],.01,_c('cream'))
    lt(s,[0,y,zr],[(.01,0),(.25,0),(.3,.12),(.32,.32),(.29,.32),(.25,.1)],'tan',WICK,14,3.,.5,m=s.p);s.m.disc(np.array([0,y+.14,zr]),.28,_c('brown')*.7,n=10,layer=WEAVE);[yarn(s,[.14*np.cos(a),y+.14,zr+.14*np.sin(a)],.12,YC[int(a*2)%11]) for a in(0,1.57,3.14,4.71)]
@prop()
def rod(s,L=2.6,drop=14.):
    """a fishing rod on a stand, its line going down into the clouds"""
    lg(s,[-.12,0,.3],[.0,.92,.3],.02,'plum');lg(s,[.12,0,.3],[.0,.92,.3],.02,'plum');lg(s,[0,.0,-.75],[0,1.5,L-.6-.35],.018,'tan');e=L-.95;s.m.tube(cr([[0,1.5,e],[0,1.74,e+.5],[0,1.8,e+.85]],5),np.linspace(.013,.006,6),ROPE,_c('gold'),4,vlen=.3);s.thread([0,1.8,e+.85],[.1,1.8-drop,e+.95],.005,_c('cream'),n=3);lt(s,[.1,1.64-drop,e+.95],[(.004,0),(.06,.06),(.05,.13),(.004,.2)],'coral',COIL,8)
@prop()
def cart(s,fill=True):
    """a handcart loaded with yarn"""
    for i in(-1,1):
        t=np.linspace(0,2*np.pi,s.q(24,12),endpoint=False);c=np.array([i*.52,.42,-.1]);s.m.tube(np.c_[np.full(len(t),c[0]),c[1]+np.sin(t)*.4,c[2]+np.cos(t)*.4],.032,ROPE,_c('fir'),s.q(6,4),closed=True,vlen=.5);[lg(s,c,c+[0,np.sin(a)*.4,np.cos(a)*.4],.017,'gold') for a in np.arange(8)*np.pi/4];lg(s,[i*.4,.5,-.75],[i*.34,.62,1.35],.035,'plum')
    lg(s,[-.58,.42,-.1],[.58,.42,-.1],.03,'plum');[lg(s,[.3*i,0,.62],[.36*i,.55,.6],.025,'plum') for i in(-1,1)];lg(s,[-.36,.62,1.3],[.36,.62,1.3],.025,'gold')
    for j in range(4): bx(s,[-.3+.2*j,.57,-.05],[.19,.04,1.4],_c(W4[j%3])*.85)
    for z in(-.74,.64): bx(s,[0,.7,z],[.8,.26,.03],_c('tan')*.9)
    for x in(-.4,.4): bx(s,[x,.7,-.05],[.03,.26,1.38],_c('gold')*.85)
    if fill:
        for k in range(11): q=k%6;l_=k//6;yarn(s,[(q%2-.5)*.36,.59+.24*l_,-.48+.42*(q//2)+.12*l_],.175,YC[(k*4)%11])
    s.block(1.1,.95,1.5)
@prop()
def woodpile(s,w=1.6,rows=4,L=.6,r=.09):
    for j in range(rows):
        for i in range(int(w/(2*r))-j): c=np.array([-w/2+r+(i*2+j)*r,r+j*r*1.72,0]);s.log([c-[0,0,L/2],c+[0,0,L/2]],r,r,_c(('brown','fir','tan','plum')[(i*3+j)%4])*1.15,n=2,sides=9,layer=KNIT)
    s.block(w,rows*r*1.7,L)
@prop()
def ladder(s,h=3.,lean=.5,w=.45):
    for i in(-1,1): lg(s,[i*w/2,0,lean],[i*w/2*.85,h,0],.035,'fir')
    for k in range(int(h/.3)): t=(k+.7)/int(h/.3);lg(s,[-w/2,h*t,lean*(1-t)],[w/2,h*t,lean*(1-t)],.02,'gold')
# ---- outside ----
@prop()
def lamppost(s,h=2.6,col='plum'):
    s.log([[0,-.5,0],[.03,h*.5,0],[0,h,0]],.075,.055,_c(col),n=5,sides=8,layer=CHAIN);s.m.tube(cr([[0,h-.12,0],[.12,h+.16,0],[.4,h+.12,0],[.42,h-.02,0]],7),.028,ROPE,_c('gold'),5,vlen=.3);s.band([0,h*.62,0],UP,.075,.18,'sun');s.band([0,h*.3,0],UP,.08,.18,'rose')
    with s.place(.42,h-.4,0): s.lamp([0,0,0],[0,.4,0],1.5,False)
    if s.l==0: s.wall([[-.08,0,0],[.08,0,0]],h)
@prop()
def sign(s,n=2,cols=('rose','sun'),dirs=(30,-60)):
    """a fingerpost: each board has a dyed mark instead of words"""
    lg(s,[0,-.5,0],[0,1.75+.1*n,0],.06,'fir',CHAIN)
    for i in range(n): a=np.radians(dirs[i]);r=np.array([np.sin(a),0,np.cos(a)]);b=np.cross(UP,r);y=1.72-.3*i;c=r*.42+UP*y;bx(s,c,[.04,.2,.8],_c('tan')*.95,ax=np.array([b,UP,r]));[s.m.disc(c+r*.18+b*j*.023,.07,_c(cols[i%len(cols)]),b*j,10,layer=WEAVE) for j in(-1,1)]
