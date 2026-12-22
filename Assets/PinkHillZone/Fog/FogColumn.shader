// Pink Hill Zone fog column: a pillar of fog that pours out of the sky onto the middle of the island and billows out
// over the ground. Works like RollingFog.shader: a grid of directions, one ray per grid point, and the fog so far noted at
// four distances, so the cost follows the grid and not the screen. It's drawn in two parts. The column's grid is pulled in
// around the column as seen from where you stand, so its points lie close together and the folds stay sharp. The fog on the
// ground is soft and uses the rolling fog's grid, all round the viewer. Neither moves when you turn your head (FogScreen.cginc). Points whose ray passes well clear of the fog are dropped.
// Light comes from VRC Light Volumes (MIT) and the dither from Mochie's shaders (MIT).
Shader "PinkHillZone/FogColumn"
{
    Properties
    {
        [Toggle(_GROUND)] _Ground ("This is the part on the ground", Float) = 0

        [Header(Look)]
        _Color ("Fog colour", Color) = (1, 0.966, 0.881, 1)
        _ShadeColor ("Colour in the folds", Color) = (0.86, 0.72, 0.82, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1.46
        _SideLight ("Lit from the Lace Lantern's side", Range(0, 1)) = 0.45
        _LightFrom ("Towards the light", Vector) = (-0.79, 0.5, 0.34, 0)

        [Header(Column)]
        _Centre ("Where it lands (xyz)", Vector) = (0, 1.4, 0, 0)
        _Density ("Density", Range(0, 0.5)) = 0.085
        _Radius ("Radius (m)", Range(5, 45)) = 25
        _Flare ("Wider at the foot (m)", Range(0, 40)) = 17
        _Top ("Starts to spread at, gone by (m up)", Vector) = (150, 560, 0, 0)
        _Cap ("Spread at the top (m)", Range(0, 300)) = 190
        _Billow ("Billow tiling (higher is smaller)", Range(0.002, 0.08)) = 0.014
        _Ragged ("How ragged the sides are", Range(0, 1)) = 0.6
        _Curls ("Small curls on the surface", Range(0, 0.6)) = 0.26
        _FallSpeed ("Falling speed (m per s)", Range(0, 40)) = 9
        _Swirl ("Turning speed (degrees per s)", Range(-20, 20)) = 2.5

        [Header(Where it crashes down)]
        _Rush ("Falls faster towards the foot (times)", Range(0, 5)) = 2.2
        _SprayHeight ("Spray height (m)", Range(0, 90)) = 55
        _SprayReach ("Spray thrown out to (m from the middle)", Range(30, 90)) = 76
        _SpraySpeed ("Spray speed (m per s)", Range(0, 40)) = 15
        _SprayTiling ("Spray billow tiling (higher is smaller)", Range(0.002, 0.05)) = 0.0095
        _SprayDensity ("Spray density", Range(0, 0.5)) = 0.12

        [Header(Spreading over the ground)]
        _SkirtDensity ("Density", Range(0, 0.5)) = 0.07
        _SkirtReach ("Thins out from, gone by (m from the middle)", Vector) = (110, 230, 0, 0)
        _SkirtHeight ("Height at the foot, far out (m)", Vector) = (17, 4, 0, 0)
        _SkirtTiling ("Billow tiling", Range(0.002, 0.08)) = 0.011
        _SkirtCut ("Gaps between billows", Range(0, 1)) = 0.42
        _OutSpeed ("Outward speed at its foot (m per s)", Range(0, 15)) = 5

        [Header(Kept out of)]
        _ShelterA ("One end of a room (xyz), its radius (w)", Vector) = (0, 0, 0, 0)
        _ShelterB ("The other end (xyz)", Vector) = (0, 0, 0, 0)

        [Header(Near the viewer)]
        _NearClear ("Thinner around the viewer for (m)", Range(0, 30)) = 9

        [Header(Quality)]
        _FarSmooth ("Smoother far away (higher is smoother)", Range(0, 60)) = 38
        [IntRange] _Steps ("Steps per ray (lower is faster)", Range(16, 96)) = 56

        [HideInInspector] _HeightTex ("Height (R) / Blurred height (G)", 2D) = "black" {}
        [HideInInspector] _OutTex ("How it runs out over the hills", 2D) = "black" {}
        [HideInInspector] _NoiseTex ("Voronoi 3D noise", 3D) = "white" {}
        [HideInInspector] _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
    }

    SubShader
    {
        // Drawn with the rolling fog, just before it (the renderer's sorting order is -1), so the island's own fog lies in front.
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
            #pragma shader_feature_local _GROUND

            #include "UnityCG.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
            #include "Packages/com.mochie.shaders/Common/Utilities.cginc" // DitherTo8Bit (MIT)
            #include "FogPillar.cginc"

            #define OPAQUE 0.012        // You can't see through the middle of the column, so a ray is done when this little light gets through
            #define GRID_ROWS 460.0      // Rows in the column's grid (FogDirectionsColumn)
            #define GRID_COLUMNS 340.0
            #define GROUND_LOW -22.0     // Below the lowest ground the skirt reaches
            #define GROUND_HIGH 24.0     // Above the highest ground it reaches
            #define LIGHT_CEILING 45.0   // The baked light stops about here

            sampler2D _HeightTex, _OutTex;
            sampler3D _NoiseTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "FogScreen.cginc"
            float4 _TerrainRect, _Color, _ShadeColor, _LightFrom, _Centre, _Top, _SkirtReach, _SkirtHeight, _ShelterA, _ShelterB;
            float _Brightness, _SideLight, _Density, _Radius, _Flare, _Cap, _Billow, _Ragged, _FallSpeed, _Swirl, _Curls;
            float _FarSmooth, _Rush, _SprayHeight, _SprayReach, _SpraySpeed, _SprayDensity, _SprayTiling;
            float _SkirtDensity, _SkirtTiling, _SkirtCut, _OutSpeed, _NearClear, _Steps;

            struct appdata
            {
                float4 vertex : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            // Centroid, as the grid can be finer than the pixels, and values read outside such a small triangle can be anything
            struct v2f
            {
                float4 pos : SV_POSITION;
                centroid float4 knotT : TEXCOORD0;   // Share of light that gets through the fog up to each knot
                centroid float4 knotD : TEXCOORD1;   // Distance of each knot from the camera
                centroid float3 s0 : TEXCOORD2;      // Light the fog up to each knot sends to the camera
                centroid float3 s1 : TEXCOORD3;
                centroid float3 s2 : TEXCOORD4;
                centroid float3 s3 : TEXCOORD5;
                centroid float4 rayDir : TEXCOORD6;  // xyz direction, w distance where the fog can start
                centroid float4 screenPos : TEXCOORD7;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            // Where a ray is inside an upright cylinder between two heights. A ray that misses gets the point where it
            // passes closest, twice, so that neighbouring rays on either side of the edge still agree.
            float2 Cylinder(float3 o, float3 d, float radius, float low, float high, float soft)
            {
                float a = max(dot(d.xz, d.xz), 1e-5);
                float b = dot(o.xz, d.xz);
                float disc = b * b - a * (dot(o.xz, o.xz) - radius * radius);
                float mid = -b / a, half_ = sqrt(max(disc, 0.0)) / a;
                half_ *= half_ / (half_ + soft);                    // opens gently at the edge, so steps don't jump from one ray to the next
                float inv = 1.0 / (abs(d.y) < 1e-5 ? 1e-5 : d.y);
                float y0 = (low - o.y) * inv, y1 = (high - o.y) * inv;
                float2 t = float2(mid - half_, mid + half_);
                t = clamp(t, min(y0, y1), max(y0, y1));
                return max(t, 0.0);
            }

            float ColumnRadius(float y)
            {
                float up = y - _Centre.y;
                float spread = smoothstep(_Top.x, _Top.y, up);
                return PillarRadius(up, _Radius, _Flare) + _Cap * spread * spread;
            }

            // Noise coordinates that travel outwards from the column for good, so billows never have to fade out and start again.
            // They run in a circle round the column, and height is how wide that circle is, so a billow is as round seen from any side
            // and grows as it goes.
            float3 Rolling(float2 dir, float out_, float height, float gone, float circle)
            {
                float2 c = dir * (circle + height);
                return float3(c.x, out_ - gone, c.y);
            }

            // 1 while billows are large enough to draw, 0 once they're too small. Takes its time over it, so one size melts into the next.
            float Drawable(float small)
            {
                return 1.0 - smoothstep(-0.8, 1.1, log(max(small, 0.01)));
            }

            // Keeps the fog out of the room. p is measured from the column's foot sideways.
            float Shelter(float3 p)
            {
                if (_ShelterA.w <= 0.0) return 1.0;
                float3 w = p + float3(_Centre.x, 0.0, _Centre.z) - _ShelterA.xyz, ab = _ShelterB.xyz - _ShelterA.xyz;
                return smoothstep(0.9, 1.3, length(w - ab * saturate(dot(w, ab) / dot(ab, ab))) / _ShelterA.w);
            }

            // Density at p, measured from the column's foot sideways and from the world's zero upwards. "fold" is 0 deep
            // between billows and 1 on top of them. "rising" is how steeply the ray climbs.
            // "spacing" is how far apart the grid points are there, in metres. Billows smaller than that can't be drawn and would
            // only show as speckles and jagged edges, so each size fades out before it gets that small. "gap" is how far, at least, the next fog is, in metres.
            float Density(float3 p, float rising, float dt, float spacing, out float fold, out float gap)
            {
                float r = length(p.xz);
                float up = p.y - _Centre.y;
                float density = 0.0;
                float foldSum = 0.0;
                gap = 0.0;

#ifndef _GROUND
                // ---- the column ----
                float radius = ColumnRadius(p.y);
                float inside = 1.0 - r / radius;                    // 1 in the middle, 0 at the edge
                gap = max(r - radius * 1.38, 0.0) * 0.8;
                if (inside > -0.38 && up < _Top.y)
                {
                    float turn = radians(_Swirl) * _Time.y + up * 0.011;
                    float sn, cs;
                    sincos(turn, sn, cs);
                    float widen = _Radius / max(radius - PillarRadius(up, 0.0, _Flare), 1.0);           // billows grow as the top spreads
                    float grow = sqrt(widen);
                    // The fog speeds up as it nears the ground, which also draws its billows out into long streaks.
                    float fallen = up + FLARE_HEIGHT * log(1.0 + _Rush * exp(-max(up, -30.0) / FLARE_HEIGHT));
                    float3 q = float3((p.x * cs - p.z * sn) * grow, (fallen + _FallSpeed * _Time.y) * 0.6, (p.x * sn + p.z * cs) * grow) * _Billow;
                    float2 wide = tex3Dlod(_NoiseTex, float4(q * 0.5 + 0.21, 0)).rg;
                    float2 bend = wide - 0.5;
                    q.xz += bend * 0.35;
                    float big = tex3Dlod(_NoiseTex, float4(q, 0)).r;
                    float fine = 0.544;
                    float small = spacing * _Billow * _FarSmooth * lerp(0.5, 1.0, smoothstep(20.0, 220.0, up));     // rougher little by little towards the spray
                    float fineWeight = Drawable(max(dt * 12.0 * _Billow, small * 3.0)) * saturate(widen * 2.0 - 0.6);
                    fineWeight *= saturate((0.7 - inside) * 6.0);       // deep inside it's solid, whatever the fine billows do
                    if (fineWeight > 0.0) fine = lerp(fine, tex3Dlod(_NoiseTex, float4(q * 3.0 + 0.37, 0)).g, fineWeight);
                    float n = big * 0.72 + fine * 0.28;
                    // Small curls on the surface
                    float curlWeight = Drawable(max(dt * 34.0 * _Billow, small * 7.3)) * saturate((0.6 - inside) * 5.0) * widen * _Curls;
                    if (curlWeight > 0.0) n += (tex3Dlod(_NoiseTex, float4(q * 7.3 + 0.11, 0)).r - 0.544) * curlWeight;
                    // Steps longer than a billow would catch them at random and draw rings, so there it's larger billows only.
                    // They change over one size at a time: these billows, then ones twice as large, then the largest.
                    float coarse = max(dt * 7.0 * _Billow, small);
                    float sharp = Drawable(coarse);
                    if (sharp < 1.0)
                    {
                        float largest = tex3Dlod(_NoiseTex, float4(q * 0.27 + 0.6, 0)).r;
                        float simple = 0.544 + (lerp(largest, wide.r, Drawable(coarse * 0.5) * 0.65) - 0.544) * clamp(2.1 - small * 0.27, 0.35, 0.6);
                        n = lerp(simple, n, sharp);
                    }
                    float edge = inside + (n - 0.55) * _Ragged;
                    float thin = widen;                                                                      // the same fog, spread wider
                    float left = 1.0 - smoothstep(lerp(_Top.x, _Top.y, 0.2), _Top.y, up);
                    thin *= left * left * left * left;                                           // and fading into the sky, even seen along its length
                    gap = max(0.02 - edge, 0.0) * min(radius, 60.0) * 0.2;
                    float c = smoothstep(0.02, 0.28 + min(spacing / radius * 5.0, 0.22), edge) * thin * saturate((up + 30.0) / 10.0);
                    density = _Density * c;
                    foldSum = density * saturate(n * 2.6 - 0.95);
                }

                // ---- the spray it throws up where it lands ----
                float sprayGap = max(r - _SprayReach, up - _SprayHeight * 1.3);
                if (sprayGap < 0.0 && density < _Density * 0.9)
                {
                    float ground = tex2Dlod(_HeightTex, float4((p.xz + _Centre.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).r;
                    float above = p.y - ground;
                    float tall = _SprayHeight * (1.0 - smoothstep(0.5, 1.0, r / _SprayReach));
                    sprayGap = max(above - tall * 1.3, 0.0) * 0.5 + 0.6;
                    if (above < tall * 1.3)
                    {
                        // Billows roll outwards and climb a little on the way, keeping their shape
                        float2 dir = p.xz / max(r, 1.0);
                        float3 s = Rolling(dir, r, above - 0.3 * max(r - _Radius, 0.0), _SpraySpeed * _Time.y, 50.0) * _SprayTiling;
                        // and slowly turn themselves inside out
                        float2 churn = tex3Dlod(_NoiseTex, float4(s * 0.55 + float3(0.31, _Time.y * 0.012, 0.0), 0)).rg - 0.5;
                        s.xz += churn * 0.28;
                        // The noise comes to points where its cells meet. Two shuffled copies averaged, with the top rounded off, give domes.
                        float2 cells = tex3Dlod(_NoiseTex, float4(s, 0)).rg;
                        float n = smoothstep(0.28, 0.78, (cells.x + cells.y) * 0.5);
                        float high = above / max(tall, 0.5);
                        float edge = (n - 0.5) * 1.15 + 0.55 - high;
                        float small = 0.0;
                        float detail = Drawable(spacing * _SprayTiling * _FarSmooth * 4.5);       // and the spray calmer from afar, to match the column
                        if (edge > -0.25 && edge < 0.6 && detail > 0.0)
                        {
                            // Smaller ones on the surface of the big ones
                            small = (dot(tex3Dlod(_NoiseTex, float4(s * 2.7 + float3(0.15, 0.15 - _Time.y * 0.02, 0.15), 0)).rg, 0.5) - 0.544) * 1.35 * detail;
                            edge += small * 0.36;
                        }
                        sprayGap = max(-edge, 0.0) * tall * 0.35 + 0.2;
                        float body = smoothstep(0.0, 0.32 + min(spacing * 0.15, 0.25), edge);
                        float veil = saturate(1.1 - high) * 0.16;                  // fine mist hangs round them
                        float spray = _SprayDensity * max(body, veil * veil * 6.0) * smoothstep(0.0, 8.0, tall) * saturate((above + 8.0) / 4.0);
                        if (spray > 0.0) spray *= Shelter(p);
                        density += spray;
                        foldSum += spray * saturate(edge < 0.5 ? 0.05 + n * 0.5 + small * 1.5 + high * 0.35 : n * 0.5);
                    }
                }
                if (rising < 0.0 || up < _SprayHeight * 1.3) gap = min(gap, max(sprayGap * 0.8, 0.0));     // a ray that has left it upwards won't be back

#else
                // ---- the fog running out over the ground ----
                if (up < 60.0 && r < _SkirtReach.y)
                {
                    float2 h = tex2Dlod(_HeightTex, float4((p.xz + _Centre.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).rg;
                    float above = p.y - h.r;
                    float tall = lerp(_SkirtHeight.y, _SkirtHeight.x, exp(-max(r - _Radius, 0.0) / 48.0));
                    tall *= lerp(0.45, 1.15, saturate((h.g - h.r) / 24.0 + 0.5));            // lower over ridges, deeper in valleys
                    gap = max(above - tall * 1.6, 0.0) / (0.6 + abs(rising));                // the ground can rise to meet the ray
                    if (above < tall * 1.6)
                    {
                        // It slows down as it spreads and in front of hills: the map says how far it would have come by here at its first speed.
                        float come = tex2Dlod(_OutTex, float4((p.xz + _Centre.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).a;
                        float3 q = Rolling(p.xz / max(r, 1.0), come, above * 0.8, _OutSpeed * _Time.y, 110.0) * _SkirtTiling;
                        q.xz += (tex3Dlod(_NoiseTex, float4(q * 0.5 + float3(0.4, _Time.y * 0.008, 0.0), 0)).rg - 0.5) * 0.4;
                        float n = tex3Dlod(_NoiseTex, float4(q, 0)).r;
                        float fineWeight = saturate(2.0 - dt * _SkirtTiling * 14.0);
                        if (fineWeight > 0.0) n += (tex3Dlod(_NoiseTex, float4(q * 3.4 + 0.2, 0)).g - 0.544) * 0.3 * fineWeight;
                        float body = 1.0 - smoothstep(0.0, 1.0, above / (tall * (0.35 + 1.1 * saturate(n))));
                        float near = exp(-max(r - _Radius - 8.0, 0.0) / 30.0);                // unbroken where it comes out of the column
                        float cell = saturate((n - _SkirtCut * (1.0 - near)) / 0.3);
                        float far = 1.0 - smoothstep(_SkirtReach.x, _SkirtReach.y, r);
                        float skirt = _SkirtDensity * body * cell * far * lerp(0.35, 1.0, smoothstep(0.6, 1.2, r / _SprayReach));   // the spray takes its place
                        if (skirt > 0.0) skirt *= Shelter(p);
                        density += skirt;
                        foldSum += skirt * saturate(n * 1.9 - 0.75 + above / tall * 0.5);
                    }
                }
#endif
                fold = density > 0.0 ? foldSum / density : 1.0;
                return density;
            }

            // Turns the column's grid (-1 to 1 both ways) into directions round the column, from the ground in front of it to its top.
            // It depends on where the viewer is, not where they look. "rowStep" and "colStep" are how far apart the points are, in radians.
            float3 ColumnDirection(float2 grid, float3 origin, out float rowStep, out float colStep)
            {
                float away = length(origin.xz);
                float wide = max(max(ColumnRadius(_Centre.y) * 1.45, ColumnRadius(_Centre.y + _Top.y) * 1.45), _SprayReach + 4.0);
                bool within = away < wide * 1.05;
                float halfTurn = within ? UNITY_PI : asin(wide / away);
                float closer = within ? 0.7 : 0.0;                   // all the way round, but closest together towards the column
                float round_ = halfTurn * grid.x * lerp(1.0, abs(grid.x), closer);
                colStep = halfTurn * 2.0 / GRID_COLUMNS * (1.0 - closer + 2.0 * closer * abs(grid.x));
                float low = atan2(_Centre.y - 30.0 - origin.y, max(away - wide, 3.0)), high = atan2(_Centre.y + _Top.y - origin.y, max(away - wide, 3.0));
                rowStep = (high - low) / GRID_ROWS;
                float up = lerp(low, high, grid.y * 0.5 + 0.5);
                float towards = atan2(-origin.x, -origin.z);
                float3 dir;
                sincos(towards + round_, dir.x, dir.z);
                dir.xz *= cos(up);
                dir.y = sin(up);
                return dir;
            }

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);

                float3 origin = _WorldSpaceCameraPos - float3(_Centre.x, 0.0, _Centre.z);
                float rowStep, colStep;
                float3 dir;
#ifdef _GROUND
                sincos(v.vertex.x, dir.x, dir.z);
                dir.xz *= cos(v.vertex.y);
                dir.y = sin(v.vertex.y);
                rowStep = colStep = v.vertex.z;
#else
                dir = ColumnDirection(v.vertex.xy, origin, rowStep, colStep);
#endif
                if (!FogGridPoint(dir, max(rowStep, colStep) * 2.0, o.pos))
                {
                    o.pos = asfloat(0x7fc00000);
                    return o;
                }
                o.screenPos = ComputeScreenPos(o.pos);

                float top = _Centre.y + _Top.y;
                float rowAngle = rowStep / max(length(dir.xz), 0.15);     // seen from below, the rows are further apart up the column
                bool useVolumes = LightVolumesEnabled() > 0.5;
                float3 toLight = normalize(_LightFrom.xyz);
                float2 sideways = normalize(toLight.xz);

                // The stretch of the ray that can hold fog. Rays that miss it by more than a grid square are dropped, with their triangles.
#ifdef _GROUND
                float2 miss = Cylinder(origin, dir, _SkirtReach.y + 40.0, GROUND_LOW - 20.0, GROUND_HIGH + _SkirtHeight.x + 40.0, 0.001);
                bool hit = miss.y > miss.x;
                float2 span = Cylinder(origin, dir, _SkirtReach.y, GROUND_LOW, GROUND_HIGH + _SkirtHeight.x, 0.001);
#else
                float nearest = max(-dot(origin.xz, dir.xz) / max(dot(dir.xz, dir.xz), 1e-5), 0.0);
                float wide = ColumnRadius(min(origin.y + dir.y * nearest, top)) * 1.38;
                float margin = 4.0 + length(origin.xz) * 0.015;
                float2 trunk = Cylinder(origin, dir, wide + margin, GROUND_LOW, top, 0.001);
                float2 foot = Cylinder(origin, dir, max((_Radius + _Flare) * 1.38, _SprayReach) + margin, GROUND_LOW, _Centre.y + FLARE_HEIGHT * 3.0, 0.001);
                bool hit = trunk.y > trunk.x || foot.y > foot.x;
                float2 span = trunk.y > trunk.x ? trunk : foot;
                if (foot.y > foot.x) span = float2(min(span.x, foot.x), max(span.y, foot.y));
#endif
                if (!hit)
                {
                    o.pos = asfloat(0x7fc00000);
                    return o;
                }

                float enter = span.x, reach = max(span.y - span.x, 0.0);
                o.rayDir = float4(dir, enter);
                float4 marks = enter + reach * float4(0.06, 0.2, 0.5, 1.0);
                float4 knotT = 1.0;
                float3 s0 = 0.0, s1 = 0.0, s2 = 0.0;
                float3 scattered = 0.0, baked = -1.0;
                float transmittance = 1.0, t = enter, fold, gap;
                uint steps = max((uint)_Steps, 8u);

                // The column's steps are short where its surface is, long through clear air, and longer again deep inside, where
                // little more will show. Steps of one length would draw their slices as rings.
                [loop] for (uint s = 0u; s < steps && t < enter + reach && transmittance > OPAQUE; s++)
                {
#ifdef _GROUND
                    // The layer is only a few metres thick. Longer steps than that inside it would draw their slices as stripes.
                    float fine = clamp(t * 0.012, 1.5, 4.0);
                    float spent = saturate((float)s / steps * 2.0 - 1.0);
                    fine *= 1.0 + spent * spent * 5.0;
                    float3 p = origin + dir * (t + fine * 0.5);
                    float density = Density(p, dir.y, fine, 0.0, fold, gap);
                    float dt = fine + gap;
#else
                    float spacing = t * rowAngle * smoothstep(40.0, 420.0, t);
                    float fine = max(max(0.9, t * 0.005) * (1.0 + abs(dir.y) * 0.5), min(spacing * 0.35, 12.0));      // where small billows are gone, longer steps do
                    float spent = saturate((float)s / steps * 2.0 - 1.0);
                    fine *= 1.0 + spent * spent * 5.0;            // a ray short of steps lengthens them, rather than stop halfway and leave a gap
                    float3 p = origin + dir * t;
                    float density = Density(p, dir.y, fine, spacing, fold, gap);
                    float dt = fine * (1.0 + (1.0 - transmittance) * 4.0) + gap;
#endif
                    float clear = lerp(0.12, 1.0, smoothstep(0.0, max(_NearClear, 0.01), t));
                    density *= clear;
                    float tau = density * dt;
                    float was = transmittance;
                    float3 wasSum = scattered;
                    if (tau > 0.0001)
                    {
                        if (baked.x < 0.0)
                        {
                            // Light changes slowly along a ray, so it's read once, where the fog starts
                            float3 world = p + float3(_Centre.x, 0.0, _Centre.z);
                            world.y = min(world.y, LIGHT_CEILING);
                            baked = max(useVolumes ? IslandLightL0(world) : UNITY_LIGHTMODEL_AMBIENT.rgb, 0.0);
                        }
                        // Brighter on the side of the column that faces the lantern, darker in its folds.
                        float around = dot(p.xz, sideways) / max(ColumnRadius(p.y), 1.0);
                        float side = 1.0 + _SideLight * clamp(around, -1.0, 1.0) * saturate((p.y - _Centre.y) / 12.0);
                        float stepT = exp(-tau);
                        scattered += transmittance * (1.0 - stepT) * baked * side * lerp(_ShadeColor.rgb, 1.0, fold);
                        transmittance *= stepT;
                    }
                    // What has gathered by each knot. One that hasn't been reached yet keeps the latest.
                    float3 f = saturate((marks.xyz - t) / max(dt, 0.001));
                    if (marks.x > t) { knotT.x = lerp(was, transmittance, f.x); s0 = lerp(wasSum, scattered, f.x); }
                    if (marks.y > t) { knotT.y = lerp(was, transmittance, f.y); s1 = lerp(wasSum, scattered, f.y); }
                    if (marks.z > t) { knotT.z = lerp(was, transmittance, f.z); s2 = lerp(wasSum, scattered, f.z); }
                    t += dt;
                }
                knotT.w = transmittance;
                o.knotT = knotT;
                o.knotD = marks;
                o.s0 = s0;
                o.s1 = s1;
                o.s2 = s2;
                o.s3 = scattered;
                return o;
            }

            // For cameras with no depth texture: finds the ground along the height map.
            float GroundDistance(float3 origin, float3 dir, float enter, float leave)
            {
                float last = enter;
                for (int s = 1; s <= 20; s++)
                {
                    float t = lerp(enter, leave, s / 20.0);
                    float3 p = origin + dir * t;
                    float above = p.y - tex2Dlod(_HeightTex, float4((p.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).r;
                    if (above <= 0.0)
                    {
                        float lo = last, hi = t;
                        for (int r = 0; r < 5; r++)
                        {
                            float mid = (lo + hi) * 0.5;
                            p = origin + dir * mid;
                            if (p.y > tex2Dlod(_HeightTex, float4((p.xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).r) lo = mid; else hi = mid;
                        }
                        return (lo + hi) * 0.5;
                    }
                    last = t;
                }
                return 1e6;
            }

            // The fog between the camera and a distance: light it sends (rgb) and how much it covers (a).
            float4 FogUpTo(v2f i, float rayLen)
            {
                float nearT = 1.0, farT = i.knotT.x, nearD = i.rayDir.w, farD = i.knotD.x;
                float3 nearS = 0.0, farS = i.s0;
                if (rayLen > i.knotD.z) { nearT = i.knotT.z; farT = i.knotT.w; nearD = i.knotD.z; farD = i.knotD.w; nearS = i.s2; farS = i.s3; }
                else if (rayLen > i.knotD.y) { nearT = i.knotT.y; farT = i.knotT.z; nearD = i.knotD.y; farD = i.knotD.z; nearS = i.s1; farS = i.s2; }
                else if (rayLen > i.knotD.x) { nearT = i.knotT.x; farT = i.knotT.y; nearD = i.knotD.x; farD = i.knotD.y; nearS = i.s0; farS = i.s1; }
                float f = saturate((rayLen - nearD) / max(farD - nearD, 0.001));
                float t = nearT * pow(max(farT, 0.0001) / max(nearT, 0.0001), f);
                return float4(lerp(nearS, farS, saturate((nearT - t) / max(nearT - farT, 0.0001))), 1.0 - t);
            }

            float RayLength(float raw, float3 dir)
            {
                if (raw <= 0.0 || raw >= 0.9999) return 1e6;
                return LinearEyeDepth(raw) / max(dot(dir, -UNITY_MATRIX_V[2].xyz), 0.001);
            }

            float4 FogBefore(v2f i, float3 dir, float rayLen)
            {
                float4 fog = FogUpTo(i, rayLen);
#ifdef _GROUND
                float pillarAt;
                float hides = PillarHides(_WorldSpaceCameraPos, dir, _Centre.xyz, _Radius, _Flare, float2(_SprayReach, _SprayHeight), pillarAt);
                if (hides > 0.0 && pillarAt < rayLen) fog = lerp(fog, FogUpTo(i, pillarAt), hides);
#endif
                return float4(max(fog.rgb, 0.0), saturate(fog.a));
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                if (i.knotT.w > 0.9995) discard;

                float3 dir = normalize(i.rayDir.xyz);
                float raw, front, back;
                float behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);

                // A camera without a depth texture reads Unity's flat grey, 0.2158 in linear colour.
                float rayLen;
                if (abs(raw - 0.2158) < 0.0005) rayLen = GroundDistance(_WorldSpaceCameraPos, dir, i.rayDir.w, i.knotD.w);
                else rayLen = RayLength(behind > 0.0 ? front : raw, dir);
                float4 fog = FogBefore(i, dir, rayLen);
                [branch] if (behind > 0.0) fog = lerp(fog, FogBefore(i, dir, RayLength(back, dir)), behind);
                return float4(DitherTo8Bit(fog.rgb * _Color.rgb * _Brightness, i.pos.xy), fog.a);
            }
            ENDCG
        }
    }
    FallBack Off
}
