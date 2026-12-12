# view.py ID  name:x,y,z:x,y,z[:fov[:nofog]] ...   in the building's own axes (y from its floor)
import sys,json,numpy as np
d=json.load(open(f'bin/{sys.argv[1]}.json'));f=np.radians(90-d['yaw']);s,c=np.sin(f),np.cos(f)
w=lambda t:(lambda x,y,z:f"{d['x']+x*s+z*c:.2f},{d['y']+y:.2f},{d['z']-x*c+z*s:.2f}")(*map(float,t.split(',')))
open('shots.txt','w').write('\n'.join('|'.join([a[0],w(a[1]),w(a[2])]+a[3:]) for a in (v.split(':') for v in sys.argv[2:])))
