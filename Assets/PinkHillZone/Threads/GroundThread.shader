// Pink Hill Zone ground threads. A glossy near-black shell that holds an azure core:
//  - thin strands (radius below _ThinRadius) are solid glossy azure, like dodder;
//  - thick strands get the black shell, with blue veins seen "inside" it through a parallax layer,
//    helical rope ridges, crack networks and full breaks that open onto the glowing core.
// Mesh contract: UV0 = (metres along the strand, 0..1 around it), UV2 = (radius in metres, random seed).
// Lighting matches PinkHillZone/Hills (Standard + lightmaps + VRC Light Volumes additive, MIT).
Shader "PinkHillZone/GroundThread"
{
    Properties
    {
        [Header(Shell)]
        _ShellColor ("Shell colour", Color) = (0.012, 0.013, 0.02, 1)
        _ShellSmoothness ("Shell smoothness", Range(0, 1)) = 0.72
        _RopeTwist ("Rope twist (turns per metre)", Float) = 1.5
        _RopeDepth ("Rope ridge depth", Range(0, 1)) = 0.35
        _BarkNoise ("Bark lumps", Range(0, 1)) = 0.3

        [Header(Core)]
        _CoreColor ("Core colour", Color) = (0.0, 0.22, 1.0, 1)
        [HDR] _CoreEmission ("Core glow", Color) = (0.02, 0.35, 2.0, 1)
        _ThinEmission ("Thin strand glow", Range(0, 1)) = 0.3

        [Header(Thickness)]
        _ThinRadius ("Fully blue below radius (m)", Float) = 0.025
        _ShellRadius ("Full shell above radius (m)", Float) = 0.06

        [Header(Inside the shell)]
        _DepthStrength ("Inner depth (parallax)", Range(0, 0.5)) = 0.12
        _DepthGlow ("Veins glowing through shell", Range(0, 1)) = 0.18
        _RimGlow ("Blue rim", Range(0, 2)) = 0.35

        [Header(Cracks and breaks)]
        _CrackScale ("Crack cells per metre", Float) = 7
        _CrackWidth ("Crack width", Range(0, 0.3)) = 0.05
        _CrackAmount ("Crack coverage", Range(0, 1)) = 0.45
        _BreakFrequency ("Breaks per metre", Float) = 0.35
        _BreakLength ("Break length (m)", Float) = 0.3
        _BreakChance ("Break chance", Range(0, 1)) = 0.5
        _BreakPatchiness ("Break patchiness (0 = full rings)", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows vertex:vert addshadow
        #pragma target 5.0

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"

        fixed4 _ShellColor, _CoreColor;
        half4 _CoreEmission;
        float _ShellSmoothness, _RopeTwist, _RopeDepth, _BarkNoise, _ThinEmission;
        float _ThinRadius, _ShellRadius, _DepthStrength, _DepthGlow, _RimGlow;
        float _CrackScale, _CrackWidth, _CrackAmount, _BreakFrequency, _BreakLength, _BreakChance, _BreakPatchiness;

        struct Input
        {
            float4 strand;   // xy = UV0, z = radius, w = seed
            float3 viewDir;  // tangent space (o.Normal is written)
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

        float2 hash22(float2 p)
        {
            float3 p3 = frac(float3(p.xyx) * float3(0.1031, 0.1030, 0.0973));
            p3 += dot(p3, p3.yzx + 33.33);
            return frac((p3.xx + p3.yz) * p3.zy);
        }

        // Value noise that wraps every `period` cells in y, so it is seamless around the strand.
        float vnoise(float2 x, float period)
        {
            float2 i = floor(x), f = frac(x);
            float2 u = f * f * (3 - 2 * f);
            float y0 = fmod(i.y, period), y1 = fmod(i.y + 1, period);
            float a = hash12(float2(i.x, y0)), b = hash12(float2(i.x + 1, y0));
            float c = hash12(float2(i.x, y1)), d = hash12(float2(i.x + 1, y1));
            return lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
        }

        // Distance to the nearest Voronoi edge (Inigo Quilez's two-pass method), wrapping in y.
        float voronoiEdge(float2 x, float period, float seed)
        {
            float2 n = floor(x), f = frac(x);
            float2 mg = 0, mr = 0;
            float md = 8;
            for (int j = -1; j <= 1; j++)
            for (int i = -1; i <= 1; i++)
            {
                float2 g = float2(i, j);
                float2 cell = n + g; cell.y = fmod(cell.y + period * 4, period);
                float2 r = g + hash22(cell + seed) - f;
                float d = dot(r, r);
                if (d < md) { md = d; mr = r; mg = g; }
            }
            md = 8;
            for (int j2 = -2; j2 <= 2; j2++)
            for (int i2 = -2; i2 <= 2; i2++)
            {
                float2 g = mg + float2(i2, j2);
                float2 cell = n + g; cell.y = fmod(cell.y + period * 4, period);
                float2 r = g + hash22(cell + seed) - f;
                float2 diff = r - mr;
                if (dot(diff, diff) > 1e-5)
                    md = min(md, dot(0.5 * (mr + r), normalize(diff)));
            }
            return md;
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float u = IN.strand.x, v = IN.strand.y;
            float radius = max(IN.strand.z, 0.001), seed = IN.strand.w * 97.0;
            float shell = smoothstep(_ThinRadius, _ShellRadius, radius);
            float circumference = 6.2831853 * radius;

            // Rope ridges + lumps, as a tangent-space normal (x along the strand, y around it).
            float turns = max(1, round(circumference * 12));
            float phase = 6.2831853 * (v * 3 + u * _RopeTwist);
            float ridge = cos(phase);
            float lumpPeriod = max(1, round(circumference * 10));
            float2 lumpUV = float2(u * 10, v * lumpPeriod);
            float lx = vnoise(lumpUV + float2(0.5, 0), lumpPeriod) - vnoise(lumpUV - float2(0.5, 0), lumpPeriod);
            float ly = vnoise(lumpUV + float2(0, 0.5), lumpPeriod) - vnoise(lumpUV - float2(0, 0.5), lumpPeriod);
            float3 n = normalize(float3(-ridge * _RopeDepth * 0.5 - lx * _BarkNoise, -ridge * _RopeDepth - ly * _BarkNoise, 1));

            // Crack network over the shell surface.
            // Cells are stretched along the strand so cracks run lengthwise like split bark;
            // the coverage mask varies over metres so cracked patches alternate with clean shell.
            float cellsAround = max(2, round(circumference * _CrackScale));
            float2 crackUV = float2(u * _CrackScale * 0.45, v * cellsAround);
            float edge = voronoiEdge(crackUV, cellsAround, seed);
            float patchNoise = vnoise(float2(u * 0.9 + seed * 3.1, v * 2), 2) * 0.7 + vnoise(float2(u * 2.7 + seed, v * 4), 4) * 0.3;
            float crackMask = smoothstep(1 - _CrackAmount, 1 - _CrackAmount + 0.12, patchNoise);
            float crack = (1 - smoothstep(_CrackWidth * 0.4, _CrackWidth, edge)) * crackMask;
            float crackHalo = (1 - smoothstep(_CrackWidth, _CrackWidth * 3, edge)) * crackMask;

            // Full breaks: occasional bands where the shell is gone, with ragged edges.
            float bu = u * _BreakFrequency + seed * 0.37;
            float bandCell = floor(bu);
            float bandPos = frac(bu) / max(_BreakFrequency, 1e-3);
            float ragged = (vnoise(float2(bandCell * 13 + bandPos * 4, v * 8), 8) - 0.5) * _BreakLength * 0.6;
            float inBand = step(hash12(float2(bandCell, seed)), _BreakChance);
            float breakMask = inBand * (1 - smoothstep(_BreakLength * 0.85, _BreakLength, bandPos + ragged))
                                     * smoothstep(0.0, _BreakLength * 0.15, bandPos + ragged);
            float breakHalo = inBand * (1 - smoothstep(_BreakLength, _BreakLength * 1.6, bandPos + ragged));
            // Patchiness turns full rings into blotches that only open part of the circumference (bruises).
            float blotch = vnoise(float2(bandCell * 7.3 + bandPos * 3, v * 3), 3) * 0.75 + vnoise(float2(bandPos * 9, v * 9), 9) * 0.25;
            float patchKeep = lerp(1, smoothstep(_BreakPatchiness - 0.1, _BreakPatchiness + 0.1, blotch), step(0.001, _BreakPatchiness));
            breakMask *= patchKeep; breakHalo *= saturate(patchKeep * 1.5);

            float open = saturate(max(crack, breakMask)) * shell;
            float halo = saturate(max(crackHalo, breakHalo)) * shell * (1 - open);

            // Blue veins seen deep inside the shell (two parallax layers).
            float3 view = normalize(IN.viewDir);
            float2 par = view.xy / max(view.z, 0.2);
            float veinPeriod = max(1, round(circumference * 6));
            float2 veinUV = float2(u * 6, v * veinPeriod);
            float v1 = vnoise(veinUV - par * _DepthStrength * 6, veinPeriod);
            float v2 = vnoise(veinUV * 2.1 + 3.7 - par * _DepthStrength * 14, veinPeriod * 2);
            float veins = pow(1 - abs(v1 * 2 - 1), 6) * 0.7 + pow(1 - abs(v2 * 2 - 1), 10) * 0.5;
            float rim = pow(1 - saturate(view.z), 4);

            // Thin strand look (solid glossy azure).
            float3 thinAlbedo = _CoreColor.rgb;
            float3 thinEmit = _CoreEmission.rgb * _ThinEmission;

            // Thick shell look.
            float3 shellAlbedo = _ShellColor.rgb * (1 - halo * 0.5);
            float3 shellEmit = _CoreEmission.rgb * (veins * _DepthGlow + rim * _RimGlow * 0.25 + halo * 0.08);

            float3 albedo = lerp(thinAlbedo, shellAlbedo, shell);
            float3 emit = lerp(thinEmit, shellEmit, shell);
            albedo = lerp(albedo, _CoreColor.rgb, open);
            emit = lerp(emit, _CoreEmission.rgb, open);

            o.Normal = normalize(lerp(float3(0, 0, 1), n, shell * (1 - open)));
            o.Albedo = albedo;
            o.Smoothness = lerp(lerp(0.85, _ShellSmoothness, shell), 0.92, open);
            o.Metallic = 0;

            float3 worldNormal = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            LightVolumeAdditiveSH(IN.worldPos, L0, L1r, L1g, L1b, 0, worldNormal, 3);
            o.Emission = emit + o.Albedo * LightVolumeEvaluate(worldNormal, L0, L1r, L1g, L1b);
        }
        ENDCG
    }
    FallBack "Diffuse"
}
