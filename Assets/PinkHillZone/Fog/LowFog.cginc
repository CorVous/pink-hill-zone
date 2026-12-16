// Pink Hill Zone: fog that lies low. A trial: it does nothing unless a material has _LOWFOG on.
// It is thickest up to a base height (world y) and thins exponentially above that, so valleys fill and hills stand out of it.
// How much of it a line of sight runs through has an exact answer, so it takes no steps and is worked out per pixel.
#ifndef PINKHILL_LOW_FOG
#define PINKHILL_LOW_FOG

float _LowDensity;  // Per metre, up to the base height
float _LowFalloff;  // How quickly it thins above that (per metre)
float _LowBase;     // The base height (world y, m)
float _LowFloor;    // None below this, so it doesn't hang under the island (world y, m)
float _LowReach;    // None further than this from the island's middle (m)

// All the fog in a column one metre square from the base height up to y (negative below it), for a density of 1.
float LowFogColumn(float y)
{
    float up = max(y, _LowFloor) - _LowBase;
    return up < 0.0 ? up : (1.0 - exp(-_LowFalloff * up)) / _LowFalloff;
}

// The fog between two distances along a ray (optical depth: exp(-this) is the share of light that gets through).
float LowFogBetween(float3 origin, float3 dir, float from, float to)
{
    // Only the stretch over the island. A ray that just touches the edge gets a stretch near 0, so the edge doesn't show as a line.
    float a = max(dot(dir.xz, dir.xz), 1e-6), b = dot(origin.xz, dir.xz);
    float disc = b * b - a * (dot(origin.xz, origin.xz) - _LowReach * _LowReach);
    if (disc <= 0.0) return 0.0;
    float root = sqrt(disc);
    from = max(from, (-b - root) / a);
    to = min(to, (root - b) / a);
    if (to <= from) return 0.0;

    float y0 = origin.y + dir.y * from, y1 = origin.y + dir.y * to, rise = y1 - y0;
    // A ray that hardly climbs has nearly the same density all along it. Dividing by its rise would magnify rounding errors.
    float mean;
    if (abs(rise) < 0.05)
    {
        float y = (y0 + y1) * 0.5;
        mean = y < _LowFloor ? 0.0 : exp(-_LowFalloff * max(y - _LowBase, 0.0));
    }
    else mean = (LowFogColumn(y1) - LowFogColumn(y0)) / rise;
    return _LowDensity * mean * (to - from);
}

#endif
