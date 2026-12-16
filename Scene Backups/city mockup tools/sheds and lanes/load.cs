var ci=System.Globalization.CultureInfo.InvariantCulture;var R=@"WORK/sd/";var sb=new System.Text.StringBuilder();
var bh=GameObject.Find("Bundle Hall").GetComponentInChildren<LODGroup>();var wood=bh.GetLODs()[0].renderers.First(r=>r.name.StartsWith("wood")).sharedMaterial;var plant=AssetDatabase.LoadAssetAtPath<Material>("Assets/PinkHillZone/Buildings/Materials/WovenPlant.mat");var rug=AssetDatabase.LoadAssetAtPath<Material>("Assets/PinkHillZone/Rug/RugLift.mat");

var names=System.IO.File.ReadAllLines(R+"names_u.txt").Select(l=>l.Split('|')).ToDictionary(a=>int.Parse(a[0]));var city=GameObject.Find("Thrum");var only=new[]{@LIST@};
string D="",AP="",hn="";Dictionary<string,Mesh> have=null;bool first=false;System.Func<string,string,Mesh> Load=null;
Load=(f,kind)=>{
 using(var r=new System.IO.BinaryReader(System.IO.File.OpenRead(D+f+".bin"))){
  int nv=r.ReadInt32(),w=r.ReadInt32(),ni=r.ReadInt32();var by=r.ReadBytes(nv*w*4);var a=new float[nv*w];System.Buffer.BlockCopy(by,0,a,0,by.Length);var T=new int[ni];by=r.ReadBytes(ni*4);System.Buffer.BlockCopy(by,0,T,0,by.Length);
  string n=hn+" "+f;Mesh m;bool isNew=!have.TryGetValue(n,out m);if(isNew)m=new Mesh{name=n};m.Clear();m.indexFormat=nv>65535?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16;
  var V=new Vector3[nv];for(int i=0;i<nv;i++)V[i]=new Vector3(a[i*w],a[i*w+1],a[i*w+2]);m.vertices=V;
  if(kind!="col"){var N=new Vector3[nv];for(int i=0;i<nv;i++)N[i]=new Vector3(a[i*w+3],a[i*w+4],a[i*w+5]);m.normals=N;}
  if(kind=="yarn"){var U=new Vector2[nv];var L=new Vector2[nv];var C=new Color32[nv];for(int i=0;i<nv;i++){int o=i*w+6;U[i]=new Vector2(a[o],a[o+1]);L[i]=new Vector2(a[o+2],a[o+3]);C[i]=new Color(a[o+4],a[o+5],a[o+6],a[o+7]);}m.uv=U;m.uv2=L;m.colors32=C;}
  if(kind=="rug"){var Tg=new Vector4[nv];var U=new Vector2[nv];var T2=new Vector3[nv];var R3=new Vector4[nv];var S4=new Vector2[nv];var C=new Color[nv];for(int i=0;i<nv;i++){int o=i*w+6;Tg[i]=new Vector4(a[o],a[o+1],a[o+2],a[o+3]);U[i]=new Vector2(a[o+4],a[o+5]);T2[i]=new Vector3(a[o+6],a[o+7],a[o+8]);R3[i]=new Vector4(a[o+9],a[o+10],a[o+11],a[o+12]);S4[i]=new Vector2(a[o+13],a[o+14]);C[i]=new Color(1,1,1,0);}m.tangents=Tg;m.uv=U;m.SetUVs(2,T2);m.SetUVs(3,R3);m.SetUVs(4,S4);m.colors=C;}
  m.triangles=T;if(kind=="yarn")m.RecalculateTangents();m.RecalculateBounds();MeshUtility.Optimize(m);
  if(isNew){if(first){{AssetDatabase.CreateAsset(m,AP);};first=false;}else AssetDatabase.AddObjectToAsset(m,AP);}EditorUtility.SetDirty(m);return m;}};

AssetDatabase.StartAssetEditing();try{
foreach(var n in only){D=R+"out/"+n+"/";hn=names[n][1];AP="Assets/PinkHillZone/City/Models/Sheds/"+System.Text.RegularExpressions.Regex.Replace(hn,"[^A-Za-z0-9]","")+".asset";have=AssetDatabase.LoadAllAssetsAtPath(AP).OfType<Mesh>().ToDictionary(m=>m.name);first=have.Count==0;
 var at=System.IO.File.ReadAllLines(D+"at.txt")[0].Split(' ').Select(v=>float.Parse(v,ci)).ToArray();
 var qn=names[n][2].Substring(2);var qt=city.transform.Find(qn);if(!qt){qt=new GameObject(qn).transform;qt.SetParent(city.transform,false);}
 var sh=qt.Find("Sheds");if(!sh){sh=new GameObject("Sheds").transform;sh.SetParent(qt,false);}qt=sh;string gn=names[n][3];var t0=qt.Find(gn);var go=t0?t0.gameObject:new GameObject(gn);go.transform.SetParent(qt,false);go.transform.SetPositionAndRotation(new Vector3(at[0],at[1],at[2]),Quaternion.Euler(0,at[3],0));
 var lg=go.GetComponent<LODGroup>();if(!lg)lg=go.AddComponent<LODGroup>();var hs=new[]{.5f,.14f,.005f};var lods=new LOD[3];string tr="";
 for(int k=0;k<3;k++){var rs=new List<Renderer>();int c3=0;foreach(var g in new[]{"wood","plant","rug"}){string nm=g+" LOD"+k;var c=go.transform.Find(nm);if(!System.IO.File.Exists(D+g+k+".bin")){if(c)UnityEngine.Object.DestroyImmediate(c.gameObject);continue;}var m=Load(g+k,g=="rug"?"rug":"yarn");var o=c?c.gameObject:new GameObject(nm);o.transform.SetParent(go.transform,false);var mf=o.GetComponent<MeshFilter>();if(!mf)mf=o.AddComponent<MeshFilter>();mf.sharedMesh=m;var mr=o.GetComponent<MeshRenderer>();if(!mr)mr=o.AddComponent<MeshRenderer>();mr.sharedMaterial=g=="wood"?wood:g=="plant"?plant:rug;mr.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;mr.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;rs.Add(mr);c3+=(int)m.GetIndexCount(0)/3;}lods[k]=new LOD(hs[k],rs.ToArray());tr+=c3+" ";}
 lg.SetLODs(lods);lg.fadeMode=bh.fadeMode;lg.animateCrossFading=bh.animateCrossFading;lg.RecalculateBounds();
 {var m=Load("col","col");var c=go.transform.Find("Collider (floors, walls, things)");var o=c?c.gameObject:new GameObject("Collider (floors, walls, things)");o.transform.SetParent(go.transform,false);var mc=o.GetComponent<MeshCollider>();if(!mc)mc=o.AddComponent<MeshCollider>();mc.sharedMesh=null;mc.sharedMesh=m;}
 sb.AppendLine(gn+" "+tr+" size "+lg.size.ToString("F1"));}
}finally{AssetDatabase.StopAssetEditing();}
AssetDatabase.SaveAssets();Physics.SyncTransforms();UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(city.scene);return sb.ToString();
