# island building parts; sizes in metres, front is -Y, angle 0 = front, 90 = right
from kit import *
def polar(x,y,r,a,sy=1): return x+r*sin(rad(a)),y-r*sy*cos(rad(a))

class P(B):
    # ---------- openings and small detail
    def door(s,x,y,z=0,a=0,w=1.15,h=2.1,cloth=True,cols=None,shell=None):
        c,si=cos(rad(a)),sin(rad(a));f=lambda u,v,k=0:(x+u*c+k*si,y+u*si-k*c,z+v)
        arc=[(-w/2,0),(-w/2,h*.7)]+[(-w/2*cos(pi*i/8),h*.7+h*.3*sin(pi*i/8)) for i in range(1,8)]+[(w/2,h*.7),(w/2,0)]
        s.poly([f(u,v,.1) for u,v in arc],[list(range(len(arc)))],GLOW,shell=shell)
        s.tube([f(u,v,.15) for u,v in arc],.11,BARK(),7,False,shell=shell)
        if cloth:
            st=cols or [c.lstrip('#') for c in s.h['stripes']]
            s.poly([f(-w*.42,h*.22,.2),f(w*.42,h*.22,.2),f(w*.42,h*.82,.2),f(-w*.42,h*.82,.2)],[(0,1,2,3)],C('d9c29c'),shell=shell)
            for i,k in enumerate(st):
                z0=h*(.74-i*.1);s.poly([f(-w*.42,z0,.22),f(w*.42,z0,.22),f(w*.42,z0+h*.07,.22),f(-w*.42,z0+h*.07,.22)],[(0,1,2,3)],C(k),shell=shell)
            for i in range((s.h['n']-1)%5+1): s.ball(*f(-w*.3+i*w*.14,h*.29,.25),.04,C('k'),n=6,shell=shell)
    def win(s,x,y,z,a=0,r=.42,shell=None,kind=0):
        c,si=cos(rad(a)),sin(rad(a));f=lambda u,v,k=.1:(x+u*c+k*si,y+u*si-k*c,z+v)
        n=(16,4,6,16)[kind];sv=(1,1.3,1,.55)[kind];P_=[f(r*cos((i+.5)*2*pi/n),r*sv*sin((i+.5)*2*pi/n)) for i in range(n)]
        s.poly(P_,[list(range(n))],GLOW,shell=shell);s.tube([(p[0]+.05*si,p[1]-.05*c,p[2]) for p in P_+P_[:1]],.07,BARK(),6,False,shell=shell)
        s.tube([f(-r*.8,0,.16),f(r*.8,0,.16)],.025,BARK(),4,False,shell=shell);s.tube([f(0,-r*sv*.8,.16),f(0,r*sv*.8,.16)],.025,BARK(),4,False,shell=shell)
    def floors(s,x,y,z,rx,ry,h,step=2.8,sleep=True):
        k=max(1,int((h+.5)//step))
        for i in range(k):
            zz=z+i*step+.08
            s.disc(x,y,zz,rx*.94,X('Plant7','c3a070',.4),ry/rx,24,roof=i>0)
            if sleep:s.rooms.append((x,y,zz,rx*.8,ry*.8))
            if i and sleep:s.ladder((x+rx*.6,y+ry*.45,zz-step),(x+rx*.6,y+ry*.3,zz+.5),.45)
        return k

    # ---------- bodies
    def round(s,x,y,z,R,h,m=None,sy=1,bulge=0.,top=1.,door=0,wins=(-55,55),wz=.55,wk=0,step=2.8,sleep=True,ox=0,oy=0,n=32):
        prof=[(R*(1+(top-1)*f+bulge*sin(pi*f)),h*f) for f in [i/7 for i in range(8)]]
        s.rev(x,y,z,prof,m or WICK(),sy,n,y,ox=ox,oy=oy)
        s.floors(x,y,z,R*min(1,top),R*min(1,top)*sy,h,step,sleep)
        def at(a,zz,push=0):
            f=max(0,min(1,(zz-z)/h));r=R*(1+(top-1)*f+bulge*sin(pi*f))+push;px,py=polar(x,y,r,a,sy);return px+ox*f,py+oy*f
        if door is not None:
            px,py=at(door,z+1.2,.03);s.door(px,py,z+.05,door,h=min(2.1,h*.85),shell=y)
        for i in range(max(1,int((h+.5)//step))):
            for a in wins:
                zz=z+i*step+min(h,step)*wz;px,py=at(a,zz,.03);s.win(px,py,zz,a,min(.42,R*.2),y,wk)
        return at
    def roots(s,x,y,z,R,h,n=11,flare=1.7,top=1.,twist=45,r=.17,cols=('7c5040','5b3848','9a6a4c','4a4f86','b99a7c'),over=.4):
        """living roots woven round a room, feet gripping the rug"""
        for i in range(n):
            a=i*360/n+s.r.uniform(-9,9);d=1 if i%2 else -1;pts=[(*polar(x,y,R*flare*s.r.uniform(.9,1.15),a-8*d),z-.1),(*polar(x,y,R*1.12,a),z+.35)]
            for j in range(1,6):
                f=j/5;pts.append((*polar(x,y,R*(1+(top-1)*f)+.12+.08*sin(j*2+i),a+d*twist*f+9*sin(j*1.7+i)),z+h*f*(1+over/h)))
            s.tube(pts,[r*1.7,r,r*.8,r*.5],ROOT(cols[(i*3)%len(cols)]),8,shell=y,wobble=.25)
    def posts(s,x,y,z,w,d,h,r=.2,m=None,cols='gpb'):
        for a in (-1,1):
            for b in (-1,1):s.bound([(x+a*w/2,y+b*d/2,z-.1),(x+a*w/2,y+b*d/2,z+h)],r,cols,1.7,m or BARK())
    def room(s,x,y,z,w,d,h,m=None,door=True,wins=2,wk=1,sleep=True,step=2.8,frame=True,rot=0):
        s.box(x,y,z,w,d,h,m or SPLIT(),rot,y)
        c,si=cos(rad(rot)),sin(rad(rot));f=lambda u,v:(x+u*c-v*si,y+u*si+v*c)
        if frame:
            for a in (-1,1):
                for b in (-1,1):
                    px,py=f(a*w/2,b*d/2);s.tube([(px,py,z-.1),(px,py,z+h+.15)],.17,BARK(),8,False,shell=y if b<0 else None)
            for t in (z+.1,z+h):
                p=[f(a*w/2,b*d/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]
                for a,b in zip(p,p[1:]):s.tube([(*a,t),(*b,t)],.12,BARK(),7,False,shell=y)
        s.floors(x,y,z,min(w,d*1.5)/2,d/2,h,step,sleep)
        if door:s.door(*f(0,-d/2-.02),z+.05,rot,h=min(2.1,h*.85),shell=y)
        for i in range(wins):
            u=(-1 if i%2==0 else 1)*w*.32;k=i//2;zz=z+k*step+min(h,step)*.6
            if zz<z+h:s.win(*f(u,-d/2-.02),zz,rot,min(.4,w*.1),y,wk)
        for a in (-1,1):s.win(*f(a*(w/2+.02),0),z+min(h,step)*.6,rot+a*90,.35,y,wk)
    def vault(s,path,w,h,cols='gpb',m=None,ribs=2.2,ends=(1,0),thatch='gold',lift=0,sleep=True,r=.22,widths=None):
        """bundle hall along any path"""
        p=smooth([(a,b,lift) for a,b in path],5) if len(path)>2 else [V((path[0][0],path[0][1],lift)).lerp(V((path[1][0],path[1][1],lift)),i/6) for i in range(7)]
        rows=[];low=[];acc=0;rr=[0]
        prof=[(-1,0),(-1,.3),(-.93,.55),(-.75,.78),(-.4,.96),(0,1),(.4,.96),(.75,.78),(.93,.55),(1,.3),(1,0)]
        cy=sum(q.y for q in p)/len(p);sect=[]
        for i,q in enumerate(p):
            t=p[min(i+1,len(p)-1)]-p[max(i-1,0)];side=V((t.y,-t.x,0)).normalized();k=1 if not widths else widths[0]+(widths[1]-widths[0])*i/(len(p)-1)
            sect.append([q+side*a*w/2*k+V((0,0,b*h*k)) for a,b in prof])
            if i:acc+=(q-p[i-1]).length
            rr.append(acc)
            if sleep and i%5==2:s.rooms.append((q.x,q.y,q.z+.08,w*.36*k,w*.36*k))
        for i in range(len(p)-1):
            c=(p[i]+p[i+1])/2
            s.grid([sect[i][:3],sect[i+1][:3]],m or REED(),shell=c.y);s.grid([sect[i][8:],sect[i+1][8:]],m or REED(),shell=c.y)
            s.blades([sect[i][2:9],sect[i+1][2:9]],thatch,c.y,6,flip=True)
            s.poly([sect[i][0]+V((0,0,.06)),sect[i+1][0]+V((0,0,.06)),sect[i+1][-1]+V((0,0,.06)),sect[i][-1]+V((0,0,.06))],[(0,1,2,3)],X('Plant7','c3a070',.4))
            for j in (1,9):
                a,b=V(sect[i][j]),V(sect[i+1][j]);o=(a+b)/2-c;o.z=0;o.normalize();n=3
                for g in range(n):s.tube([a+(b-a)*(g/n)+o*.06,a+(b-a)*((g+1)/n)+o*.06+V((0,0,.5))],.04,C('c'),4,False,shell=c.y)
        n=max(1,round(acc/ribs))
        for k in range(n+1):
            i=min(range(len(p)),key=lambda j:abs(rr[j+1]-acc*k/n));q=p[i]
            s.bound([q+(V(v)-q)*1.06 for v in sect[i]],r,cols,1.9,shell=None if k in(0,n) else q.y+.3)
        for e,i,j in ((ends[0],0,1),(ends[1],-1,-2)):
            q=p[i];t=(p[i]-p[j]).normalized();side=V((-t.y,t.x,0));cut=q.y if abs(t.y)>.5 and t.y<0 else None
            k=V(sect[i][5]).z-q.z;pts=sect[i];shell=(q.y+.5) if t.y<-.3 else q.y
            s.poly(pts,[list(range(len(pts)))],WICK('c9a06a'),shell=shell)
            a=math.degrees(math.atan2(t.x,-t.y));fr=lambda u,v,o=.05:q+side*u+t*o+V((0,0,v))
            if e:s.door(*fr(0,.05),a,w=min(1.2,w*.3),h=min(2.2,k*.62),shell=shell)
            s.win(*fr(0,k*.8),a,min(.4,w*.1),shell,2)
            for u in (-.32,.32):s.bound([fr(w*u,0,.16),fr(w*u,k*.72,.16)],r*.6,cols,1.2,shell=shell)
    def mound(s,x,y,z,rx,ry,h,face=.55,door=True,wins=2,blades=1.,m=('rug',)):
        """lifted rug: a pile hill with a hemmed opening"""
        rows=[];n=40
        for j in range(8):
            f=j/7*pi/2;row=[]
            for i in range(n):
                a=2*pi*i/n;px,py=x+rx*cos(f)*sin(a),y-ry*cos(f)*cos(a);k=1+.07*sin(3*a+j*.5)
                row.append((px,max(py,y-ry*face),z+h*sin(f)*k))
            rows.append(row)
        s.grid(rows,m,True,shell=y,roof=True)
        fy=y-ry*face-.05;w=rx*math.sqrt(1-face*face)*.97;H_=h*math.sqrt(1-face*face)
        arc=[(x-w*cos(pi*i/18),fy,z+H_*.95*sin(pi*i/18)) for i in range(19)]
        s.poly(arc,[list(range(19))],ROOT('a86f55'),shell=y);s.tube(arc,.24,ROPE('d96a91'),9,shell=y)
        for p in arc[1:-1]:
            s.tube([(p[0],p[1]-.2,p[2]+.1),(p[0],p[1]-.35,p[2]-.38)],.05,C('b'),5,False,shell=y)
        for i in range(9):
            u=-w*.9+w*1.8*i/8;s.tube([(u,fy-.1,z),(u*.9+x*.1+sin(i)*.3,fy-.12,z+H_*.75*math.sqrt(max(.05,1-((u-x)/w)**2)) )],[.14,.05],ROOT(),6,shell=y) if abs(u-x)>1 else None
        if door:s.door(x,fy-.1,z,0,h=min(2.1,H_*.7),shell=y)
        for i in range(wins):
            s.win(x+(-1 if i%2==0 else 1)*w*(.45+.2*(i//2)),fy-.1,z+H_*.38,0,min(.4,H_*.12),y,0)
        for i in range(int(rx*ry*9*blades)):
            a=s.r.uniform(0,2*pi);f=math.asin(s.r.random()**.8)
            p=V((x+rx*cos(f)*sin(a),y-ry*cos(f)*cos(a),z+h*sin(f)))
            if p.y<fy:continue
            s.tuft(p,s.r.uniform(.25,.5),THATCH['pile'][1],shell=y,roof=True)
        s.rooms+=[(x,y-.1,z+.06,rx*.6,ry*.45)];s.disc(x,y,z+.05,rx*.8,X('Plant7','c3a070',.4),ry*.65/rx)
    def spindle(s,x,y,z,R,h,cols=('e3d6c6','e58aa8','e0ad4c'),door=0,wins=(-40,40),bands=6,top=.5,belly=.34,step=2.8,whorl=True):
        pf=lambda f:R*(.72+belly*sin(pi*min(1,f*1.15))**1.3-(.72-top)*f**3)
        for i in range(bands*2):
            a,b=i/(bands*2),(i+1)/(bands*2)
            s.rev(x,y,z,[(pf(a),h*a),(pf((a+b)/2)+.05,h*(a+b)/2),(pf(b),h*b)],X('Cord7',COL.get(cols[i%len(cols)],cols[i%len(cols)]),.6),shell=y)
        if whorl:
            s.rev(x,y,z,[(R*1.25,0),(R*1.3,.22),(R*.8,.4)],X('Cord5','7c4a33',.5),shell=y)
        k=s.floors(x,y,z,R*.65,R*.65,h,step)
        if door is not None:s.door(*polar(x,y,pf(1.2/h)+.06,door),z+.2,door,shell=y,w=min(1.1,R*.6))
        for i in range(k):
            for a in wins:
                zz=z+i*step+1.7
                if zz<z+h*.95 and (i or abs(a-(door or 0))>28):s.win(*polar(x,y,pf((zz-z)/h)+.08,a+i*23*(1 if a>0 else -1)),zz,a+i*23*(1 if a>0 else -1),min(.38,R*.2),y)
        return lambda f,a,o=.1:(*polar(x,y,pf(f)+o,a),z+h*f)
    def hoop(s,x,y,z,R,L,m=None,door=True,spokes=12,rim='b',front=None,sleep=True):
        """round front of bent bristlecone"""
        c=z+R*.86;f=y-L/2;ring=lambda r,yy:[(x+r*sin(2*pi*i/32),yy,max(z,c-r*cos(2*pi*i/32))) for i in range(33)]
        s.grid([ring(R,f),ring(R,f+L)],m or PLANK('a98a88'),shell=y)
        s.poly(ring(R,f+L)[:-1],[list(range(32))],SPLIT('8f6a70'))
        s.poly(ring(R*.98,f+.05)[:-1],[list(range(32))],front or REED('c9b49c'),shell=y)
        s.tube(ring(R,f-.05),.24,BARK(),9,False,shell=y);s.tube(ring(R*.82,f-.1),.1,ROPE(rim),7,False,shell=y)
        for i in range(spokes):
            a=2*pi*(i+.5)/spokes;e=(x+R*.8*sin(a),f-.12,max(z,c-R*.8*cos(a)));st=(x+R*.36*sin(a),f-.12,c-R*.36*cos(a))
            if cos(a)>.8:continue
            s.tube([st,e],.035,C('c'),4,False,shell=y)
        if door:s.door(x,f-.1,z+.05,0,h=min(2.1,R*1.1),shell=y)
        s.win(x,f-.1,c+R*.36,0,R*.17,y)
        for a in (-1,1):s.win(x+a*R*.985,y,c,a*90,R*.15,y)
        s.disc(x,y,z+.08,R*.7,X('Plant7','c3a070',.4),L/R*.6)
        if sleep:s.rooms.append((x,y,z+.1,R*.62,L*.36))
        return c
    def nest(s,x,y,z,rx,ry,h,m=None,door=0,wins=(-50,50),sticks=1.,cols=('6a4536','a97c58','c49673','4a3040'),open_top=False):
        prof=[(.3,0),(.72,.07),(.96,.25),(1,.5),(.92,.75),(.75,1)]
        s.rev(x,y,z,[(rx*a,h*b) for a,b in prof],m or SPLIT('8a6048'),ry/rx,shell=y)
        def at(a,f,o=.06):
            for (r0,b0),(r1,b1) in zip(prof,prof[1:]):
                if b0<=f<=b1:r=r0+(r1-r0)*(f-b0)/(b1-b0);break
            return (x+(rx*r+o)*sin(rad(a)),y-(ry*r+o)*cos(rad(a)),z+h*f)
        for i in range(int(55*sticks)):
            a=s.r.uniform(0,360);f=s.r.uniform(.1,.95);d=s.r.choice((-1,1))*s.r.uniform(20,45)
            s.tube([at(a-d,max(.06,f-.08)),at(a,f,.17),at(a+d,min(1,f+.1))],.06,BARK(cols[i%len(cols)]),5,shell=y)
        s.disc(x,y,z+h*.12,rx*.8,X('Plant7','c3a070',.4),ry/rx);s.rooms.append((x,y,z+h*.13,rx*.62,ry*.62))
        if door is not None:
            p=at(door,.2,.3);s.door(p[0],p[1],p[2],door,h=min(2,h*.6),shell=y)
        for a in wins:
            p=at(a,.55,.25);s.win(*p,a,min(.38,h*.13),y)
        return at
    def stilts(s,x,y,z,rx,ry,n=5,g=0,r=.2,lean=1.25,cols='cg'):
        for i in range(n):
            a=360*(i+.5)/n;s.bound([(*polar(x,y,rx*lean,a,ry/rx),g-.1),(*polar(x,y,rx*.9,a+6,ry/rx),(z+g)/2),(*polar(x,y,rx*.7,a,ry/rx),z+.4)],r,cols,1.6,BARK())
    def loom(s,x,y,z,w,h,warp='crb',n=22,r=.22,weft=0.,rot=0,lean=0):
        c,si=cos(rad(rot)),sin(rad(rot));f=lambda u,v:(x+u*c,y+u*si+lean*v/h,z+v)
        for a in (-1,1):s.bound([f(a*w/2,-.1),f(a*w/2,h+.6)],r,'gcr',1.6,BARK())
        for v in (h,.35):s.tube([f(-w/2-.4,v),f(w/2+.4,v)],r*.75,BARK('d'),8,False)
        for i in range(n):
            u=-w/2+.3+(w-.6)*i/max(1,n-1);s.tube([f(u,.4),f(u,h)],.025,C(warp[i%len(warp)]),4,False)
        k=int(h*weft/.22)
        for i in range(k):s.tube([f(-w/2+.3,.5+i*.22),f(0,.55+i*.22),f(w/2-.3,.5+i*.22)],.085,WOOL(warp[i%len(warp)]),5,False)

    # ---------- roofs
    def tuft(s,p,L,cols,d=None,shell=None,roof=True,n=4):
        p=V(p)
        for i in range(n):
            e=V((s.r.uniform(-.6,.6),s.r.uniform(-.6,.6),1)) if d is None else V(d)+V([s.r.uniform(-.35,.35) for _ in range(3)])
            e.normalize();w=e.cross(V((s.r.random(),s.r.random(),.3))).normalized()*L*.07
            s.poly([p-w,p+w,p+e*L*s.r.uniform(.7,1.2)],[(0,1,2)],C(cols[s.r.randrange(len(cols))]),shell=shell,roof=roof)
    def blades(s,rows,kind,cy,dens=14,flip=False,L=.6):
        """thatch over a grid whose first row is the ridge"""
        t,cols,*tn=THATCH[kind];s.grid(rows,X(f'Plant{t}',tn[0] if tn else 'ffffff',.45),shell=cy,roof=True)
        for j in range(len(rows)-1):
            for i in range(len(rows[0])-1):
                a,b,c,d=[V(v) for v in (rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i])]
                A=((b-a).cross(d-a).length+(b-c).cross(d-c).length)/2;n=A*dens
                n=int(n)+(s.r.random()<n-int(n))
                nr=(b-a if (b-a).length>.01 else c-d).cross(d-a)
                if nr.length<1e-5:nr=V((0,0,1))
                nr.normalize()
                if nr.z<0:nr=-nr
                down=(d-a).normalized()
                if flip:
                    down=V((nr.x,nr.y,0));down=V((0,0,-1)) if down.length<.1 else down
                    down=(down-nr*down.dot(nr)).normalized() if abs(down.dot(nr))<.99 else V((1,0,0))
                for k in range(n):
                    u,v=s.r.random(),s.r.random();p=a.lerp(b,u).lerp(d.lerp(c,u),v);e=(down+nr*s.r.uniform(.12,.4)+V([s.r.uniform(-.17,.17) for _ in range(3)])).normalized()
                    w=e.cross(nr).normalized()*L*.07;q=L*s.r.uniform(.6,1.3)
                    s.poly([p-w,p+w,p+e*q],[(0,1,2)],C(cols[min(2,int(s.r.random()*3))]),shell=cy,roof=True)
    def cone(s,x,y,z,R,h,kind='leaf',sy=1,ox=0,oy=0,sag=.12,R0=0.05,n=24,dens=14,knot=True):
        rows=[]
        for j in range(6):
            f=j/5;r=R0+(R-R0)*(f-sag*sin(pi*f));g=1-f
            rows.append([(x+ox*g+r*sin(2*pi*i/n),y+oy*g-r*sy*cos(2*pi*i/n),z+h*g) for i in range(n+1)])
        s.blades(rows,kind,y,dens)
        if knot:
            p=(x+ox,y+oy,z+h);s.tube([(p[0],p[1],p[2]-.2),(p[0],p[1],p[2]+.3)],.16,ROPE('g'),8,False,shell=y,roof=True);s.tuft((p[0],p[1],p[2]+.25),.8,THATCH[kind][1],n=14,shell=y)
    def dome(s,x,y,z,R,h,kind='leaf',sy=1,dens=14):
        n=24;rows=[[(x+R*max(.02,sin(pi/2*j/6))*sin(2*pi*i/n),y-R*sy*max(.02,sin(pi/2*j/6))*cos(2*pi*i/n),z+h*cos(pi/2*j/6)) for i in range(n+1)] for j in range(7)]
        s.blades(rows,kind,y,dens)
    def gable(s,x,y,z,w,d,h,kind='muhly',axis='x',ridge=1.,skew=0,sag=.2,dens=14,h2=None,m=None):
        """ridge along x or y; ridge<1 makes hips"""
        T=(lambda a,b,c:(x+a,y+b,z+c)) if axis=='x' else (lambda a,b,c:(x-b,y+a,z+c));h2=h if h2 is None else h2
        for side in (-1,1):
            rows=[]
            for j in range(5):
                f=j/4;hw=w/2*(ridge+(1-ridge)*f);row=[]
                for i in range(9):
                    u=-1+i/4;hh=(h+(h2-h)*(u+1)/2)-sag*(1-u*u)
                    row.append(T(u*hw+skew*(1-f),side*d/2*(f-.08*sin(pi*f)),hh*(1-f)))
                rows.append(row)
            if m:s.grid(rows,m,shell=y,roof=True)
            else:s.blades(rows,kind,y,dens)
        for e,hh in ((-1,h),(1,h2)):
            top=(e*w/2*ridge+skew,0,hh);a,b=(e*w/2,-d/2,0),(e*w/2,d/2,0)
            if ridge>.97:s.poly([T(e*w/2*.88+skew*(i==0),v*.88,max(0,c-.25)) for i,(_,v,c) in enumerate((top,a,b))],[(0,1,2)],WICK('9a6f55'),shell=y,roof=True)
            elif not m:s.blades([[T(*top)]*5,[T(*(V(top).lerp(V(a).lerp(V(b),i/4),.5))) for i in range(5)],[T(*(V(a).lerp(V(b),i/4))) for i in range(5)]],kind,y,dens)
        s.tube([T(-w/2*ridge+skew,0,h+.05),T(skew,0,(h+h2)/2-sag+.05),T(w/2*ridge+skew,0,h2+.05)],.14,ROPE(),7,shell=y,roof=True)
    def shed(s,a,b,c,d,kind='blade',dens=14,m=None,cy=None):
        """a-b is the high edge, d-c the low one"""
        a,b,c,d=map(V,(a,b,c,d));rows=[[a.lerp(d,j/4).lerp(b.lerp(c,j/4),i/6)-V((0,0,.15*sin(pi*j/4))) for i in range(7)] for j in range(5)]
        cy=(a.y+b.y+c.y+d.y)/4 if cy is None else cy
        if m:s.grid(rows,m,shell=cy,roof=True)
        else:s.blades(rows,kind,cy,dens)
    def leaf(s,x,y,z,R,col='87996f',tilt=0,cup=.22,pole=None,a=0,ribs=11,funnel=False):
        """one skein-parasol leaf"""
        n=44;c,si=cos(rad(a)),sin(rad(a));rows=[]
        def pt(f,i):
            r=R*f*(1+(.1*abs(sin(i*pi*ribs/n)) if f>.8 else 0));u,v=r*sin(2*pi*i/n),-r*cos(2*pi*i/n)
            dz=(cup*R*f*f if funnel else cup*R*(.25-f*f))+.07*R*f*sin(i*2*pi*ribs/n)*.4+tilt*(u*c+v*si)
            return (x+u,y+v,z+dz)
        s.grid([[pt(f,i) for i in range(n)] for f in (.03,.3,.55,.8,1.)],X('Plant10',col,.5),True,shell=y,roof=True)
        for i in range(ribs):
            k=int(i*n/ribs);s.tube([V(pt(f,k))+V((0,0,.05)) for f in (.03,.4,.7,1.)],[.07,.02],C('c9b98a'),4,shell=y,roof=True)
        if pole is not None:s.tube([(x+.2,y,pole),(x-.15,y,(z+pole)/2),(x,y,z)],[.3,.15],ROOT('8a5a4a'),8)
    def netroof(s,apex,rim,col='o',m=None,sag=.5,rings=5,fill=True):
        A_=V(apex);R=[V(p) for p in rim];L=[]
        for j in range(rings+1):
            f=j/rings;row=[]
            for i,p in enumerate(R):
                q=R[(i+1)%len(R)]
                for k in range(5):
                    e=p.lerp(q,k/5);e=e+(A_-e)*.12*sin(pi*k/5)
                    row.append(A_.lerp(e,f*.98+.02)-V((0,0,sag*sin(pi*f))))
            L.append(row)
        cy=sum(p.y for p in R)/len(R)
        if fill:s.grid(L,m or CLOTH(col),True,shell=cy,roof=True,smooth=False)
        up=V((0,0,.07))
        for row in L[1:]:s.tube([p+up for p in row+row[:1]],.045,C('c' if fill else col),4,False,shell=cy,roof=True)
        for i in range(0,len(L[0]),1 if not fill else 2):s.tube([r[i]+up for r in L],.035,C('c' if fill else col),4,False,shell=cy,roof=True)
    def netting(s,a,b,c,d,col='c',nu=8,nv=5,sag=.3,r=.03):
        a,b,c,d=map(V,(a,b,c,d));g=[[a.lerp(b,i/nu).lerp(d.lerp(c,i/nu),j/nv)-V((0,0,sag*sin(pi*i/nu)*sin(pi*(j+.5)/(nv+1)))) for i in range(nu+1)] for j in range(nv+1)]
        for row in g:s.tube(row,r,C(col),4,False)
        for i in range(nu+1):s.tube([row[i] for row in g],r,C(col),4,False)
