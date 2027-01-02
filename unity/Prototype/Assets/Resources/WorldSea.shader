// The sea round the world: calm water that shows the sky, light over the shallows, a drawn line of foam along every shore.
Shader "Mythos/WorldSea"
{
    Properties { _Deep("Depth of the ground",2D)="black"{} _Box("Where the depth lies",Vector)=(0,0,1,1) }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+20" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma target 3.5
            #include "World.cginc"
            sampler2D _Deep; float4 _Box;
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; SHADOW_COORDS(1) };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex); o.wp = mul(unity_ObjectToWorld, v.vertex).xyz; TRANSFER_SHADOW(o); return o; }
            float W(float2 p, float s) { return tex2D(_NoiseTex, p * s + _Clock * float2(.006, .004)).r + tex2D(_NoiseTex, p * s * 1.37 - _Clock * float2(.005, .007)).r; }
            float4 frag(V i) : SV_Target
            {
                float2 p = i.wp.xz; float d0 = distance(i.wp, _WorldSpaceCameraPos), near = exp(-d0 / 140); float3 v = normalize(_WorldSpaceCameraPos - i.wp); float2 uv = (p - _Box.xy) * _Box.zw; float in_ = step(0, uv.x) * step(0, uv.y) * step(uv.x, 1) * step(uv.y, 1); float deep = lerp(14, tex2D(_Deep, uv).r, in_);
                float e = .6, h = W(p, .045), hx = W(p + float2(e, 0), .045), hy = W(p + float2(0, e), .045); float3 n = normalize(float3((h - hx) * 1.5 * (.25 + near), 1, (h - hy) * 1.5 * (.25 + near)));
                float3 sh_ = lerp(_WB.rgb, _WA.rgb, .35), deepc = lerp(_WC.rgb * .42, _WB.rgb * .30, .35), shal = sh_ * float3(.50, .86, .80); float t = saturate((deep + (h - 1) * .8) / 7.5); float3 c = lerp(shal, deepc, smoothstep(0, 1, t)); c = lerp(c, c * 1.16, smoothstep(1.06, 1.09, W(p, .012)) * .7);
                float3 r = reflect(-v, n); r.y = abs(r.y); float f = .03 + .75 * pow(1 - saturate(dot(n, v)), 4.2); float s = SHADOW_ATTENUATION(i); c *= lerp(.72, 1, s); c = lerp(c, SkyCol(r), f);
                float g = saturate(dot(r, _SunDir)); c += _SunCol.rgb * s * (smoothstep(.9975, .9985, g) * 1.2 + pow(g, 60) * .10) * (1 - .6 * _WLamp.a);
                float line_ = deep + (W(p, .09) - 1) * .9 + sin(_Clock * .7 + p.x * .05 + p.y * .04) * .10; float fo = smoothstep(.55, .42, line_) + smoothstep(.10, .03, abs(line_ - 1.15)) * .55 * step(.0, h - .86); c = lerp(c, (_SunCol.rgb * .6 + _WB.rgb * .5 + _WA.rgb * .25) * .8, saturate(fo) * .85 * in_ * saturate(1.3 - d0 / 700));
                c += Lamps(i.wp, float3(0, 1, 0)) * .12; c = Air(c, i.wp); return float4(lerp(c, SkyCol(float3(-v.x, 0, -v.z)), smoothstep(700, 2250, d0) * saturate(1.6 - _WorldSpaceCameraPos.y / 900)), 1);   // no edge between sea and sky
            }
            ENDCG
        }
    }
    Fallback "Diffuse"
}
