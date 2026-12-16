// Pink Hill Zone: the rug where it hangs off the island's rim (below the Carpet Loom).
// It is the same rug as the ground: the same wool, worked out by RugColour in RugCommon.cginc, fed with where each point
// would lie if the cloth were pulled flat again, continuing outward from the rim. Where the cloth still lies on the ground
// those are its own world x and z, so the swirls run on across the rim without a seam.
//
// Mesh data (baked onto the mesh from the ground it meets):
//   uv0        ground colour map, mirrored back inland from the rim so the colour carries on over the edge
//   uv2        x, y, z as the ground's trail UVs: y = how much pile it has still to catch, z = shading (fold valleys, rim)
//   uv3        xy = where the point lies on the rug, flat (metres), z = metres up from the cloth's lower edge (scaled
//              so the hem matches the rock's at the drape's ends), w = metres along that edge
//   uv4        x = how much the lantern sees of it, y = how open it is
//   tangent    the rug's x direction on the cloth, w = which way its z direction runs
//   colour     rgb = the ground's baked light at the rim, a = how much of it to use (1 on the ground, gone 3 m down)
//   uv5, uv6   only with "Turns into a woven cloth" on (the rug lifting into the loom tree's cloths): uv5 x = how far the
//              rug has become the cloth, y = which of the cloth's surfaces, zw = the cloth's own texture coordinates carried
//              on down; uv6 rgb = the cloth's dye where it meets (vertex colour, gamma)
// Lower down it is lit as the island's rock is: the lantern, VRC Light Volumes (MIT) and the glow from below.
Shader "PinkHillZone/RugDrape"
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

        [Header(Wear)]
        [NoScaleOffset] _Backing ("Backing (hessian, thread height)", 2D) = "gray" {}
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

        [Header(Look)]
        _Sheen ("Grazing sheen", Range(0, 1)) = 0.3
        _DepthStart ("Depth starts fading (m)", Float) = 2.5
        _DepthEnd ("Depth gone by (m)", Float) = 6
        _PileEnd ("Pile gone by (m)", Float) = 26

        [Header(Hem)]
        _HemTile ("Hem tile size (m)", Float) = 0.5
        _HemWidth ("Hem width (m)", Float) = 1.1
        _HemShade ("Bound edge brightness", Range(0, 2)) = 1
        _Unfinished ("Pile still to come, lower down", Range(0, 3)) = 1.6
        _RawEdge ("Raw edge: backing shows up to (m)", Float) = 3

        [Header(Turning into a woven cloth)]
        [Toggle(_WEAVE)] _Weave ("Turns into a woven cloth (uv5, uv6)", Float) = 0
        [NoScaleOffset] _CordTex ("Cloth surfaces (WovenCord's)", 2DArray) = "" {}
        _WeaveTint ("Cloth tint", Color) = (1, 1, 1, 1)

        [Header(Light below the rim)]
        _SunColor ("Sun", Color) = (0.98, 0.8, 0.56, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-314, 205, 134, 1)
        _Bounce ("Glow from below", Color) = (0.30, 0.17, 0.27, 1)
        _Deep ("Haze far down", Color) = (0.42, 0.29, 0.47, 1)
        _DeepRange ("Haze starts, full (m, height)", Vector) = (-60, -420, 0.75, 0)
    }

    CGINCLUDE
    #pragma target 5.0
    #include "Assets/PinkHillZone/Rug/RugCommon.cginc"

    float _HemTile, _HemWidth;
    float _HemShade, _Unfinished, _RawEdge;
    float4 _SunColor, _SunDir, _Bounce, _Deep, _DeepRange;

    #if defined(_WEAVE)
    UNITY_DECLARE_TEX2DARRAY(_CordTex);
    float4 _WeaveTint;
    #endif

    // Where the rug rises into one of the loom tree's cloths it becomes the cloth: the pile gives way to the cloth's dyed
    // cords, laid on as WovenCord lays them (mid grey neutral), on the cloth's own coordinates carried down from it.
    float3 Weave(float3 col, float4 weave, float3 dye, inout float push)
    {
        #if defined(_WEAVE)
        float b = saturate(weave.x);
        [branch] if (b > 0.001)
        {
            float3 cord = UNITY_SAMPLE_TEX2DARRAY(_CordTex, float3(weave.zw, round(weave.y))).rgb;
            col = lerp(col, GammaToLinearSpace(dye) * cord / 0.214 * _WeaveTint.rgb, b);
            push *= 1 - b;
        }
        #endif
        return col;
    }

    // The view direction in the rug's own frame at this point (see RugColour).
    float3 ToRug(float3 v, float3 N, float4 tangent)
    {
        float3 tx = normalize(tangent.xyz - N * dot(tangent.xyz, N));
        float3 tz = cross(tx, N) * tangent.w;
        return float3(dot(v, tx), dot(v, N), dot(v, tz));
    }

    // The bound lower edge of the cloth. rug.z is scaled so the hem is _HemWidth wide. The rug's overhang along the rest of
    // the rim (RugOverhang.mat, this shader too) scales it the same way, so the bindings match where the drape's ends meet it.
    // Bound in the rug's wool as the rim is, where the rug is finished. Lower down, where it is still being made (trail.y,
    // the pile it has yet to catch), the edge is left raw: see Unfinished.
    float3 Hem(float3 col, float4 rug, float3 world, float3 N, float newRug, out float hem)
    {
        hem = step(rug.z, _HemWidth) * (1 - smoothstep(0.06, 0.12, newRug));
        float along = abs(N.x) > abs(N.z) ? world.z : world.x;
        float3 rugCol = tex2D(_ColourMap, 0.5 - world.xz / 1200).rgb * _Color.rgb * _Gain;
        float3 bound = RugBinding(rugCol, _Pile, float2(along, world.y) / _HemTile) * _HemShade;
        return lerp(col, bound, hem);
    }

    // Where the rug is newest, at the bottom of the drape, the tufting has not reached the edge yet: the pile thins out
    // toward it and the dyed backing shows through, bare along the last stretch.
    float3 Unfinished(float3 trail, float4 rug)
    {
        float raw = smoothstep(0.06, 0.2, trail.y);
        float edge = 1 - smoothstep(0.2, _RawEdge, rug.z);
        trail.y = trail.y * _Unfinished + raw * edge * 1.2;
        trail.x = lerp(trail.x, 0, raw * edge);
        return trail;
    }
    ENDCG

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+405" }      // after the ground it lies on

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma shader_feature_local _WEAVE
            #include "UnityLightingCommon.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float4 tangent : TANGENT;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
                float3 trail : TEXCOORD2;
                float4 rug : TEXCOORD3;
                float2 shade : TEXCOORD4;
                float4 weave : TEXCOORD5;
                float4 dye : TEXCOORD6;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                noperspective centroid float4 pos : SV_POSITION;
                centroid float4 maps : TEXCOORD0;        // xy ground colour, zw unused
                centroid float4 rug : TEXCOORD1;         // xy swirls, zw pile
                centroid float3 world : TEXCOORD2;
                centroid float3 normal : TEXCOORD3;
                centroid float4 tangent : TEXCOORD4;
                centroid float3 trail : TEXCOORD5;
                centroid float4 flat : TEXCOORD6;        // as uv3
                centroid half4 rim : TEXCOORD7;          // ground's light at the rim, how much of it
                centroid half3 ambient : TEXCOORD8;      // light volumes, and the glow from below
                centroid float2 shade : TEXCOORD9;
                centroid float4 weave : TEXCOORD10;
                centroid float3 dye : TEXCOORD11;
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
                o.tangent = float4(UnityObjectToWorldDir(v.tangent.xyz), v.tangent.w * unity_WorldTransformParams.w);
                o.maps = float4(v.uv, 0, 0);
                o.rug = float4(CarveUV(v.rug.xy), PileUV(v.rug.xy));
                o.flat = v.rug;
                o.trail = v.trail;
                o.shade = v.shade;
                o.weave = v.weave;
                o.dye = v.dye.rgb;

                // On the ground: its lightmap plus the volumes' additive lights, as RugGround has them.
                float3 L0, L1r, L1g, L1b;
                LightVolumeAdditiveSH(o.world, L0, L1r, L1g, L1b);
                float3 rim = v.color.rgb + max(LightVolumeEvaluate(o.normal, L0, L1r, L1g, L1b), 0);
                rim += _LightColor0.rgb * saturate(dot(o.normal, _WorldSpaceLightPos0.xyz)) * (1 - _WorldSpaceLightPos0.w);
                o.rim = half4(rim, v.color.a);

                // Over the edge: as the rock. The volume ends under the hills, so light is read from near its floor.
                float3 p = float3(o.world.x, max(o.world.y, -26), o.world.z);
                LightVolumeSH(p, L0, L1r, L1g, L1b);
                o.ambient = max(LightVolumeEvaluate(o.normal, L0, L1r, L1g, L1b), 0) + _Bounce.rgb * saturate(0.5 - 0.5 * o.normal.y);
                return o;
            }

            half4 frag(v2f i, bool front : SV_IsFrontFace, out float depth : SV_DepthLessEqual) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 N = normalize(i.normal) * (front ? 1 : -1);
                float3 view = _WorldSpaceCameraPos - i.world;
                float3 col;
                float hem = 0;
                depth = i.pos.z;
                if (front)
                {
                    float push;
                    col = RugColour(i.maps.xy, i.rug.xy, i.rug.zw, ToRug(view, N, i.tangent), float3(0, 1, 0), Unfinished(i.trail, i.flat), i.flat.xy, push);
                    col = Weave(col, i.weave, i.dye, push);
                    col = Hem(col, i.flat, i.world, N, i.trail.y, hem);
                    depth = RugDepth(view, push * (1 - hem), i.pos.z);
                }
                else
                {
                    // The back of the rug: bare dyed jute.
                    col = BackingDye(tex2D(_Backing, i.rug.zw).rgb, ThreadUV(i.rug.zw), ddx(i.rug.zw) * 0.25, ddy(i.rug.zw) * 0.25);
                }

                float open = i.shade.y;
                // The rock does not shade its hem from the lantern, so neither does the hem here: the two must match.
                float sunSeen = lerp(i.shade.x, 1, hem);
                float3 below = (_SunColor.rgb * saturate(dot(N, PinkHillToSun(i.world, _SunDir))) * sunSeen + i.ambient) * open;
                // The hem is lit as the rock's hem is, so the two read as one band where they meet.
                float3 light = lerp(below, i.rim.rgb, i.rim.a * (1 - hem));
                col *= light;
                float deep = saturate((_DeepRange.x - i.world.y) / (_DeepRange.x - _DeepRange.y)) * _DeepRange.z;
                return half4(lerp(col, _Deep.rgb, deep), 1);
            }
            ENDCG
        }

        // Realtime point and spot lights, such as avatar lights.
        Pass
        {
            Tags { "LightMode" = "ForwardAdd" }
            Blend One One
            ZWrite Off
            ZTest LEqual
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdadd
            #pragma multi_compile_instancing
            #pragma shader_feature_local _WEAVE
            #include "Lighting.cginc"
            #include "AutoLight.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float4 tangent : TANGENT;
                float2 uv : TEXCOORD0;
                float3 trail : TEXCOORD2;
                float4 rug : TEXCOORD3;
                float4 weave : TEXCOORD5;
                float4 dye : TEXCOORD6;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                noperspective centroid float4 pos : SV_POSITION;
                centroid float2 map : TEXCOORD0;
                centroid float4 rug : TEXCOORD1;
                centroid float3 world : TEXCOORD2;
                centroid float3 normal : TEXCOORD3;
                centroid float4 tangent : TEXCOORD4;
                centroid float3 trail : TEXCOORD5;
                centroid float4 flat : TEXCOORD6;
                centroid float4 weave : TEXCOORD7;
                centroid float3 dye : TEXCOORD8;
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
                o.tangent = float4(UnityObjectToWorldDir(v.tangent.xyz), v.tangent.w * unity_WorldTransformParams.w);
                o.map = v.uv;
                o.trail = v.trail;
                o.flat = v.rug;
                o.rug = float4(CarveUV(v.rug.xy), PileUV(v.rug.xy));
                o.weave = v.weave;
                o.dye = v.dye.rgb;
                return o;
            }

            half4 frag(v2f i, bool front : SV_IsFrontFace, out float depth : SV_DepthLessEqual) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                depth = i.pos.z;
                float3 N = normalize(i.normal) * (front ? 1 : -1);
                UNITY_LIGHT_ATTENUATION(atten, i, i.world);
                float3 light = _LightColor0.rgb * atten * saturate(dot(N, normalize(UnityWorldSpaceLightDir(i.world))));
                [branch] if (max(light.r, max(light.g, light.b)) < 0.0005) return 0;
                float3 view = _WorldSpaceCameraPos - i.world;
                float3 col;
                if (front)
                {
                    float push;
                    float hem;
                    col = RugColour(i.map, i.rug.xy, i.rug.zw, ToRug(view, N, i.tangent), float3(0, 1, 0), Unfinished(i.trail, i.flat), i.flat.xy, push);
                    col = Hem(Weave(col, i.weave, i.dye, push), i.flat, i.world, N, i.trail.y, hem);
                    depth = RugDepth(view, push * (1 - hem) - 0.002, i.pos.z);
                }
                else col = BackingDye(tex2D(_Backing, i.rug.zw).rgb, ThreadUV(i.rug.zw), ddx(i.rug.zw) * 0.25, ddy(i.rug.zw) * 0.25);
                return half4(col * light, 0);
            }
            ENDCG
        }

        // Colour for a light bake.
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

        // Depth for shadows and for the fog's depth texture. Both faces: the sheet is seen from
        // its backing side too, and the fog would draw over a face that is missing from the depth texture.
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            Cull Off

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"

            struct v2f
            {
                V2F_SHADOW_CASTER;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata_base v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                SHADOW_CASTER_FRAGMENT(i)
            }
            ENDCG
        }
    }
}
