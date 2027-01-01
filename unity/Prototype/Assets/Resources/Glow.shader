// Something that shines by itself: lamps, strings, neon, effects. Soft ones only add light.
Shader "Mythos/Glow"
{
    Properties { _Col("Light",Vector)=(1,1,1,1) _MainTex("Shape",2D)="white"{} [Enum(UnityEngine.Rendering.BlendMode)] _Src("Src",Float)=1 [Enum(UnityEngine.Rendering.BlendMode)] _Dst("Dst",Float)=0 _Z("Z",Float)=1 [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull",Float)=0 _NoAir("No air",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_Z]
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Common.cginc"
            sampler2D _MainTex; float4 _Col; float _NoAir;
            struct I { float4 vertex:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float2 uv:TEXCOORD1; };
            V vert(I v) { V o; UNITY_SETUP_INSTANCE_ID(v); o.pos = UnityObjectToClipPos(v.vertex.xyz); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz; o.uv = v.uv; return o; }
            float4 frag(V i) : SV_Target { float4 t = tex2D(_MainTex, i.uv); float3 c = _Col.rgb * LIN(t.rgb); return float4(lerp(Air(c, i.wp), c, _NoAir) * (_Col.a * t.a), _Col.a * t.a); }
            ENDCG
        }
    }
}
