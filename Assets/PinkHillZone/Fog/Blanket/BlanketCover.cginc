// Pink Hill Zone: where the world's fog lies right now, seen at the ground. Uses the rolling fog's own cells (FogCells.cginc), so the
// blanket has the same spaces in the same places, and they move together.
//
// Before including, declare what FogCells.cginc asks for, plus: float4 _Centre, _TerrainRect; float _BankScale, _EdgeFade, _SprayClear, _NoiseMotion;
#ifndef PINKHILL_BLANKET_COVER
#define PINKHILL_BLANKET_COVER
#include "Assets/PinkHillZone/Fog/FogCells.cginc"

// x: how much fog lies there, 0 in the spaces to 1. y: the large banks that lift the rolling fog, 0 to 1.
float2 BlanketCover(float2 xz, float time)
{
    float2 from = xz - _Centre.xz;
    float r = length(from);
    float phaseA = frac(time / FOG_FLOW_TIME), phaseB = frac(time / FOG_FLOW_TIME + 0.5);
    float weightB = abs(phaseA - 0.5) * 2.0;
    float3 way = FogOutwards(xz);
    float2 placeA = Carried(way, phaseA), placeB = Carried(way, phaseB) + 431.0;
    float keep = 1.0 / sqrt(weightB * weightB + (1.0 - weightB) * (1.0 - weightB));

    float cell = FogCells(placeA, placeB, weightB, keep, 0.0, time * _NoiseMotion * FOG_NOISE_MOTION_RATE, 1.0, 0.0);
    cell *= lerp(0.25, 1.0, smoothstep(0.7, 1.6, r / max(_SprayClear, 1.0)));
    float2 edge = min(xz - _TerrainRect.xy, _TerrainRect.xy + _TerrainRect.zw - xz);
    cell *= saturate(min(edge.x, edge.y) / _EdgeFade);

    float2 bank = tex3Dlod(_NoiseTex, float4(placeA.x * _BankScale, time * 0.002, placeA.y * _BankScale, 0)).rg * (1.0 - weightB)
                + tex3Dlod(_NoiseTex, float4(placeB.x * _BankScale, time * 0.002, placeB.y * _BankScale, 0)).rg * weightB;
    bank = FOG_DETAIL_MEAN + (bank - FOG_DETAIL_MEAN) * keep;
    return float2(cell, smoothstep(0.25, 0.8, (bank.x + bank.y) * 0.5));
}
#endif
