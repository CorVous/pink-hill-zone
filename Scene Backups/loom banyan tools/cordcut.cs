var foot=System.IO.File.ReadAllLines(@"C:\pinkhill_work\cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fellRows=System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fs=new System.Collections.Generic.List<Vector3>[5]; for(int g=0;g<5;g++) fs[g]=new System.Collections.Generic.List<Vector3>(); foreach(var r in fellRows) if(r[2]>-900) fs[(int)r[0]].Add(new Vector3(r[1],r[2],r[3]));
int GroupOf(Vector3 w,out float s,out float ww){ s=0; ww=0; for(int g=0;g<5;g++){ var q=foot[g]; var d=new Vector2(w.x-q[0],w.z-q[1]); s=d.x*q[2]+d.y*q[3]; ww=d.x*q[7]+d.y*q[8]; if(s>q[4]+3.4f-2.5f&&s<q[5]-3.4f+2.5f&&Mathf.Abs(ww)<5f) return g; } return -1; }
float SW(int g,Vector3 w,out float ww){ var q=foot[g]; var d=new Vector2(w.x-q[0],w.z-q[1]); ww=d.x*q[7]+d.y*q[8]; return d.x*q[2]+d.y*q[3]; }
Vector2 Fell(int g,float s){ var L=fs[g]; if(s<=L[0].x) return new Vector2(L[0].y,L[0].z); if(s>=L[L.Count-1].x) return new Vector2(L[L.Count-1].y,L[L.Count-1].z); int i=1; while(L[i].x<s) i++; float f=Mathf.InverseLerp(L[i-1].x,L[i].x,s); return new Vector2(Mathf.Lerp(L[i-1].y,L[i].y,f),Mathf.Lerp(L[i-1].z,L[i].z,f)); }
// a warp thread only where there is cloth on it (fell rows are 0.25 m apart; a gap means no rug there)
bool OnRug(int g,float s){ var L=fs[g]; for(int i=0;i<L.Count;i++) if(Mathf.Abs(L[i].x-s)<0.2f) return true; return false; }
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building"); string path="Assets/PinkHillZone/Buildings/Models/LoomTreeCordCut.asset";
foreach(var l in System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_cordcut.txt")){ if(l.Trim()=="") continue; var p=l.Split('\t'); root.transform.Find(p[0]).GetComponent<MeshFilter>().sharedMesh=AssetDatabase.LoadAllAssetsAtPath(p[1]).OfType<Mesh>().First(x=>x.name==p[2]); }
foreach(var o in AssetDatabase.LoadAllAssetsAtPath(path)) if(o is Mesh && !AssetDatabase.IsMainAsset(o)) AssetDatabase.RemoveObjectFromAsset(o);
var rec=new System.Text.StringBuilder(); int clipped=0, dropped=0, offRug=0, extended=0, files=0; float maxSnap=0;
foreach(Transform sec in root.transform) foreach(var lod in new[]{"wood LOD0","wood LOD1","wood LOD2"}){ var tr=sec.Find(lod); if(!tr) continue; var mf=tr.GetComponent<MeshFilter>(); var src=mf.sharedMesh; var v=src.vertices; var u1=src.uv2; var tri=src.triangles;
 var par=new int[v.Length]; for(int i=0;i<par.Length;i++) par[i]=i; int Find(int x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x];} return x; }
 for(int i=0;i<tri.Length;i+=3){ int a=Find(tri[i]),b=Find(tri[i+1]),c=Find(tri[i+2]); par[b]=a; par[Find(c)]=a; }
 var comps=new System.Collections.Generic.Dictionary<int,System.Collections.Generic.List<int>>(); for(int i=0;i<v.Length;i++){ int r=Find(i); if(!comps.TryGetValue(r,out var li)) comps[r]=li=new System.Collections.Generic.List<int>(); li.Add(i); }
 var W=new Vector3[v.Length]; for(int i=0;i<v.Length;i++) W[i]=tr.TransformPoint(v[i]);
 var nv=(Vector3[])v.Clone(); var drop=new bool[v.Length]; int changed=0;
 foreach(var li in comps.Values){ if(li.Any(i=>Mathf.RoundToInt(u1[i].x)!=7)) continue; float ymin=li.Min(i=>W[i].y), ymax=li.Max(i=>W[i].y); if(ymax-ymin<1) continue;
  var low=li.OrderBy(i=>W[i].y).First(); int g=GroupOf(W[low],out float sLow,out _); if(g<0||fs[g].Count==0) continue; if(W[low].y>42) continue;
  var rings=new System.Collections.Generic.List<System.Collections.Generic.List<int>>(); foreach(var i in li){ var rg=rings.FirstOrDefault(r=>(W[r[0]]-W[i]).magnitude<0.15f); if(rg==null) rings.Add(new System.Collections.Generic.List<int>{i}); else rg.Add(i); }
  rings=rings.OrderBy(r=>r.Average(i=>W[i].y)).ToList(); if(rings.Count<2) continue;
  Vector3 Cen(System.Collections.Generic.List<int> r){ var c=Vector3.zero; foreach(var i in r) c+=W[i]; return c/r.Count; }
  var cens=rings.Select(Cen).ToList();
  void Drop(){ foreach(var i in li) drop[i]=true; changed++; }
  int k=-1; float f=0; for(int j=0;j+1<cens.Count;j++){ float da=cens[j].y-Fell(g,SW(g,cens[j],out _)).x, db=cens[j+1].y-Fell(g,SW(g,cens[j+1],out _)).x; if(da<0&&db>=0){ k=j; f=da/(da-db); break; } }
  if(k<0){
   float d0=cens[0].y-Fell(g,SW(g,cens[0],out _)).x;
   if(d0>0){ var dir=(cens[0]-cens[1]).normalized; if(dir.y>-0.3f) continue; var cc=cens[0]+dir*(d0/(-dir.y)); for(int it=0;it<3;it++){ float dd=cc.y-Fell(g,SW(g,cc,out _)).x; cc+=dir*(dd/(-dir.y)); }
    float sc=SW(g,cc,out float wc); if(!OnRug(g,sc)){ Drop(); offRug++; continue; } var fl=Fell(g,sc); var q=foot[g]; if(Mathf.Abs(fl.y-wc)>2f) continue; var snap=new Vector3(q[7],0,q[8])*(fl.y-wc); maxSnap=Mathf.Max(maxSnap,Mathf.Abs(fl.y-wc));
    foreach(var i in rings[0]) nv[i]=tr.InverseTransformPoint(W[i]+(cc-cens[0])+snap); extended++; changed++; continue; }
   if(cens[cens.Count-1].y<Fell(g,SW(g,cens[cens.Count-1],out _)).x){ Drop(); dropped++; } continue; }
  { var cc=Vector3.Lerp(cens[k],cens[k+1],f); float sc=SW(g,cc,out float wc); if(!OnRug(g,sc)){ Drop(); offRug++; continue; } var fl=Fell(g,sc); var q=foot[g]; var snap=new Vector3(q[7],0,q[8])*(fl.y-wc); maxSnap=Mathf.Max(maxSnap,Mathf.Abs(fl.y-wc));
   var a=rings[k]; var bR=rings[k+1]; var ca=cens[k]; var cb=cens[k+1];
   foreach(var i in a){ var off=W[i]-ca; int pj=bR.OrderBy(j=>((W[j]-cb)-off).sqrMagnitude).First(); nv[i]=tr.InverseTransformPoint(Vector3.Lerp(W[i],W[pj],f)+snap); }
   for(int j=0;j<k;j++) foreach(var i in rings[j]){ var off=W[i]-cens[j]; int pj=a.OrderBy(x=>((W[x]-ca)-off).sqrMagnitude).First(); nv[i]=nv[pj]; }
   clipped++; changed++; } }
 if(changed==0) continue;
 var dst=UnityEngine.Object.Instantiate(src); dst.name=src.name+"_cordcut"; dst.vertices=nv;
 for(int sm=0;sm<src.subMeshCount;sm++){ var t2=src.GetTriangles(sm); var nt=new System.Collections.Generic.List<int>(); for(int i=0;i<t2.Length;i+=3){ if(drop[t2[i]]) continue; nt.Add(t2[i]);nt.Add(t2[i+1]);nt.Add(t2[i+2]); } dst.SetTriangles(nt,sm); }
 dst.RecalculateBounds(); AssetDatabase.AddObjectToAsset(dst,path); rec.AppendLine(sec.name+"/"+lod+"\t"+AssetDatabase.GetAssetPath(src)+"\t"+src.name); mf.sharedMesh=dst; files++; }
AssetDatabase.SaveAssets(); System.IO.File.WriteAllText(@"C:\pinkhill_work\loomtree_cordcut.txt",rec.ToString());
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(root.scene); return "clipped "+clipped+" extended "+extended+" dropped "+dropped+" offRug "+offRug+" meshes "+files+" maxSnap "+maxSnap;