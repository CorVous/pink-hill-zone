# Throwaway: turns the renders into upload images, house boards and updated copies of the older boards.
import json, os, re, sys
from html import escape as e
from PIL import Image
from homes import load
from board import write, SERIF
import art

Q, H = load()
M = {h['n']: json.load(open(f"m3d/out/{h['n']}.json")) for h in H}
P = json.load(open('plan.json'))
LET = 'ABCDEFGH'
URL = 'CANVAS_LINK'
BUILD = ['No two alike, all of one kind: roots grip the pools, leaves catch the fog, and walls are root and wicker.',
         'No two alike, all of one kind: bound cord bundles bend into whatever each household needs, under gold bristlecone.',
         'No two alike, all of one kind: each lifts, digs, folds or heaps the rug in its own way, hemmed in root and cord.',
         'No two alike, all of one kind: things slung, knotted and tensioned from posts and nets, open to the market.',
         'No two alike, all of one kind: bent bristlecone hoops, stained boards and racks, each coloured by its own vat.',
         'No two alike, all of one kind: everything stands on a spindle\'s logic of shaft, winding and whorl, capped in muhly.',
         'No two alike, all of one kind: posts, warps and stitches at the hem. Five of them stand on the rim or hang over it.',
         'No two alike, all of one kind: nests, stilts, rods and hoists. Six of them stand on the rim or hang over it.']
MAT = ['Root, wicker and skein-parasol leaf', 'Cord bundle, reed and gold bristlecone', 'Lifted rug, root and pink pile', 'Living mast, split stem and cord net',
       'Bent bristlecone, stained board and reed', 'Wound cord, whorl wood and pink muhly', 'Loom post, warp cord and dyed muhly', 'Stilt bark, woven nest and fir bough']
name = lambda h: f"House-{h['n']:02d}"


def images():
    os.makedirs('up', exist_ok=True)
    os.makedirs('up2', exist_ok=True)
    for h in H:
        n = h['n']
        o = Image.new('RGB', (1200, 1360), '#22173d')
        o.paste(Image.open(f'm3d/out/{n}_hero.png').convert('RGB'), (0, 0))
        for kind, x, bg in (('cut', 0, '#392a52'), ('plan', 600, '#2b1f45')):
            im = Image.open(f'm3d/out/{n}_{kind}.png').convert('RGBA')
            b = Image.new('RGBA', im.size, bg)
            b.alpha_composite(im)
            o.paste(b.convert('RGB'), (x, 900))
        o.save(f'up2/h{n:02d}.jpg', quality=89)
    for q in range(8):
        hs = [h for h in H if h['q'] == q]
        for r in range(3):
            o = Image.new('RGB', (2080, 370))
            for i, h in enumerate(hs[r * 4:r * 4 + 4]):
                im = Image.open(f"m3d/out/{h['n']}_hero.png").convert('RGB').resize((520, 390), Image.LANCZOS).crop((0, 12, 520, 382))
                o.paste(im, (i * 520, 0))
            o.save(f'up2/q{q}r{r}.jpg', quality=89)


def labels(m):
    """leader labels pinned to the nearer side, never overlapping"""
    side = {0: [], 1: []}
    for t, (u, v) in m['labels']:
        x = min(max(u * 1200, 8), 1192)
        y = min(max((1 - v) * 900, 8), 892)
        side[int(x >= 600)].append([y, x, t])
    o = line = ''
    for s, L in side.items():
        L.sort()
        ys = []
        for y, x, t in L:
            ys.append(max(min(y - 70, 780), (ys[-1] + 58) if ys else 22))
        for (y, x, t), ly in zip(L, ys):
            w = int(len(t) * 10.4 + 30)
            bx = 1176 - w if s else 24
            ex = bx + 14 if x < bx else bx + w - 14 if x > bx + w else x
            line += (f'<path d="M{x:.0f} {y:.0f}L{ex:.0f} {ly + 21:.0f}" stroke="#f7e6d0" stroke-width="2"></path>'
                     f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#22173d" stroke="#f7e6d0" stroke-width="3"></circle>')
            o += (f'<div style="position:absolute;left:{bx}px;top:{ly:.0f}px;width:{w}px;height:42px;box-sizing:border-box;border-radius:4px;background:#22173d;'
                  f'display:flex;align-items:center;justify-content:center;white-space:nowrap;font-size:20px">{e(t)}</div>')
    return f'<svg width="1200" height="900" viewBox="0 0 1200 900" style="position:absolute;left:0;top:0">{line}</svg>{o}'


def house_board(h, A):
    n = h['n']
    m = M[n]
    c = art.QC[h['q']]
    ties = ', '.join(f'<a href="{URL}#artboard-House-{t:02d}">{t} {e(H[t - 1]["name"])}</a>' for t in h['ties']) or 'Keeps to itself'

    def part(t, body, col='#f7e6d0'):
        return (f'<div style="display:flex;flex-direction:column;gap:5px"><div style="font-size:18px;font-weight:700;color:#e3b75c">{t}</div>'
                f'<div style="font-size:22px;line-height:1.36;color:{col}">{body}</div></div>')
    scale = ''
    for kind, x, cap in (('cut', 0, 'Cut open'), ('plan', 600, 'Plan')):
        px = m[kind]['ppm']
        k = next((v for v in (5, 2, 1) if v * px < 190), 1)
        scale += (f'<div style="position:absolute;left:{x + 18}px;top:914px;padding:5px 12px;border-radius:4px;background:#22173d;font-size:18px;font-weight:700">{cap}</div>'
                  f'<div style="position:absolute;left:{x + 582 - k * px:.0f}px;top:1334px;width:{k * px:.0f}px;height:7px;background:#f7e6d0"></div>'
                  f'<div style="position:absolute;left:{x + 502}px;top:1302px;width:80px;text-align:right;font-size:18px;font-weight:700"><span style="padding:3px 9px;border-radius:4px;background:#22173d">{k} m</span></div>')
    w, d, t = m['dim']
    drop = f', {-m["low"]:.0f} m of it below the hem' if m['low'] < -1.5 else ''
    title = f"{n}. {h['name']}"
    write(name(h), title, 1920, 1360, f'''display:flex;overflow:hidden">
<div style="position:relative;flex:none;width:1200px;height:1360px"><img src="/_blob/{A[f"h{n:02d}"]}" alt="{e(h['name'])}: {e(m['form'])}, with a cutaway and floor plan" style="display:block;width:1200px;height:1360px">{labels(m)}{scale}</div>
<div style="flex:1;min-width:0;box-sizing:border-box;padding:44px 48px;display:flex;flex-direction:column;gap:22px">
<div style="display:flex;align-items:center;gap:14px"><div style="width:22px;height:22px;border-radius:11px;background:{c}"></div><div style="font-size:19px;color:#d9c8d8">{LET[h['q']]}. {e(Q[h['q']]['name'])}</div></div>
<h1 style="{SERIF}margin:0;font-size:62px;line-height:1.03">{e(title)}</h1>
<div style="{SERIF}font-size:31px;line-height:1.2;text-wrap:balance;color:#8fe0d8">{e(m['form'])}</div>
{part('Why it is this shape', e(m['why']))}
{part('Who lives here', f"{h['count']} {'person' if h['count'] == 1 else 'people'}: {e(h['who'])}")}
{part('Inside', e(m['inside']))}
{part('Their story', e(h['story']))}
{part('From the street', e(h['seen']), '#eba7c3')}
{part('Made from', MAT[h['q']])}
{part('Size', f"{w:.0f} × {d:.0f} m with its yard, {t:.0f} m tall{drop}")}
{part('Tied to', ties, '#d9c8d8')}
</div>''')


def boards(A):
    for h in H:
        house_board(h, A)
    R = lambda f: open('canvas/project/' + f, encoding='utf8').read()

    def W(f, s):
        open('canvas/project/' + f, 'w', encoding='utf8', newline='\n').write(s)

    def sub(s, a, b, n=1):
        assert s.count(a) == n, (a, s.count(a))
        return s.replace(a, b)
    old = json.load(open('assets_round1.json'))
    for f, k in (('View-city', 'view_city'), ('Street-day', 'view_day'), ('Street-night', 'view_night'), ('Rim-section', 'view_rim')):
        W(f + '.dc.html', sub(R(f + '.dc.html'), old[k], A[k]))
    s = sub(R('Main.dc.html'), old['map'], A['map'])
    s = sub(s, 'About 650', f"About {round(P['stats']['roofs'], -1)}")
    s = sub(s, '>households, each with a story<', '>households, each with a story and its own house<')
    W('Main.dc.html', s)
    s = R('City-life.dc.html')
    s = re.sub(r'(>One shape per quarter\.</strong>)[^<]*',
               '>One language per quarter, 96 shapes.</strong> A quarter shares materials and one way of building. Within it, each house takes its shape from the household: a balance for the weighers, a teapot for the tea growers, a horn for the caller.', s, 1)
    s = sub(s, 'One roof plant per quarter.</strong>', 'One roof plant per quarter, where there is thatch.</strong>')
    W('City-life.dc.html', s)
    K = 2048 / 1240
    DW, DH = 520, 390
    for q in Q:
        k = q['q']
        f = f'Quarter-{LET[k]}.dc.html'
        s = R(f)
        hs = [h for h in H if h['q'] == k]
        for r in range(3):
            s = sub(s, old[f'q{k}r{r}'], A[f'q{k}r{r}'])
        s = sub(s, old['map'], A['map'])
        s = sub(s, e(q['build']), BUILD[k])
        ls = [l for l in P['lots'] if l['q'] == k] + [c for c in P['civic'] if c['q'] == k]
        xs = [(l['x'] + 634) * K for l in ls]
        ys = [(620 - (l['z'] - 9)) * K for l in ls]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        z = min(DW / (max(xs) - min(xs) + 90), DH / (max(ys) - min(ys) + 90), 1.3)
        size = 2048 * z
        s, n_ = re.subn(r'position:absolute;max-width:none;width:[^"]*',
                        f'position:absolute;max-width:none;width:{size:.0f}px;height:{size:.0f}px;left:{DW / 2 - cx * z:.0f}px;top:{DH / 2 - cy * z:.0f}px', s)
        assert n_ == 1, f
        for h in hs:
            t = f"{h['n']}. {e(h['name'])}</h2>"
            s = sub(s, f'>{t}', f'><a href="{URL}#artboard-{name(h)}" style="color:#f0c777">{h["n"]}. {e(h["name"])}</a></h2>')
        W(f, s)
    C = json.load(open('canvas/project/canvas.json', encoding='utf8'))
    if not any(p['id'] == 'mockups' for p in C['pages']):
        C['pages'].insert(2, dict(id='mockups', name='House mockups'))
    for h in H:
        i = h['n'] - 1
        f = name(h) + '.dc.html'
        C['boards'][f] = dict(x=i % 12 * 2000, y=i // 12 * 1480, w=1920, h=1360, page='mockups', title=f"{h['n']}. {h['name']}")
        if f not in C['order']:
            C['order'].append(f)
    C['launch'] = dict(view='canvas', page='mockups')
    json.dump(C, open('canvas/project/canvas.json', 'w', encoding='utf8'), indent=1)
    print(len(C['boards']), 'boards')


if __name__ == '__main__':
    if sys.argv[1] == 'images':
        images()
    else:
        boards(json.load(open(sys.argv[2])))
