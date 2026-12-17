# report.py <out> : per [Prof] measurement, SteamVR's GPU ms (TotalRenderGpuMs) and CPU frame over its window.
# Deltas are against the mean of the spot's base and null controls; "noise" is the spread of those controls.
import sys, os, re, datetime, csv, statistics as st
d = sys.argv[1]
fr = []
for r in csv.DictReader(open(os.path.join(d, 'vrframes.csv'))):
    try: fr.append((float(r['t']), float(r['wall']), float(r['TotalRenderGpuMs']), float(r['PreSubmitGpuMs']), float(r['PostSubmitGpuMs']), float(r['ClientFrameIntervalMs']), int(r['presents']), float(r['CompositorRenderGpuMs']), float(r['NewFrameReadyMs']) - float(r['NewPosesReadyMs'])))
    except Exception: pass
off = min(w - t for t, w, *_ in fr)      # SteamVR clock -> wall clock (the least-delayed poll)
fr = [(t + off, g, pre, post, iv, pr, cg, cpu) for t, w, g, pre, post, iv, pr, cg, cpu in fr]
clk = []
for line in open(os.path.join(d, 'gpu_util.csv'), errors='ignore'):
    p = [x.strip() for x in line.split(',')]
    try: clk.append((datetime.datetime.strptime(p[0][:23], '%Y/%m/%d %H:%M:%S.%f').timestamp(), float(p[2].split()[0])))
    except Exception: pass
rows = []; spot = '?'
for line in open(os.path.join(d, 'vrc.log'), encoding='utf-8', errors='ignore'):
    m = re.search(r'\[Prof\] spot \d+ (\S+)', line)
    if m: spot = m.group(1)
    m = re.match(r'(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d).*\[Prof\] m spot=\d+ sys=(\S+(?: \S+)*?) state=(\S+) ms=([\d.]+) worst=([\d.]+) frames=(\d+)', line)
    if not m: continue
    e = datetime.datetime.strptime(m.group(1), '%Y.%m.%d %H:%M:%S').timestamp()
    w = [x for x in fr if e - 2.6 <= x[0] <= e - 0.1]      # the log has 1 s resolution: stay inside the 3 s window
    c = [x[1] for x in clk if e - 2.6 <= x[0] <= e - 0.1]
    if len(w) < 20: print('few frames', spot, m.group(2), len(w)); continue
    rows.append(dict(spot=spot, sys=m.group(2), g=st.median(x[1] for x in w), cpu=st.median(x[7] for x in w), frame=float(m.group(4)), n=len(w), clk=st.mean(c) if c else 0, cg=st.median(x[6] for x in w)))
out = []; spots = []
for r in rows:
    if r['spot'] not in spots: spots.append(r['spot'])
for s in spots:
    R = [r for r in rows if r['spot'] == s]
    ctl = [r['g'] for r in R if r['sys'] == 'base' or r['sys'].startswith('null')]
    ctc = [r['cpu'] for r in R if r['sys'] == 'base' or r['sys'].startswith('null')]
    b = st.mean(ctl); bc = st.mean(ctc)
    out.append(f"== {s}: GPU {b:.2f} ms (controls {min(ctl):.2f}..{max(ctl):.2f}), CPU {bc:.2f}")
    for r in R:
        out.append(f"{r['sys']:34s} gpu {r['g']:6.2f} ({r['g'] - b:+5.2f})  cpu {r['cpu']:6.2f} ({r['cpu'] - bc:+5.2f})  frame {r['frame']:6.2f}  clk {r['clk']:5.0f}  n {r['n']}")
open(os.path.join(d, 'vr2_report.txt'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
