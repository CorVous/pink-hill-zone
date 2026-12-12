// Pink Hill Zone swirl bands, shared by the hill ground (PinkHillZone/HillsSoft) and the near-player pile
// (PinkHillZone/GroundPile) so the bands line up at every distance.
//
// Three nested scales of contour bands, each the level sets of a smooth noise field:
//   big   (~5 m bands)   - reads from across the map
//   mid   (~1 m bands)   - reads at tens of metres
//   fine  (~0.2 m bands) - reads at your feet, and is what the pile's ridges follow
// The mid and fine fields are domain-warped by the big one so all three flow together. Each layer fades to
// its average colour once its bands get thinner than a couple of pixels, so distant ground never shimmers.
//
// Coordinates: p is the ground position in metres in the Blender plane, i.e. p = -worldPos.xz.

#ifndef PHZ_SWIRL_FIELD
#define PHZ_SWIRL_FIELD

float _SwirlBigScale, _SwirlMidScale, _SwirlScale, _SwirlWarp;
float _BigBands, _MidBands, _FineBands, _BandJitter;
float _BigStrength, _MidStrength, _FineStrength, _GrooveWidth, _GrooveDark, _SwirlRelief;
half4 _BandA, _BandB, _BandC, _BandD;
// Raised mode: the ground stays plain base pink, and only the bands whose colour is ticked in _RaisedMask
// (x = A, y = B, z = C, w = D) are coloured and stand up as raised cords.
float _RaisedMode, _RaisedLift, _RaisedEdge, _RaisedFullColour, _RaisedLow;
half4 _RaisedMask;

float swHash(float2 p)
{
    float3 p3 = frac(float3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return frac((p3.x + p3.y) * p3.z);
}

float swNoise(float2 x)
{
    float2 i = floor(x), f = frac(x);
    float2 u = f * f * (3 - 2 * f);
    return lerp(lerp(swHash(i), swHash(i + float2(1, 0)), u.x),
                lerp(swHash(i + float2(0, 1)), swHash(i + float2(1, 1)), u.x), u.y);
}

float swFbm(float2 x)
{
    return swNoise(x) * 0.5 + swNoise(x * 2.03 + 7.1) * 0.3 + swNoise(x * 4.1 + 3.3) * 0.2;
}

struct SwirlBands
{
    float3 tint;     // multiply onto the base colour
    float groove;    // 0..1, darkening in the thin grooves between bands
    float2 slope;    // ground-plane slope of the band relief (p space)
    float ridge;     // fine-band ridge profile: 0 at band edges, 1 in band middles
    float fineVis;   // 1 where the fine bands are resolvable
    float2 dir;      // unit direction along the fine contours (p space)
    float bandId;    // index of the fine band here
    float raised;    // raised mode: 1 on a raised fine band (always 1 otherwise)
};

float swBandMask(float id, float salt)
{
    float h = swHash(float2(id, salt));
    float m = h < 0.25 ? _RaisedMask.x : h < 0.5 ? _RaisedMask.y : h < 0.75 ? _RaisedMask.z : _RaisedMask.w;
    return lerp(1, m, _RaisedMode);
}

float3 swBandColour(float id, float salt)
{
    float h = swHash(float2(id, salt));
    return h < 0.25 ? _BandA.rgb : h < 0.5 ? _BandB.rgb : h < 0.75 ? _BandC.rgb : _BandD.rgb;
}

// One band layer over field value v with gradient g (per metre). K bands per unit of v.
// Band field: two noise octaves so the contours are dense almost everywhere (fewer flat plateaus with
// huge bands), while still curling into eyes around the extrema.
float swField(float2 x)
{
    return swFbm(x) + 0.8 * swFbm(x * 0.4 + 19.1);
}

float swVis(float x)
{
    return saturate(1.4 - fwidth(x) * 2.5);              // 1 while a band spans a few px, 0 under ~1 px
}

// Applies one band layer at weight wgt (already includes its distance fade).
void swLayer(float x, float vis, float2 g, float wgt, float salt, inout SwirlBands o)
{
    float w = fwidth(x);
    float id = floor(x), fr = frac(x);
    float m = swBandMask(id, salt);
    float4 mk = lerp(1, _RaisedMask, _RaisedMode);
    float avgM = dot(mk, 0.25);
    // Colour coverage: in raised mode either only the raised bands are coloured (plain base), or with
    // _RaisedFullColour every band keeps its swirl colour and only the raised ones stand up.
    float4 mc = lerp(mk, 1, _RaisedFullColour * _RaisedMode);
    float mcb = lerp(m, 1, _RaisedFullColour * _RaisedMode);
    float lift = lerp(1, _RaisedLift, _RaisedMode);
    float4 lk = lerp(1, lift, mk);                      // raised bands are a touch brighter
    float3 avg = (lerp(1, _BandA.rgb * lk.x, mc.x) + lerp(1, _BandB.rgb * lk.y, mc.y)
                + lerp(1, _BandC.rgb * lk.z, mc.z) + lerp(1, _BandD.rgb * lk.w, mc.w)) * 0.25;
    float3 c = lerp(avg, lerp(1, swBandColour(id, salt) * lerp(1, lift, m), mcb), vis);
    o.tint *= lerp(1, c, wgt);
    // Height of this band: raised bands are full height, the others sit at _RaisedLow (0 = flat ground).
    float mh = lerp(_RaisedLow, 1, m);
    float avgH = lerp(_RaisedLow, 1, avgM);
    float gr = 1 - smoothstep(0, _GrooveWidth + w, min(fr, 1 - fr));
    o.groove = max(o.groove, lerp(_GrooveWidth * avgH, gr * mh, vis) * wgt * lerp(1, _RaisedEdge, _RaisedMode));
    // Relief. Normal mode: a rounded rib per band whose height scales with the band's width, so every scale
    // has the same slope profile. Raised mode: flat-topped cords with steep edges on the raised bands only.
    float rib = 3.14159265 * sin(fr * 6.2831853);
    const float ew = 0.18;
    float plateau = ((1 - smoothstep(0, ew, fr)) - (1 - smoothstep(0, ew, 1 - fr))) * 2.5 * mh;
    float dr = lerp(rib, plateau, _RaisedMode);
    o.slope += dr * normalize(g + 1e-7) * vis * wgt;
}

SwirlBands SwirlEval(float2 p)
{
    SwirlBands o;
    o.tint = 1; o.groove = 0; o.slope = 0; o.ridge = 0; o.fineVis = 0; o.dir = float2(1, 0); o.bandId = 0; o.raised = 1;
    const float e = 0.05;

    float2 bp = p / _SwirlBigScale + 3.1;
    float fb = swField(bp);
    float2 gb = float2(swField(bp + float2(e, 0)) - fb, swField(bp + float2(0, e)) - fb) / (e * _SwirlBigScale);
    float2 warp = (fb - 0.9) * _SwirlWarp * float2(1, -0.7);

    float2 mp = p / _SwirlMidScale + 11.0 + warp;
    float fm = swField(mp);
    float2 gm = float2(swField(mp + float2(e, 0)) - fm, swField(mp + float2(0, e)) - fm) / (e * _SwirlMidScale);

    float2 sp = p / _SwirlScale + 5.0 + warp * 2.0;
    float ff = swField(sp);
    float2 gf = float2(swField(sp + float2(e, 0)) - ff, swField(sp + float2(0, e)) - ff) / (e * _SwirlScale);

    float j = (swNoise(p * 1.3) - 0.5) * _BandJitter;
    float xb = fb * _BigBands + j * 0.3, xm = fm * _MidBands + j * 0.6, xf = ff * _FineBands + j;
    float vb = swVis(xb), vm = swVis(xm), vf = swVis(xf);

    // One scale carries the look at a time: where the fine rings are resolvable they lead and the coarser
    // layers step back, so the ground reads as the same kind of swirl at every distance instead of
    // stacking three patterns into camouflage.
    float wf = _FineStrength * vf;
    float wm = _MidStrength * vm * (1 - 0.75 * vf);
    float wb = _BigStrength * vb * (1 - 0.75 * max(vm, vf));
    swLayer(xb, vb, gb, wb, 1.3, o);
    swLayer(xm, vm, gm, wm, 4.7, o);
    swLayer(xf, vf, gf, wf, 7.9, o);

    o.ridge = 0.5 - 0.5 * cos(frac(xf) * 6.2831853);
    o.fineVis = vf;
    o.bandId = floor(xf);
    o.raised = lerp(dot(lerp(1, _RaisedMask, _RaisedMode), 0.25), swBandMask(floor(xf), 7.9), vf);
    o.dir = normalize(float2(-gf.y, gf.x) + 1e-7);
    o.slope *= _SwirlRelief;
    return o;
}

#endif
