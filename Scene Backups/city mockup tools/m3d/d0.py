from reg import *
@house(1,'Three cisterns in descending steps','One tower for each sister, each with a leaf turned up to catch fog. The water has to pass all three of them, so it is counted, poured and argued over in that order.','Amra sleeps under the top cistern, Ode in the middle and Sile by the tap. The husband has the bench.')
def h(b):
    T=((-3.3,.6,1.9,6.3,'8a6a5a'),(.3,.3,1.75,4.5,'a87d62'),(3.4,0,1.5,2.9,'b98a60'))
    for i,(x,y,R,h_,c) in enumerate(T):
        b.round(x,y,0,R,h_,WICK(c),top=.8,door=0,wins=(-55,55),wz=.72);b.roots(x,y,0,R,h_,8,1.4,.8,r=.12);b.leaf(x,y,h_+.5,R*1.35,cup=.4,funnel=True,col='87996f');b.disc(x,y,h_+.75,R*.6,WATER(),roof=True)
        if i<2:
            n=T[i+1];b.tube([(x+R*.9,y-.6,h_+.4),(x+R+.4,y-.8,h_-.2),(n[0]-.5,n[1]-.7,n[3]+1.2)],.14,BARK('a'),shell=None);b.pour((n[0]-.5,n[1]-.7,n[3]+1.2),(n[0]-.2,n[1]-.4,n[3]+.7))
    b.pour((4.7,-.7,2.5),(5.3,-1.6,.5));b.pool(5.4,-1.8,R=.8)
    for i in range(12):b.jar(-5.4+i*.82+(1.5 if i>5 else 0),-3.1,0,'w' if i==11 else 'n',.62)
    b.lab('Fog leaves turned up as funnels',-3.3,.6,7.6);b.lab('Water passes all three sisters',1.9,-.5,5);b.lab('Twelve jars, one with no mark',5.2,-3.1,.5)
@house(2,'A drying loft on root legs','Letters dry best high and in a draught, so the house is mostly an open loft with no walls. The old men live in the small warm room underneath and climb through the mail.','One room below for three beds and the stove. Above it, four racks of other people\'s letters.')
def h(b):
    b.round(0,.3,0,2.1,2.6,SPLIT(),sy=.8,wins=(-60,60))
    for x in (-3.4,3.4):
        for y in (-1.5,1.7):b.tube([(x*1.2,y*1.4,-.1),(x*.8,y*.9,1.6),(x,y,3.4),(x*.95,y,7.2)],[.4,.17,.13],ROOT(),wobble=.25)
    b.deck(0,.2,3.4,7.2,3.8,'lr');b.gable(0,.2,6.9,8.6,4.6,1.7,'leaf',ridge=.5)
    for i,y in enumerate((-1.5,-.4,.7,1.6)):b.line((-3.2,y,6.6-i*.1),(3.2,y,6.5),8,'wwcw',.5,.35,1.3)
    b.ladder((2.5,-1.9,0),(2.5,-1.6,3.4));b.chair(-2.7,-1.8);b.jar(-3.4,-1.9)
    b.lab('An open loft, no walls',-3.3,.2,5.2);b.lab('Letters pegged like washing',1,-1.5,5.9);b.lab('One warm room underneath',0,-1.4,1.8)
@house(3,'One long roof over one long table','The table came first and the house grew round it. The whole front is a kitchen open to the street, and the family sleeps in two pods at either end, out of the steam.','Mother and daughters to the left, lodgers to the right, seven stools between.')
def h(b):
    for x,k in ((-5,1.7),(5,1.4)):b.nest(x,.3,0,k,k,3.3,ROOT('9a6f55'),sticks=.5);b.cone(x,.3,2.6,k*1.05,1.5,'leaf')
    b.box(0,1.4,0,6.6,.3,2.7,SPLIT())
    for x in (-3.3,-1.1,1.1,3.3):b.tube([(x*1.1,-1.9,-.1),(x,-1.6,1.6),(x+.2,-1.5,3)],[.22,.1],ROOT(),wobble=.3)
    b.shed((-3.8,1.8,3.9),(3.8,1.8,3.9),(3.8,-2.3,2.8),(-3.8,-2.3,2.8),'leaf',cy=-.4)
    b.box(2.2,1,0,1.4,1.1,.9,ROOT('6b4658'));b.pot(2.2,1,.9,'r',.8);b.tube([(2.2,1.3,.9),(2.5,1.6,3.5),(2.1,1.7,5.6)],[.35,.22],BARK())
    b.table(-.2,-1,0,5,1,cups=7)
    for i in range(7):b.stool(-2.5+i*.8,-2)
    b.door(-5,-1.5,.1,0);b.lab('The kitchen is the front of the house',2.2,-.4,1.5);b.lab('Seven stools, open to anyone',-1,-2,.4);b.lab('Two sleeping pods, out of the steam',-5,.2,3.6)
@house(4,'A bath inside a pair of hands','The house speaks with its hands, so it is built as two: ten roots rise from the ground like fingers and meet over the bath. Everyone inside can see everyone else.','A ring of benches round the hot pool. Beds in the two palms, left and right.')
def h(b):
    b.pool(0,0,R=1.6)
    for s in (-1,1):
        b.round(s*3.5,.4,0,1.7,3.1,ROOT('b98168'),sy=1.2,top=.85,door=-40*s,wins=(s*70,));b.dome(s*3.5,.4,3.1,1.5,.8,'leaf',1.2)
        for i in range(5):
            y=-1.9+i*1.05;k=(5.4,6.6,7.2,6.5,4.6)[i];p=[(s*5,y*1.2,-.1),(s*4.4,y,2.5),(s*3.1,y*.9,k*.82),(s*1.5,y*.8,k),(s*.2,y*.7,k*.9)]
            b.tube(p,[.5,.4,.32,.24,.1],ROOT(('c98f6c','b07a5a','8a5a4a')[i%3]),9,wobble=.15)
            for f in (2,3):q=V(p[f]);b.ball(*q,.36,ROOT('8a5a4a'),n=8)
    for i in range(7):a=-60+i*40;b.stool(*polar(0,0,2.1,a),0,'p')
    for i in range(5):b.pour((0,0,.2+i*.5),(.2*sin(i),0,.6+i*.5),'w',.03)
    b.lab('Ten root fingers',-2.2,-1.5,5.7);b.lab('The hot pool, nobody behind you',0,-.6,.3);b.lab('A room in each palm',3.5,-1.2,2)
@house(5,'A broken gutter round an indoor rain','He will not mend the leak, so the family built the house to honour it: a ring of roof tipped inward, dropping into one blue bowl where they sleep.','Beds round the bowl like petals. The ladder leans where he last meant to fix it.')
def h(b):
    b.round(0,0,0,3.5,3.1,WICK('9c7258'),wins=(-35,35,-75),sleep=False);b.rooms+=[(-2,.3,.1,1,1),(2,.3,.1,1,1)]
    n=24;b.blades([[(r*sin(2*pi*i/n),-r*cos(2*pi*i/n),z-.22*r*cos(2*pi*i/n)) for i in range(n+1)] for r,z in ((4.2,4.7),(3,4.1),(1.5,3.3))],'leaf',0)
    b.rev(0,0,3,[(1.45,.2),(1.6,.3)],BARK(),shell=0,roof=True);b.pour((.5,-.3,4.2),(0,0,.7),'s',.1)
    b.rev(0,0,.1,[(.6,0),(1.2,.3),(1.4,.6)],C('b'));b.disc(0,0,.62,1.3,WATER('b'))
    b.tube([(-4.1,-1.5,4.2),(-1.5,-3.9,3.7),(.8,-4.1,3.4)],.15,BARK('a'));b.tube([(1.3,-4,3.4),(2.6,-3.9,2.2),(3,-3.8,.9)],.15,BARK('a'));b.pour((1,-4.1,3.3),(1.3,-4.2,.2));b.pool(1.3,-4.5,R=.7,c='b')
    b.ladder((2.9,-4.6,0),(2.3,-3.6,3.9));b.roots(0,0,0,3.5,3.1,8,1.25,1,20,.13)
    b.lab('The roof drains inward',-1,-1.2,4.5);b.lab('The gutter he will not mend',1.1,-4.1,3.4);b.lab('The bowl it all falls into',1.3,-4.4,.2)
@house(6,'Five throats on lily pads','Five singers who were each asked to stop, so each has a pod of their own with a mouth turned to the retting yards. They differ in size from soprano to bass.','One bed behind each mouth. The bass has the biggest room and the drum.')
def h(b):
    b.pool(0,.4,R=5.6,sy=.55)
    for i,(x,y,R,z) in enumerate(((-4.2,.6,1.05,.5),(-2,-.3,1.25,.9),(.3,.9,1.35,1.8),(2.2,-.5,1,.3),(4.2,.8,1.85,.7))):
        for a in (0,120,240):b.tube([(*polar(x,y,R*1.2,a),-.1),(x,y,z+.3)],.13,ROOT())
        b.round(x,y,z,R,R*1.5,SPLIT(('7f9a62','93a878','657f58')[i%3]),bulge=.28,top=.65,door=None,wins=(65,),wz=.6)
        c=z+R*.8;p=polar(x,y,R*1.1,0);b.rev(p[0],p[1]-.05,c,[(R*.05,0),(R*.1,.01)],C('k'))
        ring=lambda r,o:[(x+r*sin(g*pi/8),y-o,c+.7*r*cos(g*pi/8)) for g in range(16)]
        b.grid([ring(R*.45,R*.85),ring(R*.52,R*1.2),ring(R*.85,R*1.6)],REED('e58aa8'),True,shell=y);b.poly(ring(R*.45,R*.9),[list(range(16))],C('k'),shell=y)
        b.leaf(x,y,z+R*1.9,R*1.45,('87996f','6f8a5c','a6ad7c')[i%3],.12*(-1)**i)
    b.drum(5.5,-2,.05);b.box(.3,-1.8,.3,3,.6,.1,PLANK())
    b.lab('Five mouths, soprano to bass',-2,-1.9,2.1);b.lab('Leaf caps for rain',.3,.9,4.5);b.lab('The bass keeps the drum',5.5,-2,.6)
@house(7,'A ward of stacked balconies','Nobody owns a bed, so no bed is hidden. Three open galleries climb the healing tower, each shaded by its own leaf, with the airing beds on view from the street.','Treatment below. Above, bed galleries that are everyone\'s, and one very small bed.')
def h(b):
    b.round(0,1.1,0,2.3,7.4,WICK(),top=.85,wins=(-70,70));b.roots(0,1.1,0,2.3,7.4,9,1.35,.85);b.cone(0,1.1,7.4,2.7,1.9)
    for x,z,w,k in ((-2.9,2.4,2.8,1),(2.9,3.6,2.8,-1),(-2.6,5,2.4,1)):
        b.deck(x,-.4,z,w,2.2,'flr');b.bed(x,-.2,z,'w',0,.95);b.leaf(x,-.3,z+2.3,w*.78,tilt=.1*k)
        for u in (-w/2,w/2):b.tube([(x*.4,1,z-1.6),(x+u,-1.2,z-.15)],.1,ROOT())
        b.tube([(x*.5,1,z+1.5),(x,-.3,z+2.3)],.12,ROOT())
    b.bed(1.9,-2.3,0,'p',20,.55);b.bed(-2.2,-2.6,0,'w',-15);b.line((-4.2,-1.5,2.2),(-1,-1.5,2.2),4,'w',.5)
    b.lab('Bed galleries, each with a leaf',-2.6,-1.2,5.6);b.lab('Airing beds face the street',2.9,-1.4,4.1);b.lab('One very small bed',1.9,-2.3,.4)
@house(8,'One grandmother room, nine buds','A thread runs from her room to every child, so the house is that diagram. Nine pods bud from the roots of her trunk, and each has a lamp she can see from bed.','Iv sleeps in the middle of the trunk. Each child has one pod and one thread.')
def h(b):
    b.round(0,.8,0,2,5.2,ROOT('a06f58'),top=.75,wins=(0,));b.roots(0,.8,0,2,5.2,10,1.6,.75);b.dome(0,.8,5.5,2.3,1.4)
    for i in range(9):
        a=-120+i*30;z=2.1+(i*1.7)%3.6;r=3.2+.3*(i%2);x,y=polar(0,.8,r,a);b.tube([(*polar(0,.8,1.6,a),z-1),(*polar(0,.8,2.6,a),z-.5),(x,y,z+.1)],.16,ROOT())
        b.nest(x,y,z,.82,.82,1.45,door=None,wins=(a,),sticks=.2);b.cone(x,y,z+1.25,.85,.7,dens=12,knot=False)
        b.lamp(x+.9,y-.5,z+.4,('ffd58a','ffc36b')[i%2],.16);b.rope((x,y-.7,z+.3),(0,-1.3,4.6),.2,'r',.025)
    b.lamp(.5,-1.9,4.6,r=.35,e=6);b.lab('Nine pods, one per child',-3.1,0,4);b.lab('A red thread back to Iv',1.3,-1.7,3.8);b.lab('The lamp that stays lit',.5,-1.9,4.9)
@house(9,'A teapot for two, facing apart','They grow tea and will not be the first to speak, so the single pot-bellied room has two porches, turned away from each other, sharing one spout.','One bed and one kettle, with a door at each side.')
def h(b):
    b.round(0,0,0,2.5,3.7,REED('a65a48'),bulge=.3,top=.6,door=None,wins=(-22,22),n=36);b.dome(0,0,3.6,1.75,.9,'leaf');b.ball(0,0,4.8,.35,BARK(),roof=True)
    b.tube([(2.5,-.4,1.1),(3.6,-.4,1.6),(4,-.4,3.1),(4.9,-.4,3.7)],[.7,.4,.28,.22],BARK('a'),12);b.pour((4.9,-.4,3.6),(5.2,-.6,.2));b.pool(5.2,-.6,R=.6,c='e')
    b.tube([(-2.4,.2,3.3),(-3.9,.2,3.2),(-4.1,.2,1.5),(-2.9,.2,.7)],.28,ROOT())
    for s in (-1,1):
        p=polar(0,0,2.9,s*62);b.door(*p,.05,s*62);b.chair(s*2.3,-2.8,0,90*s,'a',1.2);b.leaf(s*2.4,-2.2,2.5,1.1,pole=0,tilt=.15*s)
    b.pot(0,-2.9,0,'r',.7)
    for i in range(9):b.plant(-4.8+i*.3,-1.4-(i%3)*.4,0,'r',.5)
    b.lab('A spout that waters the sundew',4.4,-.4,3.6);b.lab('Two porches turned apart',-2.4,-2.2,2.5);b.lab('One pot between them',0,-2.9,.4)
@house(10,'An enormous basket with its lid up','She weaves baskets big enough for a child, then wove one big enough for all of them. The lid is propped open, so nobody left at the gate ever finds it closed.','Four curled nests in a padded floor, and the weaving step at the lip.')
def h(b):
    b.round(0,0,0,2.6,3.5,X('Plant2','c39460',.3),top=1.3,wins=(-38,38),wz=.7)
    for z in (.15,1.8,3.45):k=2.63*(1+.3*z/3.5);b.tube([(k*sin(i*pi/12),-k*cos(i*pi/12),z) for i in range(25)],.17,ROPE('d'),shell=0)
    b.cone(0,1,4.8,3.5,1.3,'leaf',oy=.7,sy=.9)
    for s in (-1,1):b.tube([(s*2.2,-1.8,3.5),(s*2.2,-1.5,4.9)],.11,BARK(),shell=None)
    b.tube([(-3.3,0,3.2),(-3.9,0,5.3),(-2,0,6.9),(2,0,6.9),(3.9,0,5.3),(3.3,0,3.2)],.25,ROPE(),10)
    for i in range(4):b.basket(-4+i*.8,-2.5,0,'g',None,.5+i*.1)
    b.basket(3.2,-2.9,0,'p','w',.9);b.lab('The handle is the ridge beam',0,0,6.9);b.lab('A lid always propped open',-1,-1.4,5.5);b.lab('The basket kept ready',3.2,-2.9,.5)
@house(11,'Two halves under a day and a night leaf','Six porters and three beds: the two shifts never meet, so the house is one bedroom slung between a pale day porch and a dark night porch, with the slate in the passage.','Three beds in the middle, reached from either side. Boots for whoever is in.')
def h(b):
    b.round(-3.2,0,0,1.4,2.7,WICK('d9c3a0'),door=0,wins=(-60,),sleep=False);b.leaf(-3.2,0,3.6,2.3,'c5c79c',tilt=-.15)
    b.round(3.2,0,0,1.4,2.7,WICK('3d3550'),door=0,wins=(60,),sleep=False);b.leaf(3.2,0,3.6,2.3,'46506b',tilt=.15)
    for x in (-3.2,3.2):b.tube([(x,.8,0),(x,.5,3.6)],[.3,.15],ROOT())
    b.room(0,.3,2.4,4.4,2.5,2.1,REED('8a6a78'),door=False,wins=3,wk=3);b.gable(0,.3,4.6,4.9,3,1.1,'leaf',ridge=.6)
    b.beds=3
    b.slate(0,-1.5,0,7,1.3,1);b.stair((-1.9,-1.4,0),(-1.3,-1.1,2.4),.8)
    for i in range(3):b.boot(1.2+i*.45,-1.7,0,'n',1.3)
    b.lab('Day shift enters here',-3.2,-1,3.3);b.lab('Three shared beds slung between',.5,-1,3.7);b.lab('Where they fell in love, in chalk',0,-1.6,1.1)
@house(12,'A house left high on its own roots','When they built, the door was at water level. The pool has fallen nine years running and left the hut up on bare roots, with a new step nailed on for every year.','A hammock for the keeper, one for the nephew, and the goose by the hatch.')
def h(b):
    z=3.5;b.round(0,.4,z,1.9,2.4,WICK('8f8270'),top=.9,wins=(-65,65));b.cone(0,.4,z+2.4,2.5,1.5,'leaf',ox=.5)
    for i in range(12):
        a=i*30;b.tube([(*polar(0,.4,3.5+(i%3)*.6,a),-.1),(*polar(0,.4,2.4,a+8),1.2),(*polar(0,.4,1.6,a),z+.3)],[.3,.16,.12],ROOT(),wobble=.3)
    for i in range(9):
        t=.4+i*.36;k=3.3-t*.42
        b.tube([(k*sin(g*pi/12),.4-k*cos(g*pi/12),t) for g in range(25)],.035,C('b'),4,False,shell=.4)
        b.box(.1*(i%2),-2.9+i*.17,t-.1,.9,.25,.08,PLANK('8f8270'))
    b.pool(.5,-.2,R=1.1);b.ball(2.2,-3,.35,.33,C('w'),n=9);b.tube([(2.4,-3,.5),(2.55,-3,.9)],.08,C('w'));b.ball(2.6,-3,.95,.12,C('w'),n=8);b.ball(2.76,-3,.93,.06,C('o'),n=6)
    b.lab('The door was once at the water',0,-1.6,4.4);b.lab('Nine falling waterlines',-2.2,-1.5,1.9);b.lab('What is left of the pool',.8,-.7,.1)
