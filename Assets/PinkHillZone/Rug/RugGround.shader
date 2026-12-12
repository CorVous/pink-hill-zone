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
    #include "UnityCG.cginc"

    sampler2D _ColourMap, _Pile, _Swirls, _Backing;
    fixed4 _Color;
    float _Gain, _PileTile, _YarnDepth, _PileShade;
    float _CarveTile, _CarveDepth, _SwirlNear, _SwirlFar, _BigSwirls;
    float _WearThrough, _WearFade, _WearRagged;
    float _Sheen, _DepthStart, _DepthEnd, _PileEnd;

    // A slow bend of the swirl map, so its repeat never lines up across the hills.
    // Bends over tens of metres, so it is safe to interpolate between vertices.
    float2 CarveUV(float2 w)
    {
        float2 b = sin(w.yx * float2(0.083, 0.071) + float2(0.7, 2.1)) * 2.6
                 + sin(w.yx * float2(0.031, 0.037) + float2(4.0, 1.3)) * 6.0;
        return (w + b) / _CarveTile;
    }

    // Counted from a whole tile near the camera, which keeps the fine yarn steady far from the world's centre.
    float2 PileUV(float2 w)
    {
        return (w - floor(_WorldSpaceCameraPos.xz / _PileTile) * _PileTile) / _PileTile;
    }

    // Height of the carving, 0 low to 1 raised: a steep wall 14 mm wide with a rounded top edge.
    float Raised(float2 uv, float lod)
    {
        float t = saturate((tex2Dlod(_Swirls, float4(uv, 0, lod)).a - 0.5) * (0.06 / 0.014));
        return t * (2 - t);
    }

    // The rug's colour at this pixel. view = camera minus surface, N = hill normal.
    // push = how far behind the mesh the carved surface lies, along the view ray.
    float3 RugColour(float2 mapUV, float2 cuv, float2 puv, float3 view, float3 N, float3 trail, out float push)
    {
        float dist = length(view);
        float3 V = view / dist;
        float nv = saturate(dot(N, V));
        float3 col = tex2D(_ColourMap, mapUV).rgb * _Color.rgb * _Gain;

        float2 cdx = ddx(cuv), cdy = ddy(cuv), pdx = ddx(puv), pdy = ddy(puv);

        // ---- Trail: how trodden this spot is (0 to 1), and how much of its pile is rubbed away. ----
        float trod = 0, bare = 0;
        [branch] if (trail.y > 0.001)
        {
            // The pile texture stretched large gives ragged, tuft-like blotches for free.
            float2 w = _WorldSpaceCameraPos.xz - view.xz, wx = pdx * _PileTile, wy = pdy * _PileTile;
            float n = (tex2Dgrad(_Pile, w / 11.3 + 0.21, wx / 11.3, wy / 11.3).r + tex2Dgrad(_Pile, w / 3.1 + 0.6, wx / 3.1, wy / 3.1).r * 0.6
                     + tex2Dgrad(_Pile, w / 37.0, wx / 37.0, wy / 37.0).r - 1.5) * _WearRagged;
            float a = trail.x + n * 0.75;
            trod = saturate(trail.y * 1.3) * (1 - smoothstep(0.55, 1.75, a));
            bare = saturate(trail.y * _WearThrough * (1.12 - a * 0.95));
        }

        // ---- Near: slide the lookups by how deep the surface lies along the view ray. ----
        float near = saturate((_DepthEnd - dist) / (_DepthEnd - _DepthStart));
        float down = -1;
        [branch] if (near > 0)
        {
            float2 slide = (N.xz - V.xz / max(nv, 0.25)) * near;                   // ground shift per metre of depth
            float2 toC = slide / _CarveTile, toP = slide / _PileTile;
            float cl = max(0, 0.5 * log2(min(dot(cdx, cdx), dot(cdy, cdy)) * 4194304.0 + 1e-8));
            // Tufts, not single fibres, give the depth: a softer height here avoids fuzz right at the eye.
            float pl = max(2.5, 0.5 * log2(min(dot(pdx, pdx), dot(pdy, pdy)) * 4194304.0 + 1e-8) + 1);

            // Carved swirls: step down until under the surface, then halve the last step until it lands on the wall.
            const int STEPS = 6;
            float stepD = _CarveDepth / STEPS, d = 0, up = 1 - trod, yarn = _YarnDepth * (1 - 0.5 * trod);
            [loop] for (int s = 0; s < STEPS; s++)
            {
                if ((1 - Raised(cuv + toC * d, cl) * up) * _CarveDepth <= d) break;
                d += stepD;
            }
            if (s > 0)
            {
                float lo = d - stepD, hi = d;
                [unroll] for (int k = 0; k < 4; k++)
                {
                    float mid = (lo + hi) * 0.5;
                    if ((1 - Raised(cuv + toC * mid, cl) * up) * _CarveDepth <= mid) hi = mid; else lo = mid;
                }
                d = hi;
            }

            // Yarn: two corrections are enough for something this shallow.
            float y = tex2Dlod(_Pile, float4(puv + toP * (d + yarn * 0.4), 0, pl)).r;
            y = lerp(0.6, tex2Dlod(_Pile, float4(puv + toP * (d + yarn * (1 - y)), 0, pl)).r, 0.75);
            d += yarn * (1 - y);

            cuv += toC * d;
            puv += toP * d;
            down = d;
        }

        // ---- Swirls: one size leads at a time, the small ones easing off as the large distant ones come in. ----
        float farMix = smoothstep(6, 22, dist);
        float4 sw = tex2Dgrad(_Swirls, cuv, cdx, cdy);
        float3 swirl = sw.rgb * 2;
        if (down < 0)
        {
            float t = saturate((sw.a - 0.5) * (0.06 / 0.014));
            down = (1 - t * (2 - t) * (1 - trod)) * _CarveDepth + _YarnDepth * 0.4;
        }
        push = down / max(nv, 0.25) * saturate((40 - dist) / 15);                  // too small to see past 40 m
        float keep = 1 - trod * 0.8;                                                // trodden swirls lose their edges and contrast
        col *= lerp(1, swirl, lerp(_SwirlNear, _SwirlFar, farMix) * keep);
        [branch] if (farMix > 0)
            col *= lerp(1, tex2Dgrad(_Swirls, cuv * 0.19 + 0.37, cdx * 0.19, cdy * 0.19).rgb * 2, _BigSwirls * farMix * keep);

        // ---- Yarn. ----
        float2 pile = 0.5;
        [branch] if (dist < _PileEnd)
        {
            float2 p = tex2Dgrad(_Pile, puv, pdx, pdy).rg;
            float k = saturate((_PileEnd - dist) * 0.125);
            pile = lerp(0.5, p, k);
            col *= lerp(1, p.g * 2, _PileShade * k);
        }

        // ---- Worn wool, and the backing where the tufts are gone. ----
        [branch] if (trail.y > 0.001)
        {
            float grey = dot(col, float3(0.3, 0.55, 0.15));
            col = lerp(col, lerp(col, grey * float3(1.18, 0.96, 0.95), 0.6) * 0.94, trod * _WearFade * 2 * 0.8);
            float4 back = tex2Dgrad(_Backing, puv, pdx, pdy);
            // Tall tufts outlast short ones, and threads of the backing stand up between the last stubs.
            float stub = pile.r * 0.85 + 0.12 - back.a * 0.10 - bare;
            float gone = 1 - smoothstep(-0.07, 0.07, stub);
            float3 weave = back.rgb * lerp(1, col * 2.6, 0.28);
            weave *= 1 - 0.35 * saturate(1 - (bare - 0.45) * 3);                    // shaded by the wool around it
            col = lerp(col, weave, gone);
        }
        col *= 1 + trail.z;                                                          // sun on the sides of the dip, and on the island's rim

        // Fuzz catches light at grazing angles.
        float g = 1 - nv; g *= g;
        return col * (1 + g * g * _Sheen);
    }

    // Screen depth of the carved surface. Never nearer than the mesh, which lets the GPU keep skipping hidden pixels.
    float RugDepth(float3 view, float push, float meshDepth)
    {
        float3 p = _WorldSpaceCameraPos - view * (1 + push / length(view));
        float2 zw = mul(UNITY_MATRIX_VP, float4(p, 1)).zw;
        return min(zw.x / zw.y, meshDepth);
    }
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
                o.view = _WorldSpaceCameraPos - w;
                o.trail = v.trail;

                float3 L0, L1r, L1g, L1b;
            #ifdef LIGHTMAP_ON
                o.maps.zw = v.uv1 * unity_LightmapST.xy + unity_LightmapST.zw;
                LightVolumeAdditiveSH(w, L0, L1r, L1g, L1b);
            #else
                LightVolumeSH(w, L0, L1r, L1g, L1b);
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
                float3 col = RugColour(i.maps.xy, i.rug.xy, i.rug.zw, i.view, normalize(i.normal), i.trail, push);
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
                o.rug = float4(CarveUV(o.world.xz), PileUV(o.world.xz));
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
                float3 col = RugColour(i.map, i.rug.xy, i.rug.zw, view, N, i.trail, push);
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
