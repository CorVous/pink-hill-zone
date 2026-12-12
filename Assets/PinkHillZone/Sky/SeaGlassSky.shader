// Pink Hill Zone sea-glass sky: frosted teal overhead, milky sea-glass in the middle, warm cream and a little pink at the horizon,
// slow soft clouds lit by the Lace Lantern, and a glow in the air in the lantern's direction.
Shader "PinkHillZone/SeaGlassSky"
{
    Properties
    {
        _Top ("Overhead", Color) = (0.227, 0.596, 0.659, 1)
        _Middle ("Middle", Color) = (0.518, 0.792, 0.784, 1)
        _Horizon ("Horizon", Color) = (0.969, 0.902, 0.816, 1)
        _Mist ("Just under the horizon", Color) = (0.965, 0.812, 0.776, 1)
        _Below ("Far below", Color) = (0.42, 0.66, 0.68, 1)
        _Exposure ("Brightness", Range(0, 3)) = 1

        [Header(Clouds)]
        [NoScaleOffset] _CloudTex ("Cloud noise (R shapes, G wisps)", 2D) = "black" {}
        _CloudLight ("Cloud lit side", Color) = (1, 0.957, 0.886, 1)
        _CloudShade ("Cloud shaded side", Color) = (0.70, 0.80, 0.82, 1)
        _CloudAmount ("Amount", Range(0, 1)) = 0.5
        _CloudSoft ("Softness", Range(0.02, 0.6)) = 0.28
        _CloudScale ("Tiling", Range(0.02, 0.6)) = 0.11
        _CloudDrift ("Drift (tiles per s)", Vector) = (0.0006, 0.0002, 0, 0)

        [Header(Glow round the lantern)]
        _LampPos ("Lantern bulb (world)", Vector) = (-314, 93.5, 134, 0)
        [HDR] _LampColor ("Glow colour", Color) = (1, 0.82, 0.5, 1)
        _LampGlow ("Glow strength", Range(0, 2)) = 0.45
    }
    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off
        ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"
            half4 _Top, _Middle, _Horizon, _Mist, _Below, _CloudLight, _CloudShade, _LampColor;
            half _Exposure, _CloudAmount, _CloudSoft, _CloudScale, _LampGlow;
            float4 _CloudDrift, _LampPos;
            sampler2D _CloudTex;
            struct appdata { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex);
                o.dir = mul((float3x3)unity_ObjectToWorld, v.vertex.xyz);
                return o;
            }
            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 d = normalize(i.dir);
                float y = d.y;
                half3 sky = lerp(_Horizon.rgb, _Middle.rgb, smoothstep(0.0, 0.30, y));
                sky = lerp(sky, _Top.rgb, smoothstep(0.16, 0.85, y));
                half3 under = lerp(_Mist.rgb, _Below.rgb, smoothstep(0.05, 0.75, -y));
                sky = lerp(under, sky, smoothstep(-0.06, 0.03, y));

                // the lantern lights the air around it
                float3 l = normalize(_LampPos.xyz - _WorldSpaceCameraPos);
                float towards = saturate(dot(d, l) * 0.5 + 0.5);
                half glow = pow(towards, 10) * 0.25 + pow(towards, 70) * 0.75;

                if (y > 0.015)
                {
                    float2 p = d.xz / (y + 0.16) * _CloudScale;
                    float2 t = _CloudDrift.xy * _Time.y;
                    float2 dx = ddx(p), dy = ddy(p);
                    float2 wisp = tex2Dgrad(_CloudTex, p * 2.7 + t * 1.9, dx * 2.7, dy * 2.7).rg;
                    float2 q = p + (wisp - 0.5) * 0.05;
                    float shape = tex2Dgrad(_CloudTex, q + t, dx, dy).r * 0.78 + wisp.g * 0.22;
                    // a second look a little nearer the lantern tells lit edge from shaded side
                    float2 step = normalize(l.xz + 1e-4) * 0.022;
                    float nearer = tex2Dgrad(_CloudTex, q + t + step, dx, dy).r * 0.78 + wisp.g * 0.22;
                    float cut = 1 - _CloudAmount;
                    float a = smoothstep(cut, cut + _CloudSoft, shape);
                    float lit = saturate(0.55 + (shape - nearer) * 5 - a * 0.22 + glow * 0.5);
                    half3 cloud = lerp(_CloudShade.rgb, _CloudLight.rgb, lit);
                    sky = lerp(sky, cloud, a * 0.85 * smoothstep(0.015, 0.2, y));
                }
                sky += _LampColor.rgb * glow * _LampGlow;
                sky *= _Exposure;
                sky += (frac(52.9829189 * frac(dot(i.pos.xy, float2(0.06711056, 0.00583715)))) - 0.5) / 255;   // hides banding
                return half4(sky, 1);
            }
            ENDCG
        }
    }
}
