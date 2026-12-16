string D=@"C:/pinkhill_work/rug_lods/m/";
System.Func<string,UnityEngine.Mesh,UnityEngine.Transform,string,UnityEngine.Mesh> Build=(file,src,tr,name)=>{
 var rd=new System.IO.BinaryReader(System.IO.File.OpenRead(D+file));int nv=rd.ReadInt32(),nt=rd.ReadInt32();var id=new int[nv];var P=new UnityEngine.Vector3[nv];var N=new UnityEngine.Vector3[nv];for(int i=0;i<nv;i++)id[i]=rd.ReadInt32();for(int i=0;i<nv;i++)P[i]=tr.InverseTransformPoint(new UnityEngine.Vector3(rd.ReadSingle(),rd.ReadSingle(),rd.ReadSingle()));for(int i=0;i<nv;i++)N[i]=tr.InverseTransformDirection(new UnityEngine.Vector3(rd.ReadSingle(),rd.ReadSingle(),rd.ReadSingle())).normalized;var T=new int[nt];for(int i=0;i<nt;i++)T[i]=rd.ReadInt32();rd.Close();
 var at=src.GetVertexAttributes();var m=new UnityEngine.Mesh();m.name=name;m.SetVertexBufferParams(nv,at);
 using(var da=UnityEngine.Mesh.AcquireReadOnlyMeshData(src)){var md=da[0];for(int s=0;s<src.vertexBufferCount;s++){int st=src.GetVertexBufferStride(s);var a=md.GetVertexData<byte>(s);var o=new byte[nv*st];for(int i=0;i<nv;i++)for(int b=0;b<st;b++)o[i*st+b]=a[id[i]*st+b];
  foreach(var q in at){if(q.stream!=s)continue;bool p=q.attribute==UnityEngine.Rendering.VertexAttribute.Position,n=q.attribute==UnityEngine.Rendering.VertexAttribute.Normal;if(!p&&!n)continue;if(q.format!=UnityEngine.Rendering.VertexAttributeFormat.Float32)throw new System.Exception("format "+q.format);int off=src.GetVertexAttributeOffset(q.attribute);for(int i=0;i<nv;i++){var v=p?P[i]:N[i];System.BitConverter.GetBytes(v.x).CopyTo(o,i*st+off);System.BitConverter.GetBytes(v.y).CopyTo(o,i*st+off+4);System.BitConverter.GetBytes(v.z).CopyTo(o,i*st+off+8);}}
  m.SetVertexBufferData(o,0,0,o.Length,s);}}
 m.indexFormat=nv>65000?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16;m.SetTriangles(T,0);m.RecalculateBounds();return m;};
string AP="Assets/PinkHillZone/Rug/RugLODs.asset";if(System.IO.File.Exists(AP))return "exists already";
var sb=new System.Text.StringBuilder();UnityEngine.Mesh first=null;
System.Action<UnityEngine.Mesh> Keep=m=>{if(first==null){first=m;UnityEditor.AssetDatabase.CreateAsset(m,AP);}else UnityEditor.AssetDatabase.AddObjectToAsset(m,AP);};
float t96=UnityEngine.Mathf.Tan(48*UnityEngine.Mathf.Deg2Rad),bias=2f;
foreach(var r in UnityEngine.Object.FindObjectsOfType<UnityEngine.MeshRenderer>(true)){if(!r.sharedMaterial||!r.sharedMaterial.shader.name.Contains("RugDrape"))continue;var f=r.GetComponent<UnityEngine.MeshFilter>();var src=f.sharedMesh;string n=src.name;if(n.Contains("Overhang")||n.Contains("Rolls"))continue;
 bool lift=n=="LoomTreeRugLift";var tr=r.transform;
 var L=new System.Collections.Generic.List<UnityEngine.Mesh>();for(int i=0;i<(lift?3:2);i++){var m=Build(lift?"lift_"+i+".msh":n+"_"+(i+1)+".msh",src,tr,n+"_LOD"+i);Keep(m);L.Add(m);}
 f.sharedMesh=L[0];var rs=new System.Collections.Generic.List<UnityEngine.Renderer>{r};
 for(int i=1;i<L.Count;i++){var g=new UnityEngine.GameObject("LOD"+i);g.transform.SetParent(tr,false);g.layer=tr.gameObject.layer;UnityEditor.GameObjectUtility.SetStaticEditorFlags(g,UnityEditor.GameObjectUtility.GetStaticEditorFlags(tr.gameObject));g.AddComponent<UnityEngine.MeshFilter>().sharedMesh=L[i];var q=g.AddComponent<UnityEngine.MeshRenderer>();UnityEditor.EditorUtility.CopySerialized(r,q);rs.Add(q);}
 var lg=tr.gameObject.AddComponent<UnityEngine.LODGroup>();var b=r.bounds;float half=b.extents.magnitude*.8f;var dist=lift?new float[]{55,140}:new float[]{half+45};
 var lods=new UnityEngine.LOD[L.Count];lg.SetLODs(System.Linq.Enumerable.ToArray(System.Linq.Enumerable.Select(rs,x=>new UnityEngine.LOD(.5f,new[]{x}))).Length>0?new[]{new UnityEngine.LOD(.5f,rs.ToArray())}:lods);lg.RecalculateBounds();float S=lg.size;
 for(int i=0;i<L.Count;i++){float h=i<dist.Length?S*bias/(2*dist[i]*t96):.0005f;lods[i]=new UnityEngine.LOD(UnityEngine.Mathf.Min(h,.95f-.01f*i),new[]{rs[i]});}
 lg.SetLODs(lods);lg.fadeMode=UnityEngine.LODFadeMode.None;lg.RecalculateBounds();
 if(lift){var c=r.GetComponent<UnityEngine.MeshCollider>();var m=Build("lift_col.msh",src,tr,"LoomTreeRugLift_Collider");Keep(m);c.sharedMesh=m;}
 sb.AppendLine(tr.name+" size "+S.ToString("F0")+" h "+lods[0].screenRelativeTransitionHeight.ToString("F2"));}
UnityEditor.AssetDatabase.SaveAssets();UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());return sb.ToString();
