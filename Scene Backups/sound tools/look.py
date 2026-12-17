"""Prints where the sounds are in each recording."""
import sys, json, os; from snd import *
src = sys.argv[1]
for x in json.load(open(src + '/list.json', encoding='utf8')):
    if len(sys.argv) > 2 and x['need'] not in sys.argv[2:]: continue
    a = load(os.path.join(src, 'fs', os.path.basename(x['dl_file'])))
    ev, f, t = events(a)
    print(x['need'], x['n'], f"{len(a)/SR:.1f}s floor {f:.0f} top {t:.0f}:", ' '.join(f"{s:.2f}-{e:.2f}({p:.0f})" for s, e, p in ev[:45]), len(ev))
