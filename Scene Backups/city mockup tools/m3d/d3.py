from reg import *
ring = lambda x, y, z, r, n, off=0, sy=1: [(*polar(x, y, r, off + i * 360 / n, sy), z) for i in range(n)]

@house(37, 'A ship\'s mast with the market furled on it', 'The market roof goes up from here every morning, so the house is its mast: a tall rigging pole with the rooms clamped round it, a crow\'s nest to shout from and a vast orange net rolled along the yard.', 'Nine people in three rings round the mast. Oona has the top one, to see every stall.')
def h(b):
    b.round(0, .5, 0, 2.3, 3.2, WICK('d9b891'), top=.9); b.netroof((0, .5, 4.7), ring(0, .5, 3, 3.2, 7), 'o')
    b.bound([(0, .6, 0), (0, .5, 10.4)], .25, 'ogc')
    b.round(0, .5, 4.7, 1.5, 2.1, WICK('c9a07a'), door=None, wins=(-25, 40)); b.netroof((0, .5, 7.6), ring(0, .5, 6.8, 2, 6), 'r')
    b.round(0, .5, 8.1, .95, .9, SPLIT(), door=None, wins=(), sleep=False)
    b.tube([(-5, -.2, 8), (5, -.2, 8)], .15, BARK()); b.tube([(-4.7, -.3, 7.7), (-3, -.3, 7.4), (-1.5, -.3, 7.7), (1.5, -.3, 7.4), (3, -.3, 7.7), (4.7, -.3, 7.6)], .32, CLOTH('o'), 8)
    for x in (-4.8, 4.8):
        b.rope((x, -.2, 8), (x * 1.2, -2.5, .1), .15); b.rope((x, -.2, 8), (0, .5, 10.2), .1)
    b.ladder((1.6, -3, 0), (.9, -.8, 8.2), .7)
    b.lab('The market roof, furled', -3, -.3, 7.4); b.lab('A crow\'s nest to shout from', 0, -.4, 8.8); b.lab('Rigging ladder', 1.3, -2, 3.2)

@house(38, 'An abacus with rooms for beads', 'They teach the city to count, so the house is a counting frame. Five round rooms ride on two rails, two above and three below, and the odd one is deliberate.', 'A room each and one for the fifth cup. Lessons happen under the frame.')
def h(b):
    for x in (-5.3, 5.3): b.bound([(x, 0, 0), (x, 0, 7.4)], .3, 'cb')
    for z in (2.5, 5.7, 7.2): b.tube([(-5.5, 0, z), (5.5, 0, z)], .14, BARK('d'))
    for i, (x, z, c) in enumerate(((-3.3, 2.5, 't'), (-.5, 2.5, 'p'), (2.2, 2.5, 'g'), (-2.6, 5.7, 'r'), (2.8, 5.7, 'b'))):
        b.round(x, 0, z - 1.1, 1.22, 2.2, SPLIT(COL[c]), bulge=.22, top=.8, door=0 if z < 3 else None, wins=(0,) if z > 3 else (55,), wz=.5)
        b.cone(x, 0, z + 1.05, 1.15, .45, 'leaf', knot=False)
    b.netroof((0, 0, 8.4), [(-5.4, -1.5, 7.2), (5.4, -1.5, 7.2), (5.4, 1.5, 7.2), (-5.4, 1.5, 7.2)], 'o', fill=False, sag=.1)
    b.ladder((1, -1.4, 0), (1.9, -1.2, 4.8)); b.slate(-4, -2.6, 0, 6, 1.3, 1); b.table(2, -2.8, 0, 2.3, .7, cups=5)
    b.lab('Five rooms on counting rails', -2.6, -1.2, 5.9); b.lab('Odd sums', -4, -2.7, 1); b.lab('A fifth cup, always', 2.8, -2.8, .9)

@house(39, 'A crimson fruit with the stone taken out', 'Everything they own is stained plum. The house is a great fruit slung in a picking net from a bent branch, split down the front where the stone was, and the stall is the split.', 'Three generations in the flesh, one shelf of fruit in the skin.')
def h(b):
    prof = [(1, 0), (2.5, .6), (3.2, 2), (3, 3.4), (2, 4.4), (.5, 4.8), (.05, 4.6)]
    b.rev(0, .3, .3, prof, X('Plant6', 'b03a50', .25), shell=.3); b.floors(0, .3, .7, 2.4, 2.4, 3.6)
    cut = [(-1.5 * sin(pi * i / 10), -2.75, 2.1 - 1.8 * cos(pi * i / 10)) for i in range(11)]
    arch = cut + [(-p[0], p[1], p[2]) for p in cut[::-1]]
    b.poly(arch, [list(range(22))], C('f0b48a'), shell=.3); b.tube(arch, .13, ROOT('7c2a3c'), shell=.3); b.door(0, -2.95, .55, 0)
    b.tube([(-5, 1, 0), (-4.5, 1, 4.5), (-2, .7, 6.8), (.2, .4, 6.3)], [.45, .25, .16], BARK()); b.tuft((-2, .7, 6.8), 1.4, THATCH['leaf'][1], n=16)
    for i in range(10):
        a = i * 36; b.tube([(.1, .4, 6.3), (*polar(0, .3, 2.2, a + 8), 4.5), (*polar(0, .3, 3.3, a), 2.1), (*polar(0, .3, 2.2, a - 8), .5)], .04, C('c'), 4, shell=.3)
    for i in range(5): b.basket(-3.6 + i * .8 + (1.2 if i == 4 else 0), -3.5, 0, 'g' if i < 4 else 'w', 'a03048')
    b.lab('Slung in a picking net', -1.6, -1.3, 5); b.lab('The stall is the split', .9, -2.8, 2.4); b.lab('One wrapped for the thief', .8, -3.5, .6)

@house(40, 'The knot itself', 'Fen ties decisions and alone may untie them, so the office sits inside an enormous knot that has no ends to pull. The eight untied votes hang down the front as eight beads.', 'Desk in the middle. Three beds in the three loops.')
def h(b):
    pts = []
    for i in range(73):
        t = 2 * pi * i / 72
        pts.append((1.45 * (sin(t) + 2 * sin(2 * t)), -.5 * sin(3 * t) + .3, 3.9 + 1.22 * (cos(t) - 2 * cos(2 * t))))
    b.tube(pts, .38, ROPE('e7d2ad'), 10, False)
    b.round(0, .5, 0, 2, 3.7, WICK('a8846a'), top=.8, wins=(-50, 50)); b.cone(0, .5, 3.7, 2, 1.1, 'leaf', knot=False)
    b.rope((1.9, -1.5, 4.9), (2.4, -2, .3), 0, 'w', .06)
    for i in range(8): b.ball(1.96 + i * .06, -1.58 - i * .055, 4.3 - i * .5, .17, C('r'), n=8)
    for x in (-3.4, 3.4): b.bound([(x, .5, 0), (x * .7, .3, 3.3)], .16, 'rc')
    b.lab('A knot with no ends to pull', -2.6, .2, 5.6); b.lab('Eight untied votes', 2.1, -1.7, 3.4); b.lab('The clerk\'s office inside', 0, -1.3, 2.6)

@house(41, 'A set of pipes you can live in', 'They make pipes from hollow stems and built the house the same way: seven stems cut to a scale and lashed in a rank. Wind across the open tops tells them when the fog is coming.', 'A musician in each tall pipe, the workshop across the short ones.')
def h(b):
    b.cam['el'] = 13
    for i in range(7):
        x = -4.6 + i * 1.53; k = 7.8 - i * .9; c = ('d9b070', 'c99a5c', 'e3c48a')[i % 3]
        b.round(x, .25 * sin(i), 0, .76, k, REED(c), door=0 if i in (1, 4) else None, wins=(0,) if i not in (1, 4) else (), wz=.7, step=2.6, n=16)
        b.rev(x, .25 * sin(i), k, [(.8, -.15), (.84, 0), (.66, .05)], C('k'), n=16, shell=.25 * sin(i), roof=True)
    for z in (1, 2.2): b.tube([(-5.5, -.9, z + .3), (0, -1.05, z), (5.5, -.8, z - .3)], .12, ROPE('r'), shell=None)
    b.netroof((3.2, -1.7, 3.6), [(1.2, -.6, 2.7), (5.6, -.6, 2.5), (5.6, -3, 2.4), (1.2, -3, 2.4)], 'p', sag=.2)
    for x in (1.2, 5.6): b.bound([(x, -3, 0), (x, -3, 2.4)], .09, 'pc', .9)
    for i in range(8): b.tube([(1.6 + i * .5, -2.8, 2.3), (1.6 + i * .5, -2.8, 1.9 - i * .13)], .07, REED('d6a032'), shell=None)
    b.drum(3, -2.4, 0, 'p')
    b.lab('Seven stems, a whole scale', -3.1, -.6, 6.4); b.lab('The wind plays the tops', -.1, 0, 5.3); b.lab('Finished pipes for sale', 4.4, -2.8, 1.6)

@house(42, 'An oven with a family of loaves', 'The oven came first and everything has budded off its warm back. Small domed sleeping rooms rise round it like loaves on a tray, each with a baker\'s slash across the top.', 'Six beds in four loaves, every one against the oven wall.')
def h(b):
    for x, y, r in ((0, .6, 2.6), (-3.7, .9, 1.7), (3.6, .9, 1.8), (-2.4, 2.8, 1.5), (2.3, 2.8, 1.6)):
        b.rev(x, y, 0, [(r, 0), (r * 1.06, r * .35), (r * .85, r * .85), (r * .45, r * 1.12), (.05, r * 1.2)], X('Plant3', 'c98a55', .6), shell=y)
        for k in (-1, 0, 1): b.tube([(x + k * r * .3 - .3, y - r * .35, r * 1.12), (x + k * r * .3 + .2, y + r * .2, r * 1.17)], .09, C('f0c58a'), roof=True)
        if r < 2: b.disc(x, y, .06, r * .8, X('Plant7', 'c3a070', .4)); b.rooms.append((x, y, .08, r * .65, r * .65))
        if x in (-3.7, 3.6): b.door(x, y - r * 1.05, 0, 0, shell=y); b.win(*polar(x, y, r * 1.05, 60 if x > 0 else -60), 1.1, 60 if x > 0 else -60, .33, y)
    arch = [(-.9 * cos(pi * i / 8), -2.15, .8 + sin(pi * i / 8)) for i in range(9)]
    b.poly(arch, [list(range(9))], ('e', 'ff6a2a', 1.8), shell=.6); b.tube(arch, .17, ROOT('5b3848'), shell=.6); b.box(0, -2.5, .6, 2.4, .7, .15, PLANK())
    b.tube([(0, 2, 2.2), (.2, 2, 4.5), (-.1, 2, 5.8)], [.5, .3], BARK('a'))
    b.netroof((0, -2.6, 4), [(-2.4, -1.7, 3.1), (2.4, -1.7, 3.1), (2.4, -3.6, 2.6), (-2.4, -3.6, 2.6)], 'o', fill=False, sag=.2)
    for x in (-2.4, 2.4): b.bound([(x, -3.6, 0), (x, -3.6, 2.6)], .1, 'og', .9)
    for i in range(3): b.basket(-1.7 + i * 1.7, -3.9, 0, 'g', 'd9a060')
    b.lab('The oven everything grew from', 0, -2.2, 1.5); b.lab('A room like a loaf', -3.7, .4, 2.1); b.lab('Net to cool the bread on', 1, -2.7, 3.4)

@house(43, 'A grand front on a very small house', 'He sells a cure that does not work. From the street it is a towering painted pavilion with false windows. From the side it is a flat screen on props with a little honest hut behind.', 'Two plain beds in the hut, and bottles up the back of the scenery.')
def h(b):
    b.cam['az'] = 47
    b.round(0, 2.2, 0, 1.7, 2.3, WICK('9a7a64'), wins=(70,)); b.netroof((0, 2.2, 3.6), ring(0, 2.2, 2.4, 2.1, 6), 'c')
    y = -1.4; pts = [(-4, 0), (-4, 5.2), (-2.8, 4.6), (-1.6, 6.4), (0, 8), (1.6, 6.4), (2.8, 4.6), (4, 5.2), (4, 0)]
    b.poly([(u, y, v) for u, v in pts], [list(range(9))], CLOTH('c0506e'), shell=.3); b.tube([(u, y - .05, v) for u, v in pts], .12, ROPE('g'), 7, False)
    for x in (-2.5, 0, 2.5): b.poly([(x - .5, y - .06, 3.3), (x + .5, y - .06, 3.3), (x + .5, y - .06, 4.3), (x, y - .06, 4.8), (x - .5, y - .06, 4.3)], [(0, 1, 2, 3, 4)], C('3d2c55'), shell=.3)
    for i in range(5): b.box(0, y - .08, 5.1 + i * .4, 2.2 - i * .4, .04, .12, C('g'))
    b.door(0, y - .05, 0, 0, 1.5, 2.6)
    for x in (-3.4, 3.4): b.bound([(x, y + 2.6, 0), (x, y + .05, 4.3)], .12, 'nk')
    b.slate(2.4, y - 1, 0, 2, 1, .5, 'p')
    for i in range(5): b.jar(-3.3 + i * .5, y - .9, 0, 'e', .45)
    b.lab('All front', -2, y - .1, 5.7); b.lab('All of the actual house', 0, 2.2, 2.6); b.lab('Her correction', 2.4, y - 1, .8)

@house(44, 'Three hats, one on another', 'Judge, barber and undertaker share a chair, and the trades share a tower by wearing its roofs: a wide straw brim, a tall black crown above it and a red cap on top.', 'One bed, one chair, and three windows to call the next case from.')
def h(b):
    b.round(0, 0, 0, 2, 2.8, WICK('b98a60')); b.cone(0, 0, 2.7, 4.2, .9, 'gold', R0=1.4, knot=False)
    b.round(0, 0, 3.3, 1.4, 2.6, REED('3a3040'), door=None, wins=(-25,)); b.rev(0, 0, 5.8, [(2.4, 0), (2.5, .12), (1.3, .2)], REED('3a3040'), shell=0, roof=True)
    b.round(.15, 0, 6, .9, 1.3, SPLIT('a5362f'), door=None, wins=(20,), top=.8, sleep=False, ox=.2); b.dome(.35, 0, 7.3, .95, .9, 'muhly'); b.ball(.5, 0, 8.4, .25, WOOL('g'), roof=True)
    for x in (-3.4, 3.4): b.bound([(x, -1.4, 0), (x, -1.4, 2.8)], .1, 'kr', .9)
    b.chair(-1.2, -3, 0, 0, 'r', 1.7); b.jar(1.6, -2.6, 0, 'w')
    for x, c in ((-.6, 'r'), (0, 'w'), (.6, 'k')): b.rope((x + 1.8, -2.5, 2.8), (x + 1.8, -2.5, 1.9), 0, c, .06)
    b.lab('The barber\'s brim', -3, -1, 3.1); b.lab('The undertaker\'s crown', 0, -1.4, 5.3); b.lab('The judge\'s cap', .4, -.6, 7.9)

@house(45, 'A nest at the top of two poles', 'They mend the nets nobody else will climb, and see no reason to come down at night. The house hangs between masts above its own safety net, with a trapeze for a front step.', 'Seven hammocks in the nest. The youngest is nearest the hatch, over the net.')
def h(b):
    L = (-5.2, 0, 8.6); R_ = (5.2, 0, 8.6)
    for x in (-5.2, 5.2):
        b.bound([(x * 1.08, 0, 0), (x, 0, 8.7)], .28, 'rbc')
        for y in (-2.4, 2.4): b.rope((x, 0, 8.6), (x * 1.25, y, .05), .05)
    b.nest(0, .2, 5.2, 2.2, 1.6, 2.5, WICK('c98f6c'), sticks=.2, wins=(-45, 45)); b.netroof((0, .2, 9.1), ring(0, .2, 7.4, 2.5, 8, sy=.8), 'r')
    for x, e in ((-1.9, L), (1.9, R_)): b.tube([(x, .2, 7.2), e], .07, ROPE())
    b.swing(2.9, -.9, 7.4, 3.2); b.person(2.9, -1, 4.3, 'g', .8)
    b.netting((-4.7, -2.3, 2.4), (4.7, -2.3, 2.4), (4.7, 2.3, 2.4), (-4.7, 2.3, 2.4), 'b', 12, 6, .8, .035)
    b.ladder((-4, -1.4, 0), (-2, -.9, 6), .6)
    b.lab('Home is the high point', 0, -1.2, 6.6); b.lab('Trapeze for a doorstep', 2.9, -.9, 4.4); b.lab('The only floor they trust', -2.5, -2, 1.8)

@house(46, 'The first cart, grown into a house', 'Porters never unpack. Grandfather sleeps in the first cart, so they built upward on its axle: the whole house stands on four wheels and is still dragged out, with him aboard, at festival.', 'Grandfather in the bed of the cart, four more in the hooped loft.')
def h(b):
    b.box(0, .2, 1.3, 6.4, 3, .35, PLANK('8a5a40'))
    for x in (-2.1, 2.1):
        for y in (-1.5, 1.9): b.wheel(x, y, 1.25, 1.3, 'a', spokes=12, rim=.14)
    b.room(-1, .2, 1.65, 3.7, 2.4, 2.3, SPLIT('c98f6c'), wins=2); b.gable(-1, .2, 3.95, 4.2, 3.1, 1.5, 'leaf', ridge=.8)
    for i in range(4):
        x = 1.2 + i * .65; b.bound([(x, .2 - 1.2 * cos(pi * j / 8), 1.65 + 2.2 * sin(pi * j / 8)) for j in range(9)], .09, 'or', 1.2, shell=.4)
    b.netting((1.2, -.9, 3), (3.1, -.9, 3), (3.1, 1.3, 3.5), (1.2, 1.3, 3.5), 'o', 6, 5, -.2)
    b.beds = 4; b.bed(2.2, -.2, 1.68, 'r', 0, .9); b.rooms = b.rooms[:1]
    for y in (-.8, 1.2): b.tube([(3.2, y, 1.5), (4.6, y, 1.2), (5.8, y * .6, .15)], .12, BARK('a'))
    b.stair((-4.4, -1.9, 0), (-2.6, -1.5, 1.6), .8)
    b.lab('Still on its axle', -2.1, -1.6, 1.3); b.lab('Grandfather, aboard', 2.2, -.4, 2.2); b.lab('Shafts, for festival', 5.2, -.7, .7)

@house(47, 'Mended from everything, including upside down', 'They fix what has no trade. Each room was something broken from another quarter, set at the angle it arrived, and the lodger who fell upward has her roof on the bottom.', 'The couple in the crooked box, the lodger in the part that points down.')
def h(b):
    b.room(-2, .3, 0, 3.4, 3, 2.8, PLANK('9a7a5a'), rot=7); b.shed((-3.9, 1.9, 4), (-.2, 1.9, 4.2), (-.2, -1.7, 2.7), (-3.9, -1.7, 2.9), 'skein')
    b.round(-2.1, .7, 3.9, 1.1, 1.7, WICK('5f8f8a'), door=None, ox=.35, wins=(0,)); b.cone(-1.75, .7, 5.6, 1.4, .8, 'muhly', ox=.4)
    b.bound([(2.5, .3, 0), (2.5, .3, 3.4)], .25, 'gp'); b.cone(2.5, .3, 5.2, 2.2, -2.1, 'leaf', knot=False)
    b.round(2.5, .3, 5.2, 1.9, 1.9, REED('c9a0c0'), top=.85, door=0, wins=(60,)); b.disc(2.5, .3, 7.1, 1.6, PLANK(), roof=True)
    b.ladder((1, -2.6, 0), (1.9, -1.4, 5.3)); b.wheel(-.2, -1.7, 1.7, .6, 'r'); b.darn(-3.1, -1.75, 2, .7)
    b.box(3.6, -2.3, .5, 1.8, .4, .07, PLANK())
    for i in range(5): b.toy(2.9 + i * .35, -2.3, .57, 'gcgtg'[i])
    b.box(3.6, -2.3, 1.05, 1.8, .4, .07, PLANK())
    b.lab('Her roof is on the bottom', 2.5, -.9, 4.5); b.lab('Every part from something broken', -1.8, -.4, 4.8); b.lab('Mended oddments', 3.6, -2.3, 1.2)

@house(48, 'Two arms held open', 'Every stranger is walked here from the Lantern, so it is the one house with no front: a curved hall reaching round you on both sides, a pale sail overhead and your door cloth still blank.', 'The family in the arms. The made bed is in the middle, facing out.')
def h(b):
    b.vault([(-4.6, -2.4), (-4.2, .8), (-2, 2.8), (2, 2.8), (4.2, .8), (4.6, -2.4)], 2.5, 2.6, 'wcg', ribs=2.2, ends=(1, 1), thatch='leaf', r=.14)
    b.netroof((0, .4, 6.4), [(-5, -2.4, 3.2), (5, -2.4, 3.2), (3, 3, 4), (-3, 3, 4)], 'w', sag=.9)
    for x in (-5, 5): b.bound([(x * 1.1, -2.9, 0), (x, -2.4, 3.3)], .14, 'wg', 1)
    b.bound([(0, 1.2, 0), (0, .4, 6.4)], .15, 'wg')
    b.bed(0, -.6, .05, 'w', 0, 1.2); b.lamp(1.5, -.3, 1.1); b.bound([(1.5, -.3, 0), (1.5, -.3, .9)], .08, 'g')
    b.line((-1.4, .9, 2.6), (1.4, .9, 2.6), 1, 'w', 1.1, .1, 1.3); b.table(0, -2.6, 0, 1.6, .6, cups=1)
    b.lab('A sail you can see from the Lantern', 1.8, -.6, 4.6); b.lab('Arms either side of you', -4.3, -1, 2.5); b.lab('The bed made for you', 0, -.6, .7)
