# Throwaway: lays the city mockup on the real island data. Writes only into this scratch folder.
import json, math, numpy as np
from scipy import ndimage as nd
import island

H = np.fromfile('height.bin', '<f4').reshape(1201, 1201).astype(float)
h = nd.gaussian_filter(H, 3)
gz, gx = np.gradient(h)
S = np.hypot(gx, gz)
def at(a, p):
    p = np.atleast_2d(p)
    return nd.map_coordinates(a, [p[:, 1] + 600, p[:, 0] + 600], order=1, mode='nearest')

def rim(t):
    t = (np.asarray(t) + np.pi) % (2 * np.pi) - np.pi
    return np.interp(t, np.r_[island.TH, np.pi], np.r_[island.R, island.R[0]])
def area(p):
    x, y = np.asarray(p).T
    return abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2
def inside(p, poly):
    x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool)
    for (a, b), (c, d) in zip(poly, np.roll(poly, -1, 0)):
        if b != d:
            r ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b) + a)
    return r

ISLAND = area(island.OUT); R0 = 104.0
A = math.radians(-121)
def boundary(b):
    def side(t0, s):
        r1 = float(rim(t0)); out = []
        for u in np.linspace(0, 1, 50):
            r = R0 + (r1 - R0) * u
            t = t0 + s * .045 * math.sin(u * math.pi * 3) * (1 - u)
            out.append([r * math.cos(t), r * math.sin(t)])
        return out
    t = np.linspace(A, b, 500); r = rim(t)
    edge = np.c_[r * np.cos(t), r * np.sin(t)].tolist()
    t = np.linspace(b, A, 120); r = R0 + 5 * np.sin(t * 7)
    return np.array(side(A, 1) + edge + side(b, -1)[::-1] + np.c_[r * np.cos(t), r * np.sin(t)].tolist())
lo, hi = 0.0, math.radians(75)
for _ in range(40):
    B = (lo + hi) / 2
    lo, hi = (B, hi) if area(boundary(B)) < ISLAND / 3 else (lo, B)
POLY = boundary(B)

def settle(p, fixed=2):
    """let a lane slide a little downhill/uphill to the flatter ground, then smooth it"""
    p = p.copy()
    for _ in range(14):
        n = np.gradient(p, axis=0); n = np.c_[-n[:, 1], n[:, 0]] / (np.hypot(*n.T)[:, None] + 1e-9)
        c = np.stack([at(S, p + n * o) for o in (-4, 0, 4)])
        step = np.choose(c.argmin(0), [-1.5, 0, 1.5]); step[:fixed] = step[-fixed:] = 0
        p = nd.gaussian_filter1d(p + n * step[:, None], 1.4, axis=0, mode='nearest')
    return p

streets = []
for i, f in enumerate(np.linspace(.07, .93, 7)):
    t = A + (B - A) * f; u = np.linspace(0, 1, 70); r = R0 + (float(rim(t)) - 22 - R0) * u
    q = t + .05 * np.sin(u * 5 + i * 1.7) * np.sin(u * math.pi)
    streets.append(dict(kind='warp', w=6 if i % 2 else 4.5, p=settle(np.c_[r * np.cos(q), r * np.sin(q)])))
for i, (f, f0, f1) in enumerate([(.10, .01, .99), (.28, .05, .52), (.31, .44, .97), (.47, .02, .98), (.64, .01, .40), (.67, .34, .72), (.63, .68, .99), (.82, .06, .94)]):
    t = np.linspace(A + (B - A) * f0, A + (B - A) * f1, 100); r = R0 + (rim(t) - R0) * f
    r = nd.gaussian_filter1d(r, 5, mode='nearest') + 7 * np.sin(t * 6 + i)
    streets.append(dict(kind='weft', w=5 if i in (0, 3) else 3.5, p=settle(np.c_[r * np.cos(t), r * np.sin(t)])))

roads = [np.array(t['p']) for t in json.load(open('network.json'))]
SP = np.concatenate([s['p'] for s in streets])
def dense(p, step=3):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, s[-1], step)
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
D = np.concatenate([dense(s['p']) for s in streets] + [dense(r) for r in roads])
from scipy.spatial import cKDTree
near = cKDTree(D)

GT = cKDTree(np.array([l.split()[1:3] for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt') if l.strip()], float))
FIXED = [('Pier Loom', 516, 73, 34), ('Spindle Towers', 332, -397, 36), ('Hoop Loom', -168, -439, 38)]
X, Z = np.meshgrid(np.arange(-580, 580, 4), np.arange(-580, 580, 4))
P = np.c_[X.ravel(), Z.ravel()].astype(float); P = P[inside(P, POLY)]
t = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(*P.T)
v = (r - R0) / (rim(t) - R0); u = (t - A) / (B - A)
q = np.where(v < .34, np.where(u < .5, 0, 1), np.where(v < .67, np.where(u < .5, 2, 3), 4 + np.clip((u * 4).astype(int), 0, 3)))
d = near.query(P)[0]; inrim = island.sd(P); slope = at(S, P)
edge = cKDTree(dense(np.vstack([POLY, POLY[:1]]), 2)).query(P)[0]
free = (d > 9) & (inrim > 20) & (edge > 21)
for _, x, z, k in FIXED: free &= np.hypot(P[:, 0] - x, P[:, 1] - z) > k

civic, lots = [], []
for k in range(8):
    inq = q == k; c = P[inq].mean(0)
    sp = nd.gaussian_filter(np.zeros(1), 1)
    i = np.where(inq & free)[0]
    key = np.hypot(*(P[i] - c).T) + 120 * slope[i]
    j = i[key.argmin()]; civic.append(dict(q=k, x=P[j, 0], z=P[j, 1]))
for k in range(8):
    inq = q == k
    taken = np.array([[c['x'], c['z']] for c in civic] + [[l['x'], l['z']] for l in lots])
    m = cKDTree(taken).query(P)[0]
    i = np.where(inq & free & (d < 25) & (m > 30))[0]
    w = np.clip(1.25 - slope[i] * 1.6, .25, 1.25) * np.clip(GT.query(P[i])[0] / 11, .3, 1)
    got, m = [], m[i]
    for n in range(12):
        s = (np.minimum(m, 75) * w).argmax(); got.append(P[i[s]]); m = np.minimum(m, np.hypot(*(P[i] - P[i[s]]).T))
    got.sort(key=lambda p: math.atan2(p[1], p[0]) if k >= 4 else -p[0] + .001 * p[1])
    for p in got:
        n = near.query(p)[1]; g = D[n] - p
        lots.append(dict(n=len(lots) + 1, q=k, x=p[0], z=p[1], face=math.atan2(g[1], g[0]), slope=float(at(S, p)[0])))

rng = np.random.default_rng(7)
placed = [(l['x'], l['z'], 8) for l in lots]
for L in lots:
    o = []; a0 = L['face'] + math.pi
    want = int(rng.integers(4, 8))
    for o_ in np.linspace(-1.9, 1.9, 15)[[7, 3, 11, 1, 13, 5, 9, 0, 14, 2, 12, 4, 10, 6, 8]]:
        if len(o) >= want: break
        a = a0 + o_; r = rng.uniform(13.5, 17)
        p = np.array([L['x'] + r * math.cos(a), L['z'] + r * math.sin(a)]); w_, h_ = float(rng.uniform(6.5, 10)), float(rng.uniform(4, 6.5))
        rad = h_ / 2 + 1
        if island.sd(p[None])[0] < 8 or near.query(p)[0] < rad + 2 or GT.query(p)[0] < rad + 2.5 or not inside(p[None], POLY)[0]: continue
        if any(math.hypot(p[0] - x, p[1] - z) < k for _, x, z, k in FIXED): continue
        if any(math.hypot(p[0] - x, p[1] - z) < rad + k for x, z, k in placed): continue
        placed.append((*p, rad)); o.append([*p, w_, h_, float(a + math.pi / 2)])
    L['out'] = o

Z_ = np.array([[l['x'], l['z']] for l in lots]); sep = cKDTree(Z_).query(Z_, 2)[0][:, 1]
shared = []
used = [(x, z, k + 6) for x, z, k in placed if k < 8] + [(l['x'], l['z'], 22) for l in lots] + [(x, z, k) for _, x, z, k in FIXED] + [(c['x'], c['z'], 30) for c in civic]
for c in civic:                                   # halls and stores round each square
    for a in np.linspace(0, 2 * np.pi, 10)[:-1]:
        p = np.array([c['x'] + 23 * math.cos(a), c['z'] + 23 * math.sin(a)])
        if near.query(p)[0] > 6 and GT.query(p)[0] > 5 and all(math.hypot(p[0] - x, p[1] - z) > k + 6 for x, z, k in placed) and island.sd(p[None])[0] > 8 and all(math.hypot(p[0] - l['x'], p[1] - l['z']) > 19 for l in lots):
            shared.append([*p, 11., 7., a + math.pi / 2])
for s in streets:                                 # stalls, sheds and stores line the streets
    p = dense(s['p'], 15); g = np.gradient(p, axis=0); g /= np.hypot(*g.T)[:, None]
    for side in (-1, 1):
        for (x, z), (a, b) in zip(p - side * 10 * np.c_[-g[:, 1], g[:, 0]], g):
            q = np.array([x, z])
            if GT.query(q)[0] < 5.5 or near.query(q)[0] < 7.5 or at(S, q)[0] > .3: continue
            if not inside(q[None], POLY)[0] or island.sd(q[None])[0] < 14: continue
            if any((x - a1) ** 2 + (z - b1) ** 2 < r1 * r1 for a1, b1, r1 in used): continue
            used.append((x, z, 12)); shared.append([x, z, float(rng.uniform(7, 11)), float(rng.uniform(4.5, 6.5)), math.atan2(b, a)])
stats = dict(shared=len(shared), island_m2=ISLAND, city_m2=area(POLY), share=area(POLY) / ISLAND, households=len(lots),
             roofs=len(shared) + len(lots) + sum(len(l['out']) for l in lots), closest=float(sep.min()),
             steepest=float(max(l['slope'] for l in lots)), median_slope=float(np.median([l['slope'] for l in lots])),
             street_m=float(sum(np.hypot(*np.diff(s['p'], axis=0).T).sum() for s in streets)), span_deg=[-121, math.degrees(B)],
             existing=[(n, bool(inside(np.array([[x, z]], float), POLY)[0])) for n, x, z, _ in FIXED])
json.dump(dict(poly=POLY.tolist(), out=island.OUT.tolist(), streets=[dict(kind=s['kind'], w=s['w'], p=s['p'].tolist()) for s in streets],
               civic=civic, shared=shared, lots=lots, stats=stats), open('plan.json', 'w'), default=float)
print(json.dumps(stats, indent=1, default=float))
