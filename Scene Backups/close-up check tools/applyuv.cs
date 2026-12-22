var dir=@"WORKDIR\";bool dry="@DRY@"=="1";
var ids=System.IO.File.ReadAllLines(dir+"ids.txt");var by=new Dictionary<int,List<float[]>>();
using(var b=new System.IO.BinaryReader(System.IO.File.OpenRead(dir+"uvsel.bin"))){int n=b.ReadInt32();for(int i=0;i<n;i++){int r=b.ReadInt32();var f=new float[]{b.ReadInt32(),b.ReadInt32(),b.ReadSingle(),b.ReadSingle()};if(!by.ContainsKey(r))by[r]=new List<float[]>();by[r].Add(f);}}
var used=new Dictionary<Mesh,int>();foreach(var s in ids){var R=EditorUtility.InstanceIDToObject(int.Parse(s)) as MeshRenderer;var m=R.GetComponent<MeshFilter>().sharedMesh;if(m)used[m]=used.ContainsKey(m)?used[m]+1:1;}
int nm=0,nv=0,conf=0,skip=0;var sb="";foreach(var kv in by){var m=(EditorUtility.InstanceIDToObject(int.Parse(ids[kv.Key])) as MeshRenderer).GetComponent<MeshFilter>().sharedMesh;if(used[m]>1){sb+="shared "+m.name+"\n";continue;}
 var a=m.GetVertexAttributes().First(x=>x.attribute==UnityEngine.Rendering.VertexAttribute.TexCoord0);if(a.format!=UnityEngine.Rendering.VertexAttributeFormat.Float32){sb+="format "+a.format+" "+m.name+"\n";continue;}
 int st=a.stream,sd=m.GetVertexBufferStride(st),of=m.GetVertexAttributeOffset(a.attribute);byte[] d;using(var da=Mesh.AcquireReadOnlyMeshData(m))d=da[0].GetVertexData<byte>(st).ToArray();
 var tr=new int[m.subMeshCount][];for(int s=0;s<tr.Length;s++)tr[s]=m.GetTriangles(s);
 var nu=new Dictionary<int,Vector2>();var mv=new HashSet<long>();var bad=new HashSet<int>();foreach(var f in kv.Value){int i=tr[(int)f[0]][(int)f[1]];mv.Add(((long)f[0]<<32)|(long)f[1]);var w=new Vector2(f[2],f[3]);Vector2 o;if(nu.TryGetValue(i,out o)&&(o-w).magnitude>.01f)bad.Add(i);nu[i]=w;}
 for(int s=0;s<tr.Length;s++)for(int c=0;c<tr[s].Length;c++)if(nu.ContainsKey(tr[s][c])&&!mv.Contains(((long)s<<32)|(long)c))bad.Add(tr[s][c]);
 var par=new Dictionary<int,int>();System.Func<int,int> fd=null;fd=x=>{while(par[x]!=x){par[x]=par[par[x]];x=par[x];}return x;};foreach(var k in nu.Keys)par[k]=k;
 for(int j=0;j<kv.Value.Count;j+=3){int i0=tr[(int)kv.Value[j][0]][(int)kv.Value[j][1]];for(int e=1;e<3;e++){int i1=tr[(int)kv.Value[j+e][0]][(int)kv.Value[j+e][1]];par[fd(i0)]=fd(i1);}}
 var br=new HashSet<int>(bad.Select(x=>fd(x)));foreach(var k in nu.Keys)if(br.Contains(fd(k)))bad.Add(k);
 conf+=bad.Count;if(bad.Count>0){skip++;if(sb.Length<600)sb+="conflict "+bad.Count+"/"+nu.Count+" "+m.name+"\n";}
 if(dry)continue;
 foreach(var q in nu){if(bad.Contains(q.Key))continue;int o=q.Key*sd+of;System.Buffer.BlockCopy(System.BitConverter.GetBytes(q.Value.x),0,d,o,4);System.Buffer.BlockCopy(System.BitConverter.GetBytes(q.Value.y),0,d,o+4,4);nv++;}
 m.SetVertexBufferData(d,0,0,d.Length,st);EditorUtility.SetDirty(m);nm++;}
return "meshes "+nm+" verts "+nv+" conflicts "+conf+" in "+skip+"\n"+sb;
