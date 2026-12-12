import sys
from PIL import Image
D='D:/Unity Projects/Pink Hill Zone/Prototype Screenshots/Island Buildings/'
n=[l.split('|')[0] for l in open('shots.txt') if l.strip()]
W,H=960,540;s=Image.new('RGB',(W*2,H*((len(n)+1)//2)))
for i,k in enumerate(n): s.paste(Image.open(D+k+'.png').resize((W,H)),((i%2)*W,(i//2)*H))
s.save('sheet.png')
