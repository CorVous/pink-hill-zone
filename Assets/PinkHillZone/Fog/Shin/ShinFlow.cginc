// Pink Hill Zone shin fog: how it runs out from the fog column.
//
// Cold, heavy fog that falls on one spot spreads over the ground like spilt milk: deep and quick at the column's foot, slower and lower the
// further it has gone. It goes round hills and through the dips between them, quickens downhill, stalls in front of slopes and settles in
// hollows. Which way it goes everywhere was worked out once from the shape of the island (FlowMap~/flow_map.py) and is read from a map.
// The map of the fog's shape and the curls in it are both carried along here, so they move as one.
//
// Before including, declare: float4 _TerrainRect;
//
// Nothing can be carried outwards for ever without being stretched, so there are two copies of every pattern. Each starts again while only
// the other shows. They change over at different times in different places, so the fog never pulses.
#ifndef PINKHILL_SHIN_FLOW
#define PINKHILL_SHIN_FLOW

sampler2D _HillTex;   // Metres per second (RG), seconds since it left the column (B), how deep it lies (A, times)
float _Speed;         // Times that speed
float _Lasts;         // Seconds each copy lasts
float4 _Foot;         // Where the column lands (xz), and its radius there (w)

// 1 at the column's foot, falling to 0 far out.
float ShinNear(float r, float over) { return exp(-max(r - _Foot.w, 0.0) / over); }

struct ShinCarry
{
    float2 a, b;      // How far each copy has been carried (m)
    float second;     // How much of the second one shows, 0 to 1; nearly always one or the other
};

// A smooth wave from 0 to 1, once per unit. Much cheaper than a sine, and this is worked out at every step of every ray.
float ShinWave(float x) { x = abs(frac(x) * 2.0 - 1.0); return x * x * (3.0 - 2.0 * x); }

ShinCarry ShinCarried(float2 xz, float time)
{
    ShinCarry c;
    float2 along = tex2Dlod(_HillTex, float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).rg * _Speed * _Lasts;
    float turn = time / _Lasts + ShinWave(xz.x * 0.0021 + 0.0008 * xz.y) + ShinWave(xz.y * 0.0019 - 0.0007 * xz.x + 0.16);
    float phase = frac(turn), other = frac(turn + 0.5);
    c.a = along * (phase - 0.5) + floor(turn) * float2(37.3, 71.9);
    c.b = along * (other - 0.5) + floor(turn + 0.5) * float2(53.7, -41.1) + 200.0;
    c.second = smoothstep(0.32, 0.45, abs(phase - 0.5));
    return c;
}

// Mixing two unlike patterns flattens them. This much puts the contrast back.
float ShinKeep(float second) { return rsqrt(second * second + (1.0 - second) * (1.0 - second)); }
#endif
