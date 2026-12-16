// Pile yarn: each cord hangs on the warp line, then peels off the front a little above the fell and tucks into the pile lower down,
// so warp and yarn part like a Y. Rebuilt from the original wood meshes every run.
var foot=System.IO.File.ReadAllLines(@"C:\pinkhill_work\cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fellRows=System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fs=new List<Vector3>[5]; for(int g=0;g<5;g++) fs[g]=new List<Vector3>(); foreach(var r in fellRows) if(r[2]>-900) fs[(int)r[0]].Add(new Vector3(r[1],r[2],r[3]));
int GroupOf(Vector3 w){ for(int g=0;g<5;g++){ var q=foot[g]; var d=new Vector2(w.x-q[0],w.z-q[1]); float s=d.x*q[2]+d.y*q[3], ww=d.x*q[7]+d.y*q[8]; if(s>q[4]+3.4f-2.5f&&s<q[5]-3.4f+2.5f&&Mathf.Abs(ww)<5f) return g; } return -1; }
float SW(int g,Vector3 w){ var q=foot[g]; var d=new Vector2(w.x-q[0],w.z-q[1]); return d.x*q[2]+d.y*q[3]; }
Vector2 Fell(int g,float s){ var L=fs[g]; if(s<=L[0].x) return new Vector2(L[0].y,L[0].z); if(s>=L[L.Count-1].x) return new Vector2(L[L.Count-1].y,L[L.Count-1].z); int i=1; while(L[i].x<s) i++; float f=Mathf.InverseLerp(L[i-1].x,L[i].x,s); return new Vector2(Mathf.Lerp(L[i-1].y,L[i].y,f),Mathf.Lerp(L[i-1].z,L[i].z,f)); }
bool OnRug(int g,float s){ foreach(var p in fs[g]) if(Mathf.Abs(p.x-s)<0.2f) return true; return false; }
float Hash(float x){ return Mathf.Abs((Mathf.Sin(x*12.9898f)*43758.5453f)%1f); }
var liftCol=GameObject.Find("Island Buildings/Giant Loom Banyan/Lifted rug under the cloths").GetComponent<MeshCollider>();
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building"); string path="Assets/PinkHillZone/Buildings/Models/LoomTreeCordCut.asset";
foreach(var l in System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_cordcut.txt")){ if(l.Trim()=="") continue; var p=l.Split('\t'); root.transform.Find(p[0]).GetComponent<MeshFilter>().sharedMesh=AssetDatabase.LoadAllAssetsAtPath(p[1]).OfType<Mesh>().First(x=>x.name==p[2]); }
foreach(var o in AssetDatabase.LoadAllAssetsAtPath(path)) if(o is Mesh && !AssetDatabase.IsMainAsset(o)) AssetDatabase.RemoveObjectFromAsset(o);
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true;
var rec=new System.Text.StringBuilder(); int tails=0, dropped=0, offRug=0, multi=0, noHit=0, files=0, steep=0, noGroup=0;
foreach(Transform sec in root.transform) foreach(var lod in new[]{"wood LOD0","wood LOD1","wood LOD2"}){ var tr=sec.Find(lod); if(!tr) continue; var mf=tr.GetComponent<MeshFilter>(); var src=mf.sharedMesh;
 int NT=lod=="wood LOD0"?8:lod=="wood LOD1"?4:3;
 var v=src.vertices.ToList(); var nrm=src.normals.ToList(); var tan=src.tangents.ToList(); var col=src.colors.ToList(); var uv=src.uv.ToList(); var u1=src.uv2.ToList(); var tri=src.triangles; int n0=v.Count;
 bool hasN=nrm.Count==n0, hasT=tan.Count==n0, hasC=col.Count==n0;
 var par=new int[n0]; for(int i=0;i<n0;i++) par[i]=i; int Find(int x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x];} return x; }
 for(int i=0;i<tri.Length;i+=3){ int a=Find(tri[i]),b=Find(tri[i+1]),c=Find(tri[i+2]); par[b]=a; par[Find(c)]=a; }
 var used=new HashSet<int>(tri); var comps=new Dictionary<int,List<int>>(); foreach(var i in used){ int r=Find(i); if(!comps.TryGetValue(r,out var li)) comps[r]=li=new List<int>(); li.Add(i); }
 var W=new Vector3[n0]; for(int i=0;i<n0;i++) W[i]=tr.TransformPoint(v[i]);
 var drop=new bool[n0]; var newTri=new List<int>(); int changed=0;
 foreach(var li in comps.Values){ if(li.Any(i=>Mathf.RoundToInt(u1[i].x)!=7)) continue; float ymin=li.Min(i=>W[i].y), ymax=li.Max(i=>W[i].y); if(ymax-ymin<1) continue;
  var low=li.OrderBy(i=>W[i].y).First(); int g=GroupOf(W[low]); if(g<0||fs[g].Count==0||W[low].y>42){ if(W[low].y<42) noGroup++; continue; }
  var rings=new List<List<int>>(); foreach(var i in li){ var rg=rings.FirstOrDefault(r=>(W[r[0]]-W[i]).magnitude<0.15f); if(rg==null) rings.Add(new List<int>{i}); else rg.Add(i); }
  rings=rings.OrderBy(r=>r.Average(i=>W[i].y)).ToList(); if(rings.Count<2) continue; if(rings.Count>2) multi++;
  Vector3 Cen(List<int> r){ var c=Vector3.zero; foreach(var i in r) c+=W[i]; return c/r.Count; }
  var cens=rings.Select(Cen).ToList();
  // the segment that crosses the fell (or the lowest one, when the cord stops above it)
  int js=0; for(int j=0;j+1<cens.Count;j++){ if(cens[j+1].y>=Fell(g,SW(g,cens[j+1])).x){ js=j; break; } js=j; }
  if(js>0){ for(int r=0;r<js;r++){ } }
  var c0=cens[js]; var c1=cens[js+1]; var d=(c0-c1).normalized; if(d.y>-0.3f){ steep++; continue; }
  var X=c1; for(int it=0;it<6;it++){ float dd=X.y-Fell(g,SW(g,X)).x; X+=d*(dd/(-d.y)); }
  float sX=SW(g,X); if(!OnRug(g,sX)){ foreach(var i in li) drop[i]=true; changed++; offRug++; continue; }
  if(cens[cens.Count-1].y<X.y+0.4f){ foreach(var i in li) drop[i]=true; changed++; dropped++; continue; }
  var fl=Fell(g,sX); float h=Hash(Mathf.Round(sX*20)+g*71.3f), h2=Hash(Mathf.Round(sX*20)*1.7f+g*13.1f+5);
  float hSplit=1.0f+0.8f*h, dropD=0.45f+0.5f*h2;
  float tP=Mathf.Min((X.y+hSplit-c0.y)/d.y*-1f, 0); // distance along d from c0 (negative = above c0)
  var P=c0+d*((c0.y-(X.y+hSplit))/(-d.y)); if(P.y>c1.y-0.3f) P=c1+d*0.3f;
  // collapse any middle rings that fall below P onto the base ring later; base ring is rings[0]
  var q=foot[g]; var nn3=new Vector3(q[7],0,q[8]); var tt3=new Vector3(q[2],0,q[3]);
  float rad=rings[js].Average(i=>(W[i]-c0).magnitude);
  var probe=new Vector3(q[0],0,q[1])+tt3*sX+nn3*(fl.y+3f); probe.y=fl.x-dropD;
  Vector3 Q, nf;
  if(liftCol.Raycast(new Ray(probe,-nn3),out var hit,8f)){ nf=hit.normal; if(Vector3.Dot(nf,nn3)<0) nf=-nf; Q=hit.point+nf*rad*0.5f; }
  else { noHit++; Q=probe-nn3*3f+nn3*rad; nf=nn3; }
  float len=(Q-P).magnitude; var B1=P+d*(0.45f*len); var B2=Q+nf*(0.3f+0.25f*h)+Vector3.up*(0.35f*len);
  Vector3 Bz(float t){ float u=1-t; return u*u*u*P+3*u*u*t*B1+3*u*t*t*B2+t*t*t*Q; }
  Vector3 Bd(float t){ float u=1-t; return (3*u*u*(B1-P)+6*u*t*(B2-B1)+3*t*t*(Q-B2)).normalized; }
  var bR=rings[js].OrderBy(i=>uv[i].x).ToList(); bool seam=bR.Count>1&&(W[bR[0]]-W[bR[bR.Count-1]]).sqrMagnitude<1e-6f; int nR=bR.Count;
  var c1v=rings[js+1].Average(i=>uv[i].y); var c0v=rings[js].Average(i=>uv[i].y); float k=(c1v-c0v)/Mathf.Max((c1-c0).magnitude,1e-4f);
  float vP=c0v+k*Vector3.Dot(P-c0,(c1-c0).normalized);
  var offs=bR.Select(i=>W[i]-c0).ToList();
  // the base ring moves to P
  foreach(var j in Enumerable.Range(0,nR)){ int i=bR[j]; v[i]=tr.InverseTransformPoint(P+offs[j]); uv[i]=new Vector2(uv[i].x,vP); }
  // rings below the crossing segment fold into the base ring (their triangles go degenerate)
  for(int r=0;r<js;r++) foreach(var i in rings[r]){ var o2=W[i]-cens[r]; int pj=bR.OrderBy(x=>((W[x]-c0)-o2).sqrMagnitude).First(); v[i]=v[pj]; uv[i]=uv[pj]; }
  var prev=bR; float arc=0; Vector3 lastC=P;
  for(int j=1;j<=NT;j++){ float t=j/(float)NT; var C=Bz(t); var T=Bd(t); arc+=(C-lastC).magnitude; lastC=C; var rot=Quaternion.FromToRotation(d,T); float sc=j==NT?0.8f:1f;
   var cur=new List<int>();
   for(int a=0;a<nR;a++){ int si=bR[a]; int ni=v.Count; var o=rot*offs[a]*sc; v.Add(tr.InverseTransformPoint(C+o)); uv.Add(new Vector2(uv[si].x,vP-k*arc)); u1.Add(u1[si]);
    if(hasN) nrm.Add(tr.InverseTransformDirection(rot*tr.TransformDirection(nrm[si])).normalized); if(hasT){ var tx=tr.InverseTransformDirection(rot*tr.TransformDirection(new Vector3(tan[si].x,tan[si].y,tan[si].z))).normalized; tan.Add(new Vector4(tx.x,tx.y,tx.z,tan[si].w)); } if(hasC) col.Add(col[si]); cur.Add(ni); }
   int segs=seam?nR-1:nR;
   // winding: the first quad's normal should point away from the axis
   var pa=W.Length>0?(Vector3)tr.TransformPoint(v[prev[0]]):Vector3.zero; var pb=tr.TransformPoint(v[prev[1%nR]]); var pc=tr.TransformPoint(v[cur[0]]); var cA=tr.TransformPoint(v[prev[0]]);
   var nTri=Vector3.Cross(pc-pa,pb-pa); var outward=((pa+pb)*0.5f)-(j==1?P:Bz((j-1)/(float)NT)); bool flip=Vector3.Dot(nTri,outward)<0;
   for(int a=0;a<segs;a++){ int b=(a+1)%nR; int A0=prev[a],A1=prev[b],B0=cur[a],B1i=cur[b];
    if(!flip){ newTri.Add(A0);newTri.Add(B0);newTri.Add(A1); newTri.Add(A1);newTri.Add(B0);newTri.Add(B1i); } else { newTri.Add(A0);newTri.Add(A1);newTri.Add(B0); newTri.Add(A1);newTri.Add(B1i);newTri.Add(B0); } }
   prev=cur; }
  tails++; changed++; }
 if(changed==0) continue;
 var dst=UnityEngine.Object.Instantiate(src); dst.name=src.name+"_cordcut"; dst.indexFormat=v.Count>65000?UnityEngine.Rendering.IndexFormat.UInt32:src.indexFormat;
 dst.SetVertices(v); dst.SetUVs(0,uv); dst.SetUVs(1,u1); if(hasN) dst.SetNormals(nrm); if(hasT) dst.SetTangents(tan); if(hasC) dst.SetColors(col);
 for(int sm=0;sm<src.subMeshCount;sm++){ var t2=src.GetTriangles(sm); var nt=new List<int>(); for(int i=0;i<t2.Length;i+=3){ if(drop[t2[i]]) continue; nt.Add(t2[i]);nt.Add(t2[i+1]);nt.Add(t2[i+2]); } if(sm==0) nt.AddRange(newTri); dst.SetTriangles(nt,sm); }
 dst.RecalculateBounds(); AssetDatabase.AddObjectToAsset(dst,path); rec.AppendLine(sec.name+"/"+lod+"\t"+AssetDatabase.GetAssetPath(src)+"\t"+src.name); mf.sharedMesh=dst; files++; }
Physics.queriesHitBackfaces=bf;
AssetDatabase.SaveAssets(); System.IO.File.WriteAllText(@"C:\pinkhill_work\loomtree_cordcut.txt",rec.ToString());
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(root.scene); return "steep "+steep+" noGroup "+noGroup+" tails "+tails+" dropped "+dropped+" offRug "+offRug+" multiRing "+multi+" noHit "+noHit+" meshes "+files;
