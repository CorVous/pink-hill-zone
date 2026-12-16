# The 69 sheds of Thrum. Each keeps what its household works with.
from shedkit import *
NM={int(l.split('|')[0]):l.strip().split('|') for l in open(R_+'/names.txt',encoding='utf8') if '|' in l}
def square(s,w,d,back,left,right,inset=.09,front=.12):
    lay(s,back,lambda u,v:(-w/2+inset+u,d/2-inset+v),0,w-2*inset)
    L=d-inset-front-.75;y0=-d/2+front                              # side walls stop before the things along the back
    if left:lay(s,left,lambda u,v:(-w/2+inset-v,y0+u),90,L)
    if right:lay(s,right,lambda u,v:(w/2-inset+v,y0+L-u),-90,L)
def base(s,w,d):s.level([(x*(w/2-.2),y*(d/2-.2),.3) for x in(-1,0,1) for y in(-1,0,1)])
def lip(s,x,y,a=0):
    """a doorstep as wide as the door, then steps down to the rug"""
    c,si=cos(rad(a)),sin(rad(a));at=lambda v:(x+v*si,y-v*c);s.pad(s.rect(*at(.42),1.5,.9,a),-.004,posts=False);s.steps(*at(.86),a,1.25)
def hut(s,w,d,c,back,left,right,door=0,dc='e7d2ad',wall=None,roof='d6a24a',cord='d96a91',rise=.95,h=2.45):
    base(s,w,d);door=(-.35,.3,0,.2)[s.hn%4] if not door else door;Z=s.ridge(0,0,w,d,h,rise);ops=[('f',door,'door',1.1,2.3,dc),('l',-.1,'win',1.6,.24)]
    if w>4.1:ops.append(('f',door+(1.4 if door<=0 else -1.4),'win',1.55,.22))
    s.room_(0,0,w,d,Z,ops,outer=wall or OUT_,pad=False,floor=False);s.pad(s.rect(0,0,w+.17,d+.17));s.gable_(Z,.34,roof,cord);lip(s,door,-d/2)
    s.lamp_(0,-.1,2.35,Z(0,0)-.1,.6);s.mark('in',0,-.25);square(s,w,d,back,left,right)
def hung(s,w,d,hang):
    """two high lines under the roof with work drying on them, clear of heads"""
    kind,_,cols=hang.partition(':');n=int(w/.34)
    for r,y in enumerate((-d*.2,d*.16)):
        s.tube([(-w/2+.1,y,2.78),(w/2-.1,y,2.76)],.02,BARK(),4,False)
        for i in range(n):
            x=-w/2+.3+(w-.6)*i/(n-1);c=cl(cols[(i+r)%len(cols)]);z=2.76
            if kind=='hanks':s.tube([(x,y,z),(x-.07,y,z-.2),(x-.04,y,z-.48),(x+.04,y,z-.48),(x+.07,y,z-.2),(x,y,z)],.042,WOOL(c),5,False,caps=False)
            elif kind=='cloth':drape(s,(x-.14,y,z),(x+.14,y,z),z-.52-.06*(i%2),c,2)
            else:s.two=True;s.poly([(x-.09,y,z),(x+.09,y,z),(x+.1,y+.03,z-.26),(x-.08,y-.02,z-.27)],[(0,1,2,3)],CLOTH(c));s.two=False
def openf(s,w,d,c,back,left,right,wall=None,roof='b8566e',cord='d96a91',rise=1.0,h=2.4,half=False,hang=None):
    """open to the front, on bound posts. half: low walls only"""
    base(s,w,d);Z=s.ridge(0,0,w,d,h,rise,off=-d*.12);m=.07;s.wall([(w/2-m,-d/2+m),(w/2-m,d/2-m),(-w/2+m,d/2-m),(-w/2+m,-d/2+m)],1.05 if half else (lambda x,y:Z(x,y)),(),False,IN,wall or OUT_);s.pad(s.rect(0,0,w+.1,d+.1))
    for x,y in((-1,-1),(1,-1),(-1,1),(1,1)):
        X_,Y_=x*(w/2-m),y*(d/2-m)
        if s.l<2:s.bound([(X_,Y_,-.15),(X_,Y_,h+.02)],.085,c,.9)
        else:s.tube([(X_,Y_,-.15),(X_,Y_,h+.02)],.085,BARK(),4,False)
        if s.l==0:s.crect(X_,Y_,0,2.2,.18,.18)
    for y in(-d/2+m,d/2-m):s.tube([(-w/2,y,h-.03),(w/2,y,h-.03)],.06,BARK(),s.q(6,5,4),False)
    s.gable_(Z,.36,roof,cord);s.steps((-.5,0,.4)[s.hn%3],-d/2-.05,0,min(w*.5,2.0));s.lamp_(w*.22,0,2.35,Z(w*.22,0)-.1,.55)
    if hang and s.l==0:hung(s,w,d,hang)
    s.mark('in',0,-.25);square(s,w,d,back,left,right)
def ring(s,R,things_,W_):
    for a,txt in things_:
        x,y=P_(0,0,R,a);t=a-180;k,si=cos(rad(t)),sin(rad(t));lay(s,txt,lambda u,v,x=x,y=y,k=k,si=si:(x+(u-W_/2)*k-v*si,y+(u-W_/2)*si+v*k),t,W_)
def round_(s,w,d,c,things_,dc='e7d2ad',wall=None,roof='b8566e',cord='d96a91',rise=1.25,h=2.45):
    R=min(w,d)/2+.25;s.level([(0,0,R)]);door=(-14,9,16,-8)[s.hn%4];s.rnd(0,0,R,h,[(door,1.1,2.3,dc)],[(door+128,1.75,.22),(door-118,1.7,.2)],inner=IN,outer=wall or WICK('b98a60'));s.cap(0,0,h,R,rise,.38,ceil=roof,cord=cord)
    lip(s,*P_(0,0,R,door),door);s.mark('in',0,0);s.lamp_(0,.1,2.35,h+rise*.6,.55);ring(s,R-.26,things_,1.4)
def mound(s,w,d,c,things_,dc='e7d2ad',roof='b8566e',cord='d96a91'):
    """a lifted bump of rug, the Pile's way of keeping things"""
    R=min(w,d)/2+.45;s.level([(0,0,R)]);s.dome_(0,0,R,2.95,[(0,1.1,2.3,dc)],[(135,1.4,.22)],wh=2.35,ceil=roof,cord=cord)
    lip(s,0,-R);s.mark('in',0,0);s.lamp_(0,.1,2.25,2.9,.55);ring(s,R-.45,things_,1.25)
def vault(s,w,d,c,back,left,right,front='c9a98a',wall='a27554',dc='e7d2ad',roof='d9b98a',cord='d96a91',rim='6e4c3c'):
    """a short bent-hoop shed with its door in the round end"""
    R=d/2+.1;L=max(w*.82,3.2);s.level([(0,y,R*.95) for y in(-L/2+R*.5,0,L/2-R*.5)]);s.hoop_(0,-L/2,R,L,wall,front,door=(0,1.1,2.3,dc),wl=1.35,ceil=(roof,),rim=rim,cord=cord)
    lip(s,0,-L/2-.22);s.mark('in',0,0);s.lamp_(0,0,2.35,1.35+R*.9,.55);lay(s,back,lambda u,v:(-R+.3+u,L/2-.14+v),0,2*R-.6);K_=L-1.15;y0=-L/2+.3
    if left:lay(s,left,lambda u,v:(-R+.14-v,y0+u),90,K_)
    if right:lay(s,right,lambda u,v:(R-.14+v,y0+K_-u),-90,K_)
R3=lambda a,b,c:[(90,a),(180,b),(-90,c)]
# house: (shed, form, what is inside, options)
SH={
1:('Jar Shed','openf',('big:bbb jars:nbg/hanks:s','barrels:bb','jars:ngw'),dict(c='bt',wall=WICK('8fa08a'))),                      # twelve jars stand in the row, the rest wait here
2:('Letter Loft','openf',('shelf:wcu chest:wc/letters:wcwuwc','',''),dict(c='gn',half=True,hang='letters:wcwuwc',wall=WICK('b9a88a'))),   # the overflow of other people's letters
3:('Sorrel Larder','round_',(R3('shelf:ret','sacks:ec/hanks:ee','big:r'),),dict(wall=WICK('7f9a6a'),roof='c5cf9a')),
5:('Gutter Shed','hut',('pipes:nnn bench:gbn/coils:g','ladder:a','tools:hp'),dict(dc='5c8fa0',wall=SPLIT('8f9a7a'))),              # half the quarter's gutters start here
6:('Drum House','round_',(R3('drums:r','drums:rg/bells:gog','cushions:pgt'),),dict(dc='d6a032',wall=WICK('6f8a5a'))),              # the bass practises where nobody is counting
7:('Linen Shed','openf',('roll:wcw shelf:wcb/cloths:wb','cushions:wcw','barrels:b'),dict(c='wt',hang='cloth:wcwb',wall=REED('c9b99a'))), # clean beds for a foggy month
8:('Nine Hooks','hut',('chest:pv boots:rgbtpv/cloths:rgbt','cushions:pgt','baskets:g'),dict(dc='d96a91',wall=WICK('a98a6a'))),     # nine children's coats and boots
10:('Reed Store','openf',('pipes:nn baskets:gan+p planks:a/baskets:gngn','baskets:gg','baskets:pn'),dict(c='ga',wall=WICK('c9a35a'))),
12:('Goose House','round_',(R3('baskets:a+w','sacks:c tools:n','barrels:b'),),dict(dc=None,wall=WICK('9a8a6a'))),                  # no door cloth: the goose objects
13:('Strand Store','openf',('coils:rgb/hanks:rrggbb','spools:rgb','coils:g'),dict(c='rgb',wall=SPLIT('c9934a'))),                  # one colour to each brother
14:('Bell Shed','hut',('coils:gg tools:bp/bells:ggogg','spools:gp','spools:gc'),dict(dc='d6a24a',wall=SPLIT('b98a4a'))),
15:('Guest Store','hut',('chest:gv cushions:gvgv/cloths:gv','chairs:g','chairs:v'),dict(dc='7d5a96',wall=SPLIT('c9a04a'))),        # bed things for the couple who visit
16:('Sample Shed','openf',('shelf:gnr coils:g bench:gcr/coils:gnc','chairs:aa','spools:gcn'),dict(c='gn',wall=SPLIT('a8793f'))),
17:('Resin Store','hut',('barrels:kkk big:k/coils:kn','tools:bbb','jars:kkn'),dict(dc='3d2c45',wall=SPLIT('6a4a3a'),roof='b8566e')),    # three brooms, two of them for dancing
18:('Fluff Shed','hut',('wheel:a sacks:www/hanks:wwg','coils:g','spools:wcw'),dict(dc='f1eadc',wall=SPLIT('c9934a'))),              # where Tam practises
19:('Feather Store','openf',('sacks:wcwc bales:ww/hanks:g','baskets:gg','sacks:cw'),dict(c='gc',wall=SPLIT('b98a4a'))),            # the aunt's thirty years of sweepings
20:('Coil Shed','round_',(R3('coils:g','coils:n/coils:gn','cushions:gcgo'),),dict(wall=ROPE('c9934a'),dc='d6a032')),
21:('Cord Reel','openf',('coils:ggg tools:ppp/tape:rgbrgb','spools:ng','spools:gg'),dict(c='gk',wall=SPLIT('b5843f'))),
22:('String Box','round_',(R3('cushions:rtg','shelf:rgp/hanks:rgp','chest:pt'),),dict(dc='2f9d98',wall=SPLIT('c9934a'))),
23:('Bridge Planks','openf',('planks:a coils:gg/coils:pp','tools:ha','chest:pp'),dict(c='np',wall=PLANK('8a6a52'))),               # spare planks, always checked
24:('Half a Shed','openf',('planks:n ladder:a bench:gnc/hanks:g','coils:g','chairs:a'),dict(c='gn',half=True,wall=SPLIT('b98a4a'))),    # low walls: that is where he stopped
25:('Cradle Shed','mound',(R3('cushions:wpw','shelf:wpc/cloths:wp','baskets:ap+w'),),dict(dc='d96a91')),
26:('Digging Shed','mound',(R3('tools:ssr','baskets:aa','barrels:b'),),dict(dc='b8566e')),
27:('Spade Store','mound',(R3('tools:ss','tools:srs/coils:g','baskets:nn'),),dict(dc='8a5a46')),
28:('Seedling Shed','openf',('seed:ee stumps:ee/baskets:ga','tools:sa','seed:e'),dict(c='en',wall=BARK('8a5a46'),half=True)),     # next year's firs
29:('Chair Shed','hut',('chairs:aaaa cushions:pgvt/cloths:p','chairs:ng','shelf:wgc'),dict(dc='c98f4a',wall=REED('c9a070'))),      # chairs for nine and their visitors
31:('Sheaf Shed','openf',('sacks:pp bales:pp/hanks:pp','tools:ha','bales:p'),dict(c='pg',wall=REED('d99ab0'))),
34:('Sample Hut','openf',('shelf:nkc chest:nc/hanks:nkv','tools:ss','jars:cnk'),dict(c='na',half=True)),
36:('Stripe Shed','mound',(R3('spools:rg','shelf:rgp/cloths:rg','baskets:a+r'),),dict(dc='d6a032')),                              # door cloths waiting to be unpicked
37:('Net Shed','openf',('nets:ooo tools:h/coils:oog','ladder:a','nets:o'),dict(c='og',wall=SPLIT('c98a4a'),roof='e3763a',cord='d6a032')),
38:('Slate Shed','hut',('slates:w shelf:wrg chest:rg/swatch:rgb','chairs:a','drums:r'),dict(dc='4a4f86',wall=PLANK('a8845c'))),
39:('Fruit Press','openf',('vats:r baskets:nnn+a03048/hanks:r','barrels:rr','baskets:n+a03048'),dict(c='rn',wall=WICK('a05a5a'),cord='a03048')),
41:('Stem Store','openf',('pipes:nnnn bench:gnr/hanks:g','pipes:nn','drums:t'),dict(c='tn',wall=REED('c9a878'))),
42:('Flour Store','hut',('sacks:wcw bread:a/baskets:ga','sacks:cw','barrels:n'),dict(dc='e7d2ad',wall=WICK('c9a070'))),
43:('Tea Shed','hut',('shelf:rrp barrels:rk bench:rgr/hanks:er','jars:rrr','sacks:e'),dict(dc='c0506e',wall=WICK('9a7a64'))),      # what is really in the cure
45:('Net and Pole Shed','openf',('nets:wt tools:ppp/coils:gr','cushions:rtg','ladder:a'),dict(c='rt',wall=WICK('b9a07a'))),
47:('Oddments','hut',('shelf:rgbtp cage:a/baskets:gp','chairs:v','drums:o'),dict(dc='2f9d98',wall=PLANK('8f7a6a'))),
48:('Guest Blankets','hut',('cushions:wcwp chest:wc/cloths:wcw','cushions:pwc','baskets:a'),dict(dc='f1eadc',wall=REED('d9b98a'))),
49:('Blue Store','vault',('shelf:bsb/swatch:bsbsbsb','vats:b','spools:bsb'),dict(wall='5a78a0',front='a9b4c0',dc='3f5fb0',roof='8fb8d2')),
50:('Glove Shed','vault',('barrels:rrr/gloves:rrrrrrrrrr','vats:rr','sacks:rr'),dict(wall='a85a4a',front='c98a72',dc='a5362f',roof='d99a82')),
51:('Party Box','vault',('cushions:rgbtpv drums:o/cloths:rgb','barrels:kkk','chairs:pt'),dict(wall='4a4048',front='6a5a60',dc='3d2c45',roof='d6a24a')),   # black outside only
52:('Wash House','vault',('vats:ss/cloths:wcw','baskets:ggg+w','baskets:an+w'),dict(wall='7f97a0',front='b9c4c0',dc='8fb8d2',roof='cfdcdc')),
53:('Two Yellows','vault',('barrels:go/swatch:ggggoo','sacks:gg','sacks:oo'),dict(wall='d0a03a',front='dcb85a',dc='e8c24a',roof='e7c46a')),
54:('Pink Store','vault',('big:ppv/hanks:ppppv','barrels:ppp','barrels:pp'),dict(wall='c9788f',front='d99aaa',dc='d96a91',roof='e7a3b5')),   # one jar of violet
55:('Skein Labels','vault',('shelf:crn/hanks:ncrnc','spools:ncrn','baskets:gg+r'),dict(wall='8f8a88',front='aaa6a0',dc='69438f',roof='c9c4ba')),
56:('Skein Dryer','openf',('spools:rgbtpv/hanks:rgbtpv','ladder:a','baskets:gg'),dict(c='go',half=True,hang='hanks:rgbtpvo',wall=PLANK('8f6a50'),rise=1.3)),
57:('Mordant Store','vault',('jars:wwgn/swatch:rgbtp','barrels:nw','sacks:ww'),dict(wall='9a7f6a',front='c9a98a',dc='7d5a96',roof='c98fb0')),
59:('White Store','vault',('roll:wcw/cloths:ww','roll:wwc','barrels:w'),dict(wall='d8cdbd',front='e0d8c8',dc='f1eadc',roof='efe8dc',cord='f1eadc')),
60:('Potting Shed','openf',('seed:be tools:sr/baskets:ea','seed:bs','barrels:p'),dict(c='eb',half=True,wall=WICK('8fa07a'),cord='7f9a52')),
61:('Wheel Store','round_',(R3('wheel:n','wheel:a/hanks:wc','spools:wpg'),),dict(wall=WOOL('e3d6c6'),dc='d96a91')),
62:('Practice Shed','round_',(R3('coils:g','spools:gwg/hanks:ggw','spools:wgw'),),dict(wall=WOOL('efe8dc'),dc='d6a032')),         # gold cord, hidden from nobody
64:('Reading Store','round_',(R3('chest:wc','shelf:wcn/letters:wcwc','wheel:n'),),dict(wall=WOOL('b9a3c5'),dc='69438f')),
65:('Plank Store','hut',('planks:a ladder:a bench:nac/coils:g','tools:aa','baskets:g'),dict(dc='8fb8d2',wall=PLANK('a8845c'),h=2.7)),   # for the eighth floor
66:('Twelve Jars','hut',('shelf:rgbtp shelf:vowne/swatch:rgb','jars:gpt','barrels:n'),dict(dc='c98f4a',wall=SPLIT('a88a70'))),
67:('Bobbin Annex','hut',('spools:nkncnk shelf:nck/hanks:ncn','spools:nnc','chest:nk'),dict(dc='8f8a88',wall=SPLIT('8f8880'))),
68:('Bridge Store','openf',('planks:a coils:gr baskets:gg/coils:g','tools:ha','coils:n'),dict(c='gp',wall=PLANK('9a7558'))),
70:('Parts Shed','hut',('wheel:k bench:gkn planks:a/hanks:kk','wheel:n','spools:kk'),dict(dc='5c8fa0',wall=PLANK('8f7a6a'))),       # wheels that nearly worked
71:('Bulb Store','round_',(R3('jars:gog','spools:wgw/hanks:gww','baskets:gg+g'),),dict(wall=WOOL('6a5a8a'),dc='d6a032')),
72:('Plumb Shed','hut',('planks:a planks:n bench:nrc/tape:rcrc','tools:ap','ladder:a'),dict(dc='b8566e',wall=PLANK('b5906a'))),
73:('Needle Shed','openf',('bench:rgb shelf:rgb spools:rgt/hanks:rgbt','loom:r','spools:wc'),dict(c='rc',wall=SPLIT('9a6a52'))),
77:('Holes to Darn','hut',('loom:g shelf:gcr/swatch:gcr','cushions:rgb','baskets:g+r'),dict(dc='7f9a52',wall=BARK('8a6a52'))),
79:('Toy Shed','hut',('shelf:rgbtp cushions:tgp chest:rt/cloths:t','drums:gr','baskets:g+t'),dict(dc='2f9d98',wall=SPLIT('b98a70'))),
81:('Hay for No Goat','openf',('bales:gggg tools:r/coils:n','sacks:gg','barrels:b'),dict(c='nc',wall=PLANK('a27554'),cord='e7d2ad')),
83:('Long Net Store','openf',('nets:cc bench:cgc/hanks:cgcg','nets:g','spools:cgc'),dict(c='cg',wall=SPLIT('a87a5a'))),
84:('Marker Shed','hut',('scope:g shelf:wkg/map:rgb','tools:pp','chest:kg'),dict(dc='4a4f86',wall=PLANK('8f7560'))),
86:('Boots and Rope','openf',('coils:nng/coils:gn','boots:nnrb','coils:n'),dict(c='nb',wall=WICK('8a7a70'))),
88:('Bale Store','openf',('bales:wwww bales:ww/hanks:w','sacks:ww','bales:ww'),dict(c='wc',wall=WICK('b9a890'))),
89:('Soup Store','round_',(R3('big:r','shelf:erg/hanks:eo','sacks:wc'),),dict(wall=WICK('5a4a48'),dc='d6a032')),
90:('Bee Shed','hut',('tools:nnnn cage:aa bench:gwg/map:gop','tools:nn','jars:ggg'),dict(dc='d6a032',wall=WICK('a98a60'))),        # for catching one; occupied by a moth
}
FORM=dict(hut=hut,openf=openf,round_=round_,vault=vault,mound=mound);H={}
for n,(nm,f,a,o) in SH.items():
    if 200+n not in NM:print('no plot for',n);continue
    TURN[200+n]=0;w,d=float(NM[200+n][3]),float(NM[200+n][4])
    def go(s,f=f,a=a,o=o,w=w,d=d):o=dict(o);FORM[f](s,w,d,o.pop('c','gn'),*a,**o)
    H[200+n]=go
miss=[k for k in NM if k not in H]
if miss:print('no shed written for',miss)
