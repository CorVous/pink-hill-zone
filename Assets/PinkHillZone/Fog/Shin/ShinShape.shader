// Pink Hill Zone shin fog: draws the map of its shape (ShinShape.cginc has the method). The settings from "Cell tiling" to "Terrain" are
// copies of RollingFog.mat's, so that both fogs have the same spaces.
Shader "PinkHillZone/ShinShape"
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
        _Depth ("Height where it is thickest (m)", Range(0.1, 2)) = 0.48
        _Full ("Rolling fog cover at which it is at full height", Range(0.05, 1)) = 0.35
        _Hollows ("Least vapour (share of the most)", Range(0, 1)) = 0.09
        _BankSize ("Metres across the largest pools", Range(2, 60)) = 6
        [NoScaleOffset] _HillTex ("How it runs over the hills (FlowMap~)", 2D) = "black" {}
        _Speed ("Speed (times)", Range(0, 3)) = 1
        _Lasts ("Seconds each copy lasts", Range(4, 30)) = 10
        _Foot ("Where the column lands (xz), its radius (w)", Vector) = (0, 1.4, 0, 45)
        _FootDepth ("Times deeper at the column's foot", Range(1, 3)) = 1.5
        _FootReach ("Deeper and unbroken for about (m)", Range(10, 300)) = 70
        _Hills ("Gathers in hollows, thins on ridges", Range(0, 1)) = 0.4
        [NoScaleOffset] _GroundTex ("Height of the ground, 16 bit", 2D) = "black" {}
        [NoScaleOffset] _LevelTex ("Height of the fog where it lies level (FlowMap~)", 2D) = "black" {}
        _GroundRange ("Lowest height, and range (xy)", Vector) = (-40, 100, 0, 0)
        _Ebb ("Pools sink while a space passes over (m)", Range(0, 1)) = 0.35
        _Surge ("Gulps running outwards", Range(0, 1)) = 0.5
        _Turning ("How quickly pools change shape (turns per s)", Range(0, 0.1)) = 0.012
        _LaceSize ("Metres across the largest patches of light", Range(1, 60)) = 8
        _LaceDark ("How much light varies between them (doublings)", Range(0, 6)) = 3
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
            #define _BeforeTex _SelfTexture2D
            #define SHIN_SELF
            #include "ShinShape.cginc"

            float4 frag(v2f_customrendertexture i) : SV_Target
            {
                float2 uv = i.globalTexcoord.xy;
                return ShinShape(_TerrainRect.xy + uv * _TerrainRect.zw, uv, _Time.y + _DriftOffset);
            }
            ENDCG
        }
    }
}
