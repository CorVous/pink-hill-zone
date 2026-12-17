// Pink Hill Zone forest cards: alpha-tested foliage cards (fir boughs, leaf clusters, lace fans, ground cover).
// Two-sided, lit from both faces so thin foliage lets light through, and swaying
// in a slow wind.
// Mesh contract: UV0 = card texture coords. Vertex colour R = how far out the vertex sways (0 rooted, 1 free tip),
// G = random seed per card.
// With "Face the viewer" on (far ground cover), each plant is one outline-fitted strip of 4 quads that turns to the
// viewer, and leans back when seen from above: position = the plant's root, UV1 = the vertex's offset from it (across, up) in metres.
// With "Only from far above" on (ground cover from above), a card shows only beyond the distance where the LOD Groups drop the
// real plants, and only to a viewer who looks down on it. Vertex colour G also spreads the change over some distance.
// Light: PinkHillLight.cginc, with the baked VRC Light Volume (MIT) and the lantern.
Shader "PinkHillZone/ForestCard"
{
    Properties
    {
        _MainTex ("Card (RGB) coverage (A)", 2D) = "white" {}
        [Normal] _BumpMap ("Normal map", 2D) = "bump" {}
        _BumpScale ("Normal strength", Float) = 1
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _ColorVariation ("Colour variation per card", Range(0, 1)) = 0.2
        _Cutoff ("Alpha cutoff", Range(0, 1)) = 0.45
        _Translucency ("Light through the card", Range(0, 1)) = 0.5
        _WindStrength ("Wind sway (m)", Float) = 0.15
        _WindSpeed ("Wind speed", Float) = 0.6

        [Toggle(_FACE_VIEWER)] _FaceViewer ("Face the viewer (strip meshes only)", Float) = 0

        [Toggle(_FAR_ABOVE)] _FarAbove ("Only from far above (merged patches only)", Float) = 0
        _FarFrom ("Real plants end at (m, with a 90 degree view)", Float) = 115

        // The scene sun is baked only, so these unlightmapped plants add it here.
        [Header(Sun)]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0.78, 0.61, 0.53, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
    }
    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        Cull Off

        CGPROGRAM
        #pragma surface surf PinkHill vertex:vert alphatest:_Cutoff addshadow nolightmap nodynlightmap nodirlightmap noshadow noambient dithercrossfade
        #pragma target 4.5
        #pragma multi_compile_instancing
        #pragma instancing_options lodfade
        #pragma shader_feature_local _FACE_VIEWER
        #pragma shader_feature_local _FAR_ABOVE
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/PinkHillLight.cginc"

        sampler2D _MainTex, _BumpMap;
        fixed4 _Color;
        half4 _SunColor;
        float4 _SunDir;
        half _BumpScale, _ColorVariation, _Translucency, _WindStrength, _WindSpeed;
        float _FarFrom;

        struct Input
        {
            float2 uv_MainTex;
            float seed;
            float3 worldPos;
            fixed facing : VFACE;
            float3 worldNormal;
            // Ambient light, read from the light volume once per vertex: it changes far slower than the meshes are dense.
            float3 ambient;
            float3 ambientDir;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            v.vertex.w = 1; // the ground cover cells' compressed positions leave this at 0
            #ifdef _FACE_VIEWER
            #if defined(USING_STEREO_MATRICES)
            float3 cam = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5;
            #else
            float3 cam = _WorldSpaceCameraPos;
            #endif
            float3 to = mul(unity_WorldToObject, float4(cam, 1)).xyz - v.vertex.xyz;
            float away = max(length(to.xz), 1e-4);
            float2 d = to.xz / away;
            float up = saturate(to.y / length(to));             // sine of how high up the viewer is
            float lean = up * smoothstep(0.1, 0.35, up) * 0.94; // not quite flat, so it stays clear of the ground
            float upright = sqrt(1 - lean * lean);
            float3 across = float3(-d.y, 0, d.x);
            v.vertex.xyz += across * v.texcoord1.x + float3(-d.x * lean, upright, -d.y * lean) * v.texcoord1.y;
            v.normal = float3(d.x * upright, lean, d.y * upright);
            v.tangent = float4(across, -1);
            #endif
            float3 origin = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
            o.seed = v.color.g + frac(dot(origin.xz, float2(0.173, 0.291)));
            float3 wp = mul(unity_ObjectToWorld, v.vertex).xyz;
            #ifdef _FAR_ABOVE
            float3 toViewer = _WorldSpaceCameraPos - wp;
            float dist = length(toViewer);
            if (dist < _FarFrom * abs(UNITY_MATRIX_P._m11) * lerp(0.82, 0.96, v.color.g) || toViewer.y < dist * lerp(0.1, 0.2, v.color.g))
            {
                v.vertex.xyz = asfloat(0x7fc00000);
                return;
            }
            #endif
            float h = v.color.r;
            float ph = _Time.y * _WindSpeed + dot(wp.xz, float2(0.09, 0.06)) + v.color.g * 6.2831853;
            float3 sway = float3(sin(ph) + 0.4 * sin(ph * 2.3), sin(ph * 1.7) * 0.3, cos(ph * 0.83) * 0.6) * _WindStrength * h * h;
            v.vertex.xyz += mul((float3x3)unity_WorldToObject, sway);
            #ifndef UNITY_PASS_SHADOWCASTER
            float3 lp = wp + sway;
            lp.y = min(lp.y, 46);  // leaves on the lantern's crown are higher than the Light Volume reaches
            PinkHillIslandAmbient(lp, UnityObjectToWorldNormal(v.normal), o.ambient, o.ambientDir);
            #endif
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            float3 tint = _Color.rgb * lerp(1 - _ColorVariation, 1 + _ColorVariation, frac(IN.seed * 13.7));
            o.Albedo = c.rgb * tint;
            o.Alpha = c.a;
            o.Normal = UnpackScaleNormal(tex2D(_BumpMap, IN.uv_MainTex), _BumpScale);
            o.Normal.z *= IN.facing > 0 ? 1 : -1;

            float3 n = WorldNormalVector(IN, o.Normal);
            float side = dot(n, IN.ambientDir);                  // front is 1 + side, back is 1 - side
            float amb = lerp(1 + side, 1.25 - side * 0.25, _Translucency);
            float s = dot(n, PinkHillToSun(IN.worldPos, _SunDir));
            float3 sun = _SunColor.rgb * (s > 0 ? s : -s * _Translucency * 0.8);
            o.Emission = o.Albedo * (IN.ambient * amb + sun) + IN.ambient * 0.012;   // the last bit is the sky mirrored in the leaf
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/VertexLit"
}
