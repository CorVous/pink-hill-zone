// Pink Hill Zone: the island's own light volume, read directly. LightVolumeSH goes through every volume in the list until one holds the
// point, and each group of houses in Thrum adds one. The fog, the ground and the forest only need the island's, which is always last in
// the list because its weight is the lowest. Include after LightVolumes.cginc. This leaves out point lights; the world has none.
#ifndef PINKHILL_ISLAND_LIGHT
#define PINKHILL_ISLAND_LIGHT
void IslandLightSH(float3 p, out float3 L0, out float3 L1r, out float3 L1g, out float3 L1b)
{
    L0 = 0; L1r = 0; L1g = 0; L1b = 0;
    [branch] if (LightVolumesEnabled() < 0.5 || _UdonLightVolumeCount < 1) LV_SampleLightProbe(L0, L1r, L1g, L1b);
    else
    {
        uint island = min((uint)_UdonLightVolumeCount, 32) - 1;
        LV_SampleVolume(island, LV_LocalFromVolume(island, p), L0, L1r, L1g, L1b);
    }
}

float3 IslandLightL0(float3 p)
{
    float3 L0, r, g, b;
    IslandLightSH(p, L0, r, g, b);
    return L0;
}
#endif
