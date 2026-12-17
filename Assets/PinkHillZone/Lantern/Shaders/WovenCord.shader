// Pink Hill Zone woven cord: one material for everything in the Lace Lantern and Net Pavilion that is built from the island's trees.
// Vertex colour stains the wood, and each vertex picks one of eight tiling surfaces (twig, ringed bark, twisted wood, root bark, bark fibre, planks, log end, rope).
// Light: PinkHillLight.cginc, with the baked VRC Light Volume (MIT) and the lantern.
Shader "PinkHillZone/WovenCord"
{
    Properties
    {
        [NoScaleOffset] _CordTex ("Cord surfaces (RGB shade, A height)", 2DArray) = "" {}
        [NoScaleOffset] _CordNormal ("Cord normal maps", 2DArray) = "" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _BumpScale ("Normal strength", Range(0, 2)) = 1
        _SheenColor ("Wool sheen", Color) = (1, 0.88, 0.84, 1)
        _Sheen ("Sheen strength", Range(0, 1)) = 0.3

        [Header(Light from the lantern)]
        [HDR] _LanternColor ("Light coming through the lace", Color) = (1, 0.72, 0.42, 1)
        [HDR] _LampColor ("Little lamps", Color) = (2.2, 1.7, 1.0, 1)

        // The scene sun is baked only, so these unlightmapped objects add it here.
        [Header(Sun)]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0.78, 0.61, 0.53, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
        _SunWrap ("Soft wrap of sun around the cord", Range(0, 1)) = 0.3
        _VolumeTop ("Highest point the Light Volume reaches (m)", Float) = 46
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        Cull [_Cull]

        CGPROGRAM
        #pragma surface surf PinkHill vertex:vert addshadow nolightmap nodynlightmap nodirlightmap noshadow noambient dithercrossfade finalcolor:clean
        #pragma target 4.5
        #pragma multi_compile_instancing
        #pragma require 2darray
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/PinkHillLight.cginc"

        UNITY_DECLARE_TEX2DARRAY(_CordTex);
        UNITY_DECLARE_TEX2DARRAY(_CordNormal);
        fixed4 _Color, _SheenColor;
        half _BumpScale, _Sheen, _SunWrap;
        half4 _LanternColor, _LampColor, _SunColor;
        float4 _SunDir;
        float _VolumeTop;

        struct Input
        {
            float4 cordUV;     // xy on the cord, z which surface, w lantern light
            half4 dye;         // stain, and lamp glow
            float3 worldPos;
            float3 worldNormal;
            float3 ambient;    // from the light volume, read once per vertex
            float3 ambientDir;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.cordUV = float4(v.texcoord.xy, v.texcoord1.xy);
            o.dye = half4(GammaToLinearSpace(v.color.rgb), v.color.a);
            #ifndef UNITY_PASS_SHADOWCASTER
            float3 p = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
            p.y = min(p.y, _VolumeTop);  // the lantern is taller than the volume
            PinkHillAmbient(p, UnityObjectToWorldNormal(v.normal), o.ambient, o.ambientDir);
            #endif
        }

        // A pixel on the very edge of a cord can come out as not-a-number, which shows black and flashes with bloom. Use the dye there.
        void clean(Input IN, SurfaceOutput o, inout fixed4 c)
        {
            #ifdef UNITY_PASS_FORWARDADD
            half3 fallback = 0;
            #else
            half3 fallback = saturate(IN.dye.rgb) * (0.5 + _LanternColor.rgb * saturate(IN.cordUV.w));
            #endif
            bool bad = any((asuint(float3(c.rgb)) & 0x7f800000) == 0x7f800000) || dot(c.rgb, 1) <= 0.0001;
            c.rgb = bad ? fallback : min(c.rgb, 8);
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            float3 uv = float3(IN.cordUV.xy, round(IN.cordUV.z));
            fixed4 cord = UNITY_SAMPLE_TEX2DARRAY(_CordTex, uv);
            o.Normal = UnpackScaleNormal(UNITY_SAMPLE_TEX2DARRAY(_CordNormal, uv), _BumpScale);
            half3 dye = IN.dye.rgb;
            half3 shade = cord.rgb / 0.214;  // mid grey is neutral
            o.Albedo = saturate(dye * shade * _Color.rgb);
            o.Albedo *= lerp(1, 0.15 + 0.85 * saturate(_LampColor.a), IN.dye.a);  // a lamp that is out (alpha 0) is dull, pale cloth or not

            float3 n = WorldNormalVector(IN, o.Normal);
            float3 amb = IN.ambient * max(1 + dot(n, IN.ambientDir), 0);
            float facing = saturate(dot(normalize(_WorldSpaceCameraPos - IN.worldPos), n));
            float edge = 1 - facing;
            float rim = edge * edge * edge;
            float sunN = (dot(n, PinkHillToSun(IN.worldPos, _SunDir)) + _SunWrap) / (1 + _SunWrap);
            float3 sun = _SunColor.rgb * saturate(sunN);
            o.Emission = o.Albedo * (amb + sun) + _SheenColor.rgb * rim * _Sheen * (amb + sun * 0.5) * saturate(dye + 0.2) + PinkHillGloss(IN.ambient, facing);
            // light soaking through the yarn from the glowing cloth behind it, strongest round the edges of each cord
            o.Emission += dye * lerp(0.55, 1, saturate(shade)) * _LanternColor.rgb * IN.cordUV.w * (0.65 + 0.6 * edge * sqrt(edge));
            o.Emission += dye * _LampColor.rgb * IN.dye.a;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
