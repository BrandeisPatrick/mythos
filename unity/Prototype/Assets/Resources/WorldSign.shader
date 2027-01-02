// Signs, posters and screens: one sheet for a whole land, each corner knows how much it shines.
Shader "Mythos/WorldSign"
{
    Properties { _MainTex("Sheet",2D)="white"{} }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "Queue"="AlphaTest" } Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma target 3.5
            #include "World.cginc"
            sampler2D _MainTex;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; SHADOW_COORDS(3) float e:TEXCOORD4; };
            V vert(I v) { V o; v.vertex.w = 1; o.pos = UnityObjectToClipPos(v.vertex.xyz); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz; o.n = Turned(v.normal.xyz); o.uv = v.uv; o.e = v.color.g * 4; TRANSFER_SHADOW(o); return o; }
            float4 frag(V i) : SV_Target { float4 t = tex2D(_MainTex, i.uv); clip(t.a - .5); float3 n = normalize(i.n), v = _WorldSpaceCameraPos - i.wp; if (dot(n, v) < 0) n = -n; float3 alb = LIN(t.rgb), c = alb * (Around(n, .85) + _SunCol.rgb * saturate(dot(n, _SunDir)) * SHADOW_ATTENUATION(i) + Lamps(i.wp, n)); c += alb * i.e * lerp(.45, 1, _WLamp.a); return float4(Air(c, i.wp), 1); }
            ENDCG
        }
    }
}
