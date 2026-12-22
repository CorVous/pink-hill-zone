// Pink Hill Zone shin fog: a soft, even blanket of fog lying shin deep wherever the rolling fog is, lit in patches by the Lace Lantern
// (ShinShape.cginc and ShinFog.cginc have the method). A layer of its own, drawn just before RollingFog, so switching this object
// off leaves the world as it was. Uses the same grid of world directions and outline mixing as the other fogs (FogScreen.cginc).
Shader "PinkHillZone/ShinFog"
{
    Properties
    {
        [Header(Shape. Height and banks are on ShinShape.mat)]
        _Highest ("Nothing stands higher than (m)", Range(0.2, 2)) = 0.9
        _Thickness ("Hides things (per metre)", Range(0.2, 20)) = 8
        _Curls ("How far curls push the top (share of its height)", Range(0, 1)) = 0.5
        _Patchy ("How much denser curls are than gaps (doublings)", Range(0, 8)) = 6.5
        _Fullness ("Low fog is thinner: full from 1 / this (m)", Range(1, 10)) = 2
        _CurlSize ("Size of one tile of curls (m)", Range(1, 30)) = 2.8
        _Away ("Light with the lantern behind you (share)", Range(0, 1)) = 0.5
        _Reach ("Gone by (m)", Range(40, 600)) = 320

        [Header(Light)]
        _Gloom ("Light lost on the way down (per metre)", Range(0, 12)) = 1.3
        [HDR] _Shade ("In the shade", Color) = (0.11, 0.08, 0.24, 1)
        [HDR] _Light ("In the Lace Lantern's light", Color) = (1.18, 0.92, 1.03, 1)
        [HDR] _FootShade ("In the shade, at the column's foot", Color) = (0.2, 0.15, 0.2, 1)
        [HDR] _FootLight ("In the light, at the column's foot", Color) = (1.12, 0.98, 0.9, 1)
        _FootTint ("That colour fades over (m)", Range(10, 300)) = 80
        [HDR] _Glow ("Added when looking towards it", Color) = (0.5, 0.38, 0.37, 1)
        _Lantern ("Where the light comes from", Vector) = (-314, 205, 134, 0)

        [Header(Movement)]
        [NoScaleOffset] _HillTex ("How it runs over the hills (FlowMap~)", 2D) = "black" {}
        _Speed ("Speed (times), the same as the shape", Range(0, 3)) = 1
        _Lasts ("Seconds each copy lasts, the same as the shape", Range(4, 30)) = 10
        _Foot ("Where the column lands (xz), its radius (w), the same as the shape", Vector) = (0, 1.4, 0, 45)
        _Rising ("Curls rise (m per s)", Range(0, 0.2)) = 0.03

        [Header(Maps)]
        [NoScaleOffset] _GroundTex ("Height of the ground, 16 bit", 2D) = "black" {}
        [NoScaleOffset] _ShapeTex ("The fog's top, and patches of light (ShinShape)", 2D) = "black" {}
        [NoScaleOffset] _GatherTex ("Where fog may lie (R), where the lantern gets past the trees (G)", 2D) = "white" {}
        [NoScaleOffset] _WispTex ("Curls, smooth 3D noise", 3D) = "gray" {}
        _GroundRange ("Lowest height, and range (xy)", Vector) = (-40, 100, 0, 0)
        _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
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
            #include "Packages/com.mochie.shaders/Common/Utilities.cginc" // DitherTo8Bit (MIT)

            sampler2D _GroundTex, _GatherTex, _ShapeTex;
            sampler3D _WispTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "Assets/PinkHillZone/Fog/FogScreen.cginc"
            float4 _TerrainRect, _GroundRange, _Shade, _Light, _Glow, _Lantern;
            float _Rising;

            float4 ShinUV(float2 xz) { return float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0); }
            float ShinGround(float2 xz) { return _GroundRange.x + _GroundRange.y * tex2Dlod(_GroundTex, ShinUV(xz)).r; }
            float2 ShinSpot(float2 xz) { return tex2Dlod(_GatherTex, ShinUV(xz)).rg; }
            float2 ShinMap(float2 xz) { return tex2Dlod(_ShapeTex, ShinUV(xz)).rg; }
            // Whole mips only: reading between two costs a quarter of the whole fog, and this noise is too smooth to show the change.
            float ShinCurlAt(float3 p, float blur) { return tex3Dlod(_WispTex, float4(p, round(log2(max(blur * 64.0, 1.0))))).r; }
            #include "ShinFog.cginc"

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

            // The fog up to a depth: its light (rgb) and how much it covers (a).
            float4 ShinUpTo(float3 dir, float raw, float rawNear, float behind)
            {
                float ahead = 1.0 / max(dot(dir, -UNITY_MATRIX_V[2].xyz), 0.001);
                float rayLen = raw <= 0.0 ? 1e6 : LinearEyeDepth(raw) * ahead, nearLen = behind > 0.0 ? LinearEyeDepth(rawNear) * ahead : rayLen;
                return ShinWalk(_WorldSpaceCameraPos, dir, rayLen, nearLen, behind, _Lantern.xyz, _Shade.rgb, _Light.rgb, _Glow.rgb);
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 dir = normalize(i.rayDir);
                float raw, front, back;
                float behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);
                // Cameras without a depth texture read flat grey (see RollingFog). With nothing to stop it, the fog stays away.
                if (abs(raw - 0.2158) < 0.0005) return 0.0;

                _Risen = _Rising * _Time.y;
                float4 fog = ShinUpTo(dir, behind > 0.0 ? back : raw, front, behind);
                return float4(DitherTo8Bit(fog.rgb, i.pos.xy), fog.a);
            }
            ENDCG
        }
    }
    FallBack Off
}
