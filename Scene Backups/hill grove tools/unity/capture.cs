string G="Assets/PinkHillZone/Forest/Game/"; string O=@"C:/Users/qsjjt/AppData/Local/Temp/claude/s/547030442664/scratchpad/imp/"; System.IO.Directory.CreateDirectory(O); var sb=new System.Text.StringBuilder();

foreach(var n in new[]{"Parasol","LaceParasol","NetCanopy","Bristlecone","SkeinParasol","YarnColumn","KnotTree","LoomBanyan"}){
 var p=AssetDatabase.LoadAssetAtPath<GameObject>(G+"Prefabs/"+n+".prefab"); var t=p.transform.Find(n+"_LOD0"); var mesh=t.GetComponent<MeshFilter>().sharedMesh; var src=t.GetComponent<MeshRenderer>().sharedMaterials;
 var b=mesh.bounds; float R=Mathf.Sqrt(Mathf.Pow(Mathf.Max(-b.min.x,b.max.x),2)+Mathf.Pow(Mathf.Max(-b.min.z,b.max.z),2))*.9f; 
 // exact radius from vertices (FBX not readable at runtime but is in editor)
 float r2=0; foreach(var v in mesh.vertices) r2=Mathf.Max(r2,v.x*v.x+v.z*v.z); R=Mathf.Sqrt(r2)*1.04f; float y0=b.min.y-.1f,y1=b.max.y+.25f;
 int cw=512, ch=512, ss=3; int W=cw*ss,H=ch*ss;
 var mats=new Material[src.Length]; for(int i=0;i<src.Length;i++){mats[i]=new Material(src[i]); mats[i].SetFloat("_ColorVariation",0); if(mats[i].HasProperty("_WindStrength")) mats[i].SetFloat("_WindStrength",0);}
 var g0=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB); var g1=new RenderTexture(W,H,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear); var g2=new RenderTexture(W,H,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear); var g3=new RenderTexture(W,H,0,RenderTextureFormat.ARGBHalf); foreach(var g in new[]{g0,g1,g2,g3}) g.Create();
 for(int v=0;v<8;v++){ float a=v*Mathf.PI/4; var d=new Vector3(Mathf.Sin(a),0,Mathf.Cos(a)); var camM=Matrix4x4.TRS(d*60,Quaternion.LookRotation(-d,Vector3.up),new Vector3(1,1,-1)).inverse; var proj=Matrix4x4.Ortho(-R,R,y0,y1,1,120);
  var cmd=new UnityEngine.Rendering.CommandBuffer(); cmd.SetRenderTarget(new UnityEngine.Rendering.RenderTargetIdentifier[]{g0,g1,g2,g3},g0); cmd.ClearRenderTarget(true,true,Color.clear); cmd.SetViewProjectionMatrices(camM,proj); cmd.SetGlobalVector("_WorldSpaceCameraPos",d*60);
  for(int s=0;s<mesh.subMeshCount;s++){int pass=mats[s].FindPass("DEFERRED"); if(v==0) sb.AppendLine(n+" sub"+s+" "+mats[s].name+" pass "+pass); cmd.DrawMesh(mesh,Matrix4x4.identity,mats[s],s,pass);}
  Graphics.ExecuteCommandBuffer(cmd); cmd.Release();
  foreach(var k in new[]{0,2}){ var rt=k==0?g0:g2; RenderTexture.active=rt; var tx=new Texture2D(W,H,TextureFormat.RGBA32,false,k!=0); tx.ReadPixels(new Rect(0,0,W,H),0,0); tx.Apply(); System.IO.File.WriteAllBytes(O+n+"_"+v+"_"+(k==0?"c":"n")+".png",tx.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(tx);} RenderTexture.active=null; }
 foreach(var g in new[]{g0,g1,g2,g3}){g.Release();UnityEngine.Object.DestroyImmediate(g);} foreach(var m in mats) UnityEngine.Object.DestroyImmediate(m);
 System.IO.File.WriteAllText(O+n+".txt",R.ToString("R")+" "+y0.ToString("R")+" "+y1.ToString("R")+" "+cw+" "+ch); sb.AppendLine(n+" R "+R+" y "+y0+".."+y1);
}
return sb.ToString();
