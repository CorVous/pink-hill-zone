import subprocess,os
EDGE=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
here=os.path.dirname(os.path.abspath(__file__))
def png(svg,name,w,h,transparent=False):
    s=os.path.join(here,name+'.html');o=os.path.join(here,name+'.png')
    if os.path.exists(o):os.remove(o)
    open(s,'w',encoding='utf8').write(f'<!doctype html><html><body style="margin:0;overflow:hidden;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{svg}</svg></body></html>')
    a=[EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--force-device-scale-factor=1',f'--user-data-dir={os.path.join(here,"edge-profile")}',f'--window-size={w},{h}',f'--screenshot={o}']
    if transparent:a.append('--default-background-color=00000000')
    subprocess.run(a+['file:///'+s.replace('\\','/')],capture_output=True,timeout=90)
    if not os.path.exists(o):raise RuntimeError('no render '+o)
    return o
