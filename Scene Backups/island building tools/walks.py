import json,numpy as np
o=[]
def W(id,name,pts,y=None):
    d=json.load(open(f'bin/{id}.json'));a=np.radians(90-d['yaw']);q=[(d['x']+x*np.sin(a)+z*np.cos(a),d['z']-x*np.cos(a)+z*np.sin(a)) for x,z in pts];o.append(name+'|'+('' if y is None else f"{d['y']+y:.2f}")+'|'+';'.join(f'{x:.3f},{z:.3f}' for x,z in q))
arc=lambda cx,cz,r,a0,a1,n=40:[(cx+r*np.cos(a),cz+r*np.sin(a)) for a in np.linspace(a0,a1,n)]
W('BundleHall','Hall, through and out the back',[(0,25),(0,0),(0,-20)])
W('RugHouse','Rug House, in to the rug',[(0,14),(0,0),(0,-6)],.07)
t0=np.pi/2+1.15;t1=t0+2.38*2*np.pi;W('RootTower','Tower, up to the lookout',[(0,14),(0,5),(.2,3.2)]+arc(0,0,2.8,t0-.45,t1,160)+arc(0,0,2.8,t1,t1+.5,4)+arc(0,0,5.6,t1+.5,t1+4,30),22.4)
W('CarpetLoom','Carpet Loom, stair, room, balcony',[(16,-7),(11.5,-6.3),(-5.2,-6.3),(-7,-5.9),(-7,0),(14.8,0)],9.6)
W('HoopLoom','Hoop Loom, through the gate',[(0,-4),(0,3),(0,9),(0,16.5)],.52)
W('HoopLoom','Hoop Loom, hut',[(-1.5,-5),(-7.7,-5),(-11.2,-5)],1.62)
W('WeightedLoom','Weighted Loom, nest',[(0,-13),(0,-8),(0,7),(0,13.5)],8.)
W('PierLoom','Pier Loom, out to the end',[(0,-5),(0,1),(0,20),(0,35),(0,46.4)])
W('SpindleTowers','Spindle Towers, hut A',[(-10.5,-4),(-10.5,4)],.97);W('SpindleTowers','Spindle Towers, hut B',[(10.5,-8),(10.5,4)],1.93)
a0,a1=2.55,2*np.pi-.65;W('SpindleTowers','Spindle Towers, stair, bridge, far balcony',arc(-10.5,5,6.8,a0-.35,a0-.3,2)+arc(-10.5,5,5.35,a0,a1,50)+arc(-10.5,5,5.2,a1,2*np.pi-.05,6)+[(-4.5,5),(4.5,5)]+arc(10.5,5,5.,np.pi+.1,np.pi+1.5,12),8.6)
old=len(json.load(open('network_before.json')));
for t in json.load(open('network.json'))[old:]: o.append('Trail: '+t['name']+'||'+';'.join(f'{x:.3f},{z:.3f}' for x,z in t['p'][::4]+[t['p'][-1]]))
open('walks.txt','w').write('\n'.join(o));print(len(o))
p='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Editor/TempBuildingTools.cs';s=open(p,encoding='utf8').read().rstrip()[:-1]
if 'Walk()' not in s:
    s+='''public static string Walk(){ var ci=System.Globalization.CultureInfo.InvariantCulture; var sb=new System.Text.StringBuilder(); Physics.SyncTransforms(); var g=new GameObject("__walker"){hideFlags=HideFlags.DontSave}; var c=g.AddComponent<CharacterController>(); c.radius=.2f; c.height=1.6f; c.center=new Vector3(0,.8f,0); c.stepOffset=.3f; c.slopeLimit=45; c.skinWidth=.02f; c.minMoveDistance=0;
 foreach(var l in System.IO.File.ReadAllLines("C:/Users/qsjjt/AppData/Local/Temp/claude/s/713597267178/scratchpad/b/walks.txt")){ var f=l.Split('|'); var P=f[2].Split(';').Select(q=>{var a=q.Split(',');return new Vector2(float.Parse(a[0],ci),float.Parse(a[1],ci));}).ToArray(); RaycastHit h; if(!Physics.Raycast(new Vector3(P[0].x,200,P[0].y),Vector3.down,out h,400)){ sb.AppendLine("NO GROUND "+f[0]); continue; } c.enabled=false; g.transform.position=h.point+Vector3.up*.1f; c.enabled=true; Physics.SyncTransforms(); bool ok=true; float maxDrop=0; string hit=h.collider.name;
  for(int i=1;i<P.Length&&ok;i++){ int stuck=0; float best=1e9f; for(int n=0;n<40000;n++){ var d=P[i]-new Vector2(g.transform.position.x,g.transform.position.z); float m=d.magnitude; if(m<.12f) break; if(m<best-.01f){best=m;stuck=0;} else if(++stuck>60){ ok=false; var col=Physics.OverlapCapsule(g.transform.position+Vector3.up*.35f,g.transform.position+Vector3.up*1.45f,.3f).Where(q=>q.gameObject!=g).Select(q=>q.transform.parent.name+"/"+q.name+" of "+(q.transform.parent.parent?q.transform.parent.parent.name:"-")); sb.AppendLine("STUCK "+f[0]+" at point "+i+" of "+P.Length+" "+g.transform.position.ToString("F2")+" "+m.ToString("F2")+" m short; touching "+string.Join(", ",col)); break; } var s=d.normalized*Mathf.Min(.06f,m); float y0=g.transform.position.y; c.Move(new Vector3(s.x,-.06f,s.y)); maxDrop=Mathf.Max(maxDrop,y0-g.transform.position.y); if(g.transform.position.y<-60){ ok=false; sb.AppendLine("FELL "+f[0]+" at point "+i); break; } } }
  for(int k=0;k<20;k++) c.Move(Vector3.down*.05f); if(ok) sb.AppendLine("ok "+f[0]+" ends y "+g.transform.position.y.ToString("F2")+(f[1]==""?"":" wanted "+f[1])+(f[1]!=""&&Mathf.Abs(g.transform.position.y-float.Parse(f[1],ci))>.3f?"  WRONG HEIGHT":"")); }
 Object.DestroyImmediate(g); return sb.ToString(); }
}
'''
    open(p,'w',encoding='utf8').write(s)
