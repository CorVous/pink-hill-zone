// Pink Hill Zone ground pile: a fibrous nap (like tufted wool, moss or velvet) rendered as stacked shells.
// The mesh is a stack of offset copies of the ground; each shell discards everything except the fibres
// that reach its height, so the fibres read as real geometry at grazing angles. Far away, when a fibre is
// smaller than a pixel, the fibre pattern fades into a smooth mass so the pile reads as velvet, not noise.
//
// Mesh contract: UV0 = ground position in metres (the same for every shell, so fibres stand straight),
// UV2.x = shell height 0..1 (0 = the opaque base), vertex colour R = pile amount (0 at the patch edge),
// G = thread stain (1 next to a thread), B = spare.
// Lighting: Standard + VRC Light Volumes additive (MIT), like PinkHillZone/Hills.
Shader "PinkHillZone/GroundPile"
{
    Properties
    {
        [Enum(Tufts,0,Stars,1,Velvet,2,Patchy,3,Swirl,4)] _Style ("Style", Float) = 0

        [Header(Colour)]
        _TipA ("Tip colour A (rose)", Color) = (0.62, 0.36, 0.40, 1)
        _TipB ("Tip colour B (mauve)", Color) = (0.50, 0.34, 0.46, 1)
        _TipC ("Tip colour C (lavender)", Color) = (0.48, 0.42, 0.58, 1)
        _TipD ("Tip colour D (cream)", Color) = (0.70, 0.56, 0.50, 1)
        _RootColor ("Root colour", Color) = (0.16, 0.08, 0.13, 1)
        _SoilColor ("Bare soil colour", Color) = (0.30, 0.20, 0.21, 1)
        _StainColor ("Thread stain colour", Color) = (0.20, 0.12, 0.30, 1)
        _StainTip ("Stain reaches tips", Range(0, 1)) = 0.6
        _PatchScale ("Colour patch size (m)", Float) = 2.5
        _PatchSharpness ("Colour patch sharpness", Range(0, 1)) = 0.5

        [Header(Fibres)]
        _FiberCell ("Fibre spacing (m)", Float) = 0.008
        _FiberRadius ("Fibre radius (fraction of cell)", Range(0.05, 0.7)) = 0.42
        _FiberTaper ("Fibre taper", Range(0, 1)) = 0.6
        _ClumpSize ("Tuft / clump size (m)", Float) = 0.12
        _ClumpDome ("Tuft doming", Range(0, 1)) = 0.6
        _Splay ("Fibre splay from tuft centre", Range(0, 2)) = 0.6
        _HeightVariation ("Height variation", Range(0, 1)) = 0.5
        _Bare ("Bare soil amount (patchy style)", Range(0, 1)) = 0.35
        _NapDirection ("Nap lean (velvet style)", Range(0, 1)) = 0.5
        _Smoothness ("Smoothness", Range(0, 1)) = 0.18
        _Sheen ("Tip sheen", Range(0, 1)) = 0.25
        _Rim ("Grazing-angle tip glow (velvet)", Range(0, 2)) = 0.5

        [Header(Sun (the scene sun is baked only, so the unlightmapped pile adds it here))]
        [HDR] _SunColor ("Sun colour x intensity", Color) = (0, 0, 0, 1)
        _SunDir ("Direction the sun shines (world)", Vector) = (-0.49, -0.53, 0.69, 0)
        _SunWrap ("Soft wrap of sun around fibres", Range(0, 1)) = 0.3

        [Header(Ground match (baked hill colour and light in the mesh))]
        [Toggle] _GroundMatch ("Match the ground under the pile", Float) = 0
        _RootShade ("Root shade (fraction of tip brightness)", Range(0, 1)) = 0.6
        _Color ("Hill tint (copy of PinkHillsSoft)", Color) = (1, 1, 1, 1)
        _Saturation ("Hill saturation", Range(0, 1.5)) = 0.75
        _Brightness ("Hill brightness", Range(0.5, 1.5)) = 1.05
        _DriftScale ("Hill drift size (m)", Float) = 18
        _DriftAmount ("Hill drift amount", Range(0, 0.5)) = 0.12
        _WarmTint ("Hill warm tint", Color) = (1.05, 0.98, 0.92, 1)
        _CoolTint ("Hill cool tint", Color) = (0.94, 0.94, 1.04, 1)

        [Header(Swirl style)]
        _SwirlMin ("Tuft scale compression min", Float) = 1
        _SwirlMax ("Tuft scale compression max", Float) = 1
        _SwirlYarn ("Per-tuft yarn colour", Range(0, 1)) = 0.15
        _RidgeDepth ("Ridges along the swirl bands", Range(0, 1)) = 0.6
        _RidgeSharp ("Ridge shape (0 rounded, 1 carved)", Range(0, 1)) = 0.3
        _Comb ("Nap combed along the swirls", Range(0, 1)) = 0
        _CombSheen ("Combed nap sheen", Range(0, 1)) = 0
        _SwirlBare ("Fraction of bands left bare", Range(0, 1)) = 0

        [Header(Swirl bands (keep in step with PinkHillsSoft))]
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
        Tags { "RenderType" = "TransparentCutout" "Queue" = "AlphaTest" }
        Cull Off

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows vertex:vert
        #pragma target 5.0

        #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
        #include "SwirlField.cginc"
        #include "HillTint.cginc"

        fixed4 _TipA, _TipB, _TipC, _TipD, _RootColor, _SoilColor, _StainColor;
        float _Style, _StainTip, _PatchScale, _PatchSharpness;
        float _FiberCell, _FiberRadius, _FiberTaper, _ClumpSize, _ClumpDome, _Splay, _HeightVariation;
        float _Bare, _NapDirection, _Smoothness, _Sheen, _Rim;
        float _SwirlMin, _SwirlMax, _SwirlYarn;
        half4 _SunColor; float4 _SunDir; float _SunWrap;
        float _GroundMatch, _RootShade;
        float _RidgeDepth, _RidgeSharp, _Comb, _CombSheen, _SwirlBare;

        struct Input
        {
            float4 pile;      // xy = ground position (m), z = shell height, w = pile amount
            float stain;
            float3 hillTex;    // hills' tint map at this spot (baked, TEXCOORD1)
            float3 hillLight;  // hills' baked lightmap at this spot (TEXCOORD3)
            float3 worldPos;
            float3 worldNormal;
            float3 viewDir;
            INTERNAL_DATA
        };

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.pile = float4(v.texcoord.xy, v.texcoord2.x, v.color.r);
            o.stain = v.color.g;
            o.hillTex = v.texcoord1.xyz;
            o.hillLight = v.texcoord3.xyz;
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

        float vnoise(float2 x)
        {
            float2 i = floor(x), f = frac(x);
            float2 u = f * f * (3 - 2 * f);
            return lerp(lerp(hash12(i), hash12(i + float2(1, 0)), u.x),
                        lerp(hash12(i + float2(0, 1)), hash12(i + float2(1, 1)), u.x), u.y);
        }

        float fbm(float2 x)
        {
            return vnoise(x) * 0.55 + vnoise(x * 2.03 + 7.1) * 0.3 + vnoise(x * 4.1 + 3.3) * 0.15;
        }

        // Nearest tuft centre (Voronoi): returns offset to centre (xy), distance to edge-ish (z), id hash (w).
        float4 tuft(float2 p)
        {
            float2 n = floor(p), f = frac(p);
            float d1 = 8, d2 = 8; float2 best = 0; float bid = 0;
            for (int j = -1; j <= 1; j++)
            for (int i = -1; i <= 1; i++)
            {
                float2 g = float2(i, j);
                float2 o = hash22(n + g) * 0.8 + 0.1;
                float2 r = g + o - f;
                float d = dot(r, r);
                if (d < d1) { d2 = d1; d1 = d; best = r; bid = hash12(n + g + 19.7); }
                else if (d < d2) { d2 = d; }
            }
            return float4(best, sqrt(d2) - sqrt(d1), bid);
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float2 p = IN.pile.xy;
            float h = IN.pile.z;
            float amount = IN.pile.w;
            float stain = IN.stain;
            int style = (int)round(_Style);

            // ---- How tall the pile is here (0..1 of the shell stack), and how fibres lean. ----
            float2 lean = 0;
            float2 combDir = 0;
            SwirlBands sb = SwirlEval(p);
            float tall = 1;
            float tuftId = hash12(floor(p / _PatchScale));
            if (style == 0)        // Tufts: rounded clumps like a tufted rug
            {
                // Two tuft sizes in separate regions: fields of small tufts next to bigger mounds.
                float big = step(0.5, fbm(p / (_PatchScale * 1.3) + 5.0));
                float sizeVar = lerp(0.55, 1.4, big);
                float4 t = tuft(p / (_ClumpSize * sizeVar) + big * 37.0);
                // Rounded mound around the tuft centre that drops into a crease at every boundary, so tufts
                // read as separate soft clumps with darker roots between them, not flat tiles.
                float mound = saturate(1 - dot(t.xy, t.xy) * 1.6);
                float crease = smoothstep(0.0, 0.35, t.z);
                float dome = lerp(1, sqrt(mound) * crease, _ClumpDome);
                tall = dome * lerp(1, 0.3 + 0.7 * t.w, _HeightVariation);
                lean = -t.xy * _Splay * _ClumpSize * sizeVar;           // fibres splay away from the tuft centre
                tuftId = t.w;
            }
            else if (style == 4)   // Swirl: tufts carved into the shared swirl bands
            {
                // Optional scale compression of the tufts (the original happy accident); off when min == max.
                float sizeVar = lerp(_SwirlMin, _SwirlMax, smoothstep(0.3, 0.7, fbm(p / _SwirlScale + 5.0)));
                float4 t = tuft(p / (_ClumpSize * sizeVar));
                float edge = saturate(t.z * 1.1);
                float dome = lerp(1, pow(edge, 0.6), _ClumpDome);
                tall = dome * lerp(1, 0.3 + 0.7 * t.w, _HeightVariation);
                lean = -t.xy * _Splay * _ClumpSize * sizeVar;
                tuftId = t.w;

                // Ridges follow the fine swirl bands (grooves at band edges), like a hand-carved rug.
                tall *= lerp(1, 0.3 + 0.7 * lerp(sb.ridge, smoothstep(0.15, 0.3, sb.ridge), _RidgeSharp), _RidgeDepth * sb.fineVis);
                // Combed nap: fibres lean along the contours.
                combDir = sb.dir;
                lean += combDir * _Comb * 0.08;
                // Bare ground in some bands.
                if (_SwirlBare > 0) tall *= step(_SwirlBare, swHash(float2(floor(sb.bandId), 3.3)));
                // Raised mode: pile stands only on the chosen bands; the rest is the plain ground.
                if (_RaisedMode > 0.5) tall *= _RaisedLow > 0.01 ? lerp(_RaisedLow, 1, sb.raised) : step(0.5, sb.raised);
            }
            else if (style == 1)   // Stars: moss-like carpet, slowly undulating height
            {
                tall = lerp(1, 0.55 + 0.45 * fbm(p / _ClumpSize), _HeightVariation);
            }
            else if (style == 2)   // Velvet: even nap leaning along a slow flow field
            {
                float a = fbm(p / _ClumpSize) * 6.2831853 * 1.5;
                lean = float2(cos(a), sin(a)) * _NapDirection * 0.02;
                tall = lerp(1, 0.75 + 0.25 * fbm(p / (_ClumpSize * 0.3) + 4.0), _HeightVariation);
            }
            else                   // Patchy: low moss islands with bare soil between
            {
                float m = fbm(p / _ClumpSize);
                float island = smoothstep(_Bare, _Bare + 0.18, m);
                tall = island * lerp(1, 0.5 + 0.5 * vnoise(p / (_ClumpSize * 0.25)), _HeightVariation);
                tuftId = m;
            }
            // Edge taper (ground match): the pile thins out over a wavy band instead of stopping at a line, and the
            // raised bands carry on a little further than the low ones, so the rim frays out along the swirl.
            float fade = 1;
            if (_GroundMatch > 0.5)
            {
                float a2 = saturate(amount * 1.5 - 0.35 + (sb.raised - 0.5) * 0.5 + (vnoise(p * 0.7) - 0.5) * 0.35);
                fade = a2 * a2 * (3 - 2 * a2);
                tall *= fade;
            }
            else tall *= amount;

            // ---- Fibre cross-section at this height. ----
            float2 q = (p + lean * h) / _FiberCell;
            float2 cellId = floor(q);
            float2 fo = hash22(cellId) * 0.5 + 0.25;
            float2 rel = frac(q) - fo;
            float fh = hash12(cellId + 3.7);
            float fiberLen = tall * lerp(1 - _HeightVariation * 0.5, 1, fh);
            float d = length(rel);

            // Far away, fibres become sub-pixel. Instead of letting them sparkle, they swell until they fill
            // the cell, so the pile turns gradually into a smooth mass (velvet) with distance.
            float px = fwidth(q.x);
            float detail = saturate(1.5 - px * 1.5);         // 1 while a fibre spans >3 px, 0 at ~1 px
            float aa = max(px, 1e-4);
            float r = _FiberRadius * (1 - _FiberTaper * h);
            float shape = r;
            if (style == 1)
            {
                // Haircap rosette: a thin stem, and star leaves that open near the top.
                float ang = atan2(rel.y, rel.x) + fh * 6.2831853;
                float star = pow(abs(cos(ang * 2.5)), 6);
                float open = smoothstep(0.35, 0.85, h / max(fiberLen, 1e-3));
                shape = max(_FiberRadius * 1.25 * open * (0.25 + 0.75 * star), 0.08);
            }
            shape = lerp(1.1, shape, detail);
            float fiber = 1 - smoothstep(shape - aa, shape + aa, d);
            if (h > 0.001)
                clip(min(fiber - 0.5, fiberLen - h));
            else
            {
                if (_GroundMatch > 0.5) clip(fade - 0.01);            // base already matches the ground: no rim
                else clip(amount - 0.3 - vnoise(p * 3.0) * 0.4);      // ragged patch edge on the base shell
                // Where the pile is bare, let the real ground show through instead of painting a flat soil colour.
                if (style == 3 || (style == 4 && (_SwirlBare > 0 || (_RaisedMode > 0.5 && _RaisedLow <= 0.01)))) clip(tall - 0.03);
            }
            float relH = saturate(h / max(fiberLen, 0.05));

            // ---- Colour. ----
            float pn = fbm(p / _PatchScale + 11.0);
            float pn2 = fbm(p / (_PatchScale * 0.6) + 37.0);
            float k = lerp(0.5, 0.15, _PatchSharpness);
            float3 tipAB = lerp(_TipA.rgb, _TipB.rgb, smoothstep(0.5 - k, 0.5 + k, pn));
            float3 tipCD = lerp(_TipC.rgb, _TipD.rgb, smoothstep(0.55 - k, 0.55 + k, pn2));
            float3 tip = lerp(tipAB, tipCD, smoothstep(0.62 - k, 0.62 + k, fbm(p / (_PatchScale * 1.7) + 71.0)));
            if (style == 0 || style == 4)
            {
                // Each tuft is its own yarn colour, biased by the broad patches (like a tufted rug).
                float pick = frac(tuftId * 3.17 + pn * 1.3);
                float3 yarn = pick < 0.25 ? _TipA.rgb : pick < 0.5 ? _TipB.rgb : pick < 0.75 ? _TipC.rgb : _TipD.rgb;
                tip = lerp(tip, yarn, style == 4 ? _SwirlYarn : 0.18);
                // Swirl bands: the same tint as the ground shader, so the pile and the ground line up.
                if (style == 4) tip *= sb.tint * (1 - sb.groove * _GrooveDark);
            }
            // Ground match: the pile is the ground's own colour (tint map, drifts and swirl bands), so it
            // reads as the ground grown upward rather than a patch laid on it.
            float3 groundCol = HillTint(IN.hillTex, IN.worldPos.xz) * sb.tint * (1 - sb.groove * _GrooveDark);
            if (_GroundMatch > 0.5) tip = groundCol;
            // Per-tuft and per-fibre variation, and the root shading, ease off as the pile tapers, so at the rim
            // the pile is exactly the ground colour.
            float vary = _GroundMatch > 0.5 ? fade : 1;
            tip *= lerp(1, lerp(0.88, 1.12, tuftId) * lerp(0.85, 1.15, fh), vary);
            float rootShade = lerp(1, _RootShade, vary);
            float3 rootCol = _GroundMatch > 0.5 ? tip * rootShade : _RootColor.rgb;
            float3 col = lerp(rootCol, tip, pow(relH, 0.6));
            // Thread stain: tints the pile around threads, strongest at the roots.
            float st = saturate(stain) * lerp(1, _StainTip, relH);
            col = lerp(col, _StainColor.rgb * lerp(0.7, 1.15, relH), st);
            // Bare ground (base shell where there's no pile).
            float bare = 1 - smoothstep(0.02, 0.15, tall);
            if (h <= 0.001)
                col = _GroundMatch > 0.5 ? lerp(groundCol * rootShade, groundCol, bare)
                    : lerp(lerp(_RootColor.rgb, _SoilColor.rgb, 0.6), lerp(_SoilColor.rgb, _StainColor.rgb, saturate(stain) * 0.6), bare);

            // Fibre-tip sheen at grazing angles (what makes velvet and moss read as soft from a distance).
            float3 nW = WorldNormalVector(IN, float3(0, 0, 1));
            // The pile is ground cover, so its normal always faces up, whatever the shell mesh's winding.
            float upFlip = nW.y < 0 ? -1 : 1;
            nW *= upFlip;
            float3 vW = normalize(_WorldSpaceCameraPos - IN.worldPos);
            float rim = pow(1 - saturate(dot(nW, vW)), 3) * relH;
            col = lerp(col, col * 1.6 + 0.04, saturate(rim * _Rim));
            // Combed nap reads lighter looking along the nap, darker against it (like brushed velvet).
            // Pile space is the Blender ground plane: world xz = -(pile xy).
            float2 vP = -vW.xz;
            col *= 1 + _CombSheen * dot(normalize(vP + 1e-6), combDir) * relH * saturate(length(vP) * 3);

            o.Albedo = col;
            o.Normal = float3(0, 0, upFlip);
            o.Smoothness = _Smoothness + _Sheen * relH * relH;
            o.Metallic = 0;
            o.Occlusion = h <= 0.001 ? lerp(0.7, 1, bare) : lerp(0.7, 1, relH);
            o.Alpha = 1;

            float3 worldNormal = WorldNormalVector(IN, o.Normal);
            float3 L0, L1r, L1g, L1b;
            LightVolumeAdditiveSH(IN.worldPos, L0, L1r, L1g, L1b, 0, worldNormal, 3);
            o.Emission = o.Albedo * LightVolumeEvaluate(worldNormal, L0, L1r, L1g, L1b);
            // Baked-sun stand-in: Lambert from the ground normal with a little wrap, dimmed toward the roots
            // (fibres shade each other), so the pile matches the lightmapped ground around it.
            float ndl = dot(nW, -normalize(_SunDir.xyz));
            float sun = saturate((ndl + _SunWrap) / (1 + _SunWrap));
            o.Emission += o.Albedo * _SunColor.rgb * sun * lerp(0.6, 1, relH);

            // Ground match: lit by the hills' own baked light (sun, shadows and bounce), exactly like the
            // ground under it, instead of the probe ambient + sun stand-in above.
            if (_GroundMatch > 0.5)
            {
                o.Emission = o.Albedo * IN.hillLight * lerp(lerp(1, 0.75, fade), 1, relH);
                o.Albedo = 0;
                o.Smoothness = 0.05;
            }
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/Diffuse"
}
