// A picture on a surface: posters, signs, clouds, leaves. Cut out hard (leaves, posters) or soft (clouds).
Shader "Mythos/Picture"
{
    Properties { _MainTex("Picture",2D)="white"{} _Col("Colour",Vector)=(1,1,1,1) _Emit("Own light",Float)=0 _Lit("Takes light",Float)=1 _Leaf("Is a leaf",Float)=0 _Flow("Flow",Vector)=(0,0,0,0) _Cut("Cut",Float)=.5 [Enum(UnityEngine.Rendering.BlendMode)] _Src("Src",Float)=1 [Enum(UnityEngine.Rendering.BlendMode)] _Dst("Dst",Float)=0 _Z("Z",Float)=1 _NoAir("No air",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
        Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" } Blend [_Src] [_Dst] ZWrite [_Z]
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #include "Common.cginc"
            sampler2D _MainTex; float4 _Col, _Flow; float _Emit, _Lit, _Leaf, _Cut, _NoAir, _Z;
            struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 l:TEXCOORD2; float2 uv:TEXCOORD4; SHADOW_COORDS(3) };
            V vert(I v)
            {
                V o; o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz;
                o.wp += _Leaf * float3(1,.3,.6) * .035 * sin(_Clock * 1.7 + dot(o.wp, float3(1.3,.7,1.9)) + v.uv.x * 2);
                o.pos = UnityWorldToClipPos(o.wp); o.n = Turned(v.normal.xyz); o.l = float4(Baked(v.color.rgb), v.color.a); o.uv = v.uv + _Flow.xy * _Clock; TRANSFER_SHADOW(o); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float4 t = tex2D(_MainTex, i.uv); t.rgb = LIN(t.rgb); if (_Z > .5) clip(t.a - _Cut);
                float3 a = t.rgb * _Col.rgb * lerp(1, i.l.a, _Leaf); float nd = dot(normalize(i.n), _SunDir); nd = lerp(abs(nd), saturate(nd * .6 + .4), _Leaf);
                float3 c = a * _Emit + a * _Lit * (i.l.rgb + _SunCol.rgb * nd * SHADOW_ATTENUATION(i));
                return float4(lerp(Air(c, i.wp), c, _NoAir), _Z > .5 ? 1 : t.a * _Col.a);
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
            sampler2D _MainTex; float _Z;
            struct V { V2F_SHADOW_CASTER; float2 uv:TEXCOORD1; };
            V vert(appdata_base v) { V o; o.uv = v.texcoord.xy; TRANSFER_SHADOW_CASTER(o) return o; }
            float4 frag(V i) : SV_Target { clip(tex2D(_MainTex, i.uv).a * _Z - .5); SHADOW_CASTER_FRAGMENT(i) }
            ENDCG
        }
    }
}
