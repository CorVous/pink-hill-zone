bool DRY=DRYFLAG;
var sb=new System.Text.StringBuilder();
var banyan=GameObject.Find("Island Buildings/Giant Loom Banyan").transform; var root=banyan.Find("Building"); var liftT=banyan.Find("Lifted rug under the cloths"); var lm=liftT.GetComponent<MeshFilter>().sharedMesh; var lc=liftT.GetComponent<MeshCollider>(); var rockT=banyan.Find("Rock under the cloths"); var rm=rockT.GetComponent<MeshFilter>().sharedMesh;
var gm=GameObject.Find("PinkHills/PinkHills_A2").GetComponent<MeshFilter>().sharedMesh; var gco=new GameObject("tmpground"); gco.hideFlags=HideFlags.HideAndDontSave; var gmc=gco.AddComponent<MeshCollider>(); gmc.sharedMesh=gm;
float sst(float a,float b,float x){ float t=Mathf.Clamp01((x-a)/(b-a)); return t*t*(3-2*t); }
float GY(Vector3 p){ return gmc.Raycast(new Ray(new Vector3(p.x,-200,p.z),Vector3.up),out var h,600)?h.point.y:p.y; }
var LV=lm.vertices.Select(p=>liftT.TransformPoint(p)).ToArray(); var lb=new Bounds(LV[0],Vector3.zero); foreach(var p in LV) lb.Encapsulate(p); lb.Expand(4);
// wood: big pieces only (trunks, roots, their wraps), as colliders and as surface samples near the ground
var tmp=new List<MeshCollider>(); var cell=new Dictionary<long,List<Vector4>>(); long Key(float x,float z)=>((long)Mathf.FloorToInt(x)<<32)^(uint)Mathf.FloorToInt(z); int ns=0;
foreach(Transform sec in root){ var ch=sec.Find("wood LOD0"); if(!ch) continue; if(!ch.GetComponent<Renderer>().bounds.Intersects(lb)) continue; var m=ch.GetComponent<MeshFilter>().sharedMesh; var v=m.vertices.Select(p=>ch.TransformPoint(p)).ToArray(); var u1=new List<Vector4>(); m.GetUVs(1,u1); var tri=m.triangles; var par=Enumerable.Range(0,v.Length).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;} for(int x=0;x<tri.Length;x+=3){ par[F(tri[x])]=F(tri[x+1]); par[F(tri[x+1])]=F(tri[x+2]); }
 var bmin=new Dictionary<int,Vector3>(); var bmax=new Dictionary<int,Vector3>(); for(int i=0;i<v.Length;i++){ int r=F(i); if(!bmin.ContainsKey(r)){bmin[r]=v[i];bmax[r]=v[i];} else { bmin[r]=Vector3.Min(bmin[r],v[i]); bmax[r]=Vector3.Max(bmax[r],v[i]); } }
 var keep=new List<int>(); for(int x=0;x<tri.Length;x+=3){ int r=F(tri[x]); int sl=Mathf.RoundToInt(u1[tri[x]].x); if(sl==7||sl==5||sl==1) continue; if((bmax[r]-bmin[r]).magnitude<3f) continue; keep.Add(tri[x]);keep.Add(tri[x+1]);keep.Add(tri[x+2]);
   var a=v[tri[x]];var b=v[tri[x+1]];var c=v[tri[x+2]]; if(Mathf.Min(a.y,Mathf.Min(b.y,c.y))>lb.max.y) continue; float len=Mathf.Max((a-b).magnitude,Mathf.Max((b-c).magnitude,(c-a).magnitude)); int N=Mathf.Clamp(Mathf.CeilToInt(len/0.15f),1,12); for(int i=0;i<=N;i++) for(int j=0;j<=N-i;j++){ var p=a+(b-a)*(i/(float)N)+(c-a)*(j/(float)N); if(!lb.Contains(p)) continue; long k=Key(p.x,p.z); if(!cell.TryGetValue(k,out var l)) cell[k]=l=new List<Vector4>(); l.Add(p); ns++; } }
 if(keep.Count==0) continue; var wm=new Mesh(); wm.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32; wm.vertices=v; wm.triangles=keep.ToArray(); var go=new GameObject("tmpc"); go.hideFlags=HideFlags.HideAndDontSave; var mc=go.AddComponent<MeshCollider>(); mc.sharedMesh=wm; tmp.Add(mc); }
sb.AppendLine("wood colliders "+tmp.Count+", wood surface samples near the rugs "+ns);
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true; Physics.SyncTransforms(); var dirs=new[]{Vector3.up,Vector3.right,Vector3.forward,new Vector3(0.6f,0.5f,-0.62f).normalized};
bool Inside(Vector3 p){ foreach(var mc in tmp){ if(!mc.bounds.Contains(p)) continue; int inside=0; foreach(var d in dirs){ int cnt=0; var o=p; float left=80; for(int it=0;it<24;it++){ if(!mc.Raycast(new Ray(o,d),out var h,left)) break; cnt++; o=h.point+d*0.0015f; left-=h.distance+0.0015f; } if(cnt%2==1) inside++; } if(inside>=3) return true; } return false; }
float Fac(Vector3 p,float top){ // 0 = lie flat, 1 = untouched. p at the surface point, top = highest wood height that matters
  float d=1.2f; int cx=Mathf.FloorToInt(p.x), cz=Mathf.FloorToInt(p.z); for(int ix=-2;ix<=2;ix++) for(int iz=-2;iz<=2;iz++){ if(!cell.TryGetValue(((long)(cx+ix)<<32)^(uint)(cz+iz),out var l)) continue; foreach(var s in l){ if(s.y>top||s.y<p.y-1.5f) continue; float dd=(s.x-p.x)*(s.x-p.x)+(s.z-p.z)*(s.z-p.z); if(dd<d*d) d=Mathf.Sqrt(dd); } }
  return sst(0.3f,1.2f,d); }
try{
 float Top(Vector3 p){ return lc.Raycast(new Ray(new Vector3(p.x,p.y+40,p.z),Vector3.down),out var h,80)?h.point.y:p.y; }
 float F2(Vector3 p,float gy){ return Fac(new Vector3(p.x,gy,p.z),gy+1.0f); }
 var NL=(Vector3[])LV.Clone(); int nl=0; float ml=0; for(int i=0;i<LV.Length;i++){ var p=LV[i]; float gy=GY(p); float h=p.y-gy; if(h<0.035f) continue; float f=F2(p,gy); f=Mathf.Lerp(f,1,sst(1.2f,2.2f,h)); if(f>0.999f) continue; float ny=gy+0.03f+(h-0.03f)*f; if(p.y-ny<0.004f) continue; NL[i].y=ny; nl++; ml=Mathf.Max(ml,p.y-ny); }
 sb.AppendLine("lifted rug points lowered "+nl+", biggest drop "+ml.ToString("F2")+" m");
 var RV=rm.vertices.Select(p=>rockT.TransformPoint(p)).ToArray(); var NR=(Vector3[])RV.Clone(); int nr=0; float mr=0; var hr=new List<float>();
 for(int i=0;i<RV.Length;i++){ var p=RV[i]; float gy=GY(p); float h=p.y-gy; hr.Add(h); if(h<-0.07f) continue; float f=F2(p,gy); if(f>0.999f) continue; float ny=gy-0.08f+(h+0.08f)*f; if(p.y-ny<0.004f) continue; NR[i].y=ny; nr++; mr=Mathf.Max(mr,p.y-ny); } hr.Sort();
 sb.AppendLine("rock height over the real ground: median "+hr[hr.Count/2].ToString("F2")+" max "+hr[hr.Count-1].ToString("F2")+"; rock points lowered "+nr+", biggest drop "+mr.ToString("F2")+" m");
 var GV=gm.vertices; var NG=(Vector3[])GV.Clone(); int ng=0,sheet=0; float mg=0,sh=0; for(int i=0;i<GV.Length;i++){ var p=GV[i]; if(!lb.Contains(p)) continue; float gy=GY(p); float h=p.y-gy; if(h<0.02f) continue; sheet++; sh=Mathf.Max(sh,h); float f=F2(p,gy); if(f>0.999f) continue; float ny=gy-0.03f+(h+0.03f)*f; if(p.y-ny<0.004f) continue; NG[i].y=ny; ng++; mg=Mathf.Max(mg,p.y-ny); }
 sb.AppendLine("old raised rug layer inside the ground mesh: "+sheet+" points, tallest "+sh.ToString("F2")+" m; lowered "+ng+", biggest drop "+mg.ToString("F2")+" m");
 if(!DRY){ lm.vertices=NL.Select(p=>liftT.InverseTransformPoint(p)).ToArray(); lm.RecalculateNormals(); lm.RecalculateBounds(); EditorUtility.SetDirty(lm); lc.sharedMesh=null; lc.sharedMesh=lm; rm.vertices=NR.Select(p=>rockT.InverseTransformPoint(p)).ToArray(); rm.RecalculateNormals(); rm.RecalculateBounds(); EditorUtility.SetDirty(rm);
  if(ng>0){ gm.vertices=NG; gm.RecalculateBounds(); EditorUtility.SetDirty(gm); foreach(var c in GameObject.Find("PinkHills Walking Surface").GetComponentsInChildren<MeshCollider>()) if(c.sharedMesh==gm){ c.sharedMesh=null; c.sharedMesh=gm; } }
  AssetDatabase.SaveAssets(); sb.AppendLine("applied"); } }
finally{ Physics.queriesHitBackfaces=bf; foreach(var mc in tmp){ UnityEngine.Object.DestroyImmediate(mc.sharedMesh); UnityEngine.Object.DestroyImmediate(mc.gameObject); } UnityEngine.Object.DestroyImmediate(gco); }
return sb.ToString();
