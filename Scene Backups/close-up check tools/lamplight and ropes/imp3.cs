// swaps in full vertex/index data: DIR folder of <key>.bin, IDX base/index.tsv
var dir=@"WORKDIR\th\";int nm=0;long nt=0;var bad="";var sw=System.Diagnostics.Stopwatch.StartNew();
var used=new Dictionary<Mesh,int>();foreach(var f in Resources.FindObjectsOfTypeAll<MeshFilter>())if(f.gameObject.scene.IsValid()&&f.sharedMesh)used[f.sharedMesh]=used.ContainsKey(f.sharedMesh)?used[f.sharedMesh]+1:1;
foreach(var ln in System.IO.File.ReadAllLines(dir+@"@IDX@\index.tsv")){var c=ln.Split('\t');var p=dir+@"@DIR@\"+c[0]+".bin";if(!System.IO.File.Exists(p))continue;var m=EditorUtility.InstanceIDToObject(int.Parse(c[1])) as Mesh;if(!m||m.name!=c[2]||!AssetDatabase.GetAssetPath(m).EndsWith(".asset")){bad+="gone "+c[0]+" ";continue;}if(used[m]>1){bad+="shared "+c[0]+" ";continue;}
 var b=System.IO.File.ReadAllBytes(p);int nv=System.BitConverter.ToInt32(b,0),ni=System.BitConverter.ToInt32(b,4);int st=m.GetVertexBufferStride(0);if(b.Length!=8+nv*st+ni*4||m.subMeshCount!=1||m.vertexBufferCount!=1){bad+="size "+c[0]+" ";continue;}
 var at=m.GetVertexAttributes();var T=new int[ni];System.Buffer.BlockCopy(b,8+nv*st,T,0,ni*4);var fl=UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds|UnityEngine.Rendering.MeshUpdateFlags.DontValidateIndices;
 m.SetTriangles(new int[0],0,false);m.SetVertexBufferParams(nv,at);m.SetVertexBufferData(b,8,0,nv*st,0,fl);if(nv>65535)m.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;m.SetTriangles(T,0,false);m.RecalculateBounds();EditorUtility.SetDirty(m);nm++;nt+=ni/3;}
return nm+" meshes "+nt+" tris "+bad+sw.ElapsedMilliseconds+"ms";
