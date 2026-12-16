# Hiding places round the market square: somewhere to stand in sight, and a step away somewhere out of it.
import numpy as np,json,math;from scipy import ndimage as nd
from PIL import Image,ImageDraw
b=np.fromfile('../ln/occ.bin',np.dtype([('i','<i4'),('j','<i4'),('g','<f4')]));x=b['i']/2;z=b['j']/2
X0,Z0,X1,Z1=20,-300,220,-110;W,H=int((X1-X0)*2),int((Z1-Z0)*2);g=np.full((W,H),np.nan);bl=np.ones((W,H),bool)
m=(x>=X0)&(x<X1)&(z>=Z0)&(z<Z1)&(b['g']>-900);i=((x[m]-X0)*2).astype(int);j=((z[m]-Z0)*2).astype(int);v=b['g'][m];g[i,j]=np.where(v>5000,v-10000,v);bl[i,j]=v>5000
solid=bl&~np.isnan(g);free=~bl&~np.isnan(g);clr=nd.distance_transform_edt(~solid)*.5
def los(a,c):
    n=int(max(abs(c-a).max()*2*1.5,2));t=np.linspace(0,1,n)[:,None];p=a+(c-a)*t;k=((p-[X0,Z0])*2).astype(int);k[:,0]=k[:,0].clip(0,W-1);k[:,1]=k[:,1].clip(0,H-1);return not solid[k[1:-1,0],k[1:-1,1]].any()
L=json.load(open('../ln/lanes2.json'));R=json.load(open('../ln/routes.json'))
hs={int(q.split()[0]):[float(v) for v in q.split()[1:5]] for q in open('../ln/houses.txt')}
P=[p for l in L.values() for p in l['p'][::6]]+[p for t in R['paths'] if t['kind']=='door' for p in t['p'][::6]];P=np.array([p for p in P if X0+2<p[0]<X1-2 and Z0+2<p[1]<Z1-2 and math.hypot(p[0]-118,p[1]+207)<62])
rng=np.random.default_rng(4);C=np.argwhere(free&(clr>.6)&(clr<2.2));C=C[rng.permutation(len(C))][:2600]/2+[X0,Z0];out=[]
D=[(r*math.cos(a),r*math.sin(a)) for r in(1.6,2.4,3.2) for a in np.arange(0,6.28,.5236)]
fr=lambda p:free[int((p[0]-X0)*2),int((p[1]-Z0)*2)] and clr[int((p[0]-X0)*2),int((p[1]-Z0)*2)]>.35
for c in C:
    if not(X0+6<c[0]<X1-6 and Z0+6<c[1]<Z1-6) or math.hypot(c[0]-118,c[1]+207)>75 or math.hypot(c[0]-hs[48][0],c[1]-hs[48][2])<13:continue
    d=np.hypot(*(P-c).T);V=[p for p in P[(d>28)&(d<55)] if los(p,c)]
    if len(V)<6:continue
    best=[]
    for q in D:
        e=c+q
        if fr(e) and los(c,e) and abs(g[int((e[0]-X0)*2),int((e[1]-Z0)*2)]-g[int((c[0]-X0)*2),int((c[1]-Z0)*2)])<1:best.append((np.array([not los(p,e) for p in V]),e))
    if not best:continue
    a=max(best,key=lambda q:q[0].sum());b2=max(best,key=lambda q:(q[0]|a[0]).sum());cover=(a[0]|b2[0]).mean()
    if cover>.8:out.append((len(V)*cover,c,a[1],b2[1],cover,len(V)))
out.sort(key=lambda q:-q[0]);S=[]
for q in out:
    if all(np.hypot(*(q[1]-s[1]))>9 for s in S):S.append(q)
    if len(S)==24:break
G=lambda p:float(g[int((p[0]-X0)*2),int((p[1]-Z0)*2)])
json.dump([dict(at=[round(float(s[1][0]),2),round(G(s[1]),2),round(float(s[1][1]),2)],duckA=[round(float(s[2][0]),2),round(G(s[2]),2),round(float(s[2][1]),2)],duckB=[round(float(s[3][0]),2),round(G(s[3]),2),round(float(s[3][1]),2)]) for s in S],open('spots.json','w'),indent=0)
seen=[sum(1 for s in S if 28<np.hypot(*(p-s[1]))<55 and los(p,s[1]) and not(los(p,s[2]) and los(p,s[3]))) for p in P]
print(len(out),'candidates,',len(S),'spots; from',len(P),'places on the lanes the usable spots are min/median/max',min(seen),np.median(seen),max(seen),'none from',sum(v==0 for v in seen))
I=Image.new('RGB',(W*3,H*3),(120,60,110));q=np.zeros((W,H,3),np.uint8);q[:]=(120,60,110);q[np.isnan(g)]=(20,10,30);q[solid]=(240,205,170);I=Image.fromarray(np.flipud(np.repeat(np.repeat(q.transpose(1,0,2),3,0),3,1)));d=ImageDraw.Draw(I);T=lambda p:((p[0]-X0)*6,(Z1-p[1])*6)
for p in P:d.point(T(p),(255,255,255))
for s in S:
    for e in(s[2],s[3]):d.line([T(s[1]),T(e)],(90,220,255),3)
    u,w=T(s[1]);d.ellipse([u-6,w-6,u+6,w+6],fill=(20,255,120))
for n,h in hs.items():
    if X0<h[0]<X1 and Z0<h[2]<Z1:d.text(T((h[0],h[2])),str(n),(0,0,0))
I.save('spots.png');print(I.size)
