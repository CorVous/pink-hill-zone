// Pink Hill Zone rug ground: the hills as one hand-carved, cut-pile wool rug, built to be cheap.
//
// The sun never moves, so everything it does to the wool (root shade, occlusion, relief, self shadow, contact shade)
// is baked into two tiling textures instead of being worked out per pixel. Baked shade also averages correctly in the
// mip maps, so the pile settles to a smooth mass with distance instead of turning grainy.
//
// Per pixel:  far   = ground colour, lightmap, swirls, large distant swirls
//             mid   = the above plus pile
//             near  = a few extra reads that slide the swirls and yarn by their height, for true depth in each VR eye
// Per vertex: VRC Light Volumes, swirl coordinates.
// Drawn after other opaque things, so ground hidden behind props, avatars and buildings costs nothing.
//
// The hills mesh is the TOP of the raised pile and all depth goes down from it. People walk on the LOWEST part: the
// collider ("PinkHills Walking Surface") sits 4.5 cm under the mesh. Pixels therefore write the depth of the carved
// surface, not the mesh, so feet show in the low parts and sink into the raised ones.
//
// Trails are worn into the mesh's third UVs (distance from the middle in path widths, how worn, shading of the dip).
// Towards the middle the swirls flatten, the pile mats down and loses its dye, then whole tufts are gone and the woven
// hessian backing shows. Ground away from a trail skips all of it.
//
// Textures (all made for this project):
//   _ColourMap  hills colour in the mesh's UVs
//   _Pile       R = yarn height, G = yarn shade / 2. Fades to flat grey in the mips before tufts reach pixel size
//   _Swirls     RGB = swirl colour and carved shading / 2, A = 0.5 + metres to the nearest swirl edge / 0.06, above 0.5
//               on raised swirls. Distance stays smooth between texels, so walls come out sharper than the texture
//   _Backing    RGB = hessian with its shading, A = thread height. Tiles with the pile
// Lighting: baked lightmap plus VRC Light Volumes' additive lights (MIT).
Shader "PinkHillZone/RugGround"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _Gain ("Brightness", Range(0.5, 2)) = 1
        [NoScaleOffset] _ColourMap ("Ground colour", 2D) = "white" {}

        [Header(Yarn)]
        [NoScaleOffset] _Pile ("Pile (height, shade)", 2D) = "gray" {}
        _PileTile ("Pile tile size (m)", Float) = 0.5
        _YarnDepth ("Yarn depth (m)", Range(0, 0.03)) = 0.014
        _PileShade ("Yarn contrast", Range(0, 1.5)) = 1

        [Header(Carved swirls)]
        [NoScaleOffset] _Swirls ("Swirls (colour, distance to edge)", 2D) = "gray" {}
        _CarveTile ("Swirl tile size (m)", Float) = 16
        _CarveDepth ("Raised height (m)", Range(0, 0.08)) = 0.04
        _SwirlNear ("Swirl strength near", Range(0, 1.5)) = 1
        _SwirlFar ("Swirl strength far", Range(0, 1.5)) = 0.4
        _BigSwirls ("Large distant swirls", Range(0, 1.5)) = 0.4

        [Header(Worn trails)]
        [NoScaleOffset] _Backing ("Woven backing (colour, height)", 2D) = "gray" {}
        [NoScaleOffset] _Threads ("Backing dyes (Rug_BackingThreads)", 2D) = "white" {}
        _DyeStrength ("Dyed like the flora", Range(0, 1)) = 0.85
        _DyeBright ("Backing brightness", Range(0, 2)) = 1
        _DyeSaturation ("Dye saturation", Range(0, 1)) = 0.5
        _DyeFade ("Faded patches", Range(0, 1)) = 0.7
        [NoScaleOffset] _Jute ("Jute yarn (forest hessian)", 2D) = "gray" {}
        _JuteSlub ("Uneven yarn", Range(0, 1)) = 0.6
        _WearThrough ("How far it is worn through", Range(0, 1.5)) = 1
        _WearFade ("Dye lost where trodden", Range(0, 1)) = 0.5
        _WearRagged ("Raggedness", Range(0, 2)) = 1

        [Header(Wool)]
        _Sheen ("Grazing sheen", Range(0, 1)) = 0.3

        [Header(Cost)]
        _DepthStart ("Depth starts fading (m)", Float) = 2.5
        _DepthEnd ("Depth gone by (m)", Float) = 6
        _PileEnd ("Pile gone by (m)", Float) = 26
    }

    CGINCLUDE
    #pragma target 5.0
    #include "Assets/PinkHillZone/Rug/RugCommon.cginc"
    ENDCG

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+400" }

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile_instancing
            #include "UnityLightingCommon.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
                float2 uv1 : TEXCOORD1;
                float3 trail : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            // Centroid: at a ridge's smoothed edge, plain interpolation can run past the horizon and leave black specks.
            struct v2f
            {
                noperspective centroid float4 pos : SV_POSITION;    // centroid is required for SV_DepthLessEqual
                centroid float4 maps : TEXCOORD0;        // xy ground colour, zw lightmap
                centroid float4 rug : TEXCOORD1;         // xy swirls, zw pile
                float4 rugAll : TEXCOORD10;             // the same, and trail's xy, for their slopes (see RugColour)
                float2 trailAll : TEXCOORD11;
                centroid float3 view : TEXCOORD2;
                centroid float3 normal : TEXCOORD3;
                centroid half3 light : TEXCOORD4;        // everything that isn't in the lightmap
                centroid float3 trail : TEXCOORD5;       // x distance in path widths, y how worn, z shading of the dip
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 w = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.pos = UnityWorldToClipPos(w);
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.maps.xy = v.uv;
                o.rug = float4(CarveUV(w.xz), PileUV(w.xz));
                o.rugAll = o.rug;
                o.view = _WorldSpaceCameraPos - w;
                o.trail = v.trail;
                o.trailAll = o.trail.xy;

                float3 L0, L1r, L1g, L1b;
            #ifdef LIGHTMAP_ON
                o.maps.zw = v.uv1 * unity_LightmapST.xy + unity_LightmapST.zw;
                LightVolumeAdditiveSH(w, L0, L1r, L1g, L1b);
            #else
                IslandLightSH(w, L0, L1r, L1g, L1b);
            #endif
                o.light = max(LightVolumeEvaluate(o.normal, L0, L1r, L1g, L1b), 0);
                // A realtime directional light, if someone brings one. The sun itself is baked.
                o.light += _LightColor0.rgb * saturate(dot(o.normal, _WorldSpaceLightPos0.xyz)) * (1 - _WorldSpaceLightPos0.w);
                return o;
            }

            half4 frag(v2f i, out float depth : SV_DepthLessEqual) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 light = i.light;
            #ifdef LIGHTMAP_ON
                light += DecodeLightmap(UNITY_SAMPLE_TEX2D(unity_Lightmap, i.maps.zw));
            #endif
                float push;
                float3 col = RugColour(i.maps.xy, i.rug.xy, i.rug.zw, i.view, normalize(i.normal), i.trail, (_WorldSpaceCameraPos - i.view).xz, i.rugAll, i.trailAll, push);
                depth = RugDepth(i.view, push, i.pos.z);
                return half4(col * light, 1);
            }
            ENDCG
        }

        // Realtime point and spot lights, such as avatar lights. Pixels out of a light's reach stop straight away.
        Pass
        {
            Tags { "LightMode" = "ForwardAdd" }
            Blend One One
            ZWrite Off
            ZTest LEqual
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdadd
            #pragma multi_compile_instancing
            #include "Lighting.cginc"
            #include "AutoLight.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
                float3 trail : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                noperspective centroid float4 pos : SV_POSITION;    // centroid is required for SV_DepthLessEqual
                centroid float2 map : TEXCOORD0;
                centroid float4 rug : TEXCOORD1;
                float4 rugAll : TEXCOORD10;             // the same, and trail's xy, for their slopes (see RugColour)
                float2 trailAll : TEXCOORD11;
                centroid float3 world : TEXCOORD2;
                centroid float3 normal : TEXCOORD3;
                centroid float3 trail : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.world = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.pos = UnityWorldToClipPos(o.world);
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.map = v.uv;
                o.trail = v.trail;
                o.trailAll = o.trail.xy;
                o.rug = float4(CarveUV(o.world.xz), PileUV(o.world.xz));
                o.rugAll = o.rug;
                return o;
            }

            half4 frag(v2f i, out float depth : SV_DepthLessEqual) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                depth = i.pos.z;
                float3 N = normalize(i.normal);
                UNITY_LIGHT_ATTENUATION(atten, i, i.world);
                float3 light = _LightColor0.rgb * atten * saturate(dot(N, normalize(UnityWorldSpaceLightDir(i.world))));
                [branch] if (max(light.r, max(light.g, light.b)) < 0.0005) return 0;
                float push;
                float3 view = _WorldSpaceCameraPos - i.world;
                float3 col = RugColour(i.map, i.rug.xy, i.rug.zw, view, N, i.trail, i.world.xz, i.rugAll, i.trailAll, push);
                // A hair nearer than the first pass wrote, so the light always lands on the rug but not on feet in it.
                depth = RugDepth(view, push - 0.002, i.pos.z);
                return half4(col * light, 0);
            }
            ENDCG
        }

        // Colour for the light bake.
        Pass
        {
            Name "META"
            Tags { "LightMode" = "Meta" }
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityMetaPass.cginc"

            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };

            v2f vert(appdata_full v)
            {
                v2f o;
                o.pos = UnityMetaVertexPosition(v.vertex, v.texcoord1.xy, v.texcoord2.xy, unity_LightmapST, unity_DynamicLightmapST);
                o.uv = v.texcoord.xy;
                return o;
            }

            float4 frag(v2f i) : SV_Target
            {
                UnityMetaInput m;
                UNITY_INITIALIZE_OUTPUT(UnityMetaInput, m);
                m.Albedo = tex2D(_ColourMap, i.uv).rgb * _Color.rgb;
                return UnityMetaFragment(m);
            }
            ENDCG
        }

        // Depth for shadows and for the fog's depth texture.
        UsePass "Legacy Shaders/VertexLit/SHADOWCASTER"
    }
}
