// Water: a deep colour, painted light lines that drift, the sky on top.
Shader "Mythos/Water"
{
    Properties { _MainTex("Lines",2D)="gray"{} _Base("Deep",Vector)=(0,.1,.2,1) _Shine("Lines",Vector)=(1,1,1,1) _Size("Metres",Float)=6 _K("Lines strength",Float)=.35 _Rough("Rough",Float)=.1 _Speed("Speed",Vector)=(.02,.05,-.05,.02) }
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
            #include "Common.cginc"
            sampler2D _MainTex; float4 _Base, _Shine, _Speed; float _Size, _K, _Rough;
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; SHADOW_COORDS(2) };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex.xyz); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz; o.n = Turned(v.normal); TRANSFER_SHADOW(o); return o; }
            float Lines(float2 p) { float3 a = tex2D(_MainTex, p / _Size + _Speed.xy * _Clock * .4).rgb * tex2D(_MainTex, p / _Size * 1.7 + _Speed.zw * _Clock * .4).rgb; return dot(a, float3(.3,.6,.1)); }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); float2 p = abs(n.y) > .5 ? i.wp.xz : float2(i.wp.x + i.wp.z, i.wp.y);
                float h = Lines(p), e = .12; float2 g = float2(Lines(p + float2(e,0)) - h, Lines(p + float2(0,e)) - h);
                float3 m = normalize(n + (abs(n.y) > .5 ? float3(-g.x, 0, -g.y) : float3(-g.x, -g.y, -g.x)) * .55); if (dot(m, v) < 0) m = -m;
                float3 c = lerp(_Base.rgb, _Shine.rgb, saturate((h - .12) / .63) * _K); float sh = SHADOW_ATTENUATION(i);
                c *= (_SunCol.rgb * sh * saturate(_SunDir.y) + .55 * texCUBElod(_EnvCube, float4(n, 6)).rgb * _EnvK + .04);
                float fr = .04 + .96 * pow(1 - saturate(dot(m, v)), 5); c += texCUBElod(_EnvCube, float4(reflect(-v, m), _Rough * 7)).rgb * fr * _EnvK;
                float s = pow(saturate(dot(m, normalize(v + _SunDir))), 220); c += _SunCol.rgb * s * sh * 2;
                return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
    }
}
