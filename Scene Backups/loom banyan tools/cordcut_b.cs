var foot=System.IO.File.ReadAllLines(@"C:\pinkhill_work\cloth_lifts.tsv").Where(l=>l.Trim()!="").ToArray();
var fellRows=System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fogs=new System.Collections.Generic.List<Renderer>(); foreach(var n in new[]{"Rolling Fog","Fog Column"}){var g=GameObject.Find(n); if(g) foreach(var r in g.GetComponentsInChildren<Renderer>()){ if(!r.forceRenderingOff){r.forceRenderingOff=true; fogs.Add(r);} }}
var cg=new GameObject("shotcam"); cg.hideFlags=HideFlags.HideAndDontSave; var cam=cg.AddComponent<Camera>(); cam.CopyFrom(Camera.main); cam.fieldOfView=65; cam.nearClipPlane=0.05f;
var rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32); cam.targetTexture=rt;
void Shot(string name, Vector3 pos, Vector3 look){ cam.transform.position=pos; cam.transform.LookAt(look); cam.Render(); RenderTexture.active=rt; var t=new Texture2D(1280,720,TextureFormat.RGB24,false); t.ReadPixels(new Rect(0,0,1280,720),0,0); t.Apply(); System.IO.File.WriteAllBytes("Temp/ClaudeShots/"+name+".png",t.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(t);}
for(int k=0;k<5;k++){ var q=foot[k].Split('\t').Select(float.Parse).ToArray(); var m=new Vector3(q[0],0,q[1]); var t=new Vector3(q[2],0,q[3]); var n=new Vector3(q[7],0,q[8]);
 var rows=fellRows.Where(r=>(int)r[0]==k&&r[2]>-900).ToArray(); var mid=rows[rows.Length/2]; var lo=rows[0]; var hi=rows[rows.Length-1];
 Vector3 F(float[] r){ return m+t*r[1]+n*r[3]+Vector3.up*r[2]; }
 Shot("h"+k+"_a", F(hi)+t*6+n*4+Vector3.up*1.5f, F(mid)); Shot("h"+k+"_b", F(mid)-n*7+Vector3.up*0.5f-t*2, F(mid)+Vector3.up*1.5f); Shot("h"+k+"_c", F(lo)-t*6+n*5+Vector3.up*3f, F(mid)+Vector3.up*1); }
RenderTexture.active=null; cam.targetTexture=null; UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(cg); foreach(var r in fogs) r.forceRenderingOff=false; return "ok";