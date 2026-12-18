// Pink Hill Zone: someone in Thrum, seen from a distance. Flat and dark on purpose: a shape, never a face.
// Drawn after the Rolling Fog and kept out of the depth texture it reads, so it can't swallow them: at 30 m that fog
// is more than half the colour, and a dark shape there came out the same grey as the wall behind it. They get a much
// thinner haze of their own instead, a dark form that stays a dark form. _Fade dissolves them in fixed world-space specks.
Shader "PinkHillZone/ThrumShy"
{
    Properties
    {
        _Color ("Colour", Color) = (0.045, 0.026, 0.055, 1)
        _Edge ("A little light round the edge", Color) = (0.11, 0.07, 0.09, 1)
        _Haze ("Haze colour", Color) = (0.62, 0.54, 0.55, 1)
        _HazeDensity ("Haze per metre", Float) = 0.009
        _Fade ("Gone", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Transparent+10" }
        CGINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "UnityCG.cginc"
        fixed4 _Color, _Edge, _Haze;
        float _Fade, _HazeDensity;
        struct v2f
        {
            float4 pos : SV_POSITION;
            float3 world : TEXCOORD0;
            half edge : TEXCOORD1;
            float3 body : TEXCOORD2;
            UNITY_VERTEX_OUTPUT_STEREO
        };
        v2f vert(appdata_base v)
        {
            v2f o;
            UNITY_SETUP_INSTANCE_ID(v);
            UNITY_INITIALIZE_OUTPUT(v2f, o);
            UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.pos = UnityObjectToClipPos(v.vertex);
            o.world = mul(unity_ObjectToWorld, v.vertex).xyz;
            o.body = v.vertex.xyz;
            half away = 1.0 - saturate(dot(normalize(_WorldSpaceCameraPos - o.world), UnityObjectToWorldNormal(v.normal)));
            o.edge = away * away * away;
            return o;
        }
        void Dissolve(float3 body)
        {
            float3 c = floor(body * 45.0);
            clip(frac(sin(dot(c, float3(12.99, 78.23, 37.72))) * 43758.5) - _Fade - 0.0001 + (_Fade <= 0.0));
        }
        fixed4 frag(v2f i) : SV_Target
        {
            Dissolve(i.body);
            fixed4 c = lerp(_Color, _Edge, i.edge);
            return lerp(c, _Haze, 1.0 - exp(-_HazeDensity * distance(_WorldSpaceCameraPos, i.world)));
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            ENDCG
        }
    }
}
