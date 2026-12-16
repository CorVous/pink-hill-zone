import re,json,subprocess,os
import render
A=json.load(open('assets.json'));R={v:k for k,v in A.items()};B=json.load(open('canvas/project/canvas.json',encoding='utf8'))['boards'];os.makedirs('prev',exist_ok=True)
def one(i):
    n,b=i
    s=open('canvas/project/'+n,encoding='utf8').read();body=s[s.index('</helmet>')+9:s.index('</x-dc>')]
    body=re.sub(r'/_blob/([0-9a-f]+)',lambda m:'../up/'+R[m.group(1)]+'.jpg',body)
    link=re.search(r'<link rel="stylesheet"[^>]+>',s).group(0)
    p=os.path.abspath('prev/'+n[:-8]+'.html');o=p[:-4]+'png'
    open(p,'w',encoding='utf8').write(f'<!doctype html><html><head><meta charset="utf-8">{link}<style>body{{margin:0;overflow:hidden}}a{{color:#8fe0d8}}</style></head><body>{body}</body></html>')
    a=[render.EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--force-device-scale-factor=1','--virtual-time-budget=6000','--allow-file-access-from-files',f'--user-data-dir={os.path.abspath("edge-profile-"+n[:-8])}',f'--window-size={b["w"]},{b["h"]}',f'--screenshot={o}','file:///'+p.replace('\\','/')]
    subprocess.run([x for x in a if x!='--allow-file-access-from-files'],capture_output=True,timeout=90)
    print(n,os.path.exists(o),flush=True)

from concurrent.futures import ThreadPoolExecutor
list(ThreadPoolExecutor(8).map(one,B.items()))
