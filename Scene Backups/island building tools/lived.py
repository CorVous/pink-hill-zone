# What people do in each building. Called once per level of detail, just before the building is finished.
from props import *
import json
pol=lambda r,a:(r*np.cos(a),r*np.sin(a))
out_=lambda a:90-np.degrees(a)                                               # yaw that faces outwards at this angle
def gy(b,x,z): return float(b.gh(x,z)[0])
def tea(b,x,y,z,yaw=0,n=4,food=True):
    with b.place(x,y,z,yaw):
        b.kettle(-.12,0,.02,30);b.cups(.18,0,0,0,n,.16)
        if food: b.bowl(-.48,0,-.04,0,.13,.08,'gold','fruit');b.loaf(.58,0,.05,8)
def hall(b,G):
    """a tea hall where everyone meets"""
    y=.09
    for i,(x,z) in enumerate(((-2.45,9.),(2.45,5.6),(-2.45,2.4),(2.45,-1.),(-2.45,-4.4))):
        b.rug(x,y,z,90,2.3,1.5,[('rose','cream','indigo','sun'),('teal','cream','rose'),('indigo','sun','cream','rose')][i%3]);b.table(x,y+.02,z,90,1.8,.66,.42)
        tea(b,x,y+.445,z,90 if x>0 else -90,(4,3,5)[i%3],i!=3)
        if i==3: b.game(x,y+.445,z+.5,90)
    b.embers(2.55,y,-5.2,0,.45);b.bucket(3.05,y,-6.2);b.shelf(2.9,y,-11.9,0,2.4,1.7,.36,4,('bowls','jars','bowls','cloth'));b.table(-2.75,y,-8.6,90,1.6,.7);b.jar(-2.7,y+.74,-8.2);b.jar(-2.6,y+.74,-8.0,0,.08,.18,'plum');b.bowl(-2.8,y+.74,-8.8,0,.2,.12,'rose','fruit');b.loaf(-2.7,y+.74,-9.2,70)
    b.bowl(-2.9,y+.74,-7.95,0,.11,.07,'teal');b.basket(-3.0,y,-10.2,0,.3,.34,'fruit',cols=('coral','rose','orange','sun'));b.crate(-2.9,y,-11.3,90,fill='fruit')
    for x,z,n in((3.95,8.9,3),(-3.95,-7.6,4),(-3.95,5.6,2)): b.folded(x,y+.62,z,90,n)
    for x,z in((-3.1,11.6),(3.2,2.2),(-3.2,-1.)): b.basket(x,y,z,40,.25,.28)
    b.slippers(-2.6,y,12.3,180,5);b.slippers(2.5,y,12.3,180,3,('sun','plum','rose'));b.mat(0,y,13.45,0,2.,.6);b.broom(1.85,y,12.5,0)
    for z in(9.75,-.0,-9.75): b.bunting([-4.62,5.0,z],[4.62,5.0,z],18,.75)
    for x,z in((-2.8,17.2),(2.9,20.5)): b.lamppost(x,gy(b,x,z),z,180 if x<0 else 0)
    b.sign(3.4,gy(b,3.4,24.),24.,0,3,('rose','indigo','sun'),(180,60,-70));x,z=-7.6,7.5;b.cart(x,gy(b,x,z)-.02,z,20);x,z=7.2,4.5;b.woodpile(x,gy(b,x,z)-.05,z,90);b.plant(-6.0,gy(b,-6.0,14.2),14.2,0,.34,.42);b.plant(6.1,gy(b,6.1,14.2),14.2,0,.3,.36)
def rughouse(b,G):
    """a family's home: beds, a hearth under the chimney, supper on the table"""
    y=.07
    b.bed(-4.45,y,-4.9,90,1.25,2.05,'rose','indigo');b.bed(-3.15,y,-7.05,48,.9,1.6,'teal','sun');b.chest(-5.35,y,-3.2,90,.95,.5,.5);b.folded(-5.35,y+.5,-3.2,90,2);b.slippers(-3.2,y,-5.1,-90,2);b.rug(-3.,y,-4.6,90,1.3,.8,('teal','cream','rose'))
    b.embers(4.2,y,-5.5,0,.5);q=np.array([4.2,0,-5.5]);b.bundle([q+UP*1.75,q+UP*2.8,q+UP*5.4],.16,6,.1,[C['indigo'],C['char'],C['plum']],pitch=3.,bands=[(.1,'sun'),(.5,'rose')],n=12,bh=.2)
    if b.l<2: b.m.lathe(q+UP*1.45,[(.62,0),(.6,.05),(.35,.35),(.2,.6)],WEAVE,C['plum'],b.q(18,10),3.,.6);[b.twig([q+[.55*np.cos(a),1.48,.55*np.sin(a)],q+[.75*np.cos(a),-.05,.75*np.sin(a)]],.03,C['fir']) for a in(.9,3.0,5.1)]
    b.woodpile(5.25,y,-4.1,90,.9,3,.45,.07);b.bucket(3.3,y,-6.5);b.shelf(2.2,y,-8.35,-14,1.5,1.5,.34,4,('bowls','jars','cloth','yarn'))
    b.table(4.6,y,-1.7,90,1.7,.85);b.bowl(4.55,y+.74,-1.2,0,.12,.07,'rose','soup');b.bowl(4.75,y+.74,-2.15,0,.12,.07,'teal','soup','sun');b.loaf(4.6,y+.74,-1.7,80);b.cups(4.4,y+.74,-1.75,0,2,.22);b.stool(3.75,y,-1.3);b.stool(3.8,y,-2.2,0,.45,.2,'teal');b.stool(5.45,y,-1.9,0,.45,.2,'sun')
    b.loom(-5.0,y,-1.3,90,1.2);b.stool(-3.95,y,-1.3,0,.42,.2,'indigo');b.basket(-4.1,y,-.4,0,.24,.26);b.game(1.0,y+.02,-4.9,20);b.basket(1.7,y,-7.,0,.22,.22,'cloth');b.kettle(1.5,y+.03,-3.6);b.cups(1.25,y+.03,-3.3,0,3,.2)
    b.slippers(2.0,y,.55,180,4);b.mat(0,y,.95,0,1.8,.6);b.broom(5.75,y,-2.95,-90)
    g=lambda x,z:float(G['g0'](np.array([x]),np.array([z]))[0])
    P=[(9.8,9.),(14.4,10.2)]
    if b.l<2:
        for x,z in P: b.log([[x,g(x,z)-.5,z],[x,g(x,z)+2.1,z]],.07,.055,C['plum'],n=3,sides=8,layer=ROPE)
    b.dryline([P[0][0],g(*P[0])+2.,P[0][1]],[P[1][0],g(*P[1])+2.,P[1][1]],7,'cloth',.1);b.basket(12.,g(12.,10.4),10.4,0,.32,.3,'cloth',handle=True)
    for k in range(5): x,z=-10.2-1.05*k*.7,7.2+.9*k;b.plant(x,g(x,z)-.03,z,k*40,.3,.28,[('red','olive','sage'),('olive','sage','olive')][k%2])
    b.bucket(-9.3,g(-9.3,8.1),8.1);b.bench(-8.6,g(-8.6,4.6)+.02,4.6,0,1.7,pad='sun');x,z=2.6,13.;b.lamppost(x,g(x,z),z,0)
def tower(b,G):
    """a lookout post with a chart table, a spyglass and tea for the watch"""
    T=G['TOP'];th=G['th1']
    at=lambda r,a:(r*np.cos(th+a),r*np.sin(th+a));yw=lambda a:out_(th+a)
    x,z=at(6.75,4.6);b.spyglass(x,T,z,yw(4.6));x,z=at(6.75,2.2);b.spyglass(x,T,z,yw(2.2),.02)
    x,z=at(5.65,5.0);b.table(x,T,z,yw(5.0)+90,1.5,.8);b.chart(x,T+.74,z,yw(5.0)+90);x,z=at(4.75,5.0);b.stool(x,T,z)
    x,z=at(6.6,5.4);b.chest(x,T,z,yw(5.4)+180,.9,.5,.5);b.folded(x,T+.5,z,yw(5.4),2)
    x,z=at(6.3,.15);b.bed(x,T,z,yw(.15)+90,.85,1.9,'indigo','sun');x,z=at(6.9,1.05);b.embers(x,T,z,0,.36);x,z=at(6.95,1.35);b.basket(x,T,z,0,.2,.22,'fruit',cols=('coral','rose','sun'));x,z=at(6.9,3.3);b.plant(x,T,z,0,.28,.36)
    r=G['r1']-.1
    for k in range(3): a,c=.2+k*2.1,1.7+k*2.1;P=[np.array([r*np.cos(th+q),T+1.08,r*np.sin(th+q)]) for q in np.linspace(a,c,4)];[b.bunting(P[i],P[i+1],7,.14) for i in range(3)]
    for a,c in((1.9,'rose'),(3.7,'teal')): q=th+a;b.drape([r*np.cos(q),T+1.05,r*np.sin(q)],c,.55,.5,[-np.sin(q),0,np.cos(q)])
    for k in range(5): a=.7+k*1.257;x,z=at(7.35,a);b.lamppost(x,T,z,yw(a)+90,2.3)
    g=lambda x,z:gy(b,x,z);b.lamppost(-2.4,g(-2.4,12.),12.,180);b.sign(2.9,g(2.9,15.),15.,0,2,('teal','rose'),(180,50));b.basket(2.5,g(2.5,9.6),9.6,0,.3,.6,None)
    if b.l==0: [b.twig([[2.5+.12*np.cos(k*1.3),g(2.5,9.6)+.2,9.6+.12*np.sin(k*1.3)],[2.5+.3*np.cos(k*1.3),g(2.5,9.6)+1.45,9.6+.3*np.sin(k*1.3)]],.018,C[('tan','fir','plum','gold')[k%4]]) for k in range(5)]   # walking sticks to borrow
    b.bench(-3.6,g(-3.6,9.9)-.01,9.9,20,1.4,pad='rose')
def banyan(b,G):
    """a meeting circle in the hollow, and weavers' swings on the great cloths"""
    n=nz(np.array([np.dot(b.v,[.707,.707]),np.dot(b.u,[.707,.707])]));x,z=n*2.5;b.embers(x,gy(b,x,z),z,0,.6,False)
    for a in(-.9,.0,.9,1.9): q=np.arctan2(n[1],n[0])+a;X,Z=x+1.75*np.cos(q),z+1.75*np.sin(q);b.bench(X,gy(b,X,Z),Z,out_(q),1.2,.4,.34,('rose','sun','teal','indigo')[int(a*2)%4])
    X,Z=n*-3.6;b.table(X,gy(b,X,Z),Z,20,1.3,.7,.42);tea(b,X,gy(b,X,Z)+.42,Z,20,5);X,Z=n*-4.6;b.basket(X,gy(b,X,Z),Z,0,.3,.3,'cloth')
    for si,S in enumerate(G['SH']):
        if b.l==2: break
        h=.26+.10*np.sin(.5*5+si*2)+.05*np.sin(.5*13+si)+.10*(si%2);W=G['warp'];p=W(S,np.array(.5),np.array(h+.015));d=nz((S[3]-S[2])*[1,0,1]);nn=np.cross(UP,d);nn*=np.sign(nn@(p*[1,0,1])) or 1;top=W(S,np.array(.5),np.array(.985));q=p+nn*.75-UP*.1
        for sg in(-1,1): b.thread(q+d*sg*.42,top+d*sg*.42+nn*.1,.03,C['cream'],n=2)
        b.box(q,np.array([d,UP,nn]),[1.05,.06,.34],PLANK,C['gold']);b.pad(q+UP*.03,.0+.32,.32,.08,C['rose']) if 0 else None
        b.basket(*(q+d*.36+UP*.03),0,.15,.16)
        g=S[2]*.35+S[3]*.65;X,Z=(g+nn*1.8)[[0,2]];y=gy(b,X,Z);b.crate(X,y,Z,np.degrees(np.arctan2(d[0],d[2])),fill='yarn');X,Z=(g+nn*1.9+d*1.1)[[0,2]];b.basket(X,gy(b,X,Z),Z,0,.34,.36);X,Z=(g+nn*1.7-d*1.3)[[0,2]];b.rolls(X,gy(b,X,Z),Z,np.degrees(np.arctan2(d[0],d[2])),3,1.5)
def carpet(b,G):
    """the weaving workshop"""
    F=G['F'];y=F
    b.loom(-4.0,y,-2.75,0,1.5);b.stool(-4.0,y,-1.75);b.loom(9.6,y,-2.75,0,1.5,('teal','cream','rose','sun'));b.stool(9.6,y,-1.75,0,.45,.2,'indigo')
    b.shelf(.75,y,-4.05,0,2.1,2.1,.36,5,('rolls','yarn','jars','yarn','cloth'));b.table(5.25,y,-3.75,0,2.1,.8);b.tools(5.25,y,-4.28,0,1.7,1.75);b.basket(5.9,y+.74,-3.8,0,.2,.16);b.chart(4.8,y+.74,-3.7,0,.8,.55);b.stool(5.2,y,-2.9,0,.5,.19,'sun')
    b.hooks(-9.25,y,-4.28,0,1.9,5,1.75);b.slippers(-9.3,y,-4.0,0,4);b.mat(-7.,y,-3.7,0,1.7,.7);b.broom(-5.6,y,-4.05,0);b.rolls(12.1,y,-.0-2.6,0,6,1.7);b.rolls(-12.2,y,-2.7,0,3,1.6)
    b.rug(-11.1,y,2.2,0,2.6,1.9);b.table(-11.1,y+.02,2.2,0,1.5,.75,.42);tea(b,-11.1,y+.44,2.2,0,4);[b.cushion(-11.1+x,2.2+z,y+.03,c,.3,.2) for x,z,c in((-.0,-1.0,'rose'),(1.2,.1,'teal'),(0,.95,'sun'))] if b.l<2 else None
    for x in(-3.7,3.7): b.table(x,y,3.35,0,1.8,.75);b.folded(x-.5,y+.74,3.3,0,4);b.basket(x+.35,y+.74,3.35,0,.2,.17)
    b.crate(11.2,y,3.4,0,fill='yarn');b.crate(11.25,y+.42,3.4,6,fill='cloth');b.basket(12.3,y,3.3,0,.34,.36);b.rug(3.2,y,.2,0,3.,1.5,('indigo','cream','rose','sun'));b.rug(-4.0,y,-.4,0,2.4,1.2,('rose','sun','cream','teal'))
    X=np.linspace(-13.4,13.4,8)
    for i in(1,3,5): b.dryline([X[i]+.1,F+3.45,4.16],[X[i+1]-.1,F+3.45,4.16],9,'skein',.06,h=.5)
    for sg in(-1,1): b.plant(sg*15.4,y,-3.6,0,.32,.4);b.bench(sg*15.2,y,2.9,sg*-90,1.6,pad='rose' if sg>0 else 'teal');b.drape([sg*15.9,y+1.05,.9],('teal','sun')[(sg+1)//2],.6,.5,[0,0,1]);b.chime([sg*15.,F+3.3,1.],7);b.hg.append((np.array([sg*15.,F+3.1,1.]),[sg*15.,F+3.6,1.],1.)) if b.l==0 else None
    g=lambda x,z:gy(b,x,z);b.cart(12.9,g(12.9,-9.),-9.,-60);b.crate(9.4,g(9.4,-8.2),-8.2,10);b.lamppost(13.4,g(13.4,-5.1),-5.1,0);b.sign(14.6,g(14.6,-7.8)-.05,-10.8,0,2,('rose','peri'),(90,-100));b.woodpile(1.5,g(1.5,-2.5)-.05,-2.5,90,1.8,4,.7)
def hoop(b,G):
    """the dye house: pots, drying yarn, and a terrace for a rest"""
    X,Z,y=G['HX'],G['HZ'],G['HF']+.07;b.pot(X-1.3,y,Z+2.3,0,.45,.5,'indigo');b.pot(X-1.3,y,Z-2.3,70,.45,.5,'rose');b.pot(X-.1,y,Z+2.75,20,.36,.42,'sun')
    b.shelf(X-3.55,y,Z,90,1.7,1.9,.34,5,('jars','yarn','jars','bowls','yarn'));b.table(X+.5,y,Z-2.75,0,1.3,.7);b.jar(X+.2,y+.74,Z-2.8,0,.09,.2,'coral');b.jar(X+.45,y+.74,Z-2.7,0,.08,.17,'teal');b.bowl(X+.8,y+.74,Z-2.75,0,.16,.09,'gold','soup','indigo');b.bucket(X+1.6,y,Z+2.3,0,water='teal');b.bucket(X+2.0,y,Z+2.0,40,water='muhly');b.stool(X-1.9,y,Z-.95,0,.42,.2,'teal');b.basket(X-2.1,y,Z+1.3,0,.28,.28);b.hooks(X+2.35,y,Z-3.05,-37,1.0,3,1.65,('bag','shawl','hat'));b.mat(X+3.5,y,Z,90,1.3,.6)
    a=np.array([.35,.95]);w=4.12
    for s_,n in((1,8),(-1,8)): b.dryline([X+w*np.cos(1.15),y+2.95,Z+s_*w*np.sin(1.15)],[X+w*np.cos(2.0+.2),y+2.95,Z+s_*w*np.sin(2.0+.2)],n,'skein',.1,h=.65)
    g=lambda x,z:gy(b,x,z);Q=[(5.6,-6.4),(9.6,-6.9),(13.2,-6.2)]
    if b.l<2: [b.log([[x,g(x,z)-.5,z],[x,g(x,z)+2.35,z]],.085,.06,C['plum'],n=3,sides=8,layer=ROPE) for x,z in Q]
    for i in(0,1):
        p,q=Q[i],Q[i+1]
        for h_ in(2.25,): b.dryline([p[0],g(*p)+h_,p[1]],[q[0],g(*q)+h_,q[1]],9,('skein','cloth')[i],.14,h=.9)
    b.basket(8.3,g(8.3,-5.6),-5.6,0,.36,.34,'cloth',handle=True);b.bucket(6.6,g(6.6,-5.3),-5.3);b.cart(11.6,g(11.6,-3.6),-3.6,70,False)
    F=G['FL']+.01;b.table(0,F,17.75,0,1.6,.7,.42);tea(b,0,F+.42,17.75,0,5);b.rug(0,F,17.6,0,2.6,1.6,('indigo','cream','rose','sun'));b.plant(-3.7,F,13.6,0,.28,.36);b.plant(3.7,F,13.6,0,.28,.36);b.drape([4.6*np.cos(.1),F+1.04,15.2+4.6*np.sin(.1)],'rose',.6,.5,[0,0,1]);x,z=3.2,-9.;b.sign(x,g(x,z),z,0,2,('indigo','sun'),(0,-80));b.lamppost(-2.6,g(-2.6,-6.6),-6.6,0)
def weighted(b,G):
    """a nest to sleep in above the edge, and a log yard below"""
    y,Z=G['FL'],G['CZ'];R=4.95
    P=lambda a,h:G['pt'](np.array([a]),np.array([h]),-.0)[0];A=G['PA']
    b.hammock(P(A[4],2.05),P(A[6],2.05),'rose',1.3,.95);b.hammock(P(A[7],2.05),P(A[9],2.05),'teal',1.3,.95);b.rug(-1.75,y,Z+.1,90,1.9,1.4,('teal','cream','rose','sun'));b.game(-1.75,y+.03,Z+.1,30);b.cushion(-1.0,Z+.95,y+.02,'rose',.36,.26);b.cushion(-1.1,Z-.9,y+.02,'teal',.36,.26)
    b.rug(2.3,y,Z+.6,90,2.,1.5,('rose','sun','cream','indigo'));b.table(2.4,y+.02,Z+.6,90,1.3,.7,.42);tea(b,2.4,y+.44,Z+.6,90,3);b.spyglass(0,y,Z+3.5,0,-.05);b.chest(-1.9,y,Z-3.5,28,.95,.5,.5);b.folded(-1.9,y+.5,Z-3.5,28,3);b.basket(3.75,y,Z-1.3,0,.26,.28);b.slippers(1.5,y,Z-3.7,0,3);b.mat(0,y,Z-4.15,0,1.5,.6);b.plant(3.2,y,Z-2.6,0,.26,.34);b.basket(-3.1,y,Z+2.5,0,.3,.3,'cloth');b.embers(3.3,y,Z+2.3,0,.36)
    b.drape(P(np.pi-.4,1.08+.03),'sun',.55,.45,[np.sin(.4),0,np.cos(.4)])
    g=lambda x,z:gy(b,x,z);b.woodpile(-9.2,g(-9.2,-1.)-.06,-1.,0,2.4,5,.9,.12);x,z=-6.4,-3.2;b.bench(x,g(x,z)-.02,z,25,1.6)
    if b.l<2:
        x,z=-9.4,-4.6;h=g(x,z)                                              # a log being sawn on trestles
        for s_ in(-.7,.7): [b.log([[x+s_,h-.1,z-.35*j],[x+s_,h+.95,z+.3*j]],.05,.045,C['fir'],n=2,sides=8,layer=ROPE) for j in(-1,1)]
        b.log([[x-1.3,h+.83,z],[x+1.2,h+.83,z]],.17,.15,C['brown']*1.3,n=3,layer=KNIT);b.box([x+.35,h+.98,z],np.array([[0,0,1.],[0,1,0],[-1,0,0]]),[1.1,.13,.012],PLANK,C['cream']);[b.log([[x+.35,h+.9,z+.56*j],[x+.35,h+1.2,z+.6*j]],.025,.025,C['plum'],n=2,sides=7,layer=ROPE) for j in(-1,1)]
    b.lamppost(1.9,g(1.9,-9.4),-9.4,0);b.sign(-2.2,g(-2.2,-12.5),-12.5,0,2,('sun','rose'),(0,80));b.cart(7.2,g(7.2,-5.),-5.,-30);b.basket(1.6,g(1.6,-8.2),-8.2,0,.3,.3,'fruit',cols=('coral','rose','sun'))
def pier(b,G):
    """a pier for fishing in the clouds"""
    yc,F,DY,DZ=G['yc'],G['FL'],G['DY'],G['DZ'];b.hooks(0,0,0) if 0 else None
    b.mat(0,F,1.05,0,2.2,.7);b.crate(-2.6,F,8.5,0,fill='yarn');b.crate(2.6,F,8.5,8,fill='cloth');b.bucket(-2.7,F,1.5);b.folded(3.6,F+.5,5.,90,3);b.basket(-3.6,F+.5,5.,0,.22,.22);b.slippers(2.55,F,1.5,90,3);b.broom(-2.9,F,2.3,90)
    b.bunting([-4.2,3.97,1.],[4.2,3.97,1.],16,.35);b.bunting([-4.2,3.97,9.],[4.2,3.97,9.],16,.35)
    for i,(sg,z) in enumerate(((1,21.),(-1,25.5),(1,31.),(-1,33.))):
        Y=float(yc(z));b.rod(sg*4.35,Y,z,sg*90,2.6,12+3*i);b.stool(sg*3.6,float(yc(z+.75)),z+.75,0,.42,.2,('rose','sun','teal','indigo')[i]);b.bucket(sg*4.1,float(yc(z+.95))-(.075,0,.015,.085)[i],z+.95)
        if i%2==0: b.basket(sg*4.6,float(yc(z-.9)),z-.9,0,.28,.28,'yarn',cols=('cream','cream','peri'),handle=True)      # the catch: balls of cloud
    for sg,z in((-1,20.5),(1,26.)): Y=float(yc(z));b.bench(sg*4.7,Y,z,-sg*90,1.8,pad='rose' if sg>0 else 'teal')
    for sg,z in((-1,15.5),(1,24.),(-1,29.5),(1,34.5)): b.lamppost(sg*5.1,float(yc(z))*min(1,(z-9)/8.5)+F*max(0,1-(z-9)/8.5) if z<17.5 else float(yc(z)),z,90+sg*90,2.3)
    b.spyglass(1.5,DY,DZ+2.1,32,-.03);b.table(-1.5,DY,DZ+1.5,-45,1.1,.6,.42);tea(b,-1.5,DY+.42,DZ+1.5,-45,3,False);b.hoist(2.75,DY,DZ-.2,90,9.,1.5,k=.92);b.drape([3.35*np.cos(2.9),DY+1.05,DZ+3.35*np.sin(2.9)],'sun',.5,.45,[0,0,1]);b.chest(-2.3,DY,DZ-.6,90,.8,.45,.45)
    g=lambda x,z:gy(b,x,z);b.sign(2.7,g(2.7,-4.),-4.,0,2,('peri','rose'),(0,90));b.lamppost(-2.5,g(-2.5,-2.6),-2.6,180);b.cart(7.8,g(7.8,-.5),-.5,15)
def spindle(b,G):
    """one tower for spinning, one for sleeping"""
    A,B,Z,fa,fb,DK=G['AX'],G['BX'],G['TZ'],G['fa']+.07,G['fb']+.07,G['DK']
    b.wheel(A-1.7,fa,Z+.6,90);b.stool(A-1.7,fa,Z-.5,0,.42,.2,'indigo');b.wheel(A+1.65,fa,Z+.5,90,.45,'rose');b.stool(A+1.65,fa,Z-.55);b.shelf(A,fa,Z+3.1,180,1.8,1.8,.34,4,('yarn','yarn','rolls','cloth'));b.basket(A-2.6,fa,Z-.9,0,.32,.34,'yarn',cols=('cream','cream','ivory') if 0 else ('cream','cream','mauve'));b.basket(A+2.7,fa,Z-.8,0,.3,.3);b.basket(A+.95,fa,Z+2.1,0,.28,.3,'yarn',cols=('cream','rose','cream'));b.mat(A,fa,Z-3.0,0,1.2,.6);b.broom(A+1.2,fa,Z-3.0)
    b.bed(B+1.95,fb,Z+.3,180,1.1,1.95,'indigo','sun');b.bed(B-1.95,fb,Z+.3,180,1.1,1.95,'rose','teal');b.shelf(B,fb,Z+3.1,180,1.7,1.7,.34,4,('cloth','bowls','jars','cloth'));b.rug(B,fb+.04,Z+.4,90,2.2,1.5,('teal','cream','rose','sun'));b.chest(B-2.2,fb,Z-1.6,60,.8,.45,.45);b.slippers(B+1.,fb,Z-2.7,0,2);b.table(B+2.0,fb,Z-1.75,-40,.8,.5,.5);b.kettle(B+1.95,fb+.5,Z-1.75);b.cups(B+2.15,fb+.5,Z-1.85,0,2,.12);b.mat(B,fb,Z-3.0,0,1.2,.6)
    for X,a,c in((A,1.35,'rose'),(B,2.2,'teal')): x,z=X+5.5*np.cos(a),Z+5.5*np.sin(a);b.bench(x,DK,z,out_(a)+180,1.4,.44,.34,c);a+=.32;b.plant(X+5.5*np.cos(a),DK,Z+5.5*np.sin(a),0,.26,.34)
    b.drape([B+6.1*np.cos(2.75),DK+1.05,Z+6.1*np.sin(2.75)],'sun',.55,.5,[-np.sin(2.75),0,np.cos(2.75)])
    g=lambda x,z:gy(b,x,z);b.cart(4.6,g(4.6,-1.),-1.,35);b.crate(-4.6,g(-4.6,.9),.9,10,fill='yarn');Q=[(-4.6,-3.2),(-.4,-3.7)]
    if b.l<2: [b.log([[x,g(x,z)-.5,z],[x,g(x,z)+2.2,z]],.08,.06,C['plum'],n=3,sides=8,layer=ROPE) for x,z in Q]
    b.dryline([Q[0][0],g(*Q[0])+2.1,Q[0][1]],[Q[1][0],g(*Q[1])+2.1,Q[1][1]],9,'mix',.12,h=.75);b.lamppost(-7.6,g(-7.6,-1.6),-1.6,0);b.lamppost(7.4,g(7.4,-3.),-3.,180);b.sign(2.,g(2.,-8.),-8.,0,3,('rose','indigo','sun'),(50,-50,180))
