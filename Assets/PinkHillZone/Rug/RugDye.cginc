// Pink Hill Zone: the rug's woven backing, dyed thread by thread in the flora's colours.
// The backing is jute, the same plant fibre as the trees, plants and buildings, and coloured like them.
// Shared by the worn trails and the back of the rug (RugCommon), the drape's hem (RugDrape) and the rim's hem (IslandRock),
// so the same many-coloured weave shows wherever the backing does.
#ifndef PINKHILL_RUG_DYE
#define PINKHILL_RUG_DYE
#include "UnityCG.cginc"

// _Threads (Rug_BackingThreads.png) is the dye of the thread on top at each point, over 4 x 4 tiles of the backing
// (it is made from Rug_Backing.png, so its threads line up). Hand-dyed rather than a tartan: runs of one to a few threads,
// some left undyed, each thread changing dye along its length like space-dyed yarn. The flora's dyes: muhly pink, wine,
// gold, moss green, violet, lilac.
sampler2D _Threads;
float _DyeStrength, _DyeBright, _DyeSaturation, _DyeFade;

// How much to soften the weave: its threads are thin and strong in colour, so once they come down to a pixel or two wide they
// glitter with every move of the head. 0 while they are wide enough to draw, 1 from where they no longer are.
// dx, dy: derivatives of the backing's uv, whose texture is 1024 wide with threads about 12 texels apart.
float WeaveSoft(float2 dx, float2 dy)
{
    return saturate(0.5 * log2(min(dot(dx, dx), dot(dy, dy)) * 1048576.0 + 1e-8) - 0.4);
}

// back: the backing texture's colour, which gives the threads their shading and the dark gaps between them.
// tuv: where on _Threads (backing uv / 4), with its derivatives.
float3 BackingDye(float3 back, float2 tuv, float2 tdx, float2 tdy)
{
    float3 dye = tex2Dgrad(_Threads, tuv, tdx, tdy).rgb;
    // Patches a few metres across where the dyes have faded more, so the 2 m repeat never lines up.
    float2 q = tuv * 0.61;
    float patch = sin(q.x * 2.3 + sin(q.y * 1.7) * 1.9) * sin(q.y * 2.9 + sin(q.x * 1.3 + 0.8) * 1.6);
    patch = saturate(0.5 + 0.7 * patch) * _DyeFade;
    float sat = _DyeSaturation * (1 - 0.6 * patch);
    dye = lerp(dot(dye, float3(0.3, 0.59, 0.11)), dye, sat);
    float lum = dot(back, float3(0.3, 0.59, 0.11)) * (1 / 0.335);              // the backing's linear mean
    return lerp(back, dye * lum, _DyeStrength) * _DyeBright * (1 - 0.18 * patch);
}

// The same, for a surface laid with the backing at uv (one tile per unit, not shifted with the camera).
float3 BackingDyeAt(sampler2D backing, float2 uv)
{
    float2 dx = ddx(uv), dy = ddy(uv);
    float wide = exp2(WeaveSoft(dx, dy) );
    dx *= wide; dy *= wide;
    return BackingDye(tex2Dgrad(backing, uv, dx, dy).rgb, uv * 0.25, dx * 0.25, dy * 0.25);
}

// The rug's bound edge, where its wool is wrapped over the lip of the island: the backing never shows here.
// colour: the ground's colour at this spot (its colour map at 0.5 - world xz / 1200, times the rug's tint).
// uv: along the edge and down it, in tiles; the yarn runs down over the lip, so its texture is stretched that way.
float3 RugBinding(float3 colour, sampler2D pile, float2 uv)
{
    float2 dx = ddx(uv), dy = ddy(uv), s = float2(1, 0.3);
    float g = tex2Dgrad(pile, uv * s, dx * s, dy * s).g;
    float h = tex2Dgrad(pile, uv * s * 0.37 + 0.4, dx * s * 0.37, dy * s * 0.37).r;
    return colour * lerp(1, g * 2, 0.7) * lerp(0.85, 1.1, h);
}
#endif
