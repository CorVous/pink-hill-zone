// Pink Hill Zone: cheap light for the plants and buildings. The island has no realtime lights of its own: the light comes from the
// baked VRC Light Volume and the lantern, and is added as emission. Unity's Standard lighting would work out reflections and
// more for every pixel and then add almost nothing.
#ifndef PINKHILL_LIGHT
#define PINKHILL_LIGHT

// Only for lights people bring with them, such as a torch on an avatar.
half4 LightingPinkHill(SurfaceOutput s, half3 lightDir, half atten)
{
    return half4(s.Albedo * _LightColor0.rgb * (saturate(dot(s.Normal, lightDir)) * atten), s.Alpha);
}

// Light from the volume at a point, as one colour and the way it mostly comes from (longer = more one-sided). Half the size of the full set.
void PinkHillAmbient(float3 p, float3 normal, out float3 color, out float3 dir)
{
    float3 r, g, b;
    LightVolumeSH(p, color, r, g, b, 0, normal, 3);
    dir = (r + g + b) / max(color.r + color.g + color.b, 1e-4);
}

#ifdef PINKHILL_ISLAND_LIGHT
// The same from the island alone, for things that never stand in a house.
void PinkHillIslandAmbient(float3 p, float3 normal, out float3 color, out float3 dir)
{
    float3 r, g, b;
    IslandLightSH(p, color, r, g, b);
    dir = (r + g + b) / max(color.r + color.g + color.b, 1e-4);
}
#endif

// What a rough surface mirrors of the sky.
half3 PinkHillGloss(half3 ambient, half facing)
{
    half e = 1 - facing;
    half e2 = e * e;
    return ambient * (0.012 + 0.05 * e2 * e2 * e);
}
#endif
