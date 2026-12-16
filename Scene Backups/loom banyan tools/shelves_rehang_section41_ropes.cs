var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var q=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray()[3];
var m0=new Vector3(q[0],0,q[1]); var t=new Vector3(q[2],0,q[3]); var nn=new Vector3(q[7],0,q[8]);
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building").transform; var sec=root.Find("Section 41");
List<List<int>> Comps(Mesh m){ var tri=m.triangles; int n=m.vertexCount; var par=Enumerable.Range(0,n).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;} for(int x=0;x<tri.Length;x+=3){ par[F(tri[x])]=F(tri[x+1]); par[F(tri[x+1])]=F(tri[x+2]); } var d=new Dictionary<int,List<int>>(); foreach(var i in new HashSet<int>(tri)){ var r=F(i); if(!d.TryGetValue(r,out var l)) d[r]=l=new List<int>(); l.Add(i);} return d.Values.ToList(); }
float sMin=-0.67f,sMax=0.39f,yTop=25.19f;
foreach(var nm in new[]{"wood LOD0","wood LOD1"}){ var ch=sec.Find(nm); var m=ch.GetComponent<MeshFilter>().sharedMesh; var C=new List<Color>(); m.GetColors(C); int nsub=m.subMeshCount;
 var bad=new HashSet<int>(); for(int i=0;i<C.Count;i++) if(Mathf.Abs(C[i].r-0.78f)<0.005f&&Mathf.Abs(C[i].g-0.64f)<0.005f&&Mathf.Abs(C[i].b-0.42f)<0.005f) bad.Add(i);
 var tris=new List<int>[nsub]; for(int k=0;k<nsub;k++){ var src=m.GetTriangles(k); tris[k]=new List<int>(); for(int x=0;x<src.Length;x+=3) if(!bad.Contains(src[x])){ tris[k].Add(src[x]);tris[k].Add(src[x+1]);tris[k].Add(src[x+2]); } }
 var v=m.vertices; var u1=new List<Vector4>(); m.GetUVs(1,u1); float wMin=1e9f,wMax=-1e9f; foreach(var cc in Comps(m)){ if(Mathf.RoundToInt(u1[cc[0]].x)!=5) continue; foreach(var i in cc){ var p=ch.TransformPoint(v[i]); if(Mathf.Abs(p.y-25.16f)>0.1f) continue; float s=Vector3.Dot(p-m0,t); if(s<sMin-0.1f||s>sMax+0.1f) continue; float w=Vector3.Dot(p-m0,nn); wMin=Mathf.Min(wMin,w); wMax=Mathf.Max(wMax,w);} } float wc=(wMin+wMax)/2;
 var V=new List<Vector3>(v); var N=new List<Vector3>(); m.GetNormals(N); var T=new List<Vector4>(); m.GetTangents(T); var U=new List<Vector4>[4]; for(int k=0;k<4;k++){ U[k]=new List<Vector4>(); m.GetUVs(k,U[k]); }
 foreach(float se in new[]{sMin+0.04f,sMax-0.04f}){ var tb=m0+t*se+nn*wc+Vector3.up*(yTop-0.02f);
  // best long cord in any section of this LOD
  Transform bch=null; Mesh bm=null; List<int> bcc=null; float bd=1e9f; Vector3 bbot=Vector3.zero,btop=Vector3.zero; float by0=0,by1=0;
  foreach(Transform s2 in root){ var c2=s2.Find(nm); if(!c2) continue; var m2=c2.GetComponent<MeshFilter>().sharedMesh; if(!m2||!m2.name.EndsWith("_cordcut")) continue; var v2=m2.vertices; var uu=new List<Vector4>(); m2.GetUVs(1,uu); foreach(var cc in Comps(m2)){ if(Mathf.RoundToInt(uu[cc[0]].x)!=7) continue; var W=cc.Select(i=>c2.TransformPoint(v2[i])).ToList(); float y0=W.Min(p=>p.y),y1=W.Max(p=>p.y); if(y1-y0<5) continue; var bt=W.Where(p=>p.y<y0+0.08f).ToList(); var b=bt.Aggregate(Vector3.zero,(a,c)=>a+c)/bt.Count; if(Mathf.Abs(Vector3.Dot(b-m0,nn))>5) continue; float d=Mathf.Abs(Vector3.Dot(b-m0,t)-se); if(d<bd){ bd=d; bch=c2; bm=m2; bcc=cc; bbot=b; var tp=W.Where(p=>p.y>y1-0.08f).ToList(); btop=tp.Aggregate(Vector3.zero,(a,c)=>a+c)/tp.Count; by0=y0; by1=y1; } } }
  sb.AppendLine(nm+" rope source "+bch.parent.name+" ds "+bd.ToString("F2")+" top "+btop.ToString("F1"));
  var sv=bm.vertices; var sN=new List<Vector3>(); bm.GetNormals(sN); var sT=new List<Vector4>(); bm.GetTangents(sT); var sC=new List<Color>(); bm.GetColors(sC); var sU=new List<Vector4>[4]; for(int k=0;k<4;k++){ sU[k]=new List<Vector4>(); bm.GetUVs(k,sU[k]); }
  var map=new Dictionary<int,int>(); var set=new HashSet<int>(bcc);
  foreach(var i in bcc){ var W=bch.TransformPoint(sv[i]); float f=Mathf.InverseLerp(by0,by1,W.y); var ctr=Vector3.Lerp(bbot,btop,f); var newCtr=Vector3.Lerp(tb,btop+t*0.11f,f); map[i]=V.Count; V.Add(ch.InverseTransformPoint(newCtr+(W-ctr)*0.6f)); if(N.Count>0) N.Add(ch.InverseTransformDirection(bch.TransformDirection(sN[i]))); if(T.Count>0) T.Add(sT[i]); C.Add(new Color(0.78f,0.64f,0.42f,sC[i].a)); for(int k=0;k<4;k++) if(U[k].Count>0) U[k].Add(sU[k].Count>0?sU[k][i]:Vector4.zero); }
  for(int k=0;k<bm.subMeshCount;k++){ var st=bm.GetTriangles(k); var tl=tris[Mathf.Min(k,nsub-1)]; for(int x=0;x<st.Length;x+=3) if(set.Contains(st[x])){ tl.Add(map[st[x]]); tl.Add(map[st[x+1]]); tl.Add(map[st[x+2]]); } } }
 for(int k=0;k<nsub;k++) m.SetTriangles(new int[0],k); m.SetVertices(V); if(N.Count>0) m.SetNormals(N); if(T.Count>0) m.SetTangents(T); m.SetColors(C); for(int k=0;k<4;k++) if(U[k].Count>0) m.SetUVs(k,U[k]); for(int k=0;k<nsub;k++) m.SetTriangles(tris[k],k); m.RecalculateBounds(); EditorUtility.SetDirty(m); }
AssetDatabase.SaveAssets();
return sb.ToString();
