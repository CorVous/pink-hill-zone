// Temporary test shader: which piece, which triangle, which side, how far. Not part of the world.
Shader "Hidden/HoleID"
{
    CGINCLUDE
        #include "UnityCG.cginc"
        float _PieceId;
        struct v2f { float4 pos : SV_POSITION; float3 w : TEXCOORD0; };
        float4 Put(float3 w, float back) { w += normalize(w - _WorldSpaceCameraPos) * back; return mul(UNITY_MATRIX_VP, float4(w, 1)); }
        v2f vertF(float4 v : POSITION) { v2f o; o.w = mul(unity_ObjectToWorld, v).xyz; o.pos = Put(o.w, 0); return o; }
        v2f vertB(float4 v : POSITION) { v2f o; o.w = mul(unity_ObjectToWorld, v).xyz; o.pos = Put(o.w, 0.003); return o; }
        float4 fragF(v2f i, uint pid : SV_PrimitiveID) : SV_Target { return float4(_PieceId, (float)pid, -1, distance(i.w, _WorldSpaceCameraPos)); }
        float4 fragB(v2f i, uint pid : SV_PrimitiveID) : SV_Target { return float4(_PieceId, (float)pid, 1, distance(i.w, _WorldSpaceCameraPos)); }
    ENDCG
    SubShader {
        Pass { Cull Back CGPROGRAM
        #pragma vertex vertF
        #pragma fragment fragF
        #pragma target 4.0
        ENDCG }
        Pass { Cull Front CGPROGRAM
        #pragma vertex vertB
        #pragma fragment fragB
        #pragma target 4.0
        ENDCG }
    }
}
