var foot=System.IO.File.ReadAllLines(@"C:\pinkhill_work\cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fellRows=System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var lantern=new Vector3(-314,205,134);
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building");
// the cords as they stand now: where each meets the fell, and where it goes up to
var cords=new System.Collections.Generic.List<(int g,float s,Vector3 bot,Vector3 top)>();
var origM=new System.Collections.Generic.Dictionary<string,Mesh>(); foreach(var l in System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_cordcut.txt")){ if(l.Trim()=="") continue; var pp=l.Split('\t'); origM[pp[0]]=AssetDatabase.LoadAllAssetsAtPath(pp[1]).OfType<Mesh>().First(x=>x.name==pp[2]); }
foreach(Transform sec in root.transform){ var wr=sec.Find("wood LOD0"); if(!wr) continue; if(!origM.TryGetValue(sec.name+"/wood LOD0",out var mesh)) continue; var v=mesh.vertices; var u1=mesh.uv2; var tri=mesh.triangles;
 var par=new int[v.Length]; for(int i=0;i<par.Length;i++) par[i]=i; int Find(int x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x];} return x; }
 for(int i=0;i<tri.Length;i+=3){ int a=Find(tri[i]),b=Find(tri[i+1]),c=Find(tri[i+2]); par[b]=a; par[Find(c)]=a; }
 var used=new bool[v.Length]; foreach(var ix in tri) used[ix]=true;
 var comps=new System.Collections.Generic.Dictionary<int,System.Collections.Generic.List<int>>(); for(int i=0;i<v.Length;i++){ if(!used[i]) continue; int r=Find(i); if(!comps.TryGetValue(r,out var li)) comps[r]=li=new System.Collections.Generic.List<int>(); li.Add(i); }
 foreach(var li in comps.Values){ if(li.Any(i=>Mathf.RoundToInt(u1[i].x)!=7)) continue; var W=li.Select(i=>wr.TransformPoint(v[i])).ToList(); float y0=W.Min(p=>p.y), y1=W.Max(p=>p.y); if(y1-y0<1) continue;
  var bot=W.Where(p=>p.y<y0+0.05f).Aggregate(Vector3.zero,(a,b)=>a+b)/W.Count(p=>p.y<y0+0.05f); var top=W.Where(p=>p.y>y1-0.05f).Aggregate(Vector3.zero,(a,b)=>a+b)/W.Count(p=>p.y>y1-0.05f);
  for(int g=0;g<5;g++){ var q=foot[g]; var d=new Vector2(bot.x-q[0],bot.z-q[1]); float s=d.x*q[2]+d.y*q[3], w=d.x*q[7]+d.y*q[8]; if(Mathf.Abs(w)>5) continue; var near=fellRows.Where(r=>(int)r[0]==g&&r[2]>-900&&Mathf.Abs(r[1]-s)<0.15f).ToArray(); if(near.Length==0) continue; var dir=(top-bot).normalized; if(dir.y<0.3f||top.y<near[0][2]+0.4f) break; var X=bot+dir*((near[0][2]-bot.y)/dir.y); cords.Add((g,s,X,top)); break; } } }
// the warp: one sheet per run of rug, from the fell up along the cords
var V=new System.Collections.Generic.List<Vector3>(); var UV=new System.Collections.Generic.List<Vector2>(); var UV1=new System.Collections.Generic.List<Vector2>(); var T=new System.Collections.Generic.List<int>(); const int NR=8; int strips=0;
var origin=new Vector3(-121,0,323);
for(int g=0;g<5;g++){ var q=foot[g]; var m=new Vector3(q[0],0,q[1]); var t=new Vector3(q[2],0,q[3]); var nn=new Vector3(q[7],0,q[8]); var rows=fellRows.Where(r=>(int)r[0]==g).ToArray(); var gc=cords.Where(c=>c.g==g).ToList(); if(gc.Count==0) continue;
 int i0=0; while(i0<rows.Length){ while(i0<rows.Length&&rows[i0][2]<-900) i0++; int i1=i0; while(i1<rows.Length&&rows[i1][2]>-900) i1++; if(i1-i0>=2){ int b0=V.Count; float u=0; Vector3 prevB=Vector3.zero;
   for(int ri=i0;ri<i1;ri++){ var r=rows[ri]; var B=m+t*r[1]+nn*r[3]+Vector3.up*r[2]; if(ri>i0) u+=Vector3.Distance(B,prevB); prevB=B;
    // where the warp goes: the average lean of the cords about here
    Vector3 acc=Vector3.zero; float wsum=0, dsum=0; foreach(var c in gc){ float d=Mathf.Abs(c.s-r[1]); float wt=Mathf.Exp(-d*d/0.5f); acc+=(c.top-c.bot)*wt; dsum+=Vector3.Dot(c.bot-B,nn)*wt; wsum+=wt; } if(wsum<1e-5f){ acc=Vector3.up*8; dsum=0; wsum=1; } var up=acc/wsum; float delta=dsum/wsum;
    for(int k=0;k<NR;k++){ float f=k/(float)(NR-1); var p=B+up*f+nn*delta*Mathf.SmoothStep(0,1,Mathf.Clamp01(f/0.3f)); V.Add(p-origin); UV.Add(new Vector2(u,up.magnitude*f)); var d2=lantern-(p+Vector3.up*0.1f); UV1.Add(new Vector2(Physics.Raycast(p+d2.normalized*0.3f,d2.normalized,d2.magnitude-5)?0:1,f)); } }
   int NC=i1-i0; for(int ci=0;ci<NC-1;ci++) for(int k=0;k<NR-1;k++){ int a=b0+ci*NR+k, b=a+NR; T.Add(a);T.Add(a+1);T.Add(b+1); T.Add(a);T.Add(b+1);T.Add(b); } strips++; }
  i0=i1; } }
string path="Assets/PinkHillZone/Buildings/Models/LoomTreeWarp.asset"; var mesh2=AssetDatabase.LoadAssetAtPath<Mesh>(path); if(!mesh2){ mesh2=new Mesh(); mesh2.name="LoomTreeWarp"; AssetDatabase.CreateAsset(mesh2,path); }
mesh2.Clear(); mesh2.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32; mesh2.SetVertices(V); mesh2.SetUVs(0,UV); mesh2.SetUVs(1,UV1); mesh2.SetTriangles(T,0); mesh2.RecalculateNormals(); mesh2.RecalculateBounds(); EditorUtility.SetDirty(mesh2);
string mp="Assets/PinkHillZone/Rug/LoomWarp.mat"; var mat=AssetDatabase.LoadAssetAtPath<Material>(mp); if(!mat){ mat=new Material(Shader.Find("PinkHillZone/WarpThreads")); AssetDatabase.CreateAsset(mat,mp); }
mat.SetTexture("_Threads",AssetDatabase.LoadAssetAtPath<Texture>("Assets/PinkHillZone/Rug/Rug_BackingThreads.png")); EditorUtility.SetDirty(mat); AssetDatabase.SaveAssets();
var tree=GameObject.Find("Island Buildings/Giant Loom Banyan").transform; var go=tree.Find("Warp threads")?.gameObject; if(!go){ go=new GameObject("Warp threads"); go.transform.SetParent(tree,false); go.transform.position=origin; go.transform.rotation=Quaternion.identity; go.transform.localScale=Vector3.one; go.AddComponent<MeshFilter>(); go.AddComponent<MeshRenderer>(); }
go.GetComponent<MeshFilter>().sharedMesh=mesh2; var mr=go.GetComponent<MeshRenderer>(); mr.sharedMaterial=mat; mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off; mr.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off; mr.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(go.scene);
var msgs=ShaderUtil.GetShaderMessages(mat.shader); return "cords "+cords.Count+" strips "+strips+" verts "+V.Count+" shaderMsgs "+msgs.Length+" "+string.Join("; ",msgs.Select(x=>x.message));