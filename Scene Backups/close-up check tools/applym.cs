var dir=@"WORKDIR\";
var rs=System.IO.File.ReadAllLines(dir+"ids.txt").Select(s=>EditorUtility.InstanceIDToObject(int.Parse(s)) as MeshRenderer).ToArray();
var by=new Dictionary<int,List<float[]>>();using(var b=new System.IO.BinaryReader(System.IO.File.OpenRead(dir+"@F@"))){int n=b.ReadInt32();for(int i=0;i<n;i++){int r=b.ReadInt32();var f=new float[11];f[0]=b.ReadInt32();f[1]=b.ReadInt32();for(int k=0;k<9;k++)f[2+k]=b.ReadSingle();List<float[]> L;if(!by.TryGetValue(r,out L))by[r]=L=new List<float[]>();L.Add(f);}}
var used=new Dictionary<Mesh,int>();foreach(var r in rs){var m=r.GetComponent<MeshFilter>().sharedMesh;if(m)used[m]=used.ContainsKey(m)?used[m]+1:1;}
int nv=0,nm=0,bad=0;var sb="";
foreach(var kv in by){var r=rs[kv.Key];var m=r.GetComponent<MeshFilter>().sharedMesh;if(used[m]>1){sb+="shared "+m.name+"\n";continue;}var v=m.vertices;var o=new Vector3[v.Length];var W=r.transform.worldToLocalMatrix;var tr=new int[m.subMeshCount][];for(int s=0;s<tr.Length;s++)tr[s]=m.GetTriangles(s);
 foreach(var f in kv.Value){for(int k=0;k<3;k++){int vi=tr[(int)f[0]][(int)f[1]*3+k];o[vi]=new Vector3(f[2+k*3],f[3+k*3],f[4+k*3]);}}
 for(int i=0;i<v.Length;i++)if(o[i]!=Vector3.zero){v[i]+=W.MultiplyVector(o[i]);nv++;}m.vertices=v;m.RecalculateBounds();EditorUtility.SetDirty(m);nm++;}
return "meshes "+nm+" verts "+nv+"\n"+sb;
