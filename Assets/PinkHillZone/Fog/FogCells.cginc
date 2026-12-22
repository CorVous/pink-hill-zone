// Pink Hill Zone: the slow cells that decide where the fog lies and where the spaces between it are. Shared by the rolling fog and the
// blanket lying under it, so that the two always have the same spaces in the same places.
//
// Before including, declare: sampler3D _NoiseTex; float4 _TerrainRect; float _OutSpeed, _CellStretch, _CellScale, _CellWarp, _CellCut, _CellSoft, _CellDetail, _InvertCells;
#ifndef PINKHILL_FOG_CELLS
#define PINKHILL_FOG_CELLS

#define FOG_TOP_THINNING 0.3
#define FOG_NOISE_MOTION_RATE 0.006 // Noise coordinates per second at full movement
#define FOG_DETAIL_FREQUENCY 4.3    // Fine cells, relative to the main cells
#define FOG_DETAIL_MEAN 0.544       // Average value of the noise texture
#define FOG_FLOW_TIME 96.0          // Seconds each copy of the pattern flows outwards before the other takes over
#define FOG_NOISE_CELLS 4.0         // Roughly how many cells the noise has along one tile

#define FOG_FOOT 50.0                // m from the middle; the same as in tall_flow.py

// RG: which way the fog here left the column. B: how far it has come since (m), counted as if it had kept the speed it had at the foot, so
// it counts faster where the fog is slower. Both follow the way it took round the hills. Made by Shin/FlowMap~/tall_flow.py.
sampler2D _OutTex;

float3 FogOutwards(float2 xz) { return tex2Dlod(_OutTex, float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).rgb; }

// Where the fog here is found in the pattern: on flat ground, that far along that way. Moving the count along carries the pattern out from
// the column, quickly at first and slower as it spreads, and the map bends it round the hills. Nothing can spread outwards for ever without
// being stretched, so there are two copies of the pattern, and each starts again while the other one shows.
float2 Carried(float3 way, float phase)
{
    float come = way.z - _OutSpeed * FOG_FLOW_TIME * (phase - 0.5);
    return way.xy * (come < 0.0 ? FOG_FOOT * exp(come / FOG_FOOT) : FOG_FOOT * pow(1.0 + max(come, 0.0) * 1.5 / FOG_FOOT, 2.0 / 3.0));
}

// One copy of the cells. "q" is where it was read, for the fine cells.
float Cells(float2 at, float cellY, float churn, out float3 q)
{
    q = float3(at.x, cellY * _CellStretch, at.y) * _CellScale;

    // Moving through the 3D noise makes cells swell, shrink and rise where they are.
    q.y -= churn;

    // Voronoi distance fields are perfectly round. Pushing the lookup around with more
    // noise bends those circles into irregular shapes.
    if (_CellWarp > 0.001)
    {
        // Lower frequency than the cells, so shapes bend smoothly instead of folding into rings.
        // Both directions come from one read: green is a shuffled copy of red.
        // The warp's own slow drift is what makes the shapes roll about rather than just rise.
        float2 warp = tex3Dlod(_NoiseTex, float4(q * 0.53 + 0.31 + float3(0.6, 0.0, -0.45) * churn, 0)).rg - 0.5;
        q.xz += warp * _CellWarp * 0.5;
    }
    return tex3Dlod(_NoiseTex, float4(q, 0)).r;
}

// How much fog the cells leave at a place, 0 in the spaces between them to 1. placeA, placeB: the two copies (Carried), and how much of
// the second shows. topRise: how near the top of the fog, 0 at the ground.
float FogCells(float2 placeA, float2 placeB, float weightB, float keep, float cellY, float churn, float detailWeight, float topRise)
{
    float3 q = 0.0, qB;
    float cell = 0.0;
    if (weightB < 1.0) cell += Cells(placeA, cellY, churn, q) * (1.0 - weightB);
    if (weightB > 0.0)
    {
        cell += Cells(placeB, cellY, churn, qB) * weightB;
        if (weightB > 0.5) q = qB;
    }
    cell = FOG_DETAIL_MEAN + (cell - FOG_DETAIL_MEAN) * keep;
    detailWeight *= saturate(abs(weightB - 0.5) * 8.0);
    if (_InvertCells > 0.5) cell = 1.0 - cell;
    // Voronoi rises to a point where cells meet, and fog height would follow it up into
    // sharp peaks. Flattening the values above the fully dense point rounds them off.
    float capTop = _CellCut + _CellSoft;
    float capMix = saturate(0.5 + 0.5 * (capTop - cell) / max(_CellSoft, 0.0001));
    cell = lerp(capTop, cell, capMix) - _CellSoft * capMix * (1.0 - capMix);

    cell = saturate((cell - _CellCut - topRise * FOG_TOP_THINNING) / _CellSoft);
    if (cell <= 0.0) return 0.0;

    // Fine cells eat into the edges so they fray instead of ending in a clean line.
    if (_CellDetail > 0.001)
    {
        // Steps too long to catch these small cells would hit them erratically, which shows
        // as combs and spikes on distant fog, so they blend to their average instead.
        float detail = FOG_DETAIL_MEAN;
        if (detailWeight > 0.0)
            detail = lerp(detail, tex3Dlod(_NoiseTex, float4(q * FOG_DETAIL_FREQUENCY + 0.17, 0)).r, detailWeight);
        cell = saturate(cell - (1.0 - detail) * _CellDetail * (1.0 - cell * 0.5));
    }
    return cell;
}
#endif
