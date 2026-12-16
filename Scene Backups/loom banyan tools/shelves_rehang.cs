var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var foot=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fellRows=System.IO.File.ReadAllLines(SP+"loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building");
var lift=GameObject.Find("Island Buildings/Giant Loom Banyan/Lifted rug under the cloths").GetComponent<MeshCollider>();
var shelves=new (int sec,int g,Vector3 p)[]{(3,0,new Vector3(-101.51f,29.8f,317.09f)),(13,1,new Vector3(-111.72f,29.98f,346.26f)),(18,4,new Vector3(-143.58f,36.65f,341.85f)),(27,2,new Vector3(-110.57f,30.54f,301.93f)),(41,3,new Vector3(-139.22f,21.4f,308.20f))};
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true;
List<List<int>> Comps(Mesh m){ var tri=m.triangles; int n=m.vertexCount; var par=Enumerable.Range(0,n).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;} for(int t=0;t<tri.Length;t+=3){ par[F(tri[t])]=F(tri[t+1]); par[F(tri[t+1])]=F(tri[t+2]); } var d=new Dictionary<int,List<int>>(); foreach(var i in new HashSet<int>(tri)){ var r=F(i); if(!d.TryGetValue(r,out var l)) d[r]=l=new List<int>(); l.Add(i);} return d.Values.ToList(); }
try{
foreach(var sh in shelves){ var q=foot[sh.g]; var m0=new Vector3(q[0],0,q[1]); var t=new Vector3(q[2],0,q[3]); var nn=new Vector3(q[7],0,q[8]); var sec=root.transform.Find("Section "+sh.sec);
 // plank extents from wood LOD0
 var w0=sec.Find("wood LOD0"); var wm0=w0.GetComponent<MeshFilter>().sharedMesh; var wv0=wm0.vertices; var u10=new List<Vector4>(); wm0.GetUVs(1,u10);
 float sMin=1e9f,sMax=-1e9f,wMin=1e9f,wMax=-1e9f,yTop=-1e9f,yBot=1e9f; foreach(var cc in Comps(wm0)){ if(Mathf.RoundToInt(u10[cc[0]].x)!=5) continue; var W=cc.Select(i=>w0.TransformPoint(wv0[i])).ToList(); var c=W.Aggregate(Vector3.zero,(a,b)=>a+b)/W.Count; if(new Vector2(c.x-sh.p.x,c.z-sh.p.z).magnitude>0.9f||Mathf.Abs(c.y-sh.p.y)>0.4f) continue; foreach(var p in W){ float s=Vector3.Dot(p-m0,t), w=Vector3.Dot(p-m0,nn); sMin=Mathf.Min(sMin,s);sMax=Mathf.Max(sMax,s);wMin=Mathf.Min(wMin,w);wMax=Mathf.Max(wMax,w);yTop=Mathf.Max(yTop,p.y);yBot=Mathf.Min(yBot,p.y);} }
 float sc=(sMin+sMax)/2, wc=(wMin+wMax)/2, half=(wMax-wMin)/2;
 var near=fellRows.Where(r=>(int)r[0]==sh.g&&r[2]>-900&&r[1]>sMin-0.2f&&r[1]<sMax+0.2f).ToArray(); float fy=near.Min(r=>r[2]); float fw=near.Average(r=>r[3]);
 float ty=fy-0.8f; float tw=fw+half+0.3f; var o=m0+t*sc+nn*(fw+6)+Vector3.up*(ty-0.1f); if(lift.Raycast(new Ray(o,-nn),out var h,8f)) tw=Vector3.Dot(h.point-m0,nn)+half+0.15f;
 var delta=nn*(tw-wc)+Vector3.up*(ty-yTop);
 sb.AppendLine("Section "+sh.sec+" plank s "+sMin.ToString("F2")+".."+sMax.ToString("F2")+" depth "+(half*2).ToString("F2")+" drop "+(yTop-ty).ToString("F2")+" m, sideways "+(tw-wc).ToString("F2")+" -> top y "+ty.ToString("F2"));
 foreach(Transform ch in sec){ var mf=ch.GetComponent<MeshFilter>(); if(!mf||!mf.sharedMesh) continue; var m=mf.sharedMesh; if(!AssetDatabase.GetAssetPath(m).Contains("LoomTree")) continue; var v=m.vertices; var cs=Comps(m); int moved=0; var u1=new List<Vector4>(); m.GetUVs(1,u1);
  foreach(var cc in cs){ var W=cc.Select(i=>ch.TransformPoint(v[i])).ToList(); var b=new Bounds(W[0],Vector3.zero); foreach(var p in W) b.Encapsulate(p); if(b.size.y>0.5f||new Vector2(b.center.x-sh.p.x,b.center.z-sh.p.z).magnitude>0.9f||Mathf.Abs(b.center.y-sh.p.y)>0.5f) continue; for(int k=0;k<cc.Count;k++) v[cc[k]]=ch.InverseTransformPoint(W[k]+delta); moved+=cc.Count; }
  if(moved==0) continue;
  int ropes=0;
  if(ch.name.StartsWith("wood")){ // two hanging ropes copied from the nearest cords
   var cords=new List<(List<int> cc,Vector3 bot,Vector3 top,float y0,float y1)>(); foreach(var cc in cs){ if(Mathf.RoundToInt(u1[cc[0]].x)!=7) continue; var W=cc.Select(i=>ch.TransformPoint(v[i])).ToList(); float y0=W.Min(p=>p.y),y1=W.Max(p=>p.y); if(y1-y0<3) continue; var bt=W.Where(p=>p.y<y0+0.08f).ToList(); var tp=W.Where(p=>p.y>y1-0.08f).ToList(); cords.Add((cc,bt.Aggregate(Vector3.zero,(a,b)=>a+b)/bt.Count,tp.Aggregate(Vector3.zero,(a,b)=>a+b)/tp.Count,y0,y1)); }
   if(cords.Count>0){ var V=new List<Vector3>(v); var N=new List<Vector3>(); m.GetNormals(N); var T=new List<Vector4>(); m.GetTangents(T); var C=new List<Color>(); m.GetColors(C); var U=new List<Vector4>[4]; for(int k=0;k<4;k++){ U[k]=new List<Vector4>(); m.GetUVs(k,U[k]); }
    int nsub=m.subMeshCount; var tris=new List<int>[nsub]; for(int k=0;k<nsub;k++) tris[k]=new List<int>(m.GetTriangles(k));
    foreach(float se in new[]{sMin+0.04f,sMax-0.04f}){ var tb=m0+t*se+nn*(tw)+Vector3.up*(ty-0.02f); var src=cords.OrderBy(c=>Mathf.Abs(Vector3.Dot(c.bot-m0,t)-se)).First(); var set=new HashSet<int>(src.cc); var map=new Dictionary<int,int>();
     foreach(var i in src.cc){ var W=ch.TransformPoint(v[i]); float f=Mathf.InverseLerp(src.y0,src.y1,W.y); var ctr=Vector3.Lerp(src.bot,src.top,f); var newCtr=Vector3.Lerp(tb,src.top+t*0.11f,f); var nw=newCtr+(W-ctr)*0.6f; map[i]=V.Count; V.Add(ch.InverseTransformPoint(nw)); if(N.Count>0) N.Add(N[i]); if(T.Count>0) T.Add(T[i]); if(C.Count>0) C.Add(new Color(0.78f,0.64f,0.42f,C[i].a)); for(int k=0;k<4;k++) if(U[k].Count>0) U[k].Add(U[k][i]); }
     for(int k=0;k<nsub;k++){ var tl=tris[k]; int cnt=tl.Count; for(int x=0;x<cnt;x+=3) if(set.Contains(tl[x])){ tl.Add(map[tl[x]]); tl.Add(map[tl[x+1]]); tl.Add(map[tl[x+2]]); } } ropes++; }
    m.SetVertices(V); if(N.Count>0) m.SetNormals(N); if(T.Count>0) m.SetTangents(T); if(C.Count>0) m.SetColors(C); for(int k=0;k<4;k++) if(U[k].Count>0) m.SetUVs(k,U[k]); for(int k=0;k<nsub;k++) m.SetTriangles(tris[k],k); v=null; } }
  if(v!=null) m.vertices=v; m.RecalculateBounds(); EditorUtility.SetDirty(m); sb.AppendLine("  "+ch.name+" moved "+moved+" verts, ropes "+ropes); } }
AssetDatabase.SaveAssets();
} finally { Physics.queriesHitBackfaces=bf; }
return sb.ToString();
