import numpy as np,sys,json
sys.path[:0]=['weave','trail']
from kit import *
H=np.fromfile('trail/height.bin','<f4').reshape(1201,1201).astype(float);G=np.load('trail/graded.npy');import os;os.chdir('trail');import lantern_mound as LM;os.chdir('..')
O=np.array([-314.,134.]);B=13.7406;TH=90.;S=np.array([-178.,126.]);FL=1.3;d0=np.arctan2(S[1]-O[1],S[0]-O[0]);kd=cKDTree(G[:,:2])
def gh(x,z): return LM.ground(H,np.c_[np.atleast_1d(x)+O[0],np.atleast_1d(z)+O[1]])-B
def real(x,z):                          # height of the finished ground mesh, trail dip included
    from scipy.interpolate import LinearNDInterpolator as LI
    V=[]
    for k in('B3','Centre'):
        b=open(f'trail/ground/{k}_new.bin','rb').read();n=int(np.frombuffer(b,'<i4',1)[0]);V.append(np.frombuffer(b,'<f4',n*13,8).reshape(-1,13)[:,:3])
    V=np.concatenate(V).astype(float);c=O+[x.mean(),z.mean()];V=V[np.hypot(V[:,0]-c[0],V[:,2]-c[1])<12];return LI(V[:,[0,2]],V[:,1])(x+O[0],z+O[1])-B
C={k:srgb(v) for k,v in dict(ivory='#ead3b0',cream='#e3c9c4',shell='#d3b3b4',root='#cdb692',root2='#a98d7a',rootd='#8a7266',rose='#8d5560',plum='#633647',pink='#b58a96',coral='#b98a68',gold='#c6a272',blue='#6a6f8c',ebony='#4a4148',green='#8b9468').items()}
PR=np.array([(0,16.7),(.045,13.2),(.134,10),(.25,9),(.375,9.3),(.509,12.5),(.643,16.7),(.759,17.7),(.857,14.1),(.9375,7.1),(1,.4)])
from scipy.interpolate import CubicHermiteSpline
sl=np.gradient(PR[:,1],PR[:,0]);sl=np.array([(PR[min(i+1,10),1]-PR[max(i-1,0),1])/(PR[min(i+1,10),0]-PR[max(i-1,0),0]) for i in range(11)]);HR=CubicHermiteSpline(PR[:,0],PR[:,1],sl);rad=lambda t:HR(np.clip(t,0,1))
AR=np.linspace(0,1,2001);al=np.r_[0,np.cumsum(np.hypot(np.diff(AR*TH),np.diff(rad(AR))))];arc=lambda t:np.interp(t,AR,al);inv=lambda s:np.interp(s,al,AR)
def surf(a,t,off=0.):
    a,t=np.broadcast_arrays(np.asarray(a,float),np.asarray(t,float));r=rad(t);dr=HR(np.clip(t,0,1),1)/TH;n=np.stack([np.cos(a),-dr,np.sin(a)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return np.stack([np.cos(a)*r,t*TH,np.sin(a)*r],-1)+n*(np.asarray(off)[...,None] if np.ndim(off) else off),n
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def door(a,z,m=0.):                    # inside the pointed doorway?
    s=((a-d0+np.pi)%(2*np.pi)-np.pi)*15;y=z-FL;w=np.where(y<4,3.2,3.2*np.sqrt(np.clip(1-(np.maximum(y-4,0)/7.2)**1.7,0,1)));return (np.abs(s)<w+m)&(y<11.2+m)
N=11;SP=2*np.pi/N;rng=np.random.default_rng(8)
def ribs():
    R=[]
    for i in range(N):
        b=d0+(i+.5)*SP
        for s1 in(-1,1):
            for s2 in(-1,1): R.append((b,s1,s2))
    return R
def ra(b,s1,s2,t): return b+SP/4*s1*sm(.16,.36,t)+SP/8*s2*sm(.42,.6,t)
def grow(a,t):
    z=t*TH;k=.16*(1-.35*sm(.5,.9,t));da=k*(np.sin(5*a+z*.55)+.8*np.sin(11*a-z*.83+1.3)+.5*np.sin(23*a+z*1.7+.6));dz=k*(np.sin(7*a+z*.47+2)+.8*np.sin(13*a-z*.91)+.5*np.sin(29*a+z*1.3+4));f=sm(.03,.09,t)*(1-sm(.93,.965,t));return a+da*f/np.maximum(rad(t),2.),t+dz*f/TH
KZ=.8;DK=71.;W0,W1=72.1,75.5                      # deck height and the window band, where there is lace but no skin
LN=[]
def build(lod):
    m=Mesh();f=Mesh();LN.clear();hs=[4,3,2][lod];LIT=.55
    def line(a,t,r,col,layer=ROPE,off=.12,lit=LIT,vlen=None,reps=1.):
        a=np.asarray(a,float);t=np.asarray(t,float);a,t=grow(a,t);r=np.broadcast_to(r,a.shape)*(1+(.16*np.sin(a*37+t*TH*2.1)+.13*np.sin(a*61-t*TH*3.3) if layer==ROPE else 0));k=~door(a,t*TH,.9)&(t<.975);j=0
        while j<len(a):
            if not k[j]:j+=1;continue
            e=j
            while e<len(a) and k[e]:e+=1
            if e-j>1:
                LN.append((a[j:e].copy(),t[j:e].copy(),float(np.mean(r))))
                p,n=surf(a[j:e],t[j:e],off);big=layer==CHAIN and lod<2 and np.mean(r)>.4;f.tube(p,r[j:e],layer,col,([14,8,3][lod] if big else [6,4,3][lod] if layer==CHAIN else hs),n,np.radians(112),reps,vlen,lit=lit,flute=(.2 if big and lod==0 else 0.))
                w_=(t[j:e]*TH>W0)&(t[j:e]*TH<W1);w_=w_|np.r_[w_[1:],False]|np.r_[False,w_[:-1]];w_=w_|np.r_[w_[1:],False]|np.r_[False,w_[:-1]]
                if len(w_)>1 and ((t[j:e]*TH).min()<W0)&((t[j:e]*TH).max()>W1) and not w_.any(): w_[:]=True
                if lod==0 and w_.any():                                         # seen from the deck as well: close the backs of these, run by run
                    c_=np.flatnonzero(np.diff(np.r_[0,w_.astype(int),0]))
                    for i0,i1 in zip(c_[::2],c_[1::2]):
                        if i1-i0>1: f.tube(p[i0:i1],r[j:e][i0:i1],layer,col,4 if big else 3,-n[i0:i1],np.radians(80),reps*.5,vlen,lit=lit*.6)
            j=e
    # ribs: 11 trunks fork into 22, then 44, crocheted like chain stitch
    for (b,s1,s2) in ribs():
        for seg,(t0,t1,own) in enumerate(((.0,.17,s1<0 and s2<0),(.16,.43,s2<0),(.42,.972,True))):
            if not own:continue
            L=arc(t1)-arc(t0);t0=.075 if seg==0 and abs(np.sin((b-d0)/2))<.2 else max(t0,.03);t=inv(np.linspace(arc(t0),arc(t1),max(4,int(L/[1.3,2.4,5.][lod]))));a=ra(b,s1 if seg>0 else 1e-9,s2 if seg>1 else 1e-9,t);r=np.interp(t,[0,.1,.2,.42,.6,.8,.95,1],[1.15,.9,.62,.47,.33,.31,.21,.12]);r=r*(sm(t0-.004,t0+.035,t)*.9+.1 if seg==0 else 1);line(a,t,r,C['ivory']*(1+.03*np.sin(b*9+s1*2+s2)),CHAIN,.18,LIT*.7,[6.5,4.4,3.2][seg])
    # lace between the ribs
    def cellw(t): return rad(t)*2*np.pi/44
    def bar(t,r=.15,wob=0.,k=0): a=np.linspace(0,2*np.pi,[177,89,45][lod]);line(a+d0,np.clip(t+wob*np.sin(22*a+k)/TH,0,1),r,C['cream'],ROPE,.16,vlen=.9)
    def ring(ac,tc,Rr,r=.14,inner=0,spokes=0,st=1.):
        q=[18,12,7][lod];p=np.linspace(0,2*np.pi,q+1)
        def pt(R_,p): t=inv(arc(tc)+R_*st*np.sin(p));return ac+R_*np.cos(p)/np.maximum(rad(t),1.),t
        a,t=pt(Rr,p);line(a,t,r,C['cream'],ROPE,.2,vlen=.8)
        if inner and lod<2: a,t=pt(Rr*inner,p[::1]);line(a,t,r*.8,C['shell'],ROPE,.16,vlen=.8)
        if spokes and lod<2:
            for k in range(spokes): w=2*np.pi*(k+.5)/spokes;a,t=zip(*[pt(x,w) for x in(Rr*(inner or .12),Rr)]);line(np.array(a),np.array(t),r*.7,C['cream'],ROPE,.14,vlen=.7)
    def cross(a0,a1,t0,t1,r=.12,sag=0.):
        u=np.linspace(0,1,[6,4,2][lod]);T=inv(arc(t0)+(arc(t1)-arc(t0))*u);line(a0+(a1-a0)*u,T,r,C['cream'],ROPE,.14,vlen=.8);line(a1+(a0-a1)*u,T,r,C['cream'],ROPE,.2,vlen=.8)
    def picots(t,n,l,r=.09):
        if lod>1:return
        for k in range(n):
            a=d0+2*np.pi*(k+.5)/n;line(np.array([a,a]),np.array([t-l/TH/2,t+l/TH/2]),r,C['shell'],ROPE,.13,vlen=.6)
    # wide openings low down: webs like roots and big doilies
    for i in range(N):
        c=d0+i*SP
        for (t0,t1) in((.15,.185),(.185,.222)) : cross(c-SP*.36,c+SP*.36,t0,t1,.15)
        if i: ring(c,.098,2.0,.19,.55,8);ring(c,.142,1.0,.15);(cross(c-SP*.4,c+SP*.4,.03,.072,.17) if i not in(1,N-1) else None)
        else: ring(c,.152,.8,.15)
    for t in(.072,.125): bar(t,.19)
    for t in(.185,.222,.236): bar(t,.15)
    s=float(arc(.236));row=0
    while True:                                                       # rows that follow the cell width, up the neck and over the bulb
        w=2*cellw(inv((s)));tw=inv((s));kind=['ring','x','dia','bigring','x','arch','ring','net'][row%8];hgt=w*{'ring':1.02,'x':.95,'dia':1.25,'bigring':2.05,'arch':1.15,'net':1.5}[kind];t1=inv((s)+hgt)
        if t1>.955:break
        n=22;t_m=inv((s)+hgt/2);r=np.interp(t_m,[.25,.5,.8,.95],[.105,.11,.115,.08])
        for i in range(n):
            c=d0+(i+.5*(row%2))*2*np.pi/n;h_=np.pi/n
            if kind=='ring': ring(c,t_m,w*.46,r,.5,6)
            elif kind=='x': cross(c-h_,c+h_,tw,t1,r)
            elif kind=='dia':
                u=np.linspace(0,1,[8,5,3][lod])
                for g in(-1,1): line(c+g*h_*np.sin(np.pi*u),inv((s)+hgt*u),r,C['cream'],ROPE,.17,vlen=.8)
                if lod<2:ring(c,t_m,w*.16,r*.8)
            elif kind=='bigring' :
                if i%2==0: ring(c+h_,t_m,w*.98,r*1.25,.62,12);ring(c+h_,t_m,w*.3,r)
                elif lod<2: ring(c+h_,inv((s)+hgt*.15),w*.17,r*.8);ring(c+h_,inv((s)+hgt*.85),w*.17,r*.8)
            elif kind=='arch':
                u=np.linspace(-1,1,[9,6,4][lod]);line(c+h_*u,inv((s)+hgt*(.95-.9*u*u)),r,C['cream'],ROPE,.17,vlen=.8)
                if lod<2: line(c+h_*.55*u,inv((s)+hgt*(.6-.55*u*u)),r*.8,C['shell'],ROPE,.14,vlen=.8)
            else:
                cross(c-h_,c,tw,t_m,r);cross(c,c+h_,tw,t_m,r);cross(c-h_,c,t_m,t1,r);cross(c,c+h_,t_m,t1,r)
        bar(t1,r*1.15);picots(inv(arc(t1)+.28),88,.5,r*.6)
        s+=hgt
        if row%3==2: s+=.55;bar(inv(s),r*1.1)
        row+=1
    for t in(.957,.968): bar(t,.12)
    # the spike, wound with cord
    m.lathe([0,0,0],[(1.75,86.6),(2.0,87.3),(1.95,88.2),(1.6,89.2),(1.15,90.2)],WEAVE,C['ivory']*.9,[20,12,8][lod],4.,3.,lit=.15)
    u=np.linspace(0,1,[26,14,7][lod]);m.tube(np.c_[.28*np.sin(u*5),88.6+u*12.4,.28*np.sin(u*4+1)-.23],.03+1.2*(1-u)**1.25,CHAIN,C['ivory'],[24,10,6][lod],reps=1,vlen=7.,flute=[.2,.15,0][lod],lit=.1*(1-u),cap=lod==0)
    # root feet: buttresses that grow out of the ribs and run over the rug
    ng=0
    def clear(p): return kd.query(p[:,[0,2]]+O)[0]
    for i in range(N):
        a=d0+(i+.5)*SP;k_=3 if i not in(0,N-1) else 2
        for q in range(k_):
            e=(q-(k_-1)/2)*.26;side=0
            if i==0:e=abs(e)+.06;side=1
            if i==N-1:e=-abs(e)-.06;side=-1
            ln=rng.uniform(10,24)*(1.12 if q==1 else .9);curl=rng.uniform(-.28,.28)+e*.5
            if side:curl=side*abs(curl)+side*.12
            Rr=rng.uniform(1.05,1.6)*(1.2 if q==1 else 1)
            for tr in range(5):
                at=lambda r,up,u:(lambda an:np.array([np.cos(an)*r,gh(np.cos(an)*r,np.sin(an)*r)[0]+up,np.sin(an)*r]))(a+e*1.1+curl*u+.05*np.sin(u*9+i))
                K=[surf(a+e*.05,.21,.0)[0],surf(a+e*.25,.145,.45)[0],surf(a+e*.5,.085,.95)[0],surf(a+e*.85,.04,1.5)[0],at(19.6,Rr*.5,0)]+[at(19.6+ln*u,Rr*.42*(1-u)-.7*u**5,u) for u in(.16,.33,.5,.67,.84,1.)];p=cr(K,[62,34,16][lod]);c=clear(p);far=np.hypot(p[:,0],p[:,2])>15
                if (c[far]>3.6).all():break
                ln*=.72;curl+=.12*(side or (1 if q>0 else -1))
            else:
                if side==0:continue
            u=np.linspace(0,1,len(p));r=.12+Rr*sm(0,.34,u)*(1-.93*sm(.36,1.,u));col=C['root']*(1-u[:,None]*.35)+C['root2']*u[:,None]*.35;mix=(1-sm(.05,.3,u))[:,None];col=col*(1-mix)+C['ivory']*mix
            m.tube(p,r,CHAIN,col*(1+.05*np.sin(i*5+q*3)),[24,12,5][lod],reps=1.,vlen=8.5,flat=.9,lit=.3*(1-sm(0,.25,u)),vo=q*.3+i*.17,flute=[.2,.13,0][lod]);ng+=1
            if lod<2 and ln>9:                                               # side toes
                for w in(-1,1):
                    j=int(len(p)*(.55+.1*w*.5));b=p[j];dr=nz(p[j+2]-p[j-2]);nr=np.array([-dr[2],0,dr[0]])*w;l=ln*rng.uniform(.28,.42);K=[b+np.array([0,0,0])]+[(lambda z:np.array([z[0],gh(z[0],z[2])[0]+r[j]*.4*(1-x)-.5*x**4,z[2]]))(b+(dr*.9+nr*.75*x)*l*x) for x in(.25,.5,.75,1.)];tp=cr(K,[18,9][lod])
                    if (clear(tp)<3.2).any():continue
                    x=np.linspace(0,1,len(tp));m.tube(tp,.06+r[j]*.72*(1-x)**.8,WEAVE,C['root2']*(1-.15*x[:,None]),[8,6][lod],reps=1.,vlen=2.6,flat=.86,cap=True)
    # doorway: a braid of rose cord round a pointed arch
    y=np.r_[np.linspace(-1.2,4,14)[:-1],4+7.2*np.sin(np.linspace(0,np.pi/2,18))**1.];w=np.where(y<4,3.2,3.2*np.sqrt(np.clip(1-(np.clip(y-4,0,7.2)/7.2)**1.7,0,1)));s=np.r_[-w,w[::-1][1:]];Y=np.r_[y,y[::-1][1:]]
    rr=rad(np.clip((FL+np.maximum(Y,0))/TH,0,1))+.15;rr=np.minimum(rr,15.6);ca,sa=np.cos(d0),np.sin(d0);ar=np.stack([ca*rr-sa*s*1.12,FL+Y+np.where(Y>4,.35,0),sa*rr+ca*s*1.12],1);P_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ar,axis=0),axis=1))];u=np.linspace(0,P_[-1],120);ar=np.stack([np.interp(u,P_,ar[:,k]) for k in range(3)],1)
    m.rope(ar,.46,4,.36,2.9,ROPE,[C['rose']*1.1,C['plum'],C['ivory']*.9,C['pink']],[9,6,4][lod],[.24,.45,1.1][lod],vlen=2.2)
    for k in(-1,1):
        st=[(3.2*1.0)*k];b=np.array([ca*15.5-sa*3.75*k,FL-1.2,sa*15.5+ca*3.75*k]);m.lathe(b,[(.95,0),(1.15,.5),(1.15,1.9),(1.12,2.02)],COIL,C['gold']*.8,[16,10,6][lod],2.,1.6);m.disc(b+[0,2.02,0],1.12,C['gold']*1.15,n=[16,10,6][lod])
    m.save(f'weave/lan_frame{lod}.npz');f.save(f'weave/lan_lace{lod}.npz');print('lod',lod,'frame',m.tris(),'lace',f.tris(),'roots',ng,'rows',row)
    if lod==0:
        cloth_tex()
        # floor: one long cord coiled round and round
        g=Mesh();RF=14.04;e=np.linspace(0,RF,25);cols=['rose','gold','coral','ivory','plum','gold','ivory','rose','ebony','pink'];A=np.linspace(0,2*np.pi,129)
        for a0,a1,k in zip(e[:-1],e[1:],range(24)):
            c=C[cols[(k*3)%10]]*.8;V=np.array([[np.cos(x)*r,FL+.005,np.sin(x)*r] for r in(a0,a1) for x in A]);U=np.array([[x/(2*np.pi)*max(1,round(2*np.pi*(a0+a1)/2/3.)),(r-a0)*.55+a0*.61] for r in(a0,a1) for x in A]);q=np.arange(128);T=np.r_[np.c_[q,q+1,q+129],np.c_[q+1,q+130,q+129]]
            fn=np.cross(V[T[128,1]]-V[T[128,0]],V[T[128,2]]-V[T[128,0]]);T=T if fn[1]>0 else T[:,::-1];U=U[:,::-1];g.add(V,np.tile([0,1.,0],(258,1)),U,PLANK,c,T,0.,.1)
        # a woven mat that slopes from the floor down to the path
        rs=np.linspace(13.6,16.4,9);ss=np.linspace(-2.75,2.75,15);ca,sa=np.cos(d0),np.sin(d0);X=np.array([[ca*r-sa*w,0,sa*r+ca*w] for r in rs for w in ss]);gy=real(X[:,0],X[:,2]).reshape(9,15)-.01;e=gy[-1]-.06;k=((rs-rs[0])/(rs[-1]-rs[0]))[:,None];Y=np.maximum((FL+.02)*(1-k)+e*k,gy+.03*(k<.99));X[:,1]=Y.ravel();print('mat',Y[:,[0,3,7,11,14]].round(2).T.tolist(),'ground',gy[:,[0,3,7,11,14]].round(2).T.tolist())
        q=(np.arange(8)[:,None]*15+np.arange(14)).ravel();T=np.r_[np.c_[q,q+1,q+15],np.c_[q+1,q+16,q+15]];fn=np.cross(X[T[0,1]]-X[T[0,0]],X[T[0,2]]-X[T[0,0]]);T=T if fn[1]>0 else T[:,::-1];dy=np.gradient(Y,rs,axis=0).ravel();Nn=nz(np.c_[-dy*ca,np.ones(135),-dy*sa]);bands=np.array([C['rose'],C['gold'],C['cream'],C['plum'],C['pink'],C['cream'],C['gold'],C['rose']])*.8
        for i in range(8): I=np.r_[i*15:(i+2)*15];g.add(X[I],Nn[I],np.c_[np.repeat(rs[i:i+2],15)*.6,np.tile(ss,2)/2.6],PLANK,bands[i],np.where(True,T[(T.min(1)>=i*15)&(T.max(1)<(i+2)*15)]-i*15,0),0.,.1)
        g.save('weave/lan_floor.npz');print('floor',g.tris())
def cloth_tex():
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    W,Hh=4096,4096;I=Image.new('L',(W,Hh),0);D=ImageDraw.Draw(I)
    for a,t,r in LN:
        x=((np.unwrap(a)-d0)/(2*np.pi)+.5)*W;px=max(2,r*2/(2*np.pi*rad(t.mean()))*W)
        for o in(-W,0,W): D.line([(q+o,(1-v)*Hh) for q,v in zip(x,t)],fill=255,width=int(round(px)),joint='curve')
    L_=np.asarray(I)/255.;L_=L_.reshape(2048,2,2048,2).mean((1,3));sh=np.clip(nd.gaussian_filter(L_,(5,4),mode=('nearest','wrap'))*1.15,0,1);wide=nd.gaussian_filter(L_,(22,18),mode=('nearest','wrap'))
    t=1-(np.arange(2048)+.5)/2048;k=np.array([0,.06,.16,.28,.42,.56,.70,.84,.95,1.]);K=np.array([[1,.52,.22],[1,.58,.25],[1,.66,.30],[1,.74,.40],[1,.83,.55],[1,.90,.66],[1,.93,.70],[1,.89,.60],[1,.80,.48],[1,.72,.40]]);g=np.stack([np.interp(t,k,K[:,c]) for c in range(3)],1)[:,None];br=np.interp(t,k,[.80,.82,.84,.84,.84,.86,.9,1.,1.,.95])[:,None]
    r_=np.random.default_rng(3);f=lambda sy,sx:(lambda a:a/a.std())(nd.gaussian_filter(r_.standard_normal((2048,2048)),(sy,sx),mode=('nearest','wrap')));cloth=1+.035*f(9,.7)+.03*f(.7,8)+.07*f(60,16)+.05*f(120,60)
    spots=np.zeros((2048,2048));yy=np.arange(2048)[:,None]
    for i in range(38):                                                         # lamps hanging behind the cloth
        u=(i*.618034)%1*2048;v=(1-(.36+.52*((i*.7548777)%1)))*2048;s_=15+9*((i*.31)%1);dx=(np.arange(2048)[None]-u+1024)%2048-1024;spots+=np.exp(-(dx/s_)**2-((yy-v)/(s_*1.5))**2)+.35*np.exp(-(dx/(s_*3))**2-((yy-v)/(s_*4))**2)
    img=g*(br*cloth)[...,None]*(1-.40*sh-.10*wide)[...,None]*np.array([1,1,1])*(1-sh[...,None]*np.array([0,.14,.22]));img=img*.90+spots[...,None]*np.array([.30,.28,.20])
    Image.fromarray((np.clip(img,0,1)*255).astype('u1')).save('weave/LanternCloth.png');Image.fromarray((np.clip(L_,0,1)*255).astype('u1')).save('weave/lace_mask.png')
if __name__!='__main__': LODS=()
else: LODS=(0,1,2)
for l in LODS:build(l)
# glowing cloth: shells outside and in, with the doorway cut out
def shell():
    nt,na=92,132;V=[];T=[];t=inv(np.linspace(0,al[-1],nt));t=np.r_[-.14,-.03,np.sort(np.r_[t[(np.abs(t*TH-W0)>.4)&(np.abs(t*TH-W1)>.4)],W0/TH,W1/TH])];A=d0+np.linspace(-np.pi,np.pi,na+1)
    m=Mesh()
    for inner in(0,1):
        a,tt=np.meshgrid(A,t);p,n=surf(a,np.clip(tt,0,1),-1.0 if inner else 0.);p[...,1]=np.where(tt<0,tt*TH,p[...,1]);p=p.copy();w=na+1
        i,j=np.mgrid[0:len(t)-1,0:na];q=(i*w+j).ravel();T=np.r_[np.c_[q,q+w,q+1],np.c_[q+1,q+w,q+w+1]];P=p.reshape(-1,3);aa=a.ravel();dr=door(aa,P[:,1])
        # slide the edge vertices onto the arch so the cut is clean
        k=dr[T].sum(1);edge=np.unique(T[(k>0)&(k<3)]);mv=edge[dr[edge]];off=((aa[mv]-d0+np.pi)%(2*np.pi)-np.pi);yy=P[mv,1]-FL
        for _ in range(60):
            g=door(d0+off,yy+FL);off=np.where(g&(yy<6.5),off*1.03+np.sign(off+1e-9)*.002,off);yy=np.where(g&(yy>=6.5),yy+.04,yy)
        tn=np.clip((yy+FL)/TH,0,1);pp,nn=surf(d0+off,tn,-1.0 if inner else 0.);low=yy+FL<0;pp[low,1]=(yy+FL)[low];P[mv]=pp;n=n.reshape(-1,3).copy();n[mv]=nn;aa=aa.copy();aa[mv]=d0+off
        T=T[(k<3)&~((tt.ravel()[T].mean(1)*TH>W0)&(tt.ravel()[T].mean(1)*TH<W1))];nn=-n if inner else n;fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);flip=(fn*nn[T[:,0]]).sum(1)<0;T=np.where(flip[:,None],T[:,::-1],T);U=np.c_[(aa-d0)/(2*np.pi)+.5,P[:,1]/TH];m.add(P,nn,U,0,[1,1,1],T,0.,float(inner))
    m.save('weave/lan_cloth.npz');print('cloth',m.tris())
if LODS:shell()
def leaves():
    m=Mesh();q=np.random.default_rng(3)
    for k in range(13): a=k*2*np.pi/13;m_=q.uniform(.85,1.15);tuft(m,[np.cos(a)*2.4,88.3+.2*np.sin(k*2.1),np.sin(a)*2.4],[np.cos(a)*.5,1.2,np.sin(a)*.5],1.7*m_,('red','plum','red')[k%3],k)
    for k in range(7): a=k*2*np.pi/7+.2;tuft(m,[np.cos(a)*1.2,89.9,np.sin(a)*1.2],[np.cos(a)*.5,1.2,np.sin(a)*.5],1.4,'sage' if k%3==1 else 'red',k+5)
    for i in range(N):                                                             # a sprout where each trunk forks
        b=d0+(i+.5)*SP;p,n=surf(*grow(np.array([b]),np.array([.262])),.5);tuft(m,p[0],n[0]+np.array([0,.9,0]),1.25+.35*np.sin(i*2.3),('sage','olive','red')[i%3],i*1.7)
        if i%2: p,n=surf(*grow(np.array([b+SP/4]),np.array([.51])),.4);tuft(m,p[0],n[0]+np.array([0,.8,0]),1.05,('red','sage')[i//2%2],i*2.9)
    m.save('weave/lan_leaf.npz');print('leaves',m.tris())
if LODS:leaves()
if LODS:json.dump(dict(d0=float(d0)),open('weave/lan.json','w'))
