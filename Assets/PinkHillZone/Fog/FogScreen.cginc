// Pink Hill Zone: what the fogs share to stay steady in a headset.
//
// Grid. Fog is worked out at the points of a grid and blended in between. The points are fixed directions in the world, not
// places on the screen, so turning your head leaves every point, and everything between them, exactly where it was.
//
// Edges. The depth texture holds one depth per pixel, so fog stopped at that depth turns every outline against bright fog into
// stairs, whatever the anti-aliasing. On an outline, the fog in front of the near surface and in front of the far one are
// mixed by how much of the surroundings each takes up.
#ifndef PINKHILL_FOG_SCREEN
#define PINKHILL_FOG_SCREEN

// Where this direction is on the screen. False if it is further outside than "margin" (radians), so that nothing needs working out.
bool FogGridPoint(float3 dir, float margin, out float4 pos)
{
    float3 v = mul((float3x3)UNITY_MATRIX_V, dir);
    float4x4 p = UNITY_MATRIX_P;
    float3 side = float3(p[0][0], p[0][1], p[0][2]), up = float3(p[1][0], p[1][1], p[1][2]), ahead = float3(p[3][0], p[3][1], p[3][2]);
    float x = dot(side, v), y = dot(up, v), w = dot(ahead, v);
    pos = float4(x, y, UNITY_NEAR_CLIP_VALUE * w, w);
    float4 inside = float4((w + x) / length(ahead + side), (w - x) / length(ahead - side), (w + y) / length(ahead + up), (w - y) / length(ahead - up));
    return min(min(inside.x, inside.y), min(inside.z, inside.w)) > -margin;
}

float FogRawDepth(float2 uv)
{
    return SAMPLE_DEPTH_TEXTURE_LOD(_CameraDepthTexture, float4(uv, 0, 0));
}

// The depth here. On an outline, also the depths in front of and behind it, and how much of the surroundings the back one takes
// up; elsewhere that is 0. Raw depth runs straight across any flat surface, however steeply seen, so only a break in it counts.
float FogOutline(float2 uv, out float raw, out float rawFront, out float rawBack)
{
    float2 px = _ScreenParams.zw - 1.0;
    raw = FogRawDepth(uv);
    float4 s = float4(FogRawDepth(uv - float2(px.x, 0)), FogRawDepth(uv + float2(px.x, 0)), FogRawDepth(uv - float2(0, px.y)), FogRawDepth(uv + float2(0, px.y)));
    float lo = min(raw, min(min(s.x, s.y), min(s.z, s.w))), hi = max(raw, max(max(s.x, s.y), max(s.z, s.w)));
#if defined(UNITY_REVERSED_Z)
    rawFront = hi; rawBack = lo;
    float size = hi;
#else
    rawFront = lo; rawBack = hi;
    float size = 1.0 - lo;
#endif
    float behind = 0.0;
    [branch] if (max(abs(s.x + s.y - 2.0 * raw), abs(s.z + s.w - 2.0 * raw)) > size * 0.04)
    {
        float4 c = float4(FogRawDepth(uv - px), FogRawDepth(uv + px), FogRawDepth(uv + float2(px.x, -px.y)), FogRawDepth(uv + float2(-px.x, px.y)));
        float middle = (lo + hi) * 0.5;
        behind = dot(step(middle, s), 2.0 / 16.0) + dot(step(middle, c), 1.0 / 16.0) + step(middle, raw) * 4.0 / 16.0;
#if defined(UNITY_REVERSED_Z)
        behind = 1.0 - behind;
#endif
    }
    return behind;
}
#endif
