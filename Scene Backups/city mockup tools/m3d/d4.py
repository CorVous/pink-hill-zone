from reg import *
VATS = lambda c: PLANK(c)

@house(49, 'A small house under a wave of blue', 'Every failed blue is kept, 311 of them. They outgrew the wall years ago and now curl over the hoop house in a great screen, like the wave that she has not yet got right.', 'Apprentices under the curve. She sleeps facing number 90.')
def h(b):
    b.hoop(0, -.3, 0, 2.3, 3.6, rim='b')
    pal = ('1b2a6b', '24408e', '2c3d94', '3f5fb0', '5a78c8', '1f5a8a', '4452a6', '6f8fd0', '16204f')
    P_ = lambda a, u: (u, 1.9 - 2.9 * max(0, a - .45) ** 1.3 * 2.2, 7.2 * sin(min(1, a) * 1.75) / .99)
    n = 0
    for j in range(13):
        a, c = j / 13, (j + 1) / 13
        for i in range(24):
            u, v = -5 + i * .42, -5 + i * .42 + .36; n += 1
            b.poly([P_(a, u), P_(a, v), P_(c - .01, v), P_(c - .01, u)], [(0, 1, 2, 3)], CLOTH(pal[b.r.randrange(9)]), roof=True)
    b.grid([[(u, P_(a, u)[1] + .1, P_(a, u)[2] + .05) for u in (-5.1, 5.1)] for a in [i / 12 for i in range(13)]], REED('8a7058'), smooth=False, roof=True)
    for x in (-5.2, 5.2): b.bound([(x, *P_(a / 8, x)[1:]) for a in range(9)], .18, 'bc', shell=None)
    q = P_(.74, 1.5); b.tube([(1.5 + .5 * sin(i * pi / 8), q[1] - .25, q[2] + .5 * cos(i * pi / 8)) for i in range(17)], .06, C('g'), 5, False)
    b.vat(3.5, -2.4, 0, '1b2a6b'); b.vat(-3.4, -2.2, 0, 'b', .6)
    b.lab('A wave of 311 near blues', -2.5, .3, 6.4); b.lab('Number 90, circled', *q); b.lab('A small house beneath', 0, -2.2, 2.3)

@house(50, 'A pyramid of ten red hoops', 'Ten uncles, each with a red arm and a round front of his own, stacked four, three, two and one. From across the valley they can be counted, which is why their mother likes it.', 'An uncle to a barrel, and their mother in the single one on top.')
def h(b):
    for j, xs in enumerate(((-3.9, -1.3, 1.3, 3.9), (-2.6, 0, 2.6), (-1.3, 1.3), (0,))):
        for i, x in enumerate(xs):
            b.hoop(x, j * .75, j * 2.15, 1.22, 3, X('Cord5', ('8f3a32', 'a5493a', '6f2c30')[(i + j) % 3], .45), door=j == 0 or j == 3, spokes=8, rim='r', front=REED(('d9604f', 'c98a70')[(i + j) % 2]))
    b.ladder((4.9, -2, 0), (1.8, -.3, 6.4), .6)
    b.vat(-5.8, -1.6, 0, 'r', .8); b.line((-6.8, -2.5, 2.6), (-2.6, -2.6, 2.6), 10, 'r', .4, .3, kind='glove')
    for x in (-6.8, -2.6): b.bound([(x, -2.5, 0), (x, -2.5, 2.6)], .09, 'r', 1)
    b.lab('One hoop for each uncle', -2.6, -.8, 3.2); b.lab('Their mother on top', 0, .6, 7.8); b.lab('Ten red gloves', -4.7, -2.5, 1.9)

@house(51, 'A black box with a party on its head', 'They are asked only to solemn things, so the house is perfectly solemn to a line just above eye level. Over that line is a roof garden of every colour they are not allowed to make.', 'Black workrooms below. Both sisters sleep up among the bunting.')
def h(b):
    b.room(0, .2, 0, 5.6, 3.6, 3.6, PLANK('30283a'), wins=2, wk=1); b.hoop(-3.7, -.3, 0, 1.2, 2.4, PLANK('30283a'), door=False, front=REED('3a3040'), rim='k', spokes=6)
    b.deck(0, .2, 3.8, 6.2, 4.2, 'flrb', PLANK('241a33'))
    b.round(1.4, .9, 3.8, 1.3, 1.9, WICK('e58aa8'), door=-20, wins=(50,)); b.cone(1.4, .9, 5.7, 1.7, 1, 'skein')
    top = [(-2.9, -1.7), (2.9, -1.7), (2.9, 2.1), (-2.9, 2.1)]
    for x, y in top: b.bound([(x, y, 3.8), (x, y, 7)], .08, 'tgporv', .7, C('c'))
    for i in range(4): b.line((*top[i], 6.9), (*top[(i + 1) % 4], 6.9), 8, 'tgporbv', .5, .6, kind='tri')
    b.line((-2.9, -1.7, 6.2), (2.9, 2.1, 6.2), 7, 'pgto', .5, .5, kind='lamp')
    for i in range(6): b.plant(-2.4 + i * .5, -1.4, 3.85, 'tgporv'[i], .8)
    for i in range(3): b.vat(2 + i * 1.5 + 1, -2.4 + .4 * i, 0, 'k', .6)
    b.lab('Solemn up to here', -2.5, -1.8, 3.4); b.lab('The best party in the quarter', -1, -.4, 6.4); b.lab('Black vats', 3.1, -2.4, .7)

@house(52, 'A waterfall of rooms down a stair', 'All the washing in Thrum comes down their steps, so the house is the steps. Four hoop rooms descend beside a running channel, each with its pool and its line to the next.', 'Wash at the top, rinse down the middle, fold and gossip at the bottom.')
def h(b):
    for i in range(4):
        x = -4.8 + i * 3.2; z = (3 - i) * 1.6
        if z: b.box(x, .8, 0, 3.2, 3.8, z, ROOT('8a6078'))
        b.hoop(x, 1.3, z, 1.4, 2.4, PLANK('9a8f98'), rim='t', spokes=8)
        b.pool(x + .5, -.6, z + .06, .75, ('t', 's', 'b', 'e')[i], .5)
        if i < 3:
            b.pour((x + 1.4, -.7, z + .1), (x + 2, -.8, z - 1.5), 's', .12)
            b.line((x, .2, z + 3.1), (x + 3.2, .2, z + 1.5), 4, 'wpsgtc'[i:], .55, .4)
            b.stair((x + 2.4, -1.6, z - 1.6), (x + .8, -1.6, z), .8, rail=False)
    for i in range(3): b.box(6.4, -1.4 + i * .6, 0, .5, .4, .25 + .15 * i, WOOL('wps'[i]))
    b.lab('Rooms stepped with the stair', -4.8, .1, 7.2); b.lab('The rinse runs through', .4, -.7, 3.3); b.lab('Folded, with opinions', 6.4, -1, .4)

@house(53, 'One hoop, argued in half', 'His yellow and her yellow cannot share a wall, so one round house was sawn down the middle and the halves slid apart. Each has its own roof slope, and a bed crosses the gap.', 'His vat left, hers right, and one bed through both.')
def h(b):
    for s, c, k in ((-1, 'e3c43c', 0), (1, 'd9902c', .7)):
        cx = s * .35; R = 3.1; zc = 2.5 + k; arc = [(cx + s * R * sin(pi * i / 16), -1.5 + k, max(0, zc + R * cos(pi * i / 16))) for i in range(17)]
        b.poly(arc, [list(range(17))], REED(c), shell=.2); b.tube(arc, .22, BARK(), shell=.2); b.tube([arc[0], (cx, -1.5 + k, 0)], .16, BARK(), shell=.2)
        b.grid([arc, [(p[0], p[1] + 3.4, p[2]) for p in arc]], PLANK(c), shell=.2)
        b.door(cx + s * 1.1, -1.6 + k, 0, 0); b.win(cx + s * 1.2, -1.6 + k, 3.4, 0)
        b.shed((cx, -1.8 + k, zc + R + .7), (cx, 2.1 + k, zc + R + .7), (cx + s * 3.5, 2.1 + k, zc + R - 1.3), (cx + s * 3.5, -1.8 + k, zc + R - 1.3), 'gold' if s < 0 else 'skein')
        b.vat(s * 4.5, -1.8, 0, c); b.disc(cx + s * 1.4, .4, .06, 1.4, X('Plant7', 'c3a070', .4), 1.1)
    b.beds = 2; b.bed(0, .6, .5, 'g', 0, 1.3)
    b.lab('Yellow, she says', -2, -1.6, 3.3); b.lab('Orange, she says', 2.2, -.9, 4); b.lab('The gap, bridged by the bed', 0, -.6, 1.2)

@house(54, 'Four vats the size of houses', 'They could change the colour of the world, and they live in the machinery. Four giant pink vats carry gable huts on their rims, joined by a gantry where Sabe walks with her bottle.', 'Family in the huts over the steam. The violet has a room of its own.')
def h(b):
    for i, (x, k) in enumerate(((-4.8, 2.5), (-1.6, 3.6), (1.6, 3), (4.8, 2.2))):
        b.round(x, .4, 0, 1.45, k, PLANK('a9607c'), top=1.08, door=0 if i in (0, 3) else None, wins=())
        for z in (.3, k - .3): b.tube([(*polar(x, .4, 1.5, j * 30), z) for j in range(13)], .09, ROPE('d'), shell=.4)
        b.disc(x, .4, k - .1, 1.4, WATER(('e58aa8', 'd96a91', 'b85f8f', '9a5ab0')[i]), roof=True)
        if i in (1, 2):
            b.room(x, .8, k + .5, 1.9, 1.5, 1.6, WICK('e0a0b4'), wins=1, door=False); b.gable(x, .8, k + 2.1, 2.3, 2, 1, 'dark', ridge=.7)
            for s in (-.8, .8): b.tube([(x + s, .8, k - .3), (x + s, .8, k + .6)], .1, BARK())
        b.pour((x, -1.1, k - .3), (x + .1, -1.5, .2), 'p', .09)
    b.deck(0, -1.1, 3.9, 11.4, .8, 'f'); b.stair((7.4, -1.4, 0), (5.6, -1.2, 3.9), .7)
    b.jar(-.2, -1.2, 3.95, 'v', .55); b.person(.6, -1.1, 3.9, 'v', .85)
    b.lab('The colour of the ground', -1.6, -1, 2.2); b.lab('One drop of violet', -.2, -1.2, 4.3); b.lab('Living over the steam', 1.6, .1, 4.8)

@house(55, 'An eyepiece made of seven greys', 'Jory judges evenness by looking down a tube, so the house is one: seven hoops, each a shade paler and smaller, telescoping up the hill to a single small round window.', 'His niece has the wide end and the food labels. He has the narrow end.')
def h(b):
    b.cam.update(az=52, el=9)
    for i in range(7):
        R = 2.9 - i * .32; g = ['4a4650', '5f5a64', '777079', '8f8890', 'a8a0a8', 'c2bac0', 'dcd4d8'][i]
        b.hoop(0, -3.6 + i * 1.5, i * .28, R, 1.5, PLANK(g), door=i == 0, spokes=0, rim='k', front=REED(g), sleep=i in (0, 2, 4))
    b.line((-3.6, -5, 2.8), (3.3, -4.8, 2.5), 7, 'rvnogtp', .4, .3, kind='hank')
    for x, z in ((-3.6, 2.8), (3.3, 2.5)): b.bound([(x, -4.9, 0), (x, -4.9, z)], .1, 'kc', .8)
    b.slate(3.5, -4.2, 0, 4, .8, .5)
    b.lab('Seven even greys', 1.3, 1.2, 3.6); b.lab('He sights down the whole house', 0, 5.4, 4); b.lab('Skeins named for food', .5, -4.9, 1.9)

@house(56, 'A tall rack with the house in its shadow', 'They live by where light lands last. The building is nearly all A-frame drying rack, open to the Lantern, and the chalked line of its own shadow climbs the little hut wall.', 'Three hammocks under the skeins. The chalk record is the bedhead.')
def h(b):
    b.room(0, .7, 0, 3.6, 2.6, 2.6, PLANK('8f8490'))
    for x in (-3.8, -1.3, 1.3, 3.8):
        for s in (-1, 1): b.bound([(x, s * 2.7 + .4, 0), (x, .4, 8.2)], .15, 'cw', 2, BARK())
    b.tube([(-4.3, .4, 8.2), (4.3, .4, 8.2)], .18, BARK())
    for z, n in ((7.5, 7), (5.6, 9)):
        y = 2.7 * (1 - z / 8.2)
        for s in (-1, 1):
            b.tube([(-4.1, .4 + s * y, z), (4.1, .4 + s * y, z)], .08, BARK('a')); b.line((-4, .4 + s * y - .15, z), (4, .4 + s * y - .15, z), n, 'wcwswp', .55, .12, kind='hank')
    for i in range(4): b.tube([(-1.6, -.7, .6 + i * .5), (-.7 + i * .5, -.72, .8 + i * .5)], .04, C('w'), 4, False)
    b.ladder((4.6, -2.3, 0), (3.9, .2, 7.8))
    b.lab('A rack facing the Lantern', -3.8, -.4, 5.9); b.lab('The creeping shadow, chalked', -1, -.75, 1.6); b.lab('Skeins drying highest', 1, .2, 7)

@house(57, 'A plain house whose best side is underneath', 'He makes colour stay and signs where no one looks. The house is raised on a great arch so the street passes under, and the whole hidden underside is richly painted and signed.', 'Workroom in one foot of the arch, stair in the other, all four asleep over the road.')
def h(b):
    b.cam['el'] = 5
    for x in (-3.9, 3.9): b.round(x, .2, 0, 1.3, 3.7, PLANK('8f8078'), door=0 if x < 0 else None, wins=(0,) if x > 0 else (), sleep=False)
    arc = lambda yy, k=0: [(-2.7 * cos(pi * i / 10), yy, 1.2 + (2.4 + k) * sin(pi * i / 10)) for i in range(11)]
    A_, B2 = arc(-1.3), arc(1.7)
    for i in range(10): b.poly([A_[i], A_[i + 1], B2[i + 1], B2[i]], [(0, 1, 2, 3)], C('tgprbvotgp'[i]))
    for i in range(1, 10):
        for y in (-.8, .2, 1.1):
            p = arc(y, -.08)[i]; b.box(p[0], p[1], p[2], .22, .12, .05, C('w'))
    b.tube(arc(-1.35, .1), .2, BARK()); b.room(0, .2, 3.7, 8.6, 3.2, 2.3, SPLIT('9a8a88'), door=False, wins=2)
    b.gable(0, .2, 6, 9.2, 3.9, 1.4, 'dark', ridge=.6); b.vat(-5.8, -1.3, 0, 'q', .6)
    b.lab('Very plain, seen from above', 2.4, -1.4, 5.2); b.lab('The painted underside', 0, -.6, 3.4); b.lab('A signature on every board', -1.9, -.6, 2.7)

@house(58, 'A wall of paint with a house behind it', 'Seven young dyers repaint one front every night. It is a hand thick and still growing, leaning out over the street on props, with bunks tucked into the lean-to behind.', 'Seven bunks in a row. Rent is counted in vats.')
def h(b):
    b.room(0, 1.4, 0, 7.6, 2.5, 3.2, SPLIT('8a6a70'), door=False, wins=0, rot=0)
    b.shed((-4.2, -.2, 5.2), (4.2, -.2, 5.2), (4.2, 2.9, 3.3), (-4.2, 2.9, 3.3), 'dark')
    W_ = lambda u, v, o=0: (u, -.25 - .14 * v - o + .1 * sin(u * 1.3), v)
    for i in range(10):
        u = -4.5 + i * .9; b.poly([W_(u, 0), W_(u + .9, 0), W_(u + .9, 6 + sin(i * 1.7)), W_(u, 6 + sin(i * 1.7 - .6))], [(0, 1, 2, 3)], PLANK('b9a0a6'), shell=1.4)
    for k in range(150):
        u, v = b.r.uniform(-4.2, 4.2), b.r.uniform(.2, 5.4); r = b.r.uniform(.15, .6); c = 'tgpcbrvoeswi'[b.r.randrange(12)]
        pts = [W_(u + r * (1 + .25 * sin(j * .63 + k)) * sin(j * pi / 5), max(.03, v + r * (1 + .25 * sin(j * .63 + k)) * cos(j * pi / 5)), .06 + k * .002) for j in range(10)]
        b.poly(pts, [list(range(10))], C(c), shell=1.4)
    b.door(0, -.95, 0, 0)
    for x in (-3.3, 3.5): b.bound([(x, -3, 0), (x, -1.1, 4.3)], .13, 'pt', 1.1)
    for i in range(3): b.vat(-5.3 + i * 5.3, -2.8 + (i == 1) * -.8, 0, 'tpg'[i], .55)
    b.lab('A hand thick, and growing', -2, -1, 4.6); b.lab('Propped against its own weight', 3.5, -2.2, 1.8); b.lab('Seven bunks behind', 4, .8, 2.9)

@house(59, 'White cloth, pulled out until it is nearly nothing', 'They bleach away what people regret, and have done it to the house. A low pale hoop disappears under long sheets pegged far across the yard, with no colour anywhere but the ground.', 'One white bed. The rest is cloth, light and a kettle.')
def h(b):
    b.hoop(0, 1, 0, 1.9, 3.2, PLANK('e7ded2'), rim='w', front=REED('f1eadc'))
    m = CLOTH('fbf5ea'); top = (0, .6, 4.4)
    for s in (-1, 1):
        e = [(s * 6.8, -2.6, .5), (s * 6.2, 2.8, 1.3)]
        rows = [[V(top).lerp(V(e[0]).lerp(V(e[1]), i / 5), f) - V((0, 0, .9 * sin(pi * f) + .15 * sin(i * 2) * f)) for i in range(6)] for f in [j / 6 for j in range(7)]]
        b.grid(rows, m, shell=None, roof=True)
        for p in e: b.bound([(p[0], p[1], 0), p], .07, 'w', .5)
    b.bound([(0, 2.2, 0), top], .13, 'w', 1.2)
    for i in range(4): b.box(-3.6 + i * 2.4, -3.6, .05, 1.7, 1.3, .04, WOOL('w'))
    b.lab('Sheets thinning into light', -3.5, -.8, 2.2); b.lab('The house, bleached too', 0, -.7, 1.6); b.lab('Regrets, laid out', 1.2, -3.6, .1)

@house(60, 'A bare hoop dome gone to wrong-coloured garden', 'They garden on what the vats throw away. The house is an open dome of hoops with the sleeping barrel tucked inside, and blue sorrel and green muhly climbing every rib.', 'Beds in the barrel. The kitchen is wherever is ripe.')
def h(b):
    b.hoop(0, .9, 0, 1.6, 2.4, PLANK('8f9a88'), rim='e')
    R = 4.3
    for i in range(6):
        a = i * 30; p = [(R * cos(pi * j / 10) * sin(rad(a + 15)), .4 - R * cos(pi * j / 10) * cos(rad(a + 15)) * .8, R * 1.05 * sin(pi * j / 10)) for j in range(11)]
        b.tube(p, .13, BARK('a'), shell=None)
        for j in (1, 2, 3, 4, 6, 7, 8, 9):
            b.tuft(p[j], .8, ('3f5fb0', '5a78c8', '6f9152', 'a9c87a'), roof=True, n=9)
    for z, k in ((1.6, .93), (3.2, .7)): b.tube([(R * k * sin(i * pi / 10), .4 - R * k * .8 * cos(i * pi / 10), z) for i in range(21)], .06, ROPE('e'))
    for i in range(22):
        x = -5 + i * .47; b.plant(x, -3.9 - .4 * (i % 2), 0, 'bsiet'[i % 5], .7, 'bet'[i % 3])
        if i % 4 == 0: b.sheaf(x, -4.8, 0, .9, 'leaf')
    b.pot(3.8, -2.9, 0, 'b', .7); b.pour((4.6, -1.5, 1.4), (4, -2.7, .4), 'b')
    b.lab('Ribs left open for the garden', -1, -1.5, 4.1); b.lab('Blue sorrel, green muhly', -3.3, -3.9, .5); b.lab('Waste water, put to work', 4.2, -2.2, .8)
