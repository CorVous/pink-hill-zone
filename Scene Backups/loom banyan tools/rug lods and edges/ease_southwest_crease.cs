var root=UnityEngine.GameObject.Find("Giant Loom Banyan").transform.Find("Lifted rug under the cloths");
var src=UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.Mesh>("Assets/PinkHillZone/Buildings/Models/LoomTreeRugLift.asset");
var C=root.InverseTransformPoint(new UnityEngine.Vector3(-140.4f,15.3f,304.4f));float s=1/root.lossyScale.x,RR=3f*s;
var V0=src.vertices;var T=src.triangles;int n=V0.Length;var id=new System.Collections.Generic.Dictionary<UnityEngine.Vector3Int,int>();var w=new int[n];for(int i=0;i<n;i++){var k=UnityEngine.Vector3Int.RoundToInt(V0[i]*2000);int q;if(!id.TryGetValue(k,out q))id[k]=q=i;w[i]=q;}
var nb=new System.Collections.Generic.Dictionary<int,System.Collections.Generic.HashSet<int>>();var ec=new System.Collections.Generic.Dictionary<long,int>();
for(int t=0;t<T.Length;t+=3){bool near=false;for(int e=0;e<3;e++)near|=(V0[T[t+e]]-C).magnitude<RR*1.2f;if(!near)continue;for(int e=0;e<3;e++){int a=w[T[t+e]],b=w[T[t+(e+1)%3]];if(a==b)continue;if(!nb.ContainsKey(a))nb[a]=new System.Collections.Generic.HashSet<int>();if(!nb.ContainsKey(b))nb[b]=new System.Collections.Generic.HashSet<int>();nb[a].Add(b);nb[b].Add(a);long k=a<b?((long)a<<32)|(uint)b:((long)b<<32)|(uint)a;int c;ec.TryGetValue(k,out c);ec[k]=c+1;}}
var pin=new System.Collections.Generic.HashSet<int>();foreach(var e in ec)if(e.Value==1){pin.Add((int)(e.Key>>32));pin.Add((int)(e.Key&0xffffffff));}
var V=(UnityEngine.Vector3[])V0.Clone();System.Func<int,float> W=i=>{float x=(V0[i]-C).magnitude/RR;return x>=1||pin.Contains(i)?0:.5f+.5f*UnityEngine.Mathf.Cos(x*UnityEngine.Mathf.PI);};
for(int it=0;it<90;it++){var U=new System.Collections.Generic.Dictionary<int,UnityEngine.Vector3>();foreach(var p in nb){float g=W(p.Key);if(g<=0)continue;var m=UnityEngine.Vector3.zero;foreach(var q in p.Value)m+=V[q];U[p.Key]=UnityEngine.Vector3.Lerp(V[p.Key],m/p.Value.Count,.6f*g);}foreach(var u in U)V[u.Key]=u.Value;}
var N0=new UnityEngine.Vector3[n];var N1=new UnityEngine.Vector3[n];for(int t=0;t<T.Length;t+=3){int a=w[T[t]],b=w[T[t+1]],c=w[T[t+2]];var x=UnityEngine.Vector3.Cross(V0[b]-V0[a],V0[c]-V0[a]);N0[a]+=x;N0[b]+=x;N0[c]+=x;x=UnityEngine.Vector3.Cross(V[b]-V[a],V[c]-V[a]);N1[a]+=x;N1[b]+=x;N1[c]+=x;}
var L=new System.Collections.Generic.List<int>();float mx=0;foreach(var p in nb.Keys)if(W(p)>0){var nn=(N0[p].normalized+N1[p].normalized).normalized;V[p]=V0[p]+nn*UnityEngine.Vector3.Dot(V[p]-V0[p],nn);mx=UnityEngine.Mathf.Max(mx,(V[p]-V0[p]).magnitude);L.Add(p);}
System.Array.Clear(N1,0,n);for(int t=0;t<T.Length;t+=3){int a=w[T[t]],b=w[T[t+1]],c=w[T[t+2]];var x=UnityEngine.Vector3.Cross(V[b]-V[a],V[c]-V[a]);N1[a]+=x;N1[b]+=x;N1[c]+=x;}
var sb=new System.Text.StringBuilder("verts "+L.Count+" pins "+pin.Count+" max move m "+(mx/s)+"\n");
var ms=new System.Collections.Generic.List<UnityEngine.Mesh>();foreach(var f in root.GetComponentsInChildren<UnityEngine.MeshFilter>())ms.Add(f.sharedMesh);var mc=root.GetComponentInChildren<UnityEngine.MeshCollider>();ms.Add(mc.sharedMesh);
foreach(var m in ms){if(UnityEditor.AssetDatabase.GetAssetPath(m)!="Assets/PinkHillZone/Rug/RugLODs.asset")return "wrong mesh";var v=m.vertices;var nr=m.normals;int ch=0;for(int i=0;i<v.Length;i++){if((v[i]-C).magnitude>RR)continue;
 // blend the shift of the nearest source points
 float sw=0;var d=UnityEngine.Vector3.zero;var dn=UnityEngine.Vector3.zero;float r2=.25f*s*.25f*s;foreach(var p in L){float q=(V0[p]-v[i]).sqrMagnitude;if(q>r2*4)continue;float g=UnityEngine.Mathf.Exp(-q/(r2*.15f))+1e-9f;sw+=g;d+=(V[p]-V0[p])*g;dn+=(N1[p].normalized-N0[p].normalized)*g;}
 if(sw<=0)continue;v[i]+=d/sw;if(nr.Length==v.Length)nr[i]=(nr[i]+dn/sw).normalized;ch++;}
 m.vertices=v;if(nr.Length==v.Length)m.normals=nr;m.RecalculateBounds();UnityEditor.EditorUtility.SetDirty(m);sb.AppendLine(m.name+" moved "+ch);}
var cm=mc.sharedMesh;mc.sharedMesh=null;mc.sharedMesh=cm;UnityEditor.AssetDatabase.SaveAssets();return sb.ToString();
