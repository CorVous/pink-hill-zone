"""Clips for the listening page: before and after for the mouth sounds, at three strengths, and the recordings that may have words in them."""
import sys, os; from snd import *; from mouth import alien, wall, STRENGTHS
import glob
src, out = sys.argv[1], sys.argv[2]
def rec(i, s, n): return load(glob.glob(f'{src}/fs/{i}_*')[0], s, n)
def put(n, x): save(fade(level(x, -20, -2), .01, .05), f'{out}/{n}.mp3')
for n, i, a, b in (('hush', 418370, .8, 5.35), ('cough', 708609, 1.3, 4.6), ('throat', 822496, .1, 1.95), ('puff', 671503, .6, 4.2)):
    x = filt(rec(i, a, b - a), 100); put(n + '_0', x)
    for s in STRENGTHS: put(f'{n}_{s}', alien(x, s, 5))
for n, i, a, b, muffle in (('murmur1', 843143, 172.8, 192, 0), ('murmur1b', 843143, 60, 80, 0), ('murmur2', 453487, 20, 40, 0), ('murmur2b', 453487, 55, 75, 0), ('murmur3', 260124, 0, 19.6, 1), ('murmur4', 653920, 1, 25, 1), ('shh3', 790619, 4.6, 27.8, 0)):
    x = filt(rec(i, a, b - a), 90); put(n + '_0', x)
    y = alien(x, 'between', 7); put(n + '_between', wall(y) if muffle else y)
