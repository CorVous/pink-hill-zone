// Pink Hill Zone hill colour, as PinkHillZone/HillsSoft computes it (painted tint map, calmed saturation,
// broad tonal and warm/cool drifts). Used by PinkHillZone/GroundPile so the pile takes exactly the colour
// of the ground it grows on. Keep in step with HillsSoft's colour block.
// The tint map sample itself is baked into the pile mesh (it lives in the hills' own UVs).

#ifndef PHZ_HILL_TINT
#define PHZ_HILL_TINT

fixed4 _Color;
half4 _WarmTint, _CoolTint;
float _Saturation, _Brightness, _DriftScale, _DriftAmount;

float htHash(float2 p)
{
    float3 p3 = frac(float3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return frac((p3.x + p3.y) * p3.z);
}

float htNoise(float2 x)
{
    float2 i = floor(x), f = frac(x);
    float2 u = f * f * (3 - 2 * f);
    float a = htHash(i), b = htHash(i + float2(1, 0)), c = htHash(i + float2(0, 1)), d = htHash(i + float2(1, 1));
    return a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y;
}

// Same octave scheme as HillsSoft's fbmD (value part only).
float htFbm(float2 x)
{
    float sum = 0, amp = 0.5, freq = 1, norm = 0;
    for (int o = 0; o < 3; o++)
    {
        sum += htNoise(x * freq + o * 17.3) * amp;
        norm += amp; amp *= 0.5; freq *= 2.03;
    }
    return sum / norm;
}

// texRgb: the hills' tint map sampled at this point (linear). w: world xz.
float3 HillTint(float3 texRgb, float2 w)
{
    float3 tint = texRgb * _Color.rgb;
    float lum = dot(tint, float3(0.299, 0.587, 0.114));
    tint = lerp(lum.xxx, tint, _Saturation) * _Brightness;
    float drift = htFbm(w / _DriftScale);
    tint *= 1 + (drift - 0.5) * 2 * _DriftAmount;
    float hue = smoothstep(0.25, 0.75, htFbm(w / (_DriftScale * 2.7) + 41.0));
    tint *= lerp(_CoolTint.rgb, _WarmTint.rgb, hue);
    return tint;
}

#endif
