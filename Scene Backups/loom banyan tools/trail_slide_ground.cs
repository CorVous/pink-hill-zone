bool DRY=DRYFLAG;
var sb=new System.Text.StringBuilder();
string SP=@"C:\pinkhill_work\";
var foot=System.IO.File.ReadAllLines(SP+"cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var gmr=GameObject.Find("PinkHills/PinkHills_A2").GetComponent<MeshRenderer>(); var gm=gmr.GetComponent<MeshFilter>().sharedMesh;
var V=gm.vertices; var U0=new List<Vector4>(); gm.GetUVs(0,U0); var U1=new List<Vector4>(); gm.GetUVs(1,U1); var U2=new List<Vector4>(); gm.GetUVs(2,U2); var tri=gm.triangles;
var oldMesh=UnityEngine.Object.Instantiate(gm); var gco=new GameObject("tmpground"); gco.hideFlags=HideFlags.HideAndDontSave; var gmc=gco.AddComponent<MeshCollider>(); gmc.sharedMesh=oldMesh;
float sst(float a,float b,float x){ float t=Mathf.Clamp01((x-a)/(b-a)); return t*t*(3-2*t); }
float dip(float a,float w){ return (.35f+.65f*w)*(-.115f*(1-sst(.2f,1.1f,a))+.022f*Mathf.Exp(-Mathf.Pow((a-1.3f)/.28f,2)))*(1-sst(1.9f,2.4f,a)); }
float rutS(float a,float w){ return 1-.22f*Mathf.Clamp(-dip(a,w)/.115f,0,1.3f); }
var jobs=new (int g,float D)[]{(0,2.0f),(2,3.0f)};
// other tiles in the region?
var others=GameObject.Find("PinkHills").GetComponentsInChildren<MeshFilter>().Where(f=>f.sharedMesh&&f.sharedMesh!=gm&&f.name.StartsWith("PinkHills_")).ToList();
try{ var NV=(Vector3[])V.Clone(); var N0=new List<Vector4>(U0); var N1=new List<Vector4>(U1); var N2=new List<Vector4>(U2);
 var DV=new Vector3[V.Length];
 foreach(var job in jobs){ var q=foot[job.g]; var m=new Vector2(q[0],q[1]); var t=new Vector2(q[2],q[3]); var nn=new Vector2(q[7],q[8]); float s1=q[5];
  float Disp(Vector3 p){ var d=new Vector2(p.x,p.z)-m; float s=Vector2.Dot(d,t), w=Mathf.Abs(Vector2.Dot(d,nn)); float h=sst(s1-11,s1-2.5f,s)*(1-sst(s1+5,s1+16,s)); float k=1-sst(3.5f,17,w); return job.D*h*k; }
  foreach(var o in others){ int c=o.sharedMesh.vertices.Count(p=>Disp(o.transform.TransformPoint(p))>0.01f); if(c>0) sb.AppendLine("WARNING other tile "+o.name+" has "+c+" verts in g"+job.g+" region"); }
  int both=0; for(int i=0;i<V.Length;i++){ float d=Disp(V[i]); if(d<0.005f) continue; if(DV[i].sqrMagnitude>0) both++; DV[i]+=new Vector3(t.x,0,t.y)*d; } sb.AppendLine("g"+job.g+": slide "+job.D+" m, verts shared with the other slide "+both); }
 { int moved=0,layer=0,miss=0; float maxdy=0;
  for(int i=0;i<V.Length;i++){ if(DV[i].sqrMagnitude<0.000025f) continue; var pn=V[i]+DV[i];
   if(gmc.Raycast(new Ray(new Vector3(V[i].x,300,V[i].z),Vector3.down),out var h0,600)&&Mathf.Abs(h0.point.y-V[i].y)>0.08f) layer++;
   if(!gmc.Raycast(new Ray(new Vector3(pn.x,300,pn.z),Vector3.down),out var h,600)){ miss++; continue; }
   int ti=h.triangleIndex*3; var b=h.barycentricCoordinate; int a0=tri[ti],a1=tri[ti+1],a2=tri[ti+2];
   var u2=U2[a0]*b.x+U2[a1]*b.y+U2[a2]*b.z; float ynew=h.point.y-dip(u2.x,u2.y)+dip(U2[i].x,U2[i].y); maxdy=Mathf.Max(maxdy,Mathf.Abs(ynew-V[i].y));
   NV[i]=new Vector3(pn.x,ynew,pn.z); N0[i]=U0[a0]*b.x+U0[a1]*b.y+U0[a2]*b.z; N1[i]=U1[a0]*b.x+U1[a1]*b.y+U1[a2]*b.z;
   float z=(1+u2.z)/rutS(u2.x,u2.y)*rutS(U2[i].x,U2[i].y)-1; N2[i]=new Vector4(U2[i].x,U2[i].y,z,U2[i].w); moved++; }
  sb.AppendLine("verts moved "+moved+", not on top surface "+layer+", ray misses "+miss+", biggest height change "+maxdy.ToString("F2")); }
 int flips=0; for(int x=0;x<tri.Length;x+=3){ var a=Vector3.Cross(V[tri[x+1]]-V[tri[x]],V[tri[x+2]]-V[tri[x]]).y; var b2=Vector3.Cross(NV[tri[x+1]]-NV[tri[x]],NV[tri[x+2]]-NV[tri[x]]).y; if(a*b2<0){ flips++; var c0=Vector3.Cross(V[tri[x+1]]-V[tri[x]],V[tri[x+2]]-V[tri[x]]); var c1=Vector3.Cross(NV[tri[x+1]]-NV[tri[x]],NV[tri[x+2]]-NV[tri[x]]); sb.AppendLine("  flip at "+V[tri[x]].ToString("F1")+" old n.y "+c0.normalized.y.ToString("F2")+" area "+(c0.magnitude/2).ToString("F3")+" new n.y "+c1.normalized.y.ToString("F2")+" area "+(c1.magnitude/2).ToString("F3")); } } sb.AppendLine("flipped triangles "+flips);
 if(!DRY){ gm.vertices=NV; gm.SetUVs(0,N0); gm.SetUVs(1,N1); gm.SetUVs(2,N2); gm.RecalculateBounds(); EditorUtility.SetDirty(gm); AssetDatabase.SaveAssets(); foreach(var c in GameObject.Find("PinkHills Walking Surface").GetComponentsInChildren<MeshCollider>()) if(c.sharedMesh==gm){ c.sharedMesh=null; c.sharedMesh=gm; } sb.AppendLine("applied"); } }
finally{ UnityEngine.Object.DestroyImmediate(gco); UnityEngine.Object.DestroyImmediate(oldMesh); }
return sb.ToString();
