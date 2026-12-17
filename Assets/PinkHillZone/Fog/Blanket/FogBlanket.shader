// Pink Hill Zone fog blanket: fog lying shin deep on the rug wherever the rolling fog is (FogBlanket.cginc has the method).
// A layer of its own, drawn just before RollingFog, so switching this object off leaves the fog as it was.
// Uses the same grid of world directions and the same outline mixing as the other fogs (FogScreen.cginc).
Shader "PinkHillZone/FogBlanket"
{
    Properties
    {
        [Header(Shape)]
        _Depth ("Thickest it can get (m), most of it is about half that", Range(0.1, 2)) = 0.7
        _PuffSize ("Size of its rolls (m)", Range(0.5, 12)) = 4
        _Rolls ("How much its top rolls up and down", Range(0, 1)) = 0.4
        _Thickness ("Hides things (per metre)", Range(0.2, 12)) = 4
        _Reach ("Gone by (m)", Range(40, 400)) = 220

        [Header(Movement)]
        _DriftSpeed ("Drift, metres per second (xy)", Vector) = (0.12, 0.05, 0, 0)
        _Rolling ("Rolling speed", Range(0, 0.05)) = 0.006

        [Header(Light)]
        [HDR] _Shade ("Away from the Lace Lantern", Color) = (0.17, 0.14, 0.26, 1)
        [HDR] _Warm ("From the Lace Lantern", Color) = (0.76, 0.585, 0.62, 1)
        [HDR] _Glow ("Added when looking towards it", Color) = (0.34, 0.27, 0.28, 1)
        _Relief ("How much puffs stand out", Range(0, 3)) = 0.9
        _Lantern ("Where the Lace Lantern shines from", Vector) = (-314, 205, 134, 0)

        [Header(Ground)]
        [NoScaleOffset] _GroundTex ("Height of the ground, 16 bit", 2D) = "black" {}
        [NoScaleOffset] _CoverTex ("Where the world's fog lies (BlanketCover)", 2D) = "black" {}
        [NoScaleOffset] _GatherTex ("Where fog may lie (R), where the lantern reaches (G)", 2D) = "white" {}
        _GroundRange ("Lowest height, and range (xy)", Vector) = (-40, 100, 0, 0)
        _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
        [HideInInspector] _NoiseTex ("Voronoi 3D noise", 3D) = "white" {}
    }

    SubShader
    {
        Tags { "Queue" = "Transparent-500" "RenderType" = "Transparent" "IgnoreProjector" = "True" "ForceNoShadowCasting" = "True" }
        Cull Off
        ZWrite Off
        ZTest Always
        Blend One OneMinusSrcAlpha

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 5.0
            #pragma multi_compile_instancing

            #include "UnityCG.cginc"

            sampler2D _GroundTex, _GatherTex, _CoverTex;
            sampler3D _NoiseTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "Assets/PinkHillZone/Fog/FogScreen.cginc"
            float4 _TerrainRect, _GroundRange, _DriftSpeed, _Shade, _Warm, _Glow, _Lantern;
            float _Rolling, _Relief;

            float4 BlanketUV(float2 xz) { return float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0); }
            float2 BlanketSpot(float2 xz)
            {
                float4 uv = BlanketUV(xz);
                return float2(_GroundRange.x + _GroundRange.y * tex2Dlod(_GroundTex, uv).r, tex2Dlod(_GatherTex, uv).r);
            }
            float2 BlanketCoverAt(float2 xz) { return tex2Dlod(_CoverTex, BlanketUV(xz)).rg; }
            float BlanketLit(float2 xz) { return tex2Dlod(_GatherTex, BlanketUV(xz)).g; }
            float BlanketNoise(float3 p) { return tex3Dlod(_NoiseTex, float4(p, 0)).r; }
            #include "FogBlanket.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 rayDir : TEXCOORD0;
                float4 screenPos : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                // The mesh holds directions: round (x) and up (y), and how far apart its points are there (z), in radians.
                float3 dir;
                sincos(v.vertex.x, dir.x, dir.z);
                dir.xz *= cos(v.vertex.y);
                dir.y = sin(v.vertex.y);
                if (!FogGridPoint(dir, v.vertex.z * 2.0, o.pos))
                {
                    o.pos = asfloat(0x7fc00000);
                    return o;
                }
                o.rayDir = dir;
                o.screenPos = ComputeScreenPos(o.pos);
                return o;
            }

            // The blanket up to a depth: its light (rgb) and how much it covers (a).
            float4 BlanketUpTo(float3 dir, float raw)
            {
                float rayLen = raw <= 0.0 ? 1e6 : LinearEyeDepth(raw) / max(dot(dir, -UNITY_MATRIX_V[2].xyz), 0.001);
                float seen, steps;
                float covers = 1.0 - BlanketMarch(_WorldSpaceCameraPos, dir, rayLen, seen, steps);
                if (covers < 0.002) return 0.0;
                float3 p = _WorldSpaceCameraPos + dir * seen;
                return float4(BlanketLight(p, dir, seen, normalize(_Lantern.xyz - p), _Shade.rgb, _Warm.rgb, _Glow.rgb, _Relief) * covers, covers);
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 dir = normalize(i.rayDir);
                float raw, front, back;
                float behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);
                // Cameras without a depth texture read flat grey (see RollingFog). With nothing to stop it, the blanket stays away.
                if (abs(raw - 0.2158) < 0.0005) return 0.0;

                _Drift = _DriftSpeed.xy * _Time.y;
                _Churn = _Rolling * _Time.y;
                float4 fog = BlanketUpTo(dir, behind > 0.0 ? front : raw);
                [branch] if (behind > 0.0) fog = lerp(fog, BlanketUpTo(dir, back), behind);
                return fog;
            }
            ENDCG
        }
    }
    FallBack Off
}
