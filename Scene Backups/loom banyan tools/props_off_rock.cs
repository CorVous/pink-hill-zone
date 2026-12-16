var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var foot=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var banyan=GameObject.Find("Island Buildings/Giant Loom Banyan"); var root=banyan.transform.Find("Building");
var gmr=GameObject.Find("PinkHills/PinkHills_A2").GetComponent<MeshRenderer>(); var gm=gmr.GetComponent<MeshFilter>().sharedMesh;
var gco=new GameObject("tmpground"); gco.hideFlags=HideFlags.HideAndDontSave; gco.transform.SetPositionAndRotation(gmr.transform.position,gmr.transform.rotation); gco.transform.localScale=gmr.transform.lossyScale; var gmc=gco.AddComponent<MeshCollider>(); gmc.sharedMesh=gm; var gtri=gm.triangles; var gtr=new List<Vector3>(); gm.GetUVs(2,gtr);
var rock=banyan.transform.Find("Rock under the cloths"); var rcg=new GameObject("tmprock"); rcg.hideFlags=HideFlags.HideAndDontSave; rcg.transform.SetPositionAndRotation(rock.position,rock.rotation); var rmc=rcg.AddComponent<MeshCollider>(); rmc.sharedMesh=rock.GetComponent<MeshFilter>().sharedMesh;
var lift=banyan.transform.Find("Lifted rug under the cloths").GetComponent<MeshCollider>();
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true; Physics.SyncTransforms();
bool G(float x,float z,out Vector3 p,out Vector3 n,out float wear){ p=n=Vector3.zero; wear=0; if(!gmc.Raycast(new Ray(new Vector3(x,300,z),Vector3.down),out var h,600)) return false; p=h.point; n=h.normal; if(n.y<0) n=-n; int ti=h.triangleIndex*3; var b=h.barycentricCoordinate; wear=(gtr[gtri[ti]]*b.x+gtr[gtri[ti+1]]*b.y+gtr[gtri[ti+2]]*b.z).y; return true; }
List<List<int>> Comps(Mesh m){ var tri=m.triangles; int n=m.vertexCount; var par=Enumerable.Range(0,n).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;} for(int x=0;x<tri.Length;x+=3){ par[F(tri[x])]=F(tri[x+1]); par[F(tri[x+1])]=F(tri[x+2]); } var d=new Dictionary<int,List<int>>(); foreach(var i in new HashSet<int>(tri)){ var r=F(i); if(!d.TryGetValue(r,out var l)) d[r]=l=new List<int>(); l.Add(i);} return d.Values.ToList(); }
var jobs=new (int sec,int g,Vector2 seed)[]{(2,0,new Vector2(-100.3f,318.5f)),(12,1,new Vector2(-113.2f,348.5f)),(26,2,new Vector2(-105.8f,301.7f)),(41,3,new Vector2(-140.8f,306.4f)),(47,4,new Vector2(-148.4f,339.3f))};
try{ foreach(var job in jobs){ var sec=root.Find("Section "+job.sec); var q=foot[job.g]; var m0=new Vector3(q[0],0,q[1]); var t=new Vector3(q[2],0,q[3]); var nn=new Vector3(q[7],0,q[8]);
  // the cluster: everything small standing on the ground near the basket
  var sel=new List<(Transform ch,Mesh m,List<int> idx)>(); var bb=new Bounds(); bool first=true;
  foreach(Transform ch in sec){ var mf=ch.GetComponent<MeshFilter>(); if(!mf||!mf.sharedMesh) continue; var m=mf.sharedMesh; if(!AssetDatabase.GetAssetPath(m).Contains("LoomTree")) { continue; } var v=m.vertices; var idx=new List<int>(); foreach(var cc in Comps(m)){ var W=cc.Select(i=>ch.TransformPoint(v[i])).ToList(); var b=new Bounds(W[0],Vector3.zero); foreach(var p in W) b.Encapsulate(p); if(b.size.magnitude>3||new Vector2(b.center.x-job.seed.x,b.center.z-job.seed.y).magnitude>4.5f) continue; if(!G(b.center.x,b.center.z,out var gp,out _,out _)) continue; if(b.min.y-gp.y>1.5f||b.min.y-gp.y<-0.8f) continue; idx.AddRange(cc); if(ch.name.EndsWith("LOD0")){ if(first){bb=b;first=false;} else bb.Encapsulate(b); } } if(idx.Count>0) sel.Add((ch,m,idx)); }
  var c0=bb.center; float R=Mathf.Max(bb.extents.x,bb.extents.z)+0.25f; G(c0.x,c0.z,out var g0,out var n0,out _); float s0=Vector3.Dot(c0-m0,t), w0=Vector3.Dot(c0-m0,nn);
  // nearest free spot
  float best=1e9f; Vector3 gB=Vector3.zero,nB=Vector3.up; float sB=0,wB=0;
  for(float s=q[4]+1;s<=q[5]-1;s+=0.5f) for(float w=-8;w<=8;w+=0.5f){ var c=m0+t*s+nn*w; float dist=new Vector2(s-s0,w-w0).magnitude; if(dist>=best) continue; if(!G(c.x,c.z,out var gp,out var gn,out _)) continue; if(gn.y<0.9f) continue; bool ok=true;
    for(int k=0;k<9&&ok;k++){ var o=k==0?Vector3.zero:new Vector3(Mathf.Cos(k*Mathf.PI/4),0,Mathf.Sin(k*Mathf.PI/4))*R*(1.0f); var p=c+o; if(!G(p.x,p.z,out var gq,out _,out var wear)){ok=false;break;} if(wear>0.08f) ok=false; if(rmc.Raycast(new Ray(gq+Vector3.up*1.5f,Vector3.down),out _,3f)) ok=false; if(lift.Raycast(new Ray(gq+Vector3.up*0.05f,Vector3.up),out _,6f)) ok=false; if(Mathf.Abs(gq.y-(gp.y+Vector3.Dot(gq-gp,Vector3.ProjectOnPlane(Vector3.up,gn))))>0.6f) ok=false; }
    if(!ok) continue; var hits=Physics.OverlapSphere(gp+Vector3.up*(R+0.35f),R); foreach(var hc in hits){ if(hc.transform.IsChildOf(GameObject.Find("PinkHills Walking Surface").transform)) continue; ok=false; break; } if(!ok) continue; best=dist; gB=gp; nB=gn; sB=s; wB=w; }
  if(best>1e8f){ sb.AppendLine("Section "+job.sec+": no free spot found, left alone"); continue; }
  var Rq=Quaternion.FromToRotation(n0,nB); int moved=0;
  foreach(var e in sel){ var v=e.m.vertices; var N=new List<Vector3>(); e.m.GetNormals(N); foreach(var i in e.idx.Distinct()){ var W=e.ch.TransformPoint(v[i]); v[i]=e.ch.InverseTransformPoint(gB+Rq*(W-g0)); if(N.Count>0) N[i]=e.ch.InverseTransformDirection(Rq*e.ch.TransformDirection(N[i])); moved++; } e.m.vertices=v; if(N.Count>0) e.m.SetNormals(N); e.m.RecalculateBounds(); EditorUtility.SetDirty(e.m); }
  sb.AppendLine("Section "+job.sec+": props "+bb.size.x.ToString("F1")+" x "+bb.size.z.ToString("F1")+" m, moved "+best.ToString("F1")+" m from s "+s0.ToString("F1")+" w "+w0.ToString("F1")+" to s "+sB.ToString("F1")+" w "+wB.ToString("F1")+" ("+moved+" verts in "+sel.Count+" meshes) new centre "+gB.ToString("F1")); }
 AssetDatabase.SaveAssets(); }
finally{ Physics.queriesHitBackfaces=bf; UnityEngine.Object.DestroyImmediate(gco); UnityEngine.Object.DestroyImmediate(rcg); }
return sb.ToString();
