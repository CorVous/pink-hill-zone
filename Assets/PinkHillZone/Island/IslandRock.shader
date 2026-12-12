// The underside of the Pink Hill Zone island: layered rock under a woven hem.
// The rock photo is laid on from the sides and from below by world position. The sun is baked in this world, so the
// shader adds it itself, as the forest's shaders do. Vertex colour: R = how open the spot is, G = 1 on the rug's hem.
// Ambient light comes from VRC Light Volumes (MIT).
Shader "PinkHillZone/IslandRock"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _MainTex ("Rock", 2D) = "white" {}
        [NoScaleOffset] [Normal] _BumpMap ("Rock normal", 2D) = "bump" {}
        _Tile ("Tile size (m)", Float) = 14
        _Bump ("Relief", Range(0, 2)) = 1
        [NoScaleOffset] _Backing ("Woven hem", 2D) = "gray" {}
        _HemTile ("Hem tile size (m)", Float) = 0.5
        _SunColor ("Sun", Color) = (0.783, 0.611, 0.533, 1)
        _SunDir ("Sun: way it shines (w 0) or where it is (w 1)", Vector) = (-0.49, -0.53, 0.69, 0)
        _Bounce ("Glow from below", Color) = (0.30, 0.17, 0.27, 1)
        _Deep ("Haze far down", Color) = (0.42, 0.29, 0.47, 1)
        _DeepRange ("Haze starts, full (m, height)", Vector) = (-60, -420, 0.75, 0)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+410" }      // after the ground, which hides most of it

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 5.0
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "Packages/red.sim.lightvolumes/Shaders/LightVolumes.cginc"
            #include "Assets/PinkHillZone/Lantern/Shaders/LanternSun.cginc"

            sampler2D _MainTex, _BumpMap, _Backing;
            float4 _Color, _SunColor, _SunDir, _Bounce, _Deep, _DeepRange;
            float _Tile, _Bump, _HemTile;

            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; fixed4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 world : TEXCOORD0;
                float3 normal : TEXCOORD1;
                float2 c : TEXCOORD2;
                half3 ambient : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert(appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.world = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.pos = UnityWorldToClipPos(o.world);
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.c = v.color.rg;
                // The volume ends under the hills, so light is read from near its floor.
                float3 p = float3(o.world.x, max(o.world.y, -26), o.world.z), L0, r, g, b;
                LightVolumeSH(p, L0, r, g, b);
                o.ambient = max(LightVolumeEvaluate(o.normal, L0, r, g, b), 0);
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 N = normalize(i.normal), k = pow(abs(N), 4);
                k.y *= 0.6;                                             // keep the layers running round the flanks
                k /= k.x + k.y + k.z;
                // Layers wander up and down a little, so they don't ring the island like a ruler.
                float3 p = i.world / _Tile;
                p.y += sin(p.x * 0.31 + 1.3) * 0.35 + sin(p.z * 0.27) * 0.35;
                float2 ux = p.zy, uy = p.xz, uz = p.xy + 0.5;
                float3 rock = tex2D(_MainTex, ux).rgb * k.x + tex2D(_MainTex, uy).rgb * k.y + tex2D(_MainTex, uz).rgb * k.z;
                // A second, much larger laying breaks up the repeat from afar.
                float3 big = tex2D(_MainTex, ux * 0.137).rgb * k.x + tex2D(_MainTex, uy * 0.137).rgb * k.y + tex2D(_MainTex, uz * 0.137).rgb * k.z;
                rock *= lerp(1, big / float3(0.305, 0.152, 0.195), 0.65);
                float3 nx = UnpackNormal(tex2D(_BumpMap, ux)), ny = UnpackNormal(tex2D(_BumpMap, uy)), nz = UnpackNormal(tex2D(_BumpMap, uz));
                float3 bump = float3(0, nx.y, nx.x) * k.x + float3(ny.x, 0, ny.y) * k.y + float3(nz.x, nz.y, 0) * k.z;
                N = normalize(N + bump * _Bump);

                float hem = step(0.5, i.c.y);
                float along = abs(N.x) > abs(N.z) ? i.world.z : i.world.x;
                float3 col = lerp(rock, tex2D(_Backing, float2(along, i.world.y) / _HemTile).rgb * float3(0.62, 0.48, 0.55), hem) * _Color.rgb;

                float open = i.c.x;
                float3 light = _SunColor.rgb * saturate(dot(N, PinkHillToSun(i.world, _SunDir))) * smoothstep(0.35, 0.8, open)
                             + i.ambient * open + _Bounce.rgb * saturate(0.5 - 0.5 * N.y) * open;
                col *= light;
                float deep = saturate((_DeepRange.x - i.world.y) / (_DeepRange.x - _DeepRange.y)) * _DeepRange.z;
                return half4(lerp(col, _Deep.rgb, deep), 1);
            }
            ENDCG
        }

        // Depth for the fog's depth texture.
        UsePass "Legacy Shaders/VertexLit/SHADOWCASTER"
    }
}
