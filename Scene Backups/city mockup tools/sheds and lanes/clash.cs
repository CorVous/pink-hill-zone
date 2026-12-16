// what each shed touches: colliders of other things inside its own boxes, and whether its floor edge sits right on the rug
var sb=new System.Text.StringBuilder();Physics.SyncTransforms();var T=GameObject.Find("Thrum").transform;int n=0,clean=0;
foreach(Transform q in T){var sh=q.Find("Sheds");if(!sh)continue;foreach(Transform h in sh){n++;var mc=h.GetComponentInChildren<MeshCollider>();var hit=new SortedDictionary<string,int>();
 var v=mc.sharedMesh.vertices;var tr=mc.sharedMesh.triangles;var rng=new System.Random(1);
 for(int i=0;i<tr.Length;i+=3){Vector3 a=h.TransformPoint(v[tr[i]]),b=h.TransformPoint(v[tr[i+1]]),c=h.TransformPoint(v[tr[i+2]]);float A=Vector3.Cross(b-a,c-a).magnitude/2;int k=Mathf.Min(60,Mathf.CeilToInt(A/.12f));for(int j=0;j<k;j++){float u=(float)rng.NextDouble(),w=(float)rng.NextDouble();if(u+w>1){u=1-u;w=1-w;}var p=a+(b-a)*u+(c-a)*w;foreach(var o in Physics.OverlapSphere(p,.12f,~0,QueryTriggerInteraction.Ignore)){if(o==mc||o.name.StartsWith("Walk_"))continue;var nm=o.name.StartsWith("Collider")?o.transform.parent.name:o.name+"<"+(o.transform.parent?o.transform.parent.name:"");hit[nm]=hit.ContainsKey(nm)?hit[nm]+1:1;}}}
 if(hit.Count==0)clean++;else sb.AppendLine(q.name+"/"+h.name+" : "+string.Join(", ",hit.Select(k=>k.Key+" "+k.Value)));}}
return n+" sheds, "+clean+" touch nothing\n"+sb;
