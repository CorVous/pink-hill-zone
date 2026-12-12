// Pink Hill Zone: the Lace Lantern is the island's sun.
// _SunDir with w = 0 is an ordinary sun (xyz is the way it shines). With w = 1, xyz is where the light comes from (world, metres).
#ifndef PINKHILL_LANTERN_SUN
#define PINKHILL_LANTERN_SUN
float3 PinkHillToSun(float3 worldPos, float4 sunDir)
{
    return normalize(sunDir.w > 0.5 ? sunDir.xyz - worldPos : -sunDir.xyz);
}
#endif
