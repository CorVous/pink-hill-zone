import sys
from PIL import Image
# usage: sheet.py out.png cols name1 name2 ...
out=sys.argv[1]; cols=int(sys.argv[2]); names=sys.argv[3:]
W,H=640,360
rows=(len(names)+cols-1)//cols
s=Image.new('RGB',(W*cols,H*rows))
for j,n in enumerate(names):
    try: im=Image.open('D:/VRChat Worlds/PinkHillZone/Temp/ClaudeShots/'+n+'.png').resize((W,H))
    except Exception: continue
    s.paste(im,((j%cols)*W,(j//cols)*H))
s.save('D:/VRChat Worlds/PinkHillZone/Temp/ClaudeShots/'+out)
