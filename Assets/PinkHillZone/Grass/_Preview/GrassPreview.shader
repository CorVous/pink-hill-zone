// Preview grass for Pink Hill Zone. Recolours a grass texture to a pink-purple tint by its brightness,
// lit by the scene and by VRC Light Volumes through its MIT-licensed shader library.
// The grass cards have no alpha channel, so blades are cut out of the texture by their brightness.
Shader "PinkHillZone/GrassPreview"
{
    Properties
    {
        _MainTex ("Grass texture", 2D) = "white" {}
        _DarkColor ("Dark colour", Color) = (0.13, 0.03, 0.12, 1)
        _LightColor ("Light colour", Color) = (0.85, 0.33, 0.55, 1)
        _KeepOriginal ("Keep original colour", Range(0, 1)) = 0
        _Cutoff ("Cut out below brightness", Range(0, 0.5)) = 0.02
        _FarBrighten ("Brighten with distance", Range(0, 8)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "TransparentCutout" "Queue" = "AlphaTest" }
        Cull Off

        CGPROGRAM
        #pragma surface surf Lambert addshadow vertex:vert
        #pragma target 5.0
        #pragma multi_compile_instancing

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"

        sampler2D _MainTex;
        fixed4 _DarkColor, _LightColor;
        float4 _MainTex_TexelSize;
        float _KeepOriginal, _Cutoff, _FarBrighten;

        struct Input
        {
            float2 uv_MainTex;
            float3 worldPos;
            float tip;
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.tip = v.vertex.y / 0.15;
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            fixed3 tex = tex2D(_MainTex, IN.uv_MainTex).rgb;
            float brightness = dot(tex, float3(0.3, 0.59, 0.11));
            clip(brightness - _Cutoff);

            // The blades sit on a black background, and with distance the mipmaps blend that black into
            // them, which reads as dark grass. Going by the mip level undoes this, more so further away.
            float2 texels = IN.uv_MainTex * _MainTex_TexelSize.zw;
            float2 dx = ddx(texels), dy = ddy(texels);
            float mip = 0.5 * log2(max(max(dot(dx, dx), dot(dy, dy)), 1.0));
            float distant = saturate(mip / 4.0) * saturate(_FarBrighten);

            fixed3 pink = lerp(_DarkColor.rgb, _LightColor.rgb, saturate(brightness * 2.5 * (1.0 + saturate(mip / 4.0) * _FarBrighten)));
            o.Albedo = lerp(pink, tex, _KeepOriginal);

            // The hills are lit by lightmaps, which these don't have, so all light comes from the same
            // place the fog gets it. Roots sit darker, as light rarely reaches down into grass.
            float3 ambient = LightVolumesEnabled() > 0.5 ? LightVolumeSH_L0(IN.worldPos) : UNITY_LIGHTMODEL_AMBIENT.rgb;
            o.Emission = o.Albedo * ambient * lerp(lerp(0.45, 1.0, distant), 1.0, saturate(IN.tip));
        }
        ENDCG
    }
    FallBack "Transparent/Cutout/Diffuse"
}
