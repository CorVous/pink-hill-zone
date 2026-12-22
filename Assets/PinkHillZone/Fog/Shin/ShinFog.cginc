// Pink Hill Zone shin fog: walks a view ray through the fog lying on the ground.
//
// A ray leaps down to the layer, then steps through it adding up how thick the vapour is and how much of the Lace Lantern's light reaches
// it. The big shapes come from a map (ShinShape.cginc); smooth 3D noise curls its top. Curls smaller than a step are blurred away first,
// so there are no slices, no grain to hide them, and nothing that moves with the screen.
#ifndef PINKHILL_SHIN_FOG
#define PINKHILL_SHIN_FOG

float _Highest;      // Nothing stands higher than this (m)
float _Thickness;    // How quickly the thick of it hides things (per metre)
float _Curls;        // How far curls push the top up and down, as a share of its height, or of 0.5 m where it is deeper: pools lie calm
float _CurlSize;     // Metres across one tile of curls
float _Patchy;       // How much denser curls are than the gaps between them (doublings)
float _Fullness;     // Fog this many times lower than 1 m is as dense as it gets; lower fog is much thinner (see ShinShape.cginc)
float _Gloom;        // How quickly light is lost on the way down through the fog (per metre)
float _Away;         // Light from fog seen with the lantern behind you, as a share of that seen against it
float _Reach;        // Gone by this distance (m)
float _FootTint;     // The column's own colour fades over this far (m)
float4 _FootShade, _FootLight;
static float _Risen;
#include "ShinFlow.cginc"

#define SHIN_STEPS 36
#define SHIN_STRIDE(t) (0.128 + 0.04 * (t))      // How far apart steps are, so that far ones are longer
#define SHIN_LEVEL 0.11      // But never further than this up or down (m)
#define SHIN_SLOPE 0.45      // Ground rarely climbs faster than this, so a ray can leap this far towards it

// How the fog curls here, about -0.5 to 0.5. "lost" is how much of that was too small for this step and left out, 0 to 1.
float ShinCurlIn(float3 p, float stride, float t)
{
    // Readings at unrelated sizes and angles, so the tile never shows.
    float3 q = p / _CurlSize * float3(0.9, 1.5, 0.9);
    // The noise is made on a grid. Tilted every way, so that no view looks along it and sees straight edges.
    q = float3(dot(q, float3(0.36, 0.48, -0.80)), dot(q, float3(-0.80, 0.60, 0.0)), dot(q, float3(0.48, 0.64, 0.60)));
    float3 r = float3(q.x * 0.766 - q.z * 0.643, q.y + 0.37, q.x * 0.643 + q.z * 0.766) * 0.37;
    float big = ShinCurlAt(r, stride * 0.37 / _CurlSize) - 0.5;
    q.xz += big * 0.35;
    // Far off the smaller ones are blurred to nothing, so they needn't be read.
    float curl = 0.7 * big, small = saturate(2.5 - 5.0 * stride / _CurlSize);
    [branch] if (small > 0.0) curl += small * 0.8 * (ShinCurlAt(q, stride / _CurlSize) - 0.5);
    // Close by, also threads a hand or two wide.
    float near = saturate(1.6 - t * 0.13);
    [branch] if (near > 0.0) curl += near * 0.8 * (ShinCurlAt(q.zyx * 2.7 + big, stride * 2.7 / _CurlSize) - 0.5);
    return curl;
}
float ShinCurl(float3 p, float stride, float t, out float lost)
{
    // Curls melt away and form again further on, rather than one copy showing through the other: reading both here cost a third more.
    ShinCarry c = ShinCarried(p.xz, _Time.y);
    float2 carried = c.second < 0.5 ? c.a : c.b;
    float shows = abs(2.0 * c.second - 1.0);
    lost = max(saturate(stride / _CurlSize * 2.0), 1.0 - shows);
    return shows * ShinCurlIn(p - float3(carried.x, _Risen, carried.y), stride, t);
}

// The fog's own light (rgb, already weighted by cover) and how much it covers (a), as far as rayLen. On an outline (behind > 0) the near
// surface is at nearLen, and the fog in front of it is mixed with the fog in front of the far one. One walk gives both.
float4 ShinWalk(float3 origin, float3 dir, float rayLen, float nearLen, float behind, float3 lantern, float3 shadeColour, float3 lightColour, float3 glow)
{
    float end = min(rayLen, _Reach), stop = min(nearLen, end);
    float4 atStop = 0.0;
    float along = length(dir.xz);
    float through = 1.0, t = 0.0, lastT = 0.0, last = 0.0, lastAbove = 0.0;
    float3 light = 0.0, lastLight = 0.0;
    float fresh = -1.0;       // how much of the column's own colour it still has, once known

    // Fog throws most light onwards, so it shines when looked at against the lantern.
    float towards = saturate(dot(dir, normalize(lantern - origin)) * 0.5 + 0.5);
    towards *= towards;
    float3 direct = lightColour * lerp(_Away, 1.1, towards * towards) + glow * towards * towards * towards;

    for (int s = 0; s < SHIN_STEPS; s++)
    {
        float3 p = origin + dir * t;
        float above = p.y - ShinGround(p.xz);
        // Coming in from above, start exactly at the top of the layer, so that neighbouring rays take their steps at the same depths.
        bool arrives = s > 0 && lastAbove > _Highest && above < _Highest;
        if (arrives)
        {
            t = lerp(lastT, t, (lastAbove - _Highest) / (lastAbove - above));
            above = _Highest;
        }
        float stride = min(SHIN_STRIDE(t), SHIN_LEVEL / max(abs(dir.y), 0.02));
        float thick = 0.0, spare = 0.0;
        float3 lit = lastLight;
        [branch] if (above < _Highest && !arrives)
        {
            float2 map = ShinMap(p.xz);             // top, light here
            float2 spot = ShinSpot(p.xz);           // may lie here, lantern gets past the trees
            float top = map.x * spot.x;
            float stirs = _Curls * min(1.0, 0.5 / max(top, 0.01));
            spare = above - top * (1.0 + 1.4 * stirs);      // curls reach no higher than this
            [branch] if (top > 0.01 && spare < 0.0)
            {
                float lost;
                // Curls fade out with distance whatever the step, so that from high up only the banks show, not a rash of spots.
                float curl = ShinCurl(p, 0.15 + 0.022 * t, t, lost);
                float push = max(1.0 + stirs * 1.6 * curl, 0.25);
                float under = top * push - max(above, 0.0);
                // Vapour: thin at the top, thicker all the way down, and denser in some places than others. Never a surface.
                float q = saturate(under / (0.85 * min(top, 0.6) + 0.1));
                float dense = saturate(top * _Fullness);
                thick = _Thickness * q * q * exp2(_Patchy * (curl + 0.02 * _Patchy * lost)) * dense * dense * saturate(2.0 - 2.0 * t / _Reach);

                float deep = max(under, 0.0);
                float reaches = 0.75 * exp(-_Gloom * deep) + 0.25 * exp(-0.3 * _Gloom * deep);
                // It leaves the column in the column's colour and takes on the island's on the way.
                // It changes slowly, so once per ray will do.
                [branch] if (fresh < 0.0)
                {
                    fresh = ShinNear(length(p.xz - _Foot.xz), _FootTint);
                    shadeColour = lerp(shadeColour, _FootShade.rgb, fresh);
                    direct *= lerp(1.0, _FootLight.rgb / max(lightColour, 0.01), fresh);
                }
                lit = shadeColour * lerp(0.7, 1.0, saturate(above / max(top, 0.05))) + direct * reaches * spot.y * lerp(map.y, 1.0, max(0.75 * saturate(t / 90.0 - 0.15), 0.6 * fresh));    // from high up, strong patches read as marble
            }
        }
        if (s > 0)
        {
            float stays = exp(-0.5 * (last + thick) * (t - lastT));
            light += through * (1.0 - stays) * (last * lastLight + thick * lit) / max(last + thick, 1e-5);
            through *= stays;
        }
        if (t >= stop && stop < end)
        {
            atStop = float4(light, 1.0 - through);
            stop = end;
        }
        if (t >= end || through < 0.04) break;

        lastT = t; last = thick; lastAbove = above; lastLight = lit;
        if (above > _Highest)
        {
            float closing = SHIN_SLOPE * along - dir.y;
            if (closing <= 0.02) break;                     // climbing away faster than any hill
            stride = (above - _Highest) / closing + min(0.5 * stride, 0.04 / max(-dir.y, 0.02));
        }
        else
        {
            float closing = 0.25 * along - dir.y;
            if (closing > 0.02) stride = max(stride, 0.7 * spare / closing);        // over low fog, cross most of the empty air at once
        }
        t = min(t + stride, stop);
    }
    float4 fog = float4(light, 1.0 - through);
    return behind > 0.0 ? lerp(stop < end ? fog : atStop, fog, behind) : fog;
}
#endif
