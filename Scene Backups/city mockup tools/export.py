import sys,os,json
from sheets import BUILD,M
from homes import load
from PIL import Image
D=sys.argv[1];Q,H=load();P=json.load(open('plan.json'));R=json.load(open('refs.json'));S=P['stats']
NAMES=[('Main','01_plan'),('View-city','02_from_above'),('Street-day','03_street_day'),('Street-night','04_street_night'),('Rim-section','05_rim_section'),('City-life','06_city_life')]+[('Quarter-'+c,f'{7+i:02d}_quarter_{c.lower()}') for i,c in enumerate('ABCDEFGH')]+[('References','15_references')]
for a,b in NAMES: Image.open(f'prev/{a}.png').convert('RGB').save(os.path.join(D,b+'.jpg'),quality=91)
L='ABCDEFGH'
os.makedirs(os.path.join(D,'Houses'),exist_ok=True)
import re
for h in H:
    Image.open(f"prev/House-{h['n']:02d}.png").convert('RGB').save(os.path.join(D,'Houses',f"{h['n']:02d}_"+re.sub('[^a-z0-9]+','_',h['name'].lower().replace("'",'')).strip('_')+'.jpg'),quality=88)
o=['# Thrum: a city for Pink Hill Zone','','Draft 2, 15 December 2026. 2D boards, drawn from rough throwaway 3D mockups, and concept only: nothing is built in Unity.','Editable boards: CANVAS_LINK (private)','',
'## Plan','',
f"- {S['city_m2']/1e4:.1f} ha of {S['island_m2']/1e4:.1f} ha (one third): the open south-east, from the Hoop Loom past the Spindle Towers to the Pier Loom.",
f"- {S['households']} households, {sum(h['count'] for h in H)} people, {S['roofs']} roofs counting sheds, stalls and halls, {S['street_m']/1000:.1f} km of streets.",
'- Warp streets run from the fog column to the rim. Weft lanes cross them along the flatter ground.','',
'## To settle before building','',
'- As drawn, 141 of the 654 grove trees inside the city and 6 forest trees stand on a roof or street. Move them or bend the plan round them.',
'- 6 inland house sites (9, 10, 13, 15, 86, 89) are steeper than 0.3 (height over distance) and need terraces or a move.',
'- The three looms in the city keep their buildings. New streets have not been joined to their paths or walk-tested.',
f"- {S['roofs']} roofs is far more than the island has now. It needs shared kits, distance models and a frame-time test in VRChat before committing.",
'- 11 houses stand on or over the rim. Their sites have not been matched to the droops and folds in the scene.',
'- House mockups show shape, materials and one layout. Doors, stairs, headroom and structure have not been tested.',
'- Positions are footprints only. Ground shadows, lighting and fog would all need updating.','',
'## Places','','| No. | Household | Quarter | x | z |','|---|---|---|---|---|']
for l,h in zip(P['lots'],H): o.append(f"| {h['n']} | {h['name']} | {Q[h['q']]['name']} | {l['x']:.0f} | {l['z']:.0f} |")
open(os.path.join(D,'city_concept.md'),'w',encoding='utf8').write('\n'.join(o)+'\n')
o=['# Thrum: households and their stories','','Draft 2, 15 December 2026.']
for q in Q:
    o+=['',f"## {L[q['q']]}. {q['name']}",'',BUILD[q['q']],'',f"Rule: {q['rule']}",'',f"Shared places: {q['places']}."]
    for h in H:
        if h['q']!=q['q']:continue
        o+=['',f"### {h['n']}. {h['name']}",f"*{h['count']} {'person' if h['count']==1 else 'people'}: {h['who']}*",'',f"**{M[h['n']]['form']}.** {M[h['n']]['why']}",'',f"Inside: {M[h['n']]['inside']}",'',h['story'],'',f"From the street: {h['seen']}."]
        if h['ties']:o+=['','Tied to: '+', '.join(f"{t} {H[t-1]['name']}" for t in h['ties'])+'.']
open(os.path.join(D,'households.md'),'w',encoding='utf8').write('\n'.join(o)+'\n')
o=['# References for the city','','Links only, gathered 15 December 2026 from web search summaries. Nothing was downloaded or copied into the project.','These are living cultures: borrow the way of building and living, not sacred forms or motifs.']
for t,r in R['REF']:
    o+=['',f'## {t}','']+[f'- [{n}]({u}): {d}' for n,u,d in r]
o+=['','## From this project','']+[f'- {a}: {b}' for a,b in R['OWN']]
open(os.path.join(D,'city_references.md'),'w',encoding='utf8').write('\n'.join(o)+'\n')
