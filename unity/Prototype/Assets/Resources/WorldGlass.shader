// Panes, tubes and hoods of the open world: the sky lies on them, more of it at the rim.
Shader "Mythos/WorldGlass"
{
    Properties { _Pal("Materials",2D)="white"{} _Lo("Lowest corner",Vector)=(0,0,0,0) _Sz("Size",Vector)=(1,1,1,0) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-150" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 3.5
            #include "World.cginc"
            sampler2D _Pal; float4 _Pal_TexelSize, _Lo, _Sz;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; nointerpolation float4 c:TEXCOORD2; };
            V vert(I v) { V o; UNITY_SETUP_INSTANCE_ID(v); float i = round(v.vertex.w * 65535); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz * _Sz.xyz + _Lo.xyz, 1)).xyz; o.pos = UnityWorldToClipPos(o.wp); o.n = Turned(v.normal.xyz); o.c = tex2Dlod(_Pal, float4((i + .5) * _Pal_TexelSize.x, .125, 0, 0)); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, v) < 0) n = -n; float f = pow(1 - saturate(dot(n, v)), 4); float3 r = reflect(-v, n); float band = smoothstep(.1, .5, sin((i.wp.x + i.wp.z) * .9 + i.wp.y * .7)) * .05;
                float a = lerp(.10, .62, f); float3 c = i.c.rgb * Around(n, 1) * .25 * a + SkyCol(r) * (.06 + .6 * f + band); return float4(Air(c / max(a, .01), i.wp) * a, a);
            }
            ENDCG
        }
    }
}
