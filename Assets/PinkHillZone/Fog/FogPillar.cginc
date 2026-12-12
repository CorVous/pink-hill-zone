// Pink Hill Zone: where a line of sight runs into the fog column, for the fogs drawn after it. You can't see through the
// column, so fog that lies behind it must not be painted over it.
#ifndef PINKHILL_FOG_PILLAR
#define PINKHILL_FOG_PILLAR

#define FLARE_HEIGHT 70.0   // The column's foot narrows to about a third of its flare this far up (m)

float PillarRadius(float up, float radius, float flare)
{
    return radius + flare * exp(-max(up, 0.0) / FLARE_HEIGHT);
}

// The spray's heap at its foot narrows with height. Returns 0 above it.
float SprayRadius(float up, float2 spray)
{
    float h = max(up, 0.0) / max(spray.y * 0.62, 0.1);
    return h < 1.0 ? spray.x * (1.0 - 0.42 * h) * saturate((1.0 - h) * 5.0) : 0.0;
}

// Returns how much of what is behind the column and its spray (thrown out to x, height y) they hide (0 to 1), and how far away they are.
float PillarHides(float3 camera, float3 dir, float3 centre, float radius, float flare, float2 spray, out float far)
{
    float3 o = camera - centre;
    float a = max(dot(dir.xz, dir.xz), 1e-5);
    float closest = -dot(o.xz, dir.xz) / a;
    float up = o.y + dir.y * closest;
    float2 off = o.xz + dir.xz * closest;
    float miss = length(off), away = length(o.xz);

    float wide = PillarRadius(up, radius, flare);
    far = max(closest - sqrt(max(wide * wide - miss * miss, 0.0) / a) * 0.7, 0.0);
    float hides = 1.0 - smoothstep(0.65, 1.0, miss / wide);                                      // its ragged edge lets some through
    hides *= 1.0 - smoothstep(250.0, 420.0, up);                                                 // as does its top
    hides *= smoothstep(1.0, 1.4, away / PillarRadius(o.y, radius, flare));                      // nothing to hide from inside it

    float heap = SprayRadius(up, spray);
    if (heap > 1.0)
    {
        float sprayHides = (1.0 - smoothstep(0.55, 1.0, miss / heap)) * smoothstep(1.0, 1.25, away / spray.x);
        float sprayFar = max(closest - sqrt(max(heap * heap - miss * miss, 0.0) / a) * 0.75, 0.0);
        far = lerp(far, min(far, sprayFar), sprayHides);
        hides = max(hides, sprayHides);
    }
    return closest > 0.0 ? hides : 0.0;
}

#endif
