import json,urllib.request,urllib.parse,os,sys,glob
B='http://10.0.0.75:8855/'
packs={}
for i in sys.argv[1:]:
    p=i.split('/')[0]
    if p not in packs: packs[p]={r['id']:r for r in json.load(urllib.request.urlopen(B+'index/by-pack/'+p+'.json'))['items']} if True else 0
    r=packs[p][i]; n=i.split('/')[1]; os.makedirs('src/'+n,exist_ok=True)
    k='mtlx' if 'mtlx' in r['formats'] else 'gltf' if 'gltf' in r['formats'] else list(r['formats'])[0]
    F=r['formats'][k]
    for f in [F['file']]+F.get('deps',[]):
        if f.lower().endswith(('.jpg','.png')):
            o='src/'+n+'/'+os.path.basename(f)
            if not os.path.exists(o): urllib.request.urlretrieve(B+urllib.parse.quote(f),o)
    print(n,r.get('license'),[os.path.basename(x) for x in glob.glob('src/'+n+'/*')])
