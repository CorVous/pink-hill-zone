"""Cuts the Freesound recordings into the world's sounds.
   python make_sounds.py <recordings folder> <Assets/PinkHillZone/Sounds>      Change STRENGTH to redo the mouth sounds."""
import sys, os, glob
from snd import *; from mouth import alien, wall
STRENGTH = 'strange'
src, out = sys.argv[1], sys.argv[2]
total = {}
def rec(i, start=0, length=None): return load(glob.glob(f'{src}/fs/{i}_*')[0], start, length)
def put(name, x, q=5):
    os.makedirs(os.path.dirname(f'{out}/{name}'), exist_ok=True); save(x, f'{out}/{name}.ogg', q)
    k = name.split('/')[0]; n, s = total.get(k, (0, 0)); total[k] = (n + 1, s + len(x) / SR)
def cuts(i, spans, rms, tail=0.08, mouth=False, speed=1, lo=40, hi=None, name=''):
    for k, (a, b) in enumerate(spans):
        x = rec(i, max(0, a - 0.02), b - a + 0.02 + tail)
        if speed != 1: x = signal.resample_poly(x, 100, int(100 * speed))
        x = filt(x, lo, hi)
        if mouth: x = alien(x, STRENGTH, seed=i * 10 + k)
        put(f'{name}_{k + 1}', fade(level(x, rms), 0.004, min(tail, 0.15)))

# Feet: each recording is one person, so that a run keeps the same feet
cuts(757485, [(0.05,.22),(3.16,3.37),(8.78,8.97),(9.18,9.34),(10.37,10.53),(11.94,12.14),(12.33,12.48),(7.96,8.05),(7.18,7.26),(6.44,6.54)], -24, .05, name='Town/feet_doll')
cuts(804975, [(.44,.54),(1.5,1.59),(2.18,2.28),(2.5,2.6),(3.2,3.29),(3.54,3.66),(4.22,4.32),(4.57,4.66)], -25, .06, lo=60, name='Town/feet_light')
for n, i, a, b in (('bare', 154397, 0, 1.48), ('child', 767052, 19.9, 24.5)):
    x = rec(i, a, b - a); e = env(filt(x, 60), 10); p, _ = signal.find_peaks(e, height=e.max() * .12, distance=11); p = sorted(sorted(p, key=lambda q: -e[q])[:8])
    cuts(i, [(a + max(0, q * .01 - .04), a + q * .01 + .09) for q in p], -24, .05, lo=50, name=f'Town/feet_{n}')
# Cloth doors
cuts(459679, [(1.2,2.2),(4.85,5.54),(7.61,7.91),(22.07,22.34),(27.42,27.75)], -22, .35, lo=50, name='Town/cloth_blanket')
cuts(51140, [(.17,.97),(1.86,2.72)], -25, .1, name='Town/cloth_curtain')
cuts(369926, [(.39,.94),(5.49,5.82),(6.39,6.88),(9.34,9.95),(14.31,14.94),(15.6,16.16)], -25, .15, name='Town/cloth_heavy')
# Crockery
cuts(390538, [(.2,.4),(5.26,5.68),(12.42,12.74),(18.59,19.02),(22.25,22.4),(28.54,28.9)], -22, .25, name='Town/pot_lid')
cuts(823616, [(1.56,2.05),(4.54,5.71),(7.08,7.67),(10.75,11.35)], -24, .15, name='Town/pot_clay')
cuts(390340, [(.19,.56),(2.6,2.87),(5.92,6.3),(9.24,9.71),(11.89,12.16)], -25, .25, name='Town/pot_teapot')
cuts(264757, [(1.45,1.94),(21,21.66),(27.61,28.19),(37.64,38.13),(51.06,51.94),(57.93,58.33)], -24, .15, name='Town/pot_table')
# Stools
cuts(159645, [(.52,2.26),(3.64,6.14)], -24, .2, name='Town/stool_chair')
cuts(726348, [(2.24,3.44),(4.62,4.83),(8.24,8.58),(12.27,12.48),(15.93,16.39),(24.43,25.87),(37.82,38.63),(41.65,42.03)], -25, .1, name='Town/stool_creak')
cuts(656033, [(.9,2.1),(3.04,3.82),(9.03,10.15),(14.49,15.32),(19.38,20.46)], -23, .15, name='Town/stool_up')
# Someone stirring tea
cuts(181716, [(.5,6.9)], -26, .2, name='Town/stir_cup')
cuts(832058, [(0.6,6.2),(12.9,20.5),(21.9,27.9)], -28, .3, lo=150, name='Town/stir_tea')
cuts(322393, [(.5,5.6)], -26, .2, lo=120, name='Town/stir_close')
# From here to the next heading, mouths. Not quite human ones.
cuts(242867, [(.2,.55)], -24, .15, mouth=True, name='Town/puff_soft')
cuts(671503, [(.7,1.25),(3.57,4.05)], -24, .15, mouth=True, name='Town/puff_hard')
cuts(382667, [(.41,1.32),(4.11,5.2),(6.83,8.1),(9.53,10.9)], -25, .2, lo=80, mouth=True, name='Town/puff_lamp')
cuts(701175, [(.02,.56)], -24, .15, lo=200, mouth=True, name='Town/hush_short')
cuts(418370, [(.02,.42),(.88,1.33),(2.4,3.22),(4.5,5.28)], -24, .06, lo=200, mouth=True, name='Town/hush_close')
cuts(700250, [(0,1.5)], -26, .3, lo=200, mouth=True, name='Town/hush_far')
cuts(708609, [(1.37,2.55),(3.85,4.5)], -24, .12, lo=90, mouth=True, name='Town/cough_soft')
cuts(701403, [(.09,.98)], -24, .15, lo=90, mouth=True, name='Town/cough_dry')
cuts(822496, [(.15,1.78)], -25, .12, lo=90, mouth=True, name='Town/cough_throat')
# Talk through walls, cut to short stretches. Two were recorded in the room, so they get a wall.
for name, i, a, b, muffle in (('flat', 843143, 172.8, 192, 0), ('flat_b', 843143, 60, 80, 0), ('montreal', 453487, 20, 40, 0), ('montreal_b', 453487, 55, 75, 0), ('couple', 260124, 0, 19.6, 1), ('crowd', 653920, 1, 25, 1)):
    x = alien(filt(rec(i, a, b - a), 90), STRENGTH, seed=i + int(a))
    if muffle: x = wall(x)
    n = len(x) // 2
    for k in range(2): put(f'Town/murmur_{name}_{k + 1}', fade(level(x[k * n:(k + 1) * n], -24), .5, .9))
# Creaks of big things, slowed down to sound their size
cuts(397620, [(4.05,5.65),(7.95,9.25),(12.3,13.58),(16.5,18.15),(20.65,21.85),(24.3,25.1),(31.4,33.5),(35.25,37.2),(39.05,41.4),(43.15,46)], -20, .25, speed=.8, name='Island/creak_wood')
cuts(231438, [(9.45,12.9),(17.0,18.5),(24.75,27),(31.1,33),(40.35,42.5),(52.45,54.6)], -22, .3, speed=.6, lo=60, name='Island/creak_rope')
cuts(218163, [(1.4,2.65),(3.7,6.7),(8.15,11.1),(12.95,16),(16.7,18.5)], -21, .3, speed=.85, name='Island/creak_slow')

def bed(name, x, rms, cross=3.0, q=4):
    x = loop(x, cross); r = db(np.sqrt((x ** 2).mean())); put(f'Beds/{name}', level(x * 10 ** ((rms - r) / 20), None, -2), q)
# Wind. 176252 opens with someone saying its name in Russian, so it starts after that.
bed('wind_grass', filt(rec(176252, 6, 52), 110, 7000), -26, 6)
bed('wind_tall_grass', filt(rec(593817, 0.3, 22), 110, 8000), -26, 4)
bed('wind_cloth', filt(rec(527434, .5, 18), 45), -22, 4)
bed('cloth_flutter', filt(rec(569537, .5, 56), 80), -25, 4)
# Looms, cut in the quiet between beats
bed('loom_old', filt(rec(368577, 13, 128.5), 40), -24, 1.0)
bed('loom_busy', filt(rec(582994, 1.1, 18.2), 50, 9000), -22, .12)
x = filt(rec(510266, .5, 57), 60); x = signal.sosfilt(signal.butter(2, [5900, 7100], 'bs', fs=SR, output='sos'), x); bed('loom_shuttle', x, -30, 2)
# The lantern: G and C from the shruti box, with the singing bowl tuned a fifth above the G. Harmonium an octave down for people who hum at work.
bed('hum_lantern', filt(rec(95345, .4, 10.6), 60, 2500), -22, 2.5)
bed('hum_bowl', signal.resample_poly(filt(rec(202004, 7, 22), 80, 4000), 1000, 933), -24, 6)
bed('hum_people', signal.resample_poly(filt(rec(264442, 8, 24), 80, 3000), 2, 1), -24, 6)
for k, (n, s) in total.items(): print(k, n, 'sounds', round(s), 's')
