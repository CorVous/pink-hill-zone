var sb=new System.Text.StringBuilder();
foreach(var v in new[]{new float[]{0,22,60,-60,30,320},new float[]{-124,24,270,-124,26,324},new float[]{150,30,-150,282,20,-366},new float[]{-178,4.5f,126,-314,40,134}}){
 var go=new UnityEngine.GameObject("pc");go.hideFlags=UnityEngine.HideFlags.HideAndDontSave;var cam=go.AddComponent<UnityEngine.Camera>();cam.enabled=false;cam.fieldOfView=96;cam.farClipPlane=2500;cam.aspect=.95f;
 cam.transform.position=new UnityEngine.Vector3(v[0],v[1],v[2]);cam.transform.LookAt(new UnityEngine.Vector3(v[3],v[4],v[5]));
 var fr=UnityEngine.GeometryUtility.CalculateFrustumPlanes(cam);var cp=cam.transform.position;float k=UnityEngine.QualitySettings.lodBias/(2*UnityEngine.Mathf.Tan(48*UnityEngine.Mathf.Deg2Rad));
 var skip=new System.Collections.Generic.HashSet<UnityEngine.Renderer>();
 foreach(var g in UnityEngine.Object.FindObjectsOfType<UnityEngine.LODGroup>()){var L=g.GetLODs();var s=g.transform.lossyScale;float sz=g.size*System.Math.Max(System.Math.Abs(s.x),System.Math.Max(System.Math.Abs(s.y),System.Math.Abs(s.z)));float h=sz*k/UnityEngine.Vector3.Distance(cp,g.transform.TransformPoint(g.localReferencePoint));int pick=-1;for(int i=0;i<L.Length;i++)if(h>=L[i].screenRelativeTransitionHeight){pick=i;break;}
  var keep=new System.Collections.Generic.HashSet<UnityEngine.Renderer>();if(pick>=0)foreach(var r in L[pick].renderers)if(r)keep.Add(r);foreach(var l in L)foreach(var r in l.renderers)if(r&&!keep.Contains(r))skip.Add(r);}
 var D=new System.Collections.Generic.SortedDictionary<string,long[]>();var U=new System.Collections.Generic.Dictionary<string,System.Collections.Generic.HashSet<string>>();
 foreach(var r in UnityEngine.Object.FindObjectsOfType<UnityEngine.MeshRenderer>()){if(!r.enabled||skip.Contains(r)||!UnityEngine.GeometryUtility.TestPlanesAABB(fr,r.bounds))continue;var f=r.GetComponent<UnityEngine.MeshFilter>();if(!f||!f.sharedMesh||!r.sharedMaterial)continue;
  var t=r.transform;string p=t.root.name;while(t.parent&&t.parent.parent)t=t.parent;p+="/"+(t.root==t?"":t.name)+" "+r.sharedMaterial.name+(r.sharedMaterial.enableInstancing?" [inst]":"");if(!p.StartsWith("Pink Forest")&&!p.StartsWith("Hill Groves"))p=r.transform.root.name+"/"+t.name;
  long[] a;if(!D.TryGetValue(p,out a)){D[p]=a=new long[2];U[p]=new System.Collections.Generic.HashSet<string>();}a[0]++;for(int i=0;i<f.sharedMesh.subMeshCount;i++)a[1]+=f.sharedMesh.GetIndexCount(i)/3;U[p].Add(f.sharedMesh.GetInstanceID()+"/"+r.sharedMaterial.GetInstanceID()+"/"+r.lightmapIndex);}
 long n=0,tt=0,u=0;foreach(var q in D){n+=q.Value[0];tt+=q.Value[1];u+=U[q.Key].Count;}sb.AppendLine("VIEW "+v[0]+","+v[2]+" visible "+n+" tris "+tt+" unique mesh/mat "+u);
 foreach(var q in System.Linq.Enumerable.Take(System.Linq.Enumerable.OrderByDescending(D,x=>U[x.Key].Count+x.Value[0]/50),14))sb.AppendLine("  "+q.Key+": n "+q.Value[0]+" unique "+U[q.Key].Count+" tris "+q.Value[1]);
 UnityEngine.Object.DestroyImmediate(go);}
return sb.ToString();
