// Pink Hill Zone: the rolling fog, not as tall. The same fog as RollingFog.shader with its height squeezed down: the same cells, banks,
// spaces, movement, colour and light. The rolling fog is worked out per vertex with long steps, which would miss a layer this thin, so this one
// walks each pixel's ray through the layer and reads the fog's shape from a small map (RollingFogLowMap.shader).
Shader "PinkHillZone/RollingFogLow"
{
    Properties
    {
        _Height ("How high it comes up (m)", Range(0.1, 20)) = 0.4
        _Opacity ("How well it hides the ground (1 is the same as the tall fog)", Range(0.2, 6)) = 1

        [Header(Same as the rolling fog)]
        _Color ("Fog colour", Color) = (1, 0.9657499, 0.88113207, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1.46
        _Density ("Density of the tall fog", Range(0, 0.5)) = 0.029
        _Thickness ("Layer height of the tall fog (m)", Range(1, 60)) = 13.8
        _CellSoft ("Cell edge softness", Range(0.01, 1)) = 0.371
        _Centre ("Where the column lands (xyz), its radius (w)", Vector) = (0, 1.4, 0, 25)
        _PillarFlare ("How much wider the column is at its foot (m)", Range(0, 40)) = 26
        _PillarSpray ("The column's spray: thrown out to, height (m)", Vector) = (76, 46, 0, 0)

        [Header(Maps)]
        [NoScaleOffset] _MapTex ("How much fog (R), how tall (G)", 2D) = "black" {}
        [NoScaleOffset] _GroundTex ("Height of the ground, 16 bit", 2D) = "black" {}
        [NoScaleOffset] _GatherTex ("Where fog may lie (R)", 2D) = "white" {}
        _GroundRange ("Lowest height, and range (xy)", Vector) = (-40, 100, 0, 0)
        _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-499" "RenderType" = "Transparent" "IgnoreProjector" = "True" "ForceNoShadowCasting" = "True" }
        Cull Off ZWrite Off ZTest Always
        Blend One OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 5.0
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/IslandLight.cginc"
            #include "Packages/com.mochie.shaders/Common/Utilities.cginc" // DitherTo8Bit (MIT)
            #include "Assets/PinkHillZone/Fog/FogPillar.cginc"

            #define LOWFOG_STEPS 24
            #define LOWFOG_USUAL 1.2    // How many layer heights the tall fog's top usually stands at
            #define LOWFOG_TALLEST 3.1  // And at the very most
            #define LOWFOG_SLOPE 0.5    // Steepest ground a ray can meet, as height over distance

            sampler2D _MapTex, _GroundTex, _GatherTex;
            UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
            #include "Assets/PinkHillZone/Fog/FogScreen.cginc"
            float4 _TerrainRect, _GroundRange, _Color, _Centre, _PillarSpray;
            float _Height, _Opacity, _Brightness, _Density, _Thickness, _CellSoft, _PillarFlare;

            struct appdata { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos : SV_POSITION; float3 rayDir : TEXCOORD0; float4 screenPos : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 dir;
                sincos(v.vertex.x, dir.x, dir.z);
                dir.xz *= cos(v.vertex.y);
                dir.y = sin(v.vertex.y);
                if (!FogGridPoint(dir, v.vertex.z * 2.0, o.pos)) { o.pos = asfloat(0x7fc00000); return o; }
                o.rayDir = dir;
                o.screenPos = ComputeScreenPos(o.pos);
                return o;
            }

            float4 MapUV(float2 xz) { return float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0); }
            float Ground(float2 xz) { return _GroundRange.x + _GroundRange.y * tex2Dlod(_GroundTex, MapUV(xz)).r; }

            // How much fog lies between the eye and a distance, and where the first of it is.
            float FogAlong(float3 origin, float3 dir, float end, out float first)
            {
                // The tall fog is half gone at half its top, so that is what the height setting means.
                float layer = _Height * 2.0 / LOWFOG_USUAL;
                float highest = layer * LOWFOG_TALLEST;
                float along = length(dir.xz);
                float sum = 0.0, t = 0.0, lastT = 0.0, last = 0.0, lastAbove = 0.0;
                first = -1.0;
                for (int s = 0; s < LOWFOG_STEPS; s++)
                {
                    float3 p = origin + dir * t;
                    float above = p.y - Ground(p.xz);
                    // Coming in from above, start exactly at the top, so that neighbouring rays step at the same depths.
                    bool arrives = s > 0 && lastAbove > highest && above < highest;
                    if (arrives) { t = lerp(lastT, t, (lastAbove - highest) / (lastAbove - above)); above = highest; }
                    float thick = 0.0, top = highest;
                    [branch] if (above < highest && !arrives)
                    {
                        float4 uv = MapUV(p.xz);
                        float2 map = tex2Dlod(_MapTex, uv).rg;
                        top = layer * map.y;
                        float body = 1.0 - smoothstep(0.0, top, above);
                        [branch] if (body > 0.0 && map.x > 0.0)
                        {
                            float rise = 1.0 - sqrt(max(1.0 - (1.0 - body) * (1.0 - body), 0.0));
                            thick = body * saturate(map.x - rise * 0.3 / _CellSoft) * tex2Dlod(_GatherTex, uv).r;
                            if (first < 0.0) first = t;
                        }
                    }
                    sum += (last + thick) * 0.5 * (t - lastT);
                    if (t >= end) break;
                    lastT = t; last = thick; lastAbove = above;
                    float stride;
                    float closing = LOWFOG_SLOPE * along - dir.y;
                    if (above > highest)
                    {
                        if (closing <= 0.02) break;             // climbing away faster than any hill
                        stride = (above - highest) / closing + 0.04 * layer / max(-dir.y, 0.02);
                    }
                    else
                    {
                        stride = min(layer * 0.8 + 0.09 * t, 0.22 * layer / max(abs(dir.y), 0.02));
                        if (above > top && closing > 0.02) stride = max(stride, 0.7 * (above - top) / closing);
                    }
                    t = min(t + stride, end);
                }
                // Out of steps before reaching the ground: add the fog lying where the ray ends, from how steeply it comes down to it.
                [branch] if (t < end && end < 1190.0)
                {
                    float3 p = origin + dir * end;
                    float4 uv = MapUV(p.xz);
                    float2 map = tex2Dlod(_MapTex, uv).rg;
                    float top = layer * map.y, left = end - lastT;
                    float low = max(p.y - Ground(p.xz), 0.0);
                    [branch] if (low < top && map.x > 0.0)
                    {
                        float back = min(left, 1.0 + 0.04 * end);
                        float3 q = p - dir * back;
                        float through = min((top - low) * back / max(q.y - Ground(q.xz) - low, 0.001), left);
                        sum += 0.45 * through * (1.0 - low / top) * map.x * tex2Dlod(_GatherTex, uv).r;
                        if (first < 0.0) first = end;
                    }
                }
                // Squeezed down it has to be denser to hide as much.
                return sum * _Density * _Opacity * _Thickness / layer;
            }

            float4 FogUpTo(float3 dir, float rayLen)
            {
                float first;
                float sum = FogAlong(_WorldSpaceCameraPos, dir, min(rayLen, 1200.0), first);
                float4 fog = 0.0;
                [branch] if (sum > 0.001)
                {
                    float3 p = _WorldSpaceCameraPos + dir * first + float3(0, 4, 0);
                    float3 light = LightVolumesEnabled() > 0.5 ? IslandLightL0(p) : UNITY_LIGHTMODEL_AMBIENT.rgb;
                    fog.a = 1.0 - exp(-sum);
                    fog.rgb = light * _Color.rgb * _Brightness * fog.a;
                }
                return fog;
            }

            float4 FogBefore(float3 dir, float raw)
            {
                float rayLen = raw <= 0.0 ? 1e6 : LinearEyeDepth(raw) / max(dot(dir, -UNITY_MATRIX_V[2].xyz), 0.001);
                float pillarAt;
                float hides = PillarHides(_WorldSpaceCameraPos, dir, _Centre.xyz, _Centre.w, _PillarFlare, _PillarSpray.xy, pillarAt);
                float4 fog = FogUpTo(dir, rayLen);
                [branch] if (hides > 0.0 && pillarAt < rayLen) fog = lerp(fog, FogUpTo(dir, pillarAt), hides);
                return fog;
            }

            float4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 dir = normalize(i.rayDir);
                float raw, front, back;
                float behind = FogOutline(i.screenPos.xy / i.screenPos.w, raw, front, back);
                if (abs(raw - 0.2158) < 0.0005) return 0.0;     // no depth texture, see RollingFog
                float4 fog = FogBefore(dir, behind > 0.0 ? front : raw);
                [branch] if (behind > 0.0) fog = lerp(fog, FogBefore(dir, back), behind);
                return float4(DitherTo8Bit(fog.rgb, i.pos.xy), fog.a);
            }
            ENDCG
        }
    }
    FallBack Off
}
