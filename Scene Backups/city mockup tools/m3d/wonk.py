# Throwaway: lopsided, hand-built shapes for the house mockups, after the partner's sketch. WONK=0 turns it off.
# Every point of a house goes through one gentle bend of its own, so parts stay joined; openings get their own crooked shape.
import os,random
from kit import *
import kit,parts,roofs
ON=os.environ.get('WONK','1')!='0'
OUT={4,9,32,40,44,58,63,69,80,91,94,95}
# Houses whose shape is the story, or that hang over the rim, bend less.
EASE={n:1.55 for n in (10,12,20,21,36,37,43,53,59,60,61,65,67,68,79,88,89)}
class Bend:
    def __init__(s,n,pts):
        r=random.Random(n*7919+5);q=lambda a,f:a[min(int(f*len(a)),len(a)-1)]
        xs,ys,zs=[sorted(p[i] for p in pts) for i in range(3)]
        s.x0,s.y0=(q(xs,.03)+q(xs,.97))/2,(q(ys,.03)+q(ys,.97))/2;s.W=max((q(xs,.97)-q(xs,.03))/2,1.5);s.D=max((q(ys,.97)-q(ys,.03))/2,1.5);s.H=max(q(zs,.985),2.5)
        k=EASE.get(n,1);side=r.choice((-1,1));sg=lambda:r.choice((-1,1));slim=min(1,s.W/(s.H*.55))
        s.mid=side*r.uniform(.17,.27)*k                     # the middle slides to one side: door, ridge and windows leave the centre
        s.midy=sg()*r.uniform(.05,.12)*k
        s.peak=side*r.uniform(.16,.34)*min(s.W,s.H*.8)*k*slim    # the top of the roof slides further the same way
        s.peaky=sg()*r.uniform(.04,.12)*min(s.D,s.H*.6)*k
        s.lean=-side*r.uniform(.02,.06)*k*slim              # walls lean the other way
        s.tilt=-side*r.uniform(.07,.13)*k*min(1,s.H/s.W)    # the eaves run downhill to the steep side
        s.tilty=sg()*r.uniform(.01,.04)*k
        s.splay=r.uniform(.10,.2)*k;s.ss=side               # one wall kicks out at the foot
        s.ph=[r.uniform(0,6.28) for _ in range(6)];s.amp=r.uniform(.09,.16)*k;s.side=side
    def __call__(s,p):
        X,Y,Z=p[0]-s.x0,p[1]-s.y0,p[2];W,D,H=s.W,s.D,s.H
        def slide(v,w,b):
            t=v/w
            return v+b*w*(1-t*t) if abs(t)<1 else v-2*b*(abs(v)-w)*.5
        u=max(0,min(1,Z/H));e=u*u*(3-2*u);zc=max(-2,min(Z,H))
        x=slide(X,W,s.mid);y=slide(Y,D,s.midy)
        t=max(-1.3,min(1.3,X/W));f=.5+.5*max(-1,min(1,t*s.ss*1.6));low=max(0,1-max(Z,0)/(H*.6))
        x+=s.splay*W*.5*f*f*low*s.ss*(abs(t) if abs(t)<1 else 1)
        x+=s.lean*zc+s.peak*e+s.amp*.7*sin(Z*1.1+Y*.5+s.ph[0])*u**.5*1.2
        y+=s.peaky*e+s.amp*.5*sin(Z*.9+X*.45+s.ph[1])*u**.5
        z=Z+min(1,max(0,Z)/(H*.45))*(s.tilt*W*max(-1.25,min(1.25,t))+s.tilty*Y+s.amp*1.2*sin(X*2.4/min(W,4)+s.ph[2])+s.amp*.5*sin(Y*.8+s.ph[3]))
        if 0<Z<H*.45:z=max(z,Z*.6)
        return V((s.x0+x,s.y0+y,z))
H=roofs.H
_poly=kit.B.poly
def poly(s,pts,faces,m,uv=None,smooth=False,shell=None,roof=False):
    b=getattr(s,'bend',None)
    if b is None:return _poly(s,pts,faces,m,uv,smooth,shell,roof)
    keep=[V(p) for p in pts]
    # the face test for the cutaway and the flat mapping use the straight shape
    if uv is None:
        uvs={}
        for f in faces:
            n=(keep[f[1]]-keep[f[0]]).cross(keep[f[-1]]-keep[f[0]]);ax=max(range(3),key=lambda i:abs(n[i]));a,w=[i for i in range(3) if i!=ax]
            c=sum((keep[i] for i in f),V())/len(f)
            if s.mode=='cut' and shell is not None and c.y<shell-.02:continue
            _poly(s,[b(keep[i]) for i in f],[tuple(range(len(f)))],m,[(keep[i][a],keep[i][w]) for i in f],smooth,None,roof) if shell is None else put(s,[b(keep[i]) for i in f],m,[(keep[i][a],keep[i][w]) for i in f],smooth,roof)
        return
    if s.mode=='cut' and shell is not None:
        faces=[f for f in faces if sum(keep[i].y for i in f)/len(f)>=shell-.02]
        if not faces:return
    _poly(s,[b(p) for p in keep],faces,m,uv,smooth,-9e9 if shell is not None else None,roof)
def put(s,pts,m,uv,smooth,roof):_poly(s,pts,[tuple(range(len(pts)))],m,uv,smooth,-9e9,roof)
if ON:kit.B.poly=poly
# crooked openings
_door,_win=parts.P.door,parts.P.win
def rn(s):
    if not hasattr(s,'wr'):s.wr=random.Random(s.h['n']*31+7)
    return s.wr
def skew(s,x,y,z,a,w,h,draw):
    """draw the opening straight, then shear it in its own wall plane"""
    r=rn(s);c,si=cos(rad(a)),sin(rad(a));k=r.choice((-1,1));tap=k*r.uniform(.12,.3);sh=r.uniform(-.13,.13);drop=-k*r.uniform(.06,.2)
    base=s.bend
    def f(p):
        dx,dy=p[0]-x,p[1]-y;u=dx*c+dy*si;v=p[2]-z;t=max(0,min(1.1,v/h)) if h else 0
        du=u*(tap*(t-.5))+sh*v;dv=drop*u*t
        return base(V((p[0]+du*c,p[1]+du*si,p[2]+dv)))
    s.bend=f
    try:draw()
    finally:s.bend=base
def door(s,x,y,z=0,a=0,w=1.15,h=2.1,cloth=True,cols=None,shell=None):
    if getattr(s,'bend',None) is None:return _door(s,x,y,z,a,w,h,cloth,cols,shell)
    skew(s,x,y,z,a,w,h,lambda:_door(s,x,y,z,a,w,h,cloth,cols,shell))
def win(s,x,y,z,a=0,r=.42,shell=None,kind=0):
    if getattr(s,'bend',None) is None:return _win(s,x,y,z,a,r,shell,kind)
    q=rn(s);r*=q.choice((.78,.9,1.05,1.25));z+=q.uniform(-.16,.2)*min(1,r/.35)
    skew(s,x,y,z-r,a,r*2,r*2,lambda:_win(s,x,y,z,a,r,shell,kind))
if ON:parts.P.door,parts.P.win=door,win
# bundle halls: their thatch runs along the hall, so the rug is laid over the whole arch
_vault=parts.P.vault;_bl=H.blades
def blades(s,rows,kind,cy,dens=14,flip=False,L=.6):
    if flip and roofs.KIND=='rug' and getattr(s,'hall',None) is not None:s.hall.append((rows,cy));return
    return _bl(s,rows,kind,cy,dens,flip,L)
H.blades=blades
def vault(s,*a,**k):
    s.hall=[];_vault(s,*a,**k);Hl=s.hall;s.hall=None
    if not Hl:return
    S=[Hl[0][0][0]]+[q[0][1] for q in Hl];cys=[q[1] for q in Hl];kind=k.get('thatch','gold');m=('rug',) if kind!='dark' else ('rug','dark');cord=ROPE('d96a91' if kind!='dark' else '8fb8d2')
    S=[[V(p) for p in smooth(x,3)] for x in S];n=len(S[0]);T_=.17
    R=[]
    for i,x in enumerate(S):
        c=(x[0]+x[-1])/2;row=[]
        t=(S[min(i+1,len(S)-1)][n//2]-S[max(i-1,0)][n//2]).normalized();ext=t*(.3 if i==len(S)-1 else -.3 if i==0 else 0)
        for j,p in enumerate(x):
            o=(x[min(j+1,n-1)]-x[max(j-1,0)]).cross(t).normalized();o=o if o.dot(p-c)>0 else -o
            row.append(p+o*(T_+.03*sin(j*1.3+i*.9))+ext+(V((0,0,-.28)) if j in(0,n-1) else V()))
        R.append(row)
    for i in range(len(R)-1):s.grid([R[i],R[i+1]],m,shell=cys[i],roof=True)
    for j in (0,n-1):
        for i in range(len(R)-1):s.tube([R[i][j],R[i+1][j]],.085,cord,7,False,shell=cys[i],roof=True)
        for i in range(len(R)-1):
            for g in range(3):
                p=R[i][j].lerp(R[i+1][j],g/3);s.tube([p,p-V((0,0,s.r.uniform(.18,.3)))],[.022,.012],C('e7d2ad'),4,False,shell=cys[i],roof=True)
    s.tube(R[0],.085,cord,7,False,shell=cys[0],roof=True);s.tube(R[-1],.085,cord,7,False,shell=cys[-1],roof=True)
H.vault=vault
def make(h,mode,q,D,cls):
    """a straight pass to measure the house, then the bent one"""
    b=cls(h,mode,q)
    if not ON or h['n'] in OUT:return b
    m=cls(h,'hero',q);m.bend=None;D[h['n']]['f'](m)
    b.bend=Bend(h['n'],[p for v,_,_,_ in m.M.values() for p in v]);_l=b.lab
    return b
