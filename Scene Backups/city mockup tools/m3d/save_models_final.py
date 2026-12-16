# Throwaway: rebuilds each mockup with shot.py's own code and saves it as a .blend instead of rendering it.
# usage: blender -b --factory-startup -P save_models.py -- <project dir> <numbers...>
import bpy, os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROJ, DEST_, *NS = sys.argv[sys.argv.index('--') + 1:]
DEST = DEST_
TEX = {p: os.path.join(PROJ, 'Assets', 'PinkHillZone', *p) for p in (('Buildings', 'Textures'), ('Lantern', 'Textures'))}
os.makedirs(DEST, exist_ok=True)
import kit

SURF = dict(Plant0='Muhly thatch', Plant1='Wicker', Plant2='Split stem', Plant3='Reed', Plant4='Hessian', Plant5='Wool', Plant6='Root bark', Plant7='Floor mat',
            Plant8='Fir thatch', Plant9='Bristlecone thatch', Plant10='Parasol thatch', Plant11='Skein thatch', Cord0='Bark', Cord1='Ringed bark', Cord2='Twisted wood',
            Cord3='Root', Cord4='Net bark', Cord5='Plank', Cord6='Log end', Cord7='Rope')
def title(key):
    k, *a = key
    if k == 'x':
        return f'{SURF.get(a[0], a[0])} {a[1]}' + f' x{a[2]}'
    return dict(c='Colour', e='Glow', rug='Rug', water='Water', far='Background')[k] + ''.join(f' {x}' for x in a)

src = open(os.path.join(HERE, 'shot_final.py'), encoding='utf8').read()
def sub(a, b):
    global src
    assert src.count(a) == 1, (a, src.count(a))
    src = src.replace(a, b)
sub("arg=sys.argv[sys.argv.index('--')+1:]", "arg=ARG")
sub("    h=J['H'][n_-1];t0=time.time();meta={}", "    h=J['H'][n_-1];t0=time.time();meta={};clear();SC=scenes(S)")
sub("        clear();b=build(h,", "        S=SC[mode];b=build(h,")
sub("S.render.filepath=os.path.join(HERE,'final',f'{n_}_{mode}.png');", "")
sub("bpy.ops.render.render(write_still=True)", "finish(mode,S,b,cam,so)")
sub("old.update(meta);json.dump(old,open(p,'w'))", "save(h,meta,SC)")
sub("old=json.load(open(p)) if os.path.exists(p) else {}", "old={}")

def scenes(base):
    out = dict(hero=base)
    for mode, name in (('cut', 'Cutaway'), ('plan', 'Plan')):
        out[mode] = base.copy()
        out[mode].name = name
        out[mode].use_fake_user = True  # a copied scene has no user, so the purge would drop it
    base.name = 'Mockup'
    return out

def finish(mode, S, b, cam, sun):
    label = dict(hero='Mockup', cut='Cutaway', plan='Plan')[mode]
    col = {}
    for k in ('House', 'Setting', 'Camera and light') + (('Labels',) if mode == 'hero' else ()):
        col[k] = bpy.data.collections.new(f'{label} {k}')
        S.collection.children.link(col[k])
    for o in [o for o in bpy.data.objects if not o.get('placed')]:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        o['placed'] = True
        if o is cam or o is sun:
            o.name = f'{label} ' + ('camera' if o is cam else 'sun')
            col['Camera and light'].objects.link(o)
            continue
        part = 'House' if o.name.startswith('h') else 'Setting'
        o.name = f'{label} {part} {o.data.materials[0].name}'
        o.data.name = o.name
        col[part].objects.link(o)
    if mode == 'hero':
        for text, p in b.labels:
            o = bpy.data.objects.new(text, None)
            o.location = p
            o.empty_display_size = .25
            o.show_name = True
            o.hide_render = True
            o['placed'] = True
            col['Labels'].objects.link(o)
    S.camera = cam
    S.render.filepath = '//'

def save(h, meta, SC):
    old = json.load(open(os.path.join(HERE, 'final', f"{h['n']}.json")))
    d = max(abs(a - b) for a, b in zip(meta['dim'], old['dim']))
    for o in bpy.data.objects:
        del o['placed']
    for img in bpy.data.images:
        base = os.path.basename(bpy.path.abspath(img.filepath)) if img.filepath else ''
        if not base:
            continue
        hit = next(os.path.join(t, base) for t in TEX.values() if os.path.exists(os.path.join(t, base)))
        img.filepath = hit
    t = bpy.data.texts.new('Concept')
    t.write(f"{h['n']}. {h['name']}\n{meta['form']}\n\n{h['count']}: {h['who']}\n\nWhy this shape: {meta['why']}\n\nInside: {meta['inside']}\n\n"
            f"Story: {h['story']}\n\nFrom the street: {h['seen']}\n\nReference mockup for Pink Hill Zone, not a game-ready model. 1 unit = 1 metre.\n"
            'Scenes: Mockup, Cutaway, Plan. Each has its own camera and light.\n')
    for scr in bpy.data.screens:
        for a in scr.areas:
            for sp in a.spaces:
                if sp.type == 'FILE_BROWSER' and sp.params:
                    # the factory layout holds the home folder; write over the whole buffer, as a short path leaves the old tail behind
                    sp.params.directory = b'//' + b'_' * 300
                    sp.params.directory = b'//'
            if a.type == 'VIEW_3D':
                s = a.spaces.active
                s.shading.type = 'MATERIAL'
                s.clip_end = 2000
                if s.region_3d:
                    s.region_3d.view_perspective = 'CAMERA'
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    path = os.path.join(DEST, f"{h['n']:02d}_" + re.sub('[^a-z0-9]+', '_', h['name'].lower().replace("'", '')).strip('_') + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print('SAVED', h['n'], os.path.getsize(path), 'size-diff', round(d, 4), flush=True)

make = kit.mat
def named(key):
    fresh = key not in kit.MATS
    m = make(key)
    if fresh:
        m.name = title(key)
    return m
kit.mat = named

import reg
sub("META={}\n", "META={}\nEDITS=json.load(open(os.path.join(HERE,'edits.json'),encoding='utf8'))\nfor a_,e_ in EDITS.items():\n    for k_,v_ in e_.items():(J['H'][int(a_)-1] if k_ in J['H'][int(a_)-1] else D[int(a_)])[k_]=v_\n")
code = compile(src, 'shot.py', 'exec')
for n in NS:
    bpy.ops.wm.read_factory_settings(use_empty=False)
    kit.MATS.clear()
    g = dict(__name__='shot', __file__=os.path.join(HERE, 'shot.py'), ARG=[n, 'hero', 'cut', 'plan'], scenes=scenes, finish=finish, save=save)
    exec(code, g)
