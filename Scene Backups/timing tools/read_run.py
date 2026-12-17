import sys,re,csv,bisect,datetime as D,statistics as st
d=sys.argv[1];T=[];C=[];G=[];B=[]
for r in csv.DictReader(open(d+'/pm.csv',encoding='utf-8-sig')):
    try:t=D.datetime.fromisoformat(r['CPUStartDateTime'][:26]);c=float(r['FrameTime']);b=float(r['CPUBusy']);g=float(r['GPUBusy'])
    except Exception:continue
    T.append(t);C.append(c);G.append(g);B.append(b)
U=[]
for l in open(d+'/gpu.csv'):
    p=l.split(',')
    try:U.append((D.datetime.strptime(p[0].strip(),'%Y/%m/%d %H:%M:%S.%f'),int(p[1].split()[0])))
    except Exception:pass
names={};M=[]
for l in open(d+'/vrc.log',encoding='utf8',errors='ignore'):
    m=re.match(r'(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d).*\[Prof\] (.*)',l)
    if not m:continue
    b=m[2].split()
    if b[0]=='spot':names[b[1]]=b[2]
    k=re.match(r'm spot=(\d+) sys=(\S+) state=\w+ ms=(\S+)',m[2])
    if k:M.append((D.datetime.strptime(m[1],'%Y.%m.%d %H:%M:%S'),k[1],k[2],float(k[3])))
off=D.timedelta(hours=round((M[-1][0]-T[-1]).total_seconds()/3600));T=[t+off for t in T];ut=[u[0] for u in U]
print('frames',len(T),'gpu rows',sum(g>0 for g in G))
P=lambda x,q:sorted(x)[min(len(x)-1,int(len(x)*q))]
R={}
for t,s,n,ms in M:
    a=bisect.bisect(T,t-D.timedelta(seconds=2.2));b=bisect.bisect(T,t-D.timedelta(seconds=.1));x=C[a:b]
    u=[v for _,v in U[bisect.bisect(ut,t-D.timedelta(seconds=2.2)):bisect.bisect(ut,t)]]
    if x:R.setdefault(s,[]).append((n,st.median(x),P(x,.95),P(x,.99),st.median(B[a:b]),st.median(G[a:b]),st.mean(u) if u else 0))
for s in R:
    z=[r for r in R[s] if r[0]=='base' or r[0].startswith('null')];m=lambda i:st.median([r[i] for r in z])
    print(f"## {names[s]:12s} frame {m(1):.2f} p95 {m(2):.2f} p99 {m(3):.2f} | cpu busy {m(4):.2f} | gpu busy {m(5):.2f} | gpu use {m(6):.0f}% | nulls {min(r[1] for r in z):.2f}-{max(r[1] for r in z):.2f}")
ns=[r[0] for r in R[next(iter(R))] if r[0]!='base' and not r[0].startswith('null')]
print(' '*20,*[f'{names[s][:8]:>8s}' for s in R])
for n in ns:
    o=[]
    for s in R:
        L=R[s];i=next((i for i,r in enumerate(L) if r[0]==n),None)
        if i is None:o.append('       -');continue
        nb=[L[j][1] for j in range(i,-1,-1) if L[j][0]=='base' or L[j][0].startswith('null')][:1]+[L[j][1] for j in range(i,len(L)) if L[j][0].startswith('null')][:1]
        o.append(f'{st.mean(nb)-L[i][1]:+8.2f}')
    print(f'{n:20s}',*o)
