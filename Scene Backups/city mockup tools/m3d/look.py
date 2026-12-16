import sys,os
from PIL import Image,ImageDraw
m=sys.argv[1];a,b=int(sys.argv[2]),int(sys.argv[3]);cols=int(sys.argv[4]);w=int(sys.argv[5])
ns=[n for n in range(a,b+1) if os.path.exists(f'out/{n}_{m}.png')];ims=[Image.open(f'out/{n}_{m}.png').convert('RGBA') for n in ns]
h=round(w*ims[0].height/ims[0].width);o=Image.new('RGB',(cols*w,((len(ns)+cols-1)//cols)*h),(60,45,75));d=ImageDraw.Draw(o)
for i,(n,im) in enumerate(zip(ns,ims)):
    t=im.resize((w,h));o.paste(t,(i%cols*w,i//cols*h),t);d.rectangle((i%cols*w,i//cols*h,i%cols*w+30,i//cols*h+18),fill=(20,15,30));d.text((i%cols*w+6,i//cols*h+4),str(n),fill='white')
o.save('look.jpg',quality=90)
