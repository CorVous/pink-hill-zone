// Pink Hill Zone: the banks the low fog lies in. Big lazy drifts of very different sizes, longer along the wind than across it, bent by a
// slow warp so that no two look alike. Nothing here tiles.
#ifndef PINKHILL_BLANKET_BANKS
#define PINKHILL_BLANKET_BANKS

float _BankSize;      // Metres across the largest banks
float4 _Wind;         // Metres per second (xy)
float _Turning;       // How quickly banks change shape (turns per second)

// Smooth noise whose slopes turn slowly where they are, so the shapes change without sliding. Roughly -0.7 to 0.7.
float2 BankSlope(int2 c, float turn)
{
    uint h = (uint)c.x * 1597334677u ^ (uint)c.y * 3812015801u;
    h = (h ^ (h >> 15)) * 2246822519u; h ^= h >> 13;
    float a = (h & 0xffffu) * (6.2831853 / 65536.0) + turn * (0.6 + 0.8 * ((h >> 16) * (1.0 / 65536.0))) * 6.2831853;
    return float2(cos(a), sin(a));
}
float BankNoise(float2 p, float turn)
{
    float2 c = floor(p), f = p - c;
    int2 i = (int2)c;
    float2 s = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return lerp(lerp(dot(BankSlope(i, turn), f), dot(BankSlope(i + int2(1, 0), turn), f - float2(1, 0)), s.x),
                lerp(dot(BankSlope(i + int2(0, 1), turn), f - float2(0, 1)), dot(BankSlope(i + int2(1, 1), turn), f - float2(1, 1)), s.x), s.y);
}

// How high the banks stand, 0 in the hollows to 1 on the largest crests.
float BlanketBanks(float2 xz, float time)
{
    float2 along = normalize(_Wind.xy + float2(1e-4, 0)), across = float2(-along.y, along.x);
    float2 p = (xz - _Wind.xy * time) / _BankSize;
    p = float2(dot(p, along) * 0.55, dot(p, across));
    float turn = time * _Turning;
    p += 0.45 * float2(BankNoise(p * 0.7 + 17.3, turn * 0.5), BankNoise(p * 0.7 - 41.9, turn * 0.5));
    // Each size is turned and shifted, and no size is a whole multiple of another.
    float n = BankNoise(p, turn);
    p = float2(p.x * 0.8 - p.y * 0.6, p.x * 0.6 + p.y * 0.8);
    n += 0.7 * BankNoise(p * 2.13 + 7.7, turn * 1.4);
    p = float2(p.x * 0.8 - p.y * 0.6, p.x * 0.6 + p.y * 0.8);
    n += 0.48 * BankNoise(p * 4.71 - 23.1, turn * 2.0);
    p = float2(p.x * 0.8 - p.y * 0.6, p.x * 0.6 + p.y * 0.8);
    n += 0.26 * BankNoise(p * 9.37 + 3.9, turn * 2.8);
    return smoothstep(-0.6, 0.7, n);
}
#endif
