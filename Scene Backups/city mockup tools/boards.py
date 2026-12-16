from board import *
from homes import load
from html import escape as e
import json,art
B={}
ids='6a2a41cb989404ced37a2e3a9672b023 f032b1f7bef9f343aacd22f71c1d6fac da651620fef8e4c6924370a09c1edd27 d12d6de3eac8550a24f1c1d4c889330c a62dbcbbf93b68f866d038895d40c5c2 eec43f3cdf13cecab253ac3409d0750e aae1b163e65a862f94e0fef5e66a35e6 be746d43e72ab2ae8351c5be06c51186 73e3479e0db37675815958aa5b99b77d 03a7d6123aaa767be6e0556c32262a2e 673675f492043d2bfe95d7f4a1d51083 f3fe29e46b5d9065a006b48d1c43374f 59465b59bdcdd447cd90bdaecba0e227 67d87f073a13e08635e28bb043507ad6 1250f67fecc536ee06fcda3228aecb26 b348e929b034524eb42256102b3270b4 8ee25018e204d8f924d84f4d7bb9cd04 8f475260f24e5c83c24e4b6ea9b74b49 396ccea5397ede1ae6012f4540eb21a1 90d954a9f4f3a9f9a29737ef88772586 e0fc21b664a76bfb9848511dfea9d05c 0968a4eac74dcecc3c84037c06537c7b ba95ab18cadb19b399c350c4dc9ca2f7 7bfbd93be1583c0ac5781e15365548a0'.split()
A={f'q{i//3}r{i%3}':v for i,v in enumerate(ids)}
A.update(map='849e8ed7dd5532c9380019d434a5412f',view_day='81fdde697fbf568ab4fbce0e4af89243',view_night='ab5e249cb36993792c4076caffb1268f',view_rim='a39dfe6f97fa9473369e1b8d0d5ffa09',view_city='0b965410f0463fc9f61338e8abdf0470')
json.dump(A,open('assets.json','w'))
U=lambda k:'/_blob/'+A[k]
Q,H=load();P=json.load(open('plan.json'));S=P['stats']
m=open('canvas/project/Main.dc.html',encoding='utf8').read().replace('f42a628e941ef575f475bd6b81a408e8',A['map']).replace('About 750','About 650').replace('with sheds, stalls and halls','with every shed, stall and hall')
open('canvas/project/Main.dc.html','w',encoding='utf8',newline='\n').write(m)
B['Main.dc.html']=dict(x=0,y=0,w=2160,h=1440,page='city',title='1. The plan on the real island')
def view(name,title,img,ih,cap,x,y):
    h=ih+190
    write(name,title,2400,h,f'''display:flex;flex-direction:column">
<img src="{U(img)}" alt="{e(title)}" style="display:block;width:2400px;height:{ih}px">
<div style="flex:1;display:flex;align-items:center;gap:56px;padding:0 64px"><h1 style="{SERIF}margin:0;flex:none;width:620px;font-size:46px;line-height:1.1">{title}</h1><p style="margin:0;font-size:25px;line-height:1.4;color:#d9c8d8">{cap}</p></div>''')
    B[name+'.dc.html']=dict(x=x,y=y,w=2400,h=h,page='city',title=title)
view('View-city','The city from above','view_city',1350,'Looking north-west over the real hills, trees and rim. All 96 households stand where the plan puts them, with the Lantern, banyan, fog column and the three looms the city takes in.',2240,0)
view('Street-day','A warp street by day','view_day',1350,'Dye Steps, looking up the street at the fog column. The column is at the end of every warp street, so nobody gets lost. The Lantern sits to the left as it would from here, and shadows point away from it.',0,1680)
view('Street-night','The same street at night','view_night',1350,'The Lantern only warms its own hill, so the city lights itself. A lit door means somebody is home, and the door cloth glows with that household\'s colours.',2480,1680)
view('Rim-section','From the pile to the folds','view_rim',1250,'One house from each quarter, left to right. The Pile digs under the rug, the Rows climb above it, and the Selvedge and Landing let homes down on warp cords beside the droops where plants are harvested.',0,3340)
def sec(t,items):
    return f'<div style="display:flex;flex-direction:column;gap:16px"><h2 style="{SERIF}margin:0;font-size:36px;color:#e3b75c">{t}</h2>'+''.join(f'<p style="margin:0;font-size:22px;line-height:1.42"><strong style="color:#8fe0d8">{a}</strong> {b}</p>' for a,b in items)+'</div>'
write('City-life','How the city lives',2400,1150,f'''padding:64px;display:flex;flex-direction:column;gap:40px">
<div style="display:flex;flex-direction:column;gap:14px"><h1 style="{SERIF}margin:0;font-size:68px">How Thrum lives</h1><p style="margin:0;font-size:25px;line-height:1.4;color:#d9c8d8;max-width:1900px">The city is the working half of the rug. Your two fibre routes already cross it, so everyone here either makes the island or looks after the people who do. It has somewhere to be born, learn, eat, wash, argue, fall ill, dance, grow old and be buried.</p></div>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:56px">
<div style="display:flex;flex-direction:column;gap:34px">
{sec('A day',[('Before light.','Crumbcloth drops bread into door cloths. Nightwound puts out the street bulbs.'),('The Lantern brightens.','Marketmother raises the net roof. The Frog Choir sings the first retting hour.'),('Working light.','Cord moves out from the Ropewalks as cloud comes in from the Landing. They cross at the Knot.'),('The soup bell.','Mallow rings, and hauling stops, whatever the captains say.'),('The Lantern dims.','Fluffcatch sweeps the drifts, Mothlamp lights the edge, and one sleepless boy goes round straightening nets.')])}
{sec('A life',[('Birth.','The midwives tie a thread of the baby&#39;s colour to their hem.'),('Childhood.','Counting in warps at the Slate School, and one afternoon as the goat.'),('Work.','A cord is signed by everyone who twisted it.'),('Death.','Your door cloth is unpicked and tufted into the hill. The island is made of the people who lived on it.')])}
</div>
<div style="display:flex;flex-direction:column;gap:34px">
{sec('Built from the island',[('The rule holds.','Walls, posts and roofs come from the island&#39;s trees and plants. Cloud fibre is only for pile, yarn and what is made from them.'),('One shape per quarter.','Each grows from a building you already have: root tower, Bundle Hall, rug house, Net Pavilion, hoop, spindle, loom house and nest house.'),('One roof plant per quarter.','Skein-parasol, bristlecone, living pile, net, dark blades, muhly, dyed muhly, and fir boughs.')])}
{sec('How a house becomes personal',[('The door cloth.','Its stripes are the quarters of the households it is tied to by love, debt or quarrel. A house with no ties has one dark stripe.'),('The mark.','Knots and bars under the stripes, a house sign for a town with no numbers.'),('The thing out front.','One detail that only makes sense once you know the story, such as twelve jars, seven windows or an empty pen.')])}
</div>
<div style="display:flex;flex-direction:column;gap:34px">
{sec('Stories that cross the city',[('Grow or mend.','Bera (73) and Odo (85) are siblings who lead the two sides. Inchworm (80) has proof both are right, and the clerk (40) has untied the vote eight times.'),('Someone is spinning below.','Grey left-handed yarn comes up already spun (92, 67). An inventor&#39;s wheel matches it (70). Ishe fell and came back full of it (96).'),('Cord and yarn.','Tam (18) and Wen (62) are each secretly, badly, learning the other&#39;s trade.'),('The light is moving.','Two houses have marked shadows creeping, though the sun is a Lantern that cannot move (56, 84).'),('The pools are dropping.','Nine years of falling waterlines, shown to one person (12, 80).'),('A bee for a child.','An eight-year-old asked the cloud fishers for one. Four moved in together to try (35, 90).'),('You.','Welcome (48) keeps a blank door cloth and a made bed for whoever appears beside the Lantern.')])}
</div></div>''')
B['City-life.dc.html']=dict(x=2480,y=3340,w=2400,h=1150,page='city',title='How the city lives')

K=2048/1240;DW,DH=520,390
for q in Q:
    k=q['q'];hs=[h for h in H if h['q']==k];ls=[l for l in P['lots'] if l['q']==k]+[c for c in P['civic'] if c['q']==k]
    xs=[(l['x']+634)*K for l in ls];ys=[(620-(l['z']-9))*K for l in ls];cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    z=min(DW/(max(xs)-min(xs)+90),DH/(max(ys)-min(ys)+90),1.3);size=2048*z
    chips=''.join(f'<span style="padding:9px 18px;border:2px solid {art.QC[k]};border-radius:22px;font-size:20px">{e(p.strip())}</span>' for p in q['places'].split(','))
    rows=''
    for r in range(3):
        cells=''
        for h in hs[r*4:r*4+4]:
            ties=', '.join(f'{t} {e(H[t-1]["name"])}' for t in h['ties']) or 'Keeps to itself'
            cells+=f'''<div style="display:flex;flex-direction:column;gap:9px;padding:18px 20px"><h2 style="{SERIF}margin:0;font-size:27px;color:#f0c777">{h['n']}. {e(h['name'])}</h2><div style="font-size:18px;line-height:1.3;color:#8fe0d8">{h['count']} {'person' if h['count']==1 else 'people'}: {e(h['who'])}</div><p style="margin:0;font-size:19px;line-height:1.4">{e(h['story'])}</p><div style="font-size:18px;line-height:1.35;color:#eba7c3"><strong>From the street:</strong> {e(h['seen'])}</div><div style="font-size:16px;line-height:1.3;color:#bfb0c8">Tied to: {ties}</div></div>'''
        rows+=f'<div style="display:flex;flex-direction:column"><img src="{U(f"q{k}r{r}")}" alt="Houses {hs[r*4]["n"]} to {hs[r*4+3]["n"]}" style="display:block;width:2080px;height:370px"><div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));height:310px">{cells}</div></div>'
    nm='Quarter-'+'ABCDEFGH'[k];title=f"{'ABCDEFGH'[k]}. {q['name']}"
    write(nm,title,2200,2620,f'''padding:52px 60px;display:flex;flex-direction:column;gap:36px">
<div style="display:flex;gap:56px;align-items:center;height:390px">
<div style="flex:1;display:flex;flex-direction:column;gap:20px"><h1 style="{SERIF}margin:0;font-size:76px;line-height:1">{e(title)}</h1><p style="margin:0;font-size:25px;line-height:1.4">{e(q['build'])}</p><p style="margin:0;font-size:25px;line-height:1.4;color:#e3b75c">{e(q['rule'])}</p><div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center"><span style="font-size:20px;color:#d9c8d8">Shared by all {sum(h['count'] for h in hs)} residents</span>{chips}</div></div>
<div role="img" aria-label="Where the quarter's houses stand" style="flex:none;position:relative;overflow:hidden;width:{DW}px;height:{DH}px;border-radius:8px"><img src="{U('map')}" alt="" style="position:absolute;max-width:none;width:{size:.0f}px;height:{size:.0f}px;left:{DW/2-cx*z:.0f}px;top:{DH/2-cy*z:.0f}px"></div></div>
{rows}''')
    B[nm+'.dc.html']=dict(x=k%4*2280,y=k//4*2740,w=2200,h=2620,page='homes',title=title)

REF=[('City shape',[
('Ghadames, Libya','https://en.wikipedia.org/wiki/Old_town_of_Ghadames','Two street networks: shaded lanes below and a second route over the roofs. For the bridges between spindle houses.'),
('Croix-Rousse, Lyon','https://en.visiterlyon.com/discover/heritage-unesco/remarkable-sites-and-monuments/courtyards-and-traboules-of-croix-rousse','A weavers\' district with rooms tall enough for looms and passages through houses that keep cloth dry.'),
('Bhaktapur Potters\' Square, Nepal','https://www.lonelyplanet.com/points-of-interest/potters-square/1432585','A square that is a workplace, drying floor and shrine at once. Every quarter square does a job.'),
('Tunisian sabats','https://www.dailysabah.com/travel/2018/04/12/sabbaths-in-tunisias-narrow-streets-witness-cultural-history','Rooms that bridge the street and make shade.')]),
('Houses for groups',[
('Fujian tulou, China','https://www.nationalgeographic.com/travel/article/fujian-tulou-unesco-world-heritage-site','A whole clan round one yard. Each household here is a main house with its sheds round a yard.'),
('Wae Rebo, Indonesia','https://the.akdn/en/how-we-work/our-agencies/aga-khan-trust-culture/akaa/preservation-mbaru-niang','Thatch to the ground, with a floor for each purpose: people below, seed and stores above.'),
('Dorze houses, Ethiopia','https://en.wikipedia.org/wiki/Dorze_people','Woven bamboo houses that get shorter with age as rotten feet are trimmed. Old houses could sit lower.'),
('Shirakawa-go, Japan','https://www.mlit.go.jp/tagengo-db/en/R3-00611.html','Attics shaped by textile work, and roofs thatched by the whole village in a day, with a ledger of who helped.')]),
('Making each house personal',[
('Tiébélé, Burkina Faso','https://assets.atlasobscura.com/places/cour-royale-de-tiebele','Walls painted communally, with motifs that say who lives there. Learn the idea and invent our own motifs.'),
('Gable stones, Amsterdam','https://en.wikipedia.org/wiki/Gable_stone','Pictures that named a house by trade, origin or name before numbers existed.'),
('Noren, Japan','https://projects.mcah.columbia.edu/jaanus/record/noren','A split cloth in the doorway that carries the household\'s mark. The source of the door cloth.')]),
('Work that holds a town together',[
('Kofar Mata dye pits, Nigeria','https://en.wikipedia.org/wiki/Kofar_Mata_Dye_Pits','Pits handed down by family, side by side in one yard. The plan for the Great Vats.'),
('Q\'eswachaka bridge, Peru','https://ich.unesco.org/en/RL/knowledge-skills-and-rituals-related-to-the-annual-renewal-of-the-qeswachaka-bridge-00594','Four communities re-twist one grass bridge every year, each family bringing cord.')])]
OWN=[('Buildings paintings','The sky, the Lantern as the only sun, the night that goes dark, cord bindings and the six building shapes.'),('Fibre layout','The two routes, and the rule that cloud is pile while plants are structure. The quarters follow the work along those routes.'),('Building placement','The real sites and paths. The Pier Loom, Spindle Towers and Hoop Loom become the city\'s gates.'),('Ground detail and threads','Kehayoglou\'s pile, Scherer\'s root lace, muhly haze, dodder, and threads that stay calm.'),('Tree brief','Textile made believable by real plant anatomy. The early lace city lives on in the lattice and cloth.')]
def ref(n,u,d):return f'<div style="display:flex;flex-direction:column;gap:5px"><a href="{e(u)}" style="{SERIF}font-size:27px">{e(n)}</a><div style="font-size:20px;line-height:1.4">{e(d)}</div></div>'
cols=[REF[:2],REF[2:]];body=''
for c in cols: body+='<div style="display:flex;flex-direction:column;gap:26px">'+''.join(f'<h2 style="{SERIF}margin:12px 0 0;font-size:34px;color:#e3b75c">{t}</h2>'+''.join(ref(*i) for i in r) for t,r in c)+'</div>'
body+=f'<div style="display:flex;flex-direction:column;gap:26px"><h2 style="{SERIF}margin:12px 0 0;font-size:34px;color:#e3b75c">From your references and earlier work</h2>'+''.join(f'<div style="display:flex;flex-direction:column;gap:5px"><div style="{SERIF}font-size:27px;color:#eba7c3">{e(a)}</div><div style="font-size:20px;line-height:1.4">{e(b)}</div></div>' for a,b in OWN)+'</div>'
write('References','References for the city',2200,1500,f'''padding:64px;display:flex;flex-direction:column;gap:24px">
<h1 style="{SERIF}margin:0;font-size:68px">References for the city</h1><p style="margin:0;font-size:22px;line-height:1.4;color:#d9c8d8">Links only, gathered 15 December 2026 from search summaries. Nothing was downloaded, and every drawing on this canvas was drawn from scratch over the island\'s own data. These are living cultures, so borrow the way of building and living, and leave their sacred forms and motifs to them.</p>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:56px">{body}</div>''')
B['References.dc.html']=dict(x=0,y=0,w=2200,h=1500,page='notes',title='References for the city')
index(B)
json.dump(dict(REF=REF,OWN=OWN),open('refs.json','w'))
print(len(B),'boards', sum(h['count'] for h in H),'people')
