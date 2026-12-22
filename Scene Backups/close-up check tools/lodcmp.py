import look,numpy as np,subprocess,sys
from PIL import Image,ImageDraw
SP=look.SP;z=np.load('mdl.npz');n=list(z['n']);Q=['Plumbline','Topwhorl','Thin Man','Greyhair','Odd Button','Humbug','Catchlight','Last Puddle'];s=open('shot.cs').read();ims=[]
with open('shots.txt','w') as f:
    for k,q in enumerate(Q): i=[j for j,x in enumerate(n) if q in x][0];c,e=z['ce'][i],z['eye'][i];p=c+(e-c)*.95;f.write('s%d %s %s 40\n'%(k,' '.join('%.3f'%x for x in p),' '.join('%.3f'%x for x in c)))
o=Image.new('RGB',(480*8//2,347*3*2//2*1))
o=Image.new('RGB',(300*8,217*3))
for l in range(3):
    open('shot_l.cs','w').write(s.replace('g.ForceLOD(0)','g.ForceLOD(Mathf.Min(%d,g.lodCount-1))'%l));print(subprocess.run([sys.executable,'phz.py','shot_l.cs'],capture_output=True,text=True).stdout.strip()[:100])
    for k in range(8): o.paste(Image.open('shots/s%d.png'%k).resize((300,217)),(300*k,217*l))
o.save('lodcmp.jpg')
