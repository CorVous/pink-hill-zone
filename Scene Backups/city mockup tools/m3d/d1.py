from reg import *
@house(13,'Three halls twisted under one arch','Nothing happens here unless three brothers agree, so three halls in three colours share a single entrance arch. Above the door their three strands visibly twist into one cord.','A brother\'s family in each hall, with the middle one a little taller to annoy the others.')
def h(b):
    for x,c,k in ((-4.2,'r',3.3),(0,'c',4.1),(4.2,'b',3.3)):b.vault([(x,-2),(x*.8,3.6)],3.5,k,c+c+'g',ribs=1.9,r=.18)
    arc=[(-6.8*cos(pi*i/12),-2.9,.1+6.6*sin(pi*i/12)) for i in range(13)]
    for k,c in enumerate('rcb'):
        p=smooth(arc,5);b.tube([(q.x*(1+.045*sin(i*.45+k*2.09)),q.y+.3*cos(i*.45+k*2.09),q.z*(1+.045*sin(i*.45+k*2.09))) for i,q in enumerate(p)],.2,ROPE(c),8,False,shell=None)
    b.lab('Three strands, one cord',0,-2.9,6.7);b.lab('A door for each brother',-4.2,-2.2,1.6);b.lab('The middle hall is taller',0,1,4.2)
@house(14,'A crooked walk with a hall at your back','Anni sees the lane backwards, so the house is a snaking covered ropewalk: open at the working end, rounded where she might bump it, and hung with bells at every bend.','The walk is one long room. The bed and cradle are in the last bend.')
def h(b):
    b.cam['az']=38;b.vault([(-6.5,-1.2),(-3,1),(.5,-.8),(3.6,1.2),(6.2,.2)],2.7,2.8,'gcp',ribs=2,ends=(1,0),r=.14,widths=(1.1,.8))
    for x in (-8.4,-7.2):
        b.bound([(x,-2.8,0),(x,-2.7,2.9)],.12,'gp',1)
    b.tube([(-8.4,-2.7,2.8),(-7.2,-2.7,2.8)],.1,BARK());b.line((-8.4,-2.8,2.75),(-7.2,-2.8,2.75),3,'g',.4,.1,kind='bell')
    b.line((-5,-2.2,3.2),(1.5,-2.5,2.8),5,'g',.42,.35,kind='bell')
    for x,z in ((-5,3.2),(1.5,2.8)):b.tube([(x,-2.2 if x<0 else -2.5,0),(x,-2.2 if x<0 else -2.5,z)],.09,BARK())
    b.rope((-6.6,-2.2,1),(5.9,-1.3,1),.3,'g',.07);b.box(.2,-2.7,.3,.9,.5,.3,PLANK());b.box(.2,-2.7,.6,.7,.4,.1,WOOL('p'))
    b.lab('A walk that snakes',3.6,1.1,2.7);b.lab('Bells on anything new',-1.7,-2.4,2.6);b.lab('Even the cradle is belled',.2,-2.7,.7)
@house(15,'Two unmatched roofs laced together','It is two houses that married and stayed married after the couple did not. A tall gold half and a low violet half lean on each other, stitched up the open seam.','One family on each side. The guests\' bed is exactly on the seam.')
def h(b):
    b.room(-2.5,0,0,4.6,4,3.7,REED('d6ad68'),wins=2);b.room(2.5,0,0,4.2,3.5,2.5,SPLIT('8d6a90'),wins=2,wk=3)
    b.shed((-.3,-2.4,7.4),(-.3,2.4,7.4),(-5.6,2.4,3.5),(-5.6,-2.4,3.5),'gold',cy=0);b.shed((.4,-2.2,6),(.4,2.2,6),(5.4,2.2,2.3),(5.4,-2.2,2.3),'dark',cy=0)
    b.poly([(-.3,.3,3.7),(-.3,.3,7.2),(-4.5,.3,4)],[(0,1,2)],REED('d6ad68'));b.poly([(.4,.2,2.5),(.4,.2,5.8),(4.4,.2,2.6)],[(0,1,2)],SPLIT('8d6a90'))
    for i in range(7):
        y=-2.1+i*.68;b.tube([(-.6,y,7.2),(.15,y+.3,6.7),(.8,y,5.6)],.07,ROPE('b'),6);b.tube([(-.6,y+.3,7.2),(.8,y+.45,5.6)],.05,ROPE('p'),6,False)
    for z in range(5):b.tube([(-.4,-2.1,.6+z*.6),(.5,-1.9,.95+z*.6)],.06,ROPE('b'),6,False)
    b.lab('The seam, laced every year',.1,-2.1,6.6);b.lab('His family, steep and gold',-3.5,-1.5,5.4);b.lab('Hers, low and violet',3.3,-1.5,4)
@house(16,'A hand of four swollen knuckles','Four old twisters whose hands will not close. The hall crooks at four swollen joints and falls away to a fingertip, with one pupil-sized door in the nail.','One twister in each joint, and everyone eats in the palm at the big end.')
def h(b):
    b.cam['az']=12
    S=((-4.3,2,3.6,3.3),(-1.2,1.2,3,2.7),(1.4,-.2,2.5,2.2),(3.1,-2,2,1.8))
    for i,(x,y,w,k) in enumerate(S):
        nx,ny=S[i+1][:2] if i<3 else (3.5,-3.9)
        b.vault([(x,y),(nx,ny)],w,k,'cg',ribs=3,ends=(i==0,i==3),r=.13)
        b.tube([(x+(0 if i else -.2),y-w/2*cos(g),max(0,k*1.12*sin(g))) for g in [pi*j/10 for j in range(11)]],[.3,.45,.3],ROPE('c98f6c'),9,wobble=.2)
    for i in range(4):b.chair(-5+i*1.5,-2.5-.2*(i%2),0,i*25-30)
    b.box(-5.6,-1.2,.7,1.3,.1,1.2,PLANK())
    for i in range(5):b.tube([(-6.1+i*.25,-1.3,.8),(-6.1+i*.25,-1.3,1.8)],.06,ROPE('gcbrp'[i]),5,False)
    b.lab('Four crooked joints',-1.2,1,3.1);b.lab('The teaching board',-5.6,-1.3,1.6);b.lab('Supper for frightened pupils',-2,-2.5,.8)
@house(17,'A resin kiln with a secret ballroom','Waterproofing needs one very tall chimney, which keeps visitors away. Behind the black bottle of the kiln the son has built a little swept floor, ringed with posts, to dance with a broom.','Both sleep in the warm skirt of the kiln. The dance floor is the biggest room.')
def h(b):
    b.round(-2,0,0,2.4,3.4,SPLIT('4a3a3c'),top=.72,wins=(-50,));b.rev(-2,0,3.4,[(1.75,0),(1,1.4),(.6,3.2),(.75,4.2)],REED('3a2c34'),n=20,shell=0)
    for z,r in ((3.5,1.8),(5,.95),(6.6,.65)):b.tube([(-2+r*sin(i*pi/10),-r*cos(i*pi/10),z) for i in range(21)],.12,ROPE('g'),shell=0)
    for i in range(4):b.ball(-2+.3*i,.2*i,8.3+.7*i,.35+.15*i,C('c9b0b8'),n=8)
    b.deck(2.8,.2,.4,4.2,3.6,'rb')
    for x in (1,4.7):
        for y in (-1.4,1.8):b.bound([(x,y,0),(x,y,3)],.13,'gk',1)
    b.gable(2.8,.2,3,4.7,4,1,'gold',ridge=.4);b.tube([(2.9,-.5,.45),(3.2,-.4,1.9)],.05,BARK('g'));b.sheaf(2.9,-.5,.4,.6,'gold',10)
    b.pot(-4.7,-1.8,0,'k',1.1);b.line((1,-1.4,2.9),(4.7,-1.4,2.9),6,'p',.25,.25,kind='tri')
    b.lab('The resin chimney',-2,-.7,6.6);b.lab('The secret dance floor',3,-.4,1);b.lab('His partner, for now',3.1,-.4,1.7)
@house(18,'A gold knot hiding a white spindle','Tam was born into cord and loves yarn. The family hall is bound by a huge half hitch, and rising out of the back, where his parents pretend not to see it, is a small white spindle.','Parents under the knot. Tam in the spindle, up to the ankles in fluff.')
def h(b):
    b.vault([(-.8,-2.2),(-.8,2.2)],4.2,3.5,'gn',ribs=2.2)
    b.tube([(-5.2,-1,.1),(-3.4,-1,1.5),(-2.6,-.7,3.9),(.2,-.5,4.6),(1.7,-.8,3),(.6,-.9,2),(-2,-1,4.4),(-.3,-1.2,5.9),(2.3,-1.3,4.5),(2.2,-1.4,1.2),(4.2,-2,.15)],.3,ROPE('d6a032'),10,shell=None)
    b.spindle(2.8,2,0,1.5,6.4,('f1eadc','ffffff','e3d6c6'));b.cone(2.8,2,6.2,1.3,1.5,'muhly')
    for i in range(22):b.ball(b.r.uniform(-2.6,4.4),b.r.uniform(-3.3,-2.4),b.r.uniform(.06,.4),b.r.uniform(.07,.17),WOOL('w'),n=6)
    b.spinner(3.6,-.6,0);b.lab('A half hitch right over the hall',-.3,-1.2,5.8);b.lab('The secret spindle',2.8,1.2,5.6);b.lab('Fluff on everything',2,-2.8,.3)
@house(19,'A balance with a room in each pan','Every hank is weighed here, so the house is the scale: two basket rooms hang from one beam. It tips toward the aunt\'s side, where thirty years of saved fibre is stored.','Clerks in the high pan. Aunt and hoard in the low one. The weigher lives in the pivot.')
def h(b):
    b.round(0,.8,0,1.7,4.6,REED('b98a60'),top=.6,wins=(0,));b.cone(0,.8,4.6,1.3,1.3,'gold',knot=False);b.bound([(0,-.6,0),(0,.2,6.8)],.3,'gcr')
    L,R_=V((-4.6,-.2,7.6)),V((4.6,-.2,6.4));b.bound([L,(0,-.2,7),R_],.22,'gk',1.4,BARK())
    for p,z,c in ((L,2.6,'cdb58a'),(R_,.4,'d6a032')):
        x=p.x;b.round(x,0,z,1.7,2.1,WICK(c),top=1.15,door=0,wins=(50 if x<0 else -50,));b.cone(x,0,z+2.1,2.2,1.2,'gold',knot=False)
        for a in (20,140,260):b.tube([p,(*polar(x,0,1.95,a),z+2.1)],.05,ROPE(),5,False)
    b.ladder((-3.4,-1.6,0),(-4,-1.6,2.7))
    for i in range(3):b.basket(2+i*.4,-2.5+.5*i,0,'g','c',.8)
    b.ball(0,-.45,7.1,.3,C('g'));b.lab('The beam every hank passes',-2.5,-.2,7.3);b.lab('The clerks\' pan',-4.6,-1.7,3.8);b.lab('Aunt\'s side hangs lower',4.6,-1.7,1.8)
@house(20,'One enormous coil of rope','Apprentices sleep in coils, so their house is one. It winds up like a beehive in fourteen turns, with a small round window on the spiral for each of the seven, youngest at the top.','Seven curled beds climbing the inside. Mother Brannoch sleeps across the door.')
def h(b):
    R=lambda f:3.9*(1-f**1.7)+.4;H_=5.8;n=12*24
    b.tube([(*polar(0,0,R(i/n),i*15),.2+H_*i/n) for i in range(n+1)],.26,ROPE('c9a052'),7,False,shell=0)
    b.rev(0,0,0,[(R(i/6)*.93,H_*i/6) for i in range(7)],REED('8a6a4a'),shell=0)
    for k,z in enumerate((.08,2.5,4.3)):b.disc(0,0,z,R(z/H_)*.85,X('Plant7','c3a070',.4),roof=k>0);b.rooms.append((0,0,z,R(z/H_)*.7,R(z/H_)*.7))
    b.door(0,-4.3,0,0)
    for i in range(7):
        f=.16+i*.11;a=-75+i*27;p=polar(0,0,R(f)+.28,a);b.win(*p,.2+H_*f,a,.36-i*.015,0)
    b.tube([(*polar(0,0,4.3,100),.2),(5,-1,.2),(5.8,-2.4,.12),(4.6,-3.2,.12)],.26,ROPE('c9a052'));b.sheaf(4.6,-3.2,.1,.8,'gold')
    b.lab('One continuous rope',-2.4,-1.6,4.4);b.lab('Seven windows, youngest on top',.7,-1.8,4.6);b.lab('The loose tail is the step',5.4,-2.5,.3)
@house(21,'The longest, thinnest house in Thrum','She measured the city with one cord, so her house is exactly that cord long and one room wide, marked off in knots. It ends in a sighting tower, leaning by the same error as her map.','Four rooms in a row, none wide enough to turn a bed round in.')
def h(b):
    b.cam.update(az=35);b.vault([(-8,0),(6,0)],2.1,2.3,'rc',ribs=2,ends=(1,1),r=.12)
    b.round(7.6,0,0,1.2,5.8,REED(),top=.75,ox=.7,wins=(-25,));b.cone(8.3,0,5.8,1.2,1,'gold',ox=.2);b.deck(8.3,-1.3,4.4,1.5,.9,'flr')
    b.tube([(-9,-2,1.2),(0,-2,1.1),(7.4,-2,1.2)],.07,ROPE('r'),6,False)
    for i in range(17):b.ball(-8.5+i,-2,1.15,.15,C('r'),n=6)
    for x in (-9,-4.5,0,4.5,7.4):b.bound([(x,-2,0),(x,-2,1.4)],.1,'gc',.7)
    b.lab('Sixteen knots from end to end',-3,0,2.4);b.lab('A knot at every yard',2.5,-2,1.2);b.lab('Wrong, all in one direction',8.3,-1.4,5.2)
@house(22,'A room caught in a string figure','The history of the island is told on two hands and a loop of string. Two bent towers stand for the hands, and the story room hangs in the cradle of string between their fingers.','Children sleep in the hands, and the storyteller in the figure.')
def h(b):
    tips=[]
    for s in (-1,1):
        b.round(s*4.4,0,0,1.5,3.4,REED(),top=.7,door=0,wins=(s*60,),ox=-s*.4);b.cone(s*4,0,3.4,1.5,.7,'gold',knot=False)
        for i in range(4):
            e=V((s*2.7,-1.2+i*.8,7.6-.7*abs(i-1.5)));b.tube([(s*5.5,-1.5+i,0),(s*5,-1.2+i*.8,3.8),(s*4.1,-1.2+i*.8,6.2),e],[.3,.2,.1],ROPE(),8,shell=None);tips.append(e)
    b.nest(0,.2,2.6,1.6,1.4,2.3,REED('c98f6c'),sticks=.2);b.cone(0,.2,4.6,1.7,1,'gold',knot=False)
    for i in range(4):
        for j in range(4):
            if (i+j)%2 or i==j:b.tube([tips[i],tips[4+j]],.04,C('r'),4,False)
    for i,t in enumerate(tips):b.tube([t,(*polar(0,.2,1.5,90 if i>3 else -90),4.2)],.035,C('r'),4,False)
    for i in range(5):b.stool(-2+i,-2.3,0,'p')
    b.lab('Fingers of bent bundle',-3.4,-1,6.8);b.lab('The figure holds the room',0,-.4,6.3);b.lab('Five seats for listening',0,-2.3,.4)
@house(23,'Two ends of the bridge that fell','They each took their half of the fallen bridge home and built on it. The broken decks still reach for each other high over the yard, and a single new plank joins them.','One widow at each end. Both beds have moved to the middle.')
def h(b):
    for s in (-1,1):
        for x in (2.2,5.4):b.bound([(s*x,-1,0),(s*x,-1,3)],.22,'vc');b.bound([(s*x,1.4,0),(s*x,1.4,3)],.22,'vc')
        b.deck(s*3.7,.2,3,5,3,'fb');b.room(s*4.1,.4,3,2.6,2.1,2.2,REED(('b98a60','9a8580')[s>0]),wins=1);b.gable(s*4.1,.4,5.2,3.1,2.8,1.4,'gold',h2=1.4-.6*s,ridge=.8)
        for i in range(5):b.tube([(s*1.2,-1.2+i*.7,2.9),(s*(.7-.1*(i%2)),-1.2+i*.7,2.3-.2*(i%3))],.09,ROPE('8d7a5a'))
        b.stair((s*7.6,-.5,0),(s*6.1,-.5,3),.9)
    b.box(0,-.2,3,2.5,.45,.08,PLANK('e0b070'));b.line((-2.2,-1.5,3.9),(2.2,-1.5,3.9),2,('c9a0c0','b98ab0'),1,.35)
    b.lab('The broken strands, kept',-.8,-.5,2.5);b.lab('One new plank',.2,-.3,3.1);b.lab('Mourning cloths gone pink',.9,-1.5,3.4)
@house(24,'A hall that dissolves before its end','He finishes nothing. The near half is thatched and tight where his cousins have been. After that the ribs lose their roof, then their bindings, then their tops, then become a pile of cord.','The cousins sleep under roof. He sleeps at the point where it stops.')
def h(b):
    b.cam['az']=40;b.vault([(-6,0),(-.6,0)],4.2,3.7,'gcb',ribs=1.8,ends=(1,0))
    for i in range(4):
        x=1+i*1.7;k=10-i*2
        b.bound([(x,-2.2*cos(pi*j/10),3.9*sin(pi*j/10)) for j in range(k+1)],.22,'g' if i<1 else 'n',2 if i<2 else 99)
        q=pi*k/10;b.sheaf(x,-2.2*cos(q),max(0,3.9*sin(q)-.2),.8,'gold',8)
    b.coil(7.6,-1,0);b.coil(7.9,.5,0,'c',.5);b.ladder((2,-2.8,0),(2.4,-2,3.1),rungs=4)
    for i in range(5):b.bound([(-2+i*1.1,-3.3,0),(-2+i*1.1,-3.3,1.1-.15*i)],.09,'g',1)
    b.lab('Finished by the cousins',-4,-.8,3.8);b.lab('Finished by him',4.4,-1.3,3.2);b.lab('A ladder short of rungs',2.2,-2.4,1.7)
