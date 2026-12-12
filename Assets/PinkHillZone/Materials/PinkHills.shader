// Pink Hill Zone ground. Standard lighting with baked lightmaps, plus a grass detail layer, plus
// VRC Light Volumes' additive volumes and point lights through its MIT-licensed shader library.
Shader "PinkHillZone/Hills"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _MainTex ("Colour map", 2D) = "white" {}
        _DetailAlbedoMap ("Grass detail (grey)", 2D) = "gray" {}
        [Normal] _DetailNormalMap ("Grass normal", 2D) = "bump" {}
        _DetailNormalMapScale ("Grass normal strength", Range(0, 2)) = 1
        _Glossiness ("Smoothness", Range(0, 1)) = 0.12
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 5.0

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"

        sampler2D _MainTex, _DetailAlbedoMap, _DetailNormalMap;
        fixed4 _Color;
        float _DetailNormalMapScale, _Glossiness;

        struct Input
        {
            float2 uv_MainTex;
            float2 uv_DetailAlbedoMap;
            float3 worldPos;
            float3 worldNormal;
            INTERNAL_DATA
        };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            fixed3 tint = tex2D(_MainTex, IN.uv_MainTex).rgb * _Color.rgb;
            fixed3 detail = tex2D(_DetailAlbedoMap, IN.uv_DetailAlbedoMap).rgb * unity_ColorSpaceDouble.rgb;
            o.Albedo = tint * detail;
            o.Normal = UnpackScaleNormal(tex2D(_DetailNormalMap, IN.uv_DetailAlbedoMap), _DetailNormalMapScale);
            o.Smoothness = _Glossiness;
            o.Metallic = 0;

            // Lightmaps already carry the baked sun and sky, so only the additive part is added here.
            float3 worldNormal = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            LightVolumeAdditiveSH(IN.worldPos, L0, L1r, L1g, L1b, 0, worldNormal, 3);
            o.Emission = o.Albedo * LightVolumeEvaluate(worldNormal, L0, L1r, L1g, L1b);
        }
        ENDCG
    }
    FallBack "Diffuse"
}
