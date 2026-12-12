// Pink Hill Zone lace stone: pale, faintly translucent carved stone with openwork (pierced) patterns.
// Double-sided alpha-tested Standard surface, so you see the inner face of a wall through its holes and the
// cutouts cast patterned shadows. A little back-light glow stands in for light passing through thin stone.
Shader "PinkHillZone/LaceStone"
{
    Properties
    {
        _MainTex ("Stone (RGB) openwork mask (A)", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 0.97, 0.96, 1)
        _Cutoff ("Openwork cutoff", Range(0, 1)) = 0.5
        _Smoothness ("Smoothness", Range(0, 1)) = 0.35
        _Translucency ("Translucency", Range(0, 1)) = 0.35
        _TransColor ("Translucent colour", Color) = (1, 0.72, 0.62, 1)
    }
    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        Cull Off

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows alphatest:_Cutoff addshadow
        #pragma target 3.0

        sampler2D _MainTex;
        fixed4 _Color, _TransColor;
        half _Smoothness, _Translucency;

        struct Input
        {
            float2 uv_MainTex;
            float3 worldPos;
            float3 viewDir;
            fixed facing : VFACE;
        };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex) * _Color;
            o.Albedo = c.rgb;
            o.Alpha = c.a;
            o.Normal = float3(0, 0, IN.facing > 0 ? 1 : -1);
            o.Smoothness = _Smoothness;
            // Thin stone glows warm where the sun is behind it (cheap: view looking toward the light).
            float3 L = normalize(_WorldSpaceLightPos0.xyz);
            float3 V = normalize(_WorldSpaceCameraPos - IN.worldPos);
            float back = pow(saturate(dot(-V, L)), 4);
            o.Emission = _TransColor.rgb * c.rgb * back * _Translucency;
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/VertexLit"
}
