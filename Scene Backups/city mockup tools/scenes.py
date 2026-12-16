# Throwaway: the panorama, street views and rim section. Terrain, positions and bearings are the island's own.
import json, math, random, csv, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from homes import load
from art import *
META = {n: json.load(open(f'm3d/out/{n}.json'))['sprite'] for n in range(1, 97)}
def compound(h, seed=0, props=True, figure=True, unit=1.):
    m = META[h['n']]; s = unit / m['ppm']; w = 440 * s
    return f'<image href="m3d/out/{h["n"]}_sprite.png" x="{-w/2:.2f}" y="{-m["base"]*s:.2f}" width="{w:.2f}" height="{w:.2f}"/>', dict(top=(Image.open(f"m3d/out/{h['n']}_sprite.png").getbbox()[1] - m['base']) * s)
import island, render

Q, H_ = load(); PL = json.load(open('plan.json'))
HM = np.fromfile('height.bin', '<f4').reshape(1201, 1201).astype(float)
def hgt(x, z): return nd.map_coordinates(HM, [np.atleast_1d(z) + 600, np.atleast_1d(x) + 600], order=1, mode='nearest')
def hexc(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
GROVES = [l.split() for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt') if l.strip()]
GROVES = [(a[0], float(a[1]), float(a[2])) for a in GROVES]
TC = dict(Parasol=('#e8a24c', '#b5733f'), LaceParasol=('#f0d5d8', '#b98fa5'), Bristlecone=('#9c7a68', '#6d5868'), LoomBanyan=('#c85a62', '#8c3f5c'))

def lantern_svg(night=False):
    glow = '#ffc477' if night else '#fff6dc'
    body = 'M-9 0 C-9 -20 -8 -34 -7 -40 C-8 -48 -18 -54 -18 -68 C-18 -80 -9 -86 0 -90 C9 -86 18 -80 18 -68 C18 -54 8 -48 7 -40 C8 -34 9 -20 9 0Z'
    o = D(body, '#f0b978' if night else '#f8dcb0') + E(0, -67, 10, 15, glow) + E(0, -67, 14, 19, glow, 'opacity=".5"') + R(-3, -40, 6, 40, BARK, 1, 'opacity=".75"')
    for i in (-1, -.66, -.33, 0, .33, .66, 1):
        o += D(f'M{9*i:.1f} 0 C{9*i:.1f} -20 {8*i:.1f} -34 {7*i:.1f} -40 C{8*i:.1f} -48 {18*i:.1f} -54 {18*i:.1f} -68 C{18*i:.1f} -80 {9*i:.1f} -86 0 -90', st='#fff0d8' if not night else '#b98168', w=.7)
    for y, w in ((-84, 11), (-76, 16.5), (-68, 18), (-60, 16), (-52, 11.5), (-44, 8), (-30, 8)):
        o += D(f'M{-w} {y} Q0 {y+4} {w} {y}', st='#fff0d8' if not night else '#b98168', w=.45)
    for a in (-18, -11, 11, 18):
        o += D(f'M{a*.45} -4 Q{a*.8} -1 {a} 3', st=BARK, w=1.6)
    return o + L(0, -90, 0, -99, '#e9c79b', 1.2) + arch(0, 0, 6, 11, '#ffd58a')

# ---------------------------------------------------------------- bird's-eye on the real terrain
def panorama():
    W, HH, F, SK = 2400, 1350, 1440., 285.
    CAM = np.array([395., 232., -790.]); AIM = math.radians(116.5)
    fw = np.array([math.cos(AIM), math.sin(AIM)]); rt = np.array([fw[1], -fw[0]])
    top = Image.open('island_top.jpg').convert('RGB'); K = 2048 / 1240.
    d = ImageDraw.Draw(top); tp = lambda p: [((x + 14 + 620) * K, (620 - (z - 9)) * K) for x, z in p]
    for pad, col in ((4, '#59334f'), (0, '#dcb47f')):
        for s in PL['streets']: d.line(tp(s['p']), fill=col, width=int(s['w'] * K) + pad, joint='curve')
    for l in PL['lots']:
        (x, y), = tp([(l['x'], l['z'])]); d.ellipse((x - 20, y - 20, x + 20, y + 20), fill='#b56a86')
    T = np.asarray(top).astype(float); T = T * .85 + np.array([228, 120, 160]) * .15
    sky = np.linspace(0, 1, HH)[:, None]; hz = SK / HH
    f = np.minimum(sky / hz, 1); f2 = np.clip((sky - hz) / (1 - hz), 0, 1)
    c0, c1, c2 = hexc('#3a98a8'), hexc('#f7e6d0'), hexc('#8dbfc4')
    col = np.where(sky < hz, c0 + (c1 - c0) * f ** 1.2, c1 + (c2 - c1) * (1 - np.cos(np.pi * np.minimum(f2 * 1.2, 1))) / 2); img = np.repeat(col[:, None, :], W, 1)
    depth = np.full((HH, W), 1e9); ybuf = np.full(W, HH, int); xs = (np.arange(W) + .5 - W / 2) / F
    def fill(sel, y0, y1, c, d):
        for k in np.where(sel & (y0 < y1))[0]: img[y0[k]:y1[k], k] = c[k]; depth[y0[k]:y1[k], k] = d
    was = np.zeros(W, bool); d_ = 170.
    while d_ < 1750:
        p = CAM[[0, 2]] + d_ * (fw + xs[:, None] * rt); x, z = p.T
        r = np.hypot(x, z); on = r < np.interp(np.arctan2(z, x), np.r_[island.TH, np.pi], np.r_[island.R, island.R[0]])
        h = hgt(x, z); y = np.clip(SK + (CAM[1] - h) / d_ * F, 0, HH).astype(int)
        u = np.clip(((x + 14 + 620) * K).astype(int), 0, 2047); v = np.clip(((620 - (z - 9)) * K).astype(int), 0, 2047)
        gx = (hgt(x + 3, z) - hgt(x - 3, z)) / 6; gz = (hgt(x, z + 3) - hgt(x, z - 3)) / 6
        lx, lz = -314 - x, 134 - z; n = np.hypot(lx, lz) + 1e-6; shade = np.clip(1.02 - 1.2 * (gx * lx + gz * lz) / n, .68, 1.3)
        haze = min(max((d_ - 500) / 1700, 0), .5); c = T[v, u] * shade[:, None] * (1 - haze) + hexc('#f6cfc6') * haze
        enter = on & ~was
        if enter.any():                                   # the rock and hanging hem under the near rim
            low = np.clip(y + (78 + 26 * np.sin(x * .07) * np.sin(z * .05) + 8 * np.sin(x * .31)) / d_ * F, 0, HH).astype(int)
            y0 = np.maximum(y, 0); y1 = np.minimum(low, ybuf)
            for k in np.where(enter & (y0 < y1))[0]:
                g = np.linspace(0, 1, y1[k] - y0[k])[:, None]; s = .97 + .04 * math.sin(k * .5) * math.sin(k * .13)
                img[y0[k]:y1[k], k] = (hexc('#8c4470') * (1 - g) + hexc('#3b2650') * g) * s; depth[y0[k]:y1[k], k] = d_
            ybuf = np.where(enter, np.minimum(ybuf, y), ybuf)
        fill(on, y, ybuf, c, d_); ybuf = np.where(on, np.minimum(ybuf, y), ybuf); was = on
        d_ += .6 if d_ < 600 else 1.1
    base = Image.fromarray(np.clip(img, 0, 255).astype('uint8')).convert('RGBA'); items = []
    def proj(x, z, h=None):
        rel = np.array([x, z]) - CAM[[0, 2]]; d = rel @ fw; h = float(hgt(x, z)[0]) if h is None else h
        return W / 2 + rel @ rt / d * F, SK + (CAM[1] - h) / d * F, d
    def seen(x, y, d):
        if not (0 <= x < W): return False
        yy = int(min(max(y - 3, 0), HH - 1)); return depth[yy, int(x)] > d - 22
    rng = random.Random(4)
    for r in csv.reader(open('trees.csv')):
        x, z = float(r[1]), float(r[3])
        if island.sd(np.array([[x, z]]))[0] < 8: continue
        a, b, d = proj(x, z)
        if seen(a, b, d): items.append((d, firtree(a, b, (23 if r[0] == 'Fir' else 11) / d * F, '#93a98f' if d > 800 else '#86a579', '#809985')))
    for n, x, z in GROVES:
        a, b, d = proj(x, z); c = TC.get(n, ('#a8bb8b', '#78906b'))
        if seen(a, b, d): items.append((d, parasol(a, b, 8.5 / d * F, c[0], c[1], rng)))
    for i, o_ in enumerate(PL['shared'] + [o for l in PL['lots'] for o in l['out']]):
        a, b, d = proj(o_[0], o_[1]); s = o_[2] / d * F
        if not seen(a, b, d): continue
        c = ('#d4849f', '#a58a50', '#86a579', '#d9784a', '#9b9486')[i % 5]
        items.append((d, P([(a, b), (a + s, b + 2), (a + s * 1.2, b + 3)], INK, 'opacity=".25"') + R(a - s / 2, b - s * .48, s, s * .48, '#c49673') + R(a - s * .12, b - s * .3, s * .24, s * .3, '#ffd58a') + P([(a - s * .64, b - s * .42), (a - s * .3, b - s * .86), (a + s * .3, b - s * .86), (a + s * .64, b - s * .42)], c)))
    for l, h in zip(PL['lots'], H_):
        a, b, d = proj(l['x'], l['z'])
        if seen(a, b, d): items.append((d, G(compound(h, unit=1)[0], a, b, 2.2 * F / d)))
    for c in PL['civic']:                                 # the quarter squares
        a, b, d = proj(c['x'], c['z']); k = F / d; w = 17 * k; h = 14 * k
        o = E(a, b, w * 1.3, w * .4, '#dcb47f') + twist(a, b, a, b - h * 1.3, 3) + D(f'M{a-w} {b-h*.5} Q{a-w*.3} {b-h*.7} {a} {b-h*1.2} Q{a+w*.3} {b-h*.7} {a+w} {b-h*.5} Q{a} {b-h*.72} {a-w} {b-h*.5}Z', QC[c['q']])
        items.append((d, o + L(a - w, b - h * .5, a - w, b, BARK, 2) + L(a + w, b - h * .5, a + w, b, BARK, 2)))
    a, b, d = proj(-314, 134, 10.); items.append((d, E(a, b - 67 * F / d, 130, 130, 'url(#glow)') + G(lantern_svg(), a, b, F / d)))
    a, b, d = proj(-124, 324); k = F / d
    o = twist(a, b, a, b - 34 * k, 9 * k)
    for i, j, w in ((-18, 40, 20), (16, 44, 22), (0, 52, 24), (-5, 37, 26)): o += E(a + i * k, b - j * k, w * k, 6 * k, '#c8646e')
    items.append((d, o))
    a, b, d = proj(0, 0); k = F / d
    col_ = D(f'M{a-62*k} {b} Q{a-24*k} {b-12*k} {a-21*k} {b-70*k} L{a-15*k} 0 L{a+15*k} 0 L{a+21*k} {b-70*k} Q{a+24*k} {b-12*k} {a+62*k} {b}Z', 'url(#col)')
    for i in range(70):
        yy = rng.uniform(0, b); col_ += E(a + rng.uniform(-15, 15) * k, yy, rng.uniform(5, 13) * k, rng.uniform(8, 22) * k, '#fff4ee', 'opacity=".2"')
    items.append((d, col_))
    for nm, x, z, kind in (('pier', 516, 73, 0), ('spindle', 332, -397, 1), ('hoop', -168, -439, 2)):
        a, b, d = proj(x, z); k = F / d
        if kind == 0: o = R(a, b - 10 * k, 42 * k, 2.5 * k, BARK) + ''.join(L(a + i * 9 * k, b - 9 * k, a + i * 9 * k, b + 6 * k, BARK2, 2) for i in range(5)) + P([(a - 7 * k, b - 9 * k), (a, b - 22 * k), (a + 7 * k, b - 9 * k)], '#d4849f')
        if kind == 1:
            o = L(a - 10 * k, b - 14 * k, a + 10 * k, b - 14 * k, BARK, 3)
            for i, c in ((-10, '#d4849f'), (10, '#5766b8')): o += R(a + (i - 4) * k, b - 22 * k, 8 * k, 22 * k, '#efe6da') + ''.join(L(a + (i - 4) * k, b - j * 2.2 * k, a + (i + 4) * k, b - (j + .7) * 2.2 * k, c if j % 3 else BARK, 3) for j in range(10)) + P([(a + (i - 7) * k, b - 21 * k), (a + i * k, b - 33 * k), (a + (i + 7) * k, b - 21 * k)], c)
        if kind == 2: o = E(a, b - 13 * k, 13 * k, 13 * k, 'none', f'stroke="{BARK}" stroke-width="4"') + ''.join(L(a, b - 13 * k, a + 12 * k * math.cos(t), b - 13 * k + 12 * k * math.sin(t), '#f3e3c8', 1) for t in np.linspace(0, 6.28, 12))
        items.append((d, o))
    for i in range(0, len(island.OUT), 22):               # threads hanging off the rim
        x, z = island.OUT[i]
        if math.hypot(x, z) and (x * fw[0] + z * fw[1]) < -120:
            a, b, d = proj(x, z); ln = rng.uniform(15, 55) * F / d
            items.append((d - 5, D(f'M{a} {b} q4 {ln/2} -2 {ln}', st=rng.choice(('#e9d7c0', '#5766b8', '#d4ac7c')), w=1.2)))
    items.sort(key=lambda t: -t[0])
    defs = '<defs><radialGradient id="glow"><stop offset="0" stop-color="#fff8df" stop-opacity=".95"/><stop offset="1" stop-color="#fff8df" stop-opacity="0"/></radialGradient><linearGradient id="col" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4ee" stop-opacity=".35"/><stop offset=".8" stop-color="#f6cfc6" stop-opacity=".9"/><stop offset="1" stop-color="#f6cfc6" stop-opacity=".15"/></linearGradient></defs>'
    base.alpha_composite(Image.open(render.png(defs + ''.join(o for _, o in items), 'pano_fg', W, HH, True)).convert('RGBA').crop((0, 0, W, HH)))
    base.convert('RGB').save('view_city.jpg', quality=90); print('panorama', flush=True)

# ---------------------------------------------------------------- a street in Dye Steps
def street(night=False):
    W, HH, F, Y0 = 2400, 1350, 1500., 760.; EYE = 2.0; rng = random.Random(12); o = ''
    s0, s1, s2 = ('#0b1634', '#1f3f68', '#6c6b9e') if night else ('#3a98a8', '#84cac8', '#f7e6d0')
    fog, grd, grd2, road = ('#5a5088', '#3b2a5e', '#2c2350', '#5d4a69') if night else ('#f6cfc6', '#b95f8b', '#97447c', '#dcb47f')
    o += f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{s0}"/><stop offset=".55" stop-color="{s1}"/><stop offset="1" stop-color="{s2}"/></linearGradient><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{fog}"/><stop offset=".14" stop-color="{grd}"/><stop offset="1" stop-color="{grd2}"/></linearGradient><radialGradient id="glow"><stop offset="0" stop-color="{"#ffc477" if night else "#fff8df"}" stop-opacity=".9"/><stop offset="1" stop-color="{"#ffc477" if night else "#fff8df"}" stop-opacity="0"/></radialGradient></defs>'
    o += R(0, 0, W, Y0 + 2, 'url(#s)') + R(0, Y0, W, HH - Y0, 'url(#g)')
    if night:
        for i in range(260): o += E(rng.uniform(0, W), rng.uniform(0, 520), rng.uniform(.8, 2), rng.uniform(.8, 2), '#f7e6d0', f'opacity="{rng.uniform(.3,.9):.2f}"')
    o += D(f'M0 {Y0} C260 {Y0-90} 420 {Y0-30} 640 {Y0-52} S1000 {Y0-80} 1230 {Y0-40} S1800 {Y0-100} {W} {Y0-34} V{Y0+4} H0Z', '#28315e' if night else '#c690aa')
    for i in range(230):
        x = i * W / 229; o += firtree(x, Y0 - 24 - 24 * math.sin(i * .05) ** 2, rng.uniform(26, 56), '#26345a' if night else '#a3b5a6', '#222c50' if night else '#93a99f')
    cx, cz, lx, lz = -80, -440, -314, 134; a = math.atan2(-cz, -cx) - math.atan2(lz - cz, lx - cx)   # true angle from here
    x = W / 2 + F * math.tan(a); k = F / math.hypot(lx - cx, lz - cz)
    o += E(x, Y0 - 88 * k, 170 if night else 300, 170 if night else 300, 'url(#glow)') + G(lantern_svg(night), x, Y0 - 24, k)
    k = F / math.hypot(cx, cz); cc = '#5a5088' if night else '#f9ded6'
    o += D(f'M{W/2-110} {Y0} Q{W/2-26*k} {Y0-20} {W/2-22*k} {Y0-120} L{W/2-17*k} 0 L{W/2+17*k} 0 L{W/2+22*k} {Y0-120} Q{W/2+26*k} {Y0-20} {W/2+110} {Y0}Z', cc, 'opacity=".5"')
    for i in range(260): o += E(W / 2 + rng.uniform(-18, 18) * k, rng.uniform(0, Y0), rng.uniform(12, 30), rng.uniform(18, 60), '#6f65a0' if night else ('#fff4ee' if i % 3 else '#efc4c4'), 'opacity=".28"')
    p = lambda x, y, z: (W / 2 + x / z * F, Y0 + (EYE - y) / z * F)
    for j in range(34):
        z = 3.4 * 1.1 ** j; pts = [p(x, .22 * math.sin(x * .5 + j), z) for x in np.linspace(-.9 * z, .9 * z, 30)]
        o += D('M' + ' L'.join(f'{a:.0f} {b:.0f}' for a, b in pts), st=('#7b4185', '#d77aa5', '#c86a96')[j % 3], w=min(26, 50 / z), extra='opacity=".3"')
    o += P([p(-2.6, 0, 3), p(-1.8, 0, 120), p(1.8, 0, 120), p(2.6, 0, 3)], road)
    z = 3.2
    while z < 90:
        o += L(*p(-2.4, 0, z), *p(2.4, 0, z), '#8d6849' if not night else '#3b2a5e', max(1, 5 / z)); z *= 1.07
    items = []; lit = []
    rows = [(60, -14.5, 15.5), (49, 8.5, 14.5), (51, -8.3, 21), (54, 9, 23), (55, -9, 30), (58, 8.5, 33), (56, -8, 41), (50, 8.2, 45), (57, -8, 55), (32, 8, 60), (33, -8, 72), (29, 8, 78), (10, -7.5, 92), (3, 7, 98)]
    for n, x, z in rows:
        h = H_[n - 1]; body, g = compound(h, unit=1); X, Y = p(x * 1.45, 0, z); k = .85 * F / z
        items.append((z, G(body, X, Y, k)))
        if night:
            lit.append(E(X, Y - 1.6 * k, 4.5 * k, 3.6 * k, 'url(#glow)', 'opacity=".8"') + E(X, Y - 1.4 * k, .5 * k, .7 * k, '#ffd58a', 'opacity=".8"'))
    for j, z in enumerate((7.5, 11, 16, 23, 32, 43, 58, 76)):
        a, b = p(-3.6, 4.4, z), p(3.6, 4.7, z + .8); o_ = twist(*p(-3.6, 0, z), *a, 200 / z, band=(C[MIX[j]], C[MIX[j + 1]])) + twist(*p(3.6, 0, z + .8), *b, 200 / z, band=(C[MIX[j + 2]], C['c']))
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1.3 / z * F)
        o_ += D(f'M{a[0]} {a[1]} Q{m[0]} {m[1]} {b[0]} {b[1]}', st='#f3e3c8' if not night else '#8a7a9a', w=max(1, 22 / z))
        for i in range(1, 12):
            t = i / 12; x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0]; y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]; s = F / z
            c = C[('b', 's', 'p', 'r', 'g', 'v', 't', 'c')[(i + j * 3) % 8]]
            if j % 3 == 1: o_ += R(x - .16 * s, y, .32 * s, (.5 + .2 * (i % 3)) * s * .8, c, 2)
            elif i % 2: o_ += D(f'M{x} {y} C{x-.22*s} {y+.45*s} {x-.07*s} {y+.6*s} {x} {y+.55*s} C{x+.07*s} {y+.6*s} {x+.22*s} {y+.45*s} {x} {y}', st=c, w=max(1.2, .05 * s))
            if night and i % 4 == 2: lit.append(E(x, y + .1 * s, .5 * s, .5 * s, 'url(#glow)') + E(x, y + .12 * s, .1 * s, .14 * s, '#ffd58a'))
        items.append((z + .4, o_))
    for i, (x, z) in enumerate(((-1.2, 8.5), (1.5, 10.5), (.2, 15), (-1.6, 19), (1.1, 26), (1.6, 27), (-.4, 37), (.9, 52), (-3.2, 12), (3.0, 18))):
        X, Y = p(x, 0, z); s = F / z * .032; items.append((z, P([(X - 6 * s, Y), (X + 6 * s, Y), (X + 38 * s, Y + 9 * s)], INK, 'opacity=".2"') + person(X, Y, C[MIX[i]], s, ('#8a5a46', '#c99272', '#5c3b36', '#e0b494')[i % 4])))
    for i in range(90):
        x = rng.choice((-1, 1)) * rng.uniform(3, 20); z = rng.uniform(5, 70); X, Y = p(x, 0, z); items.append((z, tuft(X, Y, .55 / z * F, rng)))
    items.sort(key=lambda t: -t[0]); fg = ''.join(b for _, b in items)
    if night:
        fg = '<defs><filter id="dk" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values=".30 .04 .02 0 .015  .03 .30 .05 0 .03  .05 .08 .46 0 .10  0 0 0 1 0"/></filter></defs><g filter="url(#dk)">' + fg + '</g>' + ''.join(lit)
    nm = 'view_night' if night else 'view_day'
    Image.open(render.png(o + fg, nm, W, HH)).convert('RGB').save(nm + '.jpg', quality=90); print(nm, flush=True)

# ---------------------------------------------------------------- how the city stands on the rug
def section():
    W, HH = 2400, 1250; rng = random.Random(3)
    o = '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a98a8"/><stop offset=".5" stop-color="#84cac8"/><stop offset=".72" stop-color="#f7e6d0"/><stop offset="1" stop-color="#f6cfc6"/></linearGradient></defs>' + R(0, 0, W, HH, 'url(#s)')
    o += '<defs><radialGradient id="glow"><stop offset="0" stop-color="#fff8df" stop-opacity=".8"/><stop offset="1" stop-color="#fff8df" stop-opacity="0"/></radialGradient></defs>' + E(95, 190, 330, 330, 'url(#glow)') + G(lantern_svg(), 95, 470, 4.2)
    pts = [(0, 560), (200, 520), (420, 575), (640, 535), (880, 600), (1130, 560), (1380, 610), (1600, 590), (1760, 620)]
    xs, ys = np.array(pts, float).T; X = np.arange(0, 1761, 10.); Y = nd.gaussian_filter1d(np.interp(X, xs, ys), 5, mode='nearest')
    gy = lambda x: float(np.interp(x, X, Y)); top = ' L'.join(f'{x:.0f} {y:.0f}' for x, y in zip(X, Y))
    o += D(f'M{top} L1780 700 C1700 830 1560 880 1480 1010 L1300 1250 L0 1250 L0 560Z', '#4a3154')
    for i in range(170):
        x = rng.uniform(0, 1600); y = rng.uniform(gy(x) + 70, 1240)
        if y - 650 < (1760 - x) * 1.1: o += D(f'M{x} {y} q30 {rng.uniform(-20,20)} 70 0', st=rng.choice(('#68466b', '#38264a', '#7a5670')), w=rng.uniform(2, 6))
    o += D(f'M{top}', st='#d4ac7c', w=44) + D(f'M{top}', st='#7d5a58', w=44, extra='stroke-dasharray="5 9"')
    o += G(D(f'M{top}', st='#b95f8b', w=28), 0, -26)
    for x in range(0, 1760, 7):
        o += L(x, gy(x) - 30, x + rng.uniform(-3, 3), gy(x) - 44 - rng.uniform(0, 8), rng.choice(('#d77aa5', '#a4507f', '#e8a8bc')), 3)
    fold = 'M1750 600 C1830 640 1840 730 1816 800 S1900 930 1870 1010 S1920 1120 1905 1190'
    o += D(fold, st='#d4ac7c', w=58) + D(fold, st='#b95f8b', w=32) + D(fold, st='#d77aa5', w=6, extra='stroke-dasharray="12 16"')
    for i in range(14): o += D(f'M{1882+i*4} 1185 q8 30 -6 {50+rng.randint(0,30)}', st=('#e9d7c0', '#5766b8', '#d4ac7c')[i % 3], w=2)
    for n, x in ((3, 310), (15, 575), (26, 830), (41, 1060), (53, 1270), (65, 1465), (83, 1620)):
        b, g = compound(H_[n - 1], unit=14.); s = 1
        o += P([(x + 20, gy(x) - 34), (x + 120, gy(x + 120) - 34), (x + 60, gy(x) - 22)], INK, 'opacity=".3"') + G(b, x, gy(x) - 34, s)
    for n, x, y in ((74, 1920, 700), (93, 2180, 810)):
        b, g = compound(H_[n - 1], unit=14.); t = y + g['top'] + 6
        o += L(1700, gy(1700) - 110, x - 44, t, '#e9d7c0', 3) + L(1700, gy(1700) - 110, x + 44, t, '#5766b8', 3) + G(b, x, y)
    o += twist(1700, gy(1700) - 30, 1715, gy(1700) - 150, 16)
    
    Image.open(render.png(o, 'view_rim', W, HH)).convert('RGB').save('view_rim.jpg', quality=90); print('section', flush=True)

todo = sys.argv[1:] or ['pano', 'day', 'night', 'rim']
if 'pano' in todo: panorama()
if 'day' in todo: street()
if 'night' in todo: street(True)
if 'rim' in todo: section()
