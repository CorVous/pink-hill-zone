// Pink Hill Zone moss hummocks: photo moss (recoloured) on low mounds, with a few stacked shells close up so the
// moss has depth at its edge.
// Mesh contract (same as GroundPile): UV0 = position on the mound in metres, UV2.x = shell height 0..1 (0 = the
// solid base), vertex colour R = moss amount (0 at the ragged edge).
// With "Far block" on, hundreds of cells are one mesh: UV3 = the middle (xyz) and size (w) of the hummock's cell, and it is
// dropped while its cell is near enough to draw itself.
// Moss map: RGB colour, A = moss height.
// Light: PinkHillLight.cginc, with the baked VRC Light Volume (MIT) and the lantern.
Shader "PinkHillZone/ForestMoss"
{
    Properties
    {
        _MainTex ("Moss (RGB) height (A)", 2D) = "white" {}
        [Normal] _BumpMap ("Moss normal map", 2D) = "bump" {}
        _BumpScale ("Normal strength", Float) = 1
        _Tiling ("Tiles per metre", Float) = 1.1
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _EdgeColor ("Colour at the edge", Color) = (0.75, 0.55, 0.6, 1)
        _SunWrap ("Soft wrap of sun", Range(0, 1)) = 0.3

        [Toggle(_FARBLOCK)] _FarBlock ("Far block: many cells in one mesh", Float) = 0
        _FarBelow ("Far block: drawn when the cell's share of the screen is under", Float) = 0.2

        [Header(Sun)]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0.78, 0.61, 0.53, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
    }
    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        Cull Off

        CGPROGRAM
        #pragma surface surf PinkHill vertex:vert addshadow nolightmap nodynlightmap nodirlightmap noshadow noambient dithercrossfade
        #pragma target 4.5
        #pragma multi_compile_instancing
        #pragma instancing_options lodfade
        #pragma shader_feature_local _FARBLOCK
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/PinkHillLight.cginc"

        sampler2D _MainTex, _BumpMap;
        fixed4 _Color, _EdgeColor;
        half4 _SunColor;
        float4 _SunDir;
        half _BumpScale, _SunWrap;
        float _Tiling, _FarBelow;

        struct Input
        {
            float4 moss;    // xy = metres on the mound, z = shell height, w = moss amount
            float3 worldPos;
            float3 worldNormal;
            // Ambient light, read from the light volume once per vertex: it changes far slower than the meshes are dense.
            float3 ambient;
            float3 ambientDir;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            #ifdef _FARBLOCK
            #if defined(USING_STEREO_MATRICES)
            float3 viewer = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5;
            #else
            float3 viewer = _WorldSpaceCameraPos;
            #endif
            // The same measure the LOD groups use, at a LOD bias of 2. A vertex that is not a number drops its triangle.
            UNITY_BRANCH if (v.texcoord3.w * abs(unity_CameraProjection._m11) > _FarBelow * distance(viewer, v.texcoord3.xyz))
            {
                v.vertex.xyz = asfloat(0x7fc00000).xxx;
                return;
            }
            #endif
            o.moss = float4(v.texcoord.xy, v.texcoord1.x, v.color.r);
            #ifndef UNITY_PASS_SHADOWCASTER
            PinkHillIslandAmbient(mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz, UnityObjectToWorldNormal(v.normal), o.ambient, o.ambientDir);
            #endif
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            float2 uv = IN.moss.xy * _Tiling;
            fixed4 c = tex2D(_MainTex, uv);
            fixed big = tex2D(_MainTex, uv * 0.23 + 0.4).a;
            half amount = saturate(IN.moss.w * 1.6);
            clip(IN.moss.z > 0.01 ? c.a * amount - IN.moss.z * 0.75 : IN.moss.w - 0.12 - big * 0.25);

            half shade = IN.moss.z > 0.01 ? 0.8 + 0.45 * IN.moss.z : 0.85;
            o.Albedo = c.rgb * _Color.rgb * shade * (0.7 + 0.6 * big) * lerp(_EdgeColor.rgb, 1, smoothstep(0.1, 0.6, IN.moss.w));
            o.Normal = UnpackScaleNormal(tex2D(_BumpMap, uv), _BumpScale);

            float3 n = WorldNormalVector(IN, o.Normal);
            n = n.y < 0 ? -n : n;       // ground cover always faces up
            float3 amb = IN.ambient * max(1 + dot(n, IN.ambientDir), 0);
            float sunN = (dot(n, PinkHillToSun(IN.worldPos, _SunDir)) + _SunWrap) / (1 + _SunWrap);
            o.Emission = o.Albedo * (amb + _SunColor.rgb * saturate(sunN)) + IN.ambient * 0.012;
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/VertexLit"
}
