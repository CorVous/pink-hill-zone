from common import *
import lived
b=Build('HoopLoom',-168.,-439.,246.5);ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));Zc,R,Yc=9.,10.8,10.5;GY,GR=2.45,1.85;FL=.52
def web(th,s):
    """th round the hoop, s 0 at the gate .. 1 at the hoop"""
    th,s=np.broadcast_arrays(th,s);O=np.stack([R*np.cos(th),Yc+R*np.sin(th)],-1);d=O-[0,GY];d=d/np.linalg.norm(d,axis=-1,keepdims=True);I=d*GR+[0,GY];p=I+(O-I)*s[...,None];return np.stack([p[...,0],p[...,1],Zc+.10*(p[...,1]-1)-.35*np.sin(np.pi*s)],-1)
f_=lambda th:np.clip(.47+.16*np.sin(th*3+.6)+.10*np.sin(th*7)+.05*np.sin(th*17),.12,.9)
HX,HZ,HF=-11.5,-5.,1.55
for l in range(3):
    b.lod(l);th=np.linspace(0,2*np.pi,b.q(110,56,26),endpoint=False);K=web(th,np.ones(len(th)))
    b.m.rope(K,.42,6,.3,6.,ROPE,[C['tan'],C['gold'],C['brown']*1.4,C['tan']*.85,C['ivory'],C['gold']*.85],b.q(8,5,3),b.q(.45,1.,2.8),closed=True,vlen=1.4)
    for k in range(24): a=k*np.pi/12;p=web(np.array([a,a+.02]),np.ones(2));b.band(p[0],p[1]-p[0],.78,.55,('rose','sun','blue','teal')[k%4])
    g=web(th,np.zeros(len(th)));b.m.rope(g,.1,4,.11,1.4,ROPE,[C['indigo'],C['rose'],C['blue'],C['sun']],b.q(6,4,3),b.q(.2,.45,1.),closed=True,vlen=.5)
    n=b.q(132,84,40)
    for k in range(n): a=2*np.pi*k/n;p=web(np.full(3,a),np.linspace(0,1,3));b.m.tube(p,.028*b.q(1,1.4,2.6),CORD,C['sun'] if k%11==0 else (C['peri'],C['blue'],C['lilac'])[k%3],b.q(4,3,3),vlen=.4)
    A=np.linspace(0,2*np.pi,b.q(181,71,25));S=np.linspace(0,1,b.q(38,16,7))[:,None]*f_(A)[None];P=web(A[None],S);w=S*13+.9*np.sin(A*5)[None]*S*3+.5*np.sin(A*11)[None]*S;pal=np.array([C[c] for c in('muhly','indigo','rose','sun','lilac','plum','muhly2','peri','rose','cream','muhly','indigo','coral')]);k=np.floor(w).astype(int);b.grid(P,WOOL,pal[k%13]*(1-.45*np.exp(-((w-k)/.10)**2))[...,None]*.95,1.,1.)
    for k,s0 in enumerate((.72,.8,.87,.93)): a=np.linspace(.5+k*.9,.5+k*.9+4.4-k*.5,b.q(60,30,12));b.m.tube(web(a,np.full(len(a),s0)+.01*np.sin(a*30)),.05,CORD,(C['rose'],C['sun'],C['muhly'],C['cream'])[k],b.q(5,3,3),vlen=.4)
    if l==0: A=np.linspace(0,2*np.pi,49);b.solid(web(A[None],np.array([0,.5,1.])[:,None]))
    # legs and stays
    for sg in(-1,1):
        for z1,y1 in((1.2,9.6),(16.2,8.2)): p=web(np.array(np.pi/2-sg*np.pi/2+sg*(y1-Yc)/R),np.array(1.));x2=sg*(R+2.4);q=[x2,b.gh(x2,z1)[0]-.8,z1];b.bundle([q,(np.array(q)+p)/2,p],.26,5,.2,[C['fir'],C['brown']*1.3,C['plum']*1.3],pitch=5.,bands=[(t,c) for t,c in((.2,'sun'),(.5,'rose'),(.8,'sun'))],n=20,bh=.4);(b.coltube([q,p],.5) if l==0 else 0)
        for k in range(4): a=np.pi/2-sg*(.25+.22*k);p=web(np.array(a),np.array(1.));x2=5+4.5*k if sg>0 else -3.-.9*k;z2=-17+k*(2. if sg>0 else .6);b.thread(p,[x2,b.gh(x2,z2)[0],z2],.045,(C['peri'],C['blue'])[k%2],sag=.8,n=b.q(12,6,3))
    # boardwalk through the gate to a round terrace over the edge
    b.planks(-2.1,2.1,3.4,11.2,FL,'x' if 0 else 'z',w=.35,dim=.8);b.stair([[0,b.gh(0,1.4)[0]+.02,1.4],[0,FL,3.4]],2.6,rails=(0,0));T=(0,15.2);b.ringdeck(.3,4.7,FL+.01,44,o=T);b.hub(0,FL+.01,T[1])
    for a in np.linspace(0,2*np.pi,9)[:-1]: x,z=4.2*np.cos(a),T[1]+4.2*np.sin(a);b.log([[x,min(b.gh(x,z)[0],0)-1.2,z],[x,FL-.1,z]],.2,.18,C['brown']*1.3,n=2)
    a=np.linspace(-np.pi/2+.5,3*np.pi/2-.5,40);b.rail(np.c_[4.6*np.cos(a),np.full(40,FL),T[1]+4.6*np.sin(a)])
    for sg in(-1,1): b.rail([[sg*2.05,FL,3.5],[sg*2.05,FL,8.5]]);b.rail([[sg*2.05,FL,9.7],[sg*2.1,FL,11.0]])
    for k in range(5): a=.35+k*.6;b.cushion(3.6*np.cos(a),T[1]+3.6*np.sin(a),FL,('rose','sun','indigo','teal','mauve')[k])
    b.hut(HX,HZ,HF,4.1,3.5,0.,roof=4.6,seats=False,wins=(1.5,-1.5,2.7,-2.7),cols=[C['indigo']*1.1,C['peri'],C['lilac'],C['muhly'],C['rose']]);b.stair([[HX+7.4,b.gh(HX+7.4,HZ)[0]+.02,HZ],[HX+4.0,HF+.06,HZ]],1.7,rails=(1,1))
    for k in range(5): x,z=6.5+1.3*(k%3),-2.5-1.4*(k//3);b.spool(x,b.gh(x,z)[0]-.05,z,.55,1.2+.3*(k%2),C[('rose','peri','sun','muhly','teal')[k]])
    for sg in(-1,1): b.twig(cr([[sg*2.05,FL+3.35,3.5],[sg*2.3,FL+3.6,3.5],[sg*2.5,FL+3.3,3.5]],5),.035,C['gold']);b.lamp([sg*2.5,FL+2.7,3.5],[sg*2.5,FL+3.32,3.5],1.5,False);b.log([[sg*2.05,FL-.5,3.5],[sg*2.05,FL+3.5,3.5]],.1,.08,C['plum'],n=3,sides=7,layer=ROPE)
    b.mast(13.5,-9.,9.5,[C['rose']*.8,C['plum'],C['fir'],C['plum']*1.3]);lived.hoop(b,globals());b.done()
b.finish()
