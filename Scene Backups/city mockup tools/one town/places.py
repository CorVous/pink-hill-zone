import re
exec(open('base.py').read())
f='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/City/Source~/HouseConcepts/City/city_concept.md';s=open(f,encoding='utf8').read()
T=json.load(open('town.json'));H=json.load(open('../roofs/homes.json'));Qn=[q['name'] for q in H['Q']];N={h['n']:h['name'] for h in H['H']}
steep=sorted(m['n'] for m in T['put'] if not m.get('rim') and float(at(S,[m['x'],m['z']])[0])>.3);print('steep',steep,'sheds',len(T['sheds']))
s,a=re.subn(r'449 people and \d+ sheds',f"449 people and {len(T['sheds'])} sheds",s);s,b=re.subn(r'53 houses in [\d.]+ ha','53 houses in 5.8 ha',s);s,c=re.subn(r'- \d+ inland house sites \([^)]*\)',f"- {len(steep)} inland house sites ({', '.join(map(str,steep))})",s);assert a==b==c==1
i=s.index('|---|---|---|---|---|---|\n')+len('|---|---|---|---|---|---|\n')
s=s[:i]+''.join(f"| {m['n']} | {N[m['n']]} | {Qn[m['q']]} | {m['x']:.0f} | {m['z']:.0f} | {math.degrees(m['face'])%360:.0f} |\n" for m in sorted(T['put'],key=lambda m:m['n']))
open(f,'w',encoding='utf8',newline='\n').write(s)
