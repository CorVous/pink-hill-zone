try{
var sc=UnityEngine.SceneManagement.SceneManager.GetActiveScene();
var skip=new HashSet<Renderer>();foreach(var g in Resources.FindObjectsOfTypeAll<LODGroup>()){if(g.gameObject.scene!=sc)continue;var L=g.GetLODs();for(int i=1;i<L.Length;i++)foreach(var r in L[i].renderers)if(r!=null)skip.Add(r);foreach(var r in L[0].renderers)if(r!=null)skip.Remove(r);}
var rs=Resources.FindObjectsOfTypeAll<MeshRenderer>().Where(r=>r.gameObject.scene==sc&&r.enabled&&r.gameObject.activeInHierarchy&&!skip.Contains(r)&&r.gameObject.tag!="EditorOnly"&&r.transform.root.name!="Pink Forest"&&r.transform.root.name!="Hill Groves"&&!r.transform.root.name.Contains("Fog")).ToArray();
var dir=@"WORKDIR\";
var meta=new System.Text.StringBuilder();long tris=0;
using(var bw=new System.IO.BinaryWriter(System.IO.File.Create(dir+"tris.bin"))){
for(int ri=0;ri<rs.Length;ri++){var r=rs[ri];var mf=r.GetComponent<MeshFilter>();if(mf==null||mf.sharedMesh==null)continue;var m=mf.sharedMesh;Vector3[] v;int[][] subs;using(var da=Mesh.AcquireReadOnlyMeshData(m)){var d=da[0];var na=new Unity.Collections.NativeArray<Vector3>(d.vertexCount,Unity.Collections.Allocator.Temp);d.GetVertices(na);v=na.ToArray();na.Dispose();subs=new int[d.subMeshCount][];for(int q=0;q<d.subMeshCount;q++){var sd=d.GetSubMesh(q);if(sd.topology!=MeshTopology.Triangles){subs[q]=new int[0];continue;}var ia=new Unity.Collections.NativeArray<int>(sd.indexCount,Unity.Collections.Allocator.Temp);d.GetIndices(ia,q);subs[q]=ia.ToArray();ia.Dispose();}}
 var M=r.localToWorldMatrix;var w=new Vector3[v.Length];for(int i=0;i<v.Length;i++)w[i]=M.MultiplyPoint3x4(v[i]);
 var path=r.transform.name;var t=r.transform.parent;int depth=0;while(t!=null&&depth<9){path=t.name+"/"+path;t=t.parent;depth++;}
 var mats=r.sharedMaterials;
 for(int sm=0;sm<subs.Length;sm++){var mat=sm<mats.Length?mats[sm]:null;string cull=mat!=null&&mat.HasProperty("_Cull")?mat.GetFloat("_Cull").ToString():"-";
  meta.Append(ri+"\t"+sm+"\t"+path+"\t"+(mat?mat.name:"null")+"\t"+(mat?mat.shader.name:"null")+"\t"+(mat?mat.renderQueue:0)+"\t"+cull+"\t"+r.gameObject.layer+"\n");
  var ix=subs[sm];
  for(int k=0;k<ix.Length;k+=3){bw.Write(ri);bw.Write(sm);for(int j=0;j<3;j++){var p=w[ix[k+j]];bw.Write(p.x);bw.Write(p.y);bw.Write(p.z);}tris++;}}}
}
System.IO.File.WriteAllText(dir+"meta.tsv",meta.ToString());System.IO.File.WriteAllLines(dir+"ids.txt",rs.Select(r=>r.GetInstanceID().ToString()).ToArray());
var ter=Resources.FindObjectsOfTypeAll<Terrain>().Where(x=>x.gameObject.scene==sc&&x.gameObject.activeInHierarchy).Count();
return "renderers "+rs.Length+" tris "+tris+" skippedLOD "+skip.Count+" terrains "+ter;}catch(System.Exception e){return e.ToString();}
