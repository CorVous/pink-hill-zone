# Simple wrapped-up silhouettes for the townsfolk: a body in a rug cloak, a bowed head, and what they carry. No faces.
import math,random
O='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/City/Townsfolk/'
def ring(V,c,rx,rz,n,tw=0,wob=0,R=None):
    b=len(V)
    for k in range(n):
        a=k/n*math.tau+tw;q=1+wob*(R.random()-.5) if R else 1;V.append((c[0]+math.cos(a)*rx*q,c[1],c[2]+math.sin(a)*rz*q))
    return b
def tube(V,F,rings,n=12,wob=0,R=None):
    B=[ring(V,(x,y,z),rx,rz,n,0,wob,R) for x,y,z,rx,rz in rings]
    for a,b in zip(B,B[1:]):
        for k in range(n):
            q=(k+1)%n;F.append((a+k,b+k,b+q));F.append((a+k,b+q,a+q))
    for b,up in((B[0],0),(B[-1],1)):
        x,y,z,_,_=rings[-1 if up else 0];V.append((x,y,z));c=len(V)-1
        for k in range(n):
            q=(k+1)%n;F.append((b+k,c,b+q) if up else (b+k,b+q,c))
def person(h,w,lean,hood,R):
    """h height, w width, lean forward (m at the head), hood 0..1. Faces +z."""
    V,F=[],[];s=h/1.65;z=lambda y:lean*(y/h)**2;side=R.uniform(-.05,.05)
    prof=[(0,.27,.22),(.05,.29,.24),(.35,.25,.21),(.75,.22,.18),(1.05,.23,.17),(1.22,.20,.15),(1.33,.15+.01*hood,.125),(1.41,.095+.035*hood,.095+.03*hood)]
    tube(V,F,[(side*(y/1.4)**2,y*s,z(y*s),rx*w*(1.05 if i%2 else .97),rz*w) for i,(y,rx,rz) in enumerate(prof)],14,.07,R)
    hd=[(1.34,.07+.05*hood,.07+.05*hood),(1.42,.082+.045*hood,.095+.04*hood),(1.50,.092+.025*hood,.112+.03*hood),(1.58,.084+.018*hood,.102+.035*hood),(1.64,.052+.012*hood,.062+.035*hood),(1.672,.012,.016)]
    tube(V,F,[(side,y*s,z(y*s)+.02-.05*hood*(y-1.37)/.3,rx,rz) for y,rx,rz in hd],12,.04,R)
    return V,F,s,z,side
def save(n,V,F):
    open(O+n+'.obj','w',newline='\n').write(f'# {n}: made by figures.py\no {n}\n'+''.join(f'v {-x:.4f} {y:.4f} {z:.4f}\n' for x,y,z in V)+'s 1\n'+''.join(f'f {a+1} {c+1} {b+1}\n' for a,b,c in F));print(n,len(V),'points',len(F),'triangles, height',round(max(v[1] for v in V),2))
R=random.Random(11);out=[]
V,F,s,z,e=person(1.58,1.0,.10,1,R);tube(V,F,[(.27,.62,.06,.10,.10),(.28,.68,.06,.17,.16),(.28,.82,.06,.19,.18),(.28,.84,.06,.17,.16)],10,.05,R);out.append(('FruitSeller',V,F))          # 39 Plumstone, basket on her hip
V,F,s,z,e=person(1.72,1.08,.30,0,R);tube(V,F,[(-.02,.95,-.16,.10,.08),(-.02,1.05,-.22,.25,.17),(0,1.35,-.20,.30,.20),(.02,1.62,-.10,.24,.17),(.02,1.72,-.06,.08,.07)],11,.12,R);out.append(('Porter',V,F))   # 46 Carrywell, bent under a bundle
V,F,s,z,e=person(1.12,.74,.04,.4,R);out.append(('Child',V,F))                                                                                                                       # the one who robs the plum stall
V,F,s,z,e=person(1.80,.88,.05,1,R);tube(V,F,[(-.30,.02,.10,.014,.014),(-.27,1.95,.06,.012,.012)],6);tube(V,F,[(-.27,1.93,.06,.05,.05),(-.27,2.02,.06,.06,.06),(-.27,2.05,.06,.02,.02)],8);out.append(('NetRigger',V,F)) # 37 Marketmother, with a net pole
V,F,s,z,e=person(1.50,1.05,.22,1,R);tube(V,F,[(0,.86,.30,.04,.03),(0,.89,.31,.20,.13),(0,.95,.31,.21,.14),(0,1.0,.31,.12,.08)],10,.06,R);out.append(('Baker',V,F))                     # 42 Crumbcloth, a loaf held in both arms
for n,V,F in out:save(n,V,F)
import numpy as np;from PIL import Image,ImageDraw
I=Image.new('RGB',(1300,480),(150,120,140));d=ImageDraw.Draw(I)
for i,(n,V,F) in enumerate(out):
    for j,yaw in enumerate((.0,1.1)):
        c,q=math.cos(yaw),math.sin(yaw);cx=70+i*255+j*118
        for a,b,e in F:d.polygon([(cx+(V[k][0]*c+V[k][2]*q)*200,450-V[k][1]*200) for k in(a,b,e)],fill=(28,16,34))
    d.text((60+i*255,10),n,(20,10,20))
I.save('fig.png')
