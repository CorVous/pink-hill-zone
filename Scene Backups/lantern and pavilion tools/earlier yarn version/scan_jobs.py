make('Rope001','Cord0',(0,768,0,439,48),ao=.45,nscale=1.3)
make('Fabric026','Cord1',(300,512,0,512,40),ao=.55,nscale=1.5)
d=im('Fabric085','Displacement','L');w=round(2048/35*8);R=d[:700,:700]-d.mean();best=max(range(380,620),key=lambda h:(R[:700-380,:]*0+1).sum()*0+np.corrcoef(d[:800,:900].ravel(),np.roll(d,-h,0)[:800,:900].ravel())[0,1]);print('knit repeat',w,best)
make('Fabric085','Cord4',(0,w,0,best,56),ao=.6,nscale=1.6)
make('Wicker009B','Cord3',None,ao=.45,keep=.2,nscale=1.2)
# chunky stitch shape, covered in scanned wool
c=np.asarray(Image.open('weave/drawn/Cord2.png')).astype(float)/255;n=np.asarray(Image.open('weave/drawn/Cord2_N.png')).astype(float)/127.5-1
r=lambda a:np.tile(np.stack([np.asarray(Image.fromarray(a[...,q].astype('f4')).resize((512,512),Image.LANCZOS)) for q in range(a.shape[2])],2),(2,2,1))
h=r(im('Fabric084','Displacement','L')[...,None])[...,0];h=(h-h.mean())/h.std();wn=r(im('Fabric084','NormalGL')*2-1)
rgb=np.clip(c[...,:3]*(1+.13*h)[...,None],0,1);rgb*=.5/rgb.mean();N=np.stack([n[...,0]+wn[...,0]*.75,n[...,1]+wn[...,1]*.75,n[...,2]],2);N/=np.linalg.norm(N,axis=2)[...,None]
Image.fromarray((np.clip(np.dstack([rgb,c[...,3]]),0,1)*255).astype('u1'),'RGBA').save('weave/Cord2.png');Image.fromarray(((N*.5+.5)*255).astype('u1')).save('weave/Cord2_N.png')
l=im('Fabric045','Color')@[.3,.59,.11];hh=im('Fabric045','Displacement','L');l=l/nd.gaussian_filter(l,180,mode='wrap');hp=hh-nd.gaussian_filter(hh,25,mode='wrap');v=l*(1+2.2*hp/ (3*hp.std())*.25);v=v/v.mean()*.5;Image.fromarray((np.clip(v,0,1)*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save('weave/LanternWeave.png')
s=Image.new('RGB',(2560,1024))
for k in range(5): s.paste(Image.open(f'weave/Cord{k}.png').convert('RGB').resize((512,512)),(k*512,0));s.paste(Image.open(f'weave/Cord{k}_N.png').resize((512,512)),(k*512,512))
s.save('weave/sheet.png')
