var lift=GameObject.Find("Lifted rug under the cloths"); var lm=lift.GetComponent<MeshFilter>().sharedMesh; var lv=lm.vertices;
var lw=lv.Select(p=>lift.transform.TransformPoint(p)).ToArray();
var grid=new Dictionary<long,List<int>>(); long Key(int x,int z)=>((long)x<<32)^(uint)z;
for(int i=0;i<lw.Length;i++){var k=Key(Mathf.FloorToInt(lw[i].x),Mathf.FloorToInt(lw[i].z)); if(!grid.TryGetValue(k,out var l)) grid[k]=l=new List<int>(); l.Add(i);}
var mat=AssetDatabase.LoadAssetAtPath<Material>("Assets/PinkHillZone/Rug/RugLift.mat");
var tex=new Texture2D(2,2); tex.LoadImage(System.IO.File.ReadAllBytes(AssetDatabase.GetAssetPath(mat.GetTexture("_ColourMap"))));
Color tint=mat.GetColor("_Color")*mat.GetFloat("_Gain")*new Color(0.72f,0.6f,0.8f,1);
int Near(Vector3 p,out float d){int best=-1; d=1e9f; int cx=Mathf.FloorToInt(p.x),cz=Mathf.FloorToInt(p.z); for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++) if(grid.TryGetValue(Key(cx+dx,cz+dz),out var l)) foreach(var i in l){float e=(lw[i]-p).sqrMagnitude; if(e<d){d=e;best=i;}} d=Mathf.Sqrt(d); return best;}
var meshes=AssetDatabase.LoadAllAssetsAtPath("Assets/PinkHillZone/Buildings/Models/LoomTreeCordCut.asset").OfType<Mesh>().ToList();
var users=new Dictionary<Mesh,Transform>(); foreach(var mf in UnityEngine.Object.FindObjectsOfType<MeshFilter>()) if(mf.sharedMesh && meshes.Contains(mf.sharedMesh)) users[mf.sharedMesh]=mf.transform;
int recol=0; var rng=new System.Random(7);
foreach(var m in meshes){ if(!users.TryGetValue(m,out var tr)) continue;
 var v=m.vertices; var u1=new List<Vector2>(); m.GetUVs(1,u1); var col=m.colors; if(col==null||col.Length!=v.Length) continue;
 var tri=m.triangles; var par=Enumerable.Range(0,v.Length).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
 for(int t=0;t<tri.Length;t+=3){ if(Mathf.RoundToInt(u1[tri[t]].x)!=7) continue; par[F(tri[t])]=F(tri[t+1]); par[F(tri[t+1])]=F(tri[t+2]);}
 var comps=new Dictionary<int,List<int>>(); var used=new HashSet<int>(); for(int t=0;t<tri.Length;t++) if(Mathf.RoundToInt(u1[tri[t]].x)==7) used.Add(tri[t]);
 foreach(var i in used){var r=F(i); if(!comps.TryGetValue(r,out var l)) comps[r]=l=new List<int>(); l.Add(i);}
 foreach(var c in comps.Values){ int lo=c.OrderBy(i=>tr.TransformPoint(v[i]).y).First(); var bp=tr.TransformPoint(v[lo]); int n=Near(bp,out float d); if(n<0||d>0.6f) continue;
  var g=tex.GetPixelBilinear(0.5f-lw[n].x/1200f,0.5f-lw[n].z/1200f)*tint; float j=1f+((float)rng.NextDouble()-0.5f)*0.12f;
  var cc=new Color(Mathf.Clamp01(g.r*j),Mathf.Clamp01(g.g*j),Mathf.Clamp01(g.b*j),1); foreach(var i in c) col[i]=new Color(cc.r,cc.g,cc.b,col[i].a); recol++;}
 m.colors=col; EditorUtility.SetDirty(m);}
AssetDatabase.SaveAssets(); return "recol "+recol;
