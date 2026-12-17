Shader "Hidden/_FogTmpFigure"
{
    Properties { _Color ("Colour", Color) = (0.55, 0.5, 0.5, 1) }
    SubShader { Tags { "RenderType"="Opaque" "Queue"="Geometry" } Pass {
        CGPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma target 4.5
        #include "UnityCG.cginc"
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        float4 _Color;
        struct v2f { float4 pos : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; };
        v2f vert(appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.w = mul(unity_ObjectToWorld, v.vertex).xyz; o.n = UnityObjectToWorldNormal(v.normal); return o; }
        float4 frag(v2f i) : SV_Target { float3 a, r, g, b; LightVolumeSH(i.w, a, r, g, b); return float4(_Color.rgb * LightVolumeEvaluate(normalize(i.n), a, r, g, b), 1); }
        ENDCG
    } }
}
