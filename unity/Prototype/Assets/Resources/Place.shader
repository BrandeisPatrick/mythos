// A painted surface: the picture is laid on from the side the surface faces, in metres, so that nothing needs its own map.
Shader "Mythos/Place"
{
    Properties { _MainTex("Painting",2D)="white"{} _RH("Roughness and height",2D)="gray"{} _Col("Colour",Vector)=(1,1,1,1) _Size("Metres",Vector)=(2,2,2,0) _Rough("Rough",Float)=1 _Metal("Metal",Float)=0 _Bump("Bump",Float)=.3 _Dirt("Dirt",Float)=.4 _Moves("Is a turning part",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma multi_compile _ FINE
            #pragma target 3.0
            #include "Common.cginc"
            sampler2D _MainTex, _RH; float4 _Col, _Size; float _Rough, _Metal, _Bump, _Dirt, _Moves; float4x4 _Rest;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float3 l:TEXCOORD2; SHADOW_COORDS(3) float3 b:TEXCOORD4; float3 nb:TEXCOORD5; };
            V vert(I v) { V o; o.pos = UnityObjectToClipPos(v.vertex.xyz); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz; o.nb = v.normal.xyz; o.n = Turned(o.nb); o.b = _Moves > .5 ? mul(_Rest, float4(o.wp,1)).xyz : o.wp; o.l = Baked(v.color.rgb); TRANSFER_SHADOW(o); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), q = normalize(i.nb), a = abs(q), b = i.b.xzy; float2 uv;
                if (a.x > a.z && a.x > a.y) uv = float2(q.x < 0 ? -b.y : b.y, b.z) / _Size.yz;
                else if (a.z > a.y) uv = float2(q.z > 0 ? -b.x : b.x, b.z) / _Size.xz;
                else uv = float2(q.y > 0 ? -b.y : b.y, b.x) / _Size.yx;
                float3 alb = LIN(tex2D(_MainTex, uv).rgb) * _Col.rgb; float2 rh = tex2D(_RH, uv).rg;
                float no = tex2D(_NoiseTex, (a.y > .5 ? b.xy : float2(b.x + b.y, b.z)) * .055).r;
                alb *= lerp(1, lerp(1 - _Dirt, 1.12, smoothstep(.30, .66, no)), step(.01, _Dirt));
                float3 v = normalize(_WorldSpaceCameraPos - i.wp); float3 m = n; if (dot(n, v) < 0) { n = -n; m = n; }
                #if FINE
                float3 px = ddx(i.wp), py = ddy(i.wp), r1 = cross(py, n), r2 = cross(n, px); float det = dot(px, r1);
                m = normalize(abs(det) * n - _Bump * .05 * sign(det) * (ddx(rh.g) * r1 + ddy(rh.g) * r2) + 1e-7 * n);
                #endif
                float rough = saturate(rh.r * _Rough); float sh = SHADOW_ATTENUATION(i); float ndl = saturate(dot(m, _SunDir));
                float3 key = normalize(float3(.2, .9, .1) + v * .6); float3 L = i.l * (1 + .8 * (dot(m, key) - dot(n, key)));
                float3 sun = _SunCol.rgb * sh; float3 c = alb * (1 - _Metal) * (L + sun * ndl);
                float3 f0 = lerp(float3(.04,.04,.04), alb, _Metal); float fr = pow(1 - saturate(dot(m, v)), 5); float3 F = f0 + (max(1 - rough, f0) - f0) * fr;
                float3 h = normalize(v + _SunDir); float al = max(.02, rough * rough), nh = saturate(dot(m, h)), d = nh * nh * (al * al - 1) + 1;
                c += sun * ndl * F * min(6, al * al / (d * d) * .25 / max(.1, lerp(al, 1, .5)));
                float3 env = texCUBElod(_EnvCube, float4(reflect(-v, m), rough * 7)).rgb * _EnvK; float lum = dot(L + sun * ndl, float3(.3,.6,.1));
                c += env * F * saturate(lum * 2.2 + .12) * (1 - rough * .5);
                return float4(Air(c, i.wp), 1);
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
            #include "UnityCG.cginc"
            struct V { V2F_SHADOW_CASTER; };
            V vert(appdata_base v) { V o; TRANSFER_SHADOW_CASTER(o) return o; }
            float4 frag(V i) : SV_Target { SHADOW_CASTER_FRAGMENT(i) }
            ENDCG
        }
    }
}
