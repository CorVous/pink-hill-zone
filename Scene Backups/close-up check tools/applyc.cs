var dir=@"WORKDIR\";
var rs=System.IO.File.ReadAllLines(dir+"ids.txt").Select(s=>EditorUtility.InstanceIDToObject(int.Parse(s)) as MeshRenderer).ToArray();
var by=new Dictionary<int,List<float[]>>();using(var b=new System.IO.BinaryReader(System.IO.File.OpenRead(dir+"@F@"))){int n=b.ReadInt32();for(int i=0;i<n;i++){int r=b.ReadInt32();var f=new float[]{b.ReadInt32(),b.ReadInt32(),b.ReadSingle()};if(!by.ContainsKey(r))by[r]=new List<float[]>();by[r].Add(f);}}
var used=new Dictionary<Mesh,int>();foreach(var r in rs){var m=r.GetComponent<MeshFilter>().sharedMesh;if(m)used[m]=used.ContainsKey(m)?used[m]+1:1;}
int nm=0,nv=0;var sb="";foreach(var kv in by){var m=rs[kv.Key].GetComponent<MeshFilter>().sharedMesh;if(used[m]>1){sb+="shared "+m.name+"\n";continue;}
 var a=m.GetVertexAttributes().First(x=>x.attribute==UnityEngine.Rendering.VertexAttribute.Color);if(a.format!=UnityEngine.Rendering.VertexAttributeFormat.UNorm8){sb+="format "+m.name+"\n";continue;}
 int st=a.stream,sd=m.GetVertexBufferStride(st),of=m.GetVertexAttributeOffset(a.attribute);byte[] d;using(var da=Mesh.AcquireReadOnlyMeshData(m))d=da[0].GetVertexData<byte>(st).ToArray();
 var tr=new int[m.subMeshCount][];for(int s=0;s<tr.Length;s++)tr[s]=m.GetTriangles(s);var sum=new Dictionary<int,Vector2>();foreach(var f in kv.Value){int i=tr[(int)f[0]][(int)f[1]];Vector2 q;sum.TryGetValue(i,out q);sum[i]=q+new Vector2(f[2],1);}
 foreach(var q in sum){float k=q.Value.x/q.Value.y;int o=q.Key*sd+of;float mx=Mathf.Max(d[o],Mathf.Max(d[o+1],d[o+2]));if(mx*k>255)k=255/mx;for(int c=0;c<3;c++)d[o+c]=(byte)Mathf.RoundToInt(d[o+c]*k);nv++;}
 m.SetVertexBufferData(d,0,0,d.Length,st);EditorUtility.SetDirty(m);nm++;}
return "meshes "+nm+" verts "+nv+"\n"+sb;
