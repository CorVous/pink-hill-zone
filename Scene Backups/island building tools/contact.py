import json,numpy as np,island
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
F=lambda s,b=0:ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),s)
BG,INK,DIM,ACC=(250,244,240),(50,34,52),(120,98,116),(190,50,86)
D=[('Bundle Hall','Inland, by the trail',(28,84),['From the trail', 'Benches and tea tables', 'Back end: yarn basket and work table']),
('Lifted Rug House','Inland, near spawn',(-267,9),['Front door', 'Stove, beds, shelves and tea on the rug', 'Looking out to the lantern']),
('Root-Lattice Tower','Inland hilltop',(64,208),['On its hill', 'Lookout, 22 m up, round the stair', 'Chart table, chest and spyglass']),
('Giant Loom Banyan','Middle of the northern forest',(-124,324),['Above the trees', 'At its foot: the cloths now hang clear of the trunk', 'Meeting circle in the hollow']),
('Carpet Loom','West edge. The Loom House from the mockup',(-453,-244),['From off the edge', 'Long room, with a small loom by the window', 'Long room, looking back to the stair']),
('Hoop Loom','South edge',(-168,-439),['Hoop and hut', 'Tea on the terrace', 'Dye vats and drying yarn in the hut']),
('Weighted Loom','North-east edge',(206,494),['From inland', 'Nest-house, rebuilt inside', 'Roof now stands on posts, and the twigs are tied on']),
('Pier Loom','East edge',(516,73),['From the side, over the drop', 'Waiting shelter at the entrance', 'Hoist and fishing spot at the far end']),
('Spindle Towers','South-east edge',(332,-397),['From inland', 'Spinning room', 'Bedroom'])]
TW,TH,G,M=1120,630,24,60;W=M*2+TW*3+G*2;HD=1330;RH=96+TH+58+34;S=Image.new('RGB',(W,HD+RH*11+20),BG);d=ImageDraw.Draw(S)
d.text((M,40),'Pink Hill Zone: island buildings',INK,F(76,1));d.text((M,142),'Now lived in, with the new lantern bulb and the fog column. Unity scene, 11 December 2026. Lighting is not rebaked yet.',DIM,F(36))
N=1060;K=3;n=N*K;px=lambda p:((np.asarray(p)*[1,-1]+620)/1240*n)
m=Image.new('RGB',(n,n),BG);q=ImageDraw.Draw(m);q.polygon([tuple(x) for x in px(island.OUT)],fill=(226,164,178),outline=(150,80,110),width=9)
A=json.load(open('network.json'));o=len(json.load(open('network_before.json')))
for i,t in enumerate(A): q.line([tuple(x) for x in px(t['p'])],fill=(150,112,100) if i<o else ACC,width=10 if i<o else 14,joint='curve')
for nm,p in(('Spawn',(-178,126)),('Lace Lantern',(-314,134))):
    x,y=px(p);q.ellipse([x-20,y-20,x+20,y+20],fill=(255,255,255),outline=INK,width=6)
    q.text((x,y-32) if nm!='Spawn' else (x,y+34),nm,INK,F(28*K,1),anchor='mb' if nm!='Spawn' else 'mt',stroke_width=9,stroke_fill=(226,164,178))
for i,b in enumerate(D):
    x,y=px(b[2]);q.ellipse([x-66,y-66,x+66,y+66],fill=INK);q.text((x,y),str(i+1),(255,255,255),F(90,1),anchor='mm')
S.paste(m.resize((N,N),3),(M,220))
x0=M+N+110;y=270
for i,b in enumerate(D):
    d.ellipse([x0,y,x0+60,y+60],fill=INK);d.text((x0+30,y+29),str(i+1),(255,255,255),F(34,1),anchor='mm');d.text((x0+86,y-6),b[0],INK,F(42,1));d.text((x0+86,y+46),b[1],DIM,F(30));y+=100
d.line([x0,y+22,x0+70,y+22],fill=ACC,width=7);d.text((x0+86,y),'New paths',INK,F(30));d.line([x0+330,y+22,x0+400,y+22],fill=(150,112,100),width=6);d.text((x0+416,y),'Paths from before',INK,F(30))
for j,(f,c) in enumerate((('cut','The lantern with its skin hidden, showing the new bulb'),('Fb','The fog column, from above the south-west forest'))):
    im=Image.open('shots2/'+f+'.png').convert('RGB');w=860;h=w*im.height//im.width;X=W-M-w;Y=220+j*(h+62);S.paste(im.resize((w,h),3),(X,Y));d.text((X,Y+h+8),c,INK,F(30))
for r,b in enumerate(D):
    y=HD+RH*r;d.text((M,y),f'{r+1}. {b[0]}',INK,F(54,1));w=d.textlength(f'{r+1}. {b[0]}',F(54,1));d.text((M+w+26,y+22),b[1],DIM,F(34))
    for k in range(3):
        X=M+k*(TW+G);S.paste(Image.open(f'shots2/s{r+1}{"abc"[k]}.png').convert('RGB').resize((TW,TH),3),(X,y+84));d.text((X,y+84+TH+8),b[3][k],INK,F(32))
X3=[('Lace Lantern: the bulb','Built into the column of the stair, following the shape of the tower',[('La','From outside'),('Lb','Inside, looking up the stair'),('Lc','On the deck, with the tip of the bulb')]),('Fog column','Falls into the middle of the island and rolls outward',[('Fa','From near spawn'),('Fc','Where it lands'),('Fd','Looking up from near its foot')])]
for r,(a,b2,q3) in enumerate(X3):
    y=HD+RH*(9+r);d.text((M,y),a,INK,F(54,1));d.text((M+d.textlength(a,F(54,1))+26,y+22),b2,DIM,F(34))
    for k,(f,c) in enumerate(q3):
        X=M+k*(TW+G);S.paste(Image.open('shots2/'+f+'.png').convert('RGB').resize((TW,TH),3),(X,y+84));d.text((X,y+84+TH+8),c,INK,F(32))
O='D:/Unity Projects/Pink Hill Zone/Prototype Screenshots/Island Buildings/0_contact_sheet';S.save(O+'.jpg',quality=92,subsampling=0);S.resize((W//2,S.height//2),3).save('prev_full.png');S.crop((0,0,W,HD+RH)).resize((W//2,(HD+RH)//2),3).save('prev_top.png');S.crop((0,HD+RH*5,W,S.height)).resize((W//2,(S.height-HD-RH*5)//2),3).save('prev_bot.png');print(S.size)
