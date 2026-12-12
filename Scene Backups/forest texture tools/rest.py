import sys; sys.path.insert(0,'tools'); from cards import *
which=sys.argv[1:]
T='D:/Unity Projects/Pink Hill Zone/Scene Backups/2026-12-10 before forest textures and LODs/ForestGame/Textures/'
if 'gum' in which:   # slate-blue strap leaves, mauve undersides and rosy edges
    col=('1e2238','5a6888','c8a4b4')
    A=tint(sprites('LeafSet013','B'),*col,keep=.35); B=tint(sprites('Foliage008','L',scale=.75),*col,keep=.2); C=tint(sprites('Foliage001','B'),*col,keep=.3)
    print(len(A),len(B),len(C)); cv=Canvas(2048,1024)
    c=np.array([512,512.])
    for ring,(n,L0,w,sh) in enumerate([(17,470,78,.6),(15,400,74,.85),(11,270,66,1.1)]):
        for i in range(n):
            an=2*np.pi*(i+rng.uniform(-.25,.25))/n+ring*.4; L=L0*rng.uniform(.8,1.02); d=np.array([np.cos(an),np.sin(an)]); p=np.array([-d[1],d[0]])*rng.uniform(-.1,.1)*L
            q=(A if rng.random()<.7 else B); q=q[rng.integers(len(q))]; cv.curve(q,[c+d*8,c+d*L*.5+p,c+d*L],w*rng.uniform(.8,1.15),sh*.65,sh*1.1,flip=rng.random()<.5,tilt=(d[0]*.5,-d[1]*.5))
    c=np.array([1536,200.])
    for layer,(n,sh) in enumerate([(16,.55),(15,.8),(11,1.05)]):
        for i in range(n):
            x=(i+rng.uniform(.1,.9))/n*2-1; L=470*rng.uniform(.75,1); drop=L*(1.2-.72*abs(x)) if layer else L*(1.05-.5*abs(x))
            e=c+[x*L,max(drop*.95,40)]; e[1]=min(e[1],1000); m=c+[x*L*.62,-110*(.4+abs(x))]
            q=(A if rng.random()<.65 else B); q=q[rng.integers(len(q))]; cv.curve(q,[c,m,e],66*rng.uniform(.8,1.1),sh*1.05,sh*.8,flip=rng.random()<.5,tilt=(x*.4,.2))
    cv.out('Gum_Leaves')
if 'fans' in which:
    for nm,src,nor,cols,keep in(('Fan1_Fans',S+'Bark002/Bark002_2K-JPG_Color.jpg',S+'Bark002/Bark002_2K-JPG_NormalGL.jpg',('3a1440','a0567e','f6c2d2'),.4),('Fan2_Fans',S+'japanese_camphor_bark/japanese_camphor_bark_diff_2k.jpg',S+'japanese_camphor_bark/japanese_camphor_bark_nor_gl_2k.jpg',('5a3048','c89a96','fbe6d6'),.35)):
        o=load(T+nm+'.png',mode='RGBA'); H,W=o.shape[:2]; k=2
        up=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).resize((W*k,H*k),Image.BICUBIC)).astype(np.float32)/255
        a=up(o[...,3]); a=np.clip((ndi.gaussian_filter(a,.9)-.5)*3+.5,0,1)
        base=lin(up(dilate(o[...,:3],o[...,3])))
        t=load(src,1024); t=np.tile(t,(2,3,1))[:H*k,:W*k]; n=np.tile(load(nor,1024)*2-1,(2,3,1))[:H*k,:W*k]
        d=recolor(t,*cols,keep=keep,contrast=.65 if nm=='Fan1_Fans' else 1.)
        # roundness of each rib/cord from its thickness
        dist=ndi.distance_transform_edt(a>.5); h=np.sqrt(np.minimum(dist,14)/14); h=ndi.gaussian_filter(h,1.2)
        gy,gx=np.gradient(h); s=7; N=np.dstack([-gx*s+n[...,0]*.7,gy*s+n[...,1]*.7,np.ones_like(h)]); N/=np.linalg.norm(N,axis=-1,keepdims=True)
        lum=(base@LW); sh=np.clip(lum/np.median(lum[a>.5]),.5,1.5)[...,None]**.6
        bt=base/np.maximum(base@LW,1e-3)[...,None]; bm=np.median(bt[a>.5],0)
        c=d*sh*(.5+.55*h[...,None])*np.clip(bt/bm,.5,2)**.6
        save(f'out/{nm}.png',np.dstack([srgb(dilate(c,a)),a])); save(f'out/{nm}_Normal.png',dilate(N,a)*.5+.5); print(nm)
if 'muhly' in which:
    P=('3c1030','a04478','e0a0c0'); G=('2c2a3c','7c6c84','c8b0a8')
    bl=tint(sprites('Foliage001','B'),*G,keep=.3); pl=tint(sprites('Foliage003','B',scale=.6,min_area=6000),*P,keep=.2)+tint(sprites('Foliage002','B',scale=.6,min_area=6000),*P,keep=.2); fn=tint(sprites('Foliage004','B',scale=.6,min_area=3000),*P,keep=.2)
    print(len(bl),len(pl),len(fn)); N=1024; cv=Canvas(N,N); b=np.array([512,1010.])
    for i in range(60):
        x=rng.uniform(-1,1); L=rng.uniform(380,600); r=b+[x*36+rng.uniform(-8,8),0]; e=r+[x*L*.75,-L*(1-.35*abs(x))]; cv.curve(bl[rng.integers(len(bl)-1)],[r,r+[x*L*.15,-L*.62],e],13,.45,1.,flip=rng.random()<.5)
    for layer,n in((.55,46),(.8,44),(1.08,38)):
        for i in range(n):
            x=np.clip((i+rng.uniform())/n*2-1,-1,1); L=rng.uniform(700,985)*(1-.17*abs(x)); r=b+[x*30,0]; e=r+[x*L*.50,-L*(1-.13*x*x)]; e[0]=np.clip(e[0],20,1004)
            q=pl[rng.integers(len(pl))] if rng.random()<.72 else fn[rng.integers(len(fn))]; w=L*q['m'].shape[1]/q['m'].shape[0]*.8
            cv.curve(q,[r,r+[x*L*.12,-L*.6],e],min(w,80),layer*.7,layer*1.15,flip=rng.random()<.5)
    for i in range(230):  # fluffy cloud of seed heads
        x=rng.normal(0,.42); y=rng.uniform(.42,.97); p=b+[np.clip(x,-.95,.95)*470*y,-985*y*(1-.12*x*x)]; an=np.pi/2-x*.9+rng.normal(0,.35); L=rng.uniform(60,115); d=np.array([np.cos(an),-np.sin(an)]); q=fn[rng.integers(len(fn))]; cv.curve(q,[p-d*L/2,p+d*L/2],L*q['m'].shape[1]/q['m'].shape[0],.75,1.2,flip=rng.random()<.5)
    cv.out('MuhlyTassels')
if 'oxalis' in which:   # heart leaflets joined at their points, lavender with pale veins
    cols=('3d2c58','8a6cac','dcbcdc'); sp=tint(sprites('LeafSet023','R',erode=26),*cols,keep=.4,contrast=.8)
    print(len(sp),[q['m'].shape for q in sp]); K=2; cv=Canvas(1024*K,1024*K); st=strip(S+'Bark002/Bark002_2K-JPG_Color.jpg',(32,256),('4a1230','8c4468','c890b0'))
    def tref(c,R,an,sh,n=4,sq=1.):
        c=np.array(c)*K; R=R*K
        for k in range(n):
            t=an+2*np.pi*k/n+rng.normal(0,.06); d=np.array([np.cos(t),np.sin(t)*sq]); q=sp[rng.integers(len(sp))]
            cv.curve(q,[c+d*R*.02,c+d*R],R*.98*np.hypot(np.sin(t)*1.,np.cos(t)*sq) if sq<1 else R*.98,sh*.72,sh*1.1,flip=rng.random()<.5,tilt=(d[0]*.35,-d[1]*.35))
    pts=[]
    for i in range(9000):      # dense patch, top view: many small leaves, because each patch is 2-3 m wide
        r=230*np.sqrt(rng.random())*.9; t=rng.uniform(0,2*np.pi); p=np.array([256+r*np.cos(t),256+r*np.sin(t)])
        if all(np.hypot(*(p-q))>17 for q in pts): pts.append(p)
        if len(pts)>=330: break
    rng.shuffle(pts)
    for i,p in enumerate(pts): tref(p,rng.uniform(15,23),rng.uniform(0,6.3),.42+.72*i/len(pts))
    for i in range(170):
        x=528+rng.random()*480; h=rng.uniform(60,125); y=500; e=np.array([np.clip(x+rng.normal(0,14),545,1005),y-h]); cv.curve(st,[np.array([x,y])*K,np.array([x,y-h*.5])*K,e*K],3*K,.6,.9)
        tref(e,rng.uniform(15,23),rng.uniform(0,6.3),.5+.6*i/170,sq=.35)
    for j in range(4): tref(np.array([128+256*j,768.]),118,rng.uniform(0,6.3),1.)
    cv.out('DoilyOxalis')
if 'sundew' in which:
    sp=tint(sprites('LeafSet020','B'),'4a1020','b8484e','f0b878',keep=.3); fl=sprites('FlowerSet001','B',scale=.5); print(len(sp),len(fl))
    for q in fl: q['l']=recolor(q['c'],'6a2450','e890b8','ffe6f0',mask=q['m'],keep=.35)
    st=strip(S+'Bark002/Bark002_2K-JPG_Color.jpg',(32,256),('4a1a20','a86048','e8b088')); hair=strip(S+'Bark002/Bark002_2K-JPG_Color.jpg',(8,64),('8a1030','e0405a','ff8a90'))
    cv=Canvas(1024,1024); b=np.array([512,880.])
    def leaf(x,L,lift,sh):
        e=b+[x*L,-lift]; m=b+[x*L*.45,-lift*1.15-60]; q=sp[rng.integers(len(sp))]; cv.curve(q,[b,m,e],92,sh*.75,sh*1.1,flip=rng.random()<.5)
        dots=[];
        for k in range(34):
            t=rng.uniform(.42,1.); p=(1-t)**2*b+2*t*(1-t)*m+t*t*e; p=p+rng.normal(0,14,2)*[1,.6]; an=rng.normal(np.pi/2,.75)-x*.5; h=rng.uniform(26,64); d=np.array([np.cos(an),-np.sin(an)]); cv.curve(hair,[p,p+d*h*.6+[rng.normal(0,4),0],p+d*h],3.6,sh*.8,sh*1.1); dots.append(p+d*h)
        cv.dots(dots,rng.uniform(4.5,7.5,len(dots)),hexl('f0709a')*sh,hexl('fff4fa')*1.0)
    for layer,(n,sh) in enumerate([(7,.6),(7,.82),(6,1.05)]):
        for i in range(n):
            x=(i+.5)/n*2-1+rng.normal(0,.05); leaf(x,rng.uniform(380,455)*(1-.08*layer),(1-abs(x))*210*(1-.25*layer)+60-20*layer,sh)
    p=[b,b+[10,-300],b+[-20,-640],b+[90,-800]]; cv.curve(st,p,15,.8,1.1)
    for k,t in enumerate([.72,.8,.88,.95,1.]):
        q=(1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]; R=[62,56,48,38,28][k]; q=q+[(-1)**k*R*.55,0]; f=fl[rng.integers(len(fl))]; cv.curve(f,[q+[0,R],q-[0,R]],2*R,.85,1.1,tilt=((-1)**k*.3,0))
    cv.out('SundewKnots')
if 'moss' in which:
    P=S+'Moss002/Moss002_2K-JPG_'; c=load(P+'Color.jpg',1024); n=load(P+'NormalGL.jpg',1024); d=load(P+'Displacement.jpg',1024)[...,0]; ao=load(P+'AmbientOcclusion.jpg',1024)[...,:1]
    q=recolor(c,'1c2a1c','566a30','b4a860',keep=.35,contrast=1.1); g=ndi.gaussian_filter(d,40,mode='wrap'); t=np.clip((d-g)/(d-g).std()*.22+.5,0,1)[...,None]
    q=q*(.55+.75*t)*ao**.5; rose=hexl('b86a78'); m=np.clip((t-.72)*2.4,0,.55); q=q*(1-m)+rose*m   # rosy spore tips
    save('out/Moss_Albedo.png',np.dstack([srgb(q),t])); save('out/Moss_Normal.png',n); print('moss',(srgb(q.reshape(-1,3).mean(0))*255))
