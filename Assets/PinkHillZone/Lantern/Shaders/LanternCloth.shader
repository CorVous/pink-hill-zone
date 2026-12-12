// Pink Hill Zone lantern cloth: the glowing cloth behind the lantern's lace. The painted map holds the colour of the light,
// the weave, the lamps behind it and the shadows of the lace. It looks brightest where you look straight through to the middle.
Shader "PinkHillZone/LanternCloth"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Light through the cloth", 2D) = "white" {}
        [NoScaleOffset] _WeaveTex ("Cloth weave close up (grey, 0.5 neutral)", 2D) = "gray" {}
        _WeaveScale ("Weave repeats around and up", Vector) = (56, 60, 0, 0)
        _Weave ("Weave strength", Range(0, 2)) = 1
        [HDR] _Color ("Colour x brightness outside", Color) = (1.5, 1.4, 1.25, 1)
        [HDR] _InsideColor ("Colour x brightness inside", Color) = (1.0, 0.95, 0.9, 1)
        _Core ("Brighter towards the middle", Range(0, 2)) = 0.7
        [HDR] _CoreColor ("Middle colour", Color) = (1, 0.9, 0.62, 1)
        [Header(Glow of the bulb through the cloth)]
        [HDR] _BulbColor ("Bulb glow (black = off)", Color) = (0, 0, 0, 1)
        _Bulb ("Bulb: foot, top, width x, softness in metres", Vector) = (1.3, 83, 1, 2.5)
        _Breath ("Slow flicker", Range(0, 0.2)) = 0.03
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            sampler2D _MainTex, _WeaveTex;
            float4 _WeaveScale;
            half _Weave;
            half4 _Color, _InsideColor, _CoreColor, _BulbColor;
            float4 _Bulb;
            half _Core, _Breath;
            static const half bulbRadius[13] = { 4.17, 2.88, 2.37, 2.25, 2.24, 2.75, 4.44, 6.88, 8.58, 8.89, 7.69, 4.56, 0.20 };  // the lantern's own outline, narrow at the neck and half as wide as the lantern at the belly
            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 side : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; float3 n : TEXCOORD1; float3 v : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            v2f vert(appdata i)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(i.vertex);
                o.uv = float3(i.uv, i.side.y);
                o.n = UnityObjectToWorldNormal(i.normal);
                o.v = _WorldSpaceCameraPos - mul(unity_ObjectToWorld, i.vertex).xyz;
                return o;
            }
            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 c = tex2D(_MainTex, i.uv.xy).rgb;
                c *= max(0, lerp(1, tex2D(_WeaveTex, i.uv.xy * _WeaveScale.xy).r * 4.67, _Weave));
                half f = saturate(dot(normalize(i.n), normalize(i.v)));
                half height = smoothstep(0.22, 0.6, i.uv.y);
                half3 outside = c * _Color.rgb * (0.75 + 0.35 * f) + c * _CoreColor.rgb * _Core * f * f * height;
                // how close the line of sight passes to the bulb in the middle, which stands upright through the whole lantern
                float3 foot = mul(unity_ObjectToWorld, float4(0, _Bulb.x, 0, 1)).xyz, eye = _WorldSpaceCameraPos, dir = -normalize(i.v);
                float along = max(0, dot(foot.xz - eye.xz, dir.xz) / max(dot(dir.xz, dir.xz), 1e-3));
                float3 near = eye + dir * along;
                float up = (near.y - foot.y) / (_Bulb.y - _Bulb.x), k = saturate(up) * 12;
                int k0 = min((int)k, 11);
                half radius = lerp(bulbRadius[k0], bulbRadius[k0 + 1], k - k0) * _Bulb.z;
                float miss = max(0, length(near.xz - foot.xz) - radius) + max(0, abs(up - 0.5) - 0.5) * (_Bulb.y - _Bulb.x);
                half bulb = exp(-miss * miss / (_Bulb.w * _Bulb.w)) + 0.35 * exp(-miss / (_Bulb.w * 1.8));
                outside += (0.35 + c) * _BulbColor.rgb * bulb;
                half3 inside = c * _InsideColor.rgb * lerp(1.3, 0.9, height) * lerp(1, 0.8, smoothstep(0.71, 0.8, i.uv.y));  // dimmer round the lookout so the bulb stands out
                half breath = 1 + _Breath * sin(_Time.y * 0.6 + i.uv.y * 4) * sin(_Time.y * 0.23);
                return half4(lerp(outside, inside, step(0.5, i.uv.z)) * breath, 1);
            }
            ENDCG
        }
    }
    FallBack "VertexLit"
}
