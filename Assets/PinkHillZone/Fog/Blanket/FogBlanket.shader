// Pink Hill Zone fog blanket: fog lying shin deep on the rug wherever the rolling fog is (FogBlanket.cginc has the method).
// A layer of its own, drawn just before RollingFog, so switching this object off leaves the fog as it was.
// Uses the same grid of world directions and the same outline mixing as the other fogs (FogScreen.cginc).
Shader "PinkHillZone/FogBlanket"
{
    Properties
    {
        [Header(Shape)]
        _Depth ("How high the tallest banks stand (m)", Range(0.1, 2)) = 0.66
        _Hollows ("How high it lies between banks", Range(0, 1)) = 0.4
        _Wisps ("How far wisps feather it (m)", Range(0, 1)) = 0.62
        _WispSize ("Size of one tile of wisps (m)", Range(1, 30)) = 8
        _Curl ("How much thicker and thinner wisps make it", Range(0, 4)) = 1.5
        _Blur ("Wisps smaller than this share of a step are left out", Range(0, 2)) = 0.8
        _Thickness ("Hides things (per metre)", Range(0.2, 12)) = 8
        _Gloom ("Light lost going down into a bank (per metre)", Range(0, 6)) = 2.2
        [Toggle(BLANKET_LIGHT)] _Cheaper ("Cheaper: fewer steps, plainer wisps", Float) = 0
        _Reach ("Gone by (m)", Range(40, 400)) = 220

        [Header(Movement)]
        _Wind ("Drift, metres per second (xy), the same as the banks", Vector) = (0.22, 0.12, 0, 0)
        _Rolling ("Wisps rise (metres per second)", Range(0, 0.2)) = 0.03

        [Header(Light)]
        [HDR] _Shade ("Away from the Lace Lantern", Color) = (0.08, 0.06, 0.15, 1)
        [HDR] _Warm ("From the Lace Lantern", Color) = (0.88, 0.68, 0.71, 1)
        [HDR] _Glow ("Added when looking towards it", Color) = (0.42, 0.33, 0.33, 1)
        _Lantern ("Where the Lace Lantern shines from", Vector) = (-314, 205, 134, 0)

        [Header(Ground)]
        [NoScaleOffset] _GroundTex ("Height of the ground, 16 bit", 2D) = "black" {}
        [NoScaleOffset] _CoverTex ("Where the world's fog lies, and its banks (BlanketCover)", 2D) = "black" {}
        [NoScaleOffset] _GatherTex ("Where fog may lie (R), where the lantern reaches (G)", 2D) = "white" {}
        _GroundRange ("Lowest height, and range (xy)", Vector) = (-40, 100, 0, 0)
        _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
        [NoScaleOffset] _WispTex ("Wisps, smooth 3D noise", 3D) = "gray" {}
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
            #pragma shader_feature_local_fragment BLANKET_LIGHT
            #if defined(BLANKET_LIGHT)
                #define BLANKET_STEPS 18
            #endif

            #include "UnityCG.cginc"

            sampler2D _GroundTex, _GatherTex, _CoverTex;
            sampler3D _WispTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "Assets/PinkHillZone/Fog/FogScreen.cginc"
            float4 _TerrainRect, _GroundRange, _Wind, _Shade, _Warm, _Glow, _Lantern;
            float _Rolling;

            float4 BlanketUV(float2 xz) { return float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0); }
            float BlanketGround(float2 xz) { return _GroundRange.x + _GroundRange.y * tex2Dlod(_GroundTex, BlanketUV(xz)).r; }
            float2 BlanketSpot(float2 xz) { return tex2Dlod(_GatherTex, BlanketUV(xz)).rg; }
            float2 BlanketMap(float2 xz) { return tex2Dlod(_CoverTex, BlanketUV(xz)).rg; }
            float BlanketWispAt(float3 p, float blur) { return tex3Dlod(_WispTex, float4(p, log2(max(blur * 64.0, 1.0)))).r; }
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
                return BlanketWalk(_WorldSpaceCameraPos, dir, rayLen, _Lantern.xyz, _Shade.rgb, _Warm.rgb, _Glow.rgb);
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 dir = normalize(i.rayDir);
                float raw, front, back;
                float behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);
                // Cameras without a depth texture read flat grey (see RollingFog). With nothing to stop it, the blanket stays away.
                if (abs(raw - 0.2158) < 0.0005) return 0.0;

                _Adrift = float3(_Wind.x, _Rolling, _Wind.y) * _Time.y;
                float4 fog = BlanketUpTo(dir, behind > 0.0 ? front : raw);
                [branch] if (behind > 0.0) fog = lerp(fog, BlanketUpTo(dir, back), behind);
                return fog;
            }
            ENDCG
        }
    }
    FallBack Off
}
