# runs a .cs file in the Pink Hill Zone editor, and only there
import sys,json,re,os
os.environ['UMCP_URL']='http://127.0.0.1:8081/mcp';sys.path.insert(0,'D:/VRChat Worlds/_bugfix_scratch')
sys.argv,a=[sys.argv[0]],sys.argv[1:]
import umcp2 as m
m.init();r=m.call('set_active_instance',{'instance':'PinkHillZone@43802203c326ef3c'})
if 'error' in r.lower()[:200] or '"success":false' in r.replace(' ','')[:300]:print('INSTANCE FAIL',r[:400]);sys.exit(1)
c='if(!Application.dataPath.Contains("PinkHillZone"))return "WRONG PROJECT";\n'+(open(a[0],encoding='utf8').read() if os.path.exists(a[0]) else a[0])
for k in a[1:]:n,v=k.split('=',1);c=c.replace('@'+n+'@',v)
o=m.code(c)
try:d=json.loads(o);print(d['data']['result'] if d.get('data') and 'result' in d['data'] else o[:3000])
except Exception:print(o[:3000])
