# Throwaway drawing code: every shape is drawn from scratch as SVG.
import math, random

C = dict(t='#4fb3ad', g='#e0ad4c', p='#e58aa8', c='#f3e3c8', b='#3d4f9f', r='#b8453f', w='#fbf7ef', k='#2b2140',
         v='#7a559f', n='#8a5a46', e='#7f9a62', o='#e27a3c', s='#a9cbe0', i='#5060b0')
MIX = 't g p c b r v o e s'.split()
BARK, BARK2, HI, INK = '#80513f', '#593549', '#c49673', '#33203f'
QC = ['#79c7c0', '#e3b75c', '#e79bb0', '#f3e3c8', '#b9d7e8', '#f0ede6', '#d9604f', '#5766b8']

def P(pts, fill, extra=''):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" {extra}/>'
def D(d, fill='none', st=None, w=2, extra=''):
    s = f'stroke="{st}" stroke-width="{w}" stroke-linecap="round"' if st else ''
    return f'<path d="{d}" fill="{fill}" {s} {extra}/>'
def R(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>'
def E(x, y, a, b, fill, extra=''):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{fill}" {extra}/>'
def L(a, b, c, d, st, w=2):
    return f'<path d="M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}" fill="none" stroke="{st}" stroke-width="{w}" stroke-linecap="round"/>'
def G(body, x=0, y=0, s=1, extra=''):
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" {extra}>{body}</g>'

def twist(a, b, c, d, w, col=BARK, band=None, rng=random):
    """a twisted cord post with wrapped bindings"""
    n = math.hypot(c - a, d - b) or 1; ux, uy = (c - a) / n, (d - b) / n; nx, ny = -uy * w / 2, ux * w / 2
    o = [L(a, b, c, d, BARK2, w + 2), L(a, b, c, d, col, w)]
    t = 3.
    while t < n - 3:
        x, y = a + ux * t, b + uy * t
        o.append(L(x + nx - ux * 3, y + ny - uy * 3, x - nx + ux * 3, y - ny + uy * 3, HI, 1.4)); t += w * .65 + 2
    for f, k in zip((.3, .68), band or []):
        x, y = a + ux * n * f, b + uy * n * f
        o.append(L(x - ux * 4, y - uy * 4, x + ux * 4, y + uy * 4, k, w + 3))
    return ''.join(o)

def thatch(top, l, r, y, cols, rng, bow=0, rows=4):
    """thatch in courses between an apex/ridge and the eave"""
    (tl, tr, ty) = top; o = [D(f'M{l} {y} Q{(l + tl) / 2 + bow} {(y + ty) / 2} {tl} {ty} L{tr} {ty} Q{(r + tr) / 2 - bow} {(y + ty) / 2} {r} {y} Z', cols[0])]
    for i in range(rows, 0, -1):
        f = i / rows; yy = ty + (y - ty) * f; a = tl + (l - tl) * f + bow * 2 * f * (1 - f); b = tr + (r - tr) * f - bow * 2 * f * (1 - f)
        n = int((b - a) / 4) + 2
        for j in range(n):
            x = a + (b - a) * j / (n - 1); m = (a + b) / 2
            o.append(L(x - (x - m) * .12, yy - (y - ty) / rows * rng.uniform(.8, 1.15), x + rng.uniform(-2, 2), yy + rng.uniform(1, 7), rng.choice(cols[1:]), rng.uniform(1.2, 2.4)))
    return ''.join(o)

def tuft(x, y, s, rng, col=('#f0a8c4', '#d77aa5', '#f7cbd8')):
    return ''.join(L(x, y, x + rng.uniform(-s, s) * .7, y - rng.uniform(.4, 1.2) * s, rng.choice(col), 1.1) for _ in range(18))

def arch(x, y, w, h, fill, extra=''):
    return D(f'M{x - w / 2} {y} L{x - w / 2} {y - h + w / 2} A{w / 2} {w / 2} 0 0 1 {x + w / 2} {y - h + w / 2} L{x + w / 2} {y} Z', fill, extra=extra)

def win(x, y, r=13, dark=False):
    return E(x, y, r + 3, r + 3, BARK2) + E(x, y, r, r, '#4b3a66' if dark else '#ffd58a') + L(x - r, y, x + r, y, BARK, 2) + L(x, y - r, x, y + r, BARK, 2)

def doorcloth(x, y, w, h, stripes, mark):
    o = arch(x, y, w + 10, h + 6, BARK2) + arch(x, y, w, h, '#f5b86a') + R(x - w / 2, y - h * .72, w, h * .47, QC[mark['q']], 2)
    for i, c in enumerate(stripes):
        o += R(x - w / 2, y - h * .72 + 4 + i * 5, w, 3, c)
    n, cy = mark['n'], y - h * .36      # the household's mark: one knot per figure of its number
    for j in range((n - 1) % 4 + 1):
        o += E(x - 9 + j * 6, cy, 2.3, 2.3, INK)
    for j in range((n - 1) // 4 % 3):
        o += L(x - 8, cy - 5 - j * 4, x + 8, cy - 5 - j * 4, INK, 1.5)
    return o + L(x, y - h * .25, x, y - h * .5, INK, 1)

def person(x, y, col, s=1, skin='#8a5a46'):
    return G(D('M-9 0 L-7 -30 Q-6 -37 0 -37 Q6 -37 7 -30 L9 0 Z', col) + E(0, -43, 5.5, 6, skin) + D('M-5.5 -44 Q0 -53 5.5 -44 Q0 -48 -5.5 -44', INK), x, y, s)

def firtree(x, y, h, col='#86a579', dk='#5f7f63'):
    o = R(x - h * .022, y - h * .2, h * .044, h * .2, BARK2); n = 7
    for i in range(n):
        f = i / n; yb = y - h * (.13 + .77 * f); w = h * .23 * (1 - f * .85)
        o += D(f'M{x - w} {yb + h * .035} Q{x - w * .3} {yb - h * .02} {x} {yb - h * .19} Q{x + w * .3} {yb - h * .02} {x + w} {yb + h * .035} Q{x} {yb - h * .015} {x - w} {yb + h * .035}Z', col if i % 2 else dk)
    return o

def parasol(x, y, h, col, dk, rng):
    o = twist(x, y, x + h * .04, y - h * .7, max(h * .06, 3))
    for a, b, w in ((-.2, .62, .3), (.22, .7, .28), (.02, .86, .33)):
        o += L(x + h * .02, y - h * .5, x + a * h, y - b * h, BARK2, max(h * .025, 1.5))
        o += E(x + a * h, y - b * h, h * w, h * .12, dk) + E(x + a * h, y - b * h - h * .03, h * w * .92, h * .09, col)
    return o

# ---------------------------------------------------------------- the eight kinds of house
def house(h, rng):
    q, st, m, spec = h['q'], h['stripes'], h, {s[0]: s for s in h['specs']}
    big = min(1.16, .82 + h['count'] * .035); w, H = 82 * big * rng.uniform(.92, 1.08), 100 * big * rng.uniform(.92, 1.1)
    bands = [C[rng.choice(MIX)], C[rng.choice(MIX)]]; o = ''; top, eave, hw = -H - 70, -H, w
    skip_win = 'window' in spec
    if q == 0:
        o += D(f'M{-w} 0 C{-w * .6} {-H * .4} {-w * .85} {-H * .8} {-w * .62} {-H} L{w * .62} {-H} C{w * .85} {-H * .8} {w * .6} {-H * .4} {w} 0Z', '#b98168')
        for i in range(8):
            a = -w + i * w / 3.5; o += D(f'M{a * 1.15} 0 C{a * .5} {-H * .35} {a + 26 * (1 if i % 2 else -1)} {-H * .7} {a * .6} {-H}', st=BARK if i % 2 else BARK2, w=6)
        o += thatch((-8, 8, -H - 62), -w * .92, w * .92, -H + 4, ['#78906b', '#9fb688', '#5d7660', '#c0c79a'], rng, 22) + tuft(0, -H - 60, 18, rng, ('#9fb688', '#c0c79a'))
    elif q == 1:
        w *= 1.15; top = -H - 45
        o += D(f'M{-w} 0 L{-w} {-H * .5} Q{-w} {top} 0 {top} Q{w} {top} {w} {-H * .5} L{w} 0Z', '#c9a06a')
        for i in range(-7, 8):
            x = i * w / 8; t = -H * .62 - 40 * (1 - (i / 8) ** 2)
            o += L(x, t, x + 22, t + 40, '#8d6849', 2) + L(x, t, x - 22, t + 40, '#8d6849', 2)
        o += thatch((-w * .3, w * .3, top - 10), -w * .98, w * .98, -H * .7, ['#a58a50', '#d8bb72', '#8b7446', '#ead08c'], rng, 0, 3)
        for f in (1, .5):
            o += D(f'M{-w * f} 0 L{-w * f} {-H * .5} Q{-w * f} {top} 0 {top} Q{w * f} {top} {w * f} {-H * .5} L{w * f} 0', st=BARK, w=10)
            for y in (-20, -H * .45):
                o += R(-w * f - 7, y - 5, 14, 9, bands[0]) + R(w * f - 7, y - 5, 14, 9, bands[1])
        eave, hw = -H * .6, w
    elif q == 2:
        w *= 1.4; top = -H - 25; eave = -H * .62; hw = w * .7
        o += D(f'M{-w} 0 C{-w * .7} {top} {w * .7} {top} {w} 0Z', '#a4507f')
        for i in range(5):
            k = .92 - i * .16
            o += D(f'M{-w * k} -2 C{-w * k * .6} {top * k * .98} {w * k * .75} {top * k} {w * k} -2', st=('#c86a96', '#7b4185', '#e58aa8')[i % 3], w=5)
        o += D(f'M{-w * .52} 0 C{-w * .5} {-H} {w * .5} {-H} {w * .52} 0Z', '#d4ac7c') + D(f'M{-w * .43} 0 C{-w * .4} {-H * .8} {w * .4} {-H * .8} {w * .43} 0Z', '#8c4d5c')
        for i in range(13):
            f = i / 12; x = -w * .49 + w * .98 * f; y = -3 * f * (1 - f) * H * .93
            o += L(x, y - 3, x * .9, y + 7, '#3d4f9f', 2)
        for i in range(7):
            x = rng.uniform(-w * .7, w * .7); o += tuft(x, -.78 * H * (1 - (x / w) ** 2), 13, rng)
    elif q == 3:
        o += R(-w * .72, -H * .85, w * 1.44, H * .85, '#d9b891', 6)
        for i in range(-3, 4):
            o += L(i * w * .22, -H * .85, i * w * .22, 0, '#b98e70', 3)
        top = -H - 72; col = rng.choice(('#d9784a', '#c9586a', '#e0a04c', '#b85f8f'))
        o += twist(0, 0, 0, top - 8, 9, band=bands)
        o += D(f'M{-w * 1.2} {-H * .72} Q{-w * .3} {-H} 0 {top} Q{w * .3} {-H} {w * 1.2} {-H * .72} Q0 {-H * .95} {-w * 1.2} {-H * .72}Z', col)
        for i in range(-5, 6):
            o += D(f'M0 {top} Q{i * w * .06} {-H} {i * w * .22} {-H * .8}', st='#f6cf9a', w=1.2)
        for k in (.3, .55, .8):
            o += D(f'M{-w * 1.1 * k} {top + (H * .4 + 45) * k} Q0 {top + (H * .4 + 70) * k} {w * 1.1 * k} {top + (H * .4 + 45) * k}', st='#8f3f58', w=1.2)
        for s in (-1, 1):
            o += twist(s * w * 1.2, 0, s * w * 1.12, -H * .75, 8, band=bands)
        o += tuft(0, top - 8, 16, rng); eave = -H * .7
    elif q == 4:
        top = -H - 62; o += R(-w, -H, 2 * w, H, '#b9a0a6', 5)
        for i in range(16):
            x = rng.uniform(-w + 5, w - 8); o += R(x, -H, 5, rng.uniform(20, H), C[rng.choice(('b', 's', 'p', 'v', 't'))], 2, 'opacity=".5"')
        o += E(0, -H * .5, H * .56, H * .56, 'none', f'stroke="{BARK}" stroke-width="9"')
        for i in range(12):
            a = i * math.pi / 6; o += L(0, -H * .5, H * .54 * math.cos(a), -H * .5 + H * .54 * math.sin(a), '#e8c79a', 1.3)
        o += thatch((-w * .45, w * .45, top + 14), -w - 14, w + 14, -H + 4, ['#6f6a70', '#9b9486', '#564f62', '#b7ad94'], rng, 6, 3)
        for s in (-1, 1):
            o += twist(s * w * .5, top + 22, s * w * .5, top - 12, 5)
        o += L(-w * .5, top - 10, w * .5, top - 10, BARK2, 2)
        for i in range(6):
            o += R(-w * .45 + i * w * .16, top - 10, 7, rng.uniform(16, 26), C[rng.choice(MIX)], 3)
    elif q == 5:
        tall = 1.25 if spec.get('window') else 1; w *= .62; H *= 1.45 * tall; top = -H - 62; eave = -H; hw = w
        y = 0; col = (C[rng.choice(('p', 'w', 's', 'c', 'v', 't'))], '#efe6da', C[rng.choice(('p', 'g', 'c', 's'))]); o += E(0, -4, w * 1.35, 12, BARK2)
        o += P([(-w * .8, 0), (w * .8, 0), (w, -H * .55), (w * .62, -H), (-w * .62, -H), (-w, -H * .55)], col[1])
        while y > -H + 5:
            f = -y / H; ww = w * ((.8 + .36 * f) if f < .55 else (1 - .84 * (f - .55)))
            o += L(-ww + 2, y - 2, ww - 2, y - 7, col[int(f * 9) % 3], 4) + L(-ww + 3, y, ww - 3, y - 5, '#9a7f8c', .8); y -= 6
        o += thatch((-3, 3, top), -w * .95, w * .95, -H + 4, ['#b66b91', '#eba7c3', '#d4849f', '#f6c6d6'] if rng.random() < .6 else ['#71886a', '#a8bb8b', '#5d7660', '#c0c79a'], rng, 10) + L(0, top, 0, top - 20, BARK, 5)
    elif q == 6:
        w *= 1.05; top = -H - 75; eave = -H
        o += R(-w * .8, -H * .55, w * 1.6, H * .55, '#8f5f72')
        for i in range(19):
            x = -w * .78 + i * w * .0866; o += L(x, -H * 1.02, x, -4, ('#e9d7c0', '#d9604f', '#5766b8')[i % 5 % 3], 1.5)
        for i in range(5):
            o += R(-w * .78, -H * .5 + i * 9, w * 1.56, 5, (C['r'], C['p'], '#7b4185')[i % 3], 2, 'opacity=".8"')
        for s in (-1, 1):
            o += twist(s * w, 0, s * w * .86, -H - 20, 13, band=bands)
        o += twist(-w - 6, -H, w + 6, -H, 9) + R(-w * .75, -H - 32, w * 1.5, 30, '#c08f74', 4)
        for i in (-.45, 0, .45):
            o += arch(i * w, -H - 4, 18, 25, '#ffd58a')
        o += thatch((-w * .7, w * .7, top), -w - 12, w + 12, -H - 25, ['#a94f7d', '#eba7c3', '#7b4185', '#d4849f'], rng, 8, 3)
    else:
        H *= 1.2; top = -H - 58; lift = -42; hw = w; eave = -H
        for x, t in ((-.8, -.6), (-.25, -.4), (.3, .5), (.82, .62)):
            o += twist(x * w, 0, t * w, lift - 8, 7, band=bands)
        o += D(f'M{-w} {lift} Q{-w * 1.06} {-H * .7} {-w * .6} {-H} L{w * .6} {-H} Q{w * 1.06} {-H * .7} {w} {lift} Q0 {lift + 22} {-w} {lift}Z', '#9c7258')
        for i in range(34):
            a = rng.uniform(-w * .85, w * .85); b = rng.uniform(-H * .95, lift)
            o += L(a, b, a + rng.uniform(-30, 30), b + rng.uniform(-9, 9), rng.choice((BARK2, HI, '#b98168')), 2)
        o += thatch((-6, 6, top), -w * .96, w * .96, -H + 6, ['#5f7f63', '#86a579', '#4e6a5c', '#a8bb8b'], rng, 4)
        for i in range(5):
            o += L(26 - i * 2, lift + 5 + i * 9, 46 - i * 2, lift + 5 + i * 9, HI, 2.5)
        o += L(30, lift, 16, 0, BARK, 3) + L(48, lift, 34, 0, BARK, 3)
    if not skip_win:
        yw = {1: -H * .5, 2: -H * .28, 3: -H * .5, 5: -H * .72, 6: -H * .3, 7: -H * .68}.get(q, -H * .62)
        o += win(-w * .5, yw, 10) if q not in (2, 5) else win(0 if q == 5 else -w * .7, yw, 11)
        if h['count'] > 4 and q not in (2, 5):
            o += win(w * .5, yw, 10)
        if h['count'] > 5 and q == 5:
            o += win(0, yw * .68, 11)
    dy = -36 if q == 7 else 0
    doors = int(spec['door'][1]) if 'door' in spec else 1
    for i in range(doors):
        o += doorcloth((i - (doors - 1) / 2) * 40, dy, 28, 56, st if doors == 1 else [C[('r', 'b', 'g')[i]]] * 3, m)
    return o, dict(top=top, eave=eave, w=w, hw=hw, H=H)

# ---------------------------------------------------------------- the things from each story
def item(k, c, i, rng):
    n = C['n']
    if k == 'jar': return D('M-4 -22 L4 -22 Q11 -14 8 0 L-8 0 Q-11 -14 -4 -22Z', c) + R(-5, -26, 10, 5, BARK2, 2) + L(-7, -10, 7, -10, HI)
    if k == 'pot': return D('M-15 -20 L15 -20 Q19 0 0 0 Q-19 0 -15 -20Z', c) + E(0, -20, 15, 4, INK) + D('M-9 -26 q6 -10 0 -19 M5 -27 q7 -9 1 -17', st='#f7e6d0', w=1.5)
    if k == 'vat': return D('M-24 -26 L24 -26 L20 0 L-20 0Z', BARK) + L(-22, -8, 22, -8, HI, 3) + E(0, -27, 24, 7, BARK2) + E(0, -27, 20, 5, c)
    if k in ('chair', 'upchair'):
        b = L(-7, 0, -7, -38, c, 4) + L(8, 0, 8, -18, c, 4) + R(-9, -21, 20, 5, c) + L(-7, -32, 1, -31, c, 3)
        return G(b, 0, -40 if k == 'upchair' else 0, 1 if k == 'chair' else -1) if k == 'upchair' else (f'<g transform="scale({-1 if i % 2 else 1} 1)">{b}</g>')
    if k == 'stool': return R(-9, -17, 18, 5, c, 2) + L(-6, -13, -8, 0, BARK, 3) + L(6, -13, 8, 0, BARK, 3)
    if k in ('table', 'bench'): return R(-38, -28 if k == 'table' else -17, 76, 6, HI, 2) + L(-30, -22 if k == 'table' else -12, -32, 0, BARK, 4) + L(30, -22 if k == 'table' else -12, 32, 0, BARK, 4) + (E(-10, -31, 6, 3, C['c']) + E(12, -31, 6, 3, C['r']) if k == 'table' else '')
    if k == 'cradle': return D('M-20 -22 Q-20 -4 0 -4 Q20 -4 20 -22Z', c) + D('M-18 -22 Q-14 -38 4 -34 L-2 -22Z', C['p']) + D('M-18 0 Q0 -6 18 0', st=BARK2, w=3)
    if k == 'bed': return R(-24, -17, 48, 10, c, 3) + R(-22, -22, 14, 8, C['w'], 4) + L(-22, -8, -22, 0, BARK, 4) + L(22, -8, 22, 0, BARK, 4) + L(-24, -15, -24, -30, BARK, 4)
    if k == 'boot': return D('M-5 -19 L3 -19 L3 -7 Q11 -6 11 0 L-5 0Z', c)
    if k == 'cup': return R(-6, -11, 12, 11, c, 3) + D('M6 -8 q6 3 0 5', st=c, w=2)
    if k == 'basket':
        return D('M-14 -18 L14 -18 L10 0 L-10 0Z', c) + L(-11, -6, 11, -6, BARK2) + L(-12, -12, 12, -12, BARK2) + D('M-12 -18 Q0 -38 12 -18', st=BARK, w=2.5) + ''.join(E(-7 + j * 7, -19, 4, 4, '#8f2742') for j in range(3))
    if k == 'coil': return ''.join(E(0, -4 - j * 5, 17 - j, 6, 'none', f'stroke="{c}" stroke-width="4"') for j in range(4))
    if k == 'sack': return D('M-18 0 Q-26 -22 -8 -36 L8 -36 Q26 -22 18 0Z', c) + L(-9, -31, 9, -31, BARK, 3) + E(-4, -15, 3, 5, '#cdbfc4') + E(5, -11, 3, 5, '#cdbfc4')
    if k == 'sheaf': return ''.join(L(j * 2, 0, j * 5, -70 + abs(j) * 3, c if j % 2 else '#f7cbd8', 2) for j in range(-5, 6)) + R(-9, -24, 18, 6, C['g'])
    if k == 'stump': return D('M-12 -18 L12 -18 L16 0 L-16 0Z', BARK) + E(0, -18, 12, 4, HI) + (D('M-14 -10 Q0 -46 14 -10', st=C['g'], w=1.5) if i else '')
    if k == 'tree': return R(-7, -10, 14, 10, HI, 2) + G(firtree(0, -8, 34), 0, 0)
    if k == 'flower': return L(0, 0, (i % 3 - 1) * 3, -18, C['e'], 2) + ''.join(E(5 * math.cos(a), -20 + 5 * math.sin(a), 3, 3, c) for a in (0, 1.26, 2.5, 3.77, 5.03)) + E(0, -20, 2.5, 2.5, '#fff3d8')
    if k == 'box': return R(-13, -28, 26, 26, c, 3) + P([(-17, -28), (0, -42), (17, -28)], BARK) + E(0, -14, 4, 4, INK)
    if k == 'toy': return E(0, -8, 7, 8, c) + E(0, -20, 6, 6, c) + E(-5, -25, 2.5, 3, c) + E(5, -25, 2.5, 3, c) + L(-3, -11, 3, -7, C['r'], 1.8)
    if k == 'spade': return L(0, -44, 0, -12, BARK, 3) + D('M-7 -14 L7 -14 L5 -3 L0 1 L-5 -3Z', '#a99fa8') + L(-5, -44, 5, -44, BARK, 3)
    if k == 'broom': return L(3, -48, -1, -14, BARK, 3) + P([(-4, -16), (4, -16), (9, 0), (-10, 0)], c)
    if k == 'comb': return R(-11, -28, 22, 8, BARK, 3) + ''.join(L(j * 4, -20, j * 4, -3, c if c != n else HI, 1.3) for j in range(-2, 3))
    if k == 'post': return twist(0, 0, 0, -62, 6, band=[c, c])
    if k == 'ladder': return L(-9, 0, -1, -96, BARK, 3) + L(9, 0, 15, -96, BARK, 3) + ''.join(L(-8 + j, -12 * j - 8, 9 + j * .8, -12 * j - 8, HI, 2.5) for j in range(8))
    if k == 'wheel':
        return E(0, -27, 22, 22, 'none', f'stroke="{c if c != C["w"] else BARK}" stroke-width="4"') + ''.join(L(0, -27, 21 * math.cos(a), -27 + 21 * math.sin(a), HI, 1.5) for a in [j * math.pi / 4 for j in range(8)]) + L(0, -27, -14, 0, BARK, 3) + L(0, -27, 14, 0, BARK, 3) + E(26, -24, 7, 9, C['w'])
    if k == 'drum': return R(-15, -24, 30, 24, c, 5) + E(0, -24, 15, 5, C['c']) + D('M-15 -20 L-7 -2 L0 -20 L8 -2 L15 -20', st=C['c'], w=1.5)
    if k == 'pool': return E(0, -3, 44, 13, BARK2) + E(0, -5, 38, 9, c) + D('M-24 -6 q10 -4 20 0 t20 0', st='#d8f5ee', w=1.5)
    if k == 'cart': return R(-32, -36, 56, 18, BARK) + L(24, -30, 48, -14, BARK, 3) + E(-8, -14, 14, 14, 'none', f'stroke="{BARK2}" stroke-width="5"') + R(-26, -44, 36, 11, C['r'], 4)
    if k == 'oven': return D('M-28 0 Q-28 -46 0 -46 Q28 -46 28 0Z', '#c98f70') + arch(0, 0, 22, 24, INK) + arch(0, 0, 14, 14, '#f5a24f')
    if k == 'shelf': return R(-22, -56, 44, 56, BARK2, 2) + ''.join(R(-19, -53 + j * 18, 38, 14, INK) + ''.join(E(-11 + l * 11, -43 + j * 18, 4, 4, C[MIX[(j * 3 + l) % 10]]) for l in range(3)) for j in range(3))
    if k == 'beam': return twist(0, 0, 0, -78, 6) + L(-30, -72, 30, -80, BARK, 4) + L(-30, -72, -30, -44, HI) + L(30, -80, 30, -52, HI) + D('M-42 -44 h24 l-5 9 h-14Z', C['g']) + D('M18 -52 h24 l-5 9 h-14Z', C['g'])
    if k == 'fence': return ''.join(twist(j * 18, 0, j * 18, -34, 4) for j in range(-3, 4)) + L(-54, -26, 54, -26, HI, 3) + L(-54, -12, 54, -12, HI, 3)
    if k == 'hoist': return twist(-8, 0, -8, -125, 8) + L(-8, -120, 40, -120, BARK, 6) + E(36, -114, 8, 8, c if c != n else C['g']) + L(40, -110, 40, -40, HI, 1.5) + R(31, -42, 18, 14, C['w'], 5)
    if k == 'rod': return L(-4, 0, 26, -112, BARK, 3) + L(26, -112, 42, -20, c if c != n else C['w'], 1.6) + E(42, -18, 3.5, 5, c)
    if k == 'plumb': return L(-20, -110, 10, -110, BARK, 4) + L(8, -110, 8, -20, C['w'], 1.5) + E(8, -15, 7, 7, c)
    if k == 'needle': return G(L(-14, 0, 18, -100, '#d8d0d8', 5) + E(16, -94, 2, 6, INK) + D('M17 -94 q30 30 -4 80', st=C['r'], w=1.5), 0, 0, 1, '') if i % 2 == 0 else G(L(14, 0, -18, -100, '#d8d0d8', 5), 0, 0)
    if k == 'scope': return L(-12, 0, 0, -38, BARK, 3) + L(12, 0, 0, -38, BARK, 3) + L(-16, -28, 20, -54, c, 10) + L(16, -51, 22, -55, INK, 8)
    if k == 'horn': return D('M-26 -30 Q10 -30 30 -54 L34 -10 Q10 -24 -26 -22Z', c) + E(32, -32, 6, 22, BARK2) + L(-5, -24, -9, 0, BARK, 4)
    if k == 'step': return R(-26 + i * 6, -8 - i * 8, 52 - i * 12, 8, c) + L(-3, -2 - i * 8, 3, -5 - i * 8, INK, 1.5)
    if k == 'slate': return R(-14, -36, 28, 24, BARK, 2) + R(-11, -33, 22, 18, INK if c != C['c'] else c) + D('M-8 -28 h12 M-8 -23 h16 M-8 -19 h7', st='#d8d0e0' if c != C['c'] else C['r'], w=1.3) + L(-8, -12, -10, 0, BARK, 2) + L(8, -12, 10, 0, BARK, 2)
    if k == 'case': return R(-16, -54, 32, 54, BARK2, 3) + R(-12, -50, 24, 30, '#ffd58a') + E(0, -35, 7, 11, '#96909c') + L(-4, -40, 4, -30, '#5e5868', 1.5)
    if k == 'flap': return D('M-18 0 L14 0 Q18 -26 -4 -32 Q-2 -14 -18 0Z', '#d4ac7c') + D('M-4 -32 Q22 -30 24 -4', st='#c86a96', w=6)
    if k == 'knot': return D('M0 -22 C-18 -34 -18 -2 0 -16 C18 -2 18 -34 0 -22 M0 -16 L-6 0 M0 -16 L6 0', st=c, w=3)
    raise KeyError(k)

GROUND = set('jar pot vat chair stool table bench cradle bed boot cup basket coil sack sheaf stump tree flower box toy spade broom comb post ladder wheel drum pool cart oven shelf beam fence hoist rod plumb needle scope horn step slate case flap knot'.split())
SPAN = dict(jar=19, pot=38, vat=50, chair=24, stool=21, table=82, bench=80, cradle=44, bed=54, boot=17, cup=16, basket=30, coil=36, sack=40, sheaf=30, stump=34, tree=24, flower=15, box=32, toy=17, spade=16, broom=19, comb=26, post=20, ladder=26, wheel=56, drum=34, pool=90, cart=84, oven=60, shelf=48, beam=86, fence=112, hoist=60, rod=44, plumb=36, needle=30, scope=44, horn=70, step=0, slate=34, case=36, flap=40, knot=20)

def special(s, g, h, rng):
    k, n, col, odd = s; w, top, eave, H, hw = g['w'], g['top'], g['eave'], g['H'], g['hw']; o = ''
    def cc(i):
        if col == 'm': return C[MIX[(i * 7 + h['n']) % len(MIX)]]
        return C[odd] if odd and i == n - 1 else C[col]
    def line(y=-96, a=-232, b=-70):
        return twist(a, 0, a, y, 4) + twist(b, 0, b, y, 4) + D(f'M{a} {y} Q{(a + b) / 2} {y + 20} {b} {y}', st=C['c'], w=1.5)
    if k in ('cloth', 'glove', 'hank', 'pipe'):
        for row in range((n - 1) // 6 + 1):
            y = -78 - row * 34; m = min(6, n - row * 6); o += line(y)
            for i in range(m):
                t = (i + 1) / (m + 1); x = -232 + 162 * t; yy = y + 40 * t * (1 - t); c = cc(row * 6 + i)
                if k == 'cloth': o += R(x - 9, yy, 18, 25, c, 2) + L(x - 9, yy + 8, x + 9, yy + 8, '#d7c5c0', 1)
                if k == 'glove': o += R(x - 5, yy + 2, 10, 20, c, 4) + E(x - 6, yy + 14, 3, 5, c)
                if k == 'hank': o += D(f'M{x} {yy} C{x - 15} {yy + 30} {x - 4} {yy + 38} {x} {yy + 34} C{x + 4} {yy + 38} {x + 15} {yy + 30} {x} {yy}', st=c, w=4)
                if k == 'pipe': o += L(x, yy + 2, x, yy + 12 + (row * 6 + i) * 4, c, 5) + E(x, yy + 9, 1.3, 1.3, INK)
    elif k == 'lamp':
        if n == 1:
            o += twist(w + 24, 0, w + 24, -92, 4) + L(w + 24, -90, w + 40, -90, BARK, 3) + E(w + 40, -72, 26, 26, '#ffd58a', 'opacity=".28"') + E(w + 40, -74, 10, 14, '#ffd58a')
        for i in range(n if n > 1 else 0):
            t = i / (n - 1)
            if h['q'] == 5: x, y = math.sin(i * 1.05) * w * .7, -30 - t * (H - 35)
            else: x, y = -w - 45 + t * (2 * w + 90), eave + 22 + 70 * t * (1 - t)
            r = 11 - t * 5 if h['n'] == 94 else 6
            o += E(x, y, r * 2.4, r * 2.4, '#ffd58a', 'opacity=".25"') + E(x, y, r, r * 1.3, '#f3dfae' if (odd and i < n - 1) else '#ffd58a', f'stroke="{BARK2}" stroke-width="1.5"')
    elif k == 'bell':
        for i in range(n):
            x = -w - 14 + (2 * w + 28) * (i + .5) / n if n > 1 else -w - 26; y = eave + 12
            if n == 1: o += twist(x, 0, x, y - 12, 4)
            o += L(x, y - 12, x, y, HI, 1.5) + D(f'M{x - 8} {y + 14} Q{x - 7} {y} {x} {y} Q{x + 7} {y} {x + 8} {y + 14}Z', cc(i)) + E(x, y + 16, 2.5, 2.5, INK)
    elif k in ('flag', 'bunting'):
        if k == 'bunting':
            o += D(f'M{-w - 60} {eave} Q0 {eave + 40} {w + 60} {eave - 10}', st=C['c'], w=1.5)
            for i in range(11):
                t = i / 10; x = -w - 56 + (2 * w + 108) * t; y = eave + 70 * t * (1 - t) - 8 * t; o += P([(x - 8, y), (x + 8, y), (x, y + 18)], C[MIX[i % 10]])
        else:
            for i in range(n):
                x = -w - 18 - i * 22 if i % 2 else w + 18 + i * 22
                o += twist(x, 0, x, top + 30 + i * 8, 4) + D(f'M{x} {top + 32 + i * 8} q22 8 34 -2 q-4 22 2 38 q-18 8 -36 -2Z', cc(i))
    elif k in ('patch', 'fluff', 'mark', 'hat', 'seam', 'gap', 'half', 'darn', 'chain', 'window', 'rope', 'ring', 'kite', 'swing', 'net', 'bridge', 'windwheel'):
        if k == 'patch':
            a, b = (-hw * .72, -H * (.9 if h['q'] not in (2, 7) else .6)); m = math.ceil(n / 3)
            for i in range(n):
                x = a + (i % m) * (hw * 1.44 / m); y = b + (i // m) * 18 + rng.uniform(-3, 3)
                o += R(x, y, hw * 1.2 / m + 4, 15, cc(i), 2, f'stroke="{C["r"] if i == 8 and h["n"] == 49 else C["c"]}" stroke-width="{4 if i == 8 and h["n"] == 49 else 1}"')
                if h['n'] == 4: o += L(x + 5, y + 12, x + 4, y + 3, C['w']) + L(x + 9, y + 12, x + 10, y + 2, C['w']) + L(x + 13, y + 12, x + 15, y + 4, C['w'])
        if k == 'fluff':
            for i in range(n):
                t = i / max(n - 1, 1); x = -hw + 2 * hw * t; y = eave * (.5 + 2 * t * (1 - t)) if h['q'] == 2 else eave + rng.uniform(0, H * .5)
                o += L(x, y, x + rng.uniform(-3, 3), y + 15, C[MIX[i % 10]], 2) if col == 'r' else E(x, y, rng.uniform(4, 8), 4, C['w'], 'opacity=".9"')
        if k == 'mark':
            for i in range(n): o += L(hw * .22, -12 - i * 7, hw * .72, -12 - i * 7, C[col], 2.5)
        if k == 'hat':
            for i, c in enumerate(('k', 'r', 'c')):
                x = 36 + i * 26; o += L(x, -78, x + 22, -78, C[c], 4) + D(f'M{x + 4} -78 q0 -18 7 -18 q8 0 8 18Z', C[c]) + L(x + 11, -80, x + 11, -70, BARK, 2)
        if k == 'seam':
            for i in range(12):
                y = eave + (top - eave) * i / 11; o += L(-7, y, 7, y - 6, C['b']) + L(7, y, -7, y - 6, C['b'])
        if k == 'gap': o += P([(8, top + 8), (34, top + 22), (26, top + 50), (4, top + 30)], INK) + L(6, top + 12, 30, top + 46, HI) + L(30, top + 22, 8, top + 34, HI)
        if k == 'half': o += R(-hw + 3, eave + 4, hw - 3, H - 4, '#f0d545', 3, 'opacity=".75"') + R(0, eave + 4, hw - 3, H - 4, '#e0873c', 3, 'opacity=".75"') + doorcloth(0, 0, 28, 56, h['stripes'], h)
        if k == 'darn':
            x, y = -hw * .48, -34; o += E(x, y, 22, 18, INK)
            for i in range(-4, 5): o += L(x + i * 5, y - 16, x + i * 5, y + 16, C['g'], 2) + L(x - 19, y + i * 4, x + 19, y + i * 4, C['p'], 1.4)
        if k == 'chain':
            for i in range(14): o += E(-hw + i * hw * 2 / 13, -62 + math.sin(i) * 3, 10, 6, 'none', f'stroke="{C[col]}" stroke-width="3"')
        if k == 'window':
            for i in range(n): o += win(0 if h['q'] == 5 else -w * .7 + i * w * .42, -62 - i * (H - 70) / n if h['q'] == 5 else -24 - 22 * i, 7.5 if n > 5 else 11)
        if k == 'rope':
            for i in range(n):
                x = -w - 10 - i * 16; o += D(f'M{-w * .6} {eave} Q{x} {eave / 2} {x - 24} 0', st=C[col], w=3)
                for j in (.3, .5, .7): o += E(-w * .6 + (x - w * .0 + w * .6) * j * 1.05, eave * (1 - j), 4, 4, C[col])
        if k == 'ring': o += E(0, top * .74, 50, 10, 'none', f'stroke="{C[col]}" stroke-width="5"') + person(-12, top * .74, C['v'], .7) + person(14, top * .74, C['g'], .7)
        if k == 'kite':
            for i in range(n):
                x = -200 + i * 78; y = top - (12 if i % 2 else 48); o += L(0, top + 10, x, y + 18, C['c'], 1) + P([(x, y - 20), (x + 15, y), (x, y + 22), (x - 15, y)], cc(i)) + E(x, y, 7, 4, C['w']) + E(x, y, 2.5, 2.5, INK)
        if k == 'swing':
            x = -w - 52; o += twist(x - 30, 0, x - 18, -122, 5) + twist(x + 30, 0, x + 18, -122, 5) + L(x - 24, -118, x + 24, -118, BARK, 5) + L(x - 12, -115, x - 12, -42, HI) + L(x + 12, -115, x + 12, -42, HI) + R(x - 16, -45, 32, 7, cc(0), 2)
        if k == 'net':
            a, b = w + 12, w + 100; c = C[col]
            o += twist(a, 0, a, -80, 4) + twist(b, 0, b, -80, 4)
            for i in range(10):
                x = a + (b - a) * i / 9; o += L(x, -76, a + (b - a) * ((i + 3) % 10) / 9, -14, c, 1.4) + L(x, -76, a + (b - a) * ((i + 7) % 10) / 9, -14, c, 1.4)
            o += D(f'M{a} -76 Q{(a + b) / 2} -62 {b} -76 M{a} -14 Q{(a + b) / 2} -4 {b} -14', st=c, w=3)
        if k == 'bridge':
            y = -H * .6; o += twist(w * .7, y, 222, y + 6, 8) + twist(218, 0, 218, y - 30, 10)
            for i in range(8): o += L(w + i * 22, y, w + i * 22, y - 22, HI, 2)
            o += G(item('box', C['r'], 0, rng), 150, y + 38, 1.1)
        if k == 'windwheel':
            x, y = w * .8, top + 10; o += twist(x, eave, x, y, 4)
            for i in range(6):
                a = i * math.pi / 3; o += P([(x, y), (x + 36 * math.cos(a), y + 36 * math.sin(a)), (x + 28 * math.cos(a + .5), y + 28 * math.sin(a + .5))], C[col])
    elif k == 'upchair':
        o += L(-w - 80, eave + 8, -w * .4, eave + 8, BARK, 6)
        for i in range(n):
            o += G(G(item('chair', cc(i), i, rng), 0, 0, 1), -w - 62 + i * 38, eave + 10, 1).replace('<g transform="scale(1 1)">', '<g transform="scale(1 -1)">').replace('<g transform="scale(-1 1)">', '<g transform="scale(-1 -1)">')
    else:
        raise KeyError(k)
    return o

def compound(h, seed=0, props=True, figure=True):
    rng = random.Random(h['n'] * 97 + seed); body, g = house(h, rng); back, front = '', ''
    g0 = [s for s in h['specs'] if s[0] in GROUND]; side = -1; used = {-1: 0, 1: 0}
    others = [s for s in h['specs'] if s[0] not in GROUND and s[0] != 'door']
    hung = any(s[0] in ('cloth', 'glove', 'hank', 'pipe', 'swing') for s in others)
    if hung: side = 1
    for s in (g0 if props else []):
        k, n, col, odd = s; sp = SPAN[k]; per = max(1, min(n, int(150 / max(sp, 1)))); rows = math.ceil(n / per)
        width = per * sp; mid = side * (max(g['w'] * .8, 52) + 14 + width / 2 + used[side]); mid = max(-224 + width / 2, min(224 - width / 2, mid))
        if k == 'step': mid = side * 150; per, rows = n, 1
        for i in range(n):
            c = (C[MIX[i * 3 % 10]] if col == 'm' else C[odd] if odd and i == n - 1 else C[col])
            x = mid + ((i % per) - (min(per, n) - 1) / 2) * sp; y = 10 + (i // per) * 17
            if h['n'] == 80: y -= i * 3
            front += G(item(k, c, i, rng), x, y)
        used[side] += width * .5; side = -side
    for s in (others if props else []):
        o = special(s, g, h, rng)
        if s[0] in ('flag', 'net', 'bridge', 'windwheel', 'kite'): back += o
        else: front = o + front
    p = person(g['w'] * .55 + 12, 14, C[MIX[h['n'] % 10]], 1, ('#8a5a46', '#c99272', '#5c3b36', '#e0b494')[h['n'] % 4]) if figure else ''
    shade = P([(g['w'] * .3, 0), (g['w'] + 70, 16), (g['w'] + 10, 24), (-g['w'] * .7, 8)], INK, 'opacity=".22"')
    return back + shade + body + front + p, g
