// Pink Hill Zone: low fog lying on the rug in soft banks, shin deep, wherever the world's own fog lies and nowhere else.
//
// It is real volume: a ray leaps down to the layer, then walks through it, adding up how thick the vapour is and how much of the Lace
// Lantern's light reaches it there. Banks (a map drawn once a frame) set how high it stands; wisps (smooth 3D noise) feather it. Wisps
// smaller than a step are blurred away first, so there are no slices, no grain to hide them, and nothing that moves with the screen.
//
// Before including, define:
//   float BlanketGround(float2 xz)               height of the real ground
//   float2 BlanketSpot(float2 xz)                x whether fog may lie here: 0 in houses, 1 in the open. y how much of the Lace Lantern's
//                                                light gets past the trees
//   float2 BlanketMap(float2 xz)                 x how much of the world's fog lies here, y how high its banks stand
//   float BlanketWispAt(float3 p, float blur)    smooth tiling noise, 0 to 1, averaging 0.5. blur: size to leave out, in tiles
#ifndef PINKHILL_FOG_BLANKET
#define PINKHILL_FOG_BLANKET

float _Depth;        // How high the tallest banks stand (m)
float _Thickness;    // How quickly thick fog hides things (per metre)
float _Wisps;        // How far wisps feather the banks (m)
float _WispSize;     // Metres across one tile of wisps
float _Hollows;      // How high it still lies between banks, as a share of the tallest
float _Reach;        // Gone by this distance (m)
float _Curl;         // How much thicker and thinner wisps make it
float _Gloom;        // How quickly light is lost on its way down into a bank (per metre)
float _Blur;
static float3 _Adrift;   // set by the shader: how far the wisps have drifted (m)

#ifndef BLANKET_STEPS
#define BLANKET_STEPS 32
#endif
// Fewer steps means longer ones, so that the cheaper fog still reaches as far.
#ifndef BLANKET_COARSE
#define BLANKET_COARSE (32.0 / BLANKET_STEPS)
#endif
#define BLANKET_SLOPE 0.45       // Ground rarely climbs faster than this, so a ray can leap this far towards it
#define BLANKET_LOW_LIGHT 0.36   // The lantern is low: light crosses about three times as much fog as is straight above

float BlanketWisp(float3 p, float stride)
{
    // Two readings at unrelated sizes and angles, so the tile never shows.
    float3 q = (p - _Adrift) / _WispSize;
    q.y *= 1.6;
    float a = BlanketWispAt(q, stride / _WispSize);
    #ifdef BLANKET_LIGHT
    return 1.6 * (a - 0.5);
    #endif
    float3 r = float3(q.x * 0.766 - q.z * 0.643, q.y + 0.37, q.x * 0.643 + q.z * 0.766) * 0.437;
    return (a - 0.5) + 1.3 * (BlanketWispAt(r + _Adrift * 0.021, stride * 0.437 / _WispSize) - 0.5);
}

// Walks the ray as far as rayLen. Returns the fog's own light (rgb, already weighted by cover) and how much it covers (a).
float4 BlanketWalk(float3 origin, float3 dir, float rayLen, float3 lantern, float3 shade, float3 warm, float3 glow)
{
    float end = min(rayLen, _Reach);
    float along = length(dir.xz);
    float highest = _Depth + _Wisps * 0.7;
    float through = 1.0, t = 0.0, lastT = 0.0, last = 0.0, lastAbove = 0.0;
    float3 light = 0.0, lastLight = 0.0;

    float3 toLantern = normalize(lantern - origin);
    float towards = saturate(dot(dir, toLantern));
    towards *= towards;
    float3 direct = warm + glow * towards * towards;
    float2 side = normalize(toLantern.xz);

    for (int s = 0; s < BLANKET_STEPS; s++)
    {
        float3 p = origin + dir * t;
        float above = p.y - BlanketGround(p.xz);
        // Coming in from above, start exactly at the top of the layer, so that neighbouring rays take their steps at the same depths.
        bool arrives = s > 0 && lastAbove > highest && above < highest;
        if (arrives)
        {
            t = lerp(lastT, t, (lastAbove - highest) / (lastAbove - above));
            above = highest;
        }
        float stride = (0.22 + 0.055 * t) * BLANKET_COARSE;
        float thick = 0.0;
        float3 lit = lastLight;
        float spare = 0.0;      // empty air between here and the highest the fog could reach
        [branch] if (above < highest && !arrives)
        {
            float2 spot = BlanketSpot(p.xz);
            float2 map = BlanketMap(p.xz);
            float lies = map.x * spot.x;
            float stands = _Depth * lies * lerp(_Hollows, 1.0, map.y);
            spare = above - stands * 1.2 - _Wisps * lies * 0.45 - 0.05;
            [branch] if (lies > 0.004 && spare < 0.0)
            {
                // Wisps feather the upper half and leave the bottom whole: thinner between banks, never a hole.
                float curl = BlanketWisp(p, _Blur * stride);
                float wisp = curl * _Wisps * lies;
                wisp = max(wisp, -0.5 * stands);
                float under = stands + wisp - max(above, 0.0);          // metres below the top here
                float soft = 0.35 * stands + 0.12 + 0.35 * abs(dir.y) * stride;
                float q = saturate(under / soft + 0.35);
                thick = _Thickness * q * q * (3.0 - 2.0 * q) * saturate(lies * 1.6) * lerp(0.22, 1.0, map.y * map.y) * clamp(0.7 + _Curl * curl, 0.34, 1.0) * saturate(2.0 - 2.0 * t / _Reach);

                // Light comes in low from the lantern's side, so a higher bank that way puts this one in its shade.
                float2 next = p.xz + side * (1.4 + 0.02 * t);
                float before = _Depth * lies * lerp(_Hollows, 1.0, BlanketMap(next).y) + wisp;
                float buried = max(0.35 * under + 0.65 * (before - above), 0.0);
                float reaches = exp(-_Gloom * buried / BLANKET_LOW_LIGHT);
                lit = shade * lerp(0.75, 1.0, saturate(above / max(stands, 0.05))) + direct * (reaches * 0.9 + 0.1) * spot.y;
            }
        }
        if (s > 0)
        {
            float stays = exp(-0.5 * (last + thick) * (t - lastT));
            light += through * (1.0 - stays) * (last * lastLight + thick * lit) / max(last + thick, 1e-5);
            through *= stays;
        }
        if (t >= end || through < 0.03) break;

        lastT = t;
        last = thick;
        lastAbove = above;
        lastLight = lit;
        if (above > highest)
        {
            float closing = BLANKET_SLOPE * along - dir.y;
            if (closing <= 0.02) break;                        // climbing away faster than any hill
            // Never in past the top by more than a few centimetres: rays that went deeper would leave contour lines where the count changes.
            stride = (above - highest) / closing + min(0.5 * stride, 0.04 / max(-dir.y, 0.02));
        }
        else
        {
            stride = min(stride, 0.13 * BLANKET_COARSE / max(abs(dir.y), 0.02));
            // Over low fog, cross most of the empty air in one go.
            float closing = 0.25 * along - dir.y;
            if (closing > 0.02) stride = max(stride, 0.7 * spare / closing);
        }
        t = min(t + stride, end);
    }
    return float4(light, 1.0 - through);
}
#endif
