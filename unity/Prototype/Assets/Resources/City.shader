// The towers of the racing city: pearl shells with round windows, clear coloured plastic, liquid chrome, screens without letters. The grid is in metres.
Shader "Mythos/City"
{
    Properties { _Sort("Sort",Float)=0 _Col("First",Vector)=(1,1,1,1) _Col2("Second",Vector)=(0,0,0,1) _Col3("Third",Vector)=(0,0,0,1) _Cell("Cell and window",Vector)=(4,4,2,2) _Rad("Round",Float)=1 _On("Windows with light",Float)=.15 _Seed("Seed",Float)=0 _MainTex("Drawn front",2D)="white"{} }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" } Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Common.cginc"
            float4 _Col, _Col2, _Col3, _Cell; float _Sort, _Rad, _On, _Seed; sampler2D _MainTex;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; nointerpolation float s:TEXCOORD3; };
            V vert(I v) { V o; o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz; o.pos = UnityWorldToClipPos(o.wp); o.n = Turned(v.normal.xyz); o.uv = v.uv; o.s = v.color.r; return o; }
            float Hash(float3 p) { p = frac(p * float3(.1031,.1030,.0973)); p += dot(p, p.yxz + 33.33); return frac((p.x + p.y) * p.z); }
            float3 L(float3 a, float3 b, float x, float y, float t) { return lerp(a, b, saturate((t - x) / (y - x))); }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, v) < 0) n = -n; float nv = saturate(dot(n, v)); float3 alb, em = 0; float shine = .35, rough = .3;
                if (_Sort < .5)
                {
                    float2 g = i.uv / _Cell.xy, k = floor(g), q = abs(frac(g) - .5) * _Cell.xy; float2 d = max(0, q - (_Cell.zw / 2 - _Rad)); float e = length(d), w0 = max(.02, fwidth(e)); float far = saturate(fwidth(g.y) * 2.2 - .35);
                    float w = 1 - smoothstep(_Rad - w0, _Rad + w0, e), fr = (1 - smoothstep(_Rad + .22 - w0, _Rad + .22 + w0, e)) - w; float cov = _Cell.z * _Cell.w / (_Cell.x * _Cell.y); w = lerp(w, cov * .9, far); fr = lerp(saturate(fr), .1, far);
                    float side = pow(1 - pow(nv, .84), 1.5) * .95, h = Hash(float3(k, floor(i.s * 200))); float on = step(h, _On) * w * (1 - far) + far * _On * w;
                    float3 gl = lerp(_Col2.rgb, float3(.0116,.1144,.1384), frac(g.y)); alb = lerp(lerp(lerp(_Col.rgb, float3(.159,.323,.381), side), float3(.205,.323,.366), fr), lerp(gl, float3(.006,.05,.07), side), w); em = lerp(float3(1,.79,.48), float3(.274,.913,.716), step(h, _On * .5)) * (on * .9 + (1 - w) * .05); shine = lerp(.25, .7, w); rough = lerp(.34, .16, w);
                }
                else if (_Sort < 1.5)
                {
                    float f = 1 - pow(nv, .7); float3 c = L(_Col3.rgb, _Col.rgb, 0, .22, f); c = L(c, _Col2.rgb, .22, .62, f); c = L(c, float3(.521,.913,.791), .86, 1, f);
                    float y = frac(i.uv.y / _Cell.y), ww = fwidth(i.uv.y / _Cell.y); float fl = lerp(1 - smoothstep(.16 - ww, .16 + ww, y), .16, saturate(ww * 2.5 - .3)); c = lerp(c, float3(.89,1,.965), .42 * fl); c = lerp(c, float3(.93,1,.983), .55 * (1 - smoothstep(.13, .19, f))); alb = c; em = c * .1; shine = .9; rough = .1;
                }
                else if (_Sort < 2.5)
                {
                    float3 r = reflect(-v, n); float z = r.y * .5 + .5 + (tex2D(_NoiseTex, r.xz * .4).r - .5) * .16; float3 c = L(float3(.738,.863,.871), float3(.397,.564,.604), 0, .30, z); c = L(c, float3(.044,.127,.162), .30, .44, z); c = L(c, float3(.008,.034,.05), .44, .495, z); c = L(c, float3(.905,1,.973), .495, .52, z); c = L(c, float3(.521,.855,.791), .52, .62, z); c = L(c, float3(.114,.468,.527), .62, .80, z); c = L(c, float3(.812,.965,.939), .80, 1, z);
                    return float4(Air(c * .88, i.wp), 1);
                }
                else if (_Sort < 3.5)
                {
                    float a = sin(i.uv.x * .10 + _Seed * 2.1 + _Clock * .35), b = sin(i.uv.y * .13 + sin(i.uv.x * .07 + _Clock * .2) * 1.5 + _Seed - _Clock * .5), z = .5 + (a + b) * .25; float3 c = L(float3(.0044,.048,.069), float3(.0065,.165,.195), 0, .3, z); c = L(c, float3(.028,.546,.418), .3, .55, z); c = L(c, float3(.338,.871,.716), .55, .8, z); c = L(c, float3(.76,.965,.896), .8, 1, z);
                    return float4(Air(c * .9, i.wp), 1);
                }
                else if (_Sort < 4.5) { alb = _Col.rgb; }
                else { float3 t = LIN(tex2D(_MainTex, i.uv).rgb); float dark = 1 - saturate(dot(t, float3(.3,.5,.2)) * 1.6); alb = t * _Col.rgb; em = t * _On; shine = .2 + dark * .9; rough = lerp(.5, .14, dark); }
                float3 sky = texCUBElod(_EnvCube, float4(n, 6)).rgb * _EnvK; float3 c = alb * (sky * .95 + _SunCol.rgb * saturate(dot(n, _SunDir))) + em;
                float fr2 = .04 + (1 - rough - .04) * pow(1 - nv, 5); c += texCUBElod(_EnvCube, float4(reflect(-v, n), rough * 7)).rgb * _EnvK * fr2 * shine; c += _SunCol.rgb * pow(saturate(dot(n, normalize(v + _SunDir))), 120) * shine * .8;
                return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
    }
}
