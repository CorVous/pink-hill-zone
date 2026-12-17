// Pink Hill Zone forest bark: painted cord colour and normal maps on low-poly trunks, with a tiling photo bark
// (recoloured to the plant) layered on top for close-up detail, a soft velvet sheen at grazing angles (the cords
// are yarn) and a little per-tree colour variation so instanced trees don't match.
// Detail maps: RGB multiplies the painted colour (linear 0.25 is neutral).
// Exposed wood (the fir's pale stripes): where the bark has split, the tree's inner wood shows, set back from the bark.
// Painted map alpha is the distance to the split's edge: 0.5 at the edge, 1 about 12 cm into the wood.
// Light: PinkHillLight.cginc, with the baked VRC Light Volume (MIT) and the lantern.
Shader "PinkHillZone/ForestBark"
{
    Properties
    {
        _MainTex ("Painted colour (RGB) exposed wood (A)", 2D) = "white" {}
        [Normal] _BumpMap ("Normal map", 2D) = "bump" {}
        _BumpScale ("Normal strength", Float) = 1
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _ColorVariation ("Colour variation per tree", Range(0, 1)) = 0.12
        _SheenColor ("Velvet sheen", Color) = (0.9, 0.75, 0.85, 1)
        _Sheen ("Sheen strength", Range(0, 1)) = 0.35

        [Header(Photo bark)]
        _DetailMap ("Bark (RGB)", 2D) = "grey" {}
        [Normal] _DetailBump ("Bark normal map", 2D) = "bump" {}
        _DetailTiling ("Tiles around, tiles up (or tiles per metre)", Vector) = (3, 16, 0, 0)
        _DetailStrength ("Bark colour strength", Range(0, 1)) = 1
        _DetailBumpScale ("Bark normal strength", Float) = 1
        [Toggle(_SIDE_PROJECTION)] _SideProjection ("Project from the sides (for trunks without wrapped UVs)", Float) = 0

        [Header(Exposed wood)]
        [Toggle(_SECOND_BARK)] _SecondBark ("Show inner wood where the bark has split", Float) = 0
        _DetailMap2 ("Wood (RGB)", 2D) = "grey" {}
        [Normal] _DetailBump2 ("Wood normal map", 2D) = "bump" {}
        _WoodColor ("Wood colour", Color) = (0.93, 0.8, 0.66, 1)
        _WoodEdge ("Wood colour beside the bark", Color) = (0.66, 0.36, 0.34, 1)

        // The scene sun is baked only, so these unlightmapped plants add it here.
        [Header(Sun)]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0.78, 0.61, 0.53, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
        _SunWrap ("Soft wrap of sun around the trunk", Range(0, 1)) = 0.3
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        #pragma surface surf PinkHill vertex:vert addshadow nolightmap nodynlightmap nodirlightmap noshadow noambient dithercrossfade
        #pragma target 4.5
        #pragma multi_compile_instancing
        #pragma instancing_options lodfade
        #pragma shader_feature_local _SIDE_PROJECTION
        #pragma shader_feature_local _SECOND_BARK
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/PinkHillLight.cginc"

        sampler2D _MainTex, _BumpMap, _DetailMap, _DetailBump;
        #ifdef _SECOND_BARK
        sampler2D _DetailMap2, _DetailBump2;
        fixed4 _WoodColor, _WoodEdge;
        #endif
        fixed4 _Color, _SheenColor;
        half _BumpScale, _ColorVariation, _Sheen, _SunWrap, _DetailStrength, _DetailBumpScale;
        half4 _SunColor;
        float4 _SunDir, _DetailTiling;

        struct Input
        {
            float2 uv_MainTex;
            float3 worldPos;
            float3 worldNormal;
            #ifdef _SIDE_PROJECTION
            float3 objPos;
            float3 objNormal;
            #endif
            // Ambient light, read from the light volume once per vertex: it changes far slower than the meshes are dense.
            float3 ambient;
            float3 ambientDir;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            #ifdef _SIDE_PROJECTION
            o.objPos = v.vertex.xyz;
            o.objNormal = v.normal;
            #endif
            #ifndef UNITY_PASS_SHADOWCASTER
            PinkHillIslandAmbient(mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz, UnityObjectToWorldNormal(v.normal), o.ambient, o.ambientDir);
            #endif
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            float3 origin = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
            float seed = frac(dot(origin.xz, float2(0.173, 0.291)) * 7.31);
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            half3 macroN = UnpackScaleNormal(tex2D(_BumpMap, IN.uv_MainTex), _BumpScale);

            half4 detail;
            half3 bump;
            half sheen = _Sheen;
            #ifdef _SIDE_PROJECTION
            // Bark projected from two sides, so the grain runs up the trunk without needing wrapped UVs.
            float3 on = normalize(IN.objNormal);
            float2 w = pow(abs(on.xz) + 0.001, 6);
            w /= w.x + w.y;
            float2 uvX = IN.objPos.zy * _DetailTiling.xy;
            float2 uvZ = IN.objPos.xy * _DetailTiling.xy + 0.37;
            detail = tex2D(_DetailMap, uvX) * w.x + tex2D(_DetailMap, uvZ) * w.y;
            half3 bx = UnpackScaleNormal(tex2D(_DetailBump, uvX), _DetailBumpScale);
            half3 bz = UnpackScaleNormal(tex2D(_DetailBump, uvZ), _DetailBumpScale);
            float3 dObj = float3(0, bx.y, bx.x) * w.x + float3(bz.x, bz.y, 0) * w.y;
            float3 dW = mul((float3x3)unity_ObjectToWorld, dObj);
            float3 t = WorldNormalVector(IN, float3(1, 0, 0));
            float3 b = WorldNormalVector(IN, float3(0, 1, 0));
            bump = half3(dot(dW, t), dot(dW, b), 1);
            #else
            float2 uvD = IN.uv_MainTex * _DetailTiling.xy;
            detail = tex2D(_DetailMap, uvD);
            bump = UnpackScaleNormal(tex2D(_DetailBump, uvD), _DetailBumpScale);
            #ifdef _SECOND_BARK
            // The bark's own ridges decide where it has torn, so the edge is as fine as the bark photo.
            half wood = saturate((c.a - 0.5 - (dot(detail.rgb, 0.333) - 0.25) * 0.9) * 9 + 0.5);
            half inward = saturate(c.a * 2 - 1);
            half3 woodColor = lerp(_WoodEdge.rgb, _WoodColor.rgb, smoothstep(0.05, 0.7, inward));
            woodColor *= lerp(0.4, 1, smoothstep(0, 0.45, inward));  // shade under the bark's lip
            c.rgb = lerp(c.rgb, woodColor, wood);
            detail = lerp(detail, tex2D(_DetailMap2, uvD), wood);
            bump = lerp(bump, UnpackScaleNormal(tex2D(_DetailBump2, uvD), _DetailBumpScale), wood);
            sheen *= 1 - wood;
            #endif
            #endif

            half3 grain = lerp(1, detail.rgb * 4, _DetailStrength);
            o.Albedo = saturate(c.rgb * grain * _Color.rgb * lerp(1 - _ColorVariation, 1 + _ColorVariation, seed));
            o.Normal = normalize(half3(macroN.xy + bump.xy, macroN.z));

            float3 n = WorldNormalVector(IN, o.Normal);
            float3 amb = IN.ambient * max(1 + dot(n, IN.ambientDir), 0);
            float facing = saturate(dot(normalize(_WorldSpaceCameraPos - IN.worldPos), n));
            float rim = (1 - facing) * (1 - facing) * (1 - facing);
            float sunN = (dot(n, PinkHillToSun(IN.worldPos, _SunDir)) + _SunWrap) / (1 + _SunWrap);
            float3 sun = _SunColor.rgb * saturate(sunN);
            o.Emission = o.Albedo * (amb + sun) + _SheenColor.rgb * rim * sheen * (amb + sun * 0.5) + PinkHillGloss(IN.ambient, facing);
        }
        ENDCG
    }
    FallBack "Diffuse"
}
