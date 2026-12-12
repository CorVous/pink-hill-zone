// Grass for Pink Hill Zone, with no scripts. One mesh holds a square tile of tufts, and the vertex shader
// wraps each tuft to its nearest repeat around the camera. So tufts stay put on the hills while the tile
// follows the player, and the grass costs the same anywhere on the map.
//
// It takes its colour from a top-down picture of the lit ground, so it matches the hills at any distance
// and blends into them where it fades out. Re-capture that picture if the hills or their lighting change.
Shader "PinkHillZone/HillGrass"
{
    Properties
    {
        [Header(Look)]
        _MainTex ("Blade texture", 2D) = "white" {}
        _TuftScale ("Size", Range(0.25, 8)) = 1
        _Cutoff ("Cut out below brightness", Range(0, 0.5)) = 0.05
        _RootShade ("Root darkness", Range(0, 1)) = 0.55
        _TipBright ("Tip brightness", Range(0.5, 3)) = 1.35
        _BladeHeight ("Height where the tip colour is reached (m)", Range(0.05, 1)) = 0.3

        [Header(Range)]
        _Radius ("Reach from the camera (m)", Float) = 12
        _FadeLength ("Fade length (m)", Float) = 5

        [Header(Wind)]
        _SwayAmount ("Sway (m)", Range(0, 0.2)) = 0.03
        _SwaySpeed ("Sway speed", Range(0, 5)) = 1.2
        _SwayScale ("Sway size (lower is larger)", Range(0.05, 2)) = 0.35

        [HideInInspector] _TileSize ("Tile size (m)", Float) = 24
        [HideInInspector] _GroundTex ("Ground colour (RGB) / grass allowed (A)", 2D) = "white" {}
        [HideInInspector] _HeightTex ("Hills height, one texel per mesh vertex", 2D) = "black" {}
        [HideInInspector] _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-200, -200, 400, 400)
    }

    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        Cull Off

        CGINCLUDE
            #include "UnityCG.cginc"

            sampler2D _MainTex, _GroundTex, _HeightTex;
            float4 _MainTex_TexelSize, _TerrainRect, _HeightTex_TexelSize;
            float _TuftScale, _Cutoff, _RootShade, _TipBright, _BladeHeight, _Radius, _FadeLength, _TileSize;
            float _SwayAmount, _SwaySpeed, _SwayScale;

            struct appdata
            {
                float4 vertex : POSITION;    // Relative to the tuft's root
                float2 uv : TEXCOORD0;
                float3 root : TEXCOORD1;     // xy root position within the tile, z random 0 to 1
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 ground : TEXCOORD1;
                float tip : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            // The same surface the hills' mesh has: a regular grid, every square split along one diagonal.
            float HillHeight(float2 xz)
            {
                float2 cells = _HeightTex_TexelSize.zw - 1.0;
                float2 c = (xz - _TerrainRect.xy) / _TerrainRect.zw * cells;
                float2 i = floor(c);
                float2 f = c - i;
                float2 px = _HeightTex_TexelSize.xy;
                float2 uv = (i + 0.5) * px;
                float h00 = tex2Dlod(_HeightTex, float4(uv, 0, 0)).r;
                float h11 = tex2Dlod(_HeightTex, float4(uv + px, 0, 0)).r;
                if (f.x > f.y)
                {
                    float h10 = tex2Dlod(_HeightTex, float4(uv + float2(px.x, 0), 0, 0)).r;
                    return h00 + f.x * (h10 - h00) + f.y * (h11 - h10);
                }
                float h01 = tex2Dlod(_HeightTex, float4(uv + float2(0, px.y), 0, 0)).r;
                return h00 + f.y * (h01 - h00) + f.x * (h11 - h01);
            }

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);

                // Between the eyes in VR, so both see the same tufts.
                #if defined(USING_STEREO_MATRICES)
                    float3 camera = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5;
                #else
                    float3 camera = _WorldSpaceCameraPos;
                #endif

                float2 root = v.root.xy + _TileSize * round((camera.xz - v.root.xy) / _TileSize);
                float2 mapUV = (root - _TerrainRect.xy) / _TerrainRect.zw;
                float4 ground = tex2Dlod(_GroundTex, float4(mapUV, 0, 0));

                // Tufts shrink away with distance, and where a building stands.
                float fade = saturate((_Radius - length(root - camera.xz)) / _FadeLength);
                fade *= smoothstep(0.9, 1.0, ground.a);
                float2 onMap = step(0.0, mapUV) * step(mapUV, 1.0);
                fade *= onMap.x * onMap.y;

                float3 local = v.vertex.xyz * _TuftScale * fade;

                // Grass bends further the higher up it is, in gusts that travel across the hills.
                float gust = sin(_Time.y * _SwaySpeed + (root.x + root.y) * _SwayScale) + sin(_Time.y * _SwaySpeed * 0.63 + root.x * _SwayScale * 1.7 + v.root.z);
                float bend = saturate(v.vertex.y / _BladeHeight);
                local.xz += _SwayAmount * _TuftScale * gust * bend * bend * fade;

                float3 world = float3(root.x, HillHeight(root), root.y) + local;
                o.pos = UnityWorldToClipPos(world);
                o.uv = v.uv;
                o.ground = ground.rgb;
                o.tip = bend;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);

                float brightness = dot(tex2D(_MainTex, i.uv).rgb, float3(0.3, 0.59, 0.11));
                clip(brightness - _Cutoff);

                // Blades are the ground's colour, darker at the root and brighter at the tip.
                return fixed4(i.ground * lerp(_RootShade, _TipBright, i.tip), 1.0);
            }

            fixed4 fragDepth(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(dot(tex2D(_MainTex, i.uv).rgb, float3(0.3, 0.59, 0.11)) - _Cutoff);
                return 0;
            }
        ENDCG

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #pragma multi_compile_instancing
            ENDCG
        }

        // Puts the blades in the depth texture. Without this, a blade standing above a crest has far hills
        // or sky behind it, and the fog is drawn over it as if the blade were that far away.
        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment fragDepth
            #pragma target 3.5
            #pragma multi_compile_instancing
            ENDCG
        }
    }
    FallBack Off
}
