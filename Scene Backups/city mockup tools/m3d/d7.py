from reg import *

@house(85, 'A derrick with an unbuilt house on its hook', 'Odo wants new ground. The captain\'s nest sits in the legs of the biggest hoist on the island, and what hangs from its arm, out over nothing, is the bare frame of the first house: his sister\'s.', 'Crews in the nest. Odo under the drawing.')
def h(b):
    b.edge = -2.2
    for x, y in ((-5, 2.6), (.6, 2.6), (-2.2, -1.5)): b.bound([(x, y, 0), (-2.2, .8, 8.6)], .24, 'bc', 2.2, BARK())
    b.nest(-2.2, 1, 1.9, 2.4, 1.8, 3.2, sticks=1); b.cone(-2.2, 1, 4.6, 2.3, 1.5, 'fir', sy=.8)
    b.tube([(-4.6, 1.6, 7.4), (-2.2, .8, 8.5), (4.6, -3.4, 10.4)], .22, BARK(), shell=None); b.ball(-4.6, 1.6, 6.9, .6, ROOT())
    tip = V((4.5, -3.3, 10.2)); b.tube([tip, (4.5, -3.3, 6.6)], .06, ROPE())
    p = [V((4.5 + a * 1.4, -3.3 + c * 1.1, 2.8)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; up = V((0, 0, 2.2)); r = [V((4.5 - 1.4, -3.3, 6.1)), V((4.5 + 1.4, -3.3, 6.1))]
    for i in range(4):
        q = p[(i + 1) % 4]; e = r[0 if i in (0, 3) else 1]
        for a, c in ((p[i], p[i] + up), (p[i], q), (p[i] + up, q + up), (p[i] + up, e), (e, (4.5, -3.3, 6.8))): b.tube([a, c], .07, BARK('e7d2ad'), 5, False)
    b.tube(r, .07, BARK('e7d2ad')); b.stair((-4.4, -2, 0), (-2.6, -1.1, 2.2), .8)
    b.tube([(-.4, -1.3, 2.4), (-.4, -1.3, 3.6)], .18, CLOTH('w'))
    b.lab('The biggest hoist', -2.2, .8, 8.5); b.lab('Her house, drawn in timber', 4.5, -4.4, 4.4); b.lab('The rolled plan', -.4, -1.4, 3.2)

@house(86, 'Three rooms all leaning back on one rope', 'They walk leaning away from a weight, and build the same. Three stilt rooms tip back one behind another, oldest steepest, held up by the haul rope they pretend to be pulling.', 'A generation to a room, all sleeping downhill.')
def h(b):
    b.cam.update(az=8)
    post = (5.8, 0, 4.4); b.bound([(5.4, 0, 0), post], .3, 'cb')
    for i, (x, k) in enumerate(((-4.2, 1.7), (-1.1, 1.2), (1.9, .8))):
        z = 1.6 + i * .35
        for s in (-.7, .7):
            for y in (-.7, .9): b.tube([(x + s + k, y * 1.2, 0), (x + s * .8, y, z + .2)], .13, BARK())
        b.round(x, .1, z, 1.2, 2.3, SPLIT(('6a4536', '8a6048', 'a97c58')[i]), door=0, wins=(60,), ox=-k, top=.9)
        b.cone(x - k, .1, z + 2.25, 1.5, 1.2, 'fir', ox=-.6 * k)
        b.rope((x - k * .6, -.9, z + 1.7), post, .3, 'c', .07)
    for i in range(9): k = 1.3 - i * .11; b.boot(-5.6 + i * .6, -2.6, 0, 'n', k)
    b.lab('Leaning on a haul', 3.8, -.2, 4.1); b.lab('Oldest leans furthest', -5.4, -.8, 3.6); b.lab('Nine pairs, down to tiny', -3.4, -2.6, .3)

@house(87, 'Three floats up three rods', 'Rod fishers with secrets from each other. Each has a small pod shaped like a float, striped in their private colour, at the bend of their own huge rod. The plain white one hangs lowest and fullest.', 'A hammock to a float. They meet only on the landing.')
def h(b):
    b.edge = -2.8
    for i, (x, z, c) in enumerate(((-3.9, 3.2, 'b'), (0, 4.6, 'r'), (3.9, 2.1, 'w'))):
        b.tube([(x * .6, 2.2, 0), (x * .85, 1.4, z + 2.6), (x, -1, z + 4.6), (x * 1.1, -4, z + 4.2)], [.36, .16, .05], BARK('a'), shell=None)
        prof = [(.2, 0), (1.05, .8), (1.2, 1.4), (.9, 2.3), (.15, 3)]
        b.rev(x, 0, z, prof[:3], WICK('e7d2ad'), n=18, shell=0); b.rev(x, 0, z, prof[2:], WICK(c), n=18, shell=0, roof=True)
        b.disc(x, 0, z + .7, .85, PLANK()); b.rooms.append((x, 0, z + .75, .8, .8))
        b.door(x, -1.2, z + .7, 0, .7, 1.3); b.tube([(x, 0, z + 3), (x, -.6, z + 4.6)], .05, ROPE())
        b.tube([(x * 1.1, -4, z + 4.2), (x * 1.1, -4.2, .4)], .025, C('w'), 4, False); b.sack(x * 1.1, -4.2, -.3, 'w', .5 + .6 * (i == 2))
        b.ladder((x + .9, -1.8, 0), (x + .4, -1.1, z + .8), .5)
    b.lab('A rod for a roof-tree', -3.8, -.6, 7.8); b.lab('A secret colour each', 0, -.8, 6.8); b.lab('Plain white, catching double', 4.2, -4.1, 1)

@house(88, 'A column of baskets squashed by its own press', 'They married on a bale and live under the great screw press. Four packing baskets stand in one column, each more squashed than the one above, with loose cloud bulging from the seams. It gets shorter whenever work is good.', 'A couple in each of the two middle baskets. The flattest is for the children waiting to jump.')
def h(b):
    z = 0
    for j, k in enumerate((1.2, 1.9, 2.4, 2.7)):
        R = 2.7 - j * .3
        b.round(0, .3, z, R, k, WICK(('8f6a55', 'a98060', 'b98a60', 'c9a078')[j]), bulge=.28 - j * .07, door=0 if j == 1 else None, wins=(-35, 35) if j > 1 else (), step=4, sleep=j in (1, 2))
        for i in range(16):
            if j and i % 8: b.ball(*polar(0, .3, R + .05, i * 22.5), z, .3, WOOL('w'), .7, n=8, shell=.3)
        z += k
    b.box(0, .3, z, 4.2, 3.4, .35, PLANK(), roof=True)
    for s in (-1, 1): b.bound([(s * 4.2, .3, 0), (s * 3.6, .3, 11)], .3, 'cb')
    b.box(0, .3, 10.5, 8, .9, .5, PLANK(), roof=True)
    b.tube([(0, .3, z + .2), (0, .3, 12)], .22, ROPE('8a7a70'), 9, False); b.tube([(-1.5, .3, 11.6), (1.5, .3, 11.6)], .1, BARK())
    b.stair((2.6, -3.4, 0), (.1, -3.1, 1.3), .8); b.ladder((-3.4, -1.6, 0), (-1.8, -1.4, z), .6)
    for i in range(6): b.boot(-.5 + i * .25, -.7 + .3 * (i % 2), z + .36, 'n', .8)
    b.lab('The press is the roof', 1.6, -.9, z + .2); b.lab('Cloud bulging at the seams', -2.2, -.9, 3.1); b.lab('Jumped on daily', -.3, -.5, z + .7)

@house(89, 'A cauldron with a bell for a hat', 'The Landing is run from this kitchen, and everyone must be able to find it: a nest as round and black as a soup pot on three great legs, its roof raised like a lid, the bell over all.', 'Six sleep in the pot\'s shoulders. Forty eat underneath.')
def h(b):
    b.round(0, .3, 2.9, 2.6, 2.7, SPLIT('4a3a40'), bulge=.22, top=.9, wins=(-40, 40, -75, 75), wz=.6)
    b.tube([(*polar(0, .3, 2.5, i * 18), 5.6) for i in range(21)], .2, BARK('d'), shell=.3)
    b.dome(0, .3, 6.2, 2.5, 1.5, 'fir')
    tops = []
    for a in (-75, 75, 180):
        t = (*polar(0, .3, 1, a), 9.4); tops.append(t)
        b.tube([(*polar(0, .3, 4.4, a), 0), (*polar(0, .3, 3.1, a), 4.4), t], [.33, .14], BARK(), shell=None)
    b.tube(tops + tops[:1], .1, BARK(), 6, False); b.bell(0, .3, 9.4, 'g', 1.2); b.rope((0, .1, 8.3), (1.6, -2.7, 1.4), .05)
    b.table(0, -.8, 0, 4.4, 1.1, cups=8); b.table(0, 1.4, 0, 3.6, 1, cups=5); b.pot(-3.4, -2, 0, 'k', 1.2)
    b.ladder((2.6, -2.8, 0), (.8, -2.6, 3), .7)
    b.lab('The bell that ends the haul', 0, .3, 8.9); b.lab('A house like the pot', -2.2, -1.4, 4.3); b.lab('Forty, underneath', .6, -.8, .8)

@house(90, 'A hut in an enormous butterfly net', 'Four fishers moved in together to catch a bee. The house is their best attempt at the equipment, a net as big as a tree on a bent handle, with the living hut already caught in it.', 'Four bunks in the bag. The moth has its own box.')
def h(b):
    b.tube([(-6, 1, 0), (-5, .7, 4.4), (-3, .4, 7.4), (-1.7, .3, 7.8)], [.4, .2], BARK(), shell=None)
    rim = [(*polar(1.2, .3, 3, i * 22.5), 7.8) for i in range(17)]; b.tube(rim, .18, BARK('a'), shell=None, roof=True)
    prof = [(3, 7.8), (2.9, 5.8), (2.3, 3.6), (1.5, 2.2), (.4, 1.3)]
    g = [[(*polar(1.2 + (1 - z / 7.8), .3, r, i * 22.5), z) for i in range(17)] for r, z in prof]
    for row in g[1:]: b.tube(row, .035, C('e'), 4, shell=.3)
    for i in range(16): b.tube([row[i] for row in g], .035, C('e'), 4, shell=.3)
    b.nest(1.7, .3, 2.5, 1.7, 1.5, 2.5, sticks=.4); b.cone(1.7, .3, 4.7, 1.8, 1.1, 'fir')
    b.bound([(1.9, .3, 0), (1.8, .3, 2.6)], .22, 'e'); b.ladder((3.9, -2.2, 0), (2.2, -1.3, 2.9), .6)
    b.box(-2.6, -2, .5, .45, .4, .4, PLANK('e0ad4c')); b.box(-2.6, -2, 0, .2, .2, .5, BARK())
    for s in (-1, 1): b.poly([(-2.6, -2.1, 1.1), (-2.6 + .4 * s, -2.2, 1.4), (-2.6 + .3 * s, -2.2, 1)], [(0, 1, 2)], C('d9c8c0'))
    b.lab('A net for one bee', -.9, -1.8, 7.3); b.lab('Four men, caught', 1.7, -1.3, 4.2); b.lab('So far, a moth', -2.6, -2.1, 1.1)

@house(91, 'A pulley wheel with rooms in the buckets', 'They mend hoists and test them by riding. The house is a wheel taller than the pier with a room in each of three buckets, so the grandmother can go round before breakfast, and again.', 'A woman to a bucket. Whoever is lowest makes the tea.')
def h(b):
    c = V((0, 0, 6.2))
    for y in (-.2, 1.5):
        b.wheel(0, y, c.z, 4.3, 'a', spokes=12, rim=.15)
        for s in (-1, 1): b.bound([(s * 3.2, y + .25 * (1 if y > 0 else -1), 0), (0, y, c.z)], .2, 'rc', 2, BARK())
    b.tube([(0, -.4, c.z), (0, 1.7, c.z)], .25, BARK())
    for a in (15, 135, 255):
        p = c + V((4.3 * sin(rad(a)), .65, 4.3 * cos(rad(a))))
        b.nest(p.x, p.y, p.z - 2.5, 1.15, 1, 1.7, sticks=.15, wins=(50,)); b.cone(p.x, p.y, p.z - 1, 1.2, .65, 'fir', knot=False)
        b.tube([(p.x, -.2, p.z), (p.x, 1.5, p.z)], .1, BARK())
        for s in (-.8, .8): b.tube([(p.x, .65, p.z), (p.x + s, .65, p.z - 1)], .05, ROPE(), 5, False)
    b.swing(4.9, -.8, 4.8, 3.6); b.tube([(3.4, -.3, 4.4), (4.9, -.8, 4.8)], .1, BARK()); b.person(4.9, -.9, 1.2, 'p', .85)
    b.lab('A hoist wheel to live on', -2.9, -.3, 9.2); b.lab('A room to a bucket', 3.8, 0, 2.6); b.lab('She is eighty', 4.9, -.9, 2.2)

@house(92, 'A fish-hook with a home for bait', 'They hauled up the grey thread and still send an empty hook down. Their nest hangs in the curve of one gigantic bark hook on a grey line over the edge, and the bow tied in it was not tied by them.', 'Seven hammocks in the bait. The watch window is in the floor.')
def h(b):
    b.edge = 1.6; b.cam['el'] = 4
    top = V((0, -1, 7))
    for x in (-3.6, 3.6): b.bound([(x, 3.6, 0), (x * .25, .3, 6.6)], .24, 'kc', 2, BARK()); b.rope((x * .3, .2, 6.4), (x, 5.6, .05), .2)
    b.tube([(-.9, .3, 6.6), (0, -.2, 7.1), (.9, .3, 6.6)], .2, BARK()); b.tube([(0, -.1, 7), top], .15, BARK())
    b.tube([top, (1.8, -1, 1.5)], .07, C('a8a2a6'), 5, False)
    hook = [(1.8, -1, 1.5), (2.1, -1, -1.8), (1.9, -1, -4.6), (.2, -1, -6.2), (-2, -1, -5.6), (-2.9, -1, -3.6), (-2.2, -1, -2.6)]
    b.tube(hook, [.2, .3, .32, .3, .2, .03], BARK('c49673'), 10, shell=None)
    b.tube([(1.8 + .2, -1, 1.7), (1.8 + .2, -1, 1.9)], .1, C('k'))
    b.nest(-.35, -1, -5.5, 1.8, 1.4, 2.8, sticks=.7); b.cone(-.35, -1, -3, 1.8, 1.1, 'skein')
    for s in (-1, 1):
        b.tube([(1.8, -1, 1.6), (1.8 + s * .9, -1.2, 2.1), (1.8 + s * .8, -1.2, 1.2), (1.8, -1, 1.6)], .07, C('w'))
    b.ladder((-3, 1.2, 0), (-1.2, -1.2, -3), .6)
    b.lab('The grey line', .7, -1, 4.8); b.lab('A bow they did not tie', 2.4, -1.2, 1.7); b.lab('Living where the bait goes', -.35, -2.3, -4.2)

@house(93, 'A house built from the ceiling down', 'The twins work beneath the pier and find upright tiring. The house is fixed to the underside of its deck and built downward: door at the top of the wall, windows upside down, roof pointing at the void.', 'Beds on both surfaces. Guests may have the floor.')
def h(b):
    b.edge = 2; b.plan_z = -4.2; b.cam['el'] = 3
    b.deck(0, -.2, .2, 7.6, 4.8, 'flr')
    for x in (-3.6, 3.6):
        for y in (-2.4, .3): b.tube([(x, y, 0), (x * .95, 2.5, -4.4)], .15, BARK())
    b.room(0, -.2, -4.2, 4.8, 3, 4.1, SPLIT('8a6048'), door=False, wins=0)
    b.gable(0, -.2, -4.3, 5.4, 3.7, -2.1, 'fir', sag=-.15, ridge=.6)
    pts = [(-.6, -1.75, -.1), (-.6, -1.75, -1.6), (-.3, -1.75, -2.1), (.3, -1.75, -2.1), (.6, -1.75, -1.6), (.6, -1.75, -.1)]
    b.poly(pts, [list(range(6))], GLOW, shell=-.2); b.tube(pts, .11, BARK(), shell=-.2)
    for x in (-1.6, 1.6): b.win(x, -1.75, -2.9, 0, .4, -.2, 1)
    for x in (-2.9, -1.8): b.chair(x, -1.6, .2)
    for x in (1.9, 2.9):
        b.box(x, -2, -.75, .6, .6, .07, SPLIT('a'))
        for u in (-.24, .24): b.tube([(x + u, -2, -.7), (x + u, -2, .06)], .05, BARK(), 5, False)
        b.tube([(x - .24, -2.2, -1.2), (x + .24, -2.2, -1.2)], .06, ROPE())
    b.lab('The ground is their roof', -2.4, -2.5, .2); b.lab('Door at the top', 0, -1.9, -1.2); b.lab('Roof aimed at the drop', 0, -1.2, -6)

@house(94, 'A moth come down on a perch', 'They light the last of the pier. The house has folded two wide pale wings of skein over a small body, with feathered feelers, and five lamps stepping from its tail down to the drop.', 'A child to a lamp, and every bed can see its own.')
def h(b):
    b.edge = -3.6
    b.stilts(0, .6, 2.2, 1.6, 1.6, 4)
    b.round(0, .6, 2.2, 1.3, 3, SPLIT('6a5560'), bulge=.15, top=.7, wins=(-35, 35), wz=.7); b.dome(0, .6, 5.2, 1, .7, 'fir')
    for s in (-1, 1):
        for (ex, ez), c, k in (((5.4, 7.6), 'e7d2ad', 1), ((4.1, 1.9), 'c9a0b4', .8)):
            root = V((s * .9, .8, 4.6)); e = V((s * ex, 1.4, ez)); d = e - root; p = V((-d.z, 0, d.x)).normalized()
            pts = [root + d * f + p * k * s * w + V((0, .5 * sin(pi * f), 0)) for f, w in ((0, .2), (.4, 1.3), (.8, 1.5), (1, .4), (.95, -.7), (.6, -1.1), (.2, -.6))]
            b.poly(pts, [list(range(7))], X('Plant11', c, .4), roof=True); b.tube(pts + pts[:1], .08, BARK(), roof=True)
            o = root + d * .7; b.poly([o + V((.55 * sin(i * pi / 6), -.12, .55 * cos(i * pi / 6))) for i in range(12)], [list(range(12))], C('3d2c55'), roof=True)
        e = (s * 1.6, -.3, 8.2); b.tube([(s * .3, .4, 5.6), (s * 1, .1, 7.3), e], .06, BARK())
        for i in range(7): f = i / 7; q = (s * (.6 + f), .2 - .5 * f, 6.5 + 1.7 * f); b.tube([q, (q[0] + s * .4, q[1], q[2] - .1)], .03, C('c'), 4, False)
    for i in range(5):
        x, y, t = -1 + i * 1.1, -1.6 - i * .6, 2.4 - i * .4; b.bound([(x, y, 0), (x, y, t)], .07, 'g', .9); b.lamp(x, y, t + .3, r=.33 - i * .04)
    b.stair((-2.4, -1.8, 0), (-.3, -.9, 2.2), .7)
    b.lab('Wings for a roof', -4.6, 1, 7.4); b.lab('Five lamps, down in size', .1, -2.2, 2.3); b.lab('The smallest, at the drop', 3.4, -4, 1)

@house(95, 'A horn with two people in it', 'The caller must be heard across half the island and must whisper at home. The house is the horn. The bell end faces the city, and the bedroom is in the narrow end, where the sound has not started.', 'The table for writing to each other is at the thinnest point.')
def h(b):
    b.cam.update(az=-28, el=7)
    prof = ((-5, .9), (-3, 1.2), (-.5, 1.5), (1.8, 2), (3.4, 2.8), (4.4, 4))
    rows = [[(x, .2 + r * sin(i * pi / 14), 4.2 + r * cos(i * pi / 14)) for i in range(28)] for x, r in prof]
    b.grid(rows, SPLIT('b08058'), True, shell=.2); b.poly(rows[0], [list(range(28))], WICK('8a6048'), shell=.2)
    b.grid([[(p[0] + .05, .2 + (p[1] - .2) * .9, 4.2 + (p[2] - 4.2) * .9) for p in r] for r in rows[4:]], REED('e7b48a'), True, shell=.2)
    for k in (0, 2, 3, 5): b.tube(rows[k] + rows[k][:1], .16, ROPE('d'), shell=.2)
    for x, r in ((-3.8, 1.1), (1.2, 1.8)):
        for s in (-1, 1): b.bound([(x, .2 + s * 2, 0), (x, .2 + s * r * .7, 4.2 - r * .5)], .2, 'cb', 1.5, BARK())
    for x, w in ((-3.6, 2), (-.7, 2.4)): b.box(x, .2, 3.4, w, 1.5, .08, PLANK()); b.rooms.append((x, .2, 3.5, w / 2, .8))
    b.door(-.6, -1.28, 3.3, 0, .9, 1.8); b.win(-3, -1.02, 4.4, 0, .33)
    b.stair((-2.8, -2.4, 0), (-.7, -1.7, 3.3), .8); b.slate(2.6, -3, 0, 4, .7, .55); b.slate(3.6, -2.8, 0, 2, .7, .55)
    b.lab('Heard across half the island', 4.3, -1.5, 6.4); b.lab('Whispering end', -4.6, -.7, 4.5); b.lab('Thirty years of letters', 3, -3, .8)

@house(96, 'The net that caught Ishe, kept as the house', 'Ishe fell and was found asleep in a net. They never took it down. It is stretched in the fork of a living tree with their nest lying exactly where the body was, grey thread all through it.', 'Three in one bed in the hollow of the net, by choice.')
def h(b):
    b.edge = -3
    b.tube([(0, 2, 0), (.2, 1.8, 2.6), (0, 1.4, 3.4)], [.8, .5], BARK())
    cr = []
    for x, y, z in ((-5.2, -1.8, 7.6), (5, -2, 8.4), (4.4, 2.6, 7), (-4.2, 2.8, 8.8)):
        b.tube([(0, 1.6, 2.9), (x * .55, y * .4 + .8, 4.3), (x, y, z)], [.4, .22, .08], BARK(), shell=None); cr.append(V((x, y, z)))
        b.tuft((x, y, z), 1.5, THATCH['skein'][1], n=24)
    g = []
    for j in range(9):
        row = []
        for i in range(11):
            u, v = i / 10, j / 8; p = cr[0].lerp(cr[1], u).lerp(cr[3].lerp(cr[2], u), v); p.z -= 3.5 * sin(pi * u) * sin(pi * (.15 + .7 * v)); row.append(p)
        g.append(row)
    for j, row in enumerate(g):
        if j != 2: b.tube(row, .04, C('c'), 4, False)
        else: b.tube(row[:4], .04, C('c'), 4, False); b.tube(row[7:], .04, C('c'), 4, False)
    for i in range(11): b.tube([r[i] for r in g], .04, C('a8a2a6' if i in (3, 4, 7) else 'c'), 4, False)
    b.nest(0, .3, 4.4, 1.9, 1.6, 2.4, sticks=.8); b.dome(0, .3, 6.6, 1.5, .8, 'skein')
    for i in range(7): b.tube([(-2 + i * .65, -.8, 5), (-2.3 + i * .7, -1.5, 3.5 - .4 * (i % 3)), (-2 + i * .6, -1.4, 2.3 - .5 * (i % 2))], .03, C('a8a2a6'), 4)
    b.ladder((1.6, -2.6, 0), (.5, -1.5, 4.8), .6); b.flag(-2.9, -2.3, 0, 'w', 2)
    b.lab('The net, never taken down', -3.6, -1.4, 6.3); b.lab('A nest where Ishe lay', 0, -1.4, 5.6); b.lab('Grey thread, still in it', -1.4, -1.5, 3)
