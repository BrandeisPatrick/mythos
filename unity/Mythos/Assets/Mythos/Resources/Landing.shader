Shader "Mythos/Landing" {
 Properties {
  _Progress("Time",Float)=0
 }
 SubShader {
  Tags { "Queue"="Transparent" "RenderType"="Transparent" }
  Pass {
   Cull Off
   ZWrite Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   half _Progress;
   struct V { float4 position:SV_POSITION; float2 uv:TEXCOORD0; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    V o;
    o.position=UnityObjectToClipPos(p);
    o.uv=uv*2-1;
    return o;
   }
   half4 frag(V i):SV_Target {
    half t=_Progress;
    half d=abs(length(i.uv)-lerp(.62,.89,smoothstep(0,1,t)));
    half rim=1-smoothstep(.009,.054,d);
    half glow=1-smoothstep(0,.15,d);
    half alpha=smoothstep(0,.29,t)*(1-smoothstep(.46,1,t))*(.63*rim+.22*glow);
    return half4(1,.985,.96,alpha);
   }
   ENDCG
  }
 }
}
