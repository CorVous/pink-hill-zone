var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var foot=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fellRows=System.IO.File.ReadAllLines(SP+"loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fs=new List<Vector3>[5]; for(int g=0;g<5;g++) fs[g]=new List<Vector3>(); foreach(var r in fellRows) if(r[2]>-900) fs[(int)r[0]].Add(new Vector3(r[1],r[2],r[3]));
bool Fell(int g,float s,out float y,out float w){ y=0;w=0; var L=fs[g]; if(s<L[0].x-0.2f||s>L[L.Count-1].x+0.2f) return false; int i=1; while(i<L.Count-1&&L[i].x<s) i++; float f=Mathf.InverseLerp(L[i-1].x,L[i].x,s); y=Mathf.Lerp(L[i-1].y,L[i].y,f); w=Mathf.Lerp(L[i-1].z,L[i].z,f); return true; }
var liftGo=GameObject.Find("Island Buildings/Giant Loom Banyan/Lifted rug under the cloths"); var lm=liftGo.GetComponent<MeshFilter>().sharedMesh; var lv=lm.vertices.Select(p=>liftGo.transform.TransformPoint(p)).ToArray(); var ln=lm.normals.Select(p=>liftGo.transform.TransformDirection(p)).ToArray();
// long triangles in the rug (spike hunt)
{ var lt=lm.triangles; int longT=0; for(int i=0;i<lt.Length;i+=3){ float e=Mathf.Max((lv[lt[i]]-lv[lt[i+1]]).magnitude,Mathf.Max((lv[lt[i+1]]-lv[lt[i+2]]).magnitude,(lv[lt[i]]-lv[lt[i+2]]).magnitude)); if(e>1.0f){ longT++; if(longT<8) sb.AppendLine("long rug tri "+e.ToString("F2")+" at "+lv[lt[i]].ToString("F1")); } } sb.AppendLine("rug tris with edge >1 m: "+longT+" normals "+ln.Length+"/"+lv.Length); }
// bucket rug verts by panel and s
var bk=new Dictionary<int,List<int>>[5]; for(int g=0;g<5;g++){ bk[g]=new Dictionary<int,List<int>>(); var q=foot[g]; for(int i=0;i<lv.Length;i++){ float dx=lv[i].x-q[0], dz=lv[i].z-q[1]; float s=dx*q[2]+dz*q[3], w=dx*q[7]+dz*q[8]; if(Mathf.Abs(w)>6||s<q[4]-1||s>q[5]+1) continue; int k=Mathf.RoundToInt(s/0.25f); if(!bk[g].TryGetValue(k,out var l)) bk[g][k]=l=new List<int>(); l.Add(i); } }
// point on the rug d metres along its surface below the top edge; side=+1 pile face, -1 backing face
bool Surf(int g,float s,float d,float side,float off,out Vector3 p){ p=Vector3.zero; var q=foot[g]; if(!Fell(g,s,out float fy,out float fw)) return false; var nn=new Vector3(q[7],0,q[8]); var c=new Vector3(q[0]+q[2]*s+q[7]*fw,fy,q[1]+q[3]*s+q[8]*fw); int k=Mathf.RoundToInt(s/0.25f); int best=-1; float bd=1e9f; for(int kk=k-1;kk<=k+1;kk++){ if(!bk[g].TryGetValue(kk,out var l)) continue; foreach(var i in l){ if(lv[i].y>c.y+0.02f) continue; float e=Mathf.Abs((lv[i]-c).magnitude-d)+Mathf.Abs(kk-k)*0.05f; if(e<bd){bd=e;best=i;} } } if(best<0||bd>0.2f) return false; var n=ln[best]; if(Vector3.Dot(n,nn+Vector3.up)<0) n=-n; var sp=lv[best]; var qv=sp-c; float alongT=qv.x*q[2]+qv.z*q[3]; sp-=new Vector3(q[2],0,q[3])*alongT; sp+=new Vector3(q[2],0,q[3])*(s-(( c.x-q[0])*q[2]+(c.z-q[1])*q[3])); p=sp+n*side*off; return true; }
float Hash(float x){ return Mathf.Abs((Mathf.Sin(x*12.9898f)*43758.5453f)%1f); }
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building"); int moved=0,fail=0; float dsum=0,dmax=0;
for(int L=0;L<3;L++) foreach(Transform sec in root.transform){ var tr=sec.Find("wood LOD"+L); if(!tr) continue; var mf=tr.GetComponent<MeshFilter>(); var m=mf.sharedMesh; if(!m.name.EndsWith("_cordcut")) continue; var v=m.vertices; var u1=new List<Vector4>(); m.GetUVs(1,u1); var tri=m.triangles;
 var par=Enumerable.Range(0,v.Length).ToArray(); int F(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;} for(int t=0;t<tri.Length;t+=3){ par[F(tri[t])]=F(tri[t+1]); par[F(tri[t+1])]=F(tri[t+2]); }
 var comps=new Dictionary<int,List<int>>(); foreach(var i in new HashSet<int>(tri)){ if(Mathf.RoundToInt(u1[i].x)!=7) continue; var r=F(i); if(!comps.TryGetValue(r,out var l)) comps[r]=l=new List<int>(); l.Add(i); }
 bool ch=false;
 foreach(var cc in comps.Values){ var W=cc.Select(i=>tr.TransformPoint(v[i])).ToList(); float y0=W.Min(p=>p.y), y1=W.Max(p=>p.y); if(y1-y0<1) continue;
  var cen=Vector3.zero; int rc=0; float rad=0; for(int k=0;k<cc.Count;k++) if(W[k].y<y0+0.08f){ cen+=W[k]; rc++; } cen/=rc; for(int k=0;k<cc.Count;k++) if(W[k].y<y0+0.08f) rad=Mathf.Max(rad,(W[k]-cen).magnitude);
  for(int g=0;g<5;g++){ var q=foot[g]; var d=new Vector2(cen.x-q[0],cen.z-q[1]); float s=d.x*q[2]+d.y*q[3], w=d.x*q[7]+d.y*q[8]; if(Mathf.Abs(w)>5) continue; if(!Fell(g,s,out float fy,out float fw)) continue; if(Mathf.Abs(fy-cen.y)>0.25f||Mathf.Abs(fw-w)>0.5f) continue;
   float depth=0.18f+0.22f*Hash(s*7.31f+g*3.1f);
   if(!Surf(g,s,depth,1,rad*0.7f,out var np)){ fail++; break; }
   var delta=np-cen; float Lb=Mathf.Min(3.5f,0.7f*(y1-y0)); for(int k=0;k<cc.Count;k++){ float h=(W[k].y-y0)/Lb; if(h>=1) continue; float wt=1-h*h*(3-2*h); v[cc[k]]=tr.InverseTransformPoint(W[k]+delta*wt); }
   moved++; dsum+=delta.magnitude; dmax=Mathf.Max(dmax,delta.magnitude); ch=true; break; } }
 if(ch){ m.vertices=v; m.RecalculateBounds(); EditorUtility.SetDirty(m); } }
sb.AppendLine("yarn ends eased onto pile: "+moved+" fail "+fail+" mean shift "+(dsum/Mathf.Max(1,moved)).ToString("F2")+" max "+dmax.ToString("F2"));
var wgo=GameObject.Find("Island Buildings/Giant Loom Banyan/Warp threads"); var wm=wgo.GetComponent<MeshFilter>().sharedMesh; var wv=wm.vertices; var wuv=new List<Vector2>(); wm.GetUVs(0,wuv); int wmv=0,wf=0; const float WD=0.25f;
for(int i=0;i<wv.Length;i+=8){ var p=wgo.transform.TransformPoint(wv[i]); bool ok=false; for(int g=0;g<5&&!ok;g++){ var q=foot[g]; var d=new Vector2(p.x-q[0],p.z-q[1]); float s=d.x*q[2]+d.y*q[3], w=d.x*q[7]+d.y*q[8]; if(Mathf.Abs(w)>5) continue; if(!Fell(g,s,out float fy,out float fw)) continue; if(Mathf.Abs(fy-p.y)>0.1f||Mathf.Abs(fw-w)>0.3f) continue;
  if(!Surf(g,s,WD,-1,0.012f,out var np)) continue; wv[i]=wgo.transform.InverseTransformPoint(np); for(int k=1;k<8;k++) wuv[i+k]=new Vector2(wuv[i+k].x,wuv[i+k].y+WD); wuv[i]=new Vector2(wuv[i].x,0); ok=true; wmv++; } if(!ok) wf++; }
wm.vertices=wv; wm.SetUVs(0,wuv); wm.RecalculateBounds(); EditorUtility.SetDirty(wm);
sb.AppendLine("warp columns tucked: "+wmv+" unchanged "+wf);
AssetDatabase.SaveAssets();
return sb.ToString();
