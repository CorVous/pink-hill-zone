from reg import *
@house(25,'A corner of rug lifted like a blanket','Midwives lift covers. The whole house is one corner of the island peeled up in a great curling wave, and every birth they have attended hangs as a thread from its lip.','Birth room deep under the curl, and three families along the back.')
def h(b):
    rows=[]
    for dy,z in ((4.6,0),(3.6,2.2),(2.3,4.2),(.4,5.4),(-1.5,5.6),(-2.7,5),(-2.9,4.3),(-2.4,4.1)):
        rows.append([(x,dy+.02*x*x,z*max(.02,1-(x/7.8)**4)*(1+.05*sin(x))) for x in [-7.5+i*.75 for i in range(21)]])
    b.grid(rows,('rug',),shell=.3,roof=True);b.tube(rows[-2],.22,ROPE('d96a91'),shell=None,roof=True)
    for j in range(1,5):
        for i in range(1,20):b.tuft(rows[j][i],.45,THATCH['pile'][1],shell=.3)
    for x,w,k in ((-3.8,3,2.7),(0,3.4,3.3),(3.8,3,2.5)):b.room(x,1.2,0,w,2.6,k,ROOT('a86f55'),wins=1,wk=0)
    for i in range(34):x=-6+i*.36;k=max(.1,1-(x/7.8)**4);b.tube([(x,-2.9+.02*x*x,4.3*k),(x+.05,-3+.02*x*x,4.3*k-.5-.7*abs(sin(i*2.1)))],.03,C('tgpcbrwveo'[i%10]),4,False)
    for x in (-6.2,6.2):b.bound([(x,-1.8,0),(x*.95,-1.7,3.4)],.2,'pw')
    b.box(1.8,-1.9,.3,.9,.5,.3,PLANK());b.lab('The island, lifted like a blanket',0,-1.4,5.7);b.lab('A thread for every birth',-2,-2.9,3.7);b.lab('The birth room, deepest',0,-.2,2.6)
@house(26,'Four hills on one another\'s shoulders','One room was dug per generation, so the family is a staircase of hills. The oldest room is the widest and lowest, and each newer one is smaller, higher and has the better view.','Great-grandfather at the bottom and deepest, babies in the top bump.')
def h(b):
    for i,(x,y,z,R,k) in enumerate(((-1.6,-.6,0,4.4,3.3),(1.4,1.3,1.9,3.5,2.8),(-.5,2.6,3.8,2.7,2.3),(1,3.6,5.4,1.9,1.9))):
        if i:b.rev(x,y,0,[(R*1.15,0),(R,z+.1)],('rug',),.8,shell=y,roof=True)
        b.mound(x,y,z,R,R*.8,k,door=i in(0,1),wins=0,blades=.5);b.win(x+(-1.9 if i==0 else 1.1 if i==1 else 0),y-R*.8*.55-.2,z+k*.36,0,.45-.05*i,y)
    b.stair((4.6,-3,0),(3.3,-.4,1.9),.9)
    b.lab('The oldest, deepest room',-3,-2.6,1.4);b.lab('A round window per generation',-.5,1.3,4.6);b.lab('The newest bump',1,3,7.2)
@house(27,'Molehills and one listening ear','Two diggers and an uncle who listens to the ground. Their house is mostly below: three spoil heaps show, with periscope roots, and one enormous woven ear laid to the hill.','Tunnels join three burrows. The uncle\'s bed is under the ear.')
def h(b):
    b.mound(-3.6,.4,0,2.3,2,2,wins=1);b.mound(3.5,.8,0,1.9,1.7,1.5,door=False,wins=1);b.mound(0,1.7,0,2.8,2.3,2.7,door=False,wins=0)
    pts=[(0,1.2,2.3),(0,.9,3.5),(.2,0,4.6),(1,-.9,5.2)];b.tube(pts,[.25,.3,.5,.7],REED('c98f6c'),12)
    b.tube([(1+1.25*sin(i*pi/8),-1+.4*cos(i*pi/8),5.3+1.25*cos(i*pi/8)) for i in range(17)],.2,REED('c98f6c'));b.poly([(1+1.15*sin(i*pi/8),-.95,5.3+1.15*cos(i*pi/8)) for i in range(16)],[list(range(16))],REED('d9a080'));b.tube([(1+.6*sin(i*pi/6),-1.2,5.4+.7*cos(i*pi/6)) for i in range(10)],.12,ROPE('p'))
    for x,y in ((-4.2,.9),(3.9,1)):b.tube([(x,y,1),(x,y,3),(x+.1,y-.5,3.2)],.2,ROOT())
    for i in range(4):x=-1.7+i*.4;b.tube([(x,-2,0),(x+.1,-1.5,1.4)],.05,BARK('a'));b.box(x,-2,.05,.28,.06,.4,C('q'))
    b.bed(1.4,-2.2,0,'p',10);b.lab('The great woven ear',1.2,-1,6.3);b.lab('Periscope roots',-4.2,.7,3.1);b.lab('A bed for listening',1.4,-2.2,.6)
@house(28,'A felled giant and the hill against it','She cut trees and he softened it. She lives in the hollow of the biggest stump she ever made, and his pillow of turf has slumped warmly against its side.','Her axe room in the stump, his bed in the pillow, and the seedlings between.')
def h(b):
    b.rev(-1.8,.4,0,[(3.6,0),(2.6,.5),(2.2,1.4),(2.1,4.4)],BARK('8a5a46'),n=26,shell=.4);b.roots(-1.8,.4,0,2.2,1.4,9,1.9,1,5,.25)
    b.disc(-1.8,.4,4.35,2.1,X('Cord6','c49673',.4),n=26,roof=True);b.floors(-1.8,.4,0,2,2,4.4)
    b.door(-1.8,-2.2,0,0);b.win(-1,-1.7,3.3,22)
    b.mound(3,.6,0,3.1,2.5,2.2,door=False,wins=1)
    b.tube([(-2.6,0,4.3),(-3.3,-.2,6.3)],.1,BARK('a'));b.box(-2.65,0,4.4,.8,.1,.5,C('q'))
    b.tree(-1.2,.5,4.4,1.5)
    for i in range(14):x=-5+i*.7;b.basket(x,-3.4-.4*(i%2),0,'g',None,.4);b.tree(x,-3.4-.4*(i%2),.2,.7+.2*(i%3))
    b.lab('A stump big enough to live in',-2.5,-1.7,2.9);b.lab('His pillow of turf',3,-.5,2.1);b.lab('Two hundred and six seedlings',.6,-3.6,.6)
@house(29,'A quilt of nine beds under one porch','Nine old people pooled their rooms. From the hill it is one long quilt with nine plump squares, each the roof of a bed, above a porch long enough for every chair.','Nine beds side by side, and the cook in the warm end by the stove.')
def h(b):
    for i in range(9):
        x=-6.8+i*1.7;b.room(x,.8,0,1.66,2.6,1.9,ROOT('a86f55'),door=i in(2,6),wins=i not in(2,6),frame=False)
        b.ball(x,.8,2.05,.92,WOOL('pgcvtrpeb'[i]),.75,roof=True,sy=1.75,shell=.8)
        b.tuft((x,.8,2.75),.3,THATCH['pile'][1],shell=.8,n=8);b.chair(x,-1.5,0,0,'a',1)
    for i in range(6):b.tube([(-7.7+i*3.08,-2,0),(-7.7+i*3.08,-1.9,2.4)],.12,ROOT())
    b.shed((-7.9,-.5,2.5),(7.9,-.5,2.5),(7.9,-2.2,2.3),(-7.9,-2.2,2.3),'pile',5,cy=-1.3)
    b.tube([(8.3,1,0),(8.4,1,2.6),(8.2,1,4)],.3,BARK());b.stool(8.4,-1.5,0,'r')
    b.lab('Nine quilted roofs',-1.7,.5,2.8);b.lab('A chair each on the porch',1.7,-1.5,.8);b.lab('The cook\'s end',8.3,.8,3.3)
@house(30,'A drum with a meadow on top','She teaches on the roof because pile forgives falls, so the building is all roof: a steep turf drum with a worn dancing ring, a rail of ribbons and an outside stair to make an entrance on.','Six bunks round the wall, trembling under the lesson.')
def h(b):
    b.round(0,0,0,3.9,3.3,ROOT('a86f55'),top=.93,wins=(-30,-62,30,62))
    b.rev(0,0,3.3,[(3.85,-.2),(4,.15),(3.6,.3)],('rug',),shell=0,roof=True);b.disc(0,0,3.6,3.6,('rug',),roof=True);b.disc(0,0,3.66,2.1,REED('e3c9a0'),roof=True)
    for i in range(50):b.tuft((*polar(0,0,3.7,i*7.2),3.55),.5,THATCH['pile'][1],shell=0)
    for i in range(10):
        a=i*36;p=(*polar(0,0,3.8,a),3.5);b.flag(*p,'prvtgc'[i%6],1.7,.8,.22)
    b.spiral(0,0,0,4.05,3.6,.3,40,.8);b.person(-.5,0,3.7,'p');b.person(.5,.2,3.7,'t',.8)
    b.lab('A lesson on the roof',0,0,5.3);b.lab('Ribbons round the edge',-3.4,-1.7,4.8);b.lab('A stair to enter by',3.6,-3,1.8)
@house(31,'A single sheaf big as a barn','They cut every roof in the city, and their own house is nothing but roof: one colossal bound sheaf of muhly standing on its cut ends, with the uncut third left nodding at the top.','Daughters\' rooms stacked inside the sheaf, round a smoke hole.')
def h(b):
    b.round(0,0,0,2.2,3,REED('b98a60'),door=None,wins=())
    b.cone(0,0,.9,3.6,4.2,'muhly',R0=1.1,sag=.22,dens=20,knot=False)
    b.rev(0,0,4.5,[(1.35,0),(1.25,.45),(1.3,.8)],ROPE('g'),shell=0,roof=True)
    b.cone(0,0,5.2,2.2,.1,'muhly',R0=.9,knot=False)
    for i in range(80):a=i*137.5;k=(i/80)**.5;b.tuft((*polar(0,0,1.2*k,a),5.2),1.7,THATCH['muhly'][1],(sin(rad(a))*.8*k,-cos(rad(a))*.8*k,1),roof=True,n=5,shell=0)
    b.door(0,-3.55,0,0);b.tube([(-.9,-3.7,0),(0,-3.4,2.9),(.9,-3.7,0)],.16,ROPE())
    for x,y in ((-4.3,-2),(-3.6,-2.9),(4,-2.4),(4.6,-1.3)):b.sheaf(x,y,0,1.7)
    b.ladder((3.6,-2.2,0),(1.5,-1,4.3))
    b.lab('The third left for seed',0,-.6,6.5);b.lab('One binding holds it all',0,-1.3,4.9);b.lab('A door parted in the stems',0,-3.6,2.2)
@house(32,'A pincushion you can live in','She mends small things and lives alone, so the house is her tool made large: one plump stitched cushion in six segments, stuck with pins that are coat hooks, perches and a chimney.','One round room, one bed, and shelves of other children\'s animals.')
def h(b):
    prof=[(2.2,0),(3.1,.5),(3.4,1.3),(3.1,2.3),(2,3.1),(.1,3.3)]
    b.rev(0,0,0,prof,SPLIT('c0506e'),n=30,shell=0,roof=True)
    for i in range(6):b.tube([(*polar(0,0,r+.03,i*60+30),z+.02) for r,z in prof],.07,ROPE('e8c9a0'),6,shell=0,roof=True)
    for i in range(13):
        a=i*137.5;k=.5+2.2*((i/13)**.7);p=V((*polar(0,0,k,a),3.15-.18*k*k*.6));e=p+V((sin(rad(a))*.6,-cos(rad(a))*.6,1.1+.5*(i%3)));b.tube([p,e],.05,C('q'),5,False,roof=True);b.ball(*e,.22,C('tgwbo'[i%5]),roof=True,n=8)
    b.ball(0,0,3.4,.45,C('r'),.4,roof=True);b.door(0,-3.35,0,0)
    for s in (-1,1):b.win(*polar(0,0,3.42,s*48),1.5,s*48)
    b.disc(0,0,.06,2.2,X('Plant7','c3a070',.4));b.rooms.append((0,0,.08,1.6,1.6));b.box(-2.3,-3.4,.5,2,.4,.08,PLANK())
    for i in range(6):b.toy(-3.1+i*.33,-3.4,.58,'cgptsw'[i])
    b.lab('Pins to hang and climb by',1.2,-.6,4.4);b.lab('Segments stitched shut',-1.7,-1.9,2.6);b.lab('Toys with one red stitch',-2.3,-3.4,.9)
@house(33,'A sleeping crescent with one eye open','The parents sleep and the boy walks. The hill curls like someone asleep on their side round a thin watch post, where his lamp hangs whenever he is home.','Parents in the thick of the curl. The boy\'s door at the thin end is never shut.')
def h(b):
    pts=[(*polar(0,.2,3.8,a),0) for a in (45,80,115,150,180,210,245,280,315)];rows=[]
    for i,p in enumerate(pts):
        f=i/8;w=.5+1.4*sin(pi*f);k=.8+2.2*sin(pi*f);q=V(p);o=V((p[0],p[1]-.2,0)).normalized()
        rows.append([q+o*w*cos(g)+V((0,0,k*sin(g))) for g in [pi*j/8 for j in range(9)]])
        if 0<i<8:
            for j in range(1,8):b.tuft(rows[-1][j],.5,THATCH['pile'][1],shell=2)
        if i in(2,4,6):b.rooms.append((p[0],p[1],.07,w*.75,w*.75));b.disc(p[0],p[1],.05,w*.85,X('Plant7','c3a070',.4))
    b.grid(rows,('rug',),shell=2,roof=True)
    for i in (0,8):b.tube(rows[i],.16,ROPE('d96a91'))
    b.door(0,2.3,0,0);b.win(-2,2,1.1,-30);b.door(2.7,-2.3,0,20,.8,1.5,cloth=False)
    b.bound([(0,0,0),(.2,0,3),(0,0,5.6)],.17,'pg');b.tube([(0,0,5.5),(.8,-.2,5.7),(1.1,-.2,5.3)],.07,BARK());b.lamp(1.1,-.2,4.9,r=.32);b.boot(2,-3);b.boot(2.3,-3.1)
    b.lab('A hill curled up asleep',-3,1.6,2.6);b.lab('The walker\'s lamp',1.1,-.2,5.1);b.lab('The door left open',2.7,-2.5,.9)
@house(34,'Flaps of ground pegged open like tents','They study what is under the island, so there is almost no house above it: three squares of rug hinged up on sticks, with lit stairs going down into backing, roots and old cord.','Bunks in the excavation, specimens along the walls.')
def h(b):
    for i,(x,y,w,k,d) in enumerate(((-4,.6,3,2.2,1),(0,.2,3.8,3.6,1),(4,.9,2.8,1.8,-1))):
        rows=[[(x+(u*w/2)+.5*d*f*(i!=1),y+1.5-2.6*f+.2*sin(u*3)*f,k*sin(f*1.9)/.95+.15*f*u*d) for u in [-1+j/4 for j in range(9)]] for f in [j/6 for j in range(7)]]
        b.grid(rows,('rug',),shell=None,roof=True);b.tube(rows[-1],.12,ROPE('d96a91'),roof=True);b.grid([[(p[0],p[1]+.12,p[2]-.14) for p in r] for r in rows],CLOTH('a'),roof=True)
        for s in (0,8):b.tube([(rows[-1][s][0],rows[-1][s][1]-.3,0),rows[-1][s]],.08,BARK());b.rope(rows[-1][s],(rows[-1][s][0]+(1 if s else -1),y-2.8,0),.1)
        b.disc(x,y+.1,.04,w*.4,C('k'),.7);b.box(x,y+.4,.06,w*.5,.8,.04,GLOW)
        for j in range(4):b.box(x,y-.5+j*.22,.11+.0*j,w*.4,.1,.05,PLANK())
        for j in range(6):u=x-w*.4+j*w*.16;b.tube([(u,y+1.1,0),(u+.1,y+.9,k*.7)],.05,ROOT())
        b.rooms.append((x,y+.3,.08,w*.38,.9))
    for j in range(9):b.box(-.6+j*.16,-2.4,0,.12,.4,.08+.04*(j%3),C('gcnrbvptw'[j]))
    b.slate(2,-2.3,0,5);b.lab('The ground is the door',0,-1.5,3.6);b.lab('Backing, on show',-4,-.6,1.7);b.lab('Specimens of what lies below',0,-2.4,.2)
@house(35,'A comb of six-sided cells, with dew','He keeps bees that do not exist, so he built what they would have built: a bank of honeycomb in the hill, and above it great sundew stalks holding up their false honey.','Two lit cells to live in. The rest wait, furnished, for a bee.')
def h(b):
    R=1.25;cells=[(x*2.2,0,1.1+z) for z,xs in ((0,(-1.5,-.5,.5,1.5)),(1.9,(-1,0,1)),(3.8,(-.5,.5))) for x in xs]
    for i,(x,y,z) in enumerate(cells):
        hx=lambda r,yy:[(x+r*sin(j*pi/3),yy,z+r*cos(j*pi/3)) for j in range(6)]
        b.grid([hx(R,y-1.2),hx(R,y+1.3)],REED('d6a032'),True,shell=y,smooth=False);b.poly(hx(R,y+1.3),[list(range(6))],WICK('a87a40'));b.tube(hx(R,y-1.22)+hx(R,y-1.22)[:1],.12,BARK('g'),6,False,shell=y)
        if i in(1,5):b.door(x,y-1.1,z-1,0,.9,1.8,shell=y);b.rooms.append((x,y,z-.9,.9,.9));b.box(x,y,z-1,1.4,2.2,.07,PLANK())
        else:b.poly(hx(R*.9,y-.9),[list(range(6))],C('8a5a30') if i%3 else GLOW,shell=y)
    b.rev(0,1.2,0,[(5.6,0),(4.4,2.6),(1.6,5.3),(.05,6.1)],('rug',),.3,shell=1.2,roof=True)
    for x,y,k in ((-4.9,-1.4,4),(-5.6,.2,5.6),(5,-1,4.6),(5.8,.4,3)):
        e=V((x*1.08,y,k));b.tube([(x,y,0),(x*.96,y,k*.6),e],[.16,.07],ROOT('7f9a52'))
        for j in range(12):p=e+V((.7*sin(j*2.4),.5*cos(j*2.4),.45*cos(j*1.3)));b.tube([e,p],.025,C('r'),4,False);b.ball(*p,.13,C('e0485c'),n=6)
    b.box(-2.2,-2.6,0,.8,.7,.7,PLANK('g'));b.box(-1.2,-2.5,0,.7,.6,.5,PLANK('g'))
    b.lab('Cells for bees, unoccupied',0,-1.2,5.4);b.lab('The honey he tends',5.3,-1,4.7);b.lab('A cell each to live in',-1.1,-1.2,1.4)
@house(36,'A tomb-hill in everyone\'s stripes','They tuft the dead into the ground, so their hill is banded with other people\'s door cloths, winding upward by date. The merry family lives in the base, barefoot under all of it.','Living rooms below. The slope is the city\'s memorial, read from the bottom.')
def h(b):
    R=lambda f:4.8*(1-f)**.7+.6;H_=4.8;pal='tgpcbrwvesoi';n=0
    for i in range(16):
        a,c=i/16,(i+1)/16
        for j in range(24):
            b.rev(0,0,0,[(R(a),H_*a),(R(c),H_*c)],WOOL(pal[b.r.randrange(12)]),n=1,shell=0,roof=True,arc=(j*15,j*15+15));n+=1
        b.tube([(*polar(0,0,R(c)+.03,j*15),H_*c) for j in range(25)],.05,C('a3356f'),4,False,shell=0,roof=True)
    b.spiral(0,0,2.2,R(.7),1.8,.6,-60,.5)
    for j in range(8):b.tuft((.3*sin(j),.3*cos(j),H_),.9,THATCH['pile'][1])
    b.disc(0,0,.06,3.8,X('Plant7','c3a070',.4));b.rooms.append((0,0,.08,2.8,2.8))
    b.door(0,-5.2,0,0);b.tube([(-.9,-5,0),(-.8,-5.2,1.6),(0,-5,2.4),(.8,-5.2,1.6),(.9,-5,0)],.18,ROPE('p'))
    b.lab('Door cloths of the dead',-2.7,-2.7,1.9);b.lab('A path to read it by',1.7,-1.6,3.5);b.lab('The living, underneath',0,-5.2,1.6)
