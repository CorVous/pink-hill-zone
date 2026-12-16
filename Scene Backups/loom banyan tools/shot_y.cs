var foot=System.IO.File.ReadAllLines(@"C:\pinkhill_work\cloth_lifts.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fell=System.IO.File.ReadAllLines(@"C:\pinkhill_work\loomtree_fell.tsv").Where(l=>l.Trim()!="").Select(l=>l.Split('\t').Select(float.Parse).ToArray()).ToArray();
var fogs=new[]{"Rolling Fog","Fog Column"}.Select(x=>GameObject.Find(x)).Where(x=>x).SelectMany(x=>x.GetComponentsInChildren<Renderer>()).Where(r=>!r.forceRenderingOff).ToList(); foreach(var r in fogs) r.forceRenderingOff=true;
var camGo=new GameObject("shotcam"); camGo.hideFlags=HideFlags.HideAndDontSave; var cam=camGo.AddComponent<Camera>(); cam.CopyFrom(Camera.main); var rt=new RenderTexture(1280,720,24); cam.targetTexture=rt;
string res="";
void Shot(string name, Vector3 pos, Vector3 tgt, float fov){ cam.transform.position=pos; cam.transform.LookAt(tgt); cam.fieldOfView=fov; cam.Render(); RenderTexture.active=rt; var t=new Texture2D(1280,720,TextureFormat.RGB24,false); t.ReadPixels(new Rect(0,0,1280,720),0,0); t.Apply(); System.IO.File.WriteAllBytes("Temp/ClaudeShots/"+name+".png",t.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(t); res+=name+" ";}
for(int g=0;g<5;g++){ var q=foot[g]; var m=new Vector2(q[0],q[1]); var t=new Vector2(q[2],q[3]); var nn=new Vector2(q[7],q[8]);
 var rows=fell.Where(r=>(int)r[0]==g&&r[2]>-900).ToList(); if(rows.Count==0) continue; var mid=rows[rows.Count/2]; float smin=rows.First()[1], smax=rows.Last()[1];
 var c2=m+t*mid[1]+nn*mid[3]; var tgt=new Vector3(c2.x,mid[2]-3.5f,c2.y);
 var f2=m+t*mid[1]+nn*(mid[3]+16); float gy=tgt.y-6; if(Physics.Raycast(new Vector3(f2.x,200,f2.y),Vector3.down,out var h,400)) gy=h.point.y;
 if(false) Shot("rug"+g+"_front", new Vector3(f2.x,gy+1.6f,f2.y), tgt, 70);
 var e=m+t*(smax+9)+nn*(mid[3]+5); float gy2=tgt.y-6; if(Physics.Raycast(new Vector3(e.x,200,e.y),Vector3.down,out var h2,400)) gy2=h2.point.y;
 if(false) Shot("rug"+g+"_side", new Vector3(e.x,gy2+1.6f,e.y), tgt, 70);
 var hi=m+t*mid[1]+nn*(mid[3]+3.0f); { var sv=m+t*(mid[1]+3.2f)+nn*(mid[3]+1.6f); Shot("rug"+g+"_yside", new Vector3(sv.x,mid[2]-0.2f,sv.y), new Vector3(c2.x,mid[2]-0.2f,c2.y), 55); } Shot("rug"+g+"_fell", new Vector3(hi.x,mid[2]-0.3f,hi.y), new Vector3(c2.x,mid[2]-0.5f,c2.y)+new Vector3(t.x,0,t.y)*0.01f, 60);
}
RenderTexture.active=null; UnityEngine.Object.DestroyImmediate(camGo); rt.Release(); foreach(var r in fogs) r.forceRenderingOff=false; return res;
