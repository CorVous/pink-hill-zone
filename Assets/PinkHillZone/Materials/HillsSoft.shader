// Pink Hill Zone ground, soft variant: the painted tint map with a calmer saturation, and a procedural
// fine-soil surface instead of the grass photo layer — broad tonal drifts, soft clumps and a fine grain
// that fades out with distance so it never shimmers. Lighting as PinkHillZone/Hills: Standard with baked
// lightmaps, plus VRC Light Volumes' additive volumes (MIT).
Shader "PinkHillZone/HillsSoft"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _MainTex ("Colour map", 2D) = "white" {}
        _Saturation ("Saturation", Range(0, 1.5)) = 0.75
        _Brightness ("Brightness", Range(0.5, 1.5)) = 1.05

        [Header(Forest floor)]
        _ForestTint ("Forest floor tint", Color) = (1, 1, 1, 1)
        _ForestCenter ("Forest centre (world xz) and radii (zw)", Vector) = (0, -385, 185, 118)
        _ForestEdge ("Forest edge softness", Range(0.01, 1)) = 0.35

        [Header(Soil)]
        _DriftScale ("Tonal drift size (m)", Float) = 18
        _DriftAmount ("Tonal drift amount", Range(0, 0.5)) = 0.12
        _WarmTint ("Warm patch tint", Color) = (1.05, 0.98, 0.92, 1)
        _CoolTint ("Cool patch tint", Color) = (0.94, 0.94, 1.04, 1)
        _ClumpScale ("Clump size (m)", Float) = 0.35
        _ClumpBump ("Clump bump", Range(0, 2)) = 0.35
        _GrainScale ("Grain size (m)", Float) = 0.04
        _GrainBump ("Grain bump", Range(0, 2)) = 0.25
        _GrainTone ("Grain tone variation", Range(0, 0.5)) = 0.08
        _Glossiness ("Smoothness", Range(0, 1)) = 0.06

        [Header(Swirl bands (keep in step with the GroundPile materials))]
        _SwirlBigScale ("Big swirl field size (m)", Float) = 45
        _SwirlMidScale ("Mid swirl field size (m)", Float) = 12
        _SwirlScale ("Fine swirl field size (m)", Float) = 3.4
        _SwirlWarp ("Warp of mid/fine by big", Float) = 1.5
        _BigBands ("Big bands per field unit", Float) = 100
        _MidBands ("Mid bands per field unit", Float) = 110
        _FineBands ("Fine bands per field unit", Float) = 120
        _BandJitter ("Band edge wobble", Range(0, 1)) = 0.35
        _BigStrength ("Big band strength", Range(0, 1)) = 0.55
        _MidStrength ("Mid band strength", Range(0, 1)) = 0.6
        _FineStrength ("Fine band strength", Range(0, 1)) = 0.65
        _GrooveWidth ("Groove width (fraction of band)", Range(0, 0.4)) = 0.08
        _GrooveDark ("Groove darkness", Range(0, 1)) = 0.06
        _SwirlRelief ("Band relief", Range(0, 1)) = 0.15
        _RaisedMode ("Raised mode (plain base, chosen bands raised)", Range(0, 1)) = 0
        _RaisedLift ("Raised band brightness", Range(0.8, 1.5)) = 1.12
        _RaisedEdge ("Raised band edge shade (x groove darkness)", Range(0, 8)) = 4
        _RaisedFullColour ("Raised mode keeps all swirl colours", Range(0, 1)) = 0
        _RaisedLow ("Height of the non-raised bands (0 = flat)", Range(0, 1)) = 0
        _RaisedMask ("Raised band colours (x=A y=B z=C w=D)", Vector) = (0, 1, 0, 1)
        _BandA ("Band tint A", Color) = (1.10, 0.95, 0.90, 1)
        _BandB ("Band tint B", Color) = (0.94, 0.92, 1.08, 1)
        _BandC ("Band tint C", Color) = (1.03, 1.0, 1.0, 1)
        _BandD ("Band tint D", Color) = (0.88, 0.84, 0.92, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 5.0

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "SwirlField.cginc"

        sampler2D _MainTex;
        fixed4 _Color;
        half4 _WarmTint, _CoolTint;
        float _Saturation, _Brightness, _DriftScale, _DriftAmount, _ClumpScale, _ClumpBump;
        float _GrainScale, _GrainBump, _GrainTone, _Glossiness;
        half4 _ForestTint; float4 _ForestCenter; float _ForestEdge;

        struct Input
        {
            float2 uv_MainTex;
            float3 worldPos;
            float3 worldNormal;
            INTERNAL_DATA
        };

        float hash12(float2 p)
        {
            float3 p3 = frac(float3(p.xyx) * 0.1031);
            p3 += dot(p3, p3.yzx + 33.33);
            return frac((p3.x + p3.y) * p3.z);
        }

        // Value noise with analytic derivative (xy = d/dx, d/dy; z = value).
        float3 vnoiseD(float2 x)
        {
            float2 i = floor(x), f = frac(x);
            float2 u = f * f * (3 - 2 * f);
            float2 du = 6 * f * (1 - f);
            float a = hash12(i), b = hash12(i + float2(1, 0)), c = hash12(i + float2(0, 1)), d = hash12(i + float2(1, 1));
            float v = a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y;
            float2 g = du * float2(b - a + (a - b - c + d) * u.y, c - a + (a - b - c + d) * u.x);
            return float3(g, v);
        }

        float3 fbmD(float2 x, int octaves)
        {
            float3 sum = 0; float amp = 0.5, freq = 1, norm = 0;
            for (int o = 0; o < octaves; o++)
            {
                float3 n = vnoiseD(x * freq + o * 17.3);
                sum += float3(n.xy * freq, n.z) * amp;
                norm += amp; amp *= 0.5; freq *= 2.03;
            }
            return sum / norm;
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float2 w = IN.worldPos.xz;

            // Colour: painted tint, calmed, with broad tonal drifts.
            float3 tint = tex2D(_MainTex, IN.uv_MainTex).rgb * _Color.rgb;
            float lum = dot(tint, float3(0.299, 0.587, 0.114));
            tint = lerp(lum.xxx, tint, _Saturation) * _Brightness;
            float drift = fbmD(w / _DriftScale, 3).z;
            tint *= 1 + (drift - 0.5) * 2 * _DriftAmount;
            // Hue drift: broad patches lean warm (peach, like the fog) or cool (lavender, like the sky),
            // so the ground shares the map's palette instead of being one flat mauve.
            float hue = smoothstep(0.25, 0.75, fbmD(w / (_DriftScale * 2.7) + 41.0, 3).z);
            tint *= lerp(_CoolTint.rgb, _WarmTint.rgb, hue);
            // Forest floor: inside the corded forest the ground turns a darker, mossier tone (same ellipse the
            // trees were scattered in, with a noisy edge so it doesn't read as a drawn shape).
            float2 fe = (w - _ForestCenter.xy) / _ForestCenter.zw;
            float fm = saturate((1.05 - (dot(fe, fe) + (fbmD(w / 60.0 + 7.0, 2).z - 0.5) * 0.5)) / _ForestEdge);
            tint *= lerp(1, _ForestTint.rgb, fm);

            // Clumps and grain, faded by screen-space footprint to avoid shimmer.
            float2 cu = w / _ClumpScale, gu = w / _GrainScale;
            float clumpFade = saturate(1.5 - length(fwidth(cu)) * 1.5);
            float grainFade = saturate(1.5 - length(fwidth(gu)) * 1.5);
            float3 clump = fbmD(cu, 3);
            float3 grain = vnoiseD(gu);
            tint *= 1 + (grain.z - 0.5) * 2 * _GrainTone * grainFade + (clump.z - 0.5) * 0.12 * clumpFade;

            float2 slope = clump.xy * _ClumpBump * clumpFade * 0.25 + grain.xy * _GrainBump * grainFade * 0.08;
            // Swirl bands (shared with the pile). p space is the Blender plane: p = -world xz.
            SwirlBands sb = SwirlEval(-w);
            tint *= sb.tint * (1 - sb.groove * _GrooveDark);
            // Band relief: world-space gradient of the band height, projected into this pixel's tangent frame.
            float3 gW = float3(-sb.slope.x, 0, -sb.slope.y);
            float3 tX = WorldNormalVector(IN, float3(1, 0, 0));
            float3 tY = WorldNormalVector(IN, float3(0, 1, 0));
            slope += float2(dot(gW, tX), dot(gW, tY));

            o.Normal = normalize(float3(-slope.x, -slope.y, 1));
            o.Albedo = tint;
            o.Smoothness = _Glossiness;
            o.Metallic = 0;

            float3 worldNormal = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            LightVolumeAdditiveSH(IN.worldPos, L0, L1r, L1g, L1b, 0, worldNormal, 3);
            o.Emission = o.Albedo * LightVolumeEvaluate(worldNormal, L0, L1r, L1g, L1b);
        }
        ENDCG
    }
    FallBack "Diffuse"
}
