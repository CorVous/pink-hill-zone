// Pink Hill Zone shin fog: the shape of the fog seen from above, worked out once a frame for the whole island.
//
// x: how high the fog's top stands above the ground here (m). y: how much of the Lace Lantern's light falls here, 1 on average.
//
// The fog is a nearly even blanket. What gives it form is the light: the lantern shines through lace, so it lies on the ground in soft bright
// and dark patches a few metres across. They stay where they are, and the fog drifts through them.
//
// Where fog lies at all comes from the rolling fog's own cells (BlanketCover.cginc), so both have the same spaces in the same places.
#ifndef PINKHILL_SHIN_SHAPE
#define PINKHILL_SHIN_SHAPE
#include "Assets/PinkHillZone/Fog/Blanket/BlanketCover.cginc"
#include "ShinFlow.cginc"

float _Depth;         // Height of the fog where it is thickest (m)
float _Full;          // Cover from the rolling fog at which this one is at full height
float _Hollows;       // Vapour where there is least, as a share of the most there is
float _BankSize;      // Metres across the largest pools
float _FootDepth;     // Times deeper at the column's foot
float _FootReach;     // Deeper and unbroken for about this far from it (m)
float _Hills;         // How much the lie of the land gathers and thins it
sampler2D _GroundTex, _LevelTex;      // Height of the ground, and of the fog where it lies level (both 0 to 1 over _GroundRange)
float4 _GroundRange;
float _Ebb;           // How far pools sink while a space passes over (m)
float _Surge;         // How much heavier each gulp of the column is
float _Turning;       // How quickly banks change shape (turns per second)
float _LaceSize;      // Metres across the largest patches of light
float _LaceDark;      // How much light varies between them (doublings)

// Smooth noise whose slopes turn where they are, so that shapes roll over instead of only sliding. About -0.7 to 0.7.
float2 ShinSlope(int2 c, float turn)
{
    uint h = (uint)c.x * 1597334677u ^ (uint)c.y * 3812015801u;
    h = (h ^ (h >> 15)) * 2246822519u; h ^= h >> 13;
    float s, k;
    sincos((h & 0xffffu) * (6.2831853 / 65536.0) + turn * (0.6 + 0.8 * ((h >> 16) * (1.0 / 65536.0))) * 6.2831853, s, k);
    return float2(k, s);
}
float ShinNoise(float2 p, float turn)
{
    float2 c = floor(p), f = p - c;
    int2 i = (int2)c;
    float2 s = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return lerp(lerp(dot(ShinSlope(i, turn), f), dot(ShinSlope(i + int2(1, 0), turn), f - float2(1, 0)), s.x),
                lerp(dot(ShinSlope(i + int2(0, 1), turn), f - float2(0, 1)), dot(ShinSlope(i + int2(1, 1), turn), f - float2(1, 1)), s.x), s.y);
}
float2 ShinTurn(float2 p) { return float2(p.x * 0.8 - p.y * 0.6, p.x * 0.6 + p.y * 0.8); }

// How much vapour lies here, 0 to 1. Several sizes, each bent by the larger ones. Nothing is folded into rounded backs: those read as dunes.
float ShinPoolsAt(float2 p, float turn)
{
    p /= _BankSize;
    float2 bend = float2(ShinNoise(p * 0.7 + 17.3, turn * 0.6), ShinNoise(p * 0.7 - 41.9, turn * 0.6));
    p += 0.9 * bend;
    float large = ShinNoise(p, turn);
    float2 q = p * 2.1 + 0.8 * bend.yx + 7.7;
    float mid = ShinNoise(q, turn * 1.5);
    q = q * 2.3 + 1.1 * float2(mid, large) - 23.1;
    return 0.8 * large + 0.6 * mid + 0.25 * ShinNoise(q, turn * 2.2);
}
float ShinPools(float2 xz, float time)
{
    ShinCarry c = ShinCarried(xz, time);
    float pools = 0.0, turn = time * _Turning;
    [branch] if (c.second < 1.0) pools += (1.0 - c.second) * ShinPoolsAt(xz - c.a, turn);
    [branch] if (c.second > 0.0) pools += c.second * ShinPoolsAt(xz - c.b, turn);
    return saturate(0.5 + pools * ShinKeep(c.second));
}

// The column doesn't fall evenly. Each heavier gulp runs outwards as a broken ring, wider and weaker as it goes. About -1 to 1.
// "left" is how many seconds ago what is here now left the foot, so the rings bend round hills and bunch up where the fog slows down.
float ShinSurge(float2 from, float r, float left, float time)
{
    float2 n = tex3Dlod(_NoiseTex, float4(from.x / max(r, 1.0) * 0.42, (left - time) * 0.011, from.y / max(r, 1.0) * 0.42, 0)).rg;
    return clamp((n.x + n.y - 1.09) * 2.2, -1.0, 1.0);
}

// Light through the lace: 1 on average, brighter and darker by doublings.
float ShinLace(float2 xz)
{
    float2 p = ShinTurn(xz) / _LaceSize;
    float2 bend = float2(ShinNoise(p * 0.8 + 5.7, 0.13), ShinNoise(p * 0.8 - 31.3, 0.71));
    p += 0.6 * bend;
    float lace = ShinNoise(p, 0.37) + 0.62 * ShinNoise(ShinTurn(p) * 2.2 + 13.1, 0.9) + 0.3 * ShinNoise(p * 4.7 - 8.9, 0.55);
    float light = exp2(_LaceDark * lace);
    return 1.5 * light / (light + 0.5);      // the brightest patches level off instead of burning out
}

#ifndef SHIN_SELF
sampler2D _BeforeTex;       // This map a frame ago
#endif
float4 ShinShape(float2 xz, float2 uv, float time)
{
    // The patches never move, so keep last frame's. A strip of them is drawn afresh each frame, so a changed setting still shows within
    // seconds.
    float lace = tex2Dlod(_BeforeTex, float4(uv, 0, 0)).y;
    [branch] if (lace <= 0.0 || frac(uv.y - time * 0.25) < 0.02) lace = max(ShinLace(xz), 0.001);

    float2 from = xz - _Foot.xz;
    float r = length(from);
    float near = ShinNear(r, _FootReach);
    float2 cover = BlanketCover(xz, time);
    // Unbroken where it pours out of the column. The spaces open up on the way.
    float lies = max(smoothstep(0.0, _Full, cover.x), smoothstep(0.25, 0.7, near));
    float top = 0.0;
    // Heavy fog fills the dips like water and runs along valley floors as a slow river, flat from side to side, up to waist deep. When a
    // space passes over, that only sinks: what has settled stays. (FlowMap~/level_map.py works out how high it stands.)
    float pool = (tex2Dlod(_LevelTex, float4(uv, 0, 0)).r - tex2Dlod(_GroundTex, float4(uv, 0, 0)).r) * _GroundRange.y - 0.06 - _Ebb * (1.0 - lies);
    [branch] if (lies > 0.0)
    {
        // Pools wear the edges of the spaces ragged. The top stays nearly level: height is the root of how much there is, and
        // ShinFog.cginc squares it again for how dense it is.
        float pools = ShinPools(xz, time);
        float much = lerp(lerp(_Hollows, 0.7, near), 1.0, pools) * saturate(lies * 1.6 - 0.6 * (1.0 - pools)) * lerp(0.85, 1.1, cover.y);

        // Heavy fog settles in hollows, leaves the tops thin, banks up against slopes it runs into and is thin behind them.
        float2 hill = tex2Dlod(_HillTex, float4(uv, 0, 0)).ba;
        much *= lerp(1.0, hill.y, _Hills) * (1.0 + _Surge * lerp(0.35, 1.0, near) * ShinSurge(from, r, hill.x / max(_Speed, 0.01), time));
        top = min(_Depth * lerp(1.0, _FootDepth, near) * sqrt(max(much, 0.0)), 0.66);      // no higher than ShinFog's "Nothing stands higher" allows for
    }
    // The blanket runs down into the pool without a seam.
    float blend = saturate(0.5 + (pool - top) / 0.3);
    top = min(lerp(top, max(pool, 0.0), blend) + (pool > -0.3 ? 0.15 * blend * (1.0 - blend) : 0.0), 1.0);

    return float4(top, lace, 0, 1);
}
#endif
