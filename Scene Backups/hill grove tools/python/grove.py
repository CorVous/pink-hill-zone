# Leaf and yarn card sheets for the grove trees, pieced together from leaf and rope photographs.
import sys; sys.path.insert(0,'tools'); from cards import *
which=sys.argv[1:]; C=512
def cord(src,crop,size,cols,keep=.25,contrast=1.):      # one twisted cord cut from a rope photo
    n=src; c=load(f'{S}{n}/{n}_2K-JPG_Color.jpg',1024); k=c[:,:crop]; k=np.asarray(Image.fromarray((k*255).astype(np.uint8)).resize(size,Image.LANCZOS)).astype(np.float32)/255
    H,W=k.shape[:2]; x=np.linspace(-1,1,W)[None].repeat(H,0); s=dict(c=k,m=np.ones((H,W),bool),nt=np.zeros((H,W)),nw=x*.85,nz=np.sqrt(1-.72*x*x)); s['l']=recolor(k,*cols,keep=keep,contrast=contrast)*(.45+.55*np.sqrt(1-x*x*.95))[...,None]; return s
if 'leaves' in which:
    cv=Canvas(2048,2048)
    def leafset(cols,keep=.3):
        a=sprites('Foliage001','B'); a=[a[i] for i in range(len(a)) if a[i]['m'].shape[0]>1200] or a; b=sprites('Foliage005','L',scale=.8,min_area=6000)[:2]+sprites('Foliage008','L',scale=.75)
        return [taper(q,1.6,.02) for q in tint(a,*cols,keep=keep)],[taper(q,2.2,.02) for q in tint(b,*cols,keep=keep)]
    def top(cx,cy,A,B,n=3,w=40):       # looking down on a rosette of stiff pointed leaves
        c=np.array([cx,cy],float)
        for k,(m,L0,sh) in enumerate([(30,244,.5),(26,225,.72),(20,170,.95),(12,105,1.2)]):
            for i in range(m):
                an=2*np.pi*(i+rng.uniform(-.35,.35))/m+k*.5; L=L0*rng.uniform(.82,1.02); d=np.array([np.cos(an),np.sin(an)]); p=np.array([-d[1],d[0]])*rng.uniform(-.05,.05)*L
                q=A if rng.random()<.55 else B; cv.curve(q[rng.integers(len(q))],[c+d*3,c+d*L*.5+p,c+d*L],w*rng.uniform(.8,1.2)*(1 if k<3 else .8),sh*.55,sh*1.2,flip=rng.random()<.5,tilt=(d[0]*.55,-d[1]*.55))
    def side(cx,by,A,B,w=38,up=1.):    # the same rosette from the side: a bristling half dome
        c=np.array([cx,by],float)
        for k,(m,sh) in enumerate([(30,.5),(26,.75),(20,1.05)]):
            for i in range(m):
                t=(i+rng.uniform(.1,.9))/m*2-1; an=t*1.62; L=rng.uniform(200,246)*(1-.1*k) if k<2 else rng.uniform(130,235); d=np.array([np.sin(an),-np.cos(an)*up]); e=c+d*L; e[1]=min(e[1],by-2); q=A if rng.random()<.55 else B
                cv.curve(q[rng.integers(len(q))],[c+[t*8,0],c+d*L*.5+np.array([0,-6.]),e],w*rng.uniform(.8,1.2),sh*.55,sh*1.2,flip=rng.random()<.5,tilt=(d[0]*.45,.25))
    for i,cols in enumerate([('3a0818','a83858','f6a6b4'),('2a3834','8a9c80','e4e8cc'),('381028','9c4870','e8b0cc'),('263018','748450','ccd090')]):
        A,B=leafset(cols); top(C*i+256,256,A,B); side(C*i+256,1004,A,B,up=1.6)
    A,B=leafset(('0e1c1c','3f6650','a6c4a0')); top(256,1280,A,A,w=22); side(768,2*C+492,A,A,w=22,up=1.7)
    # hanging warp threads with a weight knotted on the end: four across, each 128 wide and 1024 tall
    for j,cols in enumerate([('101438','3c4c9c','98a8e0'),('141a44','4458b0','a8b8ec'),('2c1a3a','80588c','d0b0d4'),('101438','34448c','8c9cd8')]):
        x=1024+64+128*j; cd=cord('Rope001',330,(96,900),cols); cv.curve(cd,[[x,1030],[x+rng.uniform(-3,3),1500],[x,1985]],26,.95,1.05)
        for y in (1890,1945): cv.curve(cd,[[x-30,y+10],[x,y+rng.uniform(-6,6)],[x+30,y-8]],34,.8,1.1)
        for q in range(9): cv.curve(cd,[[x+rng.uniform(-8,8),1965],[x+rng.uniform(-20,20),2005],[x+rng.uniform(-34,34),2040]],7,.8,1.)
    cv.out('tmp_leaves')
    o=load('out/tmp_leaves.png',mode='RGBA'); n=load('out/tmp_leaves_Normal.png')
    # the lace fan: the prototype's own cut-out and ribs, clothed in bark fibre
    f=load('bl/ref/fan0.png',mode='RGBA'); a=f[...,3]; rib=ndi.gaussian_filter((f[...,0]>.5)*(a>.5)*1.,1); t=load(S+'Bark002/Bark002_2K-JPG_Color.jpg',1024); tn=load(S+'Bark002/Bark002_2K-JPG_NormalGL.jpg',1024)*2-1
    d=recolor(t,'5c3450','c89cb0','fbe8e4',keep=.35,contrast=.8); r=recolor(t,'54304c','a87c94','e8c8d4',keep=.35); y=np.linspace(1,0,1024)[:,None,None]
    h=ndi.gaussian_filter(np.sqrt(np.minimum(ndi.distance_transform_edt(a>.5),9)/9)+rib*.8,1.1); gy,gx=np.gradient(h); N=np.dstack([-gx*6+tn[...,0]*.6,gy*6+tn[...,1]*.6,np.ones_like(h)]); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    c=(d*(1-rib[...,None])+r*rib[...,None])*(.55+.5*np.clip(h,0,1.2)[...,None])*(.72+.4*y)
    half=lambda x:x.reshape(C,2,C,2,-1).mean((1,3)); al=half(a[...,None])[...,0]; col=dilate(half(c*a[...,None])/np.maximum(al,1e-3)[...,None],al,.25); nn=dilate(half(N),al,.25)
    Y,X=1536,1536; o[Y:Y+C,X:X+C,:3]=srgb(col); o[Y:Y+C,X:X+C,3]=al; n[Y:Y+C,X:X+C]=nn*.5+.5
    save('out/Grove_Leaves.png',o); save('out/Grove_Leaves_Normal.png',n)
if 'yarn' in which:
    cv=Canvas(2048,2048)
    Y=[('0c1030','3c4890','8ca0e0'),('401028','c04484','f4a4c8'),('102c34','3c8c8c','a4dcd0'),('54300c','e0a828','fce8a0'),('102060','5c80d0','b8d0f8'),('4c1c0c','dc7434','fcc490'),('20280c','788040','ccd090')]
    for i in range(8):
        x0,y0=C*(i%4),C*(i//4); c=np.array([x0+256,y0+26.])
        if i<7:      # a tassel: yarn springing from a knot and falling all round
            cd=cord('Rope001',200,(48,700),Y[i]); c2=cord('Rope002',240,(48,700),Y[i])
            for k,(m,sh) in enumerate([(17,.5),(17,.78),(15,1.08)]):
                for j in range(m):
                    t=(j+rng.uniform(.1,.9))/m*2-1; w=230*t*(1-.12*k); L=rng.uniform(350,465)*(1-.22*abs(t)); cv.curve(cd if rng.random()<.6 else c2,[c,c+[w*.45,-30-14*(1-abs(t))],c+[w*.95,L*.28],c+[w,L]],10.5,sh*1.05,sh*.8,flip=rng.random()<.5,tilt=(t*.5,.1))
            for q in range(5): cv.curve(cd,[c+[-30,q*6-4],c+[0,q*6+6],c+[30,q*6-4]],10,.8,1.1)
        else:        # the knot tree's fringe: straight hanging jute with indigo through it
            J=cord('Rope001',200,(48,700),('38240c','b08c54','ecd0a0')); I=cord('Rope001',200,(48,700),('0c1030','343c7c','7c8cc8'))
            for k,sh in enumerate((.5,.8,1.1)):
                for j in range(34):
                    x=x0+20+472*(j+rng.uniform(.1,.9))/34; L=rng.uniform(300,490)*(1-.1*k); cv.curve(I if rng.random()<.34 else J,[[x,y0+6],[x+rng.uniform(-4,4),y0+L*.5],[x+rng.uniform(-9,9),y0+L]],9,sh,sh*.85,flip=rng.random()<.5)
    # gourd-like fruit in a net bag
    P=C*2; fr=load(S+'knitted_fleece/knitted_fleece_diff_2k.jpg',C*2); cv.rgb[P*2:P*2+C*2,P*2:P*2+C*2]=recolor(fr,'4a1020','a02c44','d8606c',keep=.2)*.8; cv.a[P*2:P*2+C*2,P*2:P*2+C*2]=1
    cd=cord('Rope001',200,(48,500),('6c2438','e87c84','fcd0b8'))
    for k in range(-9,18):
        for s in(1,-1):
            pts=[[P+k*57+(0 if s>0 else 0),P+2],[P+k*57+s*120+rng.uniform(-9,9),P+256],[P+k*57+s*250,P+C-2]]
            if min(p[0] for p in pts)<P+6 or max(p[0] for p in pts)>P+C-6:
                # keep only the part inside the cell
                t=np.linspace(0,1,40)[:,None]; q=(1-t)**2*np.array(pts[0])+2*t*(1-t)*np.array(pts[1])+t*t*np.array(pts[2]); q=q[(q[:,0]>P+7)&(q[:,0]<P+C-7)]
                if len(q)<6: continue
                pts=[q[0],q[len(q)//2]*2-(q[0]+q[-1])/2,q[-1]]
            cv.curve(cd,pts,13,.95,1.05)
    cv.out('tmp_yarn')
    o=load('out/tmp_yarn.png',mode='RGBA'); n=load('out/tmp_yarn_Normal.png')
    f=load('bl/ref/net.png',mode='RGBA'); a=f[...,3]; a2=np.clip((ndi.gaussian_filter(a,1.5)-.28)*4,0,1); col=dilate(f[...,:3],a,.5); col=ndi.gaussian_filter(col,(9,9,0)); t=load(S+'hessian_380/hessian_380_diff_2k.jpg',1024); t=np.tile(t,(2,2,1)); tn=np.tile(load(S+'hessian_380/hessian_380_nor_gl_2k.jpg',1024)*2-1,(2,2,1))
    d=recolor(t,'606060','b4b4b4','f4f4f4',keep=.1); D=ndi.distance_transform_edt(a2>.5); h=ndi.gaussian_filter(np.sqrt(np.minimum(D,9)/9),1.2); gy,gx=np.gradient(h); N=np.dstack([-gx*7+tn[...,0]*.5,gy*7+tn[...,1]*.5,np.ones_like(h)]); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    g=np.clip(col/np.maximum(col.max(-1,keepdims=True),1e-3),0,1); w=np.clip((g[...,0]-g[...,1])*1.3+.15,0,1)[...,None]; base=hexl('7c9c3c')*(1-w)+hexl('f08838')*w; c=base*d*(.5+.6*h[...,None])*1.9
    half=lambda x:x.reshape(1024,2,1024,2,-1).mean((1,3)); al=half(a2[...,None])[...,0]; cc=dilate(half(c*a2[...,None])/np.maximum(al,1e-3)[...,None],al,.25); nn=dilate(half(N),al,.25)
    o[1024:,:1024,:3]=srgb(cc); o[1024:,:1024,3]=al; n[1024:,:1024]=nn*.5+.5
    save('out/Grove_Yarn.png',o); save('out/Grove_Yarn_Normal.png',n)
