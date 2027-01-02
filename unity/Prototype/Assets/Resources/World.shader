// Every solid surface of the open world. The corner says which material it is; the pictures are laid on from the side it faces, in metres.
Shader "Mythos/World"
{
    Properties { _Pal("Materials",2D)="white"{} _Lo("Lowest corner",Vector)=(0,0,0,0) _Sz("Size",Vector)=(1,1,1,0) _Part("Is a part of a kit",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" } Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma multi_compile_instancing
            #pragma multi_compile _ FINE
            #pragma target 3.5
            #include "World.cginc"
            UNITY_DECLARE_TEX2DARRAY(_Tiles); UNITY_DECLARE_TEX2DARRAY(_Relief);
            sampler2D _Pal; float4 _Pal_TexelSize, _Lo, _Sz; float _Part, _Calm, _Spin;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float ao:TEXCOORD2; SHADOW_COORDS(3) float3 b:TEXCOORD4; float3 nb:TEXCOORD5; nointerpolation float4 c:TEXCOORD6; nointerpolation float4 s:TEXCOORD7; nointerpolation float4 t:TEXCOORD8; };
            float4 P(float i, float r) { return tex2Dlod(_Pal, float4((i + .5) * _Pal_TexelSize.x, (r + .5) * .25, 0, 0)); }
            V vert(I v)
            {
                V o; UNITY_SETUP_INSTANCE_ID(v); float i = round(v.vertex.w * 65535); float3 l = v.vertex.xyz * _Sz.xyz + _Lo.xyz; float4 x = P(i, 3); float3 l1 = l, n1 = v.normal.xyz; if (_Spin != 0) { float sa, ca; sincos(_Clock * _Spin + unity_ObjectToWorld._m03, sa, ca); l1.xy = float2(l.x * ca - l.y * sa, l.x * sa + l.y * ca); n1.xy = float2(n1.x * ca - n1.y * sa, n1.x * sa + n1.y * ca); } float3 w = mul(unity_ObjectToWorld, float4(l1, 1)).xyz;
                if (x.x > 0) { float k = x.x * saturate(l.y * .12 + .1); w.xz += float2(sin(_Clock * 1.1 + w.x * .31 + w.z * .17), cos(_Clock * .9 + w.z * .29)) * k; }
                v.vertex = float4(mul(unity_WorldToObject, float4(w, 1)).xyz, 1); o.pos = UnityWorldToClipPos(w); o.wp = w; o.nb = v.normal.xyz; o.n = Turned(n1); o.b = _Part > .5 ? l + frac(unity_ObjectToWorld._m03_m13_m23 * .137) * 9 : w; o.ao = v.color.r; o.c = P(i, 0); o.s = P(i, 1); o.t = P(i, 2); TRANSFER_SHADOW(o); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), q = normalize(i.nb), a = abs(q), b = i.b.xzy, v = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, v) < 0) n = -n; float3 m = n, alb = i.c.rgb; float rough = i.c.a, metal = i.s.a;
                if (i.t.z >= 0)
                {
                    float2 uv; if (a.x > a.z && a.x > a.y) uv = float2(q.x < 0 ? -b.y : b.y, b.z) / i.s.yz; else if (a.z > a.y) uv = float2(q.z > 0 ? -b.x : b.x, b.z) / i.s.xz; else uv = float2(q.y > 0 ? -b.y : b.y, b.x) / i.s.yx;
                    float3 t = LIN(UNITY_SAMPLE_TEX2DARRAY(_Tiles, float3(uv, i.t.z)).rgb), flat_ = LIN(UNITY_SAMPLE_TEX2DARRAY_LOD(_Tiles, float3(uv, i.t.z), 9).rgb); alb *= lerp(flat_, t, _Calm); float2 rh = UNITY_SAMPLE_TEX2DARRAY(_Relief, float3(uv, i.t.z)).rg; rough *= rh.r;
                    #if FINE
                    float3 px = ddx(i.wp), py = ddy(i.wp), r1 = cross(py, n), r2 = cross(n, px); float det = dot(px, r1); m = normalize(abs(det) * n - i.t.x * .05 * _Calm * sign(det) * (ddx(rh.g) * r1 + ddy(rh.g) * r2) + 1e-7 * n);
                    #endif
                    float no = tex2D(_NoiseTex, (a.y > .5 ? b.xy : float2(b.x + b.y, b.z)) * .055).r; alb *= lerp(1, lerp(1 - i.t.y * .7, 1.08, smoothstep(.30, .66, no)), step(.01, i.t.y));
                }
                float ao = lerp(.16, 1, pow(saturate(i.ao * 1.5), .85)); float sh = SHADOW_ATTENUATION(i), ndl = saturate(dot(m, _SunDir)); float3 sun = _SunCol.rgb * sh * ndl;
                float3 L = Around(m, ao) + sun + Lamps(i.wp, m) * lerp(.55, 1, ao); float3 c = alb * (1 - metal) * L; rough = saturate(rough);
                float3 f0 = lerp(float3(.04,.04,.04), alb, metal); float fr = pow(1 - saturate(dot(m, v)), 5); float3 F = f0 + (max(1 - rough, f0) - f0) * fr, h = normalize(v + _SunDir); float al = max(.03, rough * rough), nh = saturate(dot(m, h)), d = nh * nh * (al * al - 1) + 1;
                c += sun * F * min(5, al * al / (d * d) * .25 / max(.1, lerp(al, 1, .5))); float3 r = reflect(-v, m); c += lerp(SkyCol(r), _WBounce.rgb, smoothstep(.1, -.25, r.y)) * F * ao * (1 - rough * .6);
                float hi = max(c.r, max(c.g, c.b)); if (hi > .42) c *= (.42 + .44 * (1 - exp((.42 - hi) / .8))) / hi;   // a white wall in full sun stays a wall, never a white hole
                c += i.c.rgb * i.t.w; return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            float4 _Lo, _Sz; float _Spin, _Clock;
            struct I { float4 vertex:POSITION; float3 normal:NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { V2F_SHADOW_CASTER; };
            V vert(I v) { V o; UNITY_SETUP_INSTANCE_ID(v); float3 l = v.vertex.xyz * _Sz.xyz + _Lo.xyz; if (_Spin != 0) { float sa, ca; sincos(_Clock * _Spin + unity_ObjectToWorld._m03, sa, ca); l.xy = float2(l.x * ca - l.y * sa, l.x * sa + l.y * ca); } v.vertex = float4(l, 1); o.pos = UnityApplyLinearShadowBias(UnityObjectToClipPos(v.vertex.xyz)); return o; }
            float4 frag(V i) : SV_Target { return 0; }
            ENDCG
        }
    }
}
