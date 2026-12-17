// Pink Hill Zone tree impostors: one strip of 8 quads per tree that turns to face the viewer, shows the nearest of
// 32 baked views, and is cut to the tree's outline in that view, so almost no empty pixels are drawn.
// The views are 16 from the side, 8 from 30 degrees up, 7 from 60 degrees up and 1 from straight above. The strip stands upright
// for the views from the side and leans back to face a viewer who is higher up.
// Mesh contract: 9 rows of 2 vertices. position.y = height (m), UV0.x = 0 left edge / 1 right edge,
// UV1 and UV2 = this edge's distance from the trunk axis (m) seen from every 45 degrees round, 0-3 and 4-7.
// UV4 = the same for all views from 30 degrees, 60 degrees and straight above, and the row (0 lowest to 1 highest).
// With "Many trees in one mesh" on, position = the tree's root and UV3 = its turn, scale and the row's height, so a
// whole patch of far forest is one object.
// With "Far block" on as well, hundreds of cells are one mesh. UV5 = the middle (xyz) and size (w) of the tree's cell, and the
// tree is dropped while its cell is near enough to draw itself.
// View n looks at the tree from the direction (sin, cos)(n x 22.5 degrees) in its local XZ plane.
// Textures: 4 x 4 grid of views, view 0 bottom left. Colour (RGB) coverage (A), and object-space normals with depth in A:
// how far in front of the trunk's axis that pixel is, 0.5 = level with it, 1 = the picture's half width nearer.
// The depth turns a view from the side to the viewer's own direction, so a tree doesn't jump from one view to the next.
// The views from above are another 4 x 4 grid: 8 from 30 degrees, 7 from 60 and the one from straight above. They are centred on the
// tree's middle (_AboveTop.z metres up), not on its foot.
// Lighting matches ForestBark and ForestCard: baked VRC Light Volume (MIT), read per vertex, plus the baked sun.
// The ShadowCaster pass is what puts the trees in the camera depth texture, which the rolling fog reads.
Shader "PinkHillZone/ForestImpostor"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Views: colour (RGB) coverage (A)", 2D) = "white" {}
        [NoScaleOffset] _NormalTex ("Views: object-space normals (RGB) depth (A)", 2D) = "grey" {}
        _Frame ("View half width, bottom, top (m)", Vector) = (5, 0, 20, 0)
        [NoScaleOffset] _AboveTex ("Views from above: colour (RGB) coverage (A)", 2D) = "black" {}
        [NoScaleOffset] _AboveNormalTex ("Views from above: object-space normals", 2D) = "grey" {}
        _AboveFrame ("From above: picture bottom, top at 30 and 60 degrees (m)", Vector) = (-10, 10, -10, 10)
        _AboveRows ("From above: lowest, highest row at 30 and 60 degrees (m)", Vector) = (-10, 10, -10, 10)
        _AboveTop ("From above: half width, crown radius, height of the middle (m)", Vector) = (5, 5, 5, 0)
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _ColorVariation ("Colour variation per tree", Range(0, 1)) = 0.12
        _Cutoff ("Alpha cutoff", Range(0, 1)) = 0.4
        _Translucency ("Light through the foliage", Range(0, 1)) = 0.45

        [Toggle(_MERGED)] _Merged ("Many trees in one mesh (forest cells only)", Float) = 0

        [Toggle(_FARBLOCK)] _FarBlock ("Far block: many cells in one mesh", Float) = 0
        _FarBelow ("Far block: drawn when the cell's share of the screen is under", Float) = 0.2

        [Header(Sun)]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0.78, 0.61, 0.53, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
    }
    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Cull Off

        CGINCLUDE
        #pragma target 4.5
        #include "UnityCG.cginc"
        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"

        sampler2D _MainTex, _NormalTex, _AboveTex, _AboveNormalTex;
        float4 _Frame, _AboveFrame, _AboveRows, _AboveTop, _SunDir;
        half4 _Color, _SunColor;
        half _ColorVariation, _Cutoff, _Translucency;

        struct appdata
        {
            float4 vertex : POSITION;
            float2 uv : TEXCOORD0;
            float4 edgeA : TEXCOORD1;
            float4 edgeB : TEXCOORD2;
            #ifdef _MERGED
            float4 tree : TEXCOORD3;    // sine and cosine of the tree's turn, its scale, this row's height (m)
            #endif
            float4 above : TEXCOORD4;
            #ifdef _FARBLOCK
            float4 cell : TEXCOORD5;
            #endif
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };

        float3 Viewer()
        {
            #if defined(USING_STEREO_MATRICES)
            return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5;
            #else
            return _WorldSpaceCameraPos;
            #endif
        }

        float _FarBelow;

        // The same measure the LOD groups use, at the LOD bias of 2 that the cells were set up for.
        bool DrawnByCell(appdata v)
        {
            #ifdef _FARBLOCK
            return v.cell.w * abs(unity_CameraProjection._m11) > _FarBelow * distance(Viewer(), v.cell.xyz);
            #else
            return false;
            #endif
        }

        // From the tree to the viewer, as the tree sees it: horizontal direction (xy) and how high up, in degrees (z).
        float3 ToViewer(appdata v)
        {
            float3 d = mul(unity_WorldToObject, float4(Viewer(), 1)).xyz;
            #ifdef _MERGED
            d = (d - v.vertex.xyz) / v.tree.z;
            d.xz = float2(d.x * v.tree.y - d.z * v.tree.x, d.x * v.tree.x + d.z * v.tree.y);
            #endif
            float away = max(length(d.xz), 1e-4);
            return float3(d.xz / away, max(degrees(atan2(d.y - _AboveTop.z, away)), 0));
        }

        float3 Turn(float3 p, float2 sc)
        {
            return float3(p.x * sc.y + p.z * sc.x, p.y, p.z * sc.y - p.x * sc.x);
        }

        // From the tree's own space to the mesh's. The same thing unless many trees share the mesh.
        float3 ToMesh(appdata v, float3 p)
        {
            #ifdef _MERGED
            return v.vertex.xyz + Turn(p, v.tree.xy) * v.tree.z;
            #else
            return p;
            #endif
        }

        // How tall a tree looks from that many degrees up, so that its picture can be stretched to fit between two baked heights.
        float Looks(float up)
        {
            float sn, cs;
            sincos(radians(up), sn, cs);
            return (_Frame.z - _Frame.y) * cs + 2 * _AboveTop.x * sn;
        }

        // The viewer's direction round the tree, 0 to just under 1. Never 1, which would pick a view that isn't there.
        float HowFarRound(float2 d)
        {
            float a = atan2(d.x, d.y) / 6.2831853;
            a += a < 0 ? 1 : 0;
            return a < 0.999999 ? a : 0;
        }

        // The two views either side of the viewer's direction, out of n round the tree, and how far it is from one to the other.
        float3 Around(float2 d, float n)
        {
            float a = HowFarRound(d) * n;
            float v0 = min(floor(a), n - 1);
            return float3(v0, v0 > n - 1.5 ? 0 : v0 + 1, smoothstep(0.43, 0.57, a - v0));
        }

        // One set of views (0 from the side, 1 and 2 from 30 and 60 degrees, 3 from straight above): which pictures to show,
        // where the vertex is (m across, m up from the tree's middle), and the lowest and highest point of the picture.
        void Ring(appdata v, float ring, float3 d, float lean, out float3 views, out float2 at, out float2 frame, out float stretch)
        {
            stretch = 1;
            if (ring < 0.5)
            {
                // The outline from between two of the mesh's eight directions is never wider than this.
                float around = HowFarRound(d.xy) * 8;
                float e0 = min(floor(around), 7), e1 = e0 > 6.5 ? 0 : e0 + 1, turn = saturate(around - e0);
                float x0 = dot(float4(fmod(e0, 4) == float4(0, 1, 2, 3)), e0 < 3.5 ? v.edgeA : v.edgeB);
                float x1 = dot(float4(fmod(e1, 4) == float4(0, 1, 2, 3)), e1 < 3.5 ? v.edgeA : v.edgeB);
                at.x = (x0 * sin((1 - turn) * 0.78539816) + x1 * sin(turn * 0.78539816)) * 1.41421356;

                views = Around(d.xy, 16);
                views.x += min(frac(around * 2), 0.999);    // Views() needs how far round the viewer is
                #ifdef _MERGED
                at.y = v.tree.w - _AboveTop.z;
                #else
                at.y = v.vertex.y - _AboveTop.z;
                #endif
                frame = _Frame.yz - _AboveTop.z;
            }
            else
            {
                stretch = Looks(lean) / Looks(ring * 30);
                float2 rows = ring < 1.5 ? _AboveRows.xy : (ring < 2.5 ? _AboveRows.zw : float2(-1, 1) * _AboveTop.y);
                frame = (ring < 1.5 ? _AboveFrame.xy : (ring < 2.5 ? _AboveFrame.zw : float2(-1, 1) * _AboveTop.x)) * stretch;
                at = float2(ring < 1.5 ? v.above.x : (ring < 2.5 ? v.above.y : v.above.z), lerp(rows.x, rows.y, v.above.w) * stretch);
                views = ring < 1.5 ? Around(d.xy, 8) + float3(16, 16, 0) : (ring < 2.5 ? Around(d.xy, 7) + float3(24, 24, 0) : float3(31, 31, 0));
            }
        }

        float2 RingUV(float ring, float2 at, float2 d, float2 frame, float stretch)
        {
            if (ring > 2.5)
            {
                // The view from straight above doesn't turn with the viewer
                at.y /= stretch;
                at = float2(d.y * at.x + d.x * at.y, d.y * at.y - d.x * at.x);
                return at / (2 * _AboveTop.x) + 0.5;
            }
            return float2(at.x / (2 * (ring < 0.5 ? _Frame.x : _AboveTop.x)) + 0.5, (at.y - frame.x) / (frame.y - frame.x));
        }

        // Local position of a strip vertex. The viewer is between two sets of views, A and B: for each, its pictures and how far it is
        // from one to the other (xyz), and the place in the picture (uv: A in xy, B in zw). viewsA.w is how far it is from A to B.
        // "closer" is how far the strip should be moved towards the viewer in the depth buffer, so the near side of a crown isn't in the ground.
        float3 StripVertex(appdata v, out float4 viewsA, out float4 viewsB, out float4 uv, out float closer)
        {
            float3 d = ToViewer(v);
            float lean = d.z * smoothstep(4, 12, d.z);
            float a = min(d.z / 30, 3);
            float ringA = min(floor(a), 2), ringB = ringA + 1;
            float t = smoothstep(0.43, 0.57, a - ringA);
            float2 atA, atB, frameA, frameB;
            float stretchA, stretchB;
            float3 vA, vB;
            Ring(v, ringA, d, lean, vA, atA, frameA, stretchA);
            Ring(v, ringB, d, lean, vB, atB, frameB, stretchB);

            float2 at = t < 0.5 ? atA : atB;
            if (t > 0 && t < 1)     // both are showing, so make room for both
                at = float2((v.uv.x * 2 - 1) * max(_Frame.x, _AboveTop.x), lerp(min(frameA.x, frameB.x), max(frameA.y, frameB.y), v.above.w));

            viewsA = float4(vA, t);
            viewsB = float4(vB, 0);
            uv = float4(RingUV(ringA, at, d.xy, frameA, stretchA), RingUV(ringB, at, d.xy, frameB, stretchB));
            closer = _AboveTop.x * 0.5 * saturate(lean / 30);
            #ifdef _MERGED
            closer *= v.tree.z;
            #endif

            float sn, cs;
            sincos(radians(lean), sn, cs);
            return float3(-d.y * at.x - d.x * sn * at.y, _AboveTop.z + cs * at.y, d.x * at.x - d.y * sn * at.y);
        }

        float4 ClipPos(float3 wp, float closer)
        {
            float4 pos = UnityWorldToClipPos(wp);
            float3 to = Viewer() - wp;
            float away = length(to);
            float4 moved = UnityWorldToClipPos(wp + to / max(away, 0.01) * min(closer, away * 0.5));
            pos.z = moved.z / moved.w * pos.w;
            return pos;
        }

        // Between two views, swap over in a fine dither instead of blending, so there is one texture read.
        void Views(float4 local, float4 viewsA, float4 viewsB, float2 screen, out bool above, out float2 uv, out float2 dx, out float2 dy)
        {
            float noise = frac(52.9829189 * frac(dot(floor(screen), float2(0.06711056, 0.00583715))));
            float noise2 = frac(52.9829189 * frac(dot(floor(screen) + 47, float2(0.00583715, 0.06711056))));
            bool b = noise2 < viewsA.w;
            float3 views = b ? viewsB.xyz : viewsA.xyz;
            float4 lx = ddx(local), ly = ddy(local);
            float turn = frac(views.x);
            bool next = noise < views.z;
            float view = next ? views.y : floor(views.x);
            above = view > 15.5;
            if (above) view -= 16;
            const float size = 0.25;
            float2 cell = float2(fmod(view, 4), floor(view / 4));
            dx = (b ? lx.zw : lx.xy) * size;
            dy = (b ? ly.zw : ly.xy) * size;
            float2 at = b ? local.zw : local.xy;
            UNITY_BRANCH if (!above)
            {
                // Find the part of the picture that lands here once the tree is turned from the view's direction to the viewer's.
                float sn, cs;
                sincos((turn - next) * 0.39269908, sn, cs);
                float across = at.x * 2 - 1, x = across;
                for (int i = 0; i < 2; i++)
                {
                    float depth = tex2Dgrad(_NormalTex, (cell + clamp(float2(x * 0.5 + 0.5, at.y), 0.002, 0.998)) * size, dx, dy).a * 2 - 1;
                    x = (across - depth * sn) / cs;
                }
                at.x = x * 0.5 + 0.5;
            }
            uv = (cell + clamp(at, 0.002, 0.998)) * size;
        }

        half4 Color(bool above, float2 uv, float2 dx, float2 dy)
        {
            half4 c;
            UNITY_BRANCH if (above) c = tex2Dgrad(_AboveTex, uv, dx, dy);
            else c = tex2Dgrad(_MainTex, uv, dx, dy);
            return c;
        }

        float3 Normal(bool above, float2 uv, float2 dx, float2 dy)
        {
            float3 n;
            UNITY_BRANCH if (above) n = tex2Dgrad(_AboveNormalTex, uv, dx, dy).xyz;
            else n = tex2Dgrad(_NormalTex, uv, dx, dy).xyz;
            return n * 2 - 1;
        }
        ENDCG

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            AlphaToMask On

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma shader_feature_local _MERGED
            #pragma shader_feature_local _FARBLOCK
            #pragma instancing_options lodfade
            #pragma multi_compile _ LOD_FADE_CROSSFADE
            #pragma multi_compile_fog

            struct v2f
            {
                float4 pos : SV_POSITION;
                float4 local : TEXCOORD0;
                nointerpolation float4 viewsA : TEXCOORD1;
                nointerpolation float4 viewsB : TEXCOORD9;   // w = tree brightness
                float3 L0 : TEXCOORD2;
                float3 L1r : TEXCOORD3;
                float3 L1g : TEXCOORD4;
                float3 L1b : TEXCOORD5;
                UNITY_FOG_COORDS(6)
                float3 toSun : TEXCOORD8;
                #ifdef _MERGED
                nointerpolation float2 turn : TEXCOORD7;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                // A vertex that is not a number drops its triangle.
                UNITY_BRANCH if (DrawnByCell(v))
                {
                    o.pos = asfloat(0x7fc00000).xxxx;
                    return o;
                }
                float closer;
                float3 p = StripVertex(v, o.viewsA, o.viewsB, o.local, closer);
                float3 wp = mul(unity_ObjectToWorld, float4(ToMesh(v, p), 1)).xyz;
                o.pos = ClipPos(wp, closer);
                #ifdef _MERGED
                float3 origin = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz;
                o.turn = v.tree.xy;
                #else
                float3 origin = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
                #endif
                float seed = frac(dot(origin.xz, float2(0.173, 0.291)) * 7.31);
                o.viewsB.w = lerp(1 - _ColorVariation, 1 + _ColorVariation, seed);
                IslandLightSH(wp, o.L0, o.L1r, o.L1g, o.L1b);
                o.toSun = PinkHillToSun(wp, _SunDir);
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_APPLY_DITHER_CROSSFADE(i.pos.xy);
                bool above;
                float2 uv, dx, dy;
                Views(i.local, i.viewsA, i.viewsB, i.pos.xy, above, uv, dx, dy);
                half4 c = Color(above, uv, dx, dy);
                clip(c.a - _Cutoff * 0.6);
                half alpha = saturate((c.a - _Cutoff) / max(fwidth(c.a), 0.08) + 0.5);

                float3 n = Normal(above, uv, dx, dy);
                #ifdef _MERGED
                n = Turn(n, i.turn);
                #endif
                n = normalize(mul((float3x3)unity_ObjectToWorld, n));
                half3 albedo = c.rgb * _Color.rgb * i.viewsB.w;
                float3 front = LightVolumeEvaluate(n, i.L0, i.L1r, i.L1g, i.L1b);
                float3 back = LightVolumeEvaluate(-n, i.L0, i.L1r, i.L1g, i.L1b);
                float s = dot(n, i.toSun);
                float3 sun = _SunColor.rgb * (saturate(s) + saturate(-s) * _Translucency * 0.8);
                half4 col = half4(albedo * (lerp(front, (front + back) * 0.5 + back * 0.25, _Translucency) + sun), alpha);
                UNITY_APPLY_FOG(i.fogCoord, col);
                return col;
            }
            ENDCG
        }

        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma shader_feature_local _MERGED
            #pragma shader_feature_local _FARBLOCK
            #pragma instancing_options lodfade
            #pragma multi_compile _ LOD_FADE_CROSSFADE
            #pragma multi_compile_shadowcaster

            struct v2f
            {
                float4 pos : SV_POSITION;
                float4 local : TEXCOORD0;
                nointerpolation float4 viewsA : TEXCOORD1;
                nointerpolation float4 viewsB : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                // A vertex that is not a number drops its triangle.
                UNITY_BRANCH if (DrawnByCell(v))
                {
                    o.pos = asfloat(0x7fc00000).xxxx;
                    return o;
                }
                float closer;
                float3 p = StripVertex(v, o.viewsA, o.viewsB, o.local, closer);
                o.pos = UnityApplyLinearShadowBias(ClipPos(mul(unity_ObjectToWorld, float4(ToMesh(v, p), 1)).xyz, closer));
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_APPLY_DITHER_CROSSFADE(i.pos.xy);
                bool above;
                float2 uv, dx, dy;
                Views(i.local, i.viewsA, i.viewsB, i.pos.xy, above, uv, dx, dy);
                clip(Color(above, uv, dx, dy).a - _Cutoff);
                return 0;
            }
            ENDCG
        }
    }
}
