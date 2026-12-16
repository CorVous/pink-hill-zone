// Pink Hill Zone: the rug's wool, shared by the ground (RugGround) and the cloth hanging off the rim (RugDrape).
// See RugGround.shader for what each texture holds.
#ifndef PINKHILL_RUG_COMMON
#define PINKHILL_RUG_COMMON
#include "UnityCG.cginc"
#include "Assets/PinkHillZone/Rug/RugDye.cginc"

sampler2D _ColourMap, _Pile, _Swirls, _Backing, _Jute;
fixed4 _Color;
float _JuteSlub;
float _Gain, _PileTile, _YarnDepth, _PileShade;
float _CarveTile, _CarveDepth, _SwirlNear, _SwirlFar, _BigSwirls;
float _WearThrough, _WearFade, _WearRagged;
float _Sheen, _DepthStart, _DepthEnd, _PileEnd;

// A slow bend of the swirl map, so its repeat never lines up across the hills.
// Bends over tens of metres, so it is safe to interpolate between vertices.
float2 CarveUV(float2 w)
{
    float2 b = sin(w.yx * float2(0.083, 0.071) + float2(0.7, 2.1)) * 2.6
             + sin(w.yx * float2(0.031, 0.037) + float2(4.0, 1.3)) * 6.0;
    return (w + b) / _CarveTile;
}

// Counted from a whole tile near the camera, which keeps the fine yarn steady far from the world's centre.
float2 PileUV(float2 w)
{
    return (w - floor(_WorldSpaceCameraPos.xz / _PileTile) * _PileTile) / _PileTile;
}

// The dyes cover 4 x 4 tiles of the backing: puv is counted from a whole tile near the camera, so put back the tiles
// it dropped (modulo 4) to keep the dyes still as the camera moves.
float2 ThreadUV(float2 puv)
{
    float2 b = floor(_WorldSpaceCameraPos.xz / _PileTile);
    return (puv + b - 4 * floor(b * 0.25)) * 0.25;
}

// The dyed backing on its own, where it faces the eye as the rug's underside.
float3 Underside(float2 puv, float2 puvAll)
{
    float2 dx = ddx(puvAll), dy = ddy(puvAll);
    float wide = exp2(WeaveSoft(dx, dy));
    dx *= wide; dy *= wide;
    return BackingDye(tex2Dgrad(_Backing, puv, dx, dy).rgb, ThreadUV(puv), dx * 0.25, dy * 0.25);
}

// Height of the carving, 0 low to 1 raised: a steep wall 14 mm wide with a rounded top edge.
float Raised(float2 uv, float lod)
{
    float t = saturate((tex2Dlod(_Swirls, float4(uv, 0, lod)).a - 0.5) * (0.06 / 0.014));
    return t * (2 - t);
}

// Height of the wool left standing on a worn patch, 0 on the bare backing to 1.
float Stub(float2 uv, float lod, float bare)
{
    float y = tex2Dlod(_Pile, float4(uv, 0, lod)).r;
    return lerp(0.6, y, 0.75) * smoothstep(-0.07, 0.07, y * 0.85 + 0.07 - bare);
}

// The rug's colour at this pixel.
// view = camera minus surface and N = the rug's normal, both in the rug's own frame: x and z run along the rug as its swirl
// and pile coordinates do, y stands out of it. On the ground that frame is the world. rugPos = where this point lies on the
// rug, in the same metres as the swirl and pile coordinates (on the ground, its world x and z).
// rugAll = cuv and puv, trailAll = trail's xy, interpolated without "centroid". Only their slopes are used: centroid values jump
// along the edges of the mesh's triangles, where they would draw rows of sharp, crawling specks.
// push = how far behind the mesh the carved surface lies, along the view ray.
float3 RugColour(float2 mapUV, float2 cuv, float2 puv, float3 view, float3 N, float3 trail, float2 rugPos, float4 rugAll, float2 trailAll, out float push)
{
    float dist = length(view);
    float3 V = view / dist;
    float nv = saturate(dot(N, V));
    float3 col = tex2D(_ColourMap, mapUV).rgb * _Color.rgb * _Gain;

    float2 cdx = ddx(rugAll.xy), cdy = ddy(rugAll.xy), pdx = ddx(rugAll.zw), pdy = ddy(rugAll.zw), tdx = ddx(trailAll), tdy = ddy(trailAll);

    // ---- How far the lookups move along the rug for each metre the surface lies under the mesh, for this eye. ----
    // Everything seen on the rug must use it. Whatever is looked up at the mesh instead floats there, centimetres above the rest.
    float deep = saturate((40 - dist) / 15);                                    // too small to see past 40 m
    float2 slide = (N.xz - V.xz / max(nv, 0.25)) * deep;
    float2 toC = slide / _CarveTile, toP = slide / _PileTile;

    // ---- Trail: how trodden this spot is (0 to 1), and how much of its pile is rubbed away. ----
    // Looked up on the trodden floor, so that the outline of a worn patch lies at the depth of the wool and weave it parts.
    float trod = 0, bare = 0;
    [branch] if (trail.y > 0.001)
    {
        float2 w = rugPos, wx = pdx * _PileTile, wy = pdy * _PileTile;
        float2 off = slide * (_CarveDepth + _YarnDepth * 0.25);
        // How far that is in pixels, to carry the mesh's trail values along.
        float det = wx.x * wy.y - wx.y * wy.x;
        float2 px = abs(det) > 1e-12 ? float2(off.x * wy.y - off.y * wy.x, wx.x * off.y - wx.y * off.x) / det : 0;
        trail.x = max(0, trail.x + clamp(px.x * tdx.x + px.y * tdy.x, -0.5, 0.5));
        trail.y = saturate(trail.y + clamp(px.x * tdx.y + px.y * tdy.y, -0.3, 0.3));
        w += off;
        // The pile texture stretched large gives ragged, tuft-like blotches for free.
        float n = (tex2Dgrad(_Pile, w / 11.3 + 0.21, wx / 11.3, wy / 11.3).r + tex2Dgrad(_Pile, w / 3.1 + 0.6, wx / 3.1, wy / 3.1).r * 0.6
                 + tex2Dgrad(_Pile, w / 37.0, wx / 37.0, wy / 37.0).r - 1.5) * _WearRagged;
        float a = trail.x + n * 0.75;
        trod = saturate(trail.y * 1.3) * (1 - smoothstep(0.55, 1.75, a));
        bare = saturate(trail.y * _WearThrough * (1.12 - a * 0.95));
    }

    // ---- Near: find the depth of the surface along the view ray. ----
    // With distance the relief flattens towards the middle of the pile, or towards the floor on a trail, so that a trail
    // stays at one depth however far off it is.
    float near = saturate((_DepthEnd - dist) / (_DepthEnd - _DepthStart));
    float yarn = _YarnDepth * (1 - 0.5 * trod);
    float floorD = _CarveDepth * lerp(0.5, 1, trod);
    float d = floorD + yarn * 0.4;
    [branch] if (near > 0)
    {
        float cl = max(0, 0.5 * log2(min(dot(cdx, cdx), dot(cdy, cdy)) * 4194304.0 + 1e-8));
        // Tufts, not single fibres, give the depth: a softer height here avoids fuzz right at the eye.
        float pl = max(2.5, 0.5 * log2(min(dot(pdx, pdx), dot(pdy, pdy)) * 4194304.0 + 1e-8) + 1);

        // Carved swirls: step down until under the surface, then halve the last step until it lands on the wall.
        const int STEPS = 6;
        float top = floorD * (1 - near), tall = _CarveDepth * near, stepD = tall / STEPS, up = 1 - trod;
        d = top;
        [loop] for (int s = 0; s < STEPS; s++)
        {
            if (top + (1 - Raised(cuv + toC * d, cl) * up) * tall <= d) break;
            d += stepD;
        }
        if (s > 0)
        {
            float lo = d - stepD, hi = d;
            [unroll] for (int k = 0; k < 4; k++)
            {
                float mid = (lo + hi) * 0.5;
                if (top + (1 - Raised(cuv + toC * mid, cl) * up) * tall <= mid) hi = mid; else lo = mid;
            }
            d = hi;
        }

        [branch] if (bare > 0.04)
        {
            // Worn: what is left of the tufts stands on the backing, which lies flat at their roots. Step down through them.
            float y = 0, hit = 1;
            [loop] for (int j = 0; j < 6; j++)
            {
                float f = j / 6.0;
                y = Stub(puv + toP * (d + yarn * f), pl, bare);
                if (1 - y <= f) { hit = f; break; }
            }
            if (hit < 1 && hit > 0)
            {
                float lo = hit - 1 / 6.0;
                [unroll] for (int k = 0; k < 3; k++)
                {
                    float mid = (lo + hit) * 0.5;
                    if (1 - Stub(puv + toP * (d + yarn * mid), pl, bare) <= mid) hit = mid; else lo = mid;
                }
            }
            d += yarn * hit;
        }
        else
        {
            // Yarn: two corrections are enough for something this shallow.
            float y = tex2Dlod(_Pile, float4(puv + toP * (d + yarn * 0.4), 0, pl)).r;
            y = lerp(0.6, tex2Dlod(_Pile, float4(puv + toP * (d + yarn * (1 - y)), 0, pl)).r, 0.75);
            d += yarn * lerp(0.4, 1 - y, near);
        }
    }
    cuv += toC * d;
    puv += toP * d;

    // ---- Swirls: one size leads at a time, the small ones easing off as the large distant ones come in. ----
    float farMix = smoothstep(6, 22, dist);
    float4 sw = tex2Dgrad(_Swirls, cuv, cdx, cdy);
    float3 swirl = sw.rgb * 2;
    // Feet and props meet the true relief at any distance, also where it is drawn flat.
    float t = saturate((sw.a - 0.5) * (0.06 / 0.014));
    float down = lerp((1 - t * (2 - t) * (1 - trod)) * _CarveDepth + _YarnDepth * 0.4, d, near);
    push = down / max(nv, 0.25) * deep;
    float keep = 1 - trod * 0.8;                                                // trodden swirls lose their edges and contrast
    col *= lerp(1, swirl, lerp(_SwirlNear, _SwirlFar, farMix) * keep);
    [branch] if (farMix > 0)
        col *= lerp(1, tex2Dgrad(_Swirls, cuv * 0.19 + 0.37, cdx * 0.19, cdy * 0.19).rgb * 2, _BigSwirls * farMix * keep);

    // ---- Yarn. ----
    float2 pile = 0.5;
    [branch] if (dist < _PileEnd)
    {
        float2 p = tex2Dgrad(_Pile, puv, pdx, pdy).rg;
        float k = saturate((_PileEnd - dist) * 0.125);
        pile = lerp(0.5, p, k);
        col *= lerp(1, p.g * 2, _PileShade * k);
    }

    // ---- Worn wool, and the backing where the tufts are gone. ----
    [branch] if (trail.y > 0.001)
    {
        float grey = dot(col, float3(0.3, 0.55, 0.15));
        col = lerp(col, lerp(col, grey * float3(1.18, 0.96, 0.95), 0.6) * 0.94, trod * _WearFade * 2 * 0.8);
        float soft = WeaveSoft(pdx, pdy), wide = exp2(soft);
        float2 bdx = pdx * wide, bdy = pdy * wide;
        float4 back = tex2Dgrad(_Backing, puv, bdx, bdy);
        // Tall tufts outlast short ones, and threads of the backing stand up between the last stubs.
        float stub = pile.r * 0.85 + 0.12 - back.a * 0.10 - bare;                // the same in Stub, which gives them their depth
        float blend = 0.07 + 0.06 * soft;
        float gone = 1 - smoothstep(-blend, blend, stub);
        // The backing is jute, dyed thread by thread like the flora (RugDye), with the uneven, slubby yarn of the hessian they grow.
        float slub = tex2Dgrad(_Jute, puv * 0.31 + 0.17, pdx * 0.31, pdy * 0.31).g * (1 / 0.24);   // its linear mean
        float3 weave = BackingDye(back.rgb, ThreadUV(puv), bdx * 0.25, bdy * 0.25) * lerp(1, slub, _JuteSlub);
        weave *= 1 - 0.35 * saturate(1 - (bare - 0.45) * 3);                    // shaded by the wool around it
        col = lerp(col, weave, gone);
    }
    col *= 1 + trail.z;                                                          // sun on the sides of the dip, and on the island's rim

    // Fuzz catches light at grazing angles.
    float g = 1 - nv; g *= g;
    return col * (1 + g * g * _Sheen);
}

// Screen depth of the carved surface. Never nearer than the mesh, which lets the GPU keep skipping hidden pixels.
// view is in world space here.
float RugDepth(float3 view, float push, float meshDepth)
{
    float3 p = _WorldSpaceCameraPos - view * (1 + push / length(view));
    float2 zw = mul(UNITY_MATRIX_VP, float4(p, 1)).zw;
    return min(zw.x / zw.y, meshDepth);
}
#endif
