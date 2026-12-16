import re
exec(open('fit.py').read().split("ws=sorted")[0].split("bad=dict")[0])
P=json.load(open('plan.json'))
edge={}
for f in ('m3d/d6.py','m3d/d7.py'):
    for part in open(f,encoding='utf8').read().split('@house(')[1:]:
        m=re.search(r'b\.edge = ([-\d.]+)',part)
        if m:edge[int(part.split(',')[0])]=float(m.group(1))
OUT=np.array(P['out'],float);rim=dense(np.vstack([OUT,OUT[:1]]),2);rt=cKDTree(rim)
FIX=[(516,73,34),(332,-397,36),(-168,-439,38)]
L=P['lots'];th=lambda x,z:math.atan2(z,x)
span={q:(min(th(l['x'],l['z']) for l in L if l['q']==q)-.06,max(th(l['x'],l['z']) for l in L if l['q']==q)+.06) for q in (6,7)}
for n in edge:L[n-1]['out']=[]
moved={}
def boxes(skip):
    b=[(m['x'],m['z'],*D[m['n']][:2],m['face']+math.pi/2) for m in L if m['n']!=skip and (m['n'] not in edge or m['n'] in moved)]
    return b+[o[:5] for m in L if m['n']!=skip for o in m['out']]+[o[:5] for o in P['shared']]
def clear(r,B_,hang=False,margin=2):
    p=rect(*r)
    if any(t.query(p)[0].min()<w+.5 for t,w in roads) or hit(groves,*r):return False
    if not hang and island.sd(p).min()<1:return False
    if any(math.hypot(r[0]-x,r[1]-z)<k+max(r[2],r[3])/2 for x,z,k in FIX):return False
    for b in B_:
        if math.hypot(r[0]-b[0],r[1]-b[1])<24 and (hit(p,b[0],b[1],b[2]+margin,b[3]+margin,b[4]) or hit(rect(*b),*r)):return False
    return True
for n,f in edge.items():
    l=L[n-1];o0=np.array([l['x'],l['z']]);lo,hi=span[l['q']];w,d,_=D[n];B_=boxes(n)
    for i in np.argsort(np.hypot(*(rim-o0).T)):
        p=rim[i]
        if not lo<=th(*p)<=hi:continue
        t=rim[(i+3)%len(rim)]-rim[i-3];t/=np.hypot(*t);out=np.array([t[1],-t[0]])
        if island.sd((p+out*4)[None])[0]>island.sd((p-out*4)[None])[0]:out=-out
        c=p+out*f;face=math.atan2(out[1],out[0])
        if any(math.hypot(*(c-np.array(m)))<30 for m in moved.values()):continue
        if not clear((*c,w,d,face+math.pi/2),B_,True):continue
        l.update(x=float(c[0]),z=float(c[1]),face=face,rim=f);moved[n]=c;print('rim',n,round(float(math.hypot(*(c-o0)))),'m');break
    else:raise SystemExit('no site %d'%n)
# 79 steps back from its street
l=L[78];a=np.array([math.cos(l['face']),math.sin(l['face'])]);w,d,_=D[79];o0=np.array([l['x'],l['z']]);B_=boxes(79)
cand=sorted([(math.hypot(u,v)+8*abs(t),u,v,t) for u in range(-30,31) for v in range(-30,31) for t in (0,.15,-.15,.3,-.3,.5,-.5)])
for _,u,v,t in cand:
    c=o0+np.array([u,v]);f2=l['face']+t
    if math.hypot(u,v)<=30 and island.sd(c[None])[0]>12 and clear((*c,w,d,f2+math.pi/2),B_,margin=0):
        l.update(x=float(c[0]),z=float(c[1]),face=f2);print('79 moved',math.hypot(u,v),t);break
else:raise SystemExit('79 stuck')
rng=np.random.default_rng(9)
for n in edge:
    l=L[n-1];o=np.array([l['x'],l['z']]);a0=l['face']+math.pi;want=int(rng.integers(3,6))
    for r_ in (15,18,22):
        for q in (0,-.5,.5,-1,1,-.25,.25,-.75,.75):
            if len(l['out'])>=want:break
            p=o+r_*np.array([math.cos(a0+q),math.sin(a0+q)]);s=[float(p[0]),float(p[1]),float(rng.uniform(6.5,9)),float(rng.uniform(4,6)),a0+q+math.pi/2]
            if clear(tuple(s),boxes(0),margin=1.5):l['out'].append(s)
P['stats']['roofs']=len(P['shared'])+96+sum(len(m['out']) for m in L)
P['stats']['steepest']=max(m['slope'] for m in L)
json.dump(P,open('plan.json','w'));print('roofs',P['stats']['roofs'])
