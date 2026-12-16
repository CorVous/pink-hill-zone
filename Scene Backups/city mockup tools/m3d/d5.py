from reg import *
CREAM = ('f1eadc', 'd9c8c0', 'e58aa8')
circle = lambda x, y, z, r, n=20: [(*polar(x, y, r, i * 360 / n), z) for i in range(n + 1)]

@house(61, 'A drop spindle as tall as the weather', 'The head spinner lives in the tool itself, stood on its tip: a shaft through everything, one huge whorl for a gallery where she reads the twist, and a hook at the very top.', 'Madam Ree above the whorl, her household below it, and the granddaughter\'s wheel outside.')
def h(b):
    b.spindle(0, 0, 0, 2.3, 6.3, CREAM, top=.6)
    b.rev(0, 0, 6.2, [(1.2, 0), (3.6, .15), (3.7, .4), (1.2, .5)], PLANK('7c4a33'), shell=0, roof=True)
    b.rail([(p[0], p[1], p[2]) for p in circle(0, 0, 6.65, 3.5, 14)])
    b.spindle(0, 0, 6.7, 1.5, 4.3, ('f1eadc', 'e0ad4c'), whorl=False, door=0, wins=(45,))
    b.cone(0, 0, 10.8, 1.2, 1.3, 'muhly'); b.tube([(0, 0, 12), (0, 0, 13.3), (.5, 0, 13.7), (.9, 0, 13.2)], .12, BARK())
    b.spiral(0, 0, 0, 2.7, 6.3, .8, 60, .7); b.spinner(-3.6, -2, 0, 'r')
    b.lab('A whorl for a gallery', -3.1, -1.4, 6.6); b.lab('Where she reads the twist', 0, -1.3, 9.3); b.lab('The wheel left out', -3.6, -2, 1.3)

@house(62, 'A white spindle leaning toward the Ropewalks', 'Wen is learning cord. The tower is perfectly proper white yarn except that it leans, very slightly, in Tam\'s direction, and one secret gold cord has started winding up the back and over the top.', 'Parents below, Wen at the top, window facing no. 18.')
def h(b):
    w = ('f1eadc', 'fbf7ef', 'd9c8c0')
    at = b.round(0, 0, 0, 1.9, 3.4, X('Cord7', 'f1eadc', .6), top=.85, ox=-.5)
    b.round(-.5, 0, 3.4, 1.7, 2.9, X('Cord7', 'd9c8c0', .6), top=.8, ox=-.7, door=None, wins=(-30, 50))
    b.round(-1.2, 0, 6.3, 1.4, 2.2, X('Cord7', 'fbf7ef', .6), top=.7, ox=-.7, door=None, wins=(-65,))
    b.cone(-1.9, 0, 8.4, 1.3, 1.5, 'muhly', ox=-.6)
    p = []
    for i in range(49):
        f = i / 48; p.append((*polar(-2.1 * f, 0, 2.15 - .9 * f, 95 + 620 * f), .1 + 8.6 * f))
    b.tube(p + [(-3.4, -.2, 9.2), (-4.6, -.4, 7.6)], .14, ROPE('d6a032'), shell=None); b.coil(2.6, -1.8, 0, 'g')
    for i in range(6): b.ball(1.9 + i * .35, -2.8 + .2 * (i % 2), .2, .2, WOOL('w'), n=8)
    b.lab('A lean toward no. 18', -2.4, 0, 9.8); b.lab('One secret gold cord', *p[14]); b.lab('The practice coil', 2.6, -1.8, .7)

@house(63, 'A burr caught on a stalk', 'They comb out whatever the cloud catches, and their house looks like one of the things they find: a round seed case covered in hooks, stuck up on a stalk, with fluff snagged all over it.', 'Five hammocks round the core and the drawer of found things in the middle.')
def h(b):
    c = V((0, .2, 5.4)); R = 2.5
    b.tube([(.5, .6, 0), (-.2, .3, 1.8), (0, .2, 3.1)], [.7, .4, .5], ROOT('8a7a50'))
    b.ball(*c, R, SPLIT('a98a60'), n=24, shell=.2)
    b.floors(0, .2, 3.8, 2, 2, 2.4)
    for i in range(95):
        a = i * 2.39996; z = 1 - 2 * (i + .5) / 95; r = math.sqrt(1 - z * z); d = V((r * sin(a), -r * cos(a), z))
        if d.y < -.55 and abs(d.x) < .42 and -.7 < z < .35: continue
        p = c + d * R; e = p + d * .9
        b.tube([p, e, e + d * .1 - V((0, 0, .25))], [.07, .03], BARK('c49673'), 5, shell=.2)
        if i % 9 == 0: b.ball(*e, .22, WOOL('w'), n=7, shell=.2)
    b.door(0, -2.3, 4, 0); b.win(-1.6, -1.65, 5.7, -42); b.win(1.6, -1.65, 5.7, 42)
    b.stair((2.8, -2.6, 0), (.2, -2.6, 4), .8)
    b.box(-3, -2, 0, 1.3, .5, 1.1, PLANK())
    for i in range(8): b.ball(-3.45 + (i % 4) * .3, -2.3, .35 + (i // 4) * .45, .1, C('gtpr'[i % 4]), n=6)
    b.lab('Hooks that catch the drift', -2, -1, 7.3); b.lab('A room inside the seed', 0, -2.4, 5); b.lab('Drawer of found things', -3, -2.3, .9)

@house(64, 'Two great wheels with a reader between', 'They spin by sound. Each blind spinner lives inside the drum of a wheel twice a person\'s height, turned to face the other, and the reader sits raised in the middle where both can hear.', 'A bed in each hub and the library in the perch.')
def h(b):
    for x in (-3.6, 3.6):
        b.hoop(x, .5, .6, 2, 2.2, PLANK('a08a88'), front=REED('e7d8c8'), rim='w', spokes=0)
        b.wheel(x, -.85, 2.5, 2.8, 'n', spokes=14, rim=.16)
        for u in (-1.5, 1.5): b.tube([(x + u, -.2, 0), (x + u * .6, .3, 1.4)], .18, BARK())
    b.round(0, .8, 2.7, 1.25, 2, WICK('c98f6c'), door=0, wins=()); b.cone(0, .8, 4.7, 1.6, 1.2, 'muhly')
    for a in (-60, 60, 180): b.tube([(*polar(0, .8, 1.8, a), 0), (*polar(0, .8, .9, a), 2.8)], .14, BARK())
    b.rope((-3.6, -.9, 5.3), (3.6, -.9, 5.3), .9, 'w', .07); b.stool(0, -1.6, 0, 'b'); b.ladder((.9, -1.4, 0), (.6, -.4, 2.7), .5)
    b.lab('A spinner in each wheel', -3.6, -1, 4.4); b.lab('The reader\'s perch', 0, -.3, 4.2); b.lab('One band keeps their time', 1.8, -.9, 4.7)

@house(65, 'Seven floors, each added out of love', 'She said it was cramped, so he built up. And again. It is one room wide and seven high, no two floors quite above each other, and she cannot climb any of it.', 'His mother is on the seventh floor because it has the view. The sling is on every landing.')
def h(b):
    cols = ('a98a6a', 'c9a078', 'b58f88', 'd9b891', '9a8a88', 'c98f6c', 'e0c4a0')
    for i in range(7):
        x = .33 * sin(i * 2.1); z = i * 2.05; w = 2.3 - i * .12
        b.room(x, 0, z, w, 2, 2, (SPLIT, REED, WICK)[i % 3](cols[i]), door=i == 0, wins=1 if i else 0, rot=4 * sin(i * 1.4))
        if i in (2, 4): b.shed((x + w / 2, .9, z + 2.2), (x + w / 2, -.9, z + 2.2), (x + w / 2 + .8, -.9, z + 1.6), (x + w / 2 + .8, .9, z + 1.6), 'muhly')
    b.gable(.1, 0, 14.35, 2.2, 2.6, 1.5, 'muhly', axis='y', skew=.2)
    b.tube([(.6, -.5, 14.6), (2.2, -1, 15.2)], .08, BARK()); b.swing(2.2, -1, 15.1, 11.5, 'p')
    b.ladder((-2.2, -1, 0), (-1.2, -.6, 4.1), .5)
    b.lab('The seventh kindness', 0, -.9, 13.2); b.lab('No floor quite over the last', -.7, -1, 7.4); b.lab('Her lift: him', 2.2, -1, 3.8)

@house(66, 'Twelve thin towers round one pot', 'Living alone, together: a ring of twelve pencil towers one person wide, touching nowhere, each with one lamp. The only shared thing is the fire in the middle.', 'A bed to a tower. The pot has no walls, so nobody has to be invited in.')
def h(b):
    b.cam['el'] = 18
    for i in range(12):
        a = 15 + i * 30; x, y = polar(0, 0, 4.6, a, .8); k = 3.2 + (i * 1.9) % 3.3
        if abs((a + 180) % 360 - 180) < 40: k *= .65
        b.round(x, y, 0, .72, k, X('Cord7', ('f1eadc', 'e0c0c8', 'cdd8dc', 'e3d0a8')[i % 4], .7), top=.8, door=a + 180 if i % 3 else a, wins=(a,), wz=.8, step=9, n=14)
        b.cone(x, y, k, .8, 1, 'muhly', dens=10, knot=False); b.lamp(*polar(x, y, .85, a + 25), k - .3, r=.13)
    b.disc(0, 0, .04, 1.7, REED('a87a5a')); b.pot(0, 0, .1, 'k', 1.5)
    for i in range(3): b.tube([(*polar(0, 0, 1.2, i * 120), 0), (0, 0, 2.6)], .07, BARK())
    b.lab('A tower each', -3.5, 1.5, 5.2); b.lab('A lamp each', 4.2, 1, 4.1); b.lab('One pot', 0, 0, 1)

@house(67, 'A creel of bobbins on two pegs', 'The archive keeps a length of every batch, so it is built like the rack yarn is fed from: windowless grey bobbins threaded on two leaning pegs, one full to the top and one waiting, with the strange skein lit in a case.', 'The archivist and helpers share the only bobbin with a door. The others are full.')
def h(b):
    for x, n, lean in ((-2.6, 4, -.25), (2.2, 2, .25)):
        b.tube([(x, .2, 0), (x + lean * 5.5, .2, 11.4)], [.3, .16], BARK())
        for j in range(n):
            z = .15 + j * 2.65; cx = x + lean * z / 2; R = (1.75, 1.45, 1.6, 1.3)[j]
            for e in (0, 2.2): b.rev(cx, .2, z + e, [(R * .5, 0), (R * 1.22, .02), (R * 1.22, .3), (R * .5, .32)], PLANK('6b4658'), shell=.2)
            if x > 0 and j == 0: b.round(cx, .2, z + .3, R, 1.9, X('Cord7', '77727c', .7), wins=(), step=2)
            else: b.rev(cx, .2, z + .3, [(R * .9, 0), (R, .9), (R * .9, 1.9)], X('Cord7', ('8f8a90', 'a8a2a6', '77727c', 'c2bac0')[j], .7), shell=.2)
        b.tube([(x + lean * 5, .1, 10.6), (x + lean * 8, -1, 9), (.4, -1.6, 2.6)], .04, C('a8a2a6'), shell=None)
    b.tube([(-5.2, .2, .05), (5, .2, .05)], .22, BARK())
    b.box(5.3, -2, 0, 1.2, .8, 1, PLANK())
    for x in (4.7, 5.9): b.tube([(x, -2.4, 1), (x, -2.4, 2.1)], .04, BARK('g'))
    b.box(5.3, -2, 2.1, 1.3, .9, .07, C('g')); b.box(5.3, -1.65, 1.1, 1, .03, .9, GLOW)
    b.tube(circle(5.3, -2, 1.4, .3, 10), .13, WOOL('a8a2a6'))
    b.lab('Every batch ever landed', -3.6, -1.3, 7.2); b.lab('The one bobbin not full', 2.3, -1.6, 1.8); b.lab('The grey skein, lit', 5.3, -2, 1.6)

@house(68, 'A house hung under a bridge', 'They keep the bridge and belong to neither end, so the house touches neither tower. It dangles from the middle of the span, where both sides can lower dinner onto it.', 'Five in one long room in the air. The kitchen is two baskets on two ropes.')
def h(b):
    for x, c in ((-5.8, ('f1eadc', 'e58aa8')), (5.8, ('f1eadc', '8fb8d2'))):
        b.spindle(x, .5, 0, 1.5, 8.2, c, top=.6); b.cone(x, .5, 8.2, 1.4, 1.5, 'muhly')
    span = [(-4.8, 0, 7.6), (0, 0, 6.9), (4.8, 0, 7.6)]
    b.tube(span, .16, ROPE(), shell=None); b.tube([(-4.8, .9, 7.6), (0, .9, 6.9), (4.8, .9, 7.6)], .16, ROPE(), shell=None)
    for i in range(16): u = -4.6 + i * .61; b.box(u, .45, 6.88 + .65 * (u / 4.8) ** 2, .4, 1, .07, PLANK())
    b.room(0, .4, 3.3, 3.6, 2.3, 2.2, WICK('c96a5a'), wins=2); b.gable(0, .4, 5.5, 4.1, 2.8, .9, 'skein', ridge=.6)
    for x in (-1.8, 1.8):
        for y in (-.7, 1.5): b.tube([(x, y, 5.4), (x * .7, .45, 7)], .06, ROPE())
        b.rope((x * 2.1, -.3, 7.2), (x * 1.9, -.8, 3.9), .1); b.basket(x * 1.9, -.8, 3.3, 'g', 'r', .6)
    b.deck(0, -1.2, 3.3, 3.6, .9, 'flr')
    b.lab('Belonging to neither tower', 0, -1, 5); b.lab('Dinner from both ends', 3.4, -.8, 3.8); b.lab('The bridge they keep', -2.5, 0, 7.3)

@house(69, 'A pile of mattresses with a funnel for drift', 'They own whatever fluff falls and have never bought a thing, so the house is a cage of bark ribs stuffed fat with sacks of it, under an upturned funnel that catches tomorrow\'s.', 'They sleep in the stuffing, between the ribs.')
def h(b):
    for j, (r, n) in enumerate(((2.9, 11), (2.6, 10), (2.1, 8))):
        for i in range(n):
            a = i * 360 / n + j * 15; f = (a + 180) % 360 - 180
            if j < 2 and abs(f) < 20: continue
            b.ball(*polar(0, .3, r, a), .75 + j * 1.25, .95, WOOL(('f1eadc', 'e8d0d8', 'd9c8c0')[(i + j) % 3]), .8, n=14, shell=.3)
    for i in range(9):
        a = 20 + i * 40; b.tube([(*polar(0, .3, 3.9, a), 0), (*polar(0, .3, 3.75, a), 1.6), (*polar(0, .3, 2.7, a), 3.4), (*polar(0, .3, .8, a), 4.1)], .16, BARK(), shell=.3)
    b.rev(0, .3, 0, [(2.4, 0), (2.1, 2.5), (1.7, 3.7)], WICK(), shell=.3); b.floors(0, .3, 0, 2, 2, 2.5)
    b.door(0, -2.9, .05, 0, 1.2, 2)
    b.rev(0, .3, 3.9, [(.6, 0), (1.2, 1.2), (3.4, 2.5), (3.5, 2.6)], REED('c3a070'), shell=.3, roof=True)
    for i in range(30):
        k = b.r.random() ** .5 * 3; a = b.r.uniform(0, 360); b.ball(*polar(0, .3, k, a), 4.9 + .5 * k + b.r.uniform(0, .5), .22, WOOL('w'), n=6, roof=True)
    for i in range(6): x = -5.3 + i * .35; b.tube([(x, -2.2, .4), (x + .2, -1.8, 2)], .05, BARK('a')); b.sheaf(x, -2.2, 0, .5, 'gold', 8)
    b.sack(3.9, -2.2, 0); b.sack(4.8, -1.9, 0, 'p', 1.2)
    b.lab('A funnel for tomorrow', 2.6, -.5, 6.3); b.lab('Walls you can fall into', -2, -1.8, 2.2); b.lab('Six brooms', -4.7, -2, 1.5)

@house(70, 'A tower that is mostly machine', 'He built a wheel that fog can turn. The house has bent to carry it, crooked as an elbow with a huge vane sail at the top, and an unexplained line of grey yarn runs out of the back.', 'She sleeps at the bottom, as far from the bearings as possible.')
def h(b):
    b.round(0, .4, 0, 2, 3.4, X('Cord7', 'b9a08c', .6), top=.75, ox=.5)
    b.round(.5, .4, 3.4, 1.5, 3, X('Cord7', '8f8a90', .6), top=.7, ox=-.6, door=None, wins=(40,))
    b.cone(-.1, .4, 6.4, 1.3, 1.3, 'dark', ox=-.7)
    c = V((-.3, -1.6, 6.2)); b.tube([(-.1, .4, 6.1), c], .2, BARK()); b.wheel(*c, .5, 'k', spokes=6)
    for i in range(7):
        a = i * 2 * pi / 7; d = V((sin(a), 0, cos(a))); p = V((cos(a), 0, -sin(a)))
        b.tube([c, c + d * 3.5], .07, BARK('a'), 5, False)
        b.poly([c + d * .8, c + d * 3.4, c + d * 3.2 + p * 1.2 + V((0, .3, 0)), c + d * .9 + p * .3], [(0, 1, 2, 3)], CLOTH(('e7d2ad', 'c9b0b8')[i % 2]))
    b.tube([(-.2, .9, 5.8), (3.3, .6, 4), (4.2, -.5, 1.4)], .05, C('a8a2a6')); b.vat(4.2, -.7, 0, 'a8a2a6', .6)
    b.tube([(-.9, .2, 3), (-3, 1, 0)], .18, BARK())
    b.lab('Turned by fog, backwards', 1.9, -1.6, 7.6); b.lab('The house bent to carry it', -.5, -.8, 4.2); b.lab('Grey yarn comes out', 4.1, -.5, 1.8)

@house(71, 'The street\'s own lantern', 'Night spinners are the quarter\'s light. The tower is an open cage of posts round a narrow core, wound top to bottom in a double spiral of their working bulbs, with the spinning room lit right through at the top.', 'They sleep by day in the dark foot and work in the glass-bright head.')
def h(b):
    b.round(0, 0, 0, 1.5, 6.8, X('Cord7', '4a4f86', .6), top=.8, wins=())
    b.rev(0, 0, 6.8, [(1.2, 0), (1.8, .3), (1.8, 2.1), (1.3, 2.4)], ('e', 'f0a95c', 1.1), n=16, shell=0, roof=True)
    for i in range(9):
        a = i * 40
        b.tube([(*polar(0, 0, 2.6, a), 0), (*polar(0, 0, 1.9, a + 8), 4), (*polar(0, 0, 1.9, a), 7.2), (*polar(0, 0, 1.5, a), 9.2)], .09, BARK(), shell=0)
    for i in range(12): b.tube([(*polar(0, 0, 1.85, i * 30), 7.1), (*polar(0, 0, 1.85, i * 30), 8.9)], .07, BARK(), shell=0)
    for z in (7.1, 8, 8.9): b.tube(circle(0, 0, z, 1.85, 16), .06, BARK(), shell=0)
    b.cone(0, 0, 9, 2.2, 1.8, 'muhly')
    for s in (0, 180):
        p = [(*polar(0, 0, 2.5 - .5 * i / 28, s + i * 19), .6 + i * .22) for i in range(29)]
        b.tube(p, .04, ROPE('d'), shell=0)
        for q in p[::2]: b.lamp(q[0], q[1], q[2] - .2, r=.13)
    b.spinner(3, -1.4, 0)
    b.lab('The room that lights the row', .4, -1.8, 8); b.lab('Two spirals of bulbs', -1.9, -1.2, 3.6); b.lab('Work by your own light', 3, -1.4, 1.2)

@house(72, 'A perfectly straight tower round a thread', 'Builders who prove things vertical: the house is four-sided, exact and tapering, split up the middle so that the plumb thread can hang through all three floors to within a finger of the ground.', 'Four in each half, and nobody may touch the thread.')
def h(b):
    for s in (-1, 1):
        for j in range(3):
            w = 2.4 - j * .45; x = s * (.55 + w / 2)
            b.room(x, 0, j * 3, w, 2.8 - j * .4, 2.95, REED(('e7d8c8', 'd9c0b4', 'f1eadc')[j]), door=j == 0, wins=1 if j else 0)
        b.tube([(s * 3.3, -1.7, 0), (s * .75, -.2, 10.6)], .14, BARK()); b.tube([(s * 3.3, 1.7, 0), (s * .75, .2, 10.6)], .14, BARK())
    b.tube([(-1.5, 0, 10.2), (1.5, 0, 10.2)], .16, BARK()); b.gable(0, 0, 10.3, 3.2, 2, 1.8, 'muhly', ridge=.2)
    b.tube([(0, -.9, 10.2), (0, -.9, .55)], .03, C('r'), 4, False); b.ball(0, -.9, .38, .26, C('g'), .35)
    b.tube([(0, -.2, 10.2), (0, -.9, 10.2)], .08, BARK()); b.ladder((3.9, -1.6, 0), (2.3, -.9, 6), .5)
    b.lab('A thread through the whole house', 0, -.9, 7.4); b.lab('Exactly the same both sides', -1.4, -1.1, 5); b.lab('The plumb is now a button', 0, -.9, .4)
