// Pink Hill Zone: the rolling fog's shape seen from above, for its low version (RollingFogLow.shader). How much fog lies there (R), and how
// tall it stands there in layer heights (G). Its settings are copies of RollingFog.mat's.
Shader "PinkHillZone/RollingFogLowMap"
{
    Properties
    {
        _CellScale ("Cell tiling", Float) = 0.001
        _CellCut ("Gaps between cells", Float) = 0.371
        _CellSoft ("Cell edge softness", Float) = 0.371
        _CellWarp ("Shape warp", Float) = 0.513
        _CellDetail ("Edge fraying", Float) = 0.245
        _CellStretch ("Cell height tiling", Float) = 0.5
        _InvertCells ("Invert", Float) = 0
        _BankScale ("Bank tiling", Float) = 0.0035
        _OutSpeed ("Outward speed at the column's foot", Float) = 3.5
        [NoScaleOffset] _OutTex ("How it runs out over the hills", 2D) = "black" {}
        _NoiseMotion ("Noise movement", Float) = 1.5
        _SprayClear ("Makes way for the column's spray within (m)", Float) = 80
        _EdgeFade ("Map edge fade (m)", Float) = 13.6
        _DriftOffset ("Drift time offset (s)", Float) = 0
        _Centre ("Where the column lands", Vector) = (0, 1.4, 0, 25)
        _TerrainRect ("Terrain min XZ (xy), size XZ (zw)", Vector) = (-600, -600, 1200, 1200)
        _RidgeThin ("Fog left on ridges", Float) = 0.777
        _ValleyRange ("Valley pooling depth (m)", Float) = 30
        _BankAmount ("Bank lift", Float) = 2.38
        _Thickness ("Layer height (m)", Float) = 13.8
        _CascadeHeight ("Piled up at the column (m)", Float) = 14
        _CascadeReach ("Slopes down over (m)", Float) = 90
        _HeightTex ("Height (R) / Blurred height (G)", 2D) = "black" {}
        _NoiseTex ("Voronoi 3D noise", 3D) = "white" {}
    }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            CGPROGRAM
            #pragma vertex CustomRenderTextureVertexShader
            #pragma fragment frag
            #pragma target 5.0
            #include "UnityCustomRenderTexture.cginc"

            sampler3D _NoiseTex;
            sampler2D _HeightTex;
            float _RidgeThin, _ValleyRange, _BankAmount, _Thickness, _CascadeHeight, _CascadeReach;
            float4 _Centre, _TerrainRect;
            float _CellScale, _CellCut, _CellSoft, _CellWarp, _CellDetail, _CellStretch, _InvertCells;
            float _BankScale, _OutSpeed, _NoiseMotion, _SprayClear, _EdgeFade, _DriftOffset;
            #include "Assets/PinkHillZone/Fog/Blanket/BlanketCover.cginc"

            float4 frag(v2f_customrendertexture i) : SV_Target
            {
                float2 xz = _TerrainRect.xy + i.globalTexcoord.xy * _TerrainRect.zw;
                float time = _Time.y + _DriftOffset;
                float2 fog = BlanketCover(xz, time);
                float2 h = tex2Dlod(_HeightTex, float4((xz - _TerrainRect.xy) / _TerrainRect.zw, 0, 0)).rg;
                float ridge = lerp(_RidgeThin, 1.0, saturate((h.g - h.r) / _ValleyRange * 0.5 + 0.5));
                float cascade = exp(-max(length(xz - _Centre.xz) - _Centre.w, 0.0) / _CascadeReach);
                float pile = _CascadeHeight / _Thickness * cascade * cascade;
                return float4(fog.x, ridge * (0.35 + fog.y * fog.y * _BankAmount) + pile * (0.7 + 0.5 * fog.y), 0, 1);
            }
            ENDCG
        }
    }
}
