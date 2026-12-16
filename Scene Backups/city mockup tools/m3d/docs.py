import re,json,os,shutil,sys
sys.path.insert(0,'.')
OUT=[4,9,32,40,44,58,63,69,80,91,94,95];R='D:/VRChat Worlds/PinkHillZone/';P=R+'Assets/PinkHillZone/City/Source~/HouseConcepts/'
E=json.load(open('edits.json',encoding='utf8'));H=json.load(open('homes.json'))['H'];NM={h['n']:h['name'] for h in H}
rd=lambda f:open(f,encoding='utf8').read()
def wr(f,s):open(f,'w',encoding='utf8',newline='\n').write(s)
def r(s,a,b,n=1):
    assert s.count(a)>=1,a;return s.replace(a,b)
TXT=[('Root, wicker and skein-parasol leaf.','Root, wicker and folded rug.'),('Cord bundle, reed and gold bristlecone.','Cord bundle, reed and folded rug.'),('under gold bristlecone.','under folded rug.'),('Bent bristlecone, stained board and reed.','Bent bristlecone, stained board and folded rug.'),('capped in muhly.','capped in folded rug.'),('Wound cord, whorl wood and pink muhly.','Wound cord, whorl wood and folded rug.'),('Loom post, warp cord and dyed muhly.','Loom post, warp cord and folded rug.')]
OPT=[('Five of them stand on the rim','Four of them stand on the rim'),('Six of them stand on the rim','Five of them stand on the rim'),('Living mast, split stem and cord net.','Living mast, split stem, cord net and folded rug.'),('Stilt bark, woven nest and fir bough.','Stilt bark, woven nest and folded rug.')]
s=rd(P+'README.md')
s='\n'.join(l for l in s.split('\n') if not (re.match(r'\| (\d+) \|',l) and int(re.match(r'\| (\d+) \|',l)[1]) in OUT))
for a,b in TXT:s=r(s,a,b)
for a,b in OPT:s=s.replace(a,b)
s=r(s,'96 households, each with a story, a mockup and a rough 3D model.','84 households, each with a story, a mockup and a rough 3D model.\nThe houses are lopsided on purpose: ridges, doors and windows sit off centre, walls lean and eaves run unevenly, differently for each house.\nRoofs are folded rug, except where the roof itself tells the story.\nTwelve louder houses were taken out on 16 December 2026, so some numbers are missing ('+', '.join(f'{n}' for n in OUT)+'). They are in the git history.')
s=r(s,'![All 96 houses](City/16_all_96_houses.jpg)','![All 84 houses](City/16_all_houses.jpg)')
s=r(s,'| `City` | The city plan, views, quarter boards, all the stories and the reference links |','| `City` | The city plan, views, quarter boards, all the stories and the reference links. The plan, views and quarter boards (01 to 14) still show the first 96 houses |')
wr(P+'README.md',s)
s=rd(P+'City/households.md')
parts=re.split(r'(?m)^(?=### \d+\. |## [A-H]\. )',s);o=[]
for x in parts:
    m=re.match(r'### (\d+)\. ',x)
    if m:
        n=int(m[1])
        if n in OUT:continue
        for k,v in E.get(str(n),{}).items():
            if k=='story':x=r(x,H[n-1]['story'],v)
            else:x=r(x,'The near half is thatched and tight','The near half is roofed and tight')
        def ties(q):
            t=[i for i in q[1].split(', ') if int(i.split()[0]) not in OUT];return 'Tied to: '+', '.join(t)+'.' if t else ''
        x=re.sub(r'(?m)^Tied to: (.*)\.$',ties,x).rstrip()+'\n\n'
    o.append(x)
s=''.join(o)
for a,b in TXT+OPT:s=s.replace(a,b)
wr(P+'City/households.md',s.rstrip()+'\n')
left=[(n,NM[n]) for n in OUT if NM[n] in s or re.search(rf'no\. {n}\b',s)];print('left mentions',left)
s=rd(P+'City/city_concept.md')
s='\n'.join(l for l in s.split('\n') if not (re.match(r'\| (\d+) \|',l) and int(re.match(r'\| (\d+) \|',l)[1]) in OUT))
s=r(s,'- 96 households, 493 people, 637 roofs','- The drawn plan and its counts are from the first 96 houses: 493 people, 637 roofs').replace('## Plan\n','## Plan\n\n- 84 households, 449 people remain after twelve louder houses were taken out on 16 December 2026. Their plots stay empty until the layout is settled.',1).replace('settled.\n\n-','settled.\n-')
s=s.replace('(9, 10, 13, 15, 86, 89)','(10, 13, 15, 86, 89)').replace('- 6 inland house sites','- 5 inland house sites').replace('- 11 houses stand on or over the rim','- 9 houses stand on or over the rim')
wr(P+'City/city_concept.md',s)
f=R+'Assets/PinkHillZone/City/REFERENCES.md';s=rd(f);s=r(s,'96 house models','84 house models');wr(f,s)
