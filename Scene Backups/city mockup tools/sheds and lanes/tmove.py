import json,math,numpy as np
exec(open('route.py').read().split('# trails already worn')[0])
R=json.load(open('routes.json'));TR=[l.split() for l in open('trees.txt')];TP=np.array([[float(a[1]),float(a[2])] for a in TR]);paths=np.concatenate([np.array(p['p']) for p in R['paths']]);S=R['sheds'];o=[]
for a in [(144.28,-321.21),(117.23,-236.69),(348.03,-35.93),(167.82,-317.47)]:
    i=np.hypot(*(TP-a).T).argmin();x,z=TP[i];best=None
    for r in np.arange(2,9,.5):
        for k in range(32):
            X_,Z_=x+r*math.cos(k*math.pi/16),z+r*math.sin(k*math.pi/16);d,q=lk.query([X_,Z_]);I,J=C(X_,Z_)
            inmap=0<=I<W and 0<=J<Hh and not np.isnan(g[I,J])
            if d<LW[q]+1.5 or np.hypot(*(paths-[X_,Z_]).T).min()<1.6 or np.sort(np.hypot(*(TP-[X_,Z_]).T))[0 if r>5 else 1]<4.2 or any(math.hypot(X_-s['x'],Z_-s['z'])<4.5 for s in S):continue
            if inmap and (nd.distance_transform_edt(~solid)[I,J]*.5<1.8 and r>4):continue
            best=(r,X_,Z_);break
        if best:break
    print(TR[i][0],x,z,best);o.append(f'{TR[i][0]}|{TR[i][1]}|{TR[i][2]}|{best[1]:.3f}|{best[2]:.3f}')
open('treemoves.txt','w').write('\n'.join(o))
