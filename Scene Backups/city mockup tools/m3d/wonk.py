# Throwaway: straight parts, placed a bit wonky, after the partner's sketch. WONK=0 turns it off.
# Nothing is bent. Floors, decks, stairs and walls stay exactly as designed (level and plumb).
# Doors and windows sit off centre at mixed heights and sizes, rooms are turned a few degrees on the spot,
# and roofs are set on askew: ridge off centre, one end higher, more overhang on one side.
import os,random
from kit import *
import kit,parts,roofs
ON=os.environ.get('WONK','1')!='0'
OUT={4,9,32,40,44,58,63,69,80,91,94,95}
H=roofs.H
DOOR={43:-.75}  # doors set straight into a one-piece front
def rn(s):
    if not hasattr(s,'wr'):s.wr=random.Random(s.h['n']*31+7)
    return s.wr
sg=lambda r:r.choice((-1,1))
# a frame moves one whole part rigidly (or leans a roof's ridge): planes stay flat and edges stay straight
_poly=kit.B.poly
def poly(s,pts,faces,m,uv=None,smooth=False,shell=None,roof=False):
    M=getattr(s,'fr',None)
    if M is not None:pts=[M@V(p) for p in pts]
    return _poly(s,pts,faces,m,uv,smooth,shell,roof)
kit.B.poly=poly
class frame:
    def __init__(f,s,M):f.s,f.M=s,M
    def __enter__(f):f.o=getattr(f.s,'fr',None);f.s.fr=f.M if f.o is None else f.o@f.M
    def __exit__(f,*a):f.s.fr=f.o
T=Matrix.Translation
def about(x,y,z,*R):
    M=T(V((x,y,z)))
    for q in R:M=M@q
    return M@T(V((-x,-y,-z)))
Rot=lambda d,ax:Matrix.Rotation(rad(d),4,ax)
def lean(kx,ky):return Matrix(((1,0,kx,0),(0,1,ky,0),(0,0,1,0),(0,0,0,1)))
P=parts.P
_door,_win,_room,_round,_mound,_hoop,_spindle,_nest=[getattr(P,k) for k in 'door win room round mound hoop spindle nest'.split()]
def wall(a,tilt):  # tilt inside the wall plane
    n=V((sin(rad(a)),-cos(rad(a)),0));return Matrix.Rotation(rad(tilt),4,n)
def door(s,x,y,z=0,a=0,w=1.15,h=2.1,cloth=True,cols=None,shell=None):
    r=rn(s);du=getattr(s,'dslide',0) or DOOR.get(s.h['n'],0);t=sg(r)*r.uniform(1,2.6);h*=r.uniform(.93,1.06);w*=r.uniform(.94,1.12)
    x+=du*cos(rad(a));y+=du*sin(rad(a))
    with frame(s,about(x,y,z,wall(a,t))):_door(s,x,y,z,a,w,h,cloth,cols,shell)
def win(s,x,y,z,a=0,r=.42,shell=None,kind=0):
    q=rn(s);du=-getattr(s,'dslide',0)*.8+q.uniform(-.14,.14)*min(1,r/.35);z+=q.uniform(-.2,.2)*min(1,r/.35);r*=q.choice((.74,.88,1.04,1.22))
    x+=du*cos(rad(a));y+=du*sin(rad(a))
    with frame(s,about(x,y,z,wall(a,sg(q)*q.uniform(2,8)))):_win(s,x,y,z,a,r,shell,kind)
def room(s,x,y,z,w,d,h,m=None,door=True,wins=2,wk=1,sleep=True,step=2.8,frame=True,rot=0):
    r=rn(s);rot+=sg(r)*min(r.uniform(2.5,6),math.degrees(.34/(math.hypot(w,d)/2)))
    _room(s,x,y,z,w,d,h,m,False,0,wk,sleep,step,frame,rot)
    c,si=cos(rad(rot)),sin(rad(rot));f=lambda u,v:(x+u*c-v*si,y+u*si+v*c);k=sg(r);ud=0
    if door:
        ud=k*min(r.uniform(.12,.25)*w,max(0,w/2-.85))
        if z>.5:ud=max(-.3,min(.3,ud))          # keep the door over its steps
        s.door(*f(ud,-d/2-.02),z+.05,rot,h=min(2.1,h*.85),shell=y)
    R=min(.4,w*.1)
    for i in range(wins):
        fl=i//2;zz=z+fl*step+min(h,step)*.6
        if zz>=z+h:continue
        if fl or not door:u=(-1 if i%2==0 else 1)*w*r.uniform(.17,.35)
        else:
            sd=-k if i%2==0 else k;a0,b0=(ud+sd*.75,sd*(w/2-.2));sp=abs(b0-a0) if (b0-a0)*sd>0 else 0
            if sp<R*1.9:
                if h>step*.95 and w>2.2:u,zz=ud+sd*.1,z+min(h,step)*.93;R_=R*.55;s.win(*f(u,-d/2-.02),zz,rot,R_,y,wk)
                continue                          # no room on this side, so this wall has one window fewer
            u=a0+(b0-a0)*r.uniform(.4,.62)
        s.win(*f(u,-d/2-.02),zz,rot,R,y,wk)
def turn(s,door,wins,z,k=1.):
    r=rn(s);e=sg(r);d=door
    if door is not None:d=door+e*r.uniform(9,19)*(.3 if z>.5 else 1)*k
    o=[]
    for a in wins:
        b=a+r.uniform(-11,11)
        if d is not None and abs(a-(door or 0))<120 and abs(b-d)<33:b=d+(33 if b>=d else -33)
        for c in o:
            if abs(b-c)<30:b=c+(30 if a>=c else -30)
        o.append(b)
    return d,tuple(o)
def round_(s,x,y,z,R,h,m=None,sy=1,bulge=0.,top=1.,door=0,wins=(-55,55),wz=.55,*a,**k):
    door,wins=turn(s,door,wins,z);return _round(s,x,y,z,R,h,m,sy,bulge,top,door,wins,wz,*a,**k)
def spindle(s,x,y,z,R,h,cols=('e3d6c6','e58aa8','e0ad4c'),door=0,wins=(-40,40),*a,**k):
    door,wins=turn(s,door,wins,z);return _spindle(s,x,y,z,R,h,cols,door,wins,*a,**k)
def nest(s,x,y,z,rx,ry,h,m=None,door=0,wins=(-50,50),*a,**k):
    door,wins=turn(s,door,wins,z,.8);return _nest(s,x,y,z,rx,ry,h,m,door,wins,*a,**k)
def mound(s,x,y,z,rx,ry,h,face=.55,door=True,wins=2,blades=1.,m=('rug',)):
    _mound(s,x,y,z,rx,ry,h,face,False,0,blades,m);r=rn(s);k=sg(r)
    fy=y-ry*face-.05;w=rx*math.sqrt(1-face*face)*.97;H_=h*math.sqrt(1-face*face);u=k*w*r.uniform(.14,.27) if door else 0
    if door:s.door(x+u,fy-.1,z,0,h=min(2.1,H_*.7),shell=y)
    for i in range(wins):
        sd=-k if i%2==0 else k;q=u+sd*(w*(.42+.2*(i//2)) if sd!=k else max(.95,w*(.3+.2*(i//2))))
        if abs(q)<w*.78:s.win(x+q,fy-.1,z+H_*(.38 if abs(q)<w*.6 else .3),0,min(.4,H_*.12),y,0)
def hoop(s,x,y,z,R,L,m=None,door=True,*a,**k):
    r=rn(s);o=getattr(s,'dslide',0);s.dslide=sg(r)*R*r.uniform(.1,.2) if door else 0
    try:return _hoop(s,x,y,z,R,L,m,door,*a,**k)
    finally:s.dslide=o
def roofset(s,x,y,z,w,d,h,lim=1.,apex=False):
    """how one roof is set down: turned and tipped a little, pushed to one side, with its top off centre"""
    r=rn(s);w,d=max(w,.6),max(d,.6);yaw=sg(r)*min(r.uniform(1.5,4),math.degrees(.3/(math.hypot(w,d)/2)))
    tx=sg(r)*min(r.uniform(1.5,3.6),math.degrees(.24/(w/2)))*lim;ty=sg(r)*min(r.uniform(.6,1.8),math.degrees(.12/(d/2)))*lim
    off=V((sg(r)*min(.3,w*r.uniform(.03,.055)),sg(r)*min(.16,d*.03),-.05))
    k=r.uniform(.14,.24);kx,ky=(sg(r)*w*k/h,sg(r)*d*k*.6/h) if apex else (0,sg(r)*d*k/h)
    return T(off)@about(x,y,z,Rot(yaw,'Z'),Rot(tx,'Y'),Rot(ty,'X'),lean(kx,ky))
_gable,_cone,_dome,_leaf,_shed,_net=[getattr(P,k) for k in 'gable cone dome leaf shed netroof'.split()]
def gable(s,x,y,z,w,d,h,kind='muhly',axis='x',ridge=1.,skew=0,sag=.2,dens=14,h2=None,m=None):
    r=rn(s)
    if h2 is None:e=r.uniform(.08,.17)*(.15 if s.h['n']==81 else 1);a=sg(r);h,h2=h*(1+a*e),h*(1-a*e)
    if axis=='x':M=roofset(s,x,y,z,w,d,h)
    else:M=about(x,y,z,Rot(90,'Z'))@roofset(s,x,y,z,w,d,h)@about(x,y,z,Rot(-90,'Z'))
    if ridge<.97:skew+=sg(r)*w*(1-ridge)*r.uniform(.12,.25)
    with frame(s,M):_gable(s,x,y,z,w,d,h,kind,axis,ridge,skew,sag*.5,dens,h2,m)
def cone(s,x,y,z,R,h,kind='leaf',sy=1,*a,**k):
    if h<.25*R:return _cone(s,x,y,z,R,h,kind,sy,*a,**k)   # bowls, and roofs people stand on, stay level
    with frame(s,roofset(s,x,y,z,2*R,2*R*sy,max(h,.5),1.2,True)):return _cone(s,x,y,z,R,h,kind,sy,*a,**k)
def dome(s,x,y,z,R,h,kind='leaf',sy=1,*a,**k):
    if h<.25*R:return _dome(s,x,y,z,R,h,kind,sy,*a,**k)
    with frame(s,roofset(s,x,y,z,2*R,2*R*sy,max(h,.5)*1.6,1,True)):return _dome(s,x,y,z,R,h,kind,sy,*a,**k)
def leaf(s,x,y,z,R,*a,**k):
    r=rn(s)
    if k.get('funnel') or k.get('pole') is not None or len(a)>3:return _leaf(s,x,y,z,R,*a,**k)
    with frame(s,about(x,y,z,Rot(sg(r)*r.uniform(2,6),'X'),Rot(sg(r)*r.uniform(2,6),'Y'))):return _leaf(s,x,y,z,R,*a,**k)
def netroof(s,apex,rim,*a,**k):
    r=rn(s);w=max(p[0] for p in rim)-min(p[0] for p in rim);d=max(p[1] for p in rim)-min(p[1] for p in rim)
    return _net(s,(apex[0]+sg(r)*w*r.uniform(.07,.14),apex[1]+sg(r)*d*.06,apex[2]),rim,*a,**k)
# bundle halls: their thatch runs along the hall, so the rug is laid over the whole arch
_vault=parts.P.vault;_bl=H.blades
def blades(s,rows,kind,cy,dens=14,flip=False,L=.6):
    if flip and roofs.KIND=='rug' and getattr(s,'hall',None) is not None:s.hall.append((rows,cy));return
    return _bl(s,rows,kind,cy,dens,flip,L)
H.blades=blades
def vault(s,*a,**k):
    s.hall=[];r=rn(s);w=a[1] if len(a)>1 else k.get('w',4);s.dslide=sg(r)*w*r.uniform(.07,.12)
    try:_vault(s,*a,**k)
    finally:s.dslide=0
    Hl=s.hall;s.hall=None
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
if ON:
    for k,v in dict(door=door,win=win,room=room,round=round_,spindle=spindle,nest=nest,mound=mound,hoop=hoop,gable=gable,cone=cone,dome=dome,leaf=leaf,netroof=netroof).items():setattr(P,k,v)
def make(h,mode,q,D,cls):return cls(h,mode,q)
