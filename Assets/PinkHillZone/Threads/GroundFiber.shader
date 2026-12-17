// Pink Hill Zone ground fibers: a bundle of glossy near-black strands running along the thread with a slight
// twist, with deep azure only in the narrow gaps between strands. In "parting" bands the strands smoothly
// thin out so more of the azure core shows, like a bundle easing apart. Strands thinner than _ThinRadius
// (single fibers that have frayed off a bundle) are dark ink with a hint of azure (_ThinTint).
// Mesh contract: UV0 = (metres along the strand, 0..1 around it), UV2 = (radius in metres, random seed).
// Lighting: Standard direct light + reflections, ambient from the baked VRC Light Volume (MIT).
Shader "PinkHillZone/GroundFiber"
{
    Properties
    {
        [Header(Strands)]
        _FiberColor ("Strand colour", Color) = (0.018, 0.022, 0.07, 1)
        _FiberSmoothness ("Strand smoothness", Range(0, 1)) = 0.66
        _FiberSheen ("Blue sheen (tints reflections by strand colour)", Range(0, 1)) = 0.6
        _FiberWidth ("Strand width (m)", Float) = 0.028
        _FiberTwist ("Twist (turns per metre)", Float) = 0.06
        _FiberRoundness ("Strand roundness", Range(0, 1.5)) = 0.9
        _FiberVariation ("Strand brightness variation", Range(0, 1)) = 0.35
        _FiberWander ("Strand wander", Range(0, 1)) = 0.25
        _FiberWidthVariation ("Strand width variation", Range(0, 0.8)) = 0.45
        _GroupSize ("Strands per sub-bundle", Float) = 7
        _GroupSeam ("Sub-bundle seam width", Range(0, 0.3)) = 0.08
        _GroupDepth ("Sub-bundle definition", Range(0, 1)) = 0.7

        [Header(Core)]
        _CoreColor ("Core colour", Color) = (0.02, 0.09, 0.52, 1)
        [HDR] _CoreGlow ("Core glow", Color) = (0.01, 0.04, 0.26, 1)
        _GapWidth ("Gap between strands", Range(0, 0.5)) = 0.08
        _GapGlow ("Glow in gaps", Range(0, 1)) = 0.35

        [Header(Parting)]
        _PartChance ("Parting chance", Range(0, 1)) = 0.35
        _PartFrequency ("Partings per metre", Float) = 0.12
        _PartLength ("Parting length (m)", Float) = 0.9
        _PartOpen ("Parting openness", Range(0, 0.9)) = 0.55

        [Header(Thickness)]
        _ThinRadius ("Single-strand below radius (m)", Float) = 0.016
        _BundleRadius ("Full bundle above radius (m)", Float) = 0.03
        _ThinGlow ("Single-strand glow", Range(0, 1)) = 0.0
        _ThinTint ("Single-strand core tint", Range(0, 1)) = 0.3
        _CapGlow ("Cut end / bead glow", Range(0, 2)) = 0.5
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        // noambient: Unity's flat ambient is replaced by the baked VRC Light Volume below, so the threads get
        // the same warm baked light as the lightmapped hills instead of the grey trilight ambient.
        #pragma surface surf Standard fullforwardshadows vertex:vert addshadow noambient
        #pragma target 5.0

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"

        fixed4 _FiberColor, _CoreColor;
        half4 _CoreGlow;
        float _FiberSheen, _FiberWidthVariation, _GroupSize, _GroupSeam, _GroupDepth;
        float _FiberSmoothness, _FiberWidth, _FiberTwist, _FiberRoundness, _FiberVariation, _FiberWander;
        float _GapWidth, _GapGlow, _PartChance, _PartFrequency, _PartLength, _PartOpen;
        float _ThinRadius, _BundleRadius, _ThinGlow, _ThinTint, _CapGlow;

        struct Input
        {
            float4 strand;   // xy = UV0, z = radius, w = seed
            float3 worldPos;
            float3 worldNormal;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.strand = float4(v.texcoord.xy, v.texcoord2.xy);
        }

        float hash12(float2 p)
        {
            float3 p3 = frac(float3(p.xyx) * 0.1031);
            p3 += dot(p3, p3.yzx + 33.33);
            return frac((p3.x + p3.y) * p3.z);
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float u = IN.strand.x, v = IN.strand.y;
            // UV2.y packs the bundle's constant base radius (whole part, mm) with its seed (fraction), so the strand
            // count stays fixed along a bundle whose radius swells; older meshes (whole part 0) use the local radius.
            float radius = max(IN.strand.z, 0.001);
            float seed = frac(IN.strand.w) * 97.0;
            float baseRadius = floor(IN.strand.w) > 0 ? floor(IN.strand.w) * 0.001 : radius;
            float bundle = smoothstep(_ThinRadius, _BundleRadius, radius);

            // Parting bands: a smooth bell along the strand where the gaps widen.
            float bu = u * _PartFrequency + seed * 0.37;
            float cell = floor(bu);
            float pos = frac(bu) / max(_PartFrequency, 1e-3);
            float x = saturate(abs(pos - _PartLength * 0.5) / max(_PartLength * 0.5, 1e-3));
            float part = step(hash12(float2(cell, seed)), _PartChance) * (1 - x * x) * (1 - x * x) * step(pos, _PartLength);
            float gap = lerp(_GapWidth, _PartOpen, part);

            // Strands around the circumference, twisting slowly along the length.
            float count = max(3, round(6.2831853 * baseRadius / _FiberWidth));
            float fv0 = (v + u * _FiberTwist) * count;
            // Wander is continuous around the circumference (no jumps at strand boundaries).
            float wander = sin(u * 1.1 + v * 6.2831853 + seed) * 0.6 + sin(u * 2.3 - v * 12.566371 + seed * 1.7) * 0.4;
            float fv = fv0 + wander * _FiberWander * 0.6;
            float id = floor(fv);
            float h = hash12(float2(fmod(id + count * 8, count), seed));
            float fx = (frac(fv) - 0.5) * 2;                 // -1..1 across one strand
            // Each strand gets its own width, so gaps vary and thin strands let more of the core show.
            float h2 = hash12(float2(fmod(id + count * 8, count) * 1.7 + 3.1, seed + 11.0));
            float fill = max(1 - gap, 0.05) * lerp(1 - _FiberWidthVariation, 1, h2);
            float xf = fx / fill;
            float aa = fwidth(fv) * 2 / fill;
            float inStrand = 1 - smoothstep(1 - aa, 1 + aa, abs(xf));
            float detail = saturate(1.5 - fwidth(fv) * 3);     // fade strand detail when it gets sub-pixel
            float xs = clamp(xf, -1, 1);

            // Each strand sits at its own slight angle, so highlights don't line up into a ribbed pattern.
            float tilt = (h2 - 0.5) * 0.7;
            float3 strandN = normalize(float3((h - 0.5) * 0.25, -xs * _FiberRoundness + tilt, sqrt(max(0, 1 - xs * xs)) + 0.15));
            float3 strandAlbedo = _FiberColor.rgb * lerp(1 - _FiberVariation, 1 + _FiberVariation, h);

            // Sub-bundles (fascicles): strands group into rounded masses with deeper seams between groups.
            float groups = max(2, round(count / _GroupSize));
            float gv = (v + u * _FiberTwist) * groups + wander * 0.15;
            float gfx = frac(gv);
            float gx = gfx * 2 - 1;
            float gaa = fwidth(gv) * 1.5;
            float seam = (1 - smoothstep(0, _GroupSeam + gaa, min(gfx, 1 - gfx))) * _GroupDepth;
            float gid = fmod(floor(gv) + groups * 8, groups);
            strandN = normalize(strandN + float3(0, -gx * 0.55 * _GroupDepth, 0));
            strandAlbedo *= lerp(0.8, 1.2, hash12(float2(gid, seed + 5.0)));
            inStrand *= 1 - seam;

            float coverage = lerp(fill * (1 - _GroupSeam * _GroupDepth), inStrand, detail);   // average when detail fades
            float3 bundleAlbedo = lerp(_CoreColor.rgb, strandAlbedo, coverage);
            float3 bundleEmit = _CoreGlow.rgb * (1 - coverage) * lerp(_GapGlow, 1, part);
            float bundleSmooth = lerp(0.6, _FiberSmoothness * lerp(0.75, 1.1, h2), coverage);
            float3 bundleN = normalize(lerp(float3(0, 0, 1), strandN, inStrand * detail));

            // Single frayed strands: dark ink with only a hint of the core, so they read as fine dark threads
            // against the pink ground rather than bright wires.
            float3 thinAlbedo = lerp(_FiberColor.rgb, _CoreColor.rgb, _ThinTint);
            o.Albedo = lerp(thinAlbedo, bundleAlbedo, bundle);
            o.Normal = normalize(lerp(float3(0, 0, 1), bundleN, bundle));
            o.Smoothness = lerp(_FiberSmoothness * 0.85, bundleSmooth, bundle);
            // Partial metallic with a deep blue-violet strand colour: reflections come back dimmed and blue,
            // so the strands stay black-with-a-blue-sheen instead of washing out to grey under the bright sky.
            o.Metallic = _FiberSheen * lerp(1, coverage, bundle);
            float3 emit = lerp(_CoreGlow.rgb * _ThinGlow, bundleEmit, bundle);

            // Radius exactly 0 marks cut ends and beads: solid azure core, the one place the blue shows openly.
            float isCore = step(IN.strand.z, 0.0004);
            o.Albedo = lerp(o.Albedo, _CoreColor.rgb, isCore);
            o.Normal = normalize(lerp(o.Normal, float3(0, 0, 1), isCore));
            o.Smoothness = lerp(o.Smoothness, 0.8, isCore);
            o.Metallic *= 1 - isCore;
            emit = lerp(emit, _CoreGlow.rgb * _CapGlow, isCore);

            float3 worldNormal = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            IslandLightSH(IN.worldPos, L0, L1r, L1g, L1b);
            o.Emission = emit + o.Albedo * LightVolumeEvaluate(worldNormal, L0, L1r, L1g, L1b);
        }
        ENDCG
    }
    FallBack "Diffuse"
}
