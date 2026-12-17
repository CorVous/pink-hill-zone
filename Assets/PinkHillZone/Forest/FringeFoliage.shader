// Pink Hill Zone fringe foliage: the hanging thread "needles" of the corded forest trees, drawn as alpha-tested
// cards. The card texture is greyscale threads (tinted by _Color here) with a few azure-tipped strands, which
// keep their own colour and glow faintly. Cards sway from their top edge in a slow wind.
// Mesh contract: UV0 = card texture coords (v = 1 at the bough, 0 at the hanging tips),
// UV2.x = how far down the card this vertex hangs (0 at the bough, 1 at the tips), UV2.y = random seed.
// Lighting: Standard direct light + ambient from the baked VRC Light Volume (MIT), like the ground threads.
Shader "PinkHillZone/FringeFoliage"
{
    Properties
    {
        _MainTex ("Threads (RGB) coverage (A)", 2D) = "white" {}
        _Color ("Thread colour", Color) = (0.16, 0.2, 0.26, 1)
        _ColorVariation ("Colour variation per card", Range(0, 1)) = 0.3
        _TipColor ("Azure tip colour", Color) = (0.1, 0.3, 1, 1)
        [HDR] _TipGlow ("Azure tip glow", Color) = (0.02, 0.06, 0.3, 1)
        _Cutoff ("Alpha cutoff", Range(0, 1)) = 0.4
        _Smoothness ("Smoothness", Range(0, 1)) = 0.3
        _Translucency ("Light through the threads", Range(0, 1)) = 0.5
        _WindStrength ("Wind sway (m)", Float) = 0.12
        _WindSpeed ("Wind speed", Float) = 0.7
    }
    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        Cull Off

        CGPROGRAM
        #pragma surface surf Standard vertex:vert alphatest:_Cutoff addshadow fullforwardshadows noambient
        #pragma target 4.5
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"

        sampler2D _MainTex;
        fixed4 _Color, _TipColor;
        half4 _TipGlow;
        half _ColorVariation, _Smoothness, _Translucency, _WindStrength, _WindSpeed;

        struct Input
        {
            float2 uv_MainTex;
            float2 hang;      // x = hang depth, y = seed
            float3 worldPos;
            fixed facing : VFACE;
            float3 worldNormal;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.hang = v.texcoord2.xy;
            float3 wp = mul(unity_ObjectToWorld, v.vertex).xyz;
            float h = v.texcoord2.x;
            float ph = _Time.y * _WindSpeed + dot(wp.xz, float2(0.11, 0.07)) + v.texcoord2.y * 6.2831853;
            float3 sway = float3(sin(ph) + 0.4 * sin(ph * 2.3), 0, cos(ph * 0.83) * 0.6) * _WindStrength * h * h;
            v.vertex.xyz += mul((float3x3)unity_WorldToObject, sway);
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            // Azure-tipped strands are the only coloured pixels in the card texture.
            float tip = saturate((c.b - c.r) * 2.5);
            float3 tint = _Color.rgb * lerp(1 - _ColorVariation, 1 + _ColorVariation, frac(IN.hang.y * 13.7));
            o.Albedo = lerp(c.rgb * tint, _TipColor.rgb, tip);
            o.Alpha = c.a;
            o.Normal = float3(0, 0, IN.facing > 0 ? 1 : -1);
            o.Smoothness = _Smoothness;

            // Ambient from the light volume, taken from both sides of the card: thin threads let light through.
            float3 n = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            IslandLightSH(IN.worldPos, L0, L1r, L1g, L1b);
            float3 front = LightVolumeEvaluate(n, L0, L1r, L1g, L1b);
            float3 back = LightVolumeEvaluate(-n, L0, L1r, L1g, L1b);
            o.Emission = o.Albedo * lerp(front, (front + back) * 0.5 + back * 0.25, _Translucency) + _TipGlow.rgb * tip;
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/VertexLit"
}
