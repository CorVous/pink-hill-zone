# close pictures aimed at the new shapes: pick3.py <run> <out> tag:n ...
import sys,pickle,glob,numpy as np,look,cam2,plog,random
run,out=sys.argv[1:3];W={a.rsplit(':',1)[0]:int(a.rsplit(':',1)[1]) for a in sys.argv[3:]};C={}
for f in glob.glob(f'th/{run}/*.rec'):
    for r in pickle.load(open(f,'rb')):
        if r['l']==0 and r['tag'] in W and r['h'] in plog.PLC:
            P=np.concatenate([a[0] for a in r['new'].values()]);mn,mx=P.min(0),P.max(0);C.setdefault(r['tag'],[]).append(dict(h=r['h'],name=r['tag'],mn=mn,mx=mx,c=plog.w(r['h'],(mn+mx)/2),size=float(np.linalg.norm(mx-mn)),who=plog.nm[r['h']%200]+(' shed' if r['h']>200 else '')))
random.seed(5);X=[]
for t,n in W.items():
    if t not in C:print('none',t)
    X+=random.sample(C.get(t,[]),min(len(C.get(t,[])),n*3))
E,s=cam2.cams(X,K=14);I=[]
for t,n in W.items():
    q=[k for k in range(len(X)) if X[k]['name']==t];q.sort(key=lambda k:-s[k]);I+=[(X[k],E[k]) for k in q[:n]]
look.sheet([(o['name']+' | '+o['who'],o['c'],o['size']) for o,_ in I],out,48,6,cams=np.array([e for _,e in I]))
