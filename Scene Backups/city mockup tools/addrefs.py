# Throwaway: copies the mockups and concepts into the project's reference folder and writes its index.
import os, re, shutil
from PIL import Image
from sheets import H, Q, M, MAT, BUILD, LET

CITY = 'D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/City/'
D = CITY + 'Source~/HouseConcepts/'
R = 'D:/VRChat Worlds/PinkHillZone/Reference Images/City/'
for s in ('Mockups', 'Renders', 'City', 'First drawings'):
    os.makedirs(D + s, exist_ok=True)
slug = lambda h: f"{h['n']:02d}_" + re.sub('[^a-z0-9]+', '_', h['name'].lower().replace("'", '')).strip('_')

for h in H:
    n, s = h['n'], slug(h)
    shutil.copyfile(f'{R}Houses/{s}.jpg', f'{D}Mockups/{s}.jpg')
    o = f'{D}Renders/{s}'
    os.makedirs(o, exist_ok=True)
    Image.open(f'm3d/out/{n}_hero.png').convert('RGB').save(o + '/view.jpg', quality=93)
    for src, dst in (('cut', 'cutaway'), ('plan', 'plan'), ('sprite', 'front')):
        shutil.copyfile(f'm3d/out/{n}_{src}.png', f'{o}/{dst}.png')

for f in sorted(os.listdir(R)):
    if f.endswith('.jpg'):
        shutil.copyfile(R + f, D + 'City/' + f)
for f in ('households.md', 'city_references.md', 'city_concept.md'):
    # this copy is for the public repo, so it leaves out the link to the private canvas
    t = ''.join(l for l in open(R + f, encoding='utf8') if 'CANVAS_LINK' not in l)
    with open(D + 'City/' + f, 'w', encoding='utf8', newline='\n') as w:
        w.write(t)
for q in range(8):
    Image.open(f'q{q}.png').convert('RGB').save(f'{D}First drawings/quarter_{LET[q].lower()}.jpg', quality=92)

o = ['# House concepts for Thrum', '',
     'References for the planned city: 96 households, each with a story, a mockup and a rough 3D model.',
     'Nothing here is in the scene. Unity ignores this folder because its parent ends in `~`.', '',
     '![All 96 houses](City/16_all_96_houses.jpg)', '', '## What is here', '',
     '| Folder | Contents |', '|---|---|',
     '| `Models` | One `.blend` per house, at 1 unit = 1 metre |',
     '| `Mockups` | One labelled board per house, with its story, cutaway, plan and size |',
     '| `Renders` | The same views without labels: view, cutaway, plan and front |',
     '| `City` | The city plan, views, quarter boards, all the stories and the reference links |',
     '| `First drawings` | The first 2D house drawings, by quarter. The designs above replace them |', '',
     '## Using the models', '',
     '- Saved with Blender 4.5. Open in 4.5 or newer.',
     '- Each file has three scenes: `Mockup`, `Cutaway` and `Plan`. Each has the camera and light of its picture, so rendering gives that mockup.',
     '- The whole house, with its furniture, is `Mockup House` in the `Mockup` scene. The other two scenes hold trimmed copies for their pictures.',
     '- `Setting` is only the backdrop. `Labels` holds the named features. The concept and story are in the `Concept` text block.',
     '- They are references, not game models: parts are joined by material, pieces intersect, and there are no colliders, lightmap UVs or LODs. Doors, stairs, headroom and structure are untested.',
     '- Keep the folder where it is. The models link to the textures in `Buildings/Textures` and `Lantern/Textures`.', '',
     '## Sources and licences', '',
     '- The models, drawings and stories were made for Pink Hill Zone. No third-party models or code are used.',
     '- The textures are the island\'s own. Their CC0 scans are listed in [Buildings](../../../Buildings/CREDITS.md) and [Lantern](../../../Lantern/CREDITS.md) credits.',
     '- The boards are set in Young Serif and Figtree (SIL Open Font License). The fonts are not included.',
     '- `City/city_references.md` is links only, for study.', '', '## The houses']
for q in Q:
    k = q['q']
    o += ['', f"### {LET[k]}. {q['name']}", '', BUILD[k], '', f'Materials: {MAT[k]}.', '',
          '| No. | Household | Form | People | Files |', '|---|---|---|---|---|']
    for h in H:
        if h['q'] == k:
            s = slug(h)
            o.append(f"| {h['n']} | {h['name']} | {M[h['n']]['form']} | {h['count']} | [mockup](Mockups/{s}.jpg), [model](Models/{s}.blend), [renders](Renders/{s}/) |")
with open(D + 'README.md', 'w', encoding='utf8', newline='\n') as w:
    w.write('\n'.join(o) + '\n')

index = CITY + 'REFERENCES.md'
assert not os.path.exists(index), 'already there'
with open(index, 'w', encoding='utf8', newline='\n') as w:
    w.write('''# City: references

The concepts for the planned city are in [Source~/HouseConcepts](Source~/HouseConcepts/README.md): 96 house models,
their mockups and renders, the city plan, the household stories and the reference links.

Unity hides folders ending in `~`, so open that folder from the file browser. The models are references for building
the real houses and are not imported into the project.
''')
print('done')
