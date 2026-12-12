import numpy as np, csv
from PIL import Image, ImageDraw
H=np.fromfile('height.bin','<f4').reshape(1201,1201); print(H.min(),H.max())
gz,gx=np.gradient(H); S=np.hypot(gx,gz); print('slope pct',np.percentile(S,[50,90,99,100]))
sh=np.clip(.6+ (gx*-.5+gz*.6),0,1); h=(H-H.min())/(H.max()-H.min())
im=np.stack([80+150*sh*(.5+.5*h),60+120*sh*h,90+120*sh*h],-1).clip(0,255).astype('u1')
I=Image.fromarray(im[::-1]); d=ImageDraw.Draw(I)
C={'Fir':(0,255,120),'Gum1':(255,255,0),'Gum2':(255,200,0),'Fan1':(0,200,255),'Fan2':(0,120,255)}
for r in csv.reader(open('trees.csv')):
    x=float(r[1])+600;y=600-float(r[3]);k=next(c for c in C if r[0].startswith(c)); d.ellipse([x-1.5,y-1.5,x+1.5,y+1.5],fill=C[k])
d.ellipse([594,594,606,606],outline=(255,255,255),width=2)
for p,n in (((36,32),'A'),((-24,34),'B')): d.text((600+p[0],600-p[1]),n,fill=(255,255,255))
for k,n in (('Muhly',(255,0,255)),('Oxalis',(140,90,255))):
    a=np.fromfile(k+'_inst.bin','<f4').reshape(-1,12); print(k,len(a),a[:,[3,7,11]].min(0),a[:,[3,7,11]].max(0), np.linalg.norm(a[:,[1,5,9]],axis=1)[:5])
I.save('map.png')
