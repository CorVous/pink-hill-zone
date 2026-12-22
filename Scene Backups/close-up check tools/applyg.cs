var dir=@"WORKDIR\";
var rs=System.IO.File.ReadAllLines(dir+"ids.txt").Select(s=>EditorUtility.InstanceIDToObject(int.Parse(s)) as MeshRenderer).ToArray();
var by=new Dictionary<int,List<float[]>>();using(var b=new System.IO.BinaryReader(System.IO.File.OpenRead(dir+"@F@"))){int n=b.ReadInt32();for(int i=0;i<n;i++){int r=b.ReadInt32();var f=new float[29];f[0]=b.ReadInt32();f[1]=b.ReadInt32();for(int k=0;k<27;k++)f[2+k]=b.ReadSingle();List<float[]> L;if(!by.TryGetValue(r,out L))by[r]=L=new List<float[]>();L.Add(f);}}
var del=new Dictionary<int,HashSet<long>>();if("@D@".EndsWith(".bin"))using(var b=new System.IO.BinaryReader(System.IO.File.OpenRead(dir+"@D@"))){int n=b.ReadInt32();for(int i=0;i<n;i++){int r=b.ReadInt32();long k=b.ReadInt32()*100000000L+b.ReadInt32();if(!del.ContainsKey(r))del[r]=new HashSet<long>();del[r].Add(k);}}
var used=new Dictionary<Mesh,int>();foreach(var r in rs){var m=r.GetComponent<MeshFilter>().sharedMesh;if(m)used[m]=used.ContainsKey(m)?used[m]+1:1;}
int nm=0,nt=0,nd=0;var sb="";
foreach(var ri in by.Keys.Union(del.Keys).ToArray()){var r=rs[ri];var m=r.GetComponent<MeshFilter>().sharedMesh;if(used[m]>1||!AssetDatabase.GetAssetPath(m).EndsWith(".asset")){sb+="skip "+m.name+"\n";continue;}
 var W=r.transform.worldToLocalMatrix;var Wn=r.transform.localToWorldMatrix.transpose;var at=m.GetVertexAttributes();int ns=m.vertexBufferCount;var st=new List<byte>[ns];var stride=new int[ns];int sc=m.subMeshCount;var tr=new List<int>[sc];for(int s=0;s<sc;s++){tr[s]=new List<int>();m.GetTriangles(tr[s],s);}
 using(var da=Mesh.AcquireReadOnlyMeshData(m)){for(int s=0;s<ns;s++){stride[s]=m.GetVertexBufferStride(s);var a=da[0].GetVertexData<byte>(s);st[s]=new List<byte>(a.ToArray());}}
 int vc=m.vertexCount;var off=at.Select(a=>m.GetVertexAttributeOffset(a.attribute)).ToArray();var src=st.Select(x=>x.ToArray()).ToArray();
 List<float[]> A;if(!by.TryGetValue(ri,out A))A=new List<float[]>();
 foreach(var f in A){int s=(int)f[0],p=(int)f[1]*3;var q=new[]{tr[s][p],tr[s][p+1],tr[s][p+2]};
  for(int k=0;k<3;k++){var w=new[]{f[11+k*3],f[12+k*3],f[13+k*3]};
   var row=new byte[ns][];for(int z=0;z<ns;z++){row[z]=new byte[stride[z]];System.Buffer.BlockCopy(src[z],q[0]*stride[z],row[z],0,stride[z]);}
   for(int ai=0;ai<at.Length;ai++){var a=at[ai];int z=a.stream,o=off[ai],D=a.dimension;var val=new float[D];int sz=a.format==UnityEngine.Rendering.VertexAttributeFormat.Float32?4:a.format==UnityEngine.Rendering.VertexAttributeFormat.Float16?2:a.format==UnityEngine.Rendering.VertexAttributeFormat.UNorm8?1:0;if(sz==0){sb+="format "+a.format;continue;}
    for(int j=0;j<3;j++){int bo=q[j]*stride[z]+o;for(int d=0;d<D;d++)val[d]+=w[j]*(sz==4?System.BitConverter.ToSingle(src[z],bo+d*4):sz==2?Mathf.HalfToFloat(System.BitConverter.ToUInt16(src[z],bo+d*2)):src[z][bo+d]/255f);}
    if(a.attribute==UnityEngine.Rendering.VertexAttribute.Position&&!float.IsNaN(f[2+k*3])){var x=W.MultiplyPoint3x4(new Vector3(f[2+k*3],f[3+k*3],f[4+k*3]));val[0]=x.x;val[1]=x.y;val[2]=x.z;}
    if(a.attribute==UnityEngine.Rendering.VertexAttribute.Normal){var x=float.IsInfinity(f[20+k*3])?-new Vector3(val[0],val[1],val[2]).normalized:float.IsNaN(f[20+k*3])?new Vector3(val[0],val[1],val[2]).normalized:Wn.MultiplyVector(new Vector3(f[20+k*3],f[21+k*3],f[22+k*3])).normalized;val[0]=x.x;val[1]=x.y;val[2]=x.z;}
    if(a.attribute==UnityEngine.Rendering.VertexAttribute.Tangent){var x=new Vector3(val[0],val[1],val[2]).normalized;val[0]=x.x;val[1]=x.y;val[2]=x.z;val[3]=val[3]<0?-1:1;}
    for(int d=0;d<D;d++){if(sz==1){row[z][o+d]=(byte)Mathf.Clamp(Mathf.RoundToInt(val[d]*255f),0,255);continue;}var by2=sz==4?System.BitConverter.GetBytes(val[d]):System.BitConverter.GetBytes(Mathf.FloatToHalf(val[d]));System.Buffer.BlockCopy(by2,0,row[z],o+d*sz,sz);}}
   for(int z=0;z<ns;z++)st[z].AddRange(row[z]);tr[s].Add(vc++);}nt++;}
 HashSet<long> X;if(del.TryGetValue(ri,out X))for(int s=0;s<sc;s++){var t=new List<int>(tr[s].Count);for(int p=0;p<tr[s].Count/3;p++){if(X.Contains(s*100000000L+p)){nd++;continue;}t.Add(tr[s][p*3]);t.Add(tr[s][p*3+1]);t.Add(tr[s][p*3+2]);}tr[s]=t;}
 // drop unused vertices
 if(X!=null){var map=new int[vc];for(int i=0;i<vc;i++)map[i]=-1;int c=0;foreach(var t in tr)for(int i=0;i<t.Count;i++){if(map[t[i]]<0)map[t[i]]=0;}for(int i=0;i<vc;i++)if(map[i]==0)map[i]=c++;for(int z=0;z<ns;z++){var o=st[z].ToArray();var q=new byte[c*stride[z]];for(int i=0;i<vc;i++)if(map[i]>=0)System.Buffer.BlockCopy(o,i*stride[z],q,map[i]*stride[z],stride[z]);st[z]=new List<byte>(q);}foreach(var t in tr)for(int i=0;i<t.Count;i++)t[i]=map[t[i]];vc=c;}
 var fl=UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds|UnityEngine.Rendering.MeshUpdateFlags.DontValidateIndices;
 for(int s=0;s<sc;s++)m.SetTriangles(new int[0],s,false);
 m.SetVertexBufferParams(vc,at);for(int z=0;z<ns;z++){var a=st[z].ToArray();m.SetVertexBufferData(a,0,0,a.Length,z,fl);}
 if(vc>65535)m.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
 for(int s=0;s<sc;s++)m.SetTriangles(tr[s],s,false);m.RecalculateBounds();EditorUtility.SetDirty(m);nm++;}
return "meshes "+nm+" added "+nt+" removed "+nd+"\n"+sb;
