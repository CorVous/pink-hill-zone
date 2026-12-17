# per spot: GPU and CPU mean/median/99th/worst, missed frames, over the control windows
import sys,csv,re,datetime as D,statistics as st
d=sys.argv[1];fr=[]
for r in csv.DictReader(open(d+'/vrframes.csv')):
    try:fr.append((float(r['t']),float(r['wall']),float(r['TotalRenderGpuMs']),float(r['NewFrameReadyMs'])-float(r['NewPosesReadyMs']),int(r['dropped']),int(r['mispresented']),int(r['presents']),int(r['reproj']),float(r['ClientFrameIntervalMs']),float(r['CompositorRenderGpuMs'])))
    except Exception:pass
off=min(w-t for t,w,*_ in fr);spot='';S={}
for l in open(d+'/vrc.log',encoding='utf8',errors='ignore'):
    m=re.search(r'\[Prof\] spot \d+ (\S+)',l)
    if m:spot=m[1]
    m=re.match(r'(\S+ \S+).*\[Prof\] m spot=\d+ sys=(\S+) state=\S+ ms=(\S+) worst=(\S+) frames=(\d+)',l)
    if not m or not(m[2]=='base' or m[2].startswith('null')):continue
    e=D.datetime.strptime(m[1],'%Y.%m.%d %H:%M:%S').timestamp();S.setdefault(spot,[]).extend(x for x in fr if e-2.6<=x[0]+off<=e-.1)
P=lambda v,q:sorted(v)[min(len(v)-1,int(len(v)*q))]
print('view          frames | GPU mean median p99 max | CPU mean median p99 max | dropped multi-present reproj-flags | compositor')
for s,x in S.items():
    g=[a[2] for a in x];c=[a[3] for a in x]
    print(f"{s:12s} {len(x):6d} | {st.mean(g):.2f} {st.median(g):.2f} {P(g,.99):.2f} {max(g):.2f} | {st.mean(c):.2f} {st.median(c):.2f} {P(c,.99):.2f} {max(c):.2f} | {sum(a[4] for a in x)} {sum(a[6]>1 for a in x)} {sorted(set(a[7] for a in x))} | {st.median(a[9] for a in x):.2f}")
