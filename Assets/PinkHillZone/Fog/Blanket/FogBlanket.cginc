// Pink Hill Zone: a blanket of fog lying on the rug, ankle to waist deep, in puffs with gaps between them.
//
// It is a height field: the real ground plus a puffy thickness. Rays jump down to it, then cross it in a few steps. Between two steps
// the height within the fog is taken as a straight line, and the fog along that line is worked out exactly, so there are no slices
// to hide with noise. Nothing here knows about the screen, so it stays put when a head turns and is the same for both eyes.
//
// Before including, define:
//   float2 BlanketSpot(float2 xz)               x height of the real ground, y how much fog gathers here: 0 none (houses), 0.15 to 1 clearings to banks
//   float BlanketLit(float2 xz)                 how much light from the Lace Lantern reaches the top of the fog
//   float BlanketNoise(float3 p)                tiling cells, 4 to a tile, averaging BLANKET_NOISE_MEAN
#ifndef PINKHILL_FOG_BLANKET
#define PINKHILL_FOG_BLANKET

float _Depth;        // Thickest the fog gets (m)
float _Thickness;    // How quickly it hides things (per metre)
float _Cover;        // Share of the ground under it
float _PuffSize;     // Metres across
float _Soft;         // Softness of the puffs' edges
static float _Churn;   // set by the shader: How far the puffs have rolled
static float2 _Drift;  // set by the shader: How far they have drifted (m)
float _Reach;        // Gone by this distance (m)

#define BLANKET_STEPS 14
#define BLANKET_SLOPE 0.45       // Ground rarely climbs faster than this, so a ray can jump this far towards it
#define BLANKET_NOISE_MEAN 0.544
#define BLANKET_WISP 0.04        // Thinnest fog worked out (m)

// How thick the fog is, where "gathers" of it does: rounded puffs, with small ones fraying them nearby. Once puffs are smaller than
// a step they blur into their average.
float BlanketPuffs(float gathers, float puff, float bits)
{
    float room = _Cover * 1.6 - 1.05 + gathers * 0.8 - (puff - BLANKET_NOISE_MEAN) * 0.9 - (bits - BLANKET_NOISE_MEAN) * 0.35;
    float fill = saturate(room / _Soft);
    return _Depth * saturate(gathers * 8.0) * fill * (2.0 - fill) * saturate(1.15 - 0.6 * puff - 0.25 * bits);
}

float BlanketPuff(float2 p, float dist)
{
    float far = saturate(dist / (_PuffSize * 45.0) - 0.5);
    return far < 1.0 ? lerp(BlanketNoise(float3(p.x, _Churn, p.y)), BLANKET_NOISE_MEAN, far) : BLANKET_NOISE_MEAN;
}

float BlanketTop(float2 xz, float gathers, float dist)
{
    float2 p = (xz - _Drift) / (_PuffSize * 4.0);
    float far = saturate(dist / (_PuffSize * 8.0) - 0.4);
    float bits = far < 1.0 ? lerp(BlanketNoise(float3(p.x * 2.7 + 0.37, _Churn * 1.6, p.y * 2.7)), BLANKET_NOISE_MEAN, far) : BLANKET_NOISE_MEAN;
    return BlanketPuffs(gathers, BlanketPuff(p, dist), bits);
}

// Fog from the ground up to a share "u" of its thickness. Solid below, fading to nothing at the top; inside the ground it carries on.
float BlanketBelow(float u)
{
    float q = saturate(u);
    return min(u, 0.0) + q - q * q * q + 0.5 * q * q * q * q;
}

// How much fog a ray crosses going from u0 to u1, as a share of what it would if it were solid all the way.
float BlanketShare(float u0, float u1)
{
    float d = u1 - u0;
    float q = saturate(0.5 * (u0 + u1));
    if (abs(d) < 0.001) return 1.0 - q * q * (3.0 - 2.0 * q);
    return (BlanketBelow(u1) - BlanketBelow(u0)) / d;
}

// Walks the ray as far as rayLen. Returns how much light gets through. "seen" is how far away the fog that shows is, and "steps"
// how many were taken.
float BlanketMarch(float3 origin, float3 dir, float rayLen, out float seen, out float steps)
{
    float end = min(rayLen, _Reach);
    float along = length(dir.xz);
    float through = 1.0, weight = 0.0;
    float t = 0.0, lastT = 0.0, lastAbove = 0.0, lastTop = 0.0;
    seen = 0.0;
    steps = 0.0;
    for (int s = 0; s < BLANKET_STEPS; s++)
    {
        steps += 1.0;
        float3 p = origin + dir * t;
        float2 spot = BlanketSpot(p.xz);
        float above = p.y - spot.x;
        float top = above < _Depth ? BlanketTop(p.xz, spot.y, t) : 0.0;
        if (s > 0)
        {
            // Outside the fog there is no thickness to go by, so it has the same as the other end.
            float a = lastAbove < _Depth ? lastTop : top;
            float b = above < _Depth ? top : lastTop;
            float thick = max(0.5 * (a + b), BLANKET_WISP);
            float u0 = lastAbove / thick, u1 = above / thick;
            float middle = 0.5 * (t + lastT);
            // Thin wisps are see-through as well as low, and it all fades out well before the last step allowed.
            float solid = _Thickness * saturate(0.5 * (a + b) / (0.3 * _Depth)) * saturate(2.0 - 2.0 * middle / _Reach);
            float stays = exp(-solid * (t - lastT) * BlanketShare(u0, u1));
            // Where in the stretch the ray meets the top of the fog, if it does
            float from = u0 > 1.0 ? saturate((u0 - 1.0) / max(u0 - u1, 0.0001)) : 0.0;
            float share = through * (1.0 - stays);
            seen += share * min(lerp(lastT, t, from) + 0.5 / _Thickness, t);
            weight += share;
            through *= stays;
        }
        if (t >= end || through < 0.02) break;

        lastT = t;
        lastAbove = above;
        lastTop = top;
        float stride = 0.25 + 0.07 * t;
        if (above > _Depth)
        {
            float closing = BLANKET_SLOPE * along - dir.y;
            if (closing <= 0.02) break;                       // climbing away faster than any hill
            stride = max((above - _Depth) / closing, stride) + 0.1;
        }
        t += stride;
        if (s == BLANKET_STEPS - 2) t = rayLen < _Reach ? end : t; // Out of steps: the rest in one
        t = min(t, end);
    }
    seen = weight > 0.0001 ? seen / weight : 0.0;
    return through;
}

// Colour of the fog at p. "shade" and "warm" are its light away from the Lace Lantern and from it.
float3 BlanketLight(float3 p, float3 dir, float dist, float3 toLantern, float3 shade, float3 warm, float glow, float relief)
{
    float2 side = normalize(toLantern.xz);
    // Puffs are brighter on the side the lantern is on: is the fog lower that way?
    float reach = 0.5 + 0.03 * dist;
    float2 at = (p.xz - _Drift) / (_PuffSize * 4.0);
    float rise = (BlanketPuff(at + side * reach / (_PuffSize * 4.0), dist) - BlanketPuff(at, dist)) / sqrt(reach);
    float facing = saturate(0.55 + rise * relief);
    float towards = saturate(dot(dir, toLantern));
    float through = towards * towards;
    through *= through;
    through *= through;
    return shade * (0.8 + 0.2 * facing) + warm * BlanketLit(p.xz) * (facing + glow * through);
}
#endif
