from reg import *

@house(73, 'A loom house pinned by two needles', 'The chief mender holds the city together by force. Her loom house has two needles driven clean through the roof and crossed above it, threaded, so the building is itself being mended.', 'The crew on the loom floor. Bera upstairs, facing away from the Landing.')
def h(b):
    b.room(0, .4, 0, 5.6, 3.4, 4.6, SPLIT('8f5f72'), wins=4); b.loom(0, -1.5, 2.5, 4.6, 2.3, 'rcp', 20, .12, .45)
    b.gable(0, .4, 4.7, 6.4, 4.4, 2, 'muhly', ridge=.6)
    for s in (-1, 1):
        a, c = V((s * 4.4, -.6 - .3 * s, .1)), V((-s * 3.2, .1 - .3 * s, 10.6))
        b.tube([a, a.lerp(c, .55), c], [.03, .13, .17], C('e3dcd4'), 12, False, shell=None)
        e = a.lerp(c, .92); b.tube([e + V((0, -.16, 0)) - (c - a).normalized() * .7, e + V((0, -.16, 0)) + (c - a).normalized() * .4], .075, C('k'), 6, False)
        b.rope(e, (s * 5.4, -2, .1), 1, 'r', .07)
    b.lab('Two needles through the roof', -2.6, -.3, 9.4); b.lab('Still threaded', 4.4, -1.2, 2.6); b.lab('The mending frame', 1.2, -1.7, 4.1)

@house(74, 'A house slung over the drop', 'The only free land was the side of the island. Two loom beams reach out from the hem and the whole home hangs from them in the fold, children and all, tied on.', 'Parents by the rug, children in the outer pod, lines on every wall.')
def h(b):
    b.edge = 2.4; b.plan_z = -5.4; b.cam['el'] = 4
    for x in (-3.4, 3.4):
        b.bound([(x, 4.2, 0), (x, 3.4, 3.6)], .25, 'rc'); b.bound([(x, 5.2, .8), (x, 3.4, 3.6), (x * .8, -1, 2.9)], .2, 'rg', shell=None)
    b.room(-1.3, .2, -5.4, 3.4, 2.6, 2.6, SPLIT('a5666a')); b.gable(-1.3, .2, -2.8, 3.9, 3.2, 1.2, 'muhly', ridge=.5)
    b.nest(2.4, -.2, -6.1, 1.4, 1.3, 2.2, WICK('c98f6c'), sticks=.2); b.cone(2.4, -.2, -4.1, 1.6, 1, 'skein', knot=False)
    for x, y, z in ((-2.9, -1, -2.7), (-2.9, 1.3, -2.7), (.2, -1, -2.7), (1.6, -.8, -4), (3.3, .2, -4)):
        b.tube([(x, y, z), (max(-2.7, min(2.7, x)), -.9, 2.9)], .06, ROPE('r'), shell=None)
    b.tube([(-3.2, -1, 2.9), (3.2, -1, 2.9)], .16, BARK(), shell=None)
    b.swing(0, -1.2, 2.8, 4.5); b.person(0, -1.3, -1.8, 'p', .6)
    b.ladder((-3.2, 1.9, 0), (-3, .6, -5.3), .6)
    b.lab('Beams reach out from the hem', 2.8, -.7, 3); b.lab('The house, entirely in the air', -1.3, -1.4, -3.6); b.lab('Tied on until seven', 0, -1.3, -1.2)

@house(75, 'Stumps climbing back up the fold', 'They harvest what the droop carries down and replant whatever has root. Their house is a chain of hollow stumps in slings down the face of the rug, the lowest bare, the highest in leaf.', 'A cousin in each of three stumps. Seedlings in between.')
def h(b):
    b.edge = 2.2; b.plan_z = -2.9; b.cam['el'] = 6
    for i, (x, z, R) in enumerate(((-3.6, -8, 1.3), (0, -5.5, 1.5), (3.4, -2.9, 1.6))):
        b.round(x, .3, z, R, 2.3, BARK('8a5a46'), top=.85, door=0, wins=(55,))
        b.disc(x, .3, z + 2.25, R * .85, X('Cord6', 'c49673', .5), roof=True)
        for a in range(0, 360, 60): b.tube([(*polar(x, .3, R * .8, a), z + .2), (*polar(x, .3, R * 1.1, a + 15), z - .6), (*polar(x, .3, R * .5, a + 30), z - 1.3)], [.16, .03], ROOT(), shell=.3)
        for s in (-1, 1): b.tube([(x + s * R, .3, z + .1), (x + s * R * .9, .3, z + 2.2), (x + s * .4, 2.2, .3)], .07, ROPE('r'), shell=None)
        for k in range(i * 2 + 1):
            e = (x + .7 * sin(k * 2.2), .3, z + 3 + .35 * (k % 2) * i); b.tube([(x, .3, z + 2.2), e], .07, BARK())
            if i: b.tuft(e, .5 + .25 * i, THATCH['leaf'][1], n=18)
        if i < 2: b.stair((x + R, -.8, z + .3), (x + 3.5 - R, -.8, z + 2.6), .6)
    b.lab('The highest is in leaf', 3.4, .3, .2); b.lab('A cousin to a stump', 0, -1.2, -4.2); b.lab('Newly caught, still bare', -3.6, -1, -6.4)

@house(76, 'Four quarters sewn into one house', 'Each married in and brought their own architecture. It is a root room, half a bundle arch, a hoop and a spindle, crammed under one loom beam and sewn at every join.', 'Two people from each quarter, sleeping strictly in someone else\'s part.')
def h(b):
    b.round(-3.9, .3, 0, 1.5, 3, WICK('9c7258')); b.roots(-3.9, .3, 0, 1.5, 3, 7, 1.3, r=.11); b.leaf(-3.9, .3, 3.8, 1.9)
    b.vault([(-1.1, -1.4), (-1.1, 2)], 2.7, 3, 'gc', r=.15)
    b.hoop(1.5, .2, 0, 1.5, 2.6, rim='b')
    b.spindle(4.2, .5, 0, 1.3, 6); b.cone(4.2, .5, 5.8, 1.1, 1.3, 'muhly', knot=False)
    b.bound([(-5.7, -1.7, 0), (-5.6, -1.6, 4.9)], .2, 'rc'); b.bound([(5.8, -1.7, 0), (5.7, -1.6, 4.9)], .2, 'rc'); b.tube([(-5.8, -1.6, 4.7), (5.9, -1.6, 4.7)], .16, BARK('d'))
    for x in (-2.5, .3, 2.9):
        for i in range(6): b.tube([(x - .3, -1.55, .5 + i * .6), (x + .3, -1.55, .8 + i * .6)], .06, ROPE('r'), 5, False)
    b.line((-5.5, -1.65, 4.65), (5.6, -1.65, 4.65), 8, 'tgswcbpr', .6, .2)
    b.lab('A room from the Drip', -3.9, -1, 3.2); b.lab('One from the Rows', 4.2, -.7, 5.3); b.lab('Sewn at every join', .3, -1.6, 2.4)

@house(77, 'A hole, beautifully mended', 'He was sentenced to mend what he cut, and has not stopped. The house is one great round hole in a wall of bark, darned so finely that it is the front, with the old door left torn.', 'She sleeps behind the darn, he beside the next hole.')
def h(b):
    c = (0, 3.3); R = 2.1; o = [(3.9 * sin(a) * (1 + .09 * sin(a * 5)), max(0, c[1] + 3.2 * cos(a) * (1 + .1 * sin(a * 7)))) for a in [i * 2 * pi / 32 for i in range(32)]]
    inn = [(R * sin(i * 2 * pi / 32), c[1] + R * cos(i * 2 * pi / 32)) for i in range(32)]
    b.grid([[(u, -1.3, v) for u, v in inn], [(u + .15 * sin(i), -1.3 + .1 * sin(i), v) for i, (u, v) in enumerate(o)]], BARK('a5666a'), True, shell=.4)
    b.tube([(u, -1.4, v) for u, v in inn + inn[:1]], .17, ROPE('r'), shell=.4)
    b.darn(0, -1.4, c[1], 4.1, ('e0ad4c', 'f1eadc'))
    for i in range(17):
        u = -1.9 + i * .24; k = math.sqrt(max(.05, R * R - u * u)); b.tube([(u, -1.38, c[1] - k), (u, -1.38, c[1] + k)], .05, WOOL('e0ad4c'), 4, False, shell=.4)
    b.room(0, .7, 0, 5.4, 3, 4.6, REED('b98a70'), door=False, wins=0)
    b.door(3.1, -1.35, 0, 0, 1.1, 2); b.gable(0, .9, 5.8, 6, 3.6, 1.9, 'muhly', ridge=.5)
    b.tube([(-4.6, -2.4, 0), (-4, -2, 2.6)], [.03, .12], X('Cord3', 'd9d0c4', .7))
    b.lab('The darn is the front', -.5, -1.5, 4.3); b.lab('The next hole', 3.1, -1.5, 1.5); b.lab('His needle', -4.2, -2.1, 1.9)

@house(78, 'A prow built to be lifted', 'They test the wind at the last yard of island, so the house is shaped to it: two swept sail roofs meeting in a raised beak over the drop, with six kites flown from the point.', 'Six bunks in the keel. The launching deck is the front room.')
def h(b):
    b.edge = -2.6
    b.room(0, 1, 0, 3.4, 3.4, 2.4, SPLIT('a5666a'), wins=2)
    tip = V((0, -4.4, 6.3)); back = V((0, 3.2, 3.6))
    for s in (-1, 1):
        rows = [[tip.lerp(back, i / 6).lerp(V((s * (2 + 3 * sin(pi * (i + .5) / 8)), -3 + i * 1.1, 2.2 + .5 * sin(i))), f) - V((0, 0, .6 * sin(pi * f))) for i in range(7)] for f in [j / 5 for j in range(6)]]
        b.grid(rows, CLOTH('t' if s < 0 else '4aa5a0'), shell=None, roof=True); b.tube(rows[-1], .11, BARK(), roof=True)
        b.tube([rows[-1][5], (s * 3.5, 2.5, 0)], .12, BARK())
    b.tube([tip, (0, 0, 5), back], .18, BARK(), shell=None); b.tube([(0, -1.2, 0), tip], .2, BARK())
    b.deck(0, -2.4, .25, 3.2, 1.8, 'f')
    for i in range(6): b.kite(-5 + i * 2, -4.6 - .2 * (i % 2), 7.6 + 1.3 * sin(i * 2), tip, 'tgprbw'[i], .9)
    b.lab('A roof with lift', -3, -.5, 3.4); b.lab('Six eyes on whoever is below', 3, -4.6, 8.6); b.lab('The launching beak', *tip)

@house(79, 'Seven loops of chain stitch', 'Children of the lost learn chain stitch first, because each loop holds the one before. The house is seven round rooms linked through one another in a rising line, and none can be taken out.', 'Two women in the first and last loops, children in all those held between.')
def h(b):
    for i in range(7):
        x = -5.7 + i * 1.9; z = .2 + 1.5 * sin(pi * i / 6)
        b.round(x, .5 * cos(i * pi), z, .95, 2, WICK(('e58aa8', 'c98f6c', 'a5666a', 'd9b891')[i % 4]), bulge=.15, top=.8, door=0 if i in (0, 3, 6) else None, wins=() if i in (0, 3, 6) else (0,))
        b.cone(x, .5 * cos(i * pi), z + 2, 1.05, .7, 'muhly', knot=False, dens=9)
        y = -1.5; zc = z + 1.1
        b.tube([(x + 1.5 * cos(g) + .15, y - .2 * sin(g), zc + 1.5 * sin(g) * .85) for g in [j * pi / 10 for j in range(21)]], .11, ROPE('e7d2ad'), 7, shell=None)
        if z > .5: b.tube([(x, .4, 0), (x, .4, z + .2)], .2, BARK())
    b.box(0, -2.6, .4, 2.4, .4, .07, PLANK())
    for i in range(4): b.toy(-.8 + i * .55, -2.6, .47, 'pctg'[i])
    b.lab('Each loop holds the last', -3.8, -1.5, 3.4); b.lab('No room can be removed', 1.9, -.6, 3.5); b.lab('Toys by the middle door', .3, -2.6, .8)

@house(80, 'A looper caterpillar on the hem', 'She measures the rim a hand at a time, the way a looper does, and the house has the same gait: five segments arched up in the middle over the marker posts, feet only at the ends.', 'Her desk is in the hump, with the proof in it.')
def h(b):
    b.edge = -3.2
    for i in range(7):
        f = i / 6; x = -4.4 * cos(pi * f); z = 4 * sin(pi * f); R = 1.22 - .12 * abs(i - 3) / 3
        b.ball(x, .4, z + R * .9, R, WICK(('b9a070', '9a8a5a', 'c9b080')[i % 3]), n=14, shell=.4)
        b.tube([(x + R * .9 * sin(g * pi / 8), .4 - R * .9 * cos(g * pi / 8), z + R * .9 + .55) for g in range(17)], .07, ROPE('r'), shell=.4)
        if i in (0, 6): b.door(x, .4 - R, z, 0, .8, 1.6)
        else: b.win(x, .37 - R, z + R * .9, 0, .28)
        if i in (0, 2, 3, 4, 6): b.disc(x, .4, z + .35, R * .7, PLANK()); b.rooms.append((x, .4, z + .38, R * .7, R * .7))
    for s in (-1, 1): b.tube([(4.9 * s, .3, 1.8), (5.8 * s, -.2, 3), (5.9 * s, -.5, 3.4)], [.09, .03], BARK())
    for i in range(7): b.bound([(-2.4 + i * .8, -2.4 + i * .2, 0), (-2.4 + i * .8, -2.4 + i * .2, 1.1)], .08, 'rw', .5)
    b.lab('It measures by arching', 0, -.6, 5.4); b.lab('A hand further in each year', .8, -1.6, 1); b.lab('Feet only at the ends', -4.4, -.8, 1.3)

@house(81, 'A perfect barn round nothing', 'Their forebears were promised goats. The house is a horned barn built in a square round an immaculate empty pen, every window looking onto the animal that is not there.', 'Family in two sides. The other two are stalls, swept daily.')
def h(b):
    b.cam.update(el=19)
    b.room(0, 2.9, 0, 8.4, 2, 2.8, SPLIT('a5666a'), wins=2); b.gable(0, 2.9, 2.8, 8.9, 2.8, 1.5, 'muhly')
    for s in (-1, 1):
        b.room(s * 3.3, .1, 0, 1.9, 3.5, 2.1, SPLIT('8f5f72'), door=False, wins=1); b.gable(s * 3.3, .1, 2.1, 3.8, 2.5, 1, 'muhly', axis='y')
        b.tube([(s * 1.1, 2.9, 4.2), (s * 2.3, 2.8, 5.2), (s * 2.4, 2.5, 6.4), (s * 1.8, 2.3, 6.9)], [.3, .2, .05], X('Cord3', 'e7d2ad', .7))
        b.rail([(s * 2, 1.6, 0), (s * 2, 0, 0), (s * 2, -2.2, 0), (s * .65, -2.2, 0)], 1.1)
    b.disc(0, -.2, .03, 1.7, REED('d9c0a0')); b.bound([(1, -2.3, 0), (1, -2.3, 1.7)], .09, 'g', 1); b.bell(1, -2.4, 1.8, 'g', .4)
    b.lab('Horns, hopefully', 2.2, 2.6, 5.6); b.lab('The immaculate pen', 0, -.3, .2); b.lab('A bell for the goat', 1, -2.4, 1.6)

@house(82, 'One thin house at the end of a plank', 'They are the furthest house from the Lantern and have made a long shadow their whole architecture: a single narrow room out on a cantilever, under a post three times its height with the lamp behind it.', 'Two bunks, one over the other, both facing off the world.')
def h(b):
    b.edge = .9; b.cam.update(az=40, el=8)
    b.box(0, -1.2, -.1, 2.2, 8, .16, PLANK())
    for s in (-.9, .9): b.tube([(s, -4.2, 0), (s, 1.2, -3.4)], .14, BARK())
    b.room(0, -3.6, .08, 1.7, 2, 3.5, SPLIT('8f5f72'), wins=1, step=1.75); b.shed((-1.1, -2.4, 4.4), (1.1, -2.4, 4.4), (1.1, -5, 3.6), (-1.1, -5, 3.6), 'muhly')
    b.bound([(0, 2.3, 0), (0, 2.3, 9.6)], .22, 'rc'); b.tube([(0, 2.3, 9.4), (0, 3.2, 9.8)], .1, BARK()); b.lamp(0, 3.2, 9.2, r=.4)
    b.rope((0, 2.3, 8.6), (0, -4.4, 3.9), .1)
    b.person(-.4, .2, .08, 'g')
    b.lab('Lamp behind, shadow ahead', 0, 2.9, 9.2); b.lab('The last room in Thrum', 0, -4.6, 2.6); b.lab('Nothing under it', -.8, -3.4, -.6)

@house(83, 'A bench roofed in a line of song', 'Ten menders sing to keep time. Ten posts stand at the heights of the first ten notes of their verse, and the roof rises and falls along them over one bench and one endless net.', 'Ten curtained cots along the back wall, in singing order.')
def h(b):
    zs = [3, 3.8, 4.6, 4, 5.5, 5, 3.6, 4.2, 6, 3.2]; xs = [-6.3 + i * 1.4 for i in range(10)]
    for i, (x, z) in enumerate(zip(xs, zs)):
        b.bound([(x, -1.6, 0), (x, -1.6, z)], .12, 'rc', 1.2); b.ball(x, -1.6, z + .22, .22, C('k'), n=8)
        if i < 9:
            b.shed((x, 1.8, z + .5), (xs[i + 1], 1.8, zs[i + 1] + .5), (xs[i + 1], -1.5, zs[i + 1] - .1), (x, -1.5, z - .1), 'muhly', 10)
            b.box(x + .7, 1.6, 0, 1.38, .25, min(z, zs[i + 1]), SPLIT(('a5666a', '8f5f72', 'b98a70')[i % 3]))
        b.rooms.append((x, .9, .05, .85, .62)) if i % 3 == 1 else None
    b.box(0, -.9, .5, 12.4, .5, .1, PLANK())
    b.netting((-5.9, -2, 1.5), (5.9, -2, 1.5), (5.9, -2.9, .1), (-5.9, -2.9, .1), 'c', 18, 4, .15)
    b.lab('Roof pitched like the tune', 3.6, -1, 5); b.lab('A post for each note', 4.9, -1.6, 5.8); b.lab('One net, ten menders', -2, -2.5, .8)

@house(84, 'A house that is a sundial', 'With a sun that never moves there was only shadow to study. The house is the pointer, a great leaning wedge with a stair up its edge, standing on a ringed dial that now disagrees with it.', 'All three live in the thick end. The observatory is the tip.')
def h(b):
    b.cam.update(el=17, az=30)
    for i, (r, c) in enumerate(((5.6, 'c3a070'), (4.6, '8f5f72'), (3.6, 'd9b891'), (2.6, '8f5f72'))): b.disc(0, 0, .03 + i * .03, r, REED(c))
    for i in range(16): b.box(*polar(0, 0, 5.1, i * 22.5), .16, .12, .6, .06, C('k'), i * 22.5)
    A_, B2, C2 = (-3.2, 0, .1), (2.2, 0, .1), (2.2, 0, 7.4); F = lambda p, y: (p[0], y, p[2])
    b.poly([F(A_, -1), F(B2, -1), F(C2, -.5)], [(0, 1, 2)], SPLIT('a5666a'), shell=.2); b.poly([F(A_, 1), F(B2, 1), F(C2, .5)], [(0, 1, 2)], SPLIT('a5666a'))
    b.poly([F(B2, -1), F(B2, 1), F(C2, .5), F(C2, -.5)], [(0, 1, 2, 3)], REED('8f5f72'), shell=.2)
    for p, q in ((A_, C2), (B2, C2), (A_, B2)): b.tube([F(p, -1), F(q, -.5 if q is C2 else -1)], .13, BARK(), 7, False, shell=.2)
    b.stair((-3.6, 0, .1), (2.2, 0, 7.5), .8)
    b.door(1, -1.02, .1, 0); b.win(1.3, -.8, 3.9, 0); b.floors(1, 0, .1, 1.2, .9, 5.4, 2.4)
    b.deck(2.6, 0, 7.6, 1.4, 1.4, 'frb'); b.scope(2.6, 0, 7.6)
    b.lab('The house casts the hour', -.9, -.9, 3.3); b.lab('Rings that stopped being true', -4, -2.4, .2); b.lab('Nothing to observe', 2.8, -.3, 9.2)
