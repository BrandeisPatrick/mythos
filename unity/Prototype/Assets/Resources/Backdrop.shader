// The coloured ground behind a hero or a unit: two tones, slanted bands that drift slowly, a field of dots that thins out.
Shader "Mythos/Backdrop"
{
    Properties { _A("Deep",Vector)=(0,0,0,1) _B("Light",Vector)=(1,1,1,1) _C("Band",Vector)=(1,1,1,1) _D("Thin line",Vector)=(1,1,1,1) _Aspect("Aspect",Float)=1.78 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Background" } ZWrite Off Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Common.cginc"
            float4 _A, _B, _C, _D; float _Aspect;
            struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord.xy; return o; }
            float Band(float x, float a, float b) { float w = fwidth(x) * .8; return smoothstep(a - w, a + w, x) * (1 - smoothstep(b - w, b + w, x)); }
            float4 frag(V i) : SV_Target
            {
                float2 p = (i.uv - .5) * float2(_Aspect, 1); float3 c = lerp(_A.rgb, _B.rgb, saturate(i.uv.y * .9 + .12 - .55 * length(p - float2(-.15, .1))));
                float d = p.x * .94 + p.y * .34, t = _Clock * .012; c = lerp(c, _C.rgb, Band(d, -.46, .04) * _C.a); c = lerp(c, _D.rgb, max(Band(d, -.50, -.485), Band(d, .065, .073)) * _D.a); c = lerp(c, _B.rgb, Band(frac(d * 2.2 + t), .0, .10) * .10);
                float2 g = float2(p.x * .7071 + p.y * .7071, p.y * .7071 - p.x * .7071) * 46; float r = .46 * saturate(.75 - i.uv.y * 1.9 + p.x * .35), e = length(frac(g) - .5), w = fwidth(e); c = lerp(c, _D.rgb, (1 - smoothstep(r - w, r + w, e)) * step(.02, r) * .16); return float4(c, 1);
            }
            ENDCG
        }
    }
}
