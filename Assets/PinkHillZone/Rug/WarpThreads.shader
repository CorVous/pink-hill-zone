// Pink Hill Zone: the warp of the loom tree's rugs. A curtain of fine jute threads, close set, running from the fell
// (where the rug is being woven) up into the tree. The backing is woven from these; the pile yarn comes down beside them
// on the cords (WovenCord).
// uv0: x across the warp in metres, y up it in metres. uv1.x: the lantern's light at this point (0 or 1); uv1.y: 0 at the fell to 1 at the top, where the sheet fades out.
// Each thread is drawn by its coverage of the pixel, worked out exactly, so the curtain never shimmers: far away the
// threads blend into a thin veil of the jute's colour.
// Light: the baked VRC Light Volume (MIT) and the sun, as the rug.
Shader "PinkHillZone/WarpThreads"
{
    Properties
    {
        _Jute ("Jute", Color) = (0.62, 0.47, 0.33, 1)
        _Pitch ("Thread spacing (m)", Float) = 0.006
        _Width ("Thread width (m)", Float) = 0.0022
        _Vary ("Thread to thread variation", Range(0, 1)) = 0.35
        [NoScaleOffset] _Threads ("Backing dyes (Rug_BackingThreads)", 2D) = "white" {}
        _Dyed ("Share of threads dyed", Range(0, 1)) = 0.3
        _SunColor ("Sun", Color) = (0.98, 0.8, 0.56, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-314, 205, 134, 1)
        _Fade ("Fade in above the fell (m)", Float) = 0.05

        [Header(Low lying fog trial with the same numbers as RollingFog)]
        [Toggle(_LOWFOG)] _LowFog ("On", Float) = 0
        _LowDensity ("Density up to the base height (per m)", Range(0, 0.3)) = 0.055
        _LowFalloff ("Thins out above it (per m, higher is lower lying)", Range(0.02, 1)) = 0.2
        _LowBase ("Base height (world y, m)", Range(-40, 40)) = -7
        _LowFloor ("None below (world y, m)", Range(-100, 0)) = -22
        _LowReach ("None further from the middle than (m)", Range(100, 800)) = 545
        _LowColor ("The fog's colour x brightness", Vector) = (1.46, 1.41, 1.286, 1)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-10" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 4.5
            #pragma multi_compile_instancing
            #pragma shader_feature_local _LOWFOG
            #include "UnityCG.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"
#ifdef _LOWFOG
            #include "Assets/PinkHillZone/Fog/LowFog.cginc"
            float4 _LowColor;
#endif

            float4 _Jute, _SunColor, _SunDir;
            float _Pitch, _Width, _Vary, _Dyed, _Fade;
            sampler2D _Threads;

            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 uv1 : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 world : TEXCOORD1;
                float3 normal : TEXCOORD2;
                float2 lantern : TEXCOORD3; // x: lantern light, y: how far up the sheet (0 at the fell, 1 at its top)
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex);
                o.world = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.uv = v.uv;
                o.lantern = v.uv1;
                return o;
            }

            // Integral of a thread's profile (1 over a width k of each period, 0 between) from 0 to x, in periods.
            float Ramp(float x, float k) { return floor(x) * k + min(frac(x), k); }

            float hash(float n) { return frac(sin(n * 12.9898) * 43758.5453); }

            half4 frag(v2f i, bool front : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float x = i.uv.x / _Pitch;
                float k = _Width / _Pitch;
                float fw = max(fwidth(x), 1e-4);
                float cover = (Ramp(x + fw * 0.5, k) - Ramp(x - fw * 0.5, k)) / fw;

                // Each thread its own: lighter or darker, some carrying the backing's dyes.
                float id = floor(x);
                float near = saturate(1.5 - fw);                     // threads told apart only when they are wider than a pixel
                float3 jute = _Jute.rgb * lerp(1, lerp(1 - _Vary, 1 + _Vary, hash(id)), near);
                float3 dye = tex2Dlod(_Threads, float4(frac(id * 0.0137 + 0.21), frac(i.uv.y * 0.02 + hash(id + 7.1) * 0.3), 0, 4)).rgb;
                float dyed = step(1 - _Dyed, hash(id + 3.3)) * near;
                float3 col = lerp(jute, dye * dot(_Jute.rgb, float3(0.3, 0.59, 0.11)) * 2.2, dyed * 0.8);
                col = GammaToLinearSpace(col);

                float3 N = normalize(i.normal) * (front ? 1 : -1);
                float3 L0, L1r, L1g, L1b;
                IslandLightSH(i.world, L0, L1r, L1g, L1b);
                float3 amb = max(LightVolumeEvaluate(N, L0, L1r, L1g, L1b), 0);
                // Threads are round: light wraps half way round them whichever side it comes from.
                float sun = saturate(abs(dot(N, PinkHillToSun(i.world, _SunDir))) * 0.6 + 0.4);
                float3 light = amb + _SunColor.rgb * sun * i.lantern.x;

                float a = cover * saturate(i.uv.y / max(_Fade, 1e-4)) * (1 - smoothstep(0.6, 1, i.lantern.y));
                col *= light;
#ifdef _LOWFOG
                float3 ray = i.world - _WorldSpaceCameraPos;     // drawn after the fog, so it has to fog itself
                float away = length(ray);
                col = lerp(max(L0, 0) * _LowColor.rgb, col, exp(-LowFogBetween(_WorldSpaceCameraPos, ray / away, 0, away)));
#endif
                return half4(col, a);
            }
            ENDCG
        }
    }
}
