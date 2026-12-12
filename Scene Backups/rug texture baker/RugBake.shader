// Throwaway: bakes the rug textures. Not used by the world.
Shader "Hidden/RugBakeTemp"
{
    Properties { _MainTex("",2D)="black"{} _TintTex("",2D)="white"{} _Rect("",Vector)=(0,0,1,1) }
    CGINCLUDE
    #pragma target 5.0
    #include "UnityCG.cginc"
    #include "../../Materials/HillTint.cginc"
    sampler2D _MainTex, _TintTex; float4 _MainTex_TexelSize; float4 _Rect;
    struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
    v2f vert(appdata_img v){ v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=_Rect.xy+v.texcoord*_Rect.zw; return o; }
    float3 h33(float3 p){ p=frac(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return frac((p.xxy+p.yxx)*p.zyx); }

    // ---- Yarn tufts: every tuft is a bundle of twisted fibres that bloom open at the cut end. ----
    #define TUFTS 44.0
    #define FIBRES 60
    float2 pileLayer(float2 uv, float seed)
    {
        float2 q=uv*TUFTS, c=floor(q); float best=0, tone=0.5;
        for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++)
        {
            float2 cell=c+float2(i,j); float2 id=cell-TUFTS*floor(cell/TUFTS);
            float3 a=h33(float3(id,1.7+seed)), b=h33(float3(id,9.1+seed));
            float2 ctr=cell+0.5+(a.xy-0.5)*0.62;
            float tall=lerp(0.78,1.0,a.z), spin=(b.x-0.5)*1.6+0.9; float2 tip=(b.yz-0.5)*0.22;
            for(int k=0;k<FIBRES;k++)
            {
                float3 f=h33(float3(id*1.37+3.1,k*7.13+2.0+seed)), g=h33(float3(id.yx*1.91+5.7,k*3.77+4.0+seed));
                float rr=sqrt((k+0.5)/FIBRES), an=k*2.39996+f.x*0.9;
                float2 r0=float2(cos(an),sin(an))*rr*0.34;
                float2 r1=float2(cos(an+spin),sin(an+spin))*rr*lerp(0.58,0.84,f.y)+tip;
                float2 A=ctr+r0, B=ctr+r1, ab=B-A, pa=q-A;
                float t=saturate(dot(pa,ab)/max(dot(ab,ab),1e-5));
                float w=lerp(0.028,0.044,g.x), d=length(pa-ab*t)/w;
                if(d<1)
                {
                    float top=tall*(1-0.38*rr*rr)*lerp(0.88,1.0,f.z);
                    float h=lerp(top*0.72,top,smoothstep(0,0.8,t))-(1-sqrt(1-d*d))*0.07;
                    if(h>best){ best=h; tone=0.5+(g.y-0.5)*0.55+(b.x-0.5)*0.35; }
                }
            }
        }
        return float2(best,saturate(tone));
    }
    float2 pile(float2 uv)
    {
        // Second, shorter set of tufts between the first fills the gaps and breaks up the rows.
        float2 a=pileLayer(uv,0), b=pileLayer(uv+float2(0.5,0.47)/TUFTS,31.0); b.x*=0.84;
        return a.x>b.x?a:b;
    }
    float4 fragPile(v2f i):SV_Target
    {
        float2 s=0; for(int y=0;y<2;y++) for(int x=0;x<2;x++) s+=pile(i.uv+(float2(x,y)-0.5)*0.5/2048.0);
        return float4(s*0.25,0,1);
    }
    // Normal slope (xy), occlusion, fibre tone.
    float4 fragDetail(v2f i):SV_Target
    {
        float2 e=1.0/2048.0; float2 c=tex2Dlod(_MainTex,float4(i.uv,0,0)).rg;
        float hx=tex2Dlod(_MainTex,float4(i.uv+float2(e.x,0),0,0)).r-tex2Dlod(_MainTex,float4(i.uv-float2(e.x,0),0,0)).r;
        float hy=tex2Dlod(_MainTex,float4(i.uv+float2(0,e.y),0,0)).r-tex2Dlod(_MainTex,float4(i.uv-float2(0,e.y),0,0)).r;
        // 1 unit of height = 14 mm, 2 texels = 0.49 mm
        float2 sl=float2(hx,hy)*14.0/0.49; float3 n=normalize(float3(-sl*0.35,1));
        float occ=0,ws=0;
        for(int k=0;k<96;k++){ float r=sqrt((k+0.5)/96.0)*52.0, a=k*2.39996;
            float h=tex2Dlod(_MainTex,float4(i.uv+float2(cos(a),sin(a))*r*e,0,0)).r;
            float w=1.0/(6.0+r); occ+=saturate((h-c.r)*14.0/(r*0.244+0.6))*w; ws+=w; }
        float ao=1-occ/ws;
        return float4(n.xy*0.5+0.5, saturate(ao), c.g);
    }
    // ---- Carved swirl pattern, tiling. ----
    float gr(float2 i,float2 f,float per,float s){ float a=h33(float3(i-per*floor(i/per),s)).x*6.2831853; return dot(f,float2(cos(a),sin(a))); }
    float pn(float2 x,float per,float s)
    {
        float2 i=floor(x),f=x-i; float2 u=f*f*f*(f*(f*6-15)+10);
        return 0.5+0.75*lerp(lerp(gr(i,f,per,s),gr(i+float2(1,0),f-float2(1,0),per,s),u.x),
                        lerp(gr(i+float2(0,1),f-float2(0,1),per,s),gr(i+1,f-1,per,s),u.x),u.y);
    }
    float field(float2 uv){ return pn(uv*2,2,3.3)*0.5+pn(uv*5,5,7.7)*0.62+pn(uv*10,10,12.1)*0.24+pn(uv*20,20,17.9)*0.07; }
    float bandH(float id){ float h=h33(float3(id,4.2,8.8)).x; float odd=frac(id*0.5)*2; return odd>0.5?lerp(0.86,1.0,h):lerp(0.12,0.38,h); }
    float4 fragPattern(v2f i):SV_Target
    {
        const float TILE=16.0, K=24.0; float e=1.0/4096.0;
        float f=field(i.uv); float2 g=float2(field(i.uv+float2(e,0))-field(i.uv-float2(e,0)),field(i.uv+float2(0,e))-field(i.uv-float2(0,e)))/(2*e*TILE);
        float x=f*K, id=floor(x), fr=x-id; float gl=max(length(g)*K,0.25);
        float dl=fr/gl, dh=(1-fr)/gl, d=min(dl,dh);               // metres to the nearest carved line
        float h0=bandH(id), h1=bandH(dl<dh?id-1:id+1);
        // Raised side: a rounded shoulder. Low side: meets the wall at a firm corner.
        bool high=h0>h1; float wd=high?0.040:0.016;
        float t=saturate(d/wd); t=high?sqrt(saturate(1-(1-t)*(1-t))):t*t*(3-2*t);
        float h=lerp(high?lerp(h1,h0,0.35):lerp(h0,h1,0.35),h0,t);
        float line_=exp(-pow(d/0.014,2));
        float occ=high?0.12*exp(-d/0.012):0.55*exp(-d/0.045)*saturate(abs(h1-h0)*1.6);
        float2 dir=normalize(float2(-g.y,g.x)+1e-6);
        return float4(saturate(h), 1-occ, dir*0.5+0.5);
    }
    // ---- Swirl colours: each band takes one of the hills' four band tints, whatever its height. ----
    // Divided by their average, so the rug's overall colour stays that of the ground. Stored / 1.6.
    float3 tintAt(float2 uv)
    {
        float id=floor(field(uv)*24.0);                             // same bands as fragPattern
        float h=h33(float3(id,21.3,5.9)).x;
        float3 A=float3(1.233,0.890,0.787),B=float3(0.869,0.828,1.184),C=float3(1.067,1,1),D=float3(0.748,0.674,0.828);
        return (h<0.25?A:h<0.5?B:h<0.75?C:D)/((A+B+C+D)*0.25)/1.6;
    }
    float4 fragTint(v2f i):SV_Target
    {
        float3 c=0; for(int y=0;y<4;y++) for(int x=0;x<4;x++) c+=tintAt(i.uv+(float2(x,y)-1.5)*0.25/2048.0);
        return float4(c/16,1);
    }
    // ---- Ground colour: painted tint, calmed, with the hills' drifts (same maths as HillsSoft). ----
    // The painted map covers the middle 400 m. Past its edge it fades into a turned, gently bent copy of itself.
    float2 wob(float2 w,float s){ return float2(htFbm(w/190.0+s),htFbm(w/190.0+s+61.7))*2-1; }
    float3 paint(float2 t){ t=200-abs(frac((t+200)/800)*800-400); return tex2Dlod(_TintTex,float4(0.5-t/400,0,0)).rgb; }
    float4 fragColour(v2f i):SV_Target
    {
        float2 w=(0.5-i.uv)*1200.0;
        float away=length(max(abs(w)-200,0));
        float2 r=w+wob(w,7.3)*70; r=float2(r.x*0.81-r.y*0.59,r.x*0.59+r.y*0.81)*0.93+float2(137,-211);
        float mixr=smoothstep(0.25,0.75,away/70+(htFbm(w/22+9)-0.5)*1.1*smoothstep(0,18,away));
        float3 t=lerp(paint(w+wob(w,3.1)*40*smoothstep(0,60,away)),paint(r),mixr);
        float3 c=HillTint(t,w)*lerp(1,float3(1.03,0.95,0.99),0.65);
        return float4(saturate(c),1);
    }
    // ---- Packed textures for the cheap ground shader: everything the fixed sun does is worked out here. ----
    #define SUN float3(0.486,0.530,-0.695)
    sampler2D _DetailTex; float _Norm;
    float sunShade(float3 n,float lit)
    {
        float wn=(SUN.y+0.35)/1.35, wd=saturate((dot(n,SUN)+0.35)/1.35);
        return (0.4+0.6*wd*lit)/(0.4+0.6*wn);
    }
    // R = yarn height, G = yarn shade (average _Norm).
    float4 fragPilePack(v2f i):SV_Target
    {
        const float D=0.014, TILE=0.5;
        float h=tex2Dlod(_MainTex,float4(i.uv,0,0)).r; float4 det=tex2Dlod(_DetailTex,float4(i.uv,0,0));
        float block=0;
        for(int k=1;k<=12;k++){ float up=D*k/12.0; float y=tex2Dlod(_MainTex,float4(i.uv+SUN.xz/SUN.y*up/TILE,0,0.5)).r;
            block=max(block,((1-h)*D-up)-(1-y)*D); }
        float lit=1-saturate(block/(D*0.6))*0.6;
        float2 sl=det.rg*2-1; float3 n=normalize(float3(sl.x,1,sl.y));
        float c=(1+(det.a-0.5)*0.7)*lerp(0.5,1.12,smoothstep(0.2,0.95,h))*lerp(1,det.b,0.6)*sunShade(n,lit);
        return float4(h,c*_Norm,0,1);
    }
    // Metres to the nearest swirl edge: positive on raised bands, negative on low ones.
    float4 fragEdge(v2f i):SV_Target
    {
        const float TILE=16.0, K=24.0; float e=1.0/4096.0;
        float f=field(i.uv); float2 g=float2(field(i.uv+float2(e,0))-field(i.uv-float2(e,0)),field(i.uv+float2(0,e))-field(i.uv-float2(0,e)))/(2*e*TILE);
        float x=f*K, id=floor(x), fr=x-id, d=min(fr,1-fr)/max(length(g)*K,0.25);
        return float4(frac(id*0.5)*2>0.5?d:-d,0,0,1);
    }
    // RGB = swirl colour with its shading (average _Norm), A = 0.5 + metres to the edge / 0.06.
    // The wall is EDGE_WALL wide, as in RugGround.shader.
    #define EDGE_WALL 0.014
    sampler2D _EdgeTex;
    float edge(float2 uv){ return tex2Dlod(_EdgeTex,float4(uv,0,0)).r; }
    float wall(float sd){ float t=saturate(sd/EDGE_WALL); return t*(2-t); }
    float3 swirlAt(float2 uv)
    {
        const float D=0.04, TILE=16; float e=0.004/TILE;
        float sd=edge(uv), h=wall(sd);
        float2 g=float2(wall(edge(uv+float2(e,0)))-wall(edge(uv-float2(e,0))),wall(edge(uv+float2(0,e)))-wall(edge(uv-float2(0,e))))*D/0.008;
        // Shadow the raised bands throw on the low ones, softer further from the edge.
        float lit=1;
        for(int k=1;k<=24;k++){ float up=D*k/24.0; float y=wall(edge(uv+SUN.xz/SUN.y*up/TILE))*D;
            lit=min(lit,1-saturate((y-h*D-up)/(0.002+up*0.25))); }
        float shade=sunShade(normalize(float3(-g.x*0.5,1,-g.y*0.5)),lerp(1,lit,0.75));
        if(sd<0) shade*=(1-0.42*exp(sd/0.030))*(1-0.35*exp(sd/0.007))*0.93;       // sunk: crowded by the wall, darkest at its foot
        else shade*=lerp(0.62,1,smoothstep(0,EDGE_WALL*0.8,sd))*(1+0.16*exp(-pow((sd-0.020)/0.012,2)))*1.04;   // raised: dark side, bright rim
        return max(lerp(1,tintAt(uv)*1.6,0.75),0)*shade;
    }
    float4 fragSwirlPack(v2f i):SV_Target
    {
        float3 c=0; for(int y=0;y<3;y++) for(int x=0;x<3;x++) c+=swirlAt(i.uv+(float2(x,y)-1)/3.0/2048.0);
        return float4(c/9*_Norm,saturate(0.5+edge(i.uv)/0.06));
    }
    ENDCG
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragPile
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragDetail
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragPattern
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragColour
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragTint
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragPilePack
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragSwirlPack
        ENDCG }
        Pass { CGPROGRAM
        #pragma vertex vert
        #pragma fragment fragEdge
        ENDCG }
    }
}
