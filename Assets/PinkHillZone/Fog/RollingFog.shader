// Pink Hill Zone rolling fog.
// Drawn on a grid of directions all round the viewer (FogScreen.cginc), closest together near the horizon. Rays are marched per vertex rather than per pixel, so the
// cost follows the grid size instead of the screen resolution and there's no noise to hide slices.
// Each vertex records the fog at four distances along its ray, and each pixel picks its spot on
// that curve from scene depth, which keeps fog sharp against hills, avatars and props.
// Density comes from height above the terrain, read from a baked height map, so the fog pools in
// valleys and thins over ridges. Where the fog column lands (FogColumn.shader) it is piled up high and runs
// down into the rest. Everything billows outwards from there in all directions, at the size its tiling sets. Slow
// voronoi "banks" travel with them and lift the layer, which is what carries fog over the ridges.
// Light comes from VRC Light Volumes through its MIT-licensed shader library.
Shader "PinkHillZone/RollingFog"
{
    Properties
    {
        [Header(Look)]
        _Color ("Fog colour", Color) = (1, 0.8, 0.93, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1.6
        _Density ("Density", Range(0, 0.5)) = 0.08

        [Header(Shape over the hills)]
        _Thickness ("Layer height (m)", Range(1, 60)) = 16
        _RidgeThin ("Fog left on ridges", Range(0, 1)) = 0.3
        _ValleyRange ("Valley pooling depth (m)", Range(1, 30)) = 8

        [Header(Voronoi cells)]
        [Toggle] _InvertCells ("Invert (fog between cells)", Float) = 0
        _CellScale ("Cell tiling (higher is smaller)", Range(0.001, 0.05)) = 0.011
        _CellCut ("Gaps between cells", Range(0, 1)) = 0.35
        _CellSoft ("Cell edge softness", Range(0.01, 1)) = 0.3
        _CellWarp ("Shape warp (less round)", Range(0, 1)) = 0.6
        _CellDetail ("Edge fraying", Range(0, 1)) = 0.35
        _CellStretch ("Cell height tiling (lower is taller)", Range(0.05, 2)) = 0.5
        _Follow ("Cells follow the terrain", Range(0, 1)) = 0.85

        [Header(Rolling banks)]
        _BankScale ("Bank tiling (higher is smaller)", Range(0.0005, 0.02)) = 0.0035
        _BankAmount ("Bank lift", Range(0, 3)) = 1.6

        [Header(Out from the column)]
        _Centre ("Where the column lands (xyz), its radius (w)", Vector) = (0, 1.4, 0, 25)
        _PillarFlare ("How much wider the column is at its foot (m)", Range(0, 40)) = 26
        _OutSpeed ("Outward speed far from the column (m per s)", Range(0, 20)) = 5
        _CascadeHeight ("Piled up at the column (m)", Range(0, 120)) = 55
        _CascadeReach ("Slopes down over (m)", Range(10, 800)) = 110
        _CascadeDensity ("Thicker (or thinner) there", Range(-1, 4)) = 1
        _PillarSpray ("The column's spray: thrown out to, height (m)", Vector) = (76, 46, 0, 0)
        _SprayClear ("Makes way for the column's spray within (m)", Range(0, 200)) = 80
        _NoiseMotion ("Noise movement", Range(0, 5)) = 0.25

        [Header(Quality and range)]
        [IntRange] _Steps ("Steps per ray (lower is faster)", Range(8, 96)) = 48
        _EdgeFade ("Map edge fade (m)", Range(0.1, 60)) = 25
        _FloorFade ("Fade above the box's floor (m)", Range(0.1, 80)) = 45
        _MaxDistance ("Draw distance (m)", Range(10, 1500)) = 260

        [Header(Clear zones)]
        _ClearFade ("Fade outside the zones (m)", Range(0.1, 5)) = 1
        _ClearBound ("Sphere around all of them", Vector) = (0, 0, 0, 0)
        _Clear0 ("Zone 1 (centre xyz, radius w)", Vector) = (0, 0, 0, -1)
        _Clear1 ("Zone 2", Vector) = (0, 0, 0, -1)
        _Clear2 ("Zone 3", Vector) = (0, 0, 0, -1)
        _Clear3 ("Zone 4", Vector) = (0, 0, 0, -1)
        _Clear4 ("Zone 5", Vector) = (0, 0, 0, -1)
        _Clear5 ("Zone 6", Vector) = (0, 0, 0, -1)

        [Header(Low lying fog trial)]
        [Toggle(_LOWFOG)] _LowFog ("On", Float) = 0
        _LowDensity ("Density up to the base height (per m)", Range(0, 0.3)) = 0.055
        _LowFalloff ("Thins out above it (per m, higher is lower lying)", Range(0.02, 1)) = 0.2
        _LowBase ("Base height (world y, m)", Range(-40, 40)) = -7
        _LowFloor ("None below (world y, m)", Range(-100, 0)) = -22
        _LowReach ("None further from the middle than (m)", Range(100, 800)) = 545
        _LowColor ("Tint, on top of the fog's own colour", Color) = (1, 1, 1, 1)
        _LowBanks ("Rolling fog leaves the hills", Range(0, 1)) = 0.8
        _LowBanksFrom ("Leaves from (world y), mostly gone after (m)", Vector) = (4, 8, 0, 0)

        [HideInInspector] _HeightTex ("Height (R) / Blurred height (G)", 2D) = "black" {}
        [HideInInspector] _NoiseTex ("Voronoi 3D noise", 3D) = "white" {}
        [HideInInspector] _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-200, -200, 400, 400)
        [HideInInspector] _BoxMin ("Box min", Vector) = (-100, -30, -100, 0)
        [HideInInspector] _BoxMax ("Box max", Vector) = (100, 40, 100, 0)
        [HideInInspector] _DriftOffset ("Drift time offset (s)", Float) = 0
        [HideInInspector] _UseDepth ("Use scene depth", Float) = 1
    }

    SubShader
    {
        // Right after the sky and before everything transparent. Nameplates, menus and glass leave no depth to stop
        // the fog at, so it would cover them with all the fog behind them.
        Tags { "Queue" = "Transparent-499" "RenderType" = "Transparent" "IgnoreProjector" = "True" "ForceNoShadowCasting" = "True" }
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
            #pragma shader_feature_local _LOWFOG

            #include "UnityCG.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Packages/com.mochie.shaders/Common/Utilities.cginc" // DitherTo8Bit (MIT)
            #include "FogPillar.cginc"
#ifdef _LOWFOG
            #include "LowFog.cginc"
            float4 _LowColor, _LowBanksFrom;
            float _LowBanks;
#endif

            #define FOG_OPAQUE 0.004            // Less light than this getting through doesn't show, so rays stop there
            #define FOG_RIM_LIGHT 34.0          // Off the island the light was baked inside hills that are gone; read it above them instead
            #define FOG_GROUND_STEPS 16
            #define FOG_GROUND_REFINE 4
            #define FOG_TOP_THINNING 0.3
            #define FOG_NOISE_MOTION_RATE 0.006 // Noise coordinates per second at full movement
            #define FOG_DETAIL_FREQUENCY 4.3    // Fine cells, relative to the main cells
            #define FOG_DETAIL_MEAN 0.544       // Average value of the noise texture
            #define FOG_FLOW_TIME 48.0          // Seconds each copy of the pattern flows outwards before the other takes over
            #define FOG_NOISE_CELLS 4.0         // Roughly how many cells the noise has along one tile

            sampler2D _HeightTex;
            sampler3D _NoiseTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "FogScreen.cginc"
            float4 _TerrainRect, _BoxMin, _BoxMax, _Color;
            float _NoiseMotion, _CellStretch, _InvertCells, _CellWarp, _CellDetail;
            float _Density, _Thickness, _RidgeThin, _ValleyRange;
            float _CellScale, _CellCut, _CellSoft, _Follow, _BankScale, _BankAmount;
            float _Steps;
            float _FloorFade;
            float _Brightness, _EdgeFade, _MaxDistance, _UseDepth, _DriftOffset;
            float4 _ClearBound, _Clear0, _Clear1, _Clear2, _Clear3, _Clear4, _Clear5;
            float _ClearFade, _OutSpeed, _CascadeHeight, _CascadeReach, _CascadeDensity;
            float4 _Centre, _PillarSpray;
            float _PillarFlare, _SprayClear;

            struct appdata
            {
                float4 vertex : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float4 knotT : TEXCOORD0;   // Fog transmittance at each knot along the ray
                float4 knotD : TEXCOORD1;   // Distance of each knot from the camera
                float3 s0 : TEXCOORD2;      // Light scattered towards the camera by each knot
                float3 s1 : TEXCOORD3;
                float3 s2 : TEXCOORD4;
                float3 s3 : TEXCOORD5;
                float4 rayDir : TEXCOORD6;  // xyz direction, w distance where the first knot's stretch starts
                float4 screenPos : TEXCOORD7;
#ifdef _LOWFOG
                float3 lowLight : TEXCOORD8; // Light on the low lying fog this way
#endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            bool NearClearZones(float3 p)
            {
                float3 v = p - _ClearBound.xyz;
                return dot(v, v) < _ClearBound.w * _ClearBound.w;
            }

            // 0 inside a clear zone, such as a building's rooms, rising to 1 just outside.
            float ClearAmount(float3 p)
            {
                if (!NearClearZones(p)) return 1.0;
                float d = length(p - _Clear0.xyz) - _Clear0.w;
                d = min(d, length(p - _Clear1.xyz) - _Clear1.w);
                d = min(d, length(p - _Clear2.xyz) - _Clear2.w);
                d = min(d, length(p - _Clear3.xyz) - _Clear3.w);
                d = min(d, length(p - _Clear4.xyz) - _Clear4.w);
                d = min(d, length(p - _Clear5.xyz) - _Clear5.w);
                return smoothstep(0.0, _ClearFade, d);
            }

            // If t lies inside this sphere, moves it on to where the ray leaves.
            void LeaveSphere(float3 origin, float3 dir, float4 sphere, inout float t)
            {
                float3 v = origin + dir * t - sphere.xyz;
                float c = dot(v, v) - sphere.w * sphere.w;
                if (c < 0.0 && sphere.w > 0.0)
                {
                    float b = dot(v, dir);
                    t += sqrt(b * b - c) - b;
                }
            }

            // How far a ray starting inside the clear zones travels before it is out of them, 0 if it
            // starts outside. The zones overlap and can be in any order, hence going over them repeatedly.
            float ClearExit(float3 origin, float3 dir)
            {
                float t = 0.0;
                if (!NearClearZones(origin)) return t;
                for (int round = 0; round < 3; round++)
                {
                    LeaveSphere(origin, dir, _Clear0, t);
                    LeaveSphere(origin, dir, _Clear1, t);
                    LeaveSphere(origin, dir, _Clear2, t);
                    LeaveSphere(origin, dir, _Clear3, t);
                    LeaveSphere(origin, dir, _Clear4, t);
                    LeaveSphere(origin, dir, _Clear5, t);
                }
                return t;
            }

            // Shortens t if the ray reaches this sphere first.
            void HitSphere(float3 origin, float3 dir, float4 sphere, inout float t)
            {
                float3 v = origin - sphere.xyz;
                float b = dot(v, dir);
                float disc = b * b - dot(v, v) + sphere.w * sphere.w;
                if (disc > 0.0 && sphere.w > 0.0)
                {
                    float hit = -b - sqrt(disc);
                    if (hit > 0.0) t = min(t, hit);
                }
            }

            // Carries a place back to where its fog came from: straight outwards from the column, slower close to it. Everything keeps
            // the size its tiling sets. Nothing can spread outwards for ever without being stretched, so there are two copies
            // of the pattern, and each starts again while the other one shows.
            float2 Carried(float2 from, float r, float phase)
            {
                return from * (1.0 - _OutSpeed * FOG_FLOW_TIME * (phase - 0.5) / (r + 120.0));
            }

            // One copy of the cells. "q" is where it was read, for the fine cells.
            float Cells(float2 at, float cellY, float churn, out float3 q)
            {
                q = float3(at.x, cellY * _CellStretch, at.y) * _CellScale;

                // Moving through the 3D noise makes cells swell, shrink and rise where they are.
                q.y -= churn;

                // Voronoi distance fields are perfectly round. Pushing the lookup around with more
                // noise bends those circles into irregular shapes.
                if (_CellWarp > 0.001)
                {
                    // Lower frequency than the cells, so shapes bend smoothly instead of folding into rings.
                    // Both directions come from one read: green is a shuffled copy of red.
                    // The warp's own slow drift is what makes the shapes roll about rather than just rise.
                    float2 warp = tex3Dlod(_NoiseTex, float4(q * 0.53 + 0.31 + float3(0.6, 0.0, -0.45) * churn, 0)).rg - 0.5;
                    q.xz += warp * _CellWarp * 0.5;
                }
                return tex3Dlod(_NoiseTex, float4(q, 0)).r;
            }

            // Returns density at p. "above" is the height over the terrain (negative = underground).
            float FogDensity(float3 p, float time, float churn, float detailWeight, out float above, out float off)
            {
                float2 uv = (p.xz - _TerrainRect.xy) / _TerrainRect.zw;
                float2 h = tex2Dlod(_HeightTex, float4(uv, 0, 0)).rg;
                above = p.y - h.r;
                off = saturate((h.g - h.r - 30.0) / 10.0);         // the height map marks the drop round the island this way
                float clear = ClearAmount(p);
                if (clear <= 0.0) return 0.0;
                // Deliberately no cut-off at the ground. Pixels stop at their own depth anyway, and a jump
                // here would add a step to the total each time another sample fell below the surface,
                // drawing arcs at set distances from the camera.

                // 0 on ridges, 1 in valleys.
                float valley = saturate((h.g - h.r) / _ValleyRange * 0.5 + 0.5);
                float layer = _Thickness * lerp(_RidgeThin, 1.0, valley);

                // The pile where the column lands.
                float2 from = p.xz - _Centre.xz;
                float r = length(from);
                float cascade = exp(-max(r - _Centre.w, 0.0) / _CascadeReach);
                float pile = _CascadeHeight * cascade * cascade;

                // Above the tallest the layer could be here, so no noise needs reading.
                if (above >= layer * (0.35 + _BankAmount) + pile * 1.2) return 0.0;

                // Large banks roll outwards and lift the layer as they pass.
                // Voronoi comes to sharp peaks where cells meet, which would push the fog up into tents. Two
                // shuffled copies averaged, with the top rounded off, give soft domes instead.
                float phaseA = frac(time / FOG_FLOW_TIME), phaseB = frac(time / FOG_FLOW_TIME + 0.5);
                float weightB = abs(phaseA - 0.5) * 2.0;
                float2 placeA = Carried(from, r, phaseA), placeB = Carried(from, r, phaseB) + 431.0;
                float keep = 1.0 / sqrt(weightB * weightB + (1.0 - weightB) * (1.0 - weightB));      // mixing two pictures flattens them
                float2 bankNoise = 0.0;
                if (weightB < 1.0) bankNoise += tex3Dlod(_NoiseTex, float4(float3(placeA.x * _BankScale, time * 0.002, placeA.y * _BankScale), 0)).rg * (1.0 - weightB);
                if (weightB > 0.0) bankNoise += tex3Dlod(_NoiseTex, float4(float3(placeB.x * _BankScale, time * 0.002, placeB.y * _BankScale), 0)).rg * weightB;
                bankNoise = FOG_DETAIL_MEAN + (bankNoise - FOG_DETAIL_MEAN) * keep;
                float bank = smoothstep(0.25, 0.8, (bankNoise.x + bankNoise.y) * 0.5);
                float thick = layer * (0.35 + bank * bank * _BankAmount) + pile * (0.7 + 0.5 * bank);
                float body = 1.0 - smoothstep(0.0, thick, above);
                if (body <= 0.0) return 0.0;

                // The cell's vertical coordinate follows the ground, so cells climb and descend slopes.
                float cellY = lerp(p.y, above, _Follow);
                float3 q = 0.0, qB;
                float cell = 0.0;
                if (weightB < 1.0) cell += Cells(placeA, cellY, churn, q) * (1.0 - weightB);
                if (weightB > 0.0)
                {
                    cell += Cells(placeB, cellY, churn, qB) * weightB;
                    if (weightB > 0.5) q = qB;
                }
                cell = FOG_DETAIL_MEAN + (cell - FOG_DETAIL_MEAN) * keep;
                detailWeight *= saturate(abs(weightB - 0.5) * 8.0);
                if (_InvertCells > 0.5) cell = 1.0 - cell;
                // Voronoi rises to a point where cells meet, and fog height would follow it up into
                // sharp peaks. Flattening the values above the fully dense point rounds them off.
                float capTop = _CellCut + _CellSoft;
                float capMix = saturate(0.5 + 0.5 * (capTop - cell) / max(_CellSoft, 0.0001));
                cell = lerp(capTop, cell, capMix) - _CellSoft * capMix * (1.0 - capMix);

                // Cells narrow with height, so a thin wall of fog can't stand tall as a spike. This curve
                // holds the width most of the way up, then closes it quickly, which gives a dome.
                float topHeight = 1.0 - body;
                float topRise = 1.0 - sqrt(max(1.0 - topHeight * topHeight, 0.0));
                cell = saturate((cell - _CellCut - topRise * FOG_TOP_THINNING) / _CellSoft);
                if (cell <= 0.0) return 0.0;

                // Fine cells eat into the edges so they fray instead of ending in a clean line.
                if (_CellDetail > 0.001)
                {
                    // Steps too long to catch these small cells would hit them erratically, which shows
                    // as combs and spikes on distant fog, so they blend to their average instead.
                    float detail = FOG_DETAIL_MEAN;
                    if (detailWeight > 0.0)
                        detail = lerp(detail, tex3Dlod(_NoiseTex, float4(q * FOG_DETAIL_FREQUENCY + 0.17, 0)).r, detailWeight);
                    cell = saturate(cell - (1.0 - detail) * _CellDetail * (1.0 - cell * 0.5));
                }

#ifdef _LOWFOG
                // On the hills it makes way for the low lying fog, but not where it pours out of the column.
                clear *= lerp(1.0, lerp(1.0, exp(-max(p.y - _LowBanksFrom.x, 0.0) / max(_LowBanksFrom.y, 0.1)), _LowBanks), 1.0 - cascade);
#endif
                return _Density * (1.0 + _CascadeDensity * cascade * cascade) * body * cell * clear * lerp(0.25, 1.0, smoothstep(0.7, 1.6, r / max(_SprayClear, 1.0)));
            }

            float EdgeFade(float3 p)
            {
                float2 d = min(p.xz - _BoxMin.xz, _BoxMax.xz - p.xz);
                // Fog that pours over the island's rim thins out on its way down.
                return saturate(min(d.x, d.y) / _EdgeFade) * saturate((p.y - _BoxMin.y) / _FloorFade);
            }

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
                o.screenPos = ComputeScreenPos(o.pos);

                float time = _Time.y + _DriftOffset;

                // Ray against the box: where it enters (0 when the camera is inside) and leaves.
                float3 origin = _WorldSpaceCameraPos;
                float3 inv = 1.0 / dir;
                float3 t0 = (_BoxMin.xyz - origin) * inv;
                float3 t1 = (_BoxMax.xyz - origin) * inv;
                float3 tmin = min(t0, t1);
                float3 tmax = max(t0, t1);
                float enter = max(max(tmin.x, tmin.y), max(tmin.z, 0.0));
                float leave = min(min(min(tmax.x, tmax.y), tmax.z), _MaxDistance);
                float span = max(leave - enter, 0.0);

                // Every ray keeps its whole stretch through the box. Trimming each to the ground or the
                // top of the fog would save steps, but neighbouring rays can trim very differently, and
                // blending between them draws a thin line across the hills.
                o.rayDir = float4(dir, enter);

                float transmittance = 1.0;
                float3 scattered = 0.0;
                bool useVolumes = LightVolumesEnabled() > 0.5;
                uint perKnot = max((uint)_Steps >> 2, 1u);
                uint steps = perKnot * 4u;
                float invSteps = 1.0 / steps;
                float4 knotT = 1.0;
                float4 knotD = enter;
                float3 s0 = 0.0, s1 = 0.0, s2 = 0.0, s3 = 0.0;

                // Marches straight through the ground, with fog carrying on inside it. A pixel in front
                // of a hill stops at its depth anyway, and this keeps rays either side of a crest alike.
                float prevT = 0.0;
                float above, off;
                float3 start = origin + dir * enter;
                float churn = time * _NoiseMotion * FOG_NOISE_MOTION_RATE;
                float detailSize = 1.0 / max(_CellScale * FOG_DETAIL_FREQUENCY * FOG_NOISE_CELLS, 0.0001);
                float prevDensity = FogDensity(start, time, churn, 1.0, above, off) * EdgeFade(start);

                uint done = 0u;
                [loop] for (uint s = 0u; s < steps && transmittance > FOG_OPAQUE; s++)
                {
                    float a = (s + 1u == steps) ? 1.0 : (s + 0.5) * invSteps;
                    // Slightly shorter steps nearby. Any more bunching leaves the far ones so long that
                    // dense fog shows up as hard slices, which look like triangles on distant hills.
                    float t = a * sqrt(sqrt(a)) * span;
                    float dt = t - prevT;
                    prevT = t;
                    float3 p = origin + dir * (enter + t);

                    // Fully there up to a sixth of a fine cell per step, gone by a third.
                    float detailWeight = saturate(2.0 - 6.0 * dt / detailSize);
                    float density = FogDensity(p, time, churn, detailWeight, above, off);
                    if (density > 0.0) density *= EdgeFade(p);

                    // Averaging both ends of the step stops a sample crossing an edge from showing.
                    float tau = (density + prevDensity) * 0.5 * dt;
                    if (tau > 0.0)
                    {
                        float3 light = useVolumes ? LightVolumeSH_L0(float3(p.x, lerp(p.y, max(p.y, FOG_RIM_LIGHT), off), p.z)) : UNITY_LIGHTMODEL_AMBIENT.rgb;
                        float stepT = exp(-tau);
                        scattered += transmittance * (1.0 - stepT) * light;
                        transmittance *= stepT;
                    }
                    prevDensity = density;

                    done = s + 1u;
                    if (done == perKnot) { knotT.x = transmittance; knotD.x = enter + t; s0 = scattered; }
                    else if (done == perKnot * 2u) { knotT.y = transmittance; knotD.y = enter + t; s1 = scattered; }
                    else if (done == perKnot * 3u) { knotT.z = transmittance; knotD.z = enter + t; s2 = scattered; }
                    else if (done == steps) { knotT.w = transmittance; knotD.w = enter + t; s3 = scattered; }
                }

                // A ray that stopped early keeps the same fog from there on, at the distances its later knots would have had.
                if (done < steps)
                {
                    float3 a = (float3(perKnot, perKnot * 2u, perKnot * 3u) - 0.5) * invSteps;
                    float4 far = enter + float4(a * sqrt(sqrt(a)), 1.0) * span;
                    if (done < perKnot) { knotT.x = transmittance; knotD.x = far.x; s0 = scattered; }
                    if (done < perKnot * 2u) { knotT.y = transmittance; knotD.y = far.y; s1 = scattered; }
                    if (done < perKnot * 3u) { knotT.z = transmittance; knotD.z = far.z; s2 = scattered; }
                    knotT.w = transmittance; knotD.w = far.w; s3 = scattered;
                }

                o.knotT = knotT;
                o.knotD = knotD;
                o.s0 = s0;
                o.s1 = s1;
                o.s2 = s2;
                o.s3 = s3;
#ifdef _LOWFOG
                // Read once per ray, a little above the ground about where it comes down into the fog. Baked light is soft, so that's enough.
                float lowTop = _LowBase + 1.0 / _LowFalloff;
                float lowAt = clamp((origin.y - lowTop) / max(-dir.y, 0.001), 25.0, 250.0);
                float3 lowP = origin + dir * lowAt;
                float2 lowH = tex2Dlod(_HeightTex, float4((lowP.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).rg;
                float lowOff = saturate((lowH.g - lowH.r - 30.0) / 10.0);
                lowP.y = lerp(max(min(lowP.y, lowTop), lowH.r + 2.0), FOG_RIM_LIGHT, lowOff);
                o.lowLight = max(useVolumes ? LightVolumeSH_L0(lowP) : UNITY_LIGHTMODEL_AMBIENT.rgb, 0.0);
#endif
                return o;
            }

            // For cameras with no depth texture, such as the Scene view: finds the ground with a
            // short march along the height map. Rougher than depth, and never used if depth exists.
            float GroundDistance(float3 origin, float3 dir, float enter, float leave)
            {
                float lo = enter;
                float aboveLo = 1.0;
                for (int s = 1; s <= FOG_GROUND_STEPS; s++)
                {
                    float a = (float)s / FOG_GROUND_STEPS;
                    float hi = enter + a * sqrt(a) * (leave - enter);
                    float3 p = origin + dir * hi;
                    float2 uv = (p.xz - _TerrainRect.xy) / _TerrainRect.zw;
                    float aboveHi = p.y - tex2Dlod(_HeightTex, float4(uv, 0, 0)).r;
                    if (aboveHi <= 0.0)
                    {
                        // Stopping at the step itself would snap pixels to set distances, which shows
                        // as hard terraces. Narrowing it down puts each pixel on the real surface.
                        for (int r = 0; r < FOG_GROUND_REFINE; r++)
                        {
                            float mid = lerp(lo, hi, saturate(aboveLo / max(aboveLo - aboveHi, 0.0001)));
                            p = origin + dir * mid;
                            uv = (p.xz - _TerrainRect.xy) / _TerrainRect.zw;
                            float aboveMid = p.y - tex2Dlod(_HeightTex, float4(uv, 0, 0)).r;
                            if (aboveMid > 0.0) { lo = mid; aboveLo = aboveMid; }
                            else { hi = mid; aboveHi = aboveMid; }
                        }
                        return lerp(lo, hi, saturate(aboveLo / max(aboveLo - aboveHi, 0.0001)));
                    }
                    lo = hi;
                    aboveLo = aboveHi;
                }
                return 1e6;
            }

            // The fog between the camera and a distance: light it sends (rgb) and how much it covers (a).
            float4 FogUpTo(v2f i, float rayLen, float clearExit)
            {
                // Which two knots the distance lies between.
                float nearT = 1.0, farT = i.knotT.x;
                float nearD = i.rayDir.w, farD = i.knotD.x;
                float3 nearS = 0.0, farS = i.s0;
                if (rayLen > i.knotD.z)
                {
                    nearT = i.knotT.z; farT = i.knotT.w;
                    nearD = i.knotD.z; farD = i.knotD.w;
                    nearS = i.s2; farS = i.s3;
                }
                else if (rayLen > i.knotD.y)
                {
                    nearT = i.knotT.y; farT = i.knotT.z;
                    nearD = i.knotD.y; farD = i.knotD.z;
                    nearS = i.s1; farS = i.s2;
                }
                else if (rayLen > i.knotD.x)
                {
                    nearT = i.knotT.x; farT = i.knotT.y;
                    nearD = i.knotD.x; farD = i.knotD.y;
                    nearS = i.s0; farS = i.s1;
                }

                // Fog thins exponentially between knots, and light builds up as it thins.
                // Knots are far apart, so without this a wall indoors would get a share of the fog out to
                // the first one. Inside a clear zone the fog hasn't started yet.
                nearD = max(nearD, clearExit);
                float f = saturate((rayLen - nearD) / max(farD - nearD, 0.001));
                float t = nearT * pow(max(farT, 0.0001) / max(nearT, 0.0001), f);
                return float4(lerp(nearS, farS, saturate((nearT - t) / max(nearT - farT, 0.0001))), 1.0 - t);
            }

            float RayLength(float raw, float3 dir)
            {
                if (raw <= 0.0 || raw >= 0.9999) return 1e6;
                return LinearEyeDepth(raw) / max(dot(dir, -UNITY_MATRIX_V[2].xyz), 0.001);
            }

            // As FogUpTo, with the low lying fog mixed in: each colours the result by its share of the fog on the way.
            float4 AllFogUpTo(v2f i, float3 dir, float rayLen, float clearExit)
            {
                float4 fog = FogUpTo(i, rayLen, clearExit);
#ifdef _LOWFOG
                float low = LowFogBetween(_WorldSpaceCameraPos, dir, clearExit, rayLen);
                if (low > 0.0)
                {
                    float through = max(1.0 - fog.a, 0.0001);
                    float covers = 1.0 - through * exp(-low);
                    float3 colour = lerp(fog.rgb / max(fog.a, 0.0001), i.lowLight * _LowColor.rgb, low / (low - log(through)));
                    fog = float4(colour * covers, covers);
                }
#endif
                return fog;
            }

            float4 FogBefore(v2f i, float3 dir, float rayLen, float clearExit)
            {
                float4 fog = AllFogUpTo(i, dir, rayLen, clearExit);
                float pillarAt;
                float hides = PillarHides(_WorldSpaceCameraPos, dir, _Centre.xyz, _Centre.w, _PillarFlare, _PillarSpray.xy, pillarAt);
                if (hides > 0.0 && pillarAt < rayLen) fog = lerp(fog, AllFogUpTo(i, dir, pillarAt, clearExit), hides);
                return fog;
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);

                float3 dir = normalize(i.rayDir.xyz);

                // Cameras without a depth texture read Unity's flat grey default, 0.2158 in linear
                // colour, which would look like a wall right at the camera. That exact value is
                // treated as "no depth"; the texture's reported size keeps the last camera's size.
                float raw = 0.0, front = 0.0, back = 0.0, behind = 0.0;
                if (_UseDepth > 0.5) behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);
                bool hasDepth = _UseDepth > 0.5 && abs(raw - 0.2158) >= 0.0005;

                float clearExit = ClearExit(_WorldSpaceCameraPos, dir);
                float4 fog;
                [branch] if (hasDepth)
                {
                    fog = FogBefore(i, dir, RayLength(behind > 0.0 ? front : raw, dir), clearExit);
                    [branch] if (behind > 0.0) fog = lerp(fog, FogBefore(i, dir, RayLength(back, dir), clearExit), behind);
                }
                else
                {
                    float rayLen = GroundDistance(_WorldSpaceCameraPos, dir, i.rayDir.w, i.knotD.w);
                    // With nothing to say where walls are, the zones stand in for the building.
                    if (clearExit > 0.0) rayLen = min(rayLen, clearExit);
                    else if (_ClearBound.w > 0.0)
                    {
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear0, rayLen);
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear1, rayLen);
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear2, rayLen);
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear3, rayLen);
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear4, rayLen);
                        HitSphere(_WorldSpaceCameraPos, dir, _Clear5, rayLen);
                    }
                    fog = FogBefore(i, dir, rayLen, clearExit);
                }

                // Smooth fog gradients are too shallow for 8 bits per channel and form contour lines.
                return float4(DitherTo8Bit(fog.rgb * _Color.rgb * _Brightness, i.pos.xy), fog.a);
            }
            ENDCG
        }
    }
    FallBack Off
}
