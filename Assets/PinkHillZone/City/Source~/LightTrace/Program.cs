using System.Numerics;using System.Globalization;using System.Diagnostics;
// Offline probe tracer: sky, the Lace Lantern and house lamps, with three bounces off the exported shapes.
struct T{public Vector3 a,e1,e2,n,al;public bool lamp;}
struct N{public Vector3 lo,hi;public int l,c;}
struct R{public uint s;public float F(){s^=s<<13;s^=s>>17;s^=s<<5;return(s&0xffffff)/16777216f;}public Vector3 Sph(){float z=1-2*F(),a=6.2831853f*F(),q=MathF.Sqrt(MathF.Max(0,1-z*z));return new(q*MathF.Cos(a),z,q*MathF.Sin(a));}}
static class P{
static T[] t;static List<N> bn=new();static N[] n;static int[] id;static Vector3[] ce;static Vector3 SKY,SUN,SD,LC;static float LI;static List<Vector3> lamps=new();
static float Ax(Vector3 v,int a)=>a==0?v.X:a==1?v.Y:v.Z;
static int Build(int b,int e){int k=bn.Count;bn.Add(default);var lo=new Vector3(1e9f);var hi=-lo;var cl=lo;var ch=hi;
 for(int i=b;i<e;i++){ref T q=ref t[id[i]];var p=q.a+q.e1;var r=q.a+q.e2;lo=Vector3.Min(lo,Vector3.Min(q.a,Vector3.Min(p,r)));hi=Vector3.Max(hi,Vector3.Max(q.a,Vector3.Max(p,r)));cl=Vector3.Min(cl,ce[id[i]]);ch=Vector3.Max(ch,ce[id[i]]);}
 if(e-b<=4){bn[k]=new N{lo=lo,hi=hi,l=b,c=e-b};return k;}
 var d=ch-cl;int a=d.X>d.Y?(d.X>d.Z?0:2):(d.Y>d.Z?1:2);float w=Ax(d,a);int m=(b+e)/2;
 if(w>1e-6f){const int B=12;var cnt=new int[B];var bl=new Vector3[B];var bh=new Vector3[B];for(int i=0;i<B;i++){bl[i]=new(1e9f);bh[i]=new(-1e9f);}int Bin(int i)=>Math.Min(B-1,(int)((Ax(ce[i],a)-Ax(cl,a))/w*B));
  for(int i=b;i<e;i++){int q=Bin(id[i]);cnt[q]++;ref T z=ref t[id[i]];var p=z.a+z.e1;var r=z.a+z.e2;bl[q]=Vector3.Min(bl[q],Vector3.Min(z.a,Vector3.Min(p,r)));bh[q]=Vector3.Max(bh[q],Vector3.Max(z.a,Vector3.Max(p,r)));}
  float Area(Vector3 l,Vector3 h){var x=h-l;return x.X<0?0:x.X*x.Y+x.Y*x.Z+x.Z*x.X;}
  float best=1e30f;int bs=-1;for(int s=1;s<B;s++){Vector3 l1=new(1e9f),h1=-l1,l2=l1,h2=h1;int c1=0,c2=0;for(int i=0;i<B;i++)if(cnt[i]>0){if(i<s){l1=Vector3.Min(l1,bl[i]);h1=Vector3.Max(h1,bh[i]);c1+=cnt[i];}else{l2=Vector3.Min(l2,bl[i]);h2=Vector3.Max(h2,bh[i]);c2+=cnt[i];}}if(c1>0&&c2>0){float q=c1*Area(l1,h1)+c2*Area(l2,h2);if(q<best){best=q;bs=s;}}}
  if(bs>0){int i=b,j=e-1;while(i<=j){if(Bin(id[i])<bs)i++;else{(id[i],id[j])=(id[j],id[i]);j--;}}m=i;}}
 if(m<=b||m>=e)m=(b+e)/2;Build(b,m);int rr=Build(m,e);bn[k]=new N{lo=lo,hi=hi,l=rr,c=0};return k;}
static unsafe int Hit(Vector3 o,Vector3 d,ref float tm,bool any,bool noLamp){var ad=Vector3.Max(Vector3.Abs(d),new(1e-9f));var i=new Vector3(d.X<0?-1/ad.X:1/ad.X,d.Y<0?-1/ad.Y:1/ad.Y,d.Z<0?-1/ad.Z:1/ad.Z);int*st=stackalloc int[128];int s=0,res=-1;st[s++]=0;
 while(s>0){int k=st[--s];ref N q=ref n[k];var A=(q.lo-o)*i;var B=(q.hi-o)*i;var mi=Vector3.Min(A,B);var ma=Vector3.Max(A,B);if(MathF.Max(MathF.Max(mi.X,mi.Y),MathF.Max(mi.Z,0))>MathF.Min(MathF.Min(ma.X,ma.Y),MathF.Min(ma.Z,tm)))continue;
  if(q.c>0){for(int j=q.l;j<q.l+q.c;j++){ref T z=ref t[j];if(noLamp&&z.lamp)continue;var p=Vector3.Cross(d,z.e2);float de=Vector3.Dot(z.e1,p);if(MathF.Abs(de)<1e-10f)continue;float v=1/de;var w=o-z.a;float u=Vector3.Dot(w,p)*v;if(u<0||u>1)continue;var x=Vector3.Cross(w,z.e1);float y=Vector3.Dot(d,x)*v;if(y<0||u+y>1)continue;float g=Vector3.Dot(z.e2,x)*v;if(g>1e-4f&&g<tm){tm=g;res=j;if(any)return j;}}}
  else{st[s++]=k+1;st[s++]=q.l;}}return res;}
static float Fall(float r2){float f=MathF.Max(0,1-r2/144);return f*f;}
static Vector3 Direct(Vector3 p,Vector3 nn){var c=Vector3.Zero;float w=Vector3.Dot(nn,SD);if(w>0){float tm=1e9f;if(Hit(p,SD,ref tm,true,false)<0)c+=SUN*w;}
 foreach(var l in lamps){var d=l-p;float r2=d.LengthSquared();if(r2>144)continue;float r=MathF.Sqrt(r2);d/=r;float q=Vector3.Dot(nn,d);if(q<=0)continue;float tm=MathF.Max(r-.22f,.01f);if(Hit(p,d,ref tm,true,true)<0)c+=LC*(LI*q/(r2+.25f)*Fall(r2));}return c;}
static Vector3 Trace(Vector3 o,Vector3 d,ref R r,int depth,out float dist){var thr=Vector3.One;var c=Vector3.Zero;dist=1e9f;for(int b=0;b<=depth;b++){float tm=1e9f;int k=Hit(o,d,ref tm,false,false);if(b==0)dist=tm;if(k<0){c+=d.Y>-.02f?thr*SKY:thr*SKY*new Vector3(.35f,.2f,.22f);break;}ref T z=ref t[k];if(z.lamp)break;var nn=z.n;if(Vector3.Dot(nn,d)>0)nn=-nn;var p=o+d*tm+nn*.004f;thr*=z.al;c+=thr*Direct(p,nn);d=Vector3.Normalize(nn+r.Sph()*.999f);o=p;}return c;}
static float F(string s)=>float.Parse(s,CultureInfo.InvariantCulture);
static void Main(string[] v){ // geo out ox oy oz nx ny nz cell rays lamp sdx sdy sdz [points file]
 var sw=Stopwatch.StartNew();var by=File.ReadAllBytes(v[0]);var q=new float[by.Length/4];Buffer.BlockCopy(by,0,q,0,by.Length);var L=new List<T>();for(int i=0;i+14<=q.Length;i+=14){Vector3 G(int k)=>new(q[i+k],q[i+k+1],q[i+k+2]);var z=new T{a=G(0)};z.e1=G(3)-z.a;z.e2=G(6)-z.a;var c=Vector3.Cross(z.e1,z.e2);if(c.LengthSquared()<1e-16f)continue;z.n=Vector3.Normalize(c);z.al=Vector3.Min(G(9),new(.9f));z.lamp=q[i+13]==2&&q[i+12]>.9f;if(q[i+13]==1)z.al=new(.46f,.13f,.19f);L.Add(z);}
 t=L.ToArray();ce=new Vector3[t.Length];id=new int[t.Length];for(int i=0;i<t.Length;i++){ce[i]=t[i].a+(t[i].e1+t[i].e2)/3;id[i]=i;}
 var cn=new List<int>();for(int i=0;i<t.Length;i++)if(t[i].lamp){int j=lamps.FindIndex(l=>false);for(int k=0;k<lamps.Count;k++)if((lamps[k]/cn[k]-ce[i]).LengthSquared()<.3f){j=k;break;}if(j<0){lamps.Add(ce[i]);cn.Add(1);}else{lamps[j]+=ce[i];cn[j]++;}}for(int k=0;k<lamps.Count;k++)lamps[k]/=cn[k];
 Build(0,t.Length);n=bn.ToArray();var u=new T[t.Length];for(int i=0;i<t.Length;i++)u[i]=t[id[i]];t=u;
 var o=new Vector3(F(v[2]),F(v[3]),F(v[4]));int X=int.Parse(v[5]),Y=int.Parse(v[6]),Z=int.Parse(v[7]);float cs=F(v[8]);int RN=int.Parse(v[9]);LI=F(v[10]);SD=Vector3.Normalize(new(F(v[11]),F(v[12]),F(v[13])));SKY=new Vector3(.6f,.74f,.74f)*1.25f;SUN=new Vector3(1,.84f,.6f)*1.35f;LC=new(1.10f,.90f,.55f);
 Console.WriteLine($"{t.Length} tris, {lamps.Count} lamps, ready in {sw.Elapsed.TotalSeconds:F1} s");int C=X*Y*Z;Vector3[] pts=null;if(v.Length>14){var pb=File.ReadAllBytes(v[14]);var pf=new float[pb.Length/4];Buffer.BlockCopy(pb,0,pf,0,pb.Length);C=pf.Length/3;pts=new Vector3[C];for(int i=0;i<C;i++)pts[i]=new(pf[i*3],pf[i*3+1],pf[i*3+2]);}
 var O=new float[C*13];sw.Restart();Parallel.For(0,C,new ParallelOptions{MaxDegreeOfParallelism=Math.Max(1,Environment.ProcessorCount-8)},i=>{var p=pts!=null?pts[i]:o+new Vector3(i%X+.5f,i/X%Y+.5f,i/X/Y+.5f)*cs;var r=new R{s=((uint)i*2654435761u+12345)|1};int nr=0;void Add(Vector3 c,Vector3 d,float a0,float a1){for(int h=0;h<3;h++){float a=h==0?c.X:h==1?c.Y:c.Z;O[i*13+h]+=a*a0;O[i*13+3+h*3]+=a*d.X*a1;O[i*13+4+h*3]+=a*d.Y*a1;O[i*13+5+h*3]+=a*d.Z*a1;}}
  for(int k=0;k<RN;k++){var d=r.Sph();var c=Trace(p,d,ref r,3,out float ds);if(ds<.12f)nr++;Add(c,d,1f/RN,2f/RN);}
  float tm=1e9f;if(Hit(p,SD,ref tm,true,false)<0)Add(SUN,SD,.25f,.5f);foreach(var l in lamps){var d=l-p;float r2=d.LengthSquared();if(r2>144)continue;float rr=MathF.Sqrt(r2);float tt=MathF.Max(rr-.22f,.001f);d/=MathF.Max(rr,.01f);if(Hit(p,d,ref tt,true,true)<0)Add(LC*(LI/(r2+.25f)*Fall(r2)),d,.25f,.5f);}O[i*13+12]=(float)nr/RN;});
 Console.WriteLine($"{C} probes x {RN} rays in {sw.Elapsed.TotalSeconds:F1} s");var ob=new byte[O.Length*4];Buffer.BlockCopy(O,0,ob,0,ob.Length);File.WriteAllBytes(v[1],ob);File.WriteAllLines(v[1]+".lamps",lamps.Select(l=>$"{l.X:F2} {l.Y:F2} {l.Z:F2}"));}
}
