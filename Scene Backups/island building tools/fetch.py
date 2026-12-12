import json,urllib.request,urllib.parse,os
B='http://10.0.0.75:8855/';g=lambda p:urllib.request.urlopen(B+urllib.parse.quote(p),timeout=90).read()
want={'ambientcg-materials':['ThatchedRoof001A','Wicker010A','Wicker004','Wicker013'],'polyhaven-textures':['hessian_380','knitted_fleece','bark_willow','tatami_mat']}
for pk,ids in want.items():
    r=json.loads(g(f'index/by-pack/{pk}.json'));items=r if isinstance(r,list) else r.get('items',r)
    print(pk,r.get('license') if isinstance(r,dict) else '')
    for i in items:
        n=i['id'].split('/')[-1]
        if n in ids:
            for f in i['formats'].values():
                for d in f['deps']:
                    l=d.lower()
                    if l.endswith(('.jpg','.png')) and any(k in l for k in('_color','_normalgl','_diff','_nor_gl','_displacement','_col_','_coll')): open(f'src/{n}__{os.path.basename(d)}','wb').write(g(d))
for f in sorted(os.listdir('src')):
    from PIL import Image;print(f,Image.open('src/'+f).size)
