// The last touch on the picture: light that spills over, a little colour, darker corners.
Shader "Hidden/Mythos/Finish"
{
    Properties { _MainTex("",2D)="black"{} }
    CGINCLUDE
    #include "UnityCG.cginc"
    sampler2D _MainTex, _Bloom; float4 _MainTex_TexelSize, _Gain; float _Thr, _K, _Sat, _Vig, _Up, _Fade; float4 _FadeCol, _Gamma;
    float3 T(float2 uv) { return min(tex2D(_MainTex, uv).rgb, 12); }
    float4 Bright(v2f_img i) : SV_Target { float2 d = _MainTex_TexelSize.xy; float3 c = (T(i.uv + d * float2(-1,-1)) + T(i.uv + d * float2(1,-1)) + T(i.uv + d * float2(-1,1)) + T(i.uv + d)) * .25; float l = max(c.r, max(c.g, c.b)); return float4(min(c * max(0, l - _Thr) / max(l, .001), 4), 1); }
    float4 Down(v2f_img i) : SV_Target { float2 d = _MainTex_TexelSize.xy; return float4(T(i.uv) * .4 + (T(i.uv + d * float2(-1,-1)) + T(i.uv + d * float2(1,-1)) + T(i.uv + d * float2(-1,1)) + T(i.uv + d)) * .15, 1); }
    float4 Up(v2f_img i) : SV_Target { float2 d = _MainTex_TexelSize.xy; float3 c = T(i.uv) * 4 + (T(i.uv + d * float2(1,0)) + T(i.uv - d * float2(1,0)) + T(i.uv + d * float2(0,1)) + T(i.uv - d * float2(0,1))) * 2 + T(i.uv + d) + T(i.uv - d) + T(i.uv + d * float2(1,-1)) + T(i.uv + d * float2(-1,1)); return float4(c / 16 * _Up, 1); }
    float4 Last(v2f_img i) : SV_Target
    {
        float3 c = tex2D(_MainTex, i.uv).rgb + tex2D(_Bloom, i.uv).rgb * _K; c = pow(max(c * _Gain.rgb, 0), _Gamma.rgb); float l = dot(c, float3(.21,.72,.07)); c = max(0, lerp(l.xxx, c, _Sat));
        float2 q = i.uv - .5; c *= 1 - _Vig * smoothstep(.18, .62, dot(q, q) * 1.5); float3 x = max(0, c - .8); c = min(c, .8) + .2 * (1 - exp(-x / .2)) * step(1e-5, x); c = lerp(c, _FadeCol.rgb, _Fade);
        #ifdef UNITY_COLORSPACE_GAMMA
        c = float3(LinearToGammaSpaceExact(c.r), LinearToGammaSpaceExact(c.g), LinearToGammaSpaceExact(c.b));
        #endif
        return float4(c, 1);
    }
    ENDCG
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass { CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment Bright
            ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment Down
            ENDCG }
        Pass { Blend One One CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment Up
            ENDCG }
        Pass { CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment Last
            ENDCG }
    }
}
