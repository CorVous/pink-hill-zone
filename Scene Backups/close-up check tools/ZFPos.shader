Shader "Hidden/ZFPos"{
CGINCLUDE
#include "UnityCG.cginc"
struct v{float4 p:SV_POSITION;float3 w:TEXCOORD0;};v V(appdata_base i){v o;o.p=UnityObjectToClipPos(i.vertex);o.w=mul(unity_ObjectToWorld,i.vertex).xyz;return o;}float4 F(v i):SV_Target{return float4(i.w,1);}
ENDCG
SubShader{Tags{"RenderType"="Opaque"}Pass{Cull Off CGPROGRAM
#pragma vertex V
#pragma fragment F
ENDCG}}
SubShader{Tags{"RenderType"="TransparentCutout"}Pass{Cull Off CGPROGRAM
#pragma vertex V
#pragma fragment F
ENDCG}}}
