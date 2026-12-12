// Pink Hill Zone lantern halo: the soft glow in the air round the lantern. One card that always faces the viewer, added over the sky.
// The fog column hides it where the column stands in front.
Shader "PinkHillZone/LanternHalo"
{
    Properties
    {
        [HDR] _Color ("Glow colour", Color) = (1, 0.86, 0.6, 1)
        _Size ("Half width, half height (m)", Vector) = (70, 85, 0, 0)
        _Falloff ("Falloff", Range(1, 8)) = 3
        _Pillar ("Fog column: where it lands (xyz), radius (w)", Vector) = (0, 1.4, 0, 25)
        _PillarFlare ("Fog column: wider at the foot (m)", Range(0, 40)) = 26
        _PillarSpray ("Fog column: spray thrown out to, height (m)", Vector) = (76, 46, 0, 0)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-400" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Blend One OneMinusSrcColor
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "../../Fog/FogPillar.cginc"
            float4 _Pillar;
            float _PillarFlare;
            float4 _PillarSpray;
            half4 _Color;
            float4 _Size;
            half _Falloff;
            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half near : TEXCOORD1; float3 world : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            v2f vert(appdata i)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 c = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
                float3 eye = _WorldSpaceCameraPos;
                #if defined(USING_STEREO_MATRICES)
                eye = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5;  // same card for both eyes
                #endif
                float3 f = eye - c;
                f.y = 0;                                 // stays upright, like the lantern
                float d = length(f);
                f /= max(d, 0.01);
                float3 r = float3(f.z, 0, -f.x);
                float2 q = i.uv * 2 - 1;
                o.world = c + r * q.x * _Size.x + float3(0, q.y * _Size.y, 0);
                o.pos = UnityWorldToClipPos(o.world);
                o.uv = q;
                o.near = smoothstep(24, 60, d);          // gone by the time you reach the door
                return o;
            }
            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half g = pow(saturate(1 - length(i.uv)), _Falloff) * i.near;
                float3 ray = i.world - _WorldSpaceCameraPos;
                float away = length(ray), pillarAt;
                float hides = PillarHides(_WorldSpaceCameraPos, ray / away, _Pillar.xyz, _Pillar.w, _PillarFlare, _PillarSpray.xy, pillarAt);
                if (pillarAt < away) g *= 1 - hides;
                g += (frac(52.9829189 * frac(dot(i.pos.xy, float2(0.06711056, 0.00583715)))) - 0.5) / 255;  // hides banding
                return half4(saturate(_Color.rgb * g), 1);
            }
            ENDCG
        }
    }
}
