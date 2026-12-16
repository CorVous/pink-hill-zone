bool DRY=true; float MARGIN=0.10f;
var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var foot=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fell=System.IO.File.ReadAllLines(SP+"loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var banyan=GameObject.Find("Island Buildings/Giant Loom Banyan").transform; var rockT=banyan.Find("Rock under the cloths"); var rm=rockT.GetComponent<MeshFilter>().sharedMesh; var lift=banyan.Find("Lifted rug under the cloths").GetComponent<MeshCollider>();
var gm=GameObject.Find("PinkHills/PinkHills_A2").GetComponent<MeshFilter>().sharedMesh; var gco=new GameObject("tmpground"); gco.hideFlags=HideFlags.HideAndDontSave; var gmc=gco.AddComponent<MeshCollider>(); gmc.sharedMesh=gm;
sb.AppendLine("rock mesh "+rm.name+" verts "+rm.vertexCount+" tris "+rm.triangles.Length/3+" asset "+AssetDatabase.GetAssetPath(rm));
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true; Physics.SyncTransforms();
var V=rm.vertices.Select(p=>rockT.TransformPoint(p)).ToArray(); var tri=rm.triangles;
int Rug(Vector3 p,out float s,out float w){ s=w=0; int best=-1; float bd=1e9f; for(int g=0;g<5;g++){ var q=foot[g]; float ss=(p.x-q[0])*q[2]+(p.z-q[1])*q[3], ww=(p.x-q[0])*q[7]+(p.z-q[1])*q[8]; float d=Mathf.Abs(ww)+Mathf.Max(0,Mathf.Abs(ss-(q[4]+q[5])/2)-(q[5]-q[4])/2-1)*10; if(d<bd){bd=d;best=g;s=ss;w=ww;} } return best; }
// cover height at xz as seen from above, only counting when the point is on the pile side of the hanging line or outside the lift
float Excess(Vector3 p){ // >0 when the rock point shows through from the pile side
  float top=-999; if(gmc.Raycast(new Ray(new Vector3(p.x,300,p.z),Vector3.down),out var hg,600)) top=hg.point.y;
  bool under=lift.Raycast(new Ray(p+Vector3.up*0.001f,Vector3.up),out var hu,60); if(under) return -(hu.distance);
  // nothing above: is the lift below this point (poking through), or is this the open backing side?
  if(lift.Raycast(new Ray(p+Vector3.up*0.001f,Vector3.down),out var hd,60)&&hd.point.y>top) return hd.distance;   // above the lifted rug
  if(p.y>top){ int g=Rug(p,out var s,out var w); var r=fell.Where(x=>(int)x[0]==g).OrderBy(x=>Mathf.Abs(x[1]-s)).First(); float fw=r[2]>-900?r[3]:0; float side=Mathf.Sign(foot[g][6]); if(w>fw+0.02f) return p.y-top; }
  return -1; }
try{ float TGT=0.04f; float GYt(Vector3 p){ return gmc.Raycast(new Ray(new Vector3(p.x,300,p.z),Vector3.down),out var hg,600)?hg.point.y:-999; }
 bool Back(Vector3 p){ int g=Rug(p,out var s,out var w); var r=fell.Where(q=>(int)q[0]==g).OrderBy(q=>Mathf.Abs(q[1]-s)).First(); float fw=r[2]>-900?r[3]:0; return w<=fw; }
 var ok=new bool[V.Length]; for(int i=0;i<V.Length;i++){ float gy=GYt(V[i]); bool ul=lift.Raycast(new Ray(V[i]+Vector3.up*0.001f,Vector3.up),out var hu0,60); ok[i]=gy>-900&&V[i].y-gy>-0.12f&&(ul?hu0.distance>0.10f:Back(V[i])); }
 int total=0; float big=0; var moved=new float[V.Length];
 for(int pass=0;pass<(DRYFLAG?1:10);pass++){ var need=new float[V.Length]; int poke=0;
  for(int x=0;x<tri.Length;x+=3){ if(!ok[tri[x]]||!ok[tri[x+1]]||!ok[tri[x+2]]) continue; var a=V[tri[x]];var b=V[tri[x+1]];var c=V[tri[x+2]]; float len=Mathf.Max((a-b).magnitude,Mathf.Max((b-c).magnitude,(c-a).magnitude)); int N=Mathf.Clamp(Mathf.CeilToInt(len/0.08f),1,14);
   for(int i=0;i<=N;i++) for(int j=0;j<=N-i;j++){ float u=i/(float)N,v=j/(float)N; var p=a*(1-u-v)+b*u+c*v; bool ulp=lift.Raycast(new Ray(p+Vector3.up*0.001f,Vector3.up),out var hup,60); if(ulp&&hup.distance<=0.10f) continue; float gy=GYt(p); if(gy<-900) continue; float d=p.y-gy; if(d<-0.25f||d>=TGT-0.005f) continue; if(!ulp&&!Back(p)) continue; if(d<0.005f) poke++; for(int k=0;k<3;k++) if(ok[tri[x+k]]) need[tri[x+k]]=Mathf.Max(need[tri[x+k]],TGT-d); } }
  int n=0; for(int i=0;i<V.Length;i++) if(need[i]>0&&moved[i]<0.299f) n++; sb.AppendLine("pass "+pass+": points where rug is at or above the rock "+poke+", rock points to raise "+n); if(DRYFLAG||n==0) break; for(int i=0;i<V.Length;i++) if(need[i]>0){ float r=Mathf.Min(need[i],0.3f-moved[i]); V[i].y+=r; /*keep under lift*/ moved[i]+=r; } }
 total=moved.Count(q=>q>0); big=moved.Max(); sb.AppendLine("rock points raised "+total+", biggest "+big.ToString("F2")+" m");
 if(!DRYFLAG){ rm.vertices=V.Select(p=>rockT.InverseTransformPoint(p)).ToArray(); rm.RecalculateNormals(); rm.RecalculateBounds(); EditorUtility.SetDirty(rm); AssetDatabase.SaveAssets(); sb.AppendLine("applied"); } }
finally{ Physics.queriesHitBackfaces=bf; UnityEngine.Object.DestroyImmediate(gco); }
return sb.ToString();
