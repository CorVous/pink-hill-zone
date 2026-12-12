# Plans the open-hill groves: clusters of the eight fantastical trees, sorted into five kinds of grove, with glades and lone trees.
import numpy as np, csv, rut, island
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
rng=np.random.default_rng(31); H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float); gz,gx=np.gradient(nd.gaussian_filter(H,1.5)); SL=np.hypot(gx,gz); REL=H-nd.gaussian_filter(H,45); REL/=REL.std()
at=lambda F,q:nd.map_coordinates(F,[q[:,1]+600,q[:,0]+600],order=1,mode='nearest')
T=np.array([(float(r[1]),float(r[3])) for r in csv.reader(open('trees.csv'))]); T=T[island.sd(T)>=6]; kt=cKDTree(T); den=np.zeros_like(H); np.add.at(den,(np.clip(T[:,1].round().astype(int)+600,0,1200),np.clip(T[:,0].round().astype(int)+600,0,1200)),1); den=nd.gaussian_filter(den,12)*(2*np.pi*144)
SP=['Parasol','LaceParasol','NetCanopy','Bristlecone','SkeinParasol','YarnColumn','KnotTree','LoomBanyan']; R=np.array([5.9,6.2,5.4,3.6,5.8,4.6,2.6,8.1]); MS=np.tan(np.radians([20,20,20,30,20,16,24,13]))
#          Par Lace Net Bris Skein Yarn Knot Loom
KIND=np.array([[.62,.22,.02,.06,0,0,0,.08],[.12,.62,.12,.04,0,0,.02,.08],[.02,.08,.58,0,.14,.02,.16,0],[0,0,.08,0,.42,.36,.14,0],[.06,.02,0,.72,.0,0,.2,0]]); COL=[(214,40,60),(250,150,190),(240,120,30),(60,110,70),(70,80,200),(230,190,40),(120,70,40),(150,30,120)]
def noise(sig,seed): a=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((1201,1201)),sig); return a/a.std()
F=[noise(75,40+k) for k in range(5)]; F[4]=F[4]*.6+REL*.9-.5; F[3]+=.6; F[2]+=.1            # bristlecones like the hilltops
placed=[]; GRID={}
def ok(q,s,k,f):
    r=R[k]*s; p=q[None]
    if island.sd(p)[0]<5+r*.6 or at(den,p)[0]>.75 or kt.query(q)[0]<4+r*.75 or at(SL,p)[0]>MS[k]: return False
    if np.hypot(q[0],q[1]+2.56)<9+r or rut.dist(p)[0]<2.6+.22*r: return False
    i,j=int(q[0]//20),int(q[1]//20)
    for a in (-1,0,1):
        for b in (-1,0,1):
            for (x,z,rr) in GRID.get((i+a,j+b),()):
                if np.hypot(x-q[0],z-q[1])<(rr+r)*f: return False
    return True
def put(q,s,k,c): placed.append((k,q[0],q[1],rng.uniform(0,360),s,c)); GRID.setdefault((int(q[0]//20),int(q[1]//20)),[]).append((q[0],q[1],R[k]*s))
ctr=[]; tries=0
while len(ctr)<104 and tries<20000:
    tries+=1; q=rng.uniform(-590,590,2); p=q[None]
    if island.sd(p)[0]<20 or at(den,p)[0]>.5 or kt.query(q)[0]<14: continue
    size=rng.choice([0,1,2],p=[.35,.42,.23])                          # small, middling and big groves
    rad=[13,21,33][size]
    if any(np.hypot(*(q-c[0]))<(rad+c[1])*.95+7 for c in ctr): continue
    ctr.append((q,rad,size))
for c,(q,rad,size) in enumerate(ctr):
    v=np.array([at(f,q[None])[0] for f in F]); kind=int(v.argmax()); w=KIND[kind]**1.; w=w*rng.gamma(1.6,1,8); w/=w.sum(); n=int([rng.integers(4,8),rng.integers(8,15),rng.integers(16,27)][size]*(1.35 if kind==4 else 1)); a=rng.uniform(0,np.pi); el=rng.uniform(1,1.9); m=0; big=1
    if size>0 and kind<3:
        for _ in range(12):
            x=q+rng.normal(0,rad*.25,2)
            if ok(x,1.2,7,.75): put(x,rng.uniform(1.0,1.2),7,c); m=1; break       # one old banyan in the heart
    for t in range(n*14):
        if m>=n: break
        u=rng.normal(0,1,2)*rad*.5*np.array([np.sqrt(el),1/np.sqrt(el)]); d=np.hypot(*u)/rad; x=q+np.array([u[0]*np.cos(a)-u[1]*np.sin(a),u[0]*np.sin(a)+u[1]*np.cos(a)])
        k=int(rng.choice(8,p=w)); s=np.clip(rng.lognormal(.04-.25*d,.17),.55,1.42); s=min(s,1.2) if k==7 else s
        if ok(x,s,k,.74): put(x,s,k,c); m+=1
lone=0
for t in range(6000):                                                  # single trees out in the glades
    if lone>=95: break
    q=rng.uniform(-590,590,2); v=np.array([at(f,q[None])[0] for f in F]); w=KIND[int(v.argmax())]+.04; w/=w.sum(); k=int(rng.choice(8,p=w)); s=rng.uniform(.8,1.35) if k!=7 else rng.uniform(.9,1.2)
    if ok(q,s,k,1.7): put(q,s,k,-1); lone+=1
A=np.array(placed); K=A[:,0].astype(int); print('trees',len(A),'groves',len(set(A[:,5]))-1,'lone',lone,dict(zip(SP,np.bincount(K,minlength=8))),'scale',A[:,4].min().round(2),A[:,4].max().round(2))
with open('newinst/groves.txt','w') as f:
    for k,x,z,y,s,c in placed: f.write(f'{SP[k]} {x:.3f} {z:.3f} {y:.1f} {s:.3f} {at(SL,np.array([[x,z]]))[0]:.3f} {int(c)}\n')
I=Image.new('RGB',(1200,1200),(60,60,70)); D=ImageDraw.Draw(I); D.polygon([(x+600,600-z) for x,z in island.OUT],fill=(236,222,228)); 
for x,z in T: D.ellipse((x+598,598-z,x+602,602-z),fill=(150,180,160))
for t in rut.NET: D.line([(x+600,600-z) for x,z in t['p']],fill=(120,60,20),width=3)
for k,x,z,y,s,c in placed: r=R[k]*s; D.ellipse((x+600-r,600-z-r,x+600+r,600-z+r),fill=COL[k],outline=(40,20,40))
D.ellipse((595,598,605,608),fill=(0,0,255)); I.save('map4.png')
