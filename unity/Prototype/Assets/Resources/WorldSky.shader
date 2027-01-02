// The sky over the open world: three colours, drawn clouds in two steps, a sun, and stars with a moon at night.
Shader "Mythos/WorldSky"
{
    Properties { _Cloud("How many clouds",Float)=.5 }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "World.cginc"
            float _Cloud; float4 _CloudLit, _CloudDark; float4 _MoonDir;
            struct V { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex); o.d = v.vertex.xyz; return o; }
            float Puff(float2 p) { float2 w = float2(tex2D(_NoiseTex, p * .23 + _Clock * .0004).r, tex2D(_NoiseTex, p * .21 + 7.3).r) - .5; return tex2D(_NoiseTex, p * .5 + w * .35 + _Clock * .0011).r * .72 + tex2D(_NoiseTex, p * 1.7 - w * .2).r * .28; }
            float4 frag(V i) : SV_Target
            {
                float3 d = normalize(i.d), c = SkyCol(d); float night = _WLamp.a;
                float s = dot(d, _SunDir); c += _SunCol.rgb * (1 - night) * (smoothstep(.9994, .9997, s) * 2.2 + pow(saturate(s), 220) * .30 + pow(saturate(s), 12) * .07);
                if (night > .01) { float3 q = floor(d * 260); float h = frac(sin(dot(q, float3(12.99, 78.2, 37.7))) * 43758.5), r = length(frac(d * 260) - .5); c += step(.9982, h) * smoothstep(.34, .0, r) * night * (.35 + .65 * frac(h * 917)) * saturate(d.y * 3) * 1.1; float m = dot(d, normalize(_MoonDir.xyz)); c += float3(.80, .78, 1) * night * (smoothstep(.9990, .9992, m) * .95 * (1 - .22 * smoothstep(.35, .6, tex2D(_NoiseTex, d.xy * 11).r)) + pow(saturate(m), 90) * .10); }
                if (d.y > .015)
                {
                    float2 p = d.xz / (d.y + .16) * .55; float k = Puff(p), e = lerp(.72, .40, _Cloud), a = smoothstep(e, e + .035, k), low = smoothstep(e + .035, e + .10, Puff(p + normalize(_SunDir.xz + 1e-4) * .09)); float3 w = lerp(_CloudLit.rgb, _CloudDark.rgb, low); c = lerp(c, w, a * smoothstep(.015, .14, d.y) * _CloudLit.a);
                }
                return float4(c, 1);
            }
            ENDCG
        }
    }
}
