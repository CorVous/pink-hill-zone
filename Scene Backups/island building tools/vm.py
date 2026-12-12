# vm.py  ID/name:x,y,z:tx,ty,tz[:fov[:nofog]] ...   many buildings at once; y from each building's own zero
import sys,json,numpy as np
o=[]
for v in sys.argv[1:]:
    i,v=v.split('/',1);a=v.split(':');d=json.load(open(f'bin/{i}.json'));f=np.radians(90-d['yaw']);s,c=np.sin(f),np.cos(f)
    w=lambda t:(lambda x,y,z:f"{d['x']+x*s+z*c:.2f},{d['y']+y:.2f},{d['z']-x*c+z*s:.2f}")(*map(float,t.split(',')))
    o.append('|'.join([a[0],w(a[1]),w(a[2])]+a[3:]))
open('shots.txt','w').write('\n'.join(o))
