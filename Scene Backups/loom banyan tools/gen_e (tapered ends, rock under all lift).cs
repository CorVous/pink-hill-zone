foreach(var n in new[]{"Lifted rug under the cloths","Rock under the cloths"}){ var g=GameObject.Find("Island Buildings/Giant Loom Banyan/"+n); if(g) UnityEngine.Object.DestroyImmediate(g); }
float Smooth(float a,float b,float x){ float t=Mathf.Clamp01((x-a)/(b-a)); return t*t*(3-2*t); }
var lantern=new Vector3(-314,205,134);
var gmr=GameObject.Find("PinkHills/PinkHills_A2").GetComponent<MeshRenderer>(); var gm=gmr.GetComponent<MeshFilter>().sharedMesh;
var gco=new GameObject("tmpground"); gco.hideFlags=HideFlags.HideAndDontSave; gco.transform.SetPositionAndRotation(gmr.transform.position,gmr.transform.rotation); gco.transform.localScale=gmr.transform.lossyScale; var gmc=gco.AddComponent<MeshCollider>(); gmc.sharedMesh=gm;
var gtri=gm.triangles; var gtr=new System.Collections.Generic.List<Vector3>(); gm.GetUVs(2,gtr);
var lm=LightmapSettings.lightmaps[gmr.lightmapIndex].lightmapColor; var rtt=RenderTexture.GetTemporary(lm.width,lm.height,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear); Graphics.Blit(lm,rtt); RenderTexture.active=rtt; var lmT=new Texture2D(lm.width,lm.height,TextureFormat.RGBAFloat,false,true); lmT.ReadPixels(new Rect(0,0,lm.width,lm.height),0,0); lmT.Apply(); RenderTexture.active=null; RenderTexture.ReleaseTemporary(rtt); var st=gmr.lightmapScaleOffset;
bool G(Vector2 xz,out float y,out Color light,out Vector3 trail){ y=0; light=Color.black; trail=Vector3.zero; if(!gmc.Raycast(new Ray(new Vector3(xz.x,300,xz.y),Vector3.down),out var h,600)) return false; y=h.point.y; int ti=h.triangleIndex*3; var b=h.barycentricCoordinate; trail=gtr[gtri[ti]]*b.x+gtr[gtri[ti+1]]*b.y+gtr[gtri[ti+2]]*b.z; var u1=h.textureCoord2; light=lmT.GetPixelBilinear(u1.x*st.x+st.z,u1.y*st.y+st.w); return true; }
var root=GameObject.Find("Island Buildings/Giant Loom Banyan/Building");
var orig=new System.Collections.Generic.Dictionary<string,Mesh>(); foreach(var l in System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_clothcut.txt")){ if(l.Trim()=="") continue; var p=l.Split('\t'); orig[p[0]]=AssetDatabase.LoadAllAssetsAtPath(p[1]).OfType<Mesh>().First(x=>x.name==p[2]); }
Mesh PlantMesh(Transform sec,string lod){ var k=sec.name+"/"+lod; if(orig.TryGetValue(k,out var mm)) return mm; var tr=sec.Find(lod); return tr?tr.GetComponent<MeshFilter>().sharedMesh:null; }
var groups=new int[][]{ new[]{2}, new[]{12,14}, new[]{26}, new[]{41}, new[]{46,47} };
var RAW=new System.Collections.Generic.List<float>(); var WEAR=new System.Collections.Generic.List<float>(); int gi=-1; const int NP=48; const int NS=26; const int NOUT=3; const int NRA0=NS+NOUT+1; int seed=0;
var V=new System.Collections.Generic.List<Vector3>(); var F2=new System.Collections.Generic.List<Vector2>(); var HA=new System.Collections.Generic.List<float>(); var ALONG=new System.Collections.Generic.List<float>(); var EDGE=new System.Collections.Generic.List<float>(); var T=new System.Collections.Generic.List<int>();
var RV=new System.Collections.Generic.List<Vector3>(); var RT=new System.Collections.Generic.List<int>(); var RL=new System.Collections.Generic.List<float>();
var grids=new System.Collections.Generic.List<int[]>(); var foot=new System.Text.StringBuilder(); var fellOut=new System.Text.StringBuilder();
void Grid(int b0,int NC,int NR){ for(int ci=0;ci<NC-1;ci++) for(int r=0;r<NR-1;r++){ int a=b0+ci*NR+r, b=a+NR, c2=b+1, d=a+1; T.Add(a);T.Add(d);T.Add(c2); T.Add(a);T.Add(c2);T.Add(b); } grids.Add(new[]{b0,NC,NR}); }
var toSun=new Vector2(lantern.x+121,lantern.z-323).normalized;
foreach(var grp in groups){ seed++; gi++;
 var pts=new System.Collections.Generic.List<Vector3>();
 foreach(var sec in grp){ var r=root.transform.Find("Section "+sec+"/plant LOD0"); var pv=PlantMesh(root.transform.Find("Section "+sec),"plant LOD0").vertices;
  for(int i=0;i<pv.Length;i++){ var w=r.TransformPoint(pv[i]); if(!G(new Vector2(w.x,w.z),out float gy,out _,out _)) continue; float gap=w.y-gy; if(gap>-0.6f&&gap<2.0f) pts.Add(w); } }
 Vector2 m=Vector2.zero; foreach(var p in pts) m+=new Vector2(p.x,p.z); m/=pts.Count; float sxx=0,sxz=0,szz=0; foreach(var p in pts){ float dx=p.x-m.x,dz=p.z-m.y; sxx+=dx*dx; sxz+=dx*dz; szz+=dz*dz; } float ang=0.5f*Mathf.Atan2(2*sxz,sxx-szz); var t=new Vector2(Mathf.Cos(ang),Mathf.Sin(ang)); var nn=new Vector2(-t.y,t.x);
 if(Vector2.Dot(nn,toSun)>0) nn=-nn;
 float smin=1e9f,smax=-1e9f; foreach(var p in pts){ float s=Vector2.Dot(new Vector2(p.x,p.z)-m,t); smin=Mathf.Min(smin,s); smax=Mathf.Max(smax,s);} 
 int nb=Mathf.CeilToInt((smax-smin)/0.5f)+1; var off=new float[nb]; var cnt=new float[nb]; foreach(var p in pts){ var q=new Vector2(p.x,p.z)-m; int b=Mathf.Clamp(Mathf.FloorToInt((Vector2.Dot(q,t)-smin)/0.5f),0,nb-1); off[b]+=Vector2.Dot(q,nn); cnt[b]++; }
 float lastO=0; for(int b=0;b<nb;b++){ if(cnt[b]>0){off[b]/=cnt[b]; lastO=off[b];} else off[b]=lastO; }
 for(int pass=0;pass<3;pass++){ var o2=(float[])off.Clone(); for(int b=0;b<nb;b++) o2[b]=(off[Mathf.Max(b-1,0)]+2*off[b]+off[Mathf.Min(b+1,nb-1)])/4; off=o2; }
 float Off(float s){ float f=Mathf.Clamp((s-smin)/0.5f,0,nb-1.001f); int i=(int)f; return Mathf.Lerp(off[i],off[Mathf.Min(i+1,nb-1)],f-i); }
 const float E=3.4f; float s0=smin-E, s1=smax+E; int NC=Mathf.CeilToInt((s1-s0)/0.25f)+1;
 var PS=new System.Collections.Generic.List<Vector3>(); foreach(Transform sec in root.transform){ var r=sec.Find("plant LOD0"); if(!r) continue; var pm=PlantMesh(sec,"plant LOD0"); var pv=pm.vertices; var pu1=pm.uv2;
  for(int i=0;i<pv.Length;i++){ if(Mathf.RoundToInt(pu1[i].x)!=5) continue; var w=r.TransformPoint(pv[i]); if(w.y>42) continue; var d=new Vector2(w.x,w.z)-m; float ss=Vector2.Dot(d,t), ww=Vector2.Dot(d,nn); if(ss>smin-1&&ss<smax+1&&Mathf.Abs(ww)<4.5f) PS.Add(new Vector3(ss,w.y,ww)); } }
 float pyMin=1e9f,pyMax=-1e9f; foreach(var p in PS){ pyMin=Mathf.Min(pyMin,p.y); pyMax=Mathf.Max(pyMax,p.y);} const float BY=0.4f; int PNB=Mathf.CeilToInt((pyMax-pyMin)/BY)+1;
 var pHas=new bool[NC]; var pW=new float[NC][];
 for(int ci=0;ci<NC;ci++){ float s=s0+ci*(s1-s0)/(NC-1); var sum=new float[PNB]; var n=new float[PNB]; int cnt2=0;
  foreach(var p in PS){ if(Mathf.Abs(p.x-s)>0.25f) continue; cnt2++; int b=Mathf.Clamp((int)((p.y-pyMin)/BY),0,PNB-1); sum[b]+=p.z; n[b]++; }
  if(cnt2<6) continue; pHas[ci]=true; var w=new float[PNB]; for(int b=0;b<PNB;b++){ if(n[b]>0){ w[b]=sum[b]/n[b]; continue; } int bb=-1; for(int k=1;k<PNB&&bb<0;k++){ if(b-k>=0&&n[b-k]>0) bb=b-k; else if(b+k<PNB&&n[b+k]>0) bb=b+k; } w[b]=sum[bb]/n[bb]; }
  for(int pass=0;pass<4;pass++){ var w2=(float[])w.Clone(); for(int b=0;b<PNB;b++) w2[b]=(w[Mathf.Max(b-1,0)]+2*w[b]+w[Mathf.Min(b+1,PNB-1)])/4; w=w2; } pW[ci]=w; }
 { var w3=new float[NC][]; for(int ci=0;ci<NC;ci++){ if(!pHas[ci]) continue; var acc=new float[PNB]; float nk=0; for(int k=-3;k<=3;k++){ int j=ci+k; if(j<0||j>=NC||!pHas[j]) continue; for(int b=0;b<PNB;b++) acc[b]+=pW[j][b]; nk++; } for(int b=0;b<PNB;b++) acc[b]/=nk; w3[ci]=acc; } pW=w3; }
 var pSide=new float[NC]; for(int ci=0;ci<NC;ci++){ float d=99; for(int j=0;j<NC;j++) if(!pHas[j]) d=Mathf.Min(d,Mathf.Abs(j-ci)*(s1-s0)/(NC-1)-0.125f); pSide[ci]=Mathf.Max(d,0); }
 float PWat(int ci,float y){ var w=pW[ci]; float f=Mathf.Clamp((y-pyMin)/BY-0.5f,0,PNB-1.001f); int i=(int)f; return Mathf.Lerp(w[i],w[Mathf.Min(i+1,PNB-1)],f-i); }
 // the fell, where the weaving has got to: rolling, uneven humps like the old cloth's top, every cloth its own
 var fellY=new float[NC]; for(int ci=0;ci<NC;ci++){ float s=s0+ci*(s1-s0)/(NC-1); var B=m+t*s+nn*(Off(s)+0.08f); G(B,out float gyJ,out _,out _); float wv=Mathf.PerlinNoise(s*0.2f+seed*3.7f,seed*1.3f+0.5f); wv=Mathf.Clamp01((wv-0.2f)/0.6f); fellY[ci]=gyJ+6.2f+4.6f*wv*wv*(3-2*wv)+0.2f*Mathf.PerlinNoise(s*1.1f,seed*6.1f); }
 for(int pass=0;pass<2;pass++){ var f2=(float[])fellY.Clone(); for(int ci=0;ci<NC;ci++) f2[ci]=(fellY[Mathf.Max(ci-1,0)]+2*fellY[ci]+fellY[Mathf.Min(ci+1,NC-1)])/4; fellY=f2; }
 var envA=new float[NC]; for(int ci=0;ci<NC;ci++){ float s=s0+ci*(s1-s0)/(NC-1); float ee=Smooth(smin-E,smin+1.6f,s)*(1-Smooth(smax-1.6f,smax+E,s)); if(!pHas[ci]){ float wr=0; for(float wq=-1.5f;wq<=2.6f;wq+=0.5f){ G(m+t*s+nn*(Off(s)+wq),out _,out _,out var tr0); wr=Mathf.Max(wr,tr0.y);} ee*=1-Smooth(0.04f,0.15f,wr); } envA[ci]=ee; }
 for(int pass=0;pass<4;pass++){ var e2=(float[])envA.Clone(); for(int ci=1;ci<NC-1;ci++) if(!pHas[ci]) e2[ci]=Mathf.Min(envA[ci],(envA[ci-1]+2*envA[ci]+envA[ci+1])/4); envA=e2; }
 int bA=V.Count; int NRA=NRA0+NP; var colD=new float[NC]; var colEnv=new float[NC]; var colHc=new float[NC];
 for(int ci=0;ci<NC;ci++){ float s=s0+ci*(s1-s0)/(NC-1); float env=envA[ci];
  // one smooth sweep off the floor and up, as a rug pulled up a wall: no hump, no crease
  float L=(1.4f+0.9f*Mathf.PerlinNoise(s*0.13f+5,seed*1.7f))*Mathf.Sqrt(env); float Hc=(1.1f+0.7f*Mathf.PerlinNoise(s*0.12f,seed*3.1f))*env; colD[ci]=L; colEnv[ci]=env; colHc[ci]=Hc;
  var B=m+t*s+nn*(Off(s)+0.08f); G(B,out float gyJ,out _,out _);
  for(int k=NS+NOUT;k>=0;k--){ Vector2 q; if(k>NS){ q=new Vector2(L+0.6f+(k-NS)*0.35f,0); } else if(k>NS-4){ q=new Vector2(L+0.6f*(k-(NS-4))/4f,0); } else { float th=(1-k/(float)(NS-4))*Mathf.PI/2; q=new Vector2(L*(1-Mathf.Sin(th)),Hc*(1-Mathf.Cos(th))); }
   float prog=Mathf.Clamp01(q.y/Mathf.Max(Hc,0.01f));
   var xz=B+nn*q.x; G(xz,out float gy,out _,out _); float yy=Mathf.Lerp(gy,gyJ,Smooth(0f,1f,prog))+q.y+0.012f; var p=new Vector3(xz.x,yy,xz.y);
   V.Add(p); HA.Add(q.y); ALONG.Add(s); EDGE.Add(99); F2.Add(Vector2.zero); RAW.Add(0); WEAR.Add(1-Smooth(0.02f,0.5f,q.y)); }
  { var top=V[V.Count-1]; float y0=top.y; float yT=pHas[ci]?fellY[ci]:y0; if(yT<y0+0.5f) yT=y0; float w0=Off(s)+0.08f; float dw=yT>y0?w0-PWat(ci,y0):0;
   for(int j=1;j<=NP;j++){ float y=Mathf.Lerp(y0,yT,j/(float)NP); float w=yT>y0?PWat(ci,y)+dw*(1-Smooth(0,3f,y-y0)):w0; var xz=m+t*s+nn*w; var p=new Vector3(xz.x,y,xz.y); if(yT<=y0) p=top;
    float fromTop=yT-y; float e=Mathf.Min(pSide[ci]+Mathf.Max(0,y0+1.0f-y)*3,fromTop); if(yT<=y0) e=99;
    V.Add(p); HA.Add(9); ALONG.Add(s); EDGE.Add(e>=99?99:e*0.09f/0.25f); F2.Add(Vector2.zero); RAW.Add(yT>y0?0.5f*(1-Smooth(0,0.8f,fromTop)):0); WEAR.Add(0); }
   fellOut.AppendLine(gi+"\t"+s+"\t"+(yT>y0?yT:-999)+"\t"+(yT>y0?PWat(ci,yT)+dw*(1-Smooth(0,3f,yT-y0)):0)); }
  float arc=0; int c0=bA+ci*NRA; var outer=new Vector2(V[c0].x,V[c0].z);
  for(int k=0;k<NRA;k++){ int i=c0+k; if(k>0) arc+=Vector3.Distance(V[i],V[i-1]); F2[i]=outer-nn*arc; } }
 Grid(bA,NC,NRA);
 float r0=s0, r1=s1; int NCB=Mathf.CeilToInt((r1-r0)/0.15f)+1; int bL=V.Count; int rb=RV.Count; const int RN=16; const int NL=7;
 var lipW=new float[]{-0.5f,-0.32f,-0.19f,-0.1f,-0.04f,0f,0.015f}; var lipH=new float[]{0f,0.015f,0.05f,0.08f,0.08f,0.05f,0.014f};
 for(int ci=0;ci<NCB;ci++){ float s=r0+ci*(r1-r0)/(NCB-1); int ca0=Mathf.Clamp(Mathf.RoundToInt((s-s0)/((s1-s0)/(NC-1))),0,NC-1); float endT=Mathf.Sqrt(Mathf.Clamp01(colEnv[ca0]*1.4f));
  float RB=(1.6f+1.7f*Mathf.PerlinNoise(s*0.27f+2,seed*4.3f)+0.25f*Mathf.PerlinNoise(s*1.3f,seed*7.7f))*endT+0.02f; var B=m+t*s+nn*Off(s);
  int ca=Mathf.Clamp(Mathf.RoundToInt((s-s0)/((s1-s0)/(NC-1))),0,NC-1); float RA=colD[ca]*0.8f;
  for(int r=0;r<RN;r++){ float w=Mathf.Lerp(RA,-RB+0.02f,r/(float)(RN-1)); var xz=B+nn*w; G(xz,out float gy,out var gl,out _); float lh=colHc[ca]; if(w>0){ float Lc=Mathf.Max(colD[ca],0.01f); float thr=Mathf.Asin(Mathf.Clamp01(1-w/Lc)); lh=colHc[ca]*(1-Mathf.Cos(thr)); } RV.Add(new Vector3(xz.x,gy+Mathf.Min(0.015f,lh*0.6f-0.01f),xz.y)); RL.Add(gl.r*0.3f+gl.g*0.59f+gl.b*0.11f); }
  for(int k=0;k<NL;k++){ float w=-RB+lipW[k]; var xz=B+nn*w; G(xz,out float gy,out _,out _); V.Add(new Vector3(xz.x,gy+0.012f+lipH[k]*endT,xz.y)); HA.Add(0); ALONG.Add(s); F2.Add(xz); EDGE.Add(Mathf.Max(0,-lipW[k])); RAW.Add(0); WEAR.Add(1); } }
 Grid(bL,NCB,NL);
 for(int ci=0;ci<NCB-1;ci++) for(int r=0;r<RN-1;r++){ int a=rb+ci*RN+r, b=a+RN, c2=b+1, d=a+1; RT.Add(a);RT.Add(d);RT.Add(c2); RT.Add(a);RT.Add(c2);RT.Add(b);} 
 foot.AppendLine(m.x+"\t"+m.y+"\t"+t.x+"\t"+t.y+"\t"+s0+"\t"+s1+"\t"+5.0f+"\t"+nn.x+"\t"+nn.y);
}
System.IO.File.WriteAllText(@"C:\pinkhill_work\loomtree_fell.tsv",fellOut.ToString());
var origin=new Vector3(-121,0,323); int nv=V.Count;
var mesh=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/PinkHillZone/Buildings/Models/LoomTreeRugLift.asset"); mesh.Clear(); mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
var lv2=new Vector3[nv]; for(int i=0;i<nv;i++) lv2[i]=V[i]-origin; mesh.vertices=lv2;
{ int idx=0; foreach(var gr in grids){ int quads=(gr[1]-1)*(gr[2]-1); int mid=idx+((gr[1]-1)/2*(gr[2]-1)+System.Math.Min(1,gr[2]-2))*6; var a2=V[T[mid]]; var nf2=Vector3.Cross(V[T[mid+1]]-a2,V[T[mid+2]]-a2); if(nf2.y<0){ for(int j=idx;j<idx+quads*6;j+=3){ int x=T[j+1]; T[j+1]=T[j+2]; T[j+2]=x; } } idx+=quads*6; } }
mesh.SetTriangles(T,0); mesh.RecalculateNormals(); var nrm=mesh.normals;
var cols=new Color[nv]; var uv0=new Vector2[nv]; var trl=new Vector3[nv]; var rug=new Vector4[nv]; var shade=new Vector2[nv]; var tan=new Vector4[nv];
bool bf=Physics.queriesHitBackfaces; Physics.queriesHitBackfaces=true;
for(int i=0;i<nv;i++){ var xz=new Vector2(V[i].x,V[i].z); G(xz,out _,out var gl,out _); G(F2[i],out _,out _,out var ft); float h=HA[i]; ft.y=ft.y*WEAR[i]+RAW[i];
 cols[i]=new Color(gl.r,gl.g,gl.b,1-Smooth(0.25f,1.8f,h)); uv0[i]=new Vector2(0.5f,0.5f)-F2[i]/1200f; trl[i]=ft; rug[i]=new Vector4(F2[i].x,F2[i].y,EDGE[i]>=99?99:EDGE[i]*1.1f/0.09f,ALONG[i]);
 var o=V[i]+nrm[i]*0.3f+Vector3.up*0.05f; var d=lantern-o; float vis=Physics.Raycast(o,d.normalized,d.magnitude-5)?0:1; shade[i]=new Vector2(vis,Mathf.Lerp(0.75f,1f,Smooth(0,1.2f,h))); }
Physics.queriesHitBackfaces=bf;
foreach(var gr in grids){ int b0=gr[0],NC=gr[1],NR=gr[2]; for(int ci=0;ci<NC;ci++) for(int r=0;r<NR;r++){ int i=b0+ci*NR+r; int ia=b0+Mathf.Min(ci+1,NC-1)*NR+r, ib=b0+Mathf.Max(ci-1,0)*NR+r, ja=b0+ci*NR+Mathf.Min(r+1,NR-1), jb=b0+ci*NR+Mathf.Max(r-1,0);
 Vector3 dWu=V[ia]-V[ib], dWv=V[ja]-V[jb]; Vector2 dFu=F2[ia]-F2[ib], dFv=F2[ja]-F2[jb]; float det=dFu.x*dFv.y-dFu.y*dFv.x; if(Mathf.Abs(det)<1e-6f){ tan[i]=new Vector4(1,0,0,1); continue; }
 Vector3 tx=(dWu*dFv.y-dWv*dFu.y)/det, tz=(-dWu*dFv.x+dWv*dFu.x)/det; tx.Normalize(); float w=Vector3.Dot(Vector3.Cross(tx,nrm[i]),tz)>=0?1:-1; tan[i]=new Vector4(tx.x,tx.y,tx.z,w); } }
mesh.colors=cols; mesh.uv=uv0; mesh.SetUVs(2,trl); mesh.SetUVs(3,rug); mesh.SetUVs(4,shade); mesh.tangents=tan; mesh.RecalculateBounds(); EditorUtility.SetDirty(mesh);
var rmesh=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/PinkHillZone/Buildings/Models/LoomTreeRock.asset"); rmesh.Clear(); var sorted=new System.Collections.Generic.List<float>(RL); sorted.Sort(); float L95=sorted[(int)(sorted.Count*0.95f)];
var rv=new Vector3[RV.Count]; var rc=new Color[RV.Count]; for(int i=0;i<RV.Count;i++){ rv[i]=RV[i]-origin; rc[i]=new Color(Mathf.Clamp01(0.22f+0.85f*RL[i]/L95)*0.8f,0,0,1); }
for(int i=0;i<RT.Count;i+=3){ var n=Vector3.Cross(RV[RT[i+1]]-RV[RT[i]],RV[RT[i+2]]-RV[RT[i]]); if(n.y<0){ int x=RT[i+1]; RT[i+1]=RT[i+2]; RT[i+2]=x; } }
rmesh.vertices=rv; rmesh.SetTriangles(RT,0); rmesh.colors=rc; rmesh.RecalculateNormals(); rmesh.RecalculateBounds(); EditorUtility.SetDirty(rmesh); AssetDatabase.SaveAssets();
var tree=GameObject.Find("Island Buildings/Giant Loom Banyan").transform;
GameObject Make(string name,Mesh me,string mat){ var g=new GameObject(name); g.transform.SetParent(tree,false); g.transform.position=origin; g.transform.rotation=Quaternion.identity; g.transform.localScale=Vector3.one; g.AddComponent<MeshFilter>().sharedMesh=me; var mr=g.AddComponent<MeshRenderer>(); mr.sharedMaterial=AssetDatabase.LoadAssetAtPath<Material>(mat); mr.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off; mr.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off; mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off; return g; }
var lift=Make("Lifted rug under the cloths",mesh,"Assets/PinkHillZone/Rug/RugLift.mat"); lift.AddComponent<MeshCollider>().sharedMesh=mesh;
Make("Rock under the cloths",rmesh,"Assets/PinkHillZone/Island/IslandRock.mat");
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(lift.scene);
UnityEngine.Object.DestroyImmediate(gco); UnityEngine.Object.DestroyImmediate(lmT);
return "verts "+nv;