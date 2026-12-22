// Draws where the world's fog lies (BlanketCover.cginc) and the banks the low fog stands in (BlanketBanks.cginc) into a map of the island
// once a frame, for FogBlanket.shader to read. 1024 x 1024 is a point every 1.2 m; the smallest banks are about 2 m.
// The settings below must be those of RollingFog.mat.
Shader "PinkHillZone/BlanketCover"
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
        _BankSize ("Largest banks (m)", Float) = 20
        _Wind ("Wind (m/s)", Vector) = (0.22, 0.12, 0, 0)
        _Turning ("Turning", Float) = 0.004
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
            float4 _Centre, _TerrainRect;
            float _CellScale, _CellCut, _CellSoft, _CellWarp, _CellDetail, _CellStretch, _InvertCells;
            float _BankScale, _OutSpeed, _NoiseMotion, _SprayClear, _EdgeFade, _DriftOffset;
            #include "BlanketCover.cginc"
            #include "BlanketBanks.cginc"

            float4 frag(v2f_customrendertexture i) : SV_Target
            {
                float2 xz = _TerrainRect.xy + i.globalTexcoord.xy * _TerrainRect.zw;
                float time = _Time.y + _DriftOffset;
                float cover = BlanketCover(xz, time).x;
                return float4(cover * (2.0 - cover), BlanketBanks(xz, time), 0, 1);
            }
            ENDCG
        }
    }
}
